# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVİR 7 / Y2 — AYRILMA: ANA ŞİRKETTEN AYRILAN YENİ ŞİRKETLER
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK16_AYRILMA_ON_KAYIT_2026-12-08.md, commit 9264d89;
uygulama ayrıntıları IZ_ARA_AYRILMA_KONTROL.md Y1-Y24).

Önek `ay_`. iz_ara_cetvel.py ve iz_ara_8k.py DEĞİŞTİRİLMEDEN içe aktarılır.
  AYRILMA = ilk 10-12B (>= 2012-06-01) + panelde ilk geçerli bar F, 0 .. 400 takvim günü sonra (F'den önce bar yok).
  GİRİŞ = AO[F + 20]; ölçü r250; EŞ = aynı gün, U(t) içinde aynı OYN20 beşte biri x DV20 üçte biri, en az 10.
SIRA (değişmez): test -> olay (yalnız sayılar) -> plasebo (kalibrasyon + PL1) -> kos (bir kez).
Komutlar:  python -I iz_ara_ayrilma.py test | olay | plasebo | kos
"""
from __future__ import annotations

_CK_ONCE_AY = {k: id(v) for k, v in globals().items()}

import os
import sys
import glob
import gzip
import json
import time
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ay_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ay_REPO = os.path.abspath(os.path.join(ay_DIZIN, "..", ".."))
if ay_DIZIN not in sys.path:
    sys.path.insert(0, ay_DIZIN)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_8k as K8          # noqa: E402

ay_SURUM = "iz_ara_ayrilma 1.0 (2026-12-08; Devir 7 / Y2)"
ay_SCR = os.path.join(C.IA_SCR, "ayrilma")
ay_SEC_HAM = os.path.join(C.IA_SCR, "veri", "sec_ham")
ay_SEC_PARQ = os.path.join(C.IA_SCR, "veri", "sec_bildirim.parquet")
ay_KONTROL = os.path.join(ay_DIZIN, "IZ_ARA_AYRILMA_KONTROL.md")
ay_SONUC = os.path.join(ay_DIZIN, "iz_ara_ayrilma_sonuc.json")
ay_D10_BAS = pd.Timestamp("2012-06-01")
ay_MAX_GUN = 400
ay_GIRIS_K = 20
ay_H = 250
ay_H60 = 60
ay_ESIK = 200_000.0
ay_GECMIS = 250
ay_MIN_ES = 10
ay_MIN_N = 60
ay_PENC = 20
ay_PENC_MIN = 15
ay_B = 2000
ay_SEED = 20261208
ay_ILERI_BAS = pd.Timestamp("2025-09-01")
ay_HUCRELER = [("2013-17", 2013, 2017), ("2018-21", 2018, 2021), ("2022-25", 2022, 2025)]
ay_FORM_AYR = ("10-12B", "10-12B/A")
ay_FORM_IPO = ("S-1", "424B4")
ay_BILINEN = ("CARR", "OTIS", "GEHC", "KD", "CEG", "VLTO", "SOLV", "GEV", "FTV", "CTVA", "DOW", "OGN", "VNT",
              "ABBV", "WRK", "LW", "BHF", "IAC", "KHC")

_log = logging.getLogger("iz_ara_ayrilma")
if not _log.handlers:
    _hy = logging.StreamHandler(sys.stderr)
    _hy.setFormatter(logging.Formatter("%(asctime)s ay %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hy)
    _log.setLevel(logging.INFO)


class AYHata(RuntimeError):
    """Ayrılma ölçüm hatası."""


def ay_kapi() -> None:
    if ay_REPO not in sys.path:
        sys.path.insert(0, ay_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ay_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(ay_SCR, exist_ok=True)
    return os.path.join(ay_SCR, ad)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _durum(adim: str, **k) -> None:
    yol = _scr("durum.json")
    d = {}
    if os.path.exists(yol):
        try:
            d = json.load(open(yol, encoding="utf-8"))
        except Exception:
            d = {}
    d[adim] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), **k}
    d["son_adim"] = adim
    _jyaz(d, yol)


# ------------------------------------------------------------------ SEC (Y1-Y3)
def ay_sec_formlar(yenile: bool = False) -> pd.DataFrame:
    """Ham SEC dosyalarından (ana + ek sayfa) yalnız 10-12B, 10-12B/A, S-1, 424B4 satırları: cik, form, tarih."""
    onb = _scr("sec_form.parquet")
    if os.path.exists(onb) and not yenile:
        return pd.read_parquet(onb)
    dosyalar = sorted(glob.glob(os.path.join(ay_SEC_HAM, "CIK*.json.gz")))
    if not dosyalar:
        raise AYHata(f"ham SEC dosyası yok: {ay_SEC_HAM}")
    istenen = set(ay_FORM_AYR + ay_FORM_IPO)
    satir: List[Tuple[int, str, str, str]] = []
    hata = 0
    for yol in dosyalar:
        ad = os.path.basename(yol)
        try:
            cik = int(ad[3:13])
            with gzip.open(yol, "rt", encoding="utf-8") as f:
                d = json.load(f)
            sut = d["filings"]["recent"] if isinstance(d, dict) and "filings" in d else d
            fo, ft, ac = sut.get("form", []), sut.get("filingDate", []), sut.get("accessionNumber", [])
            for k in range(len(fo)):
                if fo[k] in istenen:
                    satir.append((cik, fo[k], ft[k], ac[k] if k < len(ac) else ""))
        except Exception as e:
            hata += 1
            _log.warning("okunamadı %s: %s", ad, e)
    df = pd.DataFrame(satir, columns=["cik", "form", "tarih", "accession"])
    df["tarih"] = pd.to_datetime(df["tarih"])
    df = df.drop_duplicates(["cik", "accession", "form"]).reset_index(drop=True)
    df.to_parquet(onb, index=False)
    _log.info("SEC form satırı %d (dosya %d, hata %d)", len(df), len(dosyalar), hata)
    if hata:
        raise AYHata(f"{hata} ham SEC dosyası okunamadı")
    return df


def ay_sembol_cik() -> Dict[str, int]:
    s = pd.read_parquet(ay_SEC_PARQ, columns=["sembol", "cik"]).drop_duplicates()
    if s["sembol"].duplicated().any():
        raise AYHata("sembol başına birden çok CIK")
    return dict(zip(s["sembol"], s["cik"].astype(int)))


# ------------------------------------------------------------------ PANEL TÜREVLERİ (Y6-Y7)
_AY_BELLEK: Dict[str, Any] = {}


def ay_turev(P: Dict[str, Any]) -> Dict[str, np.ndarray]:
    """DV20 (geçerli barların DV ortalaması, en az 15), OYN20 (19 log getiri std, en az 15), U maskesi."""
    a = P.get("_kimlik", "?")
    if a in _AY_BELLEK:
        return _AY_BELLEK[a]
    t0 = time.time()
    DV = np.where(P["gec"], P["DV"], np.nan)
    dv20 = pd.DataFrame(DV).rolling(ay_PENC, min_periods=ay_PENC_MIN).mean().to_numpy()
    A = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full_like(A, np.nan)
        lr[1:] = np.log(A[1:] / A[:-1])
    oyn20 = pd.DataFrame(lr).rolling(ay_PENC - 1, min_periods=ay_PENC_MIN).std().to_numpy()
    U = (dv20 >= ay_ESIK) & (P["ngec"] >= ay_GECMIS) & np.isfinite(oyn20)
    M = {"dv20": dv20, "oyn20": oyn20, "U": U}
    _AY_BELLEK[a] = M
    _log.info("türev %.1f sn", time.time() - t0)
    return M


def _dilim(deger_havuz: np.ndarray, x: np.ndarray, k: int) -> np.ndarray:
    """Rank tabanlı dilim: q = floor(#(havuz < x) * k / n) (cetvel _kesit_dilim ile aynı kural)."""
    s = np.sort(deger_havuz)
    n = len(s)
    q = np.floor(np.searchsorted(s, x, side="left") * k / max(n, 1)).astype(int)
    return np.minimum(q, k - 1)


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


def ay_gun_r(P, t: int, h: int, sicrama: str = C.IA_SICRAMA_MOD) -> Tuple[np.ndarray, np.ndarray]:
    """Gün t için bütün hisselerde r_h = ACf[t+h]/AO[t+1]-1 ve geçerlilik (giriş barı geçerli, sonlu,
    t+h <= kesik, pencerede x3 yukarı sıçrama yok)."""
    son = _son_satir(P)
    N = P["ACf"].shape[1]
    if t + h > son or t + 1 >= len(P["tarih"]):
        return np.full(N, np.nan), np.zeros(N, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = P["ACf"][t + h] / P["AO"][t + 1] - 1.0
    ok = P["gec"][t + 1] & np.isfinite(r)
    sic = C.ia_sicrama_cs(P, sicrama)
    if sic is not None:
        ok &= (sic[t + h] - sic[t]) == 0
    return r, ok


def ay_kova(P, M, t: int, j: int, oyn_kip: bool = True, dv_tek: Optional[float] = None
            ) -> Optional[Dict[str, Any]]:
    """Gün t'de olay j'nin kovası ve aynı kovadaki U(t) üyeleri (getiriden önceki kısım; Y7-Y8)."""
    U = M["U"][t].copy()
    U[j] = False
    if U.sum() < 5:
        return None
    dv = M["dv20"][t]
    x_dv = dv[j] if dv_tek is None else dv_tek
    if not np.isfinite(x_dv) or x_dv < ay_ESIK:
        return {"neden": "dv"}
    uy = np.nonzero(U)[0]
    qd_h = _dilim(dv[uy], dv[uy], 3); qd_e = int(_dilim(dv[uy], np.array([x_dv]), 3)[0])
    m = qd_h == qd_e
    qo_e = None
    if oyn_kip:
        o = M["oyn20"][t]
        if not np.isfinite(o[j]):
            return {"neden": "oyn"}
        qo_h = _dilim(o[uy], o[uy], 5); qo_e = int(_dilim(o[uy], np.array([o[j]]), 5)[0])
        m &= qo_h == qo_e
    return {"neden": None, "uye": uy[m], "qd": qd_e, "qo": qo_e}


def _sira(r_olay: float, r_es: np.ndarray) -> float:
    return float((np.sum(r_es < r_olay) + 0.5 * np.sum(r_es == r_olay)) / len(r_es) - 0.5)


# ------------------------------------------------------------------ OLAYLAR (Y3-Y5, Y15)
def ay_olay_kur(P, M, sf: pd.DataFrame, sc: Dict[str, int]) -> Dict[str, Any]:
    """Ayrılma ve yeni kote olay tabloları (getiri yok). Sayaçlar döner."""
    takv = P["tarih"]
    ilk_gun = takv[0]
    cikf = {v: k for k, v in sc.items()}
    ay10 = sf[sf["form"].isin(ay_FORM_AYR)].groupby("cik")["tarih"].min()
    ipo = sf[sf["form"].isin(ay_FORM_IPO)].groupby("cik")["tarih"].min()
    gec = P["gec"]
    sonlu = np.isfinite(P["ACf"])
    son = _son_satir(P)
    say: Dict[str, Any] = {"cik_10_12b_hepsi": int(len(ay10)), "cik_10_12b_2012_06_sonra": int((ay10 >= ay_D10_BAS).sum()),
                           "panel_cik": len(cikf)}

    def _f(j):
        f0 = int(np.argmax(sonlu[:, j])) if sonlu[:, j].any() else -1
        f = int(np.argmax(gec[:, j])) if gec[:, j].any() else -1
        return f0, f

    satir_a, elen_a = [], {"panelde_yok": 0, "panel_ilk_gun": 0, "eski_hisse": 0, "f_400_disi": 0, "gecerli_bar_yok": 0}
    for cik, d10 in ay10.items():
        if d10 < ay_D10_BAS:
            continue
        s = cikf.get(int(cik))
        if s is None or s not in P["j"]:
            elen_a["panelde_yok"] += 1; continue
        j = P["j"][s]; f0, f = _f(j)
        if f < 0:
            elen_a["gecerli_bar_yok"] += 1; continue
        if takv[f0] == ilk_gun:
            elen_a["panel_ilk_gun"] += 1; continue
        if takv[f0] < d10:
            elen_a["eski_hisse"] += 1; continue
        gun = (takv[f] - d10).days
        if gun < 0 or gun > ay_MAX_GUN:
            elen_a["f_400_disi"] += 1; continue
        satir_a.append({"sembol": s, "cik": int(cik), "d10": d10, "F0": takv[f0], "F": takv[f], "f": f, "j": j,
                        "gun": gun})
    A = pd.DataFrame(satir_a)
    say["ayrilma_elenen"] = elen_a
    say["ayrilma_hisse"] = int(len(A))

    satir_y, elen_y = [], {"panel_ilk_gun": 0, "eski_hisse": 0, "ipo_400_disi": 0, "ayrilma_10_12b": 0,
                           "spac": 0, "gecerli_bar_yok": 0}
    for cik, e in ipo.items():
        s = cikf.get(int(cik))
        if s is None or s not in P["j"]:
            continue
        j = P["j"][s]; f0, f = _f(j)
        if f < 0:
            elen_y["gecerli_bar_yok"] += 1; continue
        if takv[f0] == ilk_gun:
            elen_y["panel_ilk_gun"] += 1; continue
        if takv[f0] < e:
            elen_y["eski_hisse"] += 1; continue
        gun = (takv[f] - e).days
        if gun < 0 or gun > ay_MAX_GUN:
            elen_y["ipo_400_disi"] += 1; continue
        t_g = min(f + ay_GIRIS_K - 1, len(takv) - 1)
        if int(cik) in ay10.index and ay10[int(cik)] <= takv[t_g]:
            elen_y["ayrilma_10_12b"] += 1; continue
        satir_y.append({"sembol": s, "cik": int(cik), "d10": e, "F0": takv[f0], "F": takv[f], "f": f, "j": j,
                        "gun": gun})
    Y = pd.DataFrame(satir_y)
    say["yeni_kote_aday"] = int(len(Y))
    say["yeni_kote_elenen"] = elen_y
    return {"A": A, "Y": Y, "say": say}


def _ham_fiyat(semboller: List[str]) -> Dict[str, pd.DataFrame]:
    import pickle
    d = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    return {s: d[s] for s in semboller if s in d}


def ay_spac_maske(Y: pd.DataFrame) -> np.ndarray:
    """P3 SPAC ayıklaması ekran fiyatıyla (ham fiyat dosyası): ilk 60 geçerli günde bütün kapanışlar 9,50-10,50 $
    VE günlük boy (H-L)/C ortancası < %0,5 -> SPAC (True)."""
    if len(Y) == 0:
        return np.zeros(0, bool)
    ham = _ham_fiyat(list(Y["sembol"]))
    out = np.zeros(len(Y), bool)
    for n, (s, F) in enumerate(zip(Y["sembol"], Y["F"])):
        df = ham.get(s)
        if df is None:
            continue
        df = df[(df.index >= F)]
        df = df[(df["Volume"] > 0) & (df["High"] > df["Low"])].iloc[:60]
        if len(df) == 0:
            continue
        c = df["Close"].to_numpy(float)
        boy = ((df["High"] - df["Low"]) / df["Close"]).to_numpy(float)
        out[n] = bool(np.all((c >= 9.5) & (c <= 10.5)) and np.nanmedian(boy) < 0.005)
    return out


def ay_olcum_kur(P, M, O: pd.DataFrame, k_giris: int = ay_GIRIS_K, h: int = ay_H, oyn_kip: bool = True,
                 dv_tek_kip: bool = False, sicrama: str = C.IA_SICRAMA_MOD, getiri: bool = False
                 ) -> Tuple[pd.DataFrame, Dict[str, int], Dict[int, Dict[str, Any]]]:
    """Her olay için t = f + k - 1, g = t + 1; kova, eş kümesi, ölçülebilirlik. getiri=False iken r okunmaz
    (yalnız geçerlilik). Döner: satırlar, sayaç, gün önbelleği."""
    T = len(P["tarih"])
    say = {"giris_gecersiz": 0, "pencere_kesik": 0, "olay_r_gecersiz": 0, "dv_esik": 0, "oyn_yok": 0,
           "es_az": 0, "olculen": 0}
    gun_onb: Dict[int, Dict[str, Any]] = {}
    out = []
    for _, o in O.iterrows():
        t = int(o["f"]) + k_giris - 1
        j = int(o["j"])
        row = {"sembol": o["sembol"], "cik": o["cik"], "d10": o["d10"], "F": o["F"], "t_satir": t}
        if t + 1 >= T:
            say["pencere_kesik"] += 1; continue
        row["t"] = P["tarih"][t]; row["giris_gunu"] = P["tarih"][t + 1]
        if t not in gun_onb:
            r, ok = ay_gun_r(P, t, h, sicrama)
            gun_onb[t] = {"r": r, "ok": ok}
        g = gun_onb[t]
        if not P["gec"][t + 1, j]:
            say["giris_gecersiz"] += 1; row["durum"] = "giris_gecersiz"; out.append(row); continue
        if t + h > _son_satir(P):
            say["pencere_kesik"] += 1; row["durum"] = "pencere_kesik"; out.append(row); continue
        if not g["ok"][j]:
            say["olay_r_gecersiz"] += 1; row["durum"] = "olay_r_gecersiz"; out.append(row); continue
        dv_tek = None
        if dv_tek_kip:
            dv_tek = float(P["DV"][t, j]) if P["gec"][t, j] else np.nan
        kv = ay_kova(P, M, t, j, oyn_kip=oyn_kip, dv_tek=dv_tek)
        if kv is None or kv.get("neden") == "dv":
            say["dv_esik"] += 1; row["durum"] = "dv_esik"; out.append(row); continue
        if kv.get("neden") == "oyn":
            say["oyn_yok"] += 1; row["durum"] = "oyn_yok"; out.append(row); continue
        es = kv["uye"][g["ok"][kv["uye"]]]
        es = es[es != j]
        row["es_n"] = int(len(es)); row["qd"] = kv["qd"]; row["qo"] = kv["qo"]
        if len(es) < ay_MIN_ES:
            say["es_az"] += 1; row["durum"] = "es_az"; out.append(row); continue
        row["durum"] = "olculen"; row["_es"] = es; row["j"] = j
        say["olculen"] += 1
        if getiri:
            ro = float(g["r"][j]); re = g["r"][es]
            row.update({"giris": float(P["AO"][t + 1, j]), "r": ro, "es_ort": float(np.mean(re)),
                        "es_med": float(np.median(re)), "fark": ro - float(np.mean(re)), "sira": _sira(ro, re)})
        out.append(row)
    S = pd.DataFrame(out)
    if len(S) and "giris_gunu" in S:
        y = pd.to_datetime(S["giris_gunu"]).dt.year
        S["hucre"] = None
        for ad, a, b in ay_HUCRELER:
            S.loc[(y >= a) & (y <= b), "hucre"] = ad
    return S, say, gun_onb


# ------------------------------------------------------------------ İSTATİSTİK (Y12)
def _kid(tarih: pd.Series) -> np.ndarray:
    d = pd.to_datetime(tarih)
    return pd.factorize((d.dt.year * 12 + d.dt.month).to_numpy())[0]


def ay_boot(deger: np.ndarray, tarih: pd.Series, B: int = ay_B, seed: int = ay_SEED) -> Dict[str, Any]:
    deger = np.asarray(deger, float)
    if len(deger) == 0:
        return {"n": 0, "ort": None, "alt": None, "ust": None, "p": None}
    kid = _kid(tarih)
    b = C._boot_ort(deger, kid, B=B, seed=seed)
    return {"n": int(len(deger)), "ort": float(np.mean(deger)), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b), "se": float(np.nanstd(b))}


def ay_fark_boot(d1: np.ndarray, t1: pd.Series, d2: np.ndarray, t2: pd.Series, B: int = ay_B,
                 seed: int = ay_SEED) -> Dict[str, Any]:
    """İki kümenin ortalama farkı; aylar ortak küme (iki kümenin ayları birlikte yeniden örneklenir)."""
    a1 = pd.to_datetime(t1); a2 = pd.to_datetime(t2)
    ay1 = (a1.dt.year * 12 + a1.dt.month).to_numpy(); ay2 = (a2.dt.year * 12 + a2.dt.month).to_numpy()
    kod, inv = np.unique(np.concatenate([ay1, ay2]), return_inverse=True)
    k1, k2 = inv[:len(ay1)], inv[len(ay1):]
    K = len(kod)
    s1 = np.bincount(k1, weights=d1, minlength=K); c1 = np.bincount(k1, minlength=K).astype(float)
    s2 = np.bincount(k2, weights=d2, minlength=K); c2 = np.bincount(k2, minlength=K).astype(float)
    W = C._boot_agirlik(K, B, seed)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = (W @ s1) / (W @ c1) - (W @ s2) / (W @ c2)
    return {"fark": float(np.mean(d1) - np.mean(d2)), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b)}


def ay_ozet(S: pd.DataFrame, seed: int = ay_SEED) -> Dict[str, Any]:
    m = S[S["durum"] == "olculen"]
    sira = ay_boot(m["sira"].to_numpy(), m["giris_gunu"], seed=seed)
    fark = ay_boot(m["fark"].to_numpy(), m["giris_gunu"], seed=seed)
    o = m.sort_values("fark", ascending=False)
    ilk10 = o.iloc[10:]
    s10 = ay_boot(ilk10["sira"].to_numpy(), ilk10["giris_gunu"], seed=seed) if len(ilk10) else {}
    top = float(o["fark"].iloc[:10].sum() / o["fark"].sum()) if len(o) and o["fark"].sum() != 0 else None
    huc = {}
    for ad, _, _ in ay_HUCRELER:
        h = m[m["hucre"] == ad]
        huc[ad] = {"sira": ay_boot(h["sira"].to_numpy(), h["giris_gunu"], seed=seed + 1) if len(h) else {"n": 0},
                   "fark_ort": float(h["fark"].mean()) if len(h) else None,
                   "fark_med": float(h["fark"].median()) if len(h) else None}
    ters = [ad for ad, v in huc.items() if v["sira"].get("n", 0) >= 30 and v["sira"]["ust"] is not None
            and v["sira"]["ust"] < 0]
    return {"n": int(len(m)), "sira": sira, "fark": fark, "fark_med": float(m["fark"].median()) if len(m) else None,
            "fark_ilk10_haric_ort": float(ilk10["fark"].mean()) if len(ilk10) else None,
            "fark_ilk10_haric_med": float(ilk10["fark"].median()) if len(ilk10) else None,
            "sira_ilk10_haric": s10, "ilk10_pay": top, "hucreler": huc, "ters_hucre": ters,
            "r_olay_ort": float(m["r"].mean()) if len(m) else None, "r_olay_med": float(m["r"].median()) if len(m) else None,
            "r_es_ort": float(m["es_ort"].mean()) if len(m) else None,
            "r_es_med": float(m["es_med"].median()) if len(m) else None,
            "olay_arti_pay": float((m["r"] > 0).mean()) if len(m) else None}


# ------------------------------------------------------------------ PL1 ve KALİBRASYON (Y13-Y14)
def _sahte_hazirla(S: pd.DataFrame, gun_onb) -> List[Tuple[int, np.ndarray, pd.Timestamp]]:
    m = S[S["durum"] == "olculen"]
    return [(int(t), gun_onb[int(t)]["r"][es], gd) for t, es, gd in zip(m["t_satir"], m["_es"], m["giris_gunu"])]


def _sahte_ciz(H, rng, delta: float = 0.0) -> np.ndarray:
    out = np.empty(len(H))
    for n, (_, r, _) in enumerate(H):
        k = rng.integers(len(r))
        x = r[k] + delta
        diger = np.delete(r, k)
        out[n] = (np.sum(diger < x) + 0.5 * np.sum(diger == x)) / len(diger) - 0.5
    return out


def ay_pl1(H, tarih: pd.Series, tekrar: int = 200, seed: int = 11) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    kid = _kid(tarih); K = int(kid.max()) + 1
    ort, alt_pos = [], 0
    for rep in range(tekrar):
        s = _sahte_ciz(H, rng)
        b = C._boot_ort(s, kid, B=500, seed=rep)
        a = float(np.nanpercentile(b, 2.5))
        ort.append(float(s.mean())); alt_pos += a > 0
    pay = alt_pos / tekrar; yan = float(np.mean(ort))
    return {"tekrar": tekrar, "alt_uc_pozitif_pay": pay, "yanlilik": yan,
            "temiz": bool(pay <= 0.10 and abs(yan) <= 0.01), "kume": K}


def ay_delta_bul(H, hedef: float, seed: int = 77, n_ciz: int = 5000) -> float:
    rng = np.random.default_rng(seed)
    idx = rng.integers(len(H), size=n_ciz)
    kk = [rng.integers(len(H[i][1])) for i in idx]

    def ort(d):
        v = []
        for i, k in zip(idx, kk):
            r = H[i][1]; x = r[k] + d; diger = np.delete(r, k)
            v.append((np.sum(diger < x) + 0.5 * np.sum(diger == x)) / len(diger) - 0.5)
        return float(np.mean(v))
    taban = ort(0.0)
    lo, hi = 0.0, 3.0
    for _ in range(30):
        md = (lo + hi) / 2
        if ort(md) - taban < hedef:
            lo = md
        else:
            hi = md
    return (lo + hi) / 2


def ay_kalibrasyon(H, tarih: pd.Series, tekrar: int = 100, seed: int = 31) -> Dict[str, Any]:
    kid = _kid(tarih)
    out = {}
    for hedef in (0.0, 0.03, 0.05, 0.10):
        d = 0.0 if hedef == 0 else ay_delta_bul(H, hedef)
        rng = np.random.default_rng(seed + int(hedef * 1000))
        gec = 0; ters = 0; ort = []
        for rep in range(tekrar):
            s = _sahte_ciz(H, rng, d)
            b = C._boot_ort(s, kid, B=1000, seed=rep)
            a, u = np.nanpercentile(b, [2.5, 97.5])
            gec += a > 0; ters += u < 0; ort.append(s.mean())
        out[f"{hedef:+.2f}"] = {"delta_getiri": d, "yakalama": gec / tekrar, "ters": ters / tekrar,
                                "ort_sira": float(np.mean(ort))}
    return {"n": len(H), "tekrar": tekrar, "duzey": out}


# ------------------------------------------------------------------ OLASILIK / PORTFÖY (Y17-Y18)
def ay_olasilik(P, S: pd.DataFrame, h: int = ay_H) -> pd.DataFrame:
    m = S[S["durum"] == "olculen"].copy()
    p100o, p100e, p50o, p50e = [], [], [], []
    for t, j, es in zip(m["t_satir"].astype(int), m["j"].astype(int), m["_es"]):
        g = t + 1
        A = P["ACf"][g:g + h]
        giris = P["AO"][g]
        with np.errstate(invalid="ignore", divide="ignore"):
            mx = np.nanmax(A[:, np.r_[j, es]], axis=0) / giris[np.r_[j, es]]
            mn = np.nanmin(A[:, np.r_[j, es]], axis=0) / giris[np.r_[j, es]]
        p100o.append(float(mx[0] >= 2)); p100e.append(float(np.mean(mx[1:] >= 2)))
        p50o.append(float(mn[0] <= 0.5)); p50e.append(float(np.mean(mn[1:] <= 0.5)))
    m["p100_olay"] = p100o; m["p100_es"] = p100e; m["p50_olay"] = p50o; m["p50_es"] = p50e
    return m


def ay_portfoy(P, m: pd.DataFrame, gun_onb, tekrar: int = 200) -> Dict[str, Any]:
    giris = (m["t_satir"].to_numpy(int) + 1); cikis = giris + ay_H - 1
    r = m["r"].to_numpy(float)
    gercek = K8._portfoy(giris, cikis, r, np.random.default_rng(4243).random(len(m)), yuva=5)
    sira_ar = [K8._portfoy(giris, cikis, r, np.random.default_rng(10_000 + k).random(len(m)), yuva=5)
               for k in range(tekrar)]
    rng = np.random.default_rng(4244)
    rast = []
    esr = [gun_onb[int(t)]["r"][es] for t, es in zip(m["t_satir"], m["_es"])]
    for k in range(tekrar):
        rr = np.array([x[rng.integers(len(x))] for x in esr])
        rast.append(K8._portfoy(giris, cikis, rr, rng.random(len(m)), yuva=5))
    q90 = float(np.percentile(rast, 90))
    return {"gercek": gercek, "rastgele_q90": q90, "rastgele_ort": float(np.mean(rast)),
            "gercek_sira_aralik": [float(np.percentile(sira_ar, 5)), float(np.percentile(sira_ar, 95))],
            "gecti": bool(gercek > q90), "yuva": 5}


# ------------------------------------------------------------------ KESME ve SENTETİK (Y22-Y23)
def ay_kesme(P, M, S: pd.DataFrame, n: int = 50, seed: int = 50, sizinti: bool = False) -> Dict[str, Any]:
    """Fiyat t'den sonra silinip OYN20, DV20, U(t), kova bağımsız kodla yeniden; kova üyeliği karşılaştırılır."""
    m = S[S["durum"] == "olculen"]
    rng = np.random.default_rng(seed)
    sec = m.iloc[rng.choice(len(m), size=min(n, len(m)), replace=False)]
    fark = 0
    for _, o in sec.iterrows():
        t, j = int(o["t_satir"]), int(o["j"])
        k = t + 2 if sizinti else t + 1
        A = P["ACf"][max(0, t - 30):k]; G = P["gec"][max(0, t - 30):k]; DV = P["DV"][max(0, t - 30):k]
        ng = P["ngec"][t]
        Dm = np.where(G, DV, np.nan)[-ay_PENC:]
        cnt = np.isfinite(Dm).sum(0)
        with np.errstate(invalid="ignore"):
            dv = np.where(cnt >= ay_PENC_MIN, np.nansum(Dm, 0) / np.maximum(cnt, 1), np.nan)
            lr = np.log(A[1:] / A[:-1])[-(ay_PENC - 1):]
        cnl = np.isfinite(lr).sum(0)
        oy = np.where(cnl >= ay_PENC_MIN, np.nanstd(lr, 0, ddof=1), np.nan)
        U = (dv >= ay_ESIK) & (ng >= ay_GECMIS) & np.isfinite(oy)
        U[j] = False
        uy = np.nonzero(U)[0]
        qd = _dilim(dv[uy], dv[uy], 3); qde = _dilim(dv[uy], np.array([dv[j]]), 3)[0]
        qo = _dilim(oy[uy], oy[uy], 5); qoe = _dilim(oy[uy], np.array([oy[j]]), 5)[0]
        uye = set(uy[(qd == qde) & (qo == qoe)])
        kv = ay_kova(P, M, t, j)
        if kv is None or kv.get("neden") is not None or set(kv["uye"]) != uye:
            fark += 1
    return {"n": int(len(sec)), "fark": fark, "sizinti": sizinti}


def ay_test_komut() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    # sıra ölçüsü
    R["sira_ust"] = _sira(1.0, np.array([0.1, 0.2, 0.3])) == 0.5
    R["sira_alt"] = _sira(-1.0, np.array([0.1, 0.2, 0.3])) == -0.5
    R["sira_esit"] = abs(_sira(0.2, np.array([0.1, 0.2, 0.3]))) < 1e-12
    # dilim: rank kuralı
    v = np.arange(10, dtype=float)
    R["dilim"] = list(_dilim(v, v, 5)) == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]
    # sentetik panel: 200 hisse, 700 gün; olay hissesi 400. gün listelenir
    rng = np.random.default_rng(1)
    T, N = 700, 200
    lr = rng.normal(0, 0.02, (T, N)) * np.linspace(0.5, 2, N)
    A = 20 * np.exp(np.cumsum(lr, 0))
    olay = N - 1
    A[:400, olay] = np.nan
    gec = np.isfinite(A)
    P = {"tarih": pd.bdate_range("2015-01-01", periods=T), "ACf": A.copy(), "AO": A.copy(), "gec": gec,
         "DV": np.where(gec, 1e6 * (1 + np.arange(N) / N), np.nan), "ngec": np.cumsum(gec, 0), "j": {}, "sem": [],
         "_kimlik": "sentetik#1"}
    son_onc = C.IA_KESIK
    try:
        C.IA_KESIK = P["tarih"][-1]
        M = ay_turev(P)
        sic = C._IA_BELLEK.setdefault(f"sic:{C.IA_SICRAMA_MOD}:{P['_kimlik']}", np.zeros((T, N), np.int32))
        O = pd.DataFrame([{"sembol": "X", "cik": 1, "d10": P["tarih"][390], "F": P["tarih"][400], "f": 400,
                           "j": olay}])
        S0, say0, g0 = ay_olcum_kur(P, M, O, getiri=True)
        R["sentetik_olculdu"] = say0["olculen"] == 1
        # gömülü etki: olayın 250 günlük getirisi +x (son kapanış çarpanı)
        A2 = A.copy(); t = 400 + ay_GIRIS_K - 1
        A2[t + ay_H:, olay] *= 1.5
        P2 = dict(P); P2["ACf"] = A2; P2["_kimlik"] = "sentetik#2"
        C._IA_BELLEK[f"sic:{C.IA_SICRAMA_MOD}:sentetik#2"] = sic
        _AY_BELLEK["sentetik#2"] = M
        S2, _, _ = ay_olcum_kur(P2, M, O, getiri=True)
        r1 = S0.iloc[0]["r"]; r2 = S2.iloc[0]["r"]
        R["gomulu_yakalandi"] = abs((r2 - S2.iloc[0]["es_ort"]) - (S0.iloc[0]["fark"] + (1 + r1) * 0.5)) < 1e-9
        A3 = A2.copy(); A3[t + ay_H:, olay] *= 100
        P3 = dict(P2); P3["ACf"] = A3; P3["_kimlik"] = "sentetik#3"
        C._IA_BELLEK[f"sic:{C.IA_SICRAMA_MOD}:sentetik#3"] = sic; _AY_BELLEK["sentetik#3"] = M
        S3, _, _ = ay_olcum_kur(P3, M, O, getiri=True)
        R["olay_en_ust_sira_0_5"] = abs(S3.iloc[0]["sira"] - 0.5) < 1e-12
        # olaydan sonraki fiyat değişince kova / eş değişmez
        R["es_gelecege_duyarsiz"] = bool(np.array_equal(S0.iloc[0]["_es"], S2.iloc[0]["_es"]))
        # eş yetersizliği: MIN_ES çok büyükse düşer
        global ay_MIN_ES
        eski = ay_MIN_ES; ay_MIN_ES = 10_000
        try:
            S4, say4, _ = ay_olcum_kur(P, M, O, getiri=False)
            R["es_az_duser"] = say4["es_az"] == 1
        finally:
            ay_MIN_ES = eski
        # etkisiz seride sahte olay ortalama SIRA ~ 0
        H = []
        for tt in range(300, 400, 5):
            r, ok = ay_gun_r(P, tt, ay_H)
            H.append((tt, r[ok], P["tarih"][tt]))
        s = _sahte_ciz(H * 50, np.random.default_rng(3))
        R["etkisiz_sira_0"] = abs(float(np.mean(s))) < 0.01
    finally:
        C.IA_KESIK = son_onc
    R["gecti"] = all(v for k, v in R.items() if isinstance(v, (bool, np.bool_)))
    return R


