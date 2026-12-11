# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2b — D1 - D4 (iş tanımı arastirma_cikti/iz_ara/IZ_ARA2B_IS_TANIMI_2026-12-08.md, ön kayıt a4b9f76;
ortak cetvel, KARAR, olasılık tablosu ve portföy IZ_ARA2_IS_TANIMI_2026-12-08.md bölüm 1). Uygulama ayrıntıları
ölçümden önce IZ_ARA2B_KONTROL.md'de (U1 - U20).

Önek `b2_`. Ortak cetvel (iz_ara_cetvel.py 1.1), T6 işlevleri (iz_ara2_t6.py) ve T5 PL2 işlevi (iz_ara2_t5.py)
DEĞİŞTİRİLMEDEN içe aktarılır.

  D1 KAÇINMA BİRLEŞİK   [kaçınma; 60]  T6 H2 (HABERSİZ sıçrama) ∧ İŞARET(t): TB (son 500 satırda ters bölünme)
                                       ya da GB (son 250 satırda NT 10-K / NT 10-Q)
  D2 HABERSİZ DÜŞÜŞ     [yukarı;  60]  r_t <= -max(0,08; 3 x s60), DV_t >= 3 x DV20, t geçerli bar; t-5 .. t haber
                                       yok (hayatta kalma tavanı: en çok EMARE)
  D3 HABERLİ DÜŞÜŞ      [kaçınma; 60]  aynı düşüş günü; HABER(t) ya da HABER(t-1)
  D4 TEMİZ SÖZLEŞME 8-K [yukarı;  60]  8-K items 1.01, yasak madde yok, t-5 .. t finansman / birleşme / bilanço
                                       bağlamı yok, SIC 6000 - 6799 hariç, t geçerli bar

Değişiklikler (iş tanımı 1): bootstrap'tan önce satırlar (giris_gunu, sembol) ile sıralanır; karar bootstrap'ı
B = 20.000, tohum 1 (cetvel değişmez; sıralama burada).

SIRA (değişmez): kontrol kapısı -> olay -> test -> kalibrasyon -> plasebo -> kos (BİR KEZ) -> dogrula.
Komutlar:  python -I iz_ara2b.py olay | test | kalibrasyon [--kod D1] | plasebo | kos | dogrula
Ortam: IA_SCR (= $SCR/iz_ara; cetvelin fiyat yolu buradan türer). Ham satırlar yalnız IA_SCR/t2b altına yazılır.
Colab notu: kod değişirse çalışma zamanını yeniden başlatın (exec önbelleği).
"""
from __future__ import annotations

_CK_ONCE_B2 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import hashlib
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

b2_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
b2_REPO = os.path.abspath(os.path.join(b2_DIZIN, "..", ".."))
if b2_DIZIN not in sys.path:
    sys.path.insert(0, b2_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara2_t6 as T6  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
b2_SURUM = "iz_ara2b 1.0 (2026-12-08; Devir 2b)"
b2_SCR = os.path.join(C.IA_SCR, "t2b")
b2_VERI = os.path.join(C.IA_SCR, "veri2")
b2_KONTROL = os.path.join(b2_DIZIN, "IZ_ARA2B_KONTROL.md")
b2_SONUC = os.path.join(b2_DIZIN, "iz_ara2b_sonuc.json")
b2_KAL_DOSYA = os.path.join(b2_DIZIN, "iz_ara2b_kalibrasyon60.json")
b2_T6_KIMLIK = os.path.join(C.IA_SCR, "t6", "kimlik_H2.csv")
b2_T6_OLAY_H2 = os.path.join(C.IA_SCR, "t6", "olay_H2.csv")
b2_PANEL_SHA = "5b7d29c7"
b2_ESIK = C.IA_ESIK_L              # L evreni 500 bin $
b2_H = 60                          # birincil ufuk
b2_BILGI_H = (20, 250)
b2_ANLAMLI = 0.05                  # 5 puan
b2_MIN_N = 100
b2_B = 20000                       # karar bootstrap'ı (iş tanımı değişiklik b)
b2_TOHUM = 1
b2_TEKRAR = 200
b2_HARIC_GERI = C.IA_HARIC_GERI    # [t-59, t]
b2_DUS_MIN = 0.08
b2_DUS_KAT = 3.0
b2_DUS_DV = 3.0
b2_TEKIL = 60
b2_TB_PEN = 500
b2_GB_PEN = 250
b2_RS_PEN = 250
b2_GB_FORM = ("NT 10-K", "NT 10-Q")
b2_RS_FORM = ("424B5",)
b2_D4_MADDE = "1.01"
b2_D4_YASAK = ("1.02", "1.03", "2.01", "2.02", "2.03", "2.04", "2.05", "2.06", "3.01", "3.02", "3.03", "4.01",
               "4.02", "5.01")
b2_D4_BAGLAM = ("424B1", "424B2", "424B3", "424B4", "424B5", "424B7", "S-1", "S-1/A", "S-3", "S-3/A", "F-1", "F-3",
                "FWP", "425", "SC TO-T", "SC TO-I", "SC 14D9", "PREM14A")
b2_D4_BAGLAM_8K_MADDE = "2.02"
b2_D4_GERI = 5                     # t-5 .. t
b2_SIC_ALT, b2_SIC_UST = 6000, 6799
b2_ISARETLI_MIN_ES = 5
b2_KAL_N_MAX = 5000
b2_KAL_ETKI = (0.03, 0.05)
b2_KAL_ESIK = 0.05
b2_KAL_MIN_SATIR = 180
b2_KAL_TOHUM = 202612080
b2_BH_Q = 0.10
b2_TOHUM_PL1 = 11
b2_TOHUM_PL2 = 22
b2_TOHUM_OLAS = 33
b2_PL2_UZAK = 60
b2_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
b2_HUCRE = tuple(h[0] for h in C.IA_HUCRELER)
b2_HIP: Dict[str, Dict[str, Any]] = {
    "D1": {"ad": "KAÇINMA BİRLEŞİK (HABERSİZ SIÇRAMA ∧ İŞARET)", "yon": "kacinma", "tur": "sicrama", "no": 1},
    "D2": {"ad": "HABERSİZ DÜŞÜŞ", "yon": "yukari", "tur": "dusus", "no": 2, "tavan": "EMARE"},
    "D3": {"ad": "HABERLİ DÜŞÜŞ", "yon": "kacinma", "tur": "dusus", "no": 3},
    "D4": {"ad": "TEMİZ SÖZLEŞME 8-K", "yon": "yukari", "tur": "d4", "no": 4},
}
b2_HARIC_AD = {"sicrama": "haric_sic", "dusus": "haric_dus", "d4": "haric_d4"}

_log = logging.getLogger("iz_ara2b")
if not _log.handlers:
    _hb2 = logging.StreamHandler(sys.stderr)
    _hb2.setFormatter(logging.Formatter("%(asctime)s b2 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hb2)
    _log.setLevel(logging.INFO)


class B2Hata(RuntimeError):
    """Devir 2b ölçüm hatası (girdi / sıra / veri)."""


def _dosya_gunlugu() -> None:
    os.makedirs(b2_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(b2_SCR, "t2b.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s b2 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _pk_yaz(obj: Any, ad: str) -> None:
    os.makedirs(b2_SCR, exist_ok=True)
    yol = os.path.join(b2_SCR, ad); gec = yol + ".gecici"
    with open(gec, "wb") as f:
        pickle.dump(obj, f)
    os.replace(gec, yol)


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(b2_SCR, ad)
    if not os.path.exists(yol):
        raise B2Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, "rb") as f:
        return pickle.load(f)


# ------------------------------------------------------------------ KAPI / VERİ
def b2_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if b2_REPO not in sys.path:
        sys.path.insert(0, b2_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(b2_KONTROL)


def b2_panel_sha() -> str:
    h = hashlib.sha256()
    with open(C.IA_FIYAT, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    d = h.hexdigest()
    if not d.startswith(b2_PANEL_SHA):
        raise B2Hata(f"fiyat paneli sha256 {d[:12]} beklenen {b2_PANEL_SHA} ile başlamıyor")
    return d


def b2_sec_oku() -> pd.DataFrame:
    S = T6.t6_sec_oku()
    return S


def b2_bolunme_oku() -> pd.DataFrame:
    yol = os.path.join(b2_VERI, "bolunme.parquet")
    if not os.path.exists(yol):
        raise B2Hata(f"bolunme.parquet yok: {yol}")
    B = pd.read_parquet(yol)
    B["tarih"] = pd.to_datetime(B["tarih"]).astype("datetime64[ns]")
    B["oran"] = B["oran"].astype(float)
    return B


def b2_sirket_sic() -> Dict[str, float]:
    yol = os.path.join(b2_VERI, "sirket.parquet")
    s = pd.read_parquet(yol, columns=["sembol", "cik", "sic"])
    if s["sembol"].nunique() != len(s) or s["cik"].nunique() != len(s):
        raise B2Hata("sirket.parquet: sembol - CIK birebir değil (U8 okuması geçersiz)")
    return dict(zip(s["sembol"].astype(str), pd.to_numeric(s["sic"], errors="coerce").astype(float)))


def _panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, b2_ESIK)
    return P, K


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


# ------------------------------------------------------------------ ORTAK YARDIMCILAR
def _cs_matris(T: int, N: int, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """CS[k, j] = satır 0 .. k-1'de (j) olay sayısı (öne sıfır satır)."""
    M = np.zeros((T + 1, N), np.int32)
    if len(rows):
        np.add.at(M, (np.asarray(rows, np.int64) + 1, np.asarray(cols, np.int64)), 1)
    np.cumsum(M, axis=0, out=M)
    return M


def _pencere(CS: np.ndarray, i: np.ndarray, j: np.ndarray, W: int) -> np.ndarray:
    """[i-W+1, i] satırlarında olay sayısı (i dahil)."""
    i = np.asarray(i, np.int64); j = np.asarray(j, np.int64)
    a = np.maximum(i - W + 1, 0)
    return CS[i + 1, j] - CS[a, j]


def _takvim_satir(tak: np.ndarray, gun: np.ndarray, tam: bool) -> Tuple[np.ndarray, np.ndarray]:
    r = np.searchsorted(tak, gun, side="left")
    ok = r < len(tak)
    if tam:
        ok[ok] &= tak[r[ok]] == gun[ok]
    return r.astype(np.int64), ok


def _maddeler(items: pd.Series) -> List[set]:
    return [set(x.strip() for x in str(s).split(",") if x.strip()) for s in items]


def b2_sirala(s: pd.DataFrame) -> pd.DataFrame:
    """İş tanımı değişiklik (a): bootstrap'tan önce (giris_gunu, sembol) sırası; attrs korunur."""
    at = dict(s.attrs)
    if len(s) == 0:
        return s
    o = s.sort_values(["giris_gunu", "sembol"], kind="mergesort").reset_index(drop=True)
    o.attrs = at
    return o


def b2_satir(olay: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], h: int = b2_H, esik: float = b2_ESIK,
             sira: bool = True, ek: float = 0.0) -> pd.DataFrame:
    s = C.ia_satirlar(olay, h=h, esik=esik, haric=haric, haric_geri=b2_HARIC_GERI, P=P, sira=sira, ek_getiri=ek)
    return b2_sirala(s)


def b2_ist(s: pd.DataFrame, yon: str) -> Dict[str, Any]:
    return C.ia_karar_istatistigi(s, yon=yon, B=b2_B, seed=b2_TOHUM)


def _ist_ozet(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay",
                                    "ilk10_haric_ort", "ilk10_haric_isaret", "hucre_sayilari", "ters_hucre",
                                    "mutlak", "hucreler")}


def _mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {}
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_medyan": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_medyan": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_medyan": float(s["es_n"].median())}


def b2_bh(p: Dict[str, Optional[float]], q: float = b2_BH_Q) -> Dict[str, Dict[str, Any]]:
    """Benjamini-Hochberg adım yukarı: p_(k) <= k / m x q olan en büyük k ve altı geçer."""
    kod = [k for k, v in p.items() if v is not None and np.isfinite(v)]
    m = len(kod)
    out = {k: {"p": p[k], "gecti": False, "sira": None, "esik": None} for k in p}
    if m == 0:
        return out
    o = sorted(kod, key=lambda k: p[k])
    son = 0
    for r, k in enumerate(o, 1):
        out[k]["sira"] = r; out[k]["esik"] = r / m * q
        if p[k] <= r / m * q:
            son = r
    for r, k in enumerate(o, 1):
        out[k]["gecti"] = r <= son
    return out


