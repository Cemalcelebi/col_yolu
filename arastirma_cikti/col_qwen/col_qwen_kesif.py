# -*- coding: utf-8 -*-
"""
col_qwen_kesif — Qwen'in 1. tur yanıtındaki beş 'yazılmamış kural' (U1-U5) ve bölge bulucunun (F) yalnız PAKET verisinde ölçümü.
KEŞİF (eğitim verisi). Karar etiketi yok; yalnız sayı. Saklı sınav AÇILMAZ (kodda yol kapısı; sınav dosyasının adı bu kaynakta geçmez).

Kaynak: arastirma_cikti/col_qwen/COL_QWEN_R1_YANIT.md (Qwen, aynen; eşikler DEĞİŞMEZ).
Yorum kararları Y0-Y10: arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_ON_KAYIT.md (ana model, 3 Aralık 2026).

Komutlar:
  python col_qwen_kesif.py ozsinama    elle kurulmuş dizilerle her kapının GEÇEN / GEÇMEYEN örneği; bulucu yapay çöl / rastgele yürüyüş /
                                       düşen şerit; geleceğe bakma sınaması. Paket verisine dokunmaz.
  python col_qwen_kesif.py kos         paket sha + kontrol kapısı + ön kayıt git'te commit'li ve değişmemiş + ön kayıttaki kod sha
                                       = bu dosya; sonra A-F ölçümleri; SONUC.json, RAPOR.md, SATIR.csv (fiyat yok).
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import io
import json
import logging
import lzma
import math
import os
import pickle
import re
import subprocess
import sys
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_QK = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

KOK = "/home/user/col_yolu"
if KOK not in sys.path:
    sys.path.insert(0, KOK)

qklog = logging.getLogger("col.col_qwen_kesif")
if not qklog.handlers:
    _hq = logging.StreamHandler(sys.stderr)
    _hq.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif: %(message)s", "%H:%M:%S"))
    qklog.addHandler(_hq)
    qklog.setLevel(logging.INFO)
    qklog.propagate = False


class QKHata(RuntimeError):
    """Durdurucu hata (kapı / veri / şema / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
QK_DIZIN = os.path.join(KOK, "arastirma_cikti", "col_qwen")
QK_YOL = {
    "paket": "/root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx",
    "anahtar": "/root/.kasa/ham/col_qwen/paket_anahtar.pkl",          # yalnız win_id -> lib_key / bg_kol eşlemesi
    "bolme": os.path.join(QK_DIZIN, "COL_QWEN_BOLME.json"),           # yalnız 'library' bölümü
    "onkayit": os.path.join(QK_DIZIN, "COL_QWEN_R1_KESIF_ON_KAYIT.md"),
    "yanit": os.path.join(QK_DIZIN, "COL_QWEN_R1_YANIT.md"),
    "sonuc": os.path.join(QK_DIZIN, "COL_QWEN_R1_KESIF_SONUC.json"),
    "rapor": os.path.join(QK_DIZIN, "COL_QWEN_R1_KESIF_RAPOR.md"),
    "satir": os.path.join(QK_DIZIN, "COL_QWEN_R1_KESIF_SATIR.csv"),
}
QK_PAKET_SHA = "e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2"
QK_YANIT_SHA = "bb556392ae13cff7381fbdede0a09f4cd7389e2f396f0662d116532585a851f4"   # COL_QWEN_R1_YANIT.md (Qwen, aynen)
QK_XZ_UYE = "data/bars.csv.xz"
QK_TOHUM = 20261203
# Yol kapısı: saklı sınav (adında 'sinav' geçen her dosya), GT11, COLB anahtarı, bk / col_b kasaları açılmaz.
QK_YASAK_DESEN = ("sinav", "gt11", "colb", "/root/.kasa/ham/bk", "/root/.kasa/ham/col_b")

# Qwen'in eşikleri (COL_QWEN_R1_YANIT.md, aynen)
QK_ESIK = {
    "U1_dclv": 0.10, "U1_son": 0.55,
    "U2_atr_kat": 0.5, "U2_n_touch": 3, "U2_son_aralik": 8, "U2_kat": 1.5,
    "U3_tr_oran": 0.70, "U3_yuk_oran": 0.50, "U3_son": 5,
    "U4_yon": 1.20, "U4_hacim": 1.00, "U4_once": 30,
    "U5_n": 3, "U5_pay": 0.60,
    "B_on": 120, "B_n": [20, 24, 28, 32, 40, 48, 64, 80, 96, 128],
    "B_pos120": 0.35, "B_tepe_kat": 2.0, "B_yuk_atr": 6.0, "B_tr_oran": 0.70,
    "B_dip_yari": 0.5, "B_ikinci_yari": 0.95, "B_son10": 10, "B_son10_kat": 1.001, "B_W6_min": 8, "B_skor": 3,
}
# Yorum sabitleri (Y1-Y9)
QK_Y = {"atr_bar": 30, "atr_min_gecerli": 10, "u1_min": 6, "u3_min": 8, "on_pencere": 120, "on60": 60, "on_min": 20,
        "bolge_oncesi_min": 30, "c_geri": 60, "son_T": 20}
QK_U = ["U1", "U2", "U3", "U4", "U5"]
QK_YAPI = ["pos120", "onceki_tepe", "yukseklik", "tr_oran", "dip_erken", "ikinci_yari", "son10", "yuvarlak"]
QK_HUNI = ["sinir"] + QK_YAPI + ["skor3"]


# ================================================================ yardımcılar
def _kapi_yol(yol: str) -> str:
    k = str(yol).lower()
    for y in QK_YASAK_DESEN:
        if y in k:
            raise QKHata(f"YASAK dosya açılmak istendi: {yol}")
    return yol


def _sha(yol: str) -> str:
    _kapi_yol(yol)
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kod_sha() -> str:
    return _sha(os.path.abspath(__file__))


def _f(x: Any) -> Any:
    """JSON / CSV için sayı: nan / inf -> None; numpy -> python."""
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    try:
        v = float(x)
    except (TypeError, ValueError):
        return x
    return None if not math.isfinite(v) else round(v, 6)


# ================================================================ 1) dizi yapısı ve TR (Y1)
def dizi(o, h, l, c, v, ok=None) -> Dict[str, np.ndarray]:
    """Pencere dizileri. ok verilmezse h > l ve v > 0 (sonlu) ile kurulur. TR (Y1): önceki GEÇERLİ barın kapanışıyla;
    pencerenin ilk geçerli barında h - l; geçersiz barda nan."""
    o, h, l, c, v = (np.asarray(x, float) for x in (o, h, l, c, v))
    n = len(c)
    if not all(len(x) == n for x in (o, h, l, v)):
        raise QKHata("dizi uzunlukları farklı")
    if ok is None:
        ok = np.isfinite(h) & np.isfinite(l) & (h > l) & np.isfinite(v) & (v > 0)
    ok = np.asarray(ok).astype(bool)
    tr = np.full(n, np.nan)
    onceki = np.full(n, -1, int)      # her bar için bir önceki geçerli barın sırası (-1: yok)
    son = -1
    for t in range(n):
        onceki[t] = son
        if ok[t]:
            if son < 0:
                tr[t] = h[t] - l[t]
            else:
                cp = c[son]
                tr[t] = max(h[t] - l[t], abs(h[t] - cp), abs(l[t] - cp))
            son = t
    return {"o": o, "h": h, "l": l, "c": c, "v": v, "ok": ok, "tr": tr, "onceki": onceki, "n": n}


def kes(P: Dict[str, np.ndarray], T: int) -> Dict[str, np.ndarray]:
    """Geleceğe bakma kapısı: yalnız 0..T barları; TR bu dilimden YENİDEN hesaplanır."""
    if T < 0 or T >= P["n"]:
        raise QKHata(f"kes: T={T} pencere dışında (n={P['n']})")
    return dizi(P["o"][:T + 1], P["h"][:T + 1], P["l"][:T + 1], P["c"][:T + 1], P["v"][:T + 1], P["ok"][:T + 1])


def _gec(P, a: int, b: int) -> np.ndarray:
    """[a, b] (dahil) aralığındaki geçerli bar sıraları; a < 0 ise 0'dan."""
    a = max(0, a)
    if b < a:
        return np.zeros(0, int)
    return a + np.flatnonzero(P["ok"][a:b + 1])


def atr30(P, s: int) -> Optional[float]:
    """Y2: bölge başından (s) önceki 30 bar içindeki geçerli barların TR ortalaması; geçerli < 10 ise None (TANIMSIZ)."""
    g = _gec(P, s - QK_Y["atr_bar"], s - 1)
    if len(g) < QK_Y["atr_min_gecerli"]:
        return None
    return float(np.mean(P["tr"][g]))


# ================================================================ 2) U1-U5 (Y3-Y7); dönüş: {"gec": True / False / None(TANIMSIZ), ham...}
def u1(P, s: int, e: int) -> Dict[str, Any]:
    g = _gec(P, s, e); m = len(g)
    if m < QK_Y["u1_min"]:
        return {"gec": None, "m": m}
    k = m // 3
    clv = (P["c"][g] - P["l"][g]) / (P["h"][g] - P["l"][g])
    ilk, son = float(np.mean(clv[:k])), float(np.mean(clv[-k:]))
    d = son - ilk
    return {"gec": bool(d >= QK_ESIK["U1_dclv"] and son >= QK_ESIK["U1_son"]), "dclv": d, "clv_son": son, "m": m}


def u2(P, s: int, e: int, atr: Optional[float]) -> Dict[str, Any]:
    g = _gec(P, s, e)
    if atr is None or len(g) == 0:
        return {"gec": None, "n_touch": None}
    mn = float(np.min(P["l"][g]))
    touch = g[P["l"][g] <= mn + QK_ESIK["U2_atr_kat"] * atr]
    gaps = np.diff(touch)
    r = {"n_touch": int(len(touch)), "gap_son": int(gaps[-1]) if len(gaps) else None,
         "gap_med_once": float(np.median(gaps[:-1])) if len(gaps) >= 2 else None}
    gec = (len(touch) >= QK_ESIK["U2_n_touch"] and gaps[-1] >= QK_ESIK["U2_son_aralik"]
           and gaps[-1] >= QK_ESIK["U2_kat"] * np.median(gaps[:-1]))
    r["gec"] = bool(gec)
    return r


def u3(P, s: int, e: int) -> Dict[str, Any]:
    g = _gec(P, s, e); m = len(g)
    if m < QK_Y["u3_min"]:
        return {"gec": None, "m": m}
    s5 = g[-QK_ESIK["U3_son"]:]
    tr_or = float(np.median(P["tr"][s5]) / np.median(P["tr"][g]))
    zh = float(np.max(P["h"][g]) - np.min(P["l"][g]))
    yuk_or = float((np.max(P["h"][s5]) - np.min(P["l"][s5])) / zh)
    return {"gec": bool(tr_or <= QK_ESIK["U3_tr_oran"] and yuk_or <= QK_ESIK["U3_yuk_oran"]), "tr5_oran": tr_or, "yuk5_oran": yuk_or, "m": m}


def u4(P, s: int, e: int) -> Dict[str, Any]:
    """Y6: HARFİYEN toplam (gec) ve bilgi varyantı U4m (gec_m: ikinci şartta bar başına ortalama)."""
    g = _gec(P, s, e)
    gp = _gec(P, s - QK_ESIK["U4_once"], s - 1)
    v = P["v"]
    if len(g) == 0 or not np.all(np.isfinite(v[g])) or not np.all(np.isfinite(v[gp])):
        return {"gec": None, "gec_m": None}
    up = float(np.sum(v[g][P["c"][g] > P["o"][g]])); dn = float(np.sum(v[g][P["c"][g] < P["o"][g]]))
    if up == 0 and dn == 0:
        return {"gec": None, "gec_m": None, "yon": None}
    yon = math.inf if dn == 0 else up / dn
    y_gec = yon >= QK_ESIK["U4_yon"]
    sp = float(np.sum(v[gp]))
    if len(gp) == 0 or sp <= 0:
        return {"gec": None, "gec_m": None, "yon": yon}
    rel = float(np.sum(v[g])) / sp
    rel_m = float(np.mean(v[g])) / float(np.mean(v[gp]))
    return {"gec": bool(y_gec and rel <= QK_ESIK["U4_hacim"]), "gec_m": bool(y_gec and rel_m <= QK_ESIK["U4_hacim"]),
            "yon": yon, "hacim_or": rel, "hacim_or_m": rel_m}


def u5(P, s: int, e: int) -> Dict[str, Any]:
    g = _gec(P, s, e)
    gd = [t for t in g if P["onceki"][t] >= 0 and P["o"][t] < P["c"][P["onceki"][t]]]
    n = len(gd)
    pay = float(np.mean([P["c"][t] >= P["o"][t] for t in gd])) if n else None
    return {"gec": bool(n >= QK_ESIK["U5_n"] and pay is not None and pay >= QK_ESIK["U5_pay"]), "n_gd": n, "gd_pay": pay}


def u_hepsi(P, s: int, e: int) -> Dict[str, Any]:
    a = atr30(P, s)
    R = {"U1": u1(P, s, e), "U2": u2(P, s, e, a), "U3": u3(P, s, e), "U4": u4(P, s, e), "U5": u5(P, s, e), "atr30": a}
    R["skor"] = int(sum(1 for u in QK_U if R[u]["gec"] is True))
    return R


# ================================================================ 3) yapı kapıları (bulucu adımları; Y8). T = e (bölge sonu = karar barı)
def yapi(P, s: int, e: int) -> Dict[str, Any]:
    """Z=[s,e], T=e. Her kapı: gec True/False/None(TANIMSIZ = geçmedi) + ham değer. 'sinir': s >= 30 ve önceki 120 / 60 içinde >= 20 geçerli bar."""
    n = e - s + 1
    g = _gec(P, s, e)
    R: Dict[str, Any] = {"n": n}
    on120 = _gec(P, s - QK_Y["on_pencere"], s - 1); on60 = _gec(P, s - QK_Y["on60"], s - 1)
    R["sinir"] = bool(s >= QK_Y["bolge_oncesi_min"] and len(on120) >= QK_Y["on_min"] and len(on60) >= QK_Y["on_min"] and len(g) > 0)
    if len(g) == 0:
        for k in QK_YAPI:
            R[k] = None
        return R
    w = _gec(P, e - QK_ESIK["B_on"] + 1, e)
    lo120, hi120 = float(np.min(P["l"][w])), float(np.max(P["h"][w]))
    hz, lz = float(np.max(P["h"][g])), float(np.min(P["l"][g]))
    R["pos120_v"] = (float(np.median(P["c"][g])) - lo120) / (hi120 - lo120) if hi120 > lo120 else None
    R["pos120"] = None if R["pos120_v"] is None else bool(R["pos120_v"] <= QK_ESIK["B_pos120"])
    R["onceki_tepe_v"] = float(np.max(P["h"][on120])) / hz if len(on120) >= QK_Y["on_min"] else None
    R["onceki_tepe"] = None if R["onceki_tepe_v"] is None else bool(R["onceki_tepe_v"] >= QK_ESIK["B_tepe_kat"])
    a = atr30(P, s)
    R["yukseklik_v"] = (hz - lz) / a if a else None
    R["yukseklik"] = None if R["yukseklik_v"] is None else bool(R["yukseklik_v"] <= QK_ESIK["B_yuk_atr"])
    R["tr_oran_v"] = float(np.median(P["tr"][g]) / np.median(P["tr"][on60])) if len(on60) >= QK_Y["on_min"] else None
    R["tr_oran"] = None if R["tr_oran_v"] is None else bool(R["tr_oran_v"] <= QK_ESIK["B_tr_oran"])
    am = int(g[int(np.argmin(P["l"][g]))] - s)                      # bölge içi 0 tabanlı sıra (eşitlikte ilk)
    R["dip_erken_v"] = am / n
    R["dip_erken"] = bool(not (am > QK_ESIK["B_dip_yari"] * n))
    ilk_son = s + int(math.ceil(n / 2)) - 1
    g1, g2 = _gec(P, s, ilk_son), _gec(P, ilk_son + 1, e)
    if len(g1) and len(g2):
        R["ikinci_yari_v"] = float(np.min(P["l"][g2])) / float(np.min(P["l"][g1]))
        R["ikinci_yari"] = bool(R["ikinci_yari_v"] >= QK_ESIK["B_ikinci_yari"])
    else:
        R["ikinci_yari_v"], R["ikinci_yari"] = None, None
    g10 = _gec(P, e - QK_ESIK["B_son10"] + 1, e)
    R["son10_v"] = float(np.min(P["l"][g10])) / lz if len(g10) else None
    R["son10"] = None if R["son10_v"] is None else bool(not (R["son10_v"] <= QK_ESIK["B_son10_kat"]))
    if len(g) >= QK_ESIK["B_W6_min"] and n > 1:
        x = (g - s) / (n - 1); y = P["l"][g] / lz - 1
        ka, kb, _ = np.polyfit(x, y, 2)
        R["yuvarlak_a"], R["yuvarlak_uc"] = float(ka), float(2 * ka + kb)
        R["yuvarlak"] = bool(ka > 0 and 2 * ka + kb > 0)
    else:
        R["yuvarlak_a"], R["yuvarlak_uc"], R["yuvarlak"] = None, None, None
    return R


# ================================================================ 4) BÖLGE BULUCU (Y8; harfiyen)
def bulucu(P_tam, T: int) -> Dict[str, Any]:
    """Yalnız 0..T barları (kes ile; TR yeniden). Dönüş: durum ATESLEDI / YOK / KISA; seçilen (s, n, skor); huni derinliği
    (QK_HUNI'de en az bir n'nin geçtiği son adımın sırası + 1; 0 = hiçbir n sınırı geçmedi)."""
    P = kes(P_tam, T)
    if int(P["ok"].sum()) < QK_ESIK["B_on"]:
        return {"durum": "KISA", "derinlik": None}
    aday, derin = [], 0
    for n in QK_ESIK["B_n"]:
        s = T - n + 1
        if s < 0:
            continue
        Y = yapi(P, s, T)
        adim = 0
        if Y["sinir"]:
            adim = 1
            for k in QK_YAPI:
                if Y[k] is True:
                    adim += 1
                else:
                    break
        if adim == 1 + len(QK_YAPI):
            U = u_hepsi(P, s, T)
            if U["skor"] >= QK_ESIK["B_skor"]:
                adim += 1
                aday.append((U["skor"], n, s))
        derin = max(derin, adim)
    if not aday:
        return {"durum": "YOK", "derinlik": derin}
    sk, n, s = max(aday, key=lambda x: (x[0], x[1]))
    return {"durum": "ATESLEDI", "derinlik": derin, "s": s, "n": n, "skor": sk, "e": T}


def iou(a0: int, a1: int, b0: int, b1: int) -> float:
    k = max(0, min(a1, b1) - max(a0, b0) + 1)
    b = (a1 - a0 + 1) + (b1 - b0 + 1) - k
    return k / b if b > 0 else 0.0


# ================================================================ 5) ÖZ SINAMA (yapay diziler)
def _mum(base: np.ndarray, aralik: np.ndarray, clv: np.ndarray, olv: np.ndarray):
    """l = base, h = base + aralik; kapanış ve açılış mum içinde verilen konumda."""
    l = base; h = base + aralik
    return l + olv * aralik, h, l, l + clv * aralik


def yapay_col(N: int = 260, tohum: int = 1, dusen: bool = False) -> Dict[str, np.ndarray]:
    """0..99 ~100 yatay; 100..169 sert düşüş (100 -> 40, geniş mum, yüksek hacim); 170..N-1 dipte dar şerit.
    dusen=False: dip şeridin ilk üçte birinde, sonra yuvarlanarak yükselir; kapanışlar başta mum dibinde, sonda tepesinde;
    son 5 bar daha dar. dusen=True: şerit sonuna kadar yeni dip yapar (hâlâ düşen şerit)."""
    r = np.random.default_rng(tohum)
    o, h, l, c, v = (np.zeros(N) for _ in range(5))
    p = 100.0
    for t in range(100):
        cc = p * (1 + r.normal(0, 0.005)); o[t] = p; c[t] = cc
        h[t] = max(p, cc) * 1.005; l[t] = min(p, cc) * 0.995; v[t] = 1.0; p = cc
    d = (40.0 / p) ** (1 / 70)
    for t in range(100, 170):
        cc = p * d; o[t] = p; c[t] = cc; h[t] = max(p, cc) * 1.015; l[t] = min(p, cc) * 0.985; v[t] = 3.0; p = cc
    M = N - 170
    j = np.arange(M); x = j / (M - 1)
    base = 40.0 * (1 - 0.03 * x) if dusen else 40.0 * (1 + 0.05 * (x - 0.3) ** 2)
    ar = base * 0.012
    ar[-5:] = base[-5:] * 0.004
    clv = np.where(j < M // 3, 0.2, np.where(j < 0.6 * M, 0.5, 0.8))
    olv = np.where(j < M // 3, 0.8, np.where(j < 0.6 * M, 0.5, 0.3))
    oo, hh, ll, ccv = _mum(base, ar, clv, olv)
    o[170:], h[170:], l[170:], c[170:] = oo, hh, ll, ccv
    v[170:] = np.where(ccv > oo, 1.0, np.where(ccv < oo, 0.6, 0.8))
    return dizi(o, h, l, c, v)


def rastgele_yuruyus(N: int = 260, tohum: int = 7) -> Dict[str, np.ndarray]:
    r = np.random.default_rng(tohum)
    c = 50 * np.exp(np.cumsum(r.normal(0, 0.02, N)))
    o = np.r_[c[0], c[:-1]] * (1 + r.normal(0, 0.003, N))
    h = np.maximum(o, c) * (1 + np.abs(r.normal(0, 0.008, N))) + 1e-6
    l = np.minimum(o, c) * (1 - np.abs(r.normal(0, 0.008, N)))
    return dizi(o, h, l, c, np.exp(r.normal(0, 0.3, N)))


def _sabit(n, base=10.0, ar=1.0):
    return np.full(n, base), np.full(n, base + ar), np.full(n, base), np.full(n, base + 0.5 * ar), np.ones(n)


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, kosul, ayr=""):
        S[ad] = bool(kosul)
        if not kosul:
            raise QKHata(f"öz sınama KALDI: {ad} {ayr}")

    # --- U1: 12 bar; ilk üçte kapanış mum dibinde, son üçte tepesinde -> geçer; tersi geçmez; 5 bar TANIMSIZ
    n = 12; l = np.full(n, 10.0); h = l + 1
    clv = np.r_[np.full(4, 0.1), np.full(4, 0.5), np.full(4, 0.9)]
    P = dizi(l + 0.5, h, l, l + clv, np.ones(n))
    iddia("U1 geçer (0.1 -> 0.9)", u1(P, 0, n - 1)["gec"] is True)
    P = dizi(l + 0.5, h, l, l + clv[::-1], np.ones(n))
    iddia("U1 geçmez (0.9 -> 0.1)", u1(P, 0, n - 1)["gec"] is False)
    iddia("U1 TANIMSIZ (5 bar)", u1(P, 0, 4)["gec"] is None)

    # --- U2: dokunuş aralıkları 2,2,9 geçer; 9,2,2 geçmez (ATR = 1, eşik min + 0,5)
    def u2_dizi(dokunus):
        n_ = 20; ll = np.full(n_, 11.0); ll[list(dokunus)] = 10.0
        return dizi(ll + 0.5, ll + 1, ll, ll + 0.5, np.ones(n_))
    r = u2(u2_dizi([0, 2, 4, 13]), 0, 19, 1.0)
    iddia("U2 geçer (2,2,9)", r["gec"] is True and r["gap_son"] == 9, str(r))
    iddia("U2 geçmez (9,2,2)", u2(u2_dizi([0, 9, 11, 13]), 0, 19, 1.0)["gec"] is False)
    iddia("U2 geçmez (yalnız 2 dokunuş)", u2(u2_dizi([0, 13]), 0, 19, 1.0)["gec"] is False)
    iddia("U2 TANIMSIZ (ATR yok)", u2(u2_dizi([0, 2, 4, 13]), 0, 19, None)["gec"] is None)
    iddia("U2 ATR30: önceki 30 barda < 10 geçerli bar -> None", atr30(u2_dizi([0]), 5) is None)

    # --- U3: son 5 bar dar ve şeridin alt yarısında -> geçer; düz şerit geçmez
    o, h, l, c, v = _sabit(20); h = h.copy(); h[-5:] = 10.2; c = c.copy(); c[-5:] = 10.1; o = o.copy(); o[-5:] = 10.1
    h[3] = 12.0
    iddia("U3 geçer (son 5 dar)", u3(dizi(o, h, l, c, v), 0, 19)["gec"] is True)
    o, h, l, c, v = _sabit(20)
    iddia("U3 geçmez (düz)", u3(dizi(o, h, l, c, v), 0, 19)["gec"] is False)
    iddia("U3 TANIMSIZ (7 bar)", u3(dizi(o, h, l, c, v), 0, 6)["gec"] is None)

    # --- U4 / U4m: 30 bar önce (hacim 2) + 20 bar bölge (yeşilde 1, kırmızıda 0,5)
    def u4_dizi(n_on, v_on, n_b, v_yesil, v_kirmizi, yesil_pay=0.5):
        n_ = n_on + n_b; ll = np.full(n_, 10.0); hh = ll + 1
        yes = np.r_[np.zeros(n_on, bool), np.arange(n_b) < int(yesil_pay * n_b)]
        oo = np.where(yes, 10.2, 10.8); cc = np.where(yes, 10.8, 10.2)
        vv = np.r_[np.full(n_on, v_on), np.where(yes[n_on:], v_yesil, v_kirmizi)]
        return dizi(oo, hh, ll, cc, vv), n_on, n_ - 1
    P, s, e = u4_dizi(30, 2.0, 20, 1.0, 0.5)
    iddia("U4 geçer (yeşil hacim, düşük toplam)", u4(P, s, e)["gec"] is True)
    P, s, e = u4_dizi(30, 2.0, 20, 0.5, 1.0)
    iddia("U4 geçmez (kırmızı hacim)", u4(P, s, e)["gec"] is False)
    P, s, e = u4_dizi(30, 1.2, 40, 1.0, 1.0, yesil_pay=0.75)
    r = u4(P, s, e)
    iddia("U4 geçmez / U4m geçer (40 bar bölge, bar başı hacim düşük, toplam yüksek)", r["gec"] is False and r["gec_m"] is True, str(r))

    # --- U5: 3 aşağı açılışın 2'si açılışın üstünde kapanır -> geçer; 1/3 geçmez; 2 açılış geçmez
    def u5_dizi(sonuc):
        oo, cc = [10.5], [10.5]
        for k in sonuc:           # her biri: aşağı açılış (o = önceki c - 0,3); k True -> c >= o
            o_ = cc[-1] - 0.3; oo.append(o_); cc.append(o_ + 0.2 if k else o_ - 0.2)
            oo.append(cc[-1]); cc.append(cc[-1] + 0.3)   # ara bar: aşağı açılış yok
        n_ = len(oo); oo, cc = np.array(oo), np.array(cc)
        return dizi(oo, np.maximum(oo, cc) + 0.1, np.minimum(oo, cc) - 0.1, cc, np.ones(n_))
    iddia("U5 geçer (2/3)", u5(u5_dizi([True, True, False]), 0, 6)["gec"] is True)
    iddia("U5 geçmez (1/3)", u5(u5_dizi([True, False, False]), 0, 6)["gec"] is False)
    iddia("U5 geçmez (2 açılış)", u5(u5_dizi([True, True]), 0, 4)["gec"] is False)

    # --- TR: geçersiz bar atlanır, önceki GEÇERLİ kapanış kullanılır
    P = dizi([10, 10, 13], [11, 10, 13.5], [9, 10, 12.5], [10, 10, 13], [1, 1, 1])
    iddia("TR geçersiz barı atlar", (not P["ok"][1]) and abs(P["tr"][2] - 3.5) < 1e-12 and np.isnan(P["tr"][1]))

    # --- bulucu ve yapı kapıları: yapay çöl ateşler
    C = yapay_col()
    B = bulucu(C, C["n"] - 1)
    S["yapay_col_bulucu"] = {k: _f(v) for k, v in B.items()}
    # gömülü şerit 170..N-1; seçim kuralı (en yüksek skor, eşitlikte en uzun n) düşüşün son barlarını da alabilir: IoU >= 0,5 istenir
    iddia("bulucu yapay çölde ATEŞLER (gömülü şeritle IoU >= 0,5)", B["durum"] == "ATESLEDI" and iou(B["s"], B["e"], 170, C["n"] - 1) >= 0.5, str(B))
    S["yapay_col_iou"] = _f(iou(B["s"], B["e"], 170, C["n"] - 1))
    Yc = yapi(C, B["s"], C["n"] - 1)
    for k in QK_YAPI:
        iddia(f"yapı {k} yapay çölde geçer", Yc[k] is True, str({k: Yc.get(k + '_v', Yc.get(k))}))
    # her yapı kapısı için geçmeyen örnek
    D = yapay_col(dusen=True)
    Bd = bulucu(D, D["n"] - 1)
    S["dusen_serit_bulucu"] = {k: _f(v) for k, v in Bd.items()}
    iddia("bulucu hâlâ düşen şeritte ATEŞLEMEZ", Bd["durum"] != "ATESLEDI", str(Bd))
    Yd = yapi(D, 196, D["n"] - 1)
    iddia("yapı son10 geçmez (düşen şerit)", Yd["son10"] is False)
    iddia("yapı dip_erken geçmez (düşen şerit)", Yd["dip_erken"] is False)
    Yz = yapi(C, 140, 203)                       # düşüşün içine giren bölge: yüksek, geniş, dip sonda
    iddia("yapı yukseklik geçmez (düşüş içeren bölge)", Yz["yukseklik"] is False, str(Yz.get("yukseklik_v")))
    Yt = yapi(C, 110, 169)                       # bölge = düşüşün kendisi; önceki 60 bar yatay ve dar
    iddia("yapı tr_oran geçmez (bölge = sert düşüş)", Yt["tr_oran"] is False, str(Yt.get("tr_oran_v")))
    iddia("yapı onceki_tepe geçmez (bölge tepesi önceki 120'nin yarısından yüksek)", Yz["onceki_tepe"] is False, str(Yz.get("onceki_tepe_v")))
    cp = np.r_[np.linspace(50, 100, 100), np.full(60, 100.0)]   # yükseliş + tepede yatay (dağıtım yeri)
    Yp = yapi(dizi(cp, cp * 1.006, cp * 0.994, cp, np.ones(160)), 100, 159)
    iddia("yapı pos120 geçmez (yükseliş sonrası tepedeki yatay)", Yp["pos120"] is False, str(Yp.get("pos120_v")))
    # ikinci yarıda belirgin düşük dip, dip son 10 barın dışında
    L2 = C["l"].copy(); H2 = C["h"].copy(); O2 = C["o"].copy(); C2 = C["c"].copy()
    L2[245] = L2[245] * 0.9
    Y2 = yapi(dizi(O2, H2, L2, C2, C["v"]), 196, 259)
    iddia("yapı ikinci_yari geçmez (ikinci yarıda %10 derin dip)", Y2["ikinci_yari"] is False and Y2["son10"] is True)
    # ters yuvarlak: dip ters U (a < 0)
    M = 64; x = np.arange(M) / (M - 1); base = 40 * (1 + 0.05 * (1 - 4 * (x - 0.5) ** 2))
    L3 = C["l"].copy(); L3[196:] = base; H3 = np.maximum(C["h"].copy(), L3 + 0.1); H3[196:] = base * 1.012
    Y3 = yapi(dizi(np.minimum(C["o"], H3), H3, L3, np.clip(C["c"], L3, H3), C["v"]), 196, 259)
    iddia("yapı yuvarlak geçmez (ters U)", Y3["yuvarlak"] is False and (Y3["yuvarlak_a"] or 0) < 0)

    # --- rastgele yürüyüş: sabit tohumla ateşlemez; 50 tohumda ateşleme payı (bilgi)
    R7 = rastgele_yuruyus()
    B7 = bulucu(R7, R7["n"] - 1)
    S["rastgele_yuruyus_bulucu"] = {k: _f(v) for k, v in B7.items()}
    iddia("bulucu rastgele yürüyüşte (tohum 7) ATEŞLEMEZ", B7["durum"] != "ATESLEDI", str(B7))
    at = [bulucu(rastgele_yuruyus(tohum=t), 259) for t in range(100, 150)]
    S["rastgele_yuruyus_50_atesleme"] = int(sum(b["durum"] == "ATESLEDI" for b in at))
    hn = [b["derinlik"] for b in at]
    S["rastgele_yuruyus_50_huni"] = {QK_HUNI[k]: int(sum(1 for d in hn if d is not None and d >= k + 1)) for k in range(len(QK_HUNI))}

    # --- geleceğe bakma: T'den sonra rastgele bar eklenince karar değişmez; uzun dizide T'den sonrası okunmaz
    T = 239
    b1 = bulucu(C, T)
    r = np.random.default_rng(QK_TOHUM)
    ek = 40
    Cx = dizi(np.r_[C["o"], r.uniform(1, 200, ek)], np.r_[C["h"], np.full(ek, 300.0)], np.r_[C["l"], np.full(ek, 0.5)],
              np.r_[C["c"], r.uniform(1, 200, ek)], np.r_[C["v"], r.uniform(0.1, 50, ek)])
    Cy = dizi(C["o"].copy(), C["h"].copy(), C["l"].copy(), C["c"].copy(), C["v"].copy())
    Cy["l"][T + 1:] = 0.01; Cy["h"][T + 1:] = 500.0; Cy["v"][T + 1:] = 99.0
    Cy = dizi(Cy["o"], Cy["h"], Cy["l"], Cy["c"], Cy["v"])
    iddia("geleceğe bakma: T sonrası ekleme / değiştirme kararı değiştirmez", b1 == bulucu(Cx, T) == bulucu(Cy, T), f"{b1} / {bulucu(Cy, T)}")
    S["gelecege_bakma_T239"] = {k: _f(v) for k, v in b1.items()}
    iddia("geleceğe bakma: ateşleyen T (259) sonrasına bar eklenince karar aynı", bulucu(Cx, C["n"] - 1) == B and B["durum"] == "ATESLEDI")

    # --- kaynak kapısı: sınav dosyasının adı bu kaynakta geçmez; yol kapısı 'sinav' içeren yolu durdurur
    kay = open(os.path.abspath(__file__), encoding="utf-8").read()
    iddia("kaynakta sınav dosyası adı yok", ("sinav" + "_bars") not in kay)
    try:
        _kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_x.pkl")
        iddia("yol kapısı sınavı durdurur", False)
    except QKHata:
        S["yol kapısı sınavı durdurur"] = True
    return S


# ================================================================ 6) PAKET okuma (kos)
def _git(*arg) -> str:
    r = subprocess.run(["git", *arg], cwd=KOK, capture_output=True, text=True)
    if r.returncode != 0:
        raise QKHata(f"git {' '.join(arg)}: {r.stderr.strip()}")
    return r.stdout


def on_kapi() -> Dict[str, Any]:
    """kos başı: paket sha, kontrol kapısı, ön kayıt commit'li + değişmemiş, ön kayıttaki kod sha = bu dosya."""
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    ps = _sha(QK_YOL["paket"])
    if ps != QK_PAKET_SHA:
        raise QKHata(f"paket sha tutmuyor: {ps}")
    Z["paket_sha"] = ps
    IZ_KARNE.ik_kontrol_kapisi(QK_YOL["onkayit"])
    Z["kontrol_kapisi"] = "acik"
    rel = os.path.relpath(QK_YOL["onkayit"], KOK)
    son = _git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise QKHata("ön kayıt git'te commit'li değil")
    if _git("status", "--porcelain", "--", rel).strip():
        raise QKHata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    metin = open(QK_YOL["onkayit"], encoding="utf-8").read()
    m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", metin)
    if not m:
        raise QKHata("ön kayıtta 'Kod sha256' satırı yok")
    if m.group(1) != kod_sha():
        raise QKHata(f"ön kayıttaki kod sha ({m.group(1)[:12]}) dosyanın sha'sı ({kod_sha()[:12]}) değil")
    Z["kod_sha"] = m.group(1)
    Z["yanit_sha"] = _sha(QK_YOL["yanit"])
    if Z["yanit_sha"] != QK_YANIT_SHA:
        raise QKHata(f"Qwen yanıt dosyası değişmiş: {Z['yanit_sha']}")
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


def paket_yukle() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Dict[str, Any]]]:
    """bars + WINDOWS + win_id -> {lib_key, bg_kol} (anahtar dosyasından yalnız bu iki alan alınır)."""
    yol = _kapi_yol(QK_YOL["paket"])
    with zipfile.ZipFile(yol) as z:
        bars = pd.read_csv(io.BytesIO(lzma.decompress(z.read(QK_XZ_UYE))))
    wins = pd.read_excel(yol, sheet_name="WINDOWS")
    if list(bars.columns) != ["win_id", "bar", "o", "h", "l", "c", "v", "in_region", "ok"]:
        raise QKHata(f"bars şeması beklenmeyen: {list(bars.columns)}")
    with open(_kapi_yol(QK_YOL["anahtar"]), "rb") as f:
        A = pickle.load(f)["pencere"]
    es = {w: {"lib_key": A[w].get("lib_key"), "bg_kol": A[w].get("bg_kol")} for w in wins.win_id}
    del A
    with open(_kapi_yol(QK_YOL["bolme"]), encoding="utf-8") as f:
        lib = {e["lib_key"]: e["label"] for e in json.load(f)["library"]}
    for w, r in zip(wins.win_id, wins.label):
        if r in ("LIB_YES", "LIB_NO") and lib.get(es[w]["lib_key"]) != r:
            raise QKHata(f"{w}: lib_key etiketi BOLME 'library' ile uyuşmuyor")
    return bars, wins, es


