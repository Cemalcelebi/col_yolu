# -*- coding: utf-8 -*-
"""
col_qwen_kesif3 — Qwen'in 3. tur 'V2 çöl dedektörü' kodu (find_desert_zones; çapa mantığı; K1-K6), yalnız eğitim PAKETİNDE (KEŞİF-3).
Karar etiketi yok; yalnız sayı. Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol; sınav dosyasının adı bu kaynakta geçmez).
Ağ isteği yok (Qwen'in örnek kullanımındaki ikinci kod bloğu ÇALIŞTIRILMAZ).

BİRİNCİL NESNE: COL_QWEN_R3_YANIT.md içindeki İLK python bloğu, çalışma anında metinden çıkarılır ve exec edilir (aynen işlev).
v2_T: aynı adımların tek T için araçlı yeniden yazımı (tanı: hangi adımda düştüğü). kos, ölçümden önce iki tanım sağlaması koşar:
  (1) LIBRARY'de bütün T'ler ve arka planda son T için 'v2_T GECTI' <=> 'aynen işlev df[0..T] ile T'de ateşledi';
  (2) her pencerede v2_T'nin geçtiği T'lerden Qwen'in birleştirme kuralıyla kurulan bölge listesi = aynen işlevin bütün pencere çıktısı.
  Bir tek uyuşmazlıkta DURUR.
Ortak yardımcılar col_qwen_kesif.py ve col_qwen_kesif2.py'den içe aktarılır; o dosyalar DEĞİŞTİRİLMEZ (kos başında sha denetlenir).

Komutlar:
  python col_qwen_kesif3.py ozsinama   yapay serilerle: aynen işlev çıkarılıp çalışıyor; v2_T = aynen işlev (bütün T); her durum için örnek;
                                       yapay çöl / düşen şerit; geleceğe bakma; kod sağlamlığı (G); rastgele seri sayımı (200 tohum, 600 bar).
  python col_qwen_kesif3.py kos        ön kapı + tanım sağlaması + A-G; SONUC.json, RAPOR.md, SATIR.csv (fiyat yok).
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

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

_CK_ONCE_Q3 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1   # noqa: E402  (R1 yardımcıları; değiştirilmez)
import col_qwen_kesif2 as K2  # noqa: E402  (R2 yardımcıları; değiştirilmez)

q3log = logging.getLogger("col.col_qwen_kesif3")
if not q3log.handlers:
    _h3 = logging.StreamHandler(sys.stderr)
    _h3.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif3: %(message)s", "%H:%M:%S"))
    q3log.addHandler(_h3)
    q3log.setLevel(logging.INFO)
    q3log.propagate = False


class Q3Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / tanım sağlaması / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q3_YOL = {
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_ON_KAYIT.md"),
    "yanit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_YANIT.md"),
    "k1_kod": os.path.abspath(K1.__file__),
    "k2_kod": os.path.abspath(K2.__file__),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_RAPOR.md"),
    "satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R3_KESIF_SATIR.csv"),
}
Q3_YANIT_SHA = "64859433b1fa3d53786e9713291ea9b8323eba623abb6aa344248136e2e60cb0"
Q3_K1_SHA = "d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b"
Q3_K2_SHA = "911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57"
Q3_BLOK_SHA = "8386a2f65a381f051ed4485467ad79dced601889c21a15d3b500b362b938a8b5"   # ilk python bloğunun sha256'sı (ozsinama ile doğrulanır)
Q3_L = 250
# Qwen'in kodundaki sabitler (aynen; v2_T ve D bunları kullanır)
Q3_ESIK = {"W_min": 60, "capa_sira": 2, "m_alt": 0.05, "m_ust": 0.55, "on_n": 30, "on_min": 10, "K1": 0.70, "K2": 1.12,
           "K45_alt": 1.000, "K45_ust": 1.20, "son_pay": 0.20, "K6_bant": 0.25, "K6_n": 4, "K3": 0.40}
Q3_DURUM = ["W_KISA", "CAPA_BASTA", "M_DISI", "ON_KISA", "K1", "K2", "K45", "K6", "GECTI"]
Q3_D_KAPI = ["m_ok", "on_ok", "K1", "K2", "K3", "K45", "K6"]
Q3_RS = {"n": 200, "N": 600, "sig": 0.03}


def _f(x):
    return K1._f(x)


# ================================================================ 1) aynen işlev (yanıttan çıkarılır)
def qwen_blok() -> str:
    metin = open(K1._kapi_yol(Q3_YOL["yanit"]), encoding="utf-8").read()
    m = re.search(r"```python\n(.*?)```", metin, flags=re.S)
    if not m:
        raise Q3Hata("yanıtta python bloğu yok")
    return m.group(1)


_QF: Dict[str, Callable] = {}


def qwen_islev() -> Callable:
    """İLK python bloğunu exec eder; find_desert_zones döner. Blok sha'sı sabitle denetlenir; blokta ağ / dosya çağrısı yok (denetlenir)."""
    if "f" not in _QF:
        b = qwen_blok()
        sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
        if sh != Q3_BLOK_SHA:
            raise Q3Hata(f"Qwen bloğunun sha'sı beklenen değil: {sh}")
        if re.search(r"yfinance|requests|urllib|open\(|socket|subprocess|os\.", b):
            raise Q3Hata("Qwen bloğunda ağ / dosya / süreç çağrısı var: çalıştırılmaz")
        ns: Dict[str, Any] = {}
        exec(compile(b, "<COL_QWEN_R3_YANIT.md:blok1>", "exec"), ns)   # noqa: S102  (Qwen'in işlevi aynen)
        _QF["f"] = ns["find_desert_zones"]
    return _QF["f"]


def df_yap(o, h, l, c, v) -> pd.DataFrame:
    """V1: sütunlar open / high / low / close / volume, RangeIndex 0..n-1."""
    return pd.DataFrame({"open": np.asarray(o, float), "high": np.asarray(h, float), "low": np.asarray(l, float),
                         "close": np.asarray(c, float), "volume": np.asarray(v, float)})


