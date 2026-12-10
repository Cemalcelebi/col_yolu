# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 7 EK — BÖLÜM A: BAŞKA BOLLINGER AYARLARI (genel, hisseye özgü, oynaklığa göre) — 10 Aralık 2026.

Ön kayıt: IZ_ARA7_AYAR_UYUM_IS_TANIMI_2026-12-10.md (05b2d8c; ORTAK + BÖLÜM A) ve ek IZ_ARA7_AYAR_EK_2026-12-10.md
(28ca20b; A-U5), ek 3 (f84ae3c; A-U6), ek 4 (267b421; M15 + A-U7). Uygulama ayrıntıları IZ_ARA7_AYAR_KONTROL.md
(A1-A26; kod ve getiriden önce). Önek `a7_`;
çakışma kapısı. iz_ara_cetvel.py ve iz_ara7_boll.py yalnız İÇE AKTARILIR (değişmez).

Kurallar (C1 SIKI; Ç386): U1 16 genel ayar (w 10/20/30/50 x k 1,5/2,0/2,5/3,0) -> A*; U3 hisseye özgü yürüyen ayar;
U5 oynaklık grubuna göre ayar (A*_g); U6 bir yıllık ayar ('rot balans'; ek 3 f84ae3c); U7 saygı (M15 taşma
derinliği) grubuna göre ayar (A*_s; ek 4 267b421). Taban (20; 2,0).

Komutlar (sıra bağlayıcı; A20):
  python -I iz_ara7_ayar.py veri          panel denetimi (ABD) + Avrupa paneli (getirisiz sayım)
  python -I iz_ara7_ayar.py test          sentetik + (20; 2) = islem_C1 + kesme testi (3 kesim)
  python -I iz_ara7_ayar.py egit          16 ayar ABD eğitim tablosu + A* ; 5 x 16 U5 + A*_g ; 5 x 16 U7 + A*_s ;
                                          U3 2016-19 ve U6 2015-19 bilgi yılları
  python -I iz_ara7_ayar.py plasebo       işaret çevirme (2.000) + yıllık +2 puan yakalama (yalnız eğitim serileri)
  python -I iz_ara7_ayar.py muhur         iz_ara7_ayar_muhur.json
  python -I iz_ara7_ayar.py kos --muhur <commit>   AŞAMA 2, TEK KEZ (kos_yapildi.txt)
Ortam: SCR, IA_SCR (= $SCR/iz_ara). Ara dosyalar $IA_SCR/t7a/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_A7 = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import sys
import gc
import json
import time
import hashlib
import pickle
import logging
import argparse
import resource
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_A7_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
A7_SCR = os.environ.get("SCR", _A7_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(A7_SCR, "iz_ara"))
A7_IA_SCR = os.environ["IA_SCR"].rstrip("/")
A7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
A7_REPO = os.path.dirname(os.path.dirname(A7_KOD_DIZIN))
if A7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, A7_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (değiştirilmez)
import iz_ara7_boll as B    # noqa: E402  (değiştirilmez)

A7_DIR = os.path.join(A7_IA_SCR, "t7a")
A7_V_AVR = "/tmp/veri/V_AVR.pkl"
A7_KONTROL = os.path.join(A7_KOD_DIZIN, "IZ_ARA7_AYAR_KONTROL.md")
A7_IS_TANIMI = os.path.join(A7_KOD_DIZIN, "IZ_ARA7_AYAR_UYUM_IS_TANIMI_2026-12-10.md")
A7_EK = os.path.join(A7_KOD_DIZIN, "IZ_ARA7_AYAR_EK_2026-12-10.md")
A7_EK3 = os.path.join(A7_KOD_DIZIN, "IZ_ARA7_AYAR_EK3_2026-12-10.md")
A7_EK4 = os.path.join(A7_KOD_DIZIN, "IZ_ARA7_SAYGI_EK4_2026-12-10.md")
A7_MUHUR = os.path.join(A7_KOD_DIZIN, "iz_ara7_ayar_muhur.json")
A7_MUHUR_REL = "arastirma_cikti/iz_ara/iz_ara7_ayar_muhur.json"
A7_SONUC = os.path.join(A7_KOD_DIZIN, "iz_ara7_ayar_sonuc.json")
A7_RAPOR_TASLAK = os.path.join(A7_DIR, "rapor_tablolar.md")
A7_TEST_DOSYA = os.path.join(A7_KOD_DIZIN, "test_iz_ara7_ayar.py")
A7_VERI_JSON = os.path.join(A7_DIR, "veri.json")
A7_TEST_JSON = os.path.join(A7_DIR, "test.json")
A7_EGIT_JSON = os.path.join(A7_DIR, "egit.json")
A7_PL_JSON = os.path.join(A7_DIR, "plasebo.json")
A7_SERI_NPZ = os.path.join(A7_DIR, "egitim_sepet_fark.npz")
A7_AVR_NPZ = os.path.join(A7_DIR, "avr_panel.npz")
A7_KOS_KILIT = os.path.join(A7_DIR, "kos_yapildi.txt")
A7_ISLEM_C1_HAM = os.path.join(A7_IA_SCR, "t7b", "islem_ham_C1.parquet")
A7_ISLEM_C1 = os.path.join(A7_IA_SCR, "t7b", "islem_C1.parquet")
A7_ES_C1 = os.path.join(A7_IA_SCR, "t7b", "es_C1.npz")

# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
A7_SURUM = "iz_ara7_ayar 1.1 (2026-12-10; ön kayıt 05b2d8c + ek 28ca20b + ek 3 f84ae3c + ek 4 267b421)"
A7_PENCERE = (10, 20, 30, 50)
A7_KAT = (1.5, 2.0, 2.5, 3.0)
A7_IZGARA: Tuple[Tuple[int, float], ...] = tuple((w, k) for w in A7_PENCERE for k in A7_KAT)
A7_TABAN = A7_IZGARA.index((20, 2.0))
A7_EGT_BAS = pd.Timestamp("2014-01-02")
A7_EGT_SON = pd.Timestamp("2019-12-31")
A7_SIN_BAS = pd.Timestamp("2021-01-04")
A7_SIN_SON = pd.Timestamp("2026-05-29")
A7_AVR_BAS = pd.Timestamp("2017-01-02")
A7_AVR_U3_BAS = pd.Timestamp("2018-01-02")
A7_U3_BILGI_BAS = pd.Timestamp("2016-01-01")
A7_ABD_KARAR_YIL = (2015, 2025)
A7_AVR_KARAR_YIL = (2017, 2025)
A7_ABD_KARAR_YIL_U6 = (2014, 2025)
A7_AVR_KARAR_YIL_U6 = (2016, 2025)
A7_U6_BILGI_BAS = pd.Timestamp("2015-01-01")
A7_U6_MIN_GUN = 200
A7_U6_MIN_SAL = 3
A7_U3_PENCERE = 500
A7_U3_MIN = 4
A7_U5_MIN = 500
A7_U7_MIN = 500
# M15 taşma derinliği (ek 4; A24): taban (20; 2), son 500 geçerli gün, olay arası en çok 4 temassız gün,
# bitmiş olay = son temas <= D - 5 geçerli gün, en az 4 olay
A7_M15_PENCERE = 500
A7_M15_ARA = 4
A7_M15_BITTI = 5
A7_M15_MIN_OLAY = 4
A7_GRUP = 5
A7_DV_ESIK = 500_000.0
A7_MALIYET = 0.002
A7_YUVA = 10
A7_SIRA_EGT = 50
A7_SIRA_SIN = 200
A7_RAST_PORT = 200
A7_B = 10_000
A7_TOHUM_P2 = 20261220
A7_TOHUM_B = 20261221
A7_TOHUM_RAYAR = 20261222
A7_TOHUM_KARIS = 20261223
A7_TOHUM_PL = 20261224
A7_TOHUM_RP = 20261225
A7_CEKIM = 50
A7_PL_TEKRAR = 2_000
A7_PL_GOM = 0.020
A7_TUTMADI_UST = 0.020
A7_PL_PAY = 0.05
A7_YIL_GUN = 252
A7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
A7_KESME_ESLEME = ((10, 1.5), (20, 2.0), (30, 2.5), (50, 3.0), (20, 3.0))

a7_log = logging.getLogger("iz_ara7_ayar")
if not a7_log.handlers:
    _a7_h = logging.StreamHandler(sys.stderr)
    _a7_h.setFormatter(logging.Formatter("%(asctime)s a7 %(levelname)s %(message)s", "%H:%M:%S"))
    a7_log.addHandler(_a7_h)
    a7_log.setLevel(logging.INFO)


class A7Hata(RuntimeError):
    """Ayar ölçümü hatası (veri / sıra / kapı / mühür)."""


# ------------------------------------------------------------------ YARDIMCI
def a7_kapi() -> None:
    if A7_REPO not in sys.path:
        sys.path.insert(0, A7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(A7_KONTROL)


def a7_dosya_log(ad: str) -> None:
    os.makedirs(A7_DIR, exist_ok=True)
    for h in list(a7_log.handlers):
        if isinstance(h, logging.FileHandler):
            a7_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(A7_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s a7 %(levelname)s %(message)s", "%H:%M:%S"))
    a7_log.addHandler(fh)


def a7_bellek() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024


def a7_json_yaz(obj: Any, yol: str) -> str:
    return B.b7_json_yaz(obj, yol)


def a7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def a7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def a7_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def a7_ad(i: int) -> str:
    w, k = A7_IZGARA[i]
    return f"({w}; {k:.1f})"


def a7_esit_sira() -> List[int]:
    """Eşitlikte tabana yakınlık sırası (A7): |pencere sırası - 1| + |kat sırası - 1|, sonra küçük w, küçük k."""
    def anahtar(i):
        w, k = A7_IZGARA[i]
        return (abs(A7_PENCERE.index(w) - 1) + abs(A7_KAT.index(k) - 1), w, k)
    return sorted(range(len(A7_IZGARA)), key=anahtar)


A7_ESIT_SIRA = a7_esit_sira()


def a7_en_iyi(deger: Dict[int, float]) -> Optional[int]:
    """Sonlu değerler içinde en yüksek; tam eşitlikte ESİT SIRASI."""
    d = {i: v for i, v in deger.items() if v is not None and np.isfinite(v)}
    if not d:
        return None
    m = max(d.values())
    for i in A7_ESIT_SIRA:
        if i in d and d[i] == m:
            return i
    return None


def a7_satir_ilk(tarih: pd.DatetimeIndex, gun: pd.Timestamp) -> int:
    return int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(gun), side="left"))


def a7_satir_son(tarih: pd.DatetimeIndex, gun: pd.Timestamp) -> int:
    return int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(gun), side="right") - 1)


def a7_yil_son_satir(tarih: pd.DatetimeIndex) -> Dict[int, int]:
    y = tarih.year.to_numpy()
    return {int(v): int(np.nonzero(y == v)[0].max()) for v in np.unique(y)}


# ------------------------------------------------------------------ PAZAR ORTAMI
def a7_pazar(ad: str, P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray) -> Dict[str, Any]:
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    return {"ad": ad, "P": P, "K": K, "tarih": pd.DatetimeIndex(P["tarih"]), "sem": list(P["sem"]),
            "AO": P["AO"], "ACf": P["ACf"], "gec": P["gec"], "Hf": Hf, "Lf": Lf, "ev": K["ev"], "k1": K["k1"],
            "k2": K["k2"], "k3": K["k3"], "cs": cs}


def a7_abd() -> Dict[str, Any]:
    P = IA.ia_panel_yukle()
    K = IA.ia_kova(P, A7_DV_ESIK)
    Hf, Lf = B.b7_hl_yukle(P)
    return a7_pazar("ABD", P, K, Hf, Lf)


def a7_avr_kur() -> Dict[str, Any]:
    """Avrupa paneli (A1) ve Hf / Lf (çarpan 1); npz'ye yazılır. Yalnız getirisiz sayım döner."""
    with open(A7_V_AVR, "rb") as f:
        veri = pickle.load(f)
    P = IA.ia_panel_kur(veri, ad="panel_avr_a")
    tarih = pd.DatetimeIndex(P["tarih"])
    T, N = len(tarih), len(P["sem"])
    Hf = np.full((T, N), np.nan); Lf = np.full((T, N), np.nan)
    adj = 0
    for j, s in enumerate(P["sem"]):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        f_ = 1.0
        if "Adj Close" in df.columns:
            adj += 1
            with np.errstate(invalid="ignore", divide="ignore"):
                f_ = df["Adj Close"].to_numpy(float) / df["Close"].to_numpy(float)
        Hf[:, j] = df["High"].to_numpy(float) * f_
        Lf[:, j] = df["Low"].to_numpy(float) * f_
    np.savez(A7_AVR_NPZ, AO=P["AO"], ACf=P["ACf"], gec=P["gec"], DV=P["DV"], Hf=Hf, Lf=Lf,
             tarih=np.array([str(x.date()) for x in tarih]), sem=np.array(P["sem"]))
    K = IA.ia_kova(P, A7_DV_ESIK)
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.log(P["ACf"][1:] / P["ACf"][:-1])
    x3 = int(np.nansum(np.abs(lr) > np.log(3.0)))
    return {"gun": T, "sembol": N, "ilk": str(tarih[0].date()), "son": str(tarih[-1].date()),
            "adj_close_olan": adj, "gecerli_bar": int(P["gec"].sum()),
            "evren_ortancasi": int(np.median(K["ev"].sum(1))),
            "evren_ortancasi_2017sonrasi": int(np.median(K["ev"][a7_satir_ilk(tarih, A7_AVR_BAS):].sum(1))),
            "tek_gunde_x3_hareket": x3, "Hf_ge_kapanis_ihlal": int(np.nansum(P["gec"] & (Hf < P["ACf"] - 1e-9)))}


def a7_avr() -> Dict[str, Any]:
    if not os.path.exists(A7_AVR_NPZ):
        raise A7Hata("önce `veri` (avr_panel.npz yok)")
    z = np.load(A7_AVR_NPZ)
    tarih = pd.DatetimeIndex(pd.to_datetime(z["tarih"]))
    sem = [str(s) for s in z["sem"]]
    P = {"ad": "panel_avr_a", "tarih": tarih, "sem": sem, "j": {s: k for k, s in enumerate(sem)},
         "AO": z["AO"], "ACf": z["ACf"], "gec": z["gec"], "DV": z["DV"], "adj_yok": len(sem)}
    IA._turet(P)
    IA._kimlik_ver(P)
    K = IA.ia_kova(P, A7_DV_ESIK)
    return a7_pazar("AVR", P, K, z["Hf"], z["Lf"])


def a7_kesik(M: Dict[str, Any], c: int) -> Dict[str, Any]:
    """Kesimden sonraki satırlar fiziksel silinmiş pazar (A19)."""
    P = M["P"]
    Pk = {"ad": "kesik", "tarih": M["tarih"][:c + 1], "sem": M["sem"], "j": P["j"],
          "AO": P["AO"][:c + 1].copy(), "ACf": P["ACf"][:c + 1].copy(), "gec": P["gec"][:c + 1].copy(),
          "DV": P["DV"][:c + 1].copy()}
    IA._turet(Pk)
    IA._kimlik_ver(Pk)
    Kk = IA.ia_kova(Pk, A7_DV_ESIK)
    return a7_pazar(M["ad"] + "_kesik", Pk, Kk, M["Hf"][:c + 1].copy(), M["Lf"][:c + 1].copy())


def a7_bellek_birak(M: Dict[str, Any]) -> None:
    kim = M["P"].get("_kimlik", "")
    for a_ in [a_ for a_ in list(IA._IA_BELLEK) if kim and kim in a_]:
        IA._IA_BELLEK.pop(a_, None)


# ------------------------------------------------------------------ İZ (bir ayarın tek başına durum makinesi)
def a7_iz(M: Dict[str, Any], i: int, sakla: bool = False) -> Dict[str, Any]:
    """Ayar i'nin izi: işlem tablosu (r, x3, gecerli dahil), aday sinyaller (karma makine için), sayımlar."""
    w, k = A7_IZGARA[i]
    ACf, AO, gec = M["ACf"], M["AO"], M["gec"]
    T = len(M["tarih"]); son = T - 1
    ALT, UST = B.b7_bant(ACf, gec, w=w, kat=k)
    alt, ust = B.b7_temas(M["Hf"], M["Lf"], ALT, UST, gec, "C1")
    sig = B.b7_ham_sinyal(ACf, AO, gec, ALT, alt, M["ev"])
    del ALT, UST
    nx = B.b7_sonraki(ust)
    del ust
    rbas, rson = B.b7_satir_sinir(M["tarih"])
    tab, say = B.b7_islemler(sig, nx, gec, rbas, rson)
    sj, st = np.nonzero(sig.T)
    m = (st + 1 >= rbas) & (st + 1 <= rson)
    sj = sj[m]; st = st[m]
    u = nx[st + 1, sj]
    acik = u >= son
    aday = pd.DataFrame({"j": sj.astype(np.int32), "t": st.astype(np.int32),
                         "x": np.where(acik, son, u + 1).astype(np.int32), "acik": acik,
                         "gg": gec[st + 1, sj]})
    del nx
    tab = a7_ek(M, tab)
    out = {"i": i, "tab": tab, "aday": aday, "say": say}
    if sakla:
        out["sig"] = sig; out["alt"] = alt
    else:
        del sig, alt
    gc.collect()
    return out


