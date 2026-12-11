# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 — T6 HABER / MANİPÜLASYON (iş tanımı arastirma_cikti/iz_ara/IZ_ARA2_IS_TANIMI_2026-12-08.md,
bölüm 3 'T6'; ön kayıt commit 0abdd56). Uygulama ayrıntıları ölçümden önce IZ_ARA2_T6_KONTROL.md'de (V1 - V18).

Önek `t6_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py 1.1, değiştirilmeden) ve T0 verisiyle
(IA_SCR/veri2/sec_tum.parquet; fiyat paneli ia_panel_yukle).

  HABER(d)  = F_H formunda (30 ad) karar_gunu == d olan bildirim var (sembol başı).
  SIÇRAMA t = r_t >= max(0,08; 3 x s60) VE DV_t >= 3 x DV20(t-1) VE t, t-1 geçerli bar VE L evreni (t)
              VE x3 veri kuşkusu yok. Sembol başına ilk, sonraki 60 geçerli bar atlanır (gruplamadan ÖNCE).
  H1 HABERLİ SIÇRAMA DEVAMI   [yukarı;  60]  HABER(t) ya da HABER(t-1)
  H2 HABERSİZ SIÇRAMA DÖNÜŞÜ  [kaçınma; 60]  t-5 .. t hiç HABER yok      (ARADA: yalnız t-5 .. t-2; sayılır)
  H3 FARK                     [yukarı]       ort FARK(H1) - ort FARK(H2); PL-H3 ay içi etiket karıştırma
  H4 SESSİZ BİRİKİM           [yukarı;  60]  DV10 >= 3 x DVR, |10 gün getiri| <= %5, sessiz, t-12 .. t haber yok

SIRA (değişmez): kontrol kapısı -> olay -> test -> plasebo -> kos (bir kez) -> dogrula.
Komutlar:  python -I iz_ara2_t6.py olay | test | plasebo | kos | dogrula
"""
from __future__ import annotations

_CK_ONCE_T6 = {k: id(v) for k, v in globals().items()}

import os
import sys
import glob
import gzip
import json
import time
import heapq
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

t6_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t6_REPO = os.path.abspath(os.path.join(t6_DIZIN, "..", ".."))
if t6_DIZIN not in sys.path:
    sys.path.insert(0, t6_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

t6_SURUM = "iz_ara2_t6 1.0 (2026-12-08)"
t6_SCR = os.path.join(C.IA_SCR, "t6")
t6_VERI = os.path.join(C.IA_SCR, "veri2")
t6_KONTROL = os.path.join(t6_DIZIN, "IZ_ARA2_T6_KONTROL.md")
t6_SONUC = os.path.join(t6_DIZIN, "iz_ara2_t6_sonuc.json")
t6_ESIK = C.IA_ESIK_L              # V1: L evreni 500 bin $
t6_H = 60                          # birincil ufuk
t6_BILGI_H = (20, 250)
t6_ANLAMLI = 0.05
t6_MIN_N = 100
t6_FH = ("8-K", "8-K/A", "6-K", "6-K/A", "425", "SC TO-T", "SC TO-I", "SC 14D9", "SC 13D", "SC 13D/A",
         "SCHEDULE 13D", "SCHEDULE 13D/A", "10-Q", "10-Q/A", "10-K", "10-K/A", "20-F", "40-F", "424B1", "424B2",
         "424B3", "424B4", "424B5", "S-1", "S-3", "F-1", "F-3", "DEF 14A", "DEFA14A", "PREM14A")
t6_SIC_MIN = 0.08
t6_SIC_KAT = 3.0
t6_SIC_DV = 3.0
t6_TEKIL = 60                      # atlanan geçerli bar sayısı (V4)
t6_GRUP_GERI = 5                   # HABERSİZ: t-5 .. t
t6_H4_KAT = 3.0
t6_H4_FIYAT = 0.05
t6_H4_SESSIZ = 3.0
t6_H4_HABER = 12                   # t-12 .. t
t6_H4_DVR_GEC = 40
t6_H4_DV10_MIN = 8
t6_TEKRAR = 200
t6_B = C.IA_B
t6_TOHUM_H3 = 20261208
t6_TOHUM_PLH3 = 31
t6_TOHUM_PORT = 41
t6_TOHUM_KAR = 43
t6_YUVA = 10
t6_HUCRE = tuple(h[0] for h in C.IA_HUCRELER)
t6_TUR = {"BIRLESME": ("425", "SC TO-T", "SC TO-I", "SC 14D9", "PREM14A"),
          "BILANCO": ("10-Q", "10-Q/A", "10-K", "10-K/A", "20-F", "40-F"),
          "IHRAC": ("424B1", "424B2", "424B3", "424B4", "424B5", "S-1", "S-3", "F-1", "F-3")}

t6_HIP: Dict[str, Dict[str, Any]] = {
    "H1": {"ad": "HABERLİ SIÇRAMA DEVAMI", "yon": "yukari", "grup": "HABERLI", "doz": None},
    "H2": {"ad": "HABERSİZ SIÇRAMA DÖNÜŞÜ", "yon": "kacinma", "grup": "HABERSIZ", "doz": None},
    "H4": {"ad": "SESSİZ BİRİKİM", "yon": "yukari", "grup": None, "doz": "doz"},
}

_log = logging.getLogger("iz_ara2_t6")
if not _log.handlers:
    _h6 = logging.StreamHandler(sys.stderr)
    _h6.setFormatter(logging.Formatter("%(asctime)s t6 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h6)
    _log.setLevel(logging.INFO)


class T6Hata(RuntimeError):
    """T6 ölçüm hatası (girdi / sıra / veri)."""


def _dosya_gunlugu() -> None:
    os.makedirs(t6_SCR, exist_ok=True)
    yol = os.path.join(t6_SCR, "t6.log")
    if not any(isinstance(h, logging.FileHandler) and getattr(h, "baseFilename", "") == yol for h in _log.handlers):
        fh = logging.FileHandler(yol, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s t6 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
        _log.addHandler(fh)


# ------------------------------------------------------------------ KAPI / VERİ
def t6_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t6_REPO not in sys.path:
        sys.path.insert(0, t6_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t6_KONTROL)


def t6_sec_oku() -> pd.DataFrame:
    yol = os.path.join(t6_VERI, "sec_tum.parquet")
    if not os.path.exists(yol):
        raise T6Hata(f"sec_tum.parquet yok: {yol}")
    S = pd.read_parquet(yol, columns=["sembol", "cik", "form", "filingDate", "kabul_ny", "karar_gunu", "items",
                                      "accession"])
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    return S


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".gecici"
    json.dump(C.ia_json_temiz(obj), open(gec, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _pk_yaz(obj: Any, ad: str) -> None:
    yol = os.path.join(t6_SCR, ad); gec = yol + ".gecici"
    pickle.dump(obj, open(gec, "wb")); os.replace(gec, yol)


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(t6_SCR, ad)
    if not os.path.exists(yol):
        raise T6Hata(f"{ad} yok (önceki komut koşulmadı)")
    return pickle.load(open(yol, "rb"))


# ------------------------------------------------------------------ HABER MATRİSİ (V2)
def t6_haber_matris(S: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int]) -> Tuple[np.ndarray, Dict]:
    """HB[satır, sütun] = o sembolün F_H formunda, karar günü o satır olan bildirimi var. Yalnız sec_tum satırları."""
    T, N = len(tarih), len(jmap)
    say: Dict[str, Any] = {"satir": int(len(S))}
    fh = S["form"].isin(t6_FH).to_numpy(bool)
    dolu = S["karar_gunu"].notna().to_numpy(bool)
    ic = S["sembol"].isin(jmap.keys()).to_numpy(bool)
    say["fh_satir"] = int(fh.sum()); say["fh_satir_karar_gunu_bos"] = int((fh & ~dolu).sum())
    say["fh_disi_satir"] = int((~fh).sum()); say["panel_disi_sembol_satir"] = int((~ic).sum())
    X = S[fh & dolu & ic]
    takv = tarih.to_numpy("datetime64[ns]")
    kg = X["karar_gunu"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, kg, side="left")
    ok = (i < T)
    ok[ok] = takv[i[ok]] == kg[ok]
    say["takvim_disi"] = int((~ok).sum())
    j = X["sembol"].map(jmap).to_numpy(np.int64)
    HB = np.zeros((T, N), bool)
    HB[i[ok], j[ok]] = True
    say["haber_hucre"] = int(HB.sum())
    say["form_satir"] = {f: int(v) for f, v in X["form"].value_counts().items()}
    return HB, say


def _hb_cs(HB: np.ndarray) -> np.ndarray:
    """CS[k] = HB satır 0 .. k-1 toplamı (öne sıfır satır)."""
    cs = np.zeros((HB.shape[0] + 1, HB.shape[1]), np.int32)
    np.cumsum(HB, axis=0, dtype=np.int32, out=cs[1:])
    return cs


def _hb_aralik(CS: np.ndarray, i: np.ndarray, j: np.ndarray, geri: int, ileri_geri: int) -> np.ndarray:
    """HB satır i-geri .. i-ileri_geri (dahil) toplamı."""
    a = np.maximum(i - geri, 0); b = i - ileri_geri + 1
    return CS[b, j] - CS[a, j]


# ------------------------------------------------------------------ SIÇRAMA (V3 - V5)
def t6_sicrama_maske(P: Dict[str, Any], K: Dict[str, np.ndarray]) -> np.ndarray:
    """Gün x sembol: SIÇRAMA tanımını sağlayan (tekilleştirme öncesi). Yalnız satır t ve öncesi kullanılır."""
    A = P["ACf"]; gec = P["gec"]; DV = P["DV"]
    T = A.shape[0]
    m = np.zeros(A.shape, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = A[1:] / A[:-1] - 1.0
        lr = np.log(A[1:] / A[:-1])
        s60 = P["oyn60"][:-1]                       # t-60 .. t-1
        dvb = P["dv20"][:-1]                        # t-20 .. t-1
        esik_r = np.maximum(t6_SIC_MIN, t6_SIC_KAT * s60)   # NaN s60 -> NaN -> karşılaştırma yanlış
        mm = gec[1:] & gec[:-1] & (r >= esik_r) & (DV[1:] >= t6_SIC_DV * dvb) & K["ev"][1:] \
            & ~(lr > C.IA_SICRAMA_LN) & np.isfinite(r) & np.isfinite(dvb)
    m[1:] = mm
    m[:1] = False
    assert m.shape[0] == T
    return m


def t6_tekil(rows: np.ndarray, cols: np.ndarray, ngec: np.ndarray, ara: int = t6_TEKIL) -> np.ndarray:
    """Sembol başına zaman sırasıyla; tutulan son olaydan sonraki `ara` geçerli bar atlanır
    (aday ancak ngec[aday] - ngec[son] >= ara + 1 ise tutulur). Girdi sırası (sütun, satır) olmalı."""
    tut = np.zeros(len(rows), bool)
    son_j, son_g = -1, -10 ** 9
    for k in range(len(rows)):
        j = int(cols[k]); g = int(ngec[rows[k], j])
        if j != son_j:
            tut[k] = True; son_j, son_g = j, g
        elif g - son_g >= ara + 1:
            tut[k] = True; son_g = g
    return tut


def t6_grup(HB: np.ndarray, i: np.ndarray, j: np.ndarray, CS: Optional[np.ndarray] = None) -> np.ndarray:
    """HABERLI / HABERSIZ / ARADA (yalnız t-5 .. t)."""
    CS = _hb_cs(HB) if CS is None else CS
    haberli = HB[i, j] | HB[np.maximum(i - 1, 0), j]
    h05 = _hb_aralik(CS, i, j, t6_GRUP_GERI, 0)
    out = np.where(haberli, "HABERLI", np.where(h05 == 0, "HABERSIZ", "ARADA"))
    return out.astype(object)


def t6_h4_maske(P: Dict[str, Any], K: Dict[str, np.ndarray], HB: np.ndarray,
                CS: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:
    """Gün x sembol: H4 şartını sağlayan günler (tekilleştirme öncesi) ve doz = DV10 / DVR (V6)."""
    A = P["ACf"]; gec = P["gec"]; DV = P["DV"]
    T, N = A.shape
    DVd = pd.DataFrame(np.where(np.isfinite(DV), DV, np.nan))
    dv10 = DVd.rolling(10, min_periods=t6_H4_DV10_MIN).median().to_numpy()
    dv60 = DVd.rolling(60, min_periods=1).median().to_numpy()            # satır k: k-59 .. k
    g60 = pd.DataFrame(gec.astype(np.float32)).rolling(60, min_periods=1).sum().to_numpy()
    dvr = np.full((T, N), np.nan); gr = np.zeros((T, N))
    dvr[11:] = dv60[:-11]; gr[11:] = g60[:-11]                         # t-70 .. t-11
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full((T, N), np.nan); lr[1:] = np.log(A[1:] / A[:-1])
    mx = pd.DataFrame(np.abs(lr)).rolling(10, min_periods=10).max().to_numpy()   # t-9 .. t
    s = np.full((T, N), np.nan); s[11:] = P["oyn60"][:-11]               # t-70 .. t-11
    f10 = np.full((T, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        f10[10:] = A[10:] / A[:-10] - 1.0
    CS = _hb_cs(HB) if CS is None else CS
    hab = np.zeros((T, N), np.int32)
    lo = np.maximum(np.arange(T) - t6_H4_HABER, 0)
    hab[:] = CS[np.arange(T) + 1] - CS[lo]                                # t-12 .. t
    with np.errstate(invalid="ignore", divide="ignore"):
        m = gec & np.isfinite(dv10) & np.isfinite(dvr) & (gr >= t6_H4_DVR_GEC) & (dv10 >= t6_H4_KAT * dvr) \
            & (np.abs(f10) <= t6_H4_FIYAT) & (mx < t6_H4_SESSIZ * s) & (hab == 0) & K["ev"]
        doz = dv10 / dvr
    return m, doz


def t6_olay_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], HB: np.ndarray) -> Dict[str, Any]:
    """Bütün olay tabloları (fiyat SONRASI okunmaz; yalnız satır t ve öncesi). Dönüş: sicrama_tum, sicrama_tekil
    (grup sütunlu), H1, H2, ARADA, h4_tum, H4, haric_sic, haric_h4 ve sayımlar."""
    sem = np.array(P["sem"], dtype=object); tar = P["tarih"]
    CS = _hb_cs(HB)
    m = t6_sicrama_maske(P, K)
    cols, rows = np.nonzero(m.T)                       # sütun, sonra satır sırası
    A = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        rt = A[rows, cols] / A[rows - 1, cols] - 1.0
        dvo = P["DV"][rows, cols] / P["dv20"][rows - 1, cols]
    tum = pd.DataFrame({"sembol": sem[cols], "t": tar[rows], "satir": rows.astype(np.int64),
                        "j": cols.astype(np.int64), "r_t": rt, "dv_oran": dvo, "s60": P["oyn60"][rows - 1, cols]})
    tut = t6_tekil(rows, cols, P["ngec"])
    tek = tum[tut].reset_index(drop=True)
    tek["grup"] = t6_grup(HB, tek["satir"].to_numpy(), tek["j"].to_numpy(), CS)
    m4, doz = t6_h4_maske(P, K, HB, CS)
    c4, r4 = np.nonzero(m4.T)
    h4t = pd.DataFrame({"sembol": sem[c4], "t": tar[r4], "satir": r4.astype(np.int64), "j": c4.astype(np.int64),
                        "doz": doz[r4, c4]})
    t4 = t6_tekil(r4, c4, P["ngec"])
    h4 = h4t[t4].reset_index(drop=True)
    # V17 bilgi: fiyat düzeyi oranı (ortanca ACf t-9 .. t / t-70 .. t-11) ve yaklaşık pay hacmi oranı
    fd = np.full(len(h4), np.nan)
    for k, (i, j) in enumerate(zip(h4["satir"].to_numpy(), h4["j"].to_numpy())):
        with np.errstate(invalid="ignore", divide="ignore"):
            fd[k] = np.nanmedian(A[i - 9:i + 1, j]) / np.nanmedian(A[max(i - 70, 0):i - 10, j])
    h4["fiyat_duzey"] = fd
    with np.errstate(invalid="ignore", divide="ignore"):
        h4["pay_hacmi_yaklasik"] = h4["doz"] / fd
    out = {"sicrama_tum": tum, "sicrama_tekil": tek,
           "H1": tek[tek["grup"] == "HABERLI"].reset_index(drop=True),
           "H2": tek[tek["grup"] == "HABERSIZ"].reset_index(drop=True),
           "ARADA": tek[tek["grup"] == "ARADA"].reset_index(drop=True),
           "h4_tum": h4t, "H4": h4,
           "haric_sic": tum[["sembol", "t"]].copy(), "haric_h4": h4t[["sembol", "t"]].copy()}
    out["sayim"] = {"sicrama_tum": int(len(tum)), "sicrama_tekil": int(len(tek)),
                    "HABERLI": int((tek["grup"] == "HABERLI").sum()), "HABERSIZ": int((tek["grup"] == "HABERSIZ").sum()),
                    "ARADA": int((tek["grup"] == "ARADA").sum()), "h4_tum": int(len(h4t)), "H4": int(len(h4))}
    return out


def t6_haber_turu(S: pd.DataFrame, olay: pd.DataFrame, tarih: pd.DatetimeIndex) -> np.ndarray:
    """V17 (bilgi): H1 olayının t-1 .. t haberinin türü; öncelik BIRLESME > BILANCO > IHRAC > DIGER."""
    X = S[S["form"].isin(t6_FH) & S["karar_gunu"].notna()]
    X = X[X["sembol"].isin(set(olay["sembol"]))]
    d: Dict[Tuple[str, Any], set] = {}
    for s, kg, f, it in zip(X["sembol"].to_numpy(), X["karar_gunu"].to_numpy("datetime64[ns]"), X["form"].to_numpy(),
                            X["items"].to_numpy()):
        if f in t6_TUR["BIRLESME"]:
            tr = "BIRLESME"
        elif f in t6_TUR["BILANCO"] or (f in ("8-K", "8-K/A") and "2.02" in [m.strip() for m in str(it).split(",")]):
            tr = "BILANCO"
        elif f in t6_TUR["IHRAC"]:
            tr = "IHRAC"
        else:
            tr = "DIGER"
        d.setdefault((s, kg), set()).add(tr)
    takv = tarih.to_numpy("datetime64[ns]")
    out = []
    for s, i in zip(olay["sembol"].to_numpy(), olay["satir"].to_numpy()):
        tt = d.get((s, takv[i]), set()) | (d.get((s, takv[i - 1]), set()) if i >= 1 else set())
        for tr in ("BIRLESME", "BILANCO", "IHRAC", "DIGER"):
            if tr in tt:
                out.append(tr); break
        else:
            out.append("YOK")
    return np.array(out, dtype=object)


def _hucre_ad(t: pd.Series) -> np.ndarray:
    return C._hucre(pd.Series(pd.to_datetime(t)))


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


# ------------------------------------------------------------------ H3 ve PL-H3 (V9)
def t6_h3(f1: np.ndarray, ay1: np.ndarray, f2: np.ndarray, ay2: np.ndarray, B: int = t6_B,
          seed: int = t6_TOHUM_H3) -> Dict[str, Any]:
    """H3 = ort(f1) - ort(f2); giriş ayı kümeli bootstrap: iki grubun ay birleşimi, aynı ağırlık iki gruba."""
    f1 = np.asarray(f1, float); f2 = np.asarray(f2, float)
    if len(f1) == 0 or len(f2) == 0:
        return {"n1": int(len(f1)), "n2": int(len(f2)), "h3": None, "ci_alt": None, "ci_ust": None, "p": None}
    kod, uniq = pd.factorize(np.concatenate([np.asarray(ay1).astype(str), np.asarray(ay2).astype(str)]))
    k1, k2 = kod[:len(f1)], kod[len(f1):]
    Kc = len(uniq)
    W = C._boot_agirlik(Kc, B, seed)
    s1 = np.bincount(k1, weights=f1, minlength=Kc); c1 = np.bincount(k1, minlength=Kc).astype(float)
    s2 = np.bincount(k2, weights=f2, minlength=Kc); c2 = np.bincount(k2, minlength=Kc).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = (W @ s1) / (W @ c1) - (W @ s2) / (W @ c2)
    return {"n1": int(len(f1)), "n2": int(len(f2)), "kume_sayisi": int(Kc), "h3": float(f1.mean() - f2.mean()),
            "ci_alt": float(np.nanpercentile(d, 2.5)), "ci_ust": float(np.nanpercentile(d, 97.5)), "p": C._p_iki(d)}


def t6_plh3_dagilim(f: np.ndarray, etiket: np.ndarray, ay: np.ndarray, tekrar: int = t6_TEKRAR,
                    seed: int = t6_TOHUM_PLH3) -> np.ndarray:
    """PL-H3: etiketler (1 = H1, 0 = H2) her giriş ayı içinde karıştırılır (ay içi grup boyu korunur)."""
    f = np.asarray(f, float); et = np.asarray(etiket, int)
    ay_k = pd.factorize(np.asarray(ay).astype(str))[0]
    o = np.argsort(ay_k, kind="stable")
    et_sirali = et[o]
    rng = np.random.default_rng(seed)
    out = np.empty(tekrar)
    for r in range(tekrar):
        perm = np.lexsort((rng.random(len(f)), ay_k))        # ay sırası, ay içinde rastgele
        yeni = np.empty_like(et); yeni[perm] = et_sirali
        out[r] = f[yeni == 1].mean() - f[yeni == 0].mean()
    return out


def t6_h3_tam(s1: pd.DataFrame, s2: pd.DataFrame, deger: str = "fark", B: int = t6_B) -> Dict[str, Any]:
    """H3 birleşik + hücre hücre + SIRA farkı + en büyük 10 hariç + medyan farkı."""
    a1 = s1["ay"].to_numpy(); a2 = s2["ay"].to_numpy()
    f1 = s1[deger].to_numpy(float); f2 = s2[deger].to_numpy(float)
    R = t6_h3(f1, a1, f2, a2, B)
    R["medyan_farki"] = float(np.median(f1) - np.median(f2)) if len(f1) and len(f2) else None
    if "sira" in s1.columns and len(f1) and len(f2):
        R["sira_farki"] = float(s1["sira"].mean() - s2["sira"].mean())
        R["sira_h1"] = float(s1["sira"].mean()); R["sira_h2"] = float(s2["sira"].mean())
    if len(f1) > 10 and len(f2) > 10:
        k1 = np.delete(f1, np.argsort(-f1)[:10]); k2 = np.delete(f2, np.argsort(f2)[:10])
        R["ilk10_haric"] = float(k1.mean() - k2.mean()); R["ilk10_haric_isaret"] = int(np.sign(k1.mean() - k2.mean()))
    H, ters = {}, []
    for ad in t6_HUCRE:
        m1 = (s1["hucre"] == ad).to_numpy(); m2 = (s2["hucre"] == ad).to_numpy()
        h = t6_h3(f1[m1], a1[m1], f2[m2], a2[m2], B, t6_TOHUM_H3 + 1)
        H[ad] = h
        if h["n1"] >= 30 and h["n2"] >= 30 and h["ci_ust"] is not None and h["ci_ust"] < 0:
            ters.append(ad)
    R["hucreler"] = H; R["ters_hucre"] = ters
    return R


def t6_h3_karar(R: Dict[str, Any], plh3_yuzdelik: Optional[float], anlamli: float = t6_ANLAMLI,
                min_n: int = t6_MIN_N) -> Dict[str, Any]:
    """V10: H3 öneri kararı."""
    n = min(R.get("n1", 0), R.get("n2", 0))
    if R.get("h3") is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["olay yok"]}
    eksik = []
    if plh3_yuzdelik is None or not plh3_yuzdelik > 0.95:
        eksik.append(f"PL-H3 yüzdeliği {plh3_yuzdelik} <= 0,95")
    if R.get("ters_hucre"):
        eksik.append(f"ters hücre {R['ters_hucre']}")
    if R.get("ilk10_haric_isaret") != 1:
        eksik.append("en büyük 10 hariç işaret değişiyor")
    if not (R.get("sira_farki") is not None and R["sira_farki"] > 0):
        eksik.append("SIRA farkı ters yönde")
    if n < min_n:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {min_n}"] + eksik}
    if R["ci_alt"] > 0:
        return {"karar": "ADAY" if not eksik else "BELİRSİZ", "neden": eksik}
    if R["ci_ust"] < 0:
        return {"karar": "TERS", "neden": eksik}
    if R["ci_ust"] < anlamli:
        return {"karar": "TUTMADI", "neden": [f"üst uç {R['ci_ust']:.4f} < {anlamli}"]}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"aralık geniş (üst uç {R['ci_ust']:.4f} >= {anlamli})"]}


# ------------------------------------------------------------------ PORTFÖY (V13)
def t6_portfoy_deger(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray,
                     yuva: int = t6_YUVA) -> float:
    """10 yuva; olaylar giriş satırına göre (eşitlikte öncelik); boş yuva (en küçük numara) varsa olay girer,
    yuva değeri x (1 + r); yuva çıkış satırı < yeni giriş satırı olunca boşalır. Dönüş: toplam değer - 1."""
    o = np.lexsort((oncelik, giris))
    bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []
    deger = np.full(yuva, 1.0 / yuva)
    for k in o:
        while dolu and dolu[0][0] < giris[k]:
            _, y = heapq.heappop(dolu); bos.append(y)
        if not bos or not np.isfinite(r[k]):
            continue
        bos.sort(); y = bos.pop(0)
        deger[y] *= (1.0 + r[k])
        heapq.heappush(dolu, (int(cikis[k]), y))
    return float(deger.sum() - 1.0)


def t6_portfoy(s: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray], haric: pd.DataFrame,
               tekrar: int = t6_TEKRAR, seed: int = t6_TOHUM_PORT, seed_kar: int = t6_TOHUM_KAR) -> Dict[str, Any]:
    """Gerçek portföy, aynı gün aynı kovadan rastgele hisseli 200 portföy ve aynı gün sıra karıştırma aralığı."""
    takv = P["tarih"].to_numpy("datetime64[ns]")
    T, N = len(takv), len(P["sem"])
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy().astype(np.int64)
    r = s["r"].to_numpy(float)
    duz = s["kova_duzey"].map({"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}).to_numpy().astype(np.int64)
    giris = i + 1; cikis = e
    gercek = t6_portfoy_deger(giris, cikis, r, j)
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    hi, hj, _ = C._satir_esle(P, haric, "t")
    ok = (hi >= 0) & (hj >= 0)
    H = C._Havuz(P, K, ci, ce, hi[ok], hj[ok], C.IA_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    pp, ss = np.nonzero(H.maske)
    rng = np.random.default_rng(seed)
    bas_d, c_d, self_d, comp_d = {}, {}, {}, {}
    kendi = H.maske[pos, j]
    for d in (3, 2, 1):
        KK = C._DUZEY_K[d]
        comp = np.sort((pp.astype(np.int64) * KK + H.kod[d][pp, ss].astype(np.int64)) * N + ss)
        q = pos.astype(np.int64) * KK + H.kod[d][pos, j].astype(np.int64)
        bas = np.searchsorted(comp, q * N, side="left"); son = np.searchsorted(comp, (q + 1) * N, side="left")
        bas_d[d] = bas; c_d[d] = son - bas; self_d[d] = np.searchsorted(comp, q * N + j, side="left")
        comp_d[d] = comp
    bas = np.choose(duz - 1, [bas_d[1], bas_d[2], bas_d[3]])
    c = np.choose(duz - 1, [c_d[1], c_d[2], c_d[3]])
    sp = np.choose(duz - 1, [self_d[1], self_d[2], self_d[3]])
    c_eff = c - kendi.astype(np.int64)
    if (c_eff <= 0).any():
        raise T6Hata(f"portföy: {int((c_eff <= 0).sum())} olayın kovasında eş yok")
    rast = np.empty(tekrar)
    for t in range(tekrar):
        u = rng.random(len(s))
        k = np.minimum((u * c_eff).astype(np.int64), c_eff - 1)
        px = bas + k
        px = px + (kendi & (px >= sp)).astype(np.int64)
        sut = np.empty(len(s), np.int64)
        for d in (1, 2, 3):
            m = duz == d
            if m.any():
                sut[m] = comp_d[d][px[m]] % N
        rr = H.R[pos, sut]
        rast[t] = t6_portfoy_deger(giris, cikis, rr, j)
    rng2 = np.random.default_rng(seed_kar)
    kar = np.array([t6_portfoy_deger(giris, cikis, r, rng2.random(len(s))) for _ in range(tekrar)])
    giren = _portfoy_giren(giris, cikis, j)
    return {"olay": gercek, "rastgele_yuzdelik": float(np.mean(rast < gercek)),
            "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "rastgele_medyan": float(np.median(rast)), "sart_p90": bool(np.mean(rast < gercek) > 0.90),
            "karistirma_aralik": [float(np.percentile(kar, 5)), float(np.percentile(kar, 95))],
            "karistirma_ort": float(kar.mean()), "tekrar": tekrar, "olay_sayisi": int(len(s)),
            "portfoye_giren": int(giren), "yuva": t6_YUVA}


def _portfoy_giren(giris, cikis, oncelik, yuva: int = t6_YUVA) -> int:
    o = np.lexsort((oncelik, giris)); bos = yuva; dolu: List[int] = []; n = 0
    for k in o:
        while dolu and dolu[0] < giris[k]:
            heapq.heappop(dolu); bos += 1
        if bos:
            bos -= 1; n += 1; heapq.heappush(dolu, int(cikis[k]))
    return n


# ------------------------------------------------------------------ K10: ham kaynaktan elle doğrulama (V15)
def _ham_sec(cik: int) -> pd.DataFrame:
    d = os.path.join(t6_VERI, "sec_ham")
    yollar = [os.path.join(d, f"CIK{int(cik):010d}.json.gz")] + sorted(
        glob.glob(os.path.join(d, f"CIK{int(cik):010d}-submissions-*.json.gz")))
    parca = []
    for y in yollar:
        if not os.path.exists(y):
            continue
        J = json.load(gzip.open(y, "rt", encoding="utf-8"))
        R = J["filings"]["recent"] if "filings" in J else J
        n = len(R.get("accessionNumber", []))
        parca.append(pd.DataFrame({"form": R["form"], "acceptanceDateTime": R["acceptanceDateTime"],
                                   "accession": R["accessionNumber"], "items": R.get("items", [""] * n)}))
    return pd.concat(parca, ignore_index=True) if parca else pd.DataFrame(
        columns=["form", "acceptanceDateTime", "accession", "items"])


def _karar_gunu_bagimsiz(kabul_utc: str, takv: np.ndarray) -> Optional[np.datetime64]:
    k = pd.Timestamp(kabul_utc)
    k = k.tz_localize("UTC") if k.tzinfo is None else k
    ny = k.tz_convert("America/New_York")
    gun = np.datetime64(ny.tz_localize(None).normalize().to_datetime64(), "ns")
    i = int(np.searchsorted(takv, gun, side="left"))
    if i < len(takv) and takv[i] == gun and (ny.hour < 16):
        return takv[i]
    i = int(np.searchsorted(takv, gun, side="right"))
    return takv[i] if i < len(takv) else None


def t6_k10(tab: Dict[str, Any], P: Dict[str, Any], S: pd.DataFrame, veri: Dict[str, pd.DataFrame],
           seed: int = 10) -> List[Dict[str, Any]]:
    takv = P["tarih"].to_numpy("datetime64[ns]")
    cikmap = S.drop_duplicates("sembol").set_index("sembol")["cik"].to_dict()
    rng = np.random.default_rng(seed)
    out = []
    for kod in ("H1", "H2", "H4"):
        O = tab[kod]
        for k in rng.choice(len(O), size=min(3, len(O)), replace=False):
            x = O.iloc[int(k)]; s = x["sembol"]; i = int(x["satir"])
            ham = _ham_sec(int(cikmap[s]))
            ham = ham[ham["form"].isin(t6_FH)]
            kg = [_karar_gunu_bagimsiz(a, takv) for a in ham["acceptanceDateTime"]]
            kg_satir = np.array([int(np.searchsorted(takv, v)) if v is not None else -10 ** 6 for v in kg])
            pm = (kg_satir >= i - 12) & (kg_satir <= i + 1)
            bild = [{"form": f, "kabul_utc": a, "karar_gunu": str(pd.Timestamp(takv[ks]).date()),
                     "satir_farki": int(ks - i), "accession": ac}
                    for f, a, ks, ac in zip(ham["form"].to_numpy()[pm], ham["acceptanceDateTime"].to_numpy()[pm],
                                            kg_satir[pm], ham["accession"].to_numpy()[pm])]
            df = veri[s]
            df = df[~df.index.duplicated(keep="last")].reindex(P["tarih"])
            gun_t, gun_o = P["tarih"][i], P["tarih"][i - 1]
            c_t, c_o = float(df.loc[gun_t, "Close"]), float(df.loc[gun_o, "Close"])
            a_t, a_o = float(df.loc[gun_t, "Adj Close"]), float(df.loc[gun_o, "Adj Close"])
            v_t = float(df.loc[gun_t, "Volume"])
            dvs = (df["Close"] * df["Volume"]).to_numpy(float)
            kayit: Dict[str, Any] = {"kod": kod, "sembol": s, "t": str(gun_t.date()), "t_1": str(gun_o.date()),
                                     "ham_bildirim_t-12..t+1": bild,
                                     "ham_haber_satir_farklari": sorted({b["satir_farki"] for b in bild}),
                                     "ham": {"Close_t-1": c_o, "Close_t": c_t, "AdjClose_t-1": a_o, "AdjClose_t": a_t,
                                             "Volume_t": v_t, "High_t": float(df.loc[gun_t, "High"]),
                                             "Low_t": float(df.loc[gun_t, "Low"])}}
            if kod in ("H1", "H2"):
                r_ham = a_t / a_o - 1.0
                w = dvs[i - 20:i]; w = w[np.isfinite(w)]
                dvo = (c_t * v_t) / float(np.median(w))
                fd = {b["satir_farki"] for b in bild}
                grup_ham = "HABERLI" if (0 in fd or -1 in fd) else ("HABERSIZ" if not any(-5 <= f <= 0 for f in fd)
                                                                       else "ARADA")
                kayit.update({"r_t_ham": r_ham, "r_t_tablo": float(x["r_t"]), "dv_oran_ham": dvo,
                              "dv_oran_tablo": float(x["dv_oran"]), "grup_ham": grup_ham, "grup_tablo": x["grup"],
                              "esit": bool(abs(r_ham - x["r_t"]) < 1e-9 and abs(dvo - x["dv_oran"]) < 1e-6 * dvo
                                           and grup_ham == x["grup"])})
            else:
                w10 = dvs[i - 9:i + 1]; w10 = w10[np.isfinite(w10)]
                wr = dvs[i - 70:i - 10]; wr = wr[np.isfinite(wr)]
                doz = float(np.median(w10) / np.median(wr))
                acs = df["Adj Close"].ffill().to_numpy(float)
                f10 = acs[i] / acs[i - 10] - 1.0
                fd = {b["satir_farki"] for b in bild}
                kayit.update({"doz_ham": doz, "doz_tablo": float(x["doz"]), "getiri10_ham": float(f10),
                              "haber_t-12..t_ham": bool(any(-12 <= f <= 0 for f in fd)),
                              "esit": bool(abs(doz - x["doz"]) < 1e-6 * doz and abs(f10) <= t6_H4_FIYAT
                                           and not any(-12 <= f <= 0 for f in fd))})
            out.append(kayit)
    return out


# ------------------------------------------------------------------ KOMUT: olay
def _panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, t6_ESIK)
    return P, K


def t6_olay() -> Dict[str, Any]:
    t6_kapi(); _dosya_gunlugu()
    t0 = time.time()
    P, K = _panel()
    S = t6_sec_oku()
    HB, hsay = t6_haber_matris(S, P["tarih"], P["j"])
    tab = t6_olay_kur(P, K, HB)
    tab["H1"]["haber_tur"] = t6_haber_turu(S, tab["H1"], P["tarih"])
    T = len(P["tarih"]); son = _son_satir(P)
    # bölünme günü sıçramaları (bilgi)
    bol = pd.read_parquet(os.path.join(t6_VERI, "bolunme.parquet"))
    bol_set = set(zip(bol["sembol"].astype(str), pd.to_datetime(bol["tarih"]).dt.normalize()))
    ozet: Dict[str, Any] = {"surum": t6_SURUM, "haber": hsay, "sayim": tab["sayim"],
                            "haber_hucre_payi": float(HB.sum() / (HB.shape[0] * HB.shape[1])), "hipotez": {}}
    ev_say = int(K["ev"].sum())
    ozet["haber_payi_L_evreni"] = float((HB & K["ev"]).sum() / max(ev_say, 1))
    for kod in ("H1", "H2", "ARADA", "H4"):
        O = tab[kod]
        r = O["satir"].to_numpy(np.int64); j = O["j"].to_numpy(np.int64)
        ok_k = r + t6_H <= son
        rr = np.minimum(r, T - 2)
        gg = ok_k & P["gec"][rr + 1, j]
        O["hucre"] = _hucre_ad(pd.Series(P["tarih"][np.minimum(r + 1, T - 1)]))
        hs = {ad: {"tekil": int((O["hucre"] == ad).sum()), "kesik_icinde_giris_gecerli":
                   int(((O["hucre"] == ad).to_numpy() & gg).sum())} for ad in t6_HUCRE}
        bolg = sum((s, pd.Timestamp(t).normalize()) in bol_set for s, t in zip(O["sembol"], O["t"]))
        ozet["hipotez"][kod] = {"tekil": int(len(O)), "sembol": int(O["sembol"].nunique()),
                                "kesik_asan": int((~ok_k).sum()), "giris_gecersiz": int((ok_k & ~gg).sum()),
                                "olculebilir": int(gg.sum()), "hucre": hs, "bolunme_gunu_olay": int(bolg),
                                "yil": {str(k): int(v) for k, v in pd.to_datetime(O["t"]).dt.year.value_counts()
                                        .sort_index().items()}}
        if kod == "H1":
            ozet["hipotez"][kod]["haber_tur"] = {k: int(v) for k, v in O["haber_tur"].value_counts().items()}
        if kod == "H4":
            ozet["hipotez"][kod]["doz_dagilim"] = {q: float(O["doz"].quantile(q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)}
    ozet["haric"] = {"sicrama_tum": int(len(tab["haric_sic"])), "h4_tum": int(len(tab["haric_h4"]))}
    # K10 (ham kaynak)
    _log.info("K10: ham fiyat dosyası okunuyor")
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    ozet["k10"] = t6_k10(tab, P, S, veri)
    ozet["k10_esit"] = f"{sum(1 for x in ozet['k10'] if x.get('esit'))} / {len(ozet['k10'])}"
    del veri
    _pk_yaz(tab, "olay_tablolari.pkl")
    for kod in ("H1", "H2", "ARADA", "H4"):
        tab[kod].to_csv(os.path.join(t6_SCR, f"olay_tablo_{kod}.csv"), index=False)
        tab[kod][["sembol", "t"]].to_csv(os.path.join(t6_SCR, f"kimlik_{kod}_tum.csv"), index=False)
    ozet["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(ozet, os.path.join(t6_SCR, "olay_ozet.json"))
    _log.info("olay: %s; K10 %s", tab["sayim"], ozet["k10_esit"])
    return ozet


def _tablo() -> Dict[str, Any]:
    return _pk_oku("olay_tablolari.pkl")


# ------------------------------------------------------------------ KOMUT: test
def _yapay_veri() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame, Dict[str, Any]]:
    """Bilinen cevaplı yapay panel (V16 a). Satır numaraları takvim satırıdır."""
    tarih = pd.bdate_range("2015-01-02", periods=420)
    rng = np.random.default_rng(7)
    veri: Dict[str, pd.DataFrame] = {}

    def seri(lr: np.ndarray, hacim: np.ndarray, fiyat0: float = 20.0) -> pd.DataFrame:
        c = fiyat0 * np.exp(np.cumsum(lr))
        o = np.r_[fiyat0, c[:-1]]
        h = np.maximum(o, c) * 1.002; l_ = np.minimum(o, c) * 0.998
        return pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Adj Close": c, "Volume": hacim},
                            index=tarih)

    n = len(tarih)

    def taban(sd: float = 0.01, hac: float = 100_000.0) -> Tuple[np.ndarray, np.ndarray]:
        return rng.normal(0, sd, n), np.full(n, hac)

    def zip_(lr, v, satir, getiri, kat):
        lr = lr.copy(); v = v.copy(); lr[satir] = np.log(1 + getiri); v[satir] *= kat
        return lr, v

    # sıçrayanlar (satır 200)
    lr, v = taban(); lr, v = zip_(lr, v, 200, 0.15, 5); lr, v = zip_(lr, v, 260, 0.14, 5); lr, v = zip_(lr, v, 261, 0.14, 5)
    veri["JA"] = seri(lr, v)
    for s in ("JB", "JC", "JD", "JE", "JF"):
        lr, v = taban(); lr, v = zip_(lr, v, 200, 0.15, 5); veri[s] = seri(lr, v)
    lr, v = taban(); lr, v = zip_(lr, v, 200, 0.06, 5); veri["NA"] = seri(lr, v)        # < %8
    lr, v = taban(); lr, v = zip_(lr, v, 200, 0.15, 2); veri["NB"] = seri(lr, v)        # hacim x2
    lr, v = taban(0.08); lr, v = zip_(lr, v, 200, 0.15, 5); veri["NC"] = seri(lr, v)    # 3 x s60 (~%24) > %15
    lr, v = taban(); lr, v = zip_(lr, v, 200, 2.5, 5); v[201:] = 100_000.0 / 3.5        # x3,5 veri kuşkusu
    veri["ND"] = seri(lr, v)                                                             # (sonra DV sabit)
    lr, v = taban(); lr, v = zip_(lr, v, 200, 0.15, 5); v[199] = 0.0; veri["NE"] = seri(lr, v)   # t-1 geçersiz
    lr, v = taban(hac=10_000.0); lr, v = zip_(lr, v, 200, 0.15, 5); veri["NF"] = seri(lr, v)    # L evreni dışı
    # H4 (deterministik ±%0,4)
    alt = np.where(np.arange(n) % 2 == 0, 0.004, -0.004)
    for s in ("QA", "QB", "QC", "QD"):
        lr = alt.copy(); v = np.full(n, 100_000.0); v[250:260] = 400_000.0
        if s == "QC":
            lr[250:260] = 0.01
        if s == "QD":
            lr[253] = 0.03; lr[254] = -0.03
        veri[s] = seri(lr, v)
    # QE: pay hacmi sabit, fiyat düzeyi iki adımda x3,24 (200 ve 225; her biri x1,8: sıçrama değil): DV dolar
    # hacmi olduğu için H4 şartı 235 .. 239'da sağlanır (tanımın özelliği; V17 bilgi sütunu)
    lr = alt.copy(); lr[200] = np.log(1.8); lr[225] = np.log(1.8)
    veri["QE"] = seri(lr, np.full(n, 100_000.0))
    sat = [("JA", "8-K", 200), ("JB", "10-Q", 197), ("JC", "SCHEDULE 13D", 199), ("JD", "SC 13D", 194),
           ("JE", "4", 200), ("JF", "8-K", 201), ("QB", "10-Q", 252)]
    S = pd.DataFrame({"sembol": [x[0] for x in sat], "form": [x[1] for x in sat],
                      "karar_gunu": [tarih[x[2]] for x in sat], "items": "", "cik": 1, "accession": "x"})
    S["karar_gunu"] = S["karar_gunu"].astype("datetime64[ns]")
    bek = {"tum": sorted([("JA", 200), ("JA", 260), ("JA", 261), ("JB", 200), ("JC", 200), ("JD", 200), ("JE", 200),
                          ("JF", 200)]),
           "tekil": sorted([("JA", 200), ("JA", 261), ("JB", 200), ("JC", 200), ("JD", 200), ("JE", 200), ("JF", 200)]),
           "HABERLI": sorted([("JA", 200), ("JC", 200)]),
           "HABERSIZ": sorted([("JA", 261), ("JD", 200), ("JE", 200), ("JF", 200)]),
           "ARADA": [("JB", 200)],
           "h4_tum": sorted([("QA", k) for k in range(255, 264)] + [("QE", k) for k in range(235, 240)]),
           "H4": [("QA", 255), ("QE", 235)]}
    return veri, S, bek


def t6_test_yapay() -> Dict[str, Any]:
    """V16 (a) + (d): bilinen cevaplı yapay panel; portföy ve H3 işlevleri."""
    veri, S, bek = _yapay_veri()
    P = C.ia_panel_kur(veri, ad="yapay", kesik=None)
    K = C.ia_kova(P, t6_ESIK)
    HB, _ = t6_haber_matris(S, P["tarih"], P["j"])
    tab = t6_olay_kur(P, K, HB)

    def lst(df):
        return sorted((s, int(r)) for s, r in zip(df["sembol"], df["satir"]))
    gor = {"tum": lst(tab["sicrama_tum"]), "tekil": lst(tab["sicrama_tekil"]), "HABERLI": lst(tab["H1"]),
           "HABERSIZ": lst(tab["H2"]), "ARADA": lst(tab["ARADA"]), "h4_tum": lst(tab["h4_tum"]), "H4": lst(tab["H4"])}
    R: Dict[str, Any] = {"olay": {k: {"tuttu": gor[k] == bek[k], "gorulen": gor[k], "beklenen": bek[k]} for k in bek}}
    # doz QA: DV10 / DVR ~ 4
    dz = float(tab["H4"]["doz"].iloc[0]) if len(tab["H4"]) else None
    R["olay"]["H4_doz"] = {"tuttu": dz is not None and 3.9 < dz < 4.1, "gorulen": dz}
    # portföy bilinen cevap: 2 yuva
    g = np.array([0, 0, 1, 6, 6]); c = np.array([5, 5, 10, 12, 12]); r = np.array([0.1, 0.2, 0.3, 0.5, -0.5])
    pv = t6_portfoy_deger(g, c, r, np.arange(5), yuva=2)
    bek_pv = 0.5 * 1.1 * 1.5 + 0.5 * 1.2 * 0.5 - 1.0
    R["portfoy"] = {"tuttu": abs(pv - bek_pv) < 1e-12, "gorulen": pv, "beklenen": bek_pv,
                    "giren": _portfoy_giren(g, c, np.arange(5), yuva=2)}
    # H3 bilinen cevap: sabit farklar
    ay = np.array(["2020-01", "2020-02", "2020-03"] * 20)
    h = t6_h3(np.full(60, 0.10), ay, np.zeros(60), ay, B=500)
    R["h3"] = {"tuttu": abs(h["h3"] - 0.10) < 1e-12 and abs(h["ci_alt"] - 0.10) < 1e-9, "gorulen": h}
    rng = np.random.default_rng(3)
    f = np.r_[rng.normal(0.10, 0.2, 300), rng.normal(0.0, 0.2, 300)]
    et = np.r_[np.ones(300, int), np.zeros(300, int)]
    ayy = np.array([f"2020-{k % 12 + 1:02d}" for k in range(600)])
    d = t6_plh3_dagilim(f, et, ayy, tekrar=200, seed=1)
    gercek = f[et == 1].mean() - f[et == 0].mean()
    f0 = rng.normal(0, 0.2, 600)
    d0 = t6_plh3_dagilim(f0, et, ayy, tekrar=200, seed=2)
    g0 = f0[et == 1].mean() - f0[et == 0].mean()
    R["plh3"] = {"tuttu": bool(np.mean(d < gercek) > 0.95) and abs(float(np.mean(d))) < 0.03,
                 "gomulu_yuzdelik": float(np.mean(d < gercek)), "etkisiz_yuzdelik_bilgi": float(np.mean(d0 < g0)),
                 "dagilim_ort": float(np.mean(d))}
    # ay içi grup boyu korunuyor mu
    yeni_say = []
    ay_k = pd.factorize(ayy)[0]
    o = np.argsort(ay_k, kind="stable"); perm = np.lexsort((np.random.default_rng(5).random(600), ay_k))
    yeni = np.empty_like(et); yeni[perm] = et[o]
    for a in np.unique(ay_k):
        yeni_say.append(int(yeni[ay_k == a].sum()) == int(et[ay_k == a].sum()))
    R["plh3_ay_ici"] = {"tuttu": all(yeni_say)}
    R["gecti"] = bool(all(v["tuttu"] for v in R["olay"].values()) and R["portfoy"]["tuttu"] and R["h3"]["tuttu"]
                      and R["plh3"]["tuttu"] and R["plh3_ay_ici"]["tuttu"])
    return R


def t6_test_kesme(kesimler=("2016-06-30", "2020-03-16", "2024-11-29"), n_es: int = 30) -> Dict[str, Any]:
    """V16 (b): fiyat dosyası fiziksel kesilir + bildirimler karar_gunu <= kesim; kesime kadarki olay ve grup aynı."""
    P, K = _panel()
    S = t6_sec_oku()
    HB, _ = t6_haber_matris(S, P["tarih"], P["j"])
    tam = t6_olay_kur(P, K, HB)
    d = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(12)
    R: Dict[str, Any] = {}
    ok_hep = True
    for ks in kesimler:
        c = int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)
        kt = P["tarih"][c]
        kesik = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kesik, ad="kesme_t6", kesik=kt)
        Kk = C.ia_kova(Pk, t6_ESIK)
        Sk = S[S["karar_gunu"] <= kt]
        # bilgi: kesimden sonraki bildirimler ayrıca rastgele kaydırılır (sonraki bildirim değişti)
        HBk, _ = t6_haber_matris(Sk, Pk["tarih"], Pk["j"])
        kk = t6_olay_kur(Pk, Kk, HBk)
        fark = {}
        for ad, sut in (("sicrama_tum", None), ("sicrama_tekil", "grup"), ("H1", None), ("H2", None), ("ARADA", None),
                        ("h4_tum", None), ("H4", None)):
            a_ = tam[ad][tam[ad]["t"] <= kt]
            b_ = kk[ad]
            ka = sorted(zip(a_["sembol"], a_["t"], a_[sut] if sut else [""] * len(a_)))
            kb = sorted(zip(b_["sembol"], b_["t"], b_[sut] if sut else [""] * len(b_)))
            fark[ad] = {"tam": len(ka), "kesik": len(kb), "esit": ka == kb}
            ok_hep &= ka == kb
        # doz ve sıçrama ölçüleri aynı
        a4 = tam["H4"][tam["H4"]["t"] <= kt].sort_values(["sembol", "t"])["doz"].to_numpy()
        b4 = kk["H4"].sort_values(["sembol", "t"])["doz"].to_numpy()
        fark["H4_doz_esit"] = bool(len(a4) == len(b4) and np.allclose(a4, b4, rtol=1e-12, equal_nan=True))
        ok_hep &= fark["H4_doz_esit"]
        # eş adayları (kesik panel) aynı
        kim = tam["sicrama_tekil"][tam["sicrama_tekil"]["t"] == kt]
        if len(kim) == 0:
            kim = tam["sicrama_tekil"][tam["sicrama_tekil"]["t"] <= kt].tail(200)
        es_fark = 0; es_n = 0
        hs_tam = tam["haric_sic"]; hs_k = kk["haric_sic"]
        for k in rng.choice(len(kim), size=min(n_es, len(kim)), replace=False):
            x = kim.iloc[int(k)]
            a = C.ia_es_adaylari(x["sembol"], x["t"], t6_ESIK, haric=hs_tam, P=P)
            b = C.ia_es_adaylari(x["sembol"], x["t"], t6_ESIK, haric=hs_k, P=Pk)
            es_n += 1; es_fark += int(a != b)
        fark["es_aday"] = {"olay": es_n, "fark": es_fark}
        ok_hep &= es_fark == 0
        R[str(kt.date())] = fark
        _log.info("kesme %s: %s", kt.date(), json.dumps(C.ia_json_temiz(fark), ensure_ascii=False))
        del Pk, Kk, kesik
    # sonraki bildirim değişince (kaydırma): tam panel, kesimden sonraki bildirimler 1-30 gün ileri / geri kaydırılır
    ks = pd.Timestamp(kesimler[1])
    Sx = S.copy()
    sonra = Sx["karar_gunu"] > ks
    kay = pd.to_timedelta(rng.integers(-30, 31, int(sonra.sum())), unit="D")
    Sx.loc[sonra, "karar_gunu"] = (Sx.loc[sonra, "karar_gunu"] + kay).where(
        lambda v: v > ks, Sx.loc[sonra, "karar_gunu"])
    takv = P["tarih"]
    Sx = Sx[Sx["karar_gunu"].isna() | Sx["karar_gunu"].isin(takv)]
    HBx, _ = t6_haber_matris(Sx, P["tarih"], P["j"])
    x6 = t6_olay_kur(P, K, HBx)
    kay_ok = True; kay_d = {}
    for ad in ("sicrama_tekil", "H1", "H2", "ARADA", "H4"):
        a_ = tam[ad][tam[ad]["t"] <= ks]; b_ = x6[ad][x6[ad]["t"] <= ks]
        e = sorted(zip(a_["sembol"], a_["t"])) == sorted(zip(b_["sembol"], b_["t"]))
        kay_d[ad] = {"tam": int(len(a_)), "kaydirilmis": int(len(b_)), "esit": bool(e)}
        kay_ok &= e
    R["sonraki_bildirim_kaydirma"] = {"kesim": str(ks.date()), "kaydirilan": int(sonra.sum()), "ayrinti": kay_d,
                                      "gecti": bool(kay_ok)}
    R["gecti"] = bool(ok_hep and kay_ok)
    return R


def t6_test_gomulu(tab: Dict[str, Any], P, K) -> Dict[str, Any]:
    """V16 (c): olaysız rastgele olaylarda gömülü +-10 puan (gerçek olay getirisi okunmaz)."""
    R: Dict[str, Any] = {}
    ok = True
    for kod, h in t6_HIP.items():
        n = int(min(max(len(tab[kod]), 100), 3000))
        ol = C.ia_rastgele_olaylar(n, seed=600 + int(kod[1]), esik=t6_ESIK, h=t6_H, P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = C.ia_satirlar(ol, h=t6_H, esik=t6_ESIK, P=P, ek_getiri=isr * et, sira=False)
            ist = C.ia_karar_istatistigi(s, yon=h["yon"])
            yak = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{isr * et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                              "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yak)}
        R[kod] = sonuc
        ok &= sonuc[f"etki_{isr * 0.10:+.2f}"]["beklenen_yonde_anlamli"]
    # H3: iki rastgele küme, birine +10 puan
    n1 = int(min(max(len(tab["H1"]), 100), 3000)); n2 = int(min(max(len(tab["H2"]), 100), 3000))
    o1 = C.ia_rastgele_olaylar(n1, seed=611, esik=t6_ESIK, h=t6_H, P=P)
    o2 = C.ia_rastgele_olaylar(n2, seed=612, esik=t6_ESIK, h=t6_H, P=P)
    h3s = {}
    for et in (0.0, 0.10):
        s1 = C.ia_satirlar(o1, h=t6_H, esik=t6_ESIK, P=P, ek_getiri=et, sira=False)
        s2 = C.ia_satirlar(o2, h=t6_H, esik=t6_ESIK, P=P, sira=False)
        hh = t6_h3(s1["fark"].to_numpy(), s1["ay"].to_numpy(), s2["fark"].to_numpy(), s2["ay"].to_numpy())
        f = np.r_[s1["fark"].to_numpy(), s2["fark"].to_numpy()]
        et_ = np.r_[np.ones(len(s1), int), np.zeros(len(s2), int)]
        ay = np.r_[s1["ay"].to_numpy(), s2["ay"].to_numpy()]
        d = t6_plh3_dagilim(f, et_, ay, tekrar=t6_TEKRAR, seed=99)
        h3s[f"etki_{et:+.2f}"] = {"h3": hh["h3"], "ci_alt": hh["ci_alt"], "ci_ust": hh["ci_ust"],
                                  "plh3_yuzdelik": float(np.mean(d < hh["h3"]))}
    R["H3"] = h3s
    ok &= h3s["etki_+0.10"]["ci_alt"] > 0 and h3s["etki_+0.10"]["plh3_yuzdelik"] > 0.95
    R["gecti"] = bool(ok)
    return R


def t6_test() -> Dict[str, Any]:
    t6_kapi(); _dosya_gunlugu()
    tab = _tablo()
    R: Dict[str, Any] = {"surum": t6_SURUM}
    R["a_yapay"] = t6_test_yapay()
    _log.info("test (a) yapay: %s", R["a_yapay"]["gecti"])
    R["b_kesme"] = t6_test_kesme()
    _log.info("test (b) kesme: %s", R["b_kesme"]["gecti"])
    P, K = _panel()
    R["c_gomulu"] = t6_test_gomulu(tab, P, K)
    _log.info("test (c) gömülü: %s", R["c_gomulu"]["gecti"])
    R["gecti"] = bool(R["a_yapay"]["gecti"] and R["b_kesme"]["gecti"] and R["c_gomulu"]["gecti"])
    _jyaz(R, os.path.join(t6_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan ÖNCE)
def _satir_kur(kod: str, P, tab, h: int = t6_H, esik: float = t6_ESIK) -> pd.DataFrame:
    O = tab[kod]
    sut = ["sembol", "t", "r_t", "dv_oran", "s60", "grup"] if kod in ("H1", "H2") else ["sembol", "t", "doz"]
    if kod == "H1":
        sut = sut + ["haber_tur"]
    haric = tab["haric_sic"] if kod in ("H1", "H2") else tab["haric_h4"]
    return C.ia_satirlar(O[sut], h=h, esik=esik, haric=haric, P=P)


def t6_plasebo() -> Dict[str, Any]:
    t6_kapi(); _dosya_gunlugu()
    yt = os.path.join(t6_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise T6Hata("önce `test` komutu geçmeli")
    P, K = _panel(); tab = _tablo()
    R: Dict[str, Any] = {"surum": t6_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M:%S")}
    satir: Dict[str, pd.DataFrame] = {}
    for kod, h in t6_HIP.items():
        t0 = time.time()
        s = _satir_kur(kod, P, tab)
        satir[kod] = s
        haric = tab["haric_sic"] if kod in ("H1", "H2") else tab["haric_h4"]
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=t6_ESIK, haric=haric, tekrar=t6_TEKRAR, P=P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
                  "hucre_n": {k: int(v) for k, v in s["hucre"].value_counts().items()},
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")}}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.3f temiz %s", kod, time.time() - t0, len(s),
                  pl1["pay"], pl1["yanlilik"], pl1["temiz"])
    # PL-H3 dağılımı (gerçek H3 hesaplanmaz)
    s1, s2 = satir["H1"], satir["H2"]
    f = np.r_[s1["fark"].to_numpy(float), s2["fark"].to_numpy(float)]
    et = np.r_[np.ones(len(s1), int), np.zeros(len(s2), int)]
    ay = np.r_[s1["ay"].to_numpy(), s2["ay"].to_numpy()]
    d = t6_plh3_dagilim(f, et, ay, tekrar=t6_TEKRAR, seed=t6_TOHUM_PLH3)
    np.save(os.path.join(t6_SCR, "plh3_dagilim.npy"), d)
    R["PL_H3"] = {"tekrar": t6_TEKRAR, "ort": float(d.mean()), "sd": float(d.std()),
                  "p05": float(np.percentile(d, 5)), "p50": float(np.percentile(d, 50)),
                  "p95": float(np.percentile(d, 95)), "ay_sayisi": int(len(np.unique(ay)))}
    _pk_yaz(satir, "satirlar.pkl")
    _jyaz(R, os.path.join(t6_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def _ist_ozet(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay",
                                    "ilk10_haric_ort", "ilk10_haric_isaret", "hucre_sayilari", "ters_hucre",
                                    "mutlak")}


def _mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_medyan": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_medyan": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_medyan": float(s["es_n"].median())}


def t6_kos(zorla: bool = False) -> Dict[str, Any]:
    t6_kapi(); _dosya_gunlugu()
    isaret = os.path.join(t6_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T6Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl", "plh3_dagilim.npy", "test.json"):
        if not os.path.exists(os.path.join(t6_SCR, f)):
            raise T6Hata(f"önce `plasebo` komutu ({f} yok)")
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    t0 = time.time()
    P, K = _panel(); tab = _tablo()
    satir = _pk_oku("satirlar.pkl")
    PLJ = json.load(open(os.path.join(t6_SCR, "plasebo.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(t6_SCR, "olay_ozet.json"), encoding="utf-8"))
    TJ = json.load(open(os.path.join(t6_SCR, "test.json"), encoding="utf-8"))
    sonuc: Dict[str, Any] = {"surum": t6_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "on_kayit": "IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56); IZ_ARA2_T6_KONTROL.md",
                             "h": t6_H, "anlamli": t6_ANLAMLI, "esik_dv20": t6_ESIK,
                             "olay_sayim": OZ["sayim"], "haber": {k: OZ["haber"].get(k) for k in
                                                                  ("satir", "fh_satir", "haber_hucre")},
                             "haber_payi_L_evreni": OZ.get("haber_payi_L_evreni"),
                             "k10_esit": OZ.get("k10_esit"), "test_gecti": TJ.get("gecti"), "hipotez": []}
    kayit_kod: Dict[str, Dict[str, Any]] = {}
    for kod, h in t6_HIP.items():
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(t6_SCR, f"olay_{kod}.csv"))
        s[["sembol", "t"]].to_csv(os.path.join(t6_SCR, f"kimlik_{kod}.csv"), index=False)
        ist = C.ia_karar_istatistigi(s, yon=h["yon"])
        pl1 = PLJ[kod]["pl1"]
        kb = C.ia_oneri_karar(ist, pl1, None, anlamli=t6_ANLAMLI, min_n=t6_MIN_N)
        haric = tab["haric_sic"] if kod in ("H1", "H2") else tab["haric_h4"]
        mut = _mutlak(s)
        port: Dict[str, Any]
        if h["yon"] == "yukari":
            port = t6_portfoy(s, P, K, haric)
        else:
            port = {"not": "UYGULANMAZ (kaçınma hipotezi; iş tanımı: portföy yalnız yukarı hipotezde)"}
        karar = kb["karar"]
        kul = None
        if h["yon"] == "yukari":
            kul = {"olay_medyan>0": mut["olay_r_medyan"] > 0, "olay_medyan>es_medyan": mut["olay_r_medyan"] > mut["es_r_medyan"],
                   "portfoy>p90": bool(port.get("sart_p90"))}
            if karar == "ADAY":
                karar = "ADAY (KULLANILABİLİR)" if all(kul.values()) else "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL"
        ol = tab[kod][["sembol", "t"]]
        ot = C.ia_olasilik(ol, esik=t6_ESIK, ufuk=250, haric=haric, P=P)
        doz = C.ia_doz(s, h["doz"]) if h["doz"] else {"doz": None, "rho": None, "p": None, "n": 0,
                                                       "not": "UYGULANMAZ (iş tanımında doz yok)"}
        bilgi = {}
        for hh in t6_BILGI_H:
            sb = _satir_kur(kod, P, tab, h=hh)
            satir[f"{kod}_{hh}"] = sb
            bilgi[str(hh)] = _ist_ozet(C.ia_karar_istatistigi(sb, yon=h["yon"]))
        sB = _satir_kur(kod, P, tab, esik=C.IA_ESIK_B)
        bk = _ist_ozet(C.ia_karar_istatistigi(sB, yon=h["yon"])) if len(sB) else {"n": 0}
        alt = {}
        if kod == "H1":
            for tr in ("BILANCO", "BIRLESME", "IHRAC", "DIGER"):
                m = (s["haber_tur"] == tr)
                if m.sum() >= 10:
                    ii = C.ia_karar_istatistigi(s[m], yon=h["yon"])
                    alt[tr] = {x: ii.get(x) for x in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "sira_ort")}
                else:
                    alt[tr] = {"n": int(m.sum())}
        k = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "ufuk": t6_H, "n": ist["n"],
             "tekil_olay": OZ["hipotez"][kod]["tekil"], "sayim": PLJ[kod]["sayim"], "kova_duzey": PLJ[kod]["kova_duzey"],
             "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
             "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
             "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
             "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
             "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
             "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
             "sicrama_haric": ist.get("sicrama_haric"), "pl1": pl1,
             "pl2": {"not": "UYGULANMAZ (iş tanımı: T6'da PL2 yok)"}, "doz_rho": doz.get("rho"), "doz": doz,
             "mutlak": mut, "olasilik": ot, "portfoy": port, "kullanilabilirlik": kul,
             "bilgi_ufuk": bilgi, "B_kolu": bk, "alt_grup_haber_turu": alt,
             "oneri_karar": karar, "oneri_neden": kb["neden"]}
        sonuc["hipotez"].append(k); kayit_kod[kod] = k
        _log.info("%s n %d fark %.4f [%.4f; %.4f] karar %s", kod, ist["n"], ist["fark_ort"], ist["ci_alt"],
                  ist["ci_ust"], karar)
    # H3
    s1, s2 = satir["H1"], satir["H2"]
    R3 = t6_h3_tam(s1, s2)
    d = np.load(os.path.join(t6_SCR, "plh3_dagilim.npy"))
    R3["plh3_yuzdelik"] = float(np.mean(d < R3["h3"]))
    R3["plh3"] = PLJ["PL_H3"]
    k3 = t6_h3_karar(R3, R3["plh3_yuzdelik"])
    R3["bilgi_ufuk"] = {}
    for hh in t6_BILGI_H:
        a, b = satir[f"H1_{hh}"], satir[f"H2_{hh}"]
        x = t6_h3(a["fark"].to_numpy(), a["ay"].to_numpy(), b["fark"].to_numpy(), b["ay"].to_numpy())
        R3["bilgi_ufuk"][str(hh)] = x
    sonuc["hipotez"].append({"kod": "H3", "ad": "FARK (H1 - H2)", "yon": "yukari", "ufuk": t6_H,
                             "n": {"H1": R3["n1"], "H2": R3["n2"]}, "fark": R3["h3"], "ci_alt": R3["ci_alt"],
                             "ci_ust": R3["ci_ust"], "p": R3["p"], "medyan_farki": R3.get("medyan_farki"),
                             "sira_farki": R3.get("sira_farki"), "ilk10_haric": R3.get("ilk10_haric"),
                             "ilk10_haric_isaret": R3.get("ilk10_haric_isaret"), "hucreler": R3["hucreler"],
                             "ters_hucre": R3["ters_hucre"], "plh3_yuzdelik": R3["plh3_yuzdelik"], "plh3": R3["plh3"],
                             "bilgi_ufuk": R3["bilgi_ufuk"], "kume_sayisi": R3.get("kume_sayisi"),
                             "kullanilabilirlik": "UYGULANMAZ (fark ölçüsü)",
                             "oneri_karar": k3["karar"], "oneri_neden": k3["neden"]})
    _log.info("H3 %.4f [%.4f; %.4f] PL-H3 %.3f karar %s", R3["h3"], R3["ci_alt"], R3["ci_ust"], R3["plh3_yuzdelik"],
              k3["karar"])
    sonuc["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(sonuc, t6_SONUC)
    _pk_yaz(satir, "satirlar_kos.pkl")
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t6_dogrula() -> Dict[str, Any]:
    if not os.path.exists(t6_SONUC):
        raise T6Hata("önce `kos`")
    S = json.load(open(t6_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    tab = _tablo()
    R: Dict[str, Any] = {}
    df_kod: Dict[str, pd.DataFrame] = {}
    for h in S["hipotez"]:
        kod = h["kod"]
        if kod == "H3":
            continue
        d = pd.read_csv(os.path.join(t6_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        df_kod[kod] = d
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in t6_HUCRE:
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
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            giris = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / giris - 1.0
            rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r,
                       "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
        haric = tab["haric_sic"] if kod in ("H1", "H2") else tab["haric_h4"]
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=t6_ESIK, haric=haric)
            rs = []
            for sm in ad["aday_k3"]:
                df = veri[sm]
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
                            "es_ort_csv": float(x["es_ort"])})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["fark"].mean()),
                  "ortalama_json": h["fark_ort"], "medyan_yeniden": float(d["fark"].median()),
                  "medyan_json": h["fark_medyan"]}
    h3 = [h for h in S["hipotez"] if h["kod"] == "H3"][0]
    R["H3"] = {"yeniden": float(df_kod["H1"]["fark"].mean() - df_kod["H2"]["fark"].mean()), "json": h3["fark"]}
    _jyaz(R, os.path.join(t6_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t6(_once=_CK_ONCE_T6, _dosya="iz_ara2_t6.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T6", {})
    atla = ("_CK_ONCE_T6", "_CK_KAYIT_T6", "_cakisma_kontrol_t6", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "glob", "gzip", "heapq", "pickle", "logging", "argparse",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t6()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 2 T6: haber / manipülasyon")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": t6_olay, "test": t6_test, "plasebo": t6_plasebo, "kos": t6_kos, "dogrula": t6_dogrula}[a.komut]
        R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T6Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
