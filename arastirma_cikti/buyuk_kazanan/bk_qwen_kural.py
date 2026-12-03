"""BK QWEN KURALLARI: dış model Qwen'in KÖR-48'den (24 BK + 24 BKy, hepsi oynak) çıkardığı beş kural (R1-R5), Qwen'in GÖRMEDİĞİ keşif
olaylarında, AYNEN verdiği eşiklerle ölçülür. İddia: sinyal öncesi 'soğuk' hisse büyük kazanan, 'sıcak' hisse büyük kayıp olur.

Ön kayıt: BK_QWEN_ON_KAYIT.md (kararlar A.1-A.12, uygulama B). `olc` ön kayıt git'e işlenmemiş / değişmiş ise DURUR.
Komutlar:
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py sagla     -> KÖR-48 tanım sağlaması (yalnız 48 olay; Qwen'in kendi örneklemi)
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py gelecek   -> bk_gelecek_testi (gunluge=False; BK günlüğüne yazmaz)
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py olc       -> kapı -> sağlama -> KALİBRASYON (önce, ayrı json) -> ölçüm -> json + rapor
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py olc2      -> EK-1 (2. yöntem, ay katmanlı): kapı -> KALİBRASYON2 -> SONUC2 + rapor bölümü
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py sagla2    -> 2. TUR tanım sağlaması (yalnız K1: TEK.xlsx ve üreteç yolu; Qwen sayıları)
  python arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py olc3      -> 2. TUR (ön kayıt BK_QWEN2_ON_KAYIT.md): kapı -> sağlama -> KALİBRASYON json -> K2 ölçümü
Veri: /root/.kasa/ham/bk/kesif (giriş <= 2024-12-31). Mühür / doğrulama verisi AÇILMAZ. anahtar.json'dan yalnız 'kor' bölümü okunur.
Satır verisi repo dışında: /root/.kasa/ham/bk/qwen/satir.pkl. Colab'da kod değişirse çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKQK = {k: id(v) for k, v in globals().items()}

import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.special import ndtr  # noqa: E402

_BKQK_DIZIN = os.path.dirname(os.path.abspath(__file__))
_BKQK_REPO = os.path.abspath(os.path.join(_BKQK_DIZIN, "..", ".."))
for _p_bkqk in (_BKQK_REPO, _BKQK_DIZIN):
    if _p_bkqk not in sys.path:
        sys.path.insert(0, _p_bkqk)

bkqklog = logging.getLogger("col.bk_qwen_kural")
if not bkqklog.handlers:
    _bkqk_h = logging.StreamHandler(sys.stderr)
    _bkqk_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_qwen_kural: %(message)s", "%H:%M:%S"))
    bkqklog.addHandler(_bkqk_h)
    bkqklog.setLevel(logging.INFO)
    bkqklog.propagate = False

# ================================================================ AYAR (ön kayıt; DEĞİŞMEZ)
BKQK_AYAR: Dict[str, Any] = {
    "surum": "BK_QWEN_KURAL v1.0 (2026-12-03)",
    "kesif": os.environ.get("BK_KESIF", "/root/.kasa/ham/bk/kesif"),
    "anahtar": "/root/.kasa/ham/bk/gorsel/anahtar.json",
    "satir": "/root/.kasa/ham/bk/qwen/satir.pkl",
    "onkayit": os.path.join(_BKQK_DIZIN, "BK_QWEN_ON_KAYIT.md"),
    "cikti_sonuc": os.path.join(_BKQK_DIZIN, "BK_QWEN_SONUC.json"),
    "cikti_kalib": os.path.join(_BKQK_DIZIN, "BK_QWEN_KALIBRASYON.json"),
    "cikti_rapor": os.path.join(_BKQK_DIZIN, "BK_QWEN_RAPOR.md"),
    "oynak_taban": 0.03,
    "esik": {"amp60": 0.065, "sg60": 0.07, "green20": 0.45, "maxup120": 0.15,
             "R5": {"amp60": 0.065, "cnt10_120": 3, "green20": 0.50, "maxup120": 0.15, "updown60": 1.0, "en_az": 4}},
    "kurallar": ["R1", "R2", "R3", "R4", "R5"],
    "karar2_kurallar": ["R1", "R3", "R4", "R5"],
    "ozellikler": ["amp60", "sg60", "green20", "maxup120", "cnt10_120", "updown60"],
    "B": 5000, "tohum": 20261203,
    "alfa1": 0.01, "alfa2": 0.0125, "anlamli": 0.03, "n_hucre": 30,
    "kalib": {"B": 1000, "tohum_W": 20261204, "a_tekrar": 2000, "a_tohum": 11, "a_oran": 0.10, "a_yanlilik": 0.005,
              "b_tekrar": 500, "b_tohum": 12, "b_delta": [0.03, 0.05], "b_esik": 0.50,
              "c_tekrar": 500, "c_tohum": 13, "c_oran": 0.10},
    "auc": {"B": 1000, "tohum": 14},
    "T": 60, "bk": 0.50, "bky": -1.0 / 3.0,
    "qwen48": {"R1": [22, 16, 6], "sg60_ge_007": [10, 1, 9], "R3": [16, 11, 5], "R4": [17, 11, 6], "R5": [12, 9, 3]},
    "qwen_auc48": {"amp60": 0.267, "sg60": 0.313, "cnt10_120": 0.318, "maxup120": 0.328, "green20": 0.369},
    "sg_dilim": [0.03, 0.04, 0.05, 0.07, np.inf],
}


class BKQKHata(RuntimeError):
    """Durdurucu hata: ön kayıt kapısı / veri / sağlama."""


_BKQK_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _bkqk_simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _bkqk_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ================================================================ 1) ÖZELLİKLER (yalnız dizin <= t)
def bkqk_ozellik_tek(O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray, t: int) -> Dict[str, float]:
    """Tek hisse dizileri (1B, tam geçmiş) ve sinyal günü dizini t. Yalnız [:t+1] okunur. Geçerli bar = O/H/L/C sonlu."""
    sl = slice(0, int(t) + 1)
    o, h, lo, c, v = (np.asarray(x[sl], dtype=float) for x in (O, H, L, C, V))
    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & np.isfinite(c)
    o, h, lo, c, v = o[ok], h[ok], lo[ok], c[ok], v[ok]
    nan = float("nan")
    out = {"amp60": nan, "green20": nan, "maxup120": nan, "cnt10_120": nan, "updown60": nan, "ud_pencere": 0.0}
    if len(c) >= 60:
        out["amp60"] = float(np.mean((h[-60:] - lo[-60:]) / c[-60:]))
    if len(c) >= 20:
        out["green20"] = float(np.mean(c[-20:] > o[-20:]))
    ret = c[1:] / c[:-1] - 1.0
    if len(ret) >= 120:
        r = ret[-120:]
        out["maxup120"] = float(np.max(r))
        out["cnt10_120"] = float(np.sum(r >= 0.10))
    if len(ret) >= 60:
        r = ret[-60:]
        vv = v[1:][-60:]
        vv = np.where(np.isfinite(vv), vv, 0.0)
        up, dn = float(vv[r > 0].sum()), float(vv[r < 0].sum())
        out["updown60"] = up / dn if dn > 0 else nan
        out["ud_pencere"] = 1.0
    return out


def bkqk_ozellik(M: Dict[str, np.ndarray], olaylar: pd.DataFrame) -> pd.DataFrame:
    """M: O/H/L/C/V matrisleri (satır = gün, sütun = hisse). olaylar: j, t_i, sg60 sütunlu; index olay_id. Döner: özellikler (index olay_id)."""
    sat = []
    for oid, j, t in zip(olaylar.index, olaylar["j"].to_numpy(int), olaylar["t_i"].to_numpy(int)):
        lo = max(0, t - 600)
        d = bkqk_ozellik_tek(*(M[a][lo:t + 1, j] for a in "OHLCV"), t - lo)
        if (np.isnan(d["maxup120"]) or np.isnan(d["amp60"])) and lo > 0:   # boşluklu seri: tam geçmiş
            d = bkqk_ozellik_tek(*(M[a][:t + 1, j] for a in "OHLCV"), t)
        d["olay_id"] = oid
        sat.append(d)
    F = pd.DataFrame(sat).set_index("olay_id")
    F["sg60"] = olaylar["sg60"].astype(float)
    return F


def bkqk_bayrak(F: pd.DataFrame) -> pd.DataFrame:
    """Beş kural bayrağı: 1.0 / 0.0 / NaN (kuralda dışarıda)."""
    E = BKQK_AYAR["esik"]; E5 = E["R5"]

    def b(x: pd.Series, kosul: pd.Series) -> pd.Series:
        return kosul.astype(float).where(x.notna())
    B = pd.DataFrame(index=F.index)
    B["R1"] = b(F.amp60, F.amp60 <= E["amp60"])
    B["R2"] = b(F.sg60, F.sg60 < E["sg60"])
    B["R3"] = b(F.green20, F.green20 <= E["green20"])
    B["R4"] = b(F.maxup120, F.maxup120 <= E["maxup120"])
    oy = bkqk_r5_oy(F)
    hesap = F.amp60.notna() & F.green20.notna() & F.maxup120.notna() & F.cnt10_120.notna() & (F.ud_pencere > 0)
    B["R5"] = (oy >= E5["en_az"]).astype(float).where(hesap)
    return B


def bkqk_r5_oy(F: pd.DataFrame) -> pd.Series:
    E5 = BKQK_AYAR["esik"]["R5"]
    oy = ((F.amp60 <= E5["amp60"]).astype(int) + (F.cnt10_120 <= E5["cnt10_120"]).astype(int) + (F.green20 <= E5["green20"]).astype(int)
          + (F.maxup120 <= E5["maxup120"]).astype(int) + (F.updown60 <= E5["updown60"]).fillna(False).astype(int))
    return oy.astype(float)


def bkqk_ozellik_veri(V: Dict[str, Any]) -> pd.DataFrame:
    """bk_gelecek_testi için: bk_veri_yukle sözlüğünden altı özellik + beş bayrak (bütün olaylar)."""
    Ol = V["olaylar"]
    M = {a: V[a] for a in "OHLCV"}
    F = bkqk_ozellik(M, Ol)
    return pd.concat([F[BKQK_AYAR["ozellikler"]], bkqk_bayrak(F)], axis=1)


# ================================================================ 2) İSTATİSTİK ÇEKİRDEĞİ (ay toplamları + ay kümeli bootstrap)
_BKQK_K = ["n", "bk", "by", "pos", "r", "f", "mb", "my"]


def bkqk_mekanik(sg: np.ndarray, T: int = 60) -> Tuple[np.ndarray, np.ndarray]:
    """Sıfır aritmetik sürüklenmeli lognormal: p_BK = 1 - Phi((ln 1,5 + s^2 T/2)/(s kök T)), p_BKy = Phi((ln(2/3) + s^2 T/2)/(s kök T))."""
    s = np.asarray(sg, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = s * np.sqrt(T); m = s * s * T / 2.0
        pbk = 1.0 - ndtr((np.log(1.5) + m) / d)
        pby = ndtr((np.log(2.0 / 3.0) + m) / d)
    return pbk, pby


def bkqk_hazir(df: pd.DataFrame) -> Dict[str, Any]:
    """df: giris, hucre, BK, BKy, r60, fark, sg60 sütunlu. Ay kodları + sabit diziler."""
    ay = pd.DatetimeIndex(df["giris"]).to_period("M").astype(str).to_numpy()
    aylar, kod = np.unique(ay, return_inverse=True)
    pbk, pby = bkqk_mekanik(df["sg60"].to_numpy(float), BKQK_AYAR["T"])
    X = {"n": np.ones(len(df)), "bk": df["BK"].to_numpy(float), "by": df["BKy"].to_numpy(float),
         "pos": (df["r60"].to_numpy(float) > 0).astype(float), "r": df["r60"].to_numpy(float), "f": df["fark"].to_numpy(float),
         "mb": pbk, "my": pby}
    return {"kod": kod, "aylar": aylar, "M": len(aylar), "X": X, "hucre": df["hucre"].to_numpy(str), "sg60": df["sg60"].to_numpy(float),
            "index": df.index, "df": df}


def bkqk_W(H: Dict[str, Any], B: int, rng: np.random.Generator) -> Dict[str, np.ndarray]:
    """Ay ağırlık matrisleri: birleşik ve hücre başına (hücrenin kendi ayları), B x M."""
    out = {}
    gruplar = {"birlesik": np.ones(len(H["kod"]), bool)}
    for h in sorted(set(H["hucre"])):
        gruplar[h] = H["hucre"] == h
    for ad, m in gruplar.items():
        al = np.unique(H["kod"][m])
        W = np.zeros((B, H["M"]))
        if len(al):
            I = rng.integers(0, len(al), size=(B, len(al)))
            np.add.at(W, (np.repeat(np.arange(B), len(al)), al[I].ravel()), 1.0)
        out[ad] = W
    return out


def _bkqk_S(H: Dict[str, Any], r: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Ay toplamları M x 16 (R içi 8, R dışı 8)."""
    M = H["M"]; kod = H["kod"]; X = H["X"]
    cols = [np.bincount(kod, weights=np.where(m, X[k], 0.0), minlength=M) for m in (r, d) for k in _BKQK_K]
    return np.stack(cols, axis=1)


def bkqk_istat(S: np.ndarray) -> Dict[str, np.ndarray]:
    """S: (..., 16) toplamlar -> ölçüler (dizi)."""
    a = {k: S[..., i] for i, k in enumerate(_BKQK_K)}; z = {k: S[..., 8 + i] for i, k in enumerate(_BKQK_K)}
    with np.errstate(invalid="ignore", divide="ignore"):
        p1, p0 = a["bk"] / a["n"], z["bk"] / z["n"]
        y1, y0 = a["by"] / a["n"], z["by"] / z["n"]
        net = (p1 - y1) - (p0 - y0)
        uc = a["bk"] / (a["bk"] + a["by"]) - z["bk"] / (z["bk"] + z["by"])
        mnet = (a["mb"] - a["my"]) / a["n"] - (z["mb"] - z["my"]) / z["n"]
        muc = a["mb"] / (a["mb"] + a["my"]) - z["mb"] / (z["mb"] + z["my"])
        return {"NET": net, "KAT": p1 / p0, "KAT_BKy": y1 / y0, "UC": uc, "para_fark": a["f"] / a["n"] - z["f"] / z["n"],
                "para_r60": a["r"] / a["n"] - z["r"] / z["n"], "mek_NET": mnet, "NET_eksi_mek": net - mnet, "mek_UC": muc, "UC_eksi_mek": uc - muc}


def _bkqk_q(x: np.ndarray, p: float) -> Optional[float]:
    x = x[np.isfinite(x)]
    return float(np.quantile(x, p)) if len(x) > 10 else None


def _bkqk_grup(df: pd.DataFrame, m: np.ndarray) -> Dict[str, Any]:
    x = df[m]; n = int(len(x))
    if not n:
        return {"n": 0}
    return {"n": n, "P_BK": float(x.BK.mean()), "P_BKy": float(x.BKy.mean()), "P_r60_arti": float((x.r60 > 0).mean()),
            "ort_r60": float(x.r60.mean()), "ortanca_r60": float(x.r60.median()), "ort_fark": float(x.fark.mean()),
            "ortanca_fark": float(x.fark.median()), "BK_sayi": int(x.BK.sum()), "BKy_sayi": int(x.BKy.sum())}


