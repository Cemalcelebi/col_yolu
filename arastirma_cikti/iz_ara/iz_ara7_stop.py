# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 7 — BOLLINGER KURALINA MAKUL STOP + BÜYÜK ZARARLI İŞLEMİ ÖNCEDEN TANIMA (AĞAÇ + LSTM) — 10 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA7_STOP_IS_TANIMI_2026-12-10.md (0f202c8; değişmez); uygulama ayrıntıları
IZ_ARA7_STOP_KONTROL.md (S1-S18; koddan, simülasyondan ve eğitimden önce yazıldı). Önek `s7_`; yüklenirken bellekteki
bir adı ezerse duran çakışma kapısı. iz_ara_cetvel.py, iz_ara7_boll.py, iz_ara7_makine.py yalnız İÇE AKTARILIR.

Sorular (Cemal, 10 Aralık 2026): C1 SIKI Bollinger salınım kuralında (S1) makul bir stop iyileştiriyor mu; (S2) -%20 ve
altında bitecek işlem sinyal gününde önceden tanınabiliyor mu (Z-B ağaç, Z-C LSTM; Z-A lojistik bilgi) ve onları elemek
kazandırıyor mu; (S3) eleme + stop birlikte (bilgi).

Komutlar (sıra bağlayıcı; S17):
  AŞAMA 1: veri, test, stop_egit, ozellik, egit, plasebo, kalibrasyon, muhur  -> DUR (mühür ana modelce commit edilir)
  AŞAMA 2: kos --muhur <commit>  (TEK KEZ; t7s/kos_yapildi.txt)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t7s/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_S7 = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "2"
import sys
import gc
import json
import time
import pickle
import hashlib
import logging
import argparse
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

S7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if S7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, S7_KOD_DIZIN)
import iz_ara7_makine as M7  # noqa: E402  (özellik / LSTM işlevleri; değiştirilmez)
B7 = M7.B7                   # iz_ara7_boll (bant, temas, sinyal, eş, portföy; değiştirilmez)
IA = B7.IA                   # iz_ara_cetvel (değiştirilmez)

S7_REPO = os.path.dirname(os.path.dirname(S7_KOD_DIZIN))
S7_IA_SCR = B7.B7_IA_SCR
S7_DIR = os.path.join(S7_IA_SCR, "t7s")
S7_KONTROL = os.path.join(S7_KOD_DIZIN, "IZ_ARA7_STOP_KONTROL.md")
S7_MUHUR = os.path.join(S7_KOD_DIZIN, "iz_ara7_stop_muhur.json")
S7_SONUC = os.path.join(S7_KOD_DIZIN, "iz_ara7_stop_sonuc.json")
S7_RAPOR = os.path.join(S7_KOD_DIZIN, "IZ_ARA7_STOP_RAPOR.md")
S7_AVR_PKL = "/tmp/veri/V_AVR.pkl"
S7_ISLEM_C1 = os.path.join(B7.B7_DIR, "islem_C1.parquet")
S7_ISLEM_HAM_C1 = os.path.join(B7.B7_DIR, "islem_ham_C1.parquet")
S7_ISARET_C1 = os.path.join(B7.B7_DIR, "isaret_C1.npz")
S7_ES_C1 = os.path.join(B7.B7_DIR, "es_C1.npz")
S7_ISLEM_C2 = os.path.join(B7.B7_DIR, "islem_C2.parquet")
S7_M7_OZ = os.path.join(S7_IA_SCR, "t7m", "ozellik.parquet")
S7_M7_SEQ = os.path.join(S7_IA_SCR, "t7m", "dizi.npy")
S7_KOS_KILIT = os.path.join(S7_DIR, "kos_yapildi.txt")
S7_MODEL = os.path.join(S7_DIR, "modeller.pkl")


def s7_yol(ad: str) -> str:
    return os.path.join(S7_DIR, ad)


# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
S7_SURUM = "iz_ara7_stop 1.0 (2026-12-10; ön kayıt 0f202c8)"
S7_ON_KAYIT = "0f202c8"
S7_PAZARLAR = ("ABD", "AVR")
S7_EGIT_BAS = pd.Timestamp("2014-01-02")
S7_EGIT_SON = pd.Timestamp("2019-12-31")
S7_EGIT_CIKIS = pd.Timestamp("2020-06-30")
S7_DOG_BAS = pd.Timestamp("2018-01-01")
S7_SIN_BAS = pd.Timestamp("2021-01-04")
S7_SIN_SON = pd.Timestamp("2026-05-29")
S7_AVR_BAS = pd.Timestamp("2016-01-04")
S7_AVR_HUCRE = (("2016-19", 2016, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026))
S7_DV_ESIK = 500_000.0
S7_MALIYET = 0.002
S7_KAYMA = 0.005
S7_YUVA = 10
S7_SIRA_EGIT = 50
S7_SIRA = 200
S7_P2_TOHUM = 20261212
S7_KG_TEKRAR = 200
S7_KG_TOHUM = 20261225
S7_RP_TOHUM = 20261226
S7_B = 10_000
S7_B_PL = 1_000
S7_B_S1PL = 2_000
S7_BOOT_TOHUM = 20261227
S7_S1_PL_TEKRAR = 2_000
S7_S1_PL_TOHUM = 20261220
S7_S1_GOM = 0.02
S7_S1_TUTMADI_UST = 0.02
S7_S1_PL_PAY = 0.05
S7_TOHUM = 20261221
S7_PL_TOHUM = 20261222
S7_KAL_TOHUM = 20261223
S7_KES_TOHUM = 20261224
S7_PL_TEKRAR = {"Z-B": 20, "Z-C": 3}
S7_PL_PAY = 0.10
S7_KAL_TEKRAR = 5
S7_KAL_GOM = -0.03
S7_KAL_GEREK = 4
S7_Y_ESIK = -0.20
S7_Y10_ESIK = -0.10
S7_KALDIRMA = 1.5
S7_D_TUTMADI_UST = 0.010
S7_AVR_Y_MIN = 30
S7_PENCERE = 250
S7_PENCERE_MIN = 200
S7_YUZDELIK = 80.0
S7_IZGARA = [(3, 200), (3, 400), (5, 200), (5, 400)]
S7_HGB_LR = 0.05
S7_HGB_YAPRAK = 200
S7_LOJ_C = 1.0
S7_LSTM_TOHUMLAR = (S7_TOHUM, S7_TOHUM + 1, S7_TOHUM + 2)
S7_LSTM_TUR = 8
S7_LSTM_SABIR = 2
S7_LSTM_YIGIN = 512
S7_LSTM_LR = 1e-3
S7_LSTM_DAKIKA = 45.0
S7_LSTM_ORNEK = 200_000
S7_DIZI = 60
S7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
S7_KES_N = 500
S7_PI_TEKRAR = 5
S7_PI_TOHUM = 20261228
S7_OYN_KIRP = (0.03, 0.40)
S7_YAPI_ALT = 0.99
S7_YAPI_DUZ = 0.97

# 13 stop varyantı (liste SABİT) + STOPSUZ
S7_VARYANT: Dict[str, Dict[str, Any]] = {"STOPSUZ": {}}
for _s in (0.05, 0.08, 0.10, 0.15, 0.20, 0.25):
    S7_VARYANT[f"SABIT_{int(round(_s * 100)):02d}"] = {"fiyat": ("sabit", _s)}
for _k in (2, 3, 5):
    S7_VARYANT[f"OYNAK_{_k}"] = {"fiyat": ("oynak", float(_k))}
S7_VARYANT["YAPI"] = {"fiyat": ("yapi",)}
for _n in (20, 40, 60):
    S7_VARYANT[f"SURE_{_n}"] = {"sure": _n}
S7_FIYAT_V = [k for k, v in S7_VARYANT.items() if "fiyat" in v]
S7_SURE_V = [k for k, v in S7_VARYANT.items() if "sure" in v]
S7_TUR_AD = {0: "kural", 1: "fiyat", 2: "sure", 3: "acik"}

