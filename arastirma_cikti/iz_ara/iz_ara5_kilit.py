# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 4 — A AJANI: KİLİT SÜRESİ BİTİŞİ, 2. YÖNTEM (iş tanımı
arastirma_cikti/iz_ara/IZ_ARA5_IS_TANIMI_2026-12-09.md, ön kayıt 872d930; uygulama ayrıntıları
IZ_ARA5_KILIT_KONTROL.md U1 - U22, ölçümden önce yazıldı).

Önek `k5_`. Devir 3 G2 olay tanımı (iz_ara3_sec.g3_g2_kur) ve cetvel (iz_ara_cetvel.py 1.1) DEĞİŞTİRİLMEDEN
içe aktarılır. TEK DEĞİŞİKLİK: olay hissesi için en az geçerli bar 120 yerine 100 (karar günü t dahil);
L evreni dışındaki olay hissesinin kovası o günün L evreni kesim noktalarıyla atanır (olay kesim noktalarına
girmez). Eş havuzu cetvelin `_Havuz`'u (aynen).

  K1 (G2a)  KİLİT SÜRESİ BİTİŞİ 20  [kaçınma; 20 gün; anlamlı etki 3 puan]
  K2 (G2b)  KİLİT SÜRESİ BİTİŞİ 60  [kaçınma; 60 gün; anlamlı etki 5 puan]

SIRA (değişmez): kontrol kapısı -> olay (getirisiz) -> test (sentetik + kesme + YENİ YOL SINAMASI) ->
kalibrasyon --h 20 / --h 60 -> plasebo (PL1 2.000, PL2; FARK gizli) -> kos (BİR KEZ) -> dogrula.
Komutlar:  IA_SCR=<scratchpad>/iz_ara python -I iz_ara5_kilit.py olay | test | kalibrasyon --h 20 | plasebo | kos
Ham satırlar yalnız IA_SCR/t5a altına yazılır. Colab notu: kod değişirse çalışma zamanını yeniden başlatın.
"""
from __future__ import annotations

_CK_ONCE_K5 = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import glob
import gzip
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

os.environ.setdefault("IA_SCR", "/tmp/claude-0/s/332912054668/scratchpad/iz_ara")
k5_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
k5_REPO = os.path.abspath(os.path.join(k5_DIZIN, "..", ".."))
if k5_DIZIN not in sys.path:
    sys.path.insert(0, k5_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara3_sec as G3  # noqa: E402
import iz_ara2b as B2  # noqa: E402
import iz_ara2_t5 as T5  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
k5_SURUM = "iz_ara5_kilit 1.0 (2026-12-09; Devir 4 A ajanı)"
k5_SCR = os.path.join(C.IA_SCR, "t5a")
k5_KONTROL = os.path.join(k5_DIZIN, "IZ_ARA5_KILIT_KONTROL.md")
k5_SONUC = os.path.join(k5_DIZIN, "iz_ara5_kilit_sonuc.json")
k5_ESKI_G2 = os.path.join(C.IA_SCR, "t3b", "olay_tablo_G2.csv")
k5_ESIK = C.IA_ESIK_L
k5_MIN_BAR = 100                       # TEK DEĞİŞİKLİK (cetvel L evreni 120)
k5_B = 20000
k5_TOHUM = 1
k5_HARIC_GERI = C.IA_HARIC_GERI        # [t-59, t]
k5_MIN_N = 100
k5_PL1_TEKRAR = 2000
k5_PL1_TEKRAR_EK = 4000
k5_PL2_TEKRAR = 200
k5_PL2_UZAK = 120
k5_KAL_TEKRAR = 300
k5_KAL_ESIK = 0.05
k5_KAL_YAKALA_MIN = 0.50
k5_KAL_TOHUM = 202612095
k5_YENI_YOL_N = 500
k5_YENI_YOL_TOHUM = 7
k5_TOHUM_PL1, k5_TOHUM_PL2, k5_TOHUM_OLAS = 11, 22, 33
k5_YAS_GUN = 270
k5_KILIT = 180
k5_ONCE = 14
k5_EGRI = tuple(range(-10, 11))
k5_OLAS_UFUK = 250
k5_OLAS_SON_KARAR = pd.Timestamp("2025-08-31")
k5_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
k5_HUCRE = tuple(h[0] for h in C.IA_HUCRELER)
k5_HIP: Dict[str, Dict[str, Any]] = {
    "K1": {"ad": "KİLİT SÜRESİ BİTİŞİ, 20 gün (G2a, 2. yöntem)", "yon": "kacinma", "h": 20, "anlamli": 0.03,
           "kal_etki": 0.03},
    "K2": {"ad": "KİLİT SÜRESİ BİTİŞİ, 60 gün (G2b, 2. yöntem)", "yon": "kacinma", "h": 60, "anlamli": 0.05,
           "kal_etki": 0.05},
}
k5_KAL_ETKILER = (0.03, 0.05)

_log = logging.getLogger("iz_ara5_kilit")
if not _log.handlers:
    _hk5 = logging.StreamHandler(sys.stderr)
    _hk5.setFormatter(logging.Formatter("%(asctime)s k5 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hk5)
    _log.setLevel(logging.INFO)


class K5Hata(RuntimeError):
    """Devir 4 A ajanı ölçüm hatası (girdi / sıra / veri)."""


# ------------------------------------------------------------------ YARDIMCILAR
def _dosya_gunlugu() -> None:
    os.makedirs(k5_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(k5_SCR, "t5a.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s k5 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _jok(ad: str) -> Dict[str, Any]:
    yol = os.path.join(k5_SCR, ad)
    if not os.path.exists(yol):
        raise K5Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _pk_yaz(obj: Any, ad: str) -> None:
    os.makedirs(k5_SCR, exist_ok=True)
    yol = os.path.join(k5_SCR, ad); gec = yol + ".gecici"
    with open(gec, "wb") as f:
        pickle.dump(obj, f)
    os.replace(gec, yol)


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(k5_SCR, ad)
    if not os.path.exists(yol):
        raise K5Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, "rb") as f:
        return pickle.load(f)


def k5_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if k5_REPO not in sys.path:
        sys.path.insert(0, k5_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(k5_KONTROL)


def _panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, k5_ESIK)
    return P, K


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


def _mem_mb() -> float:
    try:
        with open("/proc/self/status") as f:
            for ln in f:
                if ln.startswith("VmRSS:"):
                    return int(ln.split()[1]) / 1024.0
    except Exception:
        pass
    return float("nan")


# ------------------------------------------------------------------ YENİ YOL: olay şartı ve kova (U3, U4)
def k5_olay_sart(P: Dict[str, Any], i: np.ndarray, j: np.ndarray, esik: float = k5_ESIK,
                 min_bar: int = k5_MIN_BAR) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Olay hissesi t günü: geçerli bar >= min_bar; DV20 >= eşik; OYN60, MOM60, AC sonlu (yalnız t'ye kadarki veri)."""
    i = np.asarray(i, np.int64); j = np.asarray(j, np.int64)
    with np.errstate(invalid="ignore"):
        bar = P["ngec"][i, j] >= min_bar
        dv = P["dv20"][i, j] >= esik
    om = np.isfinite(P["oyn60"][i, j]) & np.isfinite(P["mom60"][i, j]) & np.isfinite(P["ACf"][i, j])
    return bar, np.asarray(dv, bool), om


def _dilim(sirali: np.ndarray, x: np.ndarray, k: int) -> np.ndarray:
    """Kesim noktası dilimi: sıra = değeri x'ten KESİNLİKLE küçük L hissesi sayısı; cetvel formülü."""
    n = len(sirali)
    sira = np.searchsorted(sirali, x, side="left").astype(np.int64)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.floor(sira * k / np.maximum(n, 1)).astype(np.int16)
    q = np.minimum(q, k - 1).astype(np.int64)
    return np.where(np.isfinite(x) & (n > 0), q, -1)