def a7_ek(M: Dict[str, Any], tab: pd.DataFrame) -> pd.DataFrame:
    """r, x3, gecerli, sure (A3)."""
    tab = tab.copy()
    j = tab["j"].to_numpy(np.int64); t = tab["t"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64)
    tab["r"] = B.b7_islem_r(M, tab) if len(tab) else np.zeros(0)
    cs = M["cs"]
    tab["x3"] = (cs[x, j] - cs[t, j]) > 0 if len(tab) else np.zeros(0, bool)
    tab["gecerli"] = (~tab["cikis_gecersiz"].to_numpy(bool)) & (~tab["x3"].to_numpy(bool)) & np.isfinite(tab["r"].to_numpy())
    tab["sure"] = tab["x"] - tab["g"]
    return tab


# ------------------------------------------------------------------ KARMA DURUM MAKİNESİ (A9)
def a7_durum(M: Dict[str, Any], adaylar: Dict[int, pd.DataFrame], ayar_mat: np.ndarray) -> pd.DataFrame:
    """a(t, j) = ayar_mat[t, j] ayarının aday sinyalleri; çıkış o ayarın çıkışı; kapanana kadar yeni işlem yok."""
    gec = M["gec"]
    parca = []
    for s in np.unique(ayar_mat):
        s = int(s)
        if s < 0:
            raise A7Hata("ayar_mat'ta negatif ayar")
        A = adaylar[s]
        if len(A) == 0:
            continue
        keep = ayar_mat[A["t"].to_numpy(), A["j"].to_numpy()] == s
        d = A[keep].copy()
        d["ayar"] = np.int8(s)
        parca.append(d)
    if not parca:
        return pd.DataFrame({c: np.zeros(0, np.int64) for c in ("j", "t", "g", "x")}).assign(
            acik=np.zeros(0, bool), cikis_gecersiz=np.zeros(0, bool), ayar=np.zeros(0, np.int8))
    D = pd.concat(parca, ignore_index=True)
    D = D.sort_values(["j", "t"], kind="stable").reset_index(drop=True)
    J = D["j"].to_numpy(np.int64); Tt = D["t"].to_numpy(np.int64); X = D["x"].to_numpy(np.int64)
    AC = D["acik"].to_numpy(bool); GG = D["gg"].to_numpy(bool); AY = D["ayar"].to_numpy(np.int8)
    if len(np.unique(J * (Tt.max() + 2) + Tt)) != len(J):
        raise A7Hata("karma makinede aynı (hisse, gün) için iki aday")
    bas = np.r_[0, np.nonzero(np.diff(J))[0] + 1]; bit = np.r_[bas[1:], len(J)]
    oj, ot, ox, oa, oy = [], [], [], [], []
    for b0, b1 in zip(bas, bit):
        serbest = -1
        for q in range(b0, b1):
            if Tt[q] < serbest:
                continue
            if not GG[q]:
                continue
            oj.append(J[q]); ot.append(Tt[q]); ox.append(X[q]); oa.append(AC[q]); oy.append(AY[q])
            if AC[q]:
                break
            serbest = X[q]
    oj = np.array(oj, np.int64); ot = np.array(ot, np.int64); ox = np.array(ox, np.int64); oa = np.array(oa, bool)
    cg = (~oa) & (~gec[ox, oj]) if len(oj) else np.zeros(0, bool)
    return pd.DataFrame({"j": oj, "t": ot, "g": ot + 1, "x": ox, "acik": oa, "cikis_gecersiz": cg,
                         "ayar": np.array(oy, np.int8)})


def a7_ayar_mat_yil(M: Dict[str, Any], ayar_yil: Dict[int, np.ndarray]) -> np.ndarray:
    """U3: a(t, j) = tarih[t+1]'in yılına atanmış ayar; atanmamış yıl -> taban."""
    T, N = M["gec"].shape
    y = M["tarih"].year.to_numpy()
    yg = np.r_[y[1:], y[-1]]
    A = np.full((T, N), A7_TABAN, np.int8)
    for yil, v in ayar_yil.items():
        m = yg == yil
        if m.any():
            A[m] = v[None, :].astype(np.int8)
    return A


def a7_grup(M: Dict[str, Any], kaynak: Optional[np.ndarray] = None) -> np.ndarray:
    """U5 grubu (A15): t satırında, t'nin ayından önceki ayın son satırındaki k1 (yoksa -1).
    U7 (A25): kaynak = ay sonu satırlarında M15 beşte biri (a7_saygi_kaynak); okunan yalnız ay sonu satırıdır."""
    kay = M["k1"] if kaynak is None else kaynak
    tarih = M["tarih"]
    T, N = M["gec"].shape
    ay = (tarih.year.to_numpy() * 12 + tarih.month.to_numpy())
    G = np.full((T, N), -1, np.int8)
    uay, bas = np.unique(ay, return_index=True)
    bit = np.r_[bas[1:], T]
    for q in range(1, len(uay)):
        me = bit[q - 1] - 1                      # önceki ayın son satırı
        G[bas[q]:bit[q]] = kay[me][None, :]
    return G


def a7_ayar_mat_grup(G: np.ndarray, esleme: List[int]) -> np.ndarray:
    A = np.full(G.shape, A7_TABAN, np.int8)
    for g in range(A7_GRUP):
        A[G == g] = esleme[g]
    return A


# ------------------------------------------------------------------ SAYGI: M15 TAŞMA DERİNLİĞİ (ek 4; A24 - A26)
def a7_m15_hisse(lv: np.ndarray, av: np.ndarray, ov: np.ndarray, dler: np.ndarray) -> np.ndarray:
    """Tek hisse, yalnız GEÇERLİ günleri dizisi (lv = Lf, av = ALT, ov = ORTA; taban (20; 2)). Her d (geçerli gün sırası;
    karar günü D'ye kadarki son geçerli gün) için M15: pencere [d - 499, d] içindeki alt temas günleri (Lf <= ALT,
    yarı genişlik > 0) olaylara ayrılır (iki temas arasında en çok 4 temassız gün = aynı olay); yalnız son teması
    <= d - 5 olan (bitmiş) olaylar; olay derinliği = olay günlerinin en büyük taşması (ALT - Lf) / (ORTA - ALT);
    M15 = derinliklerin ortancası; en az 4 bitmiş olay yoksa NaN. Yalnız d'ye kadarki değerler okunur."""
    hw = ov - av
    with np.errstate(invalid="ignore"):
        dok = np.isfinite(av) & np.isfinite(lv) & np.isfinite(hw) & (hw > 0) & (lv <= av)
    p = np.flatnonzero(dok)
    out = np.full(len(dler), np.nan)
    if len(p) < A7_M15_MIN_OLAY:
        return out
    ts = (av[p] - lv[p]) / hw[p]
    for q, d in enumerate(dler):
        d = int(d)
        a = int(np.searchsorted(p, d - A7_M15_PENCERE + 1, "left"))
        b = int(np.searchsorted(p, d, "right"))
        if b - a < A7_M15_MIN_OLAY:
            continue
        pp = p[a:b]; tt = ts[a:b]
        kes = np.flatnonzero(np.diff(pp) > A7_M15_ARA + 1) + 1
        bas = np.r_[0, kes]
        son = np.r_[kes - 1, len(pp) - 1]
        bitti = pp[son] <= d - A7_M15_BITTI
        if int(bitti.sum()) < A7_M15_MIN_OLAY:
            continue
        out[q] = float(np.median(np.maximum.reduceat(tt, bas)[bitti]))
    return out


def a7_ay_sonu(tarih: pd.DatetimeIndex) -> np.ndarray:
    ay = tarih.year.to_numpy() * 12 + tarih.month.to_numpy()
    _, bas = np.unique(ay, return_index=True)
    return np.r_[bas[1:], len(tarih)] - 1


def a7_saygi_kaynak(M: Dict[str, Any]) -> Dict[str, Any]:
    """A25: her ay sonu satırında, o gün L evrenindeki (ev) ve M15'i olan hisseler M15'e göre beşte birlere
    (0 = S1 en saygılı .. 4 = S5 en derin delen; satır içi, IA._kesit_dilim); diğerleri -1. Döner: S (T x N int8;
    yalnız ay sonu satırları dolu), X (ay sonu x N; M15), me (ay sonu satırları)."""
    t0 = time.time()
    ACf, gec, Lf = M["ACf"], M["gec"], M["Lf"]
    T, N = gec.shape
    ALT, UST = B.b7_bant(ACf, gec, w=20, kat=2.0)
    ORTA = (ALT + UST) / 2.0
    del UST
    me = a7_ay_sonu(M["tarih"])
    cg = np.cumsum(gec, axis=0, dtype=np.int32) - 1
    X = np.full((len(me), N), np.nan)
    ev_me = M["ev"][me]
    for j in range(N):
        q = np.flatnonzero(ev_me[:, j])
        if len(q) == 0:
            continue
        v = np.flatnonzero(gec[:, j])
        if len(v) == 0:
            continue
        d = cg[me[q], j]
        ok = d >= 0
        if not ok.any():
            continue
        X[q[ok], j] = a7_m15_hisse(Lf[v, j], ALT[v, j], ORTA[v, j], d[ok])
    del ALT, ORTA, cg
    maske = ev_me & np.isfinite(X)
    Sme = IA._kesit_dilim(np.where(maske, X, 0.0), maske, A7_GRUP)
    S = np.full((T, N), -1, np.int8)
    S[me] = Sme
    a7_log.info("%s M15: %.1f sn; ay sonu başına M15'li L hissesi ortancası %d", M["ad"], time.time() - t0,
                int(np.median(maske.sum(1))))
    return {"S": S, "X": X, "me": me, "maske": maske}


def a7_m15_ozet(SK: Dict[str, Any], tarih: pd.DatetimeIndex, d0: int, d1: int) -> Dict[str, Any]:
    """Getirisiz sayım: dönemdeki ay sonlarında M15'li L hissesi sayısı ve M15 beşte bir sınırları (ortanca)."""
    me = SK["me"]; q = (me >= d0) & (me <= d1)
    X = SK["X"][q]; m = SK["maske"][q]
    sinir = []
    for r in range(len(X)):
        x = X[r][m[r]]
        if len(x) >= A7_GRUP:
            sinir.append(np.percentile(x, [20, 40, 60, 80]))
    return {"ay_sonu": int(q.sum()), "m15li_L_ortanca": int(np.median(m.sum(1))) if len(m) else 0,
            "besli_sinir_ortanca": [float(v) for v in np.median(np.array(sinir), 0)] if sinir else None,
            "m15_ortanca": float(np.nanmedian(np.where(m, X, np.nan))) if m.any() else None}


def a7_m15_kalicilik(SK: Dict[str, Any], tarih: pd.DatetimeIndex, yillar: List[int]) -> Dict[str, Any]:
    """A26 (bilgi): Aralık ay sonu beşte biri, sonraki Aralık ay sonu beşte biriyle; aynı grupta kalma payı
    (şansla %20) ve M15 değerlerinin sıra korelasyonu; ikisinde de grubu olan hisseler."""
    from scipy.stats import spearmanr
    me = SK["me"]
    dec = {int(tarih[r].year): k for k, r in enumerate(me) if tarih[r].month == 12}
    out: Dict[str, Any] = {}
    ayni = tum = 0
    for y in yillar:
        if y not in dec or y + 1 not in dec:
            continue
        a, b = dec[y], dec[y + 1]
        Sa = IA._kesit_dilim(np.where(SK["maske"][a], SK["X"][a], 0.0)[None, :], SK["maske"][a][None, :], A7_GRUP)[0]
        Sb = IA._kesit_dilim(np.where(SK["maske"][b], SK["X"][b], 0.0)[None, :], SK["maske"][b][None, :], A7_GRUP)[0]
        m = (Sa >= 0) & (Sb >= 0)
        if m.sum() < 10:
            continue
        pay = float(np.mean(Sa[m] == Sb[m]))
        out[f"{y}->{y + 1}"] = {"hisse": int(m.sum()), "ayni_grup_payi": pay,
                                "spearman_m15": float(spearmanr(SK["X"][a][m], SK["X"][b][m]).statistic),
                                "S1_S5_kalma_payi": float(np.mean((Sa[m] == Sb[m]) & np.isin(Sa[m], (0, 4))) /
                                                                 max(np.mean(np.isin(Sa[m], (0, 4))), 1e-12))}
        ayni += int((Sa[m] == Sb[m]).sum()); tum += int(m.sum())
    out["toplam"] = {"hisse_yil": tum, "ayni_grup_payi": (ayni / tum) if tum else None, "sans": 1.0 / A7_GRUP}
    return out


# ------------------------------------------------------------------ YÜRÜYEN SEÇİM (U3: A8; U6: A21)
A7_KIP = {
    # ad: (pencere uzunluğu, son satır D'ye göre (0 = D dahil, -1 = D hariç), en az işlem, ölçü, '<= 0 ise taban')
    "U3": (A7_U3_PENCERE, -1, A7_U3_MIN, "ort", False),
    "U6": (250, 0, 3, "lnsum", True),
    "U6_500": (500, 0, 3, "lnsum", True),
}