S7_YENI = ["dd1_250", "n_d10_60", "r20", "lf6_c", "alt_alti20", "bosluk10", "oyn20_250", "hacim5max_60", "min250_uzak"]
S7_OZ = list(M7.M7_OZ) + S7_YENI
S7_BASIT = ("(i) oyn60 > pencere 80. yüzdelik", "(ii) C < SMA200 VE SMA200 60 günde düşüyor",
            "(iii) 250 gün tepesinden <= -%50", "(iv) son 20 gün <= -%25")
S7_MODELLER = ("Z-B", "Z-C", "Z-A")

s7_log = logging.getLogger("iz_ara7_stop")
if not s7_log.handlers:
    _s7_h = logging.StreamHandler(sys.stderr)
    _s7_h.setFormatter(logging.Formatter("%(asctime)s s7 %(levelname)s %(message)s", "%H:%M:%S"))
    s7_log.addHandler(_s7_h)
    s7_log.setLevel(logging.INFO)


class S7Hata(RuntimeError):
    """Stop / eleme ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def s7_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if S7_REPO not in sys.path:
        sys.path.insert(0, S7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(S7_KONTROL)


def s7_dosya_log(ad: str) -> None:
    os.makedirs(S7_DIR, exist_ok=True)
    for h in list(s7_log.handlers):
        if isinstance(h, logging.FileHandler):
            s7_log.removeHandler(h)
    fh = logging.FileHandler(s7_yol(f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s s7 %(levelname)s %(message)s", "%H:%M:%S"))
    s7_log.addHandler(fh)


def s7_json_yaz(obj: Any, yol: str) -> str:
    return B7.b7_json_yaz(obj, yol)


def s7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def s7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def s7_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def s7_sira_kontrol(gerek: List[Tuple[str, str]]) -> None:
    for ad, yol in gerek:
        if not os.path.exists(yol):
            raise S7Hata(f"önce `{ad}` ({yol} yok)")
        j = s7_joku(yol)
        if "gecti" in j and not j["gecti"]:
            raise S7Hata(f"`{ad}` geçmemiş")


def s7_satir(tarih: pd.DatetimeIndex, gun: pd.Timestamp, yon: str = "sonraki") -> int:
    tv = pd.DatetimeIndex(tarih).to_numpy("datetime64[ns]")
    if yon == "sonraki":
        return int(np.searchsorted(tv, np.datetime64(gun), side="left"))
    return int(np.searchsorted(tv, np.datetime64(gun), side="right") - 1)


# ------------------------------------------------------------------ PAZAR (panel + C1 işaretleri)
def s7_avr_panel(kesik_satir: Optional[int] = None) -> Tuple[Dict[str, Any], np.ndarray, np.ndarray]:
    """AVRUPA paneli: ia_panel_kur(veri, ad='panel_avr') (kesik 2026-08-31); Hf / Lf = High / Low (AC = Close)."""
    with open(S7_AVR_PKL, "rb") as f:
        veri = pickle.load(f)
    for s, df in veri.items():
        eks = [c for c in ("Open", "High", "Low", "Close", "Volume", "Kur") if c not in df.columns]
        if eks:
            raise S7Hata(f"AVRUPA {s}: sütun yok {eks}")
    P = IA.ia_panel_kur(veri, ad="panel_avr")
    T, N = len(P["tarih"]), len(P["sem"])
    Hf = np.full((T, N), np.nan); Lf = np.full((T, N), np.nan)
    for j, s in enumerate(P["sem"]):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(P["tarih"])
        Hf[:, j] = df["High"].to_numpy(float); Lf[:, j] = df["Low"].to_numpy(float)
    return P, Hf, Lf


def s7_pazar_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray, pazar: str,
                 bas: pd.Timestamp, son_gun: pd.Timestamp = S7_SIN_SON) -> Dict[str, Any]:
    """Bant, C1 temas, ham sinyal, sonraki ÜST TEMAS, eş havuzu, x3 sayacı, giriş aralığı."""
    ALT, UST = B7.b7_bant(P["ACf"], P["gec"])
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, P["gec"], "C1")
    sig = B7.b7_ham_sinyal(P["ACf"], P["AO"], P["gec"], ALT, alt, K["ev"])
    nx = B7.b7_sonraki(ust)
    tarih = P["tarih"]
    rbas = s7_satir(tarih, bas, "sonraki")
    rson = s7_satir(tarih, son_gun, "onceki")
    sj, st = np.nonzero(sig.T)
    M = {"pazar": pazar, "P": P, "K": K, "Hf": Hf, "Lf": Lf, "ALT": ALT, "UST": UST, "alt": alt, "ust": ust,
         "sig": sig, "nx": nx, "cs": IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD), "rbas": rbas, "rson": rson,
         "son": len(tarih) - 1, "tarih": tarih, "sj": sj.astype(np.int64), "st": st.astype(np.int64)}
    M["havuz"] = B7.b7_havuz(sig, alt, K["ev"])
    return M


def s7_pazar(pazar: str) -> Dict[str, Any]:
    t0 = time.time()
    if pazar == "ABD":
        P = IA.ia_panel_yukle()
        K = IA.ia_kova(P, S7_DV_ESIK)
        Hf, Lf = B7.b7_hl_yukle(P)
        M = s7_pazar_kur(P, K, Hf, Lf, "ABD", B7.B7_GIRIS_BAS)
    elif pazar == "AVR":
        P, Hf, Lf = s7_avr_panel()
        K = IA.ia_kova(P, S7_DV_ESIK)
        M = s7_pazar_kur(P, K, Hf, Lf, "AVR", S7_AVR_BAS)
    else:
        raise S7Hata(f"pazar ABD / AVR: {pazar}")
    s7_log.info("pazar %s: %d gün x %d sembol, %d ham işaret (%.0f sn)", pazar, len(M["tarih"]), len(M["P"]["sem"]),
                len(M["st"]), time.time() - t0)
    return M


def s7_kesik_pazar(M: Dict[str, Any], c: int) -> Dict[str, Any]:
    """Kesme testi: c satırından sonrası fiziksel silinmiş pazar (bütün türevler yeniden)."""
    P = M["P"]
    Pk = {"ad": f"kesik_{M['pazar']}", "tarih": P["tarih"][:c + 1], "sem": P["sem"], "j": P["j"],
          "AO": P["AO"][:c + 1].copy(), "ACf": P["ACf"][:c + 1].copy(), "gec": P["gec"][:c + 1].copy(),
          "DV": P["DV"][:c + 1].copy()}
    IA._turet(Pk)
    IA._kimlik_ver(Pk)
    Kk = IA.ia_kova(Pk, S7_DV_ESIK)
    bas = M["tarih"][M["rbas"]]
    return s7_pazar_kur(Pk, Kk, M["Hf"][:c + 1].copy(), M["Lf"][:c + 1].copy(), M["pazar"], bas)


def s7_kesik_temizle(Mk: Dict[str, Any]) -> None:
    k = Mk["P"].get("_kimlik", "")
    for a_ in [a_ for a_ in list(IA._IA_BELLEK) if k and k in a_]:
        IA._IA_BELLEK.pop(a_, None)


# ------------------------------------------------------------------ ÇIKIŞ MOTORU (vektörel; S3 - S4)
def s7_seviye(M: Dict[str, Any], j: np.ndarray, t: np.ndarray, G: np.ndarray, spec: Dict[str, Any]
              ) -> Tuple[np.ndarray, np.ndarray]:
    """Fiyat stopu seviyesi (yoksa NaN) ve YAPI düzeltmesi göstergesi."""
    fs = spec.get("fiyat")
    duz = np.zeros(len(j), bool)
    if fs is None:
        return np.full(len(j), np.nan), duz
    if fs[0] == "sabit":
        return G * (1.0 - fs[1]), duz
    if fs[0] == "oynak":
        mes = np.clip(fs[1] * M["P"]["oyn60"][t, j], S7_OYN_KIRP[0], S7_OYN_KIRP[1])
        return G * (1.0 - mes), duz
    if fs[0] == "yapi":
        W = M7.m7_pencere(M["Lf"], t, j, 6)
        Gm = M7.m7_pencere(M["P"]["gec"], t, j, 6)
        W = np.where(Gm, W, np.nan)
        with np.errstate(invalid="ignore"):
            mn = np.nanmin(np.where(np.isfinite(W), W, np.inf), axis=1)
        mn = np.where(np.isfinite(mn), mn, np.nan)
        lev = mn * S7_YAPI_ALT
        with np.errstate(invalid="ignore"):
            duz = G <= lev
        return np.where(duz, G * S7_YAPI_DUZ, lev), duz
    raise S7Hata(f"fiyat stopu türü: {fs}")


def s7_cikis(M: Dict[str, Any], j: np.ndarray, t: np.ndarray, spec: Dict[str, Any], kayma: float = 0.0
             ) -> Dict[str, np.ndarray]:
    """Her (j, t) girişi için (g = t + 1, geçerli bar varsayılır) çıkış: satır x, fiyat, tür, açık, seviye,
    çıkış geçersiz. Fiyat stopu yalnız d <= u (aynı gün stop önce) ve süre çıkışından önce."""
    P = M["P"]; AO, ACf, gec = P["AO"], P["ACf"], P["gec"]
    Lf = M["Lf"]
    son = M["son"]
    j = np.asarray(j, np.int64); t = np.asarray(t, np.int64)
    g = t + 1
    n = len(j)
    u = M["nx"][g, j].astype(np.int64)
    kacik = u >= son
    kx = np.where(kacik, son, u + 1)
    ub = np.where(kacik, son, u)
    G = AO[g, j]
    lev, duz = s7_seviye(M, j, t, G, spec)
    tur = np.where(kacik, 3, 0).astype(np.int8)
    xr = kx.copy()
    fiyat = np.where(kacik, ACf[son, j], AO[kx, j])
    nsure = spec.get("sure")
    hasp = np.isfinite(lev)
    if hasp.any() or nsure:
        cnt = np.zeros(n, np.int64)
        act = np.arange(n)
        if not nsure:
            act = act[hasp]
        d = g.copy()
        while act.size:
            dd = d[act]; jj = j[act]
            gv = gec[dd, jj]
            with np.errstate(invalid="ignore"):
                hp = gv & (Lf[dd, jj] <= lev[act])
            if hp.any():
                a = act[hp]; da = dd[hp]
                tur[a] = 1; xr[a] = da
                fiyat[a] = np.minimum(lev[a], AO[da, j[a]]) * (1.0 - kayma)
            ht = np.zeros(len(act), bool)
            if nsure:
                cnt[act] += gv
                ht = (~hp) & gv & (cnt[act] == nsure) & (dd + 1 <= son)
                if ht.any():
                    a = act[ht]; e = dd[ht] + 1
                    ayni = (~kacik[a]) & (e == kx[a])
                    a2 = a[~ayni]; e2 = e[~ayni]
                    tur[a2] = 2; xr[a2] = e2; fiyat[a2] = AO[e2, j[a2]]
            bitti = hp | ht | (dd >= ub[act])
            act = act[~bitti]
            d[act] += 1
    acik = tur == 3
    with np.errstate(invalid="ignore", divide="ignore"):
        r = fiyat / G - 1.0
    cg = (~acik) & (tur != 1) & (~gec[xr, j])
    xs = np.where(tur == 1, xr + 1, xr)
    return {"j": j, "t": t, "g": g, "x": xr, "x_slot": xs, "acik": acik, "tur": tur, "cikis": fiyat, "giris": G,
            "r": r, "seviye": lev, "yapi_duz": duz, "cikis_gecersiz": cg, "sure": xr - g}


def s7_simule(M: Dict[str, Any], spec: Dict[str, Any], ele: Optional[np.ndarray] = None, kayma: float = 0.0
              ) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Durum makinesi (S2): hisse başına işaretler satır sırasıyla; açık işlem yokken ve işaret ELENMEMİŞSE giriş.
    ele: M['sj'] / M['st'] sırasıyla hizalı ELENEN göstergesi."""
    sj, st = M["sj"], M["st"]
    gec = M["P"]["gec"]
    g = st + 1
    inr = (g >= M["rbas"]) & (g <= M["rson"])
    keep = inr.copy()
    say = {"ham_isaret": int(len(st)), "isaret_giris_araliginda": int(inr.sum())}
    if ele is not None:
        if len(ele) != len(st):
            raise S7Hata("ele dizisi işaret listesiyle hizalı değil")
        say["elenen_isaret_araliginda"] = int((inr & ele).sum())
        keep &= ~ele
    ik = np.flatnonzero(keep)
    jk = sj[ik]; tk = st[ik]
    vk = gec[tk + 1, jk]
    E = s7_cikis(M, jk[vk], tk[vk], spec, kayma)
    pos = np.full(len(ik), -1, np.int64)
    pos[np.flatnonzero(vk)] = np.arange(int(vk.sum()))
    nxt = np.where(E["tur"] == 1, E["x"] + 1, E["x"])
    acik = E["acik"]
    bas = np.searchsorted(jk, np.arange(len(M["P"]["sem"])), side="left")
    bit = np.searchsorted(jk, np.arange(len(M["P"]["sem"])), side="right")
    sec: List[int] = []
    gecersiz = 0; atlanan = 0
    for jj in np.flatnonzero(bit > bas):
        a, b = int(bas[jj]), int(bit[jj])
        ts = tk[a:b]
        k = a
        while k < b:
            p = pos[k]
            if p < 0:
                gecersiz += 1; k += 1
                continue
            sec.append(p)
            if acik[p]:
                atlanan += b - k - 1
                break
            k2 = a + int(np.searchsorted(ts, nxt[p], side="left"))
            atlanan += k2 - k - 1
            k = k2
    sec_a = np.array(sec, np.int64)
    tab = pd.DataFrame({k: v[sec_a] for k, v in E.items()})
    tab["isaret"] = ik[np.flatnonzero(vk)][sec_a]      # M['sj'] / M['st'] dizinindeki sıra
    say.update({"giris_gecersiz_atilan": gecersiz, "acik_islem_varken_atlanan": int(atlanan), "islem": int(len(tab)),
                "yapi_duzeltme": int(tab["yapi_duz"].sum()),
                "tur_sayim": {S7_TUR_AD[int(k)]: int(v) for k, v in tab["tur"].value_counts().sort_index().items()}})
    return tab, say