def k5_kova(P: Dict[str, Any], K: Dict[str, np.ndarray], i: np.ndarray, j: np.ndarray
            ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Olay hücrelerinin kovaları (k1, k2, k3). L evrenindeyse cetvelin kovası (değişmez); değilse o günün L
    evreni kesim noktalarıyla (olay hissesi kesim noktalarına girmez). Tanımsız -> -1."""
    i = np.asarray(i, np.int64); j = np.asarray(j, np.int64)
    k1 = K["k1"][i, j].astype(np.int64); k2 = K["k2"][i, j].astype(np.int64); k3 = K["k3"][i, j].astype(np.int64)
    dis = ~K["ev"][i, j]
    for r in np.unique(i[dis]):
        m = K["ev"][r]
        idx = np.nonzero(dis & (i == r))[0]
        jj = j[idx]
        q = {}
        for ad, kk in (("oyn60", 5), ("mom60", 3), ("dv20", 2)):
            s = np.sort(P[ad][r, m])
            q[ad] = _dilim(s, P[ad][r, jj], kk)
        ok = (q["oyn60"] >= 0) & (q["mom60"] >= 0) & (q["dv20"] >= 0)
        k1[idx] = np.where(ok, q["oyn60"], -1)
        k2[idx] = np.where(ok, q["oyn60"] * 3 + q["mom60"], -1)
        k3[idx] = np.where(ok, q["oyn60"] * 6 + q["mom60"] * 2 + q["dv20"], -1)
    return k1, k2, k3


def k5_cekirdek(P, K, olaylar: pd.DataFrame, i: np.ndarray, j: np.ndarray, e: np.ndarray,
                haric: Optional[pd.DataFrame], geri: int, ileri: int, kova: str, min_es: int,
                sira: bool, ek_getiri: float, kesik: pd.Timestamp, say: Dict[str, int],
                sicrama: str = "yukari", min_bar: int = k5_MIN_BAR, esik: float = k5_ESIK) -> pd.DataFrame:
    """cetvel `_cekirdek` kopyası; YALNIZ (a) evren denetimi olay şartıyla (U3) ve (b) L dışı olay hücresine
    kesim noktası kovası (U4). Eş havuzu cetvelin `_Havuz`'u (değişmez)."""
    T = len(P["tarih"])
    son_satir = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    n0 = len(i)
    tut = np.ones(n0, bool)

    def at(maske, ad):
        nonlocal tut
        say[ad] = int((tut & maske).sum()); tut &= ~maske

    at((j < 0) | (i < 0), "eslesmedi")
    at(e > son_satir, "kesik_asan")
    at((i + 1 >= T) | (e < i + 1), "pencere_hatali")
    ii = np.where(tut, i, 0); jj = np.where(tut, j, 0)
    bar, dv, om = k5_olay_sart(P, ii, jj, esik, min_bar)
    at(~bar, "bar_az_100")
    at(~dv, "dv20_alti")
    at(~om, "oyn_mom_yok")
    say["evren_disi"] = say["bar_az_100"] + say["dv20_alti"] + say["oyn_mom_yok"]
    at(~P["gec"][np.minimum(ii + 1, T - 1), jj], "giris_gecersiz")
    if haric is None:
        hi_, hj_ = i[(i >= 0) & (j >= 0)], j[(i >= 0) & (j >= 0)]
    else:
        hi_, hj_, _ = C._satir_esle(P, haric)
        ok = (hi_ >= 0) & (hj_ >= 0); hi_, hj_ = hi_[ok], hj_[ok]
    idx = np.nonzero(tut)[0]
    if len(idx) == 0:
        out = pd.DataFrame(columns=C.IA_SUTUNLAR)
        out.attrs["sayim"] = say
        return out
    ci = i[idx]; ce = e[idx]; cj = j[idx]
    # (b) L dışı olay hücreleri: kopya kova matrisleri (ev DEĞİŞMEZ: olay hissesi havuza girmez)
    dis = ~K["ev"][ci, cj]
    say["l_disi_olay"] = int(dis.sum())
    if dis.any():
        k1, k2, k3 = k5_kova(P, K, ci[dis], cj[dis])
        Kx = dict(K)
        Kx["k1"] = K["k1"].copy(); Kx["k2"] = K["k2"].copy(); Kx["k3"] = K["k3"].copy()
        Kx["k1"][ci[dis], cj[dis]] = k1; Kx["k2"][ci[dis], cj[dis]] = k2; Kx["k3"][ci[dis], cj[dis]] = k3
    else:
        Kx = K
    cift = np.unique(np.stack([ci, ce], 1), axis=0)
    sic = C.ia_sicrama_cs(P, sicrama)
    H = C._Havuz(P, Kx, cift[:, 0], cift[:, 1], hi_, hj_, geri, ileri, sic)
    pos = np.searchsorted(cift[:, 0] * (T + 1) + cift[:, 1], ci * (T + 1) + ce)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = P["ACf"][ce, cj] / P["AO"][ci + 1, cj] - 1.0
    gecr = np.isfinite(r)
    say["r_yok"] = int((~gecr).sum())
    if sic is not None:
        sicr = gecr & ((sic[ce, cj] - sic[ci, cj]) > 0)
        say["sicrama_atilan"] = int(sicr.sum()); gecr &= ~sicr
    r = r + ek_getiri
    duzeyler = (3, 2, 1) if kova == "tam" else (1,)
    es_ort, es_n, duz, kendi = H.es(pos, cj, r, duzeyler, min_es)
    gec2 = gecr & (duz > 0)
    say["es_yetersiz"] = int((gecr & (duz == 0)).sum())
    if kova == "tam":
        say["kova_lik_dustu"] = int((gec2 & (duz == 2)).sum()); say["kova_mom_dustu"] = int((gec2 & (duz == 1)).sum())
    k = np.nonzero(gec2)[0]
    out = olaylar.iloc[idx[k]].copy().reset_index(drop=True)
    tar = P["tarih"]
    out["sembol"] = [P["sem"][x] for x in cj[k]]
    out["t"] = tar[ci[k]]
    out["giris_gunu"] = tar[ci[k] + 1]
    out["cikis_gunu"] = tar[ce[k]]
    out["giris"] = P["AO"][ci[k] + 1, cj[k]]
    out["r"] = r[k]
    out["es_ort"] = es_ort[k]
    out["es_n"] = es_n[k]
    out["fark"] = out["r"] - out["es_ort"]
    out["sira"] = H.sira(pos[k], cj[k], r[k], duz[k], kendi[k]) if sira else np.nan
    out["hucre"] = C._hucre(out["giris_gunu"])
    out["kova_duzey"] = np.array(["", "OYN", "OYNxMOM", "OYNxMOMxLIK"])[duz[k]]
    out["oyn_kova"] = Kx["k1"][ci[k], cj[k]]
    out["ay"] = pd.to_datetime(out["giris_gunu"]).dt.strftime("%Y-%m")
    cs = C.ia_sicrama_cs(P, "iki")
    out["sicrama"] = (cs[ce[k], cj[k]] - cs[ci[k], cj[k]]) > 0
    out["l_disi"] = dis[k]
    out["ngec_t"] = P["ngec"][ci[k], cj[k]]
    say["olculen"] = int(len(out)); say["girdi"] = int(n0)
    out.attrs["sayim"] = say
    cols = C.IA_SUTUNLAR + [c for c in out.columns if c not in C.IA_SUTUNLAR]
    del Kx, H
    return out[cols]


def k5_satirlar(olaylar: pd.DataFrame, h: int = 60, esik: float = k5_ESIK, kova: str = "tam",
                haric: Optional[pd.DataFrame] = None, haric_geri: int = k5_HARIC_GERI, haric_ileri: int = 0,
                min_es: int = C.IA_MIN_ES, sira: bool = True, kesik: pd.Timestamp = C.IA_KESIK,
                P: Optional[Dict[str, Any]] = None, ek_getiri: float = 0.0, sicrama: Optional[str] = None,
                e_satir: Optional[np.ndarray] = None, min_bar: int = k5_MIN_BAR) -> pd.DataFrame:
    """`C.ia_satirlar` ile aynı arayüz; olay şartı U3 (100 bar), L dışı olay kovası U4. e_satir verilirse
    çıkış satırı (olay başına; B eğrisi için) h yerine kullanılır."""
    P = P or C.ia_panel_yukle()
    K = C.ia_kova(P, esik)
    C._girdi_denetle(olaylar, ["sembol", "t"])
    i, j, say = C._satir_esle(P, olaylar, "t")
    if e_satir is None:
        e = np.where(i >= 0, i + int(h), -1)
    else:
        e = np.where(i >= 0, np.asarray(e_satir, np.int64), -1)
    return k5_cekirdek(P, K, olaylar, i, j, e, haric, haric_geri, haric_ileri, kova, min_es, sira, ek_getiri,
                       kesik, say, sicrama or C.IA_SICRAMA_MOD, min_bar, esik)


def k5_satir(olay: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], h: int, sira: bool = True,
             ek: float = 0.0, e_satir: Optional[np.ndarray] = None) -> pd.DataFrame:
    s = k5_satirlar(olay, h=h, esik=k5_ESIK, haric=haric, haric_geri=k5_HARIC_GERI, P=P, sira=sira,
                    ek_getiri=ek, e_satir=e_satir)
    return B2.b2_sirala(s)


def k5_es_adaylari(sembol: str, t: Any, haric: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray]
                   ) -> Dict[str, Any]:
    """Kesme testi için: t günü YALNIZ t'ye kadarki bilgiyle olay şartı, kova ve üç düzey eş aday listesi."""
    i, j, _ = C._satir_esle(P, pd.DataFrame({"sembol": [sembol], "t": [t]}), "t")
    i, j = int(i[0]), int(j[0])
    if i < 0 or j < 0:
        return {"eslesmedi": True}
    bar, dv, om = k5_olay_sart(P, np.array([i]), np.array([j]))
    k1, k2, k3 = k5_kova(P, K, np.array([i]), np.array([j]))
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    ex = C._haric_matrisi(1, len(P["sem"]), np.array([i]), hi[m], hj[m], k5_HARIC_GERI, 0)[0]
    out = {"bar": bool(bar[0]), "dv": bool(dv[0]), "om": bool(om[0]), "k1": int(k1[0]), "k2": int(k2[0]),
           "k3": int(k3[0]), "l_evreni": bool(K["ev"][i, j])}
    for d, kd in ((3, k3[0]), (2, k2[0]), (1, k1[0])):
        kod = K[f"k{d}"][i]
        mm = K["ev"][i] & ~ex & (kod == kd) & (kd >= 0)
        mm[j] = False
        out[f"aday_k{d}"] = [P["sem"][x] for x in np.nonzero(mm)[0]]
    return out


def k5_olcmeye_hazir(O: pd.DataFrame, P: Dict[str, Any], h: int) -> np.ndarray:
    """Getiri okumadan: olay şartı (U3), t + h <= kesik satırı, giriş barı geçerli."""
    T = len(P["tarih"]); son = _son_satir(P)
    i = O["satir"].to_numpy(np.int64); j = O["j"].to_numpy(np.int64)
    ok = (i + h <= son) & (i + 1 < T)
    ii = np.where(ok, i, 0)
    bar, dv, om = k5_olay_sart(P, ii, j)
    return ok & bar & dv & om & P["gec"][np.minimum(ii + 1, T - 1), j]


def _elenme_getirisiz(O: pd.DataFrame, P: Dict[str, Any], h: int) -> Dict[str, int]:
    T = len(P["tarih"]); son = _son_satir(P)
    i = O["satir"].to_numpy(np.int64); j = O["j"].to_numpy(np.int64)
    kalan = np.ones(len(O), bool); d: Dict[str, int] = {"girdi": int(len(O))}

    def at(m, ad):
        nonlocal kalan
        d[ad] = int((kalan & m).sum()); kalan &= ~m

    at((i + h > son) | (i + 1 >= T), "kesik_asan")
    ii = np.where(kalan, i, 0)
    bar, dv, om = k5_olay_sart(P, ii, j)
    at(~bar, "bar_az_100"); at(~dv, "dv20_alti"); at(~om, "oyn_mom_yok")
    at(~P["gec"][np.minimum(ii + 1, T - 1), j], "giris_gecersiz")
    d["olcmeye_hazir"] = int(kalan.sum())
    hc = C._hucre(pd.Series(P["tarih"][np.minimum(i[kalan] + 1, T - 1)]))
    d["hucre"] = {ad: int((hc == ad).sum()) for ad in k5_HUCRE}
    return d


