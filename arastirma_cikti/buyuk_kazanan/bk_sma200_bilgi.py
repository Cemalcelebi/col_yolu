"""BK BİLGİ SATIRI: Cemal'in kör testte kullandığı tek kural ("fiyat 200 günlük ortalamanın üstündeyse yükselir") keşif olaylarında
büyük kazananı (BK, r60 >= +0,50) ve büyük kaybı (BKy, r60 <= -1/3) ayırıyor mu?

BETİMSEL ölçümdür (ön kayıtsız, eş kontrolsüz, yalnız KEŞİF verisi; karar ölçümü DEĞİL). Kural Cemal'in 3 Aralık 2026 sözüdür; eşik tek
ve sabit (kapanış / SMA200 - 1 > 0), sonuca göre seçilmedi. Aynı özelliğin uç dilimleri F1.sma200_konum olarak ön kayıtlı ölçülmüştü.

Komut:
  python arastirma_cikti/buyuk_kazanan/bk_sma200_bilgi.py            -> BK_SMA200_BILGI.json
Veri: /root/.kasa/ham/bk/kesif (giriş <= 2024-12-31). KÖR-48 dökümü için anahtar repo dışından okunur; çıktıya yalnız toplamlar yazılır.
Colab'da kod değişirse çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKS = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
from typing import Any, Dict, List  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BKS_AYAR: Dict[str, Any] = {
    "surum": "BK_SMA200_BILGI v1.0 (2026-12-03)",
    "kesif": "/root/.kasa/ham/bk/kesif",
    "anahtar": "/root/.kasa/ham/bk/gorsel/anahtar.json",
    "pencere": 200,
    "oynak_taban": 0.030,
    "bootstrap": 2000,
    "tohum": 20261203,
}
_BKS_DIZIN = os.path.dirname(os.path.abspath(__file__))
_bks_log = logging.getLogger("bk_sma200_bilgi")


def bks_konum(C: np.ndarray, j: int, t: int, pencere: int) -> float:
    """Sinyal günü kapanışı / son `pencere` geçerli kapanışın ortalaması - 1 (yalnız t ve öncesi)."""
    c = C[: t + 1, j]
    c = c[np.isfinite(c)]
    if len(c) < pencere:
        return float("nan")
    return float(c[-1] / c[-pencere:].mean() - 1.0)


def _bks_ozet(D: pd.DataFrame) -> Dict[str, Any]:
    cik: Dict[str, Any] = {}
    for ad, G in (("ust", D[D["ust"]]), ("alt", D[~D["ust"]])):
        cik[ad] = {"n": int(len(G)), "BK_pay": float(G["BK"].mean()), "BKy_pay": float(G["BKy"].mean()),
                   "arti_pay": float((G["r60"] > 0).mean()), "r60_ort": float(G["r60"].mean()), "r60_ortanca": float(G["r60"].median())}
    return cik


def _bks_fark(D: pd.DataFrame, B: int, tohum: int) -> Dict[str, Any]:
    """Üst - alt farkı (BK payı, BKy payı), giriş ayı kümeli bootstrap %95."""
    D = D.assign(ay=pd.to_datetime(D["giris"]).dt.to_period("M").astype(str))
    kume = {a: g for a, g in D.groupby("ay")}
    aylar = np.array(sorted(kume))
    rng = np.random.default_rng(tohum)
    f_bk: List[float] = []
    f_bky: List[float] = []
    for _ in range(B):
        S = pd.concat([kume[a] for a in rng.choice(aylar, len(aylar))])
        u, a = S[S["ust"]], S[~S["ust"]]
        if len(u) == 0 or len(a) == 0:
            continue
        f_bk.append(u["BK"].mean() - a["BK"].mean())
        f_bky.append(u["BKy"].mean() - a["BKy"].mean())
    u, a = D[D["ust"]], D[~D["ust"]]

    def _a(x: List[float]) -> List[float]:
        return [float(v) for v in np.percentile(x, [2.5, 97.5])]
    return {"BK_fark": float(u["BK"].mean() - a["BK"].mean()), "BK_fark_95": _a(f_bk),
            "BKy_fark": float(u["BKy"].mean() - a["BKy"].mean()), "BKy_fark_95": _a(f_bky), "ay_kume": int(len(aylar))}


def _bks_kor48(R: pd.DataFrame, C: np.ndarray) -> Dict[str, Any]:
    """KÖR-48'de kuralın ve Cemal'in tiklerinin dökümü; yalnız toplamlar (grafik başına sınıf yazılmaz)."""
    yol_a = BKS_AYAR["anahtar"]
    yol_y = os.path.join(_BKS_DIZIN, "gorsel", "yanit_cemal_kor.txt")
    if not (os.path.isfile(yol_a) and os.path.isfile(yol_y)):
        return {"durum": "anahtar ya da yanıt dosyası yok; atlandı"}
    with open(yol_a, encoding="utf-8") as f:
        A = json.load(f)["kor"]
    tik = set()
    with open(yol_y, encoding="utf-8") as f:
        for s in f:
            p = [x.strip() for x in s.split("|")]
            if len(p) >= 2 and p[0].isdigit() and p[1].isdigit() and int(p[1]) >= 4:
                tik.add(int(p[0]))
    X = R.drop_duplicates("olay_id").set_index("olay_id")
    sat = []
    for k, v in A.items():
        r = X.loc[v["olay_id"]]
        sat.append((int(k) in tik, bks_konum(C, int(r["j"]), int(r["t_i"]), BKS_AYAR["pencere"]) > 0, v["sinif"] == "BK"))
    S = pd.DataFrame(sat, columns=["tik", "ust", "BK"])

    def _h(m: pd.Series) -> Dict[str, int]:
        return {"n": int(m.sum()), "BK": int(S[m]["BK"].sum())}
    return {"n": int(len(S)), "ust": _h(S["ust"]), "alt": _h(~S["ust"]), "tik_ust": _h(S["tik"] & S["ust"]), "tik_alt": _h(S["tik"] & ~S["ust"]),
            "bos_ust": _h(~S["tik"] & S["ust"]), "bos_alt": _h(~S["tik"] & ~S["ust"])}


def bks_kos() -> Dict[str, Any]:
    K = BKS_AYAR["kesif"]
    try:
        R0 = pd.read_pickle(os.path.join(K, "olaylar.pkl"))
        C = np.load(os.path.join(K, "C.npy"))
    except Exception as e:  # veri repo dışında; yoksa açık hata
        _bks_log.error("keşif verisi okunamadı: %s", e)
        raise RuntimeError(f"keşif verisi okunamadı ({K}): {e}") from e
    R = R0[(R0["tur"] == "ruzgar") & (R0["bolum"] == "kesif")].copy()
    n_olay = int(len(R))
    R["k200"] = [bks_konum(C, int(j), int(t), BKS_AYAR["pencere"]) for j, t in zip(R["j"], R["t_i"])]
    n_yok = int(R["k200"].isna().sum())
    R = R[np.isfinite(R["k200"]) & np.isfinite(R["r60"])].copy()
    R["ust"] = R["k200"] > 0
    O = R[R["sg60"] >= BKS_AYAR["oynak_taban"]]
    cik: Dict[str, Any] = {
        "surum": BKS_AYAR["surum"], "tur": "BETİMSEL (ön kayıtsız, eş kontrolsüz, yalnız keşif; karar ölçümü değil)",
        "kural": "sinyal günü kapanışı > son 200 geçerli kapanışın ortalaması", "olay": n_olay, "sma200_hesaplanamayan": n_yok,
        "olculen": int(len(R)), "tum": _bks_ozet(R), "oynak": _bks_ozet(O),
        "oynak_K1_2016_22": _bks_ozet(O[O["hucre"] == "K1"]), "oynak_K2_2023_24": _bks_ozet(O[O["hucre"] == "K2"]),
        "oynak_fark": _bks_fark(O, BKS_AYAR["bootstrap"], BKS_AYAR["tohum"]),
        "kor48": _bks_kor48(R0[R0["tur"] == "ruzgar"], C),
    }
    yol = os.path.join(_BKS_DIZIN, "BK_SMA200_BILGI.json")
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(cik, f, ensure_ascii=False, indent=1)
    _bks_log.info("yazıldı: %s", yol)
    return cik


def _cakisma_kontrol_bks(_once=_CK_ONCE_BKS, _dosya="bk_sma200_bilgi.py"):
    g = globals()
    atla = ("_CK_ONCE_BKS", "_cakisma_kontrol_bks", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "annotations", "Any", "Dict", "List")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bks()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        print(json.dumps(bks_kos(), ensure_ascii=False, indent=1))
    except Exception as _e:
        _bks_log.error("%s", _e)
        sys.exit(1)