# ------------------------------------------------------------------ KOMUTLAR
def _yukle():
    P = C.ia_panel_yukle()
    M = ay_turev(P)
    sf = ay_sec_formlar()
    sc = ay_sembol_cik()
    return P, M, sf, sc


def _ayrilma_tablo(P, M, sf, sc) -> Dict[str, Any]:
    E = ay_olay_kur(P, M, sf, sc)
    Y = E["Y"]
    spac = ay_spac_maske(Y)
    E["Y_hepsi"] = Y
    E["Y"] = Y[~spac].reset_index(drop=True)
    E["say"]["yeni_kote_spac"] = int(spac.sum())
    E["say"]["yeni_kote_hisse"] = int(len(E["Y"]))
    return E


def ay_olay_komut() -> Dict[str, Any]:
    ay_kapi()
    P, M, sf, sc = _yukle()
    E = _ayrilma_tablo(P, M, sf, sc)
    A = E["A"]
    S, say, _ = ay_olcum_kur(P, M, A, getiri=False)
    Sy, sayy, _ = ay_olcum_kur(P, M, E["Y"], getiri=False)
    # ileri liste (Y21)
    A2 = A.copy()
    A2["giris_gunu"] = [P["tarih"][f + ay_GIRIS_K] if f + ay_GIRIS_K < len(P["tarih"]) else pd.NaT for f in A2["f"]]
    ileri = A2[(A2["giris_gunu"] >= ay_ILERI_BAS) | A2["giris_gunu"].isna()]
    ileri[["sembol", "cik", "d10", "F", "giris_gunu"]].to_csv(_scr("ileri_liste.csv"), index=False)
    A[["sembol", "cik", "d10", "F0", "F", "gun"]].to_csv(_scr("ayrilma_hisseleri.csv"), index=False)
    E["Y_hepsi"][["sembol", "cik", "d10", "F0", "F", "gun"]].to_csv(_scr("yeni_kote_hisseleri.csv"), index=False)
    m = S[S["durum"] == "olculen"]
    huc = m["hucre"].value_counts().to_dict() if len(m) else {}
    bil = []
    for s in ay_BILINEN:
        r = A[A["sembol"] == s]
        cik = sc.get(s)
        d10 = sf[(sf["cik"] == cik) & sf["form"].isin(ay_FORM_AYR)]["tarih"].min() if cik else None
        bil.append({"sembol": s, "cik": cik, "d10_ham": str(d10.date()) if isinstance(d10, pd.Timestamp) else None,
                    "listede": bool(len(r)), "F": str(r["F"].iloc[0].date()) if len(r) else None,
                    "durum": (S[S["sembol"] == s]["durum"].iloc[0] if len(S[S["sembol"] == s]) else None)})
    R = {"say": E["say"], "ayrilma_olcum": say, "yeni_kote_olcum": sayy, "ayrilma_hucre_n": huc,
         "yeni_kote_hucre_n": Sy[Sy["durum"] == "olculen"]["hucre"].value_counts().to_dict() if len(Sy) else {},
         "ileri_liste_n": int(len(ileri)), "bilinen": bil,
         "guc_n_yeterli": bool(say["olculen"] >= ay_MIN_N)}
    _jyaz(R, _scr("olay_sayilar.json"))
    _durum("olay", olculen=say["olculen"])
    return R


