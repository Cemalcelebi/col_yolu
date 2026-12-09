# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 3 — B AJANI: SAHİPLİK / ARZ / BİLDİRİM (iş tanımı arastirma_cikti/iz_ara/IZ_ARA3_IS_TANIMI_2026-12-09.md,
ön kayıt d49cc26; ortak cetvel, KARAR, kalibrasyon, plasebo, olasılık tablosu ve portföy IZ_ARA2 / IZ_ARA2B bölüm 1).
Uygulama ayrıntıları ölçümden önce IZ_ARA3_SEC_KONTROL.md'de (U1 - U22).

Önek `g3_`. Cetvel (iz_ara_cetvel.py 1.1), iz_ara2b.py, iz_ara2_t6.py, iz_ara2_t5.py ve iz_ara_kacinma.py
DEĞİŞTİRİLMEDEN içe aktarılır.

  G1  YENİ PASİF BÜYÜK ORTAK   [yukarı;  60]  'SC 13G' / 'SCHEDULE 13G' (değişiklik değil); t'de LİK alt yarı;
                                             SIC 6000-6799 hariç; şirket-yılda > 15 ise o şirket-yıl dışarıda
  G2a KİLİT SÜRESİ BİTİŞİ 20   [kaçınma; 20]  ilk 424B4 = halka arz (panel ilk barı -5 .. +10 gün); t = (F+180-14)'ten
  G2b KİLİT SÜRESİ BİTİŞİ 60   [kaçınma; 60]  önceki son işlem günü
  G3  DENETÇİ DEĞİŞİKLİĞİ      [kaçınma; 60]  8-K items 4.01; şirket başına 250 geçerli barda bir
  G4  DEĞER DÜŞÜKLÜĞÜ          [yukarı;  60]  8-K items 2.06; şirket başına 250 geçerli barda bir; tavan EMARE

SIRA (değişmez): kontrol kapısı -> olay (getirisiz) -> test -> kalibrasyon -> plasebo -> kos (BİR KEZ) -> dogrula.
Komutlar:  python -I iz_ara3_sec.py olay | test | kalibrasyon --kod G1 | plasebo | kos | dogrula
Ortam: IA_SCR (= $SCR/iz_ara). Ham satırlar yalnız IA_SCR/t3b altına yazılır.
Colab notu: kod değişirse çalışma zamanını yeniden başlatın (exec önbelleği).
"""
from __future__ import annotations

_CK_ONCE_G3 = {k: id(v) for k, v in globals().items()}

import os
import sys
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

g3_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
g3_REPO = os.path.abspath(os.path.join(g3_DIZIN, "..", ".."))
if g3_DIZIN not in sys.path:
    sys.path.insert(0, g3_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara2_t6 as T6  # noqa: E402
import iz_ara2_t5 as T5  # noqa: E402
import iz_ara2b as B2  # noqa: E402
import iz_ara_kacinma as KC  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
g3_SURUM = "iz_ara3_sec 1.0 (2026-12-09; Devir 3 B ajanı)"
g3_SCR = os.path.join(C.IA_SCR, "t3b")
g3_VERI = os.path.join(C.IA_SCR, "veri2")
g3_KONTROL = os.path.join(g3_DIZIN, "IZ_ARA3_SEC_KONTROL.md")
g3_SONUC = os.path.join(g3_DIZIN, "iz_ara3_sec_sonuc.json")
g3_A_SONUC = os.path.join(g3_DIZIN, "iz_ara3_temel_sonuc.json")
g3_ESIK = C.IA_ESIK_L
g3_B = 20000
g3_TOHUM = 1
g3_TEKRAR = 200
g3_HARIC_GERI = C.IA_HARIC_GERI          # [t-59, t]
g3_MIN_N = 100
g3_G1_FORM = ("SC 13G", "SCHEDULE 13G")
g3_G1_YIL_MAX = 15
g3_G1_TEKIL = 60
g3_G1_ON_GUN = 10                        # bilgi: aynı 10 günde iki ve üstü
g3_G2_FORM = "424B4"
g3_G2_ESLE = (-5, 10)                    # panel ilk barı - filingDate (takvim günü)
g3_G2_KILIT = 180
g3_G2_ONCE = 14
g3_G2_SIC_BOS = 6770
g3_G34_FORM = "8-K"
g3_G34_TEKIL = 250
g3_G3_MADDE = "4.01"
g3_G4_MADDE = "2.06"
g3_SIC_ALT, g3_SIC_UST = 6000, 6799
g3_PL2_UZAK = 120
g3_DURUM_PEN = 250
g3_DURUM_BAS, g3_DURUM_SON = "2013-07", "2026-05"
g3_DURUM_MIN_BAR = 500
g3_KAL_N_MAX = 5000
g3_KAL_ETKI = (0.03, 0.05)
g3_KAL_ESIK = 0.05
g3_KAL_TOHUM = 202612090
g3_BH_Q = 0.10
g3_TOHUM_PL1, g3_TOHUM_PL2, g3_TOHUM_OLAS = 11, 22, 33
g3_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
g3_HUCRE = tuple(h[0] for h in C.IA_HUCRELER)
g3_HIP: Dict[str, Dict[str, Any]] = {
    "G1": {"ad": "YENİ PASİF BÜYÜK ORTAK (13G ilk bildirim, LİK alt yarı)", "yon": "yukari", "h": 60, "anlamli": 0.05,
           "tur": "G1", "no": 1},
    "G2a": {"ad": "KİLİT SÜRESİ BİTİŞİ (20 gün)", "yon": "kacinma", "h": 20, "anlamli": 0.03, "tur": "G2", "no": 2},
    "G2b": {"ad": "KİLİT SÜRESİ BİTİŞİ (60 gün)", "yon": "kacinma", "h": 60, "anlamli": 0.05, "tur": "G2", "no": 3},
    "G3": {"ad": "DENETÇİ DEĞİŞİKLİĞİ (8-K 4.01)", "yon": "kacinma", "h": 60, "anlamli": 0.05, "tur": "G3", "no": 4},
    "G4": {"ad": "DEĞER DÜŞÜKLÜĞÜ BİLDİRİMİ (8-K 2.06)", "yon": "yukari", "h": 60, "anlamli": 0.05, "tur": "G4", "no": 5,
           "tavan": "EMARE"},
}

_log = logging.getLogger("iz_ara3_sec")
if not _log.handlers:
    _hg3 = logging.StreamHandler(sys.stderr)
    _hg3.setFormatter(logging.Formatter("%(asctime)s g3 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hg3)
    _log.setLevel(logging.INFO)


class G3Hata(RuntimeError):
    """Devir 3 B ajanı ölçüm hatası (girdi / sıra / veri)."""


def _dosya_gunlugu() -> None:
    os.makedirs(g3_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(g3_SCR, "t3b.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s g3 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _jok(ad: str) -> Dict[str, Any]:
    yol = os.path.join(g3_SCR, ad)
    if not os.path.exists(yol):
        raise G3Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _pk_yaz(obj: Any, ad: str) -> None:
    os.makedirs(g3_SCR, exist_ok=True)
    yol = os.path.join(g3_SCR, ad); gec = yol + ".gecici"
    with open(gec, "wb") as f:
        pickle.dump(obj, f)
    os.replace(gec, yol)


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(g3_SCR, ad)
    if not os.path.exists(yol):
        raise G3Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, "rb") as f:
        return pickle.load(f)


# ------------------------------------------------------------------ KAPI / VERİ
def g3_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if g3_REPO not in sys.path:
        sys.path.insert(0, g3_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(g3_KONTROL)


def g3_sec_oku() -> pd.DataFrame:
    yol = os.path.join(g3_VERI, "sec_tum.parquet")
    if not os.path.exists(yol):
        raise G3Hata(f"sec_tum.parquet yok: {yol}")
    S = pd.read_parquet(yol, columns=["sembol", "cik", "form", "filingDate", "kabul_ny", "karar_gunu", "items",
                                      "accession"])
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    return S


def g3_sirket_sic() -> Dict[str, float]:
    yol = os.path.join(g3_VERI, "sirket.parquet")
    s = pd.read_parquet(yol, columns=["sembol", "cik", "sic"])
    if s["sembol"].nunique() != len(s):
        raise G3Hata("sirket.parquet: sembol tekil değil")
    return dict(zip(s["sembol"].astype(str), pd.to_numeric(s["sic"], errors="coerce").astype(float)))


def _panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, g3_ESIK)
    return P, K


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


def _madde_var(items: pd.Series, madde: str) -> np.ndarray:
    return np.array([madde in set(x.strip() for x in str(s).split(",")) for s in items], bool)


def _fin(sv: np.ndarray) -> np.ndarray:
    return (sv >= g3_SIC_ALT) & (sv <= g3_SIC_UST)


def _yerlestir(P: Dict[str, Any], X: pd.DataFrame, say: Dict[str, Any], on: str) -> pd.DataFrame:
    """karar_gunu dolu, panel takvim satırına TAM eşit (U3); satir / j sütunları."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    X = X[X["sembol"].isin(P["j"].keys())]
    dolu = X["karar_gunu"].notna().to_numpy(bool)
    say[on + "karar_gunu_bos"] = int((~dolu).sum())
    X = X[dolu]
    r, ok = B2._takvim_satir(tak, X["karar_gunu"].to_numpy("datetime64[ns]"), tam=True)
    say[on + "takvim_disi"] = int((~ok).sum())
    X = X[ok].copy()
    X["satir"] = r[ok]; X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
    # DÜZELTME (kesme testi, getiri okunmadan): t'de ya da önce hiç geçerli barı olmayan hissenin bildirimi
    # (fiyat verisi daha başlamamış) atılır; yoksa olay kümesi hissenin SONRADAN panele girmesine bağlı olur.
    fy = P["ngec"][X["satir"].to_numpy(np.int64), X["j"].to_numpy(np.int64)] > 0
    say[on + "fiyat_oncesi_dustu"] = int((~fy).sum())
    return X[fy]