def q_cagir(df: pd.DataFrame, L: int = Q3_L) -> List[Dict[str, int]]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return qwen_islev()(df, L=L)


def q_ates_T(df: pd.DataFrame, T: int, L: int = Q3_L) -> Optional[Dict[str, int]]:
    """V3: df[0..T] ile çağrılır; son bölgenin end'i T ise o bölge döner, değilse None."""
    z = q_cagir(df.iloc[:T + 1].copy(), L)
    if z and int(z[-1]["end"]) == T:
        return {k: int(v) for k, v in z[-1].items()}
    return None


# ================================================================ 2) v2_T: araçlı yeniden yazım (V4)
def hazirla(df: pd.DataFrame) -> Dict[str, np.ndarray]:
    H, Lo, C, V = (df[k].to_numpy(float) for k in ("high", "low", "close", "volume"))
    with np.errstate(invalid="ignore"):
        gecerli = (H > Lo) & (V > 0)
    pc = np.r_[np.nan, C[:-1]]
    with np.errstate(invalid="ignore"):
        tr = np.maximum(H - Lo, np.maximum(np.abs(H - pc), np.abs(Lo - pc)))
    if len(tr):
        tr[0] = H[0] - Lo[0]
    return {"H": H, "L": Lo, "C": C, "V": V, "gec": gecerli, "tr": tr, "vi": np.flatnonzero(gecerli), "n": len(H)}


