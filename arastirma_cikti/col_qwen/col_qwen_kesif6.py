# -*- coding: utf-8 -*-
"""
col_qwen_kesif6 — Qwen'in 6. tur yanıtındaki (COL_QWEN_R6_YANIT.md) sayıların AYNI eğitim paketinde bağımsız yeniden üretimi ve iki yeni ölçünün
(örtüşme oranı = overlap, adım verimi = step_eff) betimlemesi (KEŞİF-6). HÜKÜM YOK: tek etiket 'sayı TUTTU / TUTMADI' (iş tanımı §3 toleransı)
ve §4 seçici tablosu için 'TANIM BELİRSİZ'. Qwen'in kodu yoktur; tanımlar metinden, belirsiz yerler ön kayıttaki okumalarla (Y1-Y13) yazılır.

Saklı sınav, COL_QWEN_BOLME.json ve kasadaki başka hiçbir dosya AÇILMAZ (yol kapısı _kapi). Ağ isteği yok. Hisse adı / gerçek tarih yalnız bellekte
gruplama için; çıktıya yalnız W.... kimliği yazılır (istisna: Cemal'in tarihli iki bölgesi B01 / B02, iş tanımı §4).

Komutlar:
  python col_qwen_kesif6.py test   yalnız yapay veri: overlap / step_eff elle hesaplanan değerleri verir; geçersiz bar; < 6 bar; IoU; koşu / orta n;
                                   sözde-bölge yeniden yazımı = col_qwen_kesif2.sozde_uzunluk (yapay WINDOWS).
  python col_qwen_kesif6.py kos    ön kapı (sha'lar + IZ_KARNE.ik_kontrol_kapisi) + ölçüm; COL_QWEN_R6_KESIF_SONUC.json ve COL_QWEN_R6_KESIF_RAPOR.md.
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
import subprocess
import sys
import zipfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_Q6 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

q6log = logging.getLogger("col.col_qwen_kesif6")
if not q6log.handlers:
    _h6 = logging.StreamHandler(sys.stderr)
    _h6.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif6: %(message)s", "%H:%M:%S"))
    q6log.addHandler(_h6)
    q6log.setLevel(logging.INFO)
    q6log.propagate = False


class Q6Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / şema / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q6_DIZIN = os.path.dirname(os.path.abspath(__file__))
Q6_KOK = os.path.abspath(os.path.join(Q6_DIZIN, "..", ".."))
Q6_YOL = {
    "paket": "/root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx",
    "anahtar": "/root/.kasa/ham/col_qwen/paket_anahtar.pkl",
    "vbist": "/tmp/veri/V_BIST.pkl",
    "bolgeler": os.path.join(Q6_DIZIN, "CEMAL_BOLGELER.json"),
    "onkayit": os.path.join(Q6_DIZIN, "COL_QWEN_R6_KESIF_ON_KAYIT.md"),
    "istanimi": os.path.join(Q6_DIZIN, "COL_QWEN_R6_IS_TANIMI.md"),
    "yanit": os.path.join(Q6_DIZIN, "COL_QWEN_R6_YANIT.md"),
    "sonuc": os.path.join(Q6_DIZIN, "COL_QWEN_R6_KESIF_SONUC.json"),
    "rapor": os.path.join(Q6_DIZIN, "COL_QWEN_R6_KESIF_RAPOR.md"),
}
Q6_SHA = {
    "paket": "e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2",
    "vbist": "bbd09faa33fc5d1350c72fdfd038962e8079f950b5ae6eddc19c1efa881b1f51",
    "bolgeler": "94e834ed6a46d3c6eb75af669010527586f5949e991c761692710d2540b6132a",
    "onkayit": "51fb8f606c29286679c7def04ba141918698c1e178be21f559697a8df742e67d",   # mühür (yazım 2026-12-05T14:00:00Z)
    "istanimi": "2bf814e33c7ceb6cb976fb73d21a8b24dc62c368a2f98dbade6d9b6ac269708d",
    "yanit": "d1249fb163afaa46edad64d0782777ba49ad7a7f9865af181ca67197bc1625e1",
}
Q6_ONKAYIT_ZAMAN = "2026-12-05T14:00:00Z"
Q6_YASAK = ("sinav", "bolme", "gt11", "colb", "/root/.kasa/ham/bk", "/root/.kasa/ham/col_b", "kasa.py", "gizli")
Q6_XZ = "data/bars.csv.xz"
Q6_SEMA = ["win_id", "bar", "o", "h", "l", "c", "v", "in_region", "ok"]
Q6_TOHUM = 20261203
Q6_P = {"min_bar": 6, "atr_n": 30, "atr_min": 10, "ref_n": 60, "ref_min": 20, "kucuk": 0.70, "once_min": 30, "ctx_kay": 60,
        "G1": 4.0, "G2": 0.40, "G3": 9.0, "kosu": 3,
        "S_hatr": 6.0, "S_small": 0.40, "S_ovl": 6.0, "ovl6": 6.0, "ovl9": 9.0, "iou": 0.5, "once_max": 250}
Q6_TOL = {"sayim": 1.0, "ortanca": 0.05, "oran": 0.01}
Q6_KORUNAN = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md",
              "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json", "arastirma_cikti/col_qwen/COL_QWEN_R6_IS_TANIMI.md",
              "arastirma_cikti/col_qwen/COL_QWEN_R6_YANIT.md"]


def _f(x):
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    try:
        x = float(x)
    except (TypeError, ValueError):
        return x
    return None if not math.isfinite(x) else round(x, 6)


def _kapi(yol: str) -> str:
    k = str(yol).lower()
    for y in Q6_YASAK:
        if y in k:
            raise Q6Hata(f"YASAK dosya açılmak istendi: {yol}")
    return yol


def _sha(yol: str) -> str:
    _kapi(yol)
    h = hashlib.sha256()
    with open(yol, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ================================================================ 1) ölçüler (tek pencere dizileri üzerinde)
def pencere(o, h, l, c, v, ok) -> Dict[str, Any]:
    """Pencere dizileri + Y1-O1 c_prev ve TR (geçersiz barda NaN)."""
    o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c))
    ok = np.asarray(ok, bool)
    n = len(c)
    cp = np.full(n, np.nan)
    son = np.nan
    for t in range(n):
        if ok[t]:
            cp[t] = son
            son = c[t]
    tr = np.full(n, np.nan)
    for t in range(n):
        if ok[t]:
            tr[t] = (h[t] - l[t]) if np.isnan(cp[t]) else (max(h[t], cp[t]) - min(l[t], cp[t]))
    return {"o": o, "h": h, "l": l, "c": c, "ok": ok, "cp": cp, "tr": tr, "n": n}


def _gec(P, s: int, e: int) -> np.ndarray:
    s = max(int(s), 0); e = min(int(e), P["n"] - 1)
    if e < s:
        return np.zeros(0, int)
    idx = np.arange(s, e + 1)
    return idx[P["ok"][idx]]


def overlap(P, s: int, e: int, okuma: str = "O1") -> Optional[float]:
    g = _gec(P, s, e)
    if len(g) < Q6_P["min_bar"]:
        return None
    h, l, c = P["h"][g], P["l"][g], P["c"][g]
    if okuma == "O1":
        tr = P["tr"][g]
    else:   # O2: c_prev yalnız bölge içinden (bölgenin ilk geçerli barı h - l)
        tr = np.r_[h[0] - l[0], np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1])]
    rng = h.max() - l.min()
    return float(tr.sum() / rng) if rng > 0 else None


def step_eff(P, s: int, e: int) -> Optional[float]:
    g = _gec(P, s, e)
    if len(g) < Q6_P["min_bar"]:
        return None
    cp, c, tr = P["cp"][g], P["c"][g], P["tr"][g]
    m = ~np.isnan(cp) & (tr > 0)
    if not m.any():
        return None
    return float(np.median(np.abs(c[m] - cp[m]) / tr[m]))


def atr30(P, s: int) -> Optional[float]:
    g = _gec(P, s - Q6_P["atr_n"], s - 1)
    if len(g) < Q6_P["atr_min"]:
        return None
    return float(P["tr"][g].mean())


def h_atr(P, s: int, e: int) -> Optional[float]:
    g = _gec(P, s, e)
    a = atr30(P, s)
    if len(g) < Q6_P["min_bar"] or a is None or a <= 0:
        return None
    return float((P["h"][g].max() - P["l"][g].min()) / a)


def small_ref60(P, s: int, e: int, okuma: str = "O1") -> Optional[float]:
    g = _gec(P, s, e)
    gr = _gec(P, s - Q6_P["ref_n"], s - 1)
    if len(g) < Q6_P["min_bar"]:
        return None
    if okuma == "O1":
        if len(gr) < Q6_P["ref_min"]:
            return None
        ref = float(np.median(P["h"][gr] - P["l"][gr]))
        return float(np.mean((P["h"][g] - P["l"][g]) <= Q6_P["kucuk"] * ref))
    # O2: mum boyu (h - l) / c_prev
    def boy(ix):
        cp = P["cp"][ix]; m = ~np.isnan(cp) & (cp > 0)
        return (P["h"][ix][m] - P["l"][ix][m]) / cp[m]
    br, bz = boy(gr), boy(g)
    if len(br) < Q6_P["ref_min"] or len(bz) < Q6_P["min_bar"]:
        return None
    return float(np.mean(bz <= Q6_P["kucuk"] * float(np.median(br))))


def olc(P, s: int, e: int) -> Dict[str, Any]:
    return {"ovl": overlap(P, s, e, "O1"), "ovl_O2": overlap(P, s, e, "O2"), "step": step_eff(P, s, e), "hatr": h_atr(P, s, e),
            "small": small_ref60(P, s, e, "O1"), "small_O2": small_ref60(P, s, e, "O2")}


def _ge(x, t):
    return x is not None and x >= t


def _le(x, t):
    return x is not None and x <= t


def kapi_G(M: Dict[str, Any]) -> bool:
    """§3 G1-G3 (TANIMSIZ = geçmedi)."""
    return _le(M["hatr"], Q6_P["G1"]) and _ge(M["small"], Q6_P["G2"]) and _ge(M["ovl"], Q6_P["G3"])


def kapi_S(M: Dict[str, Any]) -> bool:
    """§2 sabit bölge kapıları (h_atr <= 6, small_ref60 >= 0,40, overlap >= 6)."""
    return _le(M["hatr"], Q6_P["S_hatr"]) and _ge(M["small"], Q6_P["S_small"]) and _ge(M["ovl"], Q6_P["S_ovl"])


def iou(a: Tuple[int, int], b: Tuple[int, int]) -> float:
    k = max(0, min(a[1], b[1]) - max(a[0], b[0]) + 1)
    u = (a[1] - a[0] + 1) + (b[1] - b[0] + 1) - k
    return k / u if u > 0 else 0.0


def en_uzun_kosu(gec: Sequence[bool]) -> Tuple[int, int]:
    """(başlangıç indisi, uzunluk) — ardışık True'ların en uzun koşusu; eşitlikte ilk (en kısa uzunluklu)."""
    eniyi = (-1, 0); i = 0; n = len(gec)
    while i < n:
        if gec[i]:
            j = i
            while j + 1 < n and gec[j + 1]:
                j += 1
            if j - i + 1 > eniyi[1]:
                eniyi = (i, j - i + 1)
            i = j + 1
        else:
            i += 1
    return eniyi