# ------------------------------------------------------------------ KOMUT: olay (getirisiz; U2, U9)
def k5_sec_424b4() -> pd.DataFrame:
    """sec_tum'un yalnız '424B4' satırları (bellek: G2 yalnız bu formu okur); sütun / dönüşüm g3_sec_oku ile aynı."""
    yol = os.path.join(G3.g3_VERI, "sec_tum.parquet")
    if not os.path.exists(yol):
        raise K5Hata(f"sec_tum.parquet yok: {yol}")
    S = pd.read_parquet(yol, columns=["sembol", "cik", "form", "filingDate", "kabul_ny", "karar_gunu", "items",
                                      "accession"], filters=[("form", "==", "424B4")])
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    return S


def k5_olay_kur(P: Dict[str, Any], S: Optional[pd.DataFrame] = None, sic: Optional[Dict[str, float]] = None
                ) -> Dict[str, Any]:
    S = k5_sec_424b4() if S is None else S
    sic = G3.g3_sirket_sic() if sic is None else sic
    return G3.g3_g2_kur(P, S, sic)


def _karsilastir_eski(G2: pd.DataFrame) -> Dict[str, Any]:
    if not os.path.exists(k5_ESKI_G2):
        raise K5Hata(f"Devir 3 tablosu yok: {k5_ESKI_G2}")
    E = pd.read_csv(k5_ESKI_G2)
    Y = G2.copy()
    for c in ("t", "filingDate", "ilk_bar", "kilit_bitis"):
        E[c] = pd.to_datetime(E[c]); Y[c] = pd.to_datetime(Y[c])
    cols = ["sembol", "t", "satir", "j", "filingDate", "ilk_bar", "kilit_bitis", "ngec_t", "cik", "accession"]
    E = E[cols].sort_values(["sembol"]).reset_index(drop=True)
    Y = Y[cols].sort_values(["sembol"]).reset_index(drop=True)
    esit = len(E) == len(Y)
    fark_sut = []
    if esit:
        for c in cols:
            a = E[c].astype(str).to_numpy(); b = Y[c].astype(str).to_numpy()
            if not np.array_equal(a, b):
                fark_sut.append(c)
        esit = not fark_sut
    return {"eski_n": int(len(E)), "yeni_n": int(len(Y)), "birebir": bool(esit), "farkli_sutun": fark_sut}


def _ham_fiyat(semboller: List[str]) -> Dict[str, pd.DataFrame]:
    with open(C.IA_FIYAT, "rb") as f:
        d = pickle.load(f)["veri"]
    out = {s: d[s].copy() for s in semboller if s in d}
    del d; gc.collect()
    return out


def k5_k10(G2: pd.DataFrame, P: Dict[str, Any], S: pd.DataFrame, seed: int = 5) -> List[Dict[str, Any]]:
    """U9: 3 olay ham sec_tum satırları + ham SEC JSON + ham fiyat DataFrame'inden bağımsız doğrulama."""
    rng = np.random.default_rng(seed)
    sec = rng.choice(len(G2), size=min(3, len(G2)), replace=False)
    X = G2.iloc[sec].reset_index(drop=True)
    ham = _ham_fiyat(X["sembol"].tolist())
    tak = P["tarih"]
    out = []
    for _, x in X.iterrows():
        s = x["sembol"]
        st = S[(S["sembol"] == s) & (S["form"] == "424B4")].sort_values("filingDate")
        hj = G3._ham_sec2(int(x["cik"]))
        hj4 = hj[hj["form"] == "424B4"].sort_values("filingDate")
        df = ham.get(s)
        gec = df[(df["Volume"] > 0) & (df["High"] > df["Low"])] if df is not None else None
        ilk_bar = gec.index.min() if gec is not None and len(gec) else None
        lim = pd.Timestamp(st["filingDate"].iloc[0]) + pd.Timedelta(days=k5_KILIT - k5_ONCE)
        onceki = tak[tak < lim]
        t_bag = onceki[-1]
        ngec_ham = int((gec.index <= t_bag).sum()) if gec is not None else None
        r = {"sembol": s, "cik": int(x["cik"]), "sec_tum_424b4_satir": int(len(st)),
             "sec_tum_ilk_424b4": str(pd.Timestamp(st["filingDate"].iloc[0]).date()),
             "sec_tum_ilk_accession": st["accession"].iloc[0],
             "ham_json_ilk_424b4": None if len(hj4) == 0 else hj4["filingDate"].iloc[0],
             "ham_json_ilk_accession": None if len(hj4) == 0 else hj4["accession"].iloc[0],
             "ham_fiyat_ilk_gecerli_bar": None if ilk_bar is None else str(pd.Timestamp(ilk_bar).date()),
             "fark_gun_ilk_bar_eksi_filing": None if ilk_bar is None else int(
                 (pd.Timestamp(ilk_bar) - pd.Timestamp(st["filingDate"].iloc[0])).days),
             "t_bagimsiz": str(pd.Timestamp(t_bag).date()), "t_tablo": str(pd.Timestamp(x["t"]).date()),
             "ngec_t_ham": ngec_ham, "ngec_t_tablo": int(x["ngec_t"])}
        r["esit"] = bool(r["sec_tum_ilk_424b4"] == str(pd.Timestamp(x["filingDate"]).date())
                         and r["ham_json_ilk_424b4"] == r["sec_tum_ilk_424b4"]
                         and r["ham_fiyat_ilk_gecerli_bar"] == str(pd.Timestamp(x["ilk_bar"]).date())
                         and r["t_bagimsiz"] == r["t_tablo"] and ngec_ham == int(x["ngec_t"])
                         and -5 <= r["fark_gun_ilk_bar_eksi_filing"] <= 10)
        out.append(r)
    del ham; gc.collect()
    return out