def _gun_birlestir(X: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """Aynı (sembol, satır) birden çok bildirim -> tek gün (items birleşimi, bildirim sayısı)."""
    if len(X) == 0:
        return pd.DataFrame(columns=["sembol", "t", "satir", "j", "items", "accession", "adet", "cik"])
    X = X.sort_values(["j", "satir", "kabul_ny"], kind="mergesort")
    agg = X.groupby(["j", "satir"], sort=True).agg(
        sembol=("sembol", "first"), items=("items", lambda s: ",".join(sorted(set(
            m.strip() for x in s for m in str(x).split(",") if m.strip())))),
        accession=("accession", "first"), adet=("accession", "size"), cik=("cik", "first"))
    tum = agg.reset_index()
    tum["t"] = P["tarih"][tum["satir"].to_numpy(np.int64)]
    return tum[["sembol", "t", "satir", "j", "items", "accession", "adet", "cik"]]


def _tekil(D: pd.DataFrame, P: Dict[str, Any], ara: int) -> pd.DataFrame:
    if len(D) == 0:
        return D.copy()
    D = D.sort_values(["j", "satir"], kind="mergesort").reset_index(drop=True)
    tut = T6.t6_tekil(D["satir"].to_numpy(np.int64), D["j"].to_numpy(np.int64), P["ngec"], ara)
    return D[tut].reset_index(drop=True)


# ------------------------------------------------------------------ G1 (U7)
def g3_g1_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], S: pd.DataFrame, sic: Dict[str, float]) -> Dict[str, Any]:
    say: Dict[str, Any] = {}
    X = S[S["form"].isin(g3_G1_FORM).to_numpy(bool)].copy()
    say["form_satir"] = int(len(X))
    say["form_dagilim"] = {k: int(v) for k, v in X["form"].value_counts().items()}
    sv = X["sembol"].map(sic).astype(float).to_numpy()
    fin = _fin(sv)
    say["sic_finans_dustu"] = int(fin.sum()); say["sic_yok_kaldi"] = int(np.isnan(sv[~fin]).sum())
    X = X[~fin].copy()
    # şirket-yıl > 15 (U7 ii; NEDENSEL okuma: aynı takvim yılında karar günü <= t olan bildirimlerin sayısı)
    X["yil"] = X["filingDate"].dt.year
    X = X.sort_values(["sembol", "yil", "karar_gunu", "accession"], kind="mergesort", na_position="last")
    X["yil_sira"] = X.groupby(["sembol", "yil"]).cumcount() + 1
    # aynı karar gününde sırası farklı satırlar eşit sayılır: o günün sayısı = o güne kadar (dahil) satır sayısı
    X["yil_kum"] = X.groupby(["sembol", "yil", "karar_gunu"], dropna=False)["yil_sira"].transform("max")
    yil_top = X.groupby(["sembol", "yil"])["yil_sira"].transform("max")
    asim = (X["yil_kum"] > g3_G1_YIL_MAX).to_numpy(bool)
    asim_tam = (yil_top > g3_G1_YIL_MAX).to_numpy(bool)
    say["sirket_yil_asim_satir_nedensel"] = int(asim.sum())
    say["sirket_yil_asim_satir_tum_yil_bilgi"] = int(asim_tam.sum())
    say["sirket_yil_asim_sirket_yil"] = int(X.loc[asim_tam, ["sembol", "yil"]].drop_duplicates().shape[0])
    say["sirket_yil_asim_liste"] = sorted(f"{a} {b}" for a, b in X.loc[asim_tam, ["sembol", "yil"]]
                                          .drop_duplicates().itertuples(index=False))
    X_tamyil_dusen = X[asim_tam & ~asim][["sembol", "karar_gunu"]].copy()
    X = X[~asim]
    X = _yerlestir(P, X, say, "")
    say["yerlesen_satir"] = int(len(X))
    tum = _gun_birlestir(X, P)
    say["gun"] = int(len(tum))
    i = tum["satir"].to_numpy(np.int64); j = tum["j"].to_numpy(np.int64)
    ev = K["ev"][i, j] if len(tum) else np.zeros(0, bool)
    k3 = K["k3"][i, j].astype(np.int64) if len(tum) else np.zeros(0, np.int64)
    alt = ev & (k3 >= 0) & (k3 % 2 == 0)
    ust = ev & (k3 >= 0) & (k3 % 2 == 1)
    say["gun_evren_disi"] = int((~ev).sum()); say["gun_lik_alt"] = int(alt.sum()); say["gun_lik_ust"] = int(ust.sum())
    G1 = _tekil(tum[alt].reset_index(drop=True), P, g3_G1_TEKIL)
    G1u = _tekil(tum[ust].reset_index(drop=True), P, g3_G1_TEKIL)
    say["tekil_G1"] = int(len(G1)); say["tekil_lik_ust"] = int(len(G1u))
    # bilgi: aynı 10 günde iki ve üstü süzülmüş 13G bildirimi (satır)
    T, N = len(P["tarih"]), len(P["sem"])
    CSx = B2._cs_matris(T, N, X["satir"].to_numpy(np.int64), X["j"].to_numpy(np.int64))
    if len(G1):
        G1["on_gun_13g"] = B2._pencere(CSx, G1["satir"].to_numpy(np.int64), G1["j"].to_numpy(np.int64), g3_G1_ON_GUN)
        G1["subat"] = pd.to_datetime(G1["t"]).dt.month.to_numpy() == 2
        # bilgi: tüm-yıl okumasıyla (geleceğe bakan) düşecek olaylar
        dus = set(zip(X_tamyil_dusen["sembol"], pd.to_datetime(X_tamyil_dusen["karar_gunu"])))
        G1["tum_yil_okumasi_duser"] = [(a, pd.Timestamp(b)) in dus for a, b in zip(G1["sembol"], G1["t"])]
    return {"G1_tum": tum, "G1": G1, "G1_ust": G1u, "haric_G1": tum[["sembol", "t"]].copy(), "sayim": say,
            "g1_satir": X[["sembol", "j", "satir", "karar_gunu", "form", "cik", "accession"]].reset_index(drop=True)}


# ------------------------------------------------------------------ G2 (U8)
def g3_g2_kur(P: Dict[str, Any], S: pd.DataFrame, sic: Dict[str, float]) -> Dict[str, Any]:
    say: Dict[str, Any] = {}
    tak = P["tarih"]
    X = S[(S["form"] == g3_G2_FORM).to_numpy(bool) & S["sembol"].isin(P["j"].keys()).to_numpy(bool)]
    X = X.sort_values(["sembol", "filingDate", "accession"], kind="mergesort")
    ilk = X.groupby("sembol", sort=True).first().reset_index()
    say["ilk_424b4_sembol"] = int(len(ilk))
    gec = P["gec"]
    ilkbar = {}
    for s in ilk["sembol"]:
        g = np.flatnonzero(gec[:, P["j"][s]])
        ilkbar[s] = tak[g[0]] if len(g) else pd.NaT
    ilk["ilk_bar"] = pd.to_datetime(ilk["sembol"].map(ilkbar))
    d = (ilk["ilk_bar"] - ilk["filingDate"]).dt.days
    esl = (d >= g3_G2_ESLE[0]) & (d <= g3_G2_ESLE[1])
    say["panelde_gecerli_bar_yok"] = int(ilk["ilk_bar"].isna().sum())
    say["eslesmedi_ikincil_ya_da_eski"] = int((~esl).sum())
    ilk = ilk[esl.to_numpy(bool)].copy()
    sv = ilk["sembol"].map(sic).astype(float).to_numpy()
    bos = sv == g3_G2_SIC_BOS
    fin = _fin(sv)
    say["sic_6770_dustu"] = int(bos.sum()); say["sic_finans_dustu_6770_haric"] = int((fin & ~bos).sum())
    say["sic_yok_kaldi"] = int(np.isnan(sv[~fin]).sum())
    ilk = ilk[~fin].copy()
    lim = ilk["filingDate"] + pd.Timedelta(days=g3_G2_KILIT - g3_G2_ONCE)
    tk = tak.to_numpy("datetime64[ns]")
    r = np.searchsorted(tk, lim.to_numpy("datetime64[ns]"), side="left") - 1
    ok = (r >= 0) & (r < len(tk) - 1)                 # t'den sonra en az bir işlem günü (giriş) olmalı
    say["t_takvim_disi"] = int((~ok).sum())
    ilk = ilk[ok].copy(); ilk["satir"] = r[ok].astype(np.int64)
    ilk["j"] = ilk["sembol"].map(P["j"]).astype(np.int64)
    ilk["t"] = tak[ilk["satir"].to_numpy(np.int64)]
    ilk["kilit_bitis"] = ilk["filingDate"] + pd.Timedelta(days=g3_G2_KILIT)
    ilk["ngec_t"] = P["ngec"][ilk["satir"].to_numpy(np.int64), ilk["j"].to_numpy(np.int64)]
    G2 = ilk[["sembol", "t", "satir", "j", "filingDate", "ilk_bar", "kilit_bitis", "ngec_t", "cik", "accession"]] \
        .sort_values(["j", "satir"]).reset_index(drop=True)
    say["olay"] = int(len(G2))
    say["ngec_t_dagilim"] = {"min": int(G2["ngec_t"].min()) if len(G2) else None,
                             "medyan": float(G2["ngec_t"].median()) if len(G2) else None,
                             "max": int(G2["ngec_t"].max()) if len(G2) else None,
                             "ge_120": int((G2["ngec_t"] >= C.IA_MIN_GECERLI).sum()),
                             "ge_100": int((G2["ngec_t"] >= 100).sum())}
    return {"G2": G2, "haric_G2": G2[["sembol", "t"]].copy(), "sayim": say}


# ------------------------------------------------------------------ G3 / G4 (U9, U10)
def g3_8k_kur(P: Dict[str, Any], S: pd.DataFrame, sic: Dict[str, float], madde: str) -> Dict[str, Any]:
    say: Dict[str, Any] = {}
    X = S[(S["form"] == g3_G34_FORM).to_numpy(bool)]
    m = _madde_var(X["items"], madde)
    X = X[m].copy()
    say["satir"] = int(len(X))
    sv = X["sembol"].map(sic).astype(float).to_numpy()
    fin = _fin(sv)
    say["sic_finans_dustu"] = int(fin.sum()); say["sic_yok_kaldi"] = int(np.isnan(sv[~fin]).sum())
    X = X[~fin]
    X = _yerlestir(P, X, say, "")
    tum = _gun_birlestir(X, P)
    say["gun"] = int(len(tum))
    tek = _tekil(tum, P, g3_G34_TEKIL)
    say["tekil"] = int(len(tek))
    return {"tum": tum, "tekil": tek, "haric": tum[["sembol", "t"]].copy(), "sayim": say}


def g3_olay_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], S: pd.DataFrame, sic: Dict[str, float],
                B: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """Bütün olay tabloları (getiri okunmaz)."""
    g1 = g3_g1_kur(P, K, S, sic)
    g2 = g3_g2_kur(P, S, sic)
    g3 = g3_8k_kur(P, S, sic, g3_G3_MADDE)
    g4 = g3_8k_kur(P, S, sic, g3_G4_MADDE)
    tab: Dict[str, Any] = {"G1": g1["G1"], "G1_tum": g1["G1_tum"], "G1_ust": g1["G1_ust"], "haric_G1": g1["haric_G1"],
                           "g1_satir": g1["g1_satir"],
                           "G2": g2["G2"], "haric_G2": g2["haric_G2"],
                           "G3": g3["tekil"], "G3_tum": g3["tum"], "haric_G3": g3["haric"],
                           "G4": g4["tekil"], "G4_tum": g4["tum"], "haric_G4": g4["haric"],
                           "sayim": {"G1": g1["sayim"], "G2": g2["sayim"], "G3": g3["sayim"], "G4": g4["sayim"]}}
    # G3 bilgi bayrakları: aynı dosyada 4.02; son 250 satırda 8-K 4.02 / NT 10-K; Ç366 İŞARET (B gerekiyorsa)
    G3 = tab["G3"]
    if len(G3):
        T, N = len(P["tarih"]), len(P["sem"])
        Y = S[((S["form"] == "8-K").to_numpy(bool) & _madde_var(S["items"], "4.02"))
              | (S["form"] == "NT 10-K").to_numpy(bool)]
        sy: Dict[str, Any] = {}
        Y = _yerlestir(P, Y, sy, "")
        CSy = B2._cs_matris(T, N, Y["satir"].to_numpy(np.int64), Y["j"].to_numpy(np.int64))
        i = G3["satir"].to_numpy(np.int64); j = G3["j"].to_numpy(np.int64)
        G3["ayni_dosya_402"] = _madde_var(G3["items"], "4.02")
        G3["son250_402_nt10k"] = B2._pencere(CSy, i, j, 250) > 0
        G3["402_ya_da_nt"] = G3["ayni_dosya_402"] | G3["son250_402_nt10k"]
        if B is not None:
            ol = B2.b2_isaret_olaylar(P, B, S)
            ICS = B2.b2_isaret_cs(P, ol)
            fl = B2.b2_isaret_bayrak(ICS, i, j)
            G3["isaret_c366"] = fl["isaret"]; G3["tb"] = fl["tb"]; G3["gb"] = fl["gb"]
    G4 = tab["G4"]
    if len(G4):
        G4["madde_205"] = _madde_var(G4["items"], "2.05")
        G4["madde_202"] = _madde_var(G4["items"], "2.02")
    return tab