# ------------------------------------------------------------------ İŞARET (U10; Ç366 / kc_olaylar mantığı)
def b2_isaret_olaylar(P: Dict[str, Any], B: pd.DataFrame, S: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """tb: bolunme 0 < oran < 1 (takvimde değilse sonraki işlem günü); gb: NT 10-K / NT 10-Q; rs: 424B5 (karar günü
    takvim satırına tam eşit). Getiri okumaz."""
    tak = P["tarih"].to_numpy("datetime64[ns]")
    out: Dict[str, pd.DataFrame] = {}
    X = B[(B["oran"] > 0) & (B["oran"] < 1) & B["sembol"].isin(P["j"].keys())].copy()
    r, ok = _takvim_satir(tak, X["tarih"].to_numpy("datetime64[ns]"), tam=False)
    X = X[ok].copy(); X["satir"] = r[ok]; X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
    out["tb"] = X[["sembol", "j", "satir", "tarih", "oran"]].reset_index(drop=True)
    S2 = S[S["sembol"].isin(P["j"].keys()) & S["karar_gunu"].notna()]
    for ad, formlar in (("gb", b2_GB_FORM), ("rs", b2_RS_FORM)):
        Y = S2[S2["form"].isin(formlar).to_numpy(bool)].copy()
        r, ok = _takvim_satir(tak, Y["karar_gunu"].to_numpy("datetime64[ns]"), tam=True)
        Y = Y[ok].copy(); Y["satir"] = r[ok]; Y["j"] = Y["sembol"].map(P["j"]).astype(np.int64)
        out[ad] = Y[["sembol", "j", "satir", "karar_gunu", "form", "cik", "accession"]].reset_index(drop=True)
    return out


def b2_isaret_cs(P: Dict[str, Any], ol: Dict[str, pd.DataFrame]) -> Dict[str, np.ndarray]:
    T, N = len(P["tarih"]), len(P["sem"])
    tb = ol["tb"]; tb05 = tb[tb["oran"] <= 0.5]
    return {"tb": _cs_matris(T, N, tb["satir"].to_numpy(), tb["j"].to_numpy()),
            "tb05": _cs_matris(T, N, tb05["satir"].to_numpy(), tb05["j"].to_numpy()),
            "gb": _cs_matris(T, N, ol["gb"]["satir"].to_numpy(), ol["gb"]["j"].to_numpy()),
            "rs": _cs_matris(T, N, ol["rs"]["satir"].to_numpy(), ol["rs"]["j"].to_numpy())}


def b2_isaret_bayrak(ICS: Dict[str, np.ndarray], i: np.ndarray, j: np.ndarray) -> Dict[str, np.ndarray]:
    tb = _pencere(ICS["tb"], i, j, b2_TB_PEN) > 0
    tb05 = _pencere(ICS["tb05"], i, j, b2_TB_PEN) > 0
    gb = _pencere(ICS["gb"], i, j, b2_GB_PEN) > 0
    rs = _pencere(ICS["rs"], i, j, b2_RS_PEN) > 0
    return {"tb": tb, "tb05": tb05, "gb": gb, "rs": rs, "isaret": tb | gb, "isaret05": tb05 | gb}


def b2_isaret_satir(ICS: Dict[str, np.ndarray], i: int) -> np.ndarray:
    """Satır i'de bütün semboller için İŞARET (TB ya da GB)."""
    a = max(i - b2_TB_PEN + 1, 0); g = max(i - b2_GB_PEN + 1, 0)
    return ((ICS["tb"][i + 1] - ICS["tb"][a]) > 0) | ((ICS["gb"][i + 1] - ICS["gb"][g]) > 0)


# ------------------------------------------------------------------ DÜŞÜŞ (U6)
def b2_dusus_maske(P: Dict[str, Any], K: Optional[Dict[str, np.ndarray]] = None, ayna: bool = False) -> np.ndarray:
    """Gün x sembol: DÜŞÜŞ günü (tekilleştirme öncesi). İş tanımı yazımı: r_t <= -max(0,08; 3 x s60) VE
    DV_t >= 3 x DV20(t-1) VE t geçerli bar. ayna=True: T6 SIÇRAMA aynası (+ t-1 geçerli + L evreni (t)), bilgi."""
    A = P["ACf"]; gec = P["gec"]; DV = P["DV"]
    m = np.zeros(A.shape, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = A[1:] / A[:-1] - 1.0
        s60 = P["oyn60"][:-1]
        dvb = P["dv20"][:-1]
        esik = np.maximum(b2_DUS_MIN, b2_DUS_KAT * s60)       # NaN s60 -> NaN -> karşılaştırma yanlış
        mm = gec[1:] & (r <= -esik) & (DV[1:] >= b2_DUS_DV * dvb) & np.isfinite(r) & np.isfinite(dvb) \
            & np.isfinite(s60)
        if ayna:
            if K is None:
                raise B2Hata("ayna tanım kova ister")
            mm &= gec[:-1] & K["ev"][1:]
    m[1:] = mm
    return m


def b2_dusus_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], HB: np.ndarray, CS: Optional[np.ndarray] = None,
                 ayna: bool = False) -> Dict[str, Any]:
    sem = np.array(P["sem"], dtype=object); tar = P["tarih"]
    CS = T6._hb_cs(HB) if CS is None else CS
    m = b2_dusus_maske(P, K, ayna)
    cols, rows = np.nonzero(m.T)                       # sütun, sonra satır sırası
    A = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        rt = A[rows, cols] / A[rows - 1, cols] - 1.0
        dvo = P["DV"][rows, cols] / P["dv20"][rows - 1, cols]
    tum = pd.DataFrame({"sembol": sem[cols], "t": tar[rows], "satir": rows.astype(np.int64),
                        "j": cols.astype(np.int64), "r_t": rt, "dv_oran": dvo, "s60": P["oyn60"][rows - 1, cols]})
    tut = T6.t6_tekil(rows, cols, P["ngec"], b2_TEKIL)
    tek = tum[tut].reset_index(drop=True)
    tek["grup"] = T6.t6_grup(HB, tek["satir"].to_numpy(), tek["j"].to_numpy(), CS)
    return {"dusus_tum": tum, "dusus_tekil": tek,
            "D2": tek[tek["grup"] == "HABERSIZ"].reset_index(drop=True),
            "D3": tek[tek["grup"] == "HABERLI"].reset_index(drop=True),
            "ARADA": tek[tek["grup"] == "ARADA"].reset_index(drop=True),
            "haric_dus": tum[["sembol", "t"]].copy()}


# ------------------------------------------------------------------ D4 TEMİZ SÖZLEŞME 8-K (U8)
def b2_d4_kur(P: Dict[str, Any], S: pd.DataFrame, sic: Dict[str, float]) -> Dict[str, Any]:
    tak = P["tarih"].to_numpy("datetime64[ns]")
    T, N = len(tak), len(P["sem"])
    say: Dict[str, Any] = {}
    S1 = S[S["sembol"].isin(P["j"].keys())]
    md_all = _maddeler(S1["items"])
    # bağlam matrisi
    is8k = (S1["form"] == "8-K").to_numpy(bool)
    m202 = np.array([b2_D4_BAGLAM_8K_MADDE in s for s in md_all], bool)
    bag = S1["form"].isin(b2_D4_BAGLAM).to_numpy(bool) | (is8k & m202)
    dolu = S1["karar_gunu"].notna().to_numpy(bool)
    say["baglam_satir"] = int(bag.sum()); say["baglam_karar_gunu_bos"] = int((bag & ~dolu).sum())
    Bg = S1[bag & dolu]
    rb, okb = _takvim_satir(tak, Bg["karar_gunu"].to_numpy("datetime64[ns]"), tam=True)
    say["baglam_takvim_disi"] = int((~okb).sum())
    CSb = _cs_matris(T, N, rb[okb], Bg["sembol"].map(P["j"]).to_numpy(np.int64)[okb])
    # aday 8-K
    X = S1[is8k].copy()
    md = [md_all[k] for k in np.nonzero(is8k)[0]]
    say["8k_satir"] = int(len(X))
    has = np.array([b2_D4_MADDE in s for s in md], bool)
    yas = np.array([bool(s & set(b2_D4_YASAK)) for s in md], bool)
    say["8k_101"] = int(has.sum()); say["8k_101_yasak_madde"] = int((has & yas).sum())
    X = X[has & ~yas].copy()
    dolu = X["karar_gunu"].notna().to_numpy(bool)
    say["karar_gunu_bos"] = int((~dolu).sum())
    X = X[dolu].copy()
    r, ok = _takvim_satir(tak, X["karar_gunu"].to_numpy("datetime64[ns]"), tam=True)
    say["takvim_disi"] = int((~ok).sum())
    X = X[ok].copy(); X["satir"] = r[ok]; X["j"] = X["sembol"].map(P["j"]).astype(np.int64)
    i = X["satir"].to_numpy(np.int64); j = X["j"].to_numpy(np.int64)
    ctx = (CSb[i + 1, j] - CSb[np.maximum(i - b2_D4_GERI, 0), j]) > 0
    say["baglam_dustu"] = int(ctx.sum())
    X = X[~ctx].copy()
    sv = X["sembol"].map(sic).astype(float).to_numpy()
    fin = (sv >= b2_SIC_ALT) & (sv <= b2_SIC_UST)
    say["sic_finans_dustu"] = int(fin.sum()); say["sic_yok_kaldi"] = int(np.isnan(sv).sum())
    X = X[~fin].copy()
    g = P["gec"][X["satir"].to_numpy(np.int64), X["j"].to_numpy(np.int64)]
    say["t_gecersiz_dustu"] = int((~g).sum())
    X = X[g].copy()
    say["temiz_satir"] = int(len(X))
    X = X.sort_values(["j", "satir", "kabul_ny"], kind="mergesort")
    agg = X.groupby(["j", "satir"], sort=True).agg(sembol=("sembol", "first"), karar_gunu=("karar_gunu", "first"),
                                                     kabul_ny=("kabul_ny", "min"), items=("items", "first"),
                                                     accession=("accession", "first"), adet=("accession", "size"))
    tum = agg.reset_index()
    tum["t"] = P["tarih"][tum["satir"].to_numpy(np.int64)]
    tum = tum[["sembol", "t", "satir", "j", "karar_gunu", "kabul_ny", "items", "accession", "adet"]]
    say["temiz_gun"] = int(len(tum))
    tut = T6.t6_tekil(tum["satir"].to_numpy(np.int64), tum["j"].to_numpy(np.int64), P["ngec"], b2_TEKIL)
    tek = tum[tut].reset_index(drop=True)
    say["tekil"] = int(len(tek))
    return {"d4_tum": tum, "D4": tek, "haric_d4": tum[["sembol", "t"]].copy(), "sayim": say}


# ------------------------------------------------------------------ BÜTÜN OLAY TABLOLARI (getiri okunmaz)
def b2_olay_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], S: pd.DataFrame, B: pd.DataFrame,
                sic: Dict[str, float]) -> Tuple[Dict[str, Any], np.ndarray, np.ndarray, Dict[str, np.ndarray]]:
    HB, hsay = T6.t6_haber_matris(S, P["tarih"], P["j"])
    CS = T6._hb_cs(HB)
    t6 = T6.t6_olay_kur(P, K, HB)
    dus = b2_dusus_kur(P, K, HB, CS)
    d4 = b2_d4_kur(P, S, sic)
    ol = b2_isaret_olaylar(P, B, S)
    ICS = b2_isaret_cs(P, ol)
    H2 = t6["H2"].copy()
    fl = b2_isaret_bayrak(ICS, H2["satir"].to_numpy(), H2["j"].to_numpy())
    for k, v in fl.items():
        H2[k] = v
    tab = {"H2": H2, "haric_sic": t6["haric_sic"], "sicrama_tekil_n": int(len(t6["sicrama_tekil"])),
           "sicrama_tum_n": int(len(t6["sicrama_tum"])),
           "dusus_tum": dus["dusus_tum"], "dusus_tekil": dus["dusus_tekil"], "D2": dus["D2"], "D3": dus["D3"],
           "ARADA_dus": dus["ARADA"], "haric_dus": dus["haric_dus"],
           "d4_tum": d4["d4_tum"], "D4": d4["D4"], "haric_d4": d4["haric_d4"], "d4_sayim": d4["sayim"],
           "isaret_olay": ol, "haber_sayim": hsay}
    tab["haric_birlesik"] = pd.concat([tab["haric_sic"], tab["haric_dus"]], ignore_index=True)
    return tab, HB, CS, ICS