def a7_sec(izler: Dict[int, Dict[str, Any]], D: int, N: int, kip: str = "U3"
           ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """D satırında her hisse için ayar (yoksa taban), veriyle seçildi mi, ölçü matrisi (16 x N).
    Yalnız GEÇERLİ, açık olmayan ve çıkışı penceredeki işlemler (U3: x ∈ [D-500, D-1]; U6: x ∈ [D-249, D])."""
    L, hi, mn, olcu, poz = A7_KIP[kip]
    son_s = D + hi
    ilk_s = son_s - L + 1
    deg = np.full((len(A7_IZGARA), N), np.nan)
    for i, iz in izler.items():
        tab = iz["tab"]
        m = tab["gecerli"].to_numpy(bool) & ~tab["acik"].to_numpy(bool)
        x = tab["x"].to_numpy(np.int64)
        m &= (x >= ilk_s) & (x <= son_s)
        j = tab["j"].to_numpy(np.int64)[m]; r = tab["r"].to_numpy()[m]
        v = np.log1p(r) if olcu == "lnsum" else r
        s = np.bincount(j, weights=v, minlength=N); c = np.bincount(j, minlength=N)
        with np.errstate(invalid="ignore", divide="ignore"):
            deg[i] = np.where(c >= mn, (s / np.maximum(c, 1)) if olcu == "ort" else s, np.nan)
    sec = np.full(N, A7_TABAN, np.int8)
    veri = np.isfinite(deg).any(0)
    mx = np.nanmax(np.where(np.isfinite(deg), deg, -np.inf), axis=0)
    if poz:
        veri &= mx > 0
    secildi = np.zeros(N, bool)
    for i in A7_ESIT_SIRA:
        m = veri & ~secildi & (deg[i] == mx)
        sec[m] = i
        secildi |= m
    return sec, veri, deg


def a7_u3_sec(izler: Dict[int, Dict[str, Any]], D: int, N: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    return a7_sec(izler, D, N, "U3")


def a7_ayarlar(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], yil0: int, yil1: int, kip: str = "U3"
               ) -> Tuple[Dict[int, np.ndarray], Dict[int, np.ndarray]]:
    """Karar yılları yil0 .. yil1 (D = yılın son satırı) -> {uygulama yılı: ayar dizisi}, {uygulama yılı: veriyle}."""
    ys = a7_yil_son_satir(M["tarih"])
    N = len(M["sem"])
    ay, vy = {}, {}
    for y in range(yil0, yil1 + 1):
        if y not in ys:
            continue
        sec, veri, _ = a7_sec(izler, ys[y], N, kip)
        ay[y + 1] = sec; vy[y + 1] = veri
    return ay, vy


def a7_u3_ayarlar(M, izler, yil0, yil1):
    return a7_ayarlar(M, izler, yil0, yil1, "U3")


def a7_kalicilik(izler: Dict[int, Dict[str, Any]], ayar_yil: Dict[int, np.ndarray], veri_yil: Dict[int, np.ndarray],
                 tarih: pd.DatetimeIndex, yillar: List[int], N: int) -> Dict[str, Any]:
    """A14."""
    yg_all = tarih.year.to_numpy()
    out = {}
    tops, sans, say = 0, [], 0
    for y in yillar:
        if y not in ayar_yil:
            continue
        ort = np.full((len(A7_IZGARA), N), np.nan)
        for i, iz in izler.items():
            tab = iz["tab"]
            g = tab["g"].to_numpy(np.int64)
            m = tab["gecerli"].to_numpy(bool) & ~tab["acik"].to_numpy(bool) & (yg_all[g] == y)
            j = tab["j"].to_numpy(np.int64)[m]; r = tab["r"].to_numpy()[m]
            s = np.bincount(j, weights=r, minlength=N); c = np.bincount(j, minlength=N)
            with np.errstate(invalid="ignore", divide="ignore"):
                ort[i] = np.where(c >= A7_U3_MIN, s / np.maximum(c, 1), np.nan)
        gsay = np.isfinite(ort).sum(0)
        sec = ayar_yil[y].astype(np.int64)
        uygun = veri_yil[y] & (gsay >= 5) & np.isfinite(ort[sec, np.arange(N)])
        ty = 0; ny = 0
        for j in np.nonzero(uygun)[0]:
            v = {i: ort[i, j] for i in range(len(A7_IZGARA)) if np.isfinite(ort[i, j])}
            sirali = sorted(v, key=lambda i: (-v[i], A7_ESIT_SIRA.index(i)))
            ty += int(sec[j] in sirali[:4]); ny += 1
            sans.append(4.0 / len(v))
        out[str(y)] = {"hisse_yil": ny, "ilk4_payi": (ty / ny) if ny else None}
        tops += ty; say += ny
    out["toplam"] = {"hisse_yil": say, "ilk4_payi": (tops / say) if say else None,
                     "sans_payi": float(np.mean(sans)) if sans else None}
    return out


# ------------------------------------------------------------------ U6 KALICILIK / YILLIK GENEL AYAR (A21-A23)
def a7_salinim(M: Dict[str, Any], yillar: List[int]) -> Dict[int, Dict[str, np.ndarray]]:
    """Taban ayarla hisse x takvim yılı: geçerli gün, salınım sayısı (alt temas -> sonraki üst temas; yılı üst temas
    günüdür), ortanca salınım süresi (en az 3 salınım), bant genişliği ortancası ((ÜST - ALT) / ORTA)."""
    ACf, gec = M["ACf"], M["gec"]
    T, N = gec.shape
    ALT, UST = B.b7_bant(ACf, gec)
    alt, ust = B.b7_temas(M["Hf"], M["Lf"], ALT, UST, gec, "C1")
    with np.errstate(invalid="ignore", divide="ignore"):
        gen = (UST - ALT) / ((UST + ALT) / 2.0)
    gen = np.where(gec & np.isfinite(gen), gen, np.nan)
    del ALT, UST
    yv = M["tarih"].year.to_numpy()
    sal = {y: [[] for _ in range(N)] for y in yillar}
    for j in range(N):
        A = np.nonzero(alt[:, j])[0]; U = np.nonzero(ust[:, j])[0]
        if len(A) == 0 or len(U) == 0:
            continue
        bas = 0
        while True:
            ka = int(np.searchsorted(A, bas, side="left"))
            if ka >= len(A):
                break
            a = int(A[ka])
            ku = int(np.searchsorted(U, a, side="right"))
            if ku >= len(U):
                break
            u = int(U[ku])
            y = int(yv[u])
            if y in sal:
                sal[y][j].append(u - a)
            bas = u + 1
    out = {}
    for y in yillar:
        m = yv == y
        gg = gec[m].sum(0)
        with np.errstate(all="ignore"):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                bg = np.nanmedian(gen[m], axis=0)
        say = np.array([len(v) for v in sal[y]], float)
        sure = np.array([float(np.median(v)) if len(v) >= A7_U6_MIN_SAL else np.nan for v in sal[y]])
        ok = gg >= A7_U6_MIN_GUN
        out[y] = {"gun": gg, "salinim": np.where(ok, say, np.nan), "sure": np.where(ok, sure, np.nan),
                  "bant": np.where(ok, bg, np.nan)}
    return out


def a7_oturma_yil(izler: Dict[int, Dict[str, Any]], tarih: pd.DatetimeIndex, y: int, N: int) -> np.ndarray:
    """Takvim yılı y içinde KAPANMIŞ geçerli işlemlerin ln getiri toplamı (16 x N); < 3 işlem NaN."""
    yv = tarih.year.to_numpy()
    deg = np.full((len(A7_IZGARA), N), np.nan)
    for i, iz in izler.items():
        tab = iz["tab"]
        x = tab["x"].to_numpy(np.int64)
        m = tab["gecerli"].to_numpy(bool) & ~tab["acik"].to_numpy(bool) & (yv[x] == y)
        j = tab["j"].to_numpy(np.int64)[m]
        s = np.bincount(j, weights=np.log1p(tab["r"].to_numpy()[m]), minlength=N); c = np.bincount(j, minlength=N)
        deg[i] = np.where(c >= 3, s, np.nan)
    return deg


def a7_u6_kalicilik(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], yillar: List[int]) -> Dict[str, Any]:
    """A22: yıl N ile N+1 arasında salınım sayısı / süre / bant genişliği sıra korelasyonu ve en iyi oturan ayarın
    ertesi yıl ilk 4'te, aynı pencerede, aynı katta kalma payı."""
    from scipy.stats import spearmanr
    N = len(M["sem"])
    S = a7_salinim(M, yillar)
    O = {y: a7_oturma_yil(izler, M["tarih"], y, N) for y in yillar}

    def eniyi(d):
        b = np.full(N, -1, np.int64)
        mx = np.nanmax(np.where(np.isfinite(d), d, -np.inf), axis=0)
        ok = np.isfinite(d).any(0)
        for i in A7_ESIT_SIRA:
            m = ok & (b < 0) & (d[i] == mx)
            b[m] = i
        return b
    out: Dict[str, Any] = {}
    agg = {"ilk4": [0, 0], "pencere": [0, 0], "kat": [0, 0], "sans4": []}
    for y in yillar:
        if y + 1 not in yillar:
            continue
        a, b = S[y], S[y + 1]
        sat: Dict[str, Any] = {}
        for k in ("salinim", "sure", "bant"):
            m = np.isfinite(a[k]) & np.isfinite(b[k])
            sat[f"rho_{k}"] = float(spearmanr(a[k][m], b[k][m]).statistic) if m.sum() >= 30 else None
            sat[f"n_{k}"] = int(m.sum())
        ok2 = (a["gun"] >= A7_U6_MIN_GUN) & (b["gun"] >= A7_U6_MIN_GUN)
        bN = eniyi(O[y]); bN1 = eniyi(O[y + 1])
        d1 = O[y + 1]
        nval = np.isfinite(d1).sum(0)
        t4 = n4 = 0
        for j in np.nonzero(ok2 & (bN >= 0) & (nval >= 5))[0]:
            if not np.isfinite(d1[bN[j], j]):
                continue
            v = {i: d1[i, j] for i in range(len(A7_IZGARA)) if np.isfinite(d1[i, j])}
            sirali = sorted(v, key=lambda i: (-v[i], A7_ESIT_SIRA.index(i)))
            t4 += int(bN[j] in sirali[:4]); n4 += 1
            agg["sans4"].append(4.0 / len(v))
        both = ok2 & (bN >= 0) & (bN1 >= 0)
        wN = np.array([A7_IZGARA[i][0] for i in bN[both]]); wN1 = np.array([A7_IZGARA[i][0] for i in bN1[both]])
        kN = np.array([A7_IZGARA[i][1] for i in bN[both]]); kN1 = np.array([A7_IZGARA[i][1] for i in bN1[both]])
        sat.update({"ilk4_n": n4, "ilk4_payi": t4 / n4 if n4 else None, "ayni_n": int(both.sum()),
                    "ayni_pencere_payi": float(np.mean(wN == wN1)) if both.any() else None,
                    "ayni_kat_payi": float(np.mean(kN == kN1)) if both.any() else None})
        agg["ilk4"][0] += t4; agg["ilk4"][1] += n4
        agg["pencere"][0] += int((wN == wN1).sum()); agg["pencere"][1] += int(both.sum())
        agg["kat"][0] += int((kN == kN1).sum()); agg["kat"][1] += int(both.sum())
        out[f"{y}-{y + 1}"] = sat
    out["toplam"] = {"ilk4_payi": agg["ilk4"][0] / agg["ilk4"][1] if agg["ilk4"][1] else None,
                     "ilk4_sans": float(np.mean(agg["sans4"])) if agg["sans4"] else None,
                     "ayni_pencere_payi": agg["pencere"][0] / agg["pencere"][1] if agg["pencere"][1] else None,
                     "ayni_kat_payi": agg["kat"][0] / agg["kat"][1] if agg["kat"][1] else None,
                     "sans_not": "ilk 4 şansı = ortalama(4 / geçerli ayar sayısı); pencere / kat şansı yaklaşık %25"}
    out["yil_ozet"] = {str(y): {"hisse_200gun": int((S[y]["gun"] >= A7_U6_MIN_GUN).sum()),
                                "salinim_ortanca": float(np.nanmedian(S[y]["salinim"])) if np.isfinite(S[y]["salinim"]).any() else None,
                                "sure_ortanca": float(np.nanmedian(S[y]["sure"])) if np.isfinite(S[y]["sure"]).any() else None,
                                "bant_ortanca": float(np.nanmedian(S[y]["bant"])) if np.isfinite(S[y]["bant"]).any() else None}
                       for y in yillar}
    return out


def a7_sepet_kesik(M: Dict[str, Any], tab: pd.DataFrame, d0: int, d1: int) -> np.ndarray:
    """Yalnız d1'e kadar bilinenle sepet (A23): girişi <= d1 olan işlemler; d1'den sonra kapananlar d1'de açık sayılır;
    çıkış açılışı geçersizlik ve x3 yalnız d1'e kadar."""
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); j = tab["j"].to_numpy(np.int64)
    t = tab["t"].to_numpy(np.int64)
    m = (g <= d1) & (x >= d0)
    cg = tab["cikis_gecersiz"].to_numpy(bool) & (x <= d1)
    xk = np.minimum(x, d1)
    x3 = (M["cs"][xk, j] - M["cs"][t, j]) > 0
    m &= ~cg & ~x3
    tt = pd.DataFrame({"j": j[m], "g": g[m], "x": xk[m], "acik": tab["acik"].to_numpy(bool)[m] | (x[m] > d1),
                       "gecerli": np.ones(int(m.sum()), bool)})
    return a7_sepet(M, tt, 0, d1, d0, d1)[0]


def a7_yillik_genel(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], yil0: int, yil1: int
                    ) -> Dict[int, int]:
    """Bilgi (ii): her yıl sonu D'de son 250 günün SEPET yıllık getirisi en yüksek TEK ayar -> ertesi yıl."""
    ys = a7_yil_son_satir(M["tarih"])
    out = {}
    for y in range(yil0, yil1 + 1):
        if y not in ys:
            continue
        D = ys[y]
        v = {i: float(a7_sepet_kesik(M, iz["tab"], max(0, D - 249), D).mean()) for i, iz in izler.items()}
        out[y + 1] = a7_en_iyi(v)
    return out


# ------------------------------------------------------------------ SEPET (A10)
def a7_sepet(M: Dict[str, Any], tab: pd.DataFrame, g0: int, g1: int, d0: int, d1: int,
             maliyet: float = A7_MALIYET) -> Tuple[np.ndarray, np.ndarray]:
    """Günlük eşit ağırlıklı sepet getirisi (d0 .. d1) ve açık işlem sayısı."""
    n = d1 - d0 + 1
    g = tab["g"].to_numpy(np.int64)
    m = tab["gecerli"].to_numpy(bool) & (g >= g0) & (g <= g1)
    j = tab["j"].to_numpy(np.int64)[m]; g = g[m]; x = tab["x"].to_numpy(np.int64)[m]
    a = tab["acik"].to_numpy(bool)[m]
    lo = np.maximum(g, d0); hi = np.minimum(x, d1)
    k = lo <= hi
    j, g, x, a, lo, hi = j[k], g[k], x[k], a[k], lo[k], hi[k]
    L = hi - lo + 1
    if L.sum() == 0:
        return np.zeros(n), np.zeros(n, np.int64)
    off = np.repeat(np.cumsum(L) - L, L)
    dd = np.repeat(lo, L) + (np.arange(L.sum()) - off)
    jj = np.repeat(j, L); gg = np.repeat(g, L); xx = np.repeat(x, L); aa = np.repeat(a, L)
    ACf, AO = M["ACf"], M["AO"]
    with np.errstate(invalid="ignore", divide="ignore"):
        ret = ACf[dd, jj] / ACf[dd - 1, jj] - 1.0
        ilk = dd == gg
        ret[ilk] = ACf[dd[ilk], jj[ilk]] / AO[dd[ilk], jj[ilk]] - 1.0
        cik = (dd == xx) & ~aa
        ret[cik] = AO[dd[cik], jj[cik]] / ACf[dd[cik] - 1, jj[cik]] - 1.0 - maliyet
    if not np.isfinite(ret).all():
        raise A7Hata(f"sepette sonlu olmayan getiri: {int((~np.isfinite(ret)).sum())}")
    s = np.bincount(dd - d0, weights=ret, minlength=n); c = np.bincount(dd - d0, minlength=n)
    return np.where(c > 0, s / np.maximum(c, 1), 0.0), c


def a7_fark_ist(parcalar: List[Tuple[str, np.ndarray, pd.DatetimeIndex]], B_: int = A7_B,
                seed: int = A7_TOHUM_B) -> Dict[str, Any]:
    """Günlük farklar; küme = pazar x ay; yıllık = x 252 (A10)."""
    def boot(f, kod):
        kid = pd.factorize(kod, sort=True)[0]
        W = B.b7_W(int(kid.max()) + 1, B_, seed)
        b = B.b7_boot(f, kid, W)
        return {"gun": int(len(f)), "yillik": b["ort"] * A7_YIL_GUN, "alt": b["alt"] * A7_YIL_GUN,
                "ust": b["ust"] * A7_YIL_GUN, "p_tek": b["p_tek"], "ay": int(kid.max()) + 1}
    out: Dict[str, Any] = {"pazar": {}}
    fs, ks = [], []
    for ad, f, td in parcalar:
        kod = np.array([f"{ad}-{y:04d}-{m:02d}" for y, m in zip(td.year, td.month)])
        out["pazar"][ad] = boot(f, kod)
        fs.append(f); ks.append(kod)
    out["birlesik"] = boot(np.concatenate(fs), np.concatenate(ks))
    out["ters_pazar"] = [ad for ad, v in out["pazar"].items() if v["ust"] < 0]
    return out


def a7_karar(ist: Dict[str, Any], c: Optional[bool]) -> Dict[str, Any]:
    """A11."""
    a = bool(ist["birlesik"]["alt"] > 0 and not ist["ters_pazar"])
    if a:
        etiket = "ADAY (İYİLEŞTİRİYOR VE KULLANILABİLİR)" if c else "İYİLEŞTİRİYOR AMA KULLANILABİLİR DEĞİL"
    elif ist["birlesik"]["ust"] < A7_TUTMADI_UST:
        etiket = "TUTMADI"
    else:
        etiket = "ÖLÇÜLEMEDİ"
    return {"a": a, "c": c, "etiket": etiket, "p_tek": ist["birlesik"]["p_tek"]}


# ------------------------------------------------------------------ PORTFÖY (A6, A12)
def a7_p2_gunluk(acc_i, acc_s, g, x, r, jj, ACf, AO, d0: int, d1: int, maliyet: float, yuva: int = A7_YUVA
                 ) -> np.ndarray:
    """Günlük portföy değeri d0 .. d1 (b7_p2_deger ile aynı mekanik)."""
    n = d1 - d0 + 1
    V = np.zeros(n)
    for s in range(yuva):
        sel = acc_i[acc_s == s]
        sel = sel[np.argsort(g[sel], kind="stable")]
        cap = 1.0 / yuva
        yol = np.empty(n)
        son = d0
        bitti = False
        for i in sel:
            gi, xi, ji = int(g[i]), int(x[i]), int(jj[i])
            if gi > d1:
                break
            yol[son - d0:gi - d0] = cap
            hi = min(xi - 1, d1)
            yol[gi - d0:hi - d0 + 1] = cap * ACf[gi:hi + 1, ji] / AO[gi, ji]
            if xi <= d1:
                cap = cap * (1.0 + r[i]) * (1.0 - maliyet)
                son = xi
            else:
                son = d1 + 1; bitti = True
                break
        if not bitti:
            yol[son - d0:] = cap
        V += yol
    return V


def a7_mdd(V: np.ndarray) -> float:
    tepe = np.maximum.accumulate(V)
    return float(np.max(1.0 - V / tepe))