def g3_olcmeye_hazir(O: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray], h: int) -> np.ndarray:
    """Getiri okumadan ölçülebilirlik: L evreni (t), t + h <= kesik satırı, geçerli giriş barı."""
    if len(O) == 0:
        return np.zeros(0, bool)
    return B2.b2_olcmeye_hazir(O, P, K, h)


def _hucre_say(O: pd.DataFrame, P: Dict[str, Any], ok: np.ndarray) -> Dict[str, int]:
    T = len(P["tarih"])
    i = O["satir"].to_numpy(np.int64)[ok]
    hc = C._hucre(pd.Series(P["tarih"][np.minimum(i + 1, T - 1)]))
    return {ad: int((hc == ad).sum()) for ad in g3_HUCRE}


def g3_olay_tablosu(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    return tab[g3_HIP[kod]["tur"]]


def g3_haric(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    return tab["haric_" + g3_HIP[kod]["tur"]]


def g3_olay_listesi(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    O = g3_olay_tablosu(kod, tab)
    return O[[c for c in O.columns if c not in ("satir", "j")]].copy()


def g3_olculebilir_kodlar(oz: Dict[str, Any]) -> List[str]:
    return [k for k in g3_HIP if oz["hipotez"][k]["olcmeye_hazir"] >= g3_MIN_N]


# ------------------------------------------------------------------ K10 (U18): ham SEC JSON
def _ham_sec2(cik: int) -> pd.DataFrame:
    d = os.path.join(g3_VERI, "sec_ham")
    yollar = [os.path.join(d, f"CIK{int(cik):010d}.json.gz")] + sorted(
        glob.glob(os.path.join(d, f"CIK{int(cik):010d}-submissions-*.json.gz")))
    parca = []
    for y in yollar:
        if not os.path.exists(y):
            continue
        with gzip.open(y, "rt", encoding="utf-8") as f:
            J = json.load(f)
        R = J["filings"]["recent"] if "filings" in J else J
        n = len(R.get("accessionNumber", []))
        parca.append(pd.DataFrame({"form": R["form"], "filingDate": R["filingDate"],
                                   "acceptanceDateTime": R["acceptanceDateTime"], "accession": R["accessionNumber"],
                                   "items": R.get("items", [""] * n), "fileNumber": R.get("fileNumber", [""] * n)}))
    return pd.concat(parca, ignore_index=True) if parca else pd.DataFrame(
        columns=["form", "filingDate", "acceptanceDateTime", "accession", "items", "fileNumber"])


def _konu_numarasi(H: pd.DataFrame) -> Optional[str]:
    m = H["form"].astype(str).str.match(r"^(SC 13[DG]|SCHEDULE 13[DG])") & H["fileNumber"].astype(str).str.startswith("005-")
    if not m.any():
        return None
    return str(H.loc[m, "fileNumber"].value_counts().index[0])


def g3_konu_kuskusu(G1: pd.DataFrame) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Bilgi (U7): olayın ilk 13G'sinin fileNumber'ı sembolün en sık 005- numarasından farklıysa 'bildiren kuşkusu'."""
    kus = np.zeros(len(G1), bool); bulunamadi = 0
    for cik, idx in G1.groupby("cik").groups.items():
        H = _ham_sec2(int(cik))
        if len(H) == 0:
            bulunamadi += len(idx); continue
        kn = _konu_numarasi(H)
        fn = dict(zip(H["accession"], H["fileNumber"].astype(str)))
        for k in idx:
            a = G1.loc[k, "accession"]
            f = fn.get(a)
            if f is None or kn is None:
                bulunamadi += 1; continue
            kus[G1.index.get_loc(k)] = f != kn
    return kus, {"kuskulu": int(kus.sum()), "ham_bulunamadi": int(bulunamadi), "n": int(len(G1))}


def g3_k10(tab: Dict[str, Any], P: Dict[str, Any], seed: int = 10) -> List[Dict[str, Any]]:
    tak = P["tarih"].to_numpy("datetime64[ns]")
    rng = np.random.default_rng(seed)
    out: List[Dict[str, Any]] = []
    for kod, adet in (("G1", 6), ("G3", 3), ("G4", 3)):
        O = tab[kod]
        for k in rng.choice(len(O), size=min(adet, len(O)), replace=False):
            x = O.iloc[int(k)]
            H = _ham_sec2(int(x["cik"]))
            h = H[H["accession"] == x["accession"]]
            if len(h) == 0:
                out.append({"kod": kod, "sembol": x["sembol"], "t": str(pd.Timestamp(x["t"]).date()), "esit": False,
                            "neden": "ham satır yok"}); continue
            h = h.iloc[0]
            kg = T6._karar_gunu_bagimsiz(h["acceptanceDateTime"], tak)
            kn = _konu_numarasi(H) if kod == "G1" else None
            r = {"kod": kod, "sembol": x["sembol"], "t": str(pd.Timestamp(x["t"]).date()), "accession": x["accession"],
                 "ham_form": h["form"], "ham_filingDate": h["filingDate"], "ham_kabul": h["acceptanceDateTime"],
                 "ham_items": h["items"], "ham_fileNumber": h["fileNumber"],
                 "bagimsiz_karar_gunu": str(pd.Timestamp(kg).date()) if kg is not None else None}
            if kod == "G1":
                r["sembol_konu_numarasi"] = kn
                r["konu_mu"] = bool(kn is not None and h["fileNumber"] == kn)
                bicim = h["form"] in g3_G1_FORM
            elif kod == "G3":
                bicim = h["form"] == "8-K" and g3_G3_MADDE in [m.strip() for m in str(h["items"]).split(",")]
            else:
                bicim = h["form"] == "8-K" and g3_G4_MADDE in [m.strip() for m in str(h["items"]).split(",")]
            r["esit"] = bool(bicim and kg is not None and pd.Timestamp(kg) == pd.Timestamp(x["t"]))
            out.append(r)
    G2 = tab["G2"]
    for k in rng.choice(len(G2), size=min(3, len(G2)), replace=False):
        x = G2.iloc[int(k)]
        H = _ham_sec2(int(x["cik"]))
        h = H[H["form"] == "424B4"].sort_values("filingDate")
        ilk = h.iloc[0] if len(h) else None
        r = {"kod": "G2", "sembol": x["sembol"], "t": str(pd.Timestamp(x["t"]).date()),
             "ham_ilk_424b4": None if ilk is None else ilk["filingDate"],
             "tablo_filingDate": str(pd.Timestamp(x["filingDate"]).date()),
             "panel_ilk_bar": str(pd.Timestamp(x["ilk_bar"]).date()), "ngec_t": int(x["ngec_t"])}
        lim = pd.Timestamp(x["filingDate"]) + pd.Timedelta(days=g3_G2_KILIT - g3_G2_ONCE)
        tb = pd.Timestamp(tak[np.searchsorted(tak, np.datetime64(lim), side="left") - 1])
        r["t_bagimsiz"] = str(tb.date())
        r["esit"] = bool(ilk is not None and ilk["filingDate"] == r["tablo_filingDate"] and tb == pd.Timestamp(x["t"]))
        out.append(r)
    return out


# ------------------------------------------------------------------ KOMUT: olay (getirisiz)
def g3_olay() -> Dict[str, Any]:
    g3_kapi(); _dosya_gunlugu()
    t0 = time.time()
    sha = B2.b2_panel_sha()
    P, K = _panel()
    S = g3_sec_oku(); sic = g3_sirket_sic(); B = B2.b2_bolunme_oku()
    tab = g3_olay_kur(P, K, S, sic, B)
    oz: Dict[str, Any] = {"surum": g3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "panel_sha256": sha,
                          "sayim": tab["sayim"], "hipotez": {}}
    for kod, h in g3_HIP.items():
        O = g3_olay_tablosu(kod, tab)
        ok = g3_olcmeye_hazir(O, P, K, h["h"])
        oz["hipotez"][kod] = {"olay": int(len(O)), "sembol": int(O["sembol"].nunique()) if len(O) else 0,
                              "olcmeye_hazir": int(ok.sum()), "hucre": _hucre_say(O, P, ok) if len(O) else {},
                              "yil": {str(k): int(v) for k, v in pd.to_datetime(O["t"]).dt.year.value_counts()
                                      .sort_index().items()} if len(O) else {},
                              "ay_agirlik": {str(k): int(v) for k, v in pd.to_datetime(O.loc[ok, "t"])
                                             .dt.strftime("%Y-%m").value_counts().sort_index().items()} if len(O) else {}}
        if h["tur"] == "G2":
            T = len(P["tarih"]); son = _son_satir(P)
            i = O["satir"].to_numpy(np.int64); j = O["j"].to_numpy(np.int64)
            penc = (i + h["h"] <= son)
            oz["hipotez"][kod]["getirisiz_sayim"] = {
                "pencere_kesigi_asmayan": int(penc.sum()),
                "ngec_t_ge_120": int((O["ngec_t"] >= C.IA_MIN_GECERLI).sum()),
                "ngec_t_ge_100_bilgi": int((O["ngec_t"] >= 100).sum()),
                "dv20_ge_500bin_bilgi": int((P["dv20"][i, j] >= g3_ESIK).sum()),
                "giris_gecerli": int(P["gec"][np.minimum(i + 1, T - 1), j].sum())}
            if ok.sum() < g3_MIN_N:
                oz["hipotez"][kod]["karar"] = ("UYGULANAMADI (cetvelin L evreni 'en az 120 geçerli bar' şartı: "
                                               "t günü olay hissesinin geçerli bar sayısı en çok "
                                               f"{tab['sayim']['G2']['ngec_t_dagilim']['max']}; ölçülebilir olay "
                                               f"{int(ok.sum())} < {g3_MIN_N}); getiri okunmadı")
    G1 = tab["G1"]
    if len(G1):
        oz["hipotez"]["G1"]["bilgi_sayim"] = {"subat": int(G1["subat"].sum()), "subat_disi": int((~G1["subat"]).sum()),
                                              "on_gun_13g_ge2": int((G1["on_gun_13g"] >= 2).sum()),
                                              "tum_yil_okumasi_duser": int(G1["tum_yil_okumasi_duser"].sum())}
        _log.info("G1 konu kuşkusu: ham SEC JSON'ları okunuyor (%d CIK)", G1["cik"].nunique())
        kus, ks = g3_konu_kuskusu(G1)
        G1["konu_kuskusu"] = kus
        oz["hipotez"]["G1"]["konu_kuskusu"] = ks
    G3 = tab["G3"]
    if len(G3):
        oz["hipotez"]["G3"]["bilgi_sayim"] = {k: int(G3[k].sum()) for k in ("ayni_dosya_402", "son250_402_nt10k",
                                                                             "402_ya_da_nt", "isaret_c366", "tb", "gb")
                                              if k in G3.columns}
    G4 = tab["G4"]
    if len(G4):
        oz["hipotez"]["G4"]["bilgi_sayim"] = {"madde_205": int(G4["madde_205"].sum()),
                                              "madde_202": int(G4["madde_202"].sum())}
    oz["k10"] = g3_k10(tab, P)
    oz["k10_esit"] = f"{sum(1 for x in oz['k10'] if x.get('esit'))} / {len(oz['k10'])}"
    oz["k10_g1_konu"] = f"{sum(1 for x in oz['k10'] if x.get('konu_mu'))} / {sum(1 for x in oz['k10'] if x['kod'] == 'G1')}"
    _pk_yaz(tab, "olay_tablolari.pkl")
    for kod in ("G1", "G2", "G3", "G4"):
        tab[kod].to_csv(os.path.join(g3_SCR, f"olay_tablo_{kod}.csv"), index=False)
    oz["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(oz, os.path.join(g3_SCR, "olay_ozet.json"))
    _log.info("olay: %s; K10 %s; G1 konu %s", {k: (v["olay"], v["olcmeye_hazir"]) for k, v in oz["hipotez"].items()},
              oz["k10_esit"], oz["k10_g1_konu"])
    return oz


def _tablo() -> Dict[str, Any]:
    return _pk_oku("olay_tablolari.pkl")


# ------------------------------------------------------------------ ÖLÇÜM YARDIMCILARI
def g3_satir(olay: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], h: int, esik: float = g3_ESIK,
             sira: bool = True, ek: float = 0.0) -> pd.DataFrame:
    s = C.ia_satirlar(olay, h=h, esik=esik, haric=haric, haric_geri=g3_HARIC_GERI, P=P, sira=sira, ek_getiri=ek)
    return B2.b2_sirala(s)


def g3_ist(s: pd.DataFrame, yon: str) -> Dict[str, Any]:
    return C.ia_karar_istatistigi(s, yon=yon, B=g3_B, seed=g3_TOHUM)


def _ist_ozet(ist: Dict[str, Any], hucre: bool = False) -> Dict[str, Any]:
    k = ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay", "ilk10_haric_ort",
         "ilk10_haric_isaret", "hucre_sayilari", "ters_hucre", "mutlak") + (("hucreler",) if hucre else ())
    return {x: ist.get(x) for x in k}


def _alt_ist(s: pd.DataFrame, m: np.ndarray, yon: str) -> Dict[str, Any]:
    m = np.asarray(m, bool)
    if m.sum() < 10:
        return {"n": int(m.sum())}
    x = g3_ist(s[m].reset_index(drop=True), yon)
    return {k: x.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                  "ilk10_haric_isaret")}


def _mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {}
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_medyan": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_medyan": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_medyan": float(s["es_n"].median())}


def _hucre_satir(P: Dict[str, Any]) -> np.ndarray:
    """Her takvim satırının hücre numarası (0, 1, 2; kapsam dışı -1)."""
    y = P["tarih"].year.to_numpy()
    out = np.full(len(y), -1, np.int64)
    for k, (_, a, b) in enumerate(C.IA_HUCRELER):
        out[(y >= a) & (y <= b)] = k
    return out


# ------------------------------------------------------------------ PL2 (U12; aynı şirket, aynı hücre)
def g3_pl2(satirlar: pd.DataFrame, yon: str, haric: pd.DataFrame, uzak: int = g3_PL2_UZAK, esik: float = g3_ESIK,
           tekrar: int = g3_TEKRAR, seed: int = g3_TOHUM_PL2, P: Optional[Dict[str, Any]] = None, B: int = g3_B,
           kesik: pd.Timestamp = C.IA_KESIK, gun_dondur: bool = False) -> Dict[str, Any]:
    """t5_pl2 çekirdeği + hücre şartı: PL2 günü d'nin giriş satırı (d+1) olayın giriş hücresinde."""
    P, K, i, e, j, hi, hj = C._hazirla_pl(satirlar, esik, haric, g3_HARIC_GERI, 0, P)
    T, N = len(P["tarih"]), len(P["sem"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    yakin = T5.t5_pl2_yakin(P["ngec"], hi, hj, "iki", uzak)
    hs = _hucre_satir(P)
    hucre_olay = hs[np.minimum(i + 1, T - 1)]
    dl = e - i
    n = len(i)
    F = np.full((tekrar, n), np.nan)
    GUN = np.full((tekrar, n), -1, np.int64) if gun_dondur else None
    rng = np.random.default_rng(seed)
    gun_say = np.zeros(n, np.int64)
    for d in np.unique(dl):
        gun = np.arange(T)
        sinir = (gun + d <= son) & (gun + 1 < T)
        H = C._Havuz(P, K, gun[sinir], gun[sinir] + d, hi, hj, g3_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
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
                if GUN is not None:
                    GUN[r, olay] = np.where(c > 0, tt, -1)
            del uyg
        del H, Rv
    kid = C._kume_kimlik(satirlar["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, yon, B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        say_ok = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(say_ok > 0, np.nansum(F, axis=0) / np.maximum(say_ok, 1), np.nan)
    gercek = satirlar["fark"].to_numpy(float)
    dd = gercek - pl2_olay
    ok = np.isfinite(dd)
    b = C._boot_ort(dd[ok], kid[ok], B, seed + 9) if ok.any() else np.full(B, np.nan)
    out = {"ad": "PL2", "uzaklik_gecerli_bar": uzak, "hucre_sarti": True, "tekrar": tekrar,
           "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None,
           "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))) if np.isfinite(F).any() else None,
           "gercek_eksi_pl2": float(dd[ok].mean()) if ok.any() else None,
           "alt": float(np.nanpercentile(b, 2.5)) if ok.any() else None,
           "ust": float(np.nanpercentile(b, 97.5)) if ok.any() else None,
           "p": C._p_iki(b) if ok.any() else None,
           "olay_pl2_yok": int((~np.isfinite(pl2_olay)).sum()), "olay_pl2_var": int(np.isfinite(pl2_olay).sum()),
           "aday_gun_ortanca": float(np.median(gun_say)) if n else None,
           "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"]}
    if GUN is not None:
        out["GUN"] = GUN; out["hucre_olay"] = hucre_olay
    return out


# ------------------------------------------------------------------ DURUM TESTİ (U13; G3, G4 bilgi)
def g3_durum(P: Dict[str, Any], K: Dict[str, np.ndarray], haric: pd.DataFrame, sic: Dict[str, float],
             h: int = 60, satirlar: Optional[np.ndarray] = None) -> pd.DataFrame:
    """Her ayın ilk işlem günü: İŞARETLİ (son 250 satırda olay) hisse - aynı kovadaki İŞARETSİZ hisse ortalaması."""
    T, N = len(P["tarih"]), len(P["sem"])
    son = _son_satir(P)
    if satirlar is None:
        satirlar = KC.kc_karar_satirlari(P, g3_DURUM_BAS, g3_DURUM_SON, g3_DURUM_MIN_BAR)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    CS = B2._cs_matris(T, N, hi[m], hj[m])
    sv = np.array([sic.get(s, np.nan) for s in P["sem"]], float)
    fin = _fin(sv)
    sicr = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    par = []
    for t in satirlar:
        t = int(t)
        if t + h > son:
            continue
        with np.errstate(invalid="ignore", divide="ignore"):
            r = P["ACf"][t + h] / P["AO"][t + 1] - 1.0
        uyg = K["ev"][t] & P["gec"][t + 1] & np.isfinite(r) & ~fin & ((sicr[t + h] - sicr[t]) == 0)
        isr = (CS[t + 1] - CS[max(t - g3_DURUM_PEN + 1, 0)]) > 0
        sorgu = uyg & isr; havuz = uyg & ~isr
        if not sorgu.any():
            continue
        es, n_, du = KC.kc_k1(K["k3"][t], K["k2"][t], K["k1"][t], r, sorgu, havuz, C.IA_MIN_ES)
        q = np.nonzero(sorgu & np.isfinite(es))[0]
        par.append(pd.DataFrame({"ti": t, "j": q, "r": r[q], "es_ort": es[q], "es_n": n_[q], "duz": du[q]}))
    if not par:
        return pd.DataFrame(columns=["ti", "j", "r", "es_ort", "es_n", "duz", "fark", "sembol", "t", "giris_gunu",
                                     "ay", "hucre"])
    D = pd.concat(par, ignore_index=True)
    D["fark"] = D["r"] - D["es_ort"]
    D["sembol"] = np.array(P["sem"], dtype=object)[D["j"].to_numpy()]
    D["t"] = P["tarih"][D["ti"].to_numpy()]
    D["giris_gunu"] = P["tarih"][D["ti"].to_numpy() + 1]
    D["ay"] = pd.to_datetime(D["giris_gunu"]).dt.strftime("%Y-%m")
    D["hucre"] = C._hucre(D["giris_gunu"])
    return B2.b2_sirala(D)


def g3_durum_ist(D: pd.DataFrame, yon: str) -> Dict[str, Any]:
    if len(D) == 0:
        return {"n": 0}
    ist = g3_ist(D, yon)
    bs = KC.kc_boot(D["fark"].to_numpy(float), D["sembol"].to_numpy(), g3_B, g3_TOHUM)
    out = _ist_ozet(ist, hucre=True)
    out.update({"sirket": int(D["sembol"].nunique()), "ay": int(D["ay"].nunique()),
                "sirket_kume_alt": float(np.nanpercentile(bs, 2.5)), "sirket_kume_ust": float(np.nanpercentile(bs, 97.5)),
                "isaretli_r_ort": float(D["r"].mean()), "isaretli_r_medyan": float(D["r"].median()),
                "es_r_ort": float(D["es_ort"].mean())})
    return out


# ------------------------------------------------------------------ KOMUT: test
def _yapay_veri() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame, Dict[str, float], Dict[str, Any]]:
    """Bilinen cevaplı yapay panel (U19 a). Satır numaraları takvim satırıdır."""
    tarih = pd.bdate_range("2014-01-02", periods=1300)
    rng = np.random.default_rng(23)
    n = len(tarih)

    def seri(hacim: float, bas: int = 0) -> pd.DataFrame:
        lr = rng.normal(0, 0.01, n - bas)
        c = 20.0 * np.exp(np.cumsum(lr))
        o = np.r_[20.0, c[:-1]]
        hh = np.maximum(o, c) * 1.002; ll = np.minimum(o, c) * 0.998
        return pd.DataFrame({"Open": o, "High": hh, "Low": ll, "Close": c, "Adj Close": c,
                             "Volume": np.full(n - bas, hacim)}, index=tarih[bas:])
    veri: Dict[str, pd.DataFrame] = {}
    dusuk = ("AA", "AB", "AD", "AE", "AF", "AG", "AH")
    yuksek = ("AC", "GA", "GB", "GC", "GD", "GE", "GF")
    for s in dusuk:
        veri[s] = seri(100_000.0)
    for s in yuksek:
        veri[s] = seri(1_000_000.0)
    veri["AC"] = seri(3_000_000.0)                      # LİK üst yarı kesin (dolgulardan büyük)
    for k in range(100):                                # dolgu: eş kovaları için (LİK alt yarı = düşük hacimliler)
        veri[f"Z{k:02d}"] = seri(1_000_000.0)
    for s, b in (("IA", 400), ("IB", 400), ("IC", 400), ("ID", 400), ("IE", 400)):
        veri[s] = seri(1_000_000.0, b)
    sat = []
    sat.append(("AA", "SC 13G", 300, "", 0)); sat.append(("AB", "SC 13G/A", 300, "", 0))
    sat.append(("AC", "SC 13G", 300, "", 0)); sat.append(("AD", "SC 13G", 300, "", 0))
    for k in range(16):                                 # AE: 16 bildirim aynı yıl (satır 300..315; 2015)
        sat.append(("AE", "SC 13G", 300 + k, "", 0))
    sat.append(("AF", "SCHEDULE 13G", 300, "", 0)); sat.append(("AF", "SCHEDULE 13G", 360, "", 0))
    sat.append(("AF", "SCHEDULE 13G", 361, "", 0))
    sat.append(("AG", "SC 13G", 300, "", 1))            # 1 = karar günü takvim dışı (Cumartesi)
    sat.append(("AH", "SC 13G", 300, "", 0))
    sat.append(("GA", "8-K", 300, "4.01,9.01", 0)); sat.append(("GA", "8-K", 540, "4.01", 0))
    sat.append(("GA", "8-K", 551, "4.01", 0))
    sat.append(("GB", "8-K", 300, "14.01", 0)); sat.append(("GC", "8-K/A", 300, "4.01", 0))
    sat.append(("GD", "8-K", 300, "2.06", 0)); sat.append(("GE", "8-K", 300, "2.02, 2.06", 0))
    sat.append(("GF", "8-K", 300, "4.012", 0)); sat.append(("GF", "8-K", 1200, "4.01", 0))
    S = pd.DataFrame({"sembol": [x[0] for x in sat], "form": [x[1] for x in sat],
                      "karar_gunu": [tarih[x[2]] + (pd.Timedelta(days=(5 - tarih[x[2]].weekday())) if x[4] else
                                                    pd.Timedelta(0)) for x in sat],
                      "items": [x[3] for x in sat], "cik": 1, "accession": [f"a{k}" for k in range(len(sat))]})
    # 424B4: IA eşleşir (+3 gün), IB eşleşmez (+12), IC eşleşmez (-6), ID SIC 6770, IE iki 424B4 (ilki eşleşir)
    ipo = [("IA", tarih[400] - pd.Timedelta(days=3)), ("IB", tarih[400] - pd.Timedelta(days=12)),
           ("IC", tarih[400] + pd.Timedelta(days=6)), ("ID", tarih[400] - pd.Timedelta(days=1)),
           ("IE", tarih[400] - pd.Timedelta(days=5)), ("IE", tarih[700])]
    S2 = pd.DataFrame({"sembol": [x[0] for x in ipo], "form": "424B4", "karar_gunu": [x[1] for x in ipo],
                       "items": "", "cik": 2, "accession": [f"b{k}" for k in range(len(ipo))]})
    S = pd.concat([S, S2], ignore_index=True)
    S["filingDate"] = S["karar_gunu"]
    S["karar_gunu"] = S["karar_gunu"].astype("datetime64[ns]"); S["filingDate"] = S["filingDate"].astype("datetime64[ns]")
    S["kabul_ny"] = pd.to_datetime(S["karar_gunu"]).dt.tz_localize("America/New_York") + pd.Timedelta(hours=10)
    sic = {s: 3571.0 for s in veri}
    sic["AD"] = 6200.0; sic["AH"] = float("nan"); sic["ID"] = 6770.0

    def t_bek(f):
        lim = f + pd.Timedelta(days=166)
        return int(np.searchsorted(tarih.values, lim.to_datetime64(), side="left") - 1)
    bek = {"G1": sorted([("AA", 300), ("AE", 300), ("AF", 300), ("AF", 361), ("AH", 300)]),
           "G1_ust": [("AC", 300)],
           "G1_tum_AE": list(range(300, 315)),
           "G2": sorted([("IA", t_bek(ipo[0][1])), ("IE", t_bek(ipo[4][1]))]),
           "G3_tum": sorted([("GA", 300), ("GA", 540), ("GA", 551), ("GF", 1200)]),
           "G3": sorted([("GA", 300), ("GA", 551), ("GF", 1200)]),
           "G4": sorted([("GD", 300), ("GE", 300)])}
    return veri, S, sic, bek


def g3_test_yapay() -> Dict[str, Any]:
    veri, S, sic, bek = _yapay_veri()
    P = C.ia_panel_kur(veri, ad="yapay_g3", kesik=None)
    K = C.ia_kova(P, g3_ESIK)
    tab = g3_olay_kur(P, K, S, sic, None)

    def lst(df):
        return sorted((s, int(r)) for s, r in zip(df["sembol"], df["satir"]))
    gor = {"G1": lst(tab["G1"]), "G1_ust": lst(tab["G1_ust"]),
           "G1_tum_AE": sorted(int(r) for s, r in zip(tab["G1_tum"]["sembol"], tab["G1_tum"]["satir"]) if s == "AE"),
           "G2": lst(tab["G2"]), "G3_tum": lst(tab["G3_tum"]), "G3": lst(tab["G3"]), "G4": lst(tab["G4"])}
    R: Dict[str, Any] = {"olay": {k: {"tuttu": gor[k] == bek[k], "gorulen": gor[k], "beklenen": bek[k]} for k in gor}}
    R["olay"]["sayim_g1"] = {"tuttu": tab["sayim"]["G1"]["takvim_disi"] == 1 and tab["sayim"]["G1"]["sic_finans_dustu"] == 1
                             and tab["sayim"]["G1"]["sic_yok_kaldi"] == 1
                             and tab["sayim"]["G1"]["sirket_yil_asim_satir_nedensel"] == 1,
                             "sayim": {k: tab["sayim"]["G1"][k] for k in ("takvim_disi", "sic_finans_dustu",
                                                                         "sic_yok_kaldi",
                                                                         "sirket_yil_asim_satir_nedensel")}}
    R["olay"]["sayim_g2"] = {"tuttu": tab["sayim"]["G2"]["eslesmedi_ikincil_ya_da_eski"] == 2
                             and tab["sayim"]["G2"]["sic_6770_dustu"] == 1, "sayim": tab["sayim"]["G2"]}
    g4 = tab["G4"].set_index("sembol")
    R["olay"]["g4_202"] = {"tuttu": bool(g4.loc["GE", "madde_202"]) and not bool(g4.loc["GD", "madde_202"])}
    # PL2 hücre şartı: 2018 hücresindeki bir olay için seçilen bütün günler 2018-22 hücresinde
    Pk = P
    ev2018 = int(np.searchsorted(P["tarih"], pd.Timestamp("2018-03-01")))
    olay = pd.DataFrame({"sembol": ["GB", "GC"], "t": [P["tarih"][ev2018], P["tarih"][300]]})
    s = C.ia_satirlar(olay, h=20, esik=g3_ESIK, haric=olay, P=Pk, sira=False)
    if len(s) == 2:
        pl = g3_pl2(B2.b2_sirala(s), "yukari", olay, uzak=60, tekrar=30, seed=5, P=Pk, B=500, gun_dondur=True)
        hs = _hucre_satir(Pk)
        GUN = pl["GUN"]; ho = pl["hucre_olay"]
        okh = all(((GUN[:, k][GUN[:, k] >= 0] + 1) < len(hs)).all() and
                  (hs[GUN[:, k][GUN[:, k] >= 0] + 1] == ho[k]).all() and (GUN[:, k] >= 0).any() for k in range(2))
        # uzaklık: seçilen gün olaydan en az 60 geçerli bar uzak
        ii = np.searchsorted(Pk["tarih"], pd.to_datetime(B2.b2_sirala(s)["t"]))
        jj = B2.b2_sirala(s)["sembol"].map(Pk["j"]).to_numpy()
        uz = all((np.abs(Pk["ngec"][GUN[:, k][GUN[:, k] >= 0], jj[k]] - Pk["ngec"][ii[k], jj[k]]) >= 60).all()
                 for k in range(2))
        R["pl2_hucre"] = {"tuttu": bool(okh and uz), "hucre": bool(okh), "uzaklik": bool(uz)}
    else:
        R["pl2_hucre"] = {"tuttu": False, "neden": f"yapay ölçüm satırı {len(s)}"}
    # durum testi: bir ay için bağımsız hesap
    t = int(np.searchsorted(P["tarih"], pd.Timestamp("2015-06-01")))
    har = pd.DataFrame({"sembol": ["GA"], "t": [P["tarih"][300]]})
    D = g3_durum(P, K, har, sic, h=60, satirlar=np.array([t]))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = P["ACf"][t + 60] / P["AO"][t + 1] - 1
    jg = P["j"]["GA"]
    ev = K["ev"][t]
    adaylar = [k for k in range(len(P["sem"])) if ev[k] and k != jg and np.isfinite(r[k]) and P["gec"][t + 1, k]
               and not (6000 <= sic.get(P["sem"][k], 0) <= 6799)]
    bag = None
    for d, kod in ((3, K["k3"][t]), (2, K["k2"][t]), (1, K["k1"][t])):
        es = [k for k in adaylar if kod[k] == kod[jg]]
        if len(es) >= C.IA_MIN_ES:
            bag = float(r[jg] - np.mean(r[es])); break
    R["durum"] = {"tuttu": bool(len(D) == 1 and bag is not None and abs(float(D["fark"].iloc[0]) - bag) < 1e-12),
                  "n": int(len(D)), "bagimsiz": bag,
                  "kod": float(D["fark"].iloc[0]) if len(D) else None}
    # BH ve bootstrap sıra bağımsızlığı
    bh = B2.b2_bh({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.20})
    R["bh"] = {"tuttu": [bh[k]["gecti"] for k in "abcd"] == [True, True, True, False]}
    rr = np.random.default_rng(4)
    gg = pd.to_datetime("2015-01-05") + pd.to_timedelta(rr.integers(0, 900, 400), unit="D")
    df = pd.DataFrame({"sembol": [f"S{k % 37}" for k in range(400)], "giris_gunu": gg,
                       "fark": rr.normal(0.01, 0.2, 400), "sira": rr.uniform(-0.5, 0.5, 400),
                       "r": rr.normal(0, 0.2, 400), "es_ort": 0.0})
    df["hucre"] = C._hucre(df["giris_gunu"])
    x1 = C.ia_karar_istatistigi(B2.b2_sirala(df), yon="yukari", B=2000, seed=1)
    x2 = C.ia_karar_istatistigi(B2.b2_sirala(df.sample(frac=1.0, random_state=3)), yon="yukari", B=2000, seed=1)
    R["sira_bagimsiz"] = {"tuttu": (x1["ci_alt"], x1["ci_ust"], x1["p"]) == (x2["ci_alt"], x2["ci_ust"], x2["p"])}
    R["gecti"] = bool(all(v["tuttu"] for v in R["olay"].values()) and R["pl2_hucre"]["tuttu"]
                      and R["durum"]["tuttu"] and R["bh"]["tuttu"] and R["sira_bagimsiz"]["tuttu"])
    return R


def _kume(df: pd.DataFrame, kt: pd.Timestamp, sut: Tuple[str, ...] = ()) -> List[Tuple]:
    d = df[pd.to_datetime(df["t"]) <= kt]
    return sorted(zip(d["sembol"], pd.to_datetime(d["t"]), *[d[c].tolist() for c in sut]))


def g3_test_kesme(kesimler=g3_KESIMLER, n_es: int = 30) -> Dict[str, Any]:
    """U19 b: fiyat dosyası fiziksel kesilir + bildirimler karar_gunu <= kesim (424B4 filingDate <= kesim)."""
    P, K = _panel()
    S = g3_sec_oku(); sic = g3_sirket_sic(); B = B2.b2_bolunme_oku()
    tam = g3_olay_kur(P, K, S, sic, B)
    with open(C.IA_FIYAT, "rb") as f:
        d = pickle.load(f)["veri"]
    rng = np.random.default_rng(12)
    R: Dict[str, Any] = {}
    ok_hep = True
    adlar = (("G1_tum", ()), ("G1", ()), ("G1_ust", ()), ("G2", ()), ("G3_tum", ("items",)), ("G3", ()),
             ("G4_tum", ("items",)), ("G4", ()))
    for ks in kesimler:
        c = int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)
        kt = P["tarih"][c]
        kesik = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kesik, ad="kesme_g3", kesik=kt)
        Kk = C.ia_kova(Pk, g3_ESIK)
        Sk = S[(S["karar_gunu"] <= kt) & (S["filingDate"] <= kt)]
        Bk = B[B["tarih"] <= kt]
        kk = g3_olay_kur(Pk, Kk, Sk, sic, Bk)
        fark: Dict[str, Any] = {}
        for ad, sut in adlar:
            # G2: t = kilit sınırından önceki SON işlem günü; kesik panelde kesimden sonraki takvim yok, t = kesim
            # günü olan olay kesik panelde kurulamaz (takvim borsa tatilleriyle önceden bilinir; test yapısı).
            kx = P["tarih"][c - 1] if ad == "G2" else kt
            ka, kb = _kume(tam[ad], kx, sut), _kume(kk[ad], kx, sut)
            fark[ad] = {"tam": len(ka), "kesik": len(kb), "esit": bool(ka == kb)}
            ok_hep &= bool(ka == kb)
        for ad, sut in (("G3", ("isaret_c366", "402_ya_da_nt")),):
            ka, kb = _kume(tam[ad], kt, sut), _kume(kk[ad], kt, sut)
            fark[ad + "_bayrak"] = {"esit": bool(ka == kb)}
            ok_hep &= bool(ka == kb)
        es_fark = 0; es_n = 0
        for kod in ("G1", "G3", "G4"):
            kim = tam[kod][pd.to_datetime(tam[kod]["t"]) <= kt]
            kim = kim.sort_values(["t", "sembol"], kind="mergesort").tail(50)
            for k in rng.choice(len(kim), size=min(n_es // 3, len(kim)), replace=False):
                x = kim.iloc[int(k)]
                try:
                    a = C.ia_es_adaylari(x["sembol"], x["t"], g3_ESIK, haric=tam["haric_" + kod], P=P)
                    b = C.ia_es_adaylari(x["sembol"], x["t"], g3_ESIK, haric=kk["haric_" + kod], P=Pk)
                except C.IAHata:
                    continue
                es_n += 1; es_fark += int(a != b)
        fark["es_aday"] = {"olay": es_n, "fark": es_fark}
        ok_hep &= es_fark == 0
        R[str(kt.date())] = fark
        _log.info("kesme %s: %s", kt.date(), json.dumps(C.ia_json_temiz(fark), ensure_ascii=False))
        del Pk, Kk, kesik, kk
    # kesimden SONRAKİ bildirimlerin karar günleri kaydırılınca kesime kadarki olaylar aynı
    ks = pd.Timestamp(kesimler[1])
    Sx = S.copy()
    sonra = (Sx["karar_gunu"] > ks).to_numpy(bool)
    kay = pd.to_timedelta(rng.integers(-30, 31, int(sonra.sum())), unit="D")
    yeni = Sx.loc[sonra, "karar_gunu"] + kay
    Sx.loc[sonra, "karar_gunu"] = yeni.where(yeni > ks, Sx.loc[sonra, "karar_gunu"])
    xx = g3_olay_kur(P, K, Sx, sic, B)
    kay_d = {}; kay_ok = True
    for ad, sut in adlar:
        e = _kume(tam[ad], ks, sut) == _kume(xx[ad], ks, sut)
        kay_d[ad] = {"tam": len(_kume(tam[ad], ks)), "esit": bool(e)}
        kay_ok &= bool(e)
    R["sonraki_kaydirma"] = {"kesim": str(ks.date()), "kaydirilan_sec": int(sonra.sum()), "ayrinti": kay_d,
                             "gecti": bool(kay_ok)}
    R["gecti"] = bool(ok_hep and kay_ok)
    return R


def g3_test_gomulu(tab: Dict[str, Any], oz: Dict[str, Any], P, K) -> Dict[str, Any]:
    """U19 c: olaysız rastgele olaylarda beklenen yönde gömülü 10 puan (gerçek olay getirisi okunmaz)."""
    R: Dict[str, Any] = {}
    ok = True
    for kod in g3_olculebilir_kodlar(oz):
        h = g3_HIP[kod]
        n = int(min(max(oz["hipotez"][kod]["olcmeye_hazir"], 100), 3000))
        ol = C.ia_rastgele_olaylar(n, seed=800 + h["no"], esik=g3_ESIK, h=h["h"], P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = g3_satir(ol, g3_haric(kod, tab), P, h["h"], sira=False, ek=isr * et)
            ist = g3_ist(s, h["yon"])
            yak = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{isr * et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                              "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yak)}
        R[kod] = sonuc
        ok &= sonuc[f"etki_{isr * 0.10:+.2f}"]["beklenen_yonde_anlamli"]
    R["gecti"] = bool(ok)
    return R


def g3_test(parca: str = "hepsi") -> Dict[str, Any]:
    g3_kapi(); _dosya_gunlugu()
    yol = os.path.join(g3_SCR, "test.json")
    R: Dict[str, Any] = json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else {}
    R.update({"surum": g3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S")})
    if parca in ("hepsi", "yapay"):
        R["a_yapay"] = g3_test_yapay()
        _log.info("test (a) yapay: %s", R["a_yapay"]["gecti"])
    if parca in ("hepsi", "kesme"):
        R["b_kesme"] = g3_test_kesme()
        _log.info("test (b) kesme: %s", R["b_kesme"]["gecti"])
    if parca in ("hepsi", "gomulu"):
        tab = _tablo(); oz = _jok("olay_ozet.json")
        P, K = _panel()
        R["c_gomulu"] = g3_test_gomulu(tab, oz, P, K)
        _log.info("test (c) gömülü: %s", R["c_gomulu"]["gecti"])
    R["gecti"] = bool(all(R.get(k, {}).get("gecti") for k in ("a_yapay", "b_kesme", "c_gomulu")))
    _jyaz(R, yol)
    return R


# ------------------------------------------------------------------ KOMUT: kalibrasyon (U14; plasebodan önce)
def g3_kalibrasyon_kod(kod: str, tekrar: int = g3_TEKRAR) -> Dict[str, Any]:
    g3_kapi(); _dosya_gunlugu()
    if not _jok("test.json").get("gecti"):
        raise G3Hata("önce `test` komutu geçmeli")
    oz = _jok("olay_ozet.json")
    if kod not in g3_olculebilir_kodlar(oz):
        raise G3Hata(f"{kod} ölçülebilir değil (UYGULANAMADI)")
    P, K = _panel(); tab = _tablo()
    h = g3_HIP[kod]; hh = h["h"]
    ay = oz["hipotez"][kod]["ay_agirlik"]
    n = int(min(oz["hipotez"][kod]["olcmeye_hazir"], g3_KAL_N_MAX))
    haric = g3_haric(kod, tab)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    CSo = B2._cs_matris(len(P["tarih"]), len(P["sem"]), hi[m], hj[m])
    isr = 1.0 if h["yon"] == "yukari" else -1.0
    kay = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0, "yanlis_aralik_kacinma": 0,
           "ort_n": [], "ort_fark": [], "yakala": {str(d): {"aday": 0, "aralik": 0} for d in g3_KAL_ETKI},
           "gecerli_tekrar": 0}
    t0 = time.time()
    for r in range(tekrar):
        ol = B2.b2_rastgele_kume(n, g3_KAL_TOHUM + 1000 * h["no"] + r, ay, P, K, CSo, h=hh)
        s0 = g3_satir(ol, haric, P, hh)
        if len(s0) < 10:
            continue
        kay["gecerli_tekrar"] += 1
        kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
        for yon in ("yukari", "kacinma"):
            ist = g3_ist(s0, yon)
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay[f"yanlis_aday_{yon}"] += 1
            if (yon == "yukari" and ist["ci_alt"] > 0) or (yon == "kacinma" and ist["ci_ust"] < 0):
                kay[f"yanlis_aralik_{yon}"] += 1
        for dlt in g3_KAL_ETKI:
            # DÜZELTME: gömme cetvelin ek_getiri'siyle (SIRA da yeniden hesaplanır); ilk yazım yalnız r / FARK'a
            # sabit ekliyordu, SIRA değişmediği için ADAY yakalaması yapay düşük çıkıyordu (G1 ilk koşu 0,52).
            s1 = g3_satir(ol, haric, P, hh, ek=isr * dlt)
            ist = g3_ist(s1, h["yon"])
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay["yakala"][str(dlt)]["aday"] += 1
            if (h["yon"] == "yukari" and ist["ci_alt"] > 0) or (h["yon"] == "kacinma" and ist["ci_ust"] < 0):
                kay["yakala"][str(dlt)]["aralik"] += 1
        if (r + 1) % 20 == 0:
            _log.info("kalibrasyon %s n=%d: %d / %d (%.0f sn); yanlış ADAY yukarı %d kaçınma %d", kod, n, r + 1,
                      tekrar, time.time() - t0, kay["yanlis_aday_yukari"], kay["yanlis_aday_kacinma"])
    g = max(kay["gecerli_tekrar"], 1)
    bek = "yukari" if h["yon"] == "yukari" else "kacinma"
    ters = "kacinma" if bek == "yukari" else "yukari"
    R = {"kod": kod, "yon": h["yon"], "h": hh, "n": n, "tekrar": tekrar, "gecerli_tekrar": kay["gecerli_tekrar"],
         "olculen_n_ortanca": float(np.median(kay["ort_n"])) if kay["ort_n"] else None,
         "fark_ort_ortalama_puan": float(np.mean(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "fark_ort_sd_puan": float(np.std(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g, "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g,
         "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
         "yanlis_aralik_kacinma": kay["yanlis_aralik_kacinma"] / g,
         "yakala": {dd: {"aday": v["aday"] / g, "aralik": v["aralik"] / g} for dd, v in kay["yakala"].items()},
         "gomme": "cetvel ek_getiri (olay r'sine sabit ekleme; eşler değişmez; SIRA yeniden)",
         "sure_sn": round(time.time() - t0, 1), "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    R["yanlis_aday_beklenen"] = R[f"yanlis_aday_{bek}"]; R["yanlis_aday_ters"] = R[f"yanlis_aday_{ters}"]
    R["kusurlu"] = bool(R["yanlis_aday_beklenen"] > g3_KAL_ESIK)
    R["ters_yon_uyari"] = bool(R["yanlis_aday_ters"] > g3_KAL_ESIK)
    _jyaz(R, os.path.join(g3_SCR, f"kalibrasyon_{kod}.json"))
    _log.info("kalibrasyon %s: %s", kod, json.dumps(C.ia_json_temiz(R), ensure_ascii=False))
    return R


def _kal_birlestir(kodlar: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for kod in kodlar:
        out[kod] = _jok(f"kalibrasyon_{kod}.json")
    return out


# ------------------------------------------------------------------ KOMUT: plasebo (U11, U12; gerçek sonuçtan ÖNCE)
def g3_plasebo() -> Dict[str, Any]:
    g3_kapi(); _dosya_gunlugu()
    if not _jok("test.json").get("gecti"):
        raise G3Hata("önce `test` komutu geçmeli")
    oz = _jok("olay_ozet.json")
    kodlar = g3_olculebilir_kodlar(oz)
    KAL = _kal_birlestir(kodlar)
    P, K = _panel(); tab = _tablo()
    R: Dict[str, Any] = {"surum": g3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "kalibrasyon_kusurlu": {k: v["kusurlu"] for k, v in KAL.items()}}
    satir: Dict[str, pd.DataFrame] = {}
    for kod in kodlar:
        h = g3_HIP[kod]
        t0 = time.time()
        s = g3_satir(g3_olay_listesi(kod, tab), g3_haric(kod, tab), P, h["h"])
        satir[kod] = s
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=g3_ESIK, haric=g3_haric(kod, tab), tekrar=g3_TEKRAR,
                       seed=g3_TOHUM_PL1, B=g3_B, P=P)
        sg = s.copy(); sg["fark"] = np.nan               # gerçek FARK gizli
        pl2 = g3_pl2(sg, h["yon"], g3_haric(kod, tab), P=P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
                  "hucre_n": {k: int(v) for k, v in s["hucre"].value_counts().items()},
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")},
                  "pl2_dagilim": {k: pl2.get(k) for k in ("ort", "pl2_tekrar_ort_sd", "pay_ayni_sirket",
                                                           "yanlilik_ayni_sirket", "aday_gun_ortanca", "tekrar",
                                                           "uzaklik_gecerli_bar", "olay_pl2_yok", "olay_pl2_var")}}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.3f temiz %s; PL2 ort %s", kod, time.time() - t0,
                  len(s), pl1["pay"], pl1["yanlilik"], pl1["temiz"], pl2.get("ort"))
    _pk_yaz(satir, "satirlar.pkl")
    _jyaz(R, os.path.join(g3_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KARAR (U15)
def g3_karar(kod: str, ist: Dict[str, Any], pl1: Dict[str, Any], kal: Dict[str, Any], pl2: Dict[str, Any],
             bh_gecti: Optional[bool]) -> Dict[str, Any]:
    h = g3_HIP[kod]; yukari = h["yon"] == "yukari"; anlamli = h["anlamli"]
    n = ist.get("n", 0) or 0
    alt, ust = ist.get("ci_alt"), ist.get("ci_ust")
    if not n or alt is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["olay yok"], "sartlar": {}}
    fo = ist.get("fark_ort") or 0.0
    pl2o = pl2.get("ort")
    sirket_turu = bool(pl2o is not None and ((pl2o > 0) if yukari else (pl2o < 0)) and abs(pl2o) > abs(fo) / 2)
    sart = {"aralik_beklenen": bool((alt > 0) if yukari else (ust < 0)),
            "ters_hucre_yok": not ist.get("ters_hucre"),
            "plasebo_temiz": bool(pl1.get("temiz")),
            "ilk10_haric_isaret_ayni": ist.get("ilk10_haric_isaret") == (1 if yukari else -1),
            "sira_ayni_yon": bool(ist.get("sira_ort") is not None and ((ist["sira_ort"] > 0) if yukari
                                                                        else (ist["sira_ort"] < 0))),
            "pl2_gercek_eksi_pl2_anlamli": bool(pl2.get("alt") is not None and
                                                ((pl2["alt"] > 0) if yukari else (pl2["ust"] < 0))),
            "pl2_sirket_turu_etkisi": sirket_turu,
            "kalibrasyon_beklenen_temiz": not kal.get("kusurlu", True),
            "kalibrasyon_ters_temiz": not kal.get("ters_yon_uyari", True),
            "bh_gecti": bh_gecti}
    anl_ters = (ust < 0) if yukari else (alt > 0)
    if n < g3_MIN_N:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {g3_MIN_N}"], "sartlar": sart}
    if not sart["kalibrasyon_beklenen_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["kalibrasyon beklenen yönde yanlış ADAY > %5"],
                "sartlar": sart}
    if not sart["plasebo_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["PL1 kusurlu"], "sartlar": sart}
    if sart["aralik_beklenen"]:
        dusen = [k for k in ("ters_hucre_yok", "ilk10_haric_isaret_ayni", "sira_ayni_yon",
                             "pl2_gercek_eksi_pl2_anlamli") if not sart[k]]
        if dusen:
            return {"karar": "EMARE", "neden": [f"düşen şart: {x}" for x in dusen], "sartlar": sart}
        if sirket_turu:
            return {"karar": "EMARE", "neden": ["PL2 farkı olay farkının yarısından büyük: şirket türü etkisi"],
                    "sartlar": sart}
        if not bh_gecti:
            return {"karar": "EMARE", "neden": ["BH (q 0,10) geçmedi"], "sartlar": sart}
        if h.get("tavan") == "EMARE":
            return {"karar": "EMARE", "neden": ["hayatta kalma tavanı (G4 en çok EMARE)"], "sartlar": sart,
                    "kullanilabilirlik_sorulur": True}
        return {"karar": "ADAY", "neden": [], "sartlar": sart, "kullanilabilirlik_sorulur": True}
    if anl_ters:
        if not sart["kalibrasyon_ters_temiz"]:
            return {"karar": "ÖLÇÜLEMEDİ", "neden": ["aralık ters yönde anlamlı ama kalibrasyon ters yönde > %5"],
                    "sartlar": sart}
        return {"karar": "TERS", "neden": [], "sartlar": sart}
    uc = ust if yukari else -alt
    if uc < anlamli:
        return {"karar": "TUTMADI", "neden": [f"beklenen uç {uc:.4f} < {anlamli}"], "sartlar": sart}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"aralık geniş (beklenen uç {uc:.4f} >= {anlamli})"], "sartlar": sart}


def _aile_p() -> Dict[str, Optional[float]]:
    """Devir 1 + 2 + 2b + 3 birleşik aile (bilgi): mevcut json'lardaki birincil p'ler."""
    aile: Dict[str, Optional[float]] = {}
    for f in sorted(glob.glob(os.path.join(g3_DIZIN, "iz_ara*_sonuc.json"))):
        if os.path.basename(f) == os.path.basename(g3_SONUC):
            continue
        try:
            J = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        hip = J.get("hipotez")
        if isinstance(hip, list):
            for hh in hip:
                if isinstance(hh, dict) and hh.get("kod") and hh.get("p") is not None:
                    aile[f"{os.path.basename(f)}:{hh['kod']}"] = hh.get("p")
    return aile


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def g3_kos(zorla: bool = False) -> Dict[str, Any]:
    g3_kapi(); _dosya_gunlugu()
    isaret = os.path.join(g3_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise G3Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl", "test.json", "olay_ozet.json"):
        if not os.path.exists(os.path.join(g3_SCR, f)):
            raise G3Hata(f"önce `plasebo` komutu ({f} yok)")
    OZ = _jok("olay_ozet.json"); TJ = _jok("test.json"); PLJ = _jok("plasebo.json")
    if not TJ.get("gecti"):
        raise G3Hata("test geçmedi")
    kodlar = g3_olculebilir_kodlar(OZ)
    KAL = _kal_birlestir(kodlar)
    sha = B2.b2_panel_sha()
    with open(isaret, "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S"))
    t0 = time.time()
    P, K = _panel(); tab = _tablo()
    satir = _pk_oku("satirlar.pkl")
    sic = g3_sirket_sic()
    sonuc: Dict[str, Any] = {"surum": g3_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "on_kayit": "IZ_ARA3_IS_TANIMI_2026-12-09.md (d49cc26); IZ_ARA3_SEC_KONTROL.md",
                             "panel_sha256": sha, "esik_dv20": g3_ESIK, "B": g3_B, "tohum": g3_TOHUM,
                             "olay_sayim": OZ["sayim"], "k10_esit": OZ.get("k10_esit"),
                             "k10_g1_konu": OZ.get("k10_g1_konu"), "test_gecti": TJ.get("gecti"),
                             "kalibrasyon60": KAL, "hipotez": []}
    ist_d: Dict[str, Dict[str, Any]] = {}
    for kod in kodlar:
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(g3_SCR, f"olay_{kod}.csv"))
        kim = s[["sembol", "t"]].copy(); kim.insert(0, "hipotez", kod)
        kim.to_csv(os.path.join(g3_SCR, f"kimlik_{kod}.csv"), index=False)
        ist_d[kod] = g3_ist(s, g3_HIP[kod]["yon"])
        _log.info("%s n %d fark %.4f [%.4f; %.4f] p %.4f", kod, ist_d[kod]["n"], ist_d[kod]["fark_ort"],
                  ist_d[kod]["ci_alt"], ist_d[kod]["ci_ust"], ist_d[kod]["p"])
    # BH: bu devrin 8 birincil p'si (A ajanı json'u varsa); yoksa yalnız bu ajanınkiler (U16)
    p8: Dict[str, Optional[float]] = {k: v.get("p") for k, v in ist_d.items()}
    a_var = os.path.exists(g3_A_SONUC)
    if a_var:
        try:
            JA = json.load(open(g3_A_SONUC, encoding="utf-8"))
            for hh in JA.get("hipotez", []):
                if hh.get("kod") in ("E1", "E2", "E3"):
                    p8[hh["kod"]] = hh.get("p")
        except Exception as e:
            _log.warning("A ajanı json'u okunamadı: %s", e); a_var = False
    bh = B2.b2_bh(p8)
    sonuc["bh_devir3"] = {"p": p8, "m": len([v for v in p8.values() if v is not None]), "sonuc": bh,
                          "not": None if a_var else "BH eksik aile: A ajanının json'u yok; yalnız bu ajanın p'leri"}
    aile = _aile_p(); aile.update({f"devir3:{k}": v for k, v in p8.items()})
    sonuc["bh_birlesik_aile_bilgi"] = {"m": len([v for v in aile.values() if v is not None]), "p": aile,
                                       "sonuc": B2.b2_bh(aile)}
    for kod in kodlar:
        h = g3_HIP[kod]; s = satir[kod]; ist = ist_d[kod]
        haric = g3_haric(kod, tab)
        pl1 = PLJ[kod]["pl1"]
        pl2 = g3_pl2(s, h["yon"], haric, P=P)
        d0 = PLJ[kod]["pl2_dagilim"]
        pl2["plasebo_adimiyla_ayni"] = bool(abs((pl2.get("pay_ayni_sirket") or 0) - (d0.get("pay_ayni_sirket") or 0))
                                            < 1e-12 and abs((pl2.get("ort") or 0) - (d0.get("ort") or 0)) < 1e-12)
        kb = g3_karar(kod, ist, pl1, KAL[kod], pl2, bh[kod]["gecti"])
        mut = _mutlak(s)
        kul = None
        if h["yon"] == "yukari":
            port = T6.t6_portfoy(s, P, K, haric)
            kul = {"olay_medyan>0": mut["olay_r_medyan"] > 0,
                   "olay_medyan>es_medyan": mut["olay_r_medyan"] > mut["es_r_medyan"],
                   "portfoy>p90": bool(port.get("sart_p90"))}
        else:
            port = {"not": "UYGULANMAZ (kaçınma hipotezi; kullanılabilirlik = KAT50 ve yarıda payı)"}
        karar = kb["karar"]
        if h["yon"] == "yukari" and kb.get("kullanilabilirlik_sorulur"):
            karar = karar + (" (KULLANILABİLİR)" if all(kul.values()) else
                             " — OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL")
        ol = g3_olay_listesi(kod, tab).sort_values(["t", "sembol"], kind="mergesort").reset_index(drop=True)
        ot = C.ia_olasilik(ol[["sembol", "t"]], esik=g3_ESIK, ufuk=250, haric=haric, B=g3_B, seed=g3_TOHUM_OLAS, P=P)
        bilgi_ufuk = {}
        for hb in ((20, 250) if h["h"] == 60 else (60, 250)):
            sb = g3_satir(g3_olay_listesi(kod, tab), haric, P, hb)
            bilgi_ufuk[str(hb)] = _ist_ozet(g3_ist(sb, h["yon"]))
        sB = g3_satir(g3_olay_listesi(kod, tab), haric, P, h["h"], esik=C.IA_ESIK_B)
        bk = _ist_ozet(g3_ist(sB, h["yon"])) if len(sB) else {"n": 0}
        bilgi: Dict[str, Any] = {}
        O = g3_olay_tablosu(kod, tab)
        anah = O.set_index(["sembol", pd.to_datetime(O["t"])])

        def bayrak(sut: str) -> np.ndarray:
            return np.array([bool(anah.loc[(a, pd.Timestamp(b)), sut]) for a, b in zip(s["sembol"], s["t"])], bool)
        if kod == "G1":
            sub = bayrak("subat"); og = np.array([int(anah.loc[(a, pd.Timestamp(b)), "on_gun_13g"]) >= 2
                                                  for a, b in zip(s["sembol"], s["t"])], bool)
            bilgi["subat_disi"] = _alt_ist(s, ~sub, "yukari"); bilgi["subat"] = _alt_ist(s, sub, "yukari")
            bilgi["on_gun_13g_ge2"] = _alt_ist(s, og, "yukari"); bilgi["on_gun_13g_1"] = _alt_ist(s, ~og, "yukari")
            if "konu_kuskusu" in O.columns:
                kk = bayrak("konu_kuskusu")
                bilgi["konu_kuskusu_haric"] = {"kuskulu_olay": int(kk.sum()), "ist": _alt_ist(s, ~kk, "yukari")}
            ty = bayrak("tum_yil_okumasi_duser")
            bilgi["tum_yil_okumasi"] = {"duser": int(ty.sum()), "ist": _alt_ist(s, ~ty, "yukari")}
            Ou = tab["G1_ust"]
            su = g3_satir(Ou[[c for c in Ou.columns if c not in ("satir", "j")]], haric, P, 60)
            bilgi["lik_ust_yari"] = _ist_ozet(g3_ist(su, "yukari"))
        if kod == "G3":
            for sut in ("402_ya_da_nt", "isaret_c366"):
                if sut in O.columns:
                    b = bayrak(sut)
                    bilgi[sut] = {"var": _alt_ist(s, b, "kacinma"), "yok": _alt_ist(s, ~b, "kacinma")}
            D = g3_durum(P, K, haric, sic, h=60)
            bilgi["durum_testi"] = g3_durum_ist(D, "kacinma")
        if kod == "G4":
            for sut in ("madde_205", "madde_202"):
                b = bayrak(sut)
                bilgi[sut] = {"var": _alt_ist(s, b, "yukari"), "yok": _alt_ist(s, ~b, "yukari")}
            D = g3_durum(P, K, haric, sic, h=60)
            bilgi["durum_testi"] = g3_durum_ist(D, "yukari")
        pl2k = {k: v for k, v in pl2.items() if k not in ("GUN", "hucre_olay")}
        k = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "ufuk": h["h"], "anlamli_etki": h["anlamli"], "n": ist["n"],
             "tekil_olay": OZ["hipotez"][kod]["olay"], "olcmeye_hazir": OZ["hipotez"][kod]["olcmeye_hazir"],
             "sayim": PLJ[kod]["sayim"], "kova_duzey": PLJ[kod]["kova_duzey"],
             "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
             "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
             "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
             "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
             "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
             "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
             "sicrama_haric": ist.get("sicrama_haric"), "pl1": pl1, "pl2": pl2k,
             "kalibrasyon60": {x: KAL[kod].get(x) for x in ("n", "yanlis_aday_yukari", "yanlis_aday_kacinma",
                                                           "yakala", "kusurlu", "ters_yon_uyari")},
             "bh": bh[kod], "mutlak": mut, "olasilik": ot, "portfoy": port, "kullanilabilirlik": kul,
             "bilgi_ufuk": bilgi_ufuk, "B_kolu": bk, "bilgi": bilgi,
             "oneri_karar": karar, "oneri_neden": kb["neden"], "karar_sartlari": kb.get("sartlar")}
        sonuc["hipotez"].append(k)
        _log.info("%s karar %s (%s)", kod, karar, kb["neden"])
    for kod in g3_HIP:
        if kod not in kodlar:
            sonuc["hipotez"].append({"kod": kod, "ad": g3_HIP[kod]["ad"], "yon": g3_HIP[kod]["yon"],
                                     "ufuk": g3_HIP[kod]["h"], "n": OZ["hipotez"][kod]["olcmeye_hazir"],
                                     "tekil_olay": OZ["hipotez"][kod]["olay"], "p": None,
                                     "getirisiz_sayim": OZ["hipotez"][kod].get("getirisiz_sayim"),
                                     "oneri_karar": OZ["hipotez"][kod].get("karar", "UYGULANAMADI"),
                                     "oneri_neden": ["ölçülebilir olay < 100; getiri okunmadı"]})
    sonuc["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(sonuc, g3_SONUC)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def g3_dogrula() -> Dict[str, Any]:
    if not os.path.exists(g3_SONUC):
        raise G3Hata("önce `kos`")
    Sj = json.load(open(g3_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    tab = _tablo()
    R: Dict[str, Any] = {}
    for h in Sj["hipotez"]:
        kod = h["kod"]
        yol = os.path.join(g3_SCR, f"olay_{kod}.csv")
        if not os.path.exists(yol):
            continue
        d = pd.read_csv(yol, parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in g3_HUCRE:
            m = hucre == ad
            yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean()) if m.sum() else None
            eski = (h["hucreler"] or {}).get(ad, {}).get("fark_ort")
            hc[ad] = {"n": int(m.sum()), "yeniden": yeni, "json": eski,
                      "esit": (yeni is None and eski is None) or (yeni is not None and eski is not None
                                                                   and abs(yeni - eski) < 1e-9)}
        rr = []
        for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            df = df[~df.index.duplicated(keep="last")]
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            giris = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / giris - 1.0
            rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r,
                       "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
        haric = g3_haric(kod, tab)
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=g3_ESIK, haric=haric)
            rs = []
            for sm in ad["aday_k3"]:
                df = veri[sm]
                df = df[~df.index.duplicated(keep="last")]
                if x["giris_gunu"] not in df.index:
                    continue
                g = df.loc[x["giris_gunu"]]
                if not (float(g["Volume"]) > 0 and float(g["High"]) > float(g["Low"])):
                    continue
                gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
                ac = df["Adj Close"][(df.index >= x["t"]) & (df.index <= x["cikis_gunu"])].dropna()
                ac = ac[ac > 0]
                if not np.isfinite(gi) or len(ac) == 0:
                    continue
                if (np.log(ac / ac.shift(1)).dropna() > np.log(3.0)).any():
                    continue
                rs.append(float(ac.iloc[-1]) / gi - 1.0)
            es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs),
                            "es_n_csv": int(x["es_n"]), "es_ort_ham": float(np.mean(rs)) if rs else None,
                            "es_ort_csv": float(x["es_ort"]),
                            "esit": bool(rs) and len(rs) == int(x["es_n"]) and abs(np.mean(rs) - x["es_ort"]) < 1e-9})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["fark"].mean()),
                  "ortalama_json": h["fark_ort"], "medyan_yeniden": float(d["fark"].median()),
                  "medyan_json": h["fark_medyan"], "n_yeniden": int(len(d)), "n_json": h["n"]}
    R["gecti"] = bool(all(all(v["esit"] for v in R[k]["hucre"].values()) and all(x["esit"] for x in R[k]["r"])
                          and all(x["esit"] for x in R[k]["es"])
                          and abs(R[k]["ortalama_yeniden"] - R[k]["ortalama_json"]) < 1e-9
                          and R[k]["n_yeniden"] == R[k]["n_json"] for k in R))
    _jyaz(R, os.path.join(g3_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_g3(_once=_CK_ONCE_G3, _dosya="iz_ara3_sec.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_G3", {})
    atla = ("_CK_ONCE_G3", "_CK_KAYIT_G3", "_cakisma_kontrol_g3", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "glob", "gzip", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "T6", "T5", "B2", "KC", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_g3()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 3 B ajanı: G1, G2a, G2b, G3, G4")
    ap.add_argument("komut", choices=["olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    ap.add_argument("--kod", default=None, help="kalibrasyon için hipotez (G1 / G3 / G4 ...)")
    ap.add_argument("--parca", default="hepsi", choices=["hepsi", "yapay", "kesme", "gomulu"])
    ap.add_argument("--tekrar", type=int, default=g3_TEKRAR)
    a = ap.parse_args(argv)
    try:
        if a.komut == "kalibrasyon":
            if not a.kod:
                raise G3Hata("--kod gerekli")
            R = g3_kalibrasyon_kod(a.kod, a.tekrar)
        elif a.komut == "test":
            R = g3_test(a.parca)
        else:
            R = {"olay": g3_olay, "plasebo": g3_plasebo, "kos": g3_kos, "dogrula": g3_dogrula}[a.komut]()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:30000])
        if a.komut in ("test", "dogrula") and not R.get("gecti"):
            return 3
        return 0
    except (G3Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