def s7_spec(ad: str) -> Dict[str, Any]:
    """Varyant adı -> tanım; birleşik ad 'F+Z' (ör. 'SABIT_10+SURE_40')."""
    if "+" in ad:
        a, b = ad.split("+")
        sp = dict(S7_VARYANT[a]); sp.update(S7_VARYANT[b])
        return sp
    return S7_VARYANT[ad]


# ------------------------------------------------------------------ ANA TABLO (S5)
def s7_ana(M: Dict[str, Any], tab: pd.DataFrame, es_iste: bool = True
           ) -> Tuple[pd.DataFrame, Optional[Dict[str, np.ndarray]], Dict[str, int]]:
    """Çıkış geçerli, x3'süz, r sonlu, en az bir eşli işlemler (Ç386 ana tablo tanımı) + eş yapısı."""
    cs = M["cs"]
    j = tab["j"].to_numpy(); t = tab["t"].to_numpy(); x = tab["x"].to_numpy()
    x3 = (cs[x, j] - cs[t, j]) > 0
    m = (~tab["cikis_gecersiz"].to_numpy(bool)) & (~x3) & np.isfinite(tab["r"].to_numpy(float))
    say = {"islem": int(len(tab)), "cikis_gecersiz": int(tab["cikis_gecersiz"].sum()), "x3": int(x3.sum())}
    sub = tab[m].reset_index(drop=True)
    if not es_iste:
        return sub, None, say
    es = B7.b7_es_kur(M["P"], M["K"], M["havuz"], sub[["j", "t", "x", "acik"]], cs)
    ok = es["n"] > 0
    say["es_yok"] = int((~ok).sum())
    say["ana"] = int(ok.sum())
    return sub[ok].reset_index(drop=True), B7.b7_es_alt(es, ok), say