def _grup(r, es) -> str:
    if r.family == "LIBRARY":
        return r.label
    k = es[r.win_id]["bg_kol"]
    if k == "TR_AYNI_DONEM":
        return "BG_TR_AYNI"
    return "BG_ESKI_ABD" if r.market == "US" else "BG_ESKI_TR"


# ================================================================ 7) ÖLÇÜM (kos)
def _uyaz(pre: str, U: Dict[str, Any]) -> Dict[str, Any]:
    d = {f"{pre}skor": U["skor"], f"{pre}atr30": _f(U["atr30"])}
    for u in QK_U:
        for k, v in U[u].items():
            d[f"{pre}{u}_{k}"] = _f(v)
    d[f"{pre}U4m_gec"] = _f(U["U4"].get("gec_m"))
    return d


def _say(rows: List[Dict[str, Any]], pre: str) -> Dict[str, Any]:
    n = len(rows); o: Dict[str, Any] = {"n": n}
    for u in QK_U + ["U4m"]:
        k = f"{pre}{u}_gec" if u != "U4m" else f"{pre}U4m_gec"
        g = sum(1 for r in rows if r.get(k) is True); t = sum(1 for r in rows if r.get(k) is None)
        o[u] = {"gecen": g, "tanimsiz": t, "pay": _f(g / n) if n else None}
    sk = [r[f"{pre}skor"] for r in rows]
    o["skor_dagilim"] = {str(i): int(sum(1 for x in sk if x == i)) for i in range(6)}
    o["skor3"] = int(sum(1 for x in sk if x >= 3))
    return o