def a7_portfoy(M: Dict[str, Any], tab: pd.DataFrame, d0: int, d1: int, sira: int, tohum: int,
               maliyet: float = A7_MALIYET, gunluk: bool = True) -> Dict[str, Any]:
    """10 yuvalı portföy (tab: dönem içi girişli geçerli işlemler). Toplam, yıllık, en büyük düşüş ortancaları."""
    tarih = M["tarih"]
    if len(tab) == 0:
        return {"toplam_ortanca": None, "yillik_ortanca": None, "mdd_ortanca": None, "toplamlar": []}
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); jj = tab["j"].to_numpy(np.int64)
    r = tab["r"].to_numpy(float)
    ys = a7_yil_son_satir(tarih[:d1 + 1])
    Yr = np.array([v for y, v in sorted(ys.items()) if v >= d0])
    yil = (tarih[d1] - tarih[d0]).days / 365.25
    top, mdd = [], []
    for q in range(sira):
        rng = np.random.default_rng(tohum + q)
        ai, as_ = B.b7_p2_sec(g, x, rng)
        V = B.b7_p2_deger(ai, as_, g, x, r, jj, Yr, M["ACf"], M["AO"], maliyet)
        top.append(V[-1] - 1.0)
        if gunluk:
            Vg = a7_p2_gunluk(ai, as_, g, x, r, jj, M["ACf"], M["AO"], d0, d1, maliyet)
            if abs(Vg[-1] - V[-1]) > 1e-9 * max(1.0, abs(V[-1])):
                raise A7Hata(f"günlük portföy yolu yıl sonu değeriyle tutmuyor ({Vg[-1]} / {V[-1]})")
            mdd.append(a7_mdd(np.r_[1.0, Vg]))
    t = float(np.median(top))
    return {"toplam_ortanca": t, "yillik_ortanca": float((1 + t) ** (1 / yil) - 1) if yil > 0 else None,
            "mdd_ortanca": float(np.median(mdd)) if mdd else None, "toplamlar": [float(v) for v in top]}


def a7_mutlak(tab: pd.DataFrame) -> Dict[str, Any]:
    r = tab["r"].to_numpy(float); s = tab["sure"].to_numpy(float)
    if len(r) == 0:
        return {"n": 0}
    return {"n": int(len(r)), "hisse": int(tab["j"].nunique()), "kazanan_payi": float(np.mean(r > 0)),
            "ortalama": float(r.mean()), "ortanca": float(np.median(r)), "en_kotu_5": float(np.percentile(r, 5)),
            "r_le_eksi20_payi": float(np.mean(r <= -0.20)), "r_ge_arti20_payi": float(np.mean(r >= 0.20)),
            "sure_ortanca": float(np.median(s)), "acik": int(tab["acik"].sum())}


def a7_donem(tab: pd.DataFrame, g0: int, g1: int) -> pd.DataFrame:
    g = tab["g"].to_numpy(np.int64)
    return tab[tab["gecerli"].to_numpy(bool) & (g >= g0) & (g <= g1)].reset_index(drop=True)


# ------------------------------------------------------------------ KÜÇÜK ADIMLAR
def a7_izler(M: Dict[str, Any], sakla: bool = False, ayarlar=None) -> Dict[int, Dict[str, Any]]:
    out = {}
    for i in (range(len(A7_IZGARA)) if ayarlar is None else ayarlar):
        t0 = time.time()
        out[i] = a7_iz(M, i, sakla)
        a7_log.info("%s iz %s: %d işlem (%.1f sn; tepe bellek %.2f GB)", M["ad"], a7_ad(i), len(out[i]["tab"]),
                    time.time() - t0, a7_bellek())
    return out


def a7_kapali_set(tab: pd.DataFrame, c: int) -> set:
    m = (~tab["acik"].to_numpy(bool)) & (tab["x"].to_numpy() <= c)
    return set(map(tuple, tab.loc[m, ["j", "t", "g", "x"]].to_numpy().tolist()))


# ------------------------------------------------------------------ VERİ
def a7_cmd_veri() -> Dict[str, Any]:
    a7_kapi()
    a7_dosya_log("veri")
    t0 = time.time()
    M = a7_abd()
    tv = M["tarih"]
    R: Dict[str, Any] = {"zaman": a7_simdi(), "surum": A7_SURUM,
                         "ABD": {"gun": len(tv), "sembol": len(M["sem"]), "ilk": str(tv[0].date()),
                                 "son": str(tv[-1].date()), "evren_ortancasi": int(np.median(M["ev"].sum(1))),
                                 "Hf_dolu": int(np.isfinite(M["Hf"]).sum()),
                                 "egitim_satir": [a7_satir_ilk(tv, A7_EGT_BAS), a7_satir_son(tv, A7_EGT_SON)],
                                 "sinama_satir": [a7_satir_ilk(tv, A7_SIN_BAS), a7_satir_son(tv, A7_SIN_SON)]}}
    del M
    gc.collect()
    R["AVR"] = a7_avr_kur()
    R["sure_sn"] = round(time.time() - t0, 1)
    R["tepe_bellek_gb"] = round(a7_bellek(), 2)
    a7_json_yaz(R, A7_VERI_JSON)
    return R


# ------------------------------------------------------------------ SENTETİK TEST (A18)
def a7_bant_ref(C: np.ndarray, gec: np.ndarray, w: int, k: float) -> Tuple[np.ndarray, np.ndarray]:
    T, N = C.shape
    A = np.full((T, N), np.nan); U = np.full((T, N), np.nan)
    for j in range(N):
        for s in range(w - 1, T):
            if gec[s - w + 1:s + 1, j].all():
                v = C[s - w + 1:s + 1, j]
                m = sum(v) / w
                sd = (sum((q - m) ** 2 for q in v) / w) ** 0.5
                A[s, j] = m - k * sd; U[s, j] = m + k * sd
    return A, U


def a7_sent_pazar(O, H, L, C, tarih, ev=None, k1=None) -> Dict[str, Any]:
    T, N = C.shape
    gec = np.ones((T, N), bool)
    P = {"ad": "sentetik", "tarih": tarih, "sem": [f"S{j}" for j in range(N)], "j": {}, "AO": O, "ACf": C,
         "gec": gec, "DV": np.full((T, N), 1e7)}
    IA._kimlik_ver(P)
    K = {"ev": np.ones((T, N), bool) if ev is None else ev,
         "k1": np.zeros((T, N), np.int8) if k1 is None else k1,
         "k2": np.zeros((T, N), np.int8), "k3": np.zeros((T, N), np.int8)}
    return a7_pazar("SENT", P, K, H, L)


def a7_sentetik() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    # (1) bant
    C = np.array([[9.0 if d % 2 == 0 else 11.0] for d in range(60)])
    g = np.ones_like(C, bool)
    ok = True
    for (w, k) in A7_IZGARA:
        A, U = B.b7_bant(C, g, w=w, kat=k)
        ok &= bool(np.isclose(A[59, 0], 10 - k, atol=1e-12) and np.isclose(U[59, 0], 10 + k, atol=1e-12)
                   and np.isnan(A[w - 2, 0]) and np.isfinite(A[w - 1, 0]))
    rng = np.random.default_rng(7)
    C2 = 20 * np.exp(np.cumsum(rng.normal(0, 0.02, (130, 3)), 0))
    g2 = rng.random((130, 3)) > 0.03
    fark = 0.0; desen = 0
    for (w, k) in A7_IZGARA:
        A, U = B.b7_bant(C2, g2, w=w, kat=k)
        Ar, Ur = a7_bant_ref(C2, g2, w, k)
        desen += int((np.isnan(A) != np.isnan(Ar)).sum() + (np.isnan(U) != np.isnan(Ur)).sum())
        mm = np.isfinite(Ar)
        fark = max(fark, float(np.abs(A[mm] - Ar[mm]).max(initial=0)), float(np.abs(U[mm] - Ur[mm]).max(initial=0)))
    R["1_bant"] = {"gecti": bool(ok and fark < 1e-9 and desen == 0), "en_buyuk_fark": fark, "nan_desen_fark": desen}

    # (2) seçim sızıntısı
    D = 1000; N = 1
    def iz_(rows):
        df = pd.DataFrame(rows, columns=["j", "t", "g", "x", "r"])
        df["acik"] = False; df["cikis_gecersiz"] = False; df["x3"] = False; df["gecerli"] = True
        return {"tab": df}
    a_ = [(0, x - 5, x - 4, x, 0.01) for x in (D - 10, D - 8, D - 6, D - 1)]
    b_ = [(0, x - 5, x - 4, x, 0.50) for x in (D - 9, D - 7, D - 3)] + [(0, D - 5, D - 4, D, 0.50)] \
        + [(0, D - 600, D - 599, D - 501, 0.50)]
    iz1 = {0: iz_(a_), 3: iz_(b_)}
    s1, v1, _ = a7_u3_sec(iz1, D, N)
    b2 = [(q[0], q[1], q[2], q[3], 9.0 if q[3] >= D else q[4]) for q in b_]
    s2, _, _ = a7_u3_sec({0: iz_(a_), 3: iz_(b2)}, D, N)
    b3 = b_ + [(0, D - 6, D - 5, D - 1, 0.50)]
    s3, _, _ = a7_u3_sec({0: iz_(a_), 3: iz_(b3)}, D, N)
    s4, v4, _ = a7_u3_sec({0: iz_(a_[:3])}, D, N)
    R["2_secim_sizinti"] = {"gecti": bool(s1[0] == 0 and s2[0] == 0 and s3[0] == 3 and v1[0] and s4[0] == A7_TABAN
                                          and not v4[0]),
                            "secimler": [int(s1[0]), int(s2[0]), int(s3[0]), int(s4[0])]}

    # (2b) U6 oturma ölçüsü: yalnız AYAR YILI [D-249, D] içinde kapanmış; 3 işlem; en yüksek <= 0 ise taban
    o0 = [(0, x - 5, x - 4, x, 0.02) for x in (D - 10, D - 5, D)]
    o3 = [(0, x - 5, x - 4, x, 0.05) for x in (D - 249, D - 100, D - 50)] + [(0, D - 255, D - 254, D - 250, 0.05),
                                                                            (0, D - 3, D - 2, D + 1, 0.05)]
    o7 = [(0, x - 5, x - 4, x, 0.90) for x in (D - 250, D - 260, D - 270)]
    u1, _, _ = a7_sec({0: iz_(o0), 3: iz_(o3), 7: iz_(o7)}, D, N, "U6")
    o3b = [q if q[3] != D + 1 else (q[0], q[1], q[2], q[3], 9.0) for q in o3]
    u2, _, _ = a7_sec({0: iz_(o0), 3: iz_(o3b), 7: iz_(o7)}, D, N, "U6")
    u3_, _, _ = a7_sec({0: iz_(o0), 3: iz_([q for q in o3 if q[3] != D - 249]), 7: iz_(o7)}, D, N, "U6")
    u4, v4b, _ = a7_sec({0: iz_([(q[0], q[1], q[2], q[3], -0.01) for q in o0])}, D, N, "U6")
    R["2b_u6_oturma"] = {"gecti": bool(u1[0] == 3 and u2[0] == 3 and u3_[0] == 0 and u4[0] == A7_TABAN and not v4b[0]),
                         "secimler": [int(u1[0]), int(u2[0]), int(u3_[0]), int(u4[0])]}

    # (3) yıl sınırı + (8b) grup değişince açık işlem eski ayarla
    tarih = pd.bdate_range("2015-12-15", periods=40)
    T = len(tarih)
    yb = int(np.nonzero(tarih.year == 2016)[0][0])
    Mx = {"gec": np.ones((T, 1), bool), "tarih": tarih}
    ad0 = pd.DataFrame({"j": [0, 0], "t": [yb - 4, yb + 3], "x": [yb + 6, yb + 12], "acik": [False, False],
                        "gg": [True, True]})
    ad1 = pd.DataFrame({"j": [0, 0, 0], "t": [yb - 2, yb + 2, yb + 7], "x": [yb + 1, yb + 5, yb + 20],
                        "acik": [False, False, False], "gg": [True, True, True]})
    am = a7_ayar_mat_yil(Mx | {"sem": ["S0"]}, {2016: np.array([1])})
    am[:, 0] = np.where(tarih.year.to_numpy()[np.r_[1:T, T - 1]] == 2016, 1, 0)
    tb = a7_durum(Mx, {0: ad0, 1: ad1}, am.astype(np.int8))
    bek = [(yb - 4, yb + 6, 0), (yb + 7, yb + 20, 1)]
    got = list(zip(tb["t"].tolist(), tb["x"].tolist(), tb["ayar"].tolist()))
    R["3_yil_siniri"] = {"gecti": got == bek, "islemler": got, "beklenen": bek}

    # (5) sepet elle
    AO = np.array([[10.0, 20.0], [10.0, 20.0], [11.0, 20.0], [12.0, 21.0], [12.5, 22.0], [13.0, 22.0]])
    AC = np.array([[10.0, 20.0], [10.5, 20.0], [11.5, 20.5], [12.0, 21.5], [12.6, 22.0], [13.0, 22.0]])
    Ms = {"ACf": AC, "AO": AO}
    tb5 = pd.DataFrame({"j": [0, 1], "g": [1, 2], "x": [4, 3], "acik": [False, False], "gecerli": [True, True]})
    sp, cnt = a7_sepet(Ms, tb5, 0, 5, 0, 5)
    bek5 = np.zeros(6)
    bek5[1] = 10.5 / 10.0 - 1
    bek5[2] = ((11.5 / 10.5 - 1) + (20.5 / 20.0 - 1)) / 2
    bek5[3] = ((12.0 / 11.5 - 1) + (21.0 / 20.5 - 1 - 0.002)) / 2
    bek5[4] = 12.5 / 12.0 - 1 - 0.002
    R["5_sepet"] = {"gecti": bool(np.allclose(sp, bek5, atol=1e-14) and cnt.tolist() == [0, 1, 2, 2, 1, 0]),
                    "fark": float(np.abs(sp - bek5).max())}

    # (6) günlük portföy yolu = b7_p2_deger
    rng = np.random.default_rng(11)
    T6, N6 = 600, 30
    tarih6 = pd.bdate_range("2014-01-02", periods=T6)
    C6 = 10 * np.exp(np.cumsum(rng.normal(0, 0.02, (T6, N6)), 0))
    O6 = C6 * np.exp(rng.normal(0, 0.005, (T6, N6)))
    n6 = 400
    g6 = rng.integers(1, T6 - 30, n6); x6 = g6 + rng.integers(1, 40, n6); x6 = np.minimum(x6, T6 - 1)
    j6 = rng.integers(0, N6, n6)
    tb6 = pd.DataFrame({"j": j6, "g": g6, "x": x6, "r": O6[x6, j6] / O6[g6, j6] - 1})
    M6 = {"tarih": tarih6, "ACf": C6, "AO": O6}
    p6 = a7_portfoy(M6, tb6, 0, T6 - 1, 3, 5)      # içeride günlük yol = yıl sonu değeri denetlenir
    R["6_portfoy_yolu"] = {"gecti": p6["mdd_ortanca"] is not None and len(p6["toplamlar"]) == 3}

    # (8a) grup önceki ay sonundan
    tarih8 = pd.bdate_range("2015-01-01", periods=70)
    T8 = len(tarih8)
    k1 = np.zeros((T8, 1), np.int8)
    me = int(np.nonzero(tarih8.month == 1)[0].max())       # Ocak'ın son satırı
    k1[me, 0] = 4                                          # yalnız ay sonu gününde değişir
    M8 = {"tarih": tarih8, "gec": np.ones((T8, 1), bool), "k1": k1}
    G8 = a7_grup(M8)
    m2 = int(np.nonzero(tarih8.month == 2)[0].max())
    # Ocak ilk aydır (önceki ay sonu yok -> grupsuz -1); Ocak'ın son gününde k1 = 4 olsa da o gün -1 kalır
    R["8_grup_onceki_ay"] = {"gecti": bool(G8[me, 0] == -1 and G8[me + 1, 0] == 4 and G8[m2, 0] == 4
                                           and G8[m2 + 1, 0] == 0 and (G8[:me + 1, 0] == -1).all()),
                             "ocak_son": int(G8[me, 0]), "subat_ilk": int(G8[me + 1, 0])}

    # (9) M15 elle (ek 4): geçerli gün dizisi; ALT = 10, ORTA = 12 (yarı genişlik 2); temaslar ve taşmalar elle
    R["9_m15_elle"] = a7_m15_sentetik()

    # (4), (7), (8c) rastgele yürüyüş paneli
    R["7_rastgele_yuruyus"] = a7_rastgele_panel()
    R["gecti"] = all(v.get("gecti", False) for v in R.values() if isinstance(v, dict))
    return R