def bkqk_tablo(H: Dict[str, Any], bayrak: np.ndarray, W: Dict[str, np.ndarray], tam: bool = True) -> Dict[str, Any]:
    """Bir kural için birleşik + hücre tablosu. tam=False: yalnız karar için gerekenler (kalibrasyon hızı)."""
    b = np.asarray(bayrak, float); gec = np.isfinite(b); r = gec & (b > 0.5); d = gec & ~r
    S = _bkqk_S(H, r, d)
    out: Dict[str, Any] = {}
    gruplar = {"birlesik": np.ones(len(b), bool)}
    for h in sorted(set(H["hucre"])):
        gruplar[h] = H["hucre"] == h
    for ad, m in gruplar.items():
        Sm = _bkqk_S(H, r & m, d & m) if ad != "birlesik" else S
        nokta = bkqk_istat(Sm.sum(axis=0))
        Bst = bkqk_istat(W[ad] @ Sm)
        n1, n0 = int((r & m).sum()), int((d & m).sum())
        g: Dict[str, Any] = {"n_R": n1, "n_dis": n0, "NET": float(nokta["NET"]),
                             "NET95": [_bkqk_q(Bst["NET"], 0.025), _bkqk_q(Bst["NET"], 0.975)],
                             "NET_q01": _bkqk_q(Bst["NET"], BKQK_AYAR["alfa1"])}
        if tam:
            g.update({"n_hesapsiz": int((~gec & m).sum()), "kapsama": float(n1 / max(n1 + n0, 1)),
                      "R": _bkqk_grup(H["df"], r & m), "DIS": _bkqk_grup(H["df"], d & m),
                      "boot_gecerli_NET": int(np.isfinite(Bst["NET"]).sum()), "boot_gecerli_UC": int(np.isfinite(Bst["UC"]).sum())})
            for k in ("KAT", "KAT_BKy", "UC", "para_fark", "para_r60", "mek_NET", "NET_eksi_mek", "mek_UC", "UC_eksi_mek"):
                v = float(nokta[k]) if np.isfinite(nokta[k]) else None
                g[k] = v
                g[k + "95"] = [_bkqk_q(Bst[k], 0.025), _bkqk_q(Bst[k], 0.975)]
        out[ad] = g
    return out


def bkqk_karar1(T: Dict[str, Any]) -> str:
    """A.8: birleşik NET 1. yüzdelik > 0 VE (n_R >= 30 ve n_dis >= 30) hücrelerin hiçbirinde NET %95 üst uç < 0 -> ADAY;
    birleşik %95 üst uç < +0,03 -> TUTMADI; aksi ÖLÇÜLEMEDİ."""
    bl = T["birlesik"]; nh = BKQK_AYAR["n_hucre"]
    ters = any(h["n_R"] >= nh and h["n_dis"] >= nh and h["NET95"][1] is not None and h["NET95"][1] < 0
               for k, h in T.items() if k != "birlesik")
    if bl["NET_q01"] is not None and bl["NET_q01"] > 0 and not ters:
        return "ADAY"
    if bl["NET95"][1] is not None and bl["NET95"][1] < BKQK_AYAR["anlamli"]:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


def bkqk_katman_esik(sg: np.ndarray) -> List[float]:
    s = np.asarray(sg, float); s = s[np.isfinite(s)]
    return [float(np.quantile(s, 1 / 3)), float(np.quantile(s, 2 / 3))]


def bkqk_katman(H: Dict[str, Any], bayrak: np.ndarray, esik: List[float], W: np.ndarray) -> Dict[str, Any]:
    """A.9 KARAR-2: sg60 üçlüğü içinde NET, ağırlık n1 n0 / (n1 + n0); ay kümeli bootstrap (W)."""
    b = np.asarray(bayrak, float); gec = np.isfinite(b); r = gec & (b > 0.5); d = gec & ~r
    kat = np.digitize(H["sg60"], esik)          # 0, 1, 2
    M = H["M"]; kod = H["kod"]; X = H["X"]; cols = []
    for k in range(3):
        mk = kat == k
        for m in (r & mk, d & mk):
            for v in ("n", "bk", "by"):
                cols.append(np.bincount(kod, weights=np.where(m, X[v], 0.0), minlength=M))
    S = np.stack(cols, axis=1)

    def f(A: np.ndarray) -> np.ndarray:
        A = A.reshape(A.shape[:-1] + (3, 6))
        n1, b1, y1, n0, b0, y0 = (A[..., i] for i in range(6))
        with np.errstate(invalid="ignore", divide="ignore"):
            net = (b1 - y1) / n1 - (b0 - y0) / n0
            w = n1 * n0 / (n1 + n0)
        w = np.where(np.isfinite(net) & (n1 > 0) & (n0 > 0), w, 0.0); net = np.where(w > 0, net, 0.0)
        with np.errstate(invalid="ignore", divide="ignore"):
            return (w * net).sum(-1) / w.sum(-1)
    nokta = float(f(S.sum(0))); Bst = f(W @ S)
    lo, hi, q = _bkqk_q(Bst, 0.025), _bkqk_q(Bst, 0.975), _bkqk_q(Bst, BKQK_AYAR["alfa2"])
    if q is not None and q > 0:
        et = "VAR"
    elif hi is not None and hi < BKQK_AYAR["anlamli"]:
        et = "YOK"
    else:
        et = "ÖLÇÜLEMEDİ"
    katman = []
    for k in range(3):
        mk = kat == k
        katman.append({"n_R": int((r & mk).sum()), "n_dis": int((d & mk).sum()),
                       "NET": float(bkqk_istat(_bkqk_S(H, r & mk, d & mk).sum(0))["NET"])})
    return {"NET_katman": nokta, "NET95": [lo, hi], "q0125": q, "etiket": et, "esik": esik, "katmanlar": katman}


# ================================================================ 3) AUC (bilgi)
def bkqk_auc(x: np.ndarray, y: np.ndarray, w: Optional[np.ndarray] = None) -> float:
    """AUC = P(x_BK > x_BKy) + 0,5 P(eşit); y = 1 BK, 0 BKy; w olay ağırlığı."""
    x = np.asarray(x, float); y = np.asarray(y, int); w = np.ones(len(x)) if w is None else np.asarray(w, float)
    m = np.isfinite(x) & (w > 0); x, y, w = x[m], y[m], w[m]
    xp, wp = x[y == 1], w[y == 1]; xn, wn = x[y == 0], w[y == 0]
    if wp.sum() == 0 or wn.sum() == 0:
        return float("nan")
    o = np.argsort(xn); xn, wn = xn[o], wn[o]; cw = np.concatenate([[0.0], np.cumsum(wn)])
    lo = np.searchsorted(xn, xp, "left"); hi = np.searchsorted(xn, xp, "right")
    s = (wp * (cw[lo] + 0.5 * (cw[hi] - cw[lo]))).sum()
    return float(s / (wp.sum() * wn.sum()))


def bkqk_auc_tablo(D: pd.DataFrame, ozel: List[str], B: int, tohum: int) -> Dict[str, Any]:
    U = D[(D.BK == 1) | (D.BKy == 1)].copy()
    ay = pd.DatetimeIndex(U.giris).to_period("M").astype(str).to_numpy(); aylar, kod = np.unique(ay, return_inverse=True)
    rng = np.random.default_rng(tohum); out: Dict[str, Any] = {}
    for ad, m in (("birlesik", np.ones(len(U), bool)), ("K1", (U.hucre == "K1").to_numpy()), ("K2", (U.hucre == "K2").to_numpy())):
        al = np.unique(kod[m]); I = rng.integers(0, len(al), size=(B, len(al))); W = np.zeros((B, len(aylar)))
        np.add.at(W, (np.repeat(np.arange(B), len(al)), al[I].ravel()), 1.0)
        g = {"n_BK": int(U.BK[m].sum()), "n_BKy": int(U.BKy[m].sum())}
        for f in ozel:
            x = U[f].to_numpy(float); y = U.BK.to_numpy(int)
            nok = bkqk_auc(x[m], y[m])
            bs = np.array([bkqk_auc(x[m], y[m], W[b][kod[m]]) for b in range(B)])
            g[f] = {"AUC": nok, "AUC95": [_bkqk_q(bs, 0.025), _bkqk_q(bs, 0.975)], "n": int(np.isfinite(x[m]).sum())}
        out[ad] = g
    return out


# ================================================================ 4) KAPI ve VERİ
def _bkqk_git(yol: str) -> Dict[str, Any]:
    d = os.path.dirname(os.path.abspath(yol))
    try:
        c = subprocess.run(["git", "-C", d, "log", "-1", "--format=%H %cI", "--", os.path.abspath(yol)], capture_output=True, text=True, timeout=30)
        commit = c.stdout.strip() if c.returncode == 0 else ""
        q = subprocess.run(["git", "-C", d, "diff", "--quiet", "HEAD", "--", os.path.abspath(yol)], capture_output=True, timeout=30)
        degismis = q.returncode != 0
    except Exception as e:  # noqa: BLE001
        bkqklog.error("git denetimi yapılamadı: %s", e)
        return {"commit": "", "zaman": "", "degismis": True}
    p = commit.split(" ")
    return {"commit": p[0] if p and p[0] else "", "zaman": p[1] if len(p) > 1 else "", "degismis": degismis}


def bkqk_onkayit_kapisi(yol: Optional[str] = None) -> Dict[str, Any]:
    """Ön kayıt: var, IZ_KARNE kontrol kapısı geçer, git'te işlenmiş, commit'ten sonra değişmemiş. Aksi BKQKHata."""
    yol = yol or BKQK_AYAR["onkayit"]
    if not os.path.isfile(yol):
        raise BKQKHata(f"ön kayıt yok: {yol}")
    import IZ_KARNE  # noqa: E402  (yalnız okunur)
    try:
        kk = IZ_KARNE.ik_kontrol_kapisi(yol)
    except RuntimeError as e:
        raise BKQKHata(str(e)) from e
    g = _bkqk_git(yol)
    if not g["commit"]:
        raise BKQKHata(f"ön kayıt git'e işlenmemiş: {yol} (ana model commit etmeden ölçüm koşmaz)")
    if g["degismis"]:
        raise BKQKHata(f"ön kayıt commit'ten sonra değişmiş: {yol}")
    return {"yol": os.path.relpath(yol, _BKQK_REPO) if yol.startswith(_BKQK_REPO) else yol, "kontrol": kk["gecti"], "git": g,
            "sha": _bkqk_sha(yol)}


def bkqk_veri() -> Dict[str, Any]:
    K = BKQK_AYAR["kesif"]
    if "muhur" in os.path.realpath(K) or "dogrulama" in os.path.realpath(K):
        raise BKQKHata("keşif yolu mühür / doğrulama dizinine işaret ediyor")
    try:
        R = pd.read_pickle(os.path.join(K, "olaylar.pkl"))
        M = {a: np.load(os.path.join(K, a + ".npy")) for a in "OHLCV"}
        with open(BKQK_AYAR["anahtar"], encoding="utf-8") as f:
            kor = json.load(f)["kor"]            # yalnız kapanmış KÖR-48 bölümü
    except Exception as e:
        bkqklog.error("veri okunamadı: %s", e)
        raise BKQKHata(f"veri okunamadı: {e}") from e
    R = R[R.bolum == "kesif"].copy()
    if R.olay_id.duplicated().any():
        raise BKQKHata("olay_id tekil değil")
    if pd.to_datetime(R.giris).max() > pd.Timestamp("2024-12-31"):
        raise BKQKHata("keşif olaylarında giriş > 2024-12-31")
    R = R.set_index("olay_id")
    return {"R": R, "M": M, "kor": kor}


def bkqk_satir(V: Dict[str, Any]) -> pd.DataFrame:
    R = V["R"]
    F = bkqk_ozellik(V["M"], R)
    Bf = bkqk_bayrak(F)
    F["R5_oy"] = bkqk_r5_oy(F).where(Bf.R5.notna())
    X = pd.concat([R[["tur", "hucre", "giris", "tarih", "sembol", "r60", "fark", "BK", "BKy"]], F, Bf], axis=1)
    X["kor48"] = X.index.isin([v["olay_id"] for v in V["kor"].values()])
    return X


def bkqk_sagla(X: pd.DataFrame, kor: Dict[str, Any]) -> Dict[str, Any]:
    """A.6: KÖR-48'de Qwen sayıları."""
    ids = [v["olay_id"] for v in kor.values()]
    S = X.loc[ids]
    bk = pd.Series([kor[k]["sinif"] == "BK" for k in kor], index=ids)
    if not (S.BK.astype(bool) == bk).all():
        raise BKQKHata("KÖR-48 sınıfı paket BK sütunuyla uyuşmuyor")
    sgk = pd.Series([kor[k]["sg60"] for k in kor], index=ids)

    def say(m: pd.Series) -> List[int]:
        return [int(m.sum()), int(bk[m].sum()), int((~bk[m]).sum())]
    bul = {"R1": say(S.R1 == 1), "sg60_ge_007": say(S.sg60 >= 0.07), "R3": say(S.R3 == 1), "R4": say(S.R4 == 1), "R5": say(S.R5 == 1)}
    bek = BKQK_AYAR["qwen48"]
    return {"bulunan": bul, "qwen": bek, "tuttu": all(bul[k] == bek[k] for k in bek), "fark": {k: [bul[k], bek[k]] for k in bek if bul[k] != bek[k]},
            "sg60_anahtar_paket_max_fark": float((S.sg60 - sgk).abs().max()), "nan_bayrak": int(S[BKQK_AYAR["kurallar"]].isna().sum().sum())}


# ================================================================ 5) KALİBRASYON (gerçek sonuçtan ÖNCE)
def _bkqk_hizli_karar(H: Dict[str, Any], b: np.ndarray, W: Dict[str, np.ndarray]) -> Tuple[str, float]:
    T = bkqk_tablo(H, b, W, tam=False)
    return bkqk_karar1(T), T["birlesik"]["NET"]


def bkqk_kalibrasyon(D: pd.DataFrame, BF: pd.DataFrame, a_tekrar: Optional[int] = None, b_tekrar: Optional[int] = None,
                     c_tekrar: Optional[int] = None) -> Dict[str, Any]:
    """A.10 (a)(b)(c). D: OYNAK ölçülen evren (sonuç sütunlu), BF: aynı index bayraklar."""
    KA = BKQK_AYAR["kalib"]; kur = BKQK_AYAR["kurallar"]
    a_tekrar = a_tekrar or KA["a_tekrar"]; b_tekrar = b_tekrar or KA["b_tekrar"]; c_tekrar = c_tekrar or KA["c_tekrar"]
    H = bkqk_hazir(D); W = bkqk_W(H, KA["B"], np.random.default_rng(KA["tohum_W"]))
    Bm = BF[kur].to_numpy(float); n = len(D)
    out: Dict[str, Any] = {"zaman_utc": _bkqk_simdi(), "B": KA["B"], "n": n}
    # (a) ay içi karıştırma
    rng = np.random.default_rng(KA["a_tohum"]); taban = np.argsort(H["kod"], kind="stable")
    aday_say = np.zeros(len(kur)); en_az_bir = 0; nets = np.zeros((a_tekrar, len(kur)))
    for t in range(a_tekrar):
        o = np.lexsort((rng.random(n), H["kod"]))
        P = np.empty_like(Bm); P[taban] = Bm[o]
        bir = False
        for i in range(len(kur)):
            e, nt = _bkqk_hizli_karar(H, P[:, i], W); nets[t, i] = nt
            if e == "ADAY":
                aday_say[i] += 1; bir = True
        en_az_bir += bir
    yan = {k: float(np.nanmean(nets[:, i])) for i, k in enumerate(kur)}
    oran = en_az_bir / a_tekrar
    out["a"] = {"tekrar": a_tekrar, "en_az_bir_ADAY_orani": oran, "kural_ADAY_orani": {k: float(aday_say[i] / a_tekrar) for i, k in enumerate(kur)},
                "ortalama_NET_yanlilik": yan,
                "kusurlu": bool(oran > KA["a_oran"] or max(abs(v) for v in yan.values()) > KA["a_yanlilik"])}
    # (b) gömülü sahte kural
    rng = np.random.default_rng(KA["b_tohum"]); r1 = Bm[:, 0]; hes = np.isfinite(r1)
    kap = float(np.nanmean(r1[hes])); notr = (D.BK.to_numpy() == 0) & (D.BKy.to_numpy() == 0)
    yak = {}
    for dl in KA["b_delta"]:
        c = 0
        for _ in range(b_tekrar):
            b = np.where(hes, (rng.random(n) < kap).astype(float), np.nan)
            Db = D.copy(); bayr = np.where(b == 1)[0]; aday = bayr[notr[bayr]]
            k = int(round(dl * len(bayr)))
            sec = rng.choice(aday, size=min(k, len(aday)), replace=False)
            bkv = Db.BK.to_numpy().copy(); bkv[sec] = 1.0; Db["BK"] = bkv
            Hb = bkqk_hazir(Db)
            e, _ = _bkqk_hizli_karar(Hb, b, W)
            c += e == "ADAY"
        yak[f"+{int(round(dl * 100))}"] = float(c / b_tekrar)
    out["b"] = {"tekrar": b_tekrar, "kapsama_R1": kap, "yakalama": yak, "plus5_yetersiz": bool(yak["+5"] < KA["b_esik"])}
    # (c) salt oynaklık dünyası
    rng = np.random.default_rng(KA["c_tohum"]); sg = D.sg60.to_numpy(float); Tt = BKQK_AYAR["T"]
    esik = bkqk_katman_esik(sg); k1 = np.zeros(len(kur)); k2 = {k: 0 for k in BKQK_AYAR["karar2_kurallar"]}
    for _ in range(c_tekrar):
        r = np.exp(sg * np.sqrt(Tt) * rng.standard_normal(n) - sg * sg * Tt / 2.0) - 1.0
        Dc = D.copy(); Dc["r60"] = r; Dc["BK"] = (r >= BKQK_AYAR["bk"]).astype(float); Dc["BKy"] = (r <= BKQK_AYAR["bky"]).astype(float)
        Hc = bkqk_hazir(Dc)
        for i, kk in enumerate(kur):
            e, _ = _bkqk_hizli_karar(Hc, Bm[:, i], W); k1[i] += e == "ADAY"
            if kk in k2:
                k2[kk] += bkqk_katman(Hc, Bm[:, i], esik, W["birlesik"])["etiket"] == "VAR"
    out["c"] = {"tekrar": c_tekrar, "KARAR1_ADAY_orani": {k: float(k1[i] / c_tekrar) for i, k in enumerate(kur)},
                "KARAR2_VAR_orani": {k: float(v / c_tekrar) for k, v in k2.items()},
                "KARAR2_okunmaz": [k for k, v in k2.items() if v / c_tekrar > KA["c_oran"]]}
    return out


