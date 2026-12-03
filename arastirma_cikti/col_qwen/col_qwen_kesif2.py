# -*- coding: utf-8 -*-
"""
col_qwen_kesif2 — Qwen'in 2. tur dört kapılı dedektörü (G1-G4) ve yeni bölge bulucusu, yalnız eğitim PAKETİNDE (KEŞİF-2).
Karar etiketi yok; yalnız sayı. Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol; sınav dosyasının adı bu kaynakta geçmez).

Kaynak: arastirma_cikti/col_qwen/COL_QWEN_R2_YANIT.md (Qwen, aynen; eşikler DEĞİŞMEZ).
Yorum kararları Z0-Z10: arastirma_cikti/col_qwen/COL_QWEN_R2_KESIF_ON_KAYIT.md (ana model, 4 Aralık 2026).
Ortak yardımcılar (paket okuma, geçerli bar, TR, ATR30, R1 yapı kapıları, IoU, yol kapısı) col_qwen_kesif.py'den içe aktarılır;
o dosya DEĞİŞTİRİLMEZ (R1 ön kaydının sha'sı ona bağlı; kos başında sha denetlenir).

Komutlar:
  python col_qwen_kesif2.py ozsinama   yapay dizilerle G1-G4 (geçen / geçmeyen / TANIMSIZ), bulucu (yapay taban, düşen şerit,
                                       geleceğe bakma) ve rastgele seri sayımı (200 tohum; bilgi). Paket verisine dokunmaz.
  python col_qwen_kesif2.py kos        ön kapı (paket sha, R2 yanıt sha, R1 kod sha, kontrol kapısı, ön kayıt commit'li ve
                                       değişmemiş, ön kayıttaki kod sha = bu dosya) + A-H ölçümleri; SONUC.json, RAPOR.md, SATIR.csv.
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import datetime as _dt
import json
import logging
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_Q2 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1  # noqa: E402  (R1 yardımcıları; değiştirilmez)

q2log = logging.getLogger("col.col_qwen_kesif2")
if not q2log.handlers:
    _h2 = logging.StreamHandler(sys.stderr)
    _h2.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif2: %(message)s", "%H:%M:%S"))
    q2log.addHandler(_h2)
    q2log.setLevel(logging.INFO)
    q2log.propagate = False


class Q2Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / şema / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q2_YOL = {
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_KESIF_ON_KAYIT.md"),
    "yanit": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_YANIT.md"),
    "k1_kod": os.path.abspath(K1.__file__),
    "r1_satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R1_KESIF_SATIR.csv"),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_KESIF_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_KESIF_RAPOR.md"),
    "satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R2_KESIF_SATIR.csv"),
}
Q2_YANIT_SHA = "b2649569bcdf84afebd4148b21a3443ba86e9ea16933128d0ef08566fde48119"
Q2_K1_SHA = "d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b"
Q2_TOHUM = 20261203
# Qwen'in eşikleri (COL_QWEN_R2_YANIT.md, aynen)
Q2_ESIK = {"G1_pay": 0.20, "G1_kat": 1.005, "G2_kat": 0.95, "G3_atr_kat": 0.50, "G3_n": 4, "G4_kat": 1.20, "once": 30, "atr_min": 10,
           "B_min_gecerli": 40, "B_n_min": 8, "B_n_max": 130, "B_on": 29}
Q2_G = ["G1", "G2", "G3", "G4"]
Q2_Y = {"son_T": 20, "c_geri": 60, "bolge_oncesi_min": 30, "rs_n": 200, "rs_N": 370, "rs_sig": 0.03, "rs_sozde": 30}
# Qwen'in el sayımı (yanıt bölüm 2; LIB_YES / B-only / LIB_NO) ve listeleri; arka plan TAHMİNİ (pay)
Q2_QWEN_SAYI = {"G1": (37, 23, 6), "G2": (35, 22, 5), "G3": (28, 17, 5), "G4": (30, 22, 5), "dordu": (23, 16, 4)}
Q2_QWEN_BG = {"G1": 0.80, "G2": 0.50, "G3": 0.40, "G4": 0.60, "dordu": 0.10}
Q2_QWEN_BG_CIZGI = 0.15
Q2_QWEN_GECEN_YES = ["W0003", "W0020", "W0025", "W0056", "W0081", "W0145", "W0181", "W0205", "W0209", "W0244", "W0265", "W0313",
                     "W0314", "W0345", "W0355", "W0439", "W0349", "W0268", "W0292", "W0318", "W0328", "W0395", "W0009"]
Q2_QWEN_GECMEYEN_B = {"W0172": "G3", "W0322": "G3", "W0340": "G3", "W0394": "G3", "W0193": "G3", "W0215": "G4", "W0351": "G1"}
Q2_QWEN_GECEN_NO = ["W0275", "W0281", "W0386", "W0389"]


def _f(x):
    return K1._f(x)


# ================================================================ 1) KAPILAR (Z2-Z6); dönüş {"gec": True/False/None(TANIMSIZ), "ham": ...}
def g1(P, s: int, T: int) -> Dict[str, Any]:
    g = K1._gec(P, s, T); m = len(g)
    if m == 0:
        return {"gec": None, "ham": None}
    minlow = float(np.min(P["l"][g]))
    k = int(math.ceil(Q2_ESIK["G1_pay"] * m))
    ham = float(np.min(P["l"][g[-k:]])) / minlow
    return {"gec": bool(ham >= Q2_ESIK["G1_kat"]), "ham": ham, "k": k}


def g2(P, s: int, T: int) -> Dict[str, Any]:
    mid = (s + T) // 2
    a, b = K1._gec(P, s, mid), K1._gec(P, mid + 1, T)
    if len(a) == 0 or len(b) == 0:
        return {"gec": None, "ham": None}
    ham = float(np.min(P["l"][b])) / float(np.min(P["l"][a]))
    return {"gec": bool(ham >= Q2_ESIK["G2_kat"]), "ham": ham}


def g3(P, s: int, T: int, atr: Optional[float]) -> Dict[str, Any]:
    g = K1._gec(P, s, T)
    if atr is None or len(g) == 0:
        return {"gec": None, "ham": None}
    minlow = float(np.min(P["l"][g]))
    n = int(np.sum(P["l"][g] <= minlow + Q2_ESIK["G3_atr_kat"] * atr))
    return {"gec": bool(n >= Q2_ESIK["G3_n"]), "ham": n}


def g4(P, s: int, T: int) -> Dict[str, Any]:
    g = K1._gec(P, s, T); gp = K1._gec(P, s - Q2_ESIK["once"], s - 1)
    v = P["v"]
    if len(g) == 0 or len(gp) == 0 or not np.all(np.isfinite(v[g])) or not np.all(np.isfinite(v[gp])):
        return {"gec": None, "ham": None}
    pay_, payda = float(np.sum(v[g])) / len(g), float(np.sum(v[gp])) / len(gp)
    if payda <= 0:
        return {"gec": None, "ham": None}
    ham = pay_ / payda
    return {"gec": bool(ham <= Q2_ESIK["G4_kat"]), "ham": ham}


def g_hepsi(P, s: int, T: int) -> Dict[str, Any]:
    a = K1.atr30(P, s)
    R = {"G1": g1(P, s, T), "G2": g2(P, s, T), "G3": g3(P, s, T, a), "G4": g4(P, s, T), "atr30": a}
    R["dordu"] = bool(all(R[g]["gec"] is True for g in Q2_G))
    return R


# ================================================================ 2) BULUCU (Z7) ve sessiz şeridin sonu (Z8)
def bulucu2(P_tam, T: int) -> Dict[str, Any]:
    """Yalnız 0..T barları (K1.kes; TR dilimden yeniden). KISA / YOK / ATESLEDI (en büyük geçen n)."""
    P = K1.kes(P_tam, T)
    if int(P["ok"].sum()) < Q2_ESIK["B_min_gecerli"]:
        return {"durum": "KISA"}
    best = None
    for n in range(Q2_ESIK["B_n_min"], min(Q2_ESIK["B_n_max"], T - Q2_ESIK["B_on"]) + 1):
        s = T - n + 1
        if len(K1._gec(P, s - Q2_ESIK["once"], s - 1)) < Q2_ESIK["atr_min"]:
            continue
        if g_hepsi(P, s, T)["dordu"]:
            best = (s, n)
    if best is None:
        return {"durum": "YOK"}
    return {"durum": "ATESLEDI", "s": best[0], "n": best[1], "e": T}


def serit_sonu(P, s: int, T: int) -> int:
    """Z8: (s, T] içinde c_t > max(h, s..t-1 geçerli) olan ilk geçerli t; yoksa T."""
    g = K1._gec(P, s, T)
    if len(g) == 0:
        return T
    mx = -math.inf                       # s..t-1 geçerli barlarının en yükseği
    for t in g:
        if t > s and mx > -math.inf and P["c"][t] > mx:
            return int(t)
        mx = max(mx, float(P["h"][t]))
    return T


# ================================================================ 3) ÖZ SINAMA
def _seri(l, h=None, v=None, ok=None, ar=1.0):
    l = np.asarray(l, float); h = l + ar if h is None else np.asarray(h, float)
    return K1.dizi(l + 0.3 * (h - l), h, l, l + 0.6 * (h - l), np.ones(len(l)) if v is None else v, ok)


def rastgele_seri(tohum: int, N: int = 370, sig: float = 0.03):
    """Geometrik rastgele yürüyüş (günlük oynaklık sig); açılış = önceki kapanış x exp(N(0, sig/3)); H / L gövdenin dışına
    |N(0, sig/2)| kadar; hacim lognormal(0, 0,5)."""
    r = np.random.default_rng(tohum)
    c = 50 * np.exp(np.cumsum(r.normal(0, sig, N)))
    o = np.r_[50.0, c[:-1]] * np.exp(r.normal(0, sig / 3, N))
    h = np.maximum(o, c) * np.exp(np.abs(r.normal(0, sig / 2, N))) + 1e-9
    l = np.minimum(o, c) * np.exp(-np.abs(r.normal(0, sig / 2, N)))
    return K1.dizi(o, h, l, c, np.exp(r.normal(0, 0.5, N)))


def ozsinama(rastgele: bool = True) -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        """Ham değer önce kaydedilir ve loglanır; sonra koşul sınanır."""
        S[ad] = {"ham": _f(ham) if not isinstance(ham, dict) else {k: _f(x) for k, x in ham.items()}, "sonuc": bool(kosul)}
        q2log.info("öz sınama: %s | ham %s | %s", ad, S[ad]["ham"], "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise Q2Hata(f"öz sınama KALDI: {ad} (ham {S[ad]['ham']})")

    # öncesi 30 bar düz (l = 11, aralık 1, hacim 1) + bölge 20 bar
    def zon(l_z, v_z=None, ok_z=None, v_on=1.0):
        l = np.r_[np.full(30, 11.0), l_z]
        v = np.r_[np.full(30, v_on), np.ones(len(l_z)) if v_z is None else v_z]
        ok = None if ok_z is None else np.r_[np.ones(30, bool), ok_z]
        return _seri(l, v=v, ok=ok), 30, 30 + len(l_z) - 1

    # G1: dip başta, son %20 dipten %1 yukarıda -> geçer; dip sonda -> geçmez; bölgede geçerli bar yok -> TANIMSIZ
    lz = np.r_[10.0, np.full(15, 10.5), np.full(4, 10.1)]
    P, s, T = zon(lz); r = g1(P, s, T); iddia("G1 geçer (son %20 dipten %1 yukarıda)", r["ham"], r["gec"] is True)
    lz2 = lz.copy(); lz2[-1] = 9.9
    P, s, T = zon(lz2); r = g1(P, s, T); iddia("G1 geçmez (dip son barda)", r["ham"], r["gec"] is False)
    lz3 = lz.copy(); lz3[-2:] = 10.04
    P, s, T = zon(lz3); r = g1(P, s, T); iddia("G1 geçmez (son %20 dibe %0,4 yakın)", r["ham"], r["gec"] is False)
    P, s, T = zon(lz, ok_z=np.zeros(20, bool)); r = g1(P, s, T); iddia("G1 TANIMSIZ (bölgede geçerli bar yok)", r["ham"], r["gec"] is None)
    # G2
    P, s, T = zon(np.r_[np.full(10, 10.0), np.full(10, 9.6)]); r = g2(P, s, T); iddia("G2 geçer (ikinci yarı %4 aşağıda)", r["ham"], r["gec"] is True)
    P, s, T = zon(np.r_[np.full(10, 10.0), np.full(10, 9.4)]); r = g2(P, s, T); iddia("G2 geçmez (ikinci yarı %6 aşağıda)", r["ham"], r["gec"] is False)
    P, s, T = zon(np.full(20, 10.0), ok_z=np.r_[np.ones(10, bool), np.zeros(10, bool)]); r = g2(P, s, T)
    iddia("G2 TANIMSIZ (ikinci yarı geçersiz)", r["ham"], r["gec"] is None)
    P, s, T = zon(np.full(21, 10.0)); iddia("G2 yarı sınırı mid = floor((s+T)/2)", (s + T) // 2, (s + T) // 2 == 40)
    # G3 (ATR30 = 1: öncesi düz, aralık 1)
    lz = np.full(20, 11.0); lz[[1, 6, 11, 16]] = 10.0
    P, s, T = zon(lz); a = K1.atr30(P, s); r = g3(P, s, T, a); iddia("G3 geçer (4 dokunuş)", {"atr30": a, "dokunus": r["ham"]}, r["gec"] is True)
    lz[16] = 11.0
    P, s, T = zon(lz); r = g3(P, s, T, K1.atr30(P, s)); iddia("G3 geçmez (3 dokunuş)", r["ham"], r["gec"] is False)
    r = g3(P, s, T, None); iddia("G3 TANIMSIZ (ATR30 yok)", r["ham"], r["gec"] is None)
    Pk = _seri(np.full(25, 10.0), ok=np.r_[np.zeros(15, bool), np.ones(10, bool)])
    iddia("ATR30 öncesinde < 10 geçerli bar -> None", K1.atr30(Pk, 20), K1.atr30(Pk, 20) is None)
    # G4
    P, s, T = zon(np.full(20, 10.0), v_z=np.full(20, 1.1)); r = g4(P, s, T); iddia("G4 geçer (bar başı oran 1,1)", r["ham"], r["gec"] is True)
    P, s, T = zon(np.full(20, 10.0), v_z=np.full(20, 1.3)); r = g4(P, s, T); iddia("G4 geçmez (bar başı oran 1,3)", r["ham"], r["gec"] is False)
    l = np.r_[np.full(30, 11.0), np.full(20, 10.0)]
    P = _seri(l, ok=np.r_[np.zeros(30, bool), np.ones(20, bool)]); r = g4(P, 30, 49)
    iddia("G4 TANIMSIZ (öncesinde geçerli bar yok)", r["ham"], r["gec"] is None)
    # TR (Z1): max(h, cprev) - min(l, cprev), önceki GEÇERLİ kapanış
    P = K1.dizi([10, 10, 13], [11, 10, 13.5], [9, 10, 12.5], [10, 10, 13], [1, 1, 1])
    iddia("TR = max(h,cprev) - min(l,cprev), geçersiz bar atlanır", P["tr"][2], abs(P["tr"][2] - (max(13.5, 10) - min(12.5, 10))) < 1e-12)

    # bulucu: yapay taban (R1 yapay çölü) ateşler; düşen şerit ateşlemez
    C = K1.yapay_col()
    B = bulucu2(C, C["n"] - 1)
    io = K1.iou(B["s"], B["e"], 170, C["n"] - 1) if B["durum"] == "ATESLEDI" else None
    iddia("bulucu yapay tabanda ATEŞLER", {"durum_ateş": float(B["durum"] == "ATESLEDI"), "s": B.get("s"), "n": B.get("n"), "iou_170": io},
          B["durum"] == "ATESLEDI")
    Gs = g_hepsi(C, B["s"], C["n"] - 1)
    S["yapay_taban_secilen_ham"] = {g: _f(Gs[g]["ham"]) for g in Q2_G}
    D = K1.yapay_col(dusen=True)
    Bd = bulucu2(D, D["n"] - 1)
    iddia("bulucu hâlâ düşen şeritte ATEŞLEMEZ", {"durum_ateş": float(Bd["durum"] == "ATESLEDI"), "n": Bd.get("n")}, Bd["durum"] != "ATESLEDI")
    Pk = _seri(np.full(39, 10.0))
    iddia("bulucu KISA (< 40 geçerli bar)", float(bulucu2(Pk, 38)["durum"] == "KISA"), bulucu2(Pk, 38)["durum"] == "KISA")
    # geleceğe bakma
    r = np.random.default_rng(Q2_TOHUM); ek = 40
    Cx = K1.dizi(np.r_[C["o"], r.uniform(1, 200, ek)], np.r_[C["h"], np.full(ek, 300.0)], np.r_[C["l"], np.full(ek, 0.5)],
                 np.r_[C["c"], r.uniform(1, 200, ek)], np.r_[C["v"], r.uniform(0.1, 50, ek)])
    iddia("geleceğe bakma: T sonrası ekleme kararı değiştirmez", float(bulucu2(Cx, C["n"] - 1) == B), bulucu2(Cx, C["n"] - 1) == B)
    T2 = 229
    Cy = K1.dizi(C["o"].copy(), C["h"].copy(), C["l"].copy(), C["c"].copy(), C["v"].copy())
    Cy["l"][T2 + 1:] = 0.01; Cy["h"][T2 + 1:] = 500.0; Cy["v"][T2 + 1:] = 99.0
    Cy = K1.dizi(Cy["o"], Cy["h"], Cy["l"], Cy["c"], Cy["v"])
    b1, b2 = bulucu2(C, T2), bulucu2(Cy, T2)
    iddia("geleceğe bakma: T sonrası değişince karar aynı (T=229)", {"ayni": float(b1 == b2), "n": b1.get("n")}, b1 == b2)
    # sessiz şeridin sonu (Z8)
    l = np.r_[np.full(30, 11.0), np.full(10, 10.0), np.full(5, 10.0)]
    h = l + 1.0; h[40:] = 11.0
    P = K1.dizi(l + 0.3, h, l, l + 0.6, np.ones(len(l)))
    P["c"][42] = 11.5; P = K1.dizi(P["o"], np.maximum(P["h"], P["c"]), P["l"], P["c"], P["v"])
    iddia("şerit sonu: ilk kapanışla önceki tepeyi aşan bar", serit_sonu(P, 30, 44), serit_sonu(P, 30, 44) == 42)
    Pd = _seri(np.full(45, 10.0))
    iddia("şerit sonu: aşan bar yoksa T", serit_sonu(Pd, 30, 44), serit_sonu(Pd, 30, 44) == 44)

    # kaynak kapısı
    kay = open(os.path.abspath(__file__), encoding="utf-8").read()
    iddia("kaynakta sınav dosyası adı yok", float(("sinav" + "_bars") in kay), ("sinav" + "_bars") not in kay)

    # rastgele seri sayımı (bilgi; eşik yok)
    if rastgele:
        at, gp = 0, {g: 0 for g in Q2_G + ["dordu"]}
        nler = []
        for t in range(Q2_Y["rs_n"]):
            R = rastgele_seri(t, Q2_Y["rs_N"], Q2_Y["rs_sig"]); T = R["n"] - 1
            b = bulucu2(R, T)
            if b["durum"] == "ATESLEDI":
                at += 1; nler.append(b["n"])
            G = g_hepsi(R, T - Q2_Y["rs_sozde"] + 1, T)
            for g in Q2_G:
                gp[g] += int(G[g]["gec"] is True)
            gp["dordu"] += int(G["dordu"])
        S["rastgele_seri"] = {"tohum": Q2_Y["rs_n"], "bar": Q2_Y["rs_N"], "oynaklik": Q2_Y["rs_sig"], "bulucu_atesleme": at,
                              "bulucu_pay": _f(at / Q2_Y["rs_n"]), "secilen_n_medyan": _f(np.median(nler)) if nler else None,
                              "sozde_son30_gecen": gp, "sozde_son30_pay": {g: _f(x / Q2_Y["rs_n"]) for g, x in gp.items()}}
        q2log.info("rastgele seri: %s", S["rastgele_seri"])
    return S


# ================================================================ 4) ÖN KAPI ve PAKET
def on_kapi2() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    ps = K1._sha(K1.QK_YOL["paket"])
    if ps != K1.QK_PAKET_SHA:
        raise Q2Hata(f"paket sha tutmuyor: {ps}")
    Z["paket_sha"] = ps
    ys = K1._sha(Q2_YOL["yanit"])
    if ys != Q2_YANIT_SHA:
        raise Q2Hata(f"Qwen R2 yanıt dosyası değişmiş: {ys}")
    Z["yanit_sha"] = ys
    ks = K1._sha(Q2_YOL["k1_kod"])
    if ks != Q2_K1_SHA:
        raise Q2Hata(f"içe aktarılan col_qwen_kesif.py değişmiş: {ks}")
    Z["k1_sha"] = ks
    IZ_KARNE.ik_kontrol_kapisi(Q2_YOL["onkayit"])
    rel = os.path.relpath(Q2_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise Q2Hata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise Q2Hata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", open(Q2_YOL["onkayit"], encoding="utf-8").read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m:
        raise Q2Hata("ön kayıtta 'Kod sha256' satırı yok")
    if m.group(1) != kod:
        raise Q2Hata(f"ön kayıttaki kod sha ({m.group(1)[:12]}) dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


def sozde_uzunluk(W: pd.DataFrame) -> Dict[str, Optional[int]]:
    """R1 ile AYNI sözde-bölge ataması: LIB_YES uzunlukları (WINDOWS sırası), tohum 20261203 ile karıştırılır; arka plan pencereleri
    WINDOWS sırasıyla döngüsel işaretçiden uzunluk alır; bölge öncesi < 30 bar kalırsa sıradaki uzunluk (işaretçi ilerler)."""
    ly_len = [int(r.region_end - r.region_start + 1) for r in W.itertuples() if r.label == "LIB_YES"]
    rng = np.random.default_rng(K1.QK_TOHUM)
    karisik = [ly_len[i] for i in rng.permutation(len(ly_len))]
    ptr = 0; out: Dict[str, Optional[int]] = {}
    for r in W.itertuples():
        if r.family == "LIBRARY":
            continue
        L = None
        for _ in range(len(karisik)):
            cand = karisik[ptr % len(karisik)]; ptr += 1
            if int(r.n_bars) - cand >= K1.QK_Y["bolge_oncesi_min"]:
                L = cand; break
        out[r.win_id] = L
    return out


# ================================================================ 5) ÖLÇÜM
def _gyaz(G: Dict[str, Any]) -> Dict[str, Any]:
    d = {"atr30": _f(G["atr30"]), "dordu": bool(G["dordu"])}
    for g in Q2_G:
        d[f"{g}_gec"] = G[g]["gec"]; d[f"{g}_ham"] = _f(G[g]["ham"])
    return d


def _say(rows) -> Dict[str, Any]:
    n = len(rows); o = {"n": n}
    for g in Q2_G:
        a = sum(1 for r in rows if r[f"{g}_gec"] is True); t = sum(1 for r in rows if r[f"{g}_gec"] is None)
        o[g] = {"gecen": a, "tanimsiz": t, "pay": _f(a / n) if n else None}
    a = sum(1 for r in rows if r["dordu"])
    o["dordu"] = {"gecen": a, "pay": _f(a / n) if n else None}
    return o


def _q(x, qs=(10, 25, 50, 75, 90)) -> Dict[str, Any]:
    x = np.array([v for v in x if v is not None and np.isfinite(v)], float)
    return {"n": int(len(x)), **{f"q{q}": (_f(np.percentile(x, q)) if len(x) else None) for q in qs}}


def kos() -> Dict[str, Any]:
    from scipy.stats import fisher_exact
    Z = on_kapi2()
    q2log.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    bars, wins, es = K1.paket_yukle()
    PW = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise Q2Hata(f"{w}: bar numaraları ardışık değil")
        PW[w] = K1.dizi(g.o, g.h, g.l, g.c, g.v, g.ok.to_numpy() == 1)
    W = wins.copy(); W["grup"] = [K1._grup(r, es) for r in W.itertuples()]
    SL = sozde_uzunluk(W)
    satir: List[Dict[str, Any]] = []; uyari: List[str] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        base = {"win_id": r.win_id, "lib_key": es[r.win_id]["lib_key"] if r.family == "LIBRARY" else None, "family": r.family,
                "label": r.label, "grup": r.grup, "market": r.market, "reader2": r.reader2_view if isinstance(r.reader2_view, str) else None,
                "ssg": r.same_stock_group, "n_bars": N}
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            if e != N - 1:
                uyari.append(f"{r.win_id}: bölge sonu pencere sonu değil")
            d = dict(base, kume="LIB_BOLGE", s=s, e=e, L=e - s + 1); d.update(_gyaz(g_hepsi(P, s, e)))
            Y = K1.yapi(P, s, e)
            for k in K1.QK_YAPI:
                d[f"Y_{k}"] = Y[k]
            d["Y_hepsi"] = bool(all(Y[k] is True for k in K1.QK_YAPI))
            B = bulucu2(P, N - 1)
            d.update({"B_durum": B["durum"], "B_s": B.get("s"), "B_n": B.get("n")})
            if B["durum"] == "ATESLEDI":
                d["B_iou"] = _f(K1.iou(B["s"], B["e"], s, e)); d["B_bas_hata"] = int(B["s"] - s)
            ss = serit_sonu(P, s, e); d["serit_sonu"] = ss; d["serit_oran"] = _f((ss - s) / (e - s)) if e > s else None
            satir.append(d)
            if r.label == "LIB_YES":
                L = e - s + 1; e2 = s - Q2_Y["c_geri"]; s2 = e2 - L + 1
                if s2 >= Q2_Y["bolge_oncesi_min"]:
                    dc = dict(base, kume="LIB_ONCESI", s=s2, e=e2, L=L); dc.update(_gyaz(g_hepsi(P, s2, e2))); satir.append(dc)
        else:
            L = SL[r.win_id]; d = dict(base, kume="BG_SOZDE")
            if L is None:
                uyari.append(f"{r.win_id}: hiçbir uzunluk sığmadı"); d.update({"s": None, "e": None, "L": None, "dordu": False})
            else:
                s, e = N - L, N - 1
                d.update({"s": s, "e": e, "L": L}); d.update(_gyaz(g_hepsi(P, s, e)))
                Y = K1.yapi(P, s, e)
                for k in K1.QK_YAPI:
                    d[f"Y_{k}"] = Y[k]
                d["Y_hepsi"] = bool(all(Y[k] is True for k in K1.QK_YAPI))
            B = bulucu2(P, N - 1)
            d.update({"B_durum": B["durum"], "B_s": B.get("s"), "B_n": B.get("n")})
            son = [bulucu2(P, T)["durum"] for T in range(max(0, N - Q2_Y["son_T"]), N)]
            d["B_son20_atesledi"] = bool(any(x == "ATESLEDI" for x in son))
            satir.append(d)
    # 1. turla aynı sözde-bölgeler mi
    r1_es = None
    if os.path.exists(Q2_YOL["r1_satir"]):
        R1 = pd.read_csv(Q2_YOL["r1_satir"])
        R1 = R1[R1.kume == "BG_SOZDE"].set_index("win_id")
        fark = [x["win_id"] for x in satir if x["kume"] == "BG_SOZDE"
                and not (pd.isna(R1.loc[x["win_id"], "s"]) and x["s"] is None or (x["s"] is not None and int(R1.loc[x["win_id"], "s"]) == x["s"]
                                                                                    and int(R1.loc[x["win_id"], "e"]) == x["e"]))]
        if fark:
            raise Q2Hata(f"sözde-bölgeler 1. turdakiyle aynı değil: {fark[:5]}")
        r1_es = "esit"
    else:
        uyari.append("R1 SATIR.csv yok: sözde-bölge eşitliği denetlenemedi")

    R: Dict[str, Any] = {"meta": Z, "uyari": uyari, "esik": Q2_ESIK, "r1_sozde_bolge": r1_es}
    lb = [x for x in satir if x["kume"] == "LIB_BOLGE"]
    ly = [x for x in lb if x["label"] == "LIB_YES"]; ln = [x for x in lb if x["label"] == "LIB_NO"]
    r2 = {rv: [x for x in ly if x["reader2"] == rv] for rv in ("B", "R", "S", "X")}
    # A
    A = {"LIB_YES": _say(ly), "LIB_NO": _say(ln), **{f"LIB_YES_r2_{rv}": _say(r2[rv]) for rv in r2}}
    A["dordu_gecen_win"] = {"LIB_YES": [x["win_id"] for x in ly if x["dordu"]], "LIB_NO": [x["win_id"] for x in ln if x["dordu"]]}
    A["qwen_el_sayimi"] = {g: {"qwen": list(v), "olculen": [A["LIB_YES"][g]["gecen"] if g != "dordu" else A["LIB_YES"]["dordu"]["gecen"],
                                                           A["LIB_YES_r2_B"][g]["gecen"] if g != "dordu" else A["LIB_YES_r2_B"]["dordu"]["gecen"],
                                                           A["LIB_NO"][g]["gecen"] if g != "dordu" else A["LIB_NO"]["dordu"]["gecen"]]}
                           for g, v in Q2_QWEN_SAYI.items()}
    fark = []
    for x in ly + ln:
        q = (x["win_id"] in Q2_QWEN_GECEN_YES) if x["label"] == "LIB_YES" else (x["win_id"] in Q2_QWEN_GECEN_NO)
        if q != x["dordu"]:
            fark.append({"win_id": x["win_id"], "label": x["label"], "reader2": x["reader2"], "L": x["L"], "qwen_dordu": q, "olculen_dordu": x["dordu"],
                         "gecmeyen_kapi": [g for g in Q2_G if x[f"{g}_gec"] is not True],
                         "qwen_sorumlu": Q2_QWEN_GECMEYEN_B.get(x["win_id"]),
                         **{f"{g}_ham": x[f"{g}_ham"] for g in Q2_G}})
    A["qwen_fark"] = fark
    A["hisse_tekil"] = {"n_hisse": len({x["ssg"] for x in ly}), "dordu": len({x["ssg"] for x in ly if x["dordu"]})}
    R["A"] = A
    # B
    bg = [x for x in satir if x["kume"] == "BG_SOZDE" and x.get("L") is not None]
    Bt = {"hepsi": _say(bg), **{gr: _say([x for x in bg if x["grup"] == gr]) for gr in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}}
    fis = {}
    for g in Q2_G + ["dordu"]:
        a1 = A["LIB_YES"][g]["gecen"]; b1 = Bt["hepsi"][g]["gecen"]
        _, p = fisher_exact([[a1, len(ly) - a1], [b1, len(bg) - b1]], alternative="two-sided")
        fis[g] = {"lib_yes": f"{a1}/{len(ly)}", "bg": f"{b1}/{len(bg)}", "p": _f(p), "p_x4": _f(min(1.0, 4 * p)) if g != "dordu" else None,
                  "qwen_tahmin_bg_pay": Q2_QWEN_BG[g]}
    Bt["fisher"] = fis; Bt["qwen_cizgi_dordu_bg"] = Q2_QWEN_BG_CIZGI
    R["B"] = Bt
    # C
    lc = [x for x in satir if x["kume"] == "LIB_ONCESI"]
    R["C"] = {"giren": len(lc), "atlanan": len(ly) - len(lc), "oncesi": _say(lc),
              "ayni_pencere_bolge": _say([x for x in ly if any(y["win_id"] == x["win_id"] for y in lc)])}
    # D
    def ysay(rows):
        return {"n": len(rows), **{k: int(sum(1 for x in rows if x.get(f"Y_{k}") is True)) for k in K1.QK_YAPI},
                "hepsi": int(sum(1 for x in rows if x.get("Y_hepsi")))}
    R["D"] = {"LIB_YES": ysay(ly), "LIB_NO": ysay(ln), "BG_hepsi": ysay(bg),
              **{gr: ysay([x for x in bg if x["grup"] == gr]) for gr in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")}}
    # E
    def e1(rows):
        at = [x for x in rows if x["B_durum"] == "ATESLEDI"]
        return {"n": len(rows), "kisa": int(sum(1 for x in rows if x["B_durum"] == "KISA")), "atesledi": len(at),
                "n_secilen": _q([x["B_n"] for x in at], (0, 50, 100)), "iou": _q([x["B_iou"] for x in at], (25, 50, 75)),
                "bas_hata": _q([x["B_bas_hata"] for x in at], (25, 50, 75)), "iou50": int(sum(1 for x in at if x["B_iou"] >= 0.5))}
    E = {"LIB_YES": e1(ly), "LIB_NO": e1(ln), **{f"LIB_YES_r2_{rv}": e1(r2[rv]) for rv in r2}}
    E["hisse_tekil"] = {"n_hisse": len({x["ssg"] for x in ly}), "atesledi": len({x["ssg"] for x in ly if x["B_durum"] == "ATESLEDI"}),
                        "iou50": len({x["ssg"] for x in ly if x.get("B_iou") is not None and x["B_iou"] >= 0.5})}
    bgall = [x for x in satir if x["kume"] == "BG_SOZDE"]

    def e2(rows):
        n_ = len(rows); k_ = sum(1 for x in rows if x["B_durum"] == "KISA"); at = [x for x in rows if x["B_durum"] == "ATESLEDI"]
        a20 = sum(1 for x in rows if x["B_son20_atesledi"])
        return {"n": n_, "kisa": k_, "atesledi": len(at), "pay": _f(len(at) / n_) if n_ else None,
                "pay_kisa_haric": _f(len(at) / (n_ - k_)) if n_ > k_ else None, "n_secilen": _q([x["B_n"] for x in at], (0, 25, 50, 75, 100)),
                "son20": a20, "son20_pay": _f(a20 / n_) if n_ else None}
    E["BG"] = {"hepsi": e2(bgall), **{gr: e2([x for x in bgall if x["grup"] == gr]) for gr in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")},
               "qwen_r1_hedef": "arka planda %2-5 ateşleme"}
    R["E"] = E
    # F
    F = {}
    for ad, rows in [("LIB_YES", ly)] + [(rv, r2[rv]) for rv in r2]:
        F[ad] = {"n": len(rows), "T_den_once": int(sum(1 for x in rows if x["serit_sonu"] < x["e"])),
                 "oran_medyan": _f(np.median([x["serit_oran"] for x in rows if x["serit_oran"] is not None])) if rows else None}
    R["F"] = F
    # G (hisse tekil) A / E içinde; H
    R["G"] = {"A_dordu": A["hisse_tekil"], "E1": E["hisse_tekil"]}
    R["H"] = {grp: {g: _q([x.get(f"{g}_ham") for x in rows]) for g in Q2_G} for grp, rows in (("LIB_YES", ly), ("BG", bg))}

    S = pd.DataFrame(satir)
    if [c for c in S.columns if c in ("o", "h", "l", "c", "v")]:
        raise Q2Hata("satır dosyasında fiyat sütunu")
    S.to_csv(Q2_YOL["satir"], index=False)
    with open(Q2_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=1, default=_f)
    os.replace(Q2_YOL["sonuc"] + ".gecici", Q2_YOL["sonuc"])
    rapor_yaz(R)
    q2log.info("yazıldı: %s, %s, %s", Q2_YOL["sonuc"], Q2_YOL["rapor"], Q2_YOL["satir"])
    return R


def rapor_yaz(R: Dict[str, Any]) -> None:
    A, B, C, D, E, F, H = R["A"], R["B"], R["C"], R["D"], R["E"], R["F"], R["H"]
    L = ["# COL_QWEN R2 — keşif ölçümü (G1-G4 ve bulucu; eğitim paketi; saklı sınav açılmadı)", "",
         f"Paket sha {R['meta']['paket_sha'][:12]} · kod sha {R['meta']['kod_sha'][:12]} · R1 kod sha {R['meta']['k1_sha'][:12]} · ön kayıt commit "
         f"{R['meta']['onkayit_commit'][:10]} ({R['meta']['onkayit_commit_zaman']}) · koşu {R['meta']['kos_zaman']}", "",
         f"Yalnız sayı; karar etiketi yok. Örneklem küçük: LIB_YES {A['LIB_YES']['n']}, LIB_NO {A['LIB_NO']['n']} (oran yorumu yok), R {A['LIB_YES_r2_R']['n']}, "
         f"X {A['LIB_YES_r2_X']['n']}. Hücre: geçen / TANIMSIZ (TANIMSIZ = geçmedi). Sözde-bölgeler 1. turla: {R['r1_sozde_bolge']}.", ""]

    def tab(baslik, gr):
        L.extend([f"## {baslik}", "", "| grup | n | G1 | G2 | G3 | G4 | dördü |", "|---|---|---|---|---|---|---|"])
        for ad, o in gr:
            L.append(f"| {ad} | {o['n']} | " + " | ".join(f"{o[g]['gecen']} / {o[g]['tanimsiz']}" for g in Q2_G) + f" | {o['dordu']['gecen']} |")
        L.append("")
    tab("A) Cemal'in bölgelerinde", [("LIB_YES", A["LIB_YES"]), ("LIB_NO", A["LIB_NO"])] + [(f"LIB_YES r2={rv}", A[f"LIB_YES_r2_{rv}"]) for rv in "BRSX"])
    L += ["Qwen'in el sayımı ile (LIB_YES / B / LIB_NO): " + "; ".join(f"{g} Qwen {v['qwen']} ölçülen {v['olculen']}" for g, v in A["qwen_el_sayimi"].items()), "",
          f"Dördünü geçen LIB_YES: {', '.join(A['dordu_gecen_win']['LIB_YES'])}", f"Dördünü geçen LIB_NO: {', '.join(A['dordu_gecen_win']['LIB_NO'])}", "",
          f"Qwen ile ayrışan pencereler ({len(A['qwen_fark'])}):", ""]
    for x in A["qwen_fark"]:
        L.append(f"- {x['win_id']} {x['label']} r2={x['reader2']} L={x['L']}: Qwen dördü {x['qwen_dordu']}, ölçülen {x['olculen_dordu']}; geçmeyen {x['gecmeyen_kapi']}"
                 f" (Qwen'in sorumlu kapısı {x['qwen_sorumlu']}); ham G1 {x['G1_ham']}, G2 {x['G2_ham']}, G3 {x['G3_ham']}, G4 {x['G4_ham']}")
    L += ["", f"Hisse başına tekil: {A['hisse_tekil']['n_hisse']} hisse, dördünü geçen {A['hisse_tekil']['dordu']}", ""]
    tab("B) Arka plan sözde-bölgeleri (1. turdakiyle aynı)", [("hepsi", B["hepsi"])] + [(g, B[g]) for g in ("BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR")])
    L += ["| kapı | LIB_YES | arka plan | p (iki yanlı) | p x 4 | Qwen tahmini (arka plan payı) |", "|---|---|---|---|---|---|"]
    for g, o in B["fisher"].items():
        L.append(f"| {g} | {o['lib_yes']} | {o['bg']} | {o['p']} | {o['p_x4']} | {o['qwen_tahmin_bg_pay']} |")
    L += ["", f"Qwen'in kendi çizgisi: dördü birden arka planda > ~{B['qwen_cizgi_dordu_bg']} ise tasarım hedefi tutmuyor (onun sözü).", ""]
    tab(f"C) Aynı hissenin öncesi (giren {C['giren']}, atlanan {C['atlanan']})", [("öncesi", C["oncesi"]), ("aynı pencerelerin kendi bölgesi", C["ayni_pencere_bolge"])])
    L += ["## D) 1. turun sekiz yapı kapısı (geçen)", "", "| grup | n | " + " | ".join(K1.QK_YAPI) + " | hepsi |", "|---|---|" + "---|" * len(K1.QK_YAPI) + "---|"]
    for ad in ("LIB_YES", "LIB_NO", "BG_hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        o = D[ad]; L.append(f"| {ad} | {o['n']} | " + " | ".join(str(o[k]) for k in K1.QK_YAPI) + f" | {o['hepsi']} |")
    L += ["", "## E1) Bulucu, LIBRARY (T = bölge sonu)", "", "| grup | n | KISA | ateşledi | n min/med/max | IoU q25/med/q75 | baş. hatası q25/med/q75 | IoU>=0,5 |",
          "|---|---|---|---|---|---|---|---|"]
    for ad in ["LIB_YES", "LIB_NO"] + [f"LIB_YES_r2_{rv}" for rv in "BRSX"]:
        o = E[ad]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {o['n_secilen']['q0']}/{o['n_secilen']['q50']}/{o['n_secilen']['q100']} | "
                 f"{o['iou']['q25']}/{o['iou']['q50']}/{o['iou']['q75']} | {o['bas_hata']['q25']}/{o['bas_hata']['q50']}/{o['bas_hata']['q75']} | {o['iou50']} |")
    L += ["", f"Hisse başına tekil: {E['hisse_tekil']}", "", "## E2) Bulucu, arka plan (T = pencere sonu; Qwen'in 1. tur hedefi %2-5)", "",
          "| grup | n | KISA | ateşledi | pay | pay (KISA hariç) | seçilen n q0/q25/q50/q75/q100 | son 20 barda | pay |", "|---|---|---|---|---|---|---|---|---|"]
    for ad in ("hepsi", "BG_TR_AYNI", "BG_ESKI_ABD", "BG_ESKI_TR"):
        o = E["BG"][ad]; q = o["n_secilen"]
        L.append(f"| {ad} | {o['n']} | {o['kisa']} | {o['atesledi']} | {o['pay']} | {o['pay_kisa_haric']} | {q['q0']}/{q['q25']}/{q['q50']}/{q['q75']}/{q['q100']} | {o['son20']} | {o['son20_pay']} |")
    L += ["", "## F) Sessiz şeridin sonu (LIB_YES)", ""] + [f"- {ad}: n {o['n']}, T'den önce biten {o['T_den_once']}, (t-s)/(T-s) medyan {o['oran_medyan']}" for ad, o in F.items()]
    L += ["", "## H) Ham değer çeyreklikleri (q10 / q25 / medyan / q75 / q90)", ""]
    for grp, o in H.items():
        for g, q in o.items():
            L.append(f"- {grp} {g}: n {q['n']}, {q['q10']} / {q['q25']} / {q['q50']} / {q['q75']} / {q['q90']}")
    if R["uyari"]:
        L += ["", "## Uyarılar", ""] + [f"- {u}" for u in R["uyari"]]
    with open(Q2_YOL["rapor"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q2(_once=_CK_ONCE_Q2, _dosya="col_qwen_kesif2.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q2()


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
    except (Q2Hata, K1.QKHata) as ex:
        q2log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