def k5_olay() -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    t0 = time.time()
    sha = B2.b2_panel_sha()
    P, K = _panel()
    S = k5_sec_424b4(); sic = G3.g3_sirket_sic()
    g2 = k5_olay_kur(P, S, sic)
    G2 = g2["G2"]
    kars = _karsilastir_eski(G2)
    if not kars["birebir"]:
        raise K5Hata(f"olay tablosu Devir 3 ile birebir değil: {kars}")
    oz: Dict[str, Any] = {"surum": k5_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "panel_sha256": sha,
                          "devir3_karsilastirma": kars, "sayim_g2": g2["sayim"], "hipotez": {}}
    for kod, h in k5_HIP.items():
        ok = k5_olcmeye_hazir(G2, P, h["h"])
        oz["hipotez"][kod] = {"olay": int(len(G2)), "elenme_getirisiz": _elenme_getirisiz(G2, P, h["h"]),
                              "olcmeye_hazir": int(ok.sum())}
    i = G2["satir"].to_numpy(np.int64); j = G2["j"].to_numpy(np.int64)
    bar, dv, om = k5_olay_sart(P, i, j)
    oz["olay_sarti_bilgi"] = {"bar_ge_100": int(bar.sum()), "dv20_ge_esik": int(dv.sum()), "oyn_mom_sonlu": int(om.sum()),
                              "ucu_birden": int((bar & dv & om).sum()),
                              "l_evreninde": int(K["ev"][i, j].sum())}
    k1, k2, k3 = k5_kova(P, K, i, j)
    oz["kova_dagilim_olay_sarti_saglayan"] = {"oyn": {str(a): int(b) for a, b in zip(*np.unique(
        k1[bar & dv & om], return_counts=True))}}
    oz["k10"] = k5_k10(G2, P, S)
    oz["k10_esit"] = f"{sum(1 for x in oz['k10'] if x['esit'])} / {len(oz['k10'])}"
    _pk_yaz(g2, "olay_tablosu.pkl")
    G2.to_csv(os.path.join(k5_SCR, "olay_tablo_K.csv"), index=False)
    oz["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(oz, os.path.join(k5_SCR, "olay_ozet.json"))
    _log.info("olay: 745 birebir %s; ölçmeye hazır K1 %d K2 %d; K10 %s", kars["birebir"],
              oz["hipotez"]["K1"]["olcmeye_hazir"], oz["hipotez"]["K2"]["olcmeye_hazir"], oz["k10_esit"])
    return oz


def _tablo() -> Dict[str, Any]:
    return _pk_oku("olay_tablosu.pkl")


def _olay_df(G2: pd.DataFrame) -> pd.DataFrame:
    return G2[["sembol", "t"]].copy()


# ------------------------------------------------------------------ TEST: YENİ YOL SINAMASI (U6)
k5_YY_SUTUN = ["sembol", "t", "giris_gunu", "cikis_gunu", "kova_duzey", "oyn_kova", "es_n", "r", "es_ort", "fark",
               "sira"]


def k5_test_yeni_yol(P, K, haric: pd.DataFrame, n: int = k5_YENI_YOL_N, seed: int = k5_YENI_YOL_TOHUM
                     ) -> Dict[str, Any]:
    ol = C.ia_rastgele_olaylar(n, seed=seed, esik=k5_ESIK, h=60, P=P)
    R: Dict[str, Any] = {"rastgele_olay": int(len(ol)),
                         "ngec_t_min": int(P["ngec"][C._satir_esle(P, ol, "t")[0], ol["sembol"].map(P["j"])].min())}
    ok_hep = True
    for h in (20, 60):
        a = C.ia_satirlar(ol, h=h, esik=k5_ESIK, haric=haric, haric_geri=k5_HARIC_GERI, P=P, sira=True)
        b = k5_satirlar(ol, h=h, esik=k5_ESIK, haric=haric, haric_geri=k5_HARIC_GERI, P=P, sira=True)
        d: Dict[str, Any] = {"cetvel_n": int(len(a)), "yeni_n": int(len(b))}
        esit = len(a) == len(b)
        sut_fark = {}
        if esit:
            a = a.reset_index(drop=True); b = b.reset_index(drop=True)
            for c in k5_YY_SUTUN:
                x = a[c].to_numpy(); y = b[c].to_numpy()
                if x.dtype.kind in "fc" or y.dtype.kind in "fc":
                    xx = x.astype(float); yy = y.astype(float)
                    eq = (xx == yy) | (np.isnan(xx) & np.isnan(yy))
                    sut_fark[c] = {"fark_sayisi": int((~eq).sum()),
                                   "en_buyuk_mutlak_fark": float(np.nanmax(np.abs(xx - yy))) if len(xx) else 0.0}
                else:
                    eq = x.astype(str) == y.astype(str)
                    sut_fark[c] = {"fark_sayisi": int((~eq).sum())}
                esit &= bool(eq.all())
        sa, sb = a.attrs.get("sayim", {}), b.attrs.get("sayim", {})
        ortak = sorted(set(sa) & set(sb))
        sayim_esit = all(sa[k] == sb[k] for k in ortak)
        d.update({"sutun_fark": sut_fark, "sayim_cetvel": sa, "sayim_yeni": sb, "sayim_ortak_esit": bool(sayim_esit),
                  "birebir": bool(esit and sayim_esit), "l_disi_olay": int(sb.get("l_disi_olay", -1))})
        R[f"h{h}"] = d
        ok_hep &= bool(esit and sayim_esit)
    R["tam"] = bool(ok_hep)
    return R


def k5_test_kova_tutarlilik(P, K, n: int = 2000, seed: int = 71) -> Dict[str, Any]:
    """BİLGİ: L evrenindeki rastgele hisse-günlerde, kendisi çıkarılarak kesim noktası kovası ile cetvel kovası."""
    rng = np.random.default_rng(seed)
    ii, jj = np.nonzero(K["ev"])
    sec = rng.choice(len(ii), size=min(n, len(ii)), replace=False)
    esit = {"k1": 0, "k3": 0}
    for s in sec:
        r, c = int(ii[s]), int(jj[s])
        m = K["ev"][r].copy(); m[c] = False
        q = {}
        for ad, kk in (("oyn60", 5), ("mom60", 3), ("dv20", 2)):
            q[ad] = int(_dilim(np.sort(P[ad][r, m]), np.array([P[ad][r, c]]), kk)[0])
        k1 = q["oyn60"]; k3 = q["oyn60"] * 6 + q["mom60"] * 2 + q["dv20"]
        esit["k1"] += int(k1 == int(K["k1"][r, c])); esit["k3"] += int(k3 == int(K["k3"][r, c]))
    return {"n": int(len(sec)), "k1_uyum": esit["k1"] / len(sec), "k3_uyum": esit["k3"] / len(sec),
            "not": "bilgi; kendisi çıkarılınca sıra bir kayabilir (sınırdaki hisseler); karar değil"}


# ------------------------------------------------------------------ TEST: SENTETİK (U7)
def _yapay_panel(seed: int = 3) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range("2014-01-02", periods=420)
    veri: Dict[str, pd.DataFrame] = {}
    for k in range(200):
        lr = rng.normal(0, 0.005 + 0.03 * (k % 10) / 10.0, len(gun))
        c = 20.0 * np.exp(np.cumsum(lr))
        o = c * np.exp(rng.normal(0, 0.003, len(gun)))
        veri[f"S{k:03d}"] = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.01, "Low": np.minimum(o, c) * 0.99,
                                          "Close": c, "Adj Close": c,
                                          "Volume": rng.integers(60_000, 400_000, len(gun)).astype(float)}, index=gun)
    t = 380
    bilgi = {"t": t, "gun": gun}

    def ipo(ad, bas, hacim=200_000.0, sicrama_gun=None):
        g = gun[bas:]
        lr = rng.normal(0.0, 0.02, len(g))
        c = 15.0 * np.exp(np.cumsum(lr))
        if sicrama_gun is not None:
            c[sicrama_gun - bas:] *= 4.0
        o = c * 1.001
        veri[ad] = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.02, "Low": np.minimum(o, c) * 0.98,
                                 "Close": c, "Adj Close": c, "Volume": np.full(len(g), hacim)}, index=g)

    ipo("IPO100", t - 99)                       # t'de 100 geçerli bar -> ölçülür (L dışı)
    ipo("IPO099", t - 98)                       # 99 bar -> bar_az_100
    ipo("IPO130", t - 129)                      # 130 bar -> L evreni (cetvel kovası)
    ipo("IPODV", t - 104, hacim=1000.0)         # DV20 < 500 bin -> dv20_alti
    ipo("IPOX3", t - 104, sicrama_gun=t + 5)    # pencerede x4 -> sicrama_atilan
    P = C.ia_panel_kur(veri, ad="yapay_k5", kesik=None)
    return P, bilgi


def k5_test_sentetik() -> Dict[str, Any]:
    P, bilgi = _yapay_panel()
    K = C.ia_kova(P, k5_ESIK)
    t = bilgi["t"]; td = bilgi["gun"][t]; h = 20
    R: Dict[str, Any] = {}
    ol = pd.DataFrame({"sembol": ["IPO100", "IPO099", "IPO130", "IPODV", "IPOX3"], "t": [td] * 5})
    haric = ol.copy()
    s = k5_satirlar(ol, h=h, esik=k5_ESIK, haric=haric, P=P, sira=True)
    say = s.attrs["sayim"]
    R["sayim"] = say
    R["i_bar_sinirlari"] = bool(set(s["sembol"]) == {"IPO100", "IPO130"} and say["bar_az_100"] == 1
                                and say["dv20_alti"] == 1 and say["sicrama_atilan"] == 1)
    j100 = P["j"]["IPO100"]
    R["ngec_IPO100"] = int(P["ngec"][t, j100]); R["ngec_IPO099"] = int(P["ngec"][t, P["j"]["IPO099"]])
    R["IPO100_L_disi"] = bool(not K["ev"][t, j100]); R["IPO130_L_ici"] = bool(K["ev"][t, P["j"]["IPO130"]])
    # (ii) elle kesim noktası kovası (döngüyle sayım)
    m = K["ev"][t]
    elle = {}
    for ad, kk in (("oyn60", 5), ("mom60", 3), ("dv20", 2)):
        x = P[ad][t, j100]
        az = sum(1 for v in P[ad][t, m] if v < x)
        elle[ad] = min(int(np.floor(az * kk / int(m.sum()))), kk - 1)
    k1, k2, k3 = k5_kova(P, K, np.array([t]), np.array([j100]))
    R["ii_kova_elle"] = bool(int(k3[0]) == elle["oyn60"] * 6 + elle["mom60"] * 2 + elle["dv20"]
                             and int(k1[0]) == elle["oyn60"])
    R["kova_elle"] = elle
    # (iii) L dışı olay hissesi havuzda yok: L içi olayın eş adayları ve _Havuz maskesi
    ad130 = k5_es_adaylari("IPO130", td, haric.iloc[:0], P, K)
    iii = all("IPO100" not in ad130[f"aday_k{d}"] for d in (3, 2, 1))
    Hh = C._Havuz(P, K, np.array([t]), np.array([t + h]), np.zeros(0, np.int64), np.zeros(0, np.int64), 59, 0,
                  C.ia_sicrama_cs(P, "yukari"))
    iii &= not bool(Hh.maske[0, j100])
    R["iii_havuzda_yok"] = bool(iii)
    # (iv) r ve eş ortalaması elle
    x = s[s["sembol"] == "IPO100"].iloc[0]
    r_elle = P["ACf"][t + h, j100] / P["AO"][t + 1, j100] - 1.0
    hi = np.array([t] * 5); hj = np.array([P["j"][z] for z in ol["sembol"]])
    ex = C._haric_matrisi(1, len(P["sem"]), np.array([t]), hi, hj, 59, 0)[0]
    sic = C.ia_sicrama_cs(P, "yukari")
    with np.errstate(invalid="ignore", divide="ignore"):
        Rr = P["ACf"][t + h] / P["AO"][t + 1] - 1.0
    havuz = K["ev"][t] & P["gec"][t + 1] & np.isfinite(Rr) & ~ex & ((sic[t + h] - sic[t]) == 0)
    es_elle = None
    for kod, kk in ((k3[0], "k3"), (k2[0], "k2"), (k1[0], "k1")):
        mm = havuz & (K[kk][t] == kod)
        if mm.sum() >= C.IA_MIN_ES:
            es_elle = float(Rr[mm].mean()); break
    R["iv_r_es"] = bool(abs(x["r"] - r_elle) < 1e-12 and es_elle is not None and abs(x["es_ort"] - es_elle) < 1e-12)
    R["iv_ayrinti"] = {"r": float(x["r"]), "r_elle": float(r_elle), "es": float(x["es_ort"]), "es_elle": es_elle}
    # L içi olay: cetvel ile aynı
    a = C.ia_satirlar(ol[ol["sembol"] == "IPO130"], h=h, esik=k5_ESIK, haric=haric, P=P)
    b = s[s["sembol"] == "IPO130"]
    R["v_L_ici_cetvelle_ayni"] = bool(len(a) == 1 and abs(float(a["fark"].iloc[0]) - float(b["fark"].iloc[0])) == 0.0)
    R["gecti"] = bool(R["i_bar_sinirlari"] and R["ii_kova_elle"] and R["iii_havuzda_yok"] and R["iv_r_es"]
                      and R["v_L_ici_cetvelle_ayni"])
    return R