def ay_plasebo_komut() -> Dict[str, Any]:
    ay_kapi()
    if not os.path.exists(_scr("olay_sayilar.json")):
        raise AYHata("önce 'olay' komutu")
    P, M, sf, sc = _yukle()
    E = _ayrilma_tablo(P, M, sf, sc)
    S, say, gon = ay_olcum_kur(P, M, E["A"], getiri=False)
    H = _sahte_hazirla(S, gon)            # yalnız eşlerin r'si; olayın r'si okunmaz
    tarih = S[S["durum"] == "olculen"]["giris_gunu"]
    _log.info("PL1 (n %d)", len(H))
    pl1 = ay_pl1(H, tarih)
    _log.info("kalibrasyon")
    kal = ay_kalibrasyon(H, tarih)
    R = {"pl1": pl1, "kalibrasyon": kal,
         "guc_yeterli": bool(len(H) >= ay_MIN_N and kal["duzey"]["+0.05"]["yakalama"] >= 0.60)}
    _jyaz(R, _scr("plasebo.json"))
    _durum("plasebo", pl1_temiz=pl1["temiz"], guc=R["guc_yeterli"])
    return R


def ay_k11(S: pd.DataFrame, P, gon) -> Dict[str, Any]:
    """Bağımsız yeniden üretim: birleşik SIRA ve 2018-21 hücresi; r ve sıra satır dosyasından değil, ham
    matristen döngüyle yeniden."""
    m = S[S["durum"] == "olculen"]
    sir = []
    for t, j, es in zip(m["t_satir"].astype(int), m["j"].astype(int), m["_es"]):
        ro = P["ACf"][t + ay_H, j] / P["AO"][t + 1, j] - 1
        re = np.array([P["ACf"][t + ay_H, k] / P["AO"][t + 1, k] - 1 for k in es])
        sir.append((re < ro).mean() + 0.5 * (re == ro).mean() - 0.5)
    sir = np.array(sir)
    h = (m["hucre"] == "2018-21").to_numpy()
    return {"birlesik_sira": float(sir.mean()), "satir_sira": float(m["sira"].mean()),
            "hucre_2018_21": float(sir[h].mean()) if h.any() else None,
            "satir_2018_21": float(m.loc[h, "sira"].mean()) if h.any() else None,
            "tuttu": bool(abs(sir.mean() - m["sira"].mean()) < 1e-9)}


