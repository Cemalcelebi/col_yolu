# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin_sonra_abd.py - ZEMİN v3 BÖLGESİNDEN SONRASI, ABD, geçmiş dönemler (ölçüm) - 7 Aralık 2026

Ön kayıt (commit'li cd3c70b, BAĞLAYICI, DEĞİŞMEZ): arastirma_cikti/oneri/ZEMIN_SONRA_ABD_ON_KAYIT_2026-12-07.md
Dedektör: kucuk_mum_zemin3.py (Z3) AYNEN (z3_hazirla(d, False) -> z3_seriler -> z3_sw -> z3_tara); haftalıkta en az 5 mum
kucuk_mum_zemin_tara_abd.zta_bolge_n bağlam yöneticisiyle (modüller DEĞİŞMEZ). Bu dosya yalnız olay türetme (G ilk görüş, Ç çıkış),
eş grubu, sıra ölçüsü, plasebo, kalibrasyon, levha ve raporu taşır.

Olay: G = z3_tara 'ilk_gecerli' mumu; Ç = kapanışta geçerli bölgenin kapandığı mum tc (z3_tara durumundan: bölgenin artık sürmediği ilk
mum); YUKARI C[tc] > hi, AŞAĞI C[tc] < lo, SÜRE (kutuda ve tc - son küçük >= 20), DİĞER.
Ölçü: z_h = ln(C[t + h] / O[t + 1]) / (sigma x kök h); SIRA = kendi eşleri içinde yüzdelik sıra - 0,50 (eşitlikte yarım).

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çalışma klasörü KM_SCR/zemin_sonra_abd/):
  python arastirma_cikti/oneri/kucuk_mum_zemin_sonra_abd.py test | indir | olay | levha | kalibre | plasebo | olc | rapor [--pazar BIST]
EXIT: 0 tamam; 1 hata; 2 indirme başarısı < %80; 3 kapı (test / plasebo / kalibrasyon / kontrol) kapalı.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import json
import logging
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time
import traceback
import zlib
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_ZS = {k: id(v) for k, v in globals().items()}

try:
    _ZS_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZS_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin_sonra_abd.py"))
ZS_KLASOR = os.path.dirname(_ZS_DOSYA)
ZS_KOK = os.path.dirname(os.path.dirname(ZS_KLASOR))
for _p in (ZS_KOK, ZS_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin_tara_abd as ZTA   # noqa: E402  (DEĞİŞTİRİLMEZ; evren, indirme, zta_bolge_n, zta_b90)
Z3 = ZTA.Z3                               # kucuk_mum_zemin3 (DEĞİŞTİRİLMEZ)
ZM = ZTA.ZM
ZT = ZTA.ZT

ZS_SURUM = "kucuk_mum_zemin_sonra_abd 1.0 (2026-12-07; ön kayıt cd3c70b)"
ZS_ONKAYIT = os.path.join(ZS_KLASOR, "ZEMIN_SONRA_ABD_ON_KAYIT_2026-12-07.md")
ZS_DEVRALMA = os.path.join(ZS_KLASOR, "kucuk_mum_devralma.csv")
ZS_E: Dict[str, Any] = {
    "veri_bas": "2013-01-01", "kesim": "2026-08-31", "olay_bas": "2016-01-01", "basari_min": 0.80,
    "likit_min": 5e6, "likit_gun": 20,
    "sig_n": {"gunluk": 250, "haftalik": 104}, "sig_min": {"gunluk": 60, "haftalik": 52},
    "mom_n": {"gunluk": 60, "haftalik": 26}, "dis_n": {"gunluk": 60, "haftalik": 26},
    "sqz_k": 20, "sqz_u": 250, "sqz_min": 60,
    "ufuk": [5, 15, 30, 60], "h": 15, "tekil": 15,
    "bayrak_once": 10, "bayrak_sic": 0.10, "bayrak_bant": 0.03,
    "es_min": 5, "bes": 5, "boot": 2000, "tohum": 20261207, "plasebo_n": 200, "p2_uzak": 60,
    "dip_n": 250, "dip_k": 0.30, "bariz": 0.25, "cerceve": {"gunluk": 90, "haftalik": 60},
    "olas_n": 60, "olas_e": 0.20, "y_n": 250, "abs_e": 0.10, "abs_x": 0.15, "etki": 0.05,
    "kal_sert": [1.00, 1.15, 1.25, 1.50], "kal_yon": {"gunluk": [0.0, 0.03, 0.05], "haftalik": [0.0, 0.05, 0.10]},
    "kal_hedef": 0.80, "ya_max": 0.05, "p1_pay": 0.10, "p1_yan": 0.005, "hucre_min": 30,
    "donem": [("2016-19", "2016-01-01", "2019-12-31"), ("2020-22", "2020-01-01", "2022-12-31"), ("2023", "2023-01-01", "2023-12-31"),
              ("2024-26", "2024-01-01", "2026-12-31")],
    "levha_n": 12, "kesme_n": 200, "test_hisse": 50, "is_n": 4, "km": 1000.0, "kirp": 400.0,
}
ZS_PERLER = {"gunluk": ("gunluk", 10), "haftalik": ("haftalik", 5), "haftalik10": ("haftalik", 10)}   # ad -> (seri, en az mum)
ZS_SATIRLAR = [("P1", "G", None, "sert"), ("P2", "C", ("YUKARI", "ASAGI"), "sert"), ("P3", "C", ("YUKARI",), "yon"),
               ("P4", "C", ("ASAGI",), "yonters"), ("P5", "G", None, "yon")]
ZS_YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", ".claude",
            "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/oneri/kucuk_mum_devralma.csv",
            "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json", "arastirma_cikti/oneri/ZEMIN_SONRA_ABD_ON_KAYIT_2026-12-07.md",
            "arastirma_cikti/oneri/kucuk_mum_zemin3.py", "arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py",
            "arastirma_cikti/oneri/kucuk_mum_zemin_tara.py", "arastirma_cikti/oneri/kucuk_mum_zemin.py",
            "arastirma_cikti/oneri/kucuk_mum_haftalik.py"]


def zs_yollar(pazar: str = "ABD") -> Dict[str, str]:
    scr = os.path.join(ZM.ZM_SCR, "zemin_sonra_abd")
    if pazar == "ABD":
        cik = os.path.join(ZS_KLASOR, "zemin_sonra_abd")
        ic = scr
        fiyat = os.path.join(scr, "fiyat_2013.pkl")
    else:
        cik = os.path.join(ZS_KLASOR, "zemin_sonra_abd")
        ic = os.path.join(scr, "bist")
        fiyat = os.path.join(ZM.ZM_SCR, "zemin_tara", "fiyat.pkl")
    os.makedirs(cik, exist_ok=True)
    os.makedirs(ic, exist_ok=True)
    os.makedirs(os.path.join(scr, "levha"), exist_ok=True)
    on = "" if pazar == "ABD" else "bist_"
    return {"scr": scr, "ic": ic, "cik": cik, "fiyat": fiyat, "indir": os.path.join(ic, "indir.json"),
            "test": os.path.join(scr, "zs_test.json"), "olay": os.path.join(ic, "olay.pkl"), "olay_ozet": os.path.join(ic, "olay_ozet.json"),
            "panel": os.path.join(ic, "panel_{per}.pkl"), "kesme": os.path.join(ic, "kesme_yeni.json"),
            "plasebo": os.path.join(cik, f"{on}plasebo.json"), "kalibre": os.path.join(cik, f"{on}kalibrasyon.json"),
            "p2": os.path.join(ic, "plasebo2.pkl"), "olc": os.path.join(ic, "olc.json"),
            "sonuc": os.path.join(cik, "ZEMIN_SONRA_ABD_SONUC.md" if pazar == "ABD" else "ZEMIN_SONRA_BIST_BILGI.md"),
            "ozet": os.path.join(cik, "zemin_sonra_abd_ozet.json" if pazar == "ABD" else "zemin_sonra_bist_bilgi.json"),
            "csv": os.path.join(cik, "zemin_sonra_abd_olaylar.csv.gz" if pazar == "ABD" else "zemin_sonra_bist_olaylar.csv.gz"),
            "levha": os.path.join(scr, "levha"), "anahtar": os.path.join(scr, "levha", "levha_anahtar.json"),
            "ilerleme": os.path.join(scr, "ilerleme.txt"), "log": os.path.join(scr, "zemin_sonra.log")}


log_zs = logging.getLogger("kucuk_mum_zemin_sonra_abd")
if not log_zs.handlers:
    log_zs.setLevel(logging.INFO)
    log_zs.propagate = False
    _fmt_zs = logging.Formatter("%(asctime)s %(levelname)s zemin_sonra: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(zs_yollar()["log"], encoding="utf-8")):
        _h.setFormatter(_fmt_zs)
        log_zs.addHandler(_h)


class ZSHata(RuntimeError):
    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def _zs_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=_zs_ser)
    os.replace(gec, yol)


def _zs_ser(o: Any) -> Any:
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def zs_ilerleme(metin: str, pazar: str = "ABD") -> None:
    with open(zs_yollar(pazar)["ilerleme"], "a", encoding="utf-8") as f:
        f.write(f"{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')} [{pazar}] {metin}\n")


def zs_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZS_YASAK, cwd=ZS_KOK, capture_output=True, text=True, timeout=60)
    return [x for x in r.stdout.splitlines() if x.strip()]


# ============================================================ 1) BÖLGE + KAPANIŞ (Z3 AYNEN; tc durumdan)
def zs_seriler(d_raw: pd.DataFrame) -> Dict[str, Any]:
    """Kesim (2026-08-31) -> tespit serisi (Z3.z3_hazirla(d, False) + z3_seriler) ve ölçüm serisi (z3_seriler; Yahoo düzeltmeli, boşluk
    düzeltmesi YOK). Haftalıkta Cuma'sı kesimi aşan eksik hafta atılır. İki serinin mum dizini aynı olmalı."""
    kes = pd.Timestamp(ZS_E["kesim"])
    d = d_raw[d_raw.index <= kes].sort_index()
    d = d[~d.index.duplicated(keep="last")]
    dd, duz = Z3.z3_hazirla(d, False)
    V = Z3.z3_seriler(dd)
    R = Z3.z3_seriler(d)
    for per in ("gunluk", "haftalik"):
        if per == "haftalik":
            V[per] = V[per][V[per].index <= kes]
            R[per] = R[per][R[per].index <= kes]
        if not V[per].index.equals(R[per].index):
            raise ZSHata(f"tespit / ölçüm dizini farklı ({per})")
    return {"d": d, "V": V, "R": R, "duz": duz}


def zs_tara(x: pd.DataFrame, Vh: pd.DataFrame, bolge_n: int, _sizinti: bool = False) -> Dict[str, Any]:
    with ZTA.zta_bolge_n(bolge_n):
        T = Z3.z3_tara(x, Z3.z3_sw(x.index, Vh), _sizinti)
        T["bolge_n"] = bolge_n
    return T


def zs_kapanis(x: pd.DataFrame, T: Dict[str, Any]) -> None:
    """Kapanış sarmalayıcısı: her kapanmış bölgeye tc (bölgenin sürmediği ilk mum; durumdan), kapanış nedeni ve çıkış türü yazar.
    z3_tara'nın bölge listesine dokunmaz (yalnız alan ekler)."""
    E = Z3.Z3_E
    C = x["Close"].to_numpy(float)
    O = x["Open"].to_numpy(float)
    st = np.array([d[1] if d[0] else -1 for d in T["durum"]], int)
    n = len(st)
    for r in T["bolge"]:
        r["tc"], r["kapanis_neden"], r["cikis"] = None, None, "ACIK" if r["acik"] else None
        if r["acik"]:
            continue
        j = r["e"] + 1
        while j < n and st[j] == r["s"]:
            j += 1
        if j >= n:
            raise ZSHata("kapanmış bölgenin kapanış mumu bulunamadı")
        r["tc"] = j
        kuc = bool(np.isfinite(T["M250"][j]) and T["b"][j] <= T["M250"][j] and T["a"][j] <= E["kucuk_k"] * r["REF"])
        if kuc:
            r["kapanis_neden"] = "sığmadı"
        elif C[j] < r["hi"] - r["LIM"] or C[j] > r["lo"] + r["LIM"]:
            r["kapanis_neden"] = "bant dışı"
        else:
            r["kapanis_neden"] = "bekleme"
        if not r["gecerli"]:
            r["cikis"] = "GECERSIZ"
        elif C[j] > r["hi"]:
            r["cikis"] = "YUKARI"
        elif C[j] < r["lo"]:
            r["cikis"] = "ASAGI"
        elif j - r["e"] >= E["bekle_n"]:
            r["cikis"] = "SURE"
        else:
            r["cikis"] = "DIGER"
        _ = O