def s7_es_ort(es: Dict[str, np.ndarray]) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(es["n"] > 0, es["S"] / np.maximum(es["n"], 1), np.nan)


# ------------------------------------------------------------------ PORTFÖY (S7)
def s7_yil_sonlari(tarih: pd.DatetimeIndex, y0: int, y1: int) -> np.ndarray:
    yil = tarih.year.to_numpy()
    return np.array([int(np.nonzero(yil == y)[0].max()) for y in range(y0, y1 + 1) if (yil == y).any()])


def s7_portfoy(M: Dict[str, Any], tab: pd.DataFrame, r0: int, r1: int, sira: int, maliyet: float,
               tohum0: int = S7_P2_TOHUM, es: Optional[Dict[str, np.ndarray]] = None, gunluk: bool = True,
               rp_tohum: int = S7_RP_TOHUM) -> Dict[str, Any]:
    """10 yuvalı portföy: giriş satırı r0 .. r1 arasındaki işlemler; değer r1 kapanışında. es verilirse her sırada
    rastgele portföy (Ç386 P2: aynı gün, aynı kova, sinyalsiz eş; aynı tarihler; aynı maliyet)."""
    P = M["P"]; ACf, AO = P["ACf"], P["AO"]
    g_all = tab["g"].to_numpy(np.int64)
    m = (g_all >= r0) & (g_all <= r1)
    sub = tab[m].reset_index(drop=True)
    g = sub["g"].to_numpy(np.int64); xs = sub["x_slot"].to_numpy(np.int64); xv = sub["x"].to_numpy(np.int64)
    r = sub["r"].to_numpy(float); jj = sub["j"].to_numpy(np.int64)
    # r1 sonrasına taşan işlemler r1 kapanışında değerlenir (b7_p2_deger ile aynı)
    tarih = M["tarih"]
    Yr = s7_yil_sonlari(tarih[: r1 + 1], int(tarih[r0].year), int(tarih[r1].year))
    if Yr[-1] != r1:
        Yr = np.append(Yr, r1)
    top, top_r, dd, yil = [], [], [], []
    rng_r = np.random.default_rng(rp_tohum)
    esm = None
    if es is not None:
        esm = {k: (v[m] if k in ("n", "S", "duz", "off") else v) for k, v in es.items()}
    for k in range(sira):
        rng = np.random.default_rng(tohum0 + k)
        ai, as_ = B7.b7_p2_sec(g, xs, rng)
        V = B7.b7_p2_deger(ai, as_, g, xv, r, jj, Yr, ACf, AO, maliyet)
        top.append(V[-1] - 1.0)
        yil.append(B7.b7_yillik(V))
        if gunluk:
            nav = s7_nav(ai, as_, g, xv, r, jj, ACf, AO, maliyet, r0, r1)
            dd.append(float(np.min(nav / np.maximum.accumulate(nav) - 1.0)))
        if esm is not None and len(ai):
            n = esm["n"][ai]
            kk = np.minimum((rng_r.random(len(ai)) * n).astype(np.int64), np.maximum(n - 1, 0))
            idx = esm["off"][ai] + kk
            rr = np.zeros(len(r)); jr = jj.copy()
            rr[ai] = esm["Rm"][idx]; jr[ai] = esm["jm"][idx]
            Vr = B7.b7_p2_deger(ai, as_, g, xv, rr, jr, Yr, ACf, AO, maliyet)
            top_r.append(Vr[-1] - 1.0)
    top = np.array(top)
    yil_sayi = (tarih[r1] - tarih[r0]).days / 365.25
    med = float(np.median(top)) if len(top) else np.nan
    yy = np.array(yil) if yil else np.zeros((0, len(Yr)))
    out = {"n_islem": int(len(sub)), "sira": sira, "toplam_ortanca": med,
           "toplam_p5": float(np.percentile(top, 5)) if len(top) else np.nan,
           "toplam_p95": float(np.percentile(top, 95)) if len(top) else np.nan,
           "yillik_bilesik": float((1 + med) ** (1 / yil_sayi) - 1) if np.isfinite(med) and yil_sayi > 0 else np.nan,
           "yil_ortanca": {str(int(tarih[y].year)): float(np.median(yy[:, i])) for i, y in enumerate(Yr)} if len(yy) else {},
           "en_kotu_yil_ortanca": float(np.median(yy.min(axis=1))) if len(yy) else np.nan}
    if gunluk and dd:
        out["en_buyuk_dusus_ortanca"] = float(np.median(dd))
        out["getiri_dusus_orani"] = float(out["yillik_bilesik"] / abs(out["en_buyuk_dusus_ortanca"])) \
            if out["en_buyuk_dusus_ortanca"] < 0 else np.nan
    if top_r:
        tr = np.array(top_r)
        out.update({"rastgele_ortanca": float(np.median(tr)), "rastgele_p90": float(np.percentile(tr, 90)),
                    "kural_rastgele_yuzdelik": float(np.mean(tr < med)), "rastgele_90_gecer": bool(med > np.percentile(tr, 90))})
    return out


def s7_nav(ai, as_, g, xv, r, jj, ACf, AO, maliyet, r0, r1) -> np.ndarray:
    """Günlük portföy değeri r0 .. r1 (her satır kapanışı): açık işlem cap x ACf / AO[g], kapanan işlem gerçekleşmiş
    değerle; r1'den sonra kapanan işlem r1'e kadar açık değerlenir (b7_p2_deger yıl sonlarıyla aynı)."""
    xv2 = np.where(xv <= r1, xv, r1 + 10 ** 6)
    T = r1 + 1
    nav = np.zeros(T)
    for s in range(S7_YUVA):
        sel = ai[as_ == s]
        if len(sel) == 0:
            nav += 1.0 / S7_YUVA
            continue
        sel = sel[np.argsort(g[sel], kind="stable")]
        gs = g[sel]; xs = xv2[sel]; js = jj[sel]
        carp = (1.0 + r[sel]) * (1.0 - maliyet)
        cap_son = (1.0 / S7_YUVA) * np.cumprod(carp)
        cap_once = np.concatenate([[1.0 / S7_YUVA], cap_son[:-1]])
        lvl = np.full(T, np.nan); lvl[0] = 1.0 / S7_YUVA
        ic = xs <= r1
        lvl[xs[ic]] = cap_son[ic]
        lvl = pd.Series(lvl).ffill().to_numpy()
        L = np.maximum(np.minimum(xs, T) - gs, 0)
        if L.sum():
            k = np.repeat(np.arange(len(sel)), L)
            off = np.arange(L.sum()) - np.repeat(np.cumsum(L) - L, L)
            d = gs[k] + off
            lvl[d] = cap_once[k] * ACf[d, js[k]] / AO[gs[k], js[k]]
        nav += lvl
    return nav[r0:]