def _etiket(n_ok: bool, guc_ok: bool, s: Dict[str, bool], sira_ust: float) -> str:
    if not (n_ok and guc_ok):
        return "ÖLÇÜLEMEDİ (güç yetersiz)"
    if not s["c"]:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if not s["a"]:
        return "TUTMADI (İZ DEĞİL)" if sira_ust < 0.05 else "ÖLÇÜLEMEDİ"
    if not s["b"]:
        return "TUTMADI"
    if not s["d"]:
        return "ETKİ AYRILMAYA ÖZGÜ DEĞİL (İZ DEĞİL; yeni hisse etkisi)"
    if not s["e"]:
        return "ETKİ VAR, KIRILGAN (EMARE)"
    if not s["f"]:
        return "ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE)"
    return "ABD-ADAY"


def _mutlak(m: pd.DataFrame) -> Dict[str, Any]:
    if len(m) == 0:
        return {"n": 0}
    return {"n": int(len(m)), "r_ort": float(m["r"].mean()), "r_med": float(m["r"].median()),
            "es_r_ort": float(m["es_ort"].mean()), "es_r_med": float(m["es_med"].median()),
            "p100_olay": float(m["p100_olay"].mean()), "p100_es": float(m["p100_es"].mean()),
            "p50_olay": float(m["p50_olay"].mean()), "p50_es": float(m["p50_es"].mean())}


