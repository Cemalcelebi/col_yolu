# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 — T6 BAĞIMSIZ DENETİM (8 Aralık 2026).

İş tanımı: arastirma_cikti/iz_ara/IZ_ARA2_IS_TANIMI_2026-12-08.md (bölüm 0, 1, 3 'T6', 4 'Denetçi').
KÖRLÜK: ölçüm ajanının raporu, kodu, kontrol dosyası ve olay satır dosyaları (olay_H*.csv) OKUNMAZ.
Girdi: ham fiyat (fiyat_2013.pkl; ortak cetvel `ia_panel_yukle` ile), SEC bildirimleri (veri2/sec_tum.parquet ve
veri2/sec_ham/ ham JSON), bölünme tablosu (veri2/bolunme.parquet) ve yalnız kimlik dosyaları
($IA_SCR/t6/kimlik_H1.csv, kimlik_H2.csv, kimlik_H4.csv; sütunlar sembol, t).

Olay tanımları bu dosyada iş tanımından YENİDEN yazıldı (ölçüm kodu görülmeden):
  HABER(d): F_H formunda karar günü d olan bildirim (karar günü kabul saatinden yeniden hesaplanır: NY 16:00'dan
            önce ve işlem günüyse o gün, değilse sonraki ilk işlem günü).
  SIÇRAMA(t): r_t = AC_t / AC_{t-1} - 1 >= max(0,08; 3 x s60) (s60 = t-60 .. t-1 log getiri std, en az 40);
              DV_t >= 3 x ortanca(DV, t-20 .. t-1); t ve t-1 geçerli bar; L evreni (t); ln(1 + r_t) <= ln 3
              (ortak cetvelin 'yukari' veri kuşkusu kuralı). Tekilleştirme sembol başına, sonraki 60 geçerli bar
              atlanır, gruplamadan ÖNCE. HABERLİ = HABER(t) ya da HABER(t-1); HABERSİZ = t-5 .. t hiç HABER yok;
              ARADA = geri kalan (yalnız t-5 .. t-2 haberli).
  H4(t): DV10 (t-9 .. t ortanca) >= 3 x DVR (t-70 .. t-11 ortanca; en az 40 geçerli bar); |AC_t / AC_{t-10} - 1|
         <= 0,05; t-9 .. t hiçbir gün |log getiri| >= 3 x s(t-70 .. t-11); t-12 .. t HABER yok; L evreni (t).
         Sembol başına ilk gün, sonraki 60 geçerli bar atlanır.
  H4'te t günü geçerli bar olmalı (ön uçuş K3; iş tanımının H4 maddesinde açık yazılı değil; duyarlılık: şartsız).
  Belirsiz yazımlar (iş tanımında açık değil) iki okumayla kurulur: 'A' = ortak cetvelin serileri (DV tüm dolu
  günler, getiri ileri doldurulmuş AC'den), 'B' = yalnız geçerli barlar. Birincil okuma 'A'; 'B' duyarlılık.

Komutlar:  python iz_ara2_t6_denetim.py test | olay | dogrula | ist | pl1 | curut | kesme | karsilastir | ozet | hepsi
Ara dosyalar: $IA_SCR/t6_denetim/. Repoya giden: bu kod, IZ_ARA2_T6_DENETIM.md, iz_ara2_t6_denetim.json.
"""
from __future__ import annotations

_CK_ONCE_D6 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import gzip
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ ORTAM
if not os.environ.get("IA_SCR"):
    raise RuntimeError("IA_SCR ortam değişkeni gerekli (ör. $SCR/iz_ara); ayrı satırda export edin")
D6_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if D6_KOD_DIZIN not in sys.path:
    sys.path.insert(0, D6_KOD_DIZIN)
import iz_ara_cetvel as C  # noqa: E402  (yalnız içe aktarılır; değiştirilmez)

D6_SURUM = "iz_ara2_t6_denetim 1.0 (2026-12-08)"
D6_SCR = os.environ["IA_SCR"]
D6_DIZIN = os.path.join(D6_SCR, "t6_denetim")
D6_VERI2 = os.path.join(D6_SCR, "veri2")
D6_KIMLIK = os.path.join(D6_SCR, "t6")
D6_SONUC_OLCUM = os.path.join(D6_KOD_DIZIN, "iz_ara2_t6_sonuc.json")
D6_JSON = os.path.join(D6_KOD_DIZIN, "iz_ara2_t6_denetim.json")
D6_TOHUM = 20261208
D6_H = 60
D6_ATLA = 60                     # sonraki 60 geçerli bar atlanır
F_H = {"8-K", "8-K/A", "6-K", "6-K/A", "425", "SC TO-T", "SC TO-I", "SC 14D9", "SC 13D", "SC 13D/A",
       "SCHEDULE 13D", "SCHEDULE 13D/A", "10-Q", "10-Q/A", "10-K", "10-K/A", "20-F", "40-F", "424B1", "424B2",
       "424B3", "424B4", "424B5", "S-1", "S-3", "F-1", "F-3", "DEF 14A", "DEFA14A", "PREM14A"}
YON = {"H1": "yukari", "H2": "kacinma", "H4": "yukari", "H3": "yukari"}

os.makedirs(D6_DIZIN, exist_ok=True)
_log = logging.getLogger("iz_ara2_t6_denetim")
if not _log.handlers:
    _fmt = logging.Formatter("%(asctime)s d6 %(levelname)s %(message)s", "%H:%M:%S")
    _h1 = logging.StreamHandler(sys.stderr); _h1.setFormatter(_fmt); _log.addHandler(_h1)
    _h2 = logging.FileHandler(os.path.join(D6_DIZIN, "denetim.log"), encoding="utf-8"); _h2.setFormatter(_fmt)
    _log.addHandler(_h2)
    _log.setLevel(logging.INFO)


class D6Hata(RuntimeError):
    """Denetim hatası (veri / girdi / tutarsızlık)."""


def _ara_yaz(ad: str, obj: Any) -> str:
    yol = os.path.join(D6_DIZIN, ad)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1)
    os.replace(tmp, yol)
    return yol


def _ara_oku(ad: str) -> Dict[str, Any]:
    yol = os.path.join(D6_DIZIN, ad)
    if not os.path.exists(yol):
        raise D6Hata(f"ara dosya yok: {yol} (önce ilgili komutu koşun)")
    return json.load(open(yol, encoding="utf-8"))


# ------------------------------------------------------------------ PANEL + KOVA (bağımsız yeniden hesap)
_D6: Dict[str, Any] = {}


def d6_panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    """Ortak cetvel paneli; kova önbelleği (ölçüm ajanının yazdığı) yeniden hesaplanıp birebir karşılaştırılır."""
    if "P" in _D6:
        return _D6["P"], _D6["K"]
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, C.IA_ESIK_L)
    P2 = dict(P); P2["_onbellekli"] = False; P2["ad"] = "ABD_denetim"; C._kimlik_ver(P2)
    K2 = C.ia_kova(P2, C.IA_ESIK_L)
    fark = {k: int((K[k] != K2[k]).sum()) for k in ("ev", "k1", "k2", "k3")}
    _log.info("kova önbelleği / bağımsız yeniden hesap farkı: %s", fark)
    if sum(fark.values()):
        raise D6Hata(f"kova önbelleği yeniden hesapla aynı değil: {fark}")
    _D6.update({"P": P, "K": K, "kova_fark": fark})
    return P, K


def d6_kova_b(P) -> Dict[str, np.ndarray]:
    if "KB" not in _D6:
        KB = C.ia_kova(P, C.IA_ESIK_B)
        P2 = dict(P); P2["_onbellekli"] = False; P2["ad"] = "ABD_denetim_B"; C._kimlik_ver(P2)
        KB2 = C.ia_kova(P2, C.IA_ESIK_B)
        fark = {k: int((KB[k] != KB2[k]).sum()) for k in ("ev", "k1", "k2", "k3")}
        if sum(fark.values()):
            raise D6Hata(f"B kova önbelleği yeniden hesapla aynı değil: {fark}")
        _D6["KB"] = KB; _D6["kova_b_fark"] = fark
    return _D6["KB"]


# ------------------------------------------------------------------ KARAR GÜNÜ + HABER MATRİSİ
def d6_karar_gunu(kabul_ny: pd.Series, takv: pd.DatetimeIndex) -> pd.Series:
    """Kabul (America/New_York) -> karar günü: 16:00'dan önce ve işlem günüyse o gün; değilse sonraki ilk işlem günü.
    Takvim başından önceki ve takvim sonrası kabuller NaT (T0 kuralıyla aynı)."""
    k = pd.to_datetime(kabul_ny)
    yerel = k.dt.tz_localize(None) if getattr(k.dt, "tz", None) is not None else k
    gun = yerel.dt.normalize()
    erken = (yerel - gun) < pd.Timedelta(hours=16)
    tv = takv.to_numpy("datetime64[ns]")
    g = gun.to_numpy("datetime64[ns]")
    sol = np.searchsorted(tv, g, side="left")
    sag = np.searchsorted(tv, g, side="right")
    tam = (sol < len(tv)) & (tv[np.minimum(sol, len(tv) - 1)] == g)
    idx = np.where(erken.to_numpy() & tam, sol, sag)
    ok = (idx < len(tv)) & (g >= tv[0]) & gun.notna().to_numpy()
    out = np.full(len(g), np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    out[ok] = tv[idx[ok]]
    return pd.Series(out, index=kabul_ny.index)


def d6_haber(P) -> Dict[str, Any]:
    """Gün x sembol HABER matrisi (F_H) ve kümülatif sayaç; karar günü kabul saatinden yeniden hesaplanır ve
    sec_tum'un karar_gunu sütunuyla karşılaştırılır."""
    a_hb = f"HB:{P['_kimlik']}"
    if a_hb in _D6:
        return _D6[a_hb]
    t0 = time.time()
    s = pd.read_parquet(os.path.join(D6_VERI2, "sec_tum.parquet"),
                        columns=["sembol", "form", "kabul_ny", "karar_gunu", "accession"])
    s = s[s["form"].isin(F_H)].copy()
    takv = P["tarih"]
    s["kg_d6"] = d6_karar_gunu(s["kabul_ny"], takv)
    a = s["kg_d6"]; b = pd.to_datetime(s["karar_gunu"])
    fark = int(((a != b) & ~(a.isna() & b.isna())).sum())
    s = s[s["kg_d6"].notna()]
    j = s["sembol"].map(P["j"])
    tv = takv.to_numpy("datetime64[ns]")
    i = np.searchsorted(tv, s["kg_d6"].to_numpy("datetime64[ns]"))
    ok = j.notna().to_numpy()
    T, N = len(takv), len(P["sem"])
    Hm = np.zeros((T, N), bool)
    Hm[i[ok], j[ok].astype(int).to_numpy()] = True
    cs = np.vstack([np.zeros((1, N), np.int32), np.cumsum(Hm, axis=0, dtype=np.int32)])  # cs[k] = satır < k
    out = {"Hm": Hm, "cs": cs, "satir": int(len(s)), "karar_gunu_fark_t0": fark,
           "sembol_yok": int((~ok).sum())}
    _log.info("HABER matrisi: %d bildirim, karar günü T0 farkı %d, %.1f sn", len(s), fark, time.time() - t0)
    _D6[a_hb] = out
    return out


def _haber_say(cs: np.ndarray, i: np.ndarray, j: np.ndarray, a: int, b: int) -> np.ndarray:
    """Satır i+a .. i+b (dahil; a <= b <= 0) arasındaki HABER günü sayısı."""
    lo = np.maximum(i + a, 0); hi = i + b + 1
    return cs[hi, j] - cs[lo, j]


# ------------------------------------------------------------------ TÜRETİLMİŞ SERİLER (iki okuma)
def _rolling(X: np.ndarray, w: int, fn: str, minp: int) -> np.ndarray:
    df = pd.DataFrame(X)
    r = df.rolling(w, min_periods=minp)
    return getattr(r, fn)().to_numpy()


def _kaydir(X: np.ndarray, k: int) -> np.ndarray:
    """out[t] = X[t-k] (k > 0); baş NaN."""
    out = np.full_like(X, np.nan, dtype=float)
    out[k:] = X[:-k]
    return out


def d6_seriler(P, okuma: str = "A") -> Dict[str, np.ndarray]:
    a = f"seri:{okuma}:{P['_kimlik']}"
    if a in _D6:
        return _D6[a]
    t0 = time.time()
    A = P["ACf"]; gec = P["gec"]; DV = P["DV"].astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full(A.shape, np.nan)
        lr[1:] = np.log(A[1:] / A[:-1])
    if okuma == "A":
        lrx = lr                                   # ileri doldurulmuş AC (cetvel oyn60 ile aynı)
        DVx = np.where(np.isfinite(DV), DV, np.nan)
    elif okuma == "B":
        g2 = np.zeros_like(gec); g2[1:] = gec[1:] & gec[:-1]
        lrx = np.where(g2, lr, np.nan)              # yalnız geçerli bar -> geçerli bar getirisi
        DVx = np.where(gec & np.isfinite(DV), DV, np.nan)
    else:
        raise D6Hata("okuma 'A' ya da 'B'")
    S: Dict[str, np.ndarray] = {"lr": lrx}
    S["s60_onceki"] = _kaydir(_rolling(lrx, 60, "std", 40), 1)            # t-60 .. t-1
    S["dvmed20_onceki"] = _kaydir(_rolling(DVx, 20, "median", 15), 1)      # t-20 .. t-1
    S["dv10"] = _rolling(DVx, 10, "median", 5)                            # t-9 .. t
    S["dvr"] = _kaydir(_rolling(DVx, 60, "median", 30), 11)               # t-70 .. t-11
    S["s_r"] = _kaydir(_rolling(lrx, 60, "std", 30), 11)                  # t-70 .. t-11
    S["maxabs10"] = _rolling(np.abs(lrx), 10, "max", 1)                   # t-9 .. t
    ng = P["ngec"].astype(np.int64)
    gsay = np.full(ng.shape, -1, np.int64)
    gsay[71:] = ng[60:-11] - ng[:-71]                                      # geçerli bar sayısı t-70 .. t-11
    S["gsay_r"] = gsay
    with np.errstate(invalid="ignore", divide="ignore"):
        r10 = np.full(A.shape, np.nan); r10[10:] = A[10:] / A[:-10] - 1.0
        r1 = np.full(A.shape, np.nan); r1[1:] = A[1:] / A[:-1] - 1.0
    S["r10"] = r10; S["r1"] = r1
    _D6[a] = S
    _log.info("seriler (%s) %.1f sn", okuma, time.time() - t0)
    return S


# ------------------------------------------------------------------ TEKİLLEŞTİRME
def d6_tekillestir(ii: np.ndarray, jj: np.ndarray, ngec: np.ndarray, atla: int = D6_ATLA) -> np.ndarray:
    """Sembol başına ilk aday; sonraki `atla` geçerli bar atlanır (bir sonraki aday ngec farkı > atla olmalı).
    Girdi aday satır / sütunları; dönüş tutulan adayların maskesi."""
    o = np.lexsort((ii, jj))
    tut = np.zeros(len(ii), bool)
    son_j, son_ng = -1, -10 ** 9
    for k in o:
        j = jj[k]; ng = int(ngec[ii[k], j])
        if j != son_j:
            son_j, son_ng = j, -10 ** 9
        if ng - son_ng > atla:
            tut[k] = True; son_ng = ng
    return tut


# ------------------------------------------------------------------ OLAYLAR
def d6_sicrama(P, K, HB, okuma: str = "A", atla: int = D6_ATLA) -> pd.DataFrame:
    S = d6_seriler(P, okuma)
    A = P["ACf"]; gec = P["gec"]; DV = P["DV"]
    T = A.shape[0]
    with np.errstate(invalid="ignore"):
        g1 = np.zeros_like(gec); g1[1:] = gec[1:] & gec[:-1]
        esik_r = np.maximum(0.08, 3.0 * S["s60_onceki"])
        ad = (g1 & np.isfinite(S["r1"]) & np.isfinite(S["s60_onceki"]) & (S["r1"] >= esik_r)
              & np.isfinite(S["dvmed20_onceki"]) & (DV >= 3.0 * S["dvmed20_onceki"]) & K["ev"])
        kusku = np.log1p(np.where(np.isfinite(S["r1"]), S["r1"], 0.0)) > C.IA_SICRAMA_LN
    say = {"aday_kuskusuz": int(ad.sum()), "kusku_atilan": int((ad & kusku).sum())}
    ad &= ~kusku
    ii, jj = np.nonzero(ad)
    ham = pd.DataFrame({"sembol": [P["sem"][x] for x in jj], "t": P["tarih"][ii]})
    tut = d6_tekillestir(ii, jj, P["ngec"], atla)
    ii, jj = ii[tut], jj[tut]
    say["tekil"] = int(len(ii))
    cs = HB["cs"]
    n_t = _haber_say(cs, ii, jj, 0, 0); n_t1 = _haber_say(cs, ii, jj, -1, -1)
    n_5 = _haber_say(cs, ii, jj, -5, 0); n_10 = _haber_say(cs, ii, jj, -10, 0)
    grup = np.where((n_t + n_t1) > 0, "HABERLI", np.where(n_5 == 0, "HABERSIZ", "ARADA"))
    df = pd.DataFrame({"sembol": [P["sem"][x] for x in jj], "t": P["tarih"][ii], "i": ii, "j": jj,
                       "r_t": S["r1"][ii, jj], "s60": S["s60_onceki"][ii, jj],
                       "dv_orani": DV[ii, jj] / S["dvmed20_onceki"][ii, jj], "grup": grup,
                       "haber_t1t": n_t + n_t1, "haber_5": n_5, "haber_10": n_10})
    df.attrs["sayim"] = say
    df = df.sort_values(["t", "sembol"]).reset_index(drop=True)
    df.attrs["sayim"] = say; df.attrs["ham"] = ham
    return df


def d6_h4(P, K, HB, okuma: str = "A", atla: int = D6_ATLA, t_gecerli: bool = True) -> pd.DataFrame:
    """t_gecerli: t günü geçerli bar olmalı (ön uçuş K3: geçersiz bar sinyal üretmez). İş tanımının H4 maddesi bunu
    açıkça yazmıyor; birincil okuma K3 ile (True), duyarlılık False."""
    S = d6_seriler(P, okuma)
    with np.errstate(invalid="ignore"):
        ad = ((P["gec"] if t_gecerli else True) & np.isfinite(S["dv10"]) & np.isfinite(S["dvr"]) & (S["dvr"] > 0) & (S["dv10"] >= 3.0 * S["dvr"])
              & (S["gsay_r"] >= 40) & np.isfinite(S["r10"]) & (np.abs(S["r10"]) <= 0.05)
              & np.isfinite(S["s_r"]) & np.isfinite(S["maxabs10"]) & (S["maxabs10"] < 3.0 * S["s_r"]) & K["ev"])
    T = ad.shape[0]
    cs = HB["cs"]
    ii, jj = np.nonzero(ad)
    hb = _haber_say(cs, ii, jj, -12, 0)
    say = {"aday_habersiz_once": int(len(ii)), "haberli_atilan": int((hb > 0).sum())}
    ii, jj = ii[hb == 0], jj[hb == 0]
    ham = pd.DataFrame({"sembol": [P["sem"][x] for x in jj], "t": P["tarih"][ii]})
    tut = d6_tekillestir(ii, jj, P["ngec"], atla)
    ii, jj = ii[tut], jj[tut]
    say["tekil"] = int(len(ii))
    df = pd.DataFrame({"sembol": [P["sem"][x] for x in jj], "t": P["tarih"][ii], "i": ii, "j": jj,
                       "doz": S["dv10"][ii, jj] / S["dvr"][ii, jj], "r10": S["r10"][ii, jj]})
    df = df.sort_values(["t", "sembol"]).reset_index(drop=True)
    df.attrs["sayim"] = say; df.attrs["ham"] = ham
    return df


def _kimlik_oku(kod: str) -> pd.DataFrame:
    yol = os.path.join(D6_KIMLIK, f"kimlik_{kod}.csv")
    if not os.path.exists(yol):
        raise D6Hata(f"kimlik dosyası yok: {yol}")
    d = pd.read_csv(yol)
    if list(d.columns)[:2] != ["sembol", "t"]:
        raise D6Hata(f"kimlik dosyası sütunları beklenmedik: {list(d.columns)}")
    d["t"] = pd.to_datetime(d["t"])
    return d[["sembol", "t"]]


def _anahtar(df: pd.DataFrame) -> pd.Series:
    return df["sembol"].astype(str) + "|" + pd.to_datetime(df["t"]).dt.strftime("%Y-%m-%d")


def d6_satirlar(olay: pd.DataFrame, haric: pd.DataFrame, esik: float = C.IA_ESIK_L, P=None) -> pd.DataFrame:
    s = C.ia_satirlar(olay[["sembol", "t"]].copy(), h=D6_H, esik=esik, haric=haric[["sembol", "t"]].copy(), P=P)
    return s


# ------------------------------------------------------------------ İSTATİSTİK
def d6_ist(s: pd.DataFrame, yon: str) -> Dict[str, Any]:
    R = C.ia_karar_istatistigi(s, yon=yon)
    if len(s):
        R["olay_r_medyan"] = float(s["r"].median()); R["es_r_medyan"] = float(s["es_ort"].median())
        R["olay_r_ort"] = float(s["r"].mean()); R["es_r_ort"] = float(s["es_ort"].mean())
        R["es_arti_pay"] = float((s["es_ort"] > 0).mean())
    return R


def d6_h3(s1: pd.DataFrame, s2: pd.DataFrame, B: int = C.IA_B, seed: int = 20261207) -> Dict[str, Any]:
    """H3 = ort FARK(H1) - ort FARK(H2); giriş ayı kümeli bootstrap (aylar iki grup birlikte örneklenir)."""
    f1 = s1["fark"].to_numpy(float); f2 = s2["fark"].to_numpy(float)
    m1, m2 = np.isfinite(f1), np.isfinite(f2)
    f1, f2 = f1[m1], f2[m2]
    a1 = pd.to_datetime(s1["giris_gunu"][m1]); a2 = pd.to_datetime(s2["giris_gunu"][m2])
    k1 = (a1.dt.year * 12 + a1.dt.month).to_numpy(); k2 = (a2.dt.year * 12 + a2.dt.month).to_numpy()
    kod, inv = np.unique(np.concatenate([k1, k2]), return_inverse=True)
    i1, i2 = inv[:len(k1)], inv[len(k1):]
    Kc = len(kod)
    W = C._boot_agirlik(Kc, B, seed)
    S1 = np.bincount(i1, weights=f1, minlength=Kc); N1 = np.bincount(i1, minlength=Kc).astype(float)
    S2 = np.bincount(i2, weights=f2, minlength=Kc); N2 = np.bincount(i2, minlength=Kc).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = (W @ S1) / (W @ N1) - (W @ S2) / (W @ N2)
    out = {"n1": int(len(f1)), "n2": int(len(f2)), "h3": float(f1.mean() - f2.mean()),
           "ci_alt": float(np.nanpercentile(b, 2.5)), "ci_ust": float(np.nanpercentile(b, 97.5)),
           "p": C._p_iki(b), "kume_sayisi": int(Kc), "boot_nan": int((~np.isfinite(b)).sum())}
    hucre = {}
    h1 = C._hucre(s1["giris_gunu"][m1]); h2 = C._hucre(s2["giris_gunu"][m2])
    for ad, _, _ in C.IA_HUCRELER:
        x1, x2 = h1 == ad, h2 == ad
        if x1.sum() == 0 or x2.sum() == 0:
            hucre[ad] = {"n1": int(x1.sum()), "n2": int(x2.sum())}; continue
        kodh, invh = np.unique(np.concatenate([k1[x1], k2[x2]]), return_inverse=True)
        j1, j2 = invh[:x1.sum()], invh[x1.sum():]
        Wh = C._boot_agirlik(len(kodh), B, seed + 1)
        T1 = np.bincount(j1, weights=f1[x1], minlength=len(kodh)); M1 = np.bincount(j1, minlength=len(kodh))
        T2 = np.bincount(j2, weights=f2[x2], minlength=len(kodh)); M2 = np.bincount(j2, minlength=len(kodh))
        with np.errstate(invalid="ignore", divide="ignore"):
            bh = (Wh @ T1) / (Wh @ M1) - (Wh @ T2) / (Wh @ M2)
        hucre[ad] = {"n1": int(x1.sum()), "n2": int(x2.sum()), "h3": float(f1[x1].mean() - f2[x2].mean()),
                     "ci_alt": float(np.nanpercentile(bh, 2.5)), "ci_ust": float(np.nanpercentile(bh, 97.5))}
    out["hucreler"] = hucre
    out["ters_hucre"] = [a for a, h in hucre.items() if h.get("n1", 0) >= 30 and h.get("n2", 0) >= 30
                         and h.get("ci_ust") is not None and h["ci_ust"] < 0]
    return out


def d6_plh3(s1: pd.DataFrame, s2: pd.DataFrame, tekrar: int = 200, seed: int = 31) -> Dict[str, Any]:
    """PL-H3: HABERLİ / HABERSİZ etiketleri aynı giriş ayı içinde karıştırılır; gerçek H3'ün yüzdeliği."""
    f = np.concatenate([s1["fark"].to_numpy(float), s2["fark"].to_numpy(float)])
    lab = np.concatenate([np.ones(len(s1), bool), np.zeros(len(s2), bool)])
    ay = pd.to_datetime(pd.concat([s1["giris_gunu"], s2["giris_gunu"]], ignore_index=True)).dt.strftime("%Y-%m")
    ok = np.isfinite(f); f, lab, ay = f[ok], lab[ok], ay[ok].to_numpy()
    gercek = float(f[lab].mean() - f[~lab].mean())
    rng = np.random.default_rng(seed)
    grp = pd.Series(np.arange(len(f))).groupby(ay).indices
    D = np.empty(tekrar)
    for r in range(tekrar):
        l2 = lab.copy()
        for idx in grp.values():
            l2[idx] = rng.permutation(lab[idx])
        D[r] = f[l2].mean() - f[~l2].mean()
    return {"tekrar": tekrar, "gercek_h3": gercek, "yuzdelik": float(np.mean(D < gercek)),
            "dagilim_ort": float(D.mean()), "dagilim_sd": float(D.std()), "p95": float(np.percentile(D, 95)),
            "gecti_95": bool(np.mean(D < gercek) > 0.95)}


# ------------------------------------------------------------------ KOMUT: olay
def kmt_olay() -> Dict[str, Any]:
    P, K = d6_panel()
    HB = d6_haber(P)
    R: Dict[str, Any] = {"kova_fark": _D6["kova_fark"], "haber": {k: HB[k] for k in
                                                               ("satir", "karar_gunu_fark_t0", "sembol_yok")}}
    kim = {k: _kimlik_oku(k) for k in ("H1", "H2", "H4")}
    for k, d in kim.items():
        R[f"kimlik_{k}_n"] = int(len(d)); R[f"kimlik_{k}_yinelenen"] = int(_anahtar(d).duplicated().sum())
    # --- birincil okuma A + duyarlılık B ve tekilleştirme '>= 60'
    tablolar = {}
    for okuma in ("A", "B"):
        sic = d6_sicrama(P, K, HB, okuma)
        h4 = d6_h4(P, K, HB, okuma)
        tablolar[okuma] = (sic, h4)
        R[f"sicrama_{okuma}"] = {"sayim": sic.attrs["sayim"], "grup": sic["grup"].value_counts().to_dict()}
        R[f"h4_{okuma}"] = {"sayim": h4.attrs["sayim"], "n": int(len(h4))}
        for kod, grp in (("H1", "HABERLI"), ("H2", "HABERSIZ")):
            R[f"ham_karsilastirma_{okuma}_{kod}"] = _karsilastir_kume(sic[sic["grup"] == grp], kim[kod])
        R[f"ham_karsilastirma_{okuma}_H4"] = _karsilastir_kume(h4, kim["H4"])
    h4_k3siz = d6_h4(P, K, HB, "A", t_gecerli=False)
    R["h4_A_t_gecerli_sartsiz"] = {"sayim": h4_k3siz.attrs["sayim"], "n": int(len(h4_k3siz)),
                                   "karsilastirma": _karsilastir_kume(h4_k3siz, kim["H4"])}
    sic_59 = d6_sicrama(P, K, HB, "A", atla=D6_ATLA - 1)
    R["sicrama_A_atla59_grup"] = sic_59["grup"].value_counts().to_dict()
    sic, h4 = tablolar["A"]
    sic.to_pickle(os.path.join(D6_DIZIN, "olay_sicrama_A.pkl")); h4.to_pickle(os.path.join(D6_DIZIN, "olay_h4_A.pkl"))
    tablolar["B"][0].to_pickle(os.path.join(D6_DIZIN, "olay_sicrama_B.pkl"))
    tablolar["B"][1].to_pickle(os.path.join(D6_DIZIN, "olay_h4_B.pkl"))
    # --- ölçülen kümeler (ortak cetvel) ve kimlikle karşılaştırma
    haric_sic = sic[["sembol", "t"]]
    olc = {}
    for kod, grp in (("H1", "HABERLI"), ("H2", "HABERSIZ"), ("ARADA", "ARADA")):
        s = d6_satirlar(sic[sic["grup"] == grp], haric_sic, P=P)
        olc[kod] = s; R[f"olcum_sayim_{kod}"] = s.attrs.get("sayim")
    s = d6_satirlar(h4, h4, P=P); olc["H4"] = s; R["olcum_sayim_H4"] = s.attrs.get("sayim")
    for kod in ("H1", "H2", "H4"):
        R[f"olculen_karsilastirma_{kod}"] = _karsilastir_kume(olc[kod], kim[kod])
        olc[kod].to_pickle(os.path.join(D6_DIZIN, f"satir_d6_{kod}.pkl"))
    # --- fark tanısı (yalnız ölçümde / yalnız denetimde)
    for kod, grp in (("H1", "HABERLI"), ("H2", "HABERSIZ")):
        R[f"tani_{kod}"] = _tani_sicrama(P, K, HB, sic, olc[kod], kim[kod], grp)
    R["tani_H4"] = _tani_h4(P, K, HB, h4, olc["H4"], kim["H4"])
    _ara_yaz("olay.json", R)
    return R


def _karsilastir_kume(benim: pd.DataFrame, kimlik: pd.DataFrame) -> Dict[str, Any]:
    a = set(_anahtar(benim)); b = set(_anahtar(kimlik))
    return {"denetim_n": len(a), "olcum_n": len(b), "ortak": len(a & b), "yalniz_olcumde": len(b - a),
            "yalniz_denetimde": len(a - b), "ornek_yalniz_olcumde": sorted(b - a)[:8],
            "ornek_yalniz_denetimde": sorted(a - b)[:8]}


def _tani_sicrama(P, K, HB, sic, olc, kim, grp) -> Dict[str, Any]:
    """Yalnız ölçümde olan olaylar: hangi şart tutmuyor / başka grupta mı / tekilleştirmede mi elendi;
    yalnız denetimde olanlar: cetvel neden atmış ya da ölçümde neden yok."""
    S = d6_seriler(P, "A")
    a_sic = _anahtar(sic); grup_map = dict(zip(a_sic, sic["grup"]))
    a_olc = set(_anahtar(olc)); a_kim = _anahtar(kim)
    yo = kim[~a_kim.isin(a_olc)].copy()
    neden = []
    tv = P["tarih"].to_numpy("datetime64[ns]")
    for _, r in yo.iterrows():
        anah = f"{r['sembol']}|{r['t'].strftime('%Y-%m-%d')}"
        j = P["j"].get(r["sembol"])
        i = int(np.searchsorted(tv, np.datetime64(r["t"])))
        if j is None or i >= len(tv) or tv[i] != np.datetime64(r["t"]):
            neden.append("panelde yok"); continue
        if anah in grup_map:
            neden.append(f"denetimde başka grupta ({grup_map[anah]})" if grup_map[anah] != grp
                         else "denetimde var, ölçülen kümede yok (cetvel attı)"); continue
        n = []
        if not (P["gec"][i, j] and P["gec"][i - 1, j]):
            n.append("t / t-1 geçerli değil")
        rt, s60 = S["r1"][i, j], S["s60_onceki"][i, j]
        if not (np.isfinite(s60) and rt >= max(0.08, 3 * s60)):
            n.append("getiri eşiği")
        dvm = S["dvmed20_onceki"][i, j]
        if not (np.isfinite(dvm) and P["DV"][i, j] >= 3 * dvm):
            n.append("DV eşiği")
        if not K["ev"][i, j]:
            n.append("L evreni dışı")
        if np.isfinite(rt) and np.log1p(rt) > C.IA_SICRAMA_LN:
            n.append("veri kuşkusu (x3)")
        neden.append("; ".join(n) if n else "şartlar tutuyor -> tekilleştirmede elendi (önceki sıçramaya 60 bar)")
    yo["neden"] = neden
    yd_mask = ~_anahtar(olc).isin(set(a_kim))
    return {"yalniz_olcumde_neden": yo["neden"].value_counts().to_dict(),
            "yalniz_olcumde_ornek": yo.head(10).assign(t=lambda d: d["t"].dt.strftime("%Y-%m-%d"))
            .to_dict("records"),
            "yalniz_denetimde_n": int(yd_mask.sum()),
            "yalniz_denetimde_ornek": olc[yd_mask][["sembol", "t"]].head(10)
            .assign(t=lambda d: pd.to_datetime(d["t"]).dt.strftime("%Y-%m-%d")).to_dict("records")}


def _tani_h4(P, K, HB, h4, olc, kim) -> Dict[str, Any]:
    S = d6_seriler(P, "A")
    a_h4 = set(_anahtar(h4)); a_olc = set(_anahtar(olc)); a_kim = _anahtar(kim)
    yo = kim[~a_kim.isin(a_olc)].copy()
    tv = P["tarih"].to_numpy("datetime64[ns]")
    neden = []
    for _, r in yo.iterrows():
        anah = f"{r['sembol']}|{r['t'].strftime('%Y-%m-%d')}"
        j = P["j"].get(r["sembol"]); i = int(np.searchsorted(tv, np.datetime64(r["t"])))
        if j is None or i >= len(tv) or tv[i] != np.datetime64(r["t"]):
            neden.append("panelde yok"); continue
        if anah in a_h4:
            neden.append("denetimde var, ölçülen kümede yok (cetvel attı)"); continue
        n = []
        if not (np.isfinite(S["dvr"][i, j]) and S["dv10"][i, j] >= 3 * S["dvr"][i, j]):
            n.append("DV10 / DVR")
        if not S["gsay_r"][i, j] >= 40:
            n.append("DVR geçerli bar < 40")
        if not (np.isfinite(S["r10"][i, j]) and abs(S["r10"][i, j]) <= 0.05):
            n.append("|r10| > %5")
        if not (np.isfinite(S["s_r"][i, j]) and S["maxabs10"][i, j] < 3 * S["s_r"][i, j]):
            n.append("büyük gün")
        if _haber_say(HB["cs"], np.array([i]), np.array([j]), -12, 0)[0] > 0:
            n.append("t-12 .. t HABER var")
        if not K["ev"][i, j]:
            n.append("L evreni dışı")
        neden.append("; ".join(n) if n else "şartlar tutuyor -> tekilleştirmede elendi")
    yo["neden"] = neden
    yd_mask = ~_anahtar(olc).isin(set(a_kim))
    return {"yalniz_olcumde_neden": yo["neden"].value_counts().to_dict(),
            "yalniz_olcumde_ornek": yo.head(10).assign(t=lambda d: d["t"].dt.strftime("%Y-%m-%d"))
            .to_dict("records"),
            "yalniz_denetimde_n": int(yd_mask.sum()),
            "yalniz_denetimde_ornek": olc[yd_mask][["sembol", "t"]].head(10)
            .assign(t=lambda d: pd.to_datetime(d["t"]).dt.strftime("%Y-%m-%d")).to_dict("records")}


# ------------------------------------------------------------------ KOMUT: dogrula (ham kaynaktan 25'er olay)
def _ham_fiyat() -> Dict[str, pd.DataFrame]:
    if "ham" not in _D6:
        t0 = time.time()
        d = pickle.load(open(C.IA_FIYAT, "rb"))
        _D6["ham"] = d["veri"]
        _log.info("ham fiyat dosyası okundu (%d sembol, %.0f sn)", len(d["veri"]), time.time() - t0)
    return _D6["ham"]


def _sec_ham_bildirimler(cik: int) -> pd.DataFrame:
    """sec_ham/CIK##########.json.gz + ek dosyalar -> (form, filingDate, kabul_utc, accession) tablosu."""
    ana = os.path.join(D6_VERI2, "sec_ham", f"CIK{cik:010d}.json.gz")
    if not os.path.exists(ana):
        raise D6Hata(f"ham SEC dosyası yok: {ana}")
    d = json.load(gzip.open(ana))
    parcalar = [d["filings"]["recent"]]
    for f in d["filings"].get("files", []):
        yol = os.path.join(D6_VERI2, "sec_ham", f["name"].replace(".json", "") + ".json.gz")
        if not os.path.exists(yol):
            raise D6Hata(f"ek SEC dosyası yok: {yol}")
        parcalar.append(json.load(gzip.open(yol)))
    rows = []
    for p in parcalar:
        for k in range(len(p["form"])):
            rows.append((p["form"][k], p["filingDate"][k], p["acceptanceDateTime"][k], p["accessionNumber"][k]))
    df = pd.DataFrame(rows, columns=["form", "filingDate", "kabul", "accession"])
    df["kabul_utc"] = pd.to_datetime(df["kabul"], utc=True, errors="coerce")
    df["kabul_ny"] = df["kabul_utc"].dt.tz_convert("America/New_York")
    return df


def kmt_dogrula(n: int = 25) -> Dict[str, Any]:
    P, K = d6_panel()
    ham = _ham_fiyat()
    takv_ham = _ham_takvim(ham)
    if not takv_ham.equals(P["tarih"]):
        raise D6Hata("ham takvim (>= 1.000 sembol geçerli bar) panel takvimiyle aynı değil")
    cikmap = pd.read_parquet(os.path.join(D6_VERI2, "sirket.parquet"), columns=["sembol", "cik"])
    cikmap = dict(zip(cikmap["sembol"], cikmap["cik"]))
    sic = pd.read_pickle(os.path.join(D6_DIZIN, "olay_sicrama_A.pkl"))
    haric = pd.concat([sic[["sembol", "t"]], _kimlik_oku("H1"), _kimlik_oku("H2")]).drop_duplicates()
    R: Dict[str, Any] = {"takvim_ham_esit_panel": True, "olay": {}}
    rng = np.random.default_rng(D6_TOHUM)
    for kod in ("H1", "H2", "H4"):
        kim = _kimlik_oku(kod)
        sec = kim.iloc[np.sort(rng.choice(len(kim), size=min(n, len(kim)), replace=False))].reset_index(drop=True)
        # cetvel satırı (giriş, r) bu olaylar için: kimlik kümesiyle aynı hariç
        hh = haric if kod != "H4" else _kimlik_oku("H4")
        sat = C.ia_satirlar(sec, h=D6_H, haric=hh, P=P)
        sat_map = {f"{a}|{pd.Timestamp(b).strftime('%Y-%m-%d')}": (g, r_) for a, b, g, r_ in
                   zip(sat["sembol"], sat["t"], sat["giris"], sat["r"])}
        sonuc = []
        for _, r in sec.iterrows():
            sonuc.append(_dogrula_tek(kod, r["sembol"], r["t"], ham, takv_ham, cikmap, sat_map))
        tablo = pd.DataFrame(sonuc)
        tablo.to_csv(os.path.join(D6_DIZIN, f"dogrula_{kod}.csv"), index=False)
        ozet = {"n": int(len(tablo)), "hepsi_tuttu": int(tablo["tuttu"].sum()),
                "tutmayan": tablo.loc[~tablo["tuttu"], ["sembol", "t", "not"]].to_dict("records")}
        for c in [c for c in tablo.columns if c.startswith("k_")]:
            ozet[c] = int(tablo[c].sum())
        R["olay"][kod] = ozet
        _log.info("doğrulama %s: %d / %d tuttu", kod, ozet["hepsi_tuttu"], ozet["n"])
    _ara_yaz("dogrula.json", R)
    return R


def _ham_takvim(ham: Dict[str, pd.DataFrame]) -> pd.DatetimeIndex:
    say: Dict[pd.Timestamp, int] = {}
    seri = []
    for s, df in ham.items():
        m = (df["Volume"] > 0) & (df["High"] > df["Low"])
        seri.append(pd.Series(1, index=df.index[m.to_numpy()]))
    c = pd.concat(seri).groupby(level=0).sum()
    c = c[(c >= 1000) & (c.index <= C.IA_KESIK)]
    return pd.DatetimeIndex(c.index).sort_values()


def _dogrula_tek(kod, sem, t, ham, takv, cikmap, sat_map) -> Dict[str, Any]:
    t = pd.Timestamp(t)
    df = ham[sem].copy()
    df = df[~df.index.duplicated(keep="last")].reindex(takv)
    gec = (df["Volume"] > 0) & (df["High"] > df["Low"])
    i = takv.get_loc(t)
    AC = df["Adj Close"].where(df["Adj Close"] > 0).ffill()
    lr = np.log(AC / AC.shift(1))
    DV = df["Close"] * df["Volume"]
    out: Dict[str, Any] = {"kod": kod, "sembol": sem, "t": str(t.date())}
    notlar = []
    # L evreni (t): DV20 (t-19 .. t, en az 15) >= 500 bin; en az 120 geçerli bar
    dv20 = DV.iloc[i - 19:i + 1].dropna()
    out["k_evren"] = bool(len(dv20) >= 15 and dv20.median() >= C.IA_ESIK_L and int(gec.iloc[:i + 1].sum()) >= 120)
    if kod in ("H1", "H2"):
        rt = AC.iloc[i] / AC.iloc[i - 1] - 1
        s60 = lr.iloc[i - 60:i].std()
        dvm = DV.iloc[i - 20:i].dropna()
        out.update({"r_t": float(rt), "s60": float(s60), "dv_orani": float(DV.iloc[i] / dvm.median())})
        out["k_gecerli"] = bool(gec.iloc[i] and gec.iloc[i - 1])
        out["k_getiri"] = bool(lr.iloc[i - 60:i].notna().sum() >= 40 and rt >= max(0.08, 3 * s60))
        out["k_dv"] = bool(len(dvm) >= 15 and DV.iloc[i] >= 3 * dvm.median())
        out["k_kusku"] = bool(np.log1p(rt) <= C.IA_SICRAMA_LN)
    else:
        dv10 = DV.iloc[i - 9:i + 1].dropna().median()
        dvr_s = DV.iloc[i - 70:i - 10].dropna()
        s = lr.iloc[i - 70:i - 10].std()
        r10 = AC.iloc[i] / AC.iloc[i - 10] - 1
        mx = lr.iloc[i - 9:i + 1].abs().max()
        out.update({"dv10_dvr": float(dv10 / dvr_s.median()), "r10": float(r10), "maxabs_s": float(mx / s)})
        out["k_dv"] = bool(dv10 >= 3 * dvr_s.median() and int(gec.iloc[i - 70:i - 10].sum()) >= 40)
        out["k_r10"] = bool(abs(r10) <= 0.05)
        out["k_buyukgun"] = bool(mx < 3 * s)
    # HABER (ham JSON)
    cik = cikmap.get(sem)
    if cik is None:
        notlar.append("CIK yok"); out["k_haber"] = False
    else:
        b = _sec_ham_bildirimler(int(cik))
        b = b[b["form"].isin(F_H)].copy()
        b["kg"] = d6_karar_gunu(b["kabul_ny"].reset_index(drop=True), takv).to_numpy()
        tv = takv.to_numpy("datetime64[ns]")
        kgi = np.searchsorted(tv, b["kg"].to_numpy("datetime64[ns]"))
        b["kgi"] = np.where(b["kg"].notna(), kgi, -10 ** 6)
        def var(a, c):  # satır i+a .. i+c
            return bool(((b["kgi"] >= i + a) & (b["kgi"] <= i + c)).any())
        h_t1t = var(-1, 0); h_5 = var(-5, 0); h_12 = var(-12, 0)
        if kod == "H1":
            out["k_haber"] = h_t1t
            hb = b[(b["kgi"] >= i - 1) & (b["kgi"] <= i)]
            out["haber_formlar"] = ",".join(sorted(set(hb["form"])))
            son_kabul = hb["kabul_ny"].max()
            out["haber_son_kabul_ny"] = str(son_kabul)
            giris_ani = pd.Timestamp(takv[i + 1]).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
            karar_ani = pd.Timestamp(takv[i]).tz_localize("America/New_York") + pd.Timedelta(hours=16)
            out["k_haber_once"] = bool(son_kabul < karar_ani and son_kabul < giris_ani)
        elif kod == "H2":
            out["k_haber"] = not h_5
        else:
            out["k_haber"] = not h_12
        # bilgi: t 16:00 .. t+1 09:30 arası kabul edilen F_H bildirimi (sayılmayan kapanış sonrası haber)
        ka = pd.Timestamp(takv[i]).tz_localize("America/New_York") + pd.Timedelta(hours=16)
        gi = pd.Timestamp(takv[i + 1]).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
        out["bilgi_kapanis_sonrasi_haber"] = int(((b["kabul_ny"] >= ka) & (b["kabul_ny"] < gi)).sum())
    # giriş = t+1 açılışı (AO = Open x AC / Close), t+1 geçerli bar
    g1 = takv[i + 1]
    ao = df["Open"].iloc[i + 1] * df["Adj Close"].iloc[i + 1] / df["Close"].iloc[i + 1]
    out["t1"] = str(pd.Timestamp(g1).date()); out["giris_ham"] = float(ao)
    out["k_giris_gecerli"] = bool(gec.iloc[i + 1])
    anah = f"{sem}|{t.strftime('%Y-%m-%d')}"
    if anah in sat_map:
        g_c, r_c = sat_map[anah]
        out["giris_cetvel"] = float(g_c)
        out["k_giris_t1_acilis"] = bool(abs(g_c / ao - 1) < 1e-9)
        r_ham = AC.iloc[i + D6_H] / ao - 1
        out["r60_ham"] = float(r_ham); out["r60_cetvel"] = float(r_c)
        out["k_r60"] = bool(abs(r_ham - r_c) < 1e-9)
    else:
        out["k_giris_t1_acilis"] = False; out["k_r60"] = False
        notlar.append("cetvel bu olayı ölçmedi")
    kk = [c for c in out if c.startswith("k_")]
    out["tuttu"] = bool(all(out[c] for c in kk))
    out["not"] = "; ".join(notlar + [c for c in kk if not out[c]])
    return out


# ------------------------------------------------------------------ KOMUT: ist (birincil istatistik)
def _satir_yukle(kume: str) -> Dict[str, pd.DataFrame]:
    """kume 'denetim' (kendi olaylarım) ya da 'kimlik' (ölçümün olayları; kendi hesabım)."""
    a = f"sat:{kume}"
    if a in _D6:
        return _D6[a]
    if kume == "denetim":
        out = {k: pd.read_pickle(os.path.join(D6_DIZIN, f"satir_d6_{k}.pkl")) for k in ("H1", "H2", "H4")}
    else:
        P, K = d6_panel()
        sic = pd.read_pickle(os.path.join(D6_DIZIN, "olay_sicrama_A.pkl"))
        k1, k2, k4 = _kimlik_oku("H1"), _kimlik_oku("H2"), _kimlik_oku("H4")
        haric = pd.concat([sic[["sembol", "t"]], k1, k2]).drop_duplicates()
        out = {"H1": d6_satirlar(k1, haric, P=P), "H2": d6_satirlar(k2, haric, P=P),
               "H4": d6_satirlar(k4, k4, P=P)}
        for k, s in out.items():
            s.to_pickle(os.path.join(D6_DIZIN, f"satir_kimlik_{k}.pkl"))
    _D6[a] = out
    return out


def kmt_ist() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    for kume in ("denetim", "kimlik"):
        S = _satir_yukle(kume)
        r = {k: d6_ist(S[k], YON[k]) for k in ("H1", "H2", "H4")}
        r["H3"] = d6_h3(S["H1"], S["H2"])
        r["PL_H3"] = d6_plh3(S["H1"], S["H2"], tekrar=200)
        r["olculen_n"] = {k: int(len(S[k])) for k in ("H1", "H2", "H4")}
        R[kume] = r
        _log.info("%s: H1 %.4f [%.4f; %.4f] | H2 %.4f [%.4f; %.4f] | H3 %.4f [%.4f; %.4f] | H4 %.4f [%.4f; %.4f]",
                  kume, r["H1"]["fark_ort"], r["H1"]["ci_alt"], r["H1"]["ci_ust"], r["H2"]["fark_ort"],
                  r["H2"]["ci_alt"], r["H2"]["ci_ust"], r["H3"]["h3"], r["H3"]["ci_alt"], r["H3"]["ci_ust"],
                  r["H4"]["fark_ort"], r["H4"]["ci_alt"], r["H4"]["ci_ust"])
    _ara_yaz("ist.json", R)
    return R


# ------------------------------------------------------------------ KOMUT: pl1 (50 tekrar)
def kmt_pl1(tekrar: int = 50) -> Dict[str, Any]:
    P, K = d6_panel()
    sic = pd.read_pickle(os.path.join(D6_DIZIN, "olay_sicrama_A.pkl"))
    h4 = pd.read_pickle(os.path.join(D6_DIZIN, "olay_h4_A.pkl"))
    S = _satir_yukle("denetim")
    R = {}
    for kod, har in (("H1", sic), ("H2", sic), ("H4", h4)):
        t0 = time.time()
        p = C.ia_pl1(S[kod], yon=YON[kod], haric=har[["sembol", "t"]], tekrar=tekrar, seed=101, P=P)
        p["sure_sn"] = round(time.time() - t0, 1)
        R[kod] = p
        _log.info("PL1 %s: pay %.3f yanlılık %.3f puan temiz %s", kod, p["pay"], p["yanlilik"], p["temiz"])
    _ara_yaz("pl1.json", R)
    return R


# ------------------------------------------------------------------ KOMUT: curut
def _kisa(R: Dict[str, Any]) -> Dict[str, Any]:
    return {k: R.get(k) for k in ("n", "fark_ort", "ci_alt", "ci_ust", "p", "fark_medyan", "sira_ort",
                                  "ters_hucre")}


def _kisa3(R: Dict[str, Any]) -> Dict[str, Any]:
    return {k: R.get(k) for k in ("n1", "n2", "h3", "ci_alt", "ci_ust", "p", "ters_hucre")}


def _alt(s: pd.DataFrame, m) -> pd.DataFrame:
    return s[np.asarray(m, bool)].reset_index(drop=True)


def _ilk10_maske(s: pd.DataFrame, yon: str) -> np.ndarray:
    f = s["fark"].to_numpy(float)
    o = np.argsort(-f if yon == "yukari" else f)
    m = np.ones(len(s), bool); m[o[:10]] = False
    return m


def _kapanis_duzeltmesiz(P, olay: pd.DataFrame) -> np.ndarray:
    """t günü düzeltilmemiş kapanış = Close_t x (t'den SONRAKİ bütün bölünme oranlarının çarpımı)."""
    ham = _ham_fiyat()
    bol = pd.read_parquet(os.path.join(D6_VERI2, "bolunme.parquet"))
    bol["tarih"] = pd.to_datetime(bol["tarih"])
    g = bol.groupby("sembol")
    out = np.full(len(olay), np.nan)
    for k, (s, t) in enumerate(zip(olay["sembol"], pd.to_datetime(olay["t"]))):
        df = ham[s]
        if t not in df.index:
            continue
        c = float(df.loc[t, "Close"]) if not isinstance(df.loc[t, "Close"], pd.Series) else float(df.loc[t, "Close"].iloc[-1])
        f = 1.0
        if s in g.groups:
            b = g.get_group(s)
            f = float(np.prod(b.loc[b["tarih"] > t, "oran"].to_numpy(float))) if (b["tarih"] > t).any() else 1.0
        out[k] = c * f
    return out


def _kapanis_sonrasi_haber(s: pd.DataFrame) -> np.ndarray:
    """Her olay için t 16:00 .. giriş günü 09:30 (NY) arasında kabul edilen F_H bildirimi sayısı (sec_tum)."""
    b = pd.read_parquet(os.path.join(D6_VERI2, "sec_tum.parquet"), columns=["sembol", "form", "kabul_utc"])
    b = b[b["form"].isin(F_H)]
    g = {k: np.sort(v["kabul_utc"].to_numpy("datetime64[ns]")) for k, v in b.groupby("sembol")}
    t16 = (pd.to_datetime(s["t"]) + pd.Timedelta(hours=16)).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    g930 = (pd.to_datetime(s["giris_gunu"]) + pd.Timedelta(hours=9, minutes=30)).dt.tz_localize(
        "America/New_York").dt.tz_convert("UTC")
    out = np.zeros(len(s), np.int64)
    for k, (sem, a, z) in enumerate(zip(s["sembol"], t16, g930)):
        arr = g.get(sem)
        if arr is None:
            continue
        a64 = np.datetime64(a.tz_localize(None), "ns"); z64 = np.datetime64(z.tz_localize(None), "ns")
        out[k] = int(np.searchsorted(arr, z64, side="left") - np.searchsorted(arr, a64, side="left"))
    return out


def kmt_curut(haric_modu: str = "tekil") -> Dict[str, Any]:
    """Çürütme. haric_modu 'tekil': eş hariç = tekilleştirilmiş olaylar (denetimin okuması); 'ham': eş hariç =
    tekilleştirme öncesi bütün aday günleri (ölçümün okuması; karşılaştırma adımında sayılar birebir tuttu)."""
    P, K = d6_panel()
    if haric_modu not in ("tekil", "ham"):
        raise D6Hata("haric_modu 'tekil' ya da 'ham'")
    HB = d6_haber(P)
    sic = d6_sicrama(P, K, HB, "A"); h4 = d6_h4(P, K, HB, "A")
    har_sic = sic[["sembol", "t"]] if haric_modu == "tekil" else sic.attrs["ham"]
    har_h4 = h4[["sembol", "t"]] if haric_modu == "tekil" else h4.attrs["ham"]
    if haric_modu == "tekil":
        S = dict(_satir_yukle("denetim"))
    else:
        S = {"H1": d6_satirlar(sic[sic["grup"] == "HABERLI"], har_sic, P=P),
             "H2": d6_satirlar(sic[sic["grup"] == "HABERSIZ"], har_sic, P=P), "H4": d6_satirlar(h4, har_h4, P=P)}
    R: Dict[str, Any] = {"haric_modu": haric_modu}
    R["p_B20000"] = {k: C.ia_karar_istatistigi(S[k], yon=YON[k], B=20000)["p"] for k in ("H1", "H2", "H4")}
    R["p_B20000"]["H3"] = d6_h3(S["H1"], S["H2"], B=20000)["p"]
    # olay bilgisi (t günü getirisi, haber sayıları) satırlara
    bilgi = sic.assign(anah=_anahtar(sic)).set_index("anah")
    for k in ("H1", "H2"):
        a = _anahtar(S[k])
        S[k] = S[k].assign(r_t=bilgi.loc[a, "r_t"].to_numpy(), haber_10=bilgi.loc[a, "haber_10"].to_numpy())
    for k in ("H1", "H2", "H4"):
        S[k] = S[k].assign(kapanis_ham=_kapanis_duzeltmesiz(P, S[k]))
    senaryo: Dict[str, Dict[str, pd.DataFrame]] = {}
    tam = {k: S[k] for k in ("H1", "H2", "H4")}
    senaryo["tam"] = tam
    senaryo["ilk10_haric"] = {k: _alt(S[k], _ilk10_maske(S[k], YON[k])) for k in tam}
    senaryo["mutlak_ilk10_haric"] = {k: _alt(S[k], np.argsort(np.argsort(-np.abs(S[k]["fark"].to_numpy()))) >= 10)
                                     for k in tam}
    ay_all = pd.concat([S["H1"]["giris_gunu"], S["H2"]["giris_gunu"]]).dt.strftime("%Y-%m")
    kal_ay_h12 = ay_all.value_counts().idxmax()
    sen_ay = {}
    for k in tam:
        ay = pd.to_datetime(S[k]["giris_gunu"]).dt.strftime("%Y-%m")
        kal = ay.value_counts().idxmax() if k == "H4" else kal_ay_h12
        sen_ay[k] = _alt(S[k], ay != kal)
    senaryo["kalabalik_ay_haric"] = sen_ay
    R["kalabalik_ay"] = {"H1_H2": kal_ay_h12,
                         "H1_H2_n": {k: int((pd.to_datetime(S[k]["giris_gunu"]).dt.strftime("%Y-%m") == kal_ay_h12)
                                            .sum()) for k in ("H1", "H2")},
                         "H4": pd.to_datetime(S["H4"]["giris_gunu"]).dt.strftime("%Y-%m").value_counts().idxmax()}
    for ad, _, _ in C.IA_HUCRELER:
        senaryo[f"hucre_haric_{ad}"] = {k: _alt(S[k], S[k]["hucre"] != ad) for k in tam}
    # B evreni (DV20 >= 5 M$): olay ve eşler B evreninden
    d6_kova_b(P)
    senaryo["B_evreni"] = {"H1": d6_satirlar(sic[sic["grup"] == "HABERLI"], har_sic, esik=C.IA_ESIK_B, P=P),
                           "H2": d6_satirlar(sic[sic["grup"] == "HABERSIZ"], har_sic, esik=C.IA_ESIK_B, P=P),
                           "H4": d6_satirlar(h4, har_h4, esik=C.IA_ESIK_B, P=P)}
    # BİLGİ
    senaryo["bilgi_fiyat5_haric"] = {k: _alt(S[k], ~(S[k]["kapanis_ham"] < 5.0)) for k in tam}
    senaryo["bilgi_rt20"] = {k: _alt(S[k], S[k]["r_t"] >= 0.20) for k in ("H1", "H2")}
    # HABERSİZ iki yazım: gevşek (yalnız t-1 .. t haber yok = HABERSİZ + ARADA); sıkı (t-10 .. t haber yok)
    arada = d6_satirlar(sic[sic["grup"] == "ARADA"], har_sic, P=P)
    senaryo["bilgi_habersiz_gevsek"] = {"H1": S["H1"], "H2": pd.concat([S["H2"], arada], ignore_index=True)}
    senaryo["bilgi_habersiz_siki"] = {"H1": S["H1"], "H2": _alt(S["H2"], S["H2"]["haber_10"] == 0)}
    # BİLGİ (denetçinin eki): t 16:00 .. t+1 09:30 NY arasında kabul edilen F_H bildirimi olan HABERSİZ olaylar
    # hariç (sıçrama günü kapanıştan sonra bildirilen haber; giriş öncesi kamuya açık, geleceğe bakma değil)
    ks = _kapanis_sonrasi_haber(S["H2"])
    S["H2"] = S["H2"].assign(kapanis_sonrasi_haber=ks)
    senaryo["bilgi_habersiz_kapanis_sonrasi_haber_haric"] = {"H1": S["H1"], "H2": _alt(S["H2"], ks == 0)}
    R["kapanis_sonrasi_haberli_H2_n"] = int((ks > 0).sum())
    # BİLGİ (denetçinin eki; sıkı yazımın zayıflamasını açmak için): ARADA tek başına ve HABERSİZ içinde
    # t-10 .. t-6 haberli olanlar (sıkı yazımın attıkları)
    senaryo["bilgi_yalniz_arada"] = {"H2": arada}
    senaryo["bilgi_habersiz_t10_t6_haberli"] = {"H2": _alt(S["H2"], S["H2"]["haber_10"] > 0)}
    for ad, d in senaryo.items():
        r = {}
        for k in ("H1", "H2", "H4"):
            if k in d:
                r[k] = _kisa(d6_ist(d[k], YON[k]))
        if "H1" in d and "H2" in d:
            r["H3"] = _kisa3(d6_h3(d["H1"], d["H2"]))
        R[ad] = r
        _log.info("çürütme %s: %s", ad, {k: (v.get("fark_ort", v.get("h3")), v.get("ci_alt"), v.get("ci_ust"))
                                          for k, v in r.items()})
    R["B_evreni_sayim"] = {k: senaryo["B_evreni"][k].attrs.get("sayim") for k in ("H1", "H2", "H4")}
    R["fiyat5_alti_n"] = {k: int((S[k]["kapanis_ham"] < 5.0).sum()) for k in tam}
    R["fiyat_bilinmeyen_n"] = {k: int(np.isnan(S[k]["kapanis_ham"]).sum()) for k in tam}
    _ara_yaz(f"curut_{haric_modu}.json", R)
    return R


# ------------------------------------------------------------------ KOMUT: kesme (geleceğe bakma sınaması)
def kmt_kesme(kesimler=("2017-06-30", "2021-03-31", "2024-11-29")) -> Dict[str, Any]:
    """Veri kesim gününde FİZİKSEL kesilir (fiyat <= kesim; bildirim karar günü kesik takvimde), olaylar yeniden
    kurulur; t <= kesim olan sıçrama (grup dahil) ve H4 olayları tam veriyle kurulanlarla birebir aynı olmalı."""
    P, K = d6_panel(); HB = d6_haber(P)
    tam_sic = d6_sicrama(P, K, HB, "A"); tam_h4 = d6_h4(P, K, HB, "A")
    ham = _ham_fiyat()
    R: Dict[str, Any] = {}
    for ks in kesimler:
        kt = P["tarih"][int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)]
        kv = {s_: df[df.index <= kt] for s_, df in ham.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kv, ad="kesme_d6", kesik=kt)
        Kk = C.ia_kova(Pk, C.IA_ESIK_L)
        HBk = d6_haber(Pk)
        sk = d6_sicrama(Pk, Kk, HBk, "A"); hk = d6_h4(Pk, Kk, HBk, "A")
        a1 = set(_anahtar(sk) + "|" + sk["grup"])
        b1 = set(_anahtar(tam_sic[tam_sic["t"] <= kt]) + "|" + tam_sic.loc[tam_sic["t"] <= kt, "grup"])
        a4 = set(_anahtar(hk)); b4 = set(_anahtar(tam_h4[tam_h4["t"] <= kt]))
        R[str(kt.date())] = {"sicrama_kesik": len(a1), "sicrama_tam": len(b1), "sicrama_fark": len(a1 ^ b1),
                             "h4_kesik": len(a4), "h4_tam": len(b4), "h4_fark": len(a4 ^ b4)}
        _log.info("kesme %s: %s", kt.date(), R[str(kt.date())])
        for k_ in [k_ for k_ in _D6 if k_.endswith(Pk["_kimlik"])]:
            del _D6[k_]
    R["toplam_fark"] = int(sum(v["sicrama_fark"] + v["h4_fark"] for v in R.values() if isinstance(v, dict)))
    # HABERLİ olaylarda sayılan her bildirimin kabulü karar anından (t 16:00 NY) önce mi (bütün olaylar)
    b = pd.read_parquet(os.path.join(D6_VERI2, "sec_tum.parquet"), columns=["sembol", "form", "kabul_ny"])
    b = b[b["form"].isin(F_H)].copy()
    b["kg"] = d6_karar_gunu(b["kabul_ny"], P["tarih"])
    hl = tam_sic[tam_sic["grup"] == "HABERLI"][["sembol", "t", "i"]]
    tv = P["tarih"]
    onceki = hl.assign(t1=tv[np.maximum(hl["i"].to_numpy() - 1, 0)])
    m = b.merge(onceki, on="sembol")
    m = m[(m["kg"] >= m["t1"]) & (m["kg"] <= m["t"])]
    karar_ani = (m["t"] + pd.Timedelta(hours=16)).dt.tz_localize("America/New_York")
    R["haberli_bildirim_sayisi"] = int(len(m))
    R["haberli_karar_anindan_sonra_kabul"] = int((m["kabul_ny"] >= karar_ani).sum())
    R["haberli_olay_bildirimsiz"] = int(len(set(_anahtar(hl)) - set(_anahtar(m[["sembol", "t"]]))))
    _ara_yaz("kesme.json", R)
    return R


