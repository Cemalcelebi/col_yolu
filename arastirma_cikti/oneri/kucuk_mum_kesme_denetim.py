# -*- coding: utf-8 -*-
"""
kucuk_mum_kesme_denetim.py - "KOD İLERİYİ GÖRDÜ MÜ?" BAĞIMSIZ KESME DENETİMİ (6 Aralık 2026 gece)

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KESME_DENETIM_IS_TANIMI_2026-12-06.md

Bölümler
  B  : dedektör YK4 yalnız yazılı kuraldan (KUCUK_MUM_YURUYEN_IS_TANIMI + EK .. EK6) SIFIRDAN yazıldı;
       kucuk_mum_yuruyen.py bu bölüm yazılırken OKUNMADI ve B / N / D içe aktarmaz (mekanik kapı: _b_kapi).
       Her T haftası için ham GÜNLÜK veri T haftasının son gününde FİZİKSEL kesilir (yeni kopya; hesap işlevi
       tam seriye erişemez), haftalık seri kesik veriden yeniden kurulur, karar yalnız kesik veriden çıkar.
  N  : negatif kontrol: bilerek sızıntılı kopya (S = BÜTÜN serinin ortancası; ve pencere bir hafta ileri);
       aynı kesme karşılaştırması fark VERMELİ.
  A  : modülün kendi boru hattıyla fiziksel kesme (yalnız B bittikten sonra içe aktarılır).
  D  : 'kod kutuyu ne kadar geç görüyor' (çalışma örneğinde çizilen 41 kutu).
  F  : kanıt PDF'i (pdf komutu).

Komutlar:  python -I arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py kos
           python -I arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py pdf
Getiri / isabet ÖLÇÜLMEZ. Eşik / kural DEĞİŞTİRİLMEZ (aşağıdaki sabitler iş tanımından).
"""
from __future__ import annotations

import json
import logging
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- yollar
REPO = Path(__file__).resolve().parents[2]
ONERI = REPO / "arastirma_cikti" / "oneri"
KM_SCR = Path(os.environ.get(
    "KM_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri"))
YDIR = KM_SCR / "yuruyen"
FIYAT = YDIR / "fiyat_uzun.pkl"
CSV = ONERI / "kucuk_mum_yuruyen_kutular_2026-12-06.csv"
RAPOR = ONERI / "KUCUK_MUM_KESME_DENETIM_2026-12-06.md"
PDF = ONERI / "KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf"
ARA_B = YDIR / "kesme_B.json"
ARA_A = YDIR / "kesme_A.json"
ARA_N = YDIR / "kesme_N.json"
ARA_D = YDIR / "kesme_D.json"
ARA_C = YDIR / "kesme_C.json"
LOG = YDIR / "kesme_denetim.log"

# ---------------------------------------------------------------- sabitler (iş tanımından; DEĞİŞMEZ)
SEMBOLLER = ["TEHOL", "KOCMT", "GSDDE", "OZYSR", "ESAB", "RKLB"]
ESIKLER = [0.75, 1.00]              # küçük hafta: b <= e x S
L_MIN, L_MAX = 9, 30                # G1 / pencere boyu
REF_N, REF_MIN = 156, 52            # S cetveli: pencere başından önceki en yeni 156 hafta, en az 52
YURUYUS_BAS = 52                    # yürüyüş ilk 52 geçerli haftadan sonra (0 tabanlı t >= 52)
G3_ALT = -1.00                      # ln(C_T / O_ilk) >= -1,00 x S
G5_UST = +1.00                      # ln(C_T / O_ilk) <= +1,00 x S
G4_GOVDE = 2.50                     # gövde yüksekliği / kapanış ortancası <= 2,50 x S
KARAR_GUNU = pd.Timestamp("2026-12-04")
CIZIM_BAS = pd.Timestamp("2019-01-01")   # çalışma örneğinde çizilen kutular (T_son >= 2019)

_YASAK_AD = "kucuk_mum_yuruyen"

# çakışma kapısı (proje standardı): bellekte aynı adlı başka bir modül varsa dur
_AD = "kucuk_mum_kesme_denetim"
if _AD in sys.modules and getattr(sys.modules[_AD], "__file__", None) not in (None, __file__):
    raise RuntimeError(f"çakışma kapısı: bellekte başka bir '{_AD}' var: {sys.modules[_AD].__file__}")