def _tekil(rows: List[Dict[str, Any]], anahtar: str) -> Dict[str, Any]:
    gr: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        gr.setdefault(r["ssg"], []).append(r)
    o = {"n_hisse": len(gr)}
    for u in QK_U + ["U4m"]:
        k = f"{anahtar}{u}_gec" if u != "U4m" else f"{anahtar}U4m_gec"
        o[u] = int(sum(1 for g in gr.values() if any(r.get(k) is True for r in g)))
    o["skor3"] = int(sum(1 for g in gr.values() if any(r[f"{anahtar}skor"] >= 3 for r in g)))
    return o


def kos() -> Dict[str, Any]:
    from scipy.stats import fisher_exact
    Z = on_kapi()
    qklog.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    bars, wins, es = paket_yukle()
    PW: Dict[str, Dict[str, np.ndarray]] = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise QKHata(f"{w}: bar numaraları ardışık değil")
        PW[w] = dizi(g.o, g.h, g.l, g.c, g.v, g.ok.to_numpy() == 1)
    W = wins.copy()
    W["grup"] = [_grup(r, es) for r in W.itertuples()]
    ly_len = [int(r.region_end - r.region_start + 1) for r in W.itertuples() if r.label == "LIB_YES"]
    rng = np.random.default_rng(QK_TOHUM)
    karisik = [ly_len[i] for i in rng.permutation(len(ly_len))]
    ptr = 0
    satir: List[Dict[str, Any]] = []
    uyari: List[str] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        base = {"win_id": r.win_id, "lib_key": es[r.win_id]["lib_key"] if r.family == "LIBRARY" else None, "family": r.family,
                "label": r.label, "grup": r.grup, "market": r.market, "reader2": r.reader2_view if isinstance(r.reader2_view, str) else None,
                "ssg": r.same_stock_group, "n_bars": N, "gecerli_bar": int(P["ok"].sum())}
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            if e != N - 1:
                uyari.append(f"{r.win_id}: bölge sonu pencere sonu değil ({e} / {N - 1})")
            d = dict(base, kume="LIB_BOLGE", s=s, e=e, L=e - s + 1)
            d.update(_uyaz("", u_hepsi(P, s, e)))
            Y = yapi(P, s, e)
            for k, v in Y.items():
                d[f"Y_{k}"] = _f(v)
            d["Y_hepsi"] = bool(all(Y[k] is True for k in QK_YAPI))
            B = bulucu(P, N - 1)
            d.update({"B_durum": B["durum"], "B_derinlik": B.get("derinlik"), "B_s": B.get("s"), "B_n": B.get("n"), "B_skor": B.get("skor")})
            if B["durum"] == "ATESLEDI":
                d["B_iou"] = _f(iou(B["s"], B["e"], s, e)); d["B_bas_hata"] = int(B["s"] - s)
            satir.append(d)
            if r.label == "LIB_YES":       # C) aynı hissenin öncesi: aynı uzunluk, bitiş = bölge başı - 60
                L = e - s + 1; e2 = s - QK_Y["c_geri"]; s2 = e2 - L + 1
                if s2 >= QK_Y["bolge_oncesi_min"]:
                    dc = dict(base, kume="LIB_ONCESI", s=s2, e=e2, L=L)
                    dc.update(_uyaz("", u_hepsi(P, s2, e2)))
                    satir.append(dc)
        else:
            L = None
            for _ in range(len(karisik)):
                cand = karisik[ptr % len(karisik)]; ptr += 1
                if N - cand >= QK_Y["bolge_oncesi_min"]:
                    L = cand; break
            d = dict(base, kume="BG_SOZDE")
            if L is None:
                uyari.append(f"{r.win_id}: hiçbir uzunluk sığmadı")
                d.update({"s": None, "e": None, "L": None, "skor": 0})
            else:
                s, e = N - L, N - 1
                d.update({"s": s, "e": e, "L": L}); d.update(_uyaz("", u_hepsi(P, s, e)))
            B = bulucu(P, N - 1)
            d.update({"B_durum": B["durum"], "B_derinlik": B.get("derinlik"), "B_s": B.get("s"), "B_n": B.get("n"), "B_skor": B.get("skor")})
            son = [bulucu(P, T)["durum"] for T in range(max(0, N - QK_Y["son_T"]), N)]
            d["B_son20_atesledi"] = bool(any(x == "ATESLEDI" for x in son))
            d["B_son20_kisa"] = bool(all(x == "KISA" for x in son))
            satir.append(d)

    S = pd.DataFrame(satir)
    R: Dict[str, Any] = {"meta": Z, "uyari": uyari, "esik": QK_ESIK, "yorum": QK_Y}
    lb = [x for x in satir if x["kume"] == "LIB_BOLGE"]
    ly = [x for x in lb if x["label"] == "LIB_YES"]; ln = [x for x in lb if x["label"] == "LIB_NO"]
    # A
    A = {"LIB_YES": _say(ly, ""), "LIB_NO": _say(ln, "")}
    for rv in ("B", "R", "S", "X"):
        A[f"LIB_YES_r2_{rv}"] = _say([x for x in ly if x["reader2"] == rv], "")
    A["LIB_YES_hisse_tekil"] = _tekil(ly, "")
    R["A"] = A
    # B
    bg = [x for x in satir if x["kume"] == "BG_SOZDE" and x.get("L") is not None]
    Bt = {"hepsi": _say(bg, "")}
    for gname in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        Bt[gname] = _say([x for x in bg if x["grup"] == gname], "")
    Bt["uzunluk_atanamayan"] = int(sum(1 for x in satir if x["kume"] == "BG_SOZDE" and x.get("L") is None))
    fis = {}
    for u in QK_U + ["U4m"]:
        a1 = A["LIB_YES"][u]["gecen"]; b1 = Bt["hepsi"][u]["gecen"]
        _, p = fisher_exact([[a1, len(ly) - a1], [b1, len(bg) - b1]], alternative="two-sided")
        fis[u] = {"lib_yes": f"{a1}/{len(ly)}", "bg": f"{b1}/{len(bg)}", "p": _f(p), "bonferroni_5_p": _f(min(1.0, 5 * p)) if u != "U4m" else None}
    a1 = A["LIB_YES"]["skor3"]; b1 = Bt["hepsi"]["skor3"]
    _, p = fisher_exact([[a1, len(ly) - a1], [b1, len(bg) - b1]], alternative="two-sided")
    fis["skor3"] = {"lib_yes": f"{a1}/{len(ly)}", "bg": f"{b1}/{len(bg)}", "p": _f(p)}
    Bt["fisher_LIB_YES_vs_BG"] = fis
    R["B"] = Bt
    # C
    lc = [x for x in satir if x["kume"] == "LIB_ONCESI"]
    R["C"] = {"giren_pencere": len(lc), "atlanan": len(ly) - len(lc), "say": _say(lc, ""),
              "ayni_pencere_bolge_say": _say([x for x in ly if any(y["win_id"] == x["win_id"] for y in lc)], "")}
    # D
    Dd: Dict[str, Any] = {}
    for ad, grp in [("LIB_YES", ly), ("LIB_NO", ln)] + [(f"LIB_YES_r2_{rv}", [x for x in ly if x["reader2"] == rv]) for rv in ("B", "R", "S", "X")]:
        Dd[ad] = {"n": len(grp), **{k: {"gecen": int(sum(1 for x in grp if x[f"Y_{k}"] is True)),
                                        "tanimsiz": int(sum(1 for x in grp if x[f"Y_{k}"] is None))} for k in QK_YAPI},
                  "hepsi": int(sum(1 for x in grp if x["Y_hepsi"])), "sinir": int(sum(1 for x in grp if x["Y_sinir"] is True))}
    ham = {}
    for k in ["pos120_v", "onceki_tepe_v", "yukseklik_v", "tr_oran_v", "dip_erken_v", "ikinci_yari_v", "son10_v", "yuvarlak_a", "yuvarlak_uc"]:
        x = np.array([v for v in (y[f"Y_{k}"] for y in ly) if v is not None], float)
        ham[k] = {"n": int(len(x)), "q25": _f(np.percentile(x, 25)) if len(x) else None, "medyan": _f(np.median(x)) if len(x) else None,
                  "q75": _f(np.percentile(x, 75)) if len(x) else None}
    Dd["LIB_YES_ham_dagilim"] = ham
    R["D"] = Dd
    # E
    def e_ozet(grp):
        at = [x for x in grp if x["B_durum"] == "ATESLEDI"]
        o = {"n": len(grp), "kisa": int(sum(1 for x in grp if x["B_durum"] == "KISA")), "atesledi": len(at),
             "iou_medyan": _f(np.median([x["B_iou"] for x in at])) if at else None,
             "bas_hata_medyan": _f(np.median([x["B_bas_hata"] for x in at])) if at else None,
             "recall_iou50": int(sum(1 for x in at if x["B_iou"] >= 0.5))}
        yok = [x for x in grp if x["B_durum"] == "YOK"]
        o["huni_ateslemeyen"] = {QK_HUNI[k]: int(sum(1 for x in yok if (x["B_derinlik"] or 0) >= k + 1)) for k in range(len(QK_HUNI))}
        o["huni_n"] = len(yok)
        return o
    E = {"LIB_YES": e_ozet(ly), "LIB_NO": e_ozet(ln)}
    for rv in ("B", "R", "S", "X"):
        E[f"LIB_YES_r2_{rv}"] = e_ozet([x for x in ly if x["reader2"] == rv])
    ly_g: Dict[str, List] = {}
    for x in ly:
        ly_g.setdefault(x["ssg"], []).append(x)
    E["LIB_YES_hisse_tekil"] = {"n_hisse": len(ly_g), "atesledi": int(sum(1 for g in ly_g.values() if any(x["B_durum"] == "ATESLEDI" for x in g))),
                                "recall_iou50": int(sum(1 for g in ly_g.values() if any(x.get("B_iou") is not None and x["B_iou"] >= 0.5 for x in g)))}
    bgall = [x for x in satir if x["kume"] == "BG_SOZDE"]
    def bg_ozet(grp):
        n_ = len(grp); k_ = sum(1 for x in grp if x["B_durum"] == "KISA"); a_ = sum(1 for x in grp if x["B_durum"] == "ATESLEDI")
        a20 = sum(1 for x in grp if x["B_son20_atesledi"])
        return {"n": n_, "kisa": k_, "atesledi": a_, "pay_hepsi": _f(a_ / n_) if n_ else None, "pay_kisa_haric": _f(a_ / (n_ - k_)) if n_ > k_ else None,
                "son20_atesledi": a20, "son20_pay": _f(a20 / n_) if n_ else None}
    E["BG"] = {"hepsi": bg_ozet(bgall), **{gname: bg_ozet([x for x in bgall if x["grup"] == gname]) for gname in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}}
    yokbg = [x for x in bgall if x["B_durum"] == "YOK"]
    E["BG"]["huni_ateslemeyen"] = {QK_HUNI[k]: int(sum(1 for x in yokbg if (x["B_derinlik"] or 0) >= k + 1)) for k in range(len(QK_HUNI))}
    E["BG"]["huni_n"] = len(yokbg)
    R["E"] = E
    R["F_not"] = "hisse başına tekil sayımlar A['LIB_YES_hisse_tekil'] ve E['LIB_YES_hisse_tekil'] içinde (grup içinde herhangi biri geçerse 1)"

    # yazım: SATIR (fiyat yok: yalnız oran / sayı / bar numarası)
    yasak_kol = [c for c in S.columns if c in ("o", "h", "l", "c", "v")]
    if yasak_kol:
        raise QKHata(f"satır dosyasında fiyat sütunu: {yasak_kol}")
    S.to_csv(QK_YOL["satir"], index=False)
    with open(QK_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1, default=_f)
    os.replace(QK_YOL["sonuc"] + ".gecici", QK_YOL["sonuc"])
    rapor_yaz(R)
    qklog.info("yazıldı: %s, %s, %s", QK_YOL["sonuc"], QK_YOL["rapor"], QK_YOL["satir"])
    return R