def a7_m15_sentetik() -> Dict[str, Any]:
    """Elle kurulmuş seri: olaylar (gün: taşma) A {10: 0,5; 12: 1,0} (iki gün arası 1 temassız -> tek olay, derinlik 1,0);
    B {30: 0} (tam dokunuş); C {40: 0,25; 45: 0,75} (arada 4 temassız gün -> tek olay, 0,75); D {60: 0,1} ve E {66: 2,0}
    (arada 5 temassız gün -> ayrı olaylar); F {98: 3,0} (bitmemiş: d = 100'de son temas 98 > 95).
    d = 100: bitmiş A, B, C, D, E -> derinlikler 1,0; 0; 0,75; 0,1; 2,0 -> ortanca 0,75. F sayılmaz (sayılsaydı 0,875).
    d = 63: bitmiş A, B, C (D'nin son teması 60 > 58) -> 3 olay < 4 -> NaN. d = 66: A, B, C, D (60 <= 61) -> 4 olay,
    ortanca (0, 0,1, 0,75, 1,0) = 0,425 (E 66 > 61 bitmemiş). Pencere: d = 100 ve pencere 500 -> hepsi içeride;
    d = 540 (gün 41 .. 540): A, B ve C'nin 40. günü pencere dışı; C (45: 0,75), D, E, F -> ortanca (0,75; 0,1; 2,0; 3,0)
    = 1,375."""
    n = 600
    av = np.full(n, 10.0); ov = np.full(n, 12.0); lv = np.full(n, 10.5)
    taslar = {10: 0.5, 12: 1.0, 30: 0.0, 40: 0.25, 45: 0.75, 60: 0.1, 66: 2.0, 98: 3.0}
    for d, x in taslar.items():
        lv[d] = 10.0 - 2.0 * x
    lv[11] = 10.0 + 1e-9          # temassız (çok yakın ama üstte)
    dler = np.array([100, 63, 66, 540])
    m = a7_m15_hisse(lv, av, ov, dler)
    bek = [0.75, np.nan, 0.425, 1.375]
    ok = bool(np.isclose(m[0], 0.75) and np.isnan(m[1]) and np.isclose(m[2], 0.425) and np.isclose(m[3], 1.375))
    # yarı genişlik 0 olan gün temas sayılmaz; NaN ALT temas değil
    av2 = av.copy(); ov2 = ov.copy(); av2[30] = 12.0; ov2[30] = 12.0
    m2 = a7_m15_hisse(lv, av2, ov2, np.array([100]))
    ok2 = bool(np.isclose(m2[0], 0.875))           # B düşünce: 1,0; 0,75; 0,1; 2,0 -> 0,875
    # gelecek değişince geçmiş M15 değişmez
    lv3 = lv.copy(); lv3[101:] = 0.0
    m3 = a7_m15_hisse(lv3, av, ov, np.array([100]))
    return {"gecti": bool(ok and ok2 and np.isclose(m3[0], 0.75)), "m15": [None if np.isnan(v) else float(v) for v in m],
            "beklenen": [None if np.isnan(v) else v for v in bek], "yari_genislik_0": float(m2[0]),
            "gelecek_degisti": float(m3[0])}


def a7_rastgele_panel() -> Dict[str, Any]:
    S = B.b7_sent_panel()
    P = S["P"]
    K = IA.ia_kova(P, A7_DV_ESIK)
    M = a7_pazar("SENT", P, K, S["Hf"], S["Lf"])
    izler = a7_izler(M)
    N = len(M["sem"])
    taban = izler[A7_TABAN]["tab"]
    ad = {i: iz["aday"] for i, iz in izler.items()}
    # (4) bütün satırlarda taban -> karma makine = taban izi
    tum = a7_durum(M, ad, np.full(M["gec"].shape, A7_TABAN, np.int8))
    f4 = len(set(map(tuple, tum[["j", "t", "g", "x"]].to_numpy().tolist()))
             ^ set(map(tuple, taban[["j", "t", "g", "x"]].to_numpy().tolist())))
    f4 += int((tum["acik"].to_numpy() != taban["acik"].to_numpy()).sum()) if len(tum) == len(taban) else 1
    # (8c) beş grupta taban -> OG = taban
    G = a7_grup(M)
    og = a7_durum(M, ad, a7_ayar_mat_grup(G, [A7_TABAN] * 5))
    f8 = len(set(map(tuple, og[["j", "t", "g", "x"]].to_numpy().tolist()))
             ^ set(map(tuple, taban[["j", "t", "g", "x"]].to_numpy().tolist())))
    SK = a7_saygi_kaynak(M)
    G7 = a7_grup(M, SK["S"])
    sg = a7_durum(M, ad, a7_ayar_mat_grup(G7, [A7_TABAN] * 5))
    f8 += len(set(map(tuple, sg[["j", "t", "g", "x"]].to_numpy().tolist()))
              ^ set(map(tuple, taban[["j", "t", "g", "x"]].to_numpy().tolist())))
    s7_dolu = int((G7 >= 0).sum())
    # (7) hisseye özgü - taban sepet farkı
    ayy, vy = a7_u3_ayarlar(M, izler, 2014, 2017)
    hz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ayy)))
    tv = M["tarih"]
    d0 = a7_satir_ilk(tv, pd.Timestamp("2015-01-01")); d1 = len(tv) - 1
    sh, _ = a7_sepet(M, hz, d0, d1, d0, d1)
    st, _ = a7_sepet(M, taban, d0, d1, d0, d1)
    ist = a7_fark_ist([("SENT", sh - st, tv[d0:d1 + 1])], B_=2000)
    b = ist["birlesik"]
    secilen_dag = {a7_ad(int(k)): int(v) for k, v in zip(*np.unique(np.concatenate(list(ayy.values())),
                                                                       return_counts=True))}
    ay6, _ = a7_ayarlar(M, izler, 2013, 2017, "U6")
    h6 = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ay6)))
    s6, _ = a7_sepet(M, h6, d0, d1, d0, d1)
    b6 = a7_fark_ist([("SENT", s6 - st, tv[d0:d1 + 1])], B_=2000)["birlesik"]
    return {"gecti": bool(f4 == 0 and f8 == 0 and b["alt"] <= 0 <= b["ust"] and len(hz) > 100
                          and b6["alt"] <= 0 <= b6["ust"] and len(h6) > 100),
            "u6_islem": int(len(h6)), "u6_sepet_fark_yillik": b6["yillik"], "u6_alt": b6["alt"], "u6_ust": b6["ust"],
            "karma_taban_fark": f4, "og_sg_taban_fark": f8, "u7_gruplu_hucre": s7_dolu, "hisseye_ozgu_islem": int(len(hz)),
            "sepet_fark_yillik": b["yillik"], "alt": b["alt"], "ust": b["ust"], "secilen_dagilim": secilen_dag}


# ------------------------------------------------------------------ GERÇEK VERİ TESTİ
def a7_c1_esitlik(M: Dict[str, Any], iz: Dict[str, Any]) -> Dict[str, Any]:
    """(20; 2) izi = islem_ham_C1 (fark 0) ve islem_C1 ana tablosu = eşli GEÇERLİ işlemler (fark 0; r farkı)."""
    tab = iz["tab"]
    ham = pd.read_parquet(A7_ISLEM_C1_HAM)
    kol = ["j", "t", "g", "x", "acik", "cikis_gecersiz"]
    f_ham = len(set(map(tuple, tab[kol].to_numpy().tolist())) ^ set(map(tuple, ham[kol].to_numpy().tolist())))
    ana = pd.read_parquet(A7_ISLEM_C1, columns=["j", "t", "g", "x", "r"])
    es = np.load(A7_ES_C1)
    hs = ham[~ham["cikis_gecersiz"]].reset_index(drop=True)
    if len(es["n"]) != len(hs):
        raise A7Hata("es_C1 hizası tutmuyor")
    esli = set(map(tuple, hs.loc[es["n"] > 0, ["j", "t", "g", "x"]].to_numpy().tolist()))
    gec = tab[tab["gecerli"]]
    benim = set(map(tuple, gec[["j", "t", "g", "x"]].to_numpy().tolist())) & esli
    onlar = set(map(tuple, ana[["j", "t", "g", "x"]].to_numpy().tolist()))
    f_ana = len(benim ^ onlar)
    mg = gec.merge(ana, on=["j", "t", "g", "x"], suffixes=("", "_c1"))
    r_fark = int((~np.isclose(mg["r"].to_numpy(), mg["r_c1"].to_numpy(), rtol=0, atol=1e-12)).sum())
    return {"gecti": bool(f_ham == 0 and f_ana == 0 and r_fark == 0 and len(mg) == len(ana)),
            "islem_ham_C1_fark": f_ham, "islem_C1_fark": f_ana, "r_esitsiz": r_fark,
            "iz_islem": int(len(tab)), "islem_C1_satir": int(len(ana)), "gecerli": int(tab["gecerli"].sum())}


def a7_kesme(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    tv = M["tarih"]
    N = len(M["sem"])
    ad_full = {i: iz["aday"] for i, iz in izler.items()}
    ys_full = a7_yil_son_satir(tv)
    ayy_f, _ = a7_u3_ayarlar(M, izler, *A7_ABD_KARAR_YIL)
    hz_f = a7_durum(M, ad_full, a7_ayar_mat_yil(M, ayy_f))
    ay6_f, _ = a7_ayarlar(M, izler, *A7_ABD_KARAR_YIL_U6, "U6")
    h6_f = a7_durum(M, ad_full, a7_ayar_mat_yil(M, ay6_f))
    G_f = a7_grup(M)
    esl = [A7_IZGARA.index(e) for e in A7_KESME_ESLEME]
    og_f = a7_durum(M, ad_full, a7_ayar_mat_grup(G_f, esl))
    SK_f = a7_saygi_kaynak(M)
    G7_f = a7_grup(M, SK_f["S"])
    esl7 = esl[::-1]
    sg_f = a7_durum(M, ad_full, a7_ayar_mat_grup(G7_f, esl7))
    R: Dict[str, Any] = {"gecti": True}
    for kes in A7_KESIMLER:
        t0 = time.time()
        c = a7_satir_son(tv, pd.Timestamp(kes))
        Mk = a7_kesik(M, c)
        izk = a7_izler(Mk)
        r: Dict[str, Any] = {"kesim_satiri": c}
        r["iz_fark"] = int(sum(len(a7_kapali_set(izler[i]["tab"], c) ^ a7_kapali_set(izk[i]["tab"], c))
                               for i in izler))
        r["kapanmis_iz_islem"] = int(sum(len(a7_kapali_set(izler[i]["tab"], c)) for i in izler))
        sf = 0; ks = 0
        for y, D in ys_full.items():
            if D <= c and A7_ABD_KARAR_YIL[0] <= y <= A7_ABD_KARAR_YIL[1]:
                s1, _, _ = a7_u3_sec(izler, D, N); s2, _, _ = a7_u3_sec(izk, D, N)
                sf += int((s1 != s2).sum()); ks += 1
        r["u3_secim_fark"] = sf; r["u3_karar_gunu"] = ks
        sf6 = 0; ks6 = 0
        for y, D in ys_full.items():
            if D <= c and A7_ABD_KARAR_YIL_U6[0] <= y <= A7_ABD_KARAR_YIL_U6[1]:
                s1, _, _ = a7_sec(izler, D, N, "U6"); s2, _, _ = a7_sec(izk, D, N, "U6")
                sf6 += int((s1 != s2).sum()); ks6 += 1
        r["u6_secim_fark"] = sf6; r["u6_karar_gunu"] = ks6
        ayy_k, _ = a7_u3_ayarlar(Mk, izk, *A7_ABD_KARAR_YIL)
        adk = {i: iz["aday"] for i, iz in izk.items()}
        hz_k = a7_durum(Mk, adk, a7_ayar_mat_yil(Mk, ayy_k))
        r["u3_islem_fark"] = len(a7_kapali_set(hz_f, c) ^ a7_kapali_set(hz_k, c))
        ay6_k, _ = a7_ayarlar(Mk, izk, *A7_ABD_KARAR_YIL_U6, "U6")
        h6_k = a7_durum(Mk, adk, a7_ayar_mat_yil(Mk, ay6_k))
        r["u6_islem_fark"] = len(a7_kapali_set(h6_f, c) ^ a7_kapali_set(h6_k, c))
        G_k = a7_grup(Mk)
        r["u5_grup_fark"] = int((G_k != G_f[:c + 1]).sum())
        og_k = a7_durum(Mk, adk, a7_ayar_mat_grup(G_k, esl))
        r["u5_og_islem_fark"] = len(a7_kapali_set(og_f, c) ^ a7_kapali_set(og_k, c))
        r["u5_og_kapanmis"] = len(a7_kapali_set(og_f, c))
        SK_k = a7_saygi_kaynak(Mk)
        mq = SK_f["me"] <= c
        if not np.array_equal(SK_f["me"][mq], SK_k["me"]):
            r["m15_ay_sonu_uyumsuz"] = True
            r["m15_fark"] = int(10 ** 9)
        else:
            Xf = SK_f["X"][mq]; Xk = SK_k["X"]
            r["m15_fark"] = int((np.isnan(Xf) != np.isnan(Xk)).sum()
                                + (np.abs(np.nan_to_num(Xf) - np.nan_to_num(Xk)) > 1e-12).sum())
            r["m15_dolu"] = int(np.isfinite(Xk).sum())
        G7_k = a7_grup(Mk, SK_k["S"])
        r["u7_grup_fark"] = int((G7_k != G7_f[:c + 1]).sum())
        sg_k = a7_durum(Mk, adk, a7_ayar_mat_grup(G7_k, esl7))
        r["u7_sg_islem_fark"] = len(a7_kapali_set(sg_f, c) ^ a7_kapali_set(sg_k, c))
        r["u7_sg_kapanmis"] = len(a7_kapali_set(sg_f, c))
        del SK_k, G7_k, sg_k
        top = r["iz_fark"] + r["u3_secim_fark"] + r["u3_islem_fark"] + r["u5_grup_fark"] + r["u5_og_islem_fark"] \
            + r["u6_secim_fark"] + r["u6_islem_fark"] + r["m15_fark"] + r["u7_grup_fark"] + r["u7_sg_islem_fark"]
        r["toplam_fark"] = int(top); r["sure_sn"] = round(time.time() - t0, 1)
        R[kes] = r
        R["gecti"] &= top == 0
        a7_bellek_birak(Mk)
        del Mk, izk, adk, hz_k, og_k, G_k
        gc.collect()
        a7_log.info("kesim %s: fark %d (%.0f sn; tepe bellek %.2f GB)", kes, top, r["sure_sn"], a7_bellek())
    return R


def a7_cmd_test() -> Dict[str, Any]:
    a7_kapi()
    a7_dosya_log("test")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": a7_simdi(), "surum": A7_SURUM}
    R["sentetik"] = a7_sentetik()
    a7_log.info("sentetik: %s", R["sentetik"]["gecti"])
    M = a7_abd()
    izler = a7_izler(M)
    R["c1_esitlik"] = a7_c1_esitlik(M, izler[A7_TABAN])
    a7_log.info("(20; 2) = islem_C1: %s", R["c1_esitlik"])
    ad = {i: iz["aday"] for i, iz in izler.items()}
    tum = a7_durum(M, ad, np.full(M["gec"].shape, A7_TABAN, np.int8))
    tb = izler[A7_TABAN]["tab"]
    kol = ["j", "t", "g", "x", "acik", "cikis_gecersiz"]
    fk = len(set(map(tuple, tum[kol].to_numpy().tolist())) ^ set(map(tuple, tb[kol].to_numpy().tolist())))
    R["karma_taban_gercek"] = {"gecti": fk == 0, "fark": fk}
    R["iz_sayim"] = {a7_ad(i): {"islem": int(len(iz["tab"])), "gecerli": int(iz["tab"]["gecerli"].sum()),
                                "ham_sinyal": iz["say"]["ham_sinyal"]} for i, iz in izler.items()}
    R["kesme"] = a7_kesme(M, izler)
    R["gecti"] = bool(R["sentetik"]["gecti"] and R["c1_esitlik"]["gecti"] and R["karma_taban_gercek"]["gecti"]
                      and R["kesme"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    R["tepe_bellek_gb"] = round(a7_bellek(), 2)
    a7_json_yaz(R, A7_TEST_JSON)
    return R


# ------------------------------------------------------------------ EĞİT (AŞAMA 1; yalnız ABD EĞİTİM)
def a7_tablo_satir(M, tab_d: pd.DataFrame, d0: int, d1: int, sira: int, tohum: int) -> Dict[str, Any]:
    s = a7_mutlak(tab_d)
    p = a7_portfoy(M, tab_d, d0, d1, sira, tohum)
    s.update({"portfoy_toplam_ortanca": p["toplam_ortanca"], "portfoy_yillik_ortanca": p["yillik_ortanca"],
              "portfoy_mdd_ortanca": p["mdd_ortanca"]})
    return s


def a7_u6_blok(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], ad: Dict[int, pd.DataFrame],
               st_tab: pd.DataFrame, k0: int, k1: int, g0: int, g1: int, d0: int, d1: int, u3_bas: int,
               sp_u3: Optional[np.ndarray], kal_yillar: List[int], tohum: int, seri: Dict[str, Any]
               ) -> Dict[str, Any]:
    """U6 (A21-A23): bir yıllık ayar kuralı, sepet farkı, rastgele ayar, kalıcılık, bilgi (i) - (iii).
    seri'ye 'U6' (bir yıllık - taban, d0 .. d1), 'U6_cekim', 'U6_i', 'U6_ii', 'U6_iii' eklenir."""
    tv = M["tarih"]; N = len(M["sem"])
    out: Dict[str, Any] = {"gunler": [str(tv[d0].date()), str(tv[d1].date())]}
    ay6, vy6 = a7_ayarlar(M, izler, k0, k1, "U6")
    h6 = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ay6)))
    sp6, _ = a7_sepet(M, h6, g0, g1, d0, d1)
    spt, _ = a7_sepet(M, st_tab, g0, g1, d0, d1)
    seri["U6"] = sp6 - spt
    seri["U6_tab"] = h6; seri["U6_ayar"] = ay6
    out["sepet_fark"] = a7_fark_ist([(M["ad"], seri["U6"], tv[d0:d1 + 1])])
    out["sepet_yillik_bir_yillik"] = float(sp6.mean() * A7_YIL_GUN)
    out["sepet_yillik_taban"] = float(spt.mean() * A7_YIL_GUN)
    out["mutlak_bir_yillik"] = a7_mutlak(a7_donem(h6, g0, g1))
    yv = tv[d0:d1 + 1].year
    out["yil_sepet_fark_yillik"] = {str(y): float(seri["U6"][yv == y].mean() * A7_YIL_GUN) for y in sorted(set(yv))}
    out["secim_dagilimi"] = {str(y): {a7_ad(int(k)): int(v) for k, v in zip(*np.unique(a[vy6[y]], return_counts=True))}
                             for y, a in ay6.items()}
    out["veriyle_secilen_hisse"] = {str(y): int(v.sum()) for y, v in vy6.items()}
    cek = []
    for q in range(A7_CEKIM):
        rng = np.random.default_rng(tohum + q)
        ry = {y: rng.integers(0, len(A7_IZGARA), N).astype(np.int8) for y in sorted(ay6)}
        rz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ry)))
        cek.append(float(a7_sepet(M, rz, g0, g1, d0, d1)[0].mean() * A7_YIL_GUN))
    seri["U6_cekim"] = cek
    cek = np.array(cek)
    out["rastgele_ayar"] = {"cekim": len(cek), "yuzdelik": float(np.mean(cek < out["sepet_yillik_bir_yillik"])),
                            "cekim_ortanca": float(np.median(cek)), "cekim_p10": float(np.percentile(cek, 10)),
                            "cekim_p90": float(np.percentile(cek, 90))}
    out["rastgele_ayar"]["gecti_90"] = bool(out["rastgele_ayar"]["yuzdelik"] >= 0.90)
    out["kalicilik"] = a7_u6_kalicilik(M, izler, kal_yillar)
    # (i) 500 günlük ayar dönemi
    ay5, _ = a7_ayarlar(M, izler, k0, k1, "U6_500")
    h5 = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ay5)))
    seri["U6_i"] = a7_sepet(M, h5, g0, g1, d0, d1)[0] - spt
    out["bilgi_i_500gun"] = a7_fark_ist([(M["ad"], seri["U6_i"], tv[d0:d1 + 1])])
    # (ii) yıllık genel ayar
    gy = a7_yillik_genel(M, izler, k0, k1)
    hg = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, {y: np.full(N, v, np.int8) for y, v in gy.items()})))
    seri["U6_ii"] = a7_sepet(M, hg, g0, g1, d0, d1)[0] - spt
    out["bilgi_ii_yillik_genel"] = a7_fark_ist([(M["ad"], seri["U6_ii"], tv[d0:d1 + 1])])
    out["bilgi_ii_secilen"] = {str(y): a7_ad(v) for y, v in gy.items()}
    # (iii) bir yıllık - U3 (U3'ün başladığı günden)
    if sp_u3 is not None:
        s6b = a7_sepet(M, h6, u3_bas, g1, u3_bas, d1)[0]
        seri["U6_iii"] = s6b - sp_u3
        out["bilgi_iii_eksi_U3"] = a7_fark_ist([(M["ad"], seri["U6_iii"], tv[u3_bas:d1 + 1])])
    return out