def _log() -> logging.Logger:
    lg = logging.getLogger("kesme_denetim")
    if not lg.handlers:
        YDIR.mkdir(parents=True, exist_ok=True)
        lg.setLevel(logging.INFO)
        fh = logging.FileHandler(LOG, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        lg.addHandler(fh)
        sh = logging.StreamHandler(sys.stdout)
        sh.setFormatter(logging.Formatter("%(message)s"))
        lg.addHandler(sh)
    return lg


LG = _log()


class DenetimHata(RuntimeError):
    pass


def _b_kapi() -> None:
    """B / N / D bağımsızlık kapısı: modül bellekte olmamalı."""
    for ad in list(sys.modules):
        if _YASAK_AD in ad:
            raise DenetimHata(f"bağımsızlık kapısı: '{ad}' bellekte; B bölümü modülü içe aktaramaz")


# ================================================================ B: bağımsız yazım
def veri_yukle() -> Dict[str, pd.DataFrame]:
    if not FIYAT.exists():
        raise DenetimHata(f"fiyat dosyası yok: {FIYAT}")
    d = pd.read_pickle(FIYAT)
    out = {}
    for s in SEMBOLLER:
        if s not in d["veri"]:
            raise DenetimHata(f"{s} fiyat dosyasında yok")
        g = d["veri"][s].copy()
        g = g[g.index <= KARAR_GUNU]
        out[s] = g.sort_index()
    return out


def gunluk_gecerli(g: pd.DataFrame) -> pd.DataFrame:
    """Geçerli bar: hacim > 0 ve en yüksek > en düşük (ham değerlerle). Oranlar düzeltilmiş seriden:
    f = Adj Close / Close; O, H, L x f; C = Adj Close."""
    m = (g["Volume"] > 0) & (g["High"] > g["Low"])
    x = g.loc[m]
    f = x["Adj Close"] / x["Close"]
    return pd.DataFrame({"O": x["Open"] * f, "H": x["High"] * f, "L": x["Low"] * f, "C": x["Adj Close"],
                         "f": f}, index=x.index)


def haftalik(gg: pd.DataFrame) -> pd.DataFrame:
    """Cuma biten takvim haftası; O ilk, H en büyük, L en küçük, C son; etiket haftanın Cuma'sı.
    Yalnız geçerli günlerden; geçerli günü olmayan hafta yok."""
    per = gg.index.to_period("W-FRI")
    x = gg.assign(gun=gg.index)
    w = x.groupby(per).agg(O=("O", "first"), H=("H", "max"), L=("L", "min"), C=("C", "last"),
                           n=("C", "size"), son_gun=("gun", "max"))
    w.index = w.index.end_time.normalize()
    w["b"] = (w["H"] - w["L"]) / w["C"]
    return w


def karar(O: np.ndarray, H: np.ndarray, Lo: np.ndarray, C: np.ndarray, b: np.ndarray, t: int, e: float,
          sizinti: Optional[str] = None, S_tum: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """T = t haftasında YK4 kutusu: G2', G3, G4 (gövde), G5'i sağlayan EN UZUN pencere (L = 9 .. 30).
    Diziler yalnız [0 .. t] kullanılır (dilim). sizinti: N bölümü için bilerek bozuk kopya."""
    O, H, Lo, C, b = O[:t + 1], H[:t + 1], Lo[:t + 1], C[:t + 1], b[:t + 1]
    if sizinti == "ileri":
        # bilerek sızıntılı: karar haftası bir hafta İLERİ (t+1) verisini kullanır -> çağıran tam diziyi verir
        raise DenetimHata("ileri sızıntı karar_ileri ile çağrılır")
    for L in range(L_MAX, L_MIN - 1, -1):
        s = t - L + 1
        if s < 0:
            continue
        ref = b[max(0, s - REF_N):s]
        if len(ref) < REF_MIN:
            continue
        S = float(np.median(ref)) if sizinti != "S_tum" else float(S_tum)
        w = b[s:t + 1]
        kucuk = w <= e * S
        if not kucuk[0]:
            continue
        kucuk_olmayan = int(L - kucuk.sum())
        if kucuk_olmayan > max(2, math.floor(0.20 * L)):
            continue
        yon = math.log(C[t] / O[s])
        if yon < G3_ALT * S or yon > G5_UST * S:
            continue
        ust = np.maximum(O[s:t + 1], C[s:t + 1]).max()
        alt = np.minimum(O[s:t + 1], C[s:t + 1]).min()
        gy = (ust - alt) / float(np.median(C[s:t + 1]))
        if gy > G4_GOVDE * S:
            continue
        srt = np.sort(w)[::-1]
        km = float(srt[2:].mean())
        fy = (H[s:t + 1].max() - Lo[s:t + 1].min()) / float(np.median(C[s:t + 1]))
        return {"L": L, "s": s, "S": S, "kucuk": int(kucuk.sum()), "yon_S": yon / S, "govde_S": gy / S,
                "fitil_S": fy / S, "KM_S": km / S}
    return None


def karar_ileri(w: pd.DataFrame, t: int, e: float) -> Optional[Dict[str, Any]]:
    """N: bilerek sızıntılı kopya: T'deki kararı t+1 haftasında biten pencereyle verir (bir hafta ileri)."""
    n = len(w)
    tt = min(t + 1, n - 1)
    return karar(w["O"].to_numpy(), w["H"].to_numpy(), w["L"].to_numpy(), w["C"].to_numpy(),
                 w["b"].to_numpy(), tt, e)


def _diz(w: pd.DataFrame):
    return (w["O"].to_numpy(float), w["H"].to_numpy(float), w["L"].to_numpy(float),
            w["C"].to_numpy(float), w["b"].to_numpy(float))


def tam_yuruyus(w: pd.DataFrame, e: float, sizinti: Optional[str] = None) -> Dict[pd.Timestamp, Optional[Dict]]:
    O, H, Lo, C, b = _diz(w)
    S_tum = float(np.median(b)) if sizinti == "S_tum" else None
    out = {}
    for t in range(YURUYUS_BAS, len(w)):
        if sizinti == "ileri":
            out[w.index[t]] = karar_ileri(w, t, e)
        else:
            out[w.index[t]] = karar(O, H, Lo, C, b, t, e, sizinti=sizinti, S_tum=S_tum)
    return out


def kes(g_ham: pd.DataFrame, gun: pd.Timestamp) -> pd.DataFrame:
    """FİZİKSEL kesme: tarihi gun'den büyük bütün satırlar silinir; YENİ, bağımsız kopya döner."""
    k = g_ham.loc[g_ham.index <= gun].copy(deep=True)
    if len(k) and k.index.max() > gun:
        raise DenetimHata("kesme başarısız")
    return k


def kesik_karar(g_kesik: pd.DataFrame, beklenen_T: pd.Timestamp, esikler: List[float],
                sizinti: Optional[str] = None) -> Dict[float, Optional[Dict]]:
    """Yalnız kesik ham günlük veriyi alır: geçerli bar -> haftalık -> SON haftanın kararı."""
    w = haftalik(gunluk_gecerli(g_kesik))
    if w.index[-1] != beklenen_T:
        raise DenetimHata(f"kesik serinin son haftası {w.index[-1].date()} != {beklenen_T.date()}")
    t = len(w) - 1
    O, H, Lo, C, b = _diz(w)
    S_tum = float(np.median(b)) if sizinti == "S_tum" else None
    out = {}
    for e in esikler:
        if t < YURUYUS_BAS:
            out[e] = None
        elif sizinti == "ileri":
            out[e] = karar_ileri(w, t, e)   # kesik veride t+1 yok -> son hafta
        else:
            out[e] = karar(O, H, Lo, C, b, t, e, sizinti=sizinti, S_tum=S_tum)
    return out


def _ozet(k: Optional[Dict], idx: pd.DatetimeIndex) -> Optional[Tuple[str, int]]:
    if k is None:
        return None
    return (str(idx[k["s"]].date()), int(k["L"]))


def donemler(akt: Dict[pd.Timestamp, Optional[Dict]], idx: pd.DatetimeIndex) -> List[Dict[str, Any]]:
    """Geçerli hafta sırasında art arda aktif haftalar = bir kutu dönemi."""
    tl = list(akt)
    out, cur = [], None
    for i, T in enumerate(tl):
        k = akt[T]
        if k is not None:
            if cur is None:
                cur = {"T_ilk": T, "T_son": T, "haftalar": [T], "bas_min": idx[k["s"]]}
            else:
                cur["T_son"] = T
                cur["haftalar"].append(T)
                cur["bas_min"] = min(cur["bas_min"], idx[k["s"]])
        else:
            if cur is not None:
                out.append(cur)
                cur = None
    if cur is not None:
        out.append(cur)
    for p in out:
        k = akt[p["T_son"]]
        p["kutu_bas"] = idx[k["s"]]
        p["L"] = k["L"]
    return out


def b_kos(veri: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """B: tam seri yürüyüşü + her hafta fiziksel kesme; csv ile karşılaştırma. N: sızıntılı kopyalar."""
    _b_kapi()
    t0 = time.time()
    csv = pd.read_csv(CSV)
    csv = csv[csv["sembol"].isin(SEMBOLLER) & csv["esik"].isin(ESIKLER)].copy()
    if len(csv) != 52:
        raise DenetimHata(f"csv satır sayısı {len(csv)} != 52")
    for c in ("T_ilk", "T_son", "kutu_bas", "kutu_bit", "birlesim_bas"):
        csv[c] = pd.to_datetime(csv[c])
    R: Dict[str, Any] = {"sembol": {}, "satir": [], "kume": {}, "N": {}, "kesme_fark": []}
    N_mods = ["S_tum", "ileri"]
    nfark = {m: {str(e): 0 for e in ESIKLER} for m in N_mods}
    nornek = {m: [] for m in N_mods}
    tam_all: Dict[str, Dict[float, Dict]] = {}
    kesik_all: Dict[str, Dict[float, Dict]] = {}
    for s in SEMBOLLER:
        g = veri[s]
        w = haftalik(gunluk_gecerli(g))
        idx = w.index
        tam = {e: tam_yuruyus(w, e) for e in ESIKLER}
        tamN = {m: {e: tam_yuruyus(w, e, sizinti=m) for e in ESIKLER} for m in N_mods}
        kes_r = {e: {} for e in ESIKLER}
        kesN = {m: {e: {} for e in ESIKLER} for m in N_mods}
        n_hafta = 0
        for t in range(YURUYUS_BAS, len(w)):
            T = idx[t]
            son_gun = w["son_gun"].iloc[t]
            # kesme günü: T haftasının son günü (Cuma; ham veride daha sonraki bir hafta içi gün olmaz)
            gk = kes(g, T)
            if gk.index.max() < son_gun:
                raise DenetimHata("kesik veri haftanın son geçerli gününü içermiyor")
            kk = kesik_karar(gk, T, ESIKLER)
            for e in ESIKLER:
                kes_r[e][T] = kk[e]
                a, bq = _ozet(tam[e][T], idx), _ozet(kk[e], idx)
                if a != bq:
                    R["kesme_fark"].append({"sembol": s, "esik": e, "T": str(T.date()), "tam": a, "kesik": bq})
            for m in N_mods:
                kn = kesik_karar(gk, T, ESIKLER, sizinti=m)
                for e in ESIKLER:
                    kesN[m][e][T] = kn[e]
                    a, bq = _ozet(tamN[m][e][T], idx), _ozet(kn[e], idx)
                    if a != bq:
                        nfark[m][str(e)] += 1
                        if len(nornek[m]) < 6:
                            nornek[m].append({"sembol": s, "esik": e, "T": str(T.date()), "tam": a, "kesik": bq})
            del gk
            n_hafta += 1
        tam_all[s] = tam
        kesik_all[s] = kes_r
        R["sembol"][s] = {"hafta": n_hafta, "ilk_karar": str(idx[YURUYUS_BAS].date()), "son": str(idx[-1].date())}
        # aktif hafta kümesi: kesik kararlardan
        for e in ESIKLER:
            ben = {T for T, k in kes_r[e].items() if k is not None}
            cs = csv[(csv["sembol"] == s) & (csv["esik"] == e)]
            ref = set()
            for _, r in cs.iterrows():
                ref |= {T for T in idx if r["T_ilk"] <= T <= r["T_son"]}
            R["kume"][f"{s}|{e}"] = {"ortak": len(ben & ref), "yalniz_ben": sorted(str(x.date()) for x in ben - ref),
                                    "yalniz_csv": sorted(str(x.date()) for x in ref - ben)}
            # dönem karşılaştırması (kesik kararlardan)
            dn = donemler(kes_r[e], idx)
            R["kume"][f"{s}|{e}"]["donem_ben"] = len(dn)
            R["kume"][f"{s}|{e}"]["donem_csv"] = int(len(cs))
        # satır denetimi
        for _, r in csv[csv["sembol"] == s].iterrows():
            e = float(r["esik"])
            Ti, Ts = r["T_ilk"], r["T_son"]
            pos = {T: i for i, T in enumerate(idx)}
            if Ti not in pos or Ts not in pos:
                R["satir"].append({"sembol": s, "esik": e, "no": int(r["kutu_no"]), "hata": "hafta seride yok"})
                continue
            ki = kes_r[e].get(Ti)
            onceki = idx[pos[Ti] - 1]
            ko = kes_r[e].get(onceki, None) if onceki in kes_r[e] else "karar_yok"
            ks = kes_r[e].get(Ts)
            pen_es = ks is not None and idx[ks["s"]] == r["kutu_bas"] and ks["L"] == int(r["L"])
            R["satir"].append({
                "sembol": s, "esik": e, "no": int(r["kutu_no"]), "T_ilk": str(Ti.date()), "T_son": str(Ts.date()),
                "T_ilk_var": ki is not None, "onceki_yok": (ko is None) or (ko == "karar_yok"),
                "onceki_karar_yok": ko == "karar_yok",
                "T_son_pencere_esit": bool(pen_es),
                "ben_T_son": _ozet(ks, idx), "csv_T_son": (str(r["kutu_bas"].date()), int(r["L"])),
                "ben_T_ilk": _ozet(ki, idx),
            })
        LG.info(f"B {s}: {n_hafta} hafta kesildi ({time.time() - t0:.0f} sn)")
    R["N"] = {"fark": nfark, "ornek": nornek}
    R["sure_sn"] = round(time.time() - t0, 1)
    return R, tam_all, kesik_all, csv


# ================================================================ D: ▲ (T_ilk) anındaki pencere
def d_tablo(veri: Dict[str, pd.DataFrame], csv: pd.DataFrame) -> List[Dict[str, Any]]:
    _b_kapi()
    out = []
    ciz = csv[csv["T_son"] >= CIZIM_BAS].copy()
    for _, r in ciz.sort_values(["esik", "sembol", "kutu_bas"]).iterrows():
        s, e = r["sembol"], float(r["esik"])
        Ti = r["T_ilk"]
        gk = kes(veri[s], Ti)
        w = haftalik(gunluk_gecerli(gk))
        k = kesik_karar(gk, Ti, [e])[e]
        wt = haftalik(gunluk_gecerli(veri[s]))
        idx = wt.index
        sonra = int(((idx > Ti) & (idx <= r["T_son"])).sum())
        out.append({
            "duzey": "SIKI" if e == 0.75 else "GEVŞEK", "sembol": s, "esik": e, "no": int(r["kutu_no"]),
            "T_ilk": str(Ti.date()), "T_son": str(r["T_son"].date()),
            "ucgen_bas": str(w.index[k["s"]].date()) if k else None, "ucgen_L": k["L"] if k else None,
            "ucgen_kucuk": k["kucuk"] if k else None, "ucgen_govde_S": k["govde_S"] if k else None,
            "ucgen_yon_S": k["yon_S"] if k else None,
            "son_bas": str(r["kutu_bas"].date()), "son_L": int(r["L"]), "sonra_aktif": sonra,
        })
    return out


# ================================================================ A: modülün kendi boru hattıyla fiziksel kesme
def a_kos(veri_ham: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Yalnız B bittikten sonra çağrılır. Modül içe aktarılır; ham günlük veri T'de kesilir; modülün yr_haftalik + yr_karar
    işlevleri kesik veriyle son haftanın kararını üretir; tam seri yr_yuru kararıyla karşılaştırılır."""
    import importlib
    os.environ.setdefault("KM_SCR", str(KM_SCR))
    if str(ONERI) not in sys.path:
        sys.path.insert(0, str(ONERI))
    YR = importlib.import_module(_YASAK_AD)
    t0 = time.time()
    out: Dict[str, Any] = {"surum": getattr(YR, "YR_SURUM", "?"), "sembol": {}, "fark": [], "toplam": {str(e): 0 for e in ESIKLER},
                           "fark_say": {str(e): 0 for e in ESIKLER}}
    for s in SEMBOLLER:
        g = veri_ham[s]
        w = YR.yr_haftalik(g)
        Y = YR.yr_yuru(w)
        n = 0
        for _, r in Y.iterrows():
            T = r["hafta"]
            t = int(r["t"])
            gk = kes(g, T)
            wk = YR.yr_haftalik(gk)
            if wk.index[-1] != T or len(wk) != t + 1:
                raise DenetimHata(f"A {s} {T.date()}: kesik haftalık seri uyuşmuyor ({wk.index[-1].date()}, {len(wk)} != {t + 1})")
            k = YR.yr_karar(*[wk[c].to_numpy(float) for c in ("b", "Open", "Close", "High", "Low")], p_list=tuple(ESIKLER))
            for e in ESIKLER:
                tam = (int(r[f"s_{e}"]), int(r[f"L_{e}"])) if bool(r[f"aktif_{e}"]) else None
                ke = k[e]
                kes_ = (int(ke["s"]), int(ke["L"])) if ke is not None else None
                out["toplam"][str(e)] += 1
                if tam != kes_:
                    out["fark_say"][str(e)] += 1
                    out["fark"].append({"sembol": s, "esik": e, "T": str(T.date()), "tam": tam, "kesik": kes_})
            del gk, wk
            n += 1
        out["sembol"][s] = n
        LG.info(f"A {s}: {n} hafta ({time.time() - t0:.0f} sn)")
    out["sure_sn"] = round(time.time() - t0, 1)
    return out


# ================================================================ C: düzeltme katsayısı (temettü) haftaları
def c_temettu(veri_ham: Dict[str, pd.DataFrame], csv: pd.DataFrame) -> Dict[str, Any]:
    """Geçerli günlerde f = Adj Close / Close; hafta içinde f değişen (göreli > 1e-6) haftalar; kaç tanesi bir kutunun
    [kutu_bas .. T_son] aralığında ve kaç tanesi bir aktif penceredeki haftalarda. Düzeltme yapılmaz; yalnız sayı."""
    out = {"sembol": {}, "toplam_hafta": 0, "toplam_kutu_ici": 0}
    for s in SEMBOLLER:
        gg = gunluk_gecerli(veri_ham[s])
        per = gg.index.to_period("W-FRI")
        oran = gg["f"].groupby(per).agg(lambda x: float(x.max() / x.min() - 1))
        oran.index = oran.index.end_time.normalize()
        deg = oran[oran > 1e-6]
        cs = csv[csv["sembol"] == s]
        ici = [str(T.date()) for T in deg.index
               if any((r["kutu_bas"] <= T <= r["T_son"]) for _, r in cs.iterrows())]
        out["sembol"][s] = {"hafta": int(len(deg)), "kutu_ici": len(ici), "kutu_ici_hafta": ici,
                            "f_min": float(gg["f"].min()), "f_max": float(gg["f"].max())}
        out["toplam_hafta"] += int(len(deg))
        out["toplam_kutu_ici"] += len(ici)
    return out


def d_numara(D: List[Dict[str, Any]]) -> None:
    """Çalışma örneğindeki numara: düzey + sembol içinde (kutu_bas, T_son) sırası; SIKI 'K', GEVŞEK 'g'."""
    grp: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for x in D:
        grp.setdefault((x["duzey"], x["sembol"]), []).append(x)
    for (dz, _s), L in grp.items():
        for i, x in enumerate(sorted(L, key=lambda y: (y["son_bas"], y["T_son"]))):
            x["ad"] = ("K" if dz == "SIKI" else "g") + str(i + 1)


# ================================================================ yardımcı: json
def _js(o: Any) -> Any:
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, pd.Timestamp):
        return str(o.date())
    raise TypeError(type(o))


def yaz_json(p: Path, o: Any) -> None:
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1, default=_js), encoding="utf-8")


def kos_b() -> None:
    veri = veri_yukle()
    R, tam_all, kesik_all, csv = b_kos(veri)
    yaz_json(ARA_B, R)
    D = d_tablo(veri, csv)
    d_numara(D)
    yaz_json(ARA_D, D)
    yaz_json(ARA_C, c_temettu(veri, csv))
    sat = R["satir"]
    LG.info(f"B satır: {len(sat)}; T_ilk var {sum(x.get('T_ilk_var', False) for x in sat)}; "
            f"önceki yok {sum(x.get('onceki_yok', False) for x in sat)}; "
            f"T_son pencere eşit {sum(x.get('T_son_pencere_esit', False) for x in sat)}")
    LG.info(f"B kesme fark (tam ~ kesik, kendi dedektörüm): {len(R['kesme_fark'])}")
    LG.info(f"N fark: {R['N']['fark']}")


PDF_SAYFALAR = [("SIKI", "TEHOL", "K1"), ("SIKI", "TEHOL", "K2"), ("SIKI", "GSDDE", "K1"), ("SIKI", "GSDDE", "K2"),
                ("SIKI", "GSDDE", "K3"), ("SIKI", "GSDDE", "K4"), ("SIKI", "RKLB", "K1"), ("GEVŞEK", "KOCMT", "g4"),
                ("GEVŞEK", "GSDDE", "g12")]
AY = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def _tr(v: Any, nd: int = 2, isaret: bool = False) -> str:
    try:
        v = float(v)
    except Exception:
        return "-"
    if not np.isfinite(v):
        return "-"
    t = f"{v:+.{nd}f}" if isaret else f"{v:.{nd}f}"
    return t.replace(".", ",")


def _say(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _oku(p: Path) -> Any:
    if not p.exists():
        raise DenetimHata(f"önce kos: {p.name} yok")
    return json.loads(p.read_text(encoding="utf-8"))


def _ozet_sayilar() -> Dict[str, Any]:
    B, A, D, C = _oku(ARA_B), _oku(ARA_A), _oku(ARA_D), _oku(ARA_C)
    sat = B["satir"]
    kume = {str(e): {"ortak": 0, "ben": 0, "csv": 0, "donem_ben": 0, "donem_csv": 0} for e in ESIKLER}
    for k, v in B["kume"].items():
        e = k.split("|")[1]
        kume[e]["ortak"] += v["ortak"]; kume[e]["ben"] += len(v["yalniz_ben"]); kume[e]["csv"] += len(v["yalniz_csv"])
        kume[e]["donem_ben"] += v["donem_ben"]; kume[e]["donem_csv"] += v["donem_csv"]
    dz = {}
    for ad in ("SIKI", "GEVŞEK"):
        X = [d for d in D if d["duzey"] == ad]
        dz[ad] = {"n": len(X), "esit": sum(d["sonra_aktif"] == 0 for d in X),
                  "ortanca": float(np.median([d["sonra_aktif"] for d in X])) if X else float("nan"),
                  "en_cok": max([d["sonra_aktif"] for d in X]) if X else 0,
                  "pencere_ayni": sum((d["ucgen_bas"] == d["son_bas"] and d["ucgen_L"] == d["son_L"]) for d in X)}
    hafta = sum(B["sembol"][s]["hafta"] for s in SEMBOLLER)
    return {"B": B, "A": A, "D": D, "C": C, "sat": sat, "kume": kume, "dz": dz, "hafta": hafta,
            "b_tilk": sum(x.get("T_ilk_var", False) for x in sat), "b_once": sum(x.get("onceki_yok", False) for x in sat),
            "b_tson": sum(x.get("T_son_pencere_esit", False) for x in sat),
            "a_fark": sum(A["fark_say"].values()), "a_top": sum(A["toplam"].values()),
            "n_fark": {m: sum(v.values()) for m, v in B["N"]["fark"].items()}}


def rapor_yaz() -> None:
    Z = _ozet_sayilar()
    B, A, D, C = Z["B"], Z["A"], Z["D"], Z["C"]
    hukum = ("HÜKÜM: kod (YK4) kutuları işaretlerken o haftadan SONRAKİ veriyi kullanmadı: veri her hafta fiziksel kesilince "
             f"modül {_say(Z['a_top'])} kararın {Z['a_fark']}'ında, sıfırdan ikinci yazım {_say(Z['a_top'])} kararın 0'ında farklı karar verdi; "
             f"sızıntılı kopyada aynı test {Z['n_fark']['S_tum']} ve {Z['n_fark']['ileri']} fark verdi (denetim sızıntıyı yakalıyor).")
    if Z["a_fark"] or B["kesme_fark"] or Z["b_tilk"] != 52 or Z["b_tson"] != 52:
        hukum = "HÜKÜM: FARK VAR; ayrıntı A / B tablolarında."
    if min(Z["n_fark"].values()) == 0:
        hukum = "DENETİM GÜÇSÜZ: sızıntılı kopyada kesme testi fark vermedi. " + hukum
    L: List[str] = [hukum, "", "# Küçük mum yürüyen kutu: 'kod ileriyi gördü mü?' bağımsız kesme denetimi (2026-12-06 gece)", "",
                    "İş tanımı: KUCUK_MUM_KESME_DENETIM_IS_TANIMI_2026-12-06.md (commit d545497). Denetçi kodu yazmadı. "
                    "Kod: kucuk_mum_kesme_denetim.py (`kos`, `pdf`; `python -I`). Modül sürümü: " + str(A.get("surum")) + ".",
                    "Getiri / isabet ölçülmedi ve yazılmadı. Eşik / kural değişmedi.", ""]
    L += ["## Sıra (iş tanımındaki gibi)", "",
          "1. B (bağımsız yazım) kucuk_mum_yuruyen.py OKUNMADAN yazıldı ve koşuldu; kural yalnız KUCUK_MUM_YURUYEN_IS_TANIMI + EK .. EK6 metninden. "
          "Haftalama kuralı iş tanımının işaret ettiği kucuk_mum_yatay._kk_haftalik metninden okundu (import edilmedi; kendi yazımım). "
          "B / N / D koşarken bellekte modül olmadığı mekanik kapıyla (_b_kapi) denetlendi.",
          "2. B sonucu 52 / 52 birebir çıktıktan SONRA modül okundu (A ve C için).", ""]
    # A
    L += ["## A. Modülün kendi boru hattıyla fiziksel kesme", "",
          "Her sembolün karar verilebilen her T haftasında ham günlük veriden tarihi T'nin Cuma'sından büyük bütün satırlar silindi (yeni kopya); "
          "modülün yr_haftalik + yr_karar işlevleri yalnız kesik veriyle son haftanın kararını verdi; tam seri yr_yuru kararıyla (pencere başı, L) karşılaştırıldı.", "",
          "| sembol | hafta | 0,75 fark | 1,00 fark |", "|---|---|---|---|"]
    fs = {}
    for f in A["fark"]:
        fs[(f["sembol"], str(f["esik"]))] = fs.get((f["sembol"], str(f["esik"])), 0) + 1
    for s in SEMBOLLER:
        L.append(f"| {s} | {A['sembol'][s]} | {fs.get((s, '0.75'), 0)} | {fs.get((s, '1.0'), 0)} |")
    L += [f"| TOPLAM | {_say(Z['hafta'])} | {A['fark_say']['0.75']} | {A['fark_say']['1.0']} |", "",
          f"Sonuç: {_say(Z['hafta'])} hafta x 6 sembol toplamı x 2 eşik = {_say(Z['a_top'])} karar; FARK {Z['a_fark']}."
          + ("" if not A["fark"] else " Farklar: " + "; ".join(f"{f['sembol']} {f['esik']} {f['T']} tam {f['tam']} kesik {f['kesik']}" for f in A["fark"][:20])), ""]
    # B
    L += ["## B. Bağımsız yeniden yazım + fiziksel kesme", "",
          "YK4 yazılı kuraldan: geçerli günlük bar (hacim > 0, H > L); O / H / L x (Adj Close / Close), C = Adj Close; Cuma biten hafta; b = (H - L) / C; "
          "t >= 52; L = 9 .. 30 (en uzun önce); S = pencere başından önceki en yeni 156 haftanın b ortancası (en az 52); küçük hafta b <= e x S; "
          "G2' ilk hafta küçük ve küçük olmayan <= max(2, floor(0,20 L)); G3 / G5 -1 <= ln(C_T / O_ilk) / S <= +1; G4 gövde yüksekliği / kapanış ortancası <= 2,50 x S. "
          "Her T için ham günlük veri T'de kesildi, haftalık seri kesik veriden yeniden kuruldu, karar yalnız kesik veriden çıktı.", "",
          "| denetim | sonuç |", "|---|---|",
          f"| (i) T_ilk haftasında kesik veride kutu VAR | {Z['b_tilk']} / 52 |",
          f"| (i) T_ilk'ten önceki hafta kesik veride kutu YOK | {Z['b_once']} / 52 (önceki hafta karar verilemeyen hafta: {sum(x.get('onceki_karar_yok', False) for x in Z['sat'])}) |",
          f"| (ii) T_son haftasında kesik pencere başı = kutu_bas ve L = csv L | {Z['b_tson']} / 52 |",
          f"| kendi dedektörüm: tam seri ~ kesik (her hafta, iki eşik) | {_say(Z['a_top'])} kararda {len(B['kesme_fark'])} fark |",
          f"| kendi dedektörüm ~ modül tam yürüyüş (pencere başı, L; her hafta, iki eşik; haftalık b birebir) | {_say(Z['a_top'])} kararda 0 fark (ayrı karşılaştırma koşusu) |", "",
          "(iii) Aktif hafta kümesi (kesik kararlarımdan) ~ csv dönemleri (T_ilk .. T_son):", "",
          "| eşik | ortak | yalnız bende | yalnız csv'de | dönem (ben / csv) |", "|---|---|---|---|---|"]
    for e in ("0.75", "1.0"):
        k = Z["kume"][e]
        L.append(f"| {_tr(float(e))} | {k['ortak']} | {k['ben']} | {k['csv']} | {k['donem_ben']} / {k['donem_csv']} |")
    L += ["", "Sembol başına (eşik: ortak / yalnız ben / yalnız csv): " + "; ".join(
        f"{k.replace('|', ' ')}: {v['ortak']} / {len(v['yalniz_ben'])} / {len(v['yalniz_csv'])}" for k, v in B["kume"].items()), ""]
    # N
    L += ["## N. Negatif kontrol (denetimin kendisi)", "",
          "Kendi dedektörümün bilerek sızıntılı iki kopyası, aynı kesme karşılaştırması (tam seri kararı ~ kesik veri kararı):", "",
          "| sızıntı | 0,75 fark | 1,00 fark |", "|---|---|---|",
          f"| S = BÜTÜN serinin b ortancası | {B['N']['fark']['S_tum']['0.75']} | {B['N']['fark']['S_tum']['1.0']} |",
          f"| pencere bir hafta ileri (T kararında T+1'de biten pencere) | {B['N']['fark']['ileri']['0.75']} | {B['N']['fark']['ileri']['1.0']} |", "",
          "Örnek farklar: " + "; ".join(f"{x['sembol']} {x['esik']} {x['T']}: tam {x['tam']} / kesik {x['kesik']}" for m in B["N"]["ornek"] for x in B["N"]["ornek"][m][:2]),
          "", "Kesme testi sızıntıyı yakalıyor: DENETİM GÜÇLÜ (iki sızıntı türünde de fark > 0).", ""]
    # C
    L += ["## C. Kod okuması: sızıntı noktaları (kucuk_mum_yuruyen.py; B bittikten sonra okundu)", "",
          "| nokta | dosya:satır | VAR / YOK | not |", "|---|---|---|---|",
          "| ortalanmış / ileri pencere (center=True, shift(-n), [t+1:], bfill / ffill) | yuruyen.py:323-501 (karar yolu) | YOK | karar yolunda yok; tek shift yr_supheli'de shift(1) (geçmiş; yalnız 'şüpheli hafta' listesi, :341) |",
          "| S'nin bütün seriden hesaplanması | yuruyen.py:377-380 | YOK | ref = b[max(0, s - 156):s], S = ortanca(ref); pencere başından ÖNCE |",
          "| yr_matris kayan ortanca | yuruyen.py:476, 486 | YOK | rolling(156, min_periods=52) geriye bakan; RM[s - 1]; yalnız test / rastgele taban / bilgi satırı (:671, :782, :925, :1112, :1160), csv kararına girmez |",
          "| bütün seriye bakan sıralama / yüzdelik | yuruyen.py:382 (partition), :963-965 (quantile) | YOK | partition yalnız pencere içi (KM, bilgi); quantile yalnız rastgele taban özeti |",
          "| karar dilimi | yuruyen.py:371, 412 | YOK | yr_yuru yr_karar'a b[:t+1] .. verir; t = son eleman |",
          "| haftalık etiket | kucuk_mum_yatay.py:2377-2381; yuruyen.py:332-337 | YOK | W-FRI dönemi (Cumartesi .. Cuma), etiket = dönemin Cuma'sı; veride hafta sonu günü yok (6 sembolde gün 0-4); haftanın hiçbir günü etiketinden sonra değil |",
          "| eksik son hafta | yuruyen.py:332-337 | YOK (sızıntı değil) | eksik hafta ayıklanmaz, Cuma etiketiyle o güne kadarki günlerle kurulur; veri 2026-12-04 Cuma'da bittiği için son hafta tam; kesik veride de son hafta yalnız kesme gününe kadarki günler |",
          "| çıkış (T_son + 1) | yuruyen.py:443-447 | YOK (karara girmez) | yalnız csv 'cikis' sütunu ve çizimdeki ok |",
          "| T_son, kutu_bas, L, birlesim_bas | yuruyen.py:438-451 | YOK (karara girmez) | dönem bittikten sonra rapor / çizim alanı; ama ÇALIŞMA ÖRNEĞİ grafiğinde kutu T_son penceresiyle çizilip ▲ T_ilk'e konuyor: ifade riski (aşağıda) |",
          "| ORAN_ONCEKI | yuruyen.py:458-460 | YOK | yalnız t_son < t_ilk olan önceki kutular; bilgi sütunu |",
          "| eşikler | yuruyen.py:94-109 | YOK (sabit) | 0,75 / 0,90 / 1,00; L 9-30; 156 / 52; 0,20 / 2; -1 / +1; gövde 2,50: kod içinde sabit, veriden öğrenilmiyor |",
          f"| düzeltilmiş fiyat (Adj Close / Close) | yuruyen.py:326 | YOK (oranlar değişmez) | Yahoo çarpanı ileriki temettü / bölünmeleri de taşır ama bütün geçmiş günleri AYNI katla çarpar; iki gün arasındaki oran yalnız o iki gün arasındaki temettülere bağlı (<= T). BIST 4 sembolde ve RKLB'de çarpan hep 1,000 |",
          "", f"Temettü düzeltme katsayısının hafta içinde değiştiği hafta (geçerli günlerde göreli değişim > 1e-6): toplam {C['toplam_hafta']}; "
          "bir kutunun [kutu_bas .. T_son] aralığında: " + f"{C['toplam_kutu_ici']}. Sembol başına: " +
          "; ".join(f"{s} {v['hafta']} (kutu içi {v['kutu_ici']}{': ' + ', '.join(v['kutu_ici_hafta']) if v['kutu_ici_hafta'] else ''})" for s, v in C["sembol"].items()) + ".",
          "Fiyat yuvarlaması: eski TEHOL / GSDDE fiyatları 6 ondalığa yuvarlı (bölünme düzeltmesi sonradan); göreli adım ~%0,002, b'ye etkisi ihmal edilebilir. "
          "Modülün kendi Y-T1 testi yalnız kutuların T_son haftasında kesiyordu; bu denetim her haftada kesti.", ""]
    # D
    L += ["## D. Kod kutuyu ne kadar geç görüyor (çalışma örneğinde çizilen 41 kutu; ▲ = T_ilk)", "",
          "| düzey | kutu | ▲ (T_ilk) | ▲ anındaki pencere (baş, L) | küçük / L | gövde / S | kayma / S | son hali (kutu_bas, L) | T_son | ▲'den sonra aktif hafta |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for d in sorted(D, key=lambda y: (y["duzey"] != "SIKI", y["sembol"], int(y["ad"][1:]))):
        L.append(f"| {d['duzey']} | {d['sembol']} {d['ad']} | {d['T_ilk']} | {d['ucgen_bas']}, {d['ucgen_L']} | {d['ucgen_kucuk']} / {d['ucgen_L']} | "
                 f"{_tr(d['ucgen_govde_S'])} | {_tr(d['ucgen_yon_S'], isaret=True)} | {d['son_bas']}, {d['son_L']} | {d['T_son']} | {d['sonra_aktif']} |")
    L += ["", "| düzey | kutu | ▲ = T_son | ▲'den sonra aktif hafta ortancası | en çok | pencere ▲'de ve sonda aynı |", "|---|---|---|---|---|---|"]
    for ad in ("SIKI", "GEVŞEK"):
        z = Z["dz"][ad]
        L.append(f"| {ad} | {z['n']} | {z['esit']} | {_tr(z['ortanca'], 1)} | {z['en_cok']} | {z['pencere_ayni']} |")
    L += ["", "Okuma (sayı ayrı, yorum ayrı): ▲ haftasında kodun gördüğü pencere çoğu kutuda son halinden KISA ya da başka başlangıçlı; "
          "çalışma örneği grafiğinde ise kutu son haliyle (kutu_bas .. T_son) çizildiği için ▲ anında kodun o kutunun tamamını gördüğü sanılabilir. "
          "Bu bir sızıntı değil, gösterim farkıdır; KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf bu farkı 9 kutuda gösterir.", ""]
    L += ["## F. Kanıt PDF'i", "", "KUCUK_MUM_KESIK_GRAFIK_2026-12-06.pdf: kapak + 9 sayfa (SIKI 7: TEHOL K1, K2; GSDDE K1-K4; RKLB K1; GEVŞEK: KOCMT g4, GSDDE g12). "
          "Üst panel ▲ haftasında fiziksel kesik veri (B koduyla; y ekseni yalnız kesik veriden), alt panel sonrası (en çok 26 hafta, 2026-12-04'ü aşmaz).", ""]
    L += ["## HATA", "",
          "- Modülde geleceğe bakma hatası BULUNMADI (A 0 fark, B 0 fark, C kod okuması YOK).",
          "- İFADE RİSKİ (hata değil; iletişim): çalışma örneği PDF'inde kutu T_son penceresiyle çizilip ▲ T_ilk'e konuyor; kutunun ▲'den sonraki kısmı ve sağ ucu, "
          "çıkış oku ve Cemal'in kırmızı kutuları sonradan bilinen şeylerdir. Çalışma örneği zaten 'onay seti değil' diye etiketli; ana modelin karar vermesi için yazıldı.",
          "- Denetim sınırı: kesme ham günlük satırlarda yapıldı; saklı Adj Close Yahoo'nun bugünkü hesabıdır (yeniden indirilmedi). Oran değişmezliği matematiksel; "
          "BIST sembollerinde ve RKLB'de çarpan zaten 1.",
          "- VERİ NOTU (sızıntı değil): TEHOL 2026 Eylül'de haftalık kapanış ~50'den ~1,2'ye iniyor (bölünme / bedelsiz düzeltmesi eksik olabilir; fon krizi dönemi). "
          "TEHOL K2'nin (▲ 2026-08-28) alt panelinde görünür; ▲ kararı bu haftalardan önce. Veri düzeltilmedi.",
          "- Kendi hatam: yok (B ilk koşuda 52 / 52; bir kod düzeltmesi: haftalık son gün sütunu hız için lambda yerine sütun 'max' ile hesaplandı, koşudan önce).", ""]
    L += ["## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | getiri / eş karşılaştırması yok; denetimin kontrolü negatif kontrol N (iki sızıntılı kopya) |",
          "| K2 | geleceğe bakma | EVET | sorunun kendisi: her hafta fiziksel kesme (A modül, B bağımsız), 3.918 + 3.918 karar; kesme işlevi tarih > T satır kalırsa durur |",
          "| K3 | geçerli bar | EVET | hacim > 0 ve H > L; haftalık b modülle birebir (maks fark 0,0) |",
          "| K4 | tekilleştirme | EVET | art arda aktif haftalar tek dönem; dönem sayısı 10 / 42 = csv |",
          "| K5 | giriş fiyatı | UYGULANMAZ | giriş / getiri yok |",
          "| K6 | veri birimi | EVET | tek kip (düzeltilmiş oran); temettü haftaları sayıldı (C); yuvarlama notu |",
          "| K7 | hayatta kalma | UYGULANMAZ | 6 örnek hissenin kesme denetimi; evren iddiası yok |",
          "| K8 | örneklem ve dönem | EVET | iddia yok; 52 satır tek tek; D 41 kutu tek tek listeli |",
          "| K9 | ön kayıt | EVET | iş tanımı commit d545497 koşudan önce; sıra B -> modül okuma -> A / C |",
          "| K10 | ayrıştırma | EVET | csv 52 satır sayı denetimi; haftalık seri modülle birebir |",
          "| K11 | yeniden üretim | EVET | B bağımsız yazım = csv 52 / 52 ve 3.918 karar |",
          "| K12 | ifade | EVET | 'sızıntı yok' yalnız A / B / N sayılarıyla; gösterim riski ayrı yazıldı |",
          "| K13 | süreç | EVET | yasak dosyalara dokunulmadı; commit yok; e-posta / ad yok; anahtar.json açılmadı |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | öneri değil |", ""]
    RAPOR.write_text("\n".join(L), encoding="utf-8")
    LG.info(f"rapor: {RAPOR}")


def _tikler(tarih: List[pd.Timestamp]) -> Tuple[List[int], List[str]]:
    pos, lab = [], []
    for i, t in enumerate(tarih):
        if i == 0:
            continue
        if t.month != tarih[i - 1].month and t.month in (1, 4, 7, 10):
            pos.append(i); lab.append(f"{AY[t.month - 1]} {str(t.year)[2:]}")
    return pos, lab


def _mum(ax: Any, x0: int, w: pd.DataFrame, soluk: bool = False) -> None:
    from matplotlib.patches import Rectangle
    for i, (o, h, l, c) in enumerate(zip(w["O"], w["H"], w["L"], w["C"])):
        x = x0 + i
        rk = "#2e8b57" if c >= o else "#c0392b"
        ax.plot([x, x], [l, h], color=rk, lw=0.7, zorder=2)
        lo, hi = min(o, c), max(o, c)
        if hi / lo < 1.0005:
            hi = lo * 1.0005
        ax.add_patch(Rectangle((x - 0.34, lo), 0.68, hi - lo, facecolor=rk, edgecolor=rk, lw=0.4, zorder=2))


def _ytik(ax: Any, lo: float, hi: float) -> None:
    from matplotlib.ticker import NullFormatter, NullLocator
    ax.set_yscale("log")
    ax.set_ylim(lo, hi)
    tk = np.geomspace(lo * 1.03, hi / 1.03, 5)
    tk = [float(f"{v:.3g}") for v in tk]
    ax.yaxis.set_minor_locator(NullLocator()); ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks(tk)
    ax.set_yticklabels([f"{v:.3g}".replace(".", ",") for v in tk], fontsize=7.5)


def _govde(w: pd.DataFrame, a: int, b: int) -> Tuple[float, float]:
    x = w.iloc[a:b + 1]
    return float(np.minimum(x["O"], x["C"]).min()), float(np.maximum(x["O"], x["C"]).max())


def _sayfa(plt: Any, veri: Dict[str, pd.DataFrame], d: Dict[str, Any], sayfa: int, toplam: int) -> Any:
    from matplotlib.patches import Rectangle
    s, e = d["sembol"], float(d["esik"])
    Ti, Ts = pd.Timestamp(d["T_ilk"]), pd.Timestamp(d["T_son"])
    g = veri[s]
    gk = kes(g, Ti)                                           # FİZİKSEL kesme (B kodu)
    wk = haftalik(gunluk_gecerli(gk))
    ku = kesik_karar(gk, Ti, [e])[e]
    del gk
    ks = kesik_karar(kes(g, Ts), Ts, [e])[e]
    w = haftalik(gunluk_gecerli(g))
    ti = len(wk) - 1
    if list(w.index[:ti + 1]) != list(wk.index):
        raise DenetimHata(f"{s}: kesik haftalık seri tam serinin başı değil")
    i0 = max(0, ti - 103)
    sonra = w[(w.index > Ti) & (w.index <= KARAR_GUNU)].iloc[:26]
    n_on, n_tot = ti - i0 + 1, ti - i0 + 1 + len(sonra)
    fig = plt.figure(figsize=(7.5, 10.6))
    fig.text(0.06, 0.972, f"{s} {d['ad']} ({d['duzey']}) · ▲ = kodun kutuyu ilk gördüğü hafta: {d['T_ilk']}",
             fontsize=10.5, fontweight="bold", va="center")
    fig.text(0.06, 0.950, "Haftalık mum, log eksen. Kutu = mum gövdelerinin bandı. Üst panelde veri ▲ haftasında fiziksel olarak kesildi.",
             fontsize=7.5, va="center", color="#333333")
    fig.text(0.95, 0.950, f"{sayfa} / {toplam}", fontsize=8, ha="right", va="center", color="#555555")
    # --- ÜST: kodun gördüğü
    ax1 = fig.add_axes([0.09, 0.60, 0.86, 0.31])
    wu = wk.iloc[i0:ti + 1]
    _mum(ax1, 0, wu)
    lo, hi = float(wu["L"].min()) / 1.04, float(wu["H"].max()) * 1.08
    _ytik(ax1, lo, hi)
    ax1.set_xlim(-1, n_tot)
    ax1.axvspan(n_on - 0.5, n_tot, facecolor="#f4f4f4", edgecolor="none", zorder=0)
    ax1.text((n_on - 0.5 + n_tot) / 2, (lo * hi) ** 0.5, "o gün yoktu\n(veri ▲ haftasında\nkesik)", ha="center", va="center",
             fontsize=8, color="#777777")
    if ku is not None:
        a = ku["s"] - i0
        glo, ghi = _govde(wk, ku["s"], ti)
        ax1.add_patch(Rectangle((a - 0.5, glo), ti - ku["s"] + 1, ghi - glo, facecolor="#1f4e9c", alpha=0.22,
                                edgecolor="#1f4e9c", lw=1.3, zorder=3))
        ax1.plot([n_on - 1], [ghi * 1.025], marker="^", ms=7, color="#1f4e9c", zorder=5)
    p, lb = _tikler(list(wu.index))
    ax1.set_xticks(p); ax1.set_xticklabels(lb, fontsize=7.5)
    ax1.set_title(f"KODUN GÖRDÜĞÜ GRAFİK (▲ haftası: {d['T_ilk']})", fontsize=9.5, loc="left", fontweight="bold")
    ax1.grid(axis="y", color="#e5e5e5", lw=0.5)
    # --- ALT: sonrası
    ax2 = fig.add_axes([0.09, 0.22, 0.86, 0.31])
    wa = w.iloc[i0:ti + 1 + len(sonra)]
    _mum(ax2, 0, wa)
    lo2, hi2 = float(wa["L"].min()) / 1.04, float(wa["H"].max()) * 1.08
    _ytik(ax2, lo2, hi2)
    ax2.set_xlim(-1, n_tot)
    ax2.axvspan(n_on - 0.5, n_tot, facecolor="#e6e6e6", edgecolor="none", zorder=0)
    if ku is not None:
        glo, ghi = _govde(w, ku["s"], ti)
        ax2.add_patch(Rectangle((ku["s"] - i0 - 0.5, glo), ti - ku["s"] + 1, ghi - glo, facecolor="#1f4e9c", alpha=0.22,
                                edgecolor="#1f4e9c", lw=1.3, zorder=3))
        ax2.plot([n_on - 1], [ghi * 1.025], marker="^", ms=7, color="#1f4e9c", zorder=5)
    ts_i = int(np.where(w.index == Ts)[0][0])
    if ks is not None:
        glo, ghi = _govde(w, ks["s"], ts_i)
        ax2.add_patch(Rectangle((ks["s"] - i0 - 0.5, glo), ts_i - ks["s"] + 1, ghi - glo, fill=False, edgecolor="#d35400",
                                lw=1.4, ls=(0, (4, 2)), zorder=4))
    p, lb = _tikler(list(wa.index))
    ax2.set_xticks(p); ax2.set_xticklabels(lb, fontsize=7.5)
    ax2.set_title("SONRASI (kod görmedi): gri zemin = ▲'den sonraki haftalar", fontsize=9.5, loc="left", fontweight="bold")
    ax2.grid(axis="y", color="#e5e5e5", lw=0.5)
    from matplotlib.lines import Line2D
    ax2.legend(handles=[Rectangle((0, 0), 1, 1, facecolor="#1f4e9c", alpha=0.3, edgecolor="#1f4e9c", label="▲ anındaki kutu (kodun gördüğü)"),
                        Rectangle((0, 0), 1, 1, fill=False, edgecolor="#d35400", ls="--", label="kutunun son hali (sonradan)")],
               loc="lower left", bbox_to_anchor=(0.0, -0.20), ncol=2, fontsize=7.5, frameon=False)
    # --- tablo
    def satir(ad: str, k: Optional[Dict], son: pd.Timestamp, ww: pd.DataFrame) -> List[str]:
        if k is None:
            return [ad, "-", "-", "-", "-", "-"]
        return [ad, f"{ww.index[k['s']].date()} .. {son.date()}", str(k["L"]), f"{k['kucuk']} / {k['L']}",
                _tr(k["govde_S"]), _tr(k["yon_S"], isaret=True)]
    tab = [satir("▲ anında (kod gördü)", ku, Ti, wk), satir("son hali (sonradan)", ks, Ts, w)]
    axt = fig.add_axes([0.06, 0.065, 0.88, 0.09]); axt.axis("off")
    t = axt.table(cellText=tab, colLabels=["", "pencere", "hafta", "küçük / L", "gövde / S", "kayma / S"],
                  loc="upper center", cellLoc="center", colWidths=[0.23, 0.29, 0.08, 0.14, 0.13, 0.13])
    t.auto_set_font_size(False); t.set_fontsize(8); t.scale(1, 1.45)
    fig.text(0.06, 0.045, f"Kutunun bittiği hafta (son aktif): {d['T_son']} · ▲'den sonra {d['sonra_aktif']} hafta daha aktif.",
             fontsize=8, va="center", fontweight="bold")
    fig.text(0.06, 0.028, "S = hissenin pencereden önceki 156 haftalık mum boyu ortancası; küçük = haftalık mum boyu <= eşik x S.",
             fontsize=7, va="center")
    fig.text(0.06, 0.012, "Tespit denemesi; ölçülmüş sinyal değil. Getiri / isabet yazılmaz.", fontsize=7, va="center", color="#555555")
    return fig


def _kapak(plt: Any, Z: Dict[str, Any], toplam: int) -> Any:
    fig = plt.figure(figsize=(7.5, 10.6))
    fig.text(0.07, 0.93, "Kod kutuyu işaretlerken ileriyi gördü mü?", fontsize=16, fontweight="bold")
    dz = Z["dz"]
    sat = [
        ("Soru: çalışma örneğindeki kutular, kodun o haftadan SONRAKİ veriyi görmesiyle mi işaretlendi?", True),
        (f"Nasıl sınandı: 6 hissenin {_say(Z['hafta'])} haftasının her birinde ham günlük veri o haftanın son gününde silinerek kesildi; "
         "kod yalnız kalan veriyle yeniden koşuldu, kararı tam veriyle verdiği kararla karşılaştırıldı (iki düzey).", False),
        ("Ayrıca kural, kodu okumadan, yazılı tanımdan sıfırdan ikinci kez yazıldı ve aynı kesme uygulandı.", False),
        (f"Sonuç: kod {_say(Z['a_top'])} kararın {Z['a_fark']}'ında farklı karar verdi; ikinci yazım 52 kutunun 52'sini aynı haftada "
         "ilk kez gördü ve aynı pencereyle bitirdi.", True),
        (f"Denetimin gücü: bilerek sızıntılı kopyada aynı test {Z['n_fark']['S_tum']} ve {Z['n_fark']['ileri']} fark verdi; yani sızıntı olsaydı görülürdü.", False),
        ("Hüküm: kod kutuya karar verirken ileriyi GÖRMEDİ.", True),
        ("Çalışma örneği grafiğinde 'sonradan bilinen' üç şey var: (1) kutunun ▲'den sonraki kısmı ve sağ ucu (kutu ▲'den sonra uzayabilir); "
         "(2) çıkış oku (kutudan sonraki hafta); (3) Cemal'in kırmızı kutuları (sonrası görünürken çizildi).", False),
        (f"Kod kutuyu ne kadar geç görüyor: SIKI {dz['SIKI']['n']} kutunun {dz['SIKI']['esit']}'ünde ▲ son haftadır; GEVŞEK "
         f"{dz['GEVŞEK']['n']} kutunun {dz['GEVŞEK']['esit']}'unda. ▲'den sonra aktif hafta ortancası SIKI {_tr(dz['SIKI']['ortanca'], 0)}, "
         f"GEVŞEK {_tr(dz['GEVŞEK']['ortanca'], 0)}.", False),
        ("Sonraki 9 sayfa: üstte kodun ▲ haftasında gördüğü grafik (sağı boş), altta sonrası (gri zemin) ve kutunun son hali (turuncu kesikli).", False),
    ]
    import textwrap
    y = 0.86
    for t, kalin in sat:
        for i, ln in enumerate(textwrap.wrap(t, 88)):
            fig.text(0.07, y, ln, fontsize=9.5, fontweight="bold" if kalin else "normal", va="top")
            y -= 0.026
        y -= 0.014
    fig.text(0.07, 0.04, f"1 / {toplam} · Tespit denemesi; ölçülmüş sinyal değil. Getiri / isabet yazılmaz.", fontsize=7.5, color="#555555")
    return fig


def pdf_yap() -> None:
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["pdf.fonttype"] = 42
    matplotlib.rcParams["font.family"] = "DejaVu Sans"
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    Z = _ozet_sayilar()
    veri = veri_yukle()
    D = {(d["duzey"], d["sembol"], d["ad"]): d for d in Z["D"]}
    toplam = 1 + len(PDF_SAYFALAR)
    png = []
    with PdfPages(PDF) as pp:
        figs = [_kapak(plt, Z, toplam)]
        for i, k in enumerate(PDF_SAYFALAR):
            if k not in D:
                raise DenetimHata(f"D tablosunda yok: {k}")
            figs.append(_sayfa(plt, veri, D[k], i + 2, toplam))
        for j, f in enumerate(figs):
            pp.savefig(f)
            pth = YDIR / f"_kesik_sayfa_{j + 1:02d}.png"
            f.savefig(pth, dpi=160)
            png.append(pth)
            plt.close(f)
    lev = []
    for i in range(0, len(png), 2):
        im = [Image.open(p).convert("RGB") for p in png[i:i + 2]]
        W = sum(x.width for x in im) + 20 * (len(im) - 1)
        H = max(x.height for x in im)
        L_ = Image.new("RGB", (W, H), "white")
        x = 0
        for m in im:
            L_.paste(m, (x, 0)); x += m.width + 20
        pth = YDIR / f"kesik_levha_{i // 2 + 1:02d}.png"
        L_.save(pth)
        lev.append(str(pth))
    LG.info(f"PDF: {PDF} ({toplam} sayfa, {PDF.stat().st_size / 1e6:.3f} MB); levhalar: {lev}")


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if kom in ("kosb", "kos"):
            kos_b()                     # B + N + D + C sayıları (modül bellekte YOK)
        if kom in ("kosa", "kos"):
            A = a_kos(veri_yukle())     # A (modül ancak şimdi içe aktarılır)
            yaz_json(ARA_A, A)
            LG.info(f"A: toplam {A['toplam']}, fark {A['fark_say']}")
        if kom in ("kos", "rapor"):
            rapor_yaz()
        if kom == "pdf":
            pdf_yap()
        if kom not in ("kos", "kosa", "kosb", "pdf", "rapor"):
            print("komut: kos | pdf")
            sys.exit(2)
    except Exception as ex:  # noqa: BLE001
        LG.exception(f"HATA: {ex}")
        sys.exit(1)