# ================================================================ 6) ÖLÇÜM
def bkqk_evren(X: pd.DataFrame, tur: str = "ruzgar", oynak: bool = True) -> pd.DataFrame:
    D = X[(X.tur == tur) & ~X.kor48]
    if oynak:
        D = D[D.sg60 >= BKQK_AYAR["oynak_taban"]]
    return D.copy()


def bkqk_evren_tablo(D: pd.DataFrame, B: int, tohum: int, katman: bool = True) -> Dict[str, Any]:
    H = bkqk_hazir(D); W = bkqk_W(H, B, np.random.default_rng(tohum)); out: Dict[str, Any] = {"n": int(len(D))}
    esik = bkqk_katman_esik(D.sg60.to_numpy(float))
    for k in BKQK_AYAR["kurallar"]:
        T = bkqk_tablo(H, D[k].to_numpy(float), W)
        T["KARAR1"] = bkqk_karar1(T)
        kat = T["birlesik"].get("KAT95", [None, None])
        T["AZALTIR"] = bool(kat[1] is not None and kat[1] < 1)
        if katman and k in BKQK_AYAR["karar2_kurallar"]:
            T["KARAR2"] = bkqk_katman(H, D[k].to_numpy(float), esik, W["birlesik"])
        out[k] = T
    return out


def bkqk_ay_bilesimi(D: pd.DataFrame) -> Dict[str, float]:
    """SONRADAN EKLENEN TANI (ön kayıtta yok): yalnız ay bileşiminden beklenen NET = ort_R a_ay - ort_Rdışı a_ay, a_ay = ayın ort (BK - BKy)."""
    out = {}
    ay = pd.DatetimeIndex(D.giris).to_period("M")
    for k in BKQK_AYAR["kurallar"]:
        z = D[D[k].notna()]; a = (z.BK - z.BKy).groupby(ay[D[k].notna().to_numpy()]).transform("mean"); r = (z[k] == 1).to_numpy()
        out[k] = float(a[r].mean() - a[~r].mean())
    return out


def bkqk_dilim(D: pd.DataFrame) -> List[Dict[str, Any]]:
    s = BKQK_AYAR["sg_dilim"]; out = []
    for a, b in zip(s[:-1], s[1:]):
        x = D[(D.sg60 >= a) & (D.sg60 < b)]; u = x.BK.sum() + x.BKy.sum()
        out.append({"dilim": f"{a:.2f}-{b:.2f}" if np.isfinite(b) else f">={a:.2f}", "n": int(len(x)), "P_BK": float(x.BK.mean()),
                    "P_BKy": float(x.BKy.mean()), "uc_BK_payi": float(x.BK.sum() / u) if u else None, "ort_fark": float(x.fark.mean()),
                    "ortanca_r60": float(x.r60.median())})
    return out


def bkqk_oz_denetim(yol: str, sonuc: Dict[str, Any]) -> Dict[str, Any]:
    """K11: satır dosyasından ayrı pandas koduyla R1 ve R4'ün K1 / K2 R içi P(BK), P(BKy)."""
    Z = pd.read_pickle(yol)
    Z = Z[(Z["tur"] == "ruzgar") & (Z["sg60"] >= 0.03) & (~Z["kor48"])]
    out = {}; ok = True
    for k in ("R1", "R4"):
        for h in ("K1", "K2"):
            z = Z[(Z[k] == 1.0) & (Z["hucre"] == h)]
            a = (round(float(z["BK"].mean()), 12), round(float(z["BKy"].mean()), 12))
            s = sonuc["oynak"][k][h]["R"]
            b = (round(s["P_BK"], 12), round(s["P_BKy"], 12))
            out[f"{k}_{h}"] = {"satir": a, "json": b}
            ok &= abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9
    out["tuttu"] = bool(ok)
    return out