def ay_kos_komut() -> Dict[str, Any]:
    ay_kapi()
    if not os.path.exists(_scr("plasebo.json")):
        raise AYHata("önce 'plasebo' komutu (PL1 + kalibrasyon getiriden önce)")
    if os.path.exists(_scr("kos_bitti.json")):
        raise AYHata("kos bir kez koşar (kos_bitti.json var)")
    PL = json.load(open(_scr("plasebo.json"), encoding="utf-8"))
    P, M, sf, sc = _yukle()
    E = _ayrilma_tablo(P, M, sf, sc)
    S, say, gon = ay_olcum_kur(P, M, E["A"], getiri=True)
    m = ay_olasilik(P, S)
    oz = ay_ozet(S)
    _durum("kos_olcum", n=oz["n"])
    # yeni kote
    Sy, sayy, gony = ay_olcum_kur(P, M, E["Y"], getiri=True)
    my = ay_olasilik(P, Sy)
    ozy = ay_ozet(Sy) if len(my) else {"n": 0}
    dk = ay_fark_boot(m["sira"].to_numpy(), m["giris_gunu"], my["sira"].to_numpy(), my["giris_gunu"]) \
        if len(my) else {"alt": None}
    fy = ay_boot(my["fark"].to_numpy(), my["giris_gunu"]) if len(my) else {}
    Syh, _, _ = ay_olcum_kur(P, M, E["Y_hepsi"], getiri=True)
    myh = Syh[Syh["durum"] == "olculen"]
    # H2 / yarıya
    h2 = ay_boot((m["p100_olay"] - m["p100_es"]).to_numpy(), m["giris_gunu"])
    h50 = ay_boot((m["p50_olay"] - m["p50_es"]).to_numpy(), m["giris_gunu"])
    if oz["n"] < ay_MIN_N:
        h2_et = "ÖLÇÜLEMEDİ"
    else:
        h2_et = "TUTTU" if h2["alt"] > 0 else ("TERS" if h2["ust"] < 0 else "TUTMADI")
    port = ay_portfoy(P, m, gon) if len(m) else {}
    s = {"a": bool(oz["sira"]["alt"] is not None and oz["sira"]["alt"] > 0),
         "b": len(oz["ters_hucre"]) == 0,
         "c": bool(PL["pl1"]["temiz"]),
         "d": bool(dk.get("alt") is not None and dk["alt"] > 0),
         "e": bool(oz["fark"]["ort"] > 0 and oz["r_olay_med"] > oz["r_es_med"]
                   and oz["sira_ilk10_haric"].get("alt") is not None and oz["sira_ilk10_haric"]["alt"] > 0),
         "f": bool(oz["r_olay_med"] > 0 and h50["ort"] <= 0 and port.get("gecti", False))}
    etiket = _etiket(oz["n"] >= ay_MIN_N, PL["guc_yeterli"], s, oz["sira"]["ust"])
    # sıçrama duyarlılık kolu
    Sd, _, _ = ay_olcum_kur(P, M, E["A"], getiri=True, sicrama="yok")
    md = Sd[Sd["durum"] == "olculen"]
    duy = {"n": int(len(md)), "sira": ay_boot(md["sira"].to_numpy(), md["giris_gunu"]) if len(md) else {}}
    # bilgi kolları
    bilgi: Dict[str, Any] = {}
    S1, say1, _ = ay_olcum_kur(P, M, E["A"], k_giris=1, oyn_kip=False, dv_tek_kip=True, getiri=True)
    m1 = S1[S1["durum"] == "olculen"]
    bilgi["F+1"] = {"say": say1, "sira": ay_boot(m1["sira"].to_numpy(), m1["giris_gunu"]) if len(m1) else {},
                    "fark_ort": float(m1["fark"].mean()) if len(m1) else None,
                    "fark_med": float(m1["fark"].median()) if len(m1) else None, "not": "OYN şartı düştü (Y19)"}
    S60, say60, _ = ay_olcum_kur(P, M, E["A"], k_giris=60, getiri=True)
    m60 = S60[S60["durum"] == "olculen"]
    bilgi["F+60"] = {"say": say60, "sira": ay_boot(m60["sira"].to_numpy(), m60["giris_gunu"]) if len(m60) else {},
                     "fark_ort": float(m60["fark"].mean()) if len(m60) else None,
                     "fark_med": float(m60["fark"].median()) if len(m60) else None}
    # ilk 20 gün getirisi
    ilk = []
    for _, o in E["A"].iterrows():
        f, j = int(o["f"]), int(o["j"])
        if f + ay_GIRIS_K > _son_satir(P) or f < 1:
            continue
        with np.errstate(invalid="ignore", divide="ignore"):
            rr = P["ACf"][f + ay_GIRIS_K] / P["AO"][f] - 1
        U = M["U"][f - 1] & P["gec"][f] & np.isfinite(rr)
        if not np.isfinite(rr[j]) or not P["gec"][f, j] or U.sum() < ay_MIN_ES:
            continue
        ilk.append({"sembol": o["sembol"], "r20": float(rr[j]), "es20": float(np.mean(rr[U])),
                    "es20_med": float(np.median(rr[U])), "giris_gunu": P["tarih"][f]})
    I = pd.DataFrame(ilk)
    bilgi["ilk20"] = {"n": int(len(I)), "olay_ort": float(I["r20"].mean()), "olay_med": float(I["r20"].median()),
                      "es_ort": float(I["es20"].mean()), "es_med": float(I["es20_med"].median()),
                      "fark": ay_boot((I["r20"] - I["es20"]).to_numpy(), I["giris_gunu"])} if len(I) else {"n": 0}
    if len(I):
        mm = m.merge(I[["sembol", "r20"]], on="sembol", how="left")
        dus = mm[mm["r20"] < -0.10]; dm = mm[~(mm["r20"] < -0.10)]
        bilgi["ilk20_dusmus"] = {"n": int(len(dus)), "sira": ay_boot(dus["sira"].to_numpy(), dus["giris_gunu"])
                                 if len(dus) else {}}
        bilgi["ilk20_dusmemis"] = {"n": int(len(dm)), "sira": ay_boot(dm["sira"].to_numpy(), dm["giris_gunu"])
                                   if len(dm) else {}}
    yil = m.groupby(pd.to_datetime(m["giris_gunu"]).dt.year)["sira"].agg(["count", "mean"])
    bilgi["yil_yil_sira"] = {int(k): {"n": int(v["count"]), "sira": float(v["mean"])} for k, v in yil.iterrows()}
    r60 = []
    for t, j, es in zip(m["t_satir"].astype(int), m["j"].astype(int), m["_es"]):
        r60.append(P["ACf"][t + ay_H60, j] / P["AO"][t + 1, j] - 1)
    bilgi["mutlak"] = {"ayrilma": {**_mutlak(m), "r60_ort": float(np.nanmean(r60)) if r60 else None,
                                   "r60_med": float(np.nanmedian(r60)) if r60 else None},
                       "yeni_kote": _mutlak(my)}
    bilgi["yeni_kote_spac_dahil"] = {"n": int(len(myh)),
                                     "sira": ay_boot(myh["sira"].to_numpy(), myh["giris_gunu"]) if len(myh) else {}}
    bilgi["hayatta_kalma"] = {"panel_disi_10_12b_cik": "SAYILAMADI (ham SEC dosyaları yalnız 3.749 panel CIK'ini "
                                                       "kapsıyor)",
                              "k34_yahoo": "SAYILAMADI (k34 sembollerinin SEC form listesi yok; k34_bildirim yalnız "
                                           "10-K / 10-Q)"}
    k11 = ay_k11(S, P, gon)
    satir = m.drop(columns=["_es"]).copy()
    satir.to_csv(_scr("olay_ayrilma.csv"), index=False)
    my.drop(columns=["_es"]).to_csv(_scr("olay_yeni_kote.csv"), index=False)
    J = {"surum": ay_SURUM, "on_kayit": "IZ_ARA_EK16_AYRILMA_ON_KAYIT_2026-12-08.md (9264d89)",
         "kod": "Y2_AYRILMA", "ad": "ayrılma hissesi F+20 girişi, r250", "yon": "yukari",
         "sayilar": {**E["say"], "olcum": say, "yeni_kote_olcum": sayy},
         "n": oz["n"], "ozet": oz, "pl1": PL["pl1"], "kalibrasyon": PL["kalibrasyon"],
         "yeni_kote": {"n": ozy.get("n"), "sira": ozy.get("sira"), "fark": fy, "fark_med": ozy.get("fark_med"),
                       "ayrilma_eksi_yeni_kote_sira": dk},
         "H2": {"ikiye_katlama_fark": h2, "p100_olay": float(m["p100_olay"].mean()) if len(m) else None,
                "p100_es": float(m["p100_es"].mean()) if len(m) else None, "etiket": h2_et},
         "yariya": {"fark": h50, "p50_olay": float(m["p50_olay"].mean()) if len(m) else None,
                    "p50_es": float(m["p50_es"].mean()) if len(m) else None},
         "portfoy": port, "sartlar": s, "etiket": etiket, "sicrama_yok_duyarlilik": duy, "bilgi": bilgi,
         "k11": k11, "kesme": {"gercek": ay_kesme(P, M, S), "sizintili": ay_kesme(P, M, S, sizinti=True)},
         "ileri_liste_n": int(len(pd.read_csv(_scr("ileri_liste.csv"))))}
    _jyaz(J, ay_SONUC)
    _jyaz({"zaman": time.strftime("%Y-%m-%d %H:%M:%S")}, _scr("kos_bitti.json"))
    _durum("kos", etiket=etiket)
    return J


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ay(_once=_CK_ONCE_AY, _dosya="iz_ara_ayrilma.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_AY", {})
    atla = ("_CK_ONCE_AY", "_CK_KAYIT_AY", "_cakisma_kontrol_ay", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "glob", "gzip", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "K8", "_log", "_scr", "_jyaz", "_durum", "_dilim",
           "_sira", "_kid", "_yukle", "_etiket", "_mutlak", "_son_satir", "_ham_fiyat")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ay()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 7 / Y2: ayrılma hisseleri")
    ap.add_argument("komut", choices=["test", "olay", "plasebo", "kos"])
    a = ap.parse_args(argv)
    try:
        f = {"test": ay_test_komut, "olay": ay_olay_komut, "plasebo": ay_plasebo_komut, "kos": ay_kos_komut}[a.komut]
        R = f()
        if a.komut in ("test", "olay", "plasebo"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print("kos bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (AYHata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
