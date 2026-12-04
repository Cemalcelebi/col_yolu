# -*- coding: utf-8 -*-
"""
col_kural_a1 — ÇÖL KURALI ARAMA-1 (Qwen bırakıldı; kuralı biz arıyoruz). YALNIZ eğitim paketi; KEŞİF / kural araması: iz hükmü yok, getiri yok.
Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol; sınav dosyasının adı bu kaynakta geçmez). Ağ yok.

Arama alanı SABİT (ön kayıt): 17 özellik (F1-F17; F13-F17 AŞAMA 1c), dört zorunlu kapı, iki kural biçimi (BASİT kapı sayısı; AĞIRLIKLI sıra dönüşümlü L2 lojistik, C = 1),
hisse gruplu 5 kat x 20 tohum, çapasız bölge bulucu (7 sabit uzunluk), yapı sınaması (NEG-a, NEG-b), üç kabul şartı.
Özellik hesapları önceki keşif modüllerinden içe aktarılır (K1.dizi / _gec / yapi / atr30; K3.d_kapilar K45 tanımı; K4.gosterge EMA20 + Bollinger(20, 2)).

Komutlar:
  python col_kural_a1.py ozsinama   yalnız yapay veri (özellik değerleri elle hesaplanmış örnekte, geleceğe bakma, eğitim katı yalıtımı, gruplama,
                                    bulucu ve kesim mantığı, NEG-a / NEG-b üreticileri)
  python col_kural_a1.py kos        ön kapı + özellik matrisi + 20 tohum x 5 kat + bulucu + yapı sınaması + kabul; SONUC.json, RAPOR.md, SATIR.csv,
                                    COL_KURAL_V1.json (fiyat / kimlik yok)
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import datetime as _dt
import json
import logging
import math
import os
import pickle
import re
import sys
import warnings
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_A1 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1    # noqa: E402  (dizi, _gec, yapi, atr30, iou, paket_yukle; değiştirilmez)
import col_qwen_kesif2 as K2   # noqa: E402  (rastgele_seri, sozde_uzunluk, g_hepsi; değiştirilmez)
import col_qwen_kesif3 as K3   # noqa: E402  (Q3_ESIK K45 sabitleri, d_kapilar, hazirla, df_yap; değiştirilmez)
import col_qwen_kesif4 as K4   # noqa: E402  (gosterge: EMA20 + Bollinger(20, 2); r1_sozde_denetim; değiştirilmez)

a1log = logging.getLogger("col.col_kural_a1")
if not a1log.handlers:
    _ha = logging.StreamHandler(sys.stderr)
    _ha.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_kural_a1: %(message)s", "%H:%M:%S"))
    a1log.addHandler(_ha)
    a1log.setLevel(logging.INFO)
    a1log.propagate = False


class A1Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / ön kayıt / tutarlılık)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
A1_YOL = {
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_KURAL_A1_ON_KAYIT.md"),
    "k1_kod": os.path.abspath(K1.__file__), "k2_kod": os.path.abspath(K2.__file__),
    "k3_kod": os.path.abspath(K3.__file__), "k4_kod": os.path.abspath(K4.__file__),
    "r1_satir": os.path.join(K1.QK_DIZIN, "COL_QWEN_R1_KESIF_SATIR.csv"),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_KURAL_A1_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_KURAL_A1_RAPOR.md"),
    "satir": os.path.join(K1.QK_DIZIN, "COL_KURAL_A1_SATIR.csv"),
    "kural": os.path.join(K1.QK_DIZIN, "COL_KURAL_V1.json"),
}
A1_KOD_SHA = {"k1_kod": "d0f3723db9d91f1a3acdf6768109e2f180e2524f14da1f3f97c0f727a29ad92b",
              "k2_kod": "911a3964899cabca588f053b8bce48dc3ad4a426e1a11aefac7d0efce47f9e57",
              "k3_kod": "3b7e39c4948ffd0686be8465257c692ae13ab83ce99548ebd4e966ea05ab8e02",
              "k4_kod": "b9965c8289fc68a858aca7d2f01ab4cb5f82e22172a6b620de2f1c0b0c819b8a"}
A1_OZ = ["F1_tr_oran", "F2_bb_oran", "F3_govde_oran", "F4_dusus", "F5_dip_savunma", "F6_dip_erken", "F7_son10_dip_yok", "F8_boy_atr",
         "F9_konum120", "F10_ema_ustu", "F11_alt_ust", "F12_hacim_oran",
         "F13_serit_dusus", "F14_dip_duzluk", "F15_dusus_kontrast", "F16_egim", "F17_mum_genel"]          # F13-F17: AŞAMA 1c (TASARIM EKİ 2)
A1_YON = {"F1_tr_oran": "dusuk", "F2_bb_oran": "dusuk", "F3_govde_oran": "dusuk", "F4_dusus": "yuksek", "F5_dip_savunma": "mantik",
          "F6_dip_erken": "dusuk", "F7_son10_dip_yok": "mantik", "F8_boy_atr": "dusuk", "F9_konum120": "dusuk", "F10_ema_ustu": "yuksek",
          "F11_alt_ust": "dusuk", "F12_hacim_oran": "dusuk", "F13_serit_dusus": "dusuk", "F14_dip_duzluk": "dusuk", "F15_dusus_kontrast": "dusuk",
          "F16_egim": "dusuk", "F17_mum_genel": "dusuk"}
A1_P = {"pre_n": 30, "pre_min": 10, "bb_son": 10, "ema_son": 5, "k120": 120, "k120_min": 40, "yuzde_pos": 85, "rastgele_pay": 0.05,
        "C": 1.0, "kat": 5, "tohum_n": 20, "tohum0": K1.QK_TOHUM, "secim_auc": 0.03, "secim_pay": 0.10,
        "bul_lib_once": 30, "bul_adim": 5, "bul_bg_son": 100, "rs_n": 200, "rs_N": 600, "rs_sig": 0.03, "kar_n": 200, "kar_min_bar": 150,
        "neg_kat": 2.5, "p60_n": 60, "p60_min": 10, "p15_n": 15, "p15_min": 5, "p15_ust": 3, "once_min": 30, "duz_alt": 10, "duz_ust": 90}
A1_ZORUNLU = ["F17_mum_genel", "F2_bb_oran", "F5_dip_savunma", "F11_alt_ust"]   # AŞAMA 1c: Cemal'in 4 Aralık sözleri ZORUNLU KAPI (mum küçük, Bollinger dar, dip savunması, alt fitil kısa)
A1_ZJ = np.array([A1_OZ.index(k) for k in A1_ZORUNLU])
A1_PJ = np.array([j for j, k in enumerate(A1_OZ) if k not in A1_ZORUNLU])   # puan kapıları (8): F2, F4, F6, F7, F8, F9, F10, F12
A1_P["yuzde_zorunlu"] = 90
A1_ETIKET = {"kaynak": "paket"}   # TEK etiket kaynağı (etiket_bolgeleri); Cemal'in vereceği bölgelerle yeni ön kayıtta değişir
A1_IZGARA_YUZDE = [5, 20, 35, 50, 65, 80, 95]
A1_IZGARA = [17, 23, 28, 30, 36, 53, 87]       # LIB_YES bölge uzunluklarının yüzdelikleri (np.percentile, doğrusal; yuvarlanmış); kos yeniden hesaplar, farklıysa DURUR
A1_KABUL = {"K1_rastgele_max": 0.08, "K1_col_min": 0.50, "K1_auc_min": 0.80, "K2_ates_min": 0.50, "K2_iou": 0.30, "K2_iou_pay": 0.50,
            "K2_bg_max": 0.08, "K2_sentetik_max": 0.08, "K3_neg_max": 0.15, "K3_negb_min_n": 15}
A1_KARAR = {"evet": "KABUL SARTLARI SAGLANDI (referans)", "hayir": "BU YONTEMLE KURAL YOK (referans)"}   # D4: referans koşusu, saklı sınav bu kuralla AÇILMAZ


def _f(x):
    return K1._f(x)


# ================================================================ 1) pencere hazırlığı ve özellikler
def pencere(o, h, l, c, v, ok=None) -> Dict[str, Any]:
    """K1.dizi (TR: önceki GEÇERLİ kapanış) + K4.gosterge (EMA20, Bollinger genişliği; bütün barlardan, nedensel)."""
    P = K1.dizi(o, h, l, c, v, ok)
    G = K4.gosterge(K3.df_yap(P["o"], P["h"], P["l"], P["c"], P["v"]))
    P["ema"] = G["ema"].to_numpy(float); P["bbw"] = G["bb_width"].to_numpy(float)
    return P


def kes_p(P: Dict[str, Any], T: int) -> Dict[str, Any]:
    """Geleceğe bakma kapısı: yalnız 0..T barlarıyla YENİDEN kurulur (TR, EMA, Bollinger)."""
    return pencere(P["o"][:T + 1], P["h"][:T + 1], P["l"][:T + 1], P["c"][:T + 1], P["v"][:T + 1], P["ok"][:T + 1])


def _ort(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(np.mean(x)) if len(x) else math.nan


def _bol(a, b):
    return a / b if (math.isfinite(a) and math.isfinite(b) and b > 0) else math.nan


def ozellik(P: Dict[str, Any], s: int, e: int) -> np.ndarray:
    """F1-F17 (A1_OZ sırası). Yalnız <= e barları okunur. Tanımsız = NaN (kapıdan geçmez). Mantıksal: 1 / 0 / NaN."""
    X = np.full(len(A1_OZ), np.nan)
    if s < 0 or e >= P["n"] or e < s:
        return X
    g = K1._gec(P, s, e); m = len(g)
    if m == 0:
        return X
    pre = K1._gec(P, 0, s - 1)[-A1_P["pre_n"]:] if s > 0 else np.zeros(0, int)
    pre_ok = len(pre) >= A1_P["pre_min"]
    o, h, l, c, v, tr = P["o"], P["h"], P["l"], P["c"], P["v"], P["tr"]
    lz = float(np.min(l[g]))
    if pre_ok:
        X[0] = _bol(float(np.median(tr[g])), float(np.median(tr[pre])))
        X[1] = _bol(_ort(P["bbw"][g[-min(A1_P["bb_son"], m):]]), _ort(P["bbw"][pre]))
        X[2] = _bol(_ort(np.abs(c[g] - o[g]) / c[g]), _ort(np.abs(c[pre] - o[pre]) / c[pre]))
        X[3] = _bol(float(np.max(c[pre])), lz)
        X[11] = _bol(_ort(v[g]), _ort(v[pre]))
    E = K3.Q3_ESIK                                                     # R3 K4-K5 aynen
    r45 = float(np.min(l[g[-math.ceil(E["son_pay"] * m):]])) / lz if lz > 0 else math.nan
    X[4] = float(E["K45_alt"] < r45 <= E["K45_ust"]) if math.isfinite(r45) else math.nan
    n = e - s + 1
    X[5] = (int(g[int(np.argmin(l[g]))]) - s) / (n - 1) if n > 1 else math.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        Y = K1.yapi(P, s, e)                                           # R1: son10, yükseklik / ATR30, pos120
    X[6] = math.nan if Y.get("son10") is None else float(Y["son10"])
    X[7] = math.nan if Y.get("yukseklik_v") is None else float(Y["yukseklik_v"])
    if len(K1._gec(P, e - A1_P["k120"] + 1, e)) >= A1_P["k120_min"] and Y.get("pos120_v") is not None:
        X[8] = float(Y["pos120_v"])
    if m >= A1_P["ema_son"]:
        s5 = g[-A1_P["ema_son"]:]
        X[9] = float(np.sum(c[s5] > P["ema"][s5]))
    alt = _ort(np.minimum(o[g], c[g]) - l[g]); ust = _ort(h[g] - np.maximum(o[g], c[g]))
    X[10] = _bol(alt, ust)
    # --- AŞAMA 1c (TASARIM EKİ 2): Cemal'in dört örneğinden ölçü karşılıkları
    once = K1._gec(P, 0, s - 1) if s > 0 else np.zeros(0, int)        # pencerede s'den önceki bütün geçerli barlar
    p60 = once[-A1_P["p60_n"]:]; p15 = once[-A1_P["p15_n"]:]
    hz = float(np.max(h[g])); mc = float(np.median(c[g]))
    if len(p60) >= A1_P["p60_min"]:                                    # F13 şerit / düşüş yüksekliği
        X[12] = _bol(hz - lz, float(np.max(h[p60])) - lz)
    if m >= 2:                                                         # F14 dip düzlüğü; F16 eğim (geçerli bar sırasına doğrusal uyum)
        X[13] = _bol(float(np.percentile(l[g], A1_P["duz_ust"]) - np.percentile(l[g], A1_P["duz_alt"])), mc)
        X[15] = _bol(abs(float(np.polyfit(np.arange(m, dtype=float), c[g], 1)[0])) * (m - 1), mc)
    if len(p15) >= A1_P["p15_min"]:                                    # F15 düşüş mumlarıyla kontrast
        X[14] = _bol(float(np.median(tr[g])), float(np.mean(np.sort(tr[p15])[-A1_P["p15_ust"]:])))
    if len(once) >= A1_P["once_min"]:                                  # F17 genel mum boyu: pencerede öncesinin hepsine göre
        X[16] = _bol(float(np.median(tr[g] / c[g])), float(np.median(tr[once] / c[once])))
    return X


# ================================================================ 2) kurallar (BASİT, AĞIRLIKLI), AUC
def _gecis(X: np.ndarray, thr: np.ndarray) -> np.ndarray:
    """Kapı geçiş matrisi (n x 17, bool). NaN geçmez."""
    G = np.zeros(X.shape, bool)
    for j, ad in enumerate(A1_OZ):
        x = X[:, j]; y = A1_YON[ad]
        with np.errstate(invalid="ignore"):
            if y == "mantik":
                G[:, j] = x == 1
            elif y == "dusuk":
                G[:, j] = np.isfinite(x) & np.isfinite(thr[j]) & (x <= thr[j])
            else:
                G[:, j] = np.isfinite(x) & np.isfinite(thr[j]) & (x >= thr[j])
    return G


def esikler(Xp: np.ndarray) -> np.ndarray:
    """Eğitim katı çöllerinden eşikler: zorunlu sürekli kapılar (F17, F2, F11) %90'ın geçtiği değer; öteki sürekli kapılar %85 (düşük-iyi: yüzdelik,
    yüksek-iyi: 100 - yüzdelik). Mantık kapıları sabit (1 geçer)."""
    thr = np.full(len(A1_OZ), np.nan)
    for j, ad in enumerate(A1_OZ):
        if A1_YON[ad] == "mantik":
            continue
        x = Xp[:, j]; x = x[np.isfinite(x)]
        q = A1_P["yuzde_zorunlu"] if ad in A1_ZORUNLU else A1_P["yuzde_pos"]
        if len(x):
            thr[j] = float(np.percentile(x, q if A1_YON[ad] == "dusuk" else 100 - q))
    return thr


def zorunlu(X: np.ndarray, thr: np.ndarray) -> np.ndarray:
    """Dört zorunlu kapının HEPSİ (bool, n)."""
    return _gecis(X, thr)[:, A1_ZJ].all(1)


def egit_basit(Xp: np.ndarray, Xn: np.ndarray) -> Dict[str, Any]:
    """Kural = dört zorunlu kapı VE puan (kalan 8 kapıdan geçen sayı) >= k*; k* = eğitim rastgelelerinde (zorunlu dahil) geçme <= %5 olan EN KÜÇÜK k
    (0..13; 14 = hiç geçmez; 0 = kural yalnız zorunlu kapılar)."""
    thr = esikler(Xp)
    G = _gecis(Xn, thr); zn = G[:, A1_ZJ].all(1); sn = G[:, A1_PJ].sum(1)
    k = next(k for k in range(0, len(A1_PJ) + 2) if np.mean(zn & (sn >= k)) <= A1_P["rastgele_pay"])
    return {"bicim": "BASIT", "thr": thr, "k": int(k)}


def kol12_modeller(Xk: np.ndarray, hk: List[Any], Xn: np.ndarray, hn: List[Any], kat: Dict[Any, int], K: int = 5) -> Dict[str, Any]:
    """KOL-12 (E3, bilgi): BASİT kural yalnız Cemal'in kendi çizdiği kitaplık çöllerinden + rastgele EĞİTİM katlarından.
    'kat'[f]: kat f'deki hisseleri görmemiş kural (kalibre / değil / rastgele / öncesi o kattaki maddelerine uygulanır);
    'biri_disarida'[h]: h hissesinin kitaplık çöllerini görmemiş kural (h'nin katındaki rastgeleler de eğitimde yok); 12'nin kendi geçme payı bununla."""
    hk = list(hk); fk = np.array([kat[h] for h in hk]); fn = np.array([kat[h] for h in hn])
    out: Dict[str, Any] = {"kat": [egit_basit(Xk[fk != f], Xn[fn != f]) for f in range(K)], "biri_disarida": {}}
    for h in dict.fromkeys(hk):
        out["biri_disarida"][h] = egit_basit(Xk[np.array([x != h for x in hk])], Xn[fn != kat[h]])
    return out


def _sira_ref(Xtr: np.ndarray) -> List[np.ndarray]:
    return [np.sort(Xtr[:, j][np.isfinite(Xtr[:, j])]) for j in range(Xtr.shape[1])]


def _sira(X: np.ndarray, ref: List[np.ndarray]) -> np.ndarray:
    """Sıra dönüşümü (eğitim dağılımına göre, 0-1). Tanımsız: düşük-iyi -> 1, yüksek-iyi -> 0, mantık -> 0."""
    Z = np.zeros(X.shape)
    for j, ad in enumerate(A1_OZ):
        x = X[:, j]; y = A1_YON[ad]
        if y == "mantik":
            Z[:, j] = np.where(x == 1, 1.0, 0.0)
            continue
        r = ref[j]
        z = np.searchsorted(r, np.where(np.isfinite(x), x, 0.0), side="right") / max(len(r), 1)
        Z[:, j] = np.where(np.isfinite(x), z, 1.0 if y == "dusuk" else 0.0)
    return Z


def _lojistik(Z: np.ndarray, y: np.ndarray, C: float) -> np.ndarray:
    """L2 lojistik (kesişim cezasız): min sum log-kayıp + ||w||^2 / (2C). scipy L-BFGS."""
    from scipy.optimize import minimize
    A = np.c_[np.ones(len(Z)), Z]

    def fg(b):
        u = A @ b
        p = 1 / (1 + np.exp(-u))
        kay = np.sum(np.logaddexp(0, u) - y * u) + 0.5 / C * np.sum(b[1:] ** 2)
        gr = A.T @ (p - y); gr[1:] += b[1:] / C
        return kay, gr
    r = minimize(fg, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-9})
    if not r.success and r.nit < 5:
        raise A1Hata(f"lojistik yakınsamadı: {r.message}")
    return r.x


def egit_agirlikli(Xp: np.ndarray, Xn: np.ndarray) -> Dict[str, Any]:
    Xtr = np.r_[Xp, Xn]; ref = _sira_ref(Xtr)
    y = np.r_[np.ones(len(Xp)), np.zeros(len(Xn))]
    b = _lojistik(_sira(Xtr, ref), y, A1_P["C"])
    thr = esikler(Xp)
    z = np.sort(_puan_agirlikli(Xn, {"ref": ref, "b": b})[zorunlu(Xn, thr)])[::-1]     # zorunlu kapıdan geçen rastgelelerin puanları
    a = int(math.floor(A1_P["rastgele_pay"] * len(Xn)))                               # izinli geçen sayısı (bütün rastgelelere göre)
    kes = -math.inf if len(z) <= a else float(np.nextafter(z[a], np.inf))             # geçer: zorunlu VE puan >= kes (en düşük böyle puan)
    return {"bicim": "AGIRLIKLI", "ref": ref, "b": b, "kes": kes, "thr": thr}


def _puan_agirlikli(X: np.ndarray, M: Dict[str, Any]) -> np.ndarray:
    u = np.c_[np.ones(len(X)), _sira(X, M["ref"])] @ M["b"]
    return 1 / (1 + np.exp(-u))


def puan(X: np.ndarray, M: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray]:
    """(puan, geçti mi). Geçme = dört zorunlu kapı VE puan kesimi; zorunlu kapıdan kalan, puanı ne olursa olsun geçmez."""
    G = _gecis(X, M["thr"]); z = G[:, A1_ZJ].all(1)
    if M["bicim"] == "BASIT":
        p = G[:, A1_PJ].sum(1).astype(float)
        return p, z & (p >= M["k"])
    p = _puan_agirlikli(X, M)
    return p, z & (p >= M["kes"])


def egit(Xp, Xn, bicim):
    return egit_basit(Xp, Xn) if bicim == "BASIT" else egit_agirlikli(Xp, Xn)


def auc(pos, neg) -> float:
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return math.nan
    r = pd.Series(np.r_[pos, neg]).rank().to_numpy()
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def tek_auc(xp, xn, yon) -> float:
    """Tek özellik AUC'si (yön sabit; tanımsız en kötü)."""
    k = -1.0 if yon == "dusuk" else 1.0
    f = lambda x: np.where(np.isfinite(x), k * x, -np.inf)
    xp, xn = f(np.asarray(xp, float)), f(np.asarray(xn, float))
    return auc(np.where(np.isinf(xp), -1e300, xp), np.where(np.isinf(xn), -1e300, xn))


# ================================================================ 3) katlar (hisse gruplu)
def kat_ata(hisse_pos: Dict[Any, int], hisse_neg: Dict[Any, int], tohum: int, K: int = 5) -> Dict[Any, int]:
    """Hisse -> kat. LIB_YES içeren hisseler karıştırılıp en az LIB_YES'li kata; sonra öteki hisseler en az negatifli kata. Bir hisse tek katta."""
    r = np.random.default_rng(tohum)
    kat: Dict[Any, int] = {}; np_ = np.zeros(K); nn_ = np.zeros(K)
    hp = [h for h in hisse_pos if hisse_pos[h] > 0]
    for i in r.permutation(len(hp)):
        h = hp[i]; f = int(np.argmin(np_ + 1e-6 * nn_)); kat[h] = f; np_[f] += hisse_pos[h]; nn_[f] += hisse_neg.get(h, 0)
    kalan = [h for h in set(hisse_pos) | set(hisse_neg) if h not in kat]
    kalan = sorted(kalan, key=lambda x: str(x))
    for i in r.permutation(len(kalan)):
        h = kalan[i]; f = int(np.argmin(nn_)); kat[h] = f; nn_[f] += hisse_neg.get(h, 0)
    return kat


# ================================================================ 4) bulucu (çapasız), yapı negatifleri, sentetik seriler
def aday_ozellik(P, T: int, izgara=None) -> np.ndarray:
    """T'de her uzunluk için Z = [T-n+1, T] özellikleri (satır sırası = ızgara). Yalnız 0..T barları kullanılır (ozellik e = T)."""
    iz = A1_IZGARA if izgara is None else izgara
    return np.vstack([ozellik(P, T - n + 1, T) for n in iz])


def bul(Xa: np.ndarray, M: Dict[str, Any], izgara=None) -> Dict[str, Any]:
    """Bir T'nin aday satırlarından: ateş = herhangi bir n kesimi geçer; seçilen = en yüksek puan (eşitlikte uzun)."""
    iz = A1_IZGARA if izgara is None else izgara
    p, g = puan(Xa, M)
    if not g.any():
        return {"ates": False}
    i = max(np.flatnonzero(g), key=lambda j: (p[j], iz[j]))
    return {"ates": True, "n": int(iz[i]), "puan": float(p[i])}


def neg_a(P: Dict[str, Any], s: int, e: int) -> Dict[str, Any]:
    """NEG-a 'aynı gidiş, büyük mum': [s, e] içinde kapanış aynı; gövde ve fitiller 2,5 kat (aralık 2,5 kat)."""
    k = A1_P["neg_kat"]
    o, h, l, c, v = (P[x].copy() for x in "ohlcv")
    for t in range(s, e + 1):
        ust = h[t] - max(o[t], c[t]); alt = min(o[t], c[t]) - l[t]
        o[t] = c[t] - k * (c[t] - o[t])
        h[t] = max(o[t], c[t]) + k * ust; l[t] = min(o[t], c[t]) - k * alt
    l = np.maximum(l, 1e-9)
    return pencere(o, h, l, c, v, P["ok"])


def neg_b(P: Dict[str, Any], s: int, e: int) -> Dict[str, Any]:
    """NEG-b 'aynı mumlar, farklı gidiş': [s, e] barlarının getirisi (önceki bara göre) ve biçimi (o / c, h / c, l / c, hacim, geçerlilik) korunur;
    sıra getiriye göre azalan (en olumsuz getiriler sona): sonda yeni dip. Kapanış s-1'den yeniden zincirlenir; s sonrası barlar aynı."""
    o, h, l, c, v = (P[x].copy() for x in "ohlcv"); ok = P["ok"].copy()
    idx = np.arange(s, e + 1)
    r = np.log(c[idx] / c[idx - 1])
    bic = np.c_[o[idx] / c[idx], h[idx] / c[idx], l[idx] / c[idx], v[idx], ok[idx]]
    sira = np.argsort(-r, kind="stable")
    yeni_c = c[s - 1] * np.exp(np.cumsum(r[sira]))
    b = bic[sira]
    c[idx] = yeni_c; o[idx] = b[:, 0] * yeni_c; h[idx] = b[:, 1] * yeni_c; l[idx] = b[:, 2] * yeni_c; v[idx] = b[:, 3]; ok[idx] = b[:, 4] > 0.5
    return pencere(o, h, l, c, v, ok)


def negb_son_dip(Pz: Dict[str, Any], s: int, e: int) -> bool:
    """D2: üretilen NEG-b bölgesinde en düşük dip bölgenin son %20'sinde mi (üretici gerçekten 'sonda yeni dip' üretti mi)."""
    mz = int(np.argmin(Pz["l"][s:e + 1]))
    return bool(mz >= int(0.8 * (e - s + 1)))


def kabul3(na: float, nb_sondip: Optional[float], nb_n: int, nb_hepsi: Optional[float]) -> Dict[str, Any]:
    """KABUL-3 (D2): NEG-a <= %15; NEG-b ayağı yalnız sonda yeni dipli bölgelerde ve bu bölge sayısı >= 15 ise okunur, değilse ÖLÇÜLEMEDİ ve
    KABUL-3 yalnız NEG-a ile okunur. Bütün NEG-b payı bilgi."""
    okunur = nb_n >= A1_KABUL["K3_negb_min_n"] and nb_sondip is not None
    k3 = {"NEG_a": na, "NEG_b_hepsi_bilgi": nb_hepsi, "NEG_b_n": int(nb_n), "NEG_b": nb_sondip if okunur else None,
          "NEG_b_durum": "okundu" if okunur else "OLCULEMEDI"}
    k3["saglandi"] = bool(na <= A1_KABUL["K3_neg_max"] and (not okunur or nb_sondip <= A1_KABUL["K3_neg_max"]))
    return k3


def karistir(P: Dict[str, Any], tohum: int) -> Dict[str, Any]:
    """'Karıştırılmış gerçek': bar getirileri ve mum biçimleri (birlikte) sırası karıştırılıp ilk kapanıştan yeniden zincirlenir."""
    o, h, l, c, v, ok = (P[x] for x in ("o", "h", "l", "c", "v", "ok"))
    n = len(c)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.r_[0.0, np.log(c[1:] / c[:-1])]
    r = np.where(np.isfinite(r), r, 0.0)
    bic = np.c_[o / c, h / c, l / c, v, ok]
    pr = 1 + np.random.default_rng(tohum).permutation(n - 1)
    sira = np.r_[0, pr]
    cc = c[0] * np.exp(np.cumsum(r[sira]))
    b = bic[sira]
    okk = (b[:, 4] > 0.5) & np.all(np.isfinite(b[:, :4]), axis=1)
    return pencere(b[:, 0] * cc, b[:, 1] * cc, b[:, 2] * cc, cc, b[:, 3], okk)


def rastgele_p(t: int) -> Dict[str, Any]:
    R = K2.rastgele_seri(t, A1_P["rs_N"], A1_P["rs_sig"])
    return pencere(R["o"], R["h"], R["l"], R["c"], R["v"])


# ================================================================ 5) ÖZ SINAMA (yalnız yapay veri)
def _kucuk_ornek() -> Dict[str, Any]:
    """50 bar: 0..29 öncesi (l 20, h 22, o 20,5, c 21,5, v 2); 30..49 bölge (l 10, h 11, o 10,25, c 10,75, v 1); bölgenin 3. barında l 9,5."""
    n = 50; l = np.r_[np.full(30, 20.0), np.full(20, 10.0)]; h = l + np.r_[np.full(30, 2.0), np.full(20, 1.0)]
    o = np.r_[np.full(30, 20.5), np.full(20, 10.25)]; c = np.r_[np.full(30, 21.5), np.full(20, 10.75)]; v = np.r_[np.full(30, 2.0), np.full(20, 1.0)]
    l[33] = 9.5
    return pencere(o, h, l, c, v)


def _yapay_col(tohum: int, N: int = 370) -> Dict[str, Any]:
    D = K4.yapay4("poz", N=N, tohum=tohum)                            # R4 yapay çölü (gövde 0: açılış = kapanış)
    c = D.close.to_numpy(); h = D.high.to_numpy().copy(); l = D.low.to_numpy().copy()
    k = np.where(np.arange(N) >= 250, 0.5, 1.0)                        # şeritte mum aralığı yarıya (öncesine göre bariz küçük mum; F17)
    h = c + k * (h - c); l = c - k * (c - l)
    ar = h - l; o = c + 0.2 * ar * np.where(np.arange(N) % 2, 1.0, -1.0)  # gövde = aralığın 0,2'si (F3 tanımlı)
    return pencere(o, h, l, c, D.volume)


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        a1log.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise A1Hata(f"öz sınama KALDI: {ad} (ham {ham})")

    # (1) elle hesaplanmış küçük örnek
    P = _kucuk_ornek(); X = ozellik(P, 30, 49)
    bek = {"F1_tr_oran": 0.5, "F3_govde_oran": (0.5 / 10.75) / (1 / 21.5), "F4_dusus": 21.5 / 9.5, "F5_dip_savunma": 1.0, "F6_dip_erken": 3 / 19,
           "F7_son10_dip_yok": 1.0, "F8_boy_atr": (11 - 9.5) / 2.0, "F9_konum120": (10.75 - 9.5) / (22 - 9.5), "F10_ema_ustu": 0.0,
           "F11_alt_ust": ((19 * 0.25 + 0.75) / 20) / 0.25, "F12_hacim_oran": 0.5,
           "F13_serit_dusus": (11 - 9.5) / (22 - 9.5), "F14_dip_duzluk": 0.0, "F15_dusus_kontrast": 1 / 2, "F16_egim": 0.0, "F17_mum_genel": (1 / 10.75) / (2 / 21.5)}
    fark = {k: (_f(X[A1_OZ.index(k)]), _f(b)) for k, b in bek.items() if not (abs(X[A1_OZ.index(k)] - b) < 1e-9)}
    iddia("özellikler elle hesaplanan değerlerle aynı (F1, F3-F17; küçük örnek)", {"fark": fark, "X": [_f(x) for x in X]}, not fark)
    # F2 ve F10 bağımsız döngüyle (gürültülü örnek)
    r = np.random.default_rng(5); n = 120
    c = 50 * np.exp(np.cumsum(r.normal(0, 0.02, n))); o = c * np.exp(r.normal(0, 0.01, n))
    h = np.maximum(o, c) * (1 + np.abs(r.normal(0, 0.01, n))); l = np.minimum(o, c) * (1 - np.abs(r.normal(0, 0.01, n)))
    Pg = pencere(o, h, l, c, np.ones(n)); s, e = 80, 119; Xg = ozellik(Pg, s, e)
    bw = np.full(n, np.nan); em = np.zeros(n); al = 2 / 21
    for t in range(n):
        em[t] = c[t] if t == 0 else al * c[t] + (1 - al) * em[t - 1]
        if t >= 19:
            w = c[t - 19:t + 1]; bw[t] = 4 * np.std(w, ddof=1) / np.mean(w)
    f2 = np.mean(bw[110:120]) / np.mean(bw[50:80]); f10 = float(np.sum(c[115:120] > em[115:120]))
    iddia("F2 (Bollinger) ve F10 (EMA) bağımsız döngüyle aynı", {"F2": (_f(Xg[1]), _f(f2)), "F10": (Xg[9], f10)}, abs(Xg[1] - f2) < 1e-9 and Xg[9] == f10)
    trb = np.r_[h[0] - l[0], [max(h[t] - l[t], abs(h[t] - c[t - 1]), abs(l[t] - c[t - 1])) for t in range(1, n)]]
    lz_ = l[80:120].min()
    yeni = {"F13_serit_dusus": (h[80:120].max() - lz_) / (h[20:80].max() - lz_),
            "F14_dip_duzluk": (np.percentile(l[80:120], 90) - np.percentile(l[80:120], 10)) / np.median(c[80:120]),
            "F15_dusus_kontrast": np.median(trb[80:120]) / np.mean(sorted(trb[65:80])[-3:]),
            "F16_egim": abs(np.polyfit(np.arange(40.0), c[80:120], 1)[0]) * 39 / np.median(c[80:120]),
            "F17_mum_genel": np.median(trb[80:120] / c[80:120]) / np.median(trb[:80] / c[:80])}
    fy = {k: (_f(Xg[A1_OZ.index(k)]), _f(v)) for k, v in yeni.items()}
    iddia("F13-F17 bağımsız döngüyle aynı (gürültülü örnek; P60 = 20..79, P15 = 65..79, ÖNCE = 0..79)", fy,
          all(abs(Xg[A1_OZ.index(k)] - v) < 1e-9 for k, v in yeni.items()))
    # tanımsız: öncesi < 10 geçerli bar
    Xu = ozellik(P, 5, 49)
    iddia("öncesi 5 geçerli bar: F1-F4, F12, F13 (P60 < 10), F17 (ÖNCE < 30) tanımsız; F15 (P15 >= 5) tanımlı",
          [_f(x) for x in Xu[[0, 1, 2, 3, 11, 12, 16, 14]]], np.all(np.isnan(Xu[[0, 1, 2, 3, 11, 12, 16]])) and np.isfinite(Xu[14]))
    # (2) geleceğe bakma
    C = _yapay_col(3); T = 330
    Xk = aday_ozellik(kes_p(C, T), T)
    Cx = pencere(np.r_[C["o"][:T + 1], np.full(39, 5.0)], np.r_[C["h"][:T + 1], np.full(39, 500.0)], np.r_[C["l"][:T + 1], np.full(39, 0.5)],
                 np.r_[C["c"][:T + 1], np.full(39, 400.0)], np.r_[C["v"][:T + 1], np.full(39, 9.0)])
    Xu2 = aday_ozellik(Cx, T)
    iddia("geleceğe bakma: T sonrası barlar değişince T'deki bütün aday özellikleri aynı", {"esit": bool(np.array_equal(Xk, Xu2, equal_nan=True))},
          np.array_equal(Xk, Xu2, equal_nan=True))
    # (3) eğitim katı yalıtımı: test satırları değişince eşik / k* aynı
    r = np.random.default_rng(11)
    NF = len(A1_OZ); ZC = [A1_OZ.index(k) for k in A1_ZORUNLU if A1_YON[k] != "mantik"]   # zorunlu sürekli kapı sütunları (F17, F2, F11)
    Xp = r.normal(0, 1, (37, NF)); Xn = r.normal(0.8, 1, (400, NF)); Xp[:, [4, 6]] = 1; Xn[:, [4, 6]] = r.integers(0, 2, (400, 2))
    tr_p = np.arange(37) % 5 != 0; tr_n = np.arange(400) % 5 != 0
    M1 = egit_basit(Xp[tr_p], Xn[tr_n])
    Xp2, Xn2 = Xp.copy(), Xn.copy(); Xp2[~tr_p] = 99.0; Xn2[~tr_n] = -99.0
    M2 = egit_basit(Xp2[tr_p], Xn2[tr_n])
    W1 = egit_agirlikli(Xp[tr_p], Xn[tr_n]); W2 = egit_agirlikli(Xp2[tr_p], Xn2[tr_n])
    iddia("eşik / k* / ağırlıklar yalnız eğitim katından (test katı değişince aynı)", {"k": (M1["k"], M2["k"]), "kes": (_f(W1["kes"]), _f(W2["kes"]))},
          np.array_equal(M1["thr"], M2["thr"], equal_nan=True) and M1["k"] == M2["k"] and np.allclose(W1["b"], W2["b"]) and W1["kes"] == W2["kes"])
    Gn = _gecis(Xn[tr_n], M1["thr"]); zn = Gn[:, A1_ZJ].all(1); sn = Gn[:, A1_PJ].sum(1)
    pk = lambda k: float(np.mean(zn & (sn >= k)))
    iddia("k* = eğitim rastgelelerinde (zorunlu dahil) geçme <= %5 olan en küçük k", {"k": M1["k"], "pay_k": _f(pk(M1["k"])), "pay_k_1": _f(pk(M1["k"] - 1))},
          pk(M1["k"]) <= 0.05 and (M1["k"] == 0 or pk(M1["k"] - 1) > 0.05))
    Xt = Xp[tr_p]
    bek_thr = {16: np.percentile(Xt[:, 16], 90), 1: np.percentile(Xt[:, 1], 90), 10: np.percentile(Xt[:, 10], 90), 0: np.percentile(Xt[:, 0], 85),
               2: np.percentile(Xt[:, 2], 85), 12: np.percentile(Xt[:, 12], 85), 3: np.percentile(Xt[:, 3], 15), 9: np.percentile(Xt[:, 9], 15)}
    iddia("eşikler: zorunlu F17 / F2 / F11 %90, öteki kapılar (F1, F3, F13 dahil) %85 (yüksek-iyi 15. yüzdelik)", {j: (_f(M1["thr"][j]), _f(v)) for j, v in bek_thr.items()},
          all(M1["thr"][j] == v for j, v in bek_thr.items()))
    pw = _puan_agirlikli(Xn[tr_n], W1); zw = zorunlu(Xn[tr_n], W1["thr"])
    alt = np.mean(zw & (pw >= np.nextafter(W1["kes"], -np.inf))) if np.isfinite(W1["kes"]) else 0.0
    iddia("AĞIRLIKLI kesim: zorunlu VE puan >= kesim eğitim rastgelelerinin <= %5'i; kesim en düşük böyle puan",
          {"pay": _f(np.mean(zw & (pw >= W1["kes"]))), "bir_alt": _f(alt)}, np.mean(zw & (pw >= W1["kes"])) <= 0.05 and (not np.isfinite(W1["kes"]) or alt > 0.05))
    # zorunlu kapıdan kalan, puanı ne olursa olsun geçmez
    iyi = Xp[tr_p][:1].copy()
    for j, ad in enumerate(A1_OZ):
        iyi[0, j] = 1.0 if A1_YON[ad] == "mantik" else (-99.0 if A1_YON[ad] == "dusuk" else 99.0)
    sonuc_iyi = [bool(puan(iyi, M)[1][0]) for M in (M1, W1)]
    kalan = {}
    for ad in A1_ZORUNLU:
        x = iyi.copy(); j = A1_OZ.index(ad); x[0, j] = 0.0 if A1_YON[ad] == "mantik" else 99.0
        kalan[ad] = [bool(puan(x, M)[1][0]) for M in (M1, W1)] + [int(puan(x, M1)[0][0])]
    iddia("zorunlu kapıdan kalan bölge en yüksek puanla da geçmez (iki biçim); bütün kapıları geçen geçer", {"iyi": sonuc_iyi, "kalan": kalan},
          all(sonuc_iyi) and not any(v[0] or v[1] for v in kalan.values()) and all(v[2] == len(A1_PJ) for v in kalan.values()))
    # k* = 0: zorunlu kapılar rastgeleleri tek başına <= %5'e indiriyor
    Xn0 = Xn.copy(); Xn0[:, 16] = 50.0
    M0 = egit_basit(Xp, Xn0); kotu = np.full((1, len(A1_OZ)), np.nan)                # puan kapılarının hepsi tanımsız (puan 0)
    kotu[0, ZC] = -99.0; kotu[0, 4] = 1.0                                             # zorunlu kapılar geçer
    iddia("k* = 0 durumu: kural yalnız zorunlu kapılar (puan 0 olan çöl geçer)", {"k": M0["k"], "puan": float(puan(kotu, M0)[0][0]), "gec": bool(puan(kotu, M0)[1][0])},
          M0["k"] == 0 and bool(puan(kotu, M0)[1][0]) == bool(zorunlu(kotu, M0["thr"])[0]) and bool(zorunlu(kotu, M0["thr"])[0]))
    # KOL-12 eğitim yalıtımı (E3)
    hk12 = [f"K{i // 2}" for i in range(12)]; hn12 = [f"N{i % 40}" for i in range(400)]
    kat12 = {h: i % 5 for i, h in enumerate(dict.fromkeys(hk12 + hn12))}
    Xk12 = Xp[:12].copy(); K12a = kol12_modeller(Xk12, hk12, Xn, hn12, kat12)
    Xk12b = Xk12.copy(); Xk12b[[0, 1]] = 77.0                         # K0 hissesinin iki çölü değişir
    Xnb = Xn.copy(); f0 = np.array([kat12[h] == 0 for h in hn12]); Xnb[f0] = -77.0   # kat 0'daki rastgeleler değişir
    K12b = kol12_modeller(Xk12b, hk12, Xnb, hn12, kat12)
    ayni = lambda a, b: np.array_equal(a["thr"], b["thr"], equal_nan=True) and a["k"] == b["k"]
    iddia("KOL-12 yalıtımı: bir hissenin çölleri değişince 'biri dışarıda' kuralı aynı; kat 0 rastgeleleri değişince kat 0 kuralı aynı; eğitimde olanlar değişince kural değişir",
          {"K0_ayni": ayni(K12a["biri_disarida"]["K0"], K12b["biri_disarida"]["K0"]), "kat0_ayni": ayni(K12a["kat"][0], K12b["kat"][0]),
           "K1_degisti": not ayni(K12a["biri_disarida"]["K1"], K12b["biri_disarida"]["K1"])},
          ayni(K12a["biri_disarida"]["K0"], K12b["biri_disarida"]["K0"]) and ayni(K12a["kat"][0], K12b["kat"][0])
          and not ayni(K12a["biri_disarida"]["K1"], K12b["biri_disarida"]["K1"]) and len(K12a["biri_disarida"]) == 6)
    # (4) gruplama: aynı hisse iki kata düşmez; kat başına çöl dengesi
    hp = {f"H{i}": (2 if i % 3 == 0 else 1) for i in range(25)}; hn = {f"H{i}": int(r.integers(1, 6)) for i in range(20, 300)}
    K = kat_ata(hp, hn, 7)
    say = np.bincount([K[h] for h in hp for _ in range(hp[h])], minlength=5)
    iddia("gruplama: her hisse tek katta, bütün hisseler atanmış, çöller katlara dengeli", {"cöl_kat": say.tolist(), "hisse": len(K)},
          len(K) == len(set(hp) | set(hn)) and all(0 <= f < 5 for f in K.values()) and say.max() - say.min() <= 2)
    # (5) bulucu: yapay populasyonda eğitilen BASİT kural gömülü bölgede ateşler; rastgele seride kesim mantığı
    pos = []; neg = []
    Ny = 250 + 53                                                     # gömülü şerit 250..302 (53 bar = ızgaradaki bir uzunluk)
    for t in range(12):
        Cy = _yapay_col(100 + t, Ny); pos.append(ozellik(Cy, 250, Ny - 1))
    for t in range(60):
        Rr = rastgele_p(300 + t); L_ = A1_IZGARA[t % 7]; Nn = len(Rr["c"]); neg.append(ozellik(Rr, Nn - L_, Nn - 1))
    Mb = egit_basit(np.vstack(pos), np.vstack(neg))
    Tc = Ny - 1; iy = []; sessiz_dogru = []
    for t in range(10):                                               # eğitimde olmayan 10 gömülü yapay çöl (zorunlu eşikler %90: kenardakiler kalabilir)
        Xa_ = aday_ozellik(_yapay_col(900 + t, Ny), Tc); b1 = bul(Xa_, Mb)
        iy.append(K1.iou(Tc - b1["n"] + 1, Tc, 250, Tc) if b1["ates"] else None)
        if not b1["ates"]:                                            # ateşlemediyse her n'de ya zorunlu kapı kalmış ya puan < k*
            p_, _ = puan(Xa_, Mb); sessiz_dogru.append(bool(np.all(~zorunlu(Xa_, Mb["thr"]) | (p_ < Mb["k"]))))
    at_ = [x for x in iy if x is not None]
    iddia("bulucu: eğitimde olmayan 10 gömülü yapay çölde ateşleyenlerin hepsi gömülü şeritle IoU >= 0,5 (en az 1 ateş); ateşlemeyenlerin her n'si kesimin altında",
          {"k": Mb["k"], "iou": [_f(x) for x in iy], "ates": len(at_)}, len(at_) >= 1 and all(x >= 0.5 for x in at_) and all(sessiz_dogru))
    Cy = _yapay_col(900 + next(i for i, x in enumerate(iy) if x is not None), Ny)  # ateşleyen ilk örnek (NEG-a sınaması için)
    Na = neg_a(Cy, 250, Tc); Xa0 = ozellik(Cy, 250, Tc)[None, :]; Xa1 = ozellik(Na, 250, Tc)[None, :]
    g0 = _gecis(Xa0, Mb["thr"])[0]; g1 = _gecis(Xa1, Mb["thr"])[0]
    iddia("NEG-a örneği F17 zorunlu kapısından kalır (gömülü çölün kendisi zorunlu kapıları geçer)",
          {"cöl_zorunlu": bool(zorunlu(Xa0, Mb["thr"])[0]), "negA_F17": bool(g1[16]), "negA_gecti": bool(puan(Xa1, Mb)[1][0]),
           "F17": (_f(Xa0[0, 16]), _f(Xa1[0, 16]), _f(Mb["thr"][16]))},
          bool(zorunlu(Xa0, Mb["thr"])[0]) and g0[16] and not g1[16] and not bool(puan(Xa1, Mb)[1][0]))
    ates_rs = [bul(aday_ozellik(rastgele_p(500 + t), A1_P["rs_N"] - 1), Mb)["ates"] for t in range(40)]
    iddia("bulucu: düz rastgele yürüyüşte seri sonu ateş payı düşük (kesim eğitim rastgelelerinin <= %5'i; bilgi sınırı <= %20)",
          {"ates": int(sum(ates_rs)), "n": 40}, np.mean(ates_rs) <= 0.20)
    # (6) NEG-a / NEG-b üreticileri
    Cg = _yapay_col(3); s, e = 250, 369
    A = neg_a(Cg, s, e); Bn = neg_b(Cg, s, e)
    ar0 = Cg["h"][s:e + 1] - Cg["l"][s:e + 1]; ar1 = A["h"][s:e + 1] - A["l"][s:e + 1]
    iddia("NEG-a: kapanış aynı, aralık ve gövde 2,5 kat (bölge dışı aynı)",
          {"aralik_kat": _f(np.median(ar1 / ar0))},
          np.allclose(A["c"], Cg["c"]) and np.allclose(ar1, 2.5 * ar0) and np.allclose(np.abs(A["c"] - A["o"])[s:e + 1], 2.5 * np.abs(Cg["c"] - Cg["o"])[s:e + 1])
          and np.allclose(A["h"][:s], Cg["h"][:s]))
    bic0 = np.sort(np.round(Cg["h"][s:e + 1] / Cg["c"][s:e + 1], 9)); bic1 = np.sort(np.round(Bn["h"][s:e + 1] / Bn["c"][s:e + 1], 9))
    rb = np.log(Bn["c"][s:e + 1] / Bn["c"][s - 1:e])
    iddia("NEG-b: aynı mum biçimleri, getiriler azalan sırada, bölge sonu kapanışı ve bölge dışı aynı",
          {"azalan": bool(np.all(np.diff(rb) <= 1e-12))},
          np.allclose(bic0, bic1) and np.all(np.diff(rb) <= 1e-12) and np.isclose(Bn["c"][e], Cg["c"][e]) and np.allclose(Bn["l"][:s], Cg["l"][:s]))
    s2, e2 = 230, 300                                                 # net getirisi eksi bölge (düşüş sonu + şerit başı)
    B2 = neg_b(Cg, s2, e2); mz = int(np.argmin(B2["l"][s2:e2 + 1])); m = e2 - s2 + 1
    iddia("NEG-b: net getirisi eksi bölgede en düşük dip son %20'de (sonda yeni dip)", {"dip_yeri": mz, "m": m}, mz >= int(0.8 * m))
    # D2 alt küme seçimi ve KABUL-3 okuması
    d2 = (negb_son_dip(B2, s2, e2), negb_son_dip(Bn, s, e))
    iddia("D2: alt küme seçici net eksi bölgeyi alır, net artı (sonda yeni dip üretilmemiş) bölgeyi almaz", d2, d2 == (True, False))
    a_ = kabul3(0.10, 0.90, 14, 0.5); b_ = kabul3(0.10, 0.90, 15, 0.5); c_ = kabul3(0.10, 0.10, 15, 0.9); d_ = kabul3(0.20, None, 3, 0.0)
    iddia("D2: NEG-b sonda yeni dipli < 15 ise ÖLÇÜLEMEDİ ve KABUL-3 yalnız NEG-a; >= 15 ise okunur; bütün NEG-b yalnız bilgi",
          [(x["NEG_b_durum"], x["saglandi"]) for x in (a_, b_, c_, d_)],
          (a_["NEG_b_durum"], a_["saglandi"]) == ("OLCULEMEDI", True) and (b_["NEG_b_durum"], b_["saglandi"]) == ("okundu", False)
          and (c_["NEG_b_durum"], c_["saglandi"]) == ("okundu", True) and (d_["NEG_b_durum"], d_["saglandi"]) == ("OLCULEMEDI", False))
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        kay = fh.read()
    iddia("kaynakta sınav dosyası adı yok", ("sinav" + "_bars") in kay, ("sinav" + "_bars") not in kay)
    return S


# ================================================================ 6) ÖN KAPI
def on_kapi() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    Z["paket_sha"] = K1._sha(K1.QK_YOL["paket"])
    if Z["paket_sha"] != K1.QK_PAKET_SHA:
        raise A1Hata(f"paket sha tutmuyor: {Z['paket_sha']}")
    for ad, bek in A1_KOD_SHA.items():
        s = K1._sha(A1_YOL[ad])
        if s != bek:
            raise A1Hata(f"{ad} sha tutmuyor: {s}")
    IZ_KARNE.ik_kontrol_kapisi(A1_YOL["onkayit"])
    rel = os.path.relpath(A1_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise A1Hata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise A1Hata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    with open(A1_YOL["onkayit"], encoding="utf-8") as fh:
        m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", fh.read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise A1Hata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 7) ÖLÇÜM
def _q3(x) -> Dict[str, Any]:
    x = np.asarray([v for v in x if v is not None and np.isfinite(v)], float)
    return {"n": int(len(x)), "med": _f(np.median(x)) if len(x) else None, "min": _f(np.min(x)) if len(x) else None, "max": _f(np.max(x)) if len(x) else None}


def etiket_bolgeleri(W: pd.DataFrame, es: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """TEK etiket kaynağı (D4): kütüphane penceresi -> {label, s, e, sinif, kaynak}. A1_ETIKET['kaynak'] == 'paket': bölge ve etiket eğitim paketinden
    (WINDOWS region_start / region_end / label / reader2_view); kaynak kırılımı (D3) COL_QWEN_BOLME.json 'library' bölümündeki kaynak_liste'den
    ('kitaplik' = Cemal'in kendi çizdiği, 'kalibre_etiketler' = 18 Eylül göz setinden onayladıkları). Sınav bölümleri bellekte TUTULMAZ.
    Cemal'in vereceği bölgelerle yeni ön kayıtta yalnız bu işlev (ve A1_ETIKET) değişir."""
    if A1_ETIKET.get("kaynak") != "paket":
        raise A1Hata(f"tanımsız etiket kaynağı: {A1_ETIKET}")
    with open(K1._kapi_yol(K1.QK_YOL["bolme"]), encoding="utf-8") as fh:
        lib = json.load(fh)["library"]                                 # yalnız 'library' bölümü alınır; geri kalanı hemen bırakılır
    kl = {x["lib_key"]: x["kaynak_liste"] for x in lib}
    del lib
    out: Dict[str, Dict[str, Any]] = {}
    for r in W.itertuples():
        if r.family != "LIBRARY":
            continue
        k = kl.get(es[r.win_id]["lib_key"])
        if k not in ("kitaplik", "kalibre_etiketler"):
            raise A1Hata(f"{r.win_id}: kütüphane kaynağı bulunamadı")
        out[r.win_id] = {"label": r.label, "s": int(r.region_start), "e": int(r.region_end),
                         "sinif": r.reader2_view if isinstance(r.reader2_view, str) else None, "kaynak": "kitaplik" if k == "kitaplik" else "kalibre"}
    return out


def veri_yukle() -> Dict[str, Any]:
    bars, wins, es = K1.paket_yukle()
    with open(K1._kapi_yol(K1.QK_YOL["anahtar"]), "rb") as fh:       # YALNIZ gruplama için hisse kimliği (bellekte; hiçbir çıktıya yazılmaz)
        A = pickle.load(fh)["pencere"]
    hisse = {w: (A[w].get("market"), A[w].get("sembol")) for w in wins.win_id}
    del A
    PW: Dict[str, Dict[str, Any]] = {}
    for w, g in bars.groupby("win_id", sort=False):
        g = g.sort_values("bar")
        if not (g.bar.to_numpy() == np.arange(len(g))).all():
            raise A1Hata(f"{w}: bar numaraları ardışık değil")
        PW[w] = pencere(g.o, g.h, g.l, g.c, g.v, g.ok.to_numpy() == 1)
    W = wins.copy(); W["grup"] = [K1._grup(r, es) for r in W.itertuples()]
    ET = etiket_bolgeleri(W, es)
    W["label"] = [ET[w]["label"] if w in ET else lb for w, lb in zip(W.win_id, W.label)]
    W["region_start"] = [ET[w]["s"] if w in ET else x for w, x in zip(W.win_id, W.region_start)]
    W["region_end"] = [ET[w]["e"] if w in ET else x for w, x in zip(W.win_id, W.region_end)]
    W["reader2_view"] = [ET[w]["sinif"] if w in ET else None for w in W.win_id]
    W["kaynak"] = [ET[w]["kaynak"] if w in ET else None for w in W.win_id]
    return {"W": W, "PW": PW, "hisse": hisse}


def kos() -> Dict[str, Any]:
    Z = on_kapi()
    a1log.info("ön kapı açık: paket %s, ön kayıt %s, kod %s", Z["paket_sha"][:12], Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    D = veri_yukle(); W, PW, HS = D["W"], D["PW"], D["hisse"]
    ly = W[W.label == "LIB_YES"]
    iz = [int(round(x)) for x in np.percentile((ly.region_end - ly.region_start + 1).to_numpy(float), A1_IZGARA_YUZDE)]
    if iz != A1_IZGARA:
        raise A1Hata(f"uzunluk ızgarası ön kayıttan farklı: {iz}")
    SL = K2.sozde_uzunluk(W)
    # --- bölge maddeleri (kural eğitimi / sınaması)
    M: List[Dict[str, Any]] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        sn = r.reader2_view if isinstance(r.reader2_view, str) else None
        b = {"win_id": r.win_id, "label": r.label, "sinif": sn, "grup": r.grup, "hisse": HS[r.win_id], "kaynak": getattr(r, "kaynak", None)}
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            M.append(dict(b, tur="LIB_YES" if r.label == "LIB_YES" else "LIB_NO", s=s, e=e))
            if r.label == "LIB_YES":
                L = e - s + 1; e2 = s - K1.QK_Y["c_geri"]; s2 = e2 - L + 1
                if s2 >= K1.QK_Y["bolge_oncesi_min"]:
                    M.append(dict(b, tur="ONCESI", s=s2, e=e2))
                M.append(dict(b, tur="NEG_A", s=s, e=e)); M.append(dict(b, tur="NEG_B", s=s, e=e))
        elif SL[r.win_id] is not None:
            M.append(dict(b, tur="BG", s=N - SL[r.win_id], e=N - 1))
    K4.r1_sozde_denetim([{"win_id": x["win_id"], "kume": "BG", "rs": x["s"], "re": x["e"]} for x in M if x["tur"] == "BG"])
    if os.path.exists(A1_YOL["r1_satir"]):
        S1 = pd.read_csv(A1_YOL["r1_satir"]); S1 = S1[S1.kume == "LIB_ONCESI"]
        if {w: (int(a), int(b_)) for w, a, b_ in zip(S1.win_id, S1.s, S1.e)} != {x["win_id"]: (x["s"], x["e"]) for x in M if x["tur"] == "ONCESI"}:
            raise A1Hata("aynı hissenin öncesi bölgeleri R1 SATIR.csv ile farklı")
    for x in M:
        P = PW[x["win_id"]]
        Pz = neg_a(P, x["s"], x["e"]) if x["tur"] == "NEG_A" else neg_b(P, x["s"], x["e"]) if x["tur"] == "NEG_B" else P
        x["X"] = ozellik(Pz, x["s"], x["e"])
        if x["tur"] == "NEG_B":                                       # D2: NEG-b'de en düşük dip bölgenin son %20'sinde mi (net getirisi artı bölgede olmayabilir)
            x["negb_son_dip"] = negb_son_dip(Pz, x["s"], x["e"])
        if x["tur"] in ("LIB_YES", "LIB_NO", "BG", "ONCESI"):     # bilgi: R2 (G1-G4 dördü), R3 (K1-K6 hepsi)
            x["R2_dordu"] = bool(K2.g_hepsi(P, x["s"], x["e"])["dordu"])
            x["R3_hepsi"] = bool(K3.d_kapilar(K3.hazirla(K3.df_yap(P["o"], P["h"], P["l"], P["c"], P["v"])), x["s"], x["e"]).get("hepsi", False))
    a1log.info("bölge özellikleri: %d madde", len(M))
    # --- bulucu adayları (T düzeyi)
    BU: List[Dict[str, Any]] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        if r.family == "LIBRARY":
            s, e = int(r.region_start), int(r.region_end)
            Ts = [("SON", e)] + ([("ONCE", s - 1 - 5 * k) for k in range(A1_P["bul_lib_once"] // A1_P["bul_adim"])] if r.label == "LIB_YES" else [])
        else:
            Ts = [("SON" if k == 0 else "SON100", N - 1 - 5 * k) for k in range(A1_P["bul_bg_son"] // A1_P["bul_adim"])]
        for etk, T in Ts:
            if T < 1:
                continue
            BU.append({"win_id": r.win_id, "tur": r.label if r.family == "LIBRARY" else "BG", "etk": etk, "T": T, "hisse": HS[r.win_id], "kaynak": getattr(r, "kaynak", None),
                       "sinif": r.reader2_view if isinstance(r.reader2_view, str) else None, "Xa": aday_ozellik(P, T),
                       "rs": int(r.region_start) if r.family == "LIBRARY" else None, "re": int(r.region_end) if r.family == "LIBRARY" else None})
    a1log.info("bulucu adayları: %d T x %d uzunluk", len(BU), len(A1_IZGARA))
    # --- sentetik seriler (seri sonu)
    SY = [{"tur": "RW", "Xa": aday_ozellik(Pr, len(Pr["c"]) - 1)} for Pr in (rastgele_p(t) for t in range(A1_P["rs_n"]))]
    bgw = [r.win_id for r in W.itertuples() if r.family != "LIBRARY" and r.n_bars >= A1_P["kar_min_bar"]][:A1_P["kar_n"]]
    for i, w in enumerate(bgw):
        Pk = karistir(PW[w], A1_P["tohum0"] + i); SY.append({"tur": "KAR", "Xa": aday_ozellik(Pk, len(Pk["c"]) - 1)})
    a1log.info("sentetik seriler: %d", len(SY))

    pos = [x for x in M if x["tur"] == "LIB_YES"]; neg = [x for x in M if x["tur"] == "BG"]
    Xp_all = np.vstack([x["X"] for x in pos]); Xn_all = np.vstack([x["X"] for x in neg])
    hp: Dict[Any, int] = {}; hn: Dict[Any, int] = {}
    for x in pos:
        hp[x["hisse"]] = hp.get(x["hisse"], 0) + 1
    for x in neg:
        hn[x["hisse"]] = hn.get(x["hisse"], 0) + 1
    for x in M + BU:
        hn.setdefault(x["hisse"], 0)
    gruplar = {"col_37": lambda x: x["tur"] == "LIB_YES", "B": lambda x: x["tur"] == "LIB_YES" and x["sinif"] == "B",
               "S": lambda x: x["tur"] == "LIB_YES" and x["sinif"] == "S", "R": lambda x: x["tur"] == "LIB_YES" and x["sinif"] == "R",
               "X": lambda x: x["tur"] == "LIB_YES" and x["sinif"] == "X", "degil_7": lambda x: x["tur"] == "LIB_NO",
               "rastgele_400": lambda x: x["tur"] == "BG", "oncesi_30": lambda x: x["tur"] == "ONCESI",
               "NEG_a": lambda x: x["tur"] == "NEG_A", "NEG_b": lambda x: x["tur"] == "NEG_B",
               "NEG_b_sondip": lambda x: x["tur"] == "NEG_B" and x.get("negb_son_dip", False),
               "col_kitaplik_12": lambda x: x["tur"] == "LIB_YES" and x["kaynak"] == "kitaplik",
               "col_kalibre_25": lambda x: x["tur"] == "LIB_YES" and x["kaynak"] == "kalibre"}
    TG = ("col_37", "col_kitaplik_12", "col_kalibre_25", "rastgele_400", "degil_7", "oncesi_30", "NEG_a", "NEG_b")
    GI = {g: [i for i, x in enumerate(M) if f(x)] for g, f in gruplar.items()}
    XM = np.vstack([x["X"] for x in M])

    def tohum_kos(t_i: int, bicim: str) -> Dict[str, Any]:
        kat = kat_ata(hp, hn, A1_P["tohum0"] + t_i, A1_P["kat"])
        for h in set(x["hisse"] for x in M):
            if h not in kat:
                raise A1Hata("katı olmayan hisse")
        kM = np.array([kat[x["hisse"]] for x in M]); kp = np.array([kat[x["hisse"]] for x in pos]); kn = np.array([kat[x["hisse"]] for x in neg])
        modeller = [egit(Xp_all[kp != f], Xn_all[kn != f], bicim) for f in range(A1_P["kat"])]
        pu = np.full(len(M), np.nan); ge = np.zeros(len(M), bool); zo = np.zeros(len(M), bool)
        for f in range(A1_P["kat"]):
            i = np.flatnonzero(kM == f)
            if len(i):
                pu[i], ge[i] = puan(XM[i], modeller[f]); zo[i] = zorunlu(XM[i], modeller[f]["thr"])
        o: Dict[str, Any] = {"auc": auc(pu[GI["col_37"]], pu[GI["rastgele_400"]]),
                             "gec": {g: float(np.mean(ge[ix])) if ix else None for g, ix in GI.items()},
                             "k": [m_["k"] for m_ in modeller] if bicim == "BASIT" else None}
        if bicim == "BASIT":
            o["k_tablo"] = {g: [float(np.mean(zo[ix] & (pu[ix] >= k))) if ix else None for k in range(len(A1_PJ) + 1)] for g, ix in GI.items()}
            o["tek"] = {}
            for j, ad in enumerate(A1_OZ):
                gj = np.zeros(len(M), bool)
                for f in range(A1_P["kat"]):
                    i = np.flatnonzero(kM == f)
                    if len(i):
                        gj[i] = _gecis(XM[i], modeller[f]["thr"])[:, j]
                o["tek"][ad] = {g: float(np.mean(gj[GI[g]])) for g in TG}
            o["tek"]["ZORUNLU_HEPSI"] = {g: float(np.mean(zo[GI[g]])) for g in TG}
            o["puan_col"] = pu[GI["col_37"]].tolist()
            # KOL-12 (E3, bilgi): kitaplık 12 + rastgele eğitim katlarından kural
            ik = GI["col_kitaplik_12"]; hk = [M[i]["hisse"] for i in ik]
            K12 = kol12_modeller(XM[ik], hk, Xn_all, [x["hisse"] for x in neg], kat, A1_P["kat"])
            g12 = np.zeros(len(M), bool)
            for f in range(A1_P["kat"]):
                i = np.flatnonzero(kM == f)
                if len(i):
                    g12[i] = puan(XM[i], K12["kat"][f])[1]
            for i in ik:
                g12[i] = puan(XM[i:i + 1], K12["biri_disarida"][M[i]["hisse"]])[1][0]
            o["kol12"] = {g: float(np.mean(g12[GI[g]])) for g in ("col_kitaplik_12", "col_kalibre_25", "degil_7", "rastgele_400", "oncesi_30")}
            o["kol12_k"] = [m_["k"] for m_ in K12["kat"]] + [m_["k"] for m_ in K12["biri_disarida"].values()]
        # bulucu (o hisseyi görmemiş kat kuralı)
        bs = []
        for b_ in BU:
            rb = bul(b_["Xa"], modeller[kat[b_["hisse"]]])
            d = {"tur": b_["tur"], "etk": b_["etk"], "ates": rb["ates"], "sinif": b_["sinif"], "kaynak": b_["kaynak"]}
            if rb["ates"] and b_["rs"] is not None and b_["etk"] == "SON":
                d["iou"] = K1.iou(b_["T"] - rb["n"] + 1, b_["T"], b_["rs"], b_["re"])
            bs.append(d)
        lyS = [d for d in bs if d["tur"] == "LIB_YES" and d["etk"] == "SON"]; at = [d for d in lyS if d["ates"]]
        bgS = [d for d in bs if d["tur"] == "BG" and d["etk"] == "SON"]; bgA = [d for d in bs if d["tur"] == "BG"]
        _kk = lambda k_: [d["ates"] for d in lyS if d["kaynak"] == k_]
        o["bul"] = {"col_son_ates": float(np.mean([d["ates"] for d in lyS])), "col_son_ates_n": len(at),
                    "col_son_ates_kitaplik_12": float(np.mean(_kk("kitaplik"))) if _kk("kitaplik") else None,
                    "col_son_ates_kalibre_25": float(np.mean(_kk("kalibre"))) if _kk("kalibre") else None,
                    "iou03_pay_ates": float(np.mean([d["iou"] >= A1_KABUL["K2_iou"] for d in at])) if at else None,
                    "iou03_pay_37": float(np.sum([d["iou"] >= 0.3 for d in at]) / len(lyS)), "iou05_pay_37": float(np.sum([d["iou"] >= 0.5 for d in at]) / len(lyS)),
                    "iou_med": float(np.median([d["iou"] for d in at])) if at else None,
                    "col_once_T_pay": float(np.mean([d["ates"] for d in bs if d["tur"] == "LIB_YES" and d["etk"] == "ONCE"])),
                    "degil_son_ates": float(np.mean([d["ates"] for d in bs if d["tur"] == "LIB_NO"])),
                    "bg_son_ates": float(np.mean([d["ates"] for d in bgS])), "bg_bin_T": 1000 * float(np.mean([d["ates"] for d in bgA])), "bg_T": len(bgA)}
        return o

    sonuc: Dict[str, Any] = {}
    for bicim in ("BASIT", "AGIRLIKLI"):
        sonuc[bicim] = [tohum_kos(t, bicim) for t in range(A1_P["tohum_n"])]
        a1log.info("%s: 20 tohum bitti", bicim)

    def med(bicim, f):
        return float(np.median([f(o) for o in sonuc[bicim]]))
    oz = {b: {"auc": _q3([o["auc"] for o in sonuc[b]]), "col": _q3([o["gec"]["col_37"] for o in sonuc[b]]),
              "rastgele": _q3([o["gec"]["rastgele_400"] for o in sonuc[b]])} for b in sonuc}
    secim = "AGIRLIKLI" if (med("AGIRLIKLI", lambda o: o["auc"]) - med("BASIT", lambda o: o["auc"]) >= A1_P["secim_auc"]
                            and med("AGIRLIKLI", lambda o: o["gec"]["col_37"]) - med("BASIT", lambda o: o["gec"]["col_37"]) >= A1_P["secim_pay"]) else "BASIT"
    SO = sonuc[secim]
    # dondurulmuş kural (BÜTÜN veri) ve sentetik seriler
    MF = egit(Xp_all, Xn_all, secim)
    sy = {t: float(np.mean([bul(x["Xa"], MF)["ates"] for x in SY if x["tur"] == t])) for t in ("RW", "KAR")}
    # kabul
    k1 = {"auc": med(secim, lambda o: o["auc"]), "col": med(secim, lambda o: o["gec"]["col_37"]), "rastgele": med(secim, lambda o: o["gec"]["rastgele_400"])}
    k1["saglandi"] = bool(k1["rastgele"] <= A1_KABUL["K1_rastgele_max"] and k1["col"] >= A1_KABUL["K1_col_min"] and k1["auc"] >= A1_KABUL["K1_auc_min"])
    bm = {k: med(secim, lambda o, k=k: (o["bul"][k] if o["bul"][k] is not None else 0.0)) for k in SO[0]["bul"]}
    k2 = {"col_son_ates": bm["col_son_ates"], "iou03_pay_ates": bm["iou03_pay_ates"], "bg_son_ates": bm["bg_son_ates"], "RW": sy["RW"], "KAR": sy["KAR"]}
    k2["saglandi"] = bool(k2["col_son_ates"] >= A1_KABUL["K2_ates_min"] and k2["iou03_pay_ates"] >= A1_KABUL["K2_iou_pay"] and k2["bg_son_ates"] <= A1_KABUL["K2_bg_max"]
                       and k2["RW"] <= A1_KABUL["K2_sentetik_max"] and k2["KAR"] <= A1_KABUL["K2_sentetik_max"])
    nb = len(GI["NEG_b_sondip"])                                    # D2: b ayağı yalnız gerçekten 'sonda yeni dip' üretilen bölgelerde
    k3 = kabul3(med(secim, lambda o: o["gec"]["NEG_a"]), med(secim, lambda o: o["gec"]["NEG_b_sondip"]) if nb else None, nb,
                med(secim, lambda o: o["gec"]["NEG_b"]))
    karar = A1_KARAR["evet"] if (k1["saglandi"] and k2["saglandi"] and k3["saglandi"]) else A1_KARAR["hayir"]
    R: Dict[str, Any] = {"meta": Z, "parametre": A1_P, "izgara": A1_IZGARA, "kabul_esik": A1_KABUL, "secim": secim, "ozet": oz,
                         "kabul": {"K1": k1, "K2": k2, "K3": k3, "karar": karar}, "sentetik": sy}
    R["gruplar"] = {g: {gg: _q3([o["gec"][g] for o in sonuc[gg]]) for gg in sonuc} for g in GI}
    R["k_tablo"] = {g: [_q3([o["k_tablo"][g][k] for o in sonuc["BASIT"]]) for k in range(len(A1_PJ) + 1)] for g in GI}
    R["k_star"] = _q3([k for o in sonuc["BASIT"] for k in o["k"]])
    R["tek"] = {ad: {g: _q3([o["tek"][ad][g] for o in sonuc["BASIT"]]) for g in TG} for ad in A1_OZ + ["ZORUNLU_HEPSI"]}
    R["tek_auc"] = {ad: _f(tek_auc(Xp_all[:, j], Xn_all[:, j], A1_YON[ad])) if A1_YON[ad] != "mantik" else
                    _f(auc(np.nan_to_num(Xp_all[:, j]), np.nan_to_num(Xn_all[:, j]))) for j, ad in enumerate(A1_OZ)}
    R["tanimsiz"] = {g: {ad: int(np.sum(np.isnan(XM[GI[g], j]))) for j, ad in enumerate(A1_OZ)} for g in GI}
    R["kol12"] = {g: _q3([o["kol12"][g] for o in sonuc["BASIT"]]) for g in sonuc["BASIT"][0]["kol12"]}
    R["kol12_k"] = _q3([k for o in sonuc["BASIT"] for k in o["kol12_k"]])
    R["dagilim"] = {ad: {g: ([_f(np.nanpercentile(XM[GI[g], j], q)) for q in (25, 50, 75)] if np.isfinite(XM[GI[g], j]).any() else None)
                         for g in ("col_kitaplik_12", "col_kalibre_25", "degil_7", "rastgele_400")} for j, ad in enumerate(A1_OZ)}
    R["negb_son_dip"] = {"n": int(sum(x.get("negb_son_dip", False) for x in M)), "toplam": len(GI["NEG_b"])}
    R["bulucu"] = {gg: {k: _q3([o["bul"][k] for o in sonuc[gg]]) for k in sonuc[gg][0]["bul"]} for gg in sonuc}
    R["bilgi_R2_R3"] = {g: {"R2_dordu": _f(np.mean([M[i]["R2_dordu"] for i in ix])) if ix and "R2_dordu" in M[ix[0]] else None,
                            "R3_hepsi": _f(np.mean([M[i]["R3_hepsi"] for i in ix])) if ix and "R3_hepsi" in M[ix[0]] else None}
                        for g, ix in GI.items()}
    # dondurulmuş parametreler (fiyat / kimlik yok)
    KV: Dict[str, Any] = {"surum": "COL_KURAL_V1", "kabul": karar == A1_KARAR["evet"], "isaret": "kabul edildi (referans)" if karar == A1_KARAR["evet"] else "kabul edilmedi (referans)",
                          "referans": True, "sakli_sinav": "bu kuralla ACILMAZ (referans kosusu; D4)", "etiket_kaynagi": A1_ETIKET,
                          "bicim": secim, "ozellikler": A1_OZ, "zorunlu": A1_ZORUNLU, "yon": A1_YON, "izgara": A1_IZGARA, "parametre": A1_P, "onkayit_commit": Z["onkayit_commit"]}
    if secim == "BASIT":
        KV.update({"esik": [_f(x) for x in MF["thr"]], "k_star": MF["k"]})
    else:
        KV.update({"esik": [_f(x) for x in MF["thr"]], "agirlik": [float(x) for x in MF["b"]], "kesim": MF["kes"], "sira_ref": [[float(v) for v in r_] for r_ in MF["ref"]]})
    R["dondurulmus"] = {k: v for k, v in KV.items() if k not in ("sira_ref",)}
    # satır dosyası (fiyat yok, kimlik yok)
    rows = []
    for i, x in enumerate(M):
        d = {"win_id": x["win_id"], "tur": x["tur"], "label": x["label"], "sinif": x["sinif"], "kaynak": x["kaynak"], "grup": x["grup"], "s": x["s"], "e": x["e"],
             "negb_son_dip": x.get("negb_son_dip")}
        d.update({ad: _f(x["X"][j]) for j, ad in enumerate(A1_OZ)})
        d.update({"R2_dordu": x.get("R2_dordu"), "R3_hepsi": x.get("R3_hepsi")})
        rows.append(d)
    S = pd.DataFrame(rows)
    yasak = [c for c in S.columns if c in ("o", "h", "l", "c", "v", "open", "high", "low", "close", "volume", "lib_key", "hisse", "sembol")]
    if yasak:
        raise A1Hata(f"satır dosyasında yasak sütun: {yasak}")
    S.to_csv(A1_YOL["satir"], index=False)
    for yol, veri in ((A1_YOL["sonuc"], R), (A1_YOL["kural"], KV)):
        with open(yol + ".gecici", "w", encoding="utf-8") as fh:
            json.dump(veri, fh, ensure_ascii=False, indent=1, default=lambda v: v.tolist() if isinstance(v, np.ndarray) else _f(v))
        os.replace(yol + ".gecici", yol)
    rapor_yaz(R)
    a1log.info("yazıldı: %s, %s, %s, %s; karar %s", A1_YOL["sonuc"], A1_YOL["rapor"], A1_YOL["satir"], A1_YOL["kural"], karar)
    return R


def _m(o) -> str:
    return "-" if not o or o.get("med") is None else f"{o['med']:.3f} ({o['min']:.3f}-{o['max']:.3f})"


def rapor_yaz(R: Dict[str, Any]) -> None:
    Z = R["meta"]; K = R["kabul"]
    L = ["# ÇÖL KURALI ARAMA-1 (eğitim paketi; saklı sınav açılmadı) — yalnız sayı", "",
         f"Paket sha {Z['paket_sha'][:12]} · kod sha {Z['kod_sha'][:12]} · ön kayıt commit {Z['onkayit_commit'][:10]} ({Z['onkayit_commit_zaman']}) · koşu {Z['kos_zaman']}", "",
         "UYARI: özellik listesi önceki dört turda AYNI 37 çöle bakılarak seçildi; kat-dışı sayılar iyimserdir. Gerçek sınama saklı sınavdır.", "",
         "REFERANS KOŞUSU (Cemal, 4 Aralık: çöl kutuları tartışmalı; bölgeleri o verecek): sonuç ne olursa olsun saklı sınav bu kuralla AÇILMAZ.", "",
         f"Zorunlu kapılar (hepsi gerekir): {', '.join(A1_ZORUNLU)}; puan kapıları: {', '.join(A1_OZ[j] for j in A1_PJ)}.", "",
         f"Seçilen biçim: {R['secim']}. Sayılar: {R['parametre']['tohum_n']} tohum ortancası (en düşük-en yüksek).", "",
         "## Kabul", "",
         f"- KABUL-1: AUC {K['K1']['auc']:.3f}, çöl geçme {K['K1']['col']:.3f}, rastgele geçme {K['K1']['rastgele']:.3f} -> {'sağlandı' if K['K1']['saglandi'] else 'sağlanmadı'}",
         f"- KABUL-2: çöl T = bölge sonunda ateş {K['K2']['col_son_ates']:.3f}, ateşleyenlerde IoU >= 0,3 payı {K['K2']['iou03_pay_ates']:.3f}, arka plan pencere sonu {K['K2']['bg_son_ates']:.3f}, "
         f"rastgele yürüyüş {K['K2']['RW']:.3f}, karıştırılmış gerçek {K['K2']['KAR']:.3f} -> {'sağlandı' if K['K2']['saglandi'] else 'sağlanmadı'}",
         f"- KABUL-3: NEG-a {K['K3']['NEG_a']:.3f}, NEG-b (yalnız sonda yeni dipli {K['K3']['NEG_b_n']} bölge) "
         + (f"{K['K3']['NEG_b']:.3f}" if K['K3']['NEG_b'] is not None else "ÖLÇÜLEMEDİ (< 15 bölge; KABUL-3 yalnız NEG-a ile okundu)")
         + f"; bütün NEG-b bilgi {K['K3']['NEG_b_hepsi_bilgi']:.3f} -> {'sağlandı' if K['K3']['saglandi'] else 'sağlanmadı'}",
         f"- SONUÇ: {K['karar']}", "", "Alt şartlar (değer / eşik / fark puan; fark = eşiğe göre iyi yönde artı):", ""]
    E = R["kabul_esik"]
    for ad, v, esik, yon in (("K1 rastgele geçme", K["K1"]["rastgele"], E["K1_rastgele_max"], -1), ("K1 çöl geçme", K["K1"]["col"], E["K1_col_min"], 1),
                             ("K1 AUC", K["K1"]["auc"], E["K1_auc_min"], 1), ("K2 çöl bölge sonu ateş", K["K2"]["col_son_ates"], E["K2_ates_min"], 1),
                             ("K2 ateşlerde IoU >= 0,3 payı", K["K2"]["iou03_pay_ates"], E["K2_iou_pay"], 1), ("K2 arka plan pencere sonu", K["K2"]["bg_son_ates"], E["K2_bg_max"], -1),
                             ("K2 rastgele yürüyüş", K["K2"]["RW"], E["K2_sentetik_max"], -1), ("K2 karıştırılmış gerçek", K["K2"]["KAR"], E["K2_sentetik_max"], -1),
                             ("K3 NEG-a", K["K3"]["NEG_a"], E["K3_neg_max"], -1), ("K3 NEG-b (sonda yeni dipli)", K["K3"]["NEG_b"], E["K3_neg_max"], -1)):
        if v is None:
            L.append(f"- {ad}: ÖLÇÜLEMEDİ"); continue
        L.append(f"- {ad}: {v:.3f} / {esik:.2f} / {100 * yon * (v - esik):+.1f}")
    L += ["",
         "## Biçimler (kat-dışı)", "", "| biçim | AUC | çöl geçme | rastgele geçme |", "|---|---|---|---|"]
    for b, o in R["ozet"].items():
        L.append(f"| {b} | {_m(o['auc'])} | {_m(o['col'])} | {_m(o['rastgele'])} |")
    L += ["", "## Gruplar: geçme payı (her biçim kendi kesiminde)", "", "| grup | BASİT | AĞIRLIKLI | R2 dördü (bilgi) | R3 hepsi (bilgi) |", "|---|---|---|---|---|"]
    for g, o in R["gruplar"].items():
        bi = R["bilgi_R2_R3"][g]
        L.append(f"| {g} | {_m(o['BASIT'])} | {_m(o['AGIRLIKLI'])} | {bi['R2_dordu']} | {bi['R3_hepsi']} |")
    L += ["", f"## BASİT: 'zorunlu + puan >= k' geçme payı (ortanca; k = 0 satırı = yalnız zorunlu kapılar); k* kat başına {_m(R['k_star'])}", "",
          "| k | " + " | ".join(R["k_tablo"]) + " |", "|---|" + "---|" * len(R["k_tablo"])]
    for k in range(len(A1_PJ) + 1):
        L.append(f"| {k} | " + " | ".join("-" if R["k_tablo"][g][k]["med"] is None else f"{R['k_tablo'][g][k]['med']:.3f}" for g in R["k_tablo"]) + " |")
    L += ["", "## Tek özellik (BASİT eşiğiyle kat-dışı geçme payı; AUC bütün veride, yön sabit)", "",
          "| özellik | çöl | kitaplık 12 | kalibre 25 | rastgele | 'değil' | öncesi | NEG-a | NEG-b | AUC | tanımsız (çöl / rastgele) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for ad, o in R["tek"].items():
        zr = " (zorunlu)" if ad in A1_ZORUNLU else ""
        L.append(f"| {ad}{zr} | {_m(o['col_37'])} | {_m(o['col_kitaplik_12'])} | {_m(o['col_kalibre_25'])} | {_m(o['rastgele_400'])} | {_m(o['degil_7'])} | "
                 f"{_m(o['oncesi_30'])} | {_m(o['NEG_a'])} | {_m(o['NEG_b'])} | {R['tek_auc'].get(ad, '-')} | "
                 f"{R['tanimsiz']['col_37'].get(ad, '-')} / {R['tanimsiz']['rastgele_400'].get(ad, '-')} |")
    L += ["", "## Bulucu (çapasız; o hisseyi görmemiş kat kuralıyla)", "", "| ölçü | BASİT | AĞIRLIKLI |", "|---|---|---|"]
    for k in R["bulucu"]["BASIT"]:
        L.append(f"| {k} | {_m(R['bulucu']['BASIT'][k])} | {_m(R['bulucu']['AGIRLIKLI'][k])} |")
    L += ["", "## KOL-12 (bilgi, kabul dışı): kural yalnız Cemal'in kendi çizdiği 12 kitaplık çölünden (BASİT; kitaplık 12 'biri dışarıda', ötekiler o hisseyi görmemiş kat kuralıyla)", "",
          "Örneklem küçük (12 çöl; eşikler 9-11 çölden).", "", "| grup | geçme payı |", "|---|---|"]
    for g, o in R["kol12"].items():
        L.append(f"| {g} | {_m(o)} |")
    L += ["", f"KOL-12 k*: {_m(R['kol12_k'])}", "", "## Özellik dağılımı (bilgi): %25 / ortanca / %75", "",
          "| özellik | kitaplık 12 | kalibre 25 | 'değil' 7 | rastgele 400 |", "|---|---|---|---|---|"]
    for ad, o in R["dagilim"].items():
        L.append(f"| {ad} | " + " | ".join("-" if v is None else " / ".join("-" if x is None else f"{x:.3f}" for x in v) for v in o.values()) + " |")
    L += ["", f"NEG-b bilgisi: en düşük dip bölgenin son %20'sinde olan {R['negb_son_dip']['n']} / {R['negb_son_dip']['toplam']}"]
    L += ["", f"Sentetik seriler (dondurulmuş kural, seri sonunda ateş): rastgele yürüyüş {R['sentetik']['RW']:.3f}, karıştırılmış gerçek {R['sentetik']['KAR']:.3f}", "",
          f"Dondurulmuş kural: arastirma_cikti/col_qwen/COL_KURAL_V1.json ({R['dondurulmus']['isaret']})."]
    with open(A1_YOL["rapor"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_a1(_once=_CK_ONCE_A1, _dosya="col_kural_a1.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_a1()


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
    except (A1Hata, K4.Q4Hata, K3.Q3Hata, K1.QKHata, K2.Q2Hata) as ex:
        a1log.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