def _bkqk_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _bkqk_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_bkqk_json(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def bkqk_olc(prova: bool = False) -> Dict[str, Any]:
    if prova:
        kapi = {"prova": True}
        bkqklog.warning("PROVA: kapı atlandı; çıktı yazılmaz")
    else:
        kapi = bkqk_onkayit_kapisi()
        bkqklog.info("kapı geçti: ön kayıt commit %s (%s)", kapi["git"]["commit"][:10], kapi["git"]["zaman"])
    V = bkqk_veri()
    X = bkqk_satir(V)
    sag = bkqk_sagla(X, V["kor"])
    bkqklog.info("tanım sağlaması 48: %s", "TUTTU" if sag["tuttu"] else f"TUTMADI {sag['fark']}")
    D = bkqk_evren(X)
    BF = D[BKQK_AYAR["kurallar"]]
    # KALİBRASYON önce (gerçek sonuç hesaplanmadan / yazdırılmadan)
    kal = bkqk_kalibrasyon(D, BF)
    kal["kapi"] = kapi
    if not prova:
        with open(BKQK_AYAR["cikti_kalib"], "w", encoding="utf-8") as f:
            json.dump(_bkqk_json(kal), f, ensure_ascii=False, indent=1)
        bkqklog.info("kalibrasyon yazıldı: %s", BKQK_AYAR["cikti_kalib"])
    # GERÇEK ÖLÇÜM
    B, t = BKQK_AYAR["B"], BKQK_AYAR["tohum"]
    sonuc: Dict[str, Any] = {"surum": BKQK_AYAR["surum"], "kos_zaman_utc": _bkqk_simdi(), "kapi": kapi,
                             "kod_sha": _bkqk_sha(os.path.abspath(__file__)), "tanim_saglamasi_48": sag, "kalibrasyon": kal}
    sonuc["sayim"] = {"ruzgar_kesif": int((X.tur == "ruzgar").sum()), "kor48_cikan": int(X.kor48.sum()),
                      "oynak_olculen": int(len(D)), "hesapsiz": {k: int(D[k].isna().sum()) for k in BKQK_AYAR["kurallar"]},
                      "hesapsiz_ozellik": {k: int(D[k].isna().sum()) for k in BKQK_AYAR["ozellikler"]},
                      "updown60_payda0": int(((D.ud_pencere > 0) & D.updown60.isna()).sum())}
    sonuc["oynak"] = bkqk_evren_tablo(D, B, t)
    sonuc["sg60_katman_esik"] = bkqk_katman_esik(D.sg60.to_numpy(float))
    sonuc["auc"] = bkqk_auc_tablo(D, BKQK_AYAR["ozellikler"] + ["R5_oy"], BKQK_AYAR["auc"]["B"], BKQK_AYAR["auc"]["tohum"])
    sonuc["auc_qwen48"] = BKQK_AYAR["qwen_auc48"]
    Dk = bkqk_evren(X, "kontrol")
    sonuc["kontrol_oynak"] = bkqk_evren_tablo(Dk, B, t, katman=False)
    Dt = bkqk_evren(X, "ruzgar", oynak=False)
    sonuc["butun_olaylar"] = bkqk_evren_tablo(Dt, B, t, katman=False)
    sonuc["sg60_dilim"] = bkqk_dilim(Dt[Dt.sg60 >= BKQK_AYAR["oynak_taban"]])
    # etiketler (kalibrasyon kuralları uygulanmış okuma)
    okuma = {}
    for k in BKQK_AYAR["kurallar"]:
        e1 = sonuc["oynak"][k]["KARAR1"]
        if kal["a"]["kusurlu"]:
            e1 = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
        elif kal["b"]["plus5_yetersiz"]:
            e1 = "ÖLÇÜLEMEDİ (GÜÇ YETERSİZ)"
        e2 = None
        if "KARAR2" in sonuc["oynak"][k]:
            e2 = sonuc["oynak"][k]["KARAR2"]["etiket"]
            if k in kal["c"]["KARAR2_okunmaz"]:
                e2 = "OKUNMAZ (salt oynaklık dünyasında VAR > %10)"
            elif kal["a"]["kusurlu"] or kal["b"]["plus5_yetersiz"]:
                e2 = "ÖLÇÜLEMEDİ"
        okuma[k] = {"KARAR1": e1, "KARAR2": e2, "AZALTIR": sonuc["oynak"][k]["AZALTIR"]}
    sonuc["okuma"] = okuma
    sonuc["ay_bilesimi_tani"] = bkqk_ay_bilesimi(D)
    if prova:
        return _bkqk_json(sonuc)
    os.makedirs(os.path.dirname(BKQK_AYAR["satir"]), exist_ok=True)
    cols = ["tur", "hucre", "giris", "sg60"] + [c for c in BKQK_AYAR["ozellikler"] if c != "sg60"] + ["R5_oy"] + BKQK_AYAR["kurallar"] + \
           ["r60", "fark", "BK", "BKy", "kor48"]
    S = X[cols].copy(); S.insert(0, "olay_id", S.index); S = S.reset_index(drop=True)
    S.to_pickle(BKQK_AYAR["satir"])
    sonuc["satir"] = {"yol": BKQK_AYAR["satir"], "sha": _bkqk_sha(BKQK_AYAR["satir"]), "satir": int(len(S))}
    sonuc["oz_denetim"] = bkqk_oz_denetim(BKQK_AYAR["satir"], sonuc)
    J = _bkqk_json(sonuc)
    metin = json.dumps(J, ensure_ascii=False, indent=1)
    J["eposta_tarama"] = "temiz" if not _BKQK_EPOSTA.search(metin) else "BULUNDU"
    with open(BKQK_AYAR["cikti_sonuc"], "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, indent=1)
    rap = bkqk_rapor(J)
    with open(BKQK_AYAR["cikti_rapor"], "w", encoding="utf-8") as f:
        f.write(rap)
    bkqklog.info("yazıldı: %s, %s", BKQK_AYAR["cikti_sonuc"], BKQK_AYAR["cikti_rapor"])
    return J


# ================================================================ 6b) EK-1 YÖNTEM 2: AY KATMANLI KARŞILAŞTIRMA (ön kayıt EK-1, commit 242746c)
_BKQK_ST2 = ["NET", "dBK", "dBKy", "dPOS", "para_fark", "para_r60", "mek_NET", "NET_eksi_mek"]


def bkqk_bilesen2(S: np.ndarray) -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    """S: ay toplamları (M x 16; _bkqk_S). Döner: ölçü -> (pay_m, payda_m) ay bileşenleri; birleşik = toplam pay / toplam payda
    (bootstrap: W @ pay / W @ payda). Fark ölçüleri: pay = w_m d_m, payda = w_m, w_m = n1 n0 / (n1 + n0) (ikisi de >= 1).
    KAT / KAT_BKy: Mantel-Haenszel (pay = a n0 / N, payda = c n1 / N). UÇ: uç olaylarda ay katmanlı fark (u1, u0 >= 1)."""
    a = {k: S[:, i] for i, k in enumerate(_BKQK_K)}; z = {k: S[:, 8 + i] for i, k in enumerate(_BKQK_K)}
    n1, n0 = a["n"], z["n"]; ok = (n1 > 0) & (n0 > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = np.where(ok, n1 * n0 / (n1 + n0), 0.0)
        d = {"dBK": a["bk"] / n1 - z["bk"] / n0, "dBKy": a["by"] / n1 - z["by"] / n0, "dPOS": a["pos"] / n1 - z["pos"] / n0,
             "para_fark": a["f"] / n1 - z["f"] / n0, "para_r60": a["r"] / n1 - z["r"] / n0,
             "mek_NET": (a["mb"] - a["my"]) / n1 - (z["mb"] - z["my"]) / n0}
        d["NET"] = d["dBK"] - d["dBKy"]; d["NET_eksi_mek"] = d["NET"] - d["mek_NET"]
        N = n1 + n0
        out = {k: (np.where(ok, w * np.nan_to_num(v), 0.0), w) for k, v in d.items()}
        out["KAT"] = (np.where(ok, a["bk"] * n0 / N, 0.0), np.where(ok, z["bk"] * n1 / N, 0.0))
        out["KAT_BKy"] = (np.where(ok, a["by"] * n0 / N, 0.0), np.where(ok, z["by"] * n1 / N, 0.0))
        u1, u0 = a["bk"] + a["by"], z["bk"] + z["by"]; oku = (u1 > 0) & (u0 > 0)
        wu = np.where(oku, u1 * u0 / (u1 + u0), 0.0)
        du = np.where(oku, np.nan_to_num(a["bk"] / u1 - z["bk"] / u0), 0.0)
        out["UC"] = (wu * du, wu)
        m1, m0 = a["mb"] + a["my"], z["mb"] + z["my"]; okm = ok & (m1 > 0) & (m0 > 0)
        dm = np.where(okm, np.nan_to_num(a["mb"] / m1 - z["mb"] / m0), 0.0)
        out["mek_UC"] = (np.where(okm, w * dm, 0.0), np.where(okm, w, 0.0))
    return out


def _bkqk_oran(pay: np.ndarray, payda: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return pay / payda


def bkqk_tablo2(H: Dict[str, Any], bayrak: np.ndarray, W: Dict[str, np.ndarray], tam: bool = True) -> Dict[str, Any]:
    """EK-1: bkqk_tablo'nun ay katmanlı karşılığı (birleşik + hücre; hücre = o hücrenin ayları)."""
    b = np.asarray(bayrak, float); gec = np.isfinite(b); r = gec & (b > 0.5); d = gec & ~r
    gruplar = {"birlesik": np.ones(len(b), bool)}
    for h in sorted(set(H["hucre"])):
        gruplar[h] = H["hucre"] == h
    out: Dict[str, Any] = {}
    adlar = (["NET", "para_fark"] if not tam else _BKQK_ST2 + ["KAT", "KAT_BKy", "UC", "mek_UC"])
    for ad, m in gruplar.items():
        Bl = bkqk_bilesen2(_bkqk_S(H, r & m, d & m))
        g: Dict[str, Any] = {"n_R": int((r & m).sum()), "n_dis": int((d & m).sum())}
        for k in adlar:
            p, q = Bl[k]
            nok = _bkqk_oran(p.sum(), q.sum()); bs = _bkqk_oran(W[ad] @ p, W[ad] @ q)
            g[k] = float(nok) if np.isfinite(nok) else None
            g[k + "95"] = [_bkqk_q(bs, 0.025), _bkqk_q(bs, 0.975)]
            if k == "NET":
                g["NET_q01"] = _bkqk_q(bs, BKQK_AYAR["alfa1"]); g["boot_gecerli_NET"] = int(np.isfinite(bs).sum())
        g["ay_katman"] = int((Bl["NET"][1] > 0).sum())
        if tam:
            g.update({"n_hesapsiz": int((~gec & m).sum()), "kapsama": float(g["n_R"] / max(g["n_R"] + g["n_dis"], 1)),
                      "R": _bkqk_grup(H["df"], r & m), "DIS": _bkqk_grup(H["df"], d & m), "UC_ay_katman": int((Bl["UC"][1] > 0).sum())})
        out[ad] = g
    return out


def bkqk_katman2(H: Dict[str, Any], bayrak: np.ndarray, esik: List[float], W: np.ndarray) -> Dict[str, Any]:
    """EK-1 KARAR-2: katman = ay x sg60 üçlüğü; d = NET farkı, w = n1 n0 / (n1 + n0); ay kümeli bootstrap (ay bileşenleri)."""
    b = np.asarray(bayrak, float); gec = np.isfinite(b); r = gec & (b > 0.5); d = gec & ~r
    kat = np.digitize(H["sg60"], esik); pay = np.zeros(H["M"]); payda = np.zeros(H["M"]); katman = []
    for k in range(3):
        mk = kat == k
        Bl = bkqk_bilesen2(_bkqk_S(H, r & mk, d & mk))
        pay += Bl["NET"][0]; payda += Bl["NET"][1]
        katman.append({"n_R": int((r & mk).sum()), "n_dis": int((d & mk).sum()),
                       "NET_ay_katmanli": float(_bkqk_oran(Bl["NET"][0].sum(), Bl["NET"][1].sum()))})
    nokta = float(_bkqk_oran(pay.sum(), payda.sum())); Bst = _bkqk_oran(W @ pay, W @ payda)
    lo, hi, q = _bkqk_q(Bst, 0.025), _bkqk_q(Bst, 0.975), _bkqk_q(Bst, BKQK_AYAR["alfa2"])
    et = "VAR" if (q is not None and q > 0) else ("YOK" if (hi is not None and hi < BKQK_AYAR["anlamli"]) else "ÖLÇÜLEMEDİ")
    return {"NET_katman": nokta, "NET95": [lo, hi], "q0125": q, "etiket": et, "esik": esik, "katmanlar": katman}


def bkqk_kalibrasyon2(D: pd.DataFrame, BF: pd.DataFrame, a_tekrar: Optional[int] = None, b_tekrar: Optional[int] = None,
                      c_tekrar: Optional[int] = None) -> Dict[str, Any]:
    """EK-1 kalibrasyonu: A.10 (a)(b)(c) ay katmanlı ölçüyle; (a)'da yanlılık NET ve eşli fark para satırı için ayrı."""
    KA = BKQK_AYAR["kalib"]; kur = BKQK_AYAR["kurallar"]
    a_tekrar = a_tekrar or KA["a_tekrar"]; b_tekrar = b_tekrar or KA["b_tekrar"]; c_tekrar = c_tekrar or KA["c_tekrar"]
    H = bkqk_hazir(D); W = bkqk_W(H, KA["B"], np.random.default_rng(KA["tohum_W"]))
    Bm = BF[kur].to_numpy(float); n = len(D)
    out: Dict[str, Any] = {"zaman_utc": _bkqk_simdi(), "yontem": "EK-1 ay katmanlı", "B": KA["B"], "n": n}
    rng = np.random.default_rng(KA["a_tohum"]); taban = np.argsort(H["kod"], kind="stable")
    aday_say = np.zeros(len(kur)); en_az_bir = 0; nets = np.zeros((a_tekrar, len(kur))); paras = np.zeros((a_tekrar, len(kur)))
    for t in range(a_tekrar):
        o = np.lexsort((rng.random(n), H["kod"]))
        P = np.empty_like(Bm); P[taban] = Bm[o]
        bir = False
        for i in range(len(kur)):
            T = bkqk_tablo2(H, P[:, i], W, tam=False)
            nets[t, i] = T["birlesik"]["NET"]; paras[t, i] = T["birlesik"]["para_fark"]
            if bkqk_karar1(T) == "ADAY":
                aday_say[i] += 1; bir = True
        en_az_bir += bir
    yan = {k: float(np.nanmean(nets[:, i])) for i, k in enumerate(kur)}
    yanp = {k: float(np.nanmean(paras[:, i])) for i, k in enumerate(kur)}
    oran = en_az_bir / a_tekrar
    out["a"] = {"tekrar": a_tekrar, "en_az_bir_ADAY_orani": oran, "kural_ADAY_orani": {k: float(aday_say[i] / a_tekrar) for i, k in enumerate(kur)},
                "ortalama_NET_yanlilik": yan, "ortalama_para_fark_yanlilik": yanp,
                "kusurlu": bool(oran > KA["a_oran"] or max(abs(v) for v in yan.values()) > KA["a_yanlilik"]),
                "para_yanlilik_esik_ustu": [k for k, v in yanp.items() if abs(v) > KA["a_yanlilik"]]}
    rng = np.random.default_rng(KA["b_tohum"]); r1 = Bm[:, 0]; hes = np.isfinite(r1)
    kap = float(np.nanmean(r1[hes])); notr = (D.BK.to_numpy() == 0) & (D.BKy.to_numpy() == 0); yak = {}
    for dl in KA["b_delta"]:
        c = 0
        for _ in range(b_tekrar):
            b = np.where(hes, (rng.random(n) < kap).astype(float), np.nan)
            bayr = np.where(b == 1)[0]; aday = bayr[notr[bayr]]
            sec = rng.choice(aday, size=min(int(round(dl * len(bayr))), len(aday)), replace=False)
            Db = D.copy(); bkv = Db.BK.to_numpy().copy(); bkv[sec] = 1.0; Db["BK"] = bkv
            c += bkqk_karar1(bkqk_tablo2(bkqk_hazir(Db), b, W, tam=False)) == "ADAY"
        yak[f"+{int(round(dl * 100))}"] = float(c / b_tekrar)
    out["b"] = {"tekrar": b_tekrar, "kapsama_R1": kap, "yakalama": yak, "plus5_yetersiz": bool(yak["+5"] < KA["b_esik"])}
    rng = np.random.default_rng(KA["c_tohum"]); sg = D.sg60.to_numpy(float); Tt = BKQK_AYAR["T"]
    esik = bkqk_katman_esik(sg); k1 = np.zeros(len(kur)); k2 = {k: 0 for k in BKQK_AYAR["karar2_kurallar"]}
    for _ in range(c_tekrar):
        r = np.exp(sg * np.sqrt(Tt) * rng.standard_normal(n) - sg * sg * Tt / 2.0) - 1.0
        Dc = D.copy(); Dc["r60"] = r; Dc["BK"] = (r >= BKQK_AYAR["bk"]).astype(float); Dc["BKy"] = (r <= BKQK_AYAR["bky"]).astype(float)
        Hc = bkqk_hazir(Dc)
        for i, kk in enumerate(kur):
            k1[i] += bkqk_karar1(bkqk_tablo2(Hc, Bm[:, i], W, tam=False)) == "ADAY"
            if kk in k2:
                k2[kk] += bkqk_katman2(Hc, Bm[:, i], esik, W["birlesik"])["etiket"] == "VAR"
    out["c"] = {"tekrar": c_tekrar, "KARAR1_ADAY_orani": {k: float(k1[i] / c_tekrar) for i, k in enumerate(kur)},
                "KARAR2_VAR_orani": {k: float(v / c_tekrar) for k, v in k2.items()},
                "KARAR2_okunmaz": [k for k, v in k2.items() if v / c_tekrar > KA["c_oran"]]}
    return out


def bkqk_evren_tablo2(D: pd.DataFrame, B: int, tohum: int, katman: bool = True) -> Dict[str, Any]:
    H = bkqk_hazir(D); W = bkqk_W(H, B, np.random.default_rng(tohum)); out: Dict[str, Any] = {"n": int(len(D))}
    esik = bkqk_katman_esik(D.sg60.to_numpy(float))
    for k in BKQK_AYAR["kurallar"]:
        T = bkqk_tablo2(H, D[k].to_numpy(float), W)
        T["KARAR1"] = bkqk_karar1(T)
        kat = T["birlesik"].get("KAT95", [None, None])
        T["AZALTIR"] = bool(kat[1] is not None and kat[1] < 1)
        if katman and k in BKQK_AYAR["karar2_kurallar"]:
            T["KARAR2"] = bkqk_katman2(H, D[k].to_numpy(float), esik, W["birlesik"])
        out[k] = T
    return out


def bkqk_ek1_kapisi() -> Dict[str, Any]:
    kapi = bkqk_onkayit_kapisi()
    with open(BKQK_AYAR["onkayit"], encoding="utf-8") as f:
        if "## EK-1" not in f.read():
            raise BKQKHata("ön kayıtta EK-1 bölümü yok: olc2 koşmaz")
    return kapi


def bkqk_olc2() -> Dict[str, Any]:
    """EK-1: kapı (EK-1 işlenmiş + değişmemiş) -> kalibrasyon2 (önce, ayrı json) -> ay katmanlı ölçüm -> SONUC2 + rapor bölümü."""
    kapi = bkqk_ek1_kapisi()
    bkqklog.info("EK-1 kapı geçti: ön kayıt commit %s (%s)", kapi["git"]["commit"][:10], kapi["git"]["zaman"])
    V = bkqk_veri(); X = bkqk_satir(V)
    sag = bkqk_sagla(X, V["kor"])
    D = bkqk_evren(X); BF = D[BKQK_AYAR["kurallar"]]
    kal = bkqk_kalibrasyon2(D, BF); kal["kapi"] = kapi
    with open(BKQK_AYAR["cikti_kalib"].replace(".json", "2.json"), "w", encoding="utf-8") as f:
        json.dump(_bkqk_json(kal), f, ensure_ascii=False, indent=1)
    bkqklog.info("kalibrasyon2 yazıldı")
    B, t = BKQK_AYAR["B"], BKQK_AYAR["tohum"]
    S: Dict[str, Any] = {"surum": BKQK_AYAR["surum"] + " / EK-1 olc2", "yontem": "EK-1 ay katmanlı (2. yöntem)", "kos_zaman_utc": _bkqk_simdi(),
                         "kapi": kapi, "kod_sha": _bkqk_sha(os.path.abspath(__file__)), "tanim_saglamasi_48_tuttu": sag["tuttu"],
                         "kalibrasyon": kal, "n_oynak": int(len(D))}
    S["oynak"] = bkqk_evren_tablo2(D, B, t)
    S["kontrol_oynak"] = bkqk_evren_tablo2(bkqk_evren(X, "kontrol"), B, t, katman=False)
    S["butun_olaylar"] = bkqk_evren_tablo2(bkqk_evren(X, "ruzgar", oynak=False), B, t, katman=False)
    okuma = {}
    for k in BKQK_AYAR["kurallar"]:
        o = S["oynak"][k]; e1 = o["KARAR1"]
        if kal["a"]["kusurlu"]:
            e1 = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
        elif kal["b"]["plus5_yetersiz"]:
            e1 = "ÖLÇÜLEMEDİ (GÜÇ YETERSİZ)"
        elif e1 == "ADAY":
            e1 = "yöntem değişikliği sonrası ADAY"
        e2 = None
        if "KARAR2" in o:
            e2 = o["KARAR2"]["etiket"]
            if k in kal["c"]["KARAR2_okunmaz"]:
                e2 = "OKUNMAZ (salt oynaklık dünyasında VAR > %10)"
            elif kal["a"]["kusurlu"] or kal["b"]["plus5_yetersiz"]:
                e2 = "ÖLÇÜLEMEDİ"
            elif e2 == "VAR":
                e2 = "VAR (yöntem değişikliği sonrası)"
        okuma[k] = {"KARAR1": e1, "KARAR2": e2, "AZALTIR": o["AZALTIR"], "ham_KARAR1": o["KARAR1"],
                    "ham_KARAR2": o["KARAR2"]["etiket"] if "KARAR2" in o else None}
    S["okuma"] = okuma
    S["saglama_ana_model"] = {"beklenen_NET_puan": {"R1": -0.06, "R2": -2.07, "R3": 2.04, "R4": -0.38, "R5": -0.44},
                              "bulunan_NET_puan": {k: round(100 * S["oynak"][k]["birlesik"]["NET"], 2) for k in BKQK_AYAR["kurallar"]}}
    S["saglama_ana_model"]["tuttu_0_01"] = all(abs(S["saglama_ana_model"]["bulunan_NET_puan"][k] - v) <= 0.01
                                               for k, v in S["saglama_ana_model"]["beklenen_NET_puan"].items())
    J = _bkqk_json(S)
    J["eposta_tarama"] = "temiz" if not _BKQK_EPOSTA.search(json.dumps(J, ensure_ascii=False)) else "BULUNDU"
    with open(BKQK_AYAR["cikti_sonuc"].replace(".json", "2.json"), "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, indent=1)
    yol = BKQK_AYAR["cikti_rapor"]
    eski = open(yol, encoding="utf-8").read() if os.path.isfile(yol) else ""
    i = eski.find("\n## EK-1 sonuçları (ay katmanlı)")
    if i >= 0:
        eski = eski[:i] + "\n"
    with open(yol, "w", encoding="utf-8") as f:
        f.write(eski.rstrip("\n") + "\n\n" + bkqk_rapor2(J))
    bkqklog.info("yazıldı: SONUC2 ve rapor EK-1 bölümü")
    return J


def bkqk_rapor2(J: Dict[str, Any]) -> str:
    O = J["oynak"]; kal = J["kalibrasyon"]; s = []
    s.append("## EK-1 sonuçları (ay katmanlı)\n")
    s.append(f"2. yöntem (ön kayıt EK-1, commit {J['kapi']['git']['commit'][:12]}): her karşılaştırma giriş ayı içinde; birleşik = ay ağırlıklı "
             f"(w = n1 n0 / (n1 + n0)); KAT Mantel-Haenszel. Koşu {J['kos_zaman_utc']}; kod sha {J['kod_sha'][:16]}. İlk koşu (yukarıda) ÖLÇÜLEMEDİ "
             "(CETVEL KUSURLU) okunur. Yüzdeler puan; aralıklar ay kümeli bootstrap %95.\n")
    s.append("| Kural | Hücre | n R / dışı | NET | KAT_R (MH) | KAT_BKy (MH) | UÇ-PAY | para: eşli fark | para: r60 | KARAR-1 | KARAR-2 |")
    s.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for k, ok in J["okuma"].items():
        for h in ("birlesik", "K1", "K2"):
            b = O[k][h]
            k1 = (f"{ok['KARAR1']}{' (AZALTIR)' if ok['AZALTIR'] else ''} [ham: {ok['ham_KARAR1']}]") if h == "birlesik" else ""
            k2 = ""
            if h == "birlesik" and "KARAR2" in O[k]:
                q = O[k]["KARAR2"]; k2 = f"{_p(q['NET_katman'])} {_a(q['NET95'])} -> {ok['KARAR2']} [ham: {ok['ham_KARAR2']}]"
            elif h == "birlesik":
                k2 = "- (R2)"
            s.append(f"| {k} | {h} | {b['n_R']} / {b['n_dis']} | {_p(b['NET'])} {_a(b['NET95'])} | {_s(b['KAT'])} {_a(b['KAT95'], _s)} | "
                     f"{_s(b['KAT_BKy'])} {_a(b['KAT_BKy95'], _s)} | {_p(b['UC'])} {_a(b['UC95'])} | {_p(b['para_fark'])} {_a(b['para_fark95'])} | "
                     f"{_p(b['para_r60'])} {_a(b['para_r6095'])} | {k1} | {k2} |")
    s.append("\nMekanik beklenti (ay katmanlı, birleşik): " + "; ".join(
        f"{k} NET mekanik {_p(O[k]['birlesik']['mek_NET'])}, gözlenen - mekanik {_p(O[k]['birlesik']['NET_eksi_mek'])} "
        f"{_a(O[k]['birlesik']['NET_eksi_mek95'])}" for k in J["okuma"]) + ".")
    a, bb, c = kal["a"], kal["b"], kal["c"]
    s.append("\nKalibrasyon (ay katmanlı, gerçek sonuçtan önce):")
    s.append(f"- (a) ay içi karıştırma {a['tekrar']}: en az bir kural ADAY {_y(a['en_az_bir_ADAY_orani'])} %; kural başına "
             + ", ".join(f"{k} {_y(v)}" for k, v in a["kural_ADAY_orani"].items()) + "; ortalama yanlılık NET (puan) "
             + ", ".join(f"{k} {_p(v, 2)}" for k, v in a["ortalama_NET_yanlilik"].items()) + "; eşli fark para satırı (puan) "
             + ", ".join(f"{k} {_p(v, 2)}" for k, v in a["ortalama_para_fark_yanlilik"].items()) + f". Cetvel kusurlu: {'EVET' if a['kusurlu'] else 'HAYIR'}.")
    s.append(f"- (b) gömülü sahte kural (kapsama {_y(bb['kapsama_R1'])} %), {bb['tekrar']} tekrar: yakalama +3 {_y(bb['yakalama']['+3'])} %, "
             f"+5 {_y(bb['yakalama']['+5'])} %.")
    s.append(f"- (c) salt oynaklık dünyası {c['tekrar']}: KARAR-1 ADAY " + ", ".join(f"{k} {_y(v)}" for k, v in c["KARAR1_ADAY_orani"].items())
             + " %; KARAR-2 VAR " + ", ".join(f"{k} {_y(v)}" for k, v in c["KARAR2_VAR_orani"].items()) + f" %; KARAR-2 okunmaz: {c['KARAR2_okunmaz'] or 'yok'}.")
    sg = J["saglama_ana_model"]
    s.append(f"\nSağlama (ana modelin ay katmanlı nokta NET'leri): beklenen {sg['beklenen_NET_puan']}, bulunan {sg['bulunan_NET_puan']}; "
             f"{'TUTTU' if sg['tuttu_0_01'] else 'FARK VAR'}.")
    s.append("\nBilgi (ay katmanlı NET, KARAR-1 etiketi bilgi): kontrol örneklemi " + "; ".join(
        f"{k} {_p(J['kontrol_oynak'][k]['birlesik']['NET'])} {_a(J['kontrol_oynak'][k]['birlesik']['NET95'])} {J['kontrol_oynak'][k]['KARAR1']}"
        for k in J["okuma"]) + ". Bütün olaylar " + "; ".join(
        f"{k} {_p(J['butun_olaylar'][k]['birlesik']['NET'])} {_a(J['butun_olaylar'][k]['birlesik']['NET95'])} {J['butun_olaylar'][k]['KARAR1']}"
        for k in J["okuma"]) + ".")
    s.append("\nYöntem değişikliği sonrası ADAY iz değildir: 2025-26 ileri testi ve kasa kuralı gerekir.")
    return "\n".join(s) + "\n"


# ================================================================ 7) RAPOR
def _p(x: Any, d: int = 1) -> str:
    return "-" if x is None else f"{100 * x:+.{d}f}".replace(".", ",")


def _y(x: Any, d: int = 1) -> str:
    return "-" if x is None else f"{100 * x:.{d}f}".replace(".", ",")


def _s(x: Any, d: int = 2) -> str:
    return "-" if x is None else f"{x:.{d}f}".replace(".", ",")


def _a(v: List[Any], f=_p) -> str:
    return f"[{f(v[0])}; {f(v[1])}]"


def bkqk_rapor(J: Dict[str, Any]) -> str:
    O = J["oynak"]; kal = J["kalibrasyon"]; s = []
    s.append("# BK QWEN KURALLARI — RAPOR (keşif, Qwen'in görmediği olaylar)\n")
    s.append(f"Koşu {J['kos_zaman_utc']}; ön kayıt commit {J['kapi']['git']['commit'][:12]} ({J['kapi']['git']['zaman']}); kod sha {J['kod_sha'][:16]}. "
             f"OYNAK evren (sg60 >= 0,03, KÖR-48 hariç): {J['sayim']['oynak_olculen']} olay. Yüzdeler puan; aralıklar giriş ayı kümeli bootstrap %95.\n")
    s.append("## 1. Mutlak paylar (OYNAK, birleşik)\n")
    s.append("| Kural | n R / dışı | kapsama | P(BK) R / dışı | P(BKy) R / dışı | P(r60>0) R / dışı | ortanca r60 R / dışı | ort eşli fark R / dışı |")
    s.append("|---|---|---|---|---|---|---|---|")
    for k in J["okuma"]:
        b = O[k]["birlesik"]; R, Dd = b["R"], b["DIS"]
        s.append(f"| {k} | {b['n_R']} / {b['n_dis']} | {_y(b['kapsama'])} | {_y(R['P_BK'])} / {_y(Dd['P_BK'])} | {_y(R['P_BKy'])} / {_y(Dd['P_BKy'])} | "
                 f"{_y(R['P_r60_arti'])} / {_y(Dd['P_r60_arti'])} | {_p(R['ortanca_r60'])} / {_p(Dd['ortanca_r60'])} | {_p(R['ort_fark'])} / {_p(Dd['ort_fark'])} |")
    s.append("\n## 2. Karar ölçüleri (OYNAK, birleşik)\n")
    s.append("| Kural | NET_R | KAT_R | KAT_BKy | UÇ-PAY_R | para: eşli fark farkı | para: r60 farkı | KARAR-1 | KARAR-2 (katman içi NET) |")
    s.append("|---|---|---|---|---|---|---|---|---|")
    for k, ok in J["okuma"].items():
        b = O[k]["birlesik"]; k2 = O[k].get("KARAR2")
        k2s = f"{_p(k2['NET_katman'])} {_a(k2['NET95'])} -> {ok['KARAR2']}" if k2 else "- (R2: sg60'ın kendisi)"
        s.append(f"| {k} | {_p(b['NET'])} {_a(b['NET95'])} | {_s(b['KAT'])} {_a(b['KAT95'], _s)} | {_s(b['KAT_BKy'])} {_a(b['KAT_BKy95'], _s)} | "
                 f"{_p(b['UC'])} {_a(b['UC95'])} | {_p(b['para_fark'])} {_a(b['para_fark95'])} | {_p(b['para_r60'])} {_a(b['para_r6095'])} | "
                 f"{ok['KARAR1']}{' (AZALTIR)' if ok['AZALTIR'] else ''} [ham, okunmaz: {O[k]['KARAR1']}] | {k2s}"
                 f"{(' [ham, okunmaz: ' + k2['etiket'] + ']') if k2 else ''} |")
    s.append("\n## 3. Hücreler (OYNAK)\n")
    s.append("| Kural | Hücre | n R / dışı | P(BK) R / dışı | P(BKy) R / dışı | NET_R | KAT_R | UÇ-PAY_R | para: eşli fark farkı |")
    s.append("|---|---|---|---|---|---|---|---|---|")
    for k in J["okuma"]:
        for h in ("K1", "K2"):
            b = O[k][h]
            s.append(f"| {k} | {h} | {b['n_R']} / {b['n_dis']} | {_y(b['R']['P_BK'])} / {_y(b['DIS']['P_BK'])} | {_y(b['R']['P_BKy'])} / {_y(b['DIS']['P_BKy'])} | "
                     f"{_p(b['NET'])} {_a(b['NET95'])} | {_s(b['KAT'])} {_a(b['KAT95'], _s)} | {_p(b['UC'])} {_a(b['UC95'])} | {_p(b['para_fark'])} {_a(b['para_fark95'])} |")
    s.append("\n## 4. Mekanik beklenti (sıfır sürüklenmeli lognormal, sigma = sg60)\n")
    s.append("| Kural | NET gözlenen | NET mekanik | gözlenen - mekanik | UÇ-PAY gözlenen | UÇ-PAY mekanik | gözlenen - mekanik |")
    s.append("|---|---|---|---|---|---|---|")
    for k in J["okuma"]:
        b = O[k]["birlesik"]
        s.append(f"| {k} | {_p(b['NET'])} | {_p(b['mek_NET'])} | {_p(b['NET_eksi_mek'])} {_a(b['NET_eksi_mek95'])} | {_p(b['UC'])} | {_p(b['mek_UC'])} | "
                 f"{_p(b['UC_eksi_mek'])} {_a(b['UC_eksi_mek95'])} |")
    s.append("\n## 5. Kalibrasyon (gerçek sonuçtan önce koşuldu)\n")
    a, bb, c = kal["a"], kal["b"], kal["c"]
    s.append(f"- (a) ay içi karıştırma {a['tekrar']}: en az bir kural ADAY {_y(a['en_az_bir_ADAY_orani'])} %; kural başına "
             + ", ".join(f"{k} {_y(v)}" for k, v in a["kural_ADAY_orani"].items()) + "; ortalama NET yanlılığı (puan) "
             + ", ".join(f"{k} {_p(v, 2)}" for k, v in a["ortalama_NET_yanlilik"].items()) + f". Cetvel kusurlu: {'EVET' if a['kusurlu'] else 'HAYIR'}.")
    if "ay_bilesimi_tani" in J:
        s.append("- SONRADAN EKLENEN TANI (ön kayıtta yok; yalnız kusurun kaynağı): bayrak kapsaması aydan aya değişiyor, havuzlu NET ay bileşimine göre "
                 "düzeltilmiyor. Yalnız ay bileşiminden beklenen NET (R içi ve dışı olayların kendi ayının ortalama BK - BKy değeri): "
                 + ", ".join(f"{k} {_p(v, 2)}" for k, v in J["ay_bilesimi_tani"].items()) + " puan; plasebo yanlılığıyla aynı. Düzeltme yeni ön kayıt ister "
                 "(ör. ay içi katmanlı NET).")
    s.append(f"- (b) gömülü sahte kural (kapsama {_y(bb['kapsama_R1'])} %), {bb['tekrar']} tekrar: yakalama +3 puan {_y(bb['yakalama']['+3'])} %, "
             f"+5 puan {_y(bb['yakalama']['+5'])} %.")
    s.append(f"- (c) salt oynaklık dünyası {c['tekrar']}: KARAR-1 ADAY oranı " + ", ".join(f"{k} {_y(v)}" for k, v in c["KARAR1_ADAY_orani"].items())
             + " %; KARAR-2 VAR oranı " + ", ".join(f"{k} {_y(v)}" for k, v in c["KARAR2_VAR_orani"].items())
             + f" %; KARAR-2 okunmaz: {c['KARAR2_okunmaz'] or 'yok'}.")
    s.append("\n## 6. Tanım sağlaması (KÖR-48)\n")
    t = J["tanim_saglamasi_48"]
    s.append(f"Tuttu: {'EVET' if t['tuttu'] else 'HAYIR'}. Bulunan (grafik, BK, BKy): " + "; ".join(f"{k} {v}" for k, v in t["bulunan"].items()) + ".")
    s.append("\n## 7. Eşiksiz: uç olaylarda AUC (BK = 1; OYNAK)\n")
    s.append("| Özellik | birleşik | K1 | K2 | Qwen 48 |")
    s.append("|---|---|---|---|---|")
    A = J["auc"]
    for f in BKQK_AYAR["ozellikler"] + ["R5_oy"]:
        s.append(f"| {f} | {_s(A['birlesik'][f]['AUC'], 3)} {_a(A['birlesik'][f]['AUC95'], lambda x: _s(x, 3))} | {_s(A['K1'][f]['AUC'], 3)} | "
                 f"{_s(A['K2'][f]['AUC'], 3)} | {_s(J['auc_qwen48'].get(f), 3)} |")
    s.append(f"\nUç olay: birleşik BK {A['birlesik']['n_BK']}, BKy {A['birlesik']['n_BKy']}.")
    s.append("\n## 8. sg60 dilimleri (rüzgâr, KÖR-48 hariç)\n")
    s.append("| sg60 | n | P(BK) | P(BKy) | uç içinde BK payı | ort eşli fark | ortanca r60 |")
    s.append("|---|---|---|---|---|---|---|")
    for d in J["sg60_dilim"]:
        s.append(f"| {d['dilim']} | {d['n']} | {_y(d['P_BK'])} | {_y(d['P_BKy'])} | {_y(d['uc_BK_payi'])} | {_p(d['ort_fark'])} | {_p(d['ortanca_r60'])} |")
    s.append("\n## 9. Bilgi: kontrol örneklemi (oynak) ve bütün olaylar\n")
    s.append("| Kural | kontrol NET_R | kontrol KAT_R | kontrol etiket (bilgi) | bütün olaylar NET_R | bütün olaylar KAT_R | bütün olaylar etiket (bilgi) |")
    s.append("|---|---|---|---|---|---|---|")
    for k in J["okuma"]:
        c1 = J["kontrol_oynak"][k]["birlesik"]; c2 = J["butun_olaylar"][k]["birlesik"]
        s.append(f"| {k} | {_p(c1['NET'])} {_a(c1['NET95'])} | {_s(c1['KAT'])} | {J['kontrol_oynak'][k]['KARAR1']} | {_p(c2['NET'])} {_a(c2['NET95'])} | "
                 f"{_s(c2['KAT'])} | {J['butun_olaylar'][k]['KARAR1']} |")
    s.append(f"\nKontrol oynak n {J['kontrol_oynak']['n']}; bütün olaylar n {J['butun_olaylar']['n']}.")
    s.append("\n## 10. Sınırlar\n")
    s.append("- Evrende borsadan silinen hisse yok (BK_ON_KAYIT K7): BKy payı aşağı, NET yukarı yanlı okunur; R içi ve dışı aynı evrenden.")
    s.append("- ADAY iz değildir: İZ için 2025-26 ileri testi ve kasa kuralı gerekir. Fiyat değişimidir, işlem kârı değildir.")
    s.append(f"- Hesaplanamayan olay (kural başına): {J['sayim']['hesapsiz']}; updown60 paydası 0: {J['sayim']['updown60_payda0']}.")
    s.append(f"- Öz denetim (satır dosyasından ayrı kod, R1 / R4 x K1 / K2): {'TUTTU' if J['oz_denetim']['tuttu'] else 'TUTMADI'}. E-posta taraması: {J['eposta_tarama']}.")
    return "\n".join(s) + "\n"


# ================================================================ 8) 2. TUR (ön kayıt BK_QWEN2_ON_KAYIT.md): Qwen'in K1 oynak rüzgâr paketinden üç kural
# Komutlar: sagla2 (yalnız K1: TEK.xlsx dosyasından ve paket üretecinden; Qwen sayılarıyla) ; olc3 (AŞAMA 2: kapı -> sağlama -> KALİBRASYON
# json -> K2 ölçümü json + rapor). K2 (2023-24) özellikleri YALNIZ bkqk2_olc3 içinde, ön kayıt kapısından SONRA hesaplanır.
BKQK2_AYAR: Dict[str, Any] = {
    "surum": "BK_QWEN_KURAL 2. tur v1.0 (2026-12-03)",
    "onkayit": os.path.join(_BKQK_DIZIN, "BK_QWEN2_ON_KAYIT.md"),
    "tek": os.environ.get("BK_QWEN2_TEK", "/root/.kasa/ham/bk/qwen/BK_QWEN_R2_TEK.xlsx"),
    "tek_sha": "57508e79b59447803e2c44528b16f06001fe66f6b646cf02f4485e3f007377d5",
    "tek_uye": "data/windows_wind_volatile.csv.xz",
    "cikti_kalib": os.path.join(_BKQK_DIZIN, "BK_QWEN2_KALIBRASYON.json"),
    "cikti_sonuc": os.path.join(_BKQK_DIZIN, "BK_QWEN2_SONUC.json"),
    "cikti_rapor": os.path.join(_BKQK_DIZIN, "BK_QWEN2_RAPOR.md"),
    "satir": "/root/.kasa/ham/bk/qwen/satir2.pkl",
    "oynak_taban": 0.03, "dvp_ust": 7.0, "dvp_basamak": 3,          # U: ham sg60 >= 0,03 VE round(100 sg60, 3) < 7,0
    "esik": {"clv60": 0.55, "hhi60": 0.03, "ovr120": 0.60},
    "pencere": {"clv": 60, "hhi": 60, "ovr": 120, "once": 249, "anlamli": 5, "csv_bicim": "%.6g", "h_eq_l": 1e-12},
    "kurallar": ["R1", "R2", "R3"],
    "ozellikler": ["clv60", "hhi60", "ovr120"],
    "k1_sinir": "2022-12-31", "k2_bas": "2023-01-01", "k2_son": "2024-12-31", "dev_son_yil": 2020,
    "qwen": {"evren": {"n": 2532, "W": 144, "L": 187},
             "R1": {"n": 378, "DEV": [18, 7], "CHK": [4, 7]},
             "R2": {"n": 301, "DEV": [13, 4], "CHK": [3, 7]},
             "R3": {"n": 559, "DEV": [39, 10], "CHK": [8, 19]}},
    "qwen_net_puan": {"R1": {"DEV": 4.85, "DEV95": [-0.31, 9.78], "CHK": 8.26, "CHK95": [3.27, 12.90]},
                      "R2": {"DEV": 4.47, "DEV95": None, "CHK": 5.87, "CHK95": [0.11, 10.54]},
                      "R3": {"DEV": 2.50, "DEV95": None, "CHK": 3.99, "CHK95": [-1.98, 11.24]}},
    "kucuk_fark_oran": 0.01,
    "B": 5000, "tohum": 20261205, "alfa": 0.05 / 3.0, "anlamli": 0.03, "n_hucre": 30,
    "kalib": {"B": 1000, "tohum_W": 20261204, "a_tekrar": 2000, "a_tohum": 11, "a_oran": 0.10, "a_yanlilik": 0.005,
              "b_tekrar": 500, "b_tohum": 12, "b_delta": [0.03, 0.05]},
    "auc": {"B": 1000, "tohum": 14},
    "bant": [[3.0, 4.0], [4.0, 5.0], [5.0, 7.0]],
}


def _bkqk2_p2():
    """Paket üreteci (pencere fonksiyonu, yuvarlama, veri, kimlikler). Ayrı modül; kendi çakışma kapısını taşır."""
    import bk_qwen_paket2 as P2  # noqa: E402
    return P2


def bkqk2_dvp(sg60: Any) -> Any:
    """Paket tanımı: daily_vol_60d_pct = round(100 sg60, 3) (Python round; bk_qwen_paket2.bkq2_tablolar ile aynı)."""
    if np.ndim(sg60) == 0:
        return round(100.0 * float(sg60), BKQK2_AYAR["dvp_basamak"])
    return np.array([round(100.0 * float(x), BKQK2_AYAR["dvp_basamak"]) for x in np.asarray(sg60, float)])


def bkqk2_ozellik_pencere(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray, dv: np.ndarray) -> Dict[str, float]:
    """Qwen'in üç özelliği; diziler bar sırasında, son eleman = bar 0 (sinyal günü). Varyantlar (ön kayıt B):
    eksik bar -> mevcut barlarla; h <= l barı -> clv terimi 0; dv NaN / <= 0 -> 0; dv toplamı 0 -> hhi60 NaN (kural YANLIŞ);
    ovr120: bar -119..0, gecelik terim bar t için c[t-1] gerekir, pencerede yoksa o terim atlanır; payda 0 -> NaN (kural YANLIŞ)."""
    P = BKQK2_AYAR["pencere"]
    o, h, lo, c, dv = (np.asarray(x, float) for x in (o, h, lo, c, dv))
    n = len(c); nan = float("nan")
    out = {"clv60": nan, "hhi60": nan, "ovr120": nan, "on120": nan, "in120": nan, "n_bar": float(n)}
    if n == 0:
        return out
    k = min(P["clv"], n)
    rg = h[-k:] - lo[-k:]
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.where(rg > 0, (c[-k:] - lo[-k:]) / np.maximum(rg, P["h_eq_l"]), 0.0)
    out["clv60"] = float(np.mean(q))
    k = min(P["hhi"], n)
    d = dv[-k:]; d = np.where(np.isfinite(d) & (d > 0), d, 0.0); S = float(d.sum())
    out["hhi60"] = float(np.sum((d / S) ** 2)) if S > 0 else nan
    k = min(P["ovr"], n)
    oo, cc = o[-k:], c[-k:]
    with np.errstate(invalid="ignore", divide="ignore"):
        if n > k:
            on = float(np.sum(np.log(oo / c[-k - 1:-1])))
        else:
            on = float(np.sum(np.log(oo[1:] / cc[:-1]))) if k > 1 else 0.0
        inn = float(np.sum(np.log(cc / oo)))
    den = abs(on) + abs(inn)
    out["on120"], out["in120"] = on, inn
    out["ovr120"] = on / den if (np.isfinite(den) and den > 0) else nan
    return out


def bkqk2_bayrak(F: pd.DataFrame) -> pd.DataFrame:
    """R1 clv60 >= 0,55; R2 R1 VE hhi60 <= 0,03; R3 ovr120 >= 0,60. NaN özellik -> YANLIŞ; pencere yoksa (n_bar NaN / 0) bayrak NaN."""
    E = BKQK2_AYAR["esik"]
    hes = F["n_bar"].notna() & (F["n_bar"] > 0)
    r1 = (F["clv60"] >= E["clv60"])
    B = pd.DataFrame(index=F.index)
    B["R1"] = r1.astype(float).where(hes)
    B["R2"] = (r1 & (F["hhi60"] <= E["hhi60"])).astype(float).where(hes)
    B["R3"] = (F["ovr120"] >= E["ovr120"]).astype(float).where(hes)
    return B


def bkqk2_ozellik_tablo(W: pd.DataFrame) -> pd.DataFrame:
    """Pencere tablosu (event_id, bar, o, h, l, c, dv) -> olay başına özellik. Yalnız bar <= 0 okunur (geleceğe bakma kapısı)."""
    W = W[W["bar"] <= 0].sort_values(["event_id", "bar"], kind="mergesort")
    sat = []
    for eid, g in W.groupby("event_id", sort=True):
        d = bkqk2_ozellik_pencere(g["o"].to_numpy(float), g["h"].to_numpy(float), g["l"].to_numpy(float), g["c"].to_numpy(float),
                                  pd.to_numeric(g["dv"], errors="coerce").to_numpy(float))
        d["event_id"] = eid
        sat.append(d)
    return pd.DataFrame(sat).set_index("event_id")


def _bkqk2_csv_yuvarla(x: np.ndarray) -> np.ndarray:
    """CSV yazımının (float_format %.6g) geri okunan değeri: paket dosyasıyla bayt düzeyinde aynı sayılar."""
    x = np.asarray(x, float)
    return np.array([float(s) for s in np.char.mod(BKQK2_AYAR["pencere"]["csv_bicim"], x)]) if len(x) else x


def bkqk2_pencere_uret(M: Dict[str, np.ndarray], j: int, t: int) -> Optional[Dict[str, np.ndarray]]:
    """Paket üretecinin AYNI pencere fonksiyonu (bkq2_pencere; yalnız [:t+1]) + AYNI ölçek / yuvarlama (5 anlamlı basamak, %.6g; dv bin USD tam)."""
    P2 = _bkqk2_p2(); P = BKQK2_AYAR["pencere"]
    p = P2.bkq2_pencere(M["O"][:, j], M["H"][:, j], M["L"][:, j], M["C"][:, j], M["V"][:, j], int(t), P["once"])
    if p is None:
        return None
    if int(p["satir"].max()) > int(t):
        raise BKQKHata(f"pencerede sinyal sonrası satır (j={j}, t={t})")
    out = {a: _bkqk2_csv_yuvarla(P2._bkq2_yuvarla(p[a], P["anlamli"])) for a in ("o", "h", "l", "c")}
    out["dv"] = np.where(np.isfinite(p["dv"]), np.round(p["dv"]), np.nan)
    out["bar"] = p["bar"]; out["satir"] = p["satir"]
    return out


def bkqk2_satir(R: pd.DataFrame, M: Dict[str, np.ndarray], Tarih: pd.DatetimeIndex) -> pd.DataFrame:
    """Olay tablosu (olay_id index) -> sonuç + üç özellik + üç bayrak (üreteç yolu). Pencere yoksa özellik / bayrak NaN."""
    sat = []
    for oid, r in R.iterrows():
        j, t = int(r["j"]), int(r["t_i"])
        if Tarih[t] != pd.Timestamp(r["tarih"]):
            raise BKQKHata(f"{oid}: t_i tarihi olay tarihiyle aynı değil")
        p = bkqk2_pencere_uret(M, j, t)
        d = (bkqk2_ozellik_pencere(p["o"], p["h"], p["l"], p["c"], p["dv"]) if p is not None else
             {"clv60": np.nan, "hhi60": np.nan, "ovr120": np.nan, "on120": np.nan, "in120": np.nan, "n_bar": np.nan})
        d["olay_id"] = oid
        sat.append(d)
    F = pd.DataFrame(sat).set_index("olay_id") if sat else pd.DataFrame(columns=["clv60", "hhi60", "ovr120", "on120", "in120", "n_bar"])
    keep = [c for c in ("tur", "hucre", "giris", "tarih", "sembol", "sg60", "r60", "fark", "BK", "BKy") if c in R.columns]
    X = pd.concat([R[keep], F, bkqk2_bayrak(F)], axis=1)
    X["dvp"] = bkqk2_dvp(X["sg60"].to_numpy(float)) if len(X) else []
    return X


def bkqk2_tek_oku(yol: Optional[str] = None) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    """Qwen'e giden TEK.xlsx: sha256 kapısı, EVENTS sayfası ve gömülü pencere."""
    import io
    import lzma
    import zipfile
    yol = yol or BKQK2_AYAR["tek"]
    if not os.path.isfile(yol):
        raise BKQKHata(f"TEK dosyası yok: {yol}")
    sha = _bkqk_sha(yol)
    if sha != BKQK2_AYAR["tek_sha"]:
        raise BKQKHata(f"TEK dosyası sha256 farklı: {sha[:16]} (beklenen {BKQK2_AYAR['tek_sha'][:16]})")
    try:
        with zipfile.ZipFile(yol) as z:
            W = pd.read_csv(io.BytesIO(lzma.decompress(z.read(BKQK2_AYAR["tek_uye"]))))
        E = pd.read_excel(yol, sheet_name="EVENTS")
    except Exception as e:
        bkqklog.error("TEK okunamadı: %s", e)
        raise BKQKHata(f"TEK okunamadı: {e}") from e
    if (pd.to_datetime(E["signal_date"]) > pd.Timestamp(BKQK2_AYAR["k1_sinir"])).any() or int(W["bar"].max()) > 0:
        raise BKQKHata("TEK dosyasında K1 sınırı sonrası olay ya da bar > 0")
    return E, W, sha


def _bkqk2_say(E: pd.DataFrame, bay: pd.Series) -> Dict[str, Any]:
    """Qwen biçiminde sayım: n; DEV (sinyal yılı <= 2020) ve CHK (2021-22) içinde W / L."""
    m = bay.reindex(E.index).fillna(0).to_numpy(float) > 0.5
    x = E[m]; dev = x[x["year"] <= BKQK2_AYAR["dev_son_yil"]]; chk = x[x["year"] > BKQK2_AYAR["dev_son_yil"]]
    f = lambda d: [int((d["class"] == "BIG_WINNER").sum()), int((d["class"] == "BIG_LOSER").sum())]  # noqa: E731
    return {"n": int(m.sum()), "DEV": f(dev), "CHK": f(chk)}


def bkqk2_durum(bul: Dict[str, Any], bek: Dict[str, Any]) -> str:
    """Karar 4: birebir -> TUTTU; en büyük mutlak fark < %1 x Qwen n -> KÜÇÜK FARK; aksi TANIM BELİRSİZ."""
    fark = max([abs(bul["n"] - bek["n"])] + [abs(a - b) for k in ("DEV", "CHK") for a, b in zip(bul[k], bek[k])])
    if fark == 0:
        return "TUTTU"
    return "KÜÇÜK FARK" if fark < BKQK2_AYAR["kucuk_fark_oran"] * bek["n"] else "TANIM BELİRSİZ"


def bkqk2_sagla(tek: Optional[str] = None, uretec: bool = True) -> Dict[str, Any]:
    """Karar 4 tanım sağlaması, YALNIZ K1: (i) TEK.xlsx pencerelerinden Qwen'in sayıları; (ii) aynı olaylar ham keşif dizilerinden üreteç
    fonksiyonuyla; iki yolun bayrak / özellik uyuşması. K2 olaylarının özelliği / sonucu hesaplanmaz."""
    A = BKQK2_AYAR
    E, W, sha = bkqk2_tek_oku(tek)
    E = E.set_index("event_id")
    F = bkqk2_ozellik_tablo(W).reindex(E.index)
    Bf = bkqk2_bayrak(F)
    U = E[(E["kind"] == "wind") & (E["daily_vol_60d_pct"] < A["dvp_ust"])].copy()
    out: Dict[str, Any] = {"tek_sha": sha, "tek_olay": int(len(E)), "tek_satir": int(len(W))}
    ev = {"n": int(len(U)), "W": int((U["class"] == "BIG_WINNER").sum()), "L": int((U["class"] == "BIG_LOSER").sum())}
    out["evren"] = {"bulunan": ev, "qwen": A["qwen"]["evren"], "tuttu": ev == A["qwen"]["evren"]}
    tab = {}
    for k in A["kurallar"]:
        bul = _bkqk2_say(U, Bf[k]); bek = A["qwen"][k]
        tab[k] = {"bulunan": bul, "qwen": bek, "durum": bkqk2_durum(bul, bek)}
    out["kural"] = tab
    # belgeli varyantlar (yalnız raporlanır; seçim: 'mevcut barlarla')
    tam121 = (Bf["R3"] > 0.5) & (F["n_bar"] >= A["pencere"]["ovr"] + 1)
    out["varyant"] = {"R3_olay_121_bardan_kisa_ise_YANLIS": _bkqk2_say(U, tam121.astype(float)),
                      "R3_mevcut_barlarla_SECILEN": tab["R3"]["bulunan"],
                      "U_121_bardan_kisa": int((F.loc[U.index, "n_bar"] < A["pencere"]["ovr"] + 1).sum()),
                      "U_60_bardan_kisa": int((F.loc[U.index, "n_bar"] < A["pencere"]["clv"]).sum()),
                      "h_le_l_bar": int((W["h"] <= W["l"]).sum()), "dv_bos": int(W["dv"].isna().sum()), "dv_sifir": int((W["dv"] == 0).sum()),
                      "hhi_payda0": int(F.loc[U.index, "hhi60"].isna().sum()), "ovr_payda0": int(F.loc[U.index, "ovr120"].isna().sum())}
    out["tuttu"] = bool(out["evren"]["tuttu"] and all(v["durum"] == "TUTTU" for v in tab.values()))
    out["olculecek"] = [k for k, v in tab.items() if v["durum"] != "TANIM BELİRSİZ"] if out["evren"]["tuttu"] else []
    if not uretec:
        return out
    # (ii) üreteç yolu: ham keşif dizileri -> bkq2_pencere -> aynı yuvarlama; olay eşleşmesi (sembol, sinyal günü)
    P2 = _bkqk2_p2()
    V = P2.bkq2_veri()
    R = V["R"]
    R = R[(R["bolum"] == "kesif") & (R["tur"] == "ruzgar") & (R["hucre"] == "K1")].copy()
    if pd.to_datetime(R["giris"]).max() > pd.Timestamp(A["k1_sinir"]):
        raise BKQKHata("sagla2: K1 dışı olay (giriş > 2022-12-31) üreteç yoluna girdi")
    R["anahtar"] = R["sembol"].astype(str) + "|" + pd.to_datetime(R["tarih"]).dt.strftime("%Y-%m-%d")
    Eu = E[E["kind"] == "wind"].copy()
    Eu["anahtar"] = Eu["symbol"].astype(str) + "|" + pd.to_datetime(Eu["signal_date"]).dt.strftime("%Y-%m-%d")
    if R["anahtar"].duplicated().any() or Eu["anahtar"].duplicated().any():
        raise BKQKHata("sagla2: (sembol, sinyal günü) anahtarı tekil değil")
    es = Eu.reset_index().merge(R.reset_index()[["olay_id", "anahtar", "j", "t_i", "tarih", "giris", "sg60"]], on="anahtar", how="left")
    out["uretec"] = {"tek_olay": int(len(Eu)), "eslesmeyen": int(es["olay_id"].isna().sum())}
    es = es.dropna(subset=["olay_id"]).set_index("olay_id")
    es["j"] = es["j"].astype(int); es["t_i"] = es["t_i"].astype(int)
    Xg = bkqk2_satir(es[["j", "t_i", "tarih", "giris", "sg60"]], {a: V["M"][a] for a in "OHLCV"}, V["T"])
    Xg["event_id"] = es["event_id"].astype(int)
    Xg = Xg.set_index("event_id").reindex(E.index[E["kind"] == "wind"])
    Fd = F.loc[Xg.index]
    out["uretec"]["dvp_esit"] = int((Xg["dvp"] == E.loc[Xg.index, "daily_vol_60d_pct"]).sum())
    out["uretec"]["bayrak_uyusmayan"] = {k: int((Xg[k].fillna(-1) != Bf.loc[Xg.index, k].fillna(-1)).sum()) for k in A["kurallar"]}
    out["uretec"]["ozellik_en_buyuk_fark"] = {f: float(np.nanmax(np.abs(Xg[f].to_numpy(float) - Fd[f].to_numpy(float))))
                                             for f in A["ozellikler"] + ["n_bar"]}
    Ug = E.loc[Xg.index][Xg["dvp"].to_numpy(float) < A["dvp_ust"]]
    out["uretec"]["evren_n"] = int(len(Ug))
    out["uretec"]["kural"] = {k: _bkqk2_say(Ug, Xg[k]) for k in A["kurallar"]}
    out["uretec"]["tuttu"] = bool(out["uretec"]["eslesmeyen"] == 0 and sum(out["uretec"]["bayrak_uyusmayan"].values()) == 0
                                  and all(out["uretec"]["kural"][k] == tab[k]["bulunan"] for k in A["kurallar"]))
    return out


# ---------------------------------------------------------------- 2. tur cetveli (EK-1 yöntem 2, aynı fonksiyonlar; alfa = 0,05 / 3)
def bkqk2_tablo(H: Dict[str, Any], bayrak: np.ndarray, W: Dict[str, np.ndarray], tam: bool = True) -> Dict[str, Any]:
    """bkqk_tablo2 ile aynı ay katmanlı ölçü (bkqk_bilesen2); ek olarak NET'in alfa (0,05 / 3) yüzdeliği."""
    b = np.asarray(bayrak, float); gec = np.isfinite(b); r = gec & (b > 0.5); d = gec & ~r
    gruplar = {"birlesik": np.ones(len(b), bool)}
    for h in sorted(set(H["hucre"])):
        gruplar[h] = H["hucre"] == h
    out: Dict[str, Any] = {}
    adlar = (["NET", "para_fark"] if not tam else _BKQK_ST2 + ["KAT", "KAT_BKy", "UC"])
    for ad, m in gruplar.items():
        Bl = bkqk_bilesen2(_bkqk_S(H, r & m, d & m))
        g: Dict[str, Any] = {"n_R": int((r & m).sum()), "n_dis": int((d & m).sum())}
        for k in adlar:
            p, q = Bl[k]
            nok = _bkqk_oran(p.sum(), q.sum()); bs = _bkqk_oran(W[ad] @ p, W[ad] @ q)
            g[k] = float(nok) if np.isfinite(nok) else None
            g[k + "95"] = [_bkqk_q(bs, 0.025), _bkqk_q(bs, 0.975)]
            if k == "NET":
                g["NET_qalfa"] = _bkqk_q(bs, BKQK2_AYAR["alfa"]); g["boot_gecerli_NET"] = int(np.isfinite(bs).sum())
        g["ay_katman"] = int((Bl["NET"][1] > 0).sum())
        if tam:
            g.update({"n_hesapsiz": int((~gec & m).sum()), "kapsama": float(g["n_R"] / max(g["n_R"] + g["n_dis"], 1)),
                      "R": _bkqk_grup(H["df"], r & m), "DIS": _bkqk_grup(H["df"], d & m)})
        out[ad] = g
    return out


def bkqk2_karar(T: Dict[str, Any]) -> str:
    """Karar 7: birleşik NET alfa (0,05 / 3) alt ucu > 0 VE (n_R >= 30 ve n_dis >= 30) yıl hücrelerinin hiçbirinde %95 üst uç < 0 değil -> ADAY;
    birleşik %95 üst uç < +0,03 -> TUTMADI; aksi ÖLÇÜLEMEDİ."""
    bl = T["birlesik"]; nh = BKQK2_AYAR["n_hucre"]
    ters = any(h["n_R"] >= nh and h["n_dis"] >= nh and h["NET95"][1] is not None and h["NET95"][1] < 0
               for k, h in T.items() if k != "birlesik" and isinstance(h, dict) and "n_R" in h)
    if bl["NET_qalfa"] is not None and bl["NET_qalfa"] > 0 and not ters:
        return "ADAY"
    if bl["NET95"][1] is not None and bl["NET95"][1] < BKQK2_AYAR["anlamli"]:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


def bkqk2_ay_karistir(kod: np.ndarray, Bm: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Bayrak satırlarını (bütün kural sütunları birlikte) giriş ayı içinde karıştırır; ay başına kural içi sayısı korunur."""
    taban = np.argsort(kod, kind="stable")
    o = np.lexsort((rng.random(len(kod)), kod))
    P = np.empty_like(Bm); P[taban] = Bm[o]
    return P


def bkqk2_kalibrasyon(D: pd.DataFrame, BF: pd.DataFrame, kurallar: List[str], a_tekrar: Optional[int] = None,
                      b_tekrar: Optional[int] = None, B: Optional[int] = None) -> Dict[str, Any]:
    """Karar 8 (gerçek sonuçtan ÖNCE): (a) ay içi karıştırma: 'en az bir kural ADAY' payı ve kural başına ortalama NET / para yanlılığı;
    (b) her kuralın gerçek K2 kapsamasıyla Bernoulli sahte bayrak + gömülü +3 / +5 NET puanı: yakalama (ADAY) oranı."""
    KA = BKQK2_AYAR["kalib"]
    a_tekrar = a_tekrar or KA["a_tekrar"]; b_tekrar = b_tekrar or KA["b_tekrar"]; B = B or KA["B"]
    H = bkqk_hazir(D); W = bkqk_W(H, B, np.random.default_rng(KA["tohum_W"]))
    Bm = BF[kurallar].to_numpy(float); n = len(D)
    out: Dict[str, Any] = {"zaman_utc": _bkqk_simdi(), "yontem": "EK-1 ay katmanlı, alfa 0,05/3", "B": B, "n": n, "kurallar": kurallar}
    rng = np.random.default_rng(KA["a_tohum"])
    aday = np.zeros(len(kurallar)); en_az_bir = 0; nets = np.zeros((a_tekrar, len(kurallar))); paras = np.zeros_like(nets)
    for t in range(a_tekrar):
        P = bkqk2_ay_karistir(H["kod"], Bm, rng); bir = False
        for i in range(len(kurallar)):
            T = bkqk2_tablo(H, P[:, i], W, tam=False)
            nets[t, i] = np.nan if T["birlesik"]["NET"] is None else T["birlesik"]["NET"]
            paras[t, i] = np.nan if T["birlesik"]["para_fark"] is None else T["birlesik"]["para_fark"]
            if bkqk2_karar(T) == "ADAY":
                aday[i] += 1; bir = True
        en_az_bir += bir
    yan = {k: float(np.nanmean(nets[:, i])) for i, k in enumerate(kurallar)}
    yanp = {k: float(np.nanmean(paras[:, i])) for i, k in enumerate(kurallar)}
    oran = en_az_bir / a_tekrar
    out["a"] = {"tekrar": a_tekrar, "en_az_bir_ADAY_orani": oran, "kural_ADAY_orani": {k: float(aday[i] / a_tekrar) for i, k in enumerate(kurallar)},
                "ortalama_NET_yanlilik": yan, "ortalama_para_fark_yanlilik": yanp,
                "kusurlu": bool(oran > KA["a_oran"] or max(abs(v) for v in yan.values()) > KA["a_yanlilik"])}
    rng = np.random.default_rng(KA["b_tohum"]); notr = (D["BK"].to_numpy() == 0) & (D["BKy"].to_numpy() == 0); yak: Dict[str, Any] = {}
    for i, k in enumerate(kurallar):
        hes = np.isfinite(Bm[:, i]); kap = float(np.nanmean(Bm[hes, i])) if hes.any() else 0.0; yk = {}
        for dl in KA["b_delta"]:
            c = 0
            for _ in range(b_tekrar):
                b = np.where(hes, (rng.random(n) < kap).astype(float), np.nan)
                bayr = np.where(b == 1)[0]; ad = bayr[notr[bayr]]
                sec = rng.choice(ad, size=min(int(round(dl * len(bayr))), len(ad)), replace=False)
                Db = D.copy(); bkv = Db["BK"].to_numpy().copy(); bkv[sec] = 1.0; Db["BK"] = bkv
                c += bkqk2_karar(bkqk2_tablo(bkqk_hazir(Db), b, W, tam=False)) == "ADAY"
            yk[f"+{int(round(dl * 100))}"] = float(c / b_tekrar)
        yak[k] = {"kapsama": kap, "yakalama": yk}
    out["b"] = {"tekrar": b_tekrar, "kural": yak}
    return out


def bkqk2_auc_tablo(D: pd.DataFrame, ozel: List[str], B: int, tohum: int) -> Dict[str, Any]:
    """Uç olaylarda (BK ya da BKy) eşiksiz AUC (BK = 1); birleşik ve yıl hücreleri; ay kümeli bootstrap."""
    U = D[(D["BK"] == 1) | (D["BKy"] == 1)].copy()
    ay = pd.DatetimeIndex(U["giris"]).to_period("M").astype(str).to_numpy(); aylar, kod = np.unique(ay, return_inverse=True)
    rng = np.random.default_rng(tohum); out: Dict[str, Any] = {}
    gr = [("birlesik", np.ones(len(U), bool))] + [(h, (U["hucre"] == h).to_numpy()) for h in sorted(set(U["hucre"]))]
    for ad, m in gr:
        al = np.unique(kod[m]); Wm = np.zeros((B, len(aylar)))
        if len(al):
            I = rng.integers(0, len(al), size=(B, len(al)))
            np.add.at(Wm, (np.repeat(np.arange(B), len(al)), al[I].ravel()), 1.0)
        g: Dict[str, Any] = {"n_BK": int(U["BK"][m].sum()), "n_BKy": int(U["BKy"][m].sum())}
        for f in ozel:
            x = U[f].to_numpy(float); y = U["BK"].to_numpy(int)
            bs = np.array([bkqk_auc(x[m], y[m], Wm[b][kod[m]]) for b in range(B)])
            g[f] = {"AUC": bkqk_auc(x[m], y[m]), "AUC95": [_bkqk_q(bs, 0.025), _bkqk_q(bs, 0.975)], "n": int(np.isfinite(x[m]).sum())}
        out[ad] = g
    return out


def bkqk2_evren_tablo(D: pd.DataFrame, kurallar: List[str], B: int, tohum: int) -> Dict[str, Any]:
    """Bir evrende kural başına tablo + karar (etiket evrene göre karar ya da bilgi)."""
    out: Dict[str, Any] = {"n": int(len(D))}
    if len(D) == 0:
        return out
    H = bkqk_hazir(D); W = bkqk_W(H, B, np.random.default_rng(tohum))
    for k in kurallar:
        T = bkqk2_tablo(H, D[k].to_numpy(float), W)
        T["KARAR"] = bkqk2_karar(T)
        out[k] = T
    return out


def bkqk2_olc3_kapisi(yol: Optional[str] = None) -> Dict[str, Any]:
    """Karar 11: ön kayıt var + IZ_KARNE kontrol kapısı + git'e işlenmiş + değişmemiş (bkqk_onkayit_kapisi) + A. KARARLAR bölümü."""
    yol = yol or BKQK2_AYAR["onkayit"]
    kapi = bkqk_onkayit_kapisi(yol)
    with open(yol, encoding="utf-8") as f:
        if "## A. KARARLAR" not in f.read():
            raise BKQKHata("2. tur ön kaydında 'A. KARARLAR' bölümü yok: olc3 koşmaz")
    return kapi


def bkqk2_olc3_veri() -> Dict[str, Any]:
    """K2 ve K1 olayları (üreteç yolu). YALNIZ olc3 içinde, kapıdan sonra çağrılır. Mühür / doğrulama açılmaz."""
    A = BKQK2_AYAR; P2 = _bkqk2_p2()
    V = P2.bkq2_veri()
    kor = P2.bkq2_kor_kimlik(); muh = P2.bkq2_muhurlu()
    R = V["R"]; R = R[R["bolum"] == "kesif"].copy()
    if pd.to_datetime(R["giris"]).max() > pd.Timestamp(A["k2_son"]):
        raise BKQKHata("keşif olaylarında giriş > 2024-12-31")
    R = R[np.isfinite(R["r60"].astype(float))]
    oy = R["sg60"].astype(float) >= A["oynak_taban"]
    g = pd.to_datetime(R["giris"])
    k2 = (R["hucre"] == "K2") & (g >= pd.Timestamp(A["k2_bas"])) & (g <= pd.Timestamp(A["k2_son"]))
    kor_m = R["olay_id"].astype(str).isin(kor); muh_m = R["olay_id"].astype(str).isin(muh)
    sec2 = R[k2 & oy & ~kor_m & R["tur"].isin(["ruzgar", "kontrol"])].set_index("olay_id")
    k1 = (R["hucre"] == "K1") & (pd.to_datetime(R["tarih"]) <= pd.Timestamp(A["k1_sinir"])) & (g <= pd.Timestamp(A["k1_sinir"]))
    sec1 = R[k1 & oy & ~kor_m & ~muh_m & (R["tur"] == "ruzgar")].set_index("olay_id")
    M = {a: V["M"][a] for a in "OHLCV"}
    X2 = bkqk2_satir(sec2, M, V["T"]); X1 = bkqk2_satir(sec1, M, V["T"])
    X2["muhurlu"] = X2.index.astype(str).isin(muh); X1["muhurlu"] = False
    say = {"K2_oynak_ruzgar_kor48_haric": int((sec2["tur"] == "ruzgar").sum()), "K2_oynak_kontrol": int((sec2["tur"] == "kontrol").sum()),
           "K2_kor48_cikan": int((k2 & oy & kor_m & (R["tur"] == "ruzgar")).sum()),
           "K2_muhurlu_ruzgar_dahil": int((X2["muhurlu"] & (X2["tur"] == "ruzgar")).sum()),
           "K1_oynak_ruzgar": int(len(X1)), "pencere_yok": {"K2": int(X2["n_bar"].isna().sum()), "K1": int(X1["n_bar"].isna().sum())}}
    return {"X2": X2, "X1": X1, "say": say}


def _bkqk2_yil(D: pd.DataFrame) -> pd.DataFrame:
    D = D.copy(); D["hucre"] = pd.DatetimeIndex(D["giris"]).year.astype(str)
    return D


def _bkqk2_devchk(D: pd.DataFrame) -> pd.DataFrame:
    D = D.copy(); D["hucre"] = np.where(pd.DatetimeIndex(D["tarih"]).year <= BKQK2_AYAR["dev_son_yil"], "DEV", "CHK")
    return D


def bkqk2_cekirdek(kapi: Dict[str, Any], sag: Dict[str, Any], X2: pd.DataFrame, X1: pd.DataFrame, cikti: Optional[Dict[str, str]] = None,
                   B: Optional[int] = None, kalib_tekrar: Optional[Tuple[int, int]] = None, auc_B: Optional[int] = None,
                   say: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """olc3 çekirdeği (sentetik testte doğrudan çağrılır). Sıra: KALİBRASYON json'a yazılır, ANCAK SONRA gerçek ölçüm hesaplanır."""
    A = BKQK2_AYAR
    cikti = cikti or {"kalib": A["cikti_kalib"], "sonuc": A["cikti_sonuc"], "rapor": A["cikti_rapor"], "satir": A["satir"]}
    B = B or A["B"]; t = A["tohum"]; auc_B = auc_B or A["auc"]["B"]
    kur = list(sag.get("olculecek", A["kurallar"]))
    if not kur:
        raise BKQKHata("tanım sağlaması: ölçülecek kural yok (evren ya da bütün kurallar TANIM BELİRSİZ)")
    X2 = _bkqk2_yil(X2)
    U = (X2["tur"] == "ruzgar") & (X2["dvp"] < A["dvp_ust"]) & X2["sg60"].astype(float).ge(A["oynak_taban"])
    hes = X2[kur].notna().all(axis=1)
    D = X2[U & hes].copy()
    # 1) KALİBRASYON (gerçek sonuçtan önce; ayrı dosya)
    kt = kalib_tekrar or (None, None)
    kal = bkqk2_kalibrasyon(D, D[kur], kur, a_tekrar=kt[0], b_tekrar=kt[1])
    kal["kapi"] = kapi
    with open(cikti["kalib"], "w", encoding="utf-8") as f:
        json.dump(_bkqk_json(kal), f, ensure_ascii=False, indent=1)
    bkqklog.info("2. tur kalibrasyon yazıldı: %s", cikti["kalib"])
    # 2) GERÇEK ÖLÇÜM (K2, karar)
    S: Dict[str, Any] = {"surum": A["surum"], "kos_zaman_utc": _bkqk_simdi(), "kapi": kapi, "kod_sha": _bkqk_sha(os.path.abspath(__file__)),
                         "tanim_saglamasi": sag, "kalibrasyon": kal, "kurallar": kur, "sayim": dict(say or {})}
    S["sayim"].update({"U_n": int(len(D)), "U_hesapsiz": int((U & ~hes).sum()), "U_muhurlu_dahil": int(D["muhurlu"].sum()) if "muhurlu" in D else None,
                       "fark_bos": int(D["fark"].isna().sum())})
    S["ana"] = bkqk2_evren_tablo(D, kur, B, t)
    okuma = {}
    for k in kur:
        e = S["ana"][k]["KARAR"]
        if kal["a"]["kusurlu"]:
            e = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
        okuma[k] = {"KARAR": e, "ham": S["ana"][k]["KARAR"]}
    for k in A["kurallar"]:
        if k not in kur:
            okuma[k] = {"KARAR": "TANIM BELİRSİZ (ölçülmedi)", "ham": None}
    if okuma.get("R1", {}).get("KARAR") == "ADAY" and okuma.get("R2", {}).get("KARAR") == "ADAY":
        okuma["not"] = "R1 ve R2 birlikte geçti: R2, R1'in alt kümesi; tek mekanizma sayılır"
    S["okuma"] = okuma
    # 3) BİLGİ satırları (karar değil)
    bil: Dict[str, Any] = {}
    bil["bant"] = {f"{a:g}-{b:g}": bkqk2_evren_tablo(D[(D["dvp"] >= a) & (D["dvp"] < b)], kur, B, t) for a, b in A["bant"]}
    G7 = X2[(X2["tur"] == "ruzgar") & (X2["dvp"] >= A["dvp_ust"]) & X2["R1"].notna()]
    bil["ge7_R1"] = bkqk2_evren_tablo(G7, ["R1"], B, t)
    bil["muhurlu_haric"] = bkqk2_evren_tablo(D[~D["muhurlu"].astype(bool)], kur, B, t) if "muhurlu" in D else None
    Kc = X2[(X2["tur"] == "kontrol") & (X2["dvp"] < A["dvp_ust"]) & X2[kur].notna().all(axis=1)]
    bil["kontrol"] = bkqk2_evren_tablo(Kc, kur, B, t)
    X1d = _bkqk2_devchk(X1); X1d = X1d[(X1d["dvp"] < A["dvp_ust"]) & X1d[kur].notna().all(axis=1)]
    bil["K1_devchk"] = bkqk2_evren_tablo(X1d, kur, B, t)
    bil["K1_qwen_net_puan"] = A["qwen_net_puan"]
    bil["auc"] = bkqk2_auc_tablo(D, A["ozellikler"], auc_B, A["auc"]["tohum"])
    S["bilgi"] = bil
    # 4) satır verisi (repo dışı) + json + rapor
    os.makedirs(os.path.dirname(cikti["satir"]), exist_ok=True)
    Z = pd.concat([X2.assign(kume="K2"), X1.assign(kume="K1")])
    Z.insert(0, "olay_id", Z.index); Z.reset_index(drop=True).to_pickle(cikti["satir"])
    S["satir"] = {"yol": cikti["satir"], "sha": _bkqk_sha(cikti["satir"]), "satir": int(len(Z))}
    S["oz_denetim"] = bkqk2_oz_denetim(cikti["satir"], S, kur)
    J = _bkqk_json(S)
    J["eposta_tarama"] = "temiz" if not _BKQK_EPOSTA.search(json.dumps(J, ensure_ascii=False)) else "BULUNDU"
    with open(cikti["sonuc"], "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, indent=1)
    with open(cikti["rapor"], "w", encoding="utf-8") as f:
        f.write(bkqk2_rapor(J))
    bkqklog.info("2. tur yazıldı: %s, %s", cikti["sonuc"], cikti["rapor"])
    return J


def bkqk2_oz_denetim(yol: str, S: Dict[str, Any], kur: List[str]) -> Dict[str, Any]:
    """K11: satır dosyasından ayrı pandas koduyla ana evrenin 2023 / 2024 hücrelerinde kural içi P(BK), P(BKy)."""
    Z = pd.read_pickle(yol)
    Z = Z[(Z["kume"] == "K2") & (Z["tur"] == "ruzgar") & (Z["sg60"] >= BKQK2_AYAR["oynak_taban"]) & (Z["dvp"] < BKQK2_AYAR["dvp_ust"])]
    Z = Z[Z[kur].notna().all(axis=1)]
    out: Dict[str, Any] = {}; ok = True
    for k in kur:
        for h in ("2023", "2024"):
            z = Z[(Z[k] == 1.0) & (pd.DatetimeIndex(Z["giris"]).year.astype(str) == h)]
            s = S["ana"][k].get(h)
            if s is None or not len(z):
                continue
            a = (float(z["BK"].mean()), float(z["BKy"].mean())); b = (s["R"]["P_BK"], s["R"]["P_BKy"])
            out[f"{k}_{h}"] = {"satir": a, "json": b}
            ok &= abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9
    out["tuttu"] = bool(ok)
    return out


def bkqk2_rapor(J: Dict[str, Any]) -> str:
    s = ["# BK QWEN 2. TUR — RAPOR (K2 2023-24; Qwen'in görmediği olaylar)\n"]
    s.append(f"Koşu {J['kos_zaman_utc']}; ön kayıt commit {str(J['kapi'].get('git', {}).get('commit', ''))[:12]}; kod sha {J['kod_sha'][:16]}. "
             f"Evren U: K2 rüzgâr, sg60 >= 0,03, daily_vol_60d_pct < 7, KÖR-48 hariç: {J['sayim'].get('U_n')} olay. Yüzdeler puan; aralıklar ay kümeli bootstrap.\n")
    s.append("## 1. Karar (ay katmanlı NET; ADAY = alfa 0,05/3 alt uç > 0 ve ters yıl hücresi yok)\n")
    s.append("| Kural | n R / dışı | P(BK) R / dışı | P(BKy) R / dışı | NET [%95] | NET alt uç (alfa) | KAT_BK (MH) | KAT_BKy (MH) | eşli fark farkı | KARAR |")
    s.append("|---|---|---|---|---|---|---|---|---|---|")
    for k in J["kurallar"]:
        b = J["ana"][k]["birlesik"]
        s.append(f"| {k} | {b['n_R']} / {b['n_dis']} | {_y(b['R'].get('P_BK'))} / {_y(b['DIS'].get('P_BK'))} | {_y(b['R'].get('P_BKy'))} / "
                 f"{_y(b['DIS'].get('P_BKy'))} | {_p(b['NET'])} {_a(b['NET95'])} | {_p(b['NET_qalfa'])} | {_s(b['KAT'])} {_a(b['KAT95'], _s)} | "
                 f"{_s(b['KAT_BKy'])} {_a(b['KAT_BKy95'], _s)} | {_p(b['para_fark'])} {_a(b['para_fark95'])} | {J['okuma'][k]['KARAR']} [ham: {J['okuma'][k]['ham']}] |")
    s.append("\n## 2. Yıl hücreleri\n")
    s.append("| Kural | Yıl | n R / dışı | P(BK) R / dışı | P(BKy) R / dışı | NET [%95] |")
    s.append("|---|---|---|---|---|---|")
    for k in J["kurallar"]:
        for h in ("2023", "2024"):
            b = J["ana"][k].get(h)
            if b:
                s.append(f"| {k} | {h} | {b['n_R']} / {b['n_dis']} | {_y(b['R'].get('P_BK'))} / {_y(b['DIS'].get('P_BK'))} | "
                         f"{_y(b['R'].get('P_BKy'))} / {_y(b['DIS'].get('P_BKy'))} | {_p(b['NET'])} {_a(b['NET95'])} |")
    kal = J["kalibrasyon"]; a = kal["a"]
    s.append("\n## 3. Plasebo ve kalibrasyon (gerçek sonuçtan önce)\n")
    s.append(f"- Ay içi karıştırma {a['tekrar']}: en az bir kural ADAY {_y(a['en_az_bir_ADAY_orani'])} %; kural başına "
             + ", ".join(f"{k} {_y(v)}" for k, v in a["kural_ADAY_orani"].items()) + "; ortalama NET yanlılığı (puan) "
             + ", ".join(f"{k} {_p(v, 2)}" for k, v in a["ortalama_NET_yanlilik"].items()) + f". Cetvel kusurlu: {'EVET' if a['kusurlu'] else 'HAYIR'}.")
    s.append("- Gömülü sahte üstünlük (gerçek kapsama): " + "; ".join(
        f"{k} (kapsama {_y(v['kapsama'])} %) +3 {_y(v['yakalama']['+3'])} %, +5 {_y(v['yakalama']['+5'])} %" for k, v in kal["b"]["kural"].items()) + ".")
    bil = J["bilgi"]
    s.append("\n## 4. Bilgi satırları (karar değil)\n")
    s.append("| Evren | Kural | n R / dışı | P(BK) R / dışı | P(BKy) R / dışı | NET [%95] | etiket (bilgi) |")
    s.append("|---|---|---|---|---|---|---|")
    sat = [(f"bant {a_}", v) for a_, v in bil["bant"].items()] + [("dvp >= 7 (R1)", bil["ge7_R1"]), ("mühürlü set hariç", bil["muhurlu_haric"]),
                                                                    ("K2 kontrol", bil["kontrol"]), ("K1 (bizim cetvel)", bil["K1_devchk"])]
    for ad, T in sat:
        if not T:
            continue
        for k in [x for x in J["kurallar"] if x in T]:
            for h in ["birlesik"] + sorted(x for x in T[k] if x not in ("birlesik", "KARAR") and isinstance(T[k][x], dict)):
                b = T[k][h]
                if "R" not in b:
                    continue
                s.append(f"| {ad} / {h} | {k} | {b['n_R']} / {b['n_dis']} | {_y(b['R'].get('P_BK'))} / {_y(b['DIS'].get('P_BK'))} | "
                         f"{_y(b['R'].get('P_BKy'))} / {_y(b['DIS'].get('P_BKy'))} | {_p(b['NET'])} {_a(b['NET95'])} | {T[k]['KARAR'] if h == 'birlesik' else ''} |")
    s.append(f"\nQwen'in K1 NET'leri (puan): {bil['K1_qwen_net_puan']}.")
    s.append("\nEşiksiz AUC (uç olaylar, BK = 1): " + "; ".join(
        f"{f} {_s(bil['auc']['birlesik'][f]['AUC'], 3)} {_a(bil['auc']['birlesik'][f]['AUC95'], lambda x: _s(x, 3))}" for f in BKQK2_AYAR["ozellikler"]) + ".")
    s.append("\n## 5. Sınırlar\n")
    s.append("- Evrende borsadan silinen hisse yok: BKy payı aşağı, NET yukarı yanlı okunur. ADAY iz değildir: ileri test + başka pazar + kasa kuralı.")
    s.append("- Qwen yaklaşık 165 konfigürasyon denedi; K1 sonuçları kanıt değildir; K2 tek bağımsız sınavdır.")
    s.append(f"- Öz denetim (satır dosyasından ayrı kod): {'TUTTU' if J['oz_denetim']['tuttu'] else 'TUTMADI'}. E-posta taraması: {J['eposta_tarama']}.")
    return "\n".join(s) + "\n"


def bkqk2_olc3() -> Dict[str, Any]:
    """AŞAMA 2 (ana model ön kaydı commit ettikten sonra): kapı -> tanım sağlaması (K1) -> K2 verisi -> çekirdek."""
    kapi = bkqk2_olc3_kapisi()
    bkqklog.info("2. tur kapı geçti: ön kayıt commit %s (%s)", kapi["git"]["commit"][:10], kapi["git"]["zaman"])
    sag = bkqk2_sagla()
    if not sag["evren"]["tuttu"]:
        raise BKQKHata(f"tanım sağlaması: evren tutmadı {sag['evren']}")
    if not sag.get("uretec", {}).get("tuttu", False):
        raise BKQKHata(f"tanım sağlaması: dosya ve üreteç yolları uyuşmuyor {sag.get('uretec')}")
    V = bkqk2_olc3_veri()
    return bkqk2_cekirdek(kapi, sag, V["X2"], V["X1"], say=V["say"])


def _cakisma_kontrol_bkqk(_once=_CK_ONCE_BKQK, _dosya="bk_qwen_kural.py"):
    g = globals()
    atla = ("_CK_ONCE_BKQK", "_cakisma_kontrol_bkqk", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "re", "hashlib", "subprocess", "_dt", "ndtr", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bkqk()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=BKQK_AYAR["surum"])
    ap.add_argument("komut", choices=["sagla", "gelecek", "olc", "olc2", "sagla2", "olc3"])
    a_ = ap.parse_args()
    try:
        if a_.komut == "sagla":
            V_ = bkqk_veri()
            ids_ = [v["olay_id"] for v in V_["kor"].values()]
            X_ = bkqk_satir({"R": V_["R"].loc[ids_], "M": V_["M"], "kor": V_["kor"]})
            print(json.dumps(_bkqk_json(bkqk_sagla(X_, V_["kor"])), ensure_ascii=False, indent=1))
        elif a_.komut == "gelecek":
            import bk_ortak as BKO  # noqa: E402
            G_ = BKO.bk_gelecek_testi(bkqk_ozellik_veri, aile=None, gunluge=False)
            print(json.dumps({k: G_[k] for k in ("kesikler", "olay_kesik", "gecti", "red")}, ensure_ascii=False, indent=1, default=str))
        elif a_.komut == "sagla2":
            print(json.dumps(_bkqk_json(bkqk2_sagla()), ensure_ascii=False, indent=1))
        elif a_.komut == "olc3":
            J_ = bkqk2_olc3()
            print(json.dumps(J_["okuma"], ensure_ascii=False, indent=1))
        elif a_.komut == "olc2":
            J_ = bkqk_olc2()
            print(json.dumps(J_["okuma"], ensure_ascii=False, indent=1))
        else:
            J_ = bkqk_olc()
            print(json.dumps(J_["okuma"], ensure_ascii=False, indent=1))
    except BKQKHata as ex:
        bkqklog.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        bkqklog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
