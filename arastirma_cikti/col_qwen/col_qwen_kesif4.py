# -*- coding: utf-8 -*-
"""
col_qwen_kesif4 — Qwen'in 4. tur 'V3.1 çöl dedektörü' kodu (find_desert_zones_v3_1; V2 kapıları K1-K6 + K7 doji / alt fitil, K8 Bollinger,
K9 parabol, K10 EMA), yalnız eğitim PAKETİNDE (KEŞİF-4). Karar etiketi yok; yalnız sayı. Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol;
sınav dosyasının adı bu kaynakta geçmez). Ağ isteği yok.

BİRİNCİL NESNE: COL_QWEN_R4_YANIT.md içindeki TEK python bloğu, çalışma anında metinden çıkarılır ve exec edilir (aynen işlev; varsayılan parametreler).
v31_T: aynı adımların tek T için araçlı yeniden yazımı (ilk takılınan şart). İlk dokuz adım col_qwen_kesif3.v2_T'dir (KEŞİF-3 ile aynı tanım);
K7-K10 işlevdeki pandas ifadeleriyle aynı hesaplanır. kos, ölçümden önce iki tanım sağlaması koşar (KEŞİF-3 ile aynı):
  (1) LIBRARY'de bütün T'ler ve arka planda son T için 'v31_T GECTI' <=> 'aynen işlev df[0..T] ile T'de ateşledi';
  (2) her pencerede v31_T'nin geçtiği T'lerden Qwen'in birleştirme kuralıyla (score dahil) kurulan liste = aynen işlevin bütün pencere çıktısı.
  Ayrıca B'deki ortak kapı sayıları KEŞİF-3 SONUC.json ile aynen aynı olmalı. Bir tek uyuşmazlıkta DURUR.
Ortak yardımcılar col_qwen_kesif.py / col_qwen_kesif2.py / col_qwen_kesif3.py'den içe aktarılır; o dosyalar DEĞİŞTİRİLMEZ (kos başında sha denetlenir).

Komutlar:
  python col_qwen_kesif4.py ozsinama   yalnız yapay veri: blok sha; on kapıyı geçen kurulmuş örnek; her biri TAM BİR kapıdan kalan negatifler
                                       (kodla doğrulanır); v31_T = aynen işlev (bütün T + birleştirme); V3.1 ⊆ V2 (T düzeyi); geleceğe bakma; K8 NaN.
  python col_qwen_kesif4.py kos        ön kapı + tanım sağlaması + A-D; SONUC.json, RAPOR.md, SATIR.csv (fiyat yok).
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

_CK_ONCE_Q4 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1    # noqa: E402  (R1 yardımcıları; değiştirilmez)
import col_qwen_kesif2 as K2   # noqa: E402  (R2 yardımcıları; değiştirilmez)
import col_qwen_kesif3 as K3   # noqa: E402  (R3 tanımları: v2_T, d_kapilar, birleştirme; değiştirilmez)

q4log = logging.getLogger("col.col_qwen_kesif4")
if not q4log.handlers:
    _h4 = logging.StreamHandler(sys.stderr)
    _h4.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif4: %(message)s", "%H:%M:%S"))
    q4log.addHandler(_h4)
    q4log.setLevel(logging.INFO)
    q4log.propagate = False


class Q4Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / tanım sağlaması / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q4_YOL = {
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_KESIF_ON_KAYIT.md"),
    "yanit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_YANIT.md"),
    "goz": os.path.join(K1.QK_DIZIN, "COL_QWEN_GOZ.json"),
    "r3_sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_SONUC.json"),
    "k1_kod": os.path.abspath(K1.__file__),
    "k2_kod": os.path.abspath(K2.__file__),
    "k3_kod": os.path.abspath(K3.__file__),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_KESIF_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_KESIF_RAPOR.md"),
    "satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R4_KESIF_SATIR.csv"),
}
Q4_YANIT_SHA = "ce7985704053a8a3835d5c91fa29d55308dbff8e3d6dc3acaa86251dac786687"
Q4_BLOK_SHA = "d3f6900125719bc9d4261e281ce000aa898696af33794bf59521d2769a44371e"   # tek python bloğunun sha256'sı
Q4_K3_SHA = "3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02"
Q4_L = 250
# V3.1'in yeni sabitleri (Qwen'in kodundaki gibi; varsayılan parametreler)
Q4_ESIK = {"ema": 20, "bb_n": 20, "bb_std": 2, "eps": 1e-10, "K7a": 0.65, "K7b": 0.30, "K8_son": 10, "K8": 0.35, "K8_min": 10,
           "K9_min": 10, "K10_son": 5, "K10_n": 3, "K10_min": 5}
Q4_DURUM = K3.Q3_DURUM[:-1] + ["K7", "K8", "K9", "K10", "GECTI"]
Q4_YENI = ["K7a", "K7b", "K7", "K8", "K9", "K10"]
Q4_B_KAPI = ["m_ok", "on_ok", "K1", "K2", "K3", "K45", "K6"] + Q4_YENI          # 'hepsi_eski' = R3 'hepsi'; 'hepsi_birden' = + K7..K10
Q4_FISHER = ["K1", "K2", "K3", "K45", "K6", "K7a", "K7b", "K7", "K8", "K9", "K10"]   # Bonferroni çarpanı = 11
Q4_R3_BEKLENEN = {"LIB_YES": {"K1": 12, "K2": 36, "K3": 28, "K45": 33, "K6": 36, "hepsi": 6},
                  "BG_hepsi": {"K1": 51, "K2": 285, "K3": 189, "K45": 222, "K6": 362, "hepsi": 10}}
Q4_RS = dict(K3.Q3_RS)    # 200 tohum, 600 bar, %3 (KEŞİF-3 ile aynı üretici: col_qwen_kesif2.rastgele_seri)


def _f(x):
    return K1._f(x)


# ================================================================ 1) aynen işlev (yanıttan çıkarılır)
def qwen_blok() -> str:
    with open(K1._kapi_yol(Q4_YOL["yanit"]), encoding="utf-8") as fh:
        metin = fh.read()
    bl = re.findall(r"```python\n(.*?)```", metin, flags=re.S)
    if len(bl) != 1:
        raise Q4Hata(f"yanıtta tek python bloğu beklenirdi: {len(bl)}")
    return bl[0]


_QF: Dict[str, Callable] = {}


def qwen_islev() -> Callable:
    """Tek python bloğunu exec eder; find_desert_zones_v3_1 döner. Blok sha'sı sabitle denetlenir; blokta ağ / dosya / süreç çağrısı yok."""
    if "f" not in _QF:
        b = qwen_blok()
        sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
        if sh != Q4_BLOK_SHA:
            raise Q4Hata(f"Qwen bloğunun sha'sı beklenen değil: {sh}")
        if re.search(r"yfinance|requests|urllib|open\(|socket|subprocess|os\.|import (?!pandas|numpy|math)", b):
            raise Q4Hata("Qwen bloğunda ağ / dosya / süreç çağrısı ya da beklenmeyen içe aktarım var: çalıştırılmaz")
        ns: Dict[str, Any] = {}
        exec(compile(b, "<COL_QWEN_R4_YANIT.md:blok>", "exec"), ns)   # noqa: S102  (Qwen'in işlevi aynen)
        _QF["f"] = ns["find_desert_zones_v3_1"]
    return _QF["f"]