def a7_grup_egit(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], G: np.ndarray, g0: int, g1: int, d0: int,
                 d1: int, onek: str, min_n: int) -> Dict[str, Any]:
    """U5 / U7 eğitim seçimi (A15, A25): grup başına 16 ayar tablosu (sinyal günü t'de hissesi o grupta olan GEÇERLİ
    eğitim işlemleri; 10 yuva, maliyetli, 50 sıra); A*_g = en yüksek portföy toplam ortancası (eşitlikte ESİT SIRASI);
    grupta işlemi min_n'den az olan ayar aday değil; aday yoksa taban."""
    from scipy.stats import spearmanr
    tg: Dict[str, Any] = {}
    secim = []
    for g in range(A7_GRUP):
        satir = {}
        aday_deger = {}
        for i, iz in izler.items():
            td = a7_donem(iz["tab"], g0, g1)
            td = td[G[td["t"].to_numpy(), td["j"].to_numpy()] == g].reset_index(drop=True)
            s = a7_tablo_satir(M, td, d0, d1, A7_SIRA_EGT, A7_TOHUM_P2 + 1000 * (g + 1))
            s["aday"] = bool(s["n"] >= min_n)
            satir[a7_ad(i)] = s
            if s["aday"]:
                aday_deger[i] = s["portfoy_toplam_ortanca"]
        ag = a7_en_iyi(aday_deger)
        if ag is None:
            ag = A7_TABAN
        secim.append(ag)
        tg[f"{onek}{g + 1}"] = {"tablo": satir, "A_yildiz_g": a7_ad(ag), "A_yildiz_g_i": ag,
                                "aday_olmayan": [a7_ad(i) for i in izler if not satir[a7_ad(i)]["aday"]]}
        a7_log.info("%s%d: A* = %s", onek, g + 1, a7_ad(ag))
    grupsuz = {}
    for i, iz in izler.items():
        td = a7_donem(iz["tab"], g0, g1)
        grupsuz[a7_ad(i)] = int((G[td["t"].to_numpy(), td["j"].to_numpy()] < 0).sum())
    wsira = [A7_IZGARA[i][0] for i in secim]; ksira = [A7_IZGARA[i][1] for i in secim]
    return {"gruplar": tg, "A_yildiz_g": [a7_ad(i) for i in secim], "A_yildiz_g_i": secim,
            "hepsi_taban": all(i == A7_TABAN for i in secim), "grupsuz_egitim_islem": grupsuz,
            "spearman_grup_pencere": float(spearmanr(range(5), wsira).statistic) if len(set(wsira)) > 1 else None,
            "spearman_grup_kat": float(spearmanr(range(5), ksira).statistic) if len(set(ksira)) > 1 else None}


def a7_eldiven(M: Dict[str, Any], sg: pd.DataFrame, st_tab: pd.DataFrame, g0: int, g1: int, d0: int, d1: int,
               sira: int, tohum: int, taban_satir: Dict[str, Any]) -> Dict[str, Any]:
    """ELDİVEN SORUSU (bilgi; ek 4): SG ile taban arasında r <= -%20 payı ve en büyük portföy düşüşü (ortanca) farkı;
    aynı sıra sayısı ve tohumla."""
    s = a7_tablo_satir(M, a7_donem(sg, g0, g1), d0, d1, sira, tohum)
    t = taban_satir
    return {"SG": s, "taban": t,
            "r_le_eksi20_farki_SG_eksi_taban": (s.get("r_le_eksi20_payi", np.nan) - t.get("r_le_eksi20_payi", np.nan))
            if s.get("n") and t.get("n") else None,
            "portfoy_mdd_farki_SG_eksi_taban": (s["portfoy_mdd_ortanca"] - t["portfoy_mdd_ortanca"])
            if s.get("portfoy_mdd_ortanca") is not None and t.get("portfoy_mdd_ortanca") is not None else None}


def a7_grup_en_iyi_sira(tablo_g: Dict[str, Any], onek: str, min_n: int) -> Dict[str, Any]:
    """Bilgi: bir dönemin 5 x 16 tablosunda her grubun en iyi ayarı (aynı seçim kuralı) ve bant katı / pencere
    grup sırasıyla artıyor mu (sıra korelasyonu)."""
    from scipy.stats import spearmanr
    en = []
    for g in range(A7_GRUP):
        sat = tablo_g[f"{onek}{g + 1}"]["tablo"]
        dg = {i: sat[a7_ad(i)]["portfoy_toplam_ortanca"] for i in range(len(A7_IZGARA))
              if sat[a7_ad(i)].get("n", 0) >= min_n and sat[a7_ad(i)].get("portfoy_toplam_ortanca") is not None}
        b = a7_en_iyi(dg)
        en.append(A7_TABAN if b is None else b)
    ks = [A7_IZGARA[i][1] for i in en]; ws = [A7_IZGARA[i][0] for i in en]
    return {"en_iyi": [a7_ad(i) for i in en],
            "spearman_kat": float(spearmanr(range(5), ks).statistic) if len(set(ks)) > 1 else None,
            "spearman_pencere": float(spearmanr(range(5), ws).statistic) if len(set(ws)) > 1 else None}


def a7_cmd_egit() -> Dict[str, Any]:
    a7_kapi()
    a7_dosya_log("egit")
    if not os.path.exists(A7_TEST_JSON) or not a7_joku(A7_TEST_JSON).get("gecti"):
        raise A7Hata("test geçmemiş")
    t0 = time.time()
    M = a7_abd()
    tv = M["tarih"]
    N = len(M["sem"])
    g0 = a7_satir_ilk(tv, A7_EGT_BAS); g1 = a7_satir_son(tv, A7_EGT_SON)
    d0, d1 = g0, g1
    izler = a7_izler(M)
    ad = {i: iz["aday"] for i, iz in izler.items()}
    R: Dict[str, Any] = {"zaman": a7_simdi(), "surum": A7_SURUM, "egitim_giris": [str(tv[g0].date()), str(tv[g1].date())],
                         "portfoy_sira": A7_SIRA_EGT, "maliyet": A7_MALIYET}
    # ---- U1
    tablo = {}
    cikis_sonra = {}
    for i, iz in izler.items():
        td = a7_donem(iz["tab"], g0, g1)
        tablo[a7_ad(i)] = a7_tablo_satir(M, td, d0, d1, A7_SIRA_EGT, A7_TOHUM_P2)
        xd = tv[td["x"].to_numpy()]
        cikis_sonra[a7_ad(i)] = {"cikis_2020": int(((xd > A7_EGT_SON) & (xd < A7_SIN_BAS)).sum()),
                                 "cikis_2021_ve_sonra": int((xd >= A7_SIN_BAS).sum())}
        a7_log.info("U1 %s: %s", a7_ad(i), {k: tablo[a7_ad(i)][k] for k in ("n", "portfoy_toplam_ortanca")})
    astar = a7_en_iyi({i: tablo[a7_ad(i)]["portfoy_toplam_ortanca"] for i in izler})
    R["U1"] = {"tablo": tablo, "egitim_islem_cikis_sonra": cikis_sonra, "A_yildiz": a7_ad(astar),
               "A_yildiz_i": astar, "A_yildiz_taban_mi": astar == A7_TABAN,
               "sira": [a7_ad(i) for i in sorted(izler, key=lambda i: (-tablo[a7_ad(i)]["portfoy_toplam_ortanca"],
                                                                         A7_ESIT_SIRA.index(i)))]}
    # ---- U5 (oynaklık grubu) ve U7 (saygı grubu; ek 4): AYNI yapı (A15, A25)
    G = a7_grup(M)
    R["U5"] = a7_grup_egit(M, izler, G, g0, g1, d0, d1, "G", A7_U5_MIN)
    secim5 = R["U5"]["A_yildiz_g_i"]
    SK = a7_saygi_kaynak(M)
    G7 = a7_grup(M, SK["S"])
    U7 = a7_grup_egit(M, izler, G7, g0, g1, d0, d1, "S", A7_U7_MIN)
    secim7 = U7["A_yildiz_g_i"]
    R["U7"] = {("A_yildiz_s" if k == "A_yildiz_g" else "A_yildiz_s_i" if k == "A_yildiz_g_i" else k): v
               for k, v in U7.items()}
    R["U7"]["m15_ozet_egitim"] = a7_m15_ozet(SK, tv, d0, d1)
    R["U7"]["m15_kalicilik_egitim"] = a7_m15_kalicilik(SK, tv, list(range(2014, 2019)))
    # ---- sepet farkı serileri (eğitim; plasebo için) + bilgi
    st_tab = izler[A7_TABAN]["tab"]
    sp_t, _ = a7_sepet(M, st_tab, g0, g1, d0, d1)
    seri: Dict[str, Any] = {}
    sp_a, _ = a7_sepet(M, izler[astar]["tab"], g0, g1, d0, d1)
    seri["U1"] = sp_a - sp_t
    og = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_grup(G, secim5)))
    sp_og, _ = a7_sepet(M, og, g0, g1, d0, d1)
    seri["U5"] = sp_og - sp_t
    R["U1"]["egitim_sepet_fark"] = a7_fark_ist([("ABD", seri["U1"], tv[d0:d1 + 1])]) if astar != A7_TABAN else None
    R["U5"]["egitim_sepet_fark"] = a7_fark_ist([("ABD", seri["U5"], tv[d0:d1 + 1])]) \
        if not R["U5"]["hepsi_taban"] else None
    R["U5"]["og_egitim_mutlak"] = a7_mutlak(a7_donem(og, g0, g1))
    sg = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_grup(G7, secim7)))
    sp_sg, _ = a7_sepet(M, sg, g0, g1, d0, d1)
    seri["U7"] = sp_sg - sp_t
    R["U7"]["egitim_sepet_fark"] = a7_fark_ist([("ABD", seri["U7"], tv[d0:d1 + 1])]) \
        if not R["U7"]["hepsi_taban"] else None
    R["U7"]["eldiven_egitim"] = a7_eldiven(M, sg, st_tab, g0, g1, d0, d1, A7_SIRA_EGT, A7_TOHUM_P2,
                                           tablo[a7_ad(A7_TABAN)])
    # ---- U3 bilgi yılları 2016-19 (karar günleri 2015 .. 2018 sonu)
    ayy, vy = a7_u3_ayarlar(M, izler, 2015, 2018)
    hz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ayy)))
    b0 = a7_satir_ilk(tv, A7_U3_BILGI_BAS)
    sp_h, _ = a7_sepet(M, hz, b0, g1, b0, g1)
    sp_t3, _ = a7_sepet(M, st_tab, b0, g1, b0, g1)
    seri["U3"] = sp_h - sp_t3
    u3: Dict[str, Any] = {"bilgi_gunler": [str(tv[b0].date()), str(tv[g1].date())]}
    u3["sepet_fark"] = a7_fark_ist([("ABD", seri["U3"], tv[b0:g1 + 1])])
    u3["sepet_yillik_hisseye_ozgu"] = float(sp_h.mean() * A7_YIL_GUN)
    u3["sepet_yillik_taban"] = float(sp_t3.mean() * A7_YIL_GUN)
    yil_fark = {}
    for y in (2016, 2017, 2018, 2019):
        m = tv[b0:g1 + 1].year == y
        yil_fark[str(y)] = float(seri["U3"][m].mean() * A7_YIL_GUN)
    u3["yil_sepet_fark_yillik"] = yil_fark
    u3["secim_dagilimi"] = {str(y): {a7_ad(int(k)): int(v) for k, v in zip(*np.unique(a[vy[y]], return_counts=True))}
                            for y, a in ayy.items()}
    u3["veriyle_secilen_hisse"] = {str(y): int(v.sum()) for y, v in vy.items()}
    u3["mutlak_hisseye_ozgu"] = a7_mutlak(a7_donem(hz, b0, g1))
    u3["mutlak_taban"] = a7_mutlak(a7_donem(st_tab, b0, g1))
    # rastgele ayar plasebosu (bilgi yılları)
    rastgele = []
    yillar_k = sorted(ayy)
    for q in range(A7_CEKIM):
        rng = np.random.default_rng(A7_TOHUM_RAYAR + q)
        ry = {y: rng.integers(0, len(A7_IZGARA), N).astype(np.int8) for y in yillar_k}
        rz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ry)))
        sp_r, _ = a7_sepet(M, rz, b0, g1, b0, g1)
        rastgele.append(float(sp_r.mean() * A7_YIL_GUN))
    rastgele = np.array(rastgele)
    u3["rastgele_ayar"] = {"cekim": A7_CEKIM, "yuzdelik": float(np.mean(rastgele < u3["sepet_yillik_hisseye_ozgu"])),
                           "cekim_ortanca": float(np.median(rastgele)), "cekim_p10": float(np.percentile(rastgele, 10)),
                           "cekim_p90": float(np.percentile(rastgele, 90))}
    u3["rastgele_ayar"]["gecti_90"] = bool(u3["rastgele_ayar"]["yuzdelik"] >= 0.90)
    u3["kalicilik"] = a7_kalicilik(izler, ayy, vy, tv, [2016, 2017, 2018, 2019], N)
    R["U3_bilgi"] = u3
    # ---- U6 bilgi yılları 2015-19 (karar günleri 2014 .. 2018 sonu)
    c0 = a7_satir_ilk(tv, A7_U6_BILGI_BAS)
    R["U6_bilgi"] = a7_u6_blok(M, izler, ad, st_tab, 2014, 2018, c0, g1, c0, g1, b0, sp_h,
                               list(range(2014, 2020)), A7_TOHUM_RAYAR + 20_000, seri)
    np.savez(A7_SERI_NPZ, U1=seri["U1"], U5=seri["U5"], U3=seri["U3"], U6=seri["U6"], U7=seri["U7"],
             gun_U1=np.array([str(x.date()) for x in tv[d0:d1 + 1]]),
             gun_U3=np.array([str(x.date()) for x in tv[b0:g1 + 1]]),
             gun_U6=np.array([str(x.date()) for x in tv[c0:g1 + 1]]))
    R["sure_sn"] = round(time.time() - t0, 1)
    R["tepe_bellek_gb"] = round(a7_bellek(), 2)
    a7_json_yaz(R, A7_EGIT_JSON)
    return R