def rapor_yaz(R: Dict[str, Any]) -> None:
    A, B, C, D, E = R["A"], R["B"], R["C"], R["D"], R["E"]
    L = ["# COL_QWEN R1 — keşif ölçümü (eğitim paketi; saklı sınav açılmadı)", "",
         f"Paket sha {R['meta']['paket_sha'][:12]} · kod sha {R['meta']['kod_sha'][:12]} · ön kayıt commit {R['meta']['onkayit_commit'][:10]} "
         f"({R['meta']['onkayit_commit_zaman']}) · koşu {R['meta']['kos_zaman']}", "",
         f"Yalnız sayı; karar etiketi yok. Örneklem küçük (LIB_YES {A['LIB_YES']['n']}, LIB_NO {A['LIB_NO']['n']}: LIB_NO için yalnız sayı, "
         "oran yorumu yok). Hücreler: geçen / TANIMSIZ (TANIMSIZ = geçmedi sayılır).", ""]

    def tab(baslik, gruplar):
        L.extend([f"## {baslik}", "", "| grup | n | " + " | ".join(QK_U + ["U4m"]) + " | skor>=3 | skor 0/1/2/3/4/5 |",
                  "|---|---|" + "---|" * 6 + "---|---|"])
        for ad, o in gruplar:
            L.append(f"| {ad} | {o['n']} | " + " | ".join(f"{o[u]['gecen']} / {o[u]['tanimsiz']}" for u in QK_U + ["U4m"])
                     + f" | {o['skor3']} | " + "/".join(str(o['skor_dagilim'][str(i)]) for i in range(6)) + " |")
        L.append("")
    tab("A) Cemal'in bölgelerinde U1-U5 (geçen / TANIMSIZ)", [("LIB_YES", A["LIB_YES"]), ("LIB_NO", A["LIB_NO"])]
        + [(f"LIB_YES r2={rv}", A[f"LIB_YES_r2_{rv}"]) for rv in ("B", "R", "S", "X")])
    t = A["LIB_YES_hisse_tekil"]
    L += [f"Hisse başına tekil (LIB_YES, {t['n_hisse']} hisse): " + ", ".join(f"{u} {t[u]}" for u in QK_U + ["U4m"]) + f", skor>=3 {t['skor3']}", ""]
    tab("B) Arka plan sözde-bölgeleri (son n bar; n = karıştırılmış LIB_YES uzunlukları)",
        [("hepsi", B["hepsi"])] + [(g, B[g]) for g in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")])
    L += ["Fisher iki yanlı, LIB_YES vs arka plan (5 kapı; Bonferroni = p x 5; U4m bilgi):", "",
          "| kapı | LIB_YES | arka plan | p | p x 5 |", "|---|---|---|---|---|"]
    for u, o in B["fisher_LIB_YES_vs_BG"].items():
        L.append(f"| {u} | {o['lib_yes']} | {o['bg']} | {o['p']} | {o.get('bonferroni_5_p')} |")
    L.append("")
    tab(f"C) Aynı hissenin öncesi (aynı uzunluk, bitiş = bölge başı - 60; giren {C['giren_pencere']}, atlanan {C['atlanan']})",
        [("öncesi", C["say"]), ("aynı pencerelerin kendi bölgesi", C["ayni_pencere_bolge_say"])])
    L += ["## D) Bulucunun yapı kapıları Cemal'in kendi bölgesinde (geçen / TANIMSIZ)", "",
          "| grup | n | sınır | " + " | ".join(QK_YAPI) + " | hepsi |", "|---|---|---|" + "---|" * len(QK_YAPI) + "---|"]
    for ad in ["LIB_YES", "LIB_NO"] + [f"LIB_YES_r2_{rv}" for rv in ("B", "R", "S", "X")]:
        o = D[ad]
        L.append(f"| {ad} | {o['n']} | {o['sinir']} | " + " | ".join(f"{o[k]['gecen']} / {o[k]['tanimsiz']}" for k in QK_YAPI) + f" | {o['hepsi']} |")
    L += ["", "LIB_YES ham değer dağılımı (q25 / medyan / q75; eşik parantezde):", ""]
    esik = {"pos120_v": "<= 0,35", "onceki_tepe_v": ">= 2,0", "yukseklik_v": "<= 6", "tr_oran_v": "<= 0,70", "dip_erken_v": "<= 0,5",
            "ikinci_yari_v": ">= 0,95", "son10_v": "> 1,001", "yuvarlak_a": "> 0", "yuvarlak_uc": "> 0"}
    for k, o in D["LIB_YES_ham_dagilim"].items():
        L.append(f"- {k} ({esik[k]}): n {o['n']}, {o['q25']} / {o['medyan']} / {o['q75']}")
    L += ["", "## E) Bulucu (T = pencere sonu)", "", "| grup | n | KISA | ateşledi | IoU medyan | baş. hatası medyan | IoU>=0,5 |", "|---|---|---|---|---|---|---|"]
    for ad in ["LIB_YES", "LIB_NO"] + [f"LIB_YES_r2_{rv}" for rv in ("B", "R", "S", "X")]:
        o = E[ad]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {o['iou_medyan']} | {o['bas_hata_medyan']} | {o['recall_iou50']} |")
    t = E["LIB_YES_hisse_tekil"]
    L += ["", f"Hisse başına tekil (LIB_YES): {t['n_hisse']} hisse, ateşleyen {t['atesledi']}, IoU>=0,5 {t['recall_iou50']}", "",
          f"Huni (ateşlemeyen LIB_YES {E['LIB_YES']['huni_n']}; adıma kadar en az bir n'nin geçtiği pencere): "
          + ", ".join(f"{k} {v}" for k, v in E["LIB_YES"]["huni_ateslemeyen"].items()), "",
          "| arka plan | n | KISA | ateşledi | pay | pay (KISA hariç) | son 20 barda herhangi | pay |", "|---|---|---|---|---|---|---|---|"]
    for ad in ("hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        o = E["BG"][ad]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {o['pay_hepsi']} | {o['pay_kisa_haric']} | {o['son20_atesledi']} | {o['son20_pay']} |")
    L += ["", f"Huni (ateşlemeyen arka plan {E['BG']['huni_n']}): " + ", ".join(f"{k} {v}" for k, v in E["BG"]["huni_ateslemeyen"].items()), ""]
    if R["uyari"]:
        L += ["## Uyarılar", ""] + [f"- {u}" for u in R["uyari"]] + [""]
    with open(QK_YOL["rapor"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_qk(_once=_CK_ONCE_QK, _dosya="col_qwen_kesif.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_qk()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("ozsinama", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "ozsinama":
            S = ozsinama()
            print(json.dumps(S, ensure_ascii=False, indent=1, default=_f))
            print(f"ÖZ SINAMA GEÇTİ ({sum(1 for v in S.values() if v is True)} iddia)")
        else:
            kos()
        return 0
    except QKHata as ex:
        qklog.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
