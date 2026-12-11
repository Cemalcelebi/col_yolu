# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 7 EK — BOLLINGER KURALI PARA HESABI (1.000 $, 10 yuva x 100 $, kârın yarısı depoya) — 10 Aralık 2026.

İş tanımı: arastirma_cikti/iz_ara/IZ_ARA7_PARA_IS_TANIMI_2026-12-10.md (d7da7df; değişmez).
Tür: BİLGİ / gösterim. Yeni işlem üretilmez: Ç386 C1 (SIKI) işlem dosyası dolara çevrilir. Karar etiketi yok.

Komutlar:  python -I iz_ara7_para.py test   (T1-T6; sonuç $IA_SCR/t7p/test.json)
           python -I iz_ara7_para.py kos    (test geçmeden çalışmaz; sonuç iz_ara7_para_sonuc.json)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Satır düzeyi çıktılar $IA_SCR/t7p/ (repoya girmez).

Para kuralı (tek işlev pa_sim; bütün kollar aynı işlev):
  gün d: (1) çıkışlar (x == d): tahsilat = 100 (1 + r)(1 - maliyet); nakit += tahsilat; H += tahsilat - 100
         (2) depo: V0 yok; V1 H >= 200 oldukça H -= 200, nakit -= 100, D += 100, N += 1; V2 H >= 100 oldukça H -= 100, N += 1
         (3) girişler (g == d): boş yuva ve nakit >= 100 oldukça sıradaki aday 100 $ ile alınır.
  Sıra: R = tohumlu rastgele; M-C / M-B = makine puanı büyükten küçüğe (eşitte tohumlu rastgele). r ve x sıraya girmez.
  Değerleme (gün sonu): nakit + D + açık pozisyonlar 100 ACf[Y, j] / AO[g, j] (açık pozisyona maliyet yazılmaz).
"""
from __future__ import annotations

_CK_ONCE_PA = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import json
import time
import logging
import argparse
import multiprocessing as mp
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_PA_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
PA_SCR = os.environ.get("SCR", _PA_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("SCR", PA_SCR)
os.environ.setdefault("IA_SCR", os.path.join(PA_SCR, "iz_ara"))
PA_IA_SCR = os.environ["IA_SCR"].rstrip("/")
PA_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if PA_KOD_DIZIN not in sys.path:
    sys.path.insert(0, PA_KOD_DIZIN)

PA_DIR = os.path.join(PA_IA_SCR, "t7p")
PA_ISLEM_C1 = os.path.join(PA_IA_SCR, "t7b", "islem_C1.parquet")
PA_ISLEM_C2 = os.path.join(PA_IA_SCR, "t7b", "islem_C2.parquet")
PA_TAHMIN = os.path.join(PA_IA_SCR, "t7m", "tahmin.parquet")
PA_TEST_JSON = os.path.join(PA_DIR, "test.json")
PA_SONUC = os.path.join(PA_KOD_DIZIN, "iz_ara7_para_sonuc.json")
PA_TABLO_PQ = os.path.join(PA_DIR, "tohum_yil_kol.parquet")
PA_B_PQ = os.path.join(PA_DIR, "tohum_surekli_yilsonu.parquet")
PA_GUNLUK_2024 = os.path.join(PA_DIR, "gunluk_V1R_t0_2024.csv")
PA_GUNLUK_B2 = os.path.join(PA_DIR, "gunluk_V1R_t0_B2.csv")

# ------------------------------------------------------------------ SABİTLER (iş tanımı; değişmez)
PA_SURUM = "iz_ara7_para 1.0 (2026-12-10; iş tanımı d7da7df)"
PA_BASLANGIC = 1000.0
PA_ALIM = 100.0
PA_YUVA = 10
PA_MALIYET = 0.002          # B7_MALIYET ile aynı (tur başına)
PA_DEPO_ESIK = {"V0": None, "V1": 200.0, "V2": 100.0}
PA_TOHUM_N = 500
PA_TOHUM_TABAN = 20261214
PA_MAKINE_TOHUM = 20261215  # makine kolunda eşit puan sırası
PA_YILLAR = list(range(2014, 2027))
PA_SIN_BAS = pd.Timestamp("2021-01-04")
PA_B1_BAS = pd.Timestamp("2014-01-02")
PA_B2_BAS = pd.Timestamp("2021-01-04")
PA_SON = pd.Timestamp("2026-08-31")
PA_DUYARLI = (0.0, 0.005)
PA_T5_ESIK = 0.99
PA_ISLEM_SAYI = 129_768
PA_IS = 4

pa_log = logging.getLogger("iz_ara7_para")
if not pa_log.handlers:
    _pa_h = logging.StreamHandler(sys.stderr)
    _pa_h.setFormatter(logging.Formatter("%(asctime)s pa %(levelname)s %(message)s", "%H:%M:%S"))
    pa_log.addHandler(_pa_h)
    pa_log.setLevel(logging.INFO)


class PAHata(RuntimeError):
    pass


def pa_dosya_log(ad: str) -> None:
    os.makedirs(PA_DIR, exist_ok=True)
    for h in list(pa_log.handlers):
        if isinstance(h, logging.FileHandler):
            pa_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(PA_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s pa %(levelname)s %(message)s", "%H:%M:%S"))
    pa_log.addHandler(fh)


def pa_json(o: Any) -> Any:
    if isinstance(o, dict):
        return {str(k): pa_json(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [pa_json(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return None if not np.isfinite(v) else round(v, 6)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return [pa_json(v) for v in o.tolist()]
    return o


# ------------------------------------------------------------------ VERİ
def pa_tarih_dizi(s: pd.Series) -> np.ndarray:
    """Tarih sütununu güvenli biçimde datetime64[ns]'e çevirir (string ya da datetime)."""
    return pd.to_datetime(s).to_numpy("datetime64[ns]")