def s7_hep_tut(M: Dict[str, Any], r0: int, r1: int) -> Dict[str, Any]:
    """L evreni eşit ağırlıklı günlük açılıştan açılışa (b7_hep_tut_L tanımı) r0 .. r1; toplam ve yıllık bileşik."""
    P, K = M["P"], M["K"]
    AO = P["AO"]; gec = P["gec"]; ev = K["ev"]; cs = M["cs"]
    gun = []
    for d in range(max(r0, 1), min(r1, len(P["tarih"]) - 2) + 1):
        m = ev[d - 1] & gec[d] & gec[d + 1] & ((cs[d + 1] - cs[d]) == 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            v = AO[d + 1, m] / AO[d, m] - 1.0
        v = v[np.isfinite(v)]
        gun.append(v.mean() if len(v) else 0.0)
    gun = np.array(gun)
    top = float(np.prod(1 + gun) - 1)
    ys = (M["tarih"][r1] - M["tarih"][r0]).days / 365.25
    nav = np.cumprod(1 + gun)
    dd = float(np.min(nav / np.maximum.accumulate(nav) - 1.0)) if len(nav) else np.nan
    return {"toplam": top, "yillik_bilesik": float((1 + top) ** (1 / ys) - 1) if ys > 0 else np.nan,
            "en_buyuk_dusus": dd}


# ------------------------------------------------------------------ SEPET (S8)
def s7_sepet(M: Dict[str, Any], tab: pd.DataFrame, r0: int, r1: int) -> pd.DataFrame:
    """Günlük eşit ağırlıklı sepet getirisi (maliyetsiz / maliyetli) ve açık işlem sayısı, satır r0 .. r1."""
    P = M["P"]; AO, ACf = P["AO"], P["ACf"]
    T = r1 + 1
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); j = tab["j"].to_numpy(np.int64)
    tur = tab["tur"].to_numpy(); c = tab["cikis"].to_numpy(float)
    m = (x >= r0) & (g <= r1)
    g, x, j, tur, c = g[m], x[m], j[m], tur[m], c[m]
    L = np.minimum(x, r1) - g + 1
    k = np.repeat(np.arange(len(g)), L)
    off = np.arange(L.sum()) - np.repeat(np.cumsum(L) - L, L)
    d = g[k] + off
    jk = j[k]
    with np.errstate(invalid="ignore", divide="ignore"):
        onceki = np.where(d == g[k], AO[d, jk], ACf[np.maximum(d - 1, 0), jk])
        son_gun = d == x[k]
        acilis_cikis = son_gun & (tur[k] == 0) | son_gun & (tur[k] == 2)
        fiyat_cikis = son_gun & (tur[k] == 1)
        bitis = np.where(acilis_cikis, AO[d, jk], np.where(fiyat_cikis, c[k], ACf[d, jk]))
        ret = bitis / onceki - 1.0
    ret = np.where(np.isfinite(ret), ret, 0.0)
    sec = (d >= r0) & (d <= r1)
    d = d[sec]; ret = ret[sec]; kap = (son_gun & (tur[k] != 3))[sec]
    sm = np.bincount(d - r0, weights=ret, minlength=T - r0)
    n = np.bincount(d - r0, minlength=T - r0).astype(float)
    nk = np.bincount(d - r0, weights=kap.astype(float), minlength=T - r0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ort = np.where(n > 0, sm / np.maximum(n, 1), 0.0)
        maly = np.where(n > 0, S7_MALIYET * nk / np.maximum(n, 1), 0.0)
    return pd.DataFrame({"satir": np.arange(r0, T), "tarih": M["tarih"][r0:T], "getiri": ort, "getiri_m": ort - maly,
                         "acik_n": n})


def s7_boot_birlesik(fark: Dict[str, pd.DataFrame], B: int, tohum: int, sutun: str = "f") -> Dict[str, Any]:
    """Birleşik (pazar x ay kümeli) ve pazar başına özyükleme: yıllık = ortalama günlük x 252."""
    parca = []
    for pz, df in fark.items():
        ay = pd.DatetimeIndex(df["tarih"]).to_period("M").astype(str)
        parca.append(pd.DataFrame({"k": pz + ":" + np.asarray(ay), "f": df[sutun].to_numpy(float), "pz": pz}))
    D = pd.concat(parca, ignore_index=True)
    kid, kn = pd.factorize(D["k"], sort=True)
    K = len(kn)
    s = np.bincount(kid, weights=D["f"].to_numpy(), minlength=K); c = np.bincount(kid, minlength=K).astype(float)
    W = B7.b7_W(K, B, tohum)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = (W @ s) / (W @ c) * 252
    out = {"yillik": float(D["f"].mean() * 252), "alt": float(np.percentile(b, 2.5)), "ust": float(np.percentile(b, 97.5)),
           "p_tek": float((np.sum(b <= 0) + 1) / (len(b) + 1)), "gun": int(len(D)), "kume": K, "pazar": {}}
    for pz in fark:
        mm = (D["pz"] == pz).to_numpy()
        kk, kkn = pd.factorize(D["k"][mm], sort=True)
        Kp = len(kkn)
        sp = np.bincount(kk, weights=D["f"].to_numpy()[mm], minlength=Kp)
        cp = np.bincount(kk, minlength=Kp).astype(float)
        Wp = B7.b7_W(Kp, B, tohum + 1 + len(out["pazar"]))
        with np.errstate(invalid="ignore", divide="ignore"):
            bp = (Wp @ sp) / (Wp @ cp) * 252
        out["pazar"][pz] = {"yillik": float(D["f"].to_numpy()[mm].mean() * 252), "alt": float(np.percentile(bp, 2.5)),
                            "ust": float(np.percentile(bp, 97.5)), "gun": int(mm.sum())}
    out["a"] = bool(out["alt"] > 0 and not any(v["ust"] < 0 for v in out["pazar"].values()))
    return out


def s7_s1_aylik(fark: Dict[str, pd.DataFrame], sutun: str = "f") -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Küme (pazar x ay) toplamları, gün sayıları ve pazar kimliği (S9 işaret çevirme için)."""
    S, C, Z = [], [], []
    for zi, (pz, df) in enumerate(fark.items()):
        ay = pd.DatetimeIndex(df["tarih"]).to_period("M").astype(str)
        g = pd.DataFrame({"ay": np.asarray(ay), "f": df[sutun].to_numpy(float)}).groupby("ay")["f"].agg(["sum", "count"])
        S.append(g["sum"].to_numpy()); C.append(g["count"].to_numpy(float)); Z.append(np.full(len(g), zi))
    return np.concatenate(S), np.concatenate(C), np.concatenate(Z)


def s7_s1_a_hizli(S: np.ndarray, C: np.ndarray, Z: np.ndarray, W: np.ndarray, Wz: List[np.ndarray]) -> bool:
    """(a) birleşik alt > 0 VE hiçbir pazarın üst ucu < 0 değil (küme toplamlarından)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        b = (W @ S) / (W @ C)
    if not np.percentile(b, 2.5) > 0:
        return False
    for zi, Wp in enumerate(Wz):
        m = Z == zi
        with np.errstate(invalid="ignore", divide="ignore"):
            bp = (Wp @ S[m]) / (Wp @ C[m])
        if np.percentile(bp, 97.5) < 0:
            return False
    return True


# ------------------------------------------------------------------ ÖZELLİKLER (S10)
def s7_matrisler(P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray, kol: str
                 ) -> Dict[str, Any]:
    """`m7_matrisler` gövdesi, temas kolu parametreli (m7 'C2'ye sabit). kol = 'C2' -> Ç387 ile aynı."""
    ACf, AO, gec, DV = P["ACf"], P["AO"], P["gec"], P["DV"]
    ev = K["ev"]
    t0 = time.time()
    ALT, UST = B7.b7_bant(ACf, gec)
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, kol)
    sig = B7.b7_ham_sinyal(ACf, AO, gec, ALT, alt, ev)
    with np.errstate(invalid="ignore", divide="ignore"):
        ORTA = (ALT + UST) / 2.0
        BW = (UST - ALT) / ORTA
    KON = B7.b7_konum(ACf, ALT, UST)
    del ust
    ACdf = pd.DataFrame(ACf)
    SMA = ACdf.rolling(200, min_periods=200).mean().to_numpy()
    MX250 = ACdf.rolling(250, min_periods=250).max().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        DD = ACf / MX250 - 1.0
    del MX250
    r60 = ACdf.rolling(60, min_periods=60)
    with np.errstate(invalid="ignore", divide="ignore"):
        KUTU = (r60.max().to_numpy() - r60.min().to_numpy()) / r60.median().to_numpy()
    del r60, ACdf
    DVg = np.where(gec & np.isfinite(DV), DV, np.nan)
    DV60 = pd.DataFrame(DVg).rolling(60, min_periods=1).mean().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        VR = DVg / DV60
        R1 = np.full_like(ACf, np.nan)
        R1[1:] = ACf[1:] / ACf[:-1] - 1.0
    del DV60
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    T = ACf.shape[0]
    mret = np.full(T, np.nan)
    for d in range(1, T):
        m = ev[d] & gec[d] & gec[d - 1] & ((cs[d] - cs[d - 1]) == 0) & np.isfinite(R1[d])
        if m.any():
            mret[d] = R1[d, m].mean()
    p_ret20 = pd.Series(mret).rolling(20, min_periods=20).sum().to_numpy()
    with np.errstate(invalid="ignore"):
        smaok = ev & np.isfinite(SMA)
        p_sma = np.where(smaok.sum(1) > 0, ((ACf > SMA) & smaok).sum(1) / np.maximum(smaok.sum(1), 1), np.nan)
    nev = ev.sum(1)
    p_sig = np.where(nev > 0, (sig & ev).sum(1) / np.maximum(nev, 1), np.nan)
    q20 = np.full(T, np.nan)
    for d in range(T):
        m = ev[d] & np.isfinite(KUTU[d])
        if m.any():
            q20[d] = np.percentile(KUTU[d, m], 20)
    s7_log.info("matrisler (%s) %.0f sn", kol, time.time() - t0)
    return {"ALT": ALT, "UST": UST, "alt": alt, "sig": sig, "ORTA": ORTA, "BW": BW, "KON": KON, "SMA": SMA, "DD": DD,
            "KUTU": KUTU, "DVg": DVg, "VR": VR, "R1": R1, "p_ret20": p_ret20, "p_sma": p_sma, "p_sig": p_sig,
            "q20": q20}