def tara(P, T: int, uzunluklar: Sequence[int], kapi) -> Dict[str, Any]:
    """T'de biten Z = [T-n+1, T] için her n; geçen n listesi; en uzun / en kısa / koşu ortası."""
    gec = []
    for n in uzunluklar:
        s = T - int(n) + 1
        gec.append(bool(s >= 0 and kapi(olc(P, s, T))))
    ns = [int(n) for n, g in zip(uzunluklar, gec) if g]
    k0, k = en_uzun_kosu(gec)
    orta = int(uzunluklar[k0 + (k - 1) // 2]) if k >= Q6_P["kosu"] else None
    return {"herhangi": bool(ns), "en_uzun": max(ns) if ns else None, "en_kisa": min(ns) if ns else None, "kosu": k, "orta": orta}


# ================================================================ 2) istatistik
def auc(a, b) -> Optional[float]:
    a = np.asarray([x for x in a if x is not None], float); b = np.asarray([x for x in b if x is not None], float)
    if not len(a) or not len(b):
        return None
    gt = (a[:, None] > b[None, :]).sum(); eq = (a[:, None] == b[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(a) * len(b)))


def mw_p(a, b) -> Optional[float]:
    from scipy.stats import mannwhitneyu
    a = [x for x in a if x is not None]; b = [x for x in b if x is not None]
    if not a or not b:
        return None
    return float(mannwhitneyu(a, b, alternative="two-sided").pvalue)


def fisher_p(k1, n1, k2, n2) -> float:
    from scipy.stats import fisher_exact
    return float(fisher_exact([[k1, n1 - k1], [k2, n2 - k2]], alternative="two-sided")[1])


def _med(x) -> Optional[float]:
    x = [v for v in x if v is not None]
    return float(np.median(x)) if x else None


def yuzdelik(x, ref) -> Optional[float]:
    ref = np.asarray([v for v in ref if v is not None], float)
    if x is None or not len(ref):
        return None
    return float(100.0 * ((ref < x).sum() + 0.5 * (ref == x).sum()) / len(ref))


# ================================================================ 3) sözde-bölge (Y5) ve bağlam (Y6)
def sozde_O1(W: pd.DataFrame) -> Dict[str, Optional[int]]:
    """col_qwen_kesif2.sozde_uzunluk ile AYNI kural (bağımsız yeniden yazım)."""
    ly = [int(r.region_end - r.region_start + 1) for r in W.itertuples() if r.label == "LIB_YES"]
    rng = np.random.default_rng(Q6_TOHUM)
    kar = [ly[i] for i in rng.permutation(len(ly))]
    ptr = 0; out: Dict[str, Optional[int]] = {}
    for r in W.itertuples():
        if r.family == "LIBRARY":
            continue
        L = None
        for _ in range(len(kar)):
            cand = kar[ptr % len(kar)]; ptr += 1
            if int(r.n_bars) - cand >= Q6_P["once_min"]:
                L = cand; break
        out[r.win_id] = L
    return out


def sozde_O2(W: pd.DataFrame) -> Dict[str, Optional[int]]:
    ly = [int(r.region_end - r.region_start + 1) for r in W.itertuples() if r.label == "LIB_YES"]
    out: Dict[str, Optional[int]] = {}
    i = 0
    for r in W.itertuples():
        if r.family == "LIBRARY":
            continue
        L = None
        for d in range(len(ly)):
            cand = ly[(i + d) % len(ly)]
            if int(r.n_bars) - cand >= Q6_P["once_min"]:
                L = cand; break
        out[r.win_id] = L; i += 1
    return out


# ================================================================ 4) veri
def paket_yukle() -> Dict[str, Any]:
    yol = _kapi(Q6_YOL["paket"])
    sh = _sha(yol)
    if sh != Q6_SHA["paket"]:
        raise Q6Hata(f"paket sha tutmuyor: {sh}")
    with zipfile.ZipFile(yol) as z:
        bars = pd.read_csv(io.BytesIO(lzma.decompress(z.read(Q6_XZ))))
    if list(bars.columns) != Q6_SEMA:
        raise Q6Hata(f"bars şeması beklenmeyen: {list(bars.columns)}")
    W = pd.read_excel(yol, sheet_name="WINDOWS")
    with open(_kapi(Q6_YOL["anahtar"]), "rb") as fh:
        A = pickle.load(fh)["pencere"]
    kay = {w: (A[w].get("lib_key") or "")[:1] for w in W.win_id}          # K kitaplık, E göz seti, N değil, '' arka plan
    grup = {w: hash((A[w].get("market"), A[w].get("sembol"))) for w in W.win_id}   # yalnız bellekte; çıktıya yazılmaz
    del A
    PW: Dict[str, Dict[str, Any]] = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise Q6Hata(f"{w}: bar numaraları ardışık değil")
        PW[w] = pencere(g.o, g.h, g.l, g.c, g.v, g.ok.to_numpy() == 1)
        PW[w]["in_region"] = g.in_region.to_numpy()
    for r in W.itertuples():
        P = PW[r.win_id]
        if P["n"] != int(r.n_bars):
            raise Q6Hata(f"{r.win_id}: n_bars uyuşmuyor")
        ir = np.zeros(P["n"], int)
        if r.family == "LIBRARY":
            ir[int(r.region_start):int(r.region_end) + 1] = 1
            if int(r.region_end) != P["n"] - 1:
                raise Q6Hata(f"{r.win_id}: bölge pencere sonunda bitmiyor")
        if not (ir == P["in_region"]).all():
            raise Q6Hata(f"{r.win_id}: in_region bölge sütunlarıyla tutarsız")
    for w in W.win_id[W.family == "LIBRARY"]:
        lab = W.loc[W.win_id == w, "label"].iloc[0]
        if {"LIB_YES": ("K", "E"), "LIB_NO": ("N",)}[lab].count(kay[w]) != 1:
            raise Q6Hata(f"{w}: anahtar kaynağı etiketle uyuşmuyor")
    return {"bars": bars, "W": W, "PW": PW, "kay": kay, "grup": grup}


# ================================================================ 5) Cemal'in tarihli bölgeleri (B01 / B02)
def haftalik(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby(d.index.to_period("W-FRI"))
    w = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(), "Close": g.Close.last(), "Volume": g.Volume.sum()})
    w.index = pd.DatetimeIndex([p.end_time.normalize() for p in w.index])
    return w


def _b_olc(d: pd.DataFrame, ilk: str, son: str, uz1, uz2, bg) -> Dict[str, Any]:
    d = d.loc[:pd.Timestamp(son)]                                           # sonrası atılır (K2)
    i0 = int(np.searchsorted(d.index.values, np.datetime64(pd.Timestamp(ilk))))
    a = max(0, i0 - Q6_P["once_max"])
    d = d.iloc[a:]
    s = i0 - a; e = len(d) - 1
    ok = ((d.High > d.Low) & (d.Volume > 0)).to_numpy()
    P = pencere(d.Open, d.High, d.Low, d.Close, d.Volume, ok)
    M = olc(P, s, e)
    o: Dict[str, Any] = {"bolge_bar": e - s + 1, "once_bar": s, "gecersiz_bolge": int((~ok[s:e + 1]).sum())}
    o.update({k: _f(v) for k, v in M.items()})
    o["G1"] = _le(M["hatr"], Q6_P["G1"]); o["G2"] = _ge(M["small"], Q6_P["G2"]); o["G3"] = _ge(M["ovl"], Q6_P["G3"])
    o["S_kapilar"] = kapi_S(M)
    o["ovl_yuzdelik_bg"] = _f(yuzdelik(M["ovl"], bg["ovl"])); o["step_yuzdelik_bg"] = _f(yuzdelik(M["step"], bg["step"]))
    for ad, uz in (("dedektor_O1", uz1), ("dedektor_O2", uz2)):
        r = tara(P, e, uz, kapi_G)
        ates = r["kosu"] >= Q6_P["kosu"]
        o[ad] = {"ates": ates, "kosu": r["kosu"], "herhangi_G": r["herhangi"],
                 "secilen_bar": r["orta"], "iou": _f(iou((e - r["orta"] + 1, e), (s, e))) if ates else None}
    return o


def cemal_bolgeleri(uz1, uz2, bg) -> Dict[str, Any]:
    if _sha(Q6_YOL["bolgeler"]) != Q6_SHA["bolgeler"]:
        raise Q6Hata("CEMAL_BOLGELER.json sha değişmiş")
    with open(_kapi(Q6_YOL["bolgeler"]), encoding="utf-8") as fh:
        B = {b["kimlik"]: b for b in json.load(fh)["bolgeler"]}
    if _sha(Q6_YOL["vbist"]) != Q6_SHA["vbist"]:
        raise Q6Hata("V_BIST sha tutmuyor")
    with open(_kapi(Q6_YOL["vbist"]), "rb") as fh:
        V = pickle.load(fh)
    seri = {k: V[B[k]["hisse"]][["Open", "High", "Low", "Close", "Volume"]].copy() for k in ("B01", "B02")}
    del V
    out: Dict[str, Any] = {}
    for k, gorunum in (("B01", "1D"), ("B02", "1D"), ("B02", "1W")):
        b = B[k]; d = seri[k]
        if not (d.index.is_unique and d.index.is_monotonic_increasing):
            raise Q6Hata(f"{k}: indeks tekil / artan değil")
        d = d.loc[:pd.Timestamp(b["son_mum"])]
        ilk = b["ilk_mum"]
        if gorunum == "1W":
            d = haftalik(d)
            ilk = str((pd.Timestamp(ilk).to_period("W-FRI").end_time.normalize()).date())
        dog = []
        bk = haftalik(seri[k]) if (gorunum == "1W") else seri[k]
        if gorunum == b["periyot"]:
            for m in b["dogrulama"]:
                t = pd.Timestamp(m["tarih"])
                if t in bk.index:
                    r = bk.loc[t]
                    dog.append({"tarih": m["tarih"], "oran_OHLC": [_f(r.Open / m["o"]), _f(r.High / m["h"]), _f(r.Low / m["l"]), _f(r.Close / m["c"])]})
                else:
                    dog.append({"tarih": m["tarih"], "oran_OHLC": None, "not": "mum dosyada yok"})
        x = _b_olc(d, ilk, b["son_mum"], uz1, uz2, bg)
        x.update({"hisse": b["hisse"], "gorunum": gorunum, "ilk": ilk, "son": b["son_mum"], "dogrulama": dog})
        out[f"{k}_{gorunum}"] = x
    return out


# ================================================================ 6) ön kapı
def on_kapi() -> Dict[str, Any]:
    sys.path.insert(0, Q6_KOK)
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    for ad in ("onkayit", "istanimi", "yanit"):
        s = _sha(Q6_YOL[ad])
        if s != Q6_SHA[ad]:
            raise Q6Hata(f"{ad} sha değişmiş: {s}")
        Z[f"{ad}_sha"] = s
    IZ_KARNE.ik_kontrol_kapisi(Q6_YOL["onkayit"])
    Z["onkayit_mtime_utc"] = _dt.datetime.fromtimestamp(os.path.getmtime(Q6_YOL["onkayit"]), _dt.timezone.utc).isoformat()
    Z["onkayit_zaman"] = Q6_ONKAYIT_ZAMAN
    Z["kod_sha"] = _sha(os.path.abspath(__file__))
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    if Z["kos_zaman"] <= Q6_ONKAYIT_ZAMAN.replace("Z", "+00:00"):
        raise Q6Hata("koşu zamanı ön kayıttan önce")
    return Z


def korunan_degismedi() -> List[str]:
    try:
        o = subprocess.run(["git", "-C", Q6_KOK, "status", "--porcelain", "--"] + Q6_KORUNAN, capture_output=True, text=True, timeout=60)
        return [x for x in o.stdout.splitlines() if x.strip()]
    except (OSError, subprocess.SubprocessError) as ex:
        return [f"git denetimi koşmadı: {ex}"]


# ================================================================ 7) karşılaştırma
def _tut(iddia, bizim, tur) -> Optional[str]:
    if bizim is None:
        return "TUTMADI"
    return "TUTTU" if abs(float(bizim) - float(iddia)) <= Q6_TOL[tur] + 1e-9 else "TUTMADI"


def satir(T: List[Dict[str, Any]], no: str, kalem: str, iddia, bizim, tur: str, o2=None, not_: str = "") -> None:
    d = {"no": no, "kalem": kalem, "iddia": iddia, "bizim": _f(bizim), "tur": tur, "etiket": _tut(iddia, bizim, tur)}
    if o2 is not None:
        d["bizim_O2"] = _f(o2); d["O2_etiket"] = _tut(iddia, o2, tur)
    if not_:
        d["not"] = not_
    T.append(d)


# ================================================================ 8) koşu
def kos() -> Dict[str, Any]:
    Z = on_kapi()
    q6log.info("ön kapı geçti; paket yükleniyor")
    D = paket_yukle()
    W, PW, kay, grup = D["W"], D["PW"], D["kay"], D["grup"]
    LY = [r for r in W.itertuples() if r.label == "LIB_YES"]
    LN = [r for r in W.itertuples() if r.label == "LIB_NO"]
    BG = [r for r in W.itertuples() if r.family == "BACKGROUND"]
    lib = [r for r in W.itertuples() if r.family == "LIBRARY"]
    uz1 = sorted({int(r.region_end - r.region_start + 1) for r in lib})
    uz2 = list(range(8, 129, 4))
    R: Dict[str, Any] = {"meta": Z, "uzunluk_O1": uz1, "uzunluk_O2": uz2}

    # --- bölge ölçüleri
    def bolge(r):
        return olc(PW[r.win_id], int(r.region_start), int(r.region_end))
    MY = {r.win_id: bolge(r) for r in LY}
    MN = {r.win_id: bolge(r) for r in LN}
    SZ = {"O1": sozde_O1(W), "O2": sozde_O2(W)}
    MB: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for ok_, sz in SZ.items():
        MB[ok_] = {}
        for r in BG:
            L = sz[r.win_id]
            if L is None:
                continue
            n = int(r.n_bars)
            MB[ok_][r.win_id] = olc(PW[r.win_id], n - L, n - 1)
    CT: Dict[str, Dict[str, Dict[str, Any]]] = {"O1": {}, "O2": {}}
    for r in LY:
        rs, re_ = int(r.region_start), int(r.region_end); L = re_ - rs + 1
        for ok_, (a, b) in (("O1", (rs - Q6_P["ctx_kay"], re_ - Q6_P["ctx_kay"])), ("O2", (rs - Q6_P["ctx_kay"] - L, rs - Q6_P["ctx_kay"] - 1))):
            if a >= 0 and MY[r.win_id]["ovl"] is not None:
                CT[ok_][r.win_id] = olc(PW[r.win_id], a, b)

    def vals(M, k):
        return [m[k] for m in M.values() if m[k] is not None]
    y_ovl = vals(MY, "ovl"); y_step = vals(MY, "step")
    b_ovl = {k: vals(MB[k], "ovl") for k in MB}; b_step = {k: vals(MB[k], "step") for k in MB}
    c_ovl = {k: vals(CT[k], "ovl") for k in CT}
    T: List[Dict[str, Any]] = []

    # --- 1 dosya sağlaması
    y_tan = [w for w, m in MY.items() if m["ovl"] is not None]
    satir(T, "1a", "bar sayısı", 104165, len(D["bars"]), "sayim")
    satir(T, "1b", "pencere", 444, len(W), "sayim")
    satir(T, "1c", "kitaplık", 44, len(lib), "sayim")
    satir(T, "1d", "arka plan", 400, len(BG), "sayim")
    satir(T, "1e", "LIB_YES", 37, len(LY), "sayim")
    satir(T, "1f", "LIB_NO", 7, len(LN), "sayim")
    satir(T, "1g", "LIB_YES ölçülen (>= 6 geçerli bar)", 36, len(y_tan), "sayim",
          not_="dışarıda kalan: " + ", ".join(w for w, m in MY.items() if m["ovl"] is None))
    satir(T, "1h", "LIB_YES ölçülen 36'da farklı hisse grubu", 25, len({grup[w] for w in y_tan}), "sayim")

    # --- 2 §1
    satir(T, "2a", "LIB_YES overlap ortanca", 6.73, _med(y_ovl), "ortanca",
          o2=_med(vals(MY, "ovl_O2")), not_="O2 = c_prev yalnız bölge içinden (Y1)")
    satir(T, "2b", "LIB_YES overlap n", 36, len(y_ovl), "sayim")
    satir(T, "2c", "LIB_YES overlap >= 6", 26, sum(x >= 6 for x in y_ovl), "sayim")
    satir(T, "2d", "önceki bağlam overlap ortanca", 5.24, _med(c_ovl["O1"]), "ortanca", o2=_med(c_ovl["O2"]), not_="Y6 O1 [rs-60, re-60]; O2 [rs-60-L, rs-61]")
    satir(T, "2e", "önceki bağlam n", 34, len(c_ovl["O1"]), "sayim", o2=len(c_ovl["O2"]))
    satir(T, "2f", "önceki bağlam >= 6", 11, sum(x >= 6 for x in c_ovl["O1"]), "sayim", o2=sum(x >= 6 for x in c_ovl["O2"]))
    satir(T, "2g", "arka plan overlap ortanca", 5.27, _med(b_ovl["O1"]), "ortanca", o2=_med(b_ovl["O2"]), not_="Y5 O1 sözde-bölge (R1-R5 kuralı); O2 sırayla")
    satir(T, "2h", "arka plan n", 389, len(b_ovl["O1"]), "sayim", o2=len(b_ovl["O2"]))
    satir(T, "2i", "arka plan >= 6", 145, sum(x >= 6 for x in b_ovl["O1"]), "sayim", o2=sum(x >= 6 for x in b_ovl["O2"]))
    satir(T, "2j", "arka plan >= 6 payı", 0.373, np.mean([x >= 6 for x in b_ovl["O1"]]), "oran", o2=np.mean([x >= 6 for x in b_ovl["O2"]]))
    satir(T, "2k", "AUC overlap (LIB_YES vs arka plan)", 0.685, auc(y_ovl, b_ovl["O1"]), "oran", o2=auc(y_ovl, b_ovl["O2"]))
    satir(T, "2l", "LIB_YES step_eff ortanca", 0.403, _med(y_step), "ortanca")
    satir(T, "2m", "arka plan step_eff ortanca", 0.448, _med(b_step["O1"]), "ortanca", o2=_med(b_step["O2"]))
    satir(T, "2n", "AUC step_eff", 0.360, auc(y_step, b_step["O1"]), "oran", o2=auc(y_step, b_step["O2"]))
    from scipy.stats import wilcoxon
    ep = [(MY[w]["ovl"], CT["O1"][w]["ovl"]) for w in CT["O1"] if CT["O1"][w]["ovl"] is not None]
    R["p_bilgi"] = {"Y_vs_baglam_MW_iddia_0.0012": _f(mw_p(y_ovl, c_ovl["O1"])),
                    "Y_vs_baglam_wilcoxon_esli": _f(float(wilcoxon([a for a, _ in ep], [b for _, b in ep]).pvalue)) if len(ep) > 5 else None,
                    "Y_vs_bg_MW_iddia_0.00024": _f(mw_p(y_ovl, b_ovl["O1"])), "step_MW_iddia_0.0056": _f(mw_p(y_step, b_step["O1"]))}

    # --- 3 §2 sabit bölge + tarayıcı
    y_S = sum(kapi_S(m) for m in MY.values()); n_S = sum(not kapi_S(m) for m in MN.values())
    bS = {k: sum(kapi_S(m) for m in MB[k].values()) for k in MB}
    satir(T, "3a", "§2 kapılar LIB_YES geçen", 15, y_S, "sayim")
    satir(T, "3b", "§2 kapılar LIB_NO reddedilen", 4, n_S, "sayim")
    satir(T, "3c", "§2 kapılar arka plan geçen (/389)", 16, bS["O1"], "sayim", o2=bS["O2"])
    satir(T, "3d", "§2 kapılar arka plan payı", 0.041, bS["O1"] / max(len(MB["O1"]), 1), "oran", o2=bS["O2"] / max(len(MB["O2"]), 1))
    tS = {}
    for ok_, uz in (("O1", uz1), ("O2", uz2)):
        tS[ok_] = sum(tara(PW[r.win_id], int(r.n_bars) - 1, uz, kapi_S)["herhangi"] for r in BG)
    satir(T, "3e", "§2 kapılar tarayıcı, arka plan ateş (/400)", 123, tS["O1"], "sayim", o2=tS["O2"], not_="Y7 O1 31 kitaplık uzunluğu; O2 8..128 adım 4")
    satir(T, "3f", "§2 tarayıcı arka plan payı", 0.308, tS["O1"] / 400, "oran", o2=tS["O2"] / 400)

    # --- 4 §3 dedektör
    DT: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for ok_, uz in (("O1", uz1), ("O2", uz2)):
        DT[ok_] = {}
        for r in W.itertuples():
            P = PW[r.win_id]; T_ = int(r.n_bars) - 1
            x = tara(P, T_, uz, kapi_G)
            x["ates"] = x["kosu"] >= Q6_P["kosu"]
            if x["ates"] and r.family == "LIBRARY":
                x["iou"] = iou((T_ - x["orta"] + 1, T_), (int(r.region_start), int(r.region_end)))
            DT[ok_][r.win_id] = x
    ates = {k: [r.win_id for r in LY if DT[k][r.win_id]["ates"]] for k in DT}
    ious = {k: [DT[k][w]["iou"] for w in ates[k]] for k in DT}
    satir(T, "4a", "dedektör LIB_YES ateş (/37)", 8, len(ates["O1"]), "sayim", o2=len(ates["O2"]))
    qwen_ids = ["W0098", "W0181", "W0209", "W0215", "W0318", "W0345", "W0355", "W0394"]
    ortak = sorted(set(qwen_ids) & set(ates["O1"]))
    satir(T, "4b", "ateşleyen kimlikler Qwen'in 8'iyle ortak", 8, len(ortak), "sayim", o2=len(set(qwen_ids) & set(ates["O2"])),
          not_=f"bizim O1: {', '.join(ates['O1']) or '-'}; O2: {', '.join(ates['O2']) or '-'}")
    satir(T, "4c", "IoU >= 0,5 (ateşleyenlerde)", 8, sum(x >= Q6_P["iou"] for x in ious["O1"]), "sayim", o2=sum(x >= Q6_P["iou"] for x in ious["O2"]))
    satir(T, "4d", "ortanca IoU (ateşleyenlerde)", 0.69, _med(ious["O1"]), "ortanca", o2=_med(ious["O2"]))
    satir(T, "4e", "dedektör LIB_NO ateş (/7)", 1, sum(DT["O1"][r.win_id]["ates"] for r in LN), "sayim", o2=sum(DT["O2"][r.win_id]["ates"] for r in LN))
    Bonly = [r for r in LY if r.reader2_view == "B"]
    satir(T, "4f", "B-only ateş (/23)", 6, sum(DT["O1"][r.win_id]["ates"] for r in Bonly), "sayim", o2=sum(DT["O2"][r.win_id]["ates"] for r in Bonly),
          not_=f"B-only n = {len(Bonly)}")
    bgA = {k: sum(DT[k][r.win_id]["ates"] for r in BG) for k in DT}
    satir(T, "4g", "dedektör arka plan ateş (/400)", 17, bgA["O1"], "sayim", o2=bgA["O2"])
    satir(T, "4h", "dedektör arka plan payı", 0.042, bgA["O1"] / 400, "oran", o2=bgA["O2"] / 400)

    # --- 5 §4 seçici (TANIM BELİRSİZ; bilgi)
    SEC: Dict[str, Any] = {}
    for sk, kapi in (("S1_par2_kapilari", kapi_S), ("S2_G1_G3", kapi_G)):
        SEC[sk] = {}
        sc = {r.win_id: tara(PW[r.win_id], int(r.n_bars) - 1, uz1, kapi) for r in LY}
        for sec in ("en_uzun", "en_kisa", "orta"):
            io_, se = [], []
            for r in LY:
                n = sc[r.win_id][sec]
                if n is None:
                    continue
                T_ = int(r.n_bars) - 1
                io_.append(iou((T_ - n + 1, T_), (int(r.region_start), int(r.region_end))))
                se.append((T_ - n + 1) - int(r.region_start))
            SEC[sk][sec] = {"secim_var": len(io_), "iou_ge_05": sum(x >= 0.5 for x in io_), "ortanca_iou": _f(_med(io_)),
                            "ortanca_baslangic_hatasi": _f(_med(se))}
    R["par4_secici"] = {"etiket": "TANIM BELİRSİZ", "iddia": {"en_uzun": [16, 0.58, -25], "en_kisa": [21, 0.74, 6], "orta": [17, 0.87, -3]}, "okumalar": SEC}

    # --- 6 §5
    y9 = sum(x >= 9 for x in y_ovl); b9 = sum(x >= 9 for x in b_ovl["O1"])
    satir(T, "6a", "overlap >= 9 LIB_YES (/36)", 6, y9, "sayim")
    satir(T, "6b", "overlap >= 9 arka plan payı", 0.113, b9 / max(len(b_ovl["O1"]), 1), "oran", o2=sum(x >= 9 for x in b_ovl["O2"]) / max(len(b_ovl["O2"]), 1))
    R["p_bilgi"]["ovl9_fisher_iddia_0.41"] = _f(fisher_p(y9, len(y_ovl), b9, len(b_ovl["O1"])))
    R["tablo"] = T

    # --- EK BETİMLEME
    E: Dict[str, Any] = {}
    # E1 kaynak
    for kk, ad in (("K", "kitaplik_12"), ("E", "goz_25")):
        ws = [r.win_id for r in LY if kay[r.win_id] == kk]
        E.setdefault("E1", {})[ad] = {
            "n": len(ws), "olculen": sum(MY[w]["ovl"] is not None for w in ws),
            "ovl_ortanca": _f(_med([MY[w]["ovl"] for w in ws])), "ovl_ge6": sum(_ge(MY[w]["ovl"], 6) for w in ws),
            "step_ortanca": _f(_med([MY[w]["step"] for w in ws])),
            "ovl_auc_bg": _f(auc([MY[w]["ovl"] for w in ws], b_ovl["O1"])), "step_auc_bg": _f(auc([MY[w]["step"] for w in ws], b_step["O1"])),
            "dedektor_ates_O1": sum(DT["O1"][w]["ates"] for w in ws), "dedektor_ates_O2": sum(DT["O2"][w]["ates"] for w in ws),
            "par2_kapilar_gecen": sum(kapi_S(MY[w]) for w in ws),
            "G1": sum(_le(MY[w]["hatr"], Q6_P["G1"]) for w in ws), "G2": sum(_ge(MY[w]["small"], Q6_P["G2"]) for w in ws),
            "G3": sum(_ge(MY[w]["ovl"], Q6_P["G3"]) for w in ws), "G1G2G3_sabit_bolge": sum(kapi_G(MY[w]) for w in ws),
            "farkli_hisse": len({grup[w] for w in ws}),
            "ates_kimlik_O1": [w for w in ws if DT["O1"][w]["ates"]]}
    # E2 hisse grubu
    E2 = {}
    for k in ("ovl", "step"):
        gy: Dict[int, List[float]] = {}
        for w, m in MY.items():
            if m[k] is not None:
                gy.setdefault(grup[w], []).append(m[k])
        gb: Dict[int, List[float]] = {}
        for w, m in MB["O1"].items():
            if m[k] is not None:
                gb.setdefault(grup[w], []).append(m[k])
        ym = [float(np.median(v)) for v in gy.values()]; bm = [float(np.median(v)) for v in gb.values()]
        bv = vals(MB["O1"], k)
        E2[k] = {"ly_grup_n": len(ym), "ly_grup_ortanca": _f(_med(ym)), "bg_ortanca_389": _f(_med(bv)), "auc_vs_bg389": _f(auc(ym, bv)),
                 "p_vs_bg389": _f(mw_p(ym, bv)), "bg_grup_n": len(bm), "bg_grup_ortanca": _f(_med(bm)), "auc_vs_bg_grup": _f(auc(ym, bm)),
                 "p_vs_bg_grup": _f(mw_p(ym, bm)), "ly_ham_auc_vs_bg389": _f(auc(vals(MY, k), bv))}
    E["E2"] = E2
    # E3 uzunluk
    blen = {w: SZ["O1"][w] for w in MB["O1"] if MB["O1"][w]["ovl"] is not None}
    ylen = {w: int(W.loc[W.win_id == w, "region_end"].iloc[0] - W.loc[W.win_id == w, "region_start"].iloc[0] + 1) for w in MY if MY[w]["ovl"] is not None}
    q1, q2 = np.quantile(list(blen.values()), [1 / 3, 2 / 3])
    E3: Dict[str, Any] = {"sinirlar": [_f(q1), _f(q2)], "dilim": {}}
    from scipy.stats import spearmanr
    for k in ("ovl", "step"):
        E3[f"spearman_bg_{k}_uzunluk"] = _f(float(spearmanr([blen[w] for w in blen], [MB["O1"][w][k] for w in blen]).correlation))
        E3[f"spearman_ly_{k}_uzunluk"] = _f(float(spearmanr([ylen[w] for w in ylen], [MY[w][k] for w in ylen]).correlation))
    for ad, lo, hi in (("kisa", -1, q1), ("orta", q1, q2), ("uzun", q2, 1e9)):
        bw = [w for w in blen if lo < blen[w] <= hi]; yw = [w for w in ylen if lo < ylen[w] <= hi]
        d = {"aralik": [_f(lo if lo >= 0 else 0), _f(hi if hi < 1e8 else None)], "bg_n": len(bw), "ly_n": len(yw)}
        for k in ("ovl", "step"):
            bv_ = [MB["O1"][w][k] for w in bw]; yv_ = [MY[w][k] for w in yw]
            d[f"bg_{k}_ortanca"] = _f(_med(bv_)); d[f"ly_{k}_ortanca"] = _f(_med(yv_)); d[f"{k}_auc"] = _f(auc(yv_, bv_))
        E3["dilim"][ad] = d
    for k in ("ovl", "step"):
        fark = []
        for w, L in ylen.items():
            ref = [MB["O1"][b][k] for b in blen if blen[b] == L and MB["O1"][b][k] is not None]
            if ref and MY[w][k] is not None:
                fark.append(MY[w][k] - float(np.median(ref)))
        E3[f"uzunluk_esli_{k}"] = {"n": len(fark), "fark_ortanca": _f(_med(fark)), "pozitif_pay": _f(np.mean([x > 0 for x in fark]) if fark else None)}
    E["E3"] = E3
    # E4 Cemal'in tarihli bölgeleri
    try:
        E["E4"] = cemal_bolgeleri(uz1, uz2, {"ovl": b_ovl["O1"], "step": b_step["O1"]})
    except (Q6Hata, KeyError, OSError, ValueError) as ex:
        q6log.error("E4 ölçülemedi: %s", ex)
        E["E4"] = {"hata": str(ex)}
    R["ek"] = E

    # --- öz denetim: iki hücre saf döngüyle (K11) + >= 3 pencerede elle
    def saf_ovl(P, s, e):
        idx = [t for t in range(s, e + 1) if P["ok"][t]]
        if len(idx) < 6:
            return None
        top = 0.0
        for t in idx:
            pr = [u for u in range(0, t) if P["ok"][u]]
            if pr:
                cp = P["c"][pr[-1]]; top += max(P["h"][t], cp) - min(P["l"][t], cp)
            else:
                top += P["h"][t] - P["l"][t]
        return top / (max(P["h"][t] for t in idx) - min(P["l"][t] for t in idx))
    sy = [saf_ovl(PW[r.win_id], int(r.region_start), int(r.region_end)) for r in LY]
    sb = [saf_ovl(PW[r.win_id], int(r.n_bars) - SZ["O1"][r.win_id], int(r.n_bars) - 1) for r in BG if SZ["O1"][r.win_id] is not None]
    sb = [x for x in sb if x is not None]
    R["oz_denetim"] = {"ly_ovl_ortanca_saf": _f(_med(sy)), "ly_ovl_ortanca": _f(_med(y_ovl)),
                       "bg_ge6_pay_saf": _f(np.mean([x >= 6 for x in sb])), "bg_ge6_pay": _f(np.mean([x >= 6 for x in b_ovl["O1"]])),
                       "esit": bool(abs((_med(sy) or 0) - (_med(y_ovl) or 0)) < 1e-9 and abs(np.mean([x >= 6 for x in sb]) - np.mean([x >= 6 for x in b_ovl["O1"]])) < 1e-12),
                       "elle_uc_pencere": {r.win_id: {"ovl": _f(MY[r.win_id]["ovl"]), "saf": _f(saf_ovl(PW[r.win_id], int(r.region_start), int(r.region_end)))} for r in LY[:3]}}
    try:   # sözde-bölge yeniden yazımı = col_qwen_kesif2.sozde_uzunluk (içe aktarılır, değiştirilmez)
        sys.path.insert(0, Q6_DIZIN)
        import col_qwen_kesif2 as K2
        R["oz_denetim"]["sozde_O1_esit_kesif2"] = bool(K2.sozde_uzunluk(W) == SZ["O1"])
    except Exception as ex:   # noqa: BLE001  (bilgi satırı; yazılır)
        R["oz_denetim"]["sozde_O1_esit_kesif2"] = f"denetlenemedi: {ex}"
    R["oz_denetim"]["sozde_O1_bos"] = sum(v is None for v in SZ["O1"].values())
    R["oz_denetim"]["sozde_O1_L5"] = sum(v == 5 for v in SZ["O1"].values())
    R["korunan_dosya_degisikligi"] = korunan_degismedi()
    R["ozet"] = {"TUTTU": sum(t["etiket"] == "TUTTU" for t in T), "TUTMADI": sum(t["etiket"] == "TUTMADI" for t in T), "toplam": len(T)}
    _kimlik_tara(R)
    with open(Q6_YOL["sonuc"], "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1, default=_f)
    rapor_yaz(R)
    q6log.info("bitti: %s", R["ozet"])
    return R


def _kimlik_tara(R: Dict[str, Any]) -> None:
    """Çıktıda gerçek tarih kalıbı yalnız E4 (B01 / B02) içinde olabilir; başka yerde varsa DUR."""
    import re
    kopya = dict(R); kopya.pop("ek", None); kopya.pop("meta", None)
    m = re.search(r"\b(19|20)\d\d-\d\d-\d\d\b", json.dumps(kopya, default=_f))
    if m:
        raise Q6Hata(f"çıktıda tarih kalıbı: {m.group(0)}")


# ================================================================ 9) rapor
def rapor_yaz(R: Dict[str, Any]) -> None:
    L = ["# COL_QWEN R6 KEŞİF-6 RAPORU — Qwen 6. tur sayılarının yeniden üretimi (yalnız eğitim paketi)", "",
         f"Ön kayıt: COL_QWEN_R6_KESIF_ON_KAYIT.md sha256 `{R['meta']['onkayit_sha']}` (yazım {R['meta']['onkayit_zaman']}); koşu {R['meta']['kos_zaman']}; "
         f"kod sha256 `{R['meta']['kod_sha']}`.", "Okuma: hüküm yok; yalnız 'sayı TUTTU / TUTMADI' (tolerans: sayım ± 1, ortanca ± 0,05, oran / AUC ± 0,01). "
         "Etiket ANA okuma (O1) ile; O2 bilgi.", "",
         f"Özet: {R['ozet']['TUTTU']} TUTTU / {R['ozet']['TUTMADI']} TUTMADI ({R['ozet']['toplam']} satır); §4 seçici tablosu TANIM BELİRSİZ.", "",
         "| no | kalem | iddia (Qwen) | bizim (O1) | etiket | bizim O2 | O2 etiket | not |", "|---|---|---|---|---|---|---|---|"]
    for t in R["tablo"]:
        L.append(f"| {t['no']} | {t['kalem']} | {t['iddia']} | {t['bizim']} | {t['etiket']} | {t.get('bizim_O2', '-')} | {t.get('O2_etiket', '-')} | {t.get('not', '')} |")
    L += ["", "p değerleri (bilgi; iddia yanında): " + "; ".join(f"{k} = {v}" for k, v in R["p_bilgi"].items()), "",
          "## §4 seçici tablosu: TANIM BELİRSİZ (bilgi olarak iki okuma; Y7-O1 uzunlukları; IoU >= 0,5 sayısı / 37)", "",
          "| okuma | seçici | seçim yapılan | IoU >= 0,5 | ortanca IoU | ortanca başlangıç hatası (bar) | Qwen (IoU>=0,5 / ortanca / hata) |", "|---|---|---|---|---|---|---|"]
    for sk, d in R["par4_secici"]["okumalar"].items():
        for sec, x in d.items():
            L.append(f"| {sk} | {sec} | {x['secim_var']} | {x['iou_ge_05']} | {x['ortanca_iou']} | {x['ortanca_baslangic_hatasi']} | {R['par4_secici']['iddia'][sec]} |")
    E = R["ek"]
    L += ["", "## EK BETİMLEME (hüküm yok)", "", "### E1 kaynak ayrımı (kitaplık 12 = Cemal'in kendi çizdiği; göz 25 = 18 Eylül göz setinden onayladıkları; örneklem küçük)", "",
          "| grup | n | ölçülen | overlap ortanca | overlap >= 6 | step_eff ortanca | overlap AUC (bg) | step AUC (bg) | dedektör O1 | dedektör O2 | §2 kapılar | G1 | G2 | G3 | G1-G3 sabit bölge | farklı hisse |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, x in E["E1"].items():
        L.append(f"| {g} | {x['n']} | {x['olculen']} | {x['ovl_ortanca']} | {x['ovl_ge6']} | {x['step_ortanca']} | {x['ovl_auc_bg']} | {x['step_auc_bg']} | "
                 f"{x['dedektor_ates_O1']} | {x['dedektor_ates_O2']} | {x['par2_kapilar_gecen']} | {x['G1']} | {x['G2']} | {x['G3']} | {x['G1G2G3_sabit_bolge']} | {x['farkli_hisse']} |")
    L += ["", "### E2 hisse grubu düzeltmesi (LIB_YES grup başına ortanca)", "", "| ölçü | LIB_YES grup n | grup ortancası | bg 389 ortanca | AUC (grup vs bg 389) | p | bg grup n | bg grup ortanca | AUC (grup vs bg grup) | p | ham AUC |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, x in E["E2"].items():
        L.append(f"| {k} | {x['ly_grup_n']} | {x['ly_grup_ortanca']} | {x['bg_ortanca_389']} | {x['auc_vs_bg389']} | {x['p_vs_bg389']} | {x['bg_grup_n']} | {x['bg_grup_ortanca']} | {x['auc_vs_bg_grup']} | {x['p_vs_bg_grup']} | {x['ly_ham_auc_vs_bg389']} |")
    e3 = E["E3"]
    L += ["", f"### E3 uzunluk etkisi (arka plan sözde-bölge uzunluğu üçte birlik sınırları {e3['sinirlar']})", "",
          f"Spearman (arka plan): overlap-uzunluk {e3['spearman_bg_ovl_uzunluk']}, step-uzunluk {e3['spearman_bg_step_uzunluk']}; (LIB_YES): overlap-uzunluk {e3['spearman_ly_ovl_uzunluk']}, step-uzunluk {e3['spearman_ly_step_uzunluk']}.", "",
          "| dilim | aralık | bg n | LIB_YES n | bg overlap | LIB_YES overlap | overlap AUC | bg step | LIB_YES step | step AUC |", "|---|---|---|---|---|---|---|---|---|---|"]
    for ad, d in e3["dilim"].items():
        L.append(f"| {ad} | {d['aralik']} | {d['bg_n']} | {d['ly_n']} | {d['bg_ovl_ortanca']} | {d['ly_ovl_ortanca']} | {d['ovl_auc']} | {d['bg_step_ortanca']} | {d['ly_step_ortanca']} | {d['step_auc']} |")
    L += ["", f"Uzunluk eşli fark (LIB_YES - aynı uzunluktaki arka plan ortancası): overlap {e3['uzunluk_esli_ovl']}; step_eff {e3['uzunluk_esli_step']}.", "",
          "### E4 Cemal'in tarihli iki bölgesi (V_BIST günlük; seri bölge sonunda kesik)", ""]
    if "hata" in E["E4"]:
        L.append(f"ÖLÇÜLEMEDİ: {E['E4']['hata']}")
    else:
        L += ["| bölge | görünüm | bar | önce | overlap | overlap yüzdelik (bg) | step_eff | step yüzdelik (bg) | h_atr | small_ref60 | G1 | G2 | G3 | §2 kapılar | dedektör O1 (koşu, IoU) | dedektör O2 (koşu, IoU) | doğrulama oranları |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, x in E["E4"].items():
            d1, d2 = x["dedektor_O1"], x["dedektor_O2"]
            L.append(f"| {k} {x['hisse']} {x['ilk']}..{x['son']} | {x['gorunum']} | {x['bolge_bar']} | {x['once_bar']} | {x['ovl']} | {x['ovl_yuzdelik_bg']} | {x['step']} | {x['step_yuzdelik_bg']} | "
                     f"{x['hatr']} | {x['small']} | {x['G1']} | {x['G2']} | {x['G3']} | {x['S_kapilar']} | {d1['ates']} ({d1['kosu']}, {d1['iou']}) | {d2['ates']} ({d2['kosu']}, {d2['iou']}) | "
                     f"{[m.get('oran_OHLC') for m in x['dogrulama']] or '-'} |")
    L += ["", "## Öz denetim", "", f"- {R['oz_denetim']}", f"- korunan dosya değişikliği (git status): {R['korunan_dosya_degisikligi'] or 'yok'}", ""]
    with open(Q6_YOL["rapor"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ================================================================ 10) öz sınama (yalnız yapay veri)
def test() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, kosul):
        S[ad] = bool(kosul)
        if not kosul:
            raise Q6Hata(f"öz sınama tutmadı: {ad}")
    h = [11, 12, 11, 12, 11, 12]; l = [9, 10, 9, 10, 9, 10]; c = [10, 11, 10, 11, 10, 11]
    P = pencere(c, h, l, c, [1] * 6, [True] * 6)
    iddia("TR elle 2,2,2,2,2,2", np.allclose(P["tr"], 2.0))
    iddia("overlap = 12 / 3 = 4,0", abs(overlap(P, 0, 5) - 4.0) < 1e-12)
    iddia("step_eff = 0,5", abs(step_eff(P, 0, 5) - 0.5) < 1e-12)
    iddia("< 6 geçerli bar TANIMSIZ", overlap(P, 0, 4) is None)
    P2 = pencere([9.5, 13.5], [10, 14], [9, 13], [9.5, 13.5], [1, 1], [True, True])
    iddia("c_prev dışarıda: TR2 = 14 - 9,5 = 4,5", abs(P2["tr"][1] - 4.5) < 1e-12)
    P3 = pencere([10, 50, 11], [11, 60, 12], [9, 40, 10], [10, 50, 11], [1, 0, 1], [True, False, True])
    iddia("geçersiz bar atlanır: c_prev = 10, TR = 12 - 10 = 2", abs(P3["tr"][2] - 2.0) < 1e-12 and np.isnan(P3["tr"][1]))
    # O2: c_prev bölge içinden — bölge [1,6] ilk barı h-l
    h7 = [20] + h; l7 = [5] + l; c7 = [5] + c
    P7 = pencere(c7, h7, l7, c7, [1] * 7, [True] * 7)
    iddia("O1 bölge ilk barı dışarıdaki c_prev=5 ile: TR = 11 - 5 = 6 -> overlap (6 + 10) / 3", abs(overlap(P7, 1, 6, "O1") - 16 / 3) < 1e-12)
    iddia("O2 bölge ilk barı h - l: overlap 12 / 3", abs(overlap(P7, 1, 6, "O2") - 4.0) < 1e-12)
    iddia("IoU elle (0,9) vs (5,14) = 5 / 15", abs(iou((0, 9), (5, 14)) - 1 / 3) < 1e-12)
    iddia("en uzun koşu", en_uzun_kosu([True, False, True, True, True, False, True, True, True]) == (2, 3))
    uz = [5, 8, 10, 12, 20]
    # tara orta n: kapı yapay -> 8, 10, 12 geçer -> orta = 10
    Pd = pencere(np.ones(40), np.ones(40) * 2, np.ones(40), np.ones(40), np.ones(40), np.ones(40, bool))
    r = tara(Pd, 39, uz, lambda M: True)
    iddia("tara: hepsi geçer -> koşu 5, orta = 10", r["kosu"] == 5 and r["orta"] == 10 and r["en_uzun"] == 20 and r["en_kisa"] == 5)
    # ATR / ref
    iddia("ATR30 < 10 geçerli bar TANIMSIZ", atr30(Pd, 5) is None and atr30(Pd, 30) is not None)
    iddia("AUC elle", abs(auc([3, 4], [1, 3]) - (1 + 1 + 0.5 + 1) / 4) < 1e-12)
    # sözde-bölge = col_qwen_kesif2.sozde_uzunluk (yapay WINDOWS)
    rng = np.random.default_rng(1)
    rows = [{"win_id": f"Y{i}", "family": "LIBRARY", "label": "LIB_YES", "region_start": 0, "region_end": int(rng.integers(4, 60)), "n_bars": 100} for i in range(7)]
    rows += [{"win_id": f"Z{i}", "family": "BACKGROUND", "label": "UNLABELED", "region_start": np.nan, "region_end": np.nan, "n_bars": int(rng.integers(40, 300))} for i in range(30)]
    Wy = pd.DataFrame(rows)
    sys.path.insert(0, Q6_DIZIN)
    import col_qwen_kesif2 as K2
    iddia("sözde-bölge O1 = col_qwen_kesif2.sozde_uzunluk (yapay)", K2.sozde_uzunluk(Wy) == sozde_O1(Wy))
    try:
        _kapi("/root/.kasa/ham/col_qwen/sinav_bars.pkl"); iddia("yol kapısı sınavı reddeder", False)
    except Q6Hata:
        iddia("yol kapısı sınavı reddeder", True)
    return S


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q6(_once=_CK_ONCE_Q6, _dosya="col_qwen_kesif6.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q6()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("test", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "test":
            S = test()
            print(json.dumps(S, ensure_ascii=False, indent=1))
            print(f"ÖZ SINAMA GEÇTİ ({sum(S.values())} / {len(S)} iddia)")
        else:
            kos()
        return 0
    except Q6Hata as ex:
        q6log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