# ------------------------------------------------------------------ PLASEBO (A17)
def a7_isaret_cevir(f: np.ndarray, gun: pd.DatetimeIndex, tekrar: int, seed: int) -> Dict[str, Any]:
    ay = pd.factorize(gun.year * 12 + gun.month, sort=True)[0]
    K = int(ay.max()) + 1
    s = np.bincount(ay, weights=f, minlength=K); c = np.bincount(ay, minlength=K).astype(float)
    W = B.b7_W(K, A7_B, seed)
    Wc = W @ c
    rng = np.random.default_rng(seed + 1)
    eps = rng.choice(np.array([-1.0, 1.0]), size=(K, tekrar))
    alt = np.empty(tekrar)
    for c0 in range(0, tekrar, 200):
        c1 = min(tekrar, c0 + 200)
        b = (W @ (s[:, None] * eps[:, c0:c1])) / Wc[:, None]
        alt[c0:c1] = np.percentile(b, 2.5, axis=0)
    gom = A7_PL_GOM / A7_YIL_GUN
    return {"ay": K, "tekrar": tekrar, "a_evet_payi": float(np.mean(alt > 0)),
            "yakalama_payi_arti2": float(np.mean(alt + gom > 0)), "temiz": bool(np.mean(alt > 0) <= A7_PL_PAY)}


def a7_cmd_plasebo() -> Dict[str, Any]:
    a7_kapi()
    a7_dosya_log("plasebo")
    if not os.path.exists(A7_EGIT_JSON):
        raise A7Hata("önce egit")
    E = a7_joku(A7_EGIT_JSON)
    z = np.load(A7_SERI_NPZ)
    R: Dict[str, Any] = {"zaman": a7_simdi(), "surum": A7_SURUM, "B": A7_B, "tekrar": A7_PL_TEKRAR,
                         "gom_yillik": A7_PL_GOM}
    g1 = pd.DatetimeIndex(pd.to_datetime(z["gun_U1"])); g3 = pd.DatetimeIndex(pd.to_datetime(z["gun_U3"]))
    for ad, f, gun, sifir in (("U1", z["U1"], g1, E["U1"]["A_yildiz_taban_mi"]), ("U3", z["U3"], g3, False),
                              ("U5", z["U5"], g1, E["U5"]["hepsi_taban"]),
                              ("U7", z["U7"], g1, E["U7"]["hepsi_taban"]),
                              ("U6", z["U6"], pd.DatetimeIndex(pd.to_datetime(z["gun_U6"])), False)):
        if sifir or not np.any(f != 0):
            R[ad] = {"durum": "UYGULANMAZ (seri sıfır: seçilen ayar taban)"}
            continue
        R[ad] = a7_isaret_cevir(f, gun, A7_PL_TEKRAR, A7_TOHUM_PL + {"U1": 0, "U3": 10, "U5": 20, "U6": 40, "U7": 50}[ad])
        a7_log.info("plasebo %s: %s", ad, R[ad])
    # seri sabit yapıda: sıfır seriyle kalibrasyon da (kuralın kendisi)
    rng = np.random.default_rng(A7_TOHUM_PL + 99)
    R["beyaz_gurultu_kontrol"] = a7_isaret_cevir(rng.normal(0, 0.003, len(g1)), g1, A7_PL_TEKRAR, A7_TOHUM_PL + 30)
    R["sure_sn"] = 0
    a7_json_yaz(R, A7_PL_JSON)
    return R


# ------------------------------------------------------------------ MÜHÜR
def a7_cmd_muhur() -> Dict[str, Any]:
    a7_kapi()
    for y in (A7_TEST_JSON, A7_EGIT_JSON, A7_PL_JSON):
        if not os.path.exists(y):
            raise A7Hata(f"mühür için eksik: {y}")
    T_ = a7_joku(A7_TEST_JSON)
    if not T_.get("gecti"):
        raise A7Hata("test geçmemiş")
    E = a7_joku(A7_EGIT_JSON); PL = a7_joku(A7_PL_JSON)
    try:
        head = subprocess.run(["git", "-C", A7_REPO, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        head = None
    M = {"surum": A7_SURUM, "zaman": a7_simdi(), "on_kayit": "05b2d8c", "ek": "28ca20b", "ek3": "f84ae3c", "ek4": "267b421",
         "git_head": head,
         "sha256": {"iz_ara7_ayar.py": a7_sha(os.path.abspath(__file__)), "test_iz_ara7_ayar.py": a7_sha(A7_TEST_DOSYA),
                    "IZ_ARA7_AYAR_KONTROL.md": a7_sha(A7_KONTROL), "is_tanimi": a7_sha(A7_IS_TANIMI),
                    "ek": a7_sha(A7_EK), "ek3": a7_sha(A7_EK3), "ek4": a7_sha(A7_EK4)},
         "sabitler": {"izgara": [list(x) for x in A7_IZGARA], "taban": a7_ad(A7_TABAN), "esit_sira": [a7_ad(i) for i in A7_ESIT_SIRA],
                      "egitim": [str(A7_EGT_BAS.date()), str(A7_EGT_SON.date())],
                      "sinama_abd": [str(A7_SIN_BAS.date()), str(A7_SIN_SON.date())],
                      "sinama_avr_u1_u5": [str(A7_AVR_BAS.date()), str(A7_SIN_SON.date())],
                      "sinama_avr_u3": [str(A7_AVR_U3_BAS.date()), str(A7_SIN_SON.date())],
                      "u3_pencere": A7_U3_PENCERE, "u3_min": A7_U3_MIN, "u5_min": A7_U5_MIN, "u7_min": A7_U7_MIN,
                      "m15": {"pencere": A7_M15_PENCERE, "olay_ara_temassiz_en_cok": A7_M15_ARA,
                              "bitmis_son_temas_d_eksi": A7_M15_BITTI, "en_az_olay": A7_M15_MIN_OLAY,
                              "ayar": "(20; 2,0)"}, "maliyet": A7_MALIYET,
                      "B": A7_B, "tohumlar": [A7_TOHUM_P2, A7_TOHUM_B, A7_TOHUM_RAYAR, A7_TOHUM_KARIS, A7_TOHUM_PL,
                                              A7_TOHUM_RP], "cekim": A7_CEKIM, "sira_sinama": A7_SIRA_SIN,
                      "rastgele_portfoy": A7_RAST_PORT, "tutmadi_ust_yillik": A7_TUTMADI_UST},
         "test": {"gecti": True, "c1_esitlik": T_["c1_esitlik"], "karma_taban_gercek": T_["karma_taban_gercek"],
                  "kesme_toplam_fark": {k: v["toplam_fark"] for k, v in T_["kesme"].items() if isinstance(v, dict)}},
         "U1": {"A_yildiz": E["U1"]["A_yildiz"], "A_yildiz_i": E["U1"]["A_yildiz_i"],
                "A_yildiz_taban_mi": E["U1"]["A_yildiz_taban_mi"], "egitim_sira": E["U1"]["sira"],
                "egitim_tablo": E["U1"]["tablo"]},
         "U5": {"A_yildiz_g": E["U5"]["A_yildiz_g"], "A_yildiz_g_i": E["U5"]["A_yildiz_g_i"],
                "hepsi_taban": E["U5"]["hepsi_taban"],
                "egitim_tablo": {g: v["tablo"] for g, v in E["U5"]["gruplar"].items()},
                "aday_olmayan": {g: v["aday_olmayan"] for g, v in E["U5"]["gruplar"].items()}},
         "U7": {"A_yildiz_s": E["U7"]["A_yildiz_s"], "A_yildiz_s_i": E["U7"]["A_yildiz_s_i"],
                "hepsi_taban": E["U7"]["hepsi_taban"],
                "egitim_tablo": {g: v["tablo"] for g, v in E["U7"]["gruplar"].items()},
                "aday_olmayan": {g: v["aday_olmayan"] for g, v in E["U7"]["gruplar"].items()},
                "eldiven_egitim": {k: E["U7"][k] for k in ("spearman_grup_kat", "spearman_grup_pencere",
                                                           "m15_kalicilik_egitim", "m15_ozet_egitim")}},
         "U3": {"secim_kurali": "A8 (500 gün, >= 4 kapanmış işlem, ortalama r en yüksek, eşitlikte ESİT SIRASI)",
                "bilgi_2016_19": {k: E["U3_bilgi"][k] for k in ("sepet_fark", "rastgele_ayar", "kalicilik")}},
         "U6": {"secim_kurali": "A21 (son 250 gün içinde kapanmış, >= 3 işlem, ln getiri toplamı en yüksek; "
                                "en yüksek <= 0 ise taban; eşitlikte ESİT SIRASI)",
                "bilgi_2015_19": {k: E["U6_bilgi"][k] for k in ("sepet_fark", "sepet_yillik_bir_yillik",
                                                                 "sepet_yillik_taban", "yil_sepet_fark_yillik",
                                                                 "rastgele_ayar", "kalicilik", "bilgi_i_500gun",
                                                                 "bilgi_ii_yillik_genel", "bilgi_ii_secilen",
                                                                 "bilgi_iii_eksi_U3", "secim_dagilimi")}},
         "plasebo": PL}
    a7_json_yaz(M, A7_MUHUR)
    return {"muhur": A7_MUHUR, "sha256": a7_sha(A7_MUHUR), "A_yildiz": M["U1"]["A_yildiz"],
            "A_yildiz_g": M["U5"]["A_yildiz_g"], "A_yildiz_s": M["U7"]["A_yildiz_s"]}


# ------------------------------------------------------------------ KOS (AŞAMA 2; TEK KEZ)
def a7_muhur_dogrula(commit: str) -> Dict[str, Any]:
    if not commit:
        raise A7Hata("kos: mühür commit kimliği gerekli (--muhur)")
    if os.path.exists(A7_KOS_KILIT):
        raise A7Hata("kos daha önce koştu (kos_yapildi.txt); ikinci koşu yok")
    if not os.path.exists(A7_MUHUR):
        raise A7Hata("mühür dosyası yok")
    p = subprocess.run(["git", "-C", A7_REPO, "show", f"{commit}:{A7_MUHUR_REL}"], capture_output=True)
    if p.returncode != 0:
        raise A7Hata(f"commit {commit} içinde mühür yok")
    with open(A7_MUHUR, "rb") as f:
        if f.read() != p.stdout:
            raise A7Hata("commit'teki mühür bugünkü mühür dosyasıyla aynı değil")
    MU = a7_joku(A7_MUHUR)
    if MU["sha256"]["iz_ara7_ayar.py"] != a7_sha(os.path.abspath(__file__)) or \
            MU["sha256"]["test_iz_ara7_ayar.py"] != a7_sha(A7_TEST_DOSYA):
        raise A7Hata("kod / test mühürden sonra değişmiş")
    return MU


def a7_havuz_karma(M: Dict[str, Any], izs: Dict[int, Dict[str, Any]], ayar_mat: np.ndarray) -> np.ndarray:
    """Eş havuzu: ev VE o satırda hissenin kendi ayarına göre ham sinyal ve t-5 .. t ALT TEMAS yok (A12)."""
    isaret = np.zeros(M["gec"].shape, bool)
    for s in np.unique(ayar_mat):
        s = int(s)
        h = izs[s]["sig"] | B.b7_son_temas(izs[s]["alt"]) | izs[s]["alt"]
        m = ayar_mat == s
        isaret[m] = h[m]
    return M["ev"] & ~isaret


def a7_kullanilabilir(M: Dict[str, Any], tab_d: pd.DataFrame, havuz: np.ndarray, d0: int, d1: int, rbas: int,
                      tohum: int) -> Dict[str, Any]:
    """A12: maliyetli kural (200 sıra) vs hep tut L vs 200 rastgele portföy (maliyetli)."""
    P, K = M["P"], M["K"]
    es = B.b7_es_kur(P, K, havuz, tab_d, M["cs"])
    m = es["n"] > 0
    tab = tab_d[m].reset_index(drop=True)
    es = B.b7_es_alt(es, m)
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); jj = tab["j"].to_numpy(np.int64)
    r = tab["r"].to_numpy(float)
    ys = a7_yil_son_satir(M["tarih"][:d1 + 1])
    Yr = np.array([v for y, v in sorted(ys.items()) if v >= d0])
    kural, rast = [], []
    rng_r = np.random.default_rng(tohum + 77)
    for q in range(A7_SIRA_SIN):
        rng = np.random.default_rng(tohum + q)
        ai, as_ = B.b7_p2_sec(g, x, rng)
        kural.append(B.b7_p2_deger(ai, as_, g, x, r, jj, Yr, M["ACf"], M["AO"], A7_MALIYET)[-1] - 1)
        if q < A7_RAST_PORT:
            n = es["n"][ai]
            kk = np.minimum((rng_r.random(len(ai)) * n).astype(np.int64), n - 1)
            idx = es["off"][ai] + kk
            rr = r.copy(); jr = jj.copy()
            rr[ai] = es["Rm"][idx]; jr[ai] = es["jm"][idx]
            rast.append(B.b7_p2_deger(ai, as_, g, x, rr, jr, Yr, M["ACf"], M["AO"], A7_MALIYET)[-1] - 1)
    hep = B.b7_hep_tut_L(P, K, rbas)
    hep_top = float(np.prod(1 + hep.to_numpy()) - 1)
    k_ort = float(np.median(kural)); r90 = float(np.percentile(rast, 90))
    return {"islem_esli": int(len(tab)), "islem_essiz_atilan": int((~m).sum()), "kural_maliyetli_ortanca": k_ort,
            "hep_tut_L": hep_top, "rastgele_p50": float(np.median(rast)), "rastgele_p90": r90,
            "rastgele_yuzdelik": float(np.mean(np.array(rast) < k_ort)),
            "gecti": bool(k_ort > hep_top and k_ort > r90)}


def a7_grup_kos(M: Dict[str, Any], izler: Dict[int, Dict[str, Any]], ad: Dict[int, pd.DataFrame], G: np.ndarray,
                secim: List[int], sepet: Dict[int, np.ndarray], astar: int, g0: int, g1: int, d0: int, d1: int,
                onek: str, min_n: int, tohum_karis: int
                ) -> Tuple[Dict[str, Any], Dict[str, Any], pd.DataFrame, np.ndarray]:
    """AŞAMA 2, U5 / U7 (A15 - A16, A25): 5 x 16 tablo (bilgi), grup kuralı (OG / SG) sepeti, farkı (taban ve A*),
    karışık atama plasebosu (50 çekim). Döner: (rapor, seri, kural işlem tablosu, ayar matrisi)."""
    out: Dict[str, Any] = {}
    seri: Dict[str, Any] = {}
    tg = {}
    for g in range(A7_GRUP):
        sat = {}
        for i, iz in izler.items():
            td = a7_donem(iz["tab"], g0, g1)
            td = td[G[td["t"].to_numpy(), td["j"].to_numpy()] == g].reset_index(drop=True)
            sat[a7_ad(i)] = a7_tablo_satir(M, td, d0, d1, A7_SIRA_EGT, A7_TOHUM_P2 + 1000 * (g + 1))
        sira = sorted(izler, key=lambda i: (-(sat[a7_ad(i)]["portfoy_toplam_ortanca"] if sat[a7_ad(i)].get(
            "portfoy_toplam_ortanca") is not None else -np.inf), A7_ESIT_SIRA.index(i)))
        tg[f"{onek}{g + 1}"] = {"tablo": sat, "A_yildiz_g_sinama_sirasi": sira.index(secim[g]) + 1}
    out["tablo"] = tg
    out["donem_en_iyi"] = a7_grup_en_iyi_sira(tg, onek, min_n)
    am = a7_ayar_mat_grup(G, secim)
    kt = a7_ek(M, a7_durum(M, ad, am))
    sp, _ = a7_sepet(M, kt, g0, g1, d0, d1)
    seri[""] = sp - sepet[A7_TABAN]
    seri["_og_astar"] = sp - sepet[astar]
    out["og_mutlak"] = a7_mutlak(a7_donem(kt, g0, g1))
    out["og_sepet_yillik"] = float(sp.mean() * A7_YIL_GUN)
    esleme = tuple(secim)
    cekimler = []
    rng = np.random.default_rng(tohum_karis)
    farkli = len(set(secim)) > 1
    deneme = 0
    while farkli and len(cekimler) < A7_CEKIM and deneme < 10_000:
        deneme += 1
        pm = tuple(int(secim[q]) for q in rng.permutation(A7_GRUP))
        if pm == esleme:
            continue
        rz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_grup(G, list(pm))))
        cekimler.append(float(a7_sepet(M, rz, g0, g1, d0, d1)[0].mean() * A7_YIL_GUN))
    out["karisik_atama"] = ({"cekim": len(cekimler), "yuzdelik": float(np.mean(np.array(cekimler) < out["og_sepet_yillik"])),
                             "cekim_ortanca": float(np.median(cekimler))} if cekimler
                            else {"durum": "UYGULANAMADI (beş ayar aynı; farklı eşleme yok)"})
    seri["_cekim"] = cekimler
    return out, seri, kt, am