# ------------------------------------------------------------------ KOMUT: ozet (repo json'u)
def _karar_oner(ist: Dict[str, Any], yon: str, pl1_temiz: bool, anlamli: float = 0.05) -> str:
    alt, ust = ist["ci_alt"], ist["ci_ust"]
    yuk = yon == "yukari"
    anl = (alt > 0) if yuk else (ust < 0)
    ters = (ust < 0) if yuk else (alt > 0)
    isaret = 1 if yuk else -1
    ek = (not ist.get("ters_hucre")) and pl1_temiz and ist.get("ilk10_haric_isaret") == isaret and \
        ((ist.get("sira_ort", 0) > 0) if yuk else (ist.get("sira_ort", 0) < 0))
    if ist["n"] < 100 or not pl1_temiz:
        return "ÖLÇÜLEMEDİ"
    if anl:
        return "ADAY" if ek else "BELİRSİZ"
    if ters:
        return "TERS"
    return "TUTMADI" if (ust if yuk else -alt) < anlamli else "ÖLÇÜLEMEDİ"


def kmt_ozet() -> Dict[str, Any]:
    olay = _ara_oku("olay.json"); dog = _ara_oku("dogrula.json"); ist = _ara_oku("ist.json")
    pl1 = _ara_oku("pl1.json"); ct = _ara_oku("curut_tekil.json"); ch = _ara_oku("curut_ham.json")
    kes = _ara_oku("kesme.json"); kar = _ara_oku("karsilastir.json")
    oner = {}
    for kod in ("H1", "H2", "H4"):
        oner[kod] = {"tekil": _karar_oner(ist["denetim"][kod], YON[kod], pl1[kod]["temiz"]),
                     "ham": _karar_oner({**kar["hariç_ham_ozet"][kod], "ilk10_haric_isaret":
                                         ist["denetim"][kod]["ilk10_haric_isaret"]}, YON[kod], pl1[kod]["temiz"])}
    h3 = ist["denetim"]["H3"]; plh3 = ist["denetim"]["PL_H3"]
    oner["H3"] = "ADAY" if (h3["ci_alt"] > 0 and not h3["ters_hucre"] and plh3["gecti_95"]
                            and ct["ilk10_haric"]["H3"]["h3"] > 0) else (
        "TUTMADI" if h3["ci_ust"] < 0.05 and h3["ci_alt"] <= 0 else "ÖLÇÜLEMEDİ")
    R = {"surum": D6_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"), "cetvel": C.IA_SURUM,
         "is_tanimi": "IZ_ARA2_IS_TANIMI_2026-12-08.md (bölüm 0, 1, 3 T6, 4 Denetçi)",
         "korluk": "ölçüm raporu, kodu, kontrol dosyası ve olay_H*.csv açılmadı; ölçüm json'u yalnız SON adımda",
         "olay_kurulumu": olay, "ham_dogrulama": dog, "istatistik": ist, "pl1_50": pl1,
         "curutme_haric_tekil": ct, "curutme_haric_ham": ch, "kesme": kes, "karsilastirma": kar,
         "oneri_etiket": oner}
    with open(D6_JSON + ".tmp", "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(R), f, ensure_ascii=False, indent=1)
    os.replace(D6_JSON + ".tmp", D6_JSON)
    _log.info("öneri etiket: %s", oner)
    return R


# ------------------------------------------------------------------ KOMUT: test (birim)
def kmt_test() -> Dict[str, Any]:
    sonuc = {}
    takv = pd.DatetimeIndex(pd.to_datetime(["2024-07-01", "2024-07-02", "2024-07-03", "2024-07-05", "2024-07-08"]))
    k = pd.Series(pd.to_datetime(["2024-07-02 15:59:59", "2024-07-02 16:00:00", "2024-07-03 23:00:00",
                                  "2024-07-06 10:00:00", "2024-07-08 17:00:00", "2024-06-28 12:00:00"]))
    k = k.dt.tz_localize("America/New_York")
    kg = d6_karar_gunu(k, takv)
    bek = pd.to_datetime(["2024-07-02", "2024-07-03", "2024-07-05", "2024-07-08", None, None])
    sonuc["karar_gunu"] = bool(all((a == b) or (pd.isna(a) and pd.isna(b)) for a, b in zip(kg, bek)))
    ng = np.cumsum(np.ones((200, 1), np.int64), axis=0)   # her gün geçerli
    ii = np.array([10, 20, 70, 71, 140, 199]); jj = np.zeros(6, np.int64)
    tut = d6_tekillestir(ii, jj, ng, 60)
    sonuc["tekillestir"] = bool(list(tut) == [True, False, False, True, True, False])   # 70: 60 bar sonra -> atlanır; 71: 61. bar -> tutulur
    cs = np.vstack([np.zeros((1, 1), np.int32), np.cumsum(np.array([[0], [1], [0], [0], [1], [0]]), axis=0)])
    sonuc["haber_say"] = bool(_haber_say(cs, np.array([5]), np.array([0]), -1, 0)[0] == 1
                              and _haber_say(cs, np.array([5]), np.array([0]), -5, 0)[0] == 2
                              and _haber_say(cs, np.array([3]), np.array([0]), 0, 0)[0] == 0)
    s1 = pd.DataFrame({"fark": [0.1] * 40, "giris_gunu": pd.date_range("2020-01-01", periods=40, freq="7D")})
    s2 = pd.DataFrame({"fark": [-0.1] * 40, "giris_gunu": pd.date_range("2020-01-01", periods=40, freq="7D")})
    h = d6_h3(s1, s2, B=200)
    sonuc["h3"] = bool(abs(h["h3"] - 0.2) < 1e-12 and abs(h["ci_alt"] - 0.2) < 1e-9)
    pl = d6_plh3(s1, s2, tekrar=50)
    sonuc["plh3"] = bool(pl["yuzdelik"] >= 0.95)
    sonuc["gecti"] = bool(all(sonuc.values()))
    print(json.dumps(sonuc, ensure_ascii=False))
    return sonuc


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_d6(_once=_CK_ONCE_D6, _dosya="iz_ara2_t6_denetim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_D6", {})
    atla = ("_CK_ONCE_D6", "_CK_KAYIT_D6", "_cakisma_kontrol_d6", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "gzip", "time", "pickle", "logging", "argparse", "annotations", "Any",
           "Dict", "List", "Optional", "Tuple", "C", "_log", "_fmt", "_h1", "_h2")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_d6()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARAMA DEVRİ 2 — T6 bağımsız denetim")
    ap.add_argument("komut", choices=["test", "olay", "dogrula", "ist", "pl1", "curut", "kesme", "karsilastir",
                                      "ozet", "hepsi"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "test":
            return 0 if kmt_test()["gecti"] else 3
        if a.komut in ("olay", "hepsi"):
            kmt_olay()
        if a.komut in ("dogrula", "hepsi"):
            kmt_dogrula()
        if a.komut in ("ist", "hepsi"):
            kmt_ist()
        if a.komut in ("pl1", "hepsi"):
            kmt_pl1()
        if a.komut in ("curut", "hepsi"):
            kmt_curut("tekil"); kmt_curut("ham")
        if a.komut in ("kesme", "hepsi"):
            if kmt_kesme()["toplam_fark"] != 0:
                raise D6Hata("kesme testinde fark var (geleceğe bakma kuşkusu)")
        if a.komut in ("karsilastir", "hepsi"):
            kmt_karsilastir()
        if a.komut in ("ozet", "hepsi"):
            kmt_ozet()
        return 0
    except (D6Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


def _sayi(x) -> Optional[float]:
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def _kars_satir(ad: str, benim, olcum, tol: float) -> Dict[str, Any]:
    b, o = _sayi(benim), _sayi(olcum)
    if b is None or o is None:
        es = (benim == olcum)
        return {"alan": ad, "denetim": benim, "olcum": olcum, "fark": None, "esit": bool(es)}
    return {"alan": ad, "denetim": b, "olcum": o, "fark": b - o, "esit": bool(abs(b - o) <= tol)}


def _ist_kars(onek: str, D: Dict[str, Any], O: Dict[str, Any]) -> List[Dict[str, Any]]:
    out = []
    for a, tol in (("n", 0), ("fark_ort", 1e-9), ("fark_medyan", 1e-9), ("ci_alt", 1e-9), ("ci_ust", 1e-9),
                   ("p", 1e-9), ("sira_ort", 1e-9), ("ilk10_pay", 1e-9), ("ilk10_haric_ort", 1e-9),
                   ("ilk10_haric_isaret", 0), ("sicrama_olay", 0)):
        out.append(_kars_satir(f"{onek}.{a}", D.get(a), O.get(a), tol))
    out.append({"alan": f"{onek}.ters_hucre", "denetim": D.get("ters_hucre"), "olcum": O.get("ters_hucre"),
                "fark": None, "esit": D.get("ters_hucre") == O.get("ters_hucre")})
    for h in ("2013-17", "2018-22", "2023-26"):
        for a in ("n", "fark_ort", "ci_alt", "ci_ust"):
            out.append(_kars_satir(f"{onek}.hucre.{h}.{a}", D.get("hucreler", {}).get(h, {}).get(a),
                                   O.get("hucreler", {}).get(h, {}).get(a), 0 if a == "n" else 1e-9))
    return out


def kmt_karsilastir() -> Dict[str, Any]:
    """SON ADIM: ölçümün EN SON json'u ile sayı sayı karşılaştırma (bütün denetim sonuçları yazıldıktan sonra).
    Fark çıkan yerlerde nedeni sınamak için 'hariç = ham (tekilleştirme öncesi) aday günleri' okuması da kurulur."""
    if not os.path.exists(D6_SONUC_OLCUM):
        raise D6Hata(f"ölçüm json'u yok: {D6_SONUC_OLCUM}")
    O = json.load(open(D6_SONUC_OLCUM, encoding="utf-8"))
    Oh = {h["kod"]: h for h in O["hipotez"]}
    ist = _ara_oku("ist.json"); pl1 = _ara_oku("pl1.json"); olay = _ara_oku("olay.json")
    cur = _ara_oku("curut_tekil.json")
    P, K = d6_panel(); HB = d6_haber(P)
    R: Dict[str, Any] = {"olcum_json": {"surum": O.get("surum"), "tarih": O.get("tarih"), "on_kayit": O.get("on_kayit")}}
    # --- olay sayıları
    sa = olay["sicrama_A"]["sayim"]; gr = olay["sicrama_A"]["grup"]
    os_ = O.get("olay_sayim", {})
    R["olay_sayim"] = [
        _kars_satir("sicrama_tum (kuşkusuz, tekilleştirme öncesi)", sa["aday_kuskusuz"] - sa["kusku_atilan"],
                    os_.get("sicrama_tum"), 0),
        _kars_satir("sicrama_tekil", sa["tekil"], os_.get("sicrama_tekil"), 0),
        _kars_satir("HABERLI", gr.get("HABERLI"), os_.get("HABERLI"), 0),
        _kars_satir("HABERSIZ", gr.get("HABERSIZ"), os_.get("HABERSIZ"), 0),
        _kars_satir("ARADA", gr.get("ARADA"), os_.get("ARADA"), 0),
        _kars_satir("h4_tum (habersiz, tekilleştirme öncesi)", olay["h4_A"]["sayim"]["aday_habersiz_once"]
                    - olay["h4_A"]["sayim"]["haberli_atilan"], os_.get("h4_tum"), 0),
        _kars_satir("H4 tekil", olay["h4_A"]["n"], os_.get("H4"), 0)]
    s_f = pd.read_parquet(os.path.join(D6_VERI2, "sec_tum.parquet"), columns=["form", "karar_gunu"])
    fh = s_f["form"].isin(F_H)
    R["haber_sayim"] = [_kars_satir("F_H satır (NaT dahil)", int(fh.sum()), O.get("haber", {}).get("fh_satir"), 0),
                        _kars_satir("HABER hücresi (gün x sembol)", int(HB["Hm"].sum()),
                                    O.get("haber", {}).get("haber_hucre"), 0)]
    # --- birincil istatistik: denetimin kendi kümesi (hariç = tekil olaylar)
    rows: List[Dict[str, Any]] = []
    for k in ("H1", "H2", "H4"):
        rows += _ist_kars(f"{k}[hariç=tekil]", ist["denetim"][k], Oh[k])
        rows.append(_kars_satir(f"{k}[hariç=tekil].kova_lik_dustu", olay[f"olcum_sayim_{k}"]["kova_lik_dustu"],
                                Oh[k]["sayim"]["kova_lik_dustu"], 0))
        rows.append(_kars_satir(f"{k}[hariç=tekil].es_r_ort", ist["denetim"][k]["es_r_ort"],
                                Oh[k]["mutlak"]["es_r_ort"], 1e-9))
        rows.append(_kars_satir(f"{k}.olay_r_ort", ist["denetim"][k]["olay_r_ort"], Oh[k]["mutlak"]["olay_r_ort"], 1e-12))
        rows.append(_kars_satir(f"{k}.olay_r_medyan", ist["denetim"][k]["olay_r_medyan"],
                                Oh[k]["mutlak"]["olay_r_medyan"], 1e-12))
        rows.append(_kars_satir(f"{k}.olay_arti_pay", ist["denetim"][k]["mutlak"]["olay_arti_pay"],
                                Oh[k]["mutlak"]["olay_arti_pay"], 1e-12))
    # --- neden sınaması: hariç = ham aday günleri (tekilleştirme öncesi bütün sıçrama / H4 günleri)
    sic = d6_sicrama(P, K, HB, "A"); h4 = d6_h4(P, K, HB, "A")
    ham_sic, ham_h4 = sic.attrs["ham"], h4.attrs["ham"]
    S2 = {"H1": d6_satirlar(sic[sic["grup"] == "HABERLI"], ham_sic, P=P),
          "H2": d6_satirlar(sic[sic["grup"] == "HABERSIZ"], ham_sic, P=P),
          "H4": d6_satirlar(h4, ham_h4, P=P)}
    ist2 = {k: d6_ist(S2[k], YON[k]) for k in S2}
    for k in ("H1", "H2", "H4"):
        rows += _ist_kars(f"{k}[hariç=ham]", ist2[k], Oh[k])
        rows.append(_kars_satir(f"{k}[hariç=ham].kova_lik_dustu", S2[k].attrs["sayim"]["kova_lik_dustu"],
                                Oh[k]["sayim"]["kova_lik_dustu"], 0))
        rows.append(_kars_satir(f"{k}[hariç=ham].kova_mom_dustu", S2[k].attrs["sayim"]["kova_mom_dustu"],
                                Oh[k]["sayim"]["kova_mom_dustu"], 0))
        rows.append(_kars_satir(f"{k}[hariç=ham].es_r_ort", ist2[k]["es_r_ort"], Oh[k]["mutlak"]["es_r_ort"], 1e-9))
        rows.append(_kars_satir(f"{k}[hariç=ham].es_r_medyan", ist2[k]["es_r_medyan"],
                                Oh[k]["mutlak"]["es_r_medyan"], 1e-9))
    h3a = d6_h3(S2["H1"], S2["H2"]); plh3a = d6_plh3(S2["H1"], S2["H2"], tekrar=200)
    for nm, D3 in (("H3[hariç=tekil]", ist["denetim"]["H3"]), ("H3[hariç=ham]", h3a)):
        rows += [_kars_satir(f"{nm}.h3", D3["h3"], Oh["H3"]["fark"], 1e-9),
                 _kars_satir(f"{nm}.ci_alt", D3["ci_alt"], Oh["H3"]["ci_alt"], 1e-9),
                 _kars_satir(f"{nm}.ci_ust", D3["ci_ust"], Oh["H3"]["ci_ust"], 1e-9),
                 _kars_satir(f"{nm}.p", D3["p"], Oh["H3"]["p"], 1e-9)]
        for h in ("2013-17", "2018-22", "2023-26"):
            for a in ("h3", "ci_alt", "ci_ust"):
                rows.append(_kars_satir(f"{nm}.hucre.{h}.{a}", D3["hucreler"][h].get(a),
                                        Oh["H3"]["hucreler"][h].get(a), 1e-9))
    rows.append(_kars_satir("PL-H3 yüzdelik [hariç=tekil]", ist["denetim"]["PL_H3"]["yuzdelik"],
                            Oh["H3"].get("plh3_yuzdelik"), 0))
    rows.append(_kars_satir("PL-H3 yüzdelik [hariç=ham]", plh3a["yuzdelik"], Oh["H3"].get("plh3_yuzdelik"), 0))
    rows.append(_kars_satir("PL-H3 p95 [hariç=ham]", plh3a["p95"], Oh["H3"]["plh3"].get("p95"), 1e-9))
    for k in ("H1", "H2", "H4"):
        for a in ("pay", "yanlilik", "temiz"):
            rows.append(_kars_satir(f"PL1 {k}.{a} (denetim 50 / ölçüm {Oh[k]['pl1'].get('tekrar')} tekrar)",
                                    pl1[k][a], Oh[k]["pl1"].get(a), 0))
        if "B_kolu" in Oh[k]:
            for a in ("n", "fark_ort", "ci_alt", "ci_ust"):
                rows.append(_kars_satir(f"B evreni {k}.{a} [hariç=tekil]", cur["B_evreni"][k].get(a),
                                        Oh[k]["B_kolu"].get(a), 0 if a == "n" else 1e-9))
        rows.append(_kars_satir(f"{k}.oneri_karar", None, Oh[k].get("oneri_karar"), 0))
    rows.append(_kars_satir("H3.oneri_karar", None, Oh["H3"].get("oneri_karar"), 0))
    R["satirlar"] = rows
    R["hariç_ham_ozet"] = {k: _kisa(ist2[k]) for k in ist2}
    R["hariç_ham_ozet"]["H3"] = _kisa3(h3a); R["hariç_ham_ozet"]["PL_H3"] = plh3a
    R["hariç_ham_sayim"] = {"sicrama_ham": int(len(ham_sic)), "h4_ham": int(len(ham_h4))}
    _ara_yaz("karsilastir.json", R)
    return R


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