def zs_tara_bagimsiz(x: pd.DataFrame, sw: np.ndarray, bolge_n: int) -> List[Dict[str, Any]]:
    """TEST (b) için ikinci yazım: E2 tanımı kucuk_mum_zemin3.py başlığından yeniden yazılmış durum makinesi; tc ve kapanış nedeni
    doğrudan kaydedilir. Üretimde kullanılmaz."""
    E = Z3.Z3_E
    O, H, L, C = (x[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    a = H - L
    b = a / C
    n = len(C)
    ref = np.full(n, np.nan)
    for t in range(20, n):
        ref[t] = np.median(a[t - 20:t])
    m250 = pd.Series(b).rolling(250, min_periods=60).median().to_numpy()

    def kucuk(u: int, R: float) -> bool:
        return bool(np.isfinite(m250[u]) and np.isfinite(R) and b[u] <= m250[u] and a[u] <= 0.5 * R)

    def gecerli(s: int, e: int, k: int) -> bool:
        m = e - s + 1
        if m < bolge_n or k < m / 2:
            return False
        y = m // 2
        return not (y >= 1 and L[s + y:e + 1].min() < L[s:s + y].min() * 0.99)

    out: List[Dict[str, Any]] = []
    cur: Optional[Dict[str, Any]] = None

    def yeni(t: int) -> Optional[Dict[str, Any]]:
        if t < 20 or not np.isfinite(sw[t]) or not kucuk(t, ref[t]):
            return None
        g = {"s": t, "e": t, "k": 1, "REF": ref[t], "LIM": 2.5 * sw[t] * C[t], "lo": min(O[t], C[t]), "hi": max(O[t], C[t]), "ilk": None}
        if gecerli(t, t, 1):
            g["ilk"] = t
        return g

    def bitir(g: Dict[str, Any], tc: Optional[int], neden: Optional[str]) -> None:
        g.update({"tc": tc, "neden": neden, "gecerli": gecerli(g["s"], g["e"], g["k"])})
        out.append(g)

    for t in range(n):
        if cur is None:
            cur = yeni(t)
            continue
        if kucuk(t, cur["REF"]):
            lo2, hi2 = min(cur["lo"], O[t], C[t]), max(cur["hi"], O[t], C[t])
            if hi2 - lo2 <= cur["LIM"]:
                cur.update({"lo": lo2, "hi": hi2, "e": t, "k": cur["k"] + 1})
                if cur["ilk"] is None and gecerli(cur["s"], t, cur["k"]):
                    cur["ilk"] = t
            else:
                bitir(cur, t, "sığmadı")
                cur = yeni(t)
        else:
            if C[t] < cur["hi"] - cur["LIM"] or C[t] > cur["lo"] + cur["LIM"]:
                bitir(cur, t, "bant dışı")
                cur = yeni(t)
            elif t - cur["e"] >= 20:
                bitir(cur, t, "bekleme")
                cur = yeni(t)
    if cur is not None:
        bitir(cur, None, None)
    return out


# ============================================================ 2) ÖLÇÜ DİZİLERİ (ham; yalnız o muma kadarki veri, ileri getiri ayrı)
def _zs_ileri_max(A: np.ndarray, w: int) -> np.ndarray:
    n = len(A)
    out = np.full(n, np.nan)
    if n >= w:
        out[:n - w + 1] = np.lib.stride_tricks.sliding_window_view(A, w).max(axis=1)
    return out


def _zs_ileri_min(A: np.ndarray, w: int) -> np.ndarray:
    n = len(A)
    out = np.full(n, np.nan)
    if n >= w:
        out[:n - w + 1] = np.lib.stride_tricks.sliding_window_view(A, w).min(axis=1)
    return out


def zs_gunluk_yol(g: pd.DataFrame) -> Dict[str, np.ndarray]:
    """Günlük ham seride, i mumunun AÇILIŞINDAN başlayan yol: 60 günde önce +%20 (1) / önce -%20 (-1; aynı gün ikisi = -1) / hiçbiri (0);
    250 günde +%100 ve -%50 görüldü mü; ufuk veride yoksa -9."""
    E = ZS_E
    O, H, L = (g[k].to_numpy(float) for k in ("Open", "High", "Low"))
    n = len(O)
    w = E["olas_n"]
    hit = np.full(n, -9, np.int8)
    if n >= w:
        Hw = np.lib.stride_tricks.sliding_window_view(H, w)
        Lw = np.lib.stride_tricks.sliding_window_view(L, w)
        m = n - w + 1
        up = Hw >= (1 + E["olas_e"]) * O[:m, None]
        dn = Lw <= (1 - E["olas_e"]) * O[:m, None]
        fu = np.where(up.any(1), up.argmax(1), 10 ** 6)
        fd = np.where(dn.any(1), dn.argmax(1), 10 ** 6)
        h = np.zeros(m, np.int8)
        h[fu < fd] = 1
        h[(fd <= fu) & (fd < 10 ** 6)] = -1
        hit[:m] = h
    mx = _zs_ileri_max(H, E["y_n"])
    mn = _zs_ileri_min(L, E["y_n"])
    up100 = np.where(np.isfinite(mx), (mx >= 2.0 * O).astype(np.int8), -9).astype(np.int8)
    dn50 = np.where(np.isfinite(mn), (mn <= 0.5 * O).astype(np.int8), -9).astype(np.int8)
    return {"hit60": hit, "up100": up100, "dn50": dn50}


def zs_olcu(xr: pd.DataFrame, xd: pd.DataFrame, per: str, g_raw: pd.DataFrame, d: pd.DataFrame, gy: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """Her mum t için ölçü dizileri. Geçmiş ölçüler (sigma, momentum, likidite, olay mumu getirisi, sıkışma) yalnız t'ye kadarki veriyle;
    ileri ölçüler (z_h, en uzak nokta, mutlak paylar, yol) t + 1 açılışından."""
    E = ZS_E
    O, H, L, C = (xr[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    n = len(C)
    lr = np.concatenate([[np.nan], np.diff(np.log(C))])
    sig = pd.Series(lr).rolling(E["sig_n"][per], min_periods=E["sig_min"][per]).std().to_numpy()
    Cd = xd["Close"].to_numpy(float)
    Od = xd["Open"].to_numpy(float)
    lrd = np.concatenate([[np.nan], np.diff(np.log(Cd))])
    sigd = pd.Series(lrd).rolling(E["sig_n"][per], min_periods=E["sig_min"][per]).std().to_numpy()
    W = E["mom_n"][per]
    mom = np.full(n, np.nan)
    mom[W:] = np.log(C[W:] / C[:-W])
    b = (H - L) / C
    sqz = (pd.Series(b).rolling(E["sqz_k"], min_periods=E["sqz_k"]).median()
           / pd.Series(b).rolling(E["sqz_u"], min_periods=E["sqz_min"]).median()).to_numpy()
    out: Dict[str, np.ndarray] = {"sig": sig, "mom": mom, "barz": lr / sig, "sqz": sqz}
    for h in E["ufuk"]:
        z = np.full(n, np.nan)
        if n > h:
            z[:n - h] = np.log(C[h:] / O[1:n - h + 1]) / (sig[:n - h] * np.sqrt(h))
        out[f"z{h}"] = z
    h = E["h"]
    zd = np.full(n, np.nan)
    far = np.full(n, np.nan)
    r15 = np.full(n, np.nan)
    exc = np.full(n, np.nan)
    if n > h:
        zd[:n - h] = np.log(Cd[h:] / Od[1:n - h + 1]) / (sigd[:n - h] * np.sqrt(h))
        mxH = _zs_ileri_max(H, h)    # mxH[i] = max H[i .. i + h - 1]
        mnL = _zs_ileri_min(L, h)
        e0 = O[1:n - h + 1]
        up = np.log(mxH[1:n - h + 1] / e0)
        dn = -np.log(mnL[1:n - h + 1] / e0)
        far[:n - h] = np.maximum(up, dn) / (sig[:n - h] * np.sqrt(h))
        r15[:n - h] = C[h:] / e0 - 1
        exc[:n - h] = np.maximum(mxH[1:n - h + 1] / e0 - 1, 1 - mnL[1:n - h + 1] / e0)
    out.update({"z15dd": zd, "far15": far, "r15": r15, "exc15": exc})
    # likidite: son 20 geçerli günlük mumun ham Close x Volume ortancası (mumun son gününe kadar)
    gv = d[(d["Volume"] > 0) & (d["High"] > d["Low"])]
    lq = (gv["Close"] * gv["Volume"]).rolling(E["likit_gun"], min_periods=E["likit_gun"]).median()
    gi = gv.index.to_numpy()
    j = np.searchsorted(gi, xr.index.to_numpy(), side="right") - 1
    liq = np.where(j >= 0, lq.to_numpy()[np.clip(j, 0, None)], np.nan)
    out["liq"] = liq
    # yol (günlük ham seriden): giriş günlük mum = olay mumundan sonraki ilk günlük mum
    gidx = g_raw.index.to_numpy()
    if per == "gunluk":
        ent = np.arange(n) + 1
    else:
        ent = np.searchsorted(gidx, xr.index.to_numpy(), side="right")
    ok = ent < len(gidx)
    for k in ("hit60", "up100", "dn50"):
        v = np.full(n, -9, np.int8)
        v[ok] = gy[k][ent[ok]]
        out[k] = v
    out["giris_tarih"] = np.concatenate([xr.index.to_numpy()[1:], np.array(["NaT"], dtype="datetime64[ns]")])
    out["giris_fiyat"] = np.concatenate([O[1:], [np.nan]])
    return out


# ============================================================ 3) HİSSE: BÖLGE + OLAY + PANEL
def zs_bolge_bilgi(x: pd.DataFrame, T: Dict[str, Any], r: Dict[str, Any], t: int, per: str, gx: pd.DataFrame) -> Dict[str, Any]:
    """Bölgenin t anındaki hali (yalnız t'ye kadarki veri): n, k, kutu (küçük mumların gövdeleri), çerçeve oranı (zta_b90 aynen), DİP."""
    O, C = x["Open"].to_numpy(float), x["Close"].to_numpy(float)
    s = r["s"]
    ki = [i for i in r["kuc_idx"] if i <= t]
    lo = float(min(min(O[i], C[i]) for i in ki))
    hi = float(max(max(O[i], C[i]) for i in ki))
    pseri = "gunluk" if per == "gunluk" else "haftalik"
    W = ZS_E["cerceve"][pseri]
    rng = x["High"].to_numpy(float) - x["Low"].to_numpy(float)
    a0 = max(0, s - W)
    b90 = np.nan
    if s > a0:
        p = float(np.percentile(rng[a0:s], 90))
        b90 = float(np.median(rng[s:t + 1]) / p) if p > 0 else np.nan
    gH = gx["High"].to_numpy(float)
    j = int(np.searchsorted(gx.index.to_numpy(), x.index.to_numpy()[s], side="right"))
    tepe = float(gH[max(0, j - ZS_E["dip_n"]):j].max()) if j > 0 else np.nan
    dip = bool(np.isfinite(tepe) and C[s] <= (1 - ZS_E["dip_k"]) * tepe)
    return {"n": t - s + 1, "k": len(ki), "lo": lo, "hi": hi, "lo_rel": lo / C[t], "hi_rel": hi / C[t], "b90": b90, "dip": dip,
            "tepe_oran": float(C[s] / tepe) if np.isfinite(tepe) and tepe > 0 else np.nan}


def zs_bayrak(Cr: np.ndarray, s: int, t: int) -> bool:
    """Sabit teklif görünümü: bölgenin ilk mumundan önceki 10 mumda tek mumda |ln| >= 0,10 VE [s, t] kapanışları (en yüksek - en düşük) /
    ortanca <= %3 (ham kapanış; yalnız t'ye kadarki veri)."""
    E = ZS_E
    a0 = max(1, s - E["bayrak_once"])
    if s <= a0:
        sic = False
    else:
        sic = bool(np.any(np.abs(np.log(Cr[a0:s] / Cr[a0 - 1:s - 1])) >= E["bayrak_sic"]))
    c = Cr[s:t + 1]
    bant = (c.max() - c.min()) / np.median(c) <= E["bayrak_bant"]
    return bool(sic and bant)


def zs_olaylar_cikar(x: pd.DataFrame, xr: pd.DataFrame, T: Dict[str, Any], per: str, gx: pd.DataFrame,
                     _sizinti: bool = False) -> List[Dict[str, Any]]:
    """Bölge listesinden G ve Ç olayları (tekilleştirme öncesi). _sizinti=True yalnız kesme testinin bilerek geleceğe bakan kopyası:
    G = bölgenin SON halinin geçerliliğiyle (s + en az mum - 1), Ç yönü bir sonraki mumun kapanışıyla."""
    Cr = xr["Close"].to_numpy(float)
    C = x["Close"].to_numpy(float)
    ix = x.index
    out: List[Dict[str, Any]] = []
    for r in T["bolge"]:
        g = r["ilk_gecerli"]
        if _sizinti:
            g = (r["s"] + T["bolge_n"] - 1) if r["gecerli"] and r["s"] + T["bolge_n"] - 1 <= r["e"] else None
        if g is not None:
            B = zs_bolge_bilgi(x, T, r, g, per, gx)
            out.append({"tur": "G", "yon": "", "t": int(g), "tarih": ix[g], "s": int(r["s"]), "ilk": ix[r["s"]], **B,
                        "bayrak": zs_bayrak(Cr, r["s"], g), "bolge_cikis": r["cikis"],
                        "g_cikis_mum": (int(r["tc"]) - int(g)) if r["tc"] is not None else None,
                        "n_son": int(r["n"]), "k_son": int(r["k"])})
        if r["tc"] is not None and r["gecerli"]:
            tc = int(r["tc"])
            yon = r["cikis"]
            if _sizinti:
                cc = C[tc + 1] if tc + 1 < len(C) else np.nan
                yon = "YUKARI" if cc > r["hi"] else ("ASAGI" if cc < r["lo"] else ("SURE" if tc - r["e"] >= Z3.Z3_E["bekle_n"] else "DIGER"))
            O_, C_ = x["Open"].to_numpy(float), C
            k_idx = r["kuc_idx"]
            lo = float(min(min(O_[i], C_[i]) for i in k_idx))
            hi = float(max(max(O_[i], C_[i]) for i in k_idx))
            pseri = "gunluk" if per == "gunluk" else "haftalik"
            W = ZS_E["cerceve"][pseri]
            rng = x["High"].to_numpy(float) - x["Low"].to_numpy(float)
            s = r["s"]
            a0 = max(0, s - W)
            b90 = np.nan
            if s > a0:
                p = float(np.percentile(rng[a0:s], 90))
                b90 = float(np.median(rng[s:r["e"] + 1]) / p) if p > 0 else np.nan
            Bd = zs_bolge_bilgi(x, T, r, r["e"], per, gx)
            out.append({"tur": "C", "yon": yon, "t": tc, "tarih": ix[tc], "s": int(s), "ilk": ix[s], "n": int(r["n"]), "k": int(r["k"]),
                        "lo": lo, "hi": hi, "lo_rel": lo / C[tc], "hi_rel": hi / C[tc], "b90": b90, "dip": Bd["dip"], "tepe_oran": Bd["tepe_oran"],
                        "bayrak": zs_bayrak(Cr, s, tc), "bolge_cikis": r["cikis"], "g_cikis_mum": None, "n_son": int(r["n"]),
                        "k_son": int(r["k"]), "kapanis_neden": r["kapanis_neden"], "son_kucukten": int(tc - r["e"])})
    return out


def zs_tekil(ol: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Aynı hisse, aynı periyot, aynı tür (G / Ç): bir önceki TUTULAN olaya 15 mumdan yakın olay atılır."""
    out: List[Dict[str, Any]] = []
    for tur in ("G", "C"):
        son = -10 ** 9
        for o in sorted([o for o in ol if o["tur"] == tur], key=lambda o: o["t"]):
            if o["t"] - son >= ZS_E["tekil"]:
                out.append(o)
                son = o["t"]
            else:
                o2 = dict(o, tekil_atildi=True)
                out.append(o2)
    return out


def zs_parcalar(S: Dict[str, Any]) -> List[Tuple[Optional[pd.Timestamp], Optional[pd.Timestamp], Dict[str, Any]]]:
    """GERÇEK ZAMAN SEGMENTLERİ: Z3.z3_hazirla düzeltmesi sondan başa zincirlenir; t'den sonraki bir düzeltme t'den önceki bütün mumları
    aynı f ile çarpar. Oransal tanım bundan etkilenmez, ama kayan nokta eşitliklerinde (fiyat adımı kaba hissede a = 0,5 x REF gibi)
    karar değişebilir (test (c) ilk koşusunda 134 olayda 4 fark). Bu yüzden düzeltme günleri g1 < g2 < ... sınır alınır: [g_j, g_j+1)
    aralığındaki her mumun kararı, veri g_j+1'den ÖNCE kesilmiş seriden okunur (o aralıkta gerçek zamanlı kesik seriyle aynı ölçek)."""
    gunler = sorted({z["tarih"] for z in S["duz"] if z.get("f") is not None})
    out = []
    for j in range(len(gunler) + 1):
        son = gunler[j] if j < len(gunler) else None
        bas = gunler[j - 1] if j > 0 else None
        Sj = S if son is None else zs_seriler(S["d"][S["d"].index < son])
        out.append((bas, son, Sj))
    return out


def zs_hisse(d_raw: pd.DataFrame, perler: Tuple[str, ...] = ("gunluk", "haftalik", "haftalik10"), panel: bool = True,
             _sizinti: bool = False) -> Dict[str, Any]:
    """Bir hisse: seriler -> her periyotta bölge + olay + (isteğe bağlı) panel dizileri. Tespit gerçek zaman segmentleriyle (zs_parcalar)."""
    S = zs_seriler(d_raw)
    V, R, d = S["V"], S["R"], S["d"]
    gy = zs_gunluk_yol(R["gunluk"])
    PR = zs_parcalar(S)
    out: Dict[str, Any] = {"duz_n": len(PR) - 1, "per": {}}
    olay_bas = pd.Timestamp(ZS_E["olay_bas"])
    for ad in perler:
        pseri, bn = ZS_PERLER[ad]
        x, xr = V[pseri], R[pseri]
        if len(x) < 30:
            out["per"][ad] = {"olay": [], "panel": None, "bolge": []}
            continue
        n = len(x)
        flag = np.zeros(n, bool)
        ol: List[Dict[str, Any]] = []
        T_son = None
        for bas, son, Sj in PR:
            xj = Sj["V"][pseri]
            if len(xj) == 0:
                continue
            Tj = zs_tara(xj, Sj["V"]["haftalik"], bn, _sizinti=False)
            zs_kapanis(xj, Tj)
            ixj = xj.index
            mseg = np.ones(len(xj), bool)
            if bas is not None:
                mseg &= ixj >= bas
            if son is not None:
                mseg &= ixj < son
            fj = np.array([bool(q[0] and q[4]) for q in Tj["durum"]], bool)
            flag[:len(xj)][mseg] = fj[mseg]
            for o in zs_olaylar_cikar(xj, xr.iloc[:len(xj)], Tj, ad, Sj["V"]["gunluk"], _sizinti):
                if mseg[o["t"]]:
                    ol.append(o)
            if son is None:
                T_son = Tj
        # G olayının bölgesinin sonu (bilgi; tam seriden, aynı bölge başı)
        tam = {r["s"]: r for r in T_son["bolge"]} if T_son is not None else {}
        for o in ol:
            if o["tur"] == "G":
                r = tam.get(o["s"])
                o["bolge_cikis"] = r["cikis"] if r is not None else "BILINMIYOR"
                o["g_cikis_mum"] = (int(r["tc"]) - o["t"]) if (r is not None and r["tc"] is not None) else None
                o["n_son"] = int(r["n"]) if r is not None else None
                o["k_son"] = int(r["k"]) if r is not None else None
        P = zs_olcu(xr, x, pseri, R["gunluk"], d, gy) if (panel or ol) else None
        W = ZS_E["dis_n"][pseri]
        excl = pd.Series(flag.astype(float)).rolling(W, min_periods=1).max().to_numpy() > 0
        U = ZS_E["p2_uzak"]
        fz = np.flatnonzero(flag)
        p2ok = np.ones(n, bool)
        if len(fz):
            idx = np.arange(n)
            j = np.searchsorted(fz, idx)
            sag = np.where(j < len(fz), fz[np.clip(j, 0, len(fz) - 1)] - idx, 10 ** 9)
            sol = np.where(j > 0, idx - fz[np.clip(j - 1, 0, len(fz) - 1)], 10 ** 9)
            p2ok = (sag >= U) & (sol >= U)
        for o in ol:
            t = o["t"]
            for k, v in P.items():
                o[k] = v[t]
            o["excl"] = bool(excl[t])
        ol = [o for o in ol if o["tarih"] >= olay_bas]
        ol = zs_tekil(ol)
        pan = None
        if panel:
            m = x.index >= olay_bas
            pan = {k: v[m] for k, v in P.items() if k not in ("giris_tarih", "giris_fiyat")}
            pan.update({"tarih": x.index.to_numpy()[m], "flag": flag[m], "excl": excl[m], "p2ok": p2ok[m]})
        out["per"][ad] = {"olay": ol, "panel": pan}
    return out


# ============================================================ 4) SIRA MOTORU (vektörel; eşitlikte yarım)
class ZsSira:
    """Havuz (date, hücre) dilimlerinde sıralı anahtar dizisi K = (di x 100 + hücre) x KM + değer. Olayın sırası: eşlerinden küçük + 0,5 x eşit
    / eş sayısı. Havuz üyesinin kendi hücresindeki sırası (bir eksik: kendisi hariç)."""

    def __init__(self, di: np.ndarray, hucre: np.ndarray, deger: np.ndarray):
        E = ZS_E
        ok = np.isfinite(deger) & (hucre >= 0)
        self.kk = (di[ok].astype(np.int64) * 100 + hucre[ok].astype(np.int64)).astype(float)
        v = np.clip(deger[ok], -E["kirp"], E["kirp"])
        K = self.kk * E["km"] + v
        self.K = np.sort(K)

    def say(self, di: np.ndarray, hucre: np.ndarray, deger: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        E = ZS_E
        kk = (di.astype(np.int64) * 100 + hucre.astype(np.int64)).astype(float)
        base = kk * E["km"]
        v = np.clip(np.nan_to_num(deger, nan=0.0), -E["kirp"], E["kirp"])
        st = np.searchsorted(self.K, base - E["km"] / 2, "left")
        en = np.searchsorted(self.K, base + E["km"] / 2, "left")
        lo = np.searchsorted(self.K, base + v, "left")
        hi = np.searchsorted(self.K, base + v, "right")
        return (lo - st).astype(float), (hi - lo).astype(float), (en - st).astype(float)


def zs_sira_olay(motor_s: ZsSira, motor_g: ZsSira, di, h_s, h_g, v) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Olay (havuzda değil): sıkı hücrede >= 5 eş; yoksa gevşek; yoksa NaN. Dönüş: sıra - 0,5; eş sayısı; eş türü (0 yok, 1 sıkı, 2 gevşek)."""
    E = ZS_E
    l1, q1, m1 = motor_s.say(di, h_s, v)
    l2, q2, m2 = motor_g.say(di, h_g, v)
    tur = np.where(m1 >= E["es_min"], 1, np.where(m2 >= E["es_min"], 2, 0))
    less = np.where(tur == 1, l1, l2)
    eq = np.where(tur == 1, q1, q2)
    m = np.where(tur == 1, m1, np.where(tur == 2, m2, 0))
    sira = np.where((tur > 0) & np.isfinite(v), (less + 0.5 * eq) / np.maximum(m, 1) - 0.5, np.nan)
    return sira, m, tur


def zs_sira_uye(motor_s: ZsSira, motor_g: ZsSira, di, h_s, h_g, v_kendi, v_yeni=None) -> np.ndarray:
    """Havuz üyesi (kendisi hariç): v_yeni verilirse (kalibrasyon) üyenin değeri v_yeni'ye taşınmış sayılır; kendi eski değeri dizide
    olduğu için çıkarılır (v_kendi < v_yeni -> küçükten bir eksik; eşitse eşitten bir eksik)."""
    E = ZS_E
    vy = v_kendi if v_yeni is None else v_yeni
    vk = np.clip(v_kendi, -E["kirp"], E["kirp"])
    vyk = np.clip(vy, -E["kirp"], E["kirp"])
    res = []
    for M, h in ((motor_s, h_s), (motor_g, h_g)):
        l, q, m = M.say(di, h, vy)
        l = l - (vk < vyk)
        q = q - (vk == vyk)
        res.append((l, q, m - 1))
    (l1, q1, m1), (l2, q2, m2) = res
    tur = np.where(m1 >= E["es_min"], 1, np.where(m2 >= E["es_min"], 2, 0))
    less = np.where(tur == 1, l1, l2)
    eq = np.where(tur == 1, q1, q2)
    m = np.where(tur == 1, m1, m2)
    return np.where((tur > 0) & np.isfinite(vy), (less + 0.5 * eq) / np.maximum(m, 1) - 0.5, np.nan)


# ============================================================ 5) BİRLEŞİK KARAR (2 Aralık kuralı; ay kümeli bootstrap)
def zs_boot_agirlik(ay: np.ndarray, B: int, tohum: int) -> Tuple[np.ndarray, np.ndarray]:
    """Ay kümeleri: (B x küme) çok terimli ağırlık matrisi + her olayın küme numarası."""
    u, inv = np.unique(ay, return_inverse=True)
    rng = np.random.default_rng(tohum)
    Wm = rng.multinomial(len(u), np.full(len(u), 1.0 / len(u)), size=B).astype(float)
    return Wm, inv


def zs_boot(sira: np.ndarray, ay: np.ndarray, B: Optional[int] = None, tohum: Optional[int] = None) -> Dict[str, Any]:
    E = ZS_E
    B = B or E["boot"]
    ok = np.isfinite(sira)
    s, a = sira[ok], ay[ok]
    if len(s) == 0:
        return {"n": 0, "ort": np.nan, "a95": [np.nan, np.nan], "a995": [np.nan, np.nan], "se": np.nan, "medyan": np.nan, "ay": 0}
    Wm, inv = zs_boot_agirlik(a, B, E["tohum"] if tohum is None else tohum)
    S = np.bincount(inv, weights=s)
    N = np.bincount(inv).astype(float)
    m = (Wm @ S) / np.maximum(Wm @ N, 1e-12)
    return {"n": int(len(s)), "ort": float(s.mean()), "medyan": float(np.median(s)), "a95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))],
            "a995": [float(np.percentile(m, 0.25)), float(np.percentile(m, 99.75))], "se": float(m.std(ddof=1)), "ay": int(len(S))}


def zs_donem(tarih: np.ndarray) -> np.ndarray:
    t = pd.DatetimeIndex(tarih)
    out = np.array([""] * len(t), dtype=object)
    for ad, a, b in ZS_E["donem"]:
        out[(t >= pd.Timestamp(a)) & (t <= pd.Timestamp(b))] = ad
    return out


def zs_karar(sira: np.ndarray, tarih: np.ndarray, p2_fark: Optional[Dict[str, Any]] = None, kal_yakala: Optional[float] = None) -> Dict[str, Any]:
    E = ZS_E
    ay = pd.DatetimeIndex(tarih).to_period("M").astype(str).to_numpy()
    don = zs_donem(tarih)
    Bt = zs_boot(sira, ay)
    hucre = {}
    ters = []
    for ad, _, _ in E["donem"]:
        m = don == ad
        Bh = zs_boot(sira[m], ay[m])
        hucre[ad] = Bh
        if Bh["n"] >= E["hucre_min"] and np.isfinite(Bh["a95"][1]) and Bh["a95"][1] < 0:
            ters.append(ad)
    gec = [h for h in hucre.values() if h["n"] > 0 and np.isfinite(h["se"])]
    donemsel, zmax = False, np.nan
    if len(gec) >= 2:
        hi = max(gec, key=lambda h: h["ort"])
        lo = min(gec, key=lambda h: h["ort"])
        se = np.sqrt(hi["se"] ** 2 + lo["se"] ** 2)
        zmax = float((hi["ort"] - lo["ort"]) / se) if se > 0 else np.nan
        donemsel = bool(np.isfinite(zmax) and zmax >= 1.96)
    lo95, hi95 = Bt["a95"]
    if Bt["n"] == 0:
        et = "OLAY YOK"
    elif lo95 > 0 and not ters:
        if p2_fark is not None and not (np.isfinite(p2_fark.get("a95", [np.nan])[0]) and p2_fark["a95"][0] > 0):
            et = "ADAY DEĞİL (şirket türü şartı: olay - aynı şirket olaysız gün farkı alt ucu <= 0)"
        else:
            et = "ADAY" if Bt["a995"][0] > 0 else "ZAYIF ADAY"
    elif hi95 < 0:
        et = "TERS"
    elif hi95 < E["etki"]:
        et = "TUTMADI"
    else:
        et = "ÖLÇÜLEMEDİ"
    if et == "TUTMADI" and kal_yakala is not None and kal_yakala < E["kal_hedef"]:
        et = "ÖLÇÜLEMEDİ (kalibrasyon: 1,25 / +%5 yakalama < %80)"
    if et in ("ADAY", "ZAYIF ADAY") and donemsel:
        et += " (DÖNEMSEL)"
    return {"birlesik": Bt, "hucre": hucre, "ters_hucre": ters, "donemsel_z": zmax, "donemsel": donemsel, "etiket": et}


# ============================================================ 6) VERİ
@contextlib.contextmanager
def _zs_veri_bas(bas: str):
    eski = ZTA.ZTA_E["veri_bas"]
    ZTA.ZTA_E["veri_bas"] = bas
    try:
        yield
    finally:
        ZTA.ZTA_E["veri_bas"] = eski


def zs_indir() -> Dict[str, Any]:
    """ABD evreni (ZTA.zta_evren aynen: SEC evren_ham.csv - fon / ETF) -> Yahoo günlük 2013-01-01'den (ZTA'nın toplu indirme yolu aynen,
    yalnız başlangıç tarihi bağlamla 2013), kesim 2026-08-31. Başarı < %80 -> EXIT 2."""
    Y = zs_yollar()
    t0 = time.time()
    ev, EV = ZTA.zta_evren()
    veri: Dict[str, pd.DataFrame] = {}
    P = ZTA.ZTA_E["parti"]
    with _zs_veri_bas(ZS_E["veri_bas"]):
        for i in range(0, len(ev), P):
            parca = ev[i:i + P]
            V = ZTA._zta_yf(parca, ZS_E["kesim"])
            for t in [t for t in parca if t not in V]:
                V1 = ZTA._zta_yf([t], ZS_E["kesim"])
                if t in V1:
                    V[t] = V1[t]
            veri.update(V)
            log_zs.info("indir: parça %d / %d, başarılı %d", i // P + 1, (len(ev) + P - 1) // P, len(veri))
    gec = Y["fiyat"] + ".yaziliyor"
    pd.to_pickle({"veri": veri, "evren": EV, "kesim": ZS_E["kesim"], "veri_bas": ZS_E["veri_bas"]}, gec)
    os.replace(gec, Y["fiyat"])
    bas = len(veri) / max(1, len(ev))
    ilk = pd.Series({s: d.index[0] for s, d in veri.items()})
    R = {"surum": ZS_SURUM, **EV, "deneme": len(ev), "basarili": len(veri), "basari_payi": bas,
         "2016_oncesi_baslayan": int((ilk < pd.Timestamp("2016-01-01")).sum()), "sure_sn": round(time.time() - t0, 1),
         "fiyat_sha": ZM._zm_sha(Y["fiyat"])}
    _zs_json(Y["indir"], R)
    if bas < ZS_E["basari_min"]:
        raise ZSHata(f"indirme başarısı {bas:.3f} < {ZS_E['basari_min']}", 2)
    return R


def zs_devralma() -> Dict[str, pd.Timestamp]:
    T = pd.read_csv(ZS_DEVRALMA, dtype=str, keep_default_na=False)
    T = T[T["pazar"].str.strip().str.upper() == "ABD"]
    out = {}
    for _, r in T.iterrows():
        il = r["ilan_tarihi"].strip()
        out[r["sembol"].strip().upper()] = pd.Timestamp(il) if il else pd.Timestamp(r["teyit_tarihi"].strip())
    return out


# ============================================================ 7) OLAY KOMUTU (bütün evren; paralel)
_ZS_VERI: Dict[str, pd.DataFrame] = {}


def _zs_is(s: str) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
    try:
        return s, zs_hisse(_ZS_VERI[s]), None
    except Exception as e:  # noqa: BLE001
        return s, None, f"{type(e).__name__}: {str(e)[:200]}"


def zs_olay(pazar: str = "ABD") -> Dict[str, Any]:
    global _ZS_VERI
    Y = zs_yollar(pazar)
    _zs_test_kapi()
    if not os.path.exists(Y["fiyat"]):
        raise ZSHata("önce `indir`", 3)
    F = pd.read_pickle(Y["fiyat"])
    _ZS_VERI = F["veri"]
    if pazar != "ABD":
        _ZS_VERI = {s: d for s, d in F["veri"].items() if len(d)}
    semboller = sorted(_ZS_VERI)
    devr = zs_devralma() if pazar == "ABD" else {}
    t0 = time.time()
    sonuc: Dict[str, Dict[str, Any]] = {}
    hata: Dict[str, str] = {}
    ctx = mp.get_context("fork")
    with ctx.Pool(ZS_E["is_n"]) as havuz:
        for i, (s, H, h) in enumerate(havuz.imap_unordered(_zs_is, semboller, chunksize=8), 1):
            if h:
                hata[s] = h
            else:
                sonuc[s] = H
            if i % 250 == 0:
                log_zs.info("olay: %d / %d (%.0f sn)", i, len(semboller), time.time() - t0)
    sid = {s: i for i, s in enumerate(sorted(sonuc))}
    olaylar: List[Dict[str, Any]] = []
    bitis: List[Dict[str, Any]] = []
    for ad in ZS_PERLER:
        parcalar = []
        for s in sorted(sonuc):
            Pp = sonuc[s]["per"].get(ad)
            if Pp is None:
                continue
            for o in Pp["olay"]:
                olaylar.append({"periyot": ad, "hisse": s, "sid": sid[s], **o})
            pan = Pp["panel"]
            if pan is not None and len(pan["tarih"]):
                df = pd.DataFrame(pan)
                df["sid"] = sid[s]
                parcalar.append(df)
        PN = pd.concat(parcalar, ignore_index=True)
        PN["devralma"] = False
        for s, il in devr.items():
            if s in sid:
                PN.loc[(PN["sid"] == sid[s]) & (PN["tarih"] > il), "devralma"] = True
        pd.to_pickle(PN, Y["panel"].format(per=ad))
        log_zs.info("panel %s: %d satır", ad, len(PN))
        del PN
    OL = pd.DataFrame(olaylar)
    OL["devralma"] = [bool(h in devr and t > devr[h]) for h, t in zip(OL["hisse"], OL["tarih"])]
    OL["tekil_atildi"] = OL.get("tekil_atildi", pd.Series(False, index=OL.index)).fillna(False).astype(bool)
    OL["likit"] = (OL["liq"].astype(float) >= ZS_E["likit_min"]) if pazar == "ABD" else pd.Series(True, index=OL.index)
    OL["ufuk_var"] = np.isfinite(OL["z15"].astype(float)) & np.isfinite(OL["sig"].astype(float))
    OL["donem"] = zs_donem(OL["tarih"].to_numpy())
    pd.to_pickle({"olay": OL, "sid": sid, "hata": hata, "devralma": {k: str(v.date()) for k, v in devr.items()}}, Y["olay"])
    ozet = zs_olay_sayilari(OL)
    R = {"surum": ZS_SURUM, "pazar": pazar, "hisse": len(semboller), "islenen": len(sonuc), "hata": len(hata), "hata_ornek": dict(list(hata.items())[:10]),
         "sure_sn": round(time.time() - t0, 1), "sayilar": ozet}
    _zs_json(Y["olay_ozet"], R)
    # yeni veride kesme testi (200 olay)
    K = zs_kesme(OL, _ZS_VERI, ZS_E["kesme_n"], False)
    Kz = zs_kesme(OL, _ZS_VERI, 60, True)
    _zs_json(Y["kesme"], {"temiz": K, "sizintili": Kz})
    R["kesme_yeni"] = {"temiz_fark": K["fark"], "temiz_n": K["n"], "sizintili_fark": Kz["fark"], "sizintili_n": Kz["n"]}
    _zs_json(Y["olay_ozet"], R)
    if K["fark"] != 0 or Kz["fark"] == 0:
        raise ZSHata(f"yeni veride kesme testi: temiz fark {K['fark']}, sızıntılı fark {Kz['fark']}")
    return R


def zs_karar_maske(OL: pd.DataFrame, per: str, tur: str, yon: Optional[Tuple[str, ...]], bayrak_dahil: bool = False) -> np.ndarray:
    m = (OL["periyot"] == per) & (OL["tur"] == tur) & ~OL["tekil_atildi"] & ~OL["devralma"] & OL["likit"] & OL["ufuk_var"]
    if not bayrak_dahil:
        m &= ~OL["bayrak"]
    if yon is not None:
        m &= OL["yon"].isin(list(yon))
    return m.to_numpy()


def zs_olay_sayilari(OL: pd.DataFrame) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for per in ZS_PERLER:
        for tur, yonler in (("G", [None]), ("C", ["YUKARI", "ASAGI", "SURE", "DIGER"])):
            for y in yonler:
                m = (OL["periyot"] == per) & (OL["tur"] == tur)
                if y:
                    m &= OL["yon"] == y
                a = OL[m]
                ad = f"{per}_{tur}" + (f"_{y}" if y else "")
                k1 = a[~a["tekil_atildi"]]
                k2 = k1[~k1["devralma"]]
                k3 = k2[~k2["bayrak"]]
                k4 = k3[k3["likit"]]
                k5 = k4[k4["ufuk_var"]]
                out[ad] = {"ham": len(a), "tekil_atilan": int(a["tekil_atildi"].sum()), "devralma_atilan": int(k1["devralma"].sum()),
                           "bayrakli_atilan": int(k2["bayrak"].sum()), "likit_degil": int((~k3["likit"]).sum()),
                           "ufuk_yok": int((~k4["ufuk_var"]).sum()), "karar_adayi": len(k5)}
    return out


# ============================================================ 8) KESME TESTİ
def _zs_son_olay(d_kes: pd.DataFrame, per: str, tur: str, _sizinti: bool) -> Optional[Dict[str, Any]]:
    H = zs_hisse(d_kes, (per,), panel=False, _sizinti=_sizinti)
    ol = H["per"][per]["olay"]
    pseri = ZS_PERLER[per][0]
    S = zs_seriler(d_kes)
    son = len(S["V"][pseri]) - 1
    c = [o for o in ol if o["tur"] == tur and o["t"] == son]
    return c[0] if c else None


def zs_kesme(OL: pd.DataFrame, veri: Dict[str, pd.DataFrame], n: int, _sizinti: bool, tohum: int = 20261207) -> Dict[str, Any]:
    """Rastgele n olay (tekil, karar dışı olanlar dahil; günlük + haftalık): ham veri olay mumunun son gününde fiziksel kesilir; kesik
    veriden aynı mumda aynı tür olay, aynı yön, aynı bölge başı, n, k, göreli kutu, sigma, momentum, likidite, bayrak çıkmalı."""
    rng = np.random.default_rng(tohum)
    if _sizinti:
        # sızıntılı kopyanın olayları tam veride sızıntılı kodla yeniden üretilir (aynı hisseler)
        hs = OL[OL["periyot"].isin(["gunluk", "haftalik"])]["hisse"].unique()
        hs = rng.choice(hs, size=min(len(hs), 25), replace=False)
        aday = []
        for h in hs:
            Hh = zs_hisse(veri[h], ("gunluk", "haftalik"), panel=False, _sizinti=True)
            for per in ("gunluk", "haftalik"):
                for o in Hh["per"][per]["olay"]:
                    if not o.get("tekil_atildi"):
                        aday.append({"periyot": per, "hisse": h, **o})
        A = pd.DataFrame(aday)
    else:
        A = OL[OL["periyot"].isin(["gunluk", "haftalik"]) & ~OL["tekil_atildi"]]
    sec = A.iloc[rng.choice(len(A), size=min(n, len(A)), replace=False)]
    fark = []
    alan_tam = ["yon", "s", "n", "k", "bayrak"]
    alan_yak = ["lo_rel", "hi_rel", "sig", "mom", "liq", "barz"]
    for _, o in sec.iterrows():
        d = veri[o["hisse"]]
        kes = o["tarih"]
        k = _zs_son_olay(d[d.index <= kes], o["periyot"], o["tur"], _sizinti)
        if k is None:
            fark.append({"hisse": o["hisse"], "tarih": str(kes.date()), "per": o["periyot"], "tur": o["tur"], "neden": "kesik veride olay yok"})
            continue
        bad = [a for a in alan_tam if k[a] != o[a]]
        for a in alan_yak:
            x1, x2 = float(k[a]), float(o[a])
            if not ((np.isnan(x1) and np.isnan(x2)) or abs(x1 - x2) <= 1e-6 * max(1.0, abs(x2))):
                bad.append(a)
        if bad:
            fark.append({"hisse": o["hisse"], "tarih": str(kes.date()), "per": o["periyot"], "tur": o["tur"], "neden": bad})
    return {"n": int(len(sec)), "fark": len(fark), "ornek": fark[:5], "sizintili": _sizinti,
            "tur_sayi": sec["tur"].value_counts().to_dict(), "per_sayi": sec["periyot"].value_counts().to_dict()}


# ============================================================ 9) HAVUZ / HÜCRE (panel)
def _zs_besli(df: pd.DataFrame, kol: str, maske: np.ndarray) -> np.ndarray:
    """Günün kesitinde beşlik (0..4) yalnız maske satırları arasında; maske dışı -1."""
    v = df[kol].to_numpy(float)
    ok = maske & np.isfinite(v)
    out = np.full(len(df), -1, np.int64)
    s = pd.Series(v[ok]).groupby(df["di"].to_numpy()[ok]).rank(method="first", pct=True).to_numpy()
    out[ok] = np.minimum(4, np.ceil(s * 5).astype(np.int64) - 1)
    return out


def zs_havuz(PN: pd.DataFrame, pazar: str = "ABD") -> Dict[str, Any]:
    """Panel -> gün dizini, beşlikler, havuz maskesi, hücre anahtarları (G: sigma x momentum; Ç: olay mumu getirisi / sigma işaret x dilim x
    sigma; bilgi: gün, sıkışma beşliği)."""
    E = ZS_E
    gunler = np.sort(PN["tarih"].unique())
    PN = PN.copy()
    PN["di"] = np.searchsorted(gunler, PN["tarih"].to_numpy())
    likit = (PN["liq"].to_numpy(float) >= E["likit_min"]) if pazar == "ABD" else np.ones(len(PN), bool)
    sig_ok = np.isfinite(PN["sig"].to_numpy(float))
    sq = _zs_besli(PN, "sig", likit & sig_ok)
    mq = _zs_besli(PN, "mom", likit & sig_ok)
    zq = _zs_besli(PN, "sqz", likit & sig_ok)
    bz = PN["barz"].to_numpy(float)
    isa = (bz >= 0).astype(np.int64)
    dil = np.minimum(3, np.floor(np.abs(np.nan_to_num(bz, nan=0.0)))).astype(np.int64)
    cb = isa * 4 + dil
    havuz = likit & sig_ok & ~PN["excl"].to_numpy(bool) & ~PN["devralma"].to_numpy(bool)
    H = {"gunler": gunler, "di": PN["di"].to_numpy(), "likit": likit, "havuz": havuz,
         "g_s": np.where((sq >= 0) & (mq >= 0), sq * 10 + mq, -1), "g_g": np.where(sq >= 0, sq * 10 + 9, -1),
         "c_s": np.where((sq >= 0) & np.isfinite(bz), cb * 10 + sq, -1), "c_g": np.where(np.isfinite(bz), cb * 10 + 9, -1),
         "a": np.where(sig_ok, 0, -1), "b": np.where(zq >= 0, zq, -1), "p2ok": PN["p2ok"].to_numpy(bool), "sid": PN["sid"].to_numpy()}
    return H


def zs_olay_hucre(OL: pd.DataFrame, PN: pd.DataFrame, H: Dict[str, Any]) -> pd.DataFrame:
    """Her olaya panel satırı (aynı hisse, aynı gün) bağlanır: di ve hücre anahtarları."""
    key_p = PN["sid"].to_numpy().astype(np.int64) * 10 ** 6 + H["di"]
    pos = pd.Series(np.arange(len(PN)), index=key_p)
    di_o = np.searchsorted(H["gunler"], OL["tarih"].to_numpy())
    key_o = OL["sid"].to_numpy().astype(np.int64) * 10 ** 6 + di_o
    j = pos.reindex(key_o).to_numpy()
    if np.isnan(j).any():
        raise ZSHata(f"{int(np.isnan(j).sum())} olayın panel satırı yok")
    j = j.astype(np.int64)
    X = OL.copy()
    X["pj"] = j
    X["di"] = H["di"][j]
    for k in ("g_s", "g_g", "c_s", "c_g", "a", "b"):
        X[k] = H[k][j]
    return X


def zs_deger(df: pd.DataFrame, olcu: str, z: str = "z15") -> np.ndarray:
    v = df[z].to_numpy(float)
    if olcu == "sert":
        return np.abs(v)
    if olcu == "yon":
        return v
    if olcu == "yonters":
        return -v
    raise ZSHata(f"bilinmeyen ölçü {olcu}")


def zs_motor(PN: pd.DataFrame, H: Dict[str, Any], tur: str, olcu: str, z: str = "z15", hucre: Optional[Tuple[str, str]] = None):
    """(sıkı, gevşek) sıra motorları; havuz = bölgesiz likit satırlar, değer sonlu."""
    v = zs_deger(PN, olcu, z)
    hs, hg = hucre or (("g_s", "g_g") if tur == "G" else ("c_s", "c_g"))
    m = H["havuz"] & np.isfinite(v)
    di = H["di"][m]
    return ZsSira(di, H[hs][m], v[m]), ZsSira(di, H[hg][m], v[m]), hs, hg, v


# ============================================================ 10) PLASEBO + KALİBRASYON
def _zs_yukle(pazar: str, per: str) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    Y = zs_yollar(pazar)
    if not os.path.exists(Y["olay"]):
        raise ZSHata("önce `olay`", 3)
    OL = pd.read_pickle(Y["olay"])["olay"]
    PN = pd.read_pickle(Y["panel"].format(per=per))
    H = zs_havuz(PN, pazar)
    X = zs_olay_hucre(OL[OL["periyot"] == per].reset_index(drop=True), PN, H)
    return OL, PN, H, X


def _zs_uye_sira_hepsi(PN, H, tur, olcu, z="z15"):
    Ms, Mg, hs, hg, v = zs_motor(PN, H, tur, olcu, z)
    m = H["havuz"] & np.isfinite(v)
    out = np.full(len(PN), np.nan)
    idx = np.flatnonzero(m)
    out[idx] = zs_sira_uye(Ms, Mg, H["di"][idx], H[hs][idx], H[hg][idx], v[idx])
    return out, (Ms, Mg, hs, hg, v)


def _zs_gun_cek(H: Dict[str, Any], uygun: np.ndarray, di_olay: np.ndarray, R: int, rng: np.random.Generator) -> np.ndarray:
    """Her olay için R kez aynı günden rastgele uygun havuz satırı (satır numarası; yoksa -1)."""
    idx = np.flatnonzero(uygun)
    dsor = H["di"][idx]
    o = np.argsort(dsor, kind="mergesort")
    idx, dsor = idx[o], dsor[o]
    a = np.searchsorted(dsor, di_olay, "left")
    b = np.searchsorted(dsor, di_olay, "right")
    cnt = b - a
    u = rng.random((R, len(di_olay)))
    pick = a[None, :] + np.floor(u * np.maximum(cnt, 1)[None, :]).astype(np.int64)
    out = np.where(cnt[None, :] > 0, idx[np.clip(pick, 0, len(idx) - 1)], -1)
    return out


def _zs_tekrar_ozet(S: np.ndarray, tarih: np.ndarray) -> Dict[str, np.ndarray]:
    """S: (R x olay) sıra; her tekrar için birleşik ort, %95 alt / üst uç (ay kümeli; aynı ağırlık matrisi) + n >= 30 hücre ters mi."""
    E = ZS_E
    ay = pd.DatetimeIndex(tarih).to_period("M").astype(str).to_numpy()
    Wm, inv = zs_boot_agirlik(ay, E["boot"], E["tohum"])
    R = S.shape[0]
    ok = np.isfinite(S)
    Sc = np.zeros((R, Wm.shape[1]))
    Nc = np.zeros((R, Wm.shape[1]))
    for r in range(R):
        Sc[r] = np.bincount(inv[ok[r]], weights=S[r][ok[r]], minlength=Wm.shape[1])
        Nc[r] = np.bincount(inv[ok[r]], minlength=Wm.shape[1])
    M = (Wm @ Sc.T) / np.maximum(Wm @ Nc.T, 1e-12)        # B x R
    lo = np.percentile(M, 2.5, axis=0)
    hi = np.percentile(M, 97.5, axis=0)
    ort = np.nansum(np.where(ok, S, 0), 1) / np.maximum(ok.sum(1), 1)
    don = zs_donem(tarih)
    ters = np.zeros(R, bool)
    for ad, _, _ in E["donem"]:
        mh = don == ad
        if mh.sum() < E["hucre_min"]:
            continue
        Wh, invh = zs_boot_agirlik(ay[mh], 400, E["tohum"])
        Sh = np.zeros((R, Wh.shape[1]))
        Nh = np.zeros((R, Wh.shape[1]))
        for r in range(R):
            okh = ok[r][mh]
            Sh[r] = np.bincount(invh[okh], weights=S[r][mh][okh], minlength=Wh.shape[1])
            Nh[r] = np.bincount(invh[okh], minlength=Wh.shape[1])
        Mh = (Wh @ Sh.T) / np.maximum(Wh @ Nh.T, 1e-12)
        nh = ok[:, mh].sum(1)
        ters |= (np.percentile(Mh, 97.5, axis=0) < 0) & (nh >= E["hucre_min"])
    return {"ort": ort, "lo": lo, "hi": hi, "ters": ters}


def zs_plasebo_kalibre(pazar: str = "ABD", hangi: str = "plasebo") -> Dict[str, Any]:
    """Plasebo 1 (rastgele bölgesiz hisse, aynı gün) ve kalibrasyon (plasebo olaylarına gömülü etki). Gerçek olayların z değerleri
    OKUNMAZ: yalnız olay günleri, ayları ve eşi olup olmadığı (eş sayısı) kullanılır."""
    E = ZS_E
    Y = zs_yollar(pazar)
    _zs_test_kapi()
    out: Dict[str, Any] = {"surum": ZS_SURUM, "pazar": pazar, "tekrar": E["plasebo_n"], "satir": {}}
    perler = ("gunluk", "haftalik") if pazar == "ABD" else ("gunluk", "haftalik10")
    p2_kayit: Dict[str, Any] = {}
    for per in perler:
        OL, PN, H, X = _zs_yukle(pazar, per)
        pseri = ZS_PERLER[per][0]
        for kod, tur, yon, olcu in ZS_SATIRLAR:
            rng = np.random.default_rng(E["tohum"] + zlib.crc32(f"{per}_{kod}_{hangi}".encode()) % 10 ** 6)
            m = zs_karar_maske(X, per, tur, yon)
            Xo = X[m].reset_index(drop=True)
            Ms, Mg, hs, hg, v = zs_motor(PN, H, tur, olcu)
            # eşi olan olaylar (değer okunmadan: yalnız eş sayısı)
            _, mcount, etur = zs_sira_olay(Ms, Mg, Xo["di"].to_numpy(), Xo[hs].to_numpy(), Xo[hg].to_numpy(), np.zeros(len(Xo)))
            Xo = Xo[etur > 0].reset_index(drop=True)
            tarih = Xo["tarih"].to_numpy()
            uye, _ = _zs_uye_sira_hepsi(PN, H, tur, olcu)
            uygun = np.isfinite(uye)
            R = E["plasebo_n"]
            pick = _zs_gun_cek(H, uygun, Xo["di"].to_numpy(), R, rng)
            ad = f"{per}_{kod}"
            if hangi == "plasebo":
                S = np.where(pick >= 0, uye[np.clip(pick, 0, None)], np.nan)
                Z = _zs_tekrar_ozet(S, tarih)
                pay = float(np.mean(Z["lo"] > 0))
                yan = float(np.nanmean(Z["ort"]))
                out["satir"][ad] = {"olay_n": len(Xo), "eksik_cekim": int((pick < 0).sum()), "alt_uc_pozitif_pay": pay, "ortalama_yanlilik": yan,
                                    "ust_uc_negatif_pay": float(np.mean(Z["hi"] < 0)),
                                    "gecti": bool(pay <= E["p1_pay"] and abs(yan) <= E["p1_yan"])}
                # Plasebo 2 (aynı şirket, olaysız gün; >= 60 mum uzak): olay başına 200 çekim
                p2 = zs_plasebo2(H, uye, Xo, R, rng)
                p2_kayit[ad] = {"p2_olay_ort": p2["olay_ort"], "anahtar": Xo[["sid", "t", "tarih"]].to_dict("list")}
                out["satir"][ad]["plasebo2"] = {"olay_n_cekilebilen": int(np.isfinite(p2["olay_ort"]).sum()),
                                                "tekrar_ort": float(np.nanmean(p2["tekrar_ort"])),
                                                "tekrar_a95": [float(np.nanpercentile(p2["tekrar_ort"], 2.5)), float(np.nanpercentile(p2["tekrar_ort"], 97.5))]}
            else:
                if olcu == "sert":
                    etkiler = E["kal_sert"]
                else:
                    etkiler = E["kal_yon"][pseri]
                sz = {}
                pj = np.clip(pick, 0, None)
                v0 = v[pj]
                sg = PN["sig"].to_numpy(float)[pj]
                for et in etkiler:
                    if olcu == "sert":
                        vy = v0 * et
                    else:
                        vy = v0 + np.log(1 + et) / (sg * np.sqrt(E["h"]))
                    S = zs_sira_uye(Ms, Mg, H["di"][pj].ravel(), H[hs][pj].ravel(), H[hg][pj].ravel(), v0.ravel(), vy.ravel()).reshape(pick.shape)
                    S = np.where((pick >= 0) & uygun[pj], S, np.nan)
                    Z = _zs_tekrar_ozet(S, tarih)
                    sz[str(et)] = {"aday_pay": float(np.mean((Z["lo"] > 0) & ~Z["ters"])), "ort": float(np.nanmean(Z["ort"]))}
                hedef = str(E["kal_sert"][2]) if olcu == "sert" else str(E["kal_yon"][pseri][2])
                sifir = str(etkiler[0])
                out["satir"][ad] = {"olay_n": len(Xo), "etki": sz, "yanlis_alarm": sz[sifir]["aday_pay"], "yakalama_hedef": sz[hedef]["aday_pay"],
                                    "hedef_etki": hedef, "gecti": bool(sz[sifir]["aday_pay"] <= E["ya_max"])}
            log_zs.info("%s %s: %s", hangi, ad, {k: v_ for k, v_ in out["satir"][ad].items() if k not in ("etki", "plasebo2")})
        del PN, H, X
    out["gecti"] = all(s["gecti"] for s in out["satir"].values())
    if hangi == "plasebo":
        pd.to_pickle(p2_kayit, Y["p2"])
        out["kural"] = "her satırda 'alt uç > 0' payı <= 0,10 ve |ortalama yanlılık| <= 0,005"
        _zs_json(Y["plasebo"], out)
    else:
        out["kural"] = "yanlış alarm (etki 1,00 / 0) <= 0,05; 1,25 / +%5 (haftalık +%10) yakalama < 0,80 ise 'geçmedi' en fazla ÖLÇÜLEMEDİ"
        _zs_json(Y["kalibre"], out)
    return out


def zs_plasebo2(H: Dict[str, Any], uye: np.ndarray, Xo: pd.DataFrame, R: int, rng: np.random.Generator) -> Dict[str, np.ndarray]:
    """Her olay için aynı hissenin, bütün geçerli bölge mumlarına >= 60 mum uzak, havuzda ve eşi olan rastgele günü (R çekim)."""
    uygun = H["p2ok"] & np.isfinite(uye)
    idx = np.flatnonzero(uygun)
    sid = H["sid"][idx]
    o = np.argsort(sid, kind="mergesort")
    idx, sid = idx[o], sid[o]
    so = Xo["sid"].to_numpy()
    a = np.searchsorted(sid, so, "left")
    b = np.searchsorted(sid, so, "right")
    cnt = b - a
    u = rng.random((R, len(so)))
    pick = a[None, :] + np.floor(u * np.maximum(cnt, 1)[None, :]).astype(np.int64)
    S = np.where(cnt[None, :] > 0, uye[idx[np.clip(pick, 0, max(0, len(idx) - 1))]] if len(idx) else np.nan, np.nan)
    return {"olay_ort": np.nanmean(np.where(np.isfinite(S), S, np.nan), axis=0) if len(so) else np.array([]),
            "tekrar_ort": np.nanmean(S, axis=1) if len(so) else np.array([np.nan])}


# ============================================================ 11) ÖLÇÜM
def zs_kapilar(pazar: str = "ABD") -> Dict[str, Any]:
    import IZ_KARNE
    Y = zs_yollar(pazar)
    IZ_KARNE.ik_kontrol_kapisi(ZS_ONKAYIT)
    _zs_test_kapi()
    for k in ("plasebo", "kalibre"):
        if not os.path.exists(Y[k]):
            raise ZSHata(f"{k} dosyası yok: önce `{'plasebo' if k == 'plasebo' else 'kalibre'}`", 3)
    P = json.load(open(Y["plasebo"], encoding="utf-8"))
    K = json.load(open(Y["kalibre"], encoding="utf-8"))
    if not P.get("gecti"):
        raise ZSHata("Plasebo 1 KALDI: eş havuzu düzeltilmeden ölçüm koşmaz", 3)
    if not K.get("gecti"):
        raise ZSHata("kalibrasyon KALDI (yanlış alarm > %5): ölçüm koşmaz", 3)
    return {"plasebo": P, "kalibre": K}


def _zs_hucre_ort(PN: pd.DataFrame, H: Dict[str, Any], kol: np.ndarray, gec: np.ndarray, hs: str, hg: str) -> Tuple[pd.Series, pd.Series]:
    m = H["havuz"] & gec
    out = []
    for h in (hs, hg):
        key = H["di"][m].astype(np.int64) * 100 + H[h][m]
        s = pd.Series(kol[m].astype(float)).groupby(key).agg(["mean", "size"])
        out.append(s)
    return out[0], out[1]


def _zs_es_pay(X: pd.DataFrame, H, PN, kol_p: np.ndarray, gec_p: np.ndarray, hs: str, hg: str) -> np.ndarray:
    """Olayın eş hücresindeki (sıkı; < 5 ise gevşek) havuz satırlarının gösterge ortalaması."""
    s1, s2 = _zs_hucre_ort(PN, H, kol_p, gec_p, hs, hg)
    k1 = X["di"].to_numpy().astype(np.int64) * 100 + X[hs].to_numpy()
    k2 = X["di"].to_numpy().astype(np.int64) * 100 + X[hg].to_numpy()
    m1 = s1.reindex(k1)
    m2 = s2.reindex(k2)
    ok1 = m1["size"].fillna(0).to_numpy() >= ZS_E["es_min"]
    ok2 = m2["size"].fillna(0).to_numpy() >= ZS_E["es_min"]
    return np.where(ok1, m1["mean"].to_numpy(), np.where(ok2, m2["mean"].to_numpy(), np.nan))


def zs_olc(pazar: str = "ABD") -> Dict[str, Any]:
    E = ZS_E
    Y = zs_yollar(pazar)
    G = zs_kapilar(pazar)
    P, K = G["plasebo"], G["kalibre"]
    p2k = pd.read_pickle(Y["p2"])
    perler = ("gunluk", "haftalik", "haftalik10") if pazar == "ABD" else ("gunluk", "haftalik10")
    sonuc: Dict[str, Any] = {"surum": ZS_SURUM, "pazar": pazar, "karar": {}, "bilgi": {}, "olay_satir": None}
    tum_olay = []
    for per in perler:
        OL, PN, H, X = _zs_yukle(pazar, per)
        bilgi_per = per == "haftalik10" and pazar == "ABD"
        Xs = X.copy()
        for c in ["P1", "P2", "P3", "P4", "P5"]:
            Xs[f"sira_{c}"] = np.nan
        motorlar = {}
        for kod, tur, yon, olcu in ZS_SATIRLAR:
            ad = f"{per}_{kod}"
            Ms, Mg, hs, hg, v = zs_motor(PN, H, tur, olcu)
            motorlar[(tur, olcu)] = (Ms, Mg, hs, hg, v)
            bd = {}
            for bayrak_dahil in (False, True):
                m = zs_karar_maske(X, per, tur, yon, bayrak_dahil)
                Xo = X[m]
                vo = zs_deger(Xo, olcu)
                sira, mm, et = zs_sira_olay(Ms, Mg, Xo["di"].to_numpy(), Xo[hs].to_numpy(), Xo[hg].to_numpy(), vo)
                if not bayrak_dahil:
                    Xs.loc[Xo.index, f"sira_{kod}"] = sira
                    Xs.loc[Xo.index, f"es_n_{kod}"] = mm
                    Xs.loc[Xo.index, f"es_tur_{kod}"] = et
                    ana = (Xo, sira, mm, et)
                else:
                    bd = zs_boot(sira, pd.DatetimeIndex(Xo["tarih"]).to_period("M").astype(str).to_numpy())
            Xo, sira, mm, et = ana
            ok = np.isfinite(sira)
            tarih = Xo["tarih"].to_numpy()
            # Plasebo 2 farkı
            p2 = None
            pk = p2k.get(ad) if not bilgi_per else None
            if pk is not None:
                kk = pd.Series(pk["p2_olay_ort"], index=pd.MultiIndex.from_arrays([pk["anahtar"]["sid"], pk["anahtar"]["t"]]))
                ix = pd.MultiIndex.from_arrays([Xo["sid"].to_numpy()[ok], Xo["t"].to_numpy()[ok]])
                p2o = kk.reindex(ix).to_numpy()
                fark = sira[ok] - p2o
                ay = pd.DatetimeIndex(tarih[ok]).to_period("M").astype(str).to_numpy()
                p2 = zs_boot(fark, ay)
                p2["p2_ort"] = float(np.nanmean(p2o))
            hk = K["satir"].get(ad, {}).get("yakalama_hedef") if not bilgi_per else None
            Kd = zs_karar(sira[ok], tarih[ok], p2, hk)
            Kd.update({"olay_aday": int(len(Xo)), "essiz": int((et == 0).sum()), "gevsek_es": int((et == 2).sum()),
                       "es_n_ortanca": float(np.median(mm[ok])) if ok.any() else None, "bayrakli_dahil": bd, "plasebo2_fark": p2})
            # mutlak paylar (olay / eş)
            r15 = Xo["r15"].to_numpy(float)
            ex = Xo["exc15"].to_numpy(float)
            rp, xp = PN["r15"].to_numpy(float), PN["exc15"].to_numpy(float)
            pay = {}
            for adp, go, gp in (("r15>=+%10", r15 >= E["abs_e"], rp >= E["abs_e"]), ("r15<=-%10", r15 <= -E["abs_e"], rp <= -E["abs_e"]),
                                ("15 mumda >= %15 uzaklaşma", ex >= E["abs_x"], xp >= E["abs_x"])):
                es = _zs_es_pay(Xo, H, PN, gp.astype(float), np.isfinite(rp), hs, hg)
                pay[adp] = {"olay": float(np.mean(go[ok])) if ok.any() else None, "es": float(np.nanmean(es[ok])) if ok.any() else None}
            Kd["mutlak_pay"] = pay
            # bilgi: ufuklar, uzak nokta, dd serisi, bağlam (a), yalın sıkışma ikizi (b)
            bil = {}
            for zk in ("z5", "z30", "z60", "z15dd", "far15"):
                if zk == "far15" and olcu != "sert":
                    continue
                o2 = olcu if zk != "far15" else "yon"
                M2 = zs_motor(PN, H, tur, o2, zk)
                vv = zs_deger(Xo, o2, zk)
                s2, _, _ = zs_sira_olay(M2[0], M2[1], Xo["di"].to_numpy(), Xo[M2[2]].to_numpy(), Xo[M2[3]].to_numpy(), vv)
                bil[zk] = zs_karar(s2[np.isfinite(s2)], Xo["tarih"].to_numpy()[np.isfinite(s2)])
                bil[zk] = {"birlesik": bil[zk]["birlesik"], "etiket": bil[zk]["etiket"], "hucre_n": {k: v_["n"] for k, v_ in bil[zk]["hucre"].items()}}
            for kh, hh in (("baglam_a", ("a", "a")), ("sikisma_ikizi_b", ("b", "b"))):
                M2 = zs_motor(PN, H, tur, olcu, "z15", hh)
                s2, _, _ = zs_sira_olay(M2[0], M2[1], Xo["di"].to_numpy(), Xo[hh[0]].to_numpy(), Xo[hh[1]].to_numpy(), zs_deger(Xo, olcu))
                kk2 = zs_karar(s2[np.isfinite(s2)], Xo["tarih"].to_numpy()[np.isfinite(s2)])
                bil[kh] = {"birlesik": kk2["birlesik"], "etiket": kk2["etiket"]}
            # doz
            from scipy.stats import spearmanr
            doz = {}
            kp = (Xo["k"] / Xo["n"]).to_numpy(float)
            for dk, dv in (("uzunluk_n", Xo["n"].to_numpy(float)), ("kucuk_pay", kp), ("b90", Xo["b90"].to_numpy(float))):
                okd = ok & np.isfinite(dv)
                if okd.sum() >= 10:
                    rr = spearmanr(sira[okd], dv[okd])
                    doz[dk] = {"rho": float(rr.statistic), "p": float(rr.pvalue), "n": int(okd.sum())}
            # katmanlar
            kat = {}
            nn = Xo["n"].to_numpy(float)
            q1, q2 = (np.nanpercentile(nn[ok], [100 / 3, 200 / 3]) if ok.any() else (np.nan, np.nan))
            for kad, km in (("DIP", Xo["dip"].to_numpy(bool)), ("DIP_DEGIL", ~Xo["dip"].to_numpy(bool)),
                            ("BARIZ", Xo["b90"].to_numpy(float) <= E["bariz"]), ("BARIZ_DEGIL", ~(Xo["b90"].to_numpy(float) <= E["bariz"])),
                            ("uzunluk_1", nn <= q1), ("uzunluk_2", (nn > q1) & (nn <= q2)), ("uzunluk_3", nn > q2)):
                mk = ok & km
                b_ = zs_boot(sira[mk], pd.DatetimeIndex(tarih[mk]).to_period("M").astype(str).to_numpy()) if mk.any() else {"n": 0}
                kat[kad] = b_
            kat["uzunluk_sinirlar"] = [float(q1), float(q2)]
            hd = {}
            for ad2, _, _ in E["donem"]:
                hd[ad2] = Kd["hucre"][ad2]
            sonuc_satir = {"kod": kod, "periyot": per, "tur": tur, "yon": list(yon) if yon else None, "olcu": olcu, **Kd,
                           "bilgi": bil, "doz": doz, "katman": kat}
            (sonuc["bilgi"] if bilgi_per else sonuc["karar"])[ad] = sonuc_satir
            log_zs.info("olc %s: n %d", ad, Kd["birlesik"]["n"])
        # olasılık tablosu (G; giriş aynı) + bölge nasıl bitiyor
        mG = zs_karar_maske(X, per, "G", None)
        XG = X[mG]
        Ms, Mg, hs, hg, _ = motorlar[("G", "sert")]
        _, _, etG = zs_sira_olay(Ms, Mg, XG["di"].to_numpy(), XG[hs].to_numpy(), XG[hg].to_numpy(), np.abs(XG["z15"].to_numpy(float)))
        XG = XG[etG > 0]
        olas = {}
        hp = PN["hit60"].to_numpy()
        for adp, kol, deger_ in (("60 günde önce +%20", "hit60", 1), ("60 günde önce -%20", "hit60", -1), ("250 günde +%100 gördü", "up100", 1),
                                 ("250 günde -%50 gördü", "dn50", 1)):
            vo = XG[kol].to_numpy()
            vp = PN[kol].to_numpy()
            go = vo != -9
            es = _zs_es_pay(XG, H, PN, (vp == deger_).astype(float), vp != -9, hs, hg)
            okk = go & np.isfinite(es)
            po = float(np.mean(vo[okk] == deger_)) if okk.any() else None
            pe = float(np.mean(es[okk])) if okk.any() else None
            olas[adp] = {"n": int(okk.sum()), "olay": po, "es": pe, "kat": (po / pe) if po is not None and pe else None}
        _ = hp
        bit = {}
        for ad2 in ["TUM"] + [d[0] for d in E["donem"]]:
            xx = XG if ad2 == "TUM" else XG[XG["donem"] == ad2]
            vc = xx["bolge_cikis"].value_counts(normalize=False).to_dict()
            gm = xx["g_cikis_mum"].dropna().astype(float)
            bit[ad2] = {"n": int(len(xx)), "cikis": {k: int(v_) for k, v_ in vc.items()},
                        "pay": {k: float(v_ / max(1, len(xx))) for k, v_ in vc.items()},
                        "g_cikis_mum": {"ortanca": float(gm.median()) if len(gm) else None, "c1": float(gm.quantile(0.25)) if len(gm) else None,
                                        "c3": float(gm.quantile(0.75)) if len(gm) else None}}
        (sonuc["bilgi"] if bilgi_per else sonuc["karar"]).setdefault("_ek", {})[per] = {"olasilik": olas, "bitis": bit,
                                                                                       "z15_dd_farkli_olay": int((np.abs(X["z15"].astype(float) - X["z15dd"].astype(float)) > 1e-4).sum())}
        tum_olay.append(Xs)
        del PN, H
    OLs = pd.concat(tum_olay, ignore_index=True)
    pd.to_pickle(OLs, os.path.join(Y["ic"], "olay_sira.pkl"))
    sonuc["kesme_yeni"] = json.load(open(Y["kesme"], encoding="utf-8")) if os.path.exists(Y["kesme"]) else None
    _zs_json(Y["olc"], sonuc)
    return sonuc


# ============================================================ 12) LEVHA (sonuçtan önce; adsız, tarihsiz, olay mumunda kesik)
def zs_levha() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    E = ZS_E
    Y = zs_yollar()
    _zs_test_kapi()
    O = pd.read_pickle(Y["olay"])
    OL = O["olay"]
    F = pd.read_pickle(Y["fiyat"])
    rng = np.random.default_rng(E["tohum"])
    secim = []
    for per in ("gunluk", "haftalik"):
        m = zs_karar_maske(OL, per, "G", None)
        A = OL[m].reset_index(drop=True)
        i = rng.choice(len(A), size=min(E["levha_n"], len(A)), replace=False)
        secim += [A.iloc[j] for j in i]
    sira = rng.permutation(len(secim))
    secim = [secim[j] for j in sira]
    anahtar = []
    paneller = []
    for no, o in enumerate(secim, 1):
        per = o["periyot"]
        pseri = ZS_PERLER[per][0]
        d = F["veri"][o["hisse"]]
        dk = d[d.index <= o["tarih"]]
        S = zs_seriler(dk)
        x = S["V"][pseri]
        T = zs_tara(x, S["V"]["haftalik"], ZS_PERLER[per][1])
        zs_kapanis(x, T)
        r = T["bolge"][-1]
        t = len(x) - 1
        if not (r["ilk_gecerli"] == t and r["s"] == o["s"]):
            raise ZSHata(f"levha L{no:02d}: kesik veride G olayı aynı mumda değil")
        B = zs_bolge_bilgi(x, T, r, t, per, S["V"]["gunluk"])
        W = E["cerceve"][pseri]
        a0 = max(0, r["s"] - W)
        paneller.append({"no": no, "per": per, "x": x, "a0": a0, "s": r["s"], "t": t, "lo": B["lo"], "hi": B["hi"]})
        anahtar.append({"L": f"L{no:02d}", "periyot": per, "hisse": o["hisse"], "olay_tarih": str(o["tarih"].date()), "bolge_ilk": str(o["ilk"].date()),
                        "n": int(o["n"]), "k": int(o["k"]), "b90": float(o["b90"]), "dip": bool(o["dip"]), "sig": float(o["sig"]),
                        "z15": float(o["z15"]), "r15": float(o["r15"]), "bolge_cikis": o["bolge_cikis"]})
    yollar = []
    for L in range(0, len(paneller), 6):
        fig, axs = plt.subplots(2, 3, figsize=(24, 15), dpi=100)
        for ax, p in zip(axs.ravel(), paneller[L:L + 6]):
            x = p["x"]
            Cc = x["Close"].astype(float)
            mo = Cc.rolling(20, min_periods=20).mean()
            sd = Cc.rolling(20, min_periods=20).std(ddof=0)
            ust, alt = (mo + 2 * sd).to_numpy(), (mo - 2 * sd).to_numpy()
            a0, t = p["a0"], p["t"]
            xs = np.arange(a0, t + 1)
            Oa, Ha, La, Ca = (x[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
            ax.fill_between(xs, alt[a0:t + 1], ust[a0:t + 1], color="#cccccc", alpha=0.45, linewidth=0)
            ax.plot(xs, ust[a0:t + 1], color="#999999", lw=0.8)
            ax.plot(xs, alt[a0:t + 1], color="#999999", lw=0.8)
            ax.plot(xs, mo.to_numpy()[a0:t + 1], color="#999999", lw=0.6, ls="--")
            w = 0.6
            for i in xs:
                renk = "#2e7d32" if Ca[i] >= Oa[i] else "#c62828"
                ax.vlines(i, La[i], Ha[i], color=renk, lw=0.9)
                lo_, hi_ = min(Oa[i], Ca[i]), max(Oa[i], Ca[i])
                ax.add_patch(Rectangle((i - w / 2, lo_), w, max(hi_ - lo_, 1e-9), facecolor=renk, edgecolor=renk, lw=0.5))
            ax.add_patch(Rectangle((p["s"] - 0.5, p["lo"]), t - p["s"] + 1, max(p["hi"] - p["lo"], 1e-9), facecolor="none",
                                   edgecolor="#ff8c00", lw=2.2))
            ymin, ymax = float(La[a0:t + 1].min()), float(Ha[a0:t + 1].max())
            pad = (ymax - ymin) * 0.04
            ax.set_ylim(ymin - pad, ymax + pad)
            ax.set_xlim(a0 - 1, t + 2)
            ax.set_xticks([])
            ax.tick_params(axis="y", labelleft=False)
            ax.set_title(f"L{p['no']:02d}  {'günlük' if p['per'] == 'gunluk' else 'haftalık'}", fontsize=18)
        for ax in axs.ravel()[len(paneller[L:L + 6]):]:
            ax.axis("off")
        fig.tight_layout()
        yol = os.path.join(Y["levha"], f"levha_{L // 6 + 1}.png")
        fig.savefig(yol)
        plt.close(fig)
        yollar.append(yol)
    _zs_json(Y["anahtar"], {"tohum": E["tohum"], "not": "ANAHTAR: göz etiketi commit edilmeden açılmaz", "levha": anahtar})
    return {"levha": yollar, "panel": len(paneller)}


# ============================================================ 13) RAPOR
def _zf(v: Any, k: int = 3) -> str:
    try:
        if v is None or not np.isfinite(float(v)):
            return "-"
    except (TypeError, ValueError):
        return str(v)
    return f"{float(v):.{k}f}".replace(".", ",")


def _za(a: List[float], k: int = 3) -> str:
    return f"[{_zf(a[0], k)}; {_zf(a[1], k)}]"


ZS_SATIR_AD = {"P1": "G sonrası SERTLİK", "P2": "Ç (yukarı + aşağı) sonrası SERTLİK", "P3": "Ç YUKARI sonrası YÖN (artı = yukarı devam)",
               "P4": "Ç AŞAĞI sonrası YÖN, ters işaret (artı = aşağı devam)", "P5": "G sonrası YÖN (artı = yukarı)"}


def zs_rapor(pazar: str = "ABD") -> Dict[str, Any]:
    E = ZS_E
    Y = zs_yollar(pazar)
    S = json.load(open(Y["olc"], encoding="utf-8"))
    P = json.load(open(Y["plasebo"], encoding="utf-8"))
    K = json.load(open(Y["kalibre"], encoding="utf-8"))
    OZ = json.load(open(Y["olay_ozet"], encoding="utf-8"))
    ind = json.load(open(Y["indir"], encoding="utf-8")) if os.path.exists(Y["indir"]) else {}
    baslik = "ZEMİN v3 bölgesinden SONRASI, ABD, geçmiş dönemler (2016 - Ağustos 2026)" if pazar == "ABD" else \
        "EK KOL (BİLGİ, karar değil): aynı ölçüm BIST'te (2016 - Ağustos 2026)"
    L: List[str] = [f"# {baslik}", "",
                    "Ön kayıt: arastirma_cikti/oneri/ZEMIN_SONRA_ABD_ON_KAYIT_2026-12-07.md (cd3c70b). Kod: arastirma_cikti/oneri/kucuk_mum_zemin_sonra_abd.py.",
                    "Okuma: 'ZEMİN v3 kodunun bulduğu bölgeler' (kod tek başına görsel onaydan geçmedi; çöl hükmü değildir). Evren bugün işlem gören "
                    "hisseler: batan / listeden çıkan yok, 'ölüm' ölçülemez, büyük kayıp payları az görünür.", ""]
    if pazar == "ABD":
        L += [f"Veri: Yahoo günlük, 2013'ten; evren {ind.get('deneme')} ad, indirilen {ind.get('basarili')} (pay {_zf(ind.get('basari_payi'))}). "
              f"Olay taranan hisse {OZ['islenen']} (hata {OZ['hata']}).", ""]
    L += ["## Karar satırları", "",
          "Sıra farkı = olayın kendi eşleri içindeki yüzdelik sırası - 0,50 (birleşik, olay ağırlıklı; ay kümeli bootstrap 2.000). Anlamlı etki +0,05.", "",
          "| satır | periyot | n | hücre n (2016-19 / 2020-22 / 2023 / 2024-26) | sıra farkı | %95 | %99,5 | etiket | olay / eş: r15 >= +%10 | r15 <= -%10 | >= %15 uzaklaşma | Plasebo 2 farkı [%95] |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    karar = {k: v for k, v in S["karar"].items() if not k.startswith("_")}
    for ad, r in karar.items():
        b = r["birlesik"]
        hn = " / ".join(str(r["hucre"][d[0]]["n"]) for d in E["donem"])
        mp_ = r["mutlak_pay"]
        f2 = lambda q: f"{_zf(mp_[q]['olay'], 3)} / {_zf(mp_[q]['es'], 3)}"
        p2 = r.get("plasebo2_fark")
        p2s = f"{_zf(p2['ort'])} {_za(p2['a95'])}" if p2 else "-"
        L.append(f"| {r['kod']} {ZS_SATIR_AD[r['kod']]} | {r['periyot']} | {b['n']} | {hn} | {_zf(b['ort'])} | {_za(b['a95'])} | {_za(b['a995'])} | "
                 f"{r['etiket']} | {f2('r15>=+%10')} | {f2('r15<=-%10')} | {f2('15 mumda >= %15 uzaklaşma')} | {p2s} |")
    L += ["", "Hücre ayrıntısı (sıra farkı, %95):", ""]
    for ad, r in karar.items():
        hs = "; ".join(f"{d[0]} {_zf(r['hucre'][d[0]]['ort'])} {_za(r['hucre'][d[0]]['a95'])} (n {r['hucre'][d[0]]['n']})" for d in E["donem"])
        L.append(f"- {ad}: {hs}; dönemsel z {_zf(r['donemsel_z'], 2)}; ters hücre {r['ters_hucre'] or 'yok'}; eşsiz {r['essiz']}, gevşek eş {r['gevsek_es']}, "
                 f"eş sayısı ortancası {_zf(r['es_n_ortanca'], 0)}")
    for blok, ad_b in ((S["karar"].get("_ek", {}), "karar"), (S["bilgi"].get("_ek", {}), "bilgi")):
        for per, ek in blok.items():
            L += ["", f"## Bölge nasıl bitiyor ({per}; karar satırına giren G olaylarının bölgeleri)", "",
                  "| dönem | n | YUKARI | AŞAĞI | SÜRE | DİĞER | kapanışta geçersiz | hâlâ açık | G'den çıkışa mum (ortanca [çeyrekler]) |", "|---|---|---|---|---|---|---|---|---|"]
            for dn, bt in ek["bitis"].items():
                p = bt["pay"]
                g = bt["g_cikis_mum"]
                L.append(f"| {dn} | {bt['n']} | {_zf(p.get('YUKARI', 0), 2)} | {_zf(p.get('ASAGI', 0), 2)} | {_zf(p.get('SURE', 0), 2)} | {_zf(p.get('DIGER', 0), 2)} | "
                         f"{_zf(p.get('GECERSIZ', 0), 2)} | {_zf(p.get('ACIK', 0), 2)} | {_zf(g['ortanca'], 0)} [{_zf(g['c1'], 0)}; {_zf(g['c3'], 0)}] |")
            L += ["", f"## Olasılık tablosu ({per}; G sonrası, giriş aynı; eşler aynı hücre)", "", "| olay | n | olay payı | eş payı | kat |", "|---|---|---|---|---|"]
            for k, v in ek["olasilik"].items():
                L.append(f"| {k} | {v['n']} | {_zf(v['olay'])} | {_zf(v['es'])} | {_zf(v['kat'], 2)} |")
            L.append(f"\nHam (boşluk düzeltmesiz) ile Z3 düzeltmeli seride z15'i farklı olay: {ek['z15_dd_farkli_olay']}")
    L += ["", "## Katmanlar (bilgi; sıra farkı [%95], n)", ""]
    for ad, r in karar.items():
        ks = "; ".join(f"{k} {_zf(v.get('ort'))} {_za(v.get('a95', [np.nan, np.nan]))} n {v.get('n', 0)}" for k, v in r["katman"].items() if k != "uzunluk_sinirlar")
        L.append(f"- {ad}: {ks} (uzunluk sınırları {r['katman']['uzunluk_sinirlar']})")
    L += ["", "## Bilgi satırları (karar değil)", ""]
    for ad, r in karar.items():
        bl = "; ".join(f"{k} {_zf(v['birlesik']['ort'])} {_za(v['birlesik']['a95'])} [{v['etiket']}]" for k, v in r["bilgi"].items())
        bd = r["bayrakli_dahil"]
        L.append(f"- {ad}: {bl}; bayraklılar dahil {_zf(bd.get('ort'))} {_za(bd.get('a95', [np.nan, np.nan]))} n {bd.get('n')}; "
                 f"doz {', '.join(f'{k} rho {_zf(v['rho'], 3)} (n {v['n']})' for k, v in r['doz'].items())}")
    for ad, r in {k: v for k, v in S["bilgi"].items() if not k.startswith("_")}.items():
        b = r["birlesik"]
        L.append(f"- {ad} (haftalıkta en az 10 mum, BIST yazımı): n {b['n']}, sıra farkı {_zf(b['ort'])} {_za(b['a95'])} [{r['etiket']}]")
    L += ["", "## Plasebo ve kalibrasyon (gerçek sonuçtan önce koşuldu)", "",
          f"Plasebo 1 (rastgele bölgesiz hisse, aynı gün, 200 tekrar): {'GEÇTİ' if P['gecti'] else 'KALDI'}. Kalibrasyon (200 tekrar): {'GEÇTİ' if K['gecti'] else 'KALDI'}.", "",
          "| satır | Plasebo 1 alt uç > 0 payı | ortalama yanlılık | Plasebo 2 ortalaması [%95 tekrar] | yanlış alarm | yakalama (1,25 / +%5; haftalık +%10) | bütün etkiler |", "|---|---|---|---|---|---|---|"]
    for ad, p in P["satir"].items():
        k = K["satir"].get(ad, {})
        et = "; ".join(f"{e}: {_zf(v['aday_pay'], 3)}" for e, v in k.get("etki", {}).items())
        p2 = p["plasebo2"]
        L.append(f"| {ad} | {_zf(p['alt_uc_pozitif_pay'])} | {_zf(p['ortalama_yanlilik'], 4)} | {_zf(p2['tekrar_ort'], 4)} {_za(p2['tekrar_a95'], 4)} | "
                 f"{_zf(k.get('yanlis_alarm'))} | {_zf(k.get('yakalama_hedef'))} | {et} |")
    kz = S.get("kesme_yeni") or {}
    if kz:
        L += ["", f"Kesme testi (yeni veri): temiz {kz['temiz']['n']} olayda fark {kz['temiz']['fark']}; bilerek geleceğe bakan kopyada {kz['sizintili']['n']} olayda fark {kz['sizintili']['fark']}."]
    L += ["", "## Olay sayıları", "", "| küme | ham | tekil atılan | devralma | bayraklı | likit değil | ufuk yok | karar adayı |", "|---|---|---|---|---|---|---|---|"]
    for k, v in OZ["sayilar"].items():
        L.append(f"| {k} | {v['ham']} | {v['tekil_atilan']} | {v['devralma_atilan']} | {v['bayrakli_atilan']} | {v['likit_degil']} | {v['ufuk_yok']} | {v['karar_adayi']} |")
    L += ["", "## Sınırlar", "",
          "- Tespit kod tek başına (geçmişte göz yok); kod tek başına görsel onaydan geçmedi (Ç351: 10 / 23). Göz örneği (24 levha) ana modelin etiketiyle ayrıca yazılır.",
          "- Hayatta kalma: evren bugün işlem görenler; 'ölüm' ölçülmez; büyük kayıplar az görünür; tamamlanmış devralmalar evrende yok.",
          "- Ölçüm serisi: Yahoo düzeltmeli fiyat, Z3'ün |ln| > 0,25 boşluk düzeltmesi UYGULANMADAN (ABD'de bölünme Yahoo'da düzeltilmiş; boşluk düzeltmesi gerçek sert hareketi silerdi); "
          "tespit Z3 düzeltmeli seride (aynen). Düzeltmeli seriyle z15 bilgi satırı 'z15dd'.",
          "- ADAY iz değildir; ileri test ve kasa kuralı aynen. 10 satırda biri şansla geçebilir (yaklaşık %22)."]
    metin = "\n".join(L) + "\n"
    with open(Y["sonuc"], "w", encoding="utf-8") as f:
        f.write(metin)
    oz = {"surum": ZS_SURUM, "pazar": pazar, "indir": ind, "olay": OZ, "olc": S, "plasebo": P, "kalibrasyon": K}
    _zs_json(Y["ozet"], oz)
    OLs = pd.read_pickle(os.path.join(Y["ic"], "olay_sira.pkl"))
    kol = ["periyot", "tur", "yon", "hisse", "tarih", "giris_tarih", "giris_fiyat", "sig", "z5", "z15", "z30", "z60", "z15dd", "far15", "r15", "exc15",
           "sira_P1", "sira_P2", "sira_P3", "sira_P4", "sira_P5", "es_n_P1", "es_n_P2", "es_n_P3", "es_n_P4", "es_n_P5",
           "es_tur_P1", "es_tur_P2", "es_tur_P3", "es_tur_P4", "es_tur_P5", "donem", "n", "k", "b90", "dip", "bayrak", "devralma", "tekil_atildi",
           "likit", "ufuk_var", "bolge_cikis", "g_cikis_mum", "ilk"]
    C = OLs[[c for c in kol if c in OLs.columns]].copy()
    C = C[~C["tekil_atildi"]]
    for c in C.columns:
        if C[c].dtype.kind == "f":
            C[c] = C[c].astype(float).round(5)
    C.to_csv(Y["csv"], index=False, compression="gzip")
    if os.path.getsize(Y["csv"]) > 5 * 1024 * 1024:
        raise ZSHata(f"olay csv.gz 5 MB'ı aştı ({os.path.getsize(Y['csv'])})")
    return {"sonuc": Y["sonuc"], "ozet": Y["ozet"], "csv": Y["csv"], "csv_bayt": os.path.getsize(Y["csv"])}


# ============================================================ 14) TEST
def _zs_sent(P: List[float], A: List[float]) -> pd.DataFrame:
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    idx = pd.bdate_range("2000-01-03", periods=len(P))
    return pd.DataFrame({"Open": P, "High": P + A / 2, "Low": P - A / 2, "Close": P, "Adj Close": P, "Volume": 1e6}, index=idx)


@contextlib.contextmanager
def _zs_gecici_e(**kw):
    eski = {k: ZS_E[k] for k in kw}
    ZS_E.update(kw)
    try:
        yield
    finally:
        ZS_E.update(eski)


def zs_test() -> Dict[str, Any]:
    Y = zs_yollar()
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, bilgi: Any = None) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bilgi": bilgi})
        log_zs.info("test %s: %s", "GEÇTİ" if ok else "KALDI", ad)

    # (a) sentetik: 300 mum (fiyat 100, boy 4) + 30 küçük mum (boy 1, gövde 0) + sıçrama.
    #     Elle: başlangıç 300 (REF = 4; 1 <= 0,5 x 4; b 0,01 <= M250 0,04); n = 10 -> ilk geçerli 309 (k 10, dip 99,5 sabit) = G.
    #     SW = haftalık (H - L) / C = 0,04 (bütün haftalar 98 - 102) -> LIM = 2,5 x 0,04 x 100 = 10; kutu gövdeleri 100 -> lo = hi = 100.
    #     YUKARI: 330. mum kapanış 115 > lo + LIM = 110 -> kapanış tc = 330, C 115 > hi 100 -> YUKARI; giriş 331. mum açılışı.
    #     AŞAĞI: 330. mum 85 < hi - LIM = 90 -> tc 330, AŞAĞI. SÜRE: 330'dan sonra boy 4, fiyat 100 -> 349 (349 - 329 = 20) kapanır; 100 kutuda -> SÜRE.
    #     z15 (YUKARI): sıçramadan sonra fiyat 115 x 1,01^j (j = 0 .. ) -> giriş açılışı 331. mum = 115 x 1,01, C[345] = 115 x 1,01^15
    #     -> ln oranı 14 x ln 1,01; sigma = son 250 ln getirinin std'si (330. mum dahil) elle numpy ile.
    taban_P, taban_A = [100.0] * 300, [4.0] * 300
    kuc_P, kuc_A = [100.0] * 30, [1.0] * 30
    yuk_P = [115.0 * 1.01 ** j for j in range(60)]
    asa_P = [85.0 * 0.99 ** j for j in range(60)]
    dY = _zs_sent(taban_P + kuc_P + yuk_P, taban_A + kuc_A + [4.0] * 60)
    dA = _zs_sent(taban_P + kuc_P + asa_P, taban_A + kuc_A + [4.0] * 60)
    dS = _zs_sent(taban_P + kuc_P + [100.0] * 60, taban_A + kuc_A + [4.0] * 60)
    with _zs_gecici_e(olay_bas="1990-01-01", kesim="2100-01-01"):
        HY = zs_hisse(dY, ("gunluk",))
        HA = zs_hisse(dA, ("gunluk",))
        HS = zs_hisse(dS, ("gunluk",))
    gY = [(o["tur"], o["yon"], o["t"]) for o in HY["per"]["gunluk"]["olay"]]
    gA = [(o["tur"], o["yon"], o["t"]) for o in HA["per"]["gunluk"]["olay"]]
    gS = [(o["tur"], o["yon"], o["t"]) for o in HS["per"]["gunluk"]["olay"]]
    C = dY["Close"].to_numpy()
    lr = np.diff(np.log(C))
    sig_el = float(np.std(lr[330 - 250:330], ddof=1))
    z_el = 14 * np.log(1.01) / (sig_el * np.sqrt(15))
    oY = [o for o in HY["per"]["gunluk"]["olay"] if o["tur"] == "C"][0]
    ekle("(a) sentetik: G 309, Ç YUKARI 330, Ç AŞAĞI 330, SÜRE 349; giriş 331. mum açılışı; z15 elle",
         gY == [("G", "", 309), ("C", "YUKARI", 330)] and gA == [("G", "", 309), ("C", "ASAGI", 330)] and gS == [("G", "", 309), ("C", "SURE", 349)]
         and abs(oY["z15"] - z_el) < 1e-9 and abs(oY["giris_fiyat"] - 115 * 1.01) < 1e-9 and oY["lo"] == 100 and oY["hi"] == 100,
         {"Y": gY, "A": gA, "S": gS, "z15": oY["z15"], "z_el": z_el})
    # (a2) tekilleştirme: aynı tür olay 15 mumdan yakınsa atılır (elle 3 olay: t 10, 20, 26 -> 10 ve 26 tutulur; 20 atılır)
    tk = zs_tekil([{"tur": "G", "t": 10}, {"tur": "G", "t": 20}, {"tur": "G", "t": 26}, {"tur": "C", "t": 12}])
    ekle("(a2) tekilleştirme 15 mum", [o["t"] for o in tk if o["tur"] == "G" and not o.get("tekil_atildi")] == [10, 26]
         and [o["t"] for o in tk if o.get("tekil_atildi")] == [20], tk)
    # (a3) sabit teklif bayrağı (elle): önceki 10 mumda +%12 sıçrama ve bölgede kapanış bandı %2 -> bayrak; bant %5 -> yok
    Cr = np.array([10.0] * 20 + [11.27] + [11.27, 11.30, 11.25, 11.28, 11.29] * 3)
    Cr2 = Cr.copy()
    Cr2[-1] = 11.27 * 1.06
    ekle("(a3) sabit teklif bayrağı", zs_bayrak(Cr, 25, len(Cr) - 1) and not zs_bayrak(Cr2, 25, len(Cr2) - 1)
         and not zs_bayrak(np.array([10.0] * 25 + [10.0] * 15), 25, 39))
    # (b) kapanış sarmalayıcısı = Z3.z3_tara bölge listesi (birebir) + bağımsız yazımla tc / neden aynı (50 gerçek hisse; günlük + haftalık 5)
    F = pd.read_pickle(os.path.join(ZTA.ZTA_DIR, "fiyat.pkl"))
    rng = np.random.default_rng(ZS_E["tohum"])
    hs = [s for s in sorted(F["veri"]) if len(F["veri"][s]) > 600]
    hs = list(rng.choice(hs, size=ZS_E["test_hisse"], replace=False))
    farkb, bolge_say = [], 0
    for s in hs:
        Sx = zs_seriler(F["veri"][s])
        for per, bn in (("gunluk", 10), ("haftalik", 5)):
            x = Sx["V"][per]
            T = zs_tara(x, Sx["V"]["haftalik"], bn)
            with ZTA.zta_bolge_n(bn):
                T0 = Z3.z3_tara(x, Z3.z3_sw(x.index, Sx["V"]["haftalik"]))
            zs_kapanis(x, T)
            B = zs_tara_bagimsiz(x, Z3.z3_sw(x.index, Sx["V"]["haftalik"]), bn)
            a1 = [(r["s"], r["e"], r["k"], r["lo"], r["hi"], r["gecerli"], r["ilk_gecerli"], r["acik"]) for r in T["bolge"]]
            a0 = [(r["s"], r["e"], r["k"], r["lo"], r["hi"], r["gecerli"], r["ilk_gecerli"], r["acik"]) for r in T0["bolge"]]
            a2 = [(r["s"], r["e"], r["k"], r["lo"], r["hi"], r["gecerli"], r["ilk"], r["tc"] is None) for r in B]
            t1 = [(r["tc"], r["kapanis_neden"]) for r in T["bolge"]]
            t2 = [(r["tc"], r["neden"]) for r in B]
            bolge_say += len(a1)
            if a1 != a0 or a1 != a2 or t1 != t2:
                farkb.append(f"{s} {per}")
    ekle(f"(b) sarmalayıcı bölge listesi = Z3.z3_tara ve bağımsız yazım (tc, neden) ({len(hs)} hisse, {bolge_say} bölge)", not farkb and bolge_say > 0, farkb[:5])
    # (c) / (d) kesme testi (mevcut 2020 sonrası fiyatla; 200 olay) + bilerek sızıntılı kopya
    hs2 = list(rng.choice([s for s in sorted(F["veri"]) if len(F["veri"][s]) > 600 and s not in hs], size=100, replace=False))
    olay = []
    for s in hs + hs2:
        Hh = zs_hisse(F["veri"][s], ("gunluk", "haftalik"), panel=False)
        for per in ("gunluk", "haftalik"):
            for o in Hh["per"][per]["olay"]:
                olay.append({"periyot": per, "hisse": s, **o})
    with _zs_gecici_e(olay_bas="2020-01-01"):
        OLt = pd.DataFrame(olay)
        OLt["tekil_atildi"] = OLt.get("tekil_atildi", pd.Series(False, index=OLt.index)).fillna(False).astype(bool)
        Kc = zs_kesme(OLt, F["veri"], ZS_E["kesme_n"], False)
        Kd = zs_kesme(OLt, F["veri"], 60, True)
    ekle(f"(c) kesme testi: {Kc['n']} olayda fark 0", Kc["fark"] == 0 and Kc["n"] >= min(200, len(OLt[~OLt['tekil_atildi']])), Kc)
    ekle(f"(d) bilerek geleceğe bakan kopyada fark > 0 ({Kd['n']} olay)", Kd["fark"] > 0, {"fark": Kd["fark"], "n": Kd["n"]})
    # (e) sıra ölçüsü elle: gün 0 hücre 1 havuz [1, 2, 2, 3, 5, 8]; olay 2 -> küçük 1, eşit 2 -> (1 + 1) / 6 - 0,5 = -0,1667
    #     olay 3 -> (3 + 0,5) / 6 - 0,5 = 0,0833; havuz üyesi '2' (kendisi hariç [1, 2, 3, 5, 8]) -> (1 + 0,5) / 5 - 0,5 = -0,2
    #     kalibrasyon: üye '2' -> 4'e taşınırsa (diğerleri [1, 2, 3, 5, 8]) küçük 3 -> 3 / 5 - 0,5 = 0,1; üye 8 -> 8 (değişmez; diğerleri
    #     [1, 2, 2, 3, 5]) küçük 5 -> 5 / 5 - 0,5 = 0,5
    #     4 eşten az hücre (sıkı) -> gevşek hücreye düşer; gevşek de < 5 -> NaN
    di = np.zeros(6, int)
    h = np.ones(6, int)
    v = np.array([1, 2, 2, 3, 5, 8], float)
    Ms = ZsSira(di, h, v)
    Mg = ZsSira(di, h * 9, v)
    s1, m1, t1_ = zs_sira_olay(Ms, Mg, np.array([0, 0]), np.array([1, 1]), np.array([9, 9]), np.array([2.0, 3.0]))
    u1 = zs_sira_uye(Ms, Mg, np.array([0]), np.array([1]), np.array([9]), np.array([2.0]))
    u2 = zs_sira_uye(Ms, Mg, np.array([0, 0]), np.array([1, 1]), np.array([9, 9]), np.array([2.0, 8.0]), np.array([4.0, 8.0]))
    Ms3 = ZsSira(np.zeros(3, int), np.ones(3, int), np.array([1.0, 2.0, 3.0]))
    Mg3 = ZsSira(np.zeros(6, int), np.full(6, 9), v)
    Mg4 = ZsSira(np.zeros(3, int), np.full(3, 9), np.array([1.0, 2.0, 3.0]))
    s3, _, t3 = zs_sira_olay(Ms3, Mg3, np.array([0]), np.array([1]), np.array([9]), np.array([3.0]))
    s4, _, t4 = zs_sira_olay(Ms3, Mg4, np.array([0]), np.array([1]), np.array([9]), np.array([3.0]))
    ok_e = (np.allclose(s1, [2 / 6 - 0.5, 3.5 / 6 - 0.5]) and np.allclose(u1, [1.5 / 5 - 0.5]) and np.allclose(u2, [0.1, 0.5])
            and list(m1) == [6, 6] and list(t1_) == [1, 1] and t3[0] == 2 and np.isclose(s3[0], 3.5 / 6 - 0.5) and t4[0] == 0 and np.isnan(s4[0]))
    ekle("(e) sıra ölçüsü elle (eşitlikte yarım; kendisi hariç; kalibrasyon taşıması; gevşek eş; eşsiz)", ok_e,
         {"s1": s1.tolist(), "u1": u1.tolist(), "u2": u2.tolist(), "s3": s3.tolist(), "t4": int(t4[0])})
    # (e2) birleşik karar: sabit +0,1 sıra (her hücrede 40 olay) -> ADAY; sabit 0 -> TUTMADI ya da ÖLÇÜLEMEDİ değil ADAY değil
    tarih = np.array(pd.date_range("2016-01-15", periods=160, freq="20D").to_numpy())
    rr = np.random.default_rng(1)
    k1 = zs_karar(0.1 + rr.normal(0, 0.05, len(tarih)), tarih)
    k2 = zs_karar(rr.normal(0, 0.05, len(tarih)), tarih)
    k3 = zs_karar(-0.1 + rr.normal(0, 0.05, len(tarih)), tarih)
    ekle("(e2) karar kuralı: +0,1 -> ADAY; 0 -> TUTMADI; -0,1 -> TERS", k1["etiket"].startswith("ADAY") and k2["etiket"] == "TUTMADI" and k3["etiket"] == "TERS",
         [k1["etiket"], k2["etiket"], k3["etiket"]])
    # (f) kontrol kapısı: dolu ön kayıtta geçer; eksik tabloda durur
    import IZ_KARNE
    ok1 = IZ_KARNE.ik_kontrol_kapisi(ZS_ONKAYIT)["gecti"]
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write("# eksik\n\n| Kod | Madde | Yanıt | Kanıt |\n|---|---|---|---|\n| K1 | kontrol grubu | EVET | aynı gün eşler var |\n")
        bos = f.name
    try:
        IZ_KARNE.ik_kontrol_kapisi(bos)
        ok2 = False
    except RuntimeError:
        ok2 = True
    os.unlink(bos)
    ekle("(f) kontrol kapısı: ön kayıtta geçer, eksik tabloda durur", ok1 and ok2)
    R = {"surum": ZS_SURUM, "kod_sha": ZM._zm_sha(_ZS_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "beklenti": bek,
         "gecti": all(b["gecti"] for b in bek)}
    _zs_json(Y["test"], R)
    if not R["gecti"]:
        raise ZSHata("test tutmadı (zs_test.json)")
    return R


def _zs_test_kapi() -> None:
    Y = zs_yollar()
    if not os.path.exists(Y["test"]):
        raise ZSHata("önce `test` (EXIT 0)", 3)
    T = json.load(open(Y["test"], encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != ZM._zm_sha(_ZS_DOSYA):
        raise ZSHata("önce `test` (EXIT 0; kod testten sonra değişmemeli)", 3)


# ============================================================ ÇAKIŞMA KAPISI
def _cakisma_kontrol_zs(_once=_CK_ONCE_ZS, _dosya="kucuk_mum_zemin_sonra_abd.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZS", {})
    atla = ("_CK_ONCE_ZS", "_CK_KAYIT_ZS", "_cakisma_kontrol_zs", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "subprocess", "logging", "argparse", "traceback", "time", "contextlib", "gzip", "mp", "tempfile",
           "zlib", "annotations", "Any", "Dict", "List", "Optional", "Tuple", "Z3", "ZM", "ZT", "ZTA", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zs()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="ZEMİN v3 bölgesinden sonrası, ABD (ölçüm)")
    ap.add_argument("komut", choices=["test", "indir", "olay", "levha", "kalibre", "plasebo", "olc", "rapor"])
    ap.add_argument("--pazar", default="ABD", choices=["ABD", "BIST"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = zs_test()
            zs_ilerleme(f"test: {sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} GEÇTİ", a.pazar)
        elif a.komut == "indir":
            if a.pazar != "ABD":
                raise ZSHata("BIST ek kolu mevcut zemin_tara/fiyat.pkl'yi kullanır (indirme yok)")
            R = zs_indir()
            zs_ilerleme(f"indir: {R['basarili']} / {R['deneme']} ({R['basari_payi']:.3f})", a.pazar)
        elif a.komut == "olay":
            R = zs_olay(a.pazar)
            zs_ilerleme(f"olay: işlenen {R['islenen']}, hata {R['hata']}, kesme yeni {R['kesme_yeni']}", a.pazar)
        elif a.komut == "levha":
            R = zs_levha()
            zs_ilerleme(f"levha: {R['panel']} panel, {len(R['levha'])} PNG", a.pazar)
        elif a.komut in ("kalibre", "plasebo"):
            R = zs_plasebo_kalibre(a.pazar, a.komut)
            zs_ilerleme(f"{a.komut}: {'GEÇTİ' if R['gecti'] else 'KALDI'}", a.pazar)
        elif a.komut == "olc":
            R = zs_olc(a.pazar)
            zs_ilerleme("olc: tamam", a.pazar)
        else:
            R = zs_rapor(a.pazar)
            zs_ilerleme(f"rapor: {R['sonuc']}", a.pazar)
        yasak = zs_git_yasak()
        if yasak:
            raise ZSHata(f"yasak dosyalar değişmiş: {yasak}")
    except ZSHata as e:
        kod = e.kod
        log_zs.error("DUR (EXIT %d): %s", kod, e)
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zs.error("HATA: %s\n%s", e, traceback.format_exc())
    sys.exit(kod)