def a7_kos_pazar(M: Dict[str, Any], MU: Dict[str, Any], g0: int, g1: int, g0_u3: int, karar_yil: Tuple[int, int],
                 karar_yil_u6: Tuple[int, int]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Bir pazarın AŞAMA 2 ölçümleri; döner (rapor sözlüğü, birleşik için günlük seriler)."""
    tv = M["tarih"]; N = len(M["sem"]); son = len(tv) - 1
    d0, d1 = g0, son
    astar = MU["U1"]["A_yildiz_i"]; secim5 = MU["U5"]["A_yildiz_g_i"]
    izler = a7_izler(M)
    ad = {i: iz["aday"] for i, iz in izler.items()}
    out: Dict[str, Any] = {"giris": [str(tv[g0].date()), str(tv[g1].date())], "gun_sonu": str(tv[son].date())}
    seri: Dict[str, Any] = {"gun": tv[d0:d1 + 1]}
    # 16 ayar sınama tablosu
    tablo = {}
    for i, iz in izler.items():
        td = a7_donem(iz["tab"], g0, g1)
        tablo[a7_ad(i)] = a7_tablo_satir(M, td, d0, d1, A7_SIRA_SIN, A7_TOHUM_P2 + 500)
    out["U1_tablo"] = tablo
    sepet = {i: a7_sepet(M, iz["tab"], g0, g1, d0, d1)[0] for i, iz in izler.items()}
    out["U1_sepet_yillik"] = {a7_ad(i): float(v.mean() * A7_YIL_GUN) for i, v in sepet.items()}
    seri["U1"] = sepet[astar] - sepet[A7_TABAN]
    G = a7_grup(M)
    secim7 = MU["U7"]["A_yildiz_s_i"]
    o5, s5, og, am5 = a7_grup_kos(M, izler, ad, G, secim5, sepet, astar, g0, g1, d0, d1, "G", A7_U5_MIN,
                                  A7_TOHUM_KARIS + (0 if M["ad"] == "ABD" else 1000))
    out.update({"U5_" + k: v for k, v in o5.items()}); seri.update({"U5" + k: v for k, v in s5.items()})
    SK = a7_saygi_kaynak(M)
    G7 = a7_grup(M, SK["S"])
    o7, s7, sg, am7 = a7_grup_kos(M, izler, ad, G7, secim7, sepet, astar, g0, g1, d0, d1, "S", A7_U7_MIN,
                                  A7_TOHUM_KARIS + 2000 + (0 if M["ad"] == "ABD" else 1000))
    out.update({"U7_" + k: v for k, v in o7.items()}); seri.update({"U7" + k: v for k, v in s7.items()})
    out["U7_eldiven"] = a7_eldiven(M, sg, izler[A7_TABAN]["tab"], g0, g1, d0, d1, A7_SIRA_SIN, A7_TOHUM_P2 + 500,
                                   out["U1_tablo"][a7_ad(A7_TABAN)])
    out["U7_m15_ozet"] = a7_m15_ozet(SK, tv, g0, g1)
    out["U7_m15_kalicilik"] = a7_m15_kalicilik(SK, tv, sorted({int(y) for y in tv[g0:son + 1].year}))
    del SK
    # U3
    ayy, vy = a7_u3_ayarlar(M, izler, *karar_yil)
    am3 = a7_ayar_mat_yil(M, ayy)
    hz = a7_ek(M, a7_durum(M, ad, am3))
    sp_h, _ = a7_sepet(M, hz, g0_u3, g1, g0_u3, d1)
    sp_t3, _ = a7_sepet(M, izler[A7_TABAN]["tab"], g0_u3, g1, g0_u3, d1)
    seri["U3"] = sp_h - sp_t3
    seri["gun_U3"] = tv[g0_u3:d1 + 1]
    out["U3_mutlak"] = a7_mutlak(a7_donem(hz, g0_u3, g1))
    out["U3_sepet_yillik"] = float(sp_h.mean() * A7_YIL_GUN)
    cek = []
    yillar_k = sorted(ayy)
    for q in range(A7_CEKIM):
        rng = np.random.default_rng(A7_TOHUM_RAYAR + 5000 + q + (0 if M["ad"] == "ABD" else 1000))
        ry = {y: rng.integers(0, len(A7_IZGARA), N).astype(np.int8) for y in yillar_k}
        rz = a7_ek(M, a7_durum(M, ad, a7_ayar_mat_yil(M, ry)))
        cek.append(float(a7_sepet(M, rz, g0_u3, g1, g0_u3, d1)[0].mean() * A7_YIL_GUN))
    seri["U3_cekim"] = cek
    out["U3_rastgele_ayar"] = {"cekim": len(cek), "yuzdelik": float(np.mean(np.array(cek) < out["U3_sepet_yillik"])),
                               "cekim_ortanca": float(np.median(cek))}
    yil_g = sorted({int(y) for y in tv[g0_u3:g1 + 1].year})
    out["U3_kalicilik"] = a7_kalicilik(izler, ayy, vy, tv, yil_g, N)
    # U6 (sınama yılları; kalıcılık sınama yıllarında)
    yil6 = sorted({int(y) for y in tv[g0:son + 1].year})
    out["U6"] = a7_u6_blok(M, izler, ad, izler[A7_TABAN]["tab"], karar_yil_u6[0], karar_yil_u6[1], g0, g1, d0, d1,
                           g0_u3, sp_h, yil6, A7_TOHUM_RAYAR + 30_000 + (0 if M["ad"] == "ABD" else 1000), seri)
    am6 = a7_ayar_mat_yil(M, seri["U6_ayar"])
    tab6 = seri.pop("U6_tab"); seri.pop("U6_ayar")
    # (c) kullanılabilir: A*, U3, OG (eş havuzu kendi ayarına göre)
    gerek = list(range(len(A7_IZGARA)))
    izs = a7_izler(M, sakla=True, ayarlar=gerek)
    rbas_c = g0
    out["U1_c"] = (a7_kullanilabilir(M, a7_donem(izler[astar]["tab"], g0, g1),
                                     a7_havuz_karma(M, izs, np.full(G.shape, astar, np.int8)), d0, d1, rbas_c,
                                     A7_TOHUM_RP) if astar != A7_TABAN else None)
    out["U3_c"] = a7_kullanilabilir(M, a7_donem(hz, g0_u3, g1), a7_havuz_karma(M, izs, am3), g0_u3, d1, g0_u3,
                                    A7_TOHUM_RP + 1)
    out["U6_c"] = a7_kullanilabilir(M, a7_donem(tab6, g0, g1), a7_havuz_karma(M, izs, am6), d0, d1, rbas_c,
                                    A7_TOHUM_RP + 3)
    out["U5_c"] = (a7_kullanilabilir(M, a7_donem(og, g0, g1), a7_havuz_karma(M, izs, am5), d0, d1, rbas_c,
                                     A7_TOHUM_RP + 2) if not MU["U5"]["hepsi_taban"] else None)
    out["U7_c"] = (a7_kullanilabilir(M, a7_donem(sg, g0, g1), a7_havuz_karma(M, izs, am7), d0, d1, rbas_c,
                                     A7_TOHUM_RP + 4) if not MU["U7"]["hepsi_taban"] else None)
    del izs
    gc.collect()
    return out, seri


def a7_cmd_kos(commit: Optional[str]) -> Dict[str, Any]:
    a7_kapi()
    MU = a7_muhur_dogrula(commit or "")
    a7_dosya_log("kos")
    with open(A7_KOS_KILIT, "w", encoding="utf-8") as f:
        f.write(f"kos başladı {a7_simdi()} ({A7_SURUM}; mühür commit {commit})\n")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": a7_simdi(), "surum": A7_SURUM, "muhur_commit": commit}
    seriler = {}
    M = a7_abd()
    tv = M["tarih"]
    R["ABD"], seriler["ABD"] = a7_kos_pazar(M, MU, a7_satir_ilk(tv, A7_SIN_BAS), a7_satir_son(tv, A7_SIN_SON),
                                            a7_satir_ilk(tv, A7_SIN_BAS), A7_ABD_KARAR_YIL, A7_ABD_KARAR_YIL_U6)
    a7_bellek_birak(M); del M; gc.collect()
    M = a7_avr()
    tv = M["tarih"]
    R["AVR"], seriler["AVR"] = a7_kos_pazar(M, MU, a7_satir_ilk(tv, A7_AVR_BAS), a7_satir_son(tv, A7_SIN_SON),
                                            a7_satir_ilk(tv, A7_AVR_U3_BAS), A7_AVR_KARAR_YIL, A7_AVR_KARAR_YIL_U6)
    a7_bellek_birak(M); del M; gc.collect()
    # sıra korelasyonu (eğitim sırası vs sınama sırası; 16 ayar, portföy toplam ortancası)
    from scipy.stats import spearmanr
    egt = MU["U1"]["egitim_tablo"]
    for pz in ("ABD", "AVR"):
        a = [egt[a7_ad(i)]["portfoy_toplam_ortanca"] for i in range(len(A7_IZGARA))]
        b = [R[pz]["U1_tablo"][a7_ad(i)]["portfoy_toplam_ortanca"] for i in range(len(A7_IZGARA))]
        R[pz]["U1_sira_korelasyonu"] = float(spearmanr(a, b).statistic)
    # birincil kararlar
    K_: Dict[str, Any] = {}
    if MU["U1"]["A_yildiz_taban_mi"]:
        K_["U1"] = {"etiket": "eğitimde en iyi ayar zaten (20; 2)", "p_tek": 1.0}
    else:
        ist = a7_fark_ist([(pz, seriler[pz]["U1"], seriler[pz]["gun"]) for pz in ("ABD", "AVR")])
        c = bool(R["ABD"]["U1_c"]["gecti"] and R["AVR"]["U1_c"]["gecti"])
        K_["U1"] = {"ist": ist, **a7_karar(ist, c)}
    ist3 = a7_fark_ist([(pz, seriler[pz]["U3"], seriler[pz]["gun_U3"]) for pz in ("ABD", "AVR")])
    K_["U3"] = {"ist": ist3, **a7_karar(ist3, bool(R["ABD"]["U3_c"]["gecti"] and R["AVR"]["U3_c"]["gecti"]))}
    cek_b = [np.mean([a, b]) for a, b in zip(seriler["ABD"]["U3_cekim"], seriler["AVR"]["U3_cekim"])]
    K_["U3"]["rastgele_ayar_birlesik_yuzdelik"] = float(np.mean(np.array(cek_b) < np.mean(
        [R["ABD"]["U3_sepet_yillik"], R["AVR"]["U3_sepet_yillik"]])))
    if MU["U5"]["hepsi_taban"]:
        K_["U5"] = {"etiket": "eğitimde her oynaklık grubunda en iyi ayar (20; 2)", "p_tek": 1.0}
    else:
        ist5 = a7_fark_ist([(pz, seriler[pz]["U5"], seriler[pz]["gun"]) for pz in ("ABD", "AVR")])
        K_["U5"] = {"ist": ist5, **a7_karar(ist5, bool(R["ABD"]["U5_c"]["gecti"] and R["AVR"]["U5_c"]["gecti"]))}
        K_["U5"]["og_eksi_astar"] = a7_fark_ist([(pz, seriler[pz]["U5_og_astar"], seriler[pz]["gun"])
                                                for pz in ("ABD", "AVR")])
    if MU["U7"]["hepsi_taban"]:
        K_["U7"] = {"etiket": "eğitimde her saygı grubunda en iyi ayar (20; 2)", "p_tek": 1.0}
    else:
        ist7 = a7_fark_ist([(pz, seriler[pz]["U7"], seriler[pz]["gun"]) for pz in ("ABD", "AVR")])
        K_["U7"] = {"ist": ist7, **a7_karar(ist7, bool(R["ABD"]["U7_c"]["gecti"] and R["AVR"]["U7_c"]["gecti"]))}
        K_["U7"]["sg_eksi_astar"] = a7_fark_ist([(pz, seriler[pz]["U7_og_astar"], seriler[pz]["gun"])
                                                for pz in ("ABD", "AVR")])
        cek7 = [np.mean([a, b]) for a, b in zip(seriler["ABD"]["U7_cekim"], seriler["AVR"]["U7_cekim"])]
        K_["U7"]["karisik_atama_birlesik_yuzdelik"] = (float(np.mean(np.array(cek7) < np.mean(
            [R["ABD"]["U7_og_sepet_yillik"], R["AVR"]["U7_og_sepet_yillik"]]))) if cek7 else None)
    ist6 = a7_fark_ist([(pz, seriler[pz]["U6"], seriler[pz]["gun"]) for pz in ("ABD", "AVR")])
    K_["U6"] = {"ist": ist6, **a7_karar(ist6, bool(R["ABD"]["U6_c"]["gecti"] and R["AVR"]["U6_c"]["gecti"]))}
    cek6 = [np.mean([a, b]) for a, b in zip(seriler["ABD"]["U6_cekim"], seriler["AVR"]["U6_cekim"])]
    K_["U6"]["rastgele_ayar_birlesik_yuzdelik"] = float(np.mean(np.array(cek6) < np.mean(
        [R["ABD"]["U6"]["sepet_yillik_bir_yillik"], R["AVR"]["U6"]["sepet_yillik_bir_yillik"]])))
    for ad_, anah in (("bilgi_i_500gun", "U6_i"), ("bilgi_ii_yillik_genel", "U6_ii")):
        K_["U6"][ad_ + "_birlesik"] = a7_fark_ist([(pz, seriler[pz][anah], seriler[pz]["gun"]) for pz in ("ABD", "AVR")])
    K_["U6"]["bilgi_iii_eksi_U3_birlesik"] = a7_fark_ist([(pz, seriler[pz]["U6_iii"], seriler[pz]["gun_U3"])
                                                          for pz in ("ABD", "AVR")])
    R["karar"] = K_
    R["sure_sn"] = round(time.time() - t0, 1)
    a7_json_yaz(R, A7_SONUC)
    with open(A7_KOS_KILIT, "a", encoding="utf-8") as f:
        f.write(f"kos bitti {a7_simdi()}\n")
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_a7(_once=_CK_ONCE_A7, _dosya="iz_ara7_ayar.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_A7", {})
    atla = ("_CK_ONCE_A7", "_CK_KAYIT_A7", "_cakisma_kontrol_a7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "hashlib", "pickle", "logging", "argparse", "resource",
           "subprocess", "annotations", "Any", "Dict", "List", "Optional", "Tuple", "IA", "B", "_v")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_a7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 EK — Bölüm A: Bollinger ayarı")
    ap.add_argument("komut", choices=["veri", "test", "egit", "plasebo", "muhur", "kos"])
    ap.add_argument("--muhur", default=None, help="kos için mühür commit kimliği")
    a = ap.parse_args(argv)
    os.makedirs(A7_DIR, exist_ok=True)
    if a.komut == "kos":
        a7_cmd_kos(a.muhur)
        print(f"kos bitti -> {A7_SONUC}")
        return 0
    fn = {"veri": a7_cmd_veri, "test": a7_cmd_test, "egit": a7_cmd_egit, "plasebo": a7_cmd_plasebo,
          "muhur": a7_cmd_muhur}[a.komut]
    sonuc = fn()
    print(json.dumps(B.b7_json(sonuc), ensure_ascii=False)[:6000])
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