def _nanmed(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(np.nanmedian(x)) if len(x) else math.nan


def _nanmin(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(np.nanmin(x)) if len(x) else math.nan


def _nanmax(x):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(np.nanmax(x)) if len(x) else math.nan


def v2_T(Pq: Dict[str, np.ndarray], T: int, L: int = Q3_L) -> Dict[str, Any]:
    """Qwen'in döngüsünün T adımı (yalnız 0..T barları). Durum: T_DISI (T < L; işlev bu T'yi değerlendirmez), W_KISA, CAPA_BASTA,
    M_DISI, ON_KISA, K1, K2, K45, K6, GECTI. Kodla birebir: çapa = W'daki ilk en düşük low; 'W'nun ilk 3 barı' kodda s < W.index[2]."""
    if T < L or T >= Pq["n"]:
        return {"durum": "T_DISI"}
    vi = Pq["vi"]; vi = vi[vi <= T]
    wv = vi[-L:]
    if len(wv) < Q3_ESIK["W_min"]:
        return {"durum": "W_KISA"}
    s = int(wv[int(np.argmin(Pq["L"][wv]))])
    R: Dict[str, Any] = {"s": s}
    if s < wv[Q3_ESIK["capa_sira"]]:
        return dict(R, durum="CAPA_BASTA")
    zv = vi[vi >= s]; m = len(zv); R["m"] = m
    if m < (Q3_ESIK["m_alt"] * L) or m > (Q3_ESIK["m_ust"] * L):
        return dict(R, durum="M_DISI")
    pv = vi[vi < s][-Q3_ESIK["on_n"]:]
    if len(pv) < Q3_ESIK["on_min"]:
        return dict(R, durum="ON_KISA")
    mz, mp = _nanmed(Pq["tr"][zv]), _nanmed(Pq["tr"][pv]); R["k1"] = mz / mp if mp else math.nan
    if mz > (Q3_ESIK["K1"] * mp):
        return dict(R, durum="K1")
    minz = _nanmin(Pq["L"][zv]); r2 = _nanmax(Pq["C"][pv]) / minz; R["k2"] = r2
    if r2 < Q3_ESIK["K2"]:
        return dict(R, durum="K2")
    cnt = math.ceil(Q3_ESIK["son_pay"] * m)
    r45 = _nanmin(Pq["L"][zv[-cnt:]]) / minz; R["k45"] = r45
    if not (Q3_ESIK["K45_alt"] < r45 <= Q3_ESIK["K45_ust"]):
        return dict(R, durum="K45")
    thr = minz + Q3_ESIK["K6_bant"] * (_nanmax(Pq["H"][zv]) - minz)
    with np.errstate(invalid="ignore"):
        tc = int(np.sum(Pq["L"][zv] <= thr))
    R["k6"] = tc
    if tc < Q3_ESIK["K6_n"]:
        return dict(R, durum="K6")
    return dict(R, durum="GECTI")


def birlestir(gecen: List[Dict[str, int]]) -> List[Dict[str, int]]:
    """Qwen'in birleştirme kuralının yeniden yazımı (tanım sağlaması 2): gecen = T sırasıyla [{'s','T','m'}]."""
    z: List[Dict[str, int]] = []
    for g in gecen:
        if not z:
            z.append({"start": g["s"], "end": g["T"], "length": g["m"]})
        else:
            son = z[-1]
            if son["start"] <= g["s"] <= son["end"]:
                if g["T"] > son["end"]:
                    son["end"] = g["T"]; son["length"] = son["end"] - son["start"] + 1
            else:
                z.append({"start": g["s"], "end": g["T"], "length": g["m"]})
    return z


def v2_tum(Pq, L: int = Q3_L) -> List[Dict[str, Any]]:
    return [dict(v2_T(Pq, T, L), T=T) for T in range(L, Pq["n"])]


# ================================================================ 3) D: kapılar verilen bölgede (Z = [s, T]; Qwen geçerliliği)
def d_kapilar(Pq, s: int, T: int, L: int = Q3_L) -> Dict[str, Any]:
    vi = Pq["vi"]; zv = vi[(vi >= s) & (vi <= T)]; pv = vi[vi < s][-Q3_ESIK["on_n"]:]
    m = len(zv); R: Dict[str, Any] = {"m": m, "on": int(len(pv))}
    R["m_ok"] = bool(not (m < (Q3_ESIK["m_alt"] * L) or m > (Q3_ESIK["m_ust"] * L)))
    R["on_ok"] = bool(len(pv) >= Q3_ESIK["on_min"])
    if m == 0:
        for k in ("K1", "K2", "K3", "K45", "K6"):
            R[k] = None
        return R
    minz = _nanmin(Pq["L"][zv])
    if len(pv):
        mp = _nanmed(Pq["tr"][pv]); R["k1"] = _nanmed(Pq["tr"][zv]) / mp if mp else None
        R["k2"] = _nanmax(Pq["C"][pv]) / minz
    else:
        R["k1"] = R["k2"] = None
    R["K1"] = None if R["k1"] is None or not math.isfinite(R["k1"]) else bool(R["k1"] <= Q3_ESIK["K1"])
    R["K2"] = None if R["k2"] is None or not math.isfinite(R["k2"]) else bool(R["k2"] >= Q3_ESIK["K2"])
    R["k3"] = (int(zv[int(np.argmin(Pq["L"][zv]))]) - s) / (m - 1) if m > 1 else None
    R["K3"] = None if R["k3"] is None else bool(R["k3"] <= Q3_ESIK["K3"])
    cnt = math.ceil(Q3_ESIK["son_pay"] * m)
    R["k45"] = _nanmin(Pq["L"][zv[-cnt:]]) / minz
    R["K45"] = bool(Q3_ESIK["K45_alt"] < R["k45"] <= Q3_ESIK["K45_ust"])
    thr = minz + Q3_ESIK["K6_bant"] * (_nanmax(Pq["H"][zv]) - minz)
    R["k6"] = int(np.sum(Pq["L"][zv] <= thr)); R["K6"] = bool(R["k6"] >= Q3_ESIK["K6_n"])
    R["hepsi"] = bool(all(R[k] is True for k in Q3_D_KAPI))
    return R


# ================================================================ 4) ÖZ SINAMA
def _seri(l, ar, v=None, clv=0.5):
    l = np.asarray(l, float); ar = np.broadcast_to(np.asarray(ar, float), l.shape).copy()
    h = l + ar
    return df_yap(l + (1 - clv) * ar, h, l, l + clv * ar, np.ones(len(l)) if v is None else v)


def yapay_col3(N: int = 370, tohum: int = 3, dusen: bool = False) -> pd.DataFrame:
    """0..149 ~100 yatay; 150..249 sert düşüş (100 -> 40, geniş mum); 250..N-1 dipte dar şerit: dip şeridin başında,
    sonra hafif yükselen yuvarlak taban (dusen=True: şerit sonuna kadar yeni dip)."""
    r = np.random.default_rng(tohum)
    p1 = 100 * np.exp(np.cumsum(r.normal(0, 0.004, 150)))
    p2 = p1[-1] * (40 / p1[-1]) ** (np.arange(1, 101) / 100)
    M = N - 250; x = np.arange(M) / (M - 1)
    p3 = 40 * (1 - 0.06 * x) if dusen else 40 * (1 + 0.05 * x ** 2)
    l = np.r_[p1 * 0.995, p2 * 0.985, p3]
    ar = np.r_[p1 * 0.01, p2 * 0.03, p3 * 0.01]
    return _seri(l, ar)


def ozsinama(rastgele: bool = True) -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        q3log.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise Q3Hata(f"öz sınama KALDI: {ad} (ham {ham})")

    # aynen işlev
    b = qwen_blok(); sh = hashlib.sha256(b.encode("utf-8")).hexdigest()
    iddia("ilk python bloğu çıkarıldı (sha)", sh[:16], sh == Q3_BLOK_SHA)
    f = qwen_islev()
    iddia("aynen işlev çalışıyor (yapay çöl)", len(q_cagir(yapay_col3())), callable(f))

    def uyum(df, ad):
        """v2_T ile aynen işlev bütün T'lerde: (a) df[0..T] ile V3 ateşleme; (b) birleştirme eşitliği."""
        Pq = hazirla(df); V = v2_tum(Pq)
        fark = [x["T"] for x in V if (x["durum"] == "GECTI") != (q_ates_T(df, x["T"]) is not None)]
        bz = birlestir([{"s": x["s"], "T": x["T"], "m": x["m"]} for x in V if x["durum"] == "GECTI"])
        qz = [{k: int(v) for k, v in z.items()} for z in q_cagir(df)]
        iddia(f"v2_T = aynen işlev, bütün T ({ad})", {"T": len(V), "gecen": sum(x['durum'] == 'GECTI' for x in V), "fark": fark[:5],
                                                       "birlesik_esit": bz == qz}, not fark and bz == qz)
        return V

    # durum örnekleri (T = son bar)
    def durum_ornek(ad, df, bekl, T=None):
        Pq = hazirla(df); T = len(df) - 1 if T is None else T; r = v2_T(Pq, T)
        iddia(f"durum {bekl}: {ad}", {k: (_f(v) if not isinstance(v, str) else v) for k, v in r.items()}, r["durum"] == bekl)
        return r
    N = 300
    v = np.ones(N); v[:250] = 0
    durum_ornek("son 250 bar içinde 50 geçerli bar", _seri(np.full(N, 10.0) + np.arange(N) * 0.01, 0.1, v=v), "W_KISA")
    durum_ornek("sürekli yükselen seri (dip W'nun ilk barında)", _seri(10 + np.arange(N) * 0.05, 0.1), "CAPA_BASTA")
    l = 10 + np.arange(N) * 0.05; l[51] = 5.0
    durum_ornek("dip W'nun 2. barında (kodda s < W.index[2])", _seri(l, 0.1), "CAPA_BASTA")
    l = 10 + np.arange(N) * 0.05; l[52] = 5.0
    durum_ornek("dip W'nun 3. barında: kod çapayı kabul eder, m 248 > 137,5", _seri(l, 0.1), "M_DISI")
    durum_ornek("hâlâ düşen seri (dip son barda, m = 1)", _seri(30 - np.arange(N) * 0.05, 0.1), "M_DISI")
    v = np.ones(N); v[:190] = 0
    l = np.full(N, 20.0); l[195] = 10.0
    durum_ornek("çapadan önce 5 geçerli bar", _seri(l, 0.5, v=v), "ON_KISA")
    l = np.r_[np.linspace(30, 20, 200), np.full(100, 20.0)]; l[200] = 19.0
    durum_ornek("bölge mumları öncekiyle aynı boyda", _seri(l, 0.5), "K1")
    l = np.r_[np.linspace(21, 20, 200), np.full(100, 20.2)]; l[200] = 19.8
    durum_ornek("önceki 30 bar en yüksek kapanışı dipten %5 yukarıda", _seri(l, np.r_[np.full(200, 1.0), np.full(100, 0.1)]), "K2")
    l = np.r_[np.full(170, 60.0), np.linspace(60, 40, 30), np.linspace(40, 60, 100)]
    durum_ornek("V dönüşü (son %20 dibi dipten %40 yukarıda)", _seri(l, np.r_[np.full(200, 2.0), np.full(100, 0.3)]), "K45")
    l = np.r_[np.full(170, 60.0), np.linspace(60, 40, 30), np.full(100, 42.0)]; l[200] = 38.0
    durum_ornek("tek iğne dip, sonra dar yatay (dokunuş 1)", _seri(l, np.r_[np.full(200, 2.0), np.full(100, 0.4)]), "K6")
    C = yapay_col3()
    durum_ornek("yapay çöl", C, "GECTI")

    # yapay çöl ateşler; düşen şerit ateşlemez; uyum bütün T
    Vc = uyum(C, "yapay çöl")
    a = q_ates_T(C, len(C) - 1)
    iddia("aynen işlev yapay çölde T = son barda ateşler (gömülü şerit 250..N-1 ile IoU)",
          {"start": a and a["start"], "end": a and a["end"], "iou": _f(K1.iou(a["start"], a["end"], 250, len(C) - 1)) if a else None}, a is not None)
    D = yapay_col3(dusen=True)
    uyum(D, "düşen şerit")
    iddia("aynen işlev hâlâ düşen şeritte T = son barda ateşlemez", v2_T(hazirla(D), len(D) - 1)["durum"], q_ates_T(D, len(D) - 1) is None)
    R7 = K2.rastgele_seri(7, Q3_RS["N"], Q3_RS["sig"])
    uyum(df_yap(R7["o"], R7["h"], R7["l"], R7["c"], R7["v"]), "rastgele seri tohum 7")
    # geleceğe bakma: df[0..T] ile df[0..T+k]'de T'deki karar aynı (v2_T ve aynen işlev birleştirmesi)
    T = len(C) - 1; r = np.random.default_rng(K1.QK_TOHUM)       # ateşleyen T
    Cx = pd.concat([C.iloc[:T + 1], df_yap(r.uniform(1, 200, 60), np.full(60, 300.0), np.full(60, 0.5), r.uniform(1, 200, 60), r.uniform(0.1, 9, 60))],
                   ignore_index=True)
    k1_, k2_ = v2_T(hazirla(C.iloc[:T + 1].copy()), T), v2_T(hazirla(Cx), T)
    iddia("geleceğe bakma: v2_T kararı T sonrası değişince aynı", {"kisa": k1_["durum"], "uzun": k2_["durum"]}, k1_ == k2_ and k1_["durum"] == "GECTI")
    gq = [z for z in q_cagir(Cx) if z["end"] <= T]
    gk = q_cagir(C.iloc[:T + 1].copy())
    iddia("geleceğe bakma: aynen işlevin T'ye kadarki bölgeleri T sonrası eklenince aynı (bitişi T'yi aşmayanlar)",
          {"kisa": len(gk), "uzun_T_e_kadar": len(gq), "uzun_ilk_bolge": q_cagir(Cx)[:1]},
          gq == gk[:len(gq)] and len(gq) >= len(gk) - 1 and q_ates_T(Cx, T) == q_ates_T(C, T) and q_ates_T(C, T) is not None)

    # G) kod sağlamlığı (bilgi)
    G: Dict[str, Any] = {}
    Ct = C.copy(); Ct.index = pd.date_range("2020-01-01", periods=len(Ct), freq="B")
    try:
        z = q_cagir(Ct); G["tarih_indeksi"] = f"hata yok; {len(z)} bölge döndü"
    except Exception as ex:   # bilgi: Qwen'in örnek kullanımı tarih indeksli df verir
        G["tarih_indeksi"] = f"{type(ex).__name__}: {str(ex)[:160]}"
    Cn = C.copy(); Cn.iloc[340, :] = np.nan
    try:
        zn = q_cagir(Cn); z0 = q_cagir(C)
        G["nan_satir"] = f"hata yok; {len(zn)} bölge (NaN'sız {len(z0)}); son bölge NaN'lı {zn[-1] if zn else None} / NaN'sız {z0[-1] if z0 else None}"
    except Exception as ex:
        G["nan_satir"] = f"{type(ex).__name__}: {str(ex)[:160]}"
    try:
        G["uzunluk_250"] = f"len 250: {q_cagir(C.iloc[:250].copy())}; len 251: {len(q_cagir(C.iloc[:251].copy()))} bölge"
    except Exception as ex:
        G["uzunluk_250"] = f"{type(ex).__name__}: {str(ex)[:160]}"
    S["G_kod_saglamligi"] = G
    q3log.info("G: %s", G)

    kay = open(os.path.abspath(__file__), encoding="utf-8").read()
    iddia("kaynakta sınav dosyası adı yok", ("sinav" + "_bars") in kay, ("sinav" + "_bars") not in kay)

    if rastgele:
        at, any_, tot_T, tot_at = 0, 0, 0, 0
        huni = {d: 0 for d in Q3_DURUM}
        for t in range(Q3_RS["n"]):
            R = K2.rastgele_seri(t, Q3_RS["N"], Q3_RS["sig"])
            df = df_yap(R["o"], R["h"], R["l"], R["c"], R["v"])
            Pq = hazirla(df); V = v2_tum(Pq)
            z = q_cagir(df)
            any_ += int(bool(z)); at += int(bool(z) and z[-1]["end"] == len(df) - 1)
            tot_T += len(V); tot_at += sum(x["durum"] == "GECTI" for x in V)
            huni[V[-1]["durum"]] += 1
            if (V[-1]["durum"] == "GECTI") != bool(z and z[-1]["end"] == len(df) - 1):
                raise Q3Hata(f"rastgele seri {t}: v2_T ile aynen işlev son T'de uyuşmuyor")
        S["rastgele_seri"] = {"tohum": Q3_RS["n"], "bar": Q3_RS["N"], "oynaklik": Q3_RS["sig"], "son_T_atesleme": at,
                              "son_T_pay": _f(at / Q3_RS["n"]), "en_az_bir_bolge": any_, "en_az_bir_bolge_pay": _f(any_ / Q3_RS["n"]),
                              "deger_T": tot_T, "ateşleyen_T": tot_at, "bin_T_basina": _f(1000 * tot_at / tot_T), "huni_son_T": huni}
        q3log.info("rastgele seri: %s", S["rastgele_seri"])
    return S


# ================================================================ 5) ÖN KAPI
def on_kapi3() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    for ad, yol, bek in (("paket_sha", K1.QK_YOL["paket"], K1.QK_PAKET_SHA), ("yanit_sha", Q3_YOL["yanit"], Q3_YANIT_SHA),
                         ("k1_sha", Q3_YOL["k1_kod"], Q3_K1_SHA), ("k2_sha", Q3_YOL["k2_kod"], Q3_K2_SHA)):
        s = K1._sha(yol)
        if s != bek:
            raise Q3Hata(f"{ad} tutmuyor ({yol}): {s}")
        Z[ad] = s
    IZ_KARNE.ik_kontrol_kapisi(Q3_YOL["onkayit"])
    rel = os.path.relpath(Q3_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise Q3Hata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise Q3Hata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", open(Q3_YOL["onkayit"], encoding="utf-8").read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise Q3Hata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["blok_sha"] = hashlib.sha256(qwen_blok().encode("utf-8")).hexdigest()
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 6) ÖLÇÜM
def _q(x, qs=(25, 50, 75)) -> Dict[str, Any]:
    x = np.array([v for v in x if v is not None and np.isfinite(v)], float)
    return {"n": int(len(x)), **{f"q{q}": (_f(np.percentile(x, q)) if len(x) else None) for q in qs}}


def kos() -> Dict[str, Any]:
    from scipy.stats import fisher_exact
    Z = on_kapi3()
    q3log.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    bars, wins, es = K1.paket_yukle()
    DF: Dict[str, pd.DataFrame] = {}; OK: Dict[str, np.ndarray] = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise Q3Hata(f"{w}: bar numaraları ardışık değil")
        DF[w] = df_yap(g.o, g.h, g.l, g.c, g.v); OK[w] = g.ok.to_numpy() == 1
    W = wins.copy(); W["grup"] = [K1._grup(r, es) for r in W.itertuples()]
    SL = K2.sozde_uzunluk(W)
    satir: List[Dict[str, Any]] = []; uyari: List[str] = []
    sag = {"lib_T": 0, "bg_son_T": 0, "birlesik_pencere": 0}
    ok_fark = {"ok0_qgecerli": 0, "ok1_qgecersiz": 0}
    for r in W.itertuples():
        df = DF[r.win_id]; N = len(df); Pq = hazirla(df)
        ok_fark["ok0_qgecerli"] += int(np.sum(~OK[r.win_id] & Pq["gec"])); ok_fark["ok1_qgecersiz"] += int(np.sum(OK[r.win_id] & ~Pq["gec"]))
        V = v2_tum(Pq)
        qz = [{k: int(v) for k, v in z.items()} for z in q_cagir(df)]
        bz = birlestir([{"s": x["s"], "T": x["T"], "m": x["m"]} for x in V if x["durum"] == "GECTI"])
        if bz != qz:      # tanım sağlaması 2
            raise Q3Hata(f"TANIM SAĞLAMASI (birleştirme) {r.win_id}: v2_T {bz[:3]} / aynen işlev {qz[:3]}")
        sag["birlesik_pencere"] += 1
        kisa = N <= Q3_L
        base = {"win_id": r.win_id, "lib_key": es[r.win_id]["lib_key"] if r.family == "LIBRARY" else None, "family": r.family, "label": r.label,
                "grup": r.grup, "reader2": r.reader2_view if isinstance(r.reader2_view, str) else None, "ssg": r.same_stock_group,
                "n_bars": N, "kisa": kisa, "deger_T": len(V), "atesleyen_T": int(sum(x["durum"] == "GECTI" for x in V)), "bolge_say": len(qz)}
        son = V[-1] if V else {"durum": "KISA"}
        d = dict(base, durum=son["durum"], capa=son.get("s"), m=son.get("m"))
        # T = son bar (V3): aynen işlev bütün pencere çıktısının son bölgesi (işlev T'ye kadar nedensel; sağlama 1 ve 2 bunu sınar)
        a = qz[-1] if (qz and qz[-1]["end"] == N - 1) else None
        d["T_ates"] = a is not None
        if a:
            d.update({"b_start": a["start"], "b_end": a["end"], "b_len": a["end"] - a["start"] + 1})
        # varyantlar (bilgi; yalnız T = son bar ateşleme)
        dv = df.copy(); dv.loc[~OK[r.win_id], "volume"] = 0.0
        zv = q_cagir(dv); d["var_ok_T_ates"] = bool(zv and zv[-1]["end"] == N - 1)
        if kisa and N >= 2:
            zk = q_cagir(df, L=N - 1); d["var_kisaL_T_ates"] = bool(zk and zk[-1]["end"] == N - 1)
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            if e != N - 1:
                uyari.append(f"{r.win_id}: bölge sonu pencere sonu değil")
            d.update({"kume": "LIB_BOLGE", "rs": s, "re": e, "L": e - s + 1})
            # tanım sağlaması 1: bütün T'lerde aynen işlev df[0..T]
            for x in V:
                q = q_ates_T(df, x["T"])
                if (x["durum"] == "GECTI") != (q is not None):
                    raise Q3Hata(f"TANIM SAĞLAMASI {r.win_id} T={x['T']}: v2_T {x['durum']} / aynen işlev {'ateş' if q else 'yok'}")
                sag["lib_T"] += 1
            if a:
                d["iou"] = _f(K1.iou(a["start"], a["end"], s, e)); d["bas_hata"] = int(a["start"] - s)
            d["en_iyi_iou"] = _f(max((K1.iou(z["start"], z["end"], s, e) for z in qz), default=0.0)) if qz else None
            ici = [x for x in V if s <= x["T"] <= e]
            ilk = next((x["T"] for x in ici if x["durum"] == "GECTI"), None)
            d["bolge_ici_deger_T"] = len(ici); d["bolge_ici_ates_T"] = int(sum(x["durum"] == "GECTI" for x in ici))
            d["ilk_ates_konum"] = _f((ilk - s) / (e - s)) if ilk is not None and e > s else None
            if son.get("s") is not None:
                d["capa_ici"] = bool(s <= son["s"] <= e); d["capa_eksi_bas"] = int(son["s"] - s)
            D_ = d_kapilar(Pq, s, e)
            for k, v_ in D_.items():
                d[f"D_{k}"] = _f(v_) if not isinstance(v_, bool) else v_
            satir.append(d)
        else:
            d["kume"] = "BG"
            L_ = SL[r.win_id]
            if L_ is not None:
                s, e = N - L_, N - 1
                d.update({"rs": s, "re": e, "L": L_})
                D_ = d_kapilar(Pq, s, e)
                for k, v_ in D_.items():
                    d[f"D_{k}"] = _f(v_) if not isinstance(v_, bool) else v_
            if V:   # tanım sağlaması 1 (arka plan: son T)
                q = q_ates_T(df, N - 1)
                if (V[-1]["durum"] == "GECTI") != (q is not None):
                    raise Q3Hata(f"TANIM SAĞLAMASI {r.win_id} son T: v2_T {V[-1]['durum']} / aynen işlev {'ateş' if q else 'yok'}")
                sag["bg_son_T"] += 1
            satir.append(d)
    q3log.info("tanım sağlaması geçti: %s", sag)

    R: Dict[str, Any] = {"meta": Z, "uyari": uyari, "tanim_saglamasi": sag, "ok_fark": ok_fark, "esik": Q3_ESIK}
    lb = [x for x in satir if x["kume"] == "LIB_BOLGE"]
    ly = [x for x in lb if x["label"] == "LIB_YES"]; ln = [x for x in lb if x["label"] == "LIB_NO"]
    r2 = {rv: [x for x in ly if x["reader2"] == rv] for rv in "BRSX"}
    bg = [x for x in satir if x["kume"] == "BG"]
    bgg = {g: [x for x in bg if x["grup"] == g] for g in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}

    def huni(rows):
        return {dd: int(sum(1 for x in rows if x["durum"] == dd)) for dd in Q3_DURUM + ["KISA", "T_DISI"]}

    def a_ozet(rows):
        at = [x for x in rows if x["T_ates"]]; nk = sum(1 for x in rows if not x["kisa"])
        return {"n": len(rows), "kisa": len(rows) - nk, "kisa_haric": nk, "atesledi": len(at), "b_len": _q([x["b_len"] for x in at], (0, 50, 100)),
                "iou": _q([x["iou"] for x in at]), "bas_hata": _q([x["bas_hata"] for x in at]), "iou50": int(sum(1 for x in at if x["iou"] >= 0.5)),
                "huni_ateslemeyen": huni([x for x in rows if not x["T_ates"]]),
                "var_ok_atesledi": int(sum(1 for x in rows if x["var_ok_T_ates"])),
                "var_kisaL_atesledi": int(sum(1 for x in rows if x.get("var_kisaL_T_ates"))), "var_kisaL_n": int(sum(1 for x in rows if x["kisa"]))}
    A = {"LIB_YES": a_ozet(ly), "LIB_NO": a_ozet(ln), **{f"LIB_YES_r2_{rv}": a_ozet(r2[rv]) for rv in r2}}
    R["A"] = A

    def b_ozet(rows):
        return {"n": len(rows), "kisa": int(sum(1 for x in rows if x["kisa"])), "en_az_bir_bolge": int(sum(1 for x in rows if x["bolge_say"] > 0)),
                "en_iyi_iou": _q([x["en_iyi_iou"] for x in rows if x["en_iyi_iou"] is not None]),
                "en_iyi_iou50": int(sum(1 for x in rows if (x["en_iyi_iou"] or 0) >= 0.5)),
                "bolge_icinde_ates_eden": int(sum(1 for x in rows if x["bolge_ici_ates_T"] > 0)),
                "ilk_ates_konum": _q([x["ilk_ates_konum"] for x in rows]),
                "bolge_ici_ates_T": int(sum(x["bolge_ici_ates_T"] for x in rows)), "bolge_ici_deger_T": int(sum(x["bolge_ici_deger_T"] for x in rows))}
    R["B"] = {"LIB_YES": b_ozet(ly), "LIB_NO": b_ozet(ln), **{f"LIB_YES_r2_{rv}": b_ozet(r2[rv]) for rv in r2}}

    def c_ozet(rows):
        n_ = len(rows); k_ = sum(1 for x in rows if x["kisa"]); at = sum(1 for x in rows if x["T_ates"])
        dt = sum(x["deger_T"] for x in rows); atT = sum(x["atesleyen_T"] for x in rows)
        bir = sum(1 for x in rows if x["bolge_say"] > 0)
        return {"n": n_, "kisa": k_, "atesledi": at, "pay": _f(at / n_) if n_ else None, "pay_kisa_haric": _f(at / (n_ - k_)) if n_ > k_ else None,
                "huni": huni(rows), "en_az_bir_bolge": bir, "en_az_bir_bolge_pay": _f(bir / n_) if n_ else None,
                "en_az_bir_bolge_pay_kisa_haric": _f(bir / (n_ - k_)) if n_ > k_ else None,
                "deger_T_medyan": _f(np.median([x["deger_T"] for x in rows])) if rows else None, "deger_T": dt, "atesleyen_T": atT,
                "bin_T_basina": _f(1000 * atT / dt) if dt else None, "var_ok_atesledi": int(sum(1 for x in rows if x["var_ok_T_ates"])),
                "var_kisaL_atesledi": int(sum(1 for x in rows if x.get("var_kisaL_T_ates")))}
    R["C"] = {"hepsi": c_ozet(bg), **{g: c_ozet(v_) for g, v_ in bgg.items()}, "qwen_r1_hedef": "arka planda %2-5 ateşleme",
              "qwen_r3_iddia": "çapa mantığı rastgele düzlüklerde yanlış alarmı engeller"}

    def d_say(rows):
        o = {"n": len(rows)}
        for k in Q3_D_KAPI + ["hepsi"]:
            o[k] = {"gecen": int(sum(1 for x in rows if x.get(f"D_{k}") is True)), "tanimsiz": int(sum(1 for x in rows if x.get(f"D_{k}") is None))}
        return o
    bgd = [x for x in bg if x.get("L") is not None]
    Dd = {"LIB_YES": d_say(ly), "LIB_NO": d_say(ln), **{f"LIB_YES_r2_{rv}": d_say(r2[rv]) for rv in r2},
          "BG_hepsi": d_say(bgd), **{g: d_say([x for x in v_ if x.get("L") is not None]) for g, v_ in bgg.items()}}
    fis = {}
    for k in ["K1", "K2", "K3", "K45", "K6", "hepsi"]:
        a1 = Dd["LIB_YES"][k]["gecen"]; b1 = Dd["BG_hepsi"][k]["gecen"]
        _, p = fisher_exact([[a1, len(ly) - a1], [b1, len(bgd) - b1]], alternative="two-sided")
        fis[k] = {"lib_yes": f"{a1}/{len(ly)}", "bg": f"{b1}/{len(bgd)}", "p": float(p), "p_x5": float(min(1.0, 5 * p)) if k != "hepsi" else None}
    Dd["fisher"] = fis
    Dd["ham"] = {grp: {k: _q([x.get(f"D_{k}") for x in rows], (10, 25, 50, 75, 90)) for k in ("k1", "k2", "k45", "k6", "k3")}
                 for grp, rows in (("LIB_YES", ly), ("BG", bgd))}
    R["D"] = Dd

    def e_ozet(rows):
        rr = [x for x in rows if not x["kisa"] and x.get("capa_ici") is not None]
        once = [x for x in rr if x["capa_eksi_bas"] < 0]
        return {"n": len(rr), "capa_bolge_ici": int(sum(1 for x in rr if x["capa_ici"])), "capa_eksi_bas": _q([x["capa_eksi_bas"] for x in rr]),
                "capa_once": len(once), "capa_once_bar": _q([-x["capa_eksi_bas"] for x in once]),
                "capa_sonra": int(sum(1 for x in rr if x["capa_eksi_bas"] > (x["re"] - x["rs"])))}
    R["E"] = {"LIB_YES": e_ozet(ly), "LIB_NO": e_ozet(ln), **{f"LIB_YES_r2_{rv}": e_ozet(r2[rv]) for rv in r2}}
    R["F"] = {"n_hisse": len({x["ssg"] for x in ly}), "atesledi": len({x["ssg"] for x in ly if x["T_ates"]}),
              "iou50": len({x["ssg"] for x in ly if x.get("iou") is not None and x["iou"] >= 0.5}),
              "kisa_haric_hisse": len({x["ssg"] for x in ly if not x["kisa"]})}
    R["G"] = ozsinama(rastgele=False)["G_kod_saglamligi"]

    S = pd.DataFrame(satir)
    if [c for c in S.columns if c in ("open", "high", "low", "close", "volume", "o", "h", "l", "c", "v")]:
        raise Q3Hata("satır dosyasında fiyat sütunu")
    S.to_csv(Q3_YOL["satir"], index=False)
    with open(Q3_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1, default=_f)
    os.replace(Q3_YOL["sonuc"] + ".gecici", Q3_YOL["sonuc"])
    rapor_yaz(R)
    q3log.info("yazıldı: %s, %s, %s", Q3_YOL["sonuc"], Q3_YOL["rapor"], Q3_YOL["satir"])
    return R


def _p(x):
    return "-" if x is None else f"{x:.3g}"


def rapor_yaz(R: Dict[str, Any]) -> None:
    A, B, C, D, E, F, G = (R[k] for k in "ABCDEFG")
    L = ["# COL_QWEN R3 — keşif ölçümü (Qwen'in V2 dedektör kodu aynen; eğitim paketi; saklı sınav açılmadı)", "",
         f"Paket sha {R['meta']['paket_sha'][:12]} · kod sha {R['meta']['kod_sha'][:12]} · Qwen bloğu sha {R['meta']['blok_sha'][:12]} · ön kayıt commit "
         f"{R['meta']['onkayit_commit'][:10]} ({R['meta']['onkayit_commit_zaman']}) · koşu {R['meta']['kos_zaman']}", "",
         f"Tanım sağlaması: LIBRARY {R['tanim_saglamasi']['lib_T']} T, arka plan {R['tanim_saglamasi']['bg_son_T']} son T, birleştirme {R['tanim_saglamasi']['birlesik_pencere']} pencere: hepsi uyuştu. "
         f"ok bayrağı ile Qwen geçerliliği farkı: ok 0 / Qwen-geçerli {R['ok_fark']['ok0_qgecerli']}, ok 1 / Qwen-geçersiz {R['ok_fark']['ok1_qgecersiz']} bar.", "",
         "Yalnız sayı; karar etiketi yok. Örneklem küçük: LIB_NO 7, R 4, X 3. KISA (len <= 250, işlev hiçbir T'yi değerlendirmez) her tabloda ayrı.", "",
         "## A) LIBRARY, T = bölge sonu", "", "| grup | n | KISA | ateşledi | bölge uzunluğu min/med/max | IoU q25/med/q75 | baş. hatası q25/med/q75 | IoU>=0,5 | var. ok | var. kısa L |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    gr = ["LIB_YES", "LIB_NO"] + [f"LIB_YES_r2_{rv}" for rv in "BRSX"]
    for ad in gr:
        o = A[ad]; b = o["b_len"]; i = o["iou"]; h = o["bas_hata"]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {b['q0']}/{b['q50']}/{b['q100']} | {i['q25']}/{i['q50']}/{i['q75']} | "
                 f"{h['q25']}/{h['q50']}/{h['q75']} | {o['iou50']} | {o['var_ok_atesledi']} | {o['var_kisaL_atesledi']}/{o['var_kisaL_n']} |")
    L += ["", "Durum hunisi (ateşlemeyenler, T = son bar): " + "; ".join(f"{ad}: " + ", ".join(f"{k} {v}" for k, v in A[ad]["huni_ateslemeyen"].items() if v) for ad in ("LIB_YES", "LIB_NO")), "",
          "## B) LIBRARY, işlev bütün pencerede", "", "| grup | n | KISA | en az bir bölge | en iyi IoU q25/med/q75 | en iyi IoU>=0,5 | bölge içinde ateşleyen pencere | ilk ateş konumu q25/med/q75 | bölge içi ateşleyen T / değerlendirilen T |",
          "|---|---|---|---|---|---|---|---|---|"]
    for ad in gr:
        o = B[ad]; i = o["en_iyi_iou"]; k = o["ilk_ates_konum"]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['en_az_bir_bolge']} | {i['q25']}/{i['q50']}/{i['q75']} | {o['en_iyi_iou50']} | {o['bolge_icinde_ates_eden']} | "
                 f"{k['q25']}/{k['q50']}/{k['q75']} | {o['bolge_ici_ates_T']} / {o['bolge_ici_deger_T']} |")
    L += ["", "## C) Arka plan (Qwen'in 1. tur hedefi %2-5; bu yanıttaki iddiası: 'çapa mantığı rastgele düzlüklerde yanlış alarmı engeller')", "",
          "| grup | n | KISA | T=son ateşledi | pay | pay (KISA hariç) | en az bir bölge | pay | pay (KISA hariç) | değerlendirilen T medyanı | 1.000 T başına ateş | var. ok | var. kısa L |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ad in ("hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        o = C[ad]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {o['pay']} | {o['pay_kisa_haric']} | {o['en_az_bir_bolge']} | {o['en_az_bir_bolge_pay']} | "
                 f"{o['en_az_bir_bolge_pay_kisa_haric']} | {o['deger_T_medyan']} | {o['bin_T_basina']} | {o['var_ok_atesledi']} | {o['var_kisaL_atesledi']} |")
    L += ["", "Durum hunisi (arka plan, T = son bar): " + ", ".join(f"{k} {v}" for k, v in C["hepsi"]["huni"].items() if v), "",
          "## D) Kapılar Cemal'in kendi bölgesinde ve arka plan sözde-bölgelerinde (geçen / TANIMSIZ)", "",
          "| grup | n | m aralığı | ön>=10 | K1 | K2 | K3 | K45 | K6 | hepsi |", "|---|---|---|---|---|---|---|---|---|---|"]
    for ad in gr + ["BG_hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"]:
        o = D[ad]
        L.append(f"| {ad} | {o['n']} | " + " | ".join(f"{o[k]['gecen']} / {o[k]['tanimsiz']}" for k in Q3_D_KAPI + ["hepsi"]) + " |")
    L += ["", "| kapı | LIB_YES | arka plan | p (iki yanlı) | p x 5 |", "|---|---|---|---|---|"]
    for k, o in D["fisher"].items():
        L.append(f"| {k} | {o['lib_yes']} | {o['bg']} | {_p(o['p'])} | {_p(o['p_x5'])} |")
    L += ["", "Ham değer çeyreklikleri (q10 / q25 / medyan / q75 / q90):", ""]
    for grp, o in D["ham"].items():
        for k, q in o.items():
            L.append(f"- {grp} {k}: n {q['n']}, {q['q10']} / {q['q25']} / {q['q50']} / {q['q75']} / {q['q90']}")
    L += ["", "## E) Çapa tanısı (LIBRARY, T = bölge sonu, KISA hariç)", ""]
    for ad in gr:
        o = E[ad]; q = o["capa_eksi_bas"]; qo = o["capa_once_bar"]
        L.append(f"- {ad}: n {o['n']}, çapa bölge içinde {o['capa_bolge_ici']}, çapa - bölge başı q25/med/q75 {q['q25']}/{q['q50']}/{q['q75']}, "
                 f"bölgeden önce {o['capa_once']} (kaç bar önce q25/med/q75 {qo['q25']}/{qo['q50']}/{qo['q75']})")
    L += ["", f"## F) Hisse başına tekil (LIB_YES): {F['n_hisse']} hisse (KISA olmayan pencereli {F['kisa_haric_hisse']}), ateşleyen {F['atesledi']}, IoU>=0,5 {F['iou50']}", "",
          "## G) Kod sağlamlığı (yapay veri)", ""] + [f"- {k}: {v}" for k, v in G.items()]
    if R["uyari"]:
        L += ["", "## Uyarılar", ""] + [f"- {u}" for u in R["uyari"]]
    with open(Q3_YOL["rapor"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q3(_once=_CK_ONCE_Q3, _dosya="col_qwen_kesif3.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q3()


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
    except (Q3Hata, K1.QKHata, K2.Q2Hata) as ex:
        q3log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