def b2_olcmeye_hazir(O: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray], h: int = b2_H) -> np.ndarray:
    """Getiri okumadan ölçülebilirlik: L evreni (t), t + h <= kesik satırı, geçerli giriş barı."""
    T = len(P["tarih"]); son = _son_satir(P)
    i = O["satir"].to_numpy(np.int64); j = O["j"].to_numpy(np.int64)
    ok = (i + h <= son) & (i + 1 < T)
    ii = np.where(ok, i, 0)
    ok &= K["ev"][ii, j] & P["gec"][np.minimum(ii + 1, T - 1), j]
    return ok


def _hucre_say(O: pd.DataFrame, P: Dict[str, Any], ok: np.ndarray) -> Dict[str, int]:
    T = len(P["tarih"])
    i = O["satir"].to_numpy(np.int64)[ok]
    hc = C._hucre(pd.Series(P["tarih"][np.minimum(i + 1, T - 1)]))
    return {ad: int((hc == ad).sum()) for ad in b2_HUCRE}


# ------------------------------------------------------------------ K10 (U17): ham kaynaktan elle doğrulama
def _ham_seri(veri: Dict[str, pd.DataFrame], s: str, tarih: pd.DatetimeIndex) -> pd.DataFrame:
    df = veri[s]
    return df[~df.index.duplicated(keep="last")].reindex(tarih)


def b2_k10(tab: Dict[str, Any], olay: Dict[str, pd.DataFrame], P: Dict[str, Any], S: pd.DataFrame,
           veri: Dict[str, pd.DataFrame], B: pd.DataFrame, seed: int = 10) -> List[Dict[str, Any]]:
    import gzip
    takv = P["tarih"].to_numpy("datetime64[ns]")
    cikmap = S.drop_duplicates("sembol").set_index("sembol")["cik"].to_dict()
    rng = np.random.default_rng(seed)
    out: List[Dict[str, Any]] = []
    for kod in ("D1", "D2", "D3", "D4"):
        O = olay[kod]
        for k in rng.choice(len(O), size=min(3, len(O)), replace=False):
            x = O.iloc[int(k)]; s = x["sembol"]; i = int(x["satir"]); cik = int(cikmap[s])
            ham = T6._ham_sec(cik)
            kg = [T6._karar_gunu_bagimsiz(a, takv) if isinstance(a, str) and a else None
                  for a in ham["acceptanceDateTime"]]
            ks = np.array([int(np.searchsorted(takv, v)) if v is not None else -10 ** 6 for v in kg])
            ham = ham.assign(fark=ks - i)
            df = _ham_seri(veri, s, P["tarih"])
            gun_t, gun_o = P["tarih"][i], P["tarih"][i - 1]
            acs = df["Adj Close"].where(df["Adj Close"] > 0).ffill().to_numpy(float)
            dvs = (df["Close"] * df["Volume"]).to_numpy(float)
            rec: Dict[str, Any] = {"kod": kod, "sembol": s, "cik": cik, "t": str(gun_t.date()),
                                   "ham": {"Close_t-1": float(df["Close"].iloc[i - 1]),
                                           "Close_t": float(df["Close"].iloc[i]),
                                           "AdjClose_t-1": float(df["Adj Close"].iloc[i - 1]),
                                           "AdjClose_t": float(df["Adj Close"].iloc[i]),
                                           "Volume_t": float(df["Volume"].iloc[i]),
                                           "High_t": float(df["High"].iloc[i]), "Low_t": float(df["Low"].iloc[i])}}
            gec_t = bool(df["Volume"].iloc[i] > 0 and df["High"].iloc[i] > df["Low"].iloc[i])
            fh = ham[ham["form"].isin(T6.t6_FH) & (ham["fark"] >= -12) & (ham["fark"] <= 1)]
            rec["ham_haber_t-12..t+1"] = [{"form": f, "kabul_utc": a, "satir_farki": int(d), "accession": ac}
                                          for f, a, d, ac in zip(fh["form"], fh["acceptanceDateTime"], fh["fark"],
                                                                 fh["accession"])]
            fd = set(int(v) for v in fh["fark"])
            grup_ham = "HABERLI" if (0 in fd or -1 in fd) else ("HABERSIZ" if not any(-5 <= f <= 0 for f in fd)
                                                               else "ARADA")
            if kod in ("D1", "D2", "D3"):
                r_ham = acs[i] / acs[i - 1] - 1.0
                w = dvs[i - 20:i]; w = w[np.isfinite(w)]
                dvo = (float(df["Close"].iloc[i]) * float(df["Volume"].iloc[i])) / float(np.median(w))
                lr = np.diff(np.log(acs[i - 61:i]))                  # satır i-60 .. i-1 getirileri
                lr = lr[np.isfinite(lr)]
                s60 = float(np.std(lr, ddof=1)) if len(lr) >= 40 else float("nan")
                esik = max(b2_DUS_MIN, b2_DUS_KAT * s60)
                if kod == "D1":
                    sart = r_ham >= max(T6.t6_SIC_MIN, T6.t6_SIC_KAT * s60) and gec_t and \
                        bool(df["Volume"].iloc[i - 1] > 0 and df["High"].iloc[i - 1] > df["Low"].iloc[i - 1]) \
                        and np.log1p(r_ham) <= C.IA_SICRAMA_LN
                else:
                    sart = r_ham <= -esik and gec_t
                sart = sart and dvo >= b2_DUS_DV
                rec.update({"r_t_ham": r_ham, "r_t_tablo": float(x["r_t"]), "dv_oran_ham": dvo,
                            "dv_oran_tablo": float(x["dv_oran"]), "s60_ham": s60, "s60_tablo": float(x["s60"]),
                            "sart_ham": bool(sart), "grup_ham": grup_ham, "grup_tablo": x.get("grup", None)})
                esit = bool(abs(r_ham - x["r_t"]) < 1e-9 and abs(dvo - x["dv_oran"]) < 1e-6 * dvo
                            and abs(s60 - x["s60"]) < 1e-9 and sart and grup_ham == x["grup"])
                if kod == "D1":
                    gb_ham = ham[ham["form"].isin(b2_GB_FORM) & (ham["fark"] >= -(b2_GB_PEN - 1)) & (ham["fark"] <= 0)]
                    bb = B[(B["sembol"] == s) & (B["oran"] > 0) & (B["oran"] < 1)]
                    br = np.searchsorted(takv, bb["tarih"].to_numpy("datetime64[ns]"), side="left")
                    tb_ham = bb[(br >= i - b2_TB_PEN + 1) & (br <= i)]
                    yakin8k = []
                    for _, b in tb_ham.iterrows():
                        fdt = pd.to_datetime(ham["acceptanceDateTime"], utc=True, errors="coerce").dt.tz_localize(None)
                        m8 = (ham["form"] == "8-K") & ((fdt - b["tarih"]).abs() <= pd.Timedelta(days=15))
                        yakin8k += [{"split_tarih": str(b["tarih"].date()), "oran": float(b["oran"]),
                                     "8k_kabul": a, "items": it}
                                    for a, it in zip(ham.loc[m8, "acceptanceDateTime"], ham.loc[m8, "items"])]
                    rec.update({"gb_ham": [{"form": f, "kabul_utc": a, "satir_farki": int(d)}
                                           for f, a, d in zip(gb_ham["form"], gb_ham["acceptanceDateTime"],
                                                              gb_ham["fark"])],
                                "tb_bolunme": [{"tarih": str(t.date()), "oran": float(o)}
                                               for t, o in zip(tb_ham["tarih"], tb_ham["oran"])],
                                "tb_cevresi_8k": yakin8k, "gb_tablo": bool(x["gb"]), "tb_tablo": bool(x["tb"])})
                    esit = esit and (len(gb_ham) > 0) == bool(x["gb"]) and (len(tb_ham) > 0) == bool(x["tb"]) \
                        and bool(x["isaret"])
                rec["esit"] = esit
            else:
                m8 = (ham["form"] == "8-K") & (ham["fark"] == 0)
                temiz = []
                for a, it, ac in zip(ham.loc[m8, "acceptanceDateTime"], ham.loc[m8, "items"], ham.loc[m8, "accession"]):
                    md = set(v.strip() for v in str(it).split(",") if v.strip())
                    if b2_D4_MADDE in md and not (md & set(b2_D4_YASAK)):
                        temiz.append({"kabul_utc": a, "items": it, "accession": ac})
                ctxm = (ham["fark"] >= -b2_D4_GERI) & (ham["fark"] <= 0) & (
                    ham["form"].isin(b2_D4_BAGLAM) | ((ham["form"] == "8-K") & ham["items"].astype(str).map(
                        lambda v: b2_D4_BAGLAM_8K_MADDE in [u.strip() for u in v.split(",")])))
                ana = os.path.join(b2_VERI, "sec_ham", f"CIK{cik:010d}.json.gz")
                sic_ham = None
                if os.path.exists(ana):
                    with gzip.open(ana, "rt", encoding="utf-8") as f:
                        sic_ham = json.load(f).get("sic")
                sicn = float(sic_ham) if sic_ham not in (None, "") else float("nan")
                rec.update({"temiz_8k_ham": temiz, "baglam_ham": [{"form": f, "satir_farki": int(d)} for f, d in
                                                                  zip(ham.loc[ctxm, "form"], ham.loc[ctxm, "fark"])],
                            "sic_ham": sic_ham, "gec_t": gec_t, "accession_tablo": x["accession"]})
                rec["esit"] = bool(len(temiz) > 0 and not ctxm.any() and gec_t
                                   and not (b2_SIC_ALT <= sicn <= b2_SIC_UST)
                                   and any(tt["accession"] == x["accession"] for tt in temiz))
            out.append(rec)
    return out