# ------------------------------------------------------------------ TEST: KESME (U8)
def _kume(df: pd.DataFrame, kt: pd.Timestamp) -> List[Tuple]:
    d = df[pd.to_datetime(df["t"]) <= kt]
    return sorted(zip(d["sembol"], pd.to_datetime(d["t"])))


def _bayrak_kova(G2: pd.DataFrame, P, K, kx: pd.Timestamp) -> List[Tuple]:
    d = G2[pd.to_datetime(G2["t"]) <= kx].sort_values(["sembol"]).reset_index(drop=True)
    if len(d) == 0:
        return []
    i, j, _ = C._satir_esle(P, d[["sembol", "t"]], "t")
    bar, dv, om = k5_olay_sart(P, i, j)
    k1, k2, k3 = k5_kova(P, K, i, j)
    ok = bar & dv & om
    return [(s, str(pd.Timestamp(t).date()), int(P["ngec"][a, b]), bool(x), bool(y), bool(z),
             int(q1) if o else -9, int(q2) if o else -9, int(q3) if o else -9)
            for s, t, a, b, x, y, z, q1, q2, q3, o in zip(d["sembol"], d["t"], i, j, bar, dv, om, k1, k2, k3, ok)]


def k5_test_kesme(kesimler=k5_KESIMLER, n_es: int = 30) -> Dict[str, Any]:
    P, K = _panel()
    S = k5_sec_424b4(); sic = G3.g3_sirket_sic()
    tam = k5_olay_kur(P, S, sic)["G2"]
    haric_tam = tam[["sembol", "t"]]
    rng = np.random.default_rng(12)
    tam_sonuc: Dict[str, Any] = {}
    for ks in kesimler:
        c = int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)
        kt = P["tarih"][c]; kx = P["tarih"][c - 1]
        bk = _bayrak_kova(tam, P, K, kx)
        uy = [x for x in bk if x[3] and x[4] and x[5]]
        sec = rng.choice(len(uy), size=min(n_es, len(uy)), replace=False) if uy else []
        es = {}
        for k in sec:
            s, t = uy[int(k)][0], uy[int(k)][1]
            es[(s, t)] = k5_es_adaylari(s, t, haric_tam, P, K)
        tam_sonuc[ks] = {"c": c, "kt": kt, "kx": kx, "olay": _kume(tam, kx), "bayrak": bk, "es": es}
    # kesimden SONRAKİ bildirimlerin karar günleri kaydırılınca (tam panelde) kesime kadarki olaylar aynı
    ks_kay = pd.Timestamp(kesimler[1])
    Sx = S.copy()
    sonra = (Sx["karar_gunu"] > ks_kay).to_numpy(bool)
    kay = pd.to_timedelta(rng.integers(-30, 31, int(sonra.sum())), unit="D")
    yeni = Sx.loc[sonra, "karar_gunu"] + kay
    Sx.loc[sonra, "karar_gunu"] = yeni.where(yeni > ks_kay, Sx.loc[sonra, "karar_gunu"])
    xx = k5_olay_kur(P, Sx, sic)["G2"]
    kay_esit = _kume(tam, ks_kay) == _kume(xx, ks_kay)
    kay_n = len(_kume(tam, ks_kay))
    del Sx, xx
    # belleği boşalt (U8)
    del P, K
    C._IA_BELLEK.clear(); gc.collect()
    _log.info("kesme: tam panel sonuçları hazır; bellek %.0f MB", _mem_mb())
    R: Dict[str, Any] = {}
    ok_hep = True
    for ks in kesimler:
        ts = tam_sonuc[ks]
        kt, kx = ts["kt"], ts["kx"]
        with open(C.IA_FIYAT, "rb") as f:
            d = pickle.load(f)["veri"]
        kesik = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        del d; gc.collect()
        Pk = C.ia_panel_kur(kesik, ad="kesme_k5", kesik=kt)
        del kesik; gc.collect()
        Kk = C.ia_kova(Pk, k5_ESIK)
        Sk = S[(S["karar_gunu"] <= kt) & (S["filingDate"] <= kt)]
        kk = k5_olay_kur(Pk, Sk, sic)["G2"]
        olay_esit = ts["olay"] == _kume(kk, kx)
        bk = _bayrak_kova(kk, Pk, Kk, kx)
        bayrak_esit = bk == ts["bayrak"]
        es_fark = 0
        for (s, t), a in ts["es"].items():
            b = k5_es_adaylari(s, t, kk[["sembol", "t"]], Pk, Kk)
            es_fark += int(a != b)
        r = {"kesim": str(kt.date()), "olay_tam": len(ts["olay"]), "olay_kesik": len(_kume(kk, kx)),
             "olay_esit": bool(olay_esit), "bayrak_kova_n": len(bk), "bayrak_kova_esit": bool(bayrak_esit),
             "l_disi_bayrak": int(sum(1 for x in bk if x[3] and x[4] and x[5])),
             "es_aday_olay": len(ts["es"]), "es_aday_fark": es_fark, "bellek_mb": round(_mem_mb())}
        ok_hep &= bool(olay_esit and bayrak_esit and es_fark == 0)
        R[r["kesim"]] = r
        _log.info("kesme %s: %s", r["kesim"], json.dumps(r, ensure_ascii=False))
        del Pk, Kk, kk
        C._IA_BELLEK.clear(); gc.collect()
    R["sonraki_kaydirma"] = {"kesim": str(ks_kay.date()), "kaydirilan_sec": int(sonra.sum()), "olay_kesime_kadar": kay_n,
                             "esit": bool(kay_esit)}
    R["gecti"] = bool(ok_hep and kay_esit)
    return R


def k5_test(parca: str = "hepsi") -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    tab = _tablo()
    R: Dict[str, Any] = {"surum": k5_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    onceki = {}
    yol = os.path.join(k5_SCR, "test.json")
    if os.path.exists(yol) and parca != "hepsi":
        onceki = json.load(open(yol, encoding="utf-8"))
    if parca in ("hepsi", "sentetik"):
        R["sentetik"] = k5_test_sentetik()
        _log.info("sentetik: %s", R["sentetik"]["gecti"])
    if parca in ("hepsi", "yeni_yol"):
        P, K = _panel()
        R["yeni_yol"] = k5_test_yeni_yol(P, K, tab["haric_G2"])
        R["kova_tutarlilik_bilgi"] = k5_test_kova_tutarlilik(P, K)
        _log.info("yeni yol: tam %s", R["yeni_yol"]["tam"])
        del P, K
    if parca in ("hepsi", "kesme"):
        R["kesme"] = k5_test_kesme()
        _log.info("kesme: %s", R["kesme"]["gecti"])
    for k in ("sentetik", "yeni_yol", "kova_tutarlilik_bilgi", "kesme"):
        if k not in R and k in onceki:
            R[k] = onceki[k]
    R["gecti"] = bool(R.get("sentetik", {}).get("gecti") and R.get("yeni_yol", {}).get("tam")
                      and R.get("kesme", {}).get("gecti"))
    _jyaz(R, yol)
    return R


# ------------------------------------------------------------------ KARAR (U11)
def k5_ist(s: pd.DataFrame, yon: str = "kacinma") -> Dict[str, Any]:
    return C.ia_karar_istatistigi(s, yon=yon, B=k5_B, seed=k5_TOHUM)


def k5_aday_sartlari(ist: Dict[str, Any], yon: str = "kacinma") -> Dict[str, bool]:
    """U11 ADAY şartlarının veri kısmı (PL1, yeni yol, kalibrasyon dışında)."""
    if not ist.get("n") or ist.get("ci_alt") is None:
        return {"aralik": False, "ters_hucre_yok": False, "medyan": False, "ilk10_haric": False}
    kac = yon == "kacinma"
    return {"aralik": bool(ist["ci_ust"] < 0) if kac else bool(ist["ci_alt"] > 0),
            "ters_hucre_yok": not ist.get("ters_hucre"),
            "medyan": bool(ist["fark_medyan"] < 0) if kac else bool(ist["fark_medyan"] > 0),
            "ilk10_haric": ist.get("ilk10_haric_isaret") == (-1 if kac else 1)}


def k5_karar(kod: str, ist: Dict[str, Any], pl1: Dict[str, Any], pl2: Dict[str, Any], kal: Dict[str, Any],
             yeni_yol_tam: bool) -> Dict[str, Any]:
    h = k5_HIP[kod]; anl = h["anlamli"]
    n = ist.get("n", 0) or 0
    sart = k5_aday_sartlari(ist)
    fo = ist.get("fark_ort") or 0.0
    pl2o = pl2.get("ort")
    yeni_ipo = bool(pl2o is not None and pl2o < 0 and abs(pl2o) > abs(fo) / 2)
    yak = kal.get("yakala", {}).get(str(h["kal_etki"]), {}).get("aday")
    sart.update({"pl1_temiz": bool(pl1.get("temiz")), "yeni_yol_tam": bool(yeni_yol_tam),
                 "kalibrasyon_yanlis_aday_le_5": bool(kal.get("yanlis_aday_kacinma", 1.0) <= k5_KAL_ESIK),
                 "kalibrasyon_yakalama_ge_50": bool(yak is not None and yak >= k5_KAL_YAKALA_MIN),
                 "pl2_yeni_halka_arz_etkisi": yeni_ipo})
    if n < k5_MIN_N or ist.get("ci_alt") is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {k5_MIN_N}"], "sartlar": sart}
    if not yeni_yol_tam:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["yeni yol sınaması tutmadı"], "sartlar": sart}
    if not sart["kalibrasyon_yanlis_aday_le_5"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["kalibrasyon yanlış ADAY > %5"], "sartlar": sart}
    if not sart["pl1_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["PL1 kusurlu"], "sartlar": sart}
    if all(sart[k] for k in ("aralik", "ters_hucre_yok", "medyan", "ilk10_haric")):
        if yeni_ipo:
            return {"karar": "EMARE", "neden": ["PL2 farkı olay farkının yarısından büyük: yeni halka arz etkisi"],
                    "sartlar": sart}
        return {"karar": "ADAY", "neden": [], "sartlar": sart}
    dusen = [k for k in ("aralik", "ters_hucre_yok", "medyan", "ilk10_haric") if not sart[k]]
    alt = ist["ci_alt"]
    if alt > -anl:
        if not sart["kalibrasyon_yakalama_ge_50"]:
            return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"alt uç {alt:.4f} > -{anl} ama kalibrasyon yakalama "
                                                     f"{yak} < 0,50"] + [f"düşen şart: {x}" for x in dusen],
                    "sartlar": sart}
        return {"karar": "TUTMADI", "neden": [f"alt uç {alt:.4f} > -{anl}"] + [f"düşen şart: {x}" for x in dusen],
                "sartlar": sart}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"alt uç {alt:.4f} <= -{anl} (aralık geniş ya da ADAY şartı düştü)"]
            + [f"düşen şart: {x}" for x in dusen], "sartlar": sart}