def q_cagir(df: pd.DataFrame, L: int = Q4_L, uyari: Optional[collections.Counter] = None) -> List[Dict[str, Any]]:
    """Aynen işlev, varsayılan parametreler. uyari verilirse işlevin ürettiği uyarılar (tür: ilk 60 karakter) sayılır."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        z = qwen_islev()(df, L=L)
    if uyari is not None:
        for x in w:
            if issubclass(x.category, ResourceWarning):   # bu modülün dosya tutamaçlarından; işlevin değil
                continue
            uyari[f"{x.category.__name__}: {str(x.message)[:60]}"] += 1
    return z


def q_ates_T(df: pd.DataFrame, T: int, L: int = Q4_L) -> Optional[Dict[str, Any]]:
    """V3 (KEŞİF-3 ile aynı): df[0..T] ile çağrılır; son bölgenin end'i T ise o bölge döner, değilse None."""
    z = q_cagir(df.iloc[:T + 1].copy(), L)
    if z and int(z[-1]["end"]) == T:
        return dict(z[-1])
    return None


def _norm(z: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [{"start": int(x["start"]), "end": int(x["end"]), "length": int(x["length"]), "score": float(x["score"])} for x in z]


# ================================================================ 2) göstergeler ve v31_T (araçlı yeniden yazım)
def gosterge(df: pd.DataFrame) -> pd.DataFrame:
    """İşlevdeki gösterge satırlarının aynısı (aynı pandas ifadeleri, aynı sıra); bütün barlar (geçersizler dahil) üzerinden, pencere başından."""
    d = df[["open", "high", "low", "close", "volume"]].copy()
    E = Q4_ESIK
    d["ema"] = d["close"].ewm(span=E["ema"], adjust=False).mean()
    d["bb_mid"] = d["close"].rolling(window=E["bb_n"]).mean()
    d["bb_std_dev"] = d["close"].rolling(window=E["bb_n"]).std()
    d["bb_upper"] = d["bb_mid"] + (d["bb_std_dev"] * E["bb_std"])
    d["bb_lower"] = d["bb_mid"] - (d["bb_std_dev"] * E["bb_std"])
    d["bb_width"] = (d["bb_upper"] - d["bb_lower"]) / d["bb_mid"]
    return d


def yeni_kapilar(G: pd.DataFrame, zv, pv) -> Dict[str, Any]:
    """K7-K10, işlevdeki ifadelerle (Z = G.iloc[zv], pre_Z = G.iloc[pv]); kısa-devre YOK (hepsi hesaplanır).
    len(Z) < 10 (K8, K9) ya da < 5 (K10) ise işlev o kapıyı uygulamaz: kapı True, 'uyg' False. K8'de NaN karşılaştırması kapıyı geçirir (işlev gibi)."""
    E = Q4_ESIK
    Z = G.iloc[list(zv)].copy(); P = G.iloc[list(pv)]
    n = len(Z); R: Dict[str, Any] = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        body = abs(Z["close"] - Z["open"]) / (Z["high"] - Z["low"] + E["eps"])
        lw = (np.minimum(Z["open"], Z["close"]) - Z["low"]) / (Z["high"] - Z["low"] + E["eps"])
        f1, f2 = lw.iloc[:n // 2].mean(), lw.iloc[n // 2:].mean(); mb = body.mean()
        R.update({"lw1": float(f1), "lw2": float(f2), "lw_oran": float(f2 / f1) if f1 else math.nan, "govde": float(mb)})
        R["K7a"] = bool(f2 < (f1 * E["K7a"])); R["K7b"] = bool(mb < E["K7b"]); R["K7"] = bool(R["K7a"] or R["K7b"])
        R["K8_uyg"] = n >= E["K8_min"]
        b10 = Z["bb_width"].iloc[-E["K8_son"]:].mean(); b30 = P["bb_width"].mean()
        R.update({"bb10": float(b10), "bb30": float(b30), "bb_oran": float(b10 / b30) if b30 else math.nan})
        R["K8_nan"] = bool(R["K8_uyg"] and (pd.isna(b10) or pd.isna(b30)))
        R["K8"] = (not R["K8_uyg"]) or (not (b10 > (b30 * E["K8"])))
        R["K9_uyg"] = n >= E["K9_min"]
        if R["K9_uyg"]:
            x = np.arange(n); y = Z["low"].values
            xn = (x - x.min()) / (x.max() - x.min() + E["eps"]); yn = (y - y.min()) / (y.max() - y.min() + E["eps"])
            a, b, c = np.polyfit(xn, yn, 2)
            R.update({"a": float(a), "uc_egim": float(2 * a + b)})
            R["K9"] = not (a <= 0 or (2 * a + b) <= 0)
        else:
            R.update({"a": None, "uc_egim": None}); R["K9"] = True
        R["K10_uyg"] = n >= E["K10_min"]
        if R["K10_uyg"]:
            l5 = Z.iloc[-E["K10_son"]:]; R["ema_ust"] = int((l5["close"] > l5["ema"]).sum()); R["K10"] = R["ema_ust"] >= E["K10_n"]
        else:
            R["ema_ust"] = None; R["K10"] = True
    R["K8"] = bool(R["K8"]); R["K9"] = bool(R["K9"]); R["K10"] = bool(R["K10"])
    R["score"] = 6.5 + (1.5 if R["K8_uyg"] else 0) + (1.0 if R["K9_uyg"] else 0) + (1.0 if R["K10_uyg"] else 0)   # işlevin skor toplamı
    return R


def v31_T(Pq, G: pd.DataFrame, T: int, v2: Optional[Dict[str, Any]] = None, L: int = Q4_L) -> Dict[str, Any]:
    """Qwen V3.1 döngüsünün T adımı. İlk adımlar KEŞİF-3 v2_T (aynı); GECTI ise K7, K8, K9, K10 sırayla (ilk takılınan durum)."""
    r = dict(K3.v2_T(Pq, T, L) if v2 is None else v2)
    r["v2"] = r["durum"]
    if r["durum"] != "GECTI":
        return r
    vi = Pq["vi"]; vi = vi[vi <= T]; s = r["s"]
    zv = vi[vi >= s]; pv = vi[vi < s][-K3.Q3_ESIK["on_n"]:]
    Y = yeni_kapilar(G, zv, pv)
    r.update({k: Y[k] for k in ("lw_oran", "govde", "bb_oran", "a", "uc_egim", "ema_ust", "K8_nan", "score")})
    for k in ("K7", "K8", "K9", "K10"):
        if not Y[k]:
            r["durum"] = k
            return r
    r["durum"] = "GECTI"
    return r


def birlestir4(gecen: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Qwen V3.1 birleştirme kuralının yeniden yazımı (score dahil): gecen = T sırasıyla [{'s','T','m','score'}]."""
    z: List[Dict[str, Any]] = []
    for g in gecen:
        if z and z[-1]["start"] <= g["s"] <= z[-1]["end"]:
            son = z[-1]
            if g["T"] > son["end"]:
                son["end"] = g["T"]; son["length"] = son["end"] - son["start"] + 1; son["score"] = max(son["score"], g["score"])
        else:
            z.append({"start": g["s"], "end": g["T"], "length": g["m"], "score": float(g["score"])})
    return z


def v31_tum(Pq, G, L: int = Q4_L) -> List[Dict[str, Any]]:
    return [dict(v31_T(Pq, G, T, None, L), T=T) for T in range(L, Pq["n"])]


def tum_kapilar_capa(Pq, G, T: int, L: int = Q4_L) -> Dict[str, Any]:
    """Öz sınama için: T'de çapa temelli Z'de BÜTÜN kapılar kısa-devresiz (on kapı). Ön adımlar (W, çapa, m, ön) ayrıca döner."""
    r = K3.v2_T(Pq, T, L)
    if r["durum"] in ("T_DISI", "W_KISA", "CAPA_BASTA", "M_DISI", "ON_KISA"):
        return {"on_adim": r["durum"]}
    s = r["s"]; D = K3.d_kapilar(Pq, s, T, L)
    vi = Pq["vi"]; vi = vi[vi <= T]; Y = yeni_kapilar(G, vi[vi >= s], vi[vi < s][-K3.Q3_ESIK["on_n"]:])
    k = {"K1": D["K1"], "K2": D["K2"], "K45": D["K45"], "K6": D["K6"], "K7": Y["K7"], "K8": Y["K8"], "K9": Y["K9"], "K10": Y["K10"]}
    return {"on_adim": "TAMAM", "s": s, "kapi": k, "kalan": [x for x, v in k.items() if v is not True], "ham": Y}


# ================================================================ 3) B: kapılar verilen bölgede (Z = [s, e]; Qwen geçerliliği; göstergeler pencere başından)
def b_kapilar(Pq, G, s: int, e: int, L: int = Q4_L) -> Dict[str, Any]:
    D = K3.d_kapilar(Pq, s, e, L)   # m_ok, on_ok, K1, K2, K3, K45, K6, hepsi (KEŞİF-3 ile aynı)
    R = dict(D); R["hepsi_eski"] = D.get("hepsi", False)
    R.pop("hepsi", None)
    vi = Pq["vi"]; zv = vi[(vi >= s) & (vi <= e)]; pv = vi[vi < s][-K3.Q3_ESIK["on_n"]:]
    if len(zv) == 0:
        for k in Q4_YENI:
            R[k] = None
        R["hepsi_birden"] = False
        return R
    Y = yeni_kapilar(G, zv, pv)
    for k in ("lw_oran", "govde", "bb_oran", "a", "uc_egim", "ema_ust", "K8_nan", "K8_uyg", "K9_uyg", "K10_uyg"):
        R[k] = Y[k]
    for k in Q4_YENI:
        R[k] = Y[k]
    if len(pv) == 0:
        R["K8"] = None   # öncesi yok: K8 tanımsız (işlev ON_KISA'da durur)
    R["hepsi_birden"] = bool(R["hepsi_eski"] and all(R[k] is True for k in ("K7", "K8", "K9", "K10")))
    return R


# ================================================================ 4) ÖZ SINAMA (yalnız yapay veri)
def _seri(l, ar, clv=0.5, ow=None, v=None):
    """l: low, ar: aralık; kapanış = l + clv*ar; açılış = l + (1-clv)*ar (ow verilirse açılış = l + ow*ar)."""
    l = np.asarray(l, float); n = len(l)
    ar = np.broadcast_to(np.asarray(ar, float), (n,)).copy(); clv = np.broadcast_to(np.asarray(clv, float), (n,)).copy()
    o = l + (1 - clv) * ar if ow is None else l + np.broadcast_to(np.asarray(ow, float), (n,)) * ar
    return K3.df_yap(o, l + ar, l, l + clv * ar, np.ones(n) if v is None else v)


def yapay4(tur: str = "poz", N: int = 370, tohum: int = 3) -> pd.DataFrame:
    """KEŞİF-3 yapay çölünün (0..149 yatay ~100, 150..249 sert düşüş 100 -> ~40, 250..N-1 dipte dar şerit, yuvarlak taban) türevleri:
    'poz' on kapıyı geçer; 'K1'... 'K10' yalnız o kapıdan kalacak biçimde değiştirilir; 'K7a' gövde büyük ama alt fitil kısalır (K7 yalnız a ile geçer)."""
    r = np.random.default_rng(tohum)
    p1 = 100 * np.exp(np.cumsum(r.normal(0, 0.004, 150)))
    p2 = p1[-1] * (40 / p1[-1]) ** (np.arange(1, 101) / 100)
    M = N - 250; x = np.arange(M) / (M - 1)
    p3 = 40 * (1 + 0.05 * x ** 2)
    ar3 = p3 * 0.01; clv3 = np.full(M, 0.5); ow3 = None
    l12 = np.r_[p1 * 0.995, p2 * 0.985]; ar12 = np.r_[p1 * 0.01, p2 * 0.03]; clv12 = np.full(250, 0.5)
    if tur == "K1":
        ar3 = p3 * 0.03                                     # şerit mumları öncekiyle aynı boyda
    elif tur == "K2":                                       # düşüş erken biter; çapadan önceki 60 bar 42,5'te geniş ve salınan kapanışlı
        l12 = l12.copy(); ar12 = ar12.copy(); clv12 = clv12.copy()
        l12[190:] = 42.5; ar12[190:] = 2.0; clv12[190:] = np.where(np.arange(60) % 2, 0.05, 0.95)
    elif tur == "K45":                                      # son %20 içinde çapanın dibine EŞİT bir iğne (savunma oranı 1,000); kapanış eğride kalır
        dip = float(l12[-1]); p3 = p3.copy(); i = int(0.85 * M); ar3 = ar3.copy(); ar3[i] = 2 * (p3[i] - dip) + ar3[i]; p3[i] = dip
    elif tur == "K6":                                       # tek iğne dip, şerit dipten %5 yukarıda (dokunuş 1)
        p3 = 42 * (1 + 0.05 * x ** 2); ar3 = p3 * 0.01; p3 = p3.copy(); ar3 = ar3.copy(); ar3[0] = 42 - 40 + ar3[0]; p3[0] = 40.0
    elif tur == "K7":                                       # gövde büyük (0,8), alt fitil sabit (0,1)
        clv3 = np.full(M, 0.9); ow3 = np.full(M, 0.1)
    elif tur == "K7a":                                      # gövde 0,5 -> 0,8, alt fitil 0,4 -> 0,1 (kısalma)
        ow3 = np.r_[np.full(M // 2, 0.4), np.full(M - M // 2, 0.1)]; clv3 = np.full(M, 0.9)
    elif tur == "K8":                                       # çapadan önceki 60 bar geniş ama kapanışı SABİT (Bollinger genişliği 0)
        l12 = l12.copy(); ar12 = ar12.copy(); l12[190:] = 42.0; ar12[190:] = 6.0
    elif tur == "K9":                                       # dip serisi içbükey: %15 dipte yatay, %25'te 42'ye çıkış, %60 yatay tepe (a < 0)
        p3 = np.where(x < 0.15, 40.0, np.where(x < 0.40, 40 + 2 * (x - 0.15) / 0.25, 42.0)) * (1 + 0.001 * x); ar3 = p3 * 0.01
    elif tur == "K10":                                      # şeritte kapanış ve açılış tepeye yakın (gövde 0,05); son 5 barda ikisi dipte (EMA altında)
        clv3 = np.r_[np.full(M - 5, 1.0), np.full(5, 0.0)]; ow3 = np.r_[np.full(M - 5, 0.95), np.full(5, 0.05)]
    l = np.r_[l12, p3]; ar = np.r_[ar12, ar3]; clv = np.r_[clv12, clv3]
    ow = None if ow3 is None else np.r_[1 - clv12, ow3]
    return _seri(l, ar, clv=clv, ow=ow)


def yapay_k8nan() -> pd.DataFrame:
    """K8 NaN geçişi: çapa 15. barda, öncesi 0..14 (Bollinger 20 bar dolmadan: bütün pre_Z bb_width NaN); 100..279 hacim 0 (geçersiz) ki m <= 137."""
    N = 300
    l = np.r_[np.linspace(60, 41, 15), 40 * (1 + 0.05 * (np.arange(N - 15) / (N - 16)) ** 2)]
    ar = np.r_[np.full(15, 3.0), l[15:] * 0.01]
    v = np.ones(N); v[100:280] = 0
    return _seri(l, ar, v=v)


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        q4log.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise Q4Hata(f"öz sınama KALDI: {ad} (ham {ham})")

    b = qwen_blok(); sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
    iddia("tek python bloğu çıkarıldı (sha sabit)", sh[:16], sh == Q4_BLOK_SHA)
    iddia("aynen işlev çalışıyor (find_desert_zones_v3_1)", qwen_islev().__name__, qwen_islev().__name__ == "find_desert_zones_v3_1")

    def uyum(df, ad):
        """(a) v31_T ile aynen işlev bütün T'lerde (df[0..T]); (b) birleştirme (score dahil) eşit; (c) V3.1 ateşi ⊆ V2 ateşi (T düzeyi; aynen işlevlerle)."""
        Pq = K3.hazirla(df); G = gosterge(df); V = v31_tum(Pq, G)
        fark = [x["T"] for x in V if (x["durum"] == "GECTI") != (q_ates_T(df, x["T"]) is not None)]
        bz = birlestir4([{"s": x["s"], "T": x["T"], "m": x["m"], "score": x["score"]} for x in V if x["durum"] == "GECTI"])
        qz = _norm(q_cagir(df))
        alt = [x["T"] for x in V if x["durum"] == "GECTI" and K3.q_ates_T(df, x["T"]) is None]
        n31 = sum(x["durum"] == "GECTI" for x in V); n2 = sum(x["v2"] == "GECTI" for x in V)
        iddia(f"v31_T = aynen işlev bütün T, birleştirme eşit, V3.1 ⊆ V2 ({ad})",
              {"T": len(V), "v31_gecen": n31, "v2_gecen": n2, "fark": fark[:5], "birlesik_esit": bz == qz, "v2_disi": alt[:5]},
              not fark and bz == qz and not alt)
        return V

    # pozitif: on kapı
    P = yapay4("poz"); T = len(P) - 1; Pq = K3.hazirla(P); G = gosterge(P)
    tk = tum_kapilar_capa(Pq, G, T)
    a = q_ates_T(P, T)
    iddia("pozitif: on kapının hepsi geçer ve aynen işlev T = son barda ateşler",
          {"kalan": tk.get("kalan"), "ates": a, "lw_oran": _f(tk["ham"]["lw_oran"]), "govde": _f(tk["ham"]["govde"]), "bb_oran": _f(tk["ham"]["bb_oran"]),
           "a": _f(tk["ham"]["a"]), "uc_egim": _f(tk["ham"]["uc_egim"]), "ema_ust": tk["ham"]["ema_ust"]},
          tk["on_adim"] == "TAMAM" and not tk["kalan"] and a is not None)
    iddia("pozitif: skor sabit toplam (10,0) ve bölge gömülü şeritle örtüşür",
          {"score": a and a["score"], "start": a and a["start"], "iou": _f(K1.iou(a["start"], a["end"], 250, T)) if a else None},
          a is not None and a["score"] == 10.0 and K1.iou(a["start"], a["end"], 250, T) >= 0.9)
    # negatifler: her biri TAM BİR kapıdan kalır (kısa-devresiz kapı vektörüyle doğrulanır)
    for kapi in ("K1", "K2", "K45", "K6", "K7", "K8", "K9", "K10"):
        Dn = yapay4(kapi); Tn = len(Dn) - 1; Pn = K3.hazirla(Dn); Gn = gosterge(Dn)
        tk = tum_kapilar_capa(Pn, Gn, Tn); dur = v31_T(Pn, Gn, Tn)
        ham = {"on_adim": tk["on_adim"], "kalan": tk.get("kalan"), "v31_durum": dur["durum"], "ates": q_ates_T(Dn, Tn) is not None}
        if tk.get("ham"):
            ham.update({k: _f(tk["ham"][k]) for k in ("lw_oran", "govde", "bb_oran", "a", "uc_egim", "ema_ust")})
        ham.update({k: _f(dur.get(k)) for k in ("k1", "k2", "k45", "k6")})
        iddia(f"negatif {kapi}: yalnız {kapi} kalır, işlev ateşlemez, ilk takılınan {kapi}", ham,
              tk["on_adim"] == "TAMAM" and tk["kalan"] == [kapi] and dur["durum"] == kapi and not ham["ates"])
    # K7 yalnız a koluyla geçer
    Da = yapay4("K7a"); Ta = len(Da) - 1; tk = tum_kapilar_capa(K3.hazirla(Da), gosterge(Da), Ta)
    iddia("pozitif K7a: gövde >= 0,30 iken alt fitil kısalması ile K7 geçer, on kapı geçer, işlev ateşler",
          {"kalan": tk.get("kalan"), "K7a": tk["ham"]["K7a"], "K7b": tk["ham"]["K7b"], "govde": _f(tk["ham"]["govde"]), "lw_oran": _f(tk["ham"]["lw_oran"])},
          tk["on_adim"] == "TAMAM" and not tk["kalan"] and tk["ham"]["K7a"] and not tk["ham"]["K7b"] and q_ates_T(Da, Ta) is not None)
    # K3 (işlevde yok; yalnız B'de, verilen bölgede): dip bölgenin sonunda
    l = np.r_[np.full(170, 60.0), np.linspace(60, 45, 30), np.linspace(45, 41, 100)]
    D3 = _seri(l, np.r_[np.full(200, 2.0), np.full(100, 0.3)])
    b3 = b_kapilar(K3.hazirla(D3), gosterge(D3), 200, 299)
    iddia("B'de K3: dip verilen bölgenin sonundaysa K3 kalır (işlevde K3 denetimi yok)", {"k3": _f(b3.get("k3")), "K3": b3["K3"]}, b3["K3"] is False)
    # uyum: pozitif, iki negatif, K7a, rastgele seri
    uyum(P, "pozitif")
    uyum(yapay4("K8"), "negatif K8")
    uyum(yapay4("K10"), "negatif K10")
    R7 = K2.rastgele_seri(7, Q4_RS["N"], Q4_RS["sig"])
    uyum(K3.df_yap(R7["o"], R7["h"], R7["l"], R7["c"], R7["v"]), "rastgele seri tohum 7")
    # K8 NaN geçişi (W2)
    Dk = yapay_k8nan(); Tk = len(Dk) - 1; dk = v31_T(K3.hazirla(Dk), gosterge(Dk), Tk)
    iddia("K8: pre_Z Bollinger genişliği tümüyle NaN iken kapı GEÇER (işlev gibi) ve işlev ateşler",
          {"durum": dk["durum"], "K8_nan": dk.get("K8_nan"), "s": dk.get("s"), "m": dk.get("m"), "ates": q_ates_T(Dk, Tk) is not None},
          dk.get("K8_nan") is True and dk["durum"] == "GECTI" and q_ates_T(Dk, Tk) is not None)
    uyum(Dk, "K8 NaN serisi")
    # geleceğe bakma: T sonrası 60 rastgele bar eklenince T'deki karar ve T'ye kadarki bölgeler aynı (göstergeler nedensel)
    r = np.random.default_rng(K1.QK_TOHUM)
    Px = pd.concat([P, K3.df_yap(r.uniform(1, 200, 60), np.full(60, 300.0), np.full(60, 0.5), r.uniform(1, 200, 60), r.uniform(0.1, 9, 60))],
                   ignore_index=True)
    k1_ = v31_T(K3.hazirla(P), gosterge(P), T); k2_ = v31_T(K3.hazirla(Px), gosterge(Px), T)
    gq = [z for z in _norm(q_cagir(Px)) if z["end"] <= T]
    iddia("geleceğe bakma: v31_T kararı ve aynen işlevin T'ye kadarki bölgeleri T sonrası eklenince aynı",
          {"kisa": k1_["durum"], "uzun": k2_["durum"], "bolge": gq[:1]},
          k1_["durum"] == k2_["durum"] == "GECTI" and gq == _norm(q_cagir(P)) and q_ates_T(Px, T) == q_ates_T(P, T))
    # sağlamlık (bilgi; iddia değil)
    G4: Dict[str, Any] = {}
    Pt = P.copy(); Pt.index = pd.date_range("2020-01-01", periods=len(Pt), freq="B")
    try:
        G4["tarih_indeksi"] = f"hata yok; {len(q_cagir(Pt))} bölge"
    except Exception as ex:   # bilgi
        G4["tarih_indeksi"] = f"{type(ex).__name__}: {str(ex)[:160]}"
    u: collections.Counter = collections.Counter(); q_cagir(P, uyari=u); G4["uyarilar_pozitif"] = dict(u)
    G4["uzunluk_250"] = f"len 250: {q_cagir(P.iloc[:250].copy())}; len 251: {len(q_cagir(P.iloc[:251].copy()))} bölge"
    S["G_kod_saglamligi"] = G4
    q4log.info("sağlamlık: %s", G4)
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        kay = fh.read()
    iddia("kaynakta sınav dosyası adı yok", ("sinav" + "_bars") in kay, ("sinav" + "_bars") not in kay)
    return S


# ================================================================ 5) ÖN KAPI
def on_kapi4() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    for ad, yol, bek in (("paket_sha", K1.QK_YOL["paket"], K1.QK_PAKET_SHA), ("yanit_sha", Q4_YOL["yanit"], Q4_YANIT_SHA),
                         ("k1_sha", Q4_YOL["k1_kod"], K3.Q3_K1_SHA), ("k2_sha", Q4_YOL["k2_kod"], K3.Q3_K2_SHA), ("k3_sha", Q4_YOL["k3_kod"], Q4_K3_SHA)):
        s = K1._sha(yol)
        if s != bek:
            raise Q4Hata(f"{ad} tutmuyor ({yol}): {s}")
        Z[ad] = s
    IZ_KARNE.ik_kontrol_kapisi(Q4_YOL["onkayit"])
    rel = os.path.relpath(Q4_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise Q4Hata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise Q4Hata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    with open(Q4_YOL["onkayit"], encoding="utf-8") as fh:
        m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", fh.read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise Q4Hata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["blok_sha"] = hashlib.sha256(qwen_blok().encode("utf-8")).hexdigest()
    if Z["blok_sha"] != Q4_BLOK_SHA:
        raise Q4Hata("blok sha tutmuyor")
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 6) ÖLÇÜM
def r1_sozde_denetim(satir: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Arka plan sözde-bölgeleri R1 SATIR.csv'deki BG_SOZDE (s, e) ile aynı olmalı; dosya (gitignore'da) yoksa yazılır, durmaz (R2'de eşitlik denetlenmişti)."""
    yol = os.path.join(K1.QK_DIZIN, "COL_QWEN_R1_KESIF_SATIR.csv")
    if not os.path.exists(yol):
        return {"r1_satir": "yok; R2'deki eşitlik denetimine dayanıldı"}
    S1 = pd.read_csv(yol); S1 = S1[S1.kume == "BG_SOZDE"]
    r1 = {w: (int(a), int(b)) for w, a, b in zip(S1.win_id, S1.s, S1.e)}
    bu = {x["win_id"]: (int(x["rs"]), int(x["re"])) for x in satir if x["kume"] == "BG" and x.get("rs") is not None}
    if r1 != bu:
        fark = [w for w in set(r1) | set(bu) if r1.get(w) != bu.get(w)]
        raise Q4Hata(f"sözde-bölgeler R1 SATIR.csv ile farklı: {len(fark)} pencere (ör. {sorted(fark)[:3]})")
    return {"r1_satir": "eşit", "n": len(bu)}


def r3_denetim(B: Dict[str, Any]) -> None:
    """Ortak kapılar (K1, K2, K3, K45, K6, eski 'hepsi') KEŞİF-3 ile AYNEN aynı olmalı: sabit sayılar ve R3 SONUC.json; değilse DUR."""
    with open(Q4_YOL["r3_sonuc"], encoding="utf-8") as fh:
        r3 = json.load(fh)["D"]
    for g, gg in (("LIB_YES", "col_37"), ("BG_hepsi", "rastgele_400")):
        for k, bek in Q4_R3_BEKLENEN[g].items():
            ol = B[gg]["hepsi_eski" if k == "hepsi" else k]["gecen"]
            if ol != bek or r3[g][k]["gecen"] != bek:
                raise Q4Hata(f"ortak kapı KEŞİF-3'ten farklı: {gg} {k} {ol} / beklenen {bek} / R3 SONUC {r3[g][k]['gecen']}")


def _q(x, qs=(25, 50, 75)) -> Dict[str, Any]:
    x = np.array([v for v in x if v is not None and np.isfinite(v)], float)
    return {"n": int(len(x)), **{f"q{q}": (_f(np.percentile(x, q)) if len(x) else None) for q in qs}}


def kos() -> Dict[str, Any]:
    from scipy.stats import fisher_exact
    Z = on_kapi4()
    q4log.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    bars, wins, es = K1.paket_yukle()
    with open(Q4_YOL["goz"], encoding="utf-8") as fh:
        goz = json.load(fh)["etiket"]
    DF: Dict[str, pd.DataFrame] = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise Q4Hata(f"{w}: bar numaraları ardışık değil")
        DF[w] = K3.df_yap(g.o, g.h, g.l, g.c, g.v)
    W = wins.copy(); W["grup"] = [K1._grup(r, es) for r in W.itertuples()]
    for r in W.itertuples():   # sınıf kaynağı: COL_QWEN_GOZ.json; WINDOWS reader2_view ile aynı olmalı (KEŞİF-3 bunu kullandı)
        if r.label == "LIB_YES":
            gz = goz.get(es[r.win_id]["lib_key"])
            if gz != r.reader2_view:
                raise Q4Hata(f"{r.win_id}: GOZ sınıfı {gz} / reader2_view {r.reader2_view}")
    SL = K2.sozde_uzunluk(W)
    satir: List[Dict[str, Any]] = []
    sag = {"lib_T": 0, "bg_son_T": 0, "birlesik_pencere": 0}
    altk = {"v2_gecen_T": 0, "v31_gecen_T": 0, "v31_v2_disi_T": 0, "deger_T": 0, "K8_nan_gecen_T": 0, "K8_ulasan_T": 0}
    uy: collections.Counter = collections.Counter()
    for r in W.itertuples():
        df = DF[r.win_id]; N = len(df); Pq = K3.hazirla(df); G = gosterge(df)
        V = [dict(v31_T(Pq, G, T), T=T) for T in range(Q4_L, N)]
        qz = _norm(q_cagir(df, uyari=uy))
        bz = birlestir4([{"s": x["s"], "T": x["T"], "m": x["m"], "score": x["score"]} for x in V if x["durum"] == "GECTI"])
        if bz != qz:      # tanım sağlaması 2
            raise Q4Hata(f"TANIM SAĞLAMASI (birleştirme) {r.win_id}: v31_T {bz[:3]} / aynen işlev {qz[:3]}")
        sag["birlesik_pencere"] += 1
        q2 = [{k: int(v) for k, v in z.items()} for z in K3.q_cagir(df)]
        b2 = K3.birlestir([{"s": x["s"], "T": x["T"], "m": x["m"]} for x in V if x["v2"] == "GECTI"])
        if b2 != q2:      # V2 tarafı da aynen V2 işleviyle
            raise Q4Hata(f"TANIM SAĞLAMASI (V2 birleştirme) {r.win_id}")
        altk["deger_T"] += len(V); altk["v2_gecen_T"] += sum(x["v2"] == "GECTI" for x in V)
        altk["v31_gecen_T"] += sum(x["durum"] == "GECTI" for x in V)
        altk["v31_v2_disi_T"] += sum(x["durum"] == "GECTI" and x["v2"] != "GECTI" for x in V)
        altk["K8_ulasan_T"] += sum(x["durum"] in ("K8", "K9", "K10", "GECTI") for x in V)
        altk["K8_nan_gecen_T"] += sum(bool(x.get("K8_nan")) and x["durum"] in ("K9", "K10", "GECTI") for x in V)
        kisa = N <= Q4_L
        base = {"win_id": r.win_id, "lib_key": es[r.win_id]["lib_key"] if r.family == "LIBRARY" else None, "family": r.family, "label": r.label,
                "grup": r.grup, "sinif": r.reader2_view if isinstance(r.reader2_view, str) else None, "ssg": r.same_stock_group,
                "n_bars": N, "kisa": kisa, "deger_T": len(V), "v31_gecen_T": int(sum(x["durum"] == "GECTI" for x in V)),
                "v2_gecen_T": int(sum(x["v2"] == "GECTI" for x in V)), "bolge_say": len(qz), "v2_bolge_say": len(q2)}
        son = V[-1] if V else {"durum": "KISA", "v2": "KISA"}
        d = dict(base, durum=son["durum"], v2_durum=son["v2"], capa=son.get("s"), m=son.get("m"))
        a = qz[-1] if (qz and qz[-1]["end"] == N - 1) else None
        d["T_ates"] = a is not None; d["v2_T_ates"] = bool(q2 and q2[-1]["end"] == N - 1)
        if a:
            d.update({"b_start": a["start"], "b_end": a["end"], "b_len": a["end"] - a["start"] + 1, "score": a["score"]})
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            d.update({"kume": "LIB_BOLGE", "rs": s, "re": e, "L": e - s + 1})
            for x in V:      # tanım sağlaması 1
                q = q_ates_T(df, x["T"])
                if (x["durum"] == "GECTI") != (q is not None):
                    raise Q4Hata(f"TANIM SAĞLAMASI {r.win_id} T={x['T']}: v31_T {x['durum']} / aynen işlev {'ateş' if q else 'yok'}")
                sag["lib_T"] += 1
            if a:
                d["iou"] = _f(K1.iou(a["start"], a["end"], s, e))
            d["ortusen"] = bool(any(min(z["end"], e) >= max(z["start"], s) for z in qz))
            d["en_iyi_iou"] = _f(max((K1.iou(z["start"], z["end"], s, e) for z in qz), default=0.0)) if qz else None
        else:
            d["kume"] = "BG"
            L_ = SL[r.win_id]
            if L_ is not None:
                s, e = N - L_, N - 1
                d.update({"rs": s, "re": e, "L": L_})
            if V:
                q = q_ates_T(df, N - 1)
                if (V[-1]["durum"] == "GECTI") != (q is not None):
                    raise Q4Hata(f"TANIM SAĞLAMASI {r.win_id} son T: v31_T {V[-1]['durum']} / aynen işlev {'ateş' if q else 'yok'}")
                sag["bg_son_T"] += 1
        if d.get("rs") is not None:
            B_ = b_kapilar(Pq, G, d["rs"], d["re"])
            for k, v_ in B_.items():
                d[f"B_{k}"] = _f(v_) if not isinstance(v_, bool) else v_
        satir.append(d)
    R1s = r1_sozde_denetim(satir)
    if altk["v31_v2_disi_T"]:
        raise Q4Hata(f"V3.1 ateşi V2 ateşinin alt kümesi değil: {altk['v31_v2_disi_T']} T")
    q4log.info("tanım sağlaması geçti: %s; alt küme: %s", sag, altk)

    R: Dict[str, Any] = {"meta": Z, "tanim_saglamasi": sag, "alt_kume": altk, "esik": Q4_ESIK, "uyarilar": dict(uy), "r1_sozde": R1s}
    ly = [x for x in satir if x["label"] == "LIB_YES"]; ln = [x for x in satir if x["label"] == "LIB_NO"]
    bg = [x for x in satir if x["kume"] == "BG"]
    GR = {"col_37": ly, "B_dipte_serit": [x for x in ly if x["sinif"] == "B"], "S_raf_tepe": [x for x in ly if x["sinif"] == "S"],
          "R": [x for x in ly if x["sinif"] == "R"], "X": [x for x in ly if x["sinif"] == "X"], "degil_7": ln}

    # A1 / C: LIBRARY
    def a1(rows):
        dg = [x for x in rows if not x["kisa"]]
        at = [x for x in dg if x["T_ates"]]
        return {"n": len(rows), "kisa": len(rows) - len(dg), "degerlendirilen": len(dg), "T_ates": len(at), "v2_T_ates": int(sum(x["v2_T_ates"] for x in dg)),
                "iou50_T": int(sum(1 for x in at if x["iou"] >= 0.5)), "iou": _q([x["iou"] for x in at]),
                "ortusen_tespit": int(sum(x["ortusen"] for x in dg)), "en_iyi_iou50": int(sum(1 for x in dg if (x["en_iyi_iou"] or 0) >= 0.5)),
                "en_az_bir_bolge": int(sum(1 for x in dg if x["bolge_say"] > 0)),
                "ilk_takilan_T_son": {k: int(sum(1 for x in dg if x["durum"] == k)) for k in Q4_DURUM},
                "v2_durum_T_son": {k: int(sum(1 for x in dg if x["v2_durum"] == k)) for k in K3.Q3_DURUM}}
    R["A1"] = {g: a1(v) for g, v in GR.items()}
    R["C"] = {g: R["A1"][g]["ilk_takilan_T_son"] for g in GR}

    def a2(rows):
        n_ = len(rows); dg = [x for x in rows if not x["kisa"]]; at = sum(x["T_ates"] for x in rows); bir = sum(1 for x in rows if x["bolge_say"] > 0)
        dt = sum(x["deger_T"] for x in rows); gt = sum(x["v31_gecen_T"] for x in rows)
        return {"n": n_, "kisa": n_ - len(dg), "degerlendirilen": len(dg), "T_ates": int(at), "pay_deg": _f(at / len(dg)) if dg else None,
                "pay_hepsi": _f(at / n_) if n_ else None, "en_az_bir_bolge": int(bir), "bir_pay_deg": _f(bir / len(dg)) if dg else None,
                "v2_T_ates": int(sum(x["v2_T_ates"] for x in rows)), "v2_en_az_bir_bolge": int(sum(1 for x in rows if x["v2_bolge_say"] > 0)),
                "deger_T": int(dt), "gecen_T": int(gt), "bin_T_basina": _f(1000 * gt / dt) if dt else None,
                "ilk_takilan_T_son": {k: int(sum(1 for x in dg if x["durum"] == k)) for k in Q4_DURUM}}
    R["A2"] = {"hepsi": a2(bg), **{g: a2([x for x in bg if x["grup"] == g]) for g in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}}

    # A3: yapay rastgele yürüyüş (KEŞİF-3 ile aynı üretici / tohumlar)
    at3 = bir3 = at2 = bir2 = 0; nan3 = 0; tot3 = 0; gec3 = 0
    for t in range(Q4_RS["n"]):
        Rr = K2.rastgele_seri(t, Q4_RS["N"], Q4_RS["sig"])
        df = K3.df_yap(Rr["o"], Rr["h"], Rr["l"], Rr["c"], Rr["v"])
        z = q_cagir(df); z2 = K3.q_cagir(df)
        bir3 += bool(z); at3 += bool(z and z[-1]["end"] == len(df) - 1)
        bir2 += bool(z2); at2 += bool(z2 and z2[-1]["end"] == len(df) - 1)
        Pq = K3.hazirla(df); G = gosterge(df)
        for T in range(Q4_L, len(df)):
            x = v31_T(Pq, G, T); tot3 += 1; gec3 += x["durum"] == "GECTI"
            nan3 += bool(x.get("K8_nan")) and x["durum"] in ("K9", "K10", "GECTI")
    R["A3"] = {"seri": Q4_RS["n"], "bar": Q4_RS["N"], "oynaklik": Q4_RS["sig"], "son_bar_ates": at3, "en_az_bir_bolge": bir3,
               "v2_son_bar_ates": at2, "v2_en_az_bir_bolge": bir2, "deger_T": tot3, "gecen_T": int(gec3), "K8_nan_gecen_T": int(nan3)}

    # A4: sağlamlık
    R["A4"] = {"ozsinama_G": ozsinama()["G_kod_saglamligi"], "paket_uyarilar": dict(uy),
               "K8_nan_gecen_T_paket": altk["K8_nan_gecen_T"], "K8_ulasan_T_paket": altk["K8_ulasan_T"]}

    # B: kapılar kendi bölgesinde
    bgd = [x for x in bg if x.get("rs") is not None]
    BG_ = {**{g: GR[g] for g in ("col_37", "B_dipte_serit", "S_raf_tepe", "degil_7", "R", "X")}, "rastgele_400": bgd}

    def b_say(rows):
        o: Dict[str, Any] = {"n": len(rows)}
        for k in Q4_B_KAPI + ["hepsi_eski", "hepsi_birden"]:
            o[k] = {"gecen": int(sum(1 for x in rows if x.get(f"B_{k}") is True)), "tanimsiz": int(sum(1 for x in rows if x.get(f"B_{k}") is None))}
        o["K8_nan_gecen"] = int(sum(1 for x in rows if x.get("B_K8_nan") is True and x.get("B_K8") is True))
        o["ham"] = {k: _q([x.get(f"B_{k}") for x in rows]) for k in ("lw_oran", "govde", "bb_oran", "a", "uc_egim", "ema_ust")}
        o["a_pozitif"] = int(sum(1 for x in rows if (x.get("B_a") or 0) > 0)); o["uc_egim_pozitif"] = int(sum(1 for x in rows if (x.get("B_uc_egim") or 0) > 0))
        return o
    B = {g: b_say(v) for g, v in BG_.items()}
    r3_denetim(B)
    fis = {}
    for k in Q4_FISHER + ["hepsi_eski", "hepsi_birden"]:
        a_ = B["col_37"][k]["gecen"]; b_ = B["rastgele_400"][k]["gecen"]; na, nb = len(ly), len(bgd)
        _, p = fisher_exact([[a_, na - a_], [b_, nb - b_]], alternative="two-sided")
        fis[k] = {"col": f"{a_}/{na}", "rastgele": f"{b_}/{nb}", "p": float(p),
                  "p_bonf": float(min(1.0, len(Q4_FISHER) * p)) if k in Q4_FISHER else None}
    B["fisher"] = fis; B["bonferroni_carpan"] = len(Q4_FISHER)
    R["B"] = B
    R["D"] = {"alt_kume": altk, "aciklama": "T düzeyinde V3.1 ateşi (v31_T GECTI) ve V2 ateşi (v2_T GECTI); V3.1 dışı V2 = 0 olmalı"}

    S = pd.DataFrame(satir)
    if [c for c in S.columns if c in ("open", "high", "low", "close", "volume", "o", "h", "l", "c", "v")]:
        raise Q4Hata("satır dosyasında fiyat sütunu")
    S.to_csv(Q4_YOL["satir"], index=False)
    with open(Q4_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1, default=_f)
    os.replace(Q4_YOL["sonuc"] + ".gecici", Q4_YOL["sonuc"])
    rapor_yaz(R)
    q4log.info("yazıldı: %s, %s, %s", Q4_YOL["sonuc"], Q4_YOL["rapor"], Q4_YOL["satir"])
    return R


def _p(x):
    return "-" if x is None else f"{x:.3g}"


def _qq(o):
    return "-" if not o or not o.get("n") else f"{o['q25']}/{o['q50']}/{o['q75']}"


def rapor_yaz(R: Dict[str, Any]) -> None:
    M = R["meta"]
    L = ["# COL_QWEN R4 — keşif ölçümü (Qwen'in V3.1 dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)", "",
         f"Paket sha {M['paket_sha'][:12]} · kod sha {M['kod_sha'][:12]} · Qwen bloğu sha {M['blok_sha'][:12]} · ön kayıt commit "
         f"{M['onkayit_commit'][:10]} ({M['onkayit_commit_zaman']}) · koşu {M['kos_zaman']}", "",
         "Yalnız sayı; karar etiketi yok. Bu, Qwen kodunun eğitim paketindeki sayımıdır. Örneklem küçük: 'değil' 7, R 4, X 3, S 7. "
         "KISA (len <= 250; işlev hiçbir T'yi değerlendirmez) ayrı.", "",
         f"Tanım sağlaması: LIBRARY {R['tanim_saglamasi']['lib_T']} T, arka plan {R['tanim_saglamasi']['bg_son_T']} son T, birleştirme "
         f"{R['tanim_saglamasi']['birlesik_pencere']} pencere: hepsi uyuştu. Ortak kapı sayıları KEŞİF-3 ile aynı.", "",
         "## A1) LIBRARY: değerlendirilebilen pencerelerde (T = bölge sonu)", "",
         "| grup | n | KISA | değerlendirilen | T'de ateş (V3.1) | T'de ateş (V2) | IoU>=0,5 (T) | örtüşen tespit (bütün pencere) | en iyi IoU>=0,5 | en az bir bölge |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for g, o in R["A1"].items():
        L.append(f"| {g} | {o['n']} | {o['kisa']} | {o['degerlendirilen']} | {o['T_ates']} | {o['v2_T_ates']} | {o['iou50_T']} | {o['ortusen_tespit']} | "
                 f"{o['en_iyi_iou50']} | {o['en_az_bir_bolge']} |")
    L += ["", "## A2) Arka plan (payda: değerlendirilebilen pencere; 'hepsi' payı ayrıca)", "",
          "| grup | n | KISA | değ. | T=son ateş | pay (değ.) | pay (hepsi) | en az bir bölge | pay (değ.) | V2 T=son | V2 en az bir | 1.000 T başına |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, o in R["A2"].items():
        L.append(f"| {g} | {o['n']} | {o['kisa']} | {o['degerlendirilen']} | {o['T_ates']} | {o['pay_deg']} | {o['pay_hepsi']} | {o['en_az_bir_bolge']} | "
                 f"{o['bir_pay_deg']} | {o['v2_T_ates']} | {o['v2_en_az_bir_bolge']} | {o['bin_T_basina']} |")
    a3 = R["A3"]
    L += ["", f"## A3) Yapay rastgele yürüyüş ({a3['seri']} seri x {a3['bar']} bar, %{int(a3['oynaklik'] * 100)}; KEŞİF-3 üreticisi)", "",
          f"- V3.1: son barda ateş {a3['son_bar_ates']} / {a3['seri']}; seri boyunca en az bir bölge {a3['en_az_bir_bolge']} / {a3['seri']}; "
          f"geçen T {a3['gecen_T']} / {a3['deger_T']}; K8 NaN ile geçen T {a3['K8_nan_gecen_T']}",
          f"- V2 (aynı seriler): son barda ateş {a3['v2_son_bar_ates']}; en az bir bölge {a3['v2_en_az_bir_bolge']}", "",
          "## A4) Sağlamlık", ""] + [f"- {k}: {v}" for k, v in R["A4"]["ozsinama_G"].items()] + [
          f"- paket koşusunda işlevin uyarıları: {R['A4']['paket_uyarilar'] or 'yok'}",
          f"- paket: K8'e ulaşan T {R['A4']['K8_ulasan_T_paket']}, K8'i NaN karşılaştırmasıyla geçen T {R['A4']['K8_nan_gecen_T_paket']}", "",
          "## B) Kapılar Cemal'in kendi bölgesinde / arka plan sözde-bölgelerinde (geçen; TANIMSIZ varsa ' / t')", ""]
    cols = Q4_B_KAPI + ["hepsi_eski", "hepsi_birden"]
    L += ["| grup | n | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for g in ("col_37", "B_dipte_serit", "S_raf_tepe", "degil_7", "rastgele_400", "R", "X"):
        o = R["B"][g]
        L.append(f"| {g} | {o['n']} | " + " | ".join(f"{o[k]['gecen']}" + (f" / t{o[k]['tanimsiz']}" if o[k]["tanimsiz"] else "") for k in cols) + " |")
    L += ["", f"Fisher iki yanlı (çöl 37 x rastgele), Bonferroni x {R['B']['bonferroni_carpan']}:", "", "| kapı | çöl | rastgele | p | p x Bonf. |", "|---|---|---|---|---|"]
    for k, o in R["B"]["fisher"].items():
        L.append(f"| {k} | {o['col']} | {o['rastgele']} | {_p(o['p'])} | {_p(o['p_bonf'])} |")
    L += ["", "Yeni dört kapının sürekli ölçüleri (q25 / medyan / q75; eşik oynatılmadı):", "",
          "| grup | alt fitil 2. yarı / 1. yarı | gövde oranı | Bollinger son10 / önceki30 | a | uç eğim | a > 0 | uç eğim > 0 | son 5'te EMA üstü | K8 NaN ile geçen |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for g in ("col_37", "B_dipte_serit", "S_raf_tepe", "degil_7", "rastgele_400"):
        o = R["B"][g]; h = o["ham"]
        L.append(f"| {g} | {_qq(h['lw_oran'])} | {_qq(h['govde'])} | {_qq(h['bb_oran'])} | {_qq(h['a'])} | {_qq(h['uc_egim'])} | {o['a_pozitif']} | "
                 f"{o['uc_egim_pozitif']} | {_qq(h['ema_ust'])} | {o['K8_nan_gecen']} |")
    L += ["", "## C) Neden ateşlemiyor: değerlendirilebilen pencerelerde T = bölge sonunda işlevin kendi akışında ilk takılınan şart", ""]
    for g, o in R["C"].items():
        L.append(f"- {g}: " + ", ".join(f"{k} {v}" for k, v in o.items() if v))
    a = R["D"]["alt_kume"]
    L += ["", "## D) V2 ile ilişki (T düzeyi, bütün paket pencereleri)", "",
          f"- değerlendirilen T {a['deger_T']}; V2 geçen T {a['v2_gecen_T']}; V3.1 geçen T {a['v31_gecen_T']}; V3.1 geçip V2 geçmeyen T {a['v31_v2_disi_T']}"]
    with open(Q4_YOL["rapor"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q4(_once=_CK_ONCE_Q4, _dosya="col_qwen_kesif4.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q4()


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
    except (Q4Hata, K3.Q3Hata, K1.QKHata, K2.Q2Hata) as ex:
        q4log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