# ------------------------------------------------------------------ KOMUT: olay
def b2_olay() -> Dict[str, Any]:
    b2_kapi(); _dosya_gunlugu()
    t0 = time.time()
    sha = b2_panel_sha()
    P, K = _panel()
    S = b2_sec_oku(); B = b2_bolunme_oku(); sic = b2_sirket_sic()
    tab, HB, CS, ICS = b2_olay_kur(P, K, S, B, sic)
    # U4: H2'nin ölçülen kümesi kimlik_H2.csv ile %100 aynı (yalnız sembol, t kullanılır; getiri okunmaz)
    s_h2 = C.ia_satirlar(tab["H2"][["sembol", "t"]], h=b2_H, esik=b2_ESIK, haric=tab["haric_sic"],
                         haric_geri=b2_HARIC_GERI, P=P, sira=False)
    kim_olc = s_h2[["sembol", "t"]].copy(); say_h2 = dict(s_h2.attrs.get("sayim", {}))
    del s_h2
    kim_t6 = pd.read_csv(b2_T6_KIMLIK, parse_dates=["t"])
    a_ = set(zip(kim_olc["sembol"], pd.to_datetime(kim_olc["t"])))
    b_ = set(zip(kim_t6["sembol"], pd.to_datetime(kim_t6["t"])))
    h2_kontrol = {"olculen": len(a_), "kimlik_H2": len(b_), "ortak": len(a_ & b_), "yalniz_bu": len(a_ - b_),
                  "yalniz_t6": len(b_ - a_), "esit": a_ == b_}
    if not h2_kontrol["esit"]:
        raise B2Hata(f"U4: yeniden kurulan H2 kümesi kimlik_H2.csv ile aynı değil: {h2_kontrol}")
    H2 = tab["H2"]
    olc = np.array([(a, b) in a_ for a, b in zip(H2["sembol"], pd.to_datetime(H2["t"]))], bool)
    H2o = H2[olc].reset_index(drop=True)
    D1 = H2o[H2o["isaret"]].reset_index(drop=True)
    tab["H2_olculen"] = H2o; tab["D1"] = D1
    olay = {"D1": D1, "D2": tab["D2"], "D3": tab["D3"], "D4": tab["D4"]}
    oz: Dict[str, Any] = {"surum": b2_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "panel_sha256": sha,
                          "haber": {k: tab["haber_sayim"].get(k) for k in ("satir", "fh_satir", "haber_hucre",
                                                                           "takvim_disi")},
                          "h2_kontrol": h2_kontrol, "h2_cetvel_sayim": say_h2,
                          "sicrama_tum": tab["sicrama_tum_n"], "sicrama_tekil": tab["sicrama_tekil_n"],
                          "dusus_tum": int(len(tab["dusus_tum"])), "dusus_tekil": int(len(tab["dusus_tekil"])),
                          "dusus_grup": {g: int((tab["dusus_tekil"]["grup"] == g).sum())
                                         for g in ("HABERLI", "HABERSIZ", "ARADA")},
                          "d4": tab["d4_sayim"],
                          "isaret_olay": {k: int(len(v)) for k, v in tab["isaret_olay"].items()},
                          "tb_05_1_arasi_satir": int(((B["oran"] > 0.5) & (B["oran"] < 1)).sum()),
                          "tb_05_1_arasi_panel": int(((tab["isaret_olay"]["tb"]["oran"] > 0.5)).sum()),
                          "H2_isaret": {k: int(H2o[k].sum()) for k in ("tb", "tb05", "gb", "rs", "isaret", "isaret05")},
                          "H2_olculen": int(len(H2o)), "hipotez": {}}
    # ayna (T6 SIÇRAMA aynası) düşüş tanımı: yalnız sayım (bilgi)
    ay = b2_dusus_kur(P, K, HB, CS, ayna=True)
    oz["ayna_dusus"] = {"tum": int(len(ay["dusus_tum"])), "tekil": int(len(ay["dusus_tekil"])),
                        "D2": int(len(ay["D2"])), "D3": int(len(ay["D3"]))}
    tab["ayna"] = {"D2": ay["D2"], "D3": ay["D3"]}
    for kod, O in olay.items():
        ok = b2_olcmeye_hazir(O, P, K)
        oz["hipotez"][kod] = {"olay": int(len(O)), "sembol": int(O["sembol"].nunique()),
                              "olcmeye_hazir": int(ok.sum()), "hucre": _hucre_say(O, P, ok),
                              "yil": {str(k): int(v) for k, v in pd.to_datetime(O["t"]).dt.year.value_counts()
                                      .sort_index().items()}}
        if kod in ("D2", "D3"):
            lr = np.log1p(O["r_t"].to_numpy(float))
            bol_f = set(zip(B.loc[B["oran"] > 1, "sembol"], B.loc[B["oran"] > 1, "tarih"]))
            oz["hipotez"][kod]["veri_kuskusu_ln_alt_eksi_ln3"] = int((lr < -np.log(3.0)).sum())
            oz["hipotez"][kod]["ileri_bolunme_gunu"] = int(sum((s, pd.Timestamp(t)) in bol_f for s, t in
                                                               zip(O["sembol"], O["t"])))
            oz["hipotez"][kod]["r_t_le_-20"] = int((O["r_t"] <= -0.20).sum())
    # U4 / U11 sayımları
    oz["D1_kirilim"] = {"TB": int(D1["tb"].sum()), "GB": int(D1["gb"].sum()), "TB_ve_GB": int((D1["tb"] & D1["gb"]).sum()),
                        "RS": int(D1["rs"].sum()), "isaret05": int(D1["isaret05"].sum())}
    # ölçümde kullanılacak kalibrasyon ay ağırlıkları (getiri okunmaz)
    for kod, O in olay.items():
        ok = b2_olcmeye_hazir(O, P, K)
        ayl = pd.to_datetime(O.loc[ok, "t"]).dt.strftime("%Y-%m").value_counts().sort_index()
        oz["hipotez"][kod]["ay_agirlik"] = {str(k): int(v) for k, v in ayl.items()}
    _log.info("K10: ham fiyat dosyası okunuyor")
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    oz["k10"] = b2_k10(tab, olay, P, S, veri, B)
    oz["k10_esit"] = f"{sum(1 for x in oz['k10'] if x.get('esit'))} / {len(oz['k10'])}"
    del veri
    tab["olay"] = olay
    _pk_yaz(tab, "olay_tablolari.pkl")
    for kod, O in olay.items():
        O.drop(columns=[c for c in O.columns if c in ("kabul_ny",)], errors="ignore").to_csv(
            os.path.join(b2_SCR, f"olay_tablo_{kod}.csv"), index=False)
    oz["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(oz, os.path.join(b2_SCR, "olay_ozet.json"))
    _log.info("olay: D1 %d, D2 %d, D3 %d, D4 %d; H2 kontrol %s; K10 %s", len(D1), len(tab["D2"]), len(tab["D3"]),
              len(tab["D4"]), h2_kontrol["esit"], oz["k10_esit"])
    return oz


def _tablo() -> Dict[str, Any]:
    return _pk_oku("olay_tablolari.pkl")


def b2_haric(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    return tab[b2_HARIC_AD[b2_HIP[kod]["tur"]]]


def b2_olay_listesi(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    O = tab["olay"][kod]
    sut = [c for c in O.columns if c not in ("satir", "j")]
    return O[sut].copy()


# ------------------------------------------------------------------ İŞARETLİ EŞ KOLU (U11 b)
def b2_isaretli_es_cekirdek(R: np.ndarray, uygun: np.ndarray, kodlar: Dict[int, np.ndarray], j: int,
                            min_es: int = b2_ISARETLI_MIN_ES) -> Tuple[float, int, int]:
    """Tek olay: R (N,) pencere getirileri, uygun (N,) havuz ∩ İŞARET, kodlar {3,2,1: (N,) kova}; kendisi hariç;
    OYNxMOMxLIK -> OYNxMOM -> OYN düşüşü, en az min_es eş. Dönüş: (eş ortalaması, eş sayısı, düzey; 0 = yetersiz)."""
    for d in (3, 2, 1):
        kk = kodlar[d]
        if kk[j] < 0:
            continue
        m = uygun & (kk == kk[j])
        m[j] = False
        n = int(m.sum())
        if n >= min_es:
            return float(R[m].mean()), n, d
    return float("nan"), 0, 0


def b2_isaretli_es(s: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray], ICS: Dict[str, np.ndarray],
                   haric: pd.DataFrame) -> pd.DataFrame:
    takv = P["tarih"].to_numpy("datetime64[ns]"); T = len(takv)
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy().astype(np.int64)
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    hi, hj, _ = C._satir_esle(P, haric, "t")
    ok = (hi >= 0) & (hj >= 0)
    H = C._Havuz(P, K, ci, ce, hi[ok], hj[ok], b2_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    es_o = np.full(len(s), np.nan); es_n = np.zeros(len(s), np.int64); duz = np.zeros(len(s), np.int64)
    for k in range(len(s)):
        p = int(pos[k])
        uyg = H.maske[p] & b2_isaret_satir(ICS, int(ci[p]))
        es_o[k], es_n[k], duz[k] = b2_isaretli_es_cekirdek(H.R[p], uyg, {d: H.kod[d][p] for d in (3, 2, 1)}, int(j[k]))
    out = s[["sembol", "t", "giris_gunu", "r", "hucre", "ay"]].copy()
    out["es_ort"] = es_o; out["es_n"] = es_n; out["duzey"] = duz
    out["fark"] = out["r"] - out["es_ort"]
    return out[np.isfinite(out["fark"])].reset_index(drop=True)


# ------------------------------------------------------------------ KOMUT: test
def _yapay_veri() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame, Dict[str, float], Dict[str, Any]]:
    """Bilinen cevaplı yapay panel (U18 a). Satır numaraları takvim satırıdır (bütün semboller aynı takvim)."""
    tarih = pd.bdate_range("2014-01-02", periods=700)
    rng = np.random.default_rng(17)
    n = len(tarih)
    veri: Dict[str, pd.DataFrame] = {}

    def seri(lr: np.ndarray, hacim: np.ndarray, fiyat0: float = 20.0, esit: Tuple[int, ...] = ()) -> pd.DataFrame:
        c = fiyat0 * np.exp(np.cumsum(lr))
        o = np.r_[fiyat0, c[:-1]]
        h = np.maximum(o, c) * 1.002; l_ = np.minimum(o, c) * 0.998
        for k in esit:
            h[k] = l_[k] = c[k]; o[k] = c[k]
        return pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Adj Close": c, "Volume": hacim},
                            index=tarih)

    def taban(sd: float = 0.01, hac: float = 100_000.0) -> Tuple[np.ndarray, np.ndarray]:
        return rng.normal(0, sd, n), np.full(n, hac)

    def olay_(lr, v, satir, getiri, kat):
        lr = lr.copy(); v = v.copy(); lr[satir] = np.log(1 + getiri); v[satir] *= kat
        return lr, v

    # düşüşler (satır 300)
    lr, v = taban()
    for k in (300, 330, 361):
        lr, v = olay_(lr, v, k, -0.15, 5)
    veri["DA"] = seri(lr, v)
    for s in ("DB", "DC", "DD", "DE", "DF"):
        lr, v = taban(); lr, v = olay_(lr, v, 300, -0.15, 5); veri[s] = seri(lr, v)
    lr, v = taban(); lr, v = olay_(lr, v, 300, -0.06, 5); veri["NA"] = seri(lr, v)          # > -%8
    lr, v = taban(); lr, v = olay_(lr, v, 300, -0.15, 2); veri["NB"] = seri(lr, v)          # hacim x2
    lr, v = taban(0.08); lr, v = olay_(lr, v, 300, -0.15, 5); veri["NC"] = seri(lr, v)      # 3 x s60 > %15
    lr, v = taban(); lr, v = olay_(lr, v, 300, -0.15, 5); veri["ND"] = seri(lr, v, esit=(300,))   # t geçersiz
    lr, v = taban(); lr, v = olay_(lr, v, 300, -0.15, 5); v[299] = 0.0; veri["NE"] = seri(lr, v)  # t-1 geçersiz
    lr, v = taban(hac=10_000.0); lr, v = olay_(lr, v, 300, -0.15, 5); veri["NF"] = seri(lr, v)    # L evreni dışı
    # sıçramalar (D1 tabanı; habersiz)
    for s in ("JA", "JB", "JC"):
        lr, v = taban(); lr, v = olay_(lr, v, 300, 0.15, 5); veri[s] = seri(lr, v)
    # D4 sembolleri (olay yok, düz seri)
    d4s = ("KA", "KB", "KC", "KD", "KE", "KF", "KG", "KH", "KI", "KJ", "KK", "KL", "KM", "KN")
    for s in d4s:
        lr, v = taban()
        if s == "KH":
            v[400] = 0.0
        veri[s] = seri(lr, v)
    sat = [("DB", "8-K", 300, ""), ("DC", "10-Q", 297, ""), ("DD", "SC 13D", 294, ""), ("DE", "4", 300, ""),
           ("DF", "8-K", 299, ""),
           ("JB", "NT 10-K", 50, ""), ("JC", "NT 10-Q", 51, ""),
           ("KA", "8-K", 400, "1.01,9.01"), ("KB", "8-K", 400, "1.01,2.03"),
           ("KC", "8-K", 400, "1.01"), ("KC", "424B5", 395, ""),
           ("KD", "8-K", 400, "1.01"), ("KD", "424B5", 394, ""),
           ("KE", "8-K", 400, "1.01"), ("KE", "8-K", 398, "2.02,9.01"),
           ("KF", "8-K/A", 400, "1.01"), ("KG", "8-K", 400, "1.01"), ("KH", "8-K", 400, "1.01"),
           ("KI", "8-K", 400, "1.01"), ("KI", "8-K", 430, "1.01"), ("KI", "8-K", 461, "1.01,8.01"),
           ("KJ", "8-K", 400, "1.01"), ("KJ", "S-3ASR", 399, ""),
           ("KK", "8-K", 400, "11.01"), ("KL", "8-K", 400, " 1.01 , 8.01"), ("KM", "8-K", 400, "1.01"),
           ("KN", "8-K", 400, "1.01"), ("KN", "FWP", 400, "")]
    S = pd.DataFrame({"sembol": [x[0] for x in sat], "form": [x[1] for x in sat],
                      "karar_gunu": [tarih[x[2]] for x in sat], "items": [x[3] for x in sat], "cik": 1,
                      "accession": [f"a{k}" for k in range(len(sat))]})
    S["karar_gunu"] = S["karar_gunu"].astype("datetime64[ns]")
    S["kabul_ny"] = pd.to_datetime(S["karar_gunu"]).dt.tz_localize("America/New_York") + pd.Timedelta(hours=10)
    S["filingDate"] = S["karar_gunu"]
    # bölünme: JA ters bölünme, takvimde olmayan güne (Pazar) -> sonraki Pazartesi satırı
    pzt = [k for k in range(90, 140) if tarih[k].weekday() == 0][0]
    B = pd.DataFrame({"sembol": ["JA", "DA"], "tarih": [tarih[pzt] - pd.Timedelta(days=1), tarih[200]],
                      "oran": [0.1, 2.0]})
    B["tarih"] = B["tarih"].astype("datetime64[ns]")
    sic = {s: 3571.0 for s in veri}
    sic["KG"] = 6500.0; sic["KM"] = float("nan")
    bek = {"dusus_tum": sorted([("DA", 300), ("DA", 330), ("DA", 361), ("DB", 300), ("DC", 300), ("DD", 300),
                                ("DE", 300), ("DF", 300), ("NE", 300), ("NF", 300)]),
           "dusus_tekil": sorted([("DA", 300), ("DA", 361), ("DB", 300), ("DC", 300), ("DD", 300), ("DE", 300),
                                  ("DF", 300), ("NE", 300), ("NF", 300)]),
           "D2": sorted([("DA", 300), ("DA", 361), ("DD", 300), ("DE", 300), ("NE", 300), ("NF", 300)]),
           "D3": sorted([("DB", 300), ("DF", 300)]),
           "ARADA": [("DC", 300)],
           "ayna_tum": sorted([("DA", 300), ("DA", 330), ("DA", 361), ("DB", 300), ("DC", 300), ("DD", 300),
                               ("DE", 300), ("DF", 300)]),
           "d4_tum": sorted([("KA", 400), ("KD", 400), ("KI", 400), ("KI", 430), ("KI", 461), ("KJ", 400),
                             ("KL", 400), ("KM", 400)]),
           "D4": sorted([("KA", 400), ("KD", 400), ("KI", 400), ("KI", 461), ("KJ", 400), ("KL", 400), ("KM", 400)]),
           "H2_isaret": {"JA": {"tb": True, "gb": False}, "JB": {"tb": False, "gb": False},
                         "JC": {"tb": False, "gb": True}},
           "tb_satir": pzt}
    return veri, S, B, sic, bek


def b2_test_yapay() -> Dict[str, Any]:
    veri, S, B, sic, bek = _yapay_veri()
    P = C.ia_panel_kur(veri, ad="yapay_b2", kesik=None)
    K = C.ia_kova(P, b2_ESIK)
    tab, HB, CS, ICS = b2_olay_kur(P, K, S, B, sic)
    ay = b2_dusus_kur(P, K, HB, CS, ayna=True)

    def lst(df):
        return sorted((s, int(r)) for s, r in zip(df["sembol"], df["satir"]))
    gor = {"dusus_tum": lst(tab["dusus_tum"]), "dusus_tekil": lst(tab["dusus_tekil"]), "D2": lst(tab["D2"]),
           "D3": lst(tab["D3"]), "ARADA": lst(tab["ARADA_dus"]), "ayna_tum": lst(ay["dusus_tum"]),
           "d4_tum": lst(tab["d4_tum"]), "D4": lst(tab["D4"])}
    R: Dict[str, Any] = {"olay": {k: {"tuttu": gor[k] == bek[k], "gorulen": gor[k], "beklenen": bek[k]}
                                  for k in gor}}
    H2 = tab["H2"].set_index("sembol")
    h2b = {s: {"tb": bool(H2.loc[s, "tb"]), "gb": bool(H2.loc[s, "gb"])} for s in bek["H2_isaret"] if s in H2.index}
    R["olay"]["H2_isaret"] = {"tuttu": h2b == bek["H2_isaret"], "gorulen": h2b, "beklenen": bek["H2_isaret"]}
    tbs = tab["isaret_olay"]["tb"]
    R["olay"]["tb_takvim"] = {"tuttu": list(tbs["satir"]) == [bek["tb_satir"]] and list(tbs["sembol"]) == ["JA"],
                              "gorulen": list(zip(tbs["sembol"], tbs["satir"]))}
    # İŞARET pencereleri (sınırlar)
    T, N = len(P["tarih"]), len(P["sem"])
    cs = _cs_matris(T, N, np.array([100]), np.array([0]))
    w500 = [int(_pencere(cs, np.array([t]), np.array([0]), b2_TB_PEN)[0] > 0) for t in (99, 100, 599, 600)]
    w250 = [int(_pencere(cs, np.array([t]), np.array([0]), b2_GB_PEN)[0] > 0) for t in (99, 100, 349, 350)]
    R["pencere"] = {"tuttu": w500 == [0, 1, 1, 0] and w250 == [0, 1, 1, 0], "tb500": w500, "gb250": w250}
    # İŞARETLİ EŞ çekirdeği
    Rr = np.arange(10, dtype=float)
    uyg = np.array([1, 1, 1, 1, 1, 1, 0, 0, 1, 1], bool)
    k3 = np.array([0, 0, 0, 0, 0, 0, 0, 0, 1, 1]); k2 = np.zeros(10, int); k1 = np.zeros(10, int)
    a = b2_isaretli_es_cekirdek(Rr, uyg, {3: k3, 2: k2, 1: k1}, 0)       # k3 grubunda 0 hariç 5 eş: 1..5
    b = b2_isaretli_es_cekirdek(Rr, uyg, {3: k3, 2: k2, 1: k1}, 8)       # k3 grubunda 1 eş -> k2: 7 eş
    uyg2 = uyg.copy(); uyg2[5] = False
    c = b2_isaretli_es_cekirdek(Rr, uyg2, {3: k3, 2: k2, 1: k1}, 0)      # k3: 4 eş -> k2: 0 hariç 6 eş
    R["isaretli_es"] = {"tuttu": a == (3.0, 5, 3) and b == (float(np.mean([0, 1, 2, 3, 4, 5, 9])), 7, 2)
                        and c == (float(np.mean([1, 2, 3, 4, 8, 9])), 6, 2), "a": a, "b": b, "c": c}
    # BH
    bh = b2_bh({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.20})
    bh2 = b2_bh({"a": 0.03, "b": 0.5, "c": 0.6, "d": 0.7})      # 0,03 > 1 / 4 x 0,10
    R["bh"] = {"tuttu": [bh[k]["gecti"] for k in "abcd"] == [True, True, True, False]
               and [bh2[k]["gecti"] for k in "abcd"] == [False, False, False, False]}
    # bootstrap satır sırası bağımsızlığı (iş tanımı değişiklik a)
    rr = np.random.default_rng(4)
    gg = pd.to_datetime("2015-01-05") + pd.to_timedelta(rr.integers(0, 900, 400), unit="D")
    df = pd.DataFrame({"sembol": [f"S{k % 37}" for k in range(400)], "giris_gunu": gg,
                       "fark": rr.normal(0.01, 0.2, 400), "sira": rr.uniform(-0.5, 0.5, 400),
                       "r": rr.normal(0, 0.2, 400), "es_ort": 0.0})
    df["hucre"] = C._hucre(df["giris_gunu"])
    x1 = C.ia_karar_istatistigi(b2_sirala(df), yon="yukari", B=2000, seed=1)
    x2 = C.ia_karar_istatistigi(b2_sirala(df.sample(frac=1.0, random_state=3)), yon="yukari", B=2000, seed=1)
    x3 = C.ia_karar_istatistigi(df.sample(frac=1.0, random_state=3), yon="yukari", B=2000, seed=1)
    R["sira_bagimsiz"] = {"tuttu": (x1["ci_alt"], x1["ci_ust"], x1["p"]) == (x2["ci_alt"], x2["ci_ust"], x2["p"]),
                          "sirali": [x1["ci_alt"], x1["ci_ust"], x1["p"]],
                          "karisik_siralanmis": [x2["ci_alt"], x2["ci_ust"], x2["p"]],
                          "karisik_siralanmamis_bilgi": [x3["ci_alt"], x3["ci_ust"], x3["p"]]}
    R["gecti"] = bool(all(v["tuttu"] for v in R["olay"].values()) and R["pencere"]["tuttu"]
                      and R["isaretli_es"]["tuttu"] and R["bh"]["tuttu"] and R["sira_bagimsiz"]["tuttu"])
    return R


def _kume(df: pd.DataFrame, kt: pd.Timestamp, sut: Tuple[str, ...] = ()) -> List[Tuple]:
    d = df[pd.to_datetime(df["t"]) <= kt]
    return sorted(zip(d["sembol"], pd.to_datetime(d["t"]), *[d[c].tolist() for c in sut]))


def b2_test_kesme(kesimler=b2_KESIMLER, n_es: int = 30) -> Dict[str, Any]:
    """U18 b: fiyat dosyası fiziksel kesilir + bildirimler karar_gunu <= kesim + bölünmeler tarih <= kesim."""
    P, K = _panel()
    S = b2_sec_oku(); B = b2_bolunme_oku(); sic = b2_sirket_sic()
    tam, HB, CS, ICS = b2_olay_kur(P, K, S, B, sic)
    with open(C.IA_FIYAT, "rb") as f:
        d = pickle.load(f)["veri"]
    rng = np.random.default_rng(12)
    R: Dict[str, Any] = {}
    ok_hep = True
    for ks in kesimler:
        c = int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)
        kt = P["tarih"][c]
        kesik = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kesik, ad="kesme_b2", kesik=kt)
        Kk = C.ia_kova(Pk, b2_ESIK)
        Sk = S[S["karar_gunu"] <= kt]
        Bk = B[B["tarih"] <= kt]
        kk, _, _, _ = b2_olay_kur(Pk, Kk, Sk, Bk, sic)
        fark: Dict[str, Any] = {}
        for ad, sut in (("dusus_tum", ("r_t",)), ("dusus_tekil", ("grup",)), ("D2", ()), ("D3", ()),
                        ("d4_tum", ("accession",)), ("D4", ()), ("H2", ("tb", "gb", "rs", "isaret"))):
            ka, kb = _kume(tam[ad], kt, sut), _kume(kk[ad], kt, sut)
            if ad == "dusus_tum":
                e = len(ka) == len(kb) and all(a[:2] == b[:2] and abs(a[2] - b[2]) < 1e-12 for a, b in zip(ka, kb))
            else:
                e = ka == kb
            fark[ad] = {"tam": len(ka), "kesik": len(kb), "esit": bool(e)}
            ok_hep &= bool(e)
        es_fark = 0; es_n = 0
        for kod, hk in (("D2", "haric_dus"), ("D3", "haric_dus"), ("D4", "haric_d4")):
            kim = tam[kod][pd.to_datetime(tam[kod]["t"]) <= kt]
            kim = kim.sort_values(["t", "sembol"], kind="mergesort").tail(50)      # kesime en yakın 50 olay
            for k in rng.choice(len(kim), size=min(n_es // 3, len(kim)), replace=False):
                x = kim.iloc[int(k)]
                a = C.ia_es_adaylari(x["sembol"], x["t"], b2_ESIK, haric=tam[hk], P=P)
                b = C.ia_es_adaylari(x["sembol"], x["t"], b2_ESIK, haric=kk[hk], P=Pk)
                es_n += 1; es_fark += int(a != b)
        fark["es_aday"] = {"olay": es_n, "fark": es_fark}
        ok_hep &= es_fark == 0
        R[str(kt.date())] = fark
        _log.info("kesme %s: %s", kt.date(), json.dumps(C.ia_json_temiz(fark), ensure_ascii=False))
        del Pk, Kk, kesik, kk
    # sonraki bildirim / bölünme değişince (kaydırma): kesimden sonraki SEC karar günleri ve bölünmeler kaydırılır
    ks = pd.Timestamp(kesimler[1])
    Sx = S.copy()
    sonra = (Sx["karar_gunu"] > ks).to_numpy(bool)
    kay = pd.to_timedelta(rng.integers(-30, 31, int(sonra.sum())), unit="D")
    yeni = Sx.loc[sonra, "karar_gunu"] + kay
    Sx.loc[sonra, "karar_gunu"] = yeni.where(yeni > ks, Sx.loc[sonra, "karar_gunu"])
    Sx = Sx[Sx["karar_gunu"].isna() | Sx["karar_gunu"].isin(P["tarih"])]
    Bx = B.copy()
    bs = (Bx["tarih"] > ks).to_numpy(bool)
    Bx.loc[bs, "tarih"] = Bx.loc[bs, "tarih"] + pd.to_timedelta(rng.integers(1, 40, int(bs.sum())), unit="D")
    xx, _, _, _ = b2_olay_kur(P, K, Sx, Bx, sic)
    kay_d = {}; kay_ok = True
    for ad, sut in (("dusus_tekil", ("grup",)), ("D2", ()), ("D3", ()), ("d4_tum", ()), ("D4", ()),
                    ("H2", ("isaret",))):
        e = _kume(tam[ad], ks, sut) == _kume(xx[ad], ks, sut)
        kay_d[ad] = {"tam": len(_kume(tam[ad], ks)), "esit": bool(e)}
        kay_ok &= bool(e)
    R["sonraki_kaydirma"] = {"kesim": str(ks.date()), "kaydirilan_sec": int(sonra.sum()),
                             "kaydirilan_bolunme": int(bs.sum()), "ayrinti": kay_d, "gecti": bool(kay_ok)}
    R["gecti"] = bool(ok_hep and kay_ok)
    return R


def b2_test_gomulu(tab: Dict[str, Any], P, K) -> Dict[str, Any]:
    """U18 c: olaysız rastgele olaylarda beklenen yönde gömülü 10 puan (gerçek olay getirisi okunmaz)."""
    R: Dict[str, Any] = {}
    ok = True
    for kod, h in b2_HIP.items():
        n = int(min(max(len(tab["olay"][kod]), 100), 3000))
        ol = C.ia_rastgele_olaylar(n, seed=700 + h["no"], esik=b2_ESIK, h=b2_H, P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = b2_satir(ol, b2_haric(kod, tab), P, sira=False, ek=isr * et)
            ist = b2_ist(s, h["yon"])
            yak = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{isr * et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                              "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yak)}
        R[kod] = sonuc
        ok &= sonuc[f"etki_{isr * 0.10:+.2f}"]["beklenen_yonde_anlamli"]
    R["gecti"] = bool(ok)
    return R


def b2_test() -> Dict[str, Any]:
    b2_kapi(); _dosya_gunlugu()
    tab = _tablo()
    R: Dict[str, Any] = {"surum": b2_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    R["a_yapay"] = b2_test_yapay()
    _log.info("test (a) yapay: %s", R["a_yapay"]["gecti"])
    R["b_kesme"] = b2_test_kesme()
    _log.info("test (b) kesme: %s", R["b_kesme"]["gecti"])
    P, K = _panel()
    R["c_gomulu"] = b2_test_gomulu(tab, P, K)
    _log.info("test (c) gömülü: %s", R["c_gomulu"]["gecti"])
    R["gecti"] = bool(R["a_yapay"]["gecti"] and R["b_kesme"]["gecti"] and R["c_gomulu"]["gecti"])
    _jyaz(R, os.path.join(b2_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kalibrasyon (U13; plasebodan önce)
_b2_BELLEK: Dict[Any, Any] = {}


def b2_rastgele_kume(n: int, seed: int, ay_agirlik: Dict[str, int], P: Dict[str, Any], K: Dict[str, np.ndarray],
                     CSo: np.ndarray, h: int = b2_H, min_satir: int = b2_KAL_MIN_SATIR) -> pd.DataFrame:
    """Olaysız rastgele küme: ay = gerçek olayların t aylarından (sayıyla orantılı, iadeli); gün = o ayın uygun
    satırlarından; hisse = L evreni, t+1 geçerli bar, son 60 satırda kendi olay türü yok; (hisse, gün) tekrarsız."""
    rng = np.random.default_rng(seed)
    T = len(P["tarih"]); son = _son_satir(P)
    anah = ("ay_gun", h, P["_kimlik"])
    if anah not in _b2_BELLEK:
        ayl = P["tarih"].strftime("%Y-%m").to_numpy()
        satir = np.arange(T)
        uyg = (satir >= min_satir) & (satir + h <= son) & (satir + 1 < T)
        _b2_BELLEK[anah] = {a: satir[uyg & (ayl == a)] for a in np.unique(ayl)}
    gunler = _b2_BELLEK[anah]
    aylar = [a for a in sorted(ay_agirlik) if len(gunler.get(a, [])) > 0]
    if not aylar:
        raise B2Hata("kalibrasyon: ay ağırlığında uygun gün yok")
    w = np.array([ay_agirlik[a] for a in aylar], float); w /= w.sum()
    ay_sec = rng.choice(len(aylar), size=n * 3, p=w)
    secilen: set = set(); sat = []
    gb = _b2_BELLEK.setdefault(("uygun", id(CSo), P["_kimlik"]), {})
    k = 0
    while len(sat) < n and k < len(ay_sec):
        a = aylar[int(ay_sec[k])]; k += 1
        g = int(rng.choice(gunler[a]))
        if g not in gb:
            yakin = (CSo[g + 1] - CSo[max(g - b2_HARIC_GERI, 0)]) > 0
            gb[g] = np.flatnonzero(K["ev"][g] & P["gec"][g + 1] & ~yakin)
        uygun = gb[g]
        if len(uygun) == 0:
            continue
        jx = int(uygun[int(rng.integers(len(uygun)))])
        if (jx, g) in secilen:
            continue
        secilen.add((jx, g)); sat.append((P["sem"][jx], P["tarih"][g]))
    return pd.DataFrame(sat, columns=["sembol", "t"])


def b2_kalibrasyon_kod(kod: str, tekrar: int = b2_TEKRAR) -> Dict[str, Any]:
    b2_kapi(); _dosya_gunlugu()
    yt = os.path.join(b2_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise B2Hata("önce `test` komutu geçmeli")
    P, K = _panel(); tab = _tablo()
    oz = json.load(open(os.path.join(b2_SCR, "olay_ozet.json"), encoding="utf-8"))
    h = b2_HIP[kod]
    ay = oz["hipotez"][kod]["ay_agirlik"]
    n = int(min(oz["hipotez"][kod]["olcmeye_hazir"], b2_KAL_N_MAX))
    haric = b2_haric(kod, tab)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    CSo = _cs_matris(len(P["tarih"]), len(P["sem"]), hi[m], hj[m])
    isr = 1.0 if h["yon"] == "yukari" else -1.0
    kay = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0, "yanlis_aralik_kacinma": 0,
           "ters_hucre_yukari": 0, "ters_hucre_kacinma": 0, "ort_n": [], "ort_fark": [], "ay_kume": [],
           "yakala": {str(d): {"aday": 0, "aralik": 0} for d in b2_KAL_ETKI}, "gecerli_tekrar": 0}
    t0 = time.time()
    for r in range(tekrar):
        ol = b2_rastgele_kume(n, b2_KAL_TOHUM + 1000 * h["no"] + r, ay, P, K, CSo)
        s0 = b2_satir(ol, haric, P)
        if len(s0) < 10:
            continue
        kay["gecerli_tekrar"] += 1
        kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
        kay["ay_kume"].append(int(s0["ay"].nunique()))
        for yon in ("yukari", "kacinma"):
            ist = b2_ist(s0, yon)
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay[f"yanlis_aday_{yon}"] += 1
            if (yon == "yukari" and ist["ci_alt"] > 0) or (yon == "kacinma" and ist["ci_ust"] < 0):
                kay[f"yanlis_aralik_{yon}"] += 1
            if ist["ters_hucre"]:
                kay[f"ters_hucre_{yon}"] += 1
        for d in b2_KAL_ETKI:
            s1 = b2_satir(ol, haric, P, ek=isr * d)
            ist = b2_ist(s1, h["yon"])
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay["yakala"][str(d)]["aday"] += 1
            if (h["yon"] == "yukari" and ist["ci_alt"] > 0) or (h["yon"] == "kacinma" and ist["ci_ust"] < 0):
                kay["yakala"][str(d)]["aralik"] += 1
        if (r + 1) % 20 == 0:
            _log.info("kalibrasyon %s n=%d: %d / %d (%.0f sn); yanlış ADAY yukarı %d kaçınma %d", kod, n, r + 1,
                      tekrar, time.time() - t0, kay["yanlis_aday_yukari"], kay["yanlis_aday_kacinma"])
    g = max(kay["gecerli_tekrar"], 1)
    bek = "yukari" if h["yon"] == "yukari" else "kacinma"
    ters = "kacinma" if bek == "yukari" else "yukari"
    R = {"kod": kod, "yon": h["yon"], "n": n, "tekrar": tekrar, "gecerli_tekrar": kay["gecerli_tekrar"],
         "olculen_n_ortanca": float(np.median(kay["ort_n"])) if kay["ort_n"] else None,
         "ay_kume_ortanca": float(np.median(kay["ay_kume"])) if kay["ay_kume"] else None,
         "fark_ort_ortalama_puan": float(np.mean(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "fark_ort_sd_puan": float(np.std(kay["ort_fark"]) * 100) if kay["ort_fark"] else None,
         "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g, "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g,
         "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
         "yanlis_aralik_kacinma": kay["yanlis_aralik_kacinma"] / g,
         "ters_hucre_yukari": kay["ters_hucre_yukari"] / g, "ters_hucre_kacinma": kay["ters_hucre_kacinma"] / g,
         "yakala": {dd: {"aday": v["aday"] / g, "aralik": v["aralik"] / g} for dd, v in kay["yakala"].items()},
         "sure_sn": round(time.time() - t0, 1), "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
         "ay_kumelenmesi": "ölçülebilir olayların t ayları (U13)"}
    R["yanlis_aday_beklenen"] = R[f"yanlis_aday_{bek}"]; R["yanlis_aday_ters"] = R[f"yanlis_aday_{ters}"]
    R["kusurlu"] = bool(R["yanlis_aday_beklenen"] > b2_KAL_ESIK)
    R["ters_yon_uyari"] = bool(R["yanlis_aday_ters"] > b2_KAL_ESIK)
    _jyaz(R, os.path.join(b2_SCR, f"kalibrasyon_{kod}.json"))
    _log.info("kalibrasyon %s: %s", kod, json.dumps(C.ia_json_temiz(R), ensure_ascii=False))
    return R


def b2_kalibrasyon(kodlar: Optional[List[str]] = None, tekrar: int = b2_TEKRAR) -> Dict[str, Any]:
    kodlar = kodlar or list(b2_HIP)
    R = {k: b2_kalibrasyon_kod(k, tekrar) for k in kodlar}
    return R


def _kal_birlestir() -> Dict[str, Any]:
    out: Dict[str, Any] = {"surum": b2_SURUM, "cetvel": C.IA_SURUM, "h": b2_H, "B": b2_B, "tohum_bootstrap": b2_TOHUM,
                           "kural": "beklenen yönde yanlış ADAY > 0,05 -> ÖLÇÜLEMEDİ (CETVEL KUSURLU); ters yönde "
                                    "> 0,05 -> TERS etiketi verilmez (U13)", "hipotez": {}}
    for kod in b2_HIP:
        yol = os.path.join(b2_SCR, f"kalibrasyon_{kod}.json")
        if not os.path.exists(yol):
            raise B2Hata(f"önce `kalibrasyon` ({kod})")
        out["hipotez"][kod] = json.load(open(yol, encoding="utf-8"))
    _jyaz(out, b2_KAL_DOSYA)
    return out


# ------------------------------------------------------------------ KOMUT: plasebo (U14; gerçek sonuçtan ÖNCE)
def b2_plasebo() -> Dict[str, Any]:
    b2_kapi(); _dosya_gunlugu()
    yt = os.path.join(b2_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise B2Hata("önce `test` komutu geçmeli")
    KAL = _kal_birlestir()
    P, K = _panel(); tab = _tablo()
    R: Dict[str, Any] = {"surum": b2_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "kalibrasyon_kusurlu": {k: v["kusurlu"] for k, v in KAL["hipotez"].items()}}
    satir: Dict[str, pd.DataFrame] = {}
    for kod, h in b2_HIP.items():
        t0 = time.time()
        s = b2_satir(b2_olay_listesi(kod, tab), b2_haric(kod, tab), P)
        satir[kod] = s
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=b2_ESIK, haric=b2_haric(kod, tab), tekrar=b2_TEKRAR,
                       seed=b2_TOHUM_PL1, B=b2_B, P=P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
                  "hucre_n": {k: int(v) for k, v in s["hucre"].value_counts().items()},
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")}}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.3f temiz %s", kod, time.time() - t0, len(s),
                  pl1["pay"], pl1["yanlilik"], pl1["temiz"])
    # D4 PL2 dağılımı (gerçek FARK gizli: fark sütunu NaN kopyayla; gerçek - PL2 kos'ta)
    import iz_ara2_t5 as T5
    s4 = satir["D4"].copy(); s4["fark"] = np.nan
    t0 = time.time()
    pl2 = T5.t5_pl2(s4, "yukari", haric=tab["haric_d4"], mod="iki", uzak=b2_PL2_UZAK, esik=b2_ESIK,
                    haric_geri=b2_HARIC_GERI, tekrar=b2_TEKRAR, seed=b2_TOHUM_PL2, P=P, B=b2_B)
    R["D4"]["pl2_dagilim"] = {k: pl2.get(k) for k in ("ort", "pl2_tekrar_ort_sd", "pay_ayni_sirket",
                                                       "yanlilik_ayni_sirket", "aday_gun_ortanca", "tekrar",
                                                       "uzaklik_gecerli_bar", "mod")}
    _log.info("D4 PL2 dağılımı %.1f sn: %s", time.time() - t0, R["D4"]["pl2_dagilim"])
    _pk_yaz(satir, "satirlar.pkl")
    _jyaz(R, os.path.join(b2_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KARAR (U15)
def b2_karar(kod: str, ist: Dict[str, Any], pl1: Dict[str, Any], kal: Dict[str, Any],
             pl2: Optional[Dict[str, Any]], bh_gecti: Optional[bool]) -> Dict[str, Any]:
    h = b2_HIP[kod]; yukari = h["yon"] == "yukari"
    n = ist.get("n", 0) or 0
    alt, ust = ist.get("ci_alt"), ist.get("ci_ust")
    if not n or alt is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["olay yok"], "sartlar": {}}
    sart = {"aralik_beklenen": bool((alt > 0) if yukari else (ust < 0)),
            "ters_hucre_yok": not ist.get("ters_hucre"),
            "plasebo_temiz": bool(pl1.get("temiz")),
            "ilk10_haric_isaret_ayni": ist.get("ilk10_haric_isaret") == (1 if yukari else -1),
            "sira_ayni_yon": bool(ist.get("sira_ort") is not None and ((ist["sira_ort"] > 0) if yukari
                                                                        else (ist["sira_ort"] < 0))),
            "kalibrasyon_beklenen_temiz": not kal.get("kusurlu", True),
            "kalibrasyon_ters_temiz": not kal.get("ters_yon_uyari", True),
            "bh_gecti": bh_gecti}
    if pl2 is not None:
        sart["pl2_gercek_eksi_pl2_anlamli"] = bool(pl2.get("alt") is not None and pl2["alt"] > 0)
    anl_ters = (ust < 0) if yukari else (alt > 0)
    if n < b2_MIN_N:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {b2_MIN_N}"], "sartlar": sart}
    if not sart["kalibrasyon_beklenen_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["kalibrasyon 60 beklenen yönde yanlış ADAY > %5"],
                "sartlar": sart}
    if not sart["plasebo_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["PL1 kusurlu"], "sartlar": sart}
    if sart["aralik_beklenen"]:
        dusen = [k for k in ("ters_hucre_yok", "ilk10_haric_isaret_ayni", "sira_ayni_yon",
                             "pl2_gercek_eksi_pl2_anlamli") if k in sart and not sart[k]]
        if dusen:
            return {"karar": "EMARE", "neden": [f"düşen şart: {x}" for x in dusen], "sartlar": sart,
                    "aday_sartlari_tam": False}
        if not bh_gecti:
            return {"karar": "EMARE", "neden": ["BH (q 0,10) geçmedi"], "sartlar": sart, "aday_sartlari_tam": True,
                    "kullanilabilirlik_sorulur": False}
        if h.get("tavan") == "EMARE":
            return {"karar": "EMARE", "neden": ["hayatta kalma tavanı (iş tanımı: D2 en çok EMARE)"], "sartlar": sart,
                    "aday_sartlari_tam": True, "kullanilabilirlik_sorulur": True}
        return {"karar": "ADAY", "neden": [], "sartlar": sart, "aday_sartlari_tam": True,
                "kullanilabilirlik_sorulur": True}
    if anl_ters:
        if not sart["kalibrasyon_ters_temiz"]:
            return {"karar": "ÖLÇÜLEMEDİ", "neden": ["aralık ters yönde anlamlı ama kalibrasyon ters yönde > %5"],
                    "sartlar": sart}
        return {"karar": "TERS", "neden": [], "sartlar": sart}
    uc = ust if yukari else -alt
    if uc < b2_ANLAMLI:
        return {"karar": "TUTMADI", "neden": [f"beklenen uç {uc:.4f} < {b2_ANLAMLI}"], "sartlar": sart}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"aralık geniş (beklenen uç {uc:.4f} >= {b2_ANLAMLI})"], "sartlar": sart}


def _alt_ist(s: pd.DataFrame, m: np.ndarray, yon: str) -> Dict[str, Any]:
    m = np.asarray(m, bool)
    if m.sum() < 10:
        return {"n": int(m.sum())}
    x = b2_ist(s[m].reset_index(drop=True), yon)
    return {k: x.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                  "ilk10_haric_isaret")}


def _duzeltmesiz_kapanis(veri: Dict[str, pd.DataFrame], B: pd.DataFrame, s: pd.DataFrame) -> np.ndarray:
    """U7: t günü düzeltmesiz kapanış = Close_t x t'den SONRAKİ bütün bölünme oranlarının çarpımı."""
    out = np.full(len(s), np.nan)
    gb = {k: g for k, g in B.groupby("sembol")}
    for k, (sm, t) in enumerate(zip(s["sembol"], pd.to_datetime(s["t"]))):
        df = veri.get(sm)
        if df is None or t not in df.index:
            continue
        c = float(df.loc[t, "Close"]) if not isinstance(df.loc[t, "Close"], pd.Series) else float(df.loc[t, "Close"].iloc[-1])
        g = gb.get(sm)
        f = float(np.prod(g.loc[g["tarih"] > t, "oran"])) if g is not None else 1.0
        out[k] = c * f
    return out


def _d4_saat(s: pd.DataFrame) -> Dict[str, np.ndarray]:
    kab = pd.to_datetime(s["kabul_ny"])
    kab_n = kab.dt.tz_localize(None) if getattr(kab.dt, "tz", None) is not None else kab
    gun = kab_n.dt.normalize().astype("datetime64[ns]")
    kg = pd.to_datetime(s["t"]).astype("datetime64[ns]")
    gece = (gun < kg).to_numpy(bool)
    erken = (~gece) & ((kab_n.dt.hour * 60 + kab_n.dt.minute) < 9 * 60 + 30).to_numpy(bool)
    return {"gece": gece, "gunduz": ~gece, "gunduz_acilis_oncesi": erken}


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def b2_kos(zorla: bool = False) -> Dict[str, Any]:
    b2_kapi(); _dosya_gunlugu()
    isaret = os.path.join(b2_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise B2Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl", "test.json", "olay_ozet.json"):
        if not os.path.exists(os.path.join(b2_SCR, f)):
            raise B2Hata(f"önce `plasebo` komutu ({f} yok)")
    KAL = _kal_birlestir()
    sha = b2_panel_sha()
    with open(isaret, "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S"))
    t0 = time.time()
    P, K = _panel(); tab = _tablo()
    satir = _pk_oku("satirlar.pkl")
    PLJ = json.load(open(os.path.join(b2_SCR, "plasebo.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(b2_SCR, "olay_ozet.json"), encoding="utf-8"))
    TJ = json.load(open(os.path.join(b2_SCR, "test.json"), encoding="utf-8"))
    B = b2_bolunme_oku()
    S = b2_sec_oku()
    sic = b2_sirket_sic()
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    # İŞARET matrisleri (D1 İŞARETLİ EŞ kolu)
    ICS = b2_isaret_cs(P, tab["isaret_olay"])
    sonuc: Dict[str, Any] = {"surum": b2_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "on_kayit": "IZ_ARA2B_IS_TANIMI_2026-12-08.md (a4b9f76); IZ_ARA2B_KONTROL.md",
                             "panel_sha256": sha, "h": b2_H, "anlamli": b2_ANLAMLI, "esik_dv20": b2_ESIK, "B": b2_B,
                             "tohum": b2_TOHUM, "olay_ozet": {k: OZ.get(k) for k in (
                                 "h2_kontrol", "sicrama_tum", "sicrama_tekil", "dusus_tum", "dusus_tekil",
                                 "dusus_grup", "d4", "isaret_olay", "H2_isaret", "D1_kirilim", "ayna_dusus",
                                 "k10_esit")},
                             "test_gecti": TJ.get("gecti"), "kalibrasyon60": KAL["hipotez"], "hipotez": []}
    ist_d: Dict[str, Dict[str, Any]] = {}
    for kod, h in b2_HIP.items():
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(b2_SCR, f"olay_{kod}.csv"))
        s[["sembol", "t"]].to_csv(os.path.join(b2_SCR, f"kimlik_{kod}.csv"), index=False)
        ist_d[kod] = b2_ist(s, h["yon"])
        _log.info("%s n %d fark %.4f [%.4f; %.4f] p %.4f", kod, ist_d[kod]["n"], ist_d[kod]["fark_ort"],
                  ist_d[kod]["ci_alt"], ist_d[kod]["ci_ust"], ist_d[kod]["p"])
    bh = b2_bh({k: v.get("p") for k, v in ist_d.items()})
    # birleşik aile (bilgi): Devir 2 json'ları
    aile: Dict[str, Optional[float]] = {}
    for f, kodlar in (("iz_ara2_t5_sonuc.json", ("N1", "N2")), ("iz_ara2_t6_sonuc.json", ("H1", "H2", "H3", "H4")),
                      ("iz_ara2_t7_sonuc.json", ("V1",))):
        yol = os.path.join(b2_DIZIN, f)
        if os.path.exists(yol):
            J = json.load(open(yol, encoding="utf-8"))
            for hh in J.get("hipotez", []):
                if hh.get("kod") in kodlar:
                    aile[hh["kod"]] = hh.get("p")
    for k, v in ist_d.items():
        aile[k] = v.get("p")
    sonuc["bh_d1_d4"] = bh
    sonuc["bh_birlesik_aile_bilgi"] = {"p": aile, "m": len([v for v in aile.values() if v is not None]),
                                       "sonuc": b2_bh(aile)}
    pl2_d4 = None
    for kod, h in b2_HIP.items():
        s = satir[kod]; ist = ist_d[kod]
        haric = b2_haric(kod, tab)
        pl1 = PLJ[kod]["pl1"]
        pl2 = None
        if kod == "D4":
            import iz_ara2_t5 as T5
            pl2 = T5.t5_pl2(s, "yukari", haric=tab["haric_d4"], mod="iki", uzak=b2_PL2_UZAK, esik=b2_ESIK,
                            haric_geri=b2_HARIC_GERI, tekrar=b2_TEKRAR, seed=b2_TOHUM_PL2, P=P, B=b2_B)
            d0 = PLJ["D4"].get("pl2_dagilim", {})
            pl2["plasebo_adimiyla_ayni"] = bool(abs((pl2.get("pay_ayni_sirket") or 0) - (d0.get("pay_ayni_sirket") or 0))
                                                < 1e-12 and abs((pl2.get("yanlilik_ayni_sirket") or 0)
                                                                - (d0.get("yanlilik_ayni_sirket") or 0)) < 1e-9)
            pl2_d4 = pl2
        kb = b2_karar(kod, ist, pl1, KAL["hipotez"][kod], pl2, bh[kod]["gecti"])
        mut = _mutlak(s)
        port: Dict[str, Any]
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
            kul_ok = all(kul.values())
            karar = karar + (" (KULLANILABİLİR)" if kul_ok else " — OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL")
        ol = b2_olay_listesi(kod, tab).sort_values(["t", "sembol"], kind="mergesort").reset_index(drop=True)
        ot = C.ia_olasilik(ol[["sembol", "t"]], esik=b2_ESIK, ufuk=250, haric=haric, B=b2_B, seed=b2_TOHUM_OLAS, P=P)
        bilgi_ufuk = {}
        for hh in b2_BILGI_H:
            sb = b2_satir(b2_olay_listesi(kod, tab), haric, P, h=hh)
            bilgi_ufuk[str(hh)] = {k: v for k, v in _ist_ozet(b2_ist(sb, h["yon"])).items() if k != "hucreler"}
        sB = b2_satir(b2_olay_listesi(kod, tab), haric, P, esik=C.IA_ESIK_B)
        bk = {k: v for k, v in _ist_ozet(b2_ist(sB, h["yon"])).items() if k != "hucreler"} if len(sB) else {"n": 0}
        bilgi: Dict[str, Any] = {}
        if kod in ("D1", "D2", "D3"):
            su = b2_satir(b2_olay_listesi(kod, tab), tab["haric_birlesik"], P)
            bilgi["birlesik_dislama_sicrama_ve_dusus"] = {k: v for k, v in _ist_ozet(b2_ist(su, h["yon"])).items()
                                                          if k != "hucreler"}
        if kod == "D1":
            H2o = tab["H2_olculen"]
            isz = H2o[~H2o["isaret"]][[c for c in H2o.columns if c not in ("satir", "j")]]
            s_isz = b2_satir(isz, tab["haric_sic"], P)
            ist_isz = b2_ist(s_isz, "kacinma")
            bilgi["a_H2_isaretsiz"] = {k: v for k, v in _ist_ozet(ist_isz).items()}
            bilgi["a_D1_eksi_isaretsiz"] = T6.t6_h3(s["fark"].to_numpy(), s["ay"].to_numpy(),
                                                    s_isz["fark"].to_numpy(), s_isz["ay"].to_numpy(), B=b2_B,
                                                    seed=b2_TOHUM)
            bilgi["a_D1_eksi_isaretsiz"]["medyan_farki"] = float(s["fark"].median() - s_isz["fark"].median())
            bilgi["a_D1_eksi_isaretsiz"]["sira_farki"] = float(s["sira"].mean() - s_isz["sira"].mean())
            ie = b2_isaretli_es(s, P, K, ICS, tab["haric_sic"])
            ie = b2_sirala(ie)
            ie_ist = b2_ist(ie, "kacinma") if len(ie) else {"n": 0}
            bilgi["b_isaretli_es_kolu"] = {"n": int(len(ie)), "dusen_es_yetersiz": int(len(s) - len(ie)),
                                           "duzey": {str(k): int(v) for k, v in ie["duzey"].value_counts().items()},
                                           "es_n_medyan": float(ie["es_n"].median()) if len(ie) else None,
                                           **{k: ie_ist.get(k) for k in ("fark_ort", "fark_medyan", "ci_alt", "ci_ust",
                                                                         "p", "hucre_sayilari", "ilk10_haric_isaret")}}
            ie.to_csv(os.path.join(b2_SCR, "olay_D1_isaretli_es.csv"), index=False)
            oti = C.ia_olasilik(isz[["sembol", "t"]].sort_values(["t", "sembol"]), esik=b2_ESIK, ufuk=250,
                                haric=tab["haric_sic"], B=b2_B, seed=b2_TOHUM_OLAS, P=P)
            bilgi["c_olasilik_250"] = {"D1": {k: ot.get(k) for k in ("n", "p50_olay", "p50_es", "kat50", "kat50_alt",
                                                                       "kat50_ust", "p50_son_olay", "p50_son_es",
                                                                       "kat50_son")},
                                       "H2_isaretsiz": {k: oti.get(k) for k in ("n", "p50_olay", "p50_es", "kat50",
                                                                                 "kat50_alt", "kat50_ust",
                                                                                 "p50_son_olay", "p50_son_es",
                                                                                 "kat50_son")}}
            m05 = s["isaret05"].to_numpy(bool)
            bilgi["d_tb_05"] = {"tb_05_1_arasi_satir_bolunme": OZ.get("tb_05_1_arasi_satir"),
                                "tb_05_1_arasi_panel": OZ.get("tb_05_1_arasi_panel"),
                                "isaret05_olay": int(m05.sum()), "ist": _alt_ist(s, m05, "kacinma")}
            mrs = s["rs"].to_numpy(bool)
            h2rs = s_isz["rs"].to_numpy(bool)
            bilgi["e_rs"] = {"D1_rs": int(mrs.sum()), "D1_rs_ist": _alt_ist(s, mrs, "kacinma"),
                             "H2_isaretsiz_rs": int(h2rs.sum()), "H2_isaretsiz_rs_ist": _alt_ist(s_isz, h2rs, "kacinma")}
            bilgi["kirilim_TB_GB"] = {"yalniz_TB": _alt_ist(s, (s["tb"] & ~s["gb"]).to_numpy(bool), "kacinma"),
                                      "yalniz_GB": _alt_ist(s, (s["gb"] & ~s["tb"]).to_numpy(bool), "kacinma"),
                                      "ikisi": _alt_ist(s, (s["gb"] & s["tb"]).to_numpy(bool), "kacinma")}
            # K11 iç denetim: D1 satırları H2 satırlarının alt kümesi (aynı FARK)
            if os.path.exists(b2_T6_OLAY_H2):
                h2c = pd.read_csv(b2_T6_OLAY_H2, parse_dates=["t"])
                mm = s[["sembol", "t", "fark"]].merge(h2c[["sembol", "t", "fark"]], on=["sembol", "t"], how="left",
                                                      suffixes=("", "_t6"))
                bilgi["D1_H2_alt_kume"] = {"eslesen": int(mm["fark_t6"].notna().sum()), "n": int(len(mm)),
                                           "max_fark_sapma": float((mm["fark"] - mm["fark_t6"]).abs().max())}
        if kod in ("D2", "D3"):
            lr = np.log1p(s["r_t"].to_numpy(float))
            bol_f = set(zip(B.loc[B["oran"] > 1, "sembol"], B.loc[B["oran"] > 1, "tarih"]))
            kusku = (lr < -np.log(3.0)) | np.array([(a, pd.Timestamp(b)) in bol_f for a, b in zip(s["sembol"], s["t"])])
            bilgi["veri_kuskusu"] = {"olay": int(kusku.sum()), "haric_ist": _alt_ist(s, ~kusku, h["yon"])}
            ay_ol = tab["ayna"][kod]
            ay_ol = ay_ol[[c for c in ay_ol.columns if c not in ("satir", "j")]]
            sa = b2_satir(ay_ol, tab["haric_dus"], P)
            bilgi["ayna_tanim"] = {"tekil_olay": int(len(ay_ol)), **{k: v for k, v in _ist_ozet(b2_ist(sa, h["yon"])).items()
                                                                    if k != "hucreler"}}
        if kod == "D2":
            bilgi["r_t_le_-20"] = _alt_ist(s, (s["r_t"] <= -0.20).to_numpy(bool), "yukari")
            dk = _duzeltmesiz_kapanis(veri, B, s)
            bilgi["kapanis_5_dolar_alti_haric"] = {"alti_olay": int((dk < 5).sum()), "kapanis_bilinmeyen":
                                                   int(np.isnan(dk).sum()),
                                                   "ist": _alt_ist(s, ~(dk < 5), "yukari")}
        if kod == "D3":
            s_tur = s.copy()
            s_tur["satir"] = np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"),
                                             pd.to_datetime(s_tur["t"]).to_numpy("datetime64[ns]"))
            tur = T6.t6_haber_turu(S, s_tur, P["tarih"])
            bilgi["haber_turu"] = {tr: _alt_ist(s, tur == tr, "kacinma") for tr in ("BILANCO", "BIRLESME", "IHRAC",
                                                                                   "DIGER")}
            bilgi["haber_turu_sayim"] = {k: int(v) for k, v in pd.Series(tur).value_counts().items()}
            s2 = satir["D2"]
            x = T6.t6_h3(s2["fark"].to_numpy(), s2["ay"].to_numpy(), s["fark"].to_numpy(), s["ay"].to_numpy(),
                         B=b2_B, seed=b2_TOHUM)
            x["medyan_farki"] = float(s2["fark"].median() - s["fark"].median())
            x["sira_farki"] = float(s2["sira"].mean() - s["sira"].mean())
            bilgi["D2_eksi_D3"] = x
        if kod == "D4":
            T_ = len(P["tarih"])
            ii = np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), pd.to_datetime(s["t"]).to_numpy("datetime64[ns]"))
            jj = s["sembol"].map(P["j"]).to_numpy(np.int64)
            lik = (K["k3"][ii, jj] % 2 == 0)
            bilgi["lik_alt_yari"] = _alt_ist(s, lik, "yukari")
            bilgi["lik_ust_yari"] = _alt_ist(s, ~lik, "yukari")
            sa = _d4_saat(s)
            bilgi["gece"] = _alt_ist(s, sa["gece"], "yukari")
            bilgi["gunduz"] = _alt_ist(s, sa["gunduz"], "yukari")
            bilgi["gunduz_acilis_oncesi_sayi"] = int(sa["gunduz_acilis_oncesi"].sum())
            with np.errstate(invalid="ignore", divide="ignore"):
                tepki = P["ACf"][ii, jj] / P["ACf"][ii - 1, jj] - 1.0
                gece_ar = P["AO"][np.minimum(ii + 1, T_ - 1), jj] / P["ACf"][ii, jj] - 1.0
            bilgi["olay_gunu_tepkisi"] = {"ort": float(np.nanmean(tepki)), "medyan": float(np.nanmedian(tepki)),
                                          "pozitif_pay": float(np.nanmean(tepki > 0))}
            bilgi["gece_araligi"] = {"ort": float(np.nanmean(gece_ar)), "medyan": float(np.nanmedian(gece_ar))}
            bilgi["tepki_pozitif"] = _alt_ist(s, tepki > 0, "yukari")
            bilgi["tepki_sifir_alti"] = _alt_ist(s, ~(tepki > 0), "yukari")
            bilgi["adet_birden_cok_8k"] = int((s["adet"] > 1).sum()) if "adet" in s.columns else None
        k = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "ufuk": b2_H, "n": ist["n"],
             "tekil_olay": OZ["hipotez"][kod]["olay"], "sayim": PLJ[kod]["sayim"], "kova_duzey": PLJ[kod]["kova_duzey"],
             "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
             "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
             "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
             "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
             "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
             "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
             "sicrama_haric": ist.get("sicrama_haric"), "pl1": pl1,
             "pl2": pl2 if pl2 is not None else {"not": "UYGULANMAZ (iş tanımında yalnız D4)"},
             "doz_rho": None, "doz": {"not": "UYGULANMAZ (iş tanımında doz yok)"},
             "kalibrasyon60": {x: KAL["hipotez"][kod].get(x) for x in ("n", "yanlis_aday_yukari", "yanlis_aday_kacinma",
                                                                       "yakala", "kusurlu", "ters_yon_uyari")},
             "bh": bh[kod], "mutlak": mut, "olasilik": ot, "portfoy": port, "kullanilabilirlik": kul,
             "bilgi_ufuk": bilgi_ufuk, "B_kolu": bk, "bilgi": bilgi,
             "oneri_karar": karar, "oneri_neden": kb["neden"], "karar_sartlari": kb.get("sartlar")}
        sonuc["hipotez"].append(k)
        _log.info("%s karar %s (%s)", kod, karar, kb["neden"])
    del veri
    sonuc["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(sonuc, b2_SONUC)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def b2_dogrula() -> Dict[str, Any]:
    if not os.path.exists(b2_SONUC):
        raise B2Hata("önce `kos`")
    Sj = json.load(open(b2_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    tab = _tablo()
    R: Dict[str, Any] = {}
    for h in Sj["hipotez"]:
        kod = h["kod"]
        d = pd.read_csv(os.path.join(b2_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in b2_HUCRE:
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
        haric = b2_haric(kod, tab)
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=b2_ESIK, haric=haric)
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
                          and R[k]["n_yeniden"] == R[k]["n_json"] for k in b2_HIP))
    _jyaz(R, os.path.join(b2_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_b2(_once=_CK_ONCE_B2, _dosya="iz_ara2b.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_B2", {})
    atla = ("_CK_ONCE_B2", "_CK_KAYIT_B2", "_cakisma_kontrol_b2", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "hashlib", "logging", "argparse", "annotations", "Any",
           "Dict", "List", "Optional", "Tuple", "C", "T6", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_b2()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 2b: D1 - D4")
    ap.add_argument("komut", choices=["olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    ap.add_argument("--kod", default=None, help="kalibrasyon için hipotez (D1 / D2 / D3 / D4); boş = hepsi")
    ap.add_argument("--tekrar", type=int, default=b2_TEKRAR)
    a = ap.parse_args(argv)
    try:
        if a.komut == "kalibrasyon":
            R = b2_kalibrasyon([a.kod] if a.kod else None, a.tekrar)
        else:
            f = {"olay": b2_olay, "test": b2_test, "plasebo": b2_plasebo, "kos": b2_kos, "dogrula": b2_dogrula}[a.komut]
            R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut in ("test", "dogrula") and not R.get("gecti"):
            return 3
        return 0
    except (B2Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