def s7_std_pencere(W: np.ndarray, en_az: int) -> np.ndarray:
    fin = np.isfinite(W)
    c = fin.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        s = np.nanstd(np.where(fin, W, np.nan), axis=1, ddof=1)
    return np.where(c >= en_az, s, np.nan)


def s7_ozellik_hesap(P: Dict[str, Any], K: Dict[str, np.ndarray], Hf: np.ndarray, Lf: np.ndarray,
                     hedef: pd.DataFrame, gecmis: pd.DataFrame, kol: str = "C1", dizi: bool = True,
                     yeni: bool = True) -> Tuple[pd.DataFrame, Optional[np.ndarray]]:
    """`m7_ozellik_hesap` ile aynı 34 özellik (kol parametreli matrislerle) + 9 yeni (S10) + LSTM dizisi."""
    M = s7_matrisler(P, K, Hf, Lf, kol)
    ACf, AO, gec = P["ACf"], P["AO"], P["gec"]
    jj = hedef["j"].to_numpy(np.int64); tt = hedef["t"].to_numpy(np.int64)
    n = len(jj)
    F: Dict[str, np.ndarray] = {}
    pen = M7.m7_pencere
    with np.errstate(invalid="ignore", divide="ignore"):
        F["bw"] = M["BW"][tt, jj]
        F["bw_sira250"] = np.full(n, np.nan)
        F["dd250"] = M["DD"][tt, jj]
        F["min125_uzak"] = np.full(n, np.nan); F["min125_gun"] = np.full(n, np.nan)
        for a, b in M7.m7_parca(n):
            W = pen(M["BW"], tt[a:b], jj[a:b], 250)
            F["bw_sira250"][a:b] = M7.m7_sira_payi(W, F["bw"][a:b], 125)
            W = pen(ACf, tt[a:b], jj[a:b], 125)
            tam = np.isfinite(W).all(1)
            mn = np.min(np.where(np.isfinite(W), W, np.inf), axis=1)
            yer = 124 - np.argmin(W[:, ::-1], axis=1)
            F["min125_uzak"][a:b] = np.where(tam, ACf[tt[a:b], jj[a:b]] / mn - 1.0, np.nan)
            F["min125_gun"][a:b] = np.where(tam, 124 - yer, np.nan)
        F["konum"] = M["KON"][tt, jj]
        tm20 = tt - 20
        F["orta_d20"] = np.where(tm20 >= 0, M["ORTA"][tt, jj] / M["ORTA"][np.maximum(tm20, 0), jj] - 1.0, np.nan)
        F["c_sma200"] = ACf[tt, jj] / M["SMA"][tt, jj] - 1.0
        tm60 = tt - 60
        F["sma200_d60"] = np.where(tm60 >= 0, M["SMA"][tt, jj] / M["SMA"][np.maximum(tm60, 0), jj] - 1.0, np.nan)
        F["oyn60"] = P["oyn60"][tt, jj]
        F["mom60"] = P["mom60"][tt, jj]
        F["log_dv20"] = np.log(P["dv20"][tt, jj])
        F["kutu60"] = M["KUTU"][tt, jj]
        tm59 = tt - 59
        F["net60"] = np.where(tm59 >= 0, ACf[tt, jj] / ACf[np.maximum(tm59, 0), jj] - 1.0, np.nan)
        F["hacim_5_60"] = np.full(n, np.nan)
        for a, b in M7.m7_parca(n):
            W = pen(M["DVg"], tt[a:b], jj[a:b], 60)
            F["hacim_5_60"][a:b] = np.nanmean(W[:, -5:], axis=1) / np.nanmean(W, axis=1)
        F["govde"] = (ACf[tt, jj] - AO[tt, jj]) / AO[tt, jj]
        s = M7.m7_son_alt(M["alt"], tt, jj)
        sv = np.maximum(s, 0)
        F["alt_fitil"] = np.where(s >= 0, (np.minimum(AO[sv, jj], ACf[sv, jj]) - Lf[sv, jj]) / ACf[sv, jj], np.nan)
        F["temas_gun"] = np.where(s >= 0, tt - s, np.nan).astype(float)
    g = gecmis[["j", "t", "x", "r", "sure", "acik"]].copy()
    g["s_alt"] = M7.m7_son_alt(M["alt"], g["t"].to_numpy(np.int64), g["j"].to_numpy(np.int64))
    G = M7.m7_gecmis(jj, tt, g)
    for k in M7.M7_GECMIS:
        F[k] = G[k].to_numpy()
    Hw = M7.m7_haftalik(P, Hf, Lf)
    wprev = Hw["wk"][tt] - 1
    okw = wprev >= 0
    wp = np.maximum(wprev, 0)
    F["h_konum"] = np.where(okw, Hw["KONw"][wp, jj], np.nan)
    F["h_bw"] = np.where(okw, Hw["BWw"][wp, jj], np.nan)
    F["h_bw_sira104"] = np.where(okw, M7.m7_sira_payi(pen(Hw["BWw"], wp, jj, 104), F["h_bw"], 52), np.nan)
    Aw = pen(Hw["altw"], wp, jj, 52); Uw = pen(Hw["ustw"], wp, jj, 52)
    F["h_salinim52"] = np.where(okw, M7.m7_salinim(Aw, Uw), np.nan).astype(float)
    del Hw, Aw, Uw
    F["p_ret20"] = M["p_ret20"][tt]
    F["p_sma200"] = M["p_sma"][tt]
    F["p_sinyal"] = M["p_sig"][tt]
    with np.errstate(invalid="ignore"):
        F["col_ici"] = ((M["KUTU"][tt, jj] <= M["q20"][tt]) & (M["DD"][tt, jj] <= -0.25)).astype(float)
    sutun = list(M7.M7_OZ)
    if yeni:
        sutun += S7_YENI
        for k in S7_YENI:
            F[k] = np.full(n, np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            LR = np.full_like(ACf, np.nan)
            LR[1:] = np.log(ACf[1:] / ACf[:-1])
            for a, b in M7.m7_parca(n):
                ta, ja = tt[a:b], jj[a:b]
                W = pen(M["R1"], ta, ja, 250)
                c = np.isfinite(W).sum(1)
                mn = np.min(np.where(np.isfinite(W), W, np.inf), axis=1)
                F["dd1_250"][a:b] = np.where(c >= 60, mn, np.nan)
                W = pen(M["R1"], ta, ja, 60)
                F["n_d10_60"][a:b] = (np.where(np.isfinite(W), W, 0.0) <= -0.10).sum(1)
                F["r20"][a:b] = np.where(ta - 20 >= 0, ACf[ta, ja] / ACf[np.maximum(ta - 20, 0), ja] - 1.0, np.nan)
                W = np.where(pen(gec, ta, ja, 6), pen(Lf, ta, ja, 6), np.nan)
                mn = np.min(np.where(np.isfinite(W), W, np.inf), axis=1)
                F["lf6_c"][a:b] = np.where(np.isfinite(mn), mn / ACf[ta, ja] - 1.0, np.nan)
                Wc = pen(ACf, ta, ja, 20); Wa = pen(M["ALT"], ta, ja, 20); Wg = pen(gec, ta, ja, 20)
                F["alt_alti20"][a:b] = (Wg & np.isfinite(Wa) & (np.where(np.isfinite(Wc), Wc, np.inf) < Wa)).sum(1)
                Wo = pen(AO, ta, ja, 10); Wp = pen(ACf, ta - 1, ja, 10); Wg = pen(gec, ta, ja, 10)
                bos = Wg & np.isfinite(Wo) & np.isfinite(Wp) & ((Wo / Wp - 1.0) <= -0.05)
                F["bosluk10"][a:b] = bos.any(1).astype(float)
                s20 = s7_std_pencere(pen(LR, ta, ja, 20), 15)
                s250 = s7_std_pencere(pen(LR, ta, ja, 250), 200)
                F["oyn20_250"][a:b] = s20 / s250
                W = pen(M["DVg"], ta, ja, 60)
                F["hacim5max_60"][a:b] = np.nanmax(np.where(np.isfinite(W[:, -5:]), W[:, -5:], -np.inf), axis=1) \
                    / np.nanmean(W, axis=1)
                W = pen(ACf, ta, ja, 250)
                tam = np.isfinite(W).all(1)
                mn = np.min(np.where(np.isfinite(W), W, np.inf), axis=1)
                F["min250_uzak"][a:b] = np.where(tam, ACf[ta, ja] / mn - 1.0, np.nan)
            F["hacim5max_60"] = np.where(np.isfinite(F["hacim5max_60"]), F["hacim5max_60"], np.nan)
        del LR
    D = pd.DataFrame({k: np.asarray(F[k], float) for k in sutun})
    S = None
    if dizi:
        S = np.empty((n, S7_DIZI, 4), np.float32)
        for a, b in M7.m7_parca(n):
            for c, ad in enumerate(("R1", "KON", "BW", "VR")):
                S[a:b, :, c] = pen(M[ad], tt[a:b], jj[a:b], S7_DIZI).astype(np.float32)
    del M
    gc.collect()
    return D, S


# ------------------------------------------------------------------ İŞARET TABLOSU, BÖLME, ELEME (S11, S13)
def s7_isaret_kimlik(M: Dict[str, Any]) -> pd.DataFrame:
    tarih = M["tarih"]
    st = M["st"]; sj = M["sj"]
    return pd.DataFrame({"isaret": np.arange(len(st)), "j": sj, "t": st, "sembol": [M["P"]["sem"][k] for k in sj],
                         "sinyal_gunu": tarih[st]})


def s7_bolme(tab: pd.DataFrame, tarih: pd.DatetimeIndex) -> np.ndarray:
    """Temel tablo işlemleri: egitim / egitim_disi_cikis / ambargo / sinama (ABD)."""
    gi = tarih[tab["g"].to_numpy()]; ci = tarih[tab["x"].to_numpy()]
    b = np.full(len(tab), "ambargo", dtype=object)
    eg = (gi >= S7_EGIT_BAS) & (gi <= S7_EGIT_SON)
    b[eg & (ci <= S7_EGIT_CIKIS)] = "egitim"
    b[eg & (ci > S7_EGIT_CIKIS)] = "egitim_disi_cikis"
    b[(gi >= S7_SIN_BAS) & (gi <= S7_SIN_SON)] = "sinama"
    return b


def s7_esik_pencere(t: np.ndarray, p: np.ndarray, yedek: float, pencere: int = S7_PENCERE,
                    en_az: int = S7_PENCERE_MIN, q: float = S7_YUZDELIK) -> Tuple[np.ndarray, np.ndarray]:
    """Her işaret için eşik = t-pencere .. t-1 satırlarındaki işaret değerlerinin q. yüzdeliği (en az `en_az`);
    yoksa yedek. Döner: eşik ve pencere sayısı. Yalnız GEÇMİŞ değerler (aynı gün dahil değil)."""
    o = np.argsort(t, kind="stable")
    ts = t[o]; ps = p[o]
    ok = np.isfinite(ps)
    ts_f = ts[ok]; ps_f = ps[ok]
    ut = np.unique(t)
    lo = np.searchsorted(ts_f, ut - pencere, side="left")
    hi = np.searchsorted(ts_f, ut, side="left")
    es = np.empty(len(ut)); sy = hi - lo
    for i in range(len(ut)):
        es[i] = np.percentile(ps_f[lo[i]:hi[i]], q) if sy[i] >= en_az else yedek
    k = np.searchsorted(ut, t)
    return es[k], sy[k]


def s7_basit_elenen(X: pd.DataFrame, t: np.ndarray, oyn_yedek: float) -> Dict[str, np.ndarray]:
    """Basit kurallar (S13): ELENEN göstergeleri (bütün işaretler için; eşik penceresi yalnız geçmiş)."""
    oyn = X["oyn60"].to_numpy(float)
    e, _ = s7_esik_pencere(t, oyn, oyn_yedek)
    with np.errstate(invalid="ignore"):
        return {S7_BASIT[0]: oyn > e,
                S7_BASIT[1]: (X["c_sma200"].to_numpy() < 0) & (X["sma200_d60"].to_numpy() < 0),
                S7_BASIT[2]: X["dd250"].to_numpy() <= -0.50,
                S7_BASIT[3]: X["r20"].to_numpy() <= -0.25}


# ------------------------------------------------------------------ MODELLER (S12)
def s7_hgb(derinlik: int, tur: int, tohum: int = S7_TOHUM):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_depth=derinlik, max_iter=tur, learning_rate=S7_HGB_LR,
                                          min_samples_leaf=S7_HGB_YAPRAK, early_stopping=False, random_state=tohum)