# ------------------------------------------------------------------ KOMUT: kalibrasyon (U15)
def _sahte_kume(gunler: np.ndarray, rng, P, K, CSo) -> pd.DataFrame:
    N = len(P["sem"])
    sat = []
    gu, cnt = np.unique(gunler, return_counts=True)
    for g, c in zip(gu, cnt):
        bos = B2._pencere(CSo, np.full(N, g), np.arange(N), 60) == 0
        uygun = np.nonzero(K["ev"][g] & P["gec"][g + 1] & bos)[0]
        if len(uygun) == 0:
            continue
        js = rng.choice(uygun, size=min(int(c), len(uygun)), replace=False)
        sat.extend((P["sem"][x], P["tarih"][g]) for x in js)
    return pd.DataFrame(sat, columns=["sembol", "t"])


def k5_kalibrasyon(h: int, tekrar: int = k5_KAL_TEKRAR) -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    if not _jok("test.json").get("gecti"):
        raise K5Hata("önce `test` komutu geçmeli (yeni yol + kesme + sentetik)")
    if h not in (20, 60):
        raise K5Hata("h 20 ya da 60")
    P, K = _panel(); tab = _tablo()
    G2 = tab["G2"]; haric = tab["haric_G2"]
    ok = k5_olcmeye_hazir(G2, P, h)
    gunler = G2["satir"].to_numpy(np.int64)[ok]
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    CSo = B2._cs_matris(len(P["tarih"]), len(P["sem"]), hi[m], hj[m])
    kay = {"yanlis_aday_kacinma": 0, "yanlis_aday_yukari": 0, "yanlis_aralik_kacinma": 0, "yanlis_aralik_yukari": 0,
           "ort_n": [], "ort_fark": [], "yakala": {str(d): {"aday": 0, "aralik": 0} for d in k5_KAL_ETKILER},
           "gecerli_tekrar": 0}
    t0 = time.time()
    for r in range(tekrar):
        rng = np.random.default_rng(k5_KAL_TOHUM + 1000 * h + r)
        ol = _sahte_kume(gunler, rng, P, K, CSo)
        s0 = k5_satir(ol, haric, P, h, sira=False)
        if len(s0) < 10:
            continue
        kay["gecerli_tekrar"] += 1
        kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
        for yon in ("kacinma", "yukari"):
            ist = k5_ist(s0, yon)
            sr = k5_aday_sartlari(ist, yon)
            if all(sr.values()):
                kay[f"yanlis_aday_{yon}"] += 1
            if sr["aralik"]:
                kay[f"yanlis_aralik_{yon}"] += 1
        for dlt in k5_KAL_ETKILER:
            s1 = k5_satir(ol, haric, P, h, sira=False, ek=-dlt)
            ist = k5_ist(s1, "kacinma")
            sr = k5_aday_sartlari(ist, "kacinma")
            if all(sr.values()):
                kay["yakala"][str(dlt)]["aday"] += 1
            if sr["aralik"]:
                kay["yakala"][str(dlt)]["aralik"] += 1
        if (r + 1) % 20 == 0:
            _log.info("kalibrasyon h%d: %d / %d (%.0f sn); yanlış ADAY kaçınma %d yukarı %d; yakala %s; %.0f MB", h,
                      r + 1, tekrar, time.time() - t0, kay["yanlis_aday_kacinma"], kay["yanlis_aday_yukari"],
                      {k: v["aday"] for k, v in kay["yakala"].items()}, _mem_mb())
    g = max(kay["gecerli_tekrar"], 1)
    R = {"h": h, "n_olay_gunu": int(len(gunler)), "tekrar": tekrar, "gecerli_tekrar": kay["gecerli_tekrar"],
         "olculen_n_ortanca": float(np.median(kay["ort_n"])) if kay["ort_n"] else None,
         "fark_ort_ortalama_puan": float(np.mean(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "fark_ort_sd_puan": float(np.std(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g, "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g,
         "yanlis_aralik_kacinma": kay["yanlis_aralik_kacinma"] / g,
         "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
         "yakala": {dd: {"aday": v["aday"] / g, "aralik": v["aralik"] / g} for dd, v in kay["yakala"].items()},
         "gomme": "cetvel ek_getiri ile r'ye -etki (FARK, medyan, hücreler, ilk 10 aynı işlevle yeniden)",
         "aday_tanimi": "U11 veri şartları: üst uç < 0, ters hücre yok, medyan < 0, ilk 10 hariç < 0",
         "sure_sn": round(time.time() - t0, 1), "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    _jyaz(R, os.path.join(k5_SCR, f"kalibrasyon_h{h}.json"))
    _log.info("kalibrasyon h%d: %s", h, json.dumps(C.ia_json_temiz(R), ensure_ascii=False))
    return R


# ------------------------------------------------------------------ PL2 (U13; aynı şirket, 120 bar SONRA, aynı hücre)
def k5_pl2(satirlar: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], uzak: int = k5_PL2_UZAK,
           tekrar: int = k5_PL2_TEKRAR, seed: int = k5_TOHUM_PL2, B: int = k5_B,
           kesik: pd.Timestamp = C.IA_KESIK) -> Dict[str, Any]:
    """iz_ara3_sec.g3_pl2 çekirdeği; yalnız uzaklık modu 'sonra' (öncesi yok)."""
    P, K, i, e, j, hi, hj = C._hazirla_pl(satirlar, k5_ESIK, haric, k5_HARIC_GERI, 0, P)
    T, N = len(P["tarih"]), len(P["sem"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    yakin = T5.t5_pl2_yakin(P["ngec"], hi, hj, "sonra", uzak)
    hs = G3._hucre_satir(P)
    hucre_olay = hs[np.minimum(i + 1, T - 1)]
    dl = e - i
    n = len(i)
    F = np.full((tekrar, n), np.nan)
    rng = np.random.default_rng(seed)
    gun_say = np.zeros(n, np.int64)
    for d in np.unique(dl):
        gun = np.arange(T)
        sinir = (gun + d <= son) & (gun + 1 < T)
        H = C._Havuz(P, K, gun[sinir], gun[sinir] + d, hi, hj, k5_HARIC_GERI, 0,
                     C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
        satir_idx = np.full(T, -1); satir_idx[gun[sinir]] = np.arange(sinir.sum())
        Rv = np.zeros((T, N), bool); Rv[gun[sinir]] = H.maske
        hucre_gun = hs[np.minimum(gun + 1, T - 1)]
        for hc in np.unique(hucre_olay[dl == d]):
            olay = np.nonzero((dl == d) & (hucre_olay == hc))[0]
            uyg = K["ev"] & ~yakin & sinir[:, None] & (hucre_gun == hc)[:, None]
            uyg[:-1] &= P["gec"][1:]
            uyg[-1] = False
            uyg &= Rv
            js_, ts_ = np.nonzero(uyg.T)
            cnt = np.bincount(js_, minlength=N); ofs = np.cumsum(cnt) - cnt
            jo = j[olay]; c = cnt[jo]
            gun_say[olay] = c
            for r in range(tekrar):
                u = rng.random(len(olay))
                sec = ofs[jo] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
                tt = ts_[np.where(c > 0, sec, 0)] if len(ts_) else np.zeros(len(olay), np.int64)
                p = satir_idx[tt]
                rr = H.R[p, jo]
                eo, en, du, _ = H.es(p, jo, rr, (3, 2, 1), C.IA_MIN_ES)
                f = rr - eo
                f[(c == 0) | (du == 0)] = np.nan
                F[r, olay] = f
            del uyg
        del H, Rv
    del yakin
    kid = C._kume_kimlik(satirlar["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, "kacinma", B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        say_ok = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(say_ok > 0, np.nansum(F, axis=0) / np.maximum(say_ok, 1), np.nan)
    gercek = satirlar["fark"].to_numpy(float)
    dd = gercek - pl2_olay
    ok = np.isfinite(dd)
    b = C._boot_ort(dd[ok], kid[ok], B, seed + 9) if ok.any() else np.full(B, np.nan)
    return {"ad": "PL2", "uzaklik_gecerli_bar": uzak, "mod": "sonra", "hucre_sarti": True, "tekrar": tekrar,
            "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None,
            "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))) if np.isfinite(F).any() else None,
            "gercek_eksi_pl2": float(dd[ok].mean()) if ok.any() else None,
            "alt": float(np.nanpercentile(b, 2.5)) if ok.any() else None,
            "ust": float(np.nanpercentile(b, 97.5)) if ok.any() else None,
            "p": C._p_iki(b) if ok.any() else None,
            "olay_pl2_yok": int((~np.isfinite(pl2_olay)).sum()), "olay_pl2_var": int(np.isfinite(pl2_olay).sum()),
            "aday_gun_ortanca": float(np.median(gun_say)) if n else None,
            "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"]}


# ------------------------------------------------------------------ KOMUT: plasebo (U12, U13; FARK gizli)
def k5_plasebo() -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    if not _jok("test.json").get("gecti"):
        raise K5Hata("önce `test` komutu geçmeli")
    KAL = {kod: _jok(f"kalibrasyon_h{h['h']}.json") for kod, h in k5_HIP.items()}
    P, K = _panel(); tab = _tablo()
    G2 = tab["G2"]; haric = tab["haric_G2"]
    R: Dict[str, Any] = {"surum": k5_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "kalibrasyon_yanlis_aday": {k: v["yanlis_aday_kacinma"] for k, v in KAL.items()}}
    for kod, h in k5_HIP.items():
        t0 = time.time()
        s = k5_satir(_olay_df(G2), haric, P, h["h"])
        tek = k5_PL1_TEKRAR
        pl1 = C.ia_pl1(s, yon="kacinma", esik=k5_ESIK, haric=haric, tekrar=tek, seed=k5_TOHUM_PL1, B=k5_B, P=P)
        se = pl1["yanlilik_sd"] / np.sqrt(tek)
        if se > 0.5 / 3:
            tek = k5_PL1_TEKRAR_EK
            pl1 = C.ia_pl1(s, yon="kacinma", esik=k5_ESIK, haric=haric, tekrar=tek, seed=k5_TOHUM_PL1, B=k5_B, P=P)
            se = pl1["yanlilik_sd"] / np.sqrt(tek)
        gc.collect()
        sg = s.copy(); sg["fark"] = np.nan                # gerçek FARK gizli
        pl2 = k5_pl2(sg, haric, P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
                  "hucre_n": {k: int(v) for k, v in s["hucre"].value_counts().items()},
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")},
                  "pl1_yanlilik_se": float(se),
                  "pl2_dagilim": {k: pl2.get(k) for k in ("ort", "pl2_tekrar_ort_sd", "pay_ayni_sirket",
                                                           "yanlilik_ayni_sirket", "aday_gun_ortanca", "tekrar",
                                                           "uzaklik_gecerli_bar", "mod", "olay_pl2_yok",
                                                           "olay_pl2_var")}}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.3f (se %.3f) temiz %s; PL2 ort %s; %.0f MB", kod,
                  time.time() - t0, len(s), pl1["pay"], pl1["yanlilik"], se, pl1["temiz"], pl2.get("ort"), _mem_mb())
        del s, sg, pl1, pl2; gc.collect()
    _jyaz(R, os.path.join(k5_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ BİLGİ yardımcıları (U14, U16, U17)
def _t_oncesi(P: Dict[str, Any], lim: pd.Series) -> np.ndarray:
    tk = P["tarih"].to_numpy("datetime64[ns]")
    return np.searchsorted(tk, lim.to_numpy("datetime64[ns]"), side="left") - 1


def k5_yas_olay(G2: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    lim = pd.to_datetime(G2["filingDate"]) + pd.Timedelta(days=k5_YAS_GUN - k5_ONCE)
    r = _t_oncesi(P, lim)
    ok = (r >= 0) & (r < len(P["tarih"]) - 1)
    Y = G2.loc[ok, ["sembol"]].copy()
    Y["t"] = P["tarih"][r[ok]]
    return Y.reset_index(drop=True)


def _sirket_kumeli(d: np.ndarray, B: int = k5_B, seed: int = k5_TOHUM) -> Dict[str, Any]:
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return {"n": 0}
    kid = np.arange(len(d))
    b = C._boot_ort(d, kid, B, seed)
    return {"n": int(len(d)), "ort": float(d.mean()), "medyan": float(np.median(d)),
            "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b)}


def k5_olasilik(O: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray],
                ufuk: int = k5_OLAS_UFUK, B: int = k5_B, seed: int = k5_TOHUM_OLAS) -> Dict[str, Any]:
    """`C.ia_olasilik` mantığı; olay şartı U3, olayın OYN beşte biri U4 kesim noktalarıyla."""
    i, j, _ = C._satir_esle(P, O, "t")
    T = len(P["tarih"]); son = _son_satir(P)
    ok = (i >= 0) & (j >= 0) & (i + ufuk <= son)
    ii = np.where(ok, i, 0); jj = np.where(ok, j, 0)
    bar, dv, om = k5_olay_sart(P, ii, jj)
    ok &= bar & dv & om & P["gec"][np.minimum(ii + 1, T - 1), jj]
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    ii = np.where(ok, i, 0); jj = np.where(ok, j, 0)
    sm = ok & ((sic[np.minimum(ii + ufuk, T - 1), jj] - sic[ii, jj]) > 0)
    sic_atilan = int(sm.sum()); ok &= ~sm
    i, j = i[ok], j[ok]
    k1o, _, _ = k5_kova(P, K, i, j)
    hi, hj, _ = C._satir_esle(P, haric, "t")
    m0 = (hi >= 0) & (hj >= 0); hi, hj = hi[m0], hj[m0]
    mx, mn = C._ileri_ekstrem(P, ufuk)
    gun, pos = np.unique(i, return_inverse=True)
    AO1 = P["AO"][gun + 1]
    with np.errstate(invalid="ignore"):
        Y = {"p100": mx[gun + 1] >= 2 * AO1, "p50": mn[gun + 1] <= 0.5 * AO1,
             "p100_son": P["ACf"][gun + ufuk] >= 2 * AO1, "p50_son": P["ACf"][gun + ufuk] <= 0.5 * AO1}
    excl = C._haric_matrisi(len(gun), len(P["sem"]), gun, hi, hj, k5_HARIC_GERI, 0)
    maske = K["ev"][gun] & P["gec"][gun + 1] & np.isfinite(mx[gun + 1]) & np.isfinite(AO1) & ~excl
    maske &= (sic[gun + ufuk] - sic[gun]) == 0
    kod = K["k1"][gun]
    satir = np.repeat(np.arange(len(gun)), maske.shape[1]).reshape(maske.shape)
    g = (satir * 5 + np.where(kod >= 0, kod, 0))[maske]
    Cn = np.bincount(g, minlength=len(gun) * 5).reshape(-1, 5)
    kk = k1o.astype(np.int64)
    kendi = maske[pos, j]
    out: Dict[str, Any] = {"ufuk": ufuk, "n": int(len(i)), "sicrama_atilan": sic_atilan}
    if len(i) == 0:
        return out
    kid = C._kume_kimlik(pd.Series(P["tarih"][i + 1]), "ay")
    W = C._boot_agirlik(int(kid.max()) + 1, B, seed)
    for ad, Ym in Y.items():
        hit = Ym[pos, j].astype(float)
        Sh = np.bincount(g, weights=Ym[maske].astype(float), minlength=len(gun) * 5).reshape(-1, 5)
        n_es = Cn[pos, kk] - kendi
        with np.errstate(invalid="ignore", divide="ignore"):
            pes = (Sh[pos, kk] - np.where(kendi, hit, 0)) / n_es
        v = np.isfinite(pes) & (n_es > 0)
        Kc = int(kid.max()) + 1
        so = np.bincount(kid[v], weights=hit[v], minlength=Kc); se = np.bincount(kid[v], weights=pes[v], minlength=Kc)
        with np.errstate(invalid="ignore", divide="ignore"):
            kb = (W @ so) / (W @ se)
        po, pe = float(hit[v].mean()), float(pes[v].mean())
        nm = {"p100": "kat100", "p50": "kat50", "p100_son": "kat100_son", "p50_son": "kat50_son"}[ad]
        out[f"{ad}_olay"] = po; out[f"{ad}_es"] = pe
        out[nm] = po / pe if pe > 0 else None
        out[nm + "_alt"] = float(np.nanpercentile(kb, 2.5)); out[nm + "_ust"] = float(np.nanpercentile(kb, 97.5))
        out[f"{ad}_n_gecerli"] = int(v.sum())
    return out


def _mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {}
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_medyan": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_medyan": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_medyan": float(s["es_n"].median())}


def _ist_ozet(ist: Dict[str, Any]) -> Dict[str, Any]:
    k = ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay", "ilk10_haric_ort",
         "ilk10_haric_isaret", "hucre_sayilari", "hucreler", "ters_hucre", "mutlak", "sicrama_olay", "sicrama_haric")
    return {x: ist.get(x) for x in k}


def _alt_ist(s: pd.DataFrame, m: np.ndarray) -> Dict[str, Any]:
    m = np.asarray(m, bool)
    if m.sum() < 10:
        return {"n": int(m.sum())}
    x = k5_ist(s[m].reset_index(drop=True))
    return {k: x.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "ilk10_haric_isaret")}


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ; U18)
def k5_kos(zorla: bool = False) -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    isaret = os.path.join(k5_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise K5Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    TEST = _jok("test.json")
    if not TEST.get("gecti"):
        raise K5Hata("test geçmedi")
    yeni_yol_tam = bool(TEST["yeni_yol"]["tam"])
    KAL = {kod: _jok(f"kalibrasyon_h{h['h']}.json") for kod, h in k5_HIP.items()}
    PL = _jok("plasebo.json")
    with open(isaret, "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " " + k5_SURUM + "\n")
    t0 = time.time()
    P, K = _panel(); tab = _tablo()
    G2 = tab["G2"]; haric = tab["haric_G2"]
    oz = _jok("olay_ozet.json")
    R: Dict[str, Any] = {"surum": k5_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "on_kayit": "IZ_ARA5_IS_TANIMI_2026-12-09.md (872d930) + IZ_ARA5_KILIT_KONTROL.md",
                         "panel_sha256": oz.get("panel_sha256"), "olay_sayisi": int(len(G2)),
                         "devir3_karsilastirma": oz.get("devir3_karsilastirma"), "k10": oz.get("k10"),
                         "test": {"yeni_yol_tam": yeni_yol_tam, "kesme_gecti": TEST["kesme"]["gecti"],
                                  "sentetik_gecti": TEST["sentetik"]["gecti"]},
                         "hipotez": []}
    kim = []
    satirlar: Dict[str, pd.DataFrame] = {}
    # (U16 a) B çevresi eğri: ufuktan bağımsız; bir kez
    tk = P["tarih"].to_numpy("datetime64[ns]")
    b_satir = np.searchsorted(tk, pd.to_datetime(G2["kilit_bitis"]).to_numpy("datetime64[ns]"), side="left")
    egri = {}
    for k in k5_EGRI:
        se = k5_satir(_olay_df(G2), haric, P, 0, sira=False, e_satir=b_satir + k)
        if len(se) < 10:
            egri[str(k)] = {"n": int(len(se))}; continue
        x = k5_ist(se)
        egri[str(k)] = {"n": x["n"], "fark_ort": x["fark_ort"], "ci_alt": x["ci_alt"], "ci_ust": x["ci_ust"],
                        "medyan": x["fark_medyan"]}
    R["b_cevresi_egri_giristen_b_artik"] = egri
    for kod, h in k5_HIP.items():
        hh = h["h"]
        s = k5_satir(_olay_df(G2), haric, P, hh)
        satirlar[kod] = s
        ist = k5_ist(s)
        pl1 = PL[kod]["pl1"]
        pl2 = k5_pl2(s, haric, P)
        pl2_ilk = PL[kod]["pl2_dagilim"]["ort"]
        pl2_ayni = bool(pl2_ilk is not None and pl2["ort"] is not None and abs(pl2_ilk - pl2["ort"]) < 1e-12)
        kar = k5_karar(kod, ist, pl1, pl2, KAL[kod], yeni_yol_tam)
        # BİLGİ
        bilgi: Dict[str, Any] = {}
        # (b) halka arzdan t'ye getiri
        ilk_satir = np.searchsorted(tk, pd.to_datetime(G2["ilk_bar"]).to_numpy("datetime64[ns]"), side="left")
        j = G2["j"].to_numpy(np.int64); i = G2["satir"].to_numpy(np.int64)
        with np.errstate(invalid="ignore", divide="ignore"):
            g_ipo = P["ACf"][i, j] / P["ACf"][ilk_satir, j] - 1.0
        gmap = dict(zip(G2["sembol"], g_ipo))
        gs = s["sembol"].map(gmap).to_numpy(float)
        bilgi["ipodan_t_getiri_arti"] = _alt_ist(s, gs > 0)
        bilgi["ipodan_t_getiri_eksi"] = _alt_ist(s, gs <= 0)
        bilgi["sicrama_haric"] = _alt_ist(s, ~s["sicrama"].astype(bool).to_numpy())
        # (d) elenme
        bilgi["elenme"] = s.attrs.get("sayim", {})
        bilgi["mutlak"] = _mutlak(s)
        # yaş plasebosu (U14)
        Y = k5_yas_olay(G2, P)
        hy = pd.concat([haric, Y[["sembol", "t"]]], ignore_index=True)
        sy = k5_satir(Y, hy, P, hh)
        yas_ist = k5_ist(sy)
        mm = s[["sembol", "fark"]].merge(sy[["sembol", "fark"]], on="sembol", suffixes=("", "_yas"))
        yas = {"yas_olay_n": int(len(sy)), "yas_fark_ort": yas_ist.get("fark_ort"), "yas_ci_alt": yas_ist.get("ci_alt"),
               "yas_ci_ust": yas_ist.get("ci_ust"), "yas_medyan": yas_ist.get("fark_medyan"),
               "gercek_eksi_yas_sirket_eslii": _sirket_kumeli((mm["fark"] - mm["fark_yas"]).to_numpy(float)),
               "yas_mutlak": _mutlak(sy)}
        H = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "h": hh, "anlamli": h["anlamli"],
             "n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"], "ci_ust": ist["ci_ust"],
             "p": ist["p"], "fark_medyan": ist["fark_medyan"], "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
             "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "ilk10_pay": ist.get("ilk10_pay"),
             "sira_ort": ist.get("sira_ort"), "hucreler": ist.get("hucreler"), "ters_hucre": ist.get("ters_hucre"),
             "ist": _ist_ozet(ist), "karar": kar, "pl1": pl1, "pl1_yanlilik_se": PL[kod].get("pl1_yanlilik_se"),
             "pl2": pl2, "pl2_plasebo_adimiyla_ayni": pl2_ayni,
             "kalibrasyon": KAL[kod], "yas_plasebosu": yas, "bilgi": bilgi,
             "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
             "l_disi_olay": int(s["l_disi"].sum()) if "l_disi" in s.columns else None}
        R["hipotez"].append(H)
        s.to_csv(os.path.join(k5_SCR, f"olay_{kod}.csv"), index=False)
        kim.append(pd.DataFrame({"hipotez": kod, "sembol": s["sembol"], "karar_gunu": pd.to_datetime(s["t"])}))
        _log.info("%s: n %d FARK %.4f [%.4f; %.4f] p %.4f medyan %.4f -> %s", kod, ist["n"], ist["fark_ort"],
                  ist["ci_alt"], ist["ci_ust"], ist["p"], ist["fark_medyan"], kar["karar"])
    pd.concat(kim, ignore_index=True).to_csv(os.path.join(k5_SCR, "kimlik_K.csv"), index=False)
    # olasılık tablosu (U17)
    Oo = G2[pd.to_datetime(G2["t"]) <= k5_OLAS_SON_KARAR][["sembol", "t"]]
    R["olasilik_250"] = k5_olasilik(Oo, haric, P, K)
    R["olasilik_250"]["karar_gunu_ust"] = str(k5_OLAS_SON_KARAR.date())
    R["olasilik_250"]["girdi_olay"] = int(len(Oo))
    R["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(R, k5_SONUC)
    _jyaz(R, os.path.join(k5_SCR, "kos_sonuc.json"))
    return R


# ------------------------------------------------------------------ KOMUT: dogrula (U21; bağımsız)
def k5_dogrula() -> Dict[str, Any]:
    k5_kapi(); _dosya_gunlugu()
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    J = json.load(open(k5_SONUC, encoding="utf-8"))
    ok = True
    sec_r = []
    for H in J["hipotez"]:
        d = pd.read_csv(os.path.join(k5_SCR, f"olay_{H['kod']}.csv"))
        f = (d["r"] - d["es_ort"]).to_numpy(float)
        y = pd.to_datetime(d["giris_gunu"]).dt.year
        h1 = f[(y >= 2013) & (y <= 2017)].mean() if ((y >= 2013) & (y <= 2017)).any() else float("nan")
        h3 = f[(y >= 2023)].mean() if (y >= 2023).any() else float("nan")
        a = {"n": len(d), "ort": float(f.mean()), "medyan": float(np.median(f)), "h2013_17": float(h1),
             "h2023_26": float(h3)}
        b = {"n": H["n"], "ort": H["fark_ort"], "medyan": H["fark_medyan"],
             "h2013_17": H["hucreler"]["2013-17"].get("fark_ort"), "h2023_26": H["hucreler"]["2023-26"].get("fark_ort")}
        esit = all(abs(float(a[k]) - float(b[k])) < 1e-9 for k in a if b[k] is not None)
        R[H["kod"]] = {"bagimsiz": a, "rapor": b, "esit": bool(esit)}
        ok &= esit
        rng = np.random.default_rng(91 + H["h"])
        for k in rng.choice(len(d), size=min(3, len(d)), replace=False):
            sec_r.append((H["kod"], d.iloc[int(k)]))
    ham = _ham_fiyat(sorted(set(x[1]["sembol"] for x in sec_r)))
    rr = []
    for kod, x in sec_r:
        df = ham[x["sembol"]]
        df = df[~df.index.duplicated(keep="last")]
        gi = pd.Timestamp(x["giris_gunu"]); ci = pd.Timestamp(x["cikis_gunu"])
        ao = df.loc[gi, "Open"] * df.loc[gi, "Adj Close"] / df.loc[gi, "Close"]
        ac = df["Adj Close"][df.index <= ci].dropna().iloc[-1]
        r = ac / ao - 1.0
        e = abs(r - x["r"]) < 1e-9
        rr.append({"kod": kod, "sembol": x["sembol"], "giris": str(gi.date()), "cikis": str(ci.date()), "r_ham": float(r),
                   "r_satir": float(x["r"]), "esit": bool(e)})
        ok &= bool(e)
    R["ham_fiyat_r"] = rr
    R["gecti"] = bool(ok)
    _jyaz(R, os.path.join(k5_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_k5(_once=_CK_ONCE_K5, _dosya="iz_ara5_kilit.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_K5", {})
    atla = ("_CK_ONCE_K5", "_CK_KAYIT_K5", "_cakisma_kontrol_k5", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "glob", "gzip", "np", "pd", "json", "time", "pickle", "logging", "argparse",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "C", "G3", "B2", "T5", "_log",
           "_dosya_gunlugu", "_jyaz", "_jok", "_pk_yaz", "_pk_oku", "_panel", "_son_satir", "_tablo", "_kume",
           "_mutlak", "_ist_ozet", "_alt_ist", "_ana", "_mem_mb", "_dilim", "_ham_fiyat")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_k5()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 4 A ajanı: kilit süresi bitişi, 2. yöntem (K1, K2)")
    ap.add_argument("komut", choices=["olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    ap.add_argument("--h", type=int, default=None, help="kalibrasyon ufku (20 / 60)")
    ap.add_argument("--parca", default="hepsi", choices=["hepsi", "sentetik", "yeni_yol", "kesme"])
    ap.add_argument("--tekrar", type=int, default=k5_KAL_TEKRAR)
    a = ap.parse_args(argv)
    try:
        if a.komut == "kalibrasyon":
            if a.h is None:
                raise K5Hata("--h gerekli")
            R = k5_kalibrasyon(a.h, a.tekrar)
        elif a.komut == "test":
            R = k5_test(a.parca)
        else:
            R = {"olay": k5_olay, "plasebo": k5_plasebo, "kos": k5_kos, "dogrula": k5_dogrula}[a.komut]()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut in ("test", "dogrula") and not R.get("gecti"):
            return 3
        return 0
    except (K5Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