class PAVeri:
    """İşlem dizileri + yol (gün, değer oranı) düz dizileri. Tek kol (C1 ya da C2)."""

    def __init__(self, g, x, j, r, acik, sembol, sinyal, T, yol_gun, yol_deger, yol_off, yol_boy):
        self.g = g.astype(np.int64); self.x = x.astype(np.int64); self.j = j.astype(np.int64)
        self.r = r.astype(float); self.acik = acik.astype(bool)
        self.sembol = sembol; self.sinyal = sinyal
        self.T = int(T); self.n = len(self.g)
        self.yol_gun = yol_gun; self.yol_deger = yol_deger; self.yol_off = yol_off; self.yol_boy = yol_boy
        gs = np.sort(self.g)
        if not np.array_equal(gs, self.g):
            raise PAHata("işlemler giriş gününe göre sıralı olmalı (PAVeri öncesi sırala)")
        d = np.arange(self.T + 1)
        self.ps = np.searchsorted(self.g, d, side="left")
        self.pe = np.searchsorted(self.g, d, side="right")


def pa_yol_kur(g, x, j, acik, T, ACf, AO) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Her işlemin elde tutulduğu günler (g .. x-1; açıksa g .. T-1) ve gün sonu değer oranı ACf[d, j] / AO[g, j]."""
    e = np.where(acik, T - 1, x - 1)
    boy = (e - g + 1).astype(np.int64)
    if (boy < 1).any():
        raise PAHata("boyu < 1 işlem var")
    off = np.concatenate([[0], np.cumsum(boy)[:-1]]).astype(np.int64)
    top = int(boy.sum())
    rep = np.repeat(np.arange(len(g)), boy)
    gun = g[rep] + (np.arange(top) - off[rep])
    deger = ACf[gun, j[rep]] / AO[g[rep], j[rep]]
    if not np.isfinite(deger).all():
        raise PAHata(f"yol değerinde sonlu olmayan {int((~np.isfinite(deger)).sum())} hücre")
    return gun.astype(np.int64), deger, off, boy


def pa_islem_yukle(yol: str, P: Dict[str, Any]) -> Tuple[PAVeri, pd.DataFrame]:
    d = pd.read_parquet(yol)
    d = d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    AO, ACf = P["AO"], P["ACf"]
    T = len(P["tarih"])
    g = d["g"].to_numpy(np.int64); x = d["x"].to_numpy(np.int64); j = d["j"].to_numpy(np.int64)
    acik = d["acik"].to_numpy(bool)
    # r ile fiyat tutarlılığı (K6)
    na = ~acik
    rr = AO[x[na], j[na]] / AO[g[na], j[na]] - 1.0
    if np.nanmax(np.abs(rr - d["r"].to_numpy()[na])) > 1e-9:
        raise PAHata("r = AO[x] / AO[g] - 1 tutmuyor")
    if (x[acik] != T - 1).any():
        raise PAHata("açık işlemin x'i son gün değil")
    yg, yd, yo, yb = pa_yol_kur(g, x, j, acik, T, ACf, AO)
    V = PAVeri(g, x, j, d["r"].to_numpy(float), acik, d["sembol"].to_numpy(), pa_tarih_dizi(d["sinyal_gunu"]),
               T, yg, yd, yo, yb)
    return V, d


def pa_ust_uste(d: pd.DataFrame) -> int:
    """Aynı hissenin iki işlemi aynı anda açık mı (sonraki g <= önceki x)."""
    s = d.sort_values(["j", "g"])
    nxt = s.groupby("j")["g"].shift(-1)
    return int((nxt <= s["x"]).sum())


def pa_panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    import iz_ara7_boll as B7   # değiştirilmez; panel + 'hep tut'
    return B7.b7_panel()


def pa_hep_tut(P, K) -> Dict[int, float]:
    """'Hep tut' = iz_ara7_boll.b7_hep_tut_L (L evreni eşit ağırlık, açılıştan açılışa günlük; yıllık bileşik)."""
    import iz_ara7_boll as B7
    rbas, _ = B7.b7_satir_sinir(P["tarih"])
    h = B7.b7_hep_tut_L(P, K, rbas)
    return {int(k): float(v) for k, v in h.items()}


# ------------------------------------------------------------------ SİMÜLASYON (tek işlev)
def pa_sim(V: PAVeri, sira: np.ndarray, bas: int, son: int, kol: str, maliyet: float = PA_MALIYET,
           gunluk_kayit: bool = False, tarih: Optional[np.ndarray] = None,
           yil_son_satir: Optional[np.ndarray] = None, denetim: bool = False) -> Dict[str, Any]:
    """Para kuralı. sira = işlem indeksleri (g'ye göre sıralı blok; blok içi seçim sırası).
    bas .. son satırları arasında giriş yapan işlemler; son günde açık pozisyon gün sonu kapanışıyla değerlenir."""
    esik = PA_DEPO_ESIK[kol]
    g, x, r, acik = V.g, V.x, V.r, V.acik
    ps, pe = V.ps, V.pe
    L = son - bas + 1
    nakit_d = np.empty(L); D_d = np.empty(L); N_d = np.empty(L, np.int64); acik_d = np.empty(L, np.int64)
    gerc_d = np.empty(L) if denetim else None
    nakit = PA_BASLANGIC; H = 0.0; D = 0.0; N = PA_YUVA; acik_n = 0
    cikislar: Dict[int, List[int]] = {}
    sec: List[int] = []
    n_kapali = 0; n_kar = 0; kar_top = 0.0; zarar_top = 0.0; en_buyuk_zarar = 0.0; maliyet_top = 0.0
    gerc = 0.0
    kayit: List[Dict[str, Any]] = [] if gunluk_kayit else None
    alim_bek = PA_ALIM
    for d in range(bas, son + 1):
        lst = cikislar.pop(d, None)
        if lst is not None:
            for k in lst:
                brut = PA_ALIM * (1.0 + r[k])
                tah = brut * (1.0 - maliyet)
                net = tah - PA_ALIM
                nakit += tah; H += net; acik_n -= 1
                n_kapali += 1; maliyet_top += brut * maliyet; gerc += net
                if net > 0:
                    n_kar += 1; kar_top += net
                else:
                    zarar_top += net
                    if net < en_buyuk_zarar:
                        en_buyuk_zarar = net
                if kayit is not None:
                    kayit.append({"gun": str(tarih[d])[:10], "islem": f"SAT {V.sembol[k]}", "r": r[k], "tahsilat": tah,
                                  "nakit": nakit, "H": H, "D": D, "N": N})
        if esik is not None:
            while H >= esik:
                H -= esik
                if kol == "V1":
                    nakit -= 100.0; D += 100.0
                N += 1
                if kayit is not None:
                    kayit.append({"gun": str(tarih[d])[:10], "islem": "DEPO+YUVA" if kol == "V1" else "YUVA",
                                  "r": None, "tahsilat": None, "nakit": nakit, "H": H, "D": D, "N": N})
        bos = N - acik_n
        if bos > 0 and nakit >= alim_bek:
            i = ps[d]; e = pe[d]
            while bos > 0 and nakit >= alim_bek and i < e:
                k = sira[i]; i += 1
                nakit -= PA_ALIM; acik_n += 1; bos -= 1
                sec.append(k)
                if (not acik[k]) and x[k] <= son:
                    xk = int(x[k])
                    if xk in cikislar:
                        cikislar[xk].append(k)
                    else:
                        cikislar[xk] = [k]
                if kayit is not None:
                    kayit.append({"gun": str(tarih[d])[:10], "islem": f"AL {V.sembol[k]}", "r": None, "tahsilat": None,
                                  "nakit": nakit, "H": H, "D": D, "N": N})
        o = d - bas
        nakit_d[o] = nakit; D_d[o] = D; N_d[o] = N; acik_d[o] = acik_n
        if gerc_d is not None:
            gerc_d[o] = gerc
    # pozisyon değeri (gün sonu)
    sec_a = np.asarray(sec, np.int64)
    poz = np.zeros(L)
    if len(sec_a):
        boy = V.yol_boy[sec_a]; st = V.yol_off[sec_a]
        top = int(boy.sum())
        co = np.concatenate([[0], np.cumsum(boy)[:-1]])
        rep = np.repeat(np.arange(len(sec_a)), boy)
        pos = st[rep] + (np.arange(top) - co[rep])
        gun = V.yol_gun[pos]; m = gun <= son
        poz = np.bincount(gun[m] - bas, weights=PA_ALIM * V.yol_deger[pos][m], minlength=L)
    toplam = nakit_d + D_d + poz
    tepe = np.maximum.accumulate(np.maximum(toplam, PA_BASLANGIC))
    dd = tepe - toplam
    out = {"toplam_son": float(toplam[-1]), "kz": float(toplam[-1] - PA_BASLANGIC), "n_kapali": n_kapali,
           "n_acilan": len(sec_a), "n_kar": n_kar, "kar_payi": (n_kar / n_kapali) if n_kapali else np.nan,
           "kar_top": kar_top, "zarar_top": zarar_top, "en_buyuk_zarar": en_buyuk_zarar, "maliyet_top": maliyet_top,
           "en_dusuk": float(toplam.min()), "D": D, "N": int(N), "doluluk": float(np.mean(acik_d / N_d)),
           "dd_dolar": float(dd.max()), "dd_yuzde": float((dd / tepe).max()), "nakit_son": nakit, "H_son": H}
    if yil_son_satir is not None:
        ys = yil_son_satir[(yil_son_satir >= bas) & (yil_son_satir <= son)] - bas
        out["yil_sonu"] = {"toplam": toplam[ys], "D": D_d[ys], "N": N_d[ys], "islem_hesabi": toplam[ys] - D_d[ys]}
    if denetim:
        out["_gun"] = {"nakit": nakit_d, "D": D_d, "acik": acik_d, "gerc": gerc_d, "toplam": toplam, "poz": poz}
        out["_sec"] = sec_a
    if kayit is not None:
        out["_kayit"] = kayit
    return out


def pa_sira_rastgele(V: PAVeri, tohum: int) -> np.ndarray:
    key = np.random.default_rng(tohum).random(V.n)
    return np.lexsort((key, V.g))


def pa_sira_puan(V: PAVeri, puan: np.ndarray, tohum: int) -> np.ndarray:
    """Puan büyükten küçüğe; puansız (NaN) en sona; eşit puanda tohumlu rastgele."""
    key = np.random.default_rng(tohum).random(V.n)
    p = np.where(np.isfinite(puan), -puan, np.inf)
    return np.lexsort((key, p, V.g))


# ------------------------------------------------------------------ SENTETİK VERİ (test)
def pa_sentetik(isl: List[Tuple[int, int, float]], T: int, acik: Optional[List[bool]] = None) -> PAVeri:
    """isl = [(g, x, r)]; her işlem ayrı hisse; yol değeri sabit 1 (değerleme = maliyet)."""
    isl = sorted(isl, key=lambda t: t[0])
    g = np.array([a[0] for a in isl]); x = np.array([a[1] for a in isl]); r = np.array([a[2] for a in isl])
    ac = np.zeros(len(isl), bool) if acik is None else np.array(acik)
    j = np.arange(len(isl))
    e = np.where(ac, T - 1, x - 1); boy = e - g + 1
    off = np.concatenate([[0], np.cumsum(boy)[:-1]])
    rep = np.repeat(np.arange(len(g)), boy)
    gun = g[rep] + (np.arange(int(boy.sum())) - off[rep])
    return PAVeri(g, x, j, r, ac, np.array([f"S{i}" for i in range(len(g))]), np.zeros(len(g), "datetime64[ns]"),
                  T, gun, np.ones(len(gun)), off, boy)


# ------------------------------------------------------------------ TEST
def pa_cmd_test() -> Dict[str, Any]:
    pa_dosya_log("test")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": PA_SURUM}
    # T1 elle hesap
    isl = [(1, 5, 0.10), (1, 6, -0.20), (1, 8, 1.50), (1, 10, 1.00), (12, 15, 0.0)]
    Vs = pa_sentetik(isl, 20)
    sira = np.arange(Vs.n)
    bek = {  # elle: maliyet %0,2
        "V0": {"nakit": 1238.52, "H": 238.52, "D": 0.0, "N": 10, "toplam": 1238.52},
        "V1": {"nakit": 1138.52, "H": 38.52, "D": 100.0, "N": 11, "toplam": 1238.52},
        "V2": {"nakit": 1238.52, "H": 38.52, "D": 0.0, "N": 12, "toplam": 1238.52},
    }
    t1 = {}
    for kol in ("V0", "V1", "V2"):
        o = pa_sim(Vs, sira, 0, 19, kol)
        got = {"nakit": o["nakit_son"], "H": o["H_son"], "D": o["D"], "N": o["N"], "toplam": o["toplam_son"]}
        ok = all(abs(got[k] - bek[kol][k]) < 1e-6 for k in got)
        t1[kol] = {"beklenen": bek[kol], "bulunan": got, "gecti": ok}
    # yuva sınırı: 12 aday, 10 alınır; nakit < 100 iken alım yok
    Vy = pa_sentetik([(1, 3, 0.0)] * 12, 10)
    oy = pa_sim(Vy, np.arange(Vy.n), 0, 9, "V0", maliyet=0.0)
    Vz = pa_sentetik([(1, 3, -0.95)] * 10 + [(4, 6, 0.0)] * 3, 10)
    oz = pa_sim(Vz, np.arange(Vz.n), 0, 9, "V0", maliyet=0.0)   # 3. gün nakit 0 + 10 x 5 = 50 < 100 -> 4. gün alım yok
    t1["yuva_siniri"] = {"acilan": oy["n_acilan"], "beklenen": 10, "gecti": oy["n_acilan"] == 10}
    t1["nakit_yetersiz"] = {"acilan": oz["n_acilan"], "beklenen": 10, "nakit_son": oz["nakit_son"],
                            "gecti": oz["n_acilan"] == 10 and abs(oz["nakit_son"] - 50.0) < 1e-9}
    R["T1"] = {"ayrinti": t1, "gecti": all(v["gecti"] for v in t1.values())}

    # gerçek veri
    P, K = pa_panel()
    V, d = pa_islem_yukle(PA_ISLEM_C1, P)
    if V.n != PA_ISLEM_SAYI:
        raise PAHata(f"işlem sayısı {V.n} != {PA_ISLEM_SAYI}")
    tarih = P["tarih"]
    tv = tarih.to_numpy("datetime64[ns]")
    b1 = int(np.searchsorted(tv, np.datetime64(PA_B1_BAS))); b2 = int(np.searchsorted(tv, np.datetime64(PA_B2_BAS)))
    son = len(tv) - 1
    R["ust_uste"] = pa_ust_uste(d)
    # T2 korunum
    t2 = {}
    for kol in ("V0", "V1", "V2"):
        for tohum in (0, 1):
            s = pa_sira_rastgele(V, PA_TOHUM_TABAN + tohum)
            o = pa_sim(V, s, b1, son, kol, denetim=True)
            G = o["_gun"]
            fark = G["nakit"] + G["D"] + PA_ALIM * G["acik"] - (PA_BASLANGIC + G["gerc"])
            t2[f"{kol}_t{tohum}"] = float(np.abs(fark).max())
    R["T2"] = {"en_buyuk_fark": t2, "gecti": all(v < 1e-6 for v in t2.values())}
    # T3 kesme
    s0 = pa_sira_rastgele(V, PA_TOHUM_TABAN)
    t3 = []
    rng = np.random.default_rng(7)
    for kol in ("V1", "V2"):
        o0 = pa_sim(V, s0, b2, son, kol, denetim=True)
        for dstar in (b2 + 300, b2 + 700, b2 + 1100):
            V2_ = PAVeri(V.g, V.x.copy(), V.j, V.r.copy(), V.acik, V.sembol, V.sinyal, V.T, V.yol_gun, V.yol_deger,
                         V.yol_off, V.yol_boy)
            m = V.g >= dstar
            V2_.r[m] = rng.permutation(V2_.r[m])
            V2_.x[m] = np.minimum(V.g[m] + rng.integers(1, 80, int(m.sum())), V.T - 1)
            o1 = pa_sim(V2_, s0, b2, son, kol, denetim=True)
            a0 = o0["_sec"]; a1 = o1["_sec"]
            k0 = np.sort(a0[V.g[a0] <= dstar]); k1 = np.sort(a1[V.g[a1] <= dstar])
            t3.append({"kol": kol, "d_star": str(tv[dstar])[:10], "n_secilen": int(len(k0)),
                       "ayni": bool(np.array_equal(k0, k1)),
                       "sonrasi_degisti": bool(not np.array_equal(np.sort(a0), np.sort(a1)))})
    R["T3"] = {"ayrinti": t3, "gecti": all(t["ayni"] for t in t3)}
    # T4 sıfır getiri (gerçek g / x / j yapısı; yol değeri 1)
    V0_ = PAVeri(V.g, V.x, V.j, np.zeros(V.n), V.acik, V.sembol, V.sinyal, V.T, V.yol_gun, np.ones(len(V.yol_gun)),
                 V.yol_off, V.yol_boy)
    t4 = {}
    for kol in ("V0", "V1", "V2"):
        o = pa_sim(V0_, s0, b1, son, kol, maliyet=0.0, denetim=True)
        t4[f"{kol}_maliyet0_en_buyuk_sapma"] = float(np.abs(o["_gun"]["toplam"] - PA_BASLANGIC).max())
        o2 = pa_sim(V0_, s0, b1, son, kol, maliyet=PA_MALIYET)
        t4[f"{kol}_maliyet02_fark"] = float(o2["toplam_son"] - (PA_BASLANGIC - 0.2 * o2["n_kapali"]))
        t4[f"{kol}_maliyet02_n_kapali"] = o2["n_kapali"]
    R["T4"] = {"ayrinti": t4, "gecti": all(abs(v) < 1e-6 for k, v in t4.items() if not k.endswith("n_kapali"))}
    # T5 eşleme
    R["T5"] = pa_t5(d)
    # T6 bilgi: kos'ta hesaplanır (V0-R 2021-26)
    R["T6"] = {"durum": "kos'ta hesaplanır (bilgi, kapı değil)"}
    R["gecti"] = bool(R["T1"]["gecti"] and R["T2"]["gecti"] and R["T3"]["gecti"] and R["T4"]["gecti"])
    R["makine_kolu_C1"] = "KOŞAR" if R["T5"]["gecti"] else "DURDU (T5 < %99)"
    R["sure_sn"] = round(time.time() - t0, 1)
    with open(PA_TEST_JSON, "w", encoding="utf-8") as f:
        json.dump(pa_json(R), f, ensure_ascii=False, indent=1)
    pa_log.info("test bitti: gecti=%s T5=%.4f (%.0f sn)", R["gecti"], R["T5"]["pay"], R["sure_sn"])
    return R


def pa_t5(d: pd.DataFrame) -> Dict[str, Any]:
    t = pd.read_parquet(PA_TAHMIN, columns=["sembol", "sinyal_gunu", "bolme", "tahmin_M-B", "tahmin_M-C"])
    c2 = pd.read_parquet(PA_ISLEM_C2, columns=["sembol", "sinyal_gunu"])
    s = d[pd.to_datetime(d["giris_gunu"]) >= PA_SIN_BAS][["sembol", "sinyal_gunu"]].copy()
    t2 = t.copy()
    for z in (s, t2):
        z["sinyal_gunu"] = pd.to_datetime(z["sinyal_gunu"])
    m = s.merge(t2[t2["bolme"] == "sinama"], on=["sembol", "sinyal_gunu"], how="left")
    pay = float(m["tahmin_M-C"].notna().mean())
    return {"tahmin_satir": int(len(t)), "islem_C2_satir": int(len(c2)),
            "tahmin_islem_C2_ile_ayni_boy": bool(len(t) == len(c2)),
            "C1_sinama_islem": int(len(s)), "eslesen": int(m["tahmin_M-C"].notna().sum()), "pay": pay,
            "aciklama": "tahmin.parquet Ç387'nin C2 (YAKIN) işlemlerinin puanıdır (225.168 = islem_C2 satır sayısı); "
                        "C1 işlemlerinin bir kısmı aynı sembol + sinyal gününü paylaşır.",
            "gecti": bool(pay >= PA_T5_ESIK)}


# ------------------------------------------------------------------ KOŞU
_G: Dict[str, Any] = {}


def _ozet_satir(o: Dict[str, Any], **kim) -> Dict[str, Any]:
    s = dict(kim)
    for k in ("toplam_son", "kz", "n_kapali", "n_acilan", "n_kar", "kar_payi", "kar_top", "zarar_top", "en_buyuk_zarar",
              "maliyet_top", "en_dusuk", "D", "N", "doluluk", "dd_dolar", "dd_yuzde"):
        s[k] = o[k]
    return s


def _tohum_isi(tohum: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    V: PAVeri = _G["V"]; yil_aralik = _G["yil_aralik"]; ys = _G["yil_son_satir"]; b1, b2, son = _G["b1"], _G["b2"], _G["son"]
    s = pa_sira_rastgele(V, PA_TOHUM_TABAN + tohum)
    A: List[Dict[str, Any]] = []; B: List[Dict[str, Any]] = []
    for y, (bas, sn) in yil_aralik.items():
        for kol in ("V0", "V1", "V2"):
            A.append(_ozet_satir(pa_sim(V, s, bas, sn, kol), kosu="A", yil=y, kol=f"{kol}-R", maliyet=PA_MALIYET, tohum=tohum))
        for mal in PA_DUYARLI:
            A.append(_ozet_satir(pa_sim(V, s, bas, sn, "V1", maliyet=mal), kosu="A", yil=y, kol="V1-R", maliyet=mal,
                                 tohum=tohum))
    for ad, bas, kollar in (("B1", b1, [("V0", PA_MALIYET), ("V1", PA_MALIYET), ("V2", PA_MALIYET)]),
                            ("B2", b2, [("V0", PA_MALIYET), ("V1", PA_MALIYET), ("V2", PA_MALIYET),
                                        ("V1", PA_DUYARLI[0]), ("V1", PA_DUYARLI[1])])):
        for kol, mal in kollar:
            o = pa_sim(V, s, bas, son, kol, maliyet=mal, yil_son_satir=ys)
            row = _ozet_satir(o, kosu=ad, yil=0, kol=f"{kol}-R", maliyet=mal, tohum=tohum)
            ysn = o["yil_sonu"]
            for i, y in enumerate(_G["yil_listesi"][ad]):
                row[f"top_{y}"] = float(ysn["toplam"][i]); row[f"D_{y}"] = float(ysn["D"][i])
                row[f"N_{y}"] = int(ysn["N"][i]); row[f"ih_{y}"] = float(ysn["islem_hesabi"][i])
            B.append(row)
    return A, B


def _tohum_isi_ek(tohum: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    V: PAVeri = _G["VC2"]; ys = _G["yil_son_satir"]; b2, son = _G["b2"], _G["son"]
    s = pa_sira_rastgele(V, PA_TOHUM_TABAN + 100_000 + tohum)
    A, B = [], []
    for y, (bas, sn) in _G["yil_aralik"].items():
        if y < 2021:
            continue
        A.append(_ozet_satir(pa_sim(V, s, bas, sn, "V1"), kosu="EK_C2_A", yil=y, kol="V1-R", maliyet=PA_MALIYET, tohum=tohum))
    o = pa_sim(V, s, b2, son, "V1", yil_son_satir=ys)
    row = _ozet_satir(o, kosu="EK_C2_B2", yil=0, kol="V1-R", maliyet=PA_MALIYET, tohum=tohum)
    for i, y in enumerate(_G["yil_listesi"]["B2"]):
        row[f"top_{y}"] = float(o["yil_sonu"]["toplam"][i]); row[f"D_{y}"] = float(o["yil_sonu"]["D"][i])
        row[f"N_{y}"] = int(o["yil_sonu"]["N"][i]); row[f"ih_{y}"] = float(o["yil_sonu"]["islem_hesabi"][i])
    B.append(row)
    return A, B


def _dag(v: pd.Series) -> Dict[str, float]:
    v = v.astype(float)
    return {"ortanca": float(np.nanmedian(v)), "p5": float(np.nanpercentile(v, 5)), "p95": float(np.nanpercentile(v, 95))}


def pa_A_tablo(df: pd.DataFrame, hep: Dict[int, float], kosu: str = "A") -> List[Dict[str, Any]]:
    out = []
    for (y, kol, mal), z in df[df["kosu"] == kosu].groupby(["yil", "kol", "maliyet"], sort=True):
        out.append({"yil": int(y), "kismi": bool(y == 2026), "kol": kol, "maliyet": float(mal), "n_tohum": int(len(z)),
                    "yil_sonu_toplam": _dag(z["toplam_son"]), "kar_zarar": _dag(z["kz"]),
                    "islem_sayisi_kapali": _dag(z["n_kapali"]), "acilan_islem": _dag(z["n_acilan"]),
                    "karli_islem": _dag(z["n_kar"]), "karli_pay": _dag(z["kar_payi"]),
                    "karlarin_toplami": _dag(z["kar_top"]), "zararlarin_toplami": _dag(z["zarar_top"]),
                    "en_buyuk_tek_zarar": _dag(z["en_buyuk_zarar"]), "yil_ici_en_dusuk_toplam": _dag(z["en_dusuk"]),
                    "D": _dag(z["D"]), "N": _dag(z["N"]), "doluluk": _dag(z["doluluk"]),
                    "zararda_biten_tohum_payi": float((z["toplam_son"] < PA_BASLANGIC).mean()),
                    "hep_tut_dolar": PA_BASLANGIC * (1 + hep.get(int(y), np.nan))})
    return out


def pa_B_ozet(z: pd.DataFrame, yillar: List[int], yil_sayi: float, hep: Dict[int, float]) -> Dict[str, Any]:
    hep_top = PA_BASLANGIC * float(np.prod([1 + hep[y] for y in yillar]))
    o = {"n_tohum": int(len(z)), "donem_sonu_toplam": _dag(z["toplam_son"]),
         "yillik_bilesik": {k: float((v / PA_BASLANGIC) ** (1 / yil_sayi) - 1) for k, v in _dag(z["toplam_son"]).items()},
         "D": _dag(z["D"]), "N": _dag(z["N"]), "en_buyuk_dusus_dolar": _dag(z["dd_dolar"]),
         "en_buyuk_dusus_yuzde": _dag(z["dd_yuzde"]), "islem_kapali": _dag(z["n_kapali"]), "karli_pay": _dag(z["kar_payi"]),
         "en_buyuk_tek_zarar": _dag(z["en_buyuk_zarar"]), "en_dusuk_toplam": _dag(z["en_dusuk"]),
         "zararda_biten_tohum_payi": float((z["toplam_son"] < PA_BASLANGIC).mean()),
         "hep_tut_dolar": hep_top, "hep_tut_yillik": float((hep_top / PA_BASLANGIC) ** (1 / yil_sayi) - 1),
         "yil_sonu_yolu": []}
    for y in yillar:
        o["yil_sonu_yolu"].append({"yil": y, "toplam": _dag(z[f"top_{y}"]), "D": _dag(z[f"D_{y}"]), "N": _dag(z[f"N_{y}"]),
                                   "islem_hesabi": _dag(z[f"ih_{y}"])})
    return o


def pa_B_tek(o: Dict[str, Any], yillar: List[int], yil_sayi: float) -> Dict[str, Any]:
    return {"donem_sonu_toplam": o["toplam_son"], "yillik_bilesik": (o["toplam_son"] / PA_BASLANGIC) ** (1 / yil_sayi) - 1,
            "D": o["D"], "N": o["N"], "en_buyuk_dusus_dolar": o["dd_dolar"], "en_buyuk_dusus_yuzde": o["dd_yuzde"],
            "islem_kapali": o["n_kapali"], "karli_pay": o["kar_payi"], "en_buyuk_tek_zarar": o["en_buyuk_zarar"],
            "en_dusuk_toplam": o["en_dusuk"],
            "yil_sonu_yolu": [{"yil": y, "toplam": float(o["yil_sonu"]["toplam"][i]), "D": float(o["yil_sonu"]["D"][i]),
                               "N": int(o["yil_sonu"]["N"][i])} for i, y in enumerate(yillar)]}


def pa_C(df: pd.DataFrame, yillar: List[int]) -> Dict[str, Any]:
    z = df[(df["kosu"] == "A") & (df["kol"] == "V0-R") & (df["maliyet"] == PA_MALIYET) & (df["yil"].isin(yillar))]
    n_yuva_yil = len(z) * PA_YUVA
    n = z["n_kapali"].sum(); nk = z["n_kar"].sum(); nz = n - nk
    islem_yuva = n / n_yuva_yil; kar_yuva = nk / n_yuva_yil
    return {"yillar": f"{min(yillar)}-{max(yillar)}", "tohum_yil": int(len(z)),
            "yuva_basina_yillik_islem": float(islem_yuva), "yuva_basina_yillik_karli_islem": float(kar_yuva),
            "yuva_basina_yillik_zararli_islem": float(nz / n_yuva_yil), "karli_pay": float(nk / n),
            "karli_islem_ort_kazanc_dolar": float(z["kar_top"].sum() / nk),
            "zararli_islem_ort_kayip_dolar": float(z["zarar_top"].sum() / nz),
            "islem_basi_maliyet_dolar": float(z["maliyet_top"].sum() / n),
            "yuva_basina_yillik_maliyet_dolar": float(z["maliyet_top"].sum() / n_yuva_yil),
            "yuva_basina_yillik_gerceklesen_net_dolar": float((z["kar_top"].sum() + z["zarar_top"].sum()) / n_yuva_yil),
            "yuva_basina_yillik_net_dolar_acik_dahil": float(z["kz"].sum() / n_yuva_yil),
            "karli_islem_basina_is_gunu": float(252.0 / kar_yuva) if kar_yuva > 0 else None,
            "not": "V0-R, maliyet %0,2; yıl içi işlem günü ~252 varsayımıyla 'kaç günde bir kârlı işlem'"}


def pa_cmd_kos() -> Dict[str, Any]:
    pa_dosya_log("kos")
    if not os.path.exists(PA_TEST_JSON):
        raise PAHata("önce `test`")
    with open(PA_TEST_JSON, encoding="utf-8") as f:
        TJ = json.load(f)
    if not TJ.get("gecti"):
        raise PAHata("test geçmemiş: kos çalışmaz")
    t0 = time.time()
    P, K = pa_panel()
    hep = pa_hep_tut(P, K)
    V, d = pa_islem_yukle(PA_ISLEM_C1, P)
    VC2, d2 = pa_islem_yukle(PA_ISLEM_C2, P)
    tarih = P["tarih"]; tv = tarih.to_numpy("datetime64[ns]"); yil = tarih.year.to_numpy()
    son = len(tv) - 1
    if pd.Timestamp(tv[son]) != PA_SON:
        raise PAHata(f"panel sonu {tv[son]} != {PA_SON}")
    b1 = int(np.searchsorted(tv, np.datetime64(PA_B1_BAS))); b2 = int(np.searchsorted(tv, np.datetime64(PA_B2_BAS)))
    yil_aralik = {y: (int(np.nonzero(yil == y)[0].min()), int(np.nonzero(yil == y)[0].max())) for y in PA_YILLAR}
    ys = np.array([yil_aralik[y][1] for y in PA_YILLAR])
    _G.update({"V": V, "VC2": VC2, "yil_aralik": yil_aralik, "yil_son_satir": ys, "b1": b1, "b2": b2, "son": son,
               "yil_listesi": {"B1": PA_YILLAR, "B2": [y for y in PA_YILLAR if y >= 2021]}})
    del P["AO"], P["ACf"]
    pa_log.info("veri hazır (%.0f sn); %d tohum, %d iş", time.time() - t0, PA_TOHUM_N, PA_IS)
    ctx = mp.get_context("fork")
    with ctx.Pool(PA_IS) as pool:
        res = pool.map(_tohum_isi, range(PA_TOHUM_N), chunksize=5)
    pa_log.info("ana koşu bitti (%.0f sn)", time.time() - t0)
    with ctx.Pool(PA_IS) as pool:
        res_ek = pool.map(_tohum_isi_ek, range(PA_TOHUM_N), chunksize=5)
    pa_log.info("EK C2 koşusu bitti (%.0f sn)", time.time() - t0)
    A = pd.DataFrame([r for a, _ in res for r in a]); B = pd.DataFrame([r for _, b in res for r in b])
    AE = pd.DataFrame([r for a, _ in res_ek for r in a]); BE = pd.DataFrame([r for _, b in res_ek for r in b])
    pd.concat([A, AE], ignore_index=True).to_parquet(PA_TABLO_PQ, index=False)
    pd.concat([B, BE], ignore_index=True).to_parquet(PA_B_PQ, index=False)

    yil_sayi = {"B1": (pd.Timestamp(tv[son]) - pd.Timestamp(tv[b1])).days / 365.25,
                "B2": (pd.Timestamp(tv[son]) - pd.Timestamp(tv[b2])).days / 365.25}
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": PA_SURUM, "tur": "BİLGİ / gösterim; karar etiketi yok",
                         "is_tanimi": "IZ_ARA7_PARA_IS_TANIMI_2026-12-10.md (d7da7df)",
                         "sabitler": {"baslangic": PA_BASLANGIC, "alim": PA_ALIM, "yuva": PA_YUVA, "maliyet": PA_MALIYET,
                                      "tohum_n": PA_TOHUM_N, "tohum_taban": PA_TOHUM_TABAN},
                         "veri": {"islem_C1": V.n, "islem_C2": VC2.n, "ust_uste_C1": pa_ust_uste(d), "ust_uste_C2": pa_ust_uste(d2),
                                  "panel_son": str(tv[son])[:10], "B1_bas": str(tv[b1])[:10], "B2_bas": str(tv[b2])[:10],
                                  "yil_sayisi": yil_sayi},
                         "hep_tut": {"kaynak": "iz_ara7_boll.b7_hep_tut_L (L evreni eşit ağırlık, açılıştan açılışa; yıllık)",
                                     "yillik_getiri": hep},
                         "test": TJ}
    R["A"] = pa_A_tablo(A, hep)
    R["B"] = {}
    for ad in ("B1", "B2"):
        R["B"][ad] = {}
        for (kol, mal), z in B[B["kosu"] == ad].groupby(["kol", "maliyet"]):
            R["B"][ad][f"{kol}|{mal}"] = pa_B_ozet(z, _G["yil_listesi"][ad], yil_sayi[ad], hep)
    R["C"] = {"birlesik": pa_C(A, list(range(2014, 2026))), "2021_2025": pa_C(A, list(range(2021, 2026))),
              "not": "2026 kısmi yıl C'ye girmedi (yıllık oran tam yıl ister)"}
    # D duyarlılık özeti
    R["D"] = {"A": [{"yil": r["yil"], "maliyet": r["maliyet"], "yil_sonu_toplam": r["yil_sonu_toplam"]}
                    for r in R["A"] if r["kol"] == "V1-R"],
              "B2": {k: v for k, v in R["B"]["B2"].items() if k.startswith("V1-R")}}
    # T6
    z = A[(A["kosu"] == "A") & (A["kol"] == "V0-R") & (A["maliyet"] == PA_MALIYET) & (A["yil"].between(2021, 2025))]
    med = z.groupby("yil")["kz"].median()
    R["T6"] = {"V0R_2021_2025_yillik_ortanca_kar_payi": {int(k): float(v / PA_BASLANGIC) for k, v in med.items()},
               "ortalama": float(med.mean() / PA_BASLANGIC), "c389_taban": "yılda yaklaşık %4 - 5 (bileşik, yuva tanımı farklı)"}
    z26 = A[(A["kosu"] == "A") & (A["kol"] == "V0-R") & (A["maliyet"] == PA_MALIYET) & (A["yil"] == 2026)]
    R["T6"]["2026_kismi_ortanca_kar_payi"] = float(z26["kz"].median() / PA_BASLANGIC)

    # makine kolları
    T5 = TJ["T5"]
    R["makine"] = {"C1": {"durum": "KOŞMADI: T5 eşleşme payı %.2f < %%99 (iş tanımı: dur ve raporla)" % (100 * T5["pay"]),
                          "T5": T5}}
    # EK: C2 (makinenin eğitildiği işlem kümesi; iş tanımı dışı bilgi)
    t = pd.read_parquet(PA_TAHMIN, columns=["sembol", "sinyal_gunu", "bolme", "tahmin_M-B", "tahmin_M-C"])
    t["sinyal_gunu"] = pd.to_datetime(t["sinyal_gunu"])
    t = t[t["bolme"] == "sinama"]
    k2 = pd.DataFrame({"sembol": VC2.sembol, "sinyal_gunu": pd.to_datetime(VC2.sinyal), "_i": np.arange(VC2.n)})
    mm = k2.merge(t, on=["sembol", "sinyal_gunu"], how="left").sort_values("_i")
    sin_m = (VC2.g >= b2)
    es_pay = float(mm["tahmin_M-C"].notna().to_numpy()[sin_m].mean())
    ek: Dict[str, Any] = {"aciklama": "İŞ TANIMI DIŞI BİLGİ (SAPMA-EK): makine puanı Ç387'de C2 (YAKIN) işlemleri için üretildi; "
                                      "aynı para kuralı C2 işlemleriyle 2021+ koşuldu. C1 sonuçlarıyla karıştırılmaz.",
                          "C2_sinama_eslesme_payi": es_pay}
    ek["A_V1R"] = pa_A_tablo(AE, hep, kosu="EK_C2_A")
    ek["B2_V1R"] = pa_B_ozet(BE, _G["yil_listesi"]["B2"], yil_sayi["B2"], hep)
    ek["makine"] = {}
    for ad in ("M-C", "M-B"):
        puan = mm[f"tahmin_{ad}"].to_numpy(float)
        s = pa_sira_puan(VC2, puan, PA_MAKINE_TOHUM)
        yt = []
        for y, (bas, sn) in yil_aralik.items():
            if y < 2021:
                continue
            o = pa_sim(VC2, s, bas, sn, "V1")
            yt.append({"yil": y, "kismi": y == 2026, **{k: o[k] for k in ("toplam_son", "kz", "n_kapali", "n_kar", "kar_payi",
                                                                          "kar_top", "zarar_top", "en_buyuk_zarar", "en_dusuk",
                                                                          "D", "N", "doluluk")},
                       "hep_tut_dolar": PA_BASLANGIC * (1 + hep[y])})
        o = pa_sim(VC2, s, b2, son, "V1", yil_son_satir=ys)
        ek["makine"][f"V1-({ad})"] = {"A": yt, "B2": pa_B_tek(o, _G["yil_listesi"]["B2"], yil_sayi["B2"])}
    R["EK_C2"] = ek

    # günlük kayıtlar (V1-R tohum 0)
    s0 = pa_sira_rastgele(V, PA_TOHUM_TABAN)
    b24, s24 = yil_aralik[2024]
    o = pa_sim(V, s0, b24, s24, "V1", gunluk_kayit=True, tarih=tv)
    pd.DataFrame(o["_kayit"]).to_csv(PA_GUNLUK_2024, index=False)
    o = pa_sim(V, s0, b2, son, "V1", gunluk_kayit=True, tarih=tv)
    pd.DataFrame(o["_kayit"]).to_csv(PA_GUNLUK_B2, index=False)
    # K11: iki hücre bağımsız yeniden üretim (günlük kayıttan)
    g24 = pd.read_csv(PA_GUNLUK_2024)
    sat = g24[g24["islem"].str.startswith("SAT")]
    r0 = A[(A["kosu"] == "A") & (A["kol"] == "V1-R") & (A["maliyet"] == PA_MALIYET) & (A["yil"] == 2024) & (A["tohum"] == 0)].iloc[0]
    R["yeniden_uretim"] = {"V1R_t0_2024_kapali_islem_kayit": int(len(sat)), "tablo": int(r0["n_kapali"]),
                           "V1R_t0_2024_karli_kayit": int((sat["tahsilat"] > PA_ALIM).sum()), "tablo_karli": int(r0["n_kar"]),
                           "V1R_t0_2024_D_kayit": float(g24["D"].iloc[-1]), "tablo_D": float(r0["D"]),
                           "tutuyor": bool(len(sat) == r0["n_kapali"] and (sat["tahsilat"] > PA_ALIM).sum() == r0["n_kar"]
                                           and abs(g24["D"].iloc[-1] - r0["D"]) < 1e-9)}
    R["dosyalar"] = {"tohum_yil_kol": PA_TABLO_PQ, "surekli_yilsonu": PA_B_PQ, "gunluk_2024": PA_GUNLUK_2024,
                     "gunluk_B2": PA_GUNLUK_B2}
    R["sure_sn"] = round(time.time() - t0, 1)
    with open(PA_SONUC, "w", encoding="utf-8") as f:
        json.dump(pa_json(R), f, ensure_ascii=False, indent=1)
    pa_log.info("kos bitti (%.0f sn) -> %s", R["sure_sn"], PA_SONUC)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_pa(_once=_CK_ONCE_PA, _dosya="iz_ara7_para.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_PA", {})
    atla = ("_CK_ONCE_PA", "_CK_KAYIT_PA", "_cakisma_kontrol_pa", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "mp", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "_v")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_pa()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 — Bollinger kuralı para hesabı")
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(PA_DIR, exist_ok=True)
    try:
        sonuc = {"test": pa_cmd_test, "kos": pa_cmd_kos}[a.komut]()
    except Exception:
        pa_log.exception("komut başarısız: %s", a.komut)
        return 1
    if a.komut == "test":
        print(json.dumps(pa_json({k: sonuc[k] for k in ("T1", "T2", "T3", "T4", "T5", "gecti", "makine_kolu_C1")}),
                         ensure_ascii=False)[:6000])
    else:
        print(f"kos bitti -> {PA_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