def s7_logkayip(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


class S7Lojistik:
    def __init__(self, C: float = S7_LOJ_C):
        self.C = C

    def fit(self, X: np.ndarray, y: np.ndarray):
        from sklearn.linear_model import LogisticRegression
        self.st = M7.m7_hazirla_AB(X, X)
        self.m = LogisticRegression(C=self.C, max_iter=2000).fit(M7.m7_donustur(X, self.st), y)
        return self

    def predict_proba1(self, X: np.ndarray) -> np.ndarray:
        return self.m.predict_proba(M7.m7_donustur(X, self.st))[:, 1]


def s7_lstm_ag(torch, nf: int):
    return M7.m7_lstm_ag(torch, nf)        # Ç387 mimarisi (çıkış logit)


class S7LSTM:
    """Z-C: Ç387 mimarisi, ikili çapraz entropi; 3 tohum olasılık ortalaması."""

    def __init__(self):
        self.ep: Dict[int, int] = {}

    @property
    def torch(self):
        return M7.m7_torch()

    def __getstate__(self):
        d = {k: v for k, v in self.__dict__.items() if k != "agl"}
        if "agl" in self.__dict__:
            d["agl_durum"] = [{k: v.detach().clone() for k, v in ag.state_dict().items()} for ag in self.agl]
            d["nf"] = len(self.st["mu"])
        return d

    def __setstate__(self, d):
        dur = d.pop("agl_durum", None)
        self.__dict__.update(d)
        if dur is not None:
            t = M7.m7_torch()
            self.agl = []
            for sd in dur:
                ag = s7_lstm_ag(t, d["nf"]); ag.load_state_dict(sd); ag.eval()
                self.agl.append(ag)

    def _olcek(self, S: np.ndarray, X: np.ndarray):
        self.st = M7.m7_hazirla_AB(X, X)
        Sf = np.asarray(S, np.float64).reshape(-1, S.shape[2])
        fin = np.isfinite(Sf)
        mu = np.array([Sf[fin[:, c], c].mean() for c in range(S.shape[2])])
        sd = np.array([Sf[fin[:, c], c].std() for c in range(S.shape[2])])
        self.smu = mu; self.ssd = np.where(sd > 0, sd, 1.0)

    def _tensor(self, S, X):
        t = self.torch
        Ss = (np.asarray(S, np.float64) - self.smu) / self.ssd
        Ss = np.where(np.isfinite(Ss), Ss, 0.0).astype(np.float32)
        Xs = M7.m7_donustur(X, self.st).astype(np.float32)
        return t.from_numpy(Ss), t.from_numpy(Xs)

    def _tur(self, ag, opt, S_t, X_t, y_t, rng):
        t = self.torch
        ag.train()
        n = len(y_t)
        o = t.from_numpy(rng.permutation(n))
        for a in range(0, n, S7_LSTM_YIGIN):
            b = o[a:a + S7_LSTM_YIGIN]
            opt.zero_grad()
            kayip = t.nn.functional.binary_cross_entropy_with_logits(ag(S_t[b], X_t[b]), y_t[b])
            kayip.backward()
            opt.step()

    def _olas(self, ag, S_t, X_t) -> np.ndarray:
        t = self.torch
        ag.eval()
        out = []
        with t.no_grad():
            for a in range(0, len(X_t), 8192):
                out.append(t.sigmoid(ag(S_t[a:a + 8192], X_t[a:a + 8192])).numpy())
        return np.concatenate(out).astype(np.float64) if out else np.zeros(0)

    def ayarla_egit(self, S, X, y, ic: np.ndarray, dog: np.ndarray, sabit_tur: Optional[Dict[int, int]] = None,
                    sure_sinir: float = S7_LSTM_DAKIKA * 60) -> Dict[str, Any]:
        t = self.torch
        t0 = time.time()
        self._olcek(S, X)
        S_t, X_t = self._tensor(S, X)
        y_t = t.from_numpy(y.astype(np.float32))
        self.agl = []
        bilgi: Dict[str, Any] = {}
        dog_p = []
        for tohum in S7_LSTM_TOHUMLAR:
            if sabit_tur is None:
                t.manual_seed(tohum); rng = np.random.default_rng(tohum)
                ag = s7_lstm_ag(t, X.shape[1]); opt = t.optim.Adam(ag.parameters(), lr=S7_LSTM_LR)
                ici = t.from_numpy(np.flatnonzero(ic)); doi = t.from_numpy(np.flatnonzero(dog))
                en_iyi = np.inf; e_iyi = 1; sabir = 0; kl = []; p_iyi = None
                for e in range(1, S7_LSTM_TUR + 1):
                    self._tur(ag, opt, S_t[ici], X_t[ici], y_t[ici], rng)
                    p = self._olas(ag, S_t[doi], X_t[doi])
                    ll = s7_logkayip(y[dog], p)
                    kl.append(ll)
                    if ll < en_iyi - 1e-12:
                        en_iyi = ll; e_iyi = e; sabir = 0; p_iyi = p
                    else:
                        sabir += 1
                        if sabir >= S7_LSTM_SABIR:
                            break
                    if time.time() - t0 > sure_sinir:
                        raise S7Hata("LSTM süre sınırı aşıldı")
                self.ep[tohum] = e_iyi
                dog_p.append(p_iyi)
                bilgi[str(tohum)] = {"dogrulama_logkayip": kl, "en_iyi_tur": e_iyi}
            else:
                self.ep[tohum] = int(sabit_tur[tohum])
            t.manual_seed(tohum + 1000); rng = np.random.default_rng(tohum + 1000)
            ag = s7_lstm_ag(t, X.shape[1]); opt = t.optim.Adam(ag.parameters(), lr=S7_LSTM_LR)
            for e in range(self.ep[tohum]):
                self._tur(ag, opt, S_t, X_t, y_t, rng)
                if time.time() - t0 > sure_sinir:
                    raise S7Hata("LSTM süre sınırı aşıldı")
            self.agl.append(ag)
        if dog_p:
            bilgi["dogrulama_logkayip_topluluk"] = s7_logkayip(y[dog], np.mean(dog_p, axis=0))
        bilgi["sure_sn"] = round(time.time() - t0, 1)
        return bilgi

    def predict_proba1(self, S, X) -> np.ndarray:
        S_t, X_t = self._tensor(S, X)
        return np.mean([self._olas(ag, S_t, X_t) for ag in self.agl], axis=0)


def s7_tahmin_C(m: S7LSTM, S, X: np.ndarray, idx: np.ndarray) -> np.ndarray:
    out = np.empty(len(idx))
    for a, b in M7.m7_parca(len(idx), 50_000):
        out[a:b] = m.predict_proba1(np.asarray(S[idx[a:b]]), X[idx[a:b]])
    return out


def s7_egit_B(X, y, ic, dog, egit, ayar=None, tohum: int = S7_TOHUM) -> Dict[str, Any]:
    izg = {}
    if ayar is None:
        for dp, it in S7_IZGARA:
            m = s7_hgb(dp, it, tohum).fit(X[ic], y[ic])
            izg[f"{dp}x{it}"] = s7_logkayip(y[dog], m.predict_proba(X[dog])[:, 1])
        ayar = min(S7_IZGARA, key=lambda a: izg[f"{a[0]}x{a[1]}"])
    m = s7_hgb(ayar[0], ayar[1], tohum).fit(X[egit], y[egit])
    return {"model": m, "ayar": tuple(ayar), "izgara_logkayip": izg}


def s7_egit_A(X, y, egit) -> Dict[str, Any]:
    return {"model": S7Lojistik().fit(X[egit], y[egit])}


def s7_egit_C(S, X, y, ic, dog, egit, sabit_tur=None) -> Dict[str, Any]:
    eg = np.flatnonzero(egit)
    if len(eg) > S7_LSTM_ORNEK:
        eg = np.sort(np.random.default_rng(S7_TOHUM).choice(eg, S7_LSTM_ORNEK, replace=False))
    m = S7LSTM()
    bilgi = m.ayarla_egit(np.asarray(S[eg]), X[eg], y[eg], ic[eg], dog[eg], sabit_tur=sabit_tur)
    return {"model": m, "bilgi": bilgi, "tur": {str(k): v for k, v in m.ep.items()}, "egit_n": int(len(eg))}


def s7_tahmin(ad: str, model, X: np.ndarray, S=None, idx: Optional[np.ndarray] = None) -> np.ndarray:
    idx = np.arange(len(X)) if idx is None else idx
    if ad == "Z-B":
        return model.predict_proba(X[idx])[:, 1]
    if ad == "Z-A":
        return model.predict_proba1(X[idx])
    return s7_tahmin_C(model, S, X, idx)
