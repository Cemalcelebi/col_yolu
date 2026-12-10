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
  AŞAMA 1: veri, test, stop_egit, ozellik, egit, plasebo, kalibrasyon, kalibrasyon2 (ek 4b8dc79), muhur  -> DUR (mühür ana modelce commit edilir)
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
        lvl = pd.Series(lvl).ffill().to_numpy(copy=True)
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


# ------------------------------------------------------------------ DÖNEM ARALIKLARI / TABLO YARDIMCILARI
def s7_aralik(M: Dict[str, Any], donem: str) -> Tuple[int, int]:
    """Giriş satırı aralığı [r0, r1]; portföy / sepet değerleme sonu r1."""
    tarih = M["tarih"]
    if donem == "egitim":
        return s7_satir(tarih, S7_EGIT_BAS, "sonraki"), s7_satir(tarih, S7_EGIT_SON, "onceki")
    if donem == "sinama":
        return s7_satir(tarih, S7_SIN_BAS, "sonraki"), M["son"]
    if donem == "avr":
        return s7_satir(tarih, S7_AVR_BAS, "sonraki"), M["son"]
    raise S7Hata(f"dönem: {donem}")


def s7_donem_maske(tab: pd.DataFrame, r0: int, r1: int) -> np.ndarray:
    g = tab["g"].to_numpy(np.int64)
    return (g >= r0) & (g <= r1)


def s7_islem_df(M: Dict[str, Any], tab: pd.DataFrame) -> pd.DataFrame:
    """Satır dosyası biçimi (TESLİM): sembol, işaret / giriş / çıkış günü, giriş, çıkış, r, süre, çıkış türü + kimlik."""
    tarih = M["tarih"]; sem = np.asarray(M["P"]["sem"], dtype=object)
    out = pd.DataFrame({
        "sembol": sem[tab["j"].to_numpy()], "sinyal_gunu": tarih[tab["t"].to_numpy()],
        "giris_gunu": tarih[tab["g"].to_numpy()], "cikis_gunu": tarih[tab["x"].to_numpy()],
        "giris": tab["giris"].to_numpy(float), "cikis": tab["cikis"].to_numpy(float), "r": tab["r"].to_numpy(float),
        "sure": tab["sure"].to_numpy(np.int64), "cikis_turu": [S7_TUR_AD[int(v)] for v in tab["tur"].to_numpy()],
        "acik": tab["acik"].to_numpy(bool), "seviye": tab["seviye"].to_numpy(float),
        "yapi_duz": tab["yapi_duz"].to_numpy(bool)})
    for k in ("j", "t", "g", "x", "x_slot", "tur", "isaret"):
        out[k] = tab[k].to_numpy()
    if "es_ort" in tab.columns:
        out["es_ort"] = tab["es_ort"].to_numpy(float); out["n_es"] = tab["n_es"].to_numpy(np.int64)
    return out


def s7_islem_geri(df: pd.DataFrame) -> pd.DataFrame:
    """Satır dosyasından motor tablosu (s7_simule sütunları)."""
    tab = df[["j", "t", "g", "x", "x_slot", "tur", "isaret"]].copy()
    tab["acik"] = df["acik"].to_numpy(bool); tab["cikis"] = df["cikis"].to_numpy(float)
    tab["giris"] = df["giris"].to_numpy(float); tab["r"] = df["r"].to_numpy(float)
    tab["seviye"] = df["seviye"].to_numpy(float); tab["yapi_duz"] = df["yapi_duz"].to_numpy(bool)
    tab["sure"] = df["sure"].to_numpy(np.int64); tab["cikis_gecersiz"] = False
    if "es_ort" in df.columns:
        tab["es_ort"] = df["es_ort"].to_numpy(float); tab["n_es"] = df["n_es"].to_numpy(np.int64)
    return tab


def s7_varyant(M: Dict[str, Any], ad: str, ele: Optional[np.ndarray] = None, kayma: float = 0.0
               ) -> Tuple[pd.DataFrame, Dict[str, np.ndarray], Dict[str, Any]]:
    """Simülasyon + ana tablo (eşli) -> (ana tab, eş, sayım)."""
    tab, say = s7_simule(M, s7_spec(ad), ele, kayma)
    ana, es, say2 = s7_ana(M, tab)
    ana["es_ort"] = s7_es_ort(es); ana["n_es"] = es["n"]
    say.update({f"ana_{k}": v for k, v in say2.items()})
    return ana, es, say


def s7_stopsuz_hali(M: Dict[str, Any], tab: pd.DataFrame) -> np.ndarray:
    """Stopa takılan işlemlerin aynı girişle kural çıkışı getirisi (diğerleri NaN; çıkış geçersizse NaN)."""
    out = np.full(len(tab), np.nan)
    m = np.isin(tab["tur"].to_numpy(), (1, 2))
    if m.any():
        E = s7_cikis(M, tab["j"].to_numpy()[m], tab["t"].to_numpy()[m], {})
        r = np.where(E["cikis_gecersiz"], np.nan, E["r"])
        out[np.flatnonzero(m)] = r
    return out


def s7_mutlak(r: np.ndarray, sure: np.ndarray, tur: Optional[np.ndarray] = None,
              r0: Optional[np.ndarray] = None) -> Dict[str, Any]:
    """S1 mutlak tablo sütunları (işlem düzeyi)."""
    r = np.asarray(r, float); f = np.isfinite(r)
    r = r[f]; sure = np.asarray(sure)[f]
    n = len(r)
    if n == 0:
        return {"n": 0}
    out = {"n": int(n), "kazanan": float(np.mean(r > 0)), "ort": float(r.mean()), "ortanca": float(np.median(r)),
           "en_kotu_5": float(np.percentile(r, 5)), "y20": float(np.mean(r <= S7_Y_ESIK)),
           "y10": float(np.mean(r <= S7_Y10_ESIK)), "k20": float(np.mean(r >= 0.20)),
           "ortanca_sure": float(np.median(sure))}
    if tur is not None:
        tur = np.asarray(tur)[f]
        st = np.isin(tur, (1, 2))
        out["stop_pay"] = float(st.mean())
        out["fiyat_stop_pay"] = float((tur == 1).mean()); out["sure_stop_pay"] = float((tur == 2).mean())
        if r0 is not None and st.any():
            v = np.asarray(r0, float)[f][st]
            v = v[np.isfinite(v)]
            out["stoplanan_n"] = int(st.sum())
            out["stoplanan_ort_r"] = float(r[st].mean())
            if len(v):
                out.update({"stoplanan_stopsuz_karli": float(np.mean(v > 0)),
                            "stoplanan_stopsuz_y20": float(np.mean(v <= S7_Y_ESIK)),
                            "stoplanan_stopsuz_ort": float(v.mean())})
    return out


def s7_portfoy_ozet(p: Dict[str, Any]) -> Dict[str, Any]:
    k = ("toplam_ortanca", "yillik_bilesik", "en_buyuk_dusus_ortanca", "getiri_dusus_orani", "en_kotu_yil_ortanca",
         "rastgele_ortanca", "rastgele_p90", "kural_rastgele_yuzdelik", "rastgele_90_gecer", "n_islem", "sira")
    return {a: p.get(a) for a in k if a in p}


def s7_donem_olc(M: Dict[str, Any], ana: pd.DataFrame, es: Optional[Dict[str, np.ndarray]], donem: str, sira: int,
                 rastgele: bool, r_stopsuz: Optional[np.ndarray] = None) -> Dict[str, Any]:
    r0, r1 = s7_aralik(M, donem)
    m = s7_donem_maske(ana, r0, r1)
    sub = ana[m]
    mt = s7_mutlak(sub["r"].to_numpy(), sub["sure"].to_numpy(), sub["tur"].to_numpy(),
                   None if r_stopsuz is None else r_stopsuz[m])
    pf = s7_portfoy(M, ana, r0, r1, sira, S7_MALIYET, es=es if rastgele else None)
    mt["portfoy"] = s7_portfoy_ozet(pf)
    return mt


def s7_seviye_mesafe(ana: pd.DataFrame) -> float:
    with np.errstate(invalid="ignore", divide="ignore"):
        v = 1.0 - ana["seviye"].to_numpy(float) / ana["giris"].to_numpy(float)
    v = v[np.isfinite(v)]
    return float(v.mean()) if len(v) else np.nan


# ------------------------------------------------------------------ AŞAMA: MAKUL STOP SEÇİMİ (yalnız ABD EĞİTİM)
def s7_asama_stop(M: Dict[str, Any], sira: int = S7_SIRA_EGIT, yaz: Optional[str] = None) -> Dict[str, Any]:
    """13 varyant + STOPSUZ (+ F*+Z*): ABD eğitim mutlak tablosu ve portföy ölçüsü; MAKUL STOP seçimi.
    yaz: satır dosyalarının yazılacağı pazar adı (None: yazma). Yalnız EĞİTİM özetlenir."""
    R: Dict[str, Any] = {"tablo": {}, "sayim": {}}
    stopsuz_es = None

    def tek(ad: str) -> None:
        nonlocal stopsuz_es
        t0 = time.time()
        ana, es, say = s7_varyant(M, ad)
        r0s = s7_stopsuz_hali(M, ana)
        if yaz:
            s7_islem_df(M, ana).to_parquet(s7_yol(f"islem_{yaz}_{ad}.parquet"), index=False)
            np.savez(s7_yol(f"es_{yaz}_{ad}.npz"), **es)
        mt = s7_donem_olc(M, ana, es, "egitim", sira, rastgele=False, r_stopsuz=r0s)
        r0, r1 = s7_aralik(M, "egitim")
        mm = s7_donem_maske(ana, r0, r1)
        mt["ort_mesafe"] = s7_seviye_mesafe(ana[mm])
        mt["yapi_duzeltme_egitim"] = int(ana["yapi_duz"].to_numpy()[mm].sum())
        R["tablo"][ad] = mt
        R["sayim"][ad] = {k: v for k, v in say.items()}   # getirisiz sayım (bütün dönem)
        s7_log.info("varyant %s: eğitim n %d, portföy ortanca %.4f (%.0f sn)", ad, mt["n"],
                    mt["portfoy"]["toplam_ortanca"], time.time() - t0)
        del ana, es
        gc.collect()

    for ad in ["STOPSUZ"] + S7_FIYAT_V + S7_SURE_V:
        tek(ad)
    T = R["tablo"]
    olc = lambda a: T[a]["portfoy"]["toplam_ortanca"]
    F = max(S7_FIYAT_V, key=lambda a: (olc(a), T[a]["ort_mesafe"]))
    Z = max(S7_SURE_V, key=lambda a: (olc(a), S7_VARYANT[a]["sure"]))
    FZ = f"{F}+{Z}"
    tek(FZ)
    adaylar = [(Z, 3), (F, 2), (FZ, 1)]                   # eşitlikte sıra: Z* > F* > F*+Z*
    MAKUL = max(adaylar, key=lambda a: (olc(a[0]), a[1]))[0]
    R.update({"F_yildiz": F, "Z_yildiz": Z, "FZ": FZ, "makul_stop": MAKUL,
              "olcu": "10 yuvalı maliyetli portföy toplam getirisi ortancası (ABD eğitim, 50 sıra)",
              "makul_stopsuzu_geciyor": bool(olc(MAKUL) > olc("STOPSUZ"))})
    return R


# ------------------------------------------------------------------ AŞAMA: İŞARET ÖZELLİKLERİ
def s7_isaret_ozellik(M: Dict[str, Any], gecmis: pd.DataFrame, dizi: bool = True,
                      maske: Optional[np.ndarray] = None) -> Tuple[pd.DataFrame, Optional[np.ndarray]]:
    """Bütün C1 ham işaretleri (M['sj'], M['st'] sırası) için 43 özellik + dizi. maske: yalnız bu işaretler."""
    kim = s7_isaret_kimlik(M)
    if maske is not None:
        kim = kim[maske].reset_index(drop=True)
    D, S = s7_ozellik_hesap(M["P"], M["K"], M["Hf"], M["Lf"], kim[["j", "t"]], gecmis, kol="C1", dizi=dizi)
    return pd.concat([kim, D], axis=1), S


def s7_gecmis_tab(ana: pd.DataFrame) -> pd.DataFrame:
    return ana[["j", "t", "x", "r", "sure", "acik"]].reset_index(drop=True)


# ------------------------------------------------------------------ AŞAMA: EĞİTİM VERİSİ / MODELLER
def s7_egitim_veri(M: Dict[str, Any], ana: pd.DataFrame, X_all: np.ndarray) -> Dict[str, Any]:
    """STOPSUZ ana tablo işlemleri -> X (işaret satırından), y, bölme maskeleri."""
    idx = ana["isaret"].to_numpy(np.int64)
    X = X_all[idx]
    r = ana["r"].to_numpy(float)
    bol = s7_bolme(ana, M["tarih"])
    gi = M["tarih"][ana["g"].to_numpy()]
    egit = bol == "egitim"
    dog = egit & (gi >= S7_DOG_BAS)
    return {"idx": idx, "X": X, "r": r, "y": (r <= S7_Y_ESIK).astype(float), "y10": (r <= S7_Y10_ESIK).astype(float),
            "bolme": bol, "egit": egit, "dog": np.asarray(dog), "ic": egit & ~np.asarray(dog),
            "ay": np.asarray(pd.DatetimeIndex(gi).year * 12 + pd.DatetimeIndex(gi).month)}


def s7_egitim_ici_t(M: Dict[str, Any], t: np.ndarray) -> np.ndarray:
    tarih = M["tarih"]
    a = s7_satir(tarih, S7_EGIT_BAS, "sonraki"); b = s7_satir(tarih, S7_EGIT_SON, "onceki")
    return (t >= a) & (t <= b)


def s7_modelleri_egit(V: Dict[str, Any], S_all, hizli: bool = False) -> Dict[str, Any]:
    """Z-B (ızgara, doğrulama log kaybı), Z-A, Z-C; doğrulama log kayıpları ve sabit taban."""
    X, y, ic, dog, egit = V["X"], V["y"], V["ic"], V["dog"], V["egit"]
    R: Dict[str, Any] = {"n_egitim": int(egit.sum()), "n_ic": int(ic.sum()), "n_dog": int(dog.sum()),
                         "y_egitim": int(y[egit].sum()), "y_dog": int(y[dog].sum())}
    p0 = float(y[ic].mean())
    R["dog_logkayip"] = {"sabit_taban": s7_logkayip(y[dog], np.full(int(dog.sum()), p0))}
    t0 = time.time()
    B = s7_egit_B(X, y, ic, dog, egit)
    R["Z-B"] = {"ayar": list(B["ayar"]), "izgara_logkayip": B["izgara_logkayip"], "sure_sn": round(time.time() - t0, 1)}
    mB_ic = s7_hgb(B["ayar"][0], B["ayar"][1]).fit(X[ic], y[ic])
    R["dog_logkayip"]["Z-B"] = s7_logkayip(y[dog], mB_ic.predict_proba(X[dog])[:, 1])
    A = s7_egit_A(X, y, egit)
    R["dog_logkayip"]["Z-A"] = s7_logkayip(y[dog], S7Lojistik().fit(X[ic], y[ic]).predict_proba1(X[dog]))
    MOD = {"Z-B": B["model"], "Z-A": A["model"], "ayar_B": tuple(B["ayar"])}
    t0 = time.time()
    torch = M7.m7_torch()
    if torch is None:
        R["Z-C"] = {"durum": "UYGULANAMADI (torch yok)"}
    else:
        try:
            C = s7_egit_C(S_all[V["idx"]] if not hizli else np.asarray(S_all)[V["idx"]], X, y, ic, dog, egit)
        except S7Hata as e:
            s7_log.warning("LSTM süre sınırı (%s): örneklem 200 bin sınırı zaten uygulandı -> UYGULANAMADI", e)
            C = None
        if C is None:
            R["Z-C"] = {"durum": "UYGULANAMADI (45 dakika)"}
        else:
            MOD["Z-C"] = C["model"]; MOD["tur_C"] = {int(k): int(v) for k, v in C["tur"].items()}
            R["Z-C"] = {"tur": C["tur"], "egit_n": C["egit_n"], "sure_sn": round(time.time() - t0, 1),
                        "bilgi": C["bilgi"]}
            R["dog_logkayip"]["Z-C"] = C["bilgi"].get("dogrulama_logkayip_topluluk")
    return {"rapor": R, "MOD": MOD}


def s7_tahmin_hepsi(MOD: Dict[str, Any], X_all: np.ndarray, S_all) -> Dict[str, np.ndarray]:
    out = {}
    for ad in S7_MODELLER:
        if ad not in MOD:
            continue
        out[ad] = s7_tahmin(ad, MOD[ad], X_all, S_all)
    return out


def s7_eleme_hepsi(M: Dict[str, Any], isaret: pd.DataFrame, P_tah: Dict[str, np.ndarray], yedek: Dict[str, float]
                   ) -> pd.DataFrame:
    """Tahmin, eşik, pencere sayısı, ELENEN (modeller) + basit kurallar ELENEN; işaret tablosuna eklenir."""
    t = isaret["t"].to_numpy(np.int64)
    out = isaret.copy()
    for ad, p in P_tah.items():
        k = ad.replace("-", "")
        e, n = s7_esik_pencere(t, p, yedek[ad])
        out[f"p_{k}"] = p; out[f"esik_{k}"] = e; out[f"npen_{k}"] = n
        out[f"elenen_{k}"] = p > e
    bs = s7_basit_elenen(isaret, t, yedek["oyn60"])
    for i, (ad, v) in enumerate(bs.items()):
        out[f"elenen_B{i + 1}"] = v
    return out


def s7_yedekler(M_abd: Dict[str, Any], isaret_abd: pd.DataFrame, P_tah: Dict[str, np.ndarray]) -> Dict[str, float]:
    m = s7_egitim_ici_t(M_abd, isaret_abd["t"].to_numpy(np.int64))
    out = {ad: float(np.percentile(p[m & np.isfinite(p)], S7_YUZDELIK)) for ad, p in P_tah.items()}
    o = isaret_abd["oyn60"].to_numpy(float)
    out["oyn60"] = float(np.percentile(o[m & np.isfinite(o)], S7_YUZDELIK))
    return out


def s7_en_iyi_basit(ana: pd.DataFrame, isaret: pd.DataFrame, egit: np.ndarray) -> Dict[str, Any]:
    idx = ana["isaret"].to_numpy(np.int64)
    r = ana["r"].to_numpy(float)
    tab = {}
    for i, ad in enumerate(S7_BASIT):
        e = isaret[f"elenen_B{i + 1}"].to_numpy(bool)[idx]
        kal = egit & ~e
        tab[ad] = {"kalan_n": int(kal.sum()), "elenen_n": int((egit & e).sum()),
                   "kalan_ort_r": float(r[kal].mean()) if kal.any() else np.nan}
    best = max(range(len(S7_BASIT)), key=lambda i: tab[S7_BASIT[i]]["kalan_ort_r"])
    return {"tablo": tab, "en_iyi": S7_BASIT[best], "en_iyi_kod": f"B{best + 1}"}


# ------------------------------------------------------------------ S2 İSTATİSTİK (S14)
def s7_ay(M: Dict[str, Any], g: np.ndarray) -> np.ndarray:
    gi = pd.DatetimeIndex(M["tarih"][g])
    return np.asarray(gi.year * 12 + gi.month)


def s7_s2_parca(M: Dict[str, Any], ana: pd.DataFrame, isaret: pd.DataFrame, sutun: str, m: np.ndarray, pazar: str
                ) -> pd.DataFrame:
    idx = ana["isaret"].to_numpy(np.int64)[m]
    r = ana["r"].to_numpy(float)[m]
    return pd.DataFrame({"pazar": pazar, "r": r, "y": (r <= S7_Y_ESIK).astype(float),
                         "y10": (r <= S7_Y10_ESIK).astype(float), "k20": (r >= 0.20).astype(float),
                         "fark": r - ana["es_ort"].to_numpy(float)[m], "elenen": isaret[sutun].to_numpy(bool)[idx],
                         "ay": s7_ay(M, ana["g"].to_numpy()[m]), "oyn60": isaret["oyn60"].to_numpy(float)[idx],
                         "sure": ana["sure"].to_numpy()[m]})


def s7_kid(d: pd.DataFrame) -> Tuple[np.ndarray, int]:
    k = d["pazar"].astype(str).to_numpy() + ":" + d["ay"].astype(str).to_numpy()
    kid, kn = pd.factorize(k, sort=True)
    return kid, len(kn)


def s7_top10_D(r: np.ndarray, E: np.ndarray) -> float:
    if len(r) <= 10:
        return np.nan
    top = np.argpartition(-r, 10)[:10]
    keep = np.ones(len(r), bool); keep[top] = False
    a = keep & ~E; b = keep & E
    if a.sum() == 0 or b.sum() == 0:
        return np.nan
    return float(r[a].mean() - r[b].mean())


def s7_besli(d: pd.DataFrame) -> Dict[str, Any]:
    q = d.groupby("ay")["oyn60"].rank(pct=True, method="average").to_numpy()
    b = np.clip(np.ceil(q * 5), 1, 5)
    out = {}
    for k in range(1, 6):
        m = b == k
        E = d["elenen"].to_numpy(bool)
        out[str(k)] = {"n": int(m.sum()), "elenen_n": int((m & E).sum()),
                       "elenen_y": float(d["y"].to_numpy()[m & E].mean()) if (m & E).any() else None,
                       "kalan_y": float(d["y"].to_numpy()[m & ~E].mean()) if (m & ~E).any() else None,
                       "elenen_k20": float(d["k20"].to_numpy()[m & E].mean()) if (m & E).any() else None,
                       "kalan_k20": float(d["k20"].to_numpy()[m & ~E].mean()) if (m & ~E).any() else None}
    return out


def s7_s2_grup(d: pd.DataFrame, B: int, tohum: int, ayrinti: bool = True) -> Dict[str, Any]:
    E = d["elenen"].to_numpy(bool)
    r = d["r"].to_numpy(float); y = d["y"].to_numpy(float)
    kid, K = s7_kid(d)
    W = B7.b7_W(K, B, tohum)
    taban = float(y.mean()) if len(y) else np.nan
    out: Dict[str, Any] = {"n": int(len(d)), "elenen_n": int(E.sum()), "kalan_n": int((~E).sum()),
                           "y_n": int(y.sum()), "taban_y": taban}
    if E.sum() == 0 or (~E).sum() == 0:
        out["bos"] = True
        return out
    yE = float(y[E].mean()); yK = float(y[~E].mean())
    out.update({"elenen_y": yE, "kalan_y": yK, "kaldirma": yE / taban if taban > 0 else np.nan,
                "yakalama": float(y[E].sum() / y.sum()) if y.sum() > 0 else np.nan,
                "y_fark": M7.m7_ayirma(y, E, kid, W), "D": M7.m7_ayirma(r, ~E, kid, W),
                "D_top10_haric": s7_top10_D(r, E)})
    if ayrinti:
        f = d["fark"].to_numpy(float)
        out.update({"D_esli": M7.m7_ayirma(f, ~E, kid, W),
                    "D_ortanca": float(np.median(r[~E]) - np.median(r[E])),
                    "elenen_k20": float(d["k20"].to_numpy()[E].mean()), "kalan_k20": float(d["k20"].to_numpy()[~E].mean()),
                    "elenen_y10": float(d["y10"].to_numpy()[E].mean()), "kalan_y10": float(d["y10"].to_numpy()[~E].mean()),
                    "besli": s7_besli(d),
                    "mutlak": {"KALAN": s7_mutlak(r[~E], d["sure"].to_numpy()[~E]),
                               "ELENEN": s7_mutlak(r[E], d["sure"].to_numpy()[E]),
                               "TUMU": s7_mutlak(r, d["sure"].to_numpy())}})
    return out


def s7_s2_karar(parca: Dict[str, pd.DataFrame], B: int, tohum: int, ayrinti: bool = True) -> Dict[str, Any]:
    """Pazar başına ve birleşik ölçüler; (a), (b). AVRUPA y sayısı < 30 ise 'n az' ve birleşik yalnız ABD."""
    R: Dict[str, Any] = {"pazar": {}}
    for i, (pz, d) in enumerate(parca.items()):
        R["pazar"][pz] = s7_s2_grup(d, B, tohum + 1 + i, ayrinti)
    n_az = "AVR" in parca and int(parca["AVR"]["y"].sum()) < S7_AVR_Y_MIN
    R["avr_n_az"] = bool(n_az)
    kat = [pz for pz in parca if not (pz == "AVR" and n_az)]
    Bd = pd.concat([parca[pz] for pz in kat], ignore_index=True)
    R["birlesik_pazarlar"] = kat
    R["birlesik"] = s7_s2_grup(Bd, B, tohum, ayrinti)
    b = R["birlesik"]
    if b.get("bos"):
        R.update({"a": False, "b": False}); return R
    R["a"] = bool(b["kaldirma"] >= S7_KALDIRMA and b["y_fark"]["alt"] > 0)
    ters = [pz for pz in kat if not R["pazar"][pz].get("bos") and R["pazar"][pz]["D"]["ust"] < 0]
    R["ters_pazar"] = ters
    R["b"] = bool(b["D"]["alt"] > 0 and (b["D_top10_haric"] > 0) and not ters)
    return R


def s7_b_hizli(r: np.ndarray, E: np.ndarray, kid: np.ndarray, W: np.ndarray) -> bool:
    """Plasebo / kalibrasyon (tek pazar ABD sınama): D alt > 0 VE en büyük 10 çıkınca D > 0 (pazar üst < 0 olamaz)."""
    if E.sum() == 0 or (~E).sum() == 0:
        return False
    D = M7.m7_ayirma(r, ~E, kid, W)
    return bool(D["alt"] > 0 and s7_top10_D(r, E) > 0)


# ------------------------------------------------------------------ S1 SEPET FARKI / PLASEBO (S8 - S9)
def s7_fark(M: Dict[str, Any], stoplu: pd.DataFrame, stopsuz: pd.DataFrame, r0: int, r1: int) -> pd.DataFrame:
    a = s7_sepet(M, stoplu, r0, r1); b = s7_sepet(M, stopsuz, r0, r1)
    return pd.DataFrame({"tarih": a["tarih"], "f": a["getiri_m"].to_numpy() - b["getiri_m"].to_numpy(),
                         "f_maliyetsiz": a["getiri"].to_numpy() - b["getiri"].to_numpy(),
                         "stoplu_m": a["getiri_m"].to_numpy(), "stopsuz_m": b["getiri_m"].to_numpy(),
                         "stoplu_n": a["acik_n"].to_numpy(), "stopsuz_n": b["acik_n"].to_numpy()})


def s7_s1_plasebo(fark: Dict[str, pd.DataFrame], tekrar: int = S7_S1_PL_TEKRAR, B: int = S7_B_S1PL,
                  tohum: int = S7_S1_PL_TOHUM) -> Dict[str, Any]:
    """S9: aylık küme toplamlarının işareti rastgele çevrilir; '(a) EVET' payı; +2 puan / yıl gömülü yakalama."""
    S, C, Z = s7_s1_aylik(fark)
    K = len(S)
    W = B7.b7_W(K, B, tohum)
    Wz = [B7.b7_W(int((Z == zi).sum()), B, tohum + 1 + zi) for zi in range(len(fark))]
    rng = np.random.default_rng(tohum + 99)
    evet = 0; yak = 0
    for _ in range(tekrar):
        s = rng.choice([-1.0, 1.0], size=K)
        Sf = S * s
        evet += s7_s1_a_hizli(Sf, C, Z, W, Wz)
        yak += s7_s1_a_hizli(Sf + C * (S7_S1_GOM / 252.0), C, Z, W, Wz)
    return {"tekrar": tekrar, "B": B, "kume": int(K), "a_evet_payi": evet / tekrar, "temiz": evet / tekrar <= S7_S1_PL_PAY,
            "kalibrasyon_gom_yillik": S7_S1_GOM, "kalibrasyon_yakalama": yak / tekrar}


# ------------------------------------------------------------------ KONTROL-G (rastgele giriş, aynı çıkış + stop)
def s7_kontrol_g(M: Dict[str, Any], ana: pd.DataFrame, es: Dict[str, np.ndarray], spec: Dict[str, Any], donem: str,
                 tekrar: int, tohum: int = S7_KG_TOHUM) -> Dict[str, Any]:
    r0, r1 = s7_aralik(M, donem)
    m = s7_donem_maske(ana, r0, r1)
    sub = ana[m].reset_index(drop=True)
    n = es["n"][m]; off = es["off"][m]
    ok = n > 0
    sub = sub[ok].reset_index(drop=True); n = n[ok]; off = off[ok]
    t = sub["t"].to_numpy(np.int64)
    rng = np.random.default_rng(tohum)
    mt_l: List[Dict[str, Any]] = []; pf_l: List[float] = []
    for k in range(tekrar):
        kk = np.minimum((rng.random(len(n)) * n).astype(np.int64), n - 1)
        jr = es["jm"][off + kk].astype(np.int64)
        E = s7_cikis(M, jr, t, spec)
        x3 = (M["cs"][E["x"], jr] - M["cs"][t, jr]) > 0
        keep = (~E["cikis_gecersiz"]) & (~x3) & np.isfinite(E["r"])
        mt_l.append(s7_mutlak(E["r"][keep], E["sure"][keep], E["tur"][keep]))
        df = pd.DataFrame({k_: E[k_][keep] for k_ in ("j", "t", "g", "x", "x_slot", "r")})
        pf_l.append(s7_portfoy(M, df, r0, r1, 1, S7_MALIYET, tohum0=tohum + 10_000 + k, gunluk=False)["toplam_ortanca"])
    keys = [k_ for k_ in mt_l[0] if isinstance(mt_l[0][k_], (int, float))]
    med = {k_: float(np.median([d[k_] for d in mt_l if k_ in d])) for k_ in keys}
    pf = np.array(pf_l)
    return {"tekrar": tekrar, "islem_mutlak_ortanca": med, "portfoy_ortanca": float(np.median(pf)),
            "portfoy_p90": float(np.percentile(pf, 90)), "portfoy_p10": float(np.percentile(pf, 10))}


# ------------------------------------------------------------------ AŞAMA 2 ÇEKİRDEĞİ (kos; sentetik kuru koşuda da aynı)
S7_KARAR_DONEM = {"ABD": "sinama", "AVR": "avr"}
S7_DONEMLER = {"ABD": ("egitim", "sinama"), "AVR": ("avr",)}


def s7_s1_etiket(boot: Dict[str, Any], c: bool, pl: Dict[str, Any]) -> str:
    if not pl.get("temiz", True):
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if not boot["a"]:
        return "STOP İYİLEŞTİRMİYOR (TUTMADI)" if boot["ust"] < S7_S1_TUTMADI_UST else "ÖLÇÜLEMEDİ"
    return "ADAY" if c else "İYİLEŞTİRİYOR AMA KULLANILABİLİR DEĞİL"


def s7_s2_etiket(k: Dict[str, Any], c: bool, pl_kirli: bool, kal_tamam: bool) -> str:
    if pl_kirli:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if not k["a"]:
        return "TANIMIYOR" if kal_tamam else "ÖLÇÜLEMEDİ (kalibrasyon < 4 / 5)"
    if not k["b"]:
        D = k["birlesik"]["D"]
        if D["ust"] < S7_D_TUTMADI_UST and kal_tamam:
            return "TANIYOR AMA ELEMEK KAZANDIRMIYOR (TUTMADI)"
        return "TANIYOR AMA ELEMEK KAZANDIRMIYOR (ÖLÇÜLEMEDİ)"
    if not c:
        return "KAZANDIRIYOR AMA KULLANILABİLİR DEĞİL"
    return ("ABD-ADAY" if k.get("avr_n_az") else "ADAY") + " (ikinci bakış uyarısıyla)"


def s7_asama_kos(ctx: Dict[str, Any]) -> Dict[str, Any]:
    Mh: Dict[str, Dict[str, Any]] = ctx["M"]
    mu = ctx["muhur"]
    makul = mu["makul_stop"]; FZ = mu["FZ"]
    B = ctx["B"]; sira = ctx["sira"]
    ana_al = ctx["ana_al"]
    yaz = ctx.get("yaz", False)
    R: Dict[str, Any] = {"makul_stop": makul, "F_yildiz": mu["F_yildiz"], "Z_yildiz": mu["Z_yildiz"], "FZ": FZ,
                         "S1": {}, "S2": {}, "S3": {}, "tablo": {}, "sayim": {}}
    pazarlar = list(Mh)
    # ---- S1: STOP BASAMAKLARI (mutlak + portföy)
    varyantlar = ["STOPSUZ"] + S7_FIYAT_V + S7_SURE_V + ([FZ] if FZ not in S7_VARYANT else [])
    sakla: Dict[str, Dict[str, Any]] = {pz: {} for pz in pazarlar}
    for ad in varyantlar:
        R["tablo"][ad] = {}
        for pz in pazarlar:
            M = Mh[pz]
            ana, es, say = ana_al(pz, ad)
            R["sayim"].setdefault(ad, {})[pz] = say
            r0s = s7_stopsuz_hali(M, ana)
            for dn in S7_DONEMLER[pz]:
                R["tablo"][ad][f"{pz}_{dn}"] = s7_donem_olc(M, ana, es, dn, sira, rastgele=ad in ("STOPSUZ", makul),
                                                            r_stopsuz=r0s)
            if ad in ("STOPSUZ", makul):
                sakla[pz][ad] = (ana, es)
            s7_log.info("kos S1 %s %s", ad, pz)
        gc.collect()
    # ---- S1: SEPET FARKI
    fark: Dict[str, pd.DataFrame] = {}; fark_eg = None
    hep: Dict[str, Any] = {}
    for pz in pazarlar:
        M = Mh[pz]
        r0, r1 = s7_aralik(M, S7_KARAR_DONEM[pz])
        fark[pz] = s7_fark(M, sakla[pz][makul][0], sakla[pz]["STOPSUZ"][0], r0, r1)
        hep[f"{pz}_{S7_KARAR_DONEM[pz]}"] = s7_hep_tut(M, r0, r1)
        if pz == "ABD":
            e0, e1 = s7_aralik(M, "egitim")
            fark_eg = s7_fark(M, sakla[pz][makul][0], sakla[pz]["STOPSUZ"][0], e0, e1)
            hep["ABD_egitim"] = s7_hep_tut(M, e0, e1)
        if yaz:
            fark[pz].to_parquet(s7_yol(f"sepet_{pz}.parquet"), index=False)
    pl1 = s7_s1_plasebo(fark, ctx.get("s1pl_tekrar", S7_S1_PL_TEKRAR))
    boot = s7_boot_birlesik(fark, B, S7_BOOT_TOHUM)
    boot_ms = s7_boot_birlesik(fark, B, S7_BOOT_TOHUM, sutun="f_maliyetsiz")
    c_s1 = {}
    for pz in pazarlar:
        p = R["tablo"][makul][f"{pz}_{S7_KARAR_DONEM[pz]}"]["portfoy"]
        h = hep[f"{pz}_{S7_KARAR_DONEM[pz]}"]["toplam"]
        c_s1[pz] = {"stoplu": p["toplam_ortanca"], "hep_tut": h, "rastgele_p90": p.get("rastgele_p90"),
                    "hep_tutu_geciyor": bool(p["toplam_ortanca"] > h), "rastgele_90_gecer": bool(p.get("rastgele_90_gecer"))}
    c = all(v["hep_tutu_geciyor"] and v["rastgele_90_gecer"] for v in c_s1.values())
    R["S1"] = {"sepet_farki_maliyetli": boot, "sepet_farki_maliyetsiz_bilgi": boot_ms, "plasebo_kalibrasyon": pl1,
               "c": c_s1, "c_evet": c, "hep_tut": hep, "etiket": s7_s1_etiket(boot, c, pl1),
               "en_buyuk_dusus": {pz: {"stoplu": R["tablo"][makul][f"{pz}_{S7_KARAR_DONEM[pz]}"]["portfoy"].get("en_buyuk_dusus_ortanca"),
                                       "stopsuz": R["tablo"]["STOPSUZ"][f"{pz}_{S7_KARAR_DONEM[pz]}"]["portfoy"].get("en_buyuk_dusus_ortanca")}
                                  for pz in pazarlar}}
    if fark_eg is not None:
        R["S1"]["egitim_sepet_farki_bilgi"] = s7_boot_birlesik({"ABD": fark_eg}, B, S7_BOOT_TOHUM + 7)
    # duyarlılık (%0,5 kayma) ve KONTROL-G
    dy: Dict[str, Any] = {}; kg: Dict[str, Any] = {}
    fk: Dict[str, pd.DataFrame] = {}
    for pz in pazarlar:
        M = Mh[pz]
        dn = S7_KARAR_DONEM[pz]
        r0, r1 = s7_aralik(M, dn)
        if "fiyat" in s7_spec(makul):
            ak, ek, _ = s7_varyant(M, makul, kayma=S7_KAYMA)
            fk[pz] = s7_fark(M, ak, sakla[pz]["STOPSUZ"][0], r0, r1)
            dy[pz] = s7_donem_olc(M, ak, ek, dn, sira, rastgele=False)
            del ak, ek
        ana, es = sakla[pz][makul]
        kg[pz] = s7_kontrol_g(M, ana, es, s7_spec(makul), dn, ctx["kg"])
        kg[pz]["kural_portfoy"] = R["tablo"][makul][f"{pz}_{dn}"]["portfoy"]["toplam_ortanca"]
        kg[pz]["kural_kg_p90_gecer"] = bool(kg[pz]["kural_portfoy"] > kg[pz]["portfoy_p90"])
    if fk:
        dy["sepet_farki"] = s7_boot_birlesik(fk, B, S7_BOOT_TOHUM + 3)
    R["S1"]["duyarlilik_kayma"] = dy if dy else "UYGULANMAZ (makul stop fiyat stopu değil)"
    R["S1"]["kontrol_g"] = kg
    # ---- S2
    isr = ctx["isaret"]
    pl = ctx.get("plasebo", {}); kal = ctx.get("kalibrasyon", {})
    kal_tamam = bool(kal.get("yakalanan", 0) >= S7_KAL_GEREK)
    basit_kod = mu["basit"]["en_iyi_kod"]
    portf_basit: Dict[str, Any] = {}
    for pz in pazarlar:
        M = Mh[pz]; dn = S7_KARAR_DONEM[pz]
        r0, r1 = s7_aralik(M, dn)
        ab, eb, _ = s7_varyant(M, "STOPSUZ", ele=isr[pz][f"elenen_{basit_kod}"].to_numpy(bool))
        portf_basit[pz] = s7_portfoy_ozet(s7_portfoy(M, ab, r0, r1, sira, S7_MALIYET))
        del ab, eb
    for mad in S7_MODELLER:
        k = mad.replace("-", "")
        if any(f"elenen_{k}" not in isr[pz].columns for pz in pazarlar):
            R["S2"][mad] = {"etiket": "UYGULANAMADI"}
            continue
        parca = {}
        for pz in pazarlar:
            M = Mh[pz]; ana = sakla[pz]["STOPSUZ"][0]
            r0, r1 = s7_aralik(M, S7_KARAR_DONEM[pz])
            parca[pz] = s7_s2_parca(M, ana, isr[pz], f"elenen_{k}", s7_donem_maske(ana, r0, r1), pz)
        kr = s7_s2_karar(parca, B, S7_BOOT_TOHUM + 11)
        if "ABD" in Mh:
            M = Mh["ABD"]; ana = sakla["ABD"]["STOPSUZ"][0]
            egm = s7_bolme(ana, M["tarih"]) == "egitim"
            kr["egitim_ABD"] = s7_s2_grup(s7_s2_parca(M, ana, isr["ABD"], f"elenen_{k}", egm, "ABD"), B,
                                          S7_BOOT_TOHUM + 21)
        pf: Dict[str, Any] = {}
        cc = {}
        for pz in pazarlar:
            M = Mh[pz]; dn = S7_KARAR_DONEM[pz]
            r0, r1 = s7_aralik(M, dn)
            ak, ek, sy = s7_varyant(M, "STOPSUZ", ele=isr[pz][f"elenen_{k}"].to_numpy(bool))
            p = s7_portfoy(M, ak, r0, r1, sira, S7_MALIYET, es=ek)
            tum = R["tablo"]["STOPSUZ"][f"{pz}_{dn}"]["portfoy"]
            h = hep[f"{pz}_{dn}"]["toplam"]
            pf[pz] = {"KALAN": s7_portfoy_ozet(p), "TUMU": tum, "hep_tut": h, "basit_KALAN": portf_basit[pz],
                      "kalan_sayim": sy}
            cc[pz] = bool(p["toplam_ortanca"] > tum["toplam_ortanca"] and p["toplam_ortanca"] > h
                          and p["toplam_ortanca"] > portf_basit[pz]["toplam_ortanca"] and p.get("rastgele_90_gecer"))
            del ak, ek
        c_pz = [pz for pz in pazarlar if not (pz == "AVR" and kr["avr_n_az"])]
        c2 = all(cc[pz] for pz in c_pz)
        pl_m = pl.get(mad, {})
        pl_kirli = bool(pl_m.get("kirli", False))
        kr.update({"portfoy": pf, "c_pazar": cc, "c": c2,
                   "etiket": s7_s2_etiket(kr, c2, pl_kirli, kal_tamam) if mad != "Z-A" else "BİLGİ",
                   "p_tek_D": kr["birlesik"].get("D", {}).get("p_tek")})
        R["S2"][mad] = kr
        s7_log.info("kos S2 %s: %s", mad, kr["etiket"])
    # basit kurallar
    R["S2"]["basit"] = {}
    for i, ad in enumerate(S7_BASIT):
        parca = {}
        for pz in pazarlar:
            M = Mh[pz]; ana = sakla[pz]["STOPSUZ"][0]
            r0, r1 = s7_aralik(M, S7_KARAR_DONEM[pz])
            parca[pz] = s7_s2_parca(M, ana, isr[pz], f"elenen_B{i + 1}", s7_donem_maske(ana, r0, r1), pz)
        R["S2"]["basit"][ad] = s7_s2_karar(parca, B, S7_BOOT_TOHUM + 31 + i, ayrinti=False)
    R["S2"]["basit_en_iyi"] = mu["basit"]["en_iyi"]
    # özellik önemi (Z-B; ABD eğitim; permütasyon, log kayıp)
    if "onem" in ctx:
        R["S2"]["ozellik_onemi_ZB"] = ctx["onem"]()
    # ---- S3: Z-B KALAN + MAKUL STOP (bilgi)
    if all("elenen_ZB" in isr[pz].columns for pz in pazarlar):
        f3: Dict[str, pd.DataFrame] = {}
        for pz in pazarlar:
            M = Mh[pz]; dn = S7_KARAR_DONEM[pz]
            r0, r1 = s7_aralik(M, dn)
            a3, e3, sy = s7_varyant(M, makul, ele=isr[pz]["elenen_ZB"].to_numpy(bool))
            f3[pz] = s7_fark(M, a3, sakla[pz]["STOPSUZ"][0], r0, r1)
            R["S3"][pz] = s7_donem_olc(M, a3, e3, dn, sira, rastgele=True, r_stopsuz=s7_stopsuz_hali(M, a3))
            R["S3"][pz]["hep_tut"] = hep[f"{pz}_{dn}"]["toplam"]
            if yaz:
                s7_islem_df(M, a3).to_parquet(s7_yol(f"islem_{pz}_S3_ZB+{makul}.parquet"), index=False)
            del a3, e3
        R["S3"]["sepet_farki"] = s7_boot_birlesik(f3, B, S7_BOOT_TOHUM + 41)
    if yaz:
        rows = []
        for ad, d in R["tablo"].items():
            for kol, v in d.items():
                p = v.get("portfoy", {})
                rows.append({"varyant": ad, "donem": kol, **{k_: p.get(k_) for k_ in ("toplam_ortanca", "yillik_bilesik",
                             "en_buyuk_dusus_ortanca", "getiri_dusus_orani", "rastgele_p90", "n_islem")}})
        pdf = pd.DataFrame(rows)
        for pz in pazarlar:
            pdf[pdf["donem"].str.startswith(pz)].to_parquet(s7_yol(f"portfoy_{pz}.parquet"), index=False)
    return R


# ------------------------------------------------------------------ RAPOR (AŞAMA 2)
def s7_y(x: Any, k: int = 1) -> str:
    try:
        if x is None or not np.isfinite(float(x)):
            return "-"
        return f"%{100 * float(x):.{k}f}".replace(".", ",")
    except (TypeError, ValueError):
        return str(x)


def s7_s(x: Any, k: int = 3) -> str:
    try:
        if x is None or not np.isfinite(float(x)):
            return "-"
        return f"{float(x):.{k}f}".replace(".", ",")
    except (TypeError, ValueError):
        return str(x)


def s7_aralik_yaz(d: Dict[str, Any], olcek: float = 100.0, birim: str = " puan") -> str:
    if not d or "alt" not in d:
        return "-"
    v = d.get("fark", d.get("yillik"))
    return (f"{s7_s(olcek * v, 2)} [{s7_s(olcek * d['alt'], 2)}; {s7_s(olcek * d['ust'], 2)}]{birim}"
            f" (p tek {s7_s(d.get('p_tek'), 4)})")


def s7_rapor_yaz(R: Dict[str, Any], muhur: Dict[str, Any], yol: str) -> None:
    L: List[str] = []
    a = L.append
    a("# İZ ARAMA DEVRİ 7 — BOLLINGER KURALINA MAKUL STOP + BÜYÜK ZARARLI İŞLEMİ ÖNCEDEN TANIMA: RAPOR")
    a("")
    a(f"Ön kayıt 0f202c8; mühür commit {R.get('muhur_commit', '-')}; koşu {R.get('zaman', '-')}. Yalnız yaşayan hisseler. "
      "ABD sınama ikinci bakış; AVRUPA bakılmamış doğrulama kolu.")
    a("")
    a("## BULGU TABLOSU")
    s1 = R["S1"]
    a(f"- S1 MAKUL STOP ({R['makul_stop']}): {s1['etiket']}. Maliyetli SEPET FARKI birleşik yıllık "
      f"{s7_aralik_yaz(s1['sepet_farki_maliyetli'])}; pazarlar: " + "; ".join(
        f"{pz} {s7_s(100 * v['yillik'], 2)} [{s7_s(100 * v['alt'], 2)}; {s7_s(100 * v['ust'], 2)}]"
        for pz, v in s1["sepet_farki_maliyetli"]["pazar"].items()))
    for mad in S7_MODELLER:
        k = R["S2"].get(mad, {})
        if "birlesik" not in k:
            a(f"- S2 {mad}: {k.get('etiket', '-')}")
            continue
        b = k["birlesik"]
        a(f"- S2 {mad}: {k['etiket']}. Kaldırma {s7_s(b.get('kaldirma'), 2)}; ELENEN y {s7_y(b.get('elenen_y'))} / KALAN "
          f"{s7_y(b.get('kalan_y'))} / taban {s7_y(b.get('taban_y'))}; yakalama {s7_y(b.get('yakalama'))}; D (KALAN - ELENEN) "
          f"{s7_aralik_yaz(b.get('D', {}))}; en büyük 10 hariç {s7_s(100 * (b.get('D_top10_haric') or np.nan), 2)} puan"
          + (" ; AVRUPA n az" if k.get("avr_n_az") else ""))
    if "sepet_farki" in R.get("S3", {}):
        a(f"- S3 (bilgi): Z-B KALAN + {R['makul_stop']}: SEPET FARKI (stopsuz temel kurala göre) "
          f"{s7_aralik_yaz(R['S3']['sepet_farki'])}")
    a("")
    a("## STOP BASAMAKLARI (mutlak tablo; 10 yuvalı maliyetli portföy)")
    a("| varyant | dönem | n | kazanan | ort | ortanca | en kötü %5 | r<=-%20 | r<=-%10 | r>=+%20 | ort. süre | stop payı | "
      "portföy yıllık | en büyük düşüş | getiri/düşüş |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ad, d in R["tablo"].items():
        for kol, v in d.items():
            p = v.get("portfoy", {})
            a(f"| {ad} | {kol} | {v.get('n')} | {s7_y(v.get('kazanan'))} | {s7_y(v.get('ort'), 2)} | {s7_y(v.get('ortanca'), 2)} | "
              f"{s7_y(v.get('en_kotu_5'))} | {s7_y(v.get('y20'))} | {s7_y(v.get('y10'))} | {s7_y(v.get('k20'))} | "
              f"{s7_s(v.get('ortanca_sure'), 0)} | {s7_y(v.get('stop_pay'))} | {s7_y(p.get('yillik_bilesik'))} | "
              f"{s7_y(p.get('en_buyuk_dusus_ortanca'))} | {s7_s(p.get('getiri_dusus_orani'), 2)} |")
    a("")
    a("## STOPUN KURTARDIĞI / KAÇIRDIĞI (stopa takılan işlemlerin stopsuz hali)")
    a("| varyant | dönem | stoplanan n | stoplu ort | stopsuz ort | stopsuz kârlı | stopsuz <= -%20 |")
    a("|---|---|---|---|---|---|---|")
    for ad, d in R["tablo"].items():
        for kol, v in d.items():
            if v.get("stoplanan_n"):
                a(f"| {ad} | {kol} | {v['stoplanan_n']} | {s7_y(v.get('stoplanan_ort_r'), 2)} | {s7_y(v.get('stoplanan_stopsuz_ort'), 2)} | "
                  f"{s7_y(v.get('stoplanan_stopsuz_karli'))} | {s7_y(v.get('stoplanan_stopsuz_y20'))} |")
    a("")
    a("## TANIMA VE İKİ KUYRUK")
    for mad in S7_MODELLER:
        k = R["S2"].get(mad, {})
        if "pazar" not in k:
            continue
        for pz, v in list(k["pazar"].items()) + [("BİRLEŞİK", k["birlesik"]), ("ABD EĞİTİM", k.get("egitim_ABD", {}))]:
            if not v or v.get("bos"):
                continue
            a(f"- {mad} {pz}: n {v['n']} (ELENEN {v['elenen_n']}); y ELENEN {s7_y(v['elenen_y'])} / KALAN {s7_y(v['kalan_y'])} / "
              f"taban {s7_y(v['taban_y'])}; kaldırma {s7_s(v['kaldirma'], 2)}; yakalama {s7_y(v['yakalama'])}; y farkı "
              f"{s7_aralik_yaz(v['y_fark'])}; r>=+%20 ELENEN {s7_y(v.get('elenen_k20'))} / KALAN {s7_y(v.get('kalan_k20'))}; "
              f"D {s7_aralik_yaz(v['D'])}; D eşli {s7_aralik_yaz(v.get('D_esli', {}))}; D ortanca "
              f"{s7_s(100 * v.get('D_ortanca', np.nan), 2)}; en büyük 10 hariç {s7_s(100 * v.get('D_top10_haric', np.nan), 2)}")
            if "besli" in v:
                a("  oyn60 beşte birleri (ay içi): " + "; ".join(
                    f"{q}: y E {s7_y(b['elenen_y'])} / K {s7_y(b['kalan_y'])}, +%20 E {s7_y(b['elenen_k20'])} / K {s7_y(b['kalan_k20'])}"
                    for q, b in v["besli"].items()))
    a("")
    a("## BASİT KURALLAR")
    a(f"En iyi basit (ABD eğitim, mühür): {muhur['basit']['en_iyi']}")
    for ad, k in R["S2"].get("basit", {}).items():
        b = k.get("birlesik", {})
        if b.get("bos"):
            continue
        a(f"- {ad}: kaldırma {s7_s(b.get('kaldirma'), 2)}; y E {s7_y(b.get('elenen_y'))} / K {s7_y(b.get('kalan_y'))}; "
          f"D {s7_aralik_yaz(b.get('D', {}))}; (a) {k['a']} (b) {k['b']}")
    a("")
    a("## ÖZELLİK ÖNEMİ (Z-B; ilk 10; ABD eğitim permütasyon, log kayıp artışı)")
    for ad, v in (R["S2"].get("ozellik_onemi_ZB") or {}).items():
        a(f"- {ad}: {s7_s(v, 5)}")
    a("")
    a("## EĞİTİM / SINAMA KARŞILAŞTIRMASI (ezber payı)")
    for mad in S7_MODELLER:
        k = R["S2"].get(mad, {})
        e = k.get("egitim_ABD", {}); s = k.get("pazar", {}).get("ABD", {})
        if e and s and not e.get("bos") and not s.get("bos"):
            a(f"- {mad}: kaldırma eğitim {s7_s(e['kaldirma'], 2)} / sınama {s7_s(s['kaldirma'], 2)}; D eğitim "
              f"{s7_s(100 * e['D']['fark'], 2)} / sınama {s7_s(100 * s['D']['fark'], 2)} puan")
    a("")
    a("## AVRUPA")
    for ad in ("STOPSUZ", R["makul_stop"]):
        v = R["tablo"].get(ad, {}).get("AVR_avr")
        if v:
            a(f"- {ad}: n {v['n']}, kazanan {s7_y(v['kazanan'])}, ort {s7_y(v['ort'], 2)}, r<=-%20 {s7_y(v['y20'])}, portföy yıllık "
              f"{s7_y(v['portfoy'].get('yillik_bilesik'))}")
    a("")
    a("## PORTFÖY VE EN BÜYÜK DÜŞÜŞ")
    for pz, v in s1["c"].items():
        a(f"- S1 {pz}: stoplu {s7_y(v['stoplu'])}, hep tut {s7_y(v['hep_tut'])}, rastgele p90 {s7_y(v['rastgele_p90'])}; hep tutu geçiyor "
          f"{v['hep_tutu_geciyor']}, rastgele %90 {v['rastgele_90_gecer']}; en büyük düşüş stoplu "
          f"{s7_y(s1['en_buyuk_dusus'][pz]['stoplu'])} / stopsuz {s7_y(s1['en_buyuk_dusus'][pz]['stopsuz'])}")
    for mad in S7_MODELLER:
        for pz, v in R["S2"].get(mad, {}).get("portfoy", {}).items():
            a(f"- S2 {mad} {pz}: KALAN {s7_y(v['KALAN'].get('toplam_ortanca'))} (rastgele p90 {s7_y(v['KALAN'].get('rastgele_p90'))}), "
              f"TÜMÜ {s7_y(v['TUMU'].get('toplam_ortanca'))}, hep tut {s7_y(v['hep_tut'])}, basit KALAN "
              f"{s7_y(v['basit_KALAN'].get('toplam_ortanca'))}")
    for pz in ("ABD", "AVR"):
        v = R.get("S3", {}).get(pz)
        if v:
            a(f"- S3 {pz}: portföy toplam {s7_y(v['portfoy'].get('toplam_ortanca'))}, yıllık {s7_y(v['portfoy'].get('yillik_bilesik'))}, "
              f"en büyük düşüş {s7_y(v['portfoy'].get('en_buyuk_dusus_ortanca'))}, hep tut {s7_y(v['hep_tut'])}")
    a("")
    a("## KONTROL-G (rastgele giriş, aynı çıkış + aynı stop)")
    for pz, v in s1["kontrol_g"].items():
        m = v["islem_mutlak_ortanca"]
        a(f"- {pz}: {v['tekrar']} tekrar; KG kazanan {s7_y(m.get('kazanan'))}, ort {s7_y(m.get('ort'), 2)}, r<=-%20 {s7_y(m.get('y20'))}; "
          f"KG portföy ortanca {s7_y(v['portfoy_ortanca'])} (p90 {s7_y(v['portfoy_p90'])}); kural {s7_y(v['kural_portfoy'])}")
    a("")
    a("## PLASEBO")
    p1 = s1["plasebo_kalibrasyon"]
    a(f"- S1 işaret çevirme ({p1['tekrar']} tekrar): (a) EVET payı {s7_y(p1['a_evet_payi'])} (şart <= %5) -> temiz {p1['temiz']}")
    for mad, v in R.get("plasebo", {}).items():
        a(f"- S2 {mad} karıştırma: {v}")
    a("")
    a("## KALİBRASYON")
    a(f"- S1: +2 puan / yıl gömülünce (a) yakalama {s7_y(p1['kalibrasyon_yakalama'])}")
    kr = R.get("kalibrasyon", {})
    if "duzeltilmis_karar" in kr:
        k2 = kr["duzeltilmis_karar"]; k1 = kr["ilk_kurgu_kusurlu"]
        a(f"- S2 Z-B DÜZELTİLMİŞ (karar; ön kayıt eki 4b8dc79; {k2['gom']}): {k2['yakalanan']} / {k2['tekrar']} yakalandı "
          f"(gereken {S7_KAL_GEREK}) -> {'TAMAM' if k2['tamam'] else 'TAMAM DEĞİL: tutmayan S2 sonucu ÖLÇÜLEMEDİ okunur'}")
        for i, t in enumerate(k2.get("tekrarlar", []), 1):
            a(f"  - tekrar {i}: (b) {t['b']}; D {s7_y(t['D_KALAN_eksi_ELENEN'], 2)} [{s7_y(t['D_alt'], 2)}; "
              f"{s7_y(t['D_ust'], 2)}]; grup y payı değişimi {s7_y(t['grup_y_payi_degisim'], 2)}, "
              f"grup ortalama r değişimi {s7_y(t['grup_ort_r_degisim'], 2)}")
        a(f"- S2 Z-B İLK KURGU (KUSURLU; etki r'ye -3 puan gömülüyordu, model y'yi öğreniyor): "
          f"{k1['yakalanan']} / {k1['tekrar']} (karar için kullanılmaz)")
    else:
        a(f"- S2 Z-B: {kr}")
    a("")
    a("## SINIRLAR")
    a("- Yalnız yaşayan hisseler (batanlar yok: büyük zarar payı eksik, stop faydası da eksik ölçülebilir); gün içi stop tam seviyeden "
      "doluyor varsayımı (duyarlılık kolu %0,5); AVRUPA temettü düzeltmesiz ve yalnız büyük / orta şirketler; ABD sınama ikinci "
      "bakış; 4 saatlik veri yok; bilanço günü özelliği yok; GÖZ KAPISI UYGULANMAZ.")
    a("")
    a("## KONTROL LİSTESİ")
    a("IZ_ARA7_STOP_KONTROL.md (K1-K13 EVET, K14 UYGULANMAZ); K11 yeniden üretim: " + json.dumps(B7.b7_json(R.get("K11", {})),
                                                                                         ensure_ascii=False))
    a("")
    a("## HATA")
    for h in R.get("hata", []) or ["(kos sırasında bulunan hata yok; AŞAMA 1 hataları teslimde)"]:
        a(f"- {h}")
    a("")
    a("## ÖNERİLEN DEFTER KAYDI (taslak)")
    a(f"Ç???: Bollinger C1 + makul stop ({R['makul_stop']}): {s1['etiket']}; Z-B {R['S2'].get('Z-B', {}).get('etiket')}; "
      f"Z-C {R['S2'].get('Z-C', {}).get('etiket')}; S3 bilgi.")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ------------------------------------------------------------------ SENTETİK TEST (beklentiler elle)
def s7_sent_M(bars: List[List[Tuple[float, float, float, float]]], sig: Dict[int, List[int]],
              ust: Dict[int, List[int]], gec_yok: Optional[Dict[int, List[int]]] = None, oyn: float = 0.02
              ) -> Dict[str, Any]:
    """Elle kurulan küçük pazar: işaret ve ÜST TEMAS satırları doğrudan verilir (motor testi)."""
    N = len(bars); T = len(bars[0])
    a = np.array(bars, float)                          # (N, T, 4)
    AO = a[:, :, 0].T.copy(); Hf = a[:, :, 1].T.copy(); Lf = a[:, :, 2].T.copy(); C = a[:, :, 3].T.copy()
    gec = np.ones((T, N), bool)
    for j, rows in (gec_yok or {}).items():
        gec[rows, j] = False
    S = np.zeros((T, N), bool); U = np.zeros((T, N), bool)
    for j, rows in sig.items():
        S[rows, j] = True
    for j, rows in ust.items():
        U[rows, j] = True
    tarih = pd.bdate_range("2014-01-02", periods=T)
    P = {"tarih": tarih, "sem": [f"S{j}" for j in range(N)], "AO": AO, "ACf": C, "gec": gec,
         "DV": np.full((T, N), 1e6), "oyn60": np.full((T, N), oyn)}
    sj, st = np.nonzero(S.T)
    return {"pazar": "SENT", "P": P, "Hf": Hf, "Lf": Lf, "nx": B7.b7_sonraki(U), "son": T - 1, "tarih": tarih,
            "rbas": 0, "rson": T - 1, "sj": sj.astype(np.int64), "st": st.astype(np.int64),
            "cs": np.zeros((T, N), np.int64), "sig": S}


def s7_duz(T: int = 40) -> List[Tuple[float, float, float, float]]:
    return [(100.0, 101.0, 99.0, 100.0) for _ in range(T)]


def s7_yakin(a: float, b: float, tol: float = 1e-9) -> bool:
    return bool(np.isfinite(a) and np.isfinite(b) and abs(a - b) <= tol * max(1.0, abs(b)))


def s7_sent_motor() -> Dict[str, Any]:
    R: Dict[str, Any] = {}

    def kos(bars, sig, ust, ad, gec_yok=None, oyn=0.02, ele=None):
        M = s7_sent_M([bars], {0: sig}, {0: ust}, {0: gec_yok} if gec_yok else None, oyn)
        tab, _ = s7_simule(M, s7_spec(ad), None if ele is None else np.asarray(ele, bool))
        return tab.reset_index(drop=True), M

    # T1 gün içi delinme: seviye 90 -> çıkış 90, x = 10, yuva 11
    b = s7_duz(); b[10] = (95.0, 96.0, 89.0, 92.0)
    tab, _ = kos(b, [5], [20], "SABIT_10")
    R["T1_gun_ici"] = bool(len(tab) == 1 and tab.tur[0] == 1 and s7_yakin(tab.cikis[0], 90.0) and tab.x[0] == 10
                           and tab.x_slot[0] == 11 and s7_yakin(tab.r[0], -0.10))
    # T2 boşluklu açılış: açılış 85 < 90 -> çıkış 85
    b = s7_duz(); b[10] = (85.0, 86.0, 84.0, 85.0)
    tab, _ = kos(b, [5], [20], "SABIT_10")
    R["T2_bosluk"] = bool(tab.tur[0] == 1 and s7_yakin(tab.cikis[0], 85.0) and s7_yakin(tab.r[0], -0.15))
    # T3 aynı gün stop + üst temas -> stop; stopsuzda u + 1 açılışı (100)
    b = s7_duz(); b[10] = (95.0, 120.0, 89.0, 100.0)
    tab, _ = kos(b, [5], [10], "SABIT_10")
    tab0, _ = kos(b, [5], [10], "STOPSUZ")
    R["T3_ayni_gun_stop_once"] = bool(tab.tur[0] == 1 and s7_yakin(tab.cikis[0], 90.0)
                                      and tab0.tur[0] == 0 and tab0.x[0] == 11 and s7_yakin(tab0.r[0], 0.0))
    # T4 stop sonrası: stop günü (10) işaret geçmez, ertesi gün (11) yeni işlem
    b = s7_duz(); b[10] = (95.0, 96.0, 89.0, 92.0)
    tab, _ = kos(b, [5, 10, 11], [30], "SABIT_10")
    R["T4_stop_sonrasi_yeni"] = bool(len(tab) == 2 and tab.t[1] == 11 and tab.g[1] == 12 and tab.x[1] == 31
                                     and tab.tur[1] == 0)
    tab0, _ = kos(s7_duz(), [5, 11, 21], [20], "STOPSUZ")
    R["T4b_stopsuz_kilit"] = bool(len(tab0) == 2 and tab0.t[1] == 21 and tab0.x[0] == 21)
    # T5 süre: giriş 6 = 1. gün, 20. geçerli gün 25 -> çıkış 26 açılışı; geçersiz bar (10) sayılmaz -> 27
    b = s7_duz(); b[26] = (103.0, 104.0, 102.0, 103.0)
    tab, _ = kos(b, [5], [35], "SURE_20")
    R["T5_sure"] = bool(tab.tur[0] == 2 and tab.x[0] == 26 and s7_yakin(tab.r[0], 0.03))
    tab, _ = kos(s7_duz(), [5], [35], "SURE_20", gec_yok=[10])
    R["T5b_sure_gecersiz"] = bool(tab.tur[0] == 2 and tab.x[0] == 27)
    tab, _ = kos(s7_duz(), [5], [25], "SURE_20")
    R["T5c_sure_kural_ayni"] = bool(tab.tur[0] == 0 and tab.x[0] == 26)
    tab, _ = kos(s7_duz(), [5], [35], "SURE_40")
    R["T5d_sure_acik_sinir"] = bool(tab.tur[0] == 0 and tab.x[0] == 36)
    # T6 YAPI: t-5 .. t en düşük Lf 95 -> 94,05; geçersiz bar dışarıda -> 99 x 0,99; G <= seviye -> G x 0,97
    b = s7_duz(); b[3] = (100.0, 101.0, 95.0, 100.0)
    tab, _ = kos(b, [5], [20], "YAPI")
    ok1 = s7_yakin(tab.seviye[0], 95.0 * 0.99) and not tab.yapi_duz[0]
    tab, _ = kos(b, [5], [20], "YAPI", gec_yok=[3])
    ok2 = s7_yakin(tab.seviye[0], 99.0 * 0.99)
    b2 = list(b); b2[6] = (94.0, 95.0, 93.5, 94.0)
    tab, _ = kos(b2, [5], [20], "YAPI")
    ok3 = s7_yakin(tab.seviye[0], 94.0 * 0.97) and bool(tab.yapi_duz[0]) and tab.tur[0] == 0
    R["T6_yapi"] = bool(ok1 and ok2 and ok3)
    # T7 OYNAK-3: oyn 0,02 -> 94; 0,20 -> kırpma %40 -> 60; 0,005 -> kırpma %3 -> 97
    ok = True
    for o, bek in ((0.02, 94.0), (0.20, 60.0), (0.005, 97.0)):
        tab, _ = kos(s7_duz(), [5], [20], "OYNAK_3", oyn=o)
        ok &= s7_yakin(tab.seviye[0], bek)
    R["T7_oynak"] = bool(ok)
    # T8 birleşik F+Z: stop önce gelirse fiyat, süre önce gelirse süre
    b = s7_duz(); b[30] = (95.0, 96.0, 89.0, 92.0)
    tab, _ = kos(b, [5], [35], "SABIT_10+SURE_20")
    R["T8_birlesik"] = bool(tab.tur[0] == 2 and tab.x[0] == 26)
    # T9 eleme: elenen işaret işlem açmaz, hisse serbest
    tab, _ = kos(s7_duz(), [5, 7], [20], "STOPSUZ", ele=[True, False])
    R["T9_eleme_atlar"] = bool(len(tab) == 1 and tab.t[0] == 7)
    # T10 açık işlem: üst temas yok -> son kapanış
    tab, M = kos(s7_duz(), [5], [], "SABIT_25")
    R["T10_acik"] = bool(tab.tur[0] == 3 and tab.acik[0] and tab.x[0] == M["son"])
    R["gecti"] = all(v for k, v in R.items())
    return R


def s7_sent_sepet() -> Dict[str, Any]:
    """3 işlemli sepet (elle): A j0 g2 x4 kural; B j1 g3 x3 fiyat stopu 19; C j1 g5 açık (son 9)."""
    AO0 = [10, 10, 10, 11, 12, 12, 12, 12, 12, 12]; AC0 = [10, 10, 10.5, 11.5, 12, 12, 12, 12, 12, 12]
    AO1 = [20, 20, 20, 20, 20, 20, 21, 22, 22, 23]; AC1 = [20, 20, 20, 20, 20, 20.5, 21.5, 22, 22.5, 23]
    bars = [[(AO0[i], 13.0, 9.0, AC0[i]) for i in range(10)], [(AO1[i], 24.0, 18.0, AC1[i]) for i in range(10)]]
    M = s7_sent_M(bars, {}, {})
    tab = pd.DataFrame({"j": [0, 1, 1], "g": [2, 3, 5], "x": [4, 3, 9], "tur": [0, 1, 3], "cikis": [12.0, 19.0, 23.0]})
    S = s7_sepet(M, tab, 0, 9)
    bek = [0, 0, 0.05, (11.5 / 10.5 - 1 - 0.05) / 2, 12 / 11.5 - 1, 0.025, 21.5 / 20.5 - 1, 22 / 21.5 - 1, 22.5 / 22 - 1,
           23 / 22.5 - 1]
    bek_m = list(bek); bek_m[3] -= 0.002 / 2; bek_m[4] -= 0.002
    ok = all(s7_yakin(a, b_, 1e-12) for a, b_ in zip(S["getiri"], bek)) and \
        all(s7_yakin(a, b_, 1e-12) for a, b_ in zip(S["getiri_m"], bek_m)) and list(S["acik_n"]) == [0, 0, 1, 2, 1, 1, 1, 1, 1, 1]
    return {"gecti": bool(ok), "getiri": [float(v) for v in S["getiri"]], "beklenen": bek}


def s7_sent_esik() -> Dict[str, Any]:
    t = np.array([10, 10, 11, 12, 13]); p = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    e, n = s7_esik_pencere(t, p, -1.0, pencere=3, en_az=2)
    bek = [-1.0, -1.0, 1.8, 2.6, 3.4]
    ok = all(s7_yakin(a, b) for a, b in zip(e, bek)) and list(n) == [0, 0, 2, 3, 4]
    p2 = p.copy(); p2[4] = 100.0
    e2, _ = s7_esik_pencere(t, p2, -1.0, pencere=3, en_az=2)
    ok &= np.array_equal(e, e2)                         # gelecekteki / aynı günkü tahmin eşiği değiştirmez
    p3 = p.copy(); p3[3] = 100.0
    e3, _ = s7_esik_pencere(t, p3, -1.0, pencere=3, en_az=2)
    ok &= np.array_equal(e[:4], e3[:4]) and not s7_yakin(e3[4], e[4])
    return {"gecti": bool(ok), "esik": [float(v) for v in e]}


def s7_tik_panel(N: int, T: int, tik: int, tohum: int, bas: str = "2013-01-02") -> Dict[str, Any]:
    """Rastgele yürüyüş (tik başına simetrik iki noktalı çarpan: fiyat martingal); O ilk tik, C son tik."""
    rng = np.random.default_rng(tohum)
    tarih = pd.bdate_range(bas, periods=T)
    veri = {}
    for i in range(N):
        s = rng.uniform(0.002, 0.005)
        e = 1.0 + s * rng.choice(np.array([-1.0, 1.0]), size=T * tik)
        yol = 30.0 * np.cumprod(e).reshape(T, tik)
        veri[f"R{i:03d}"] = pd.DataFrame({"Open": yol[:, 0], "High": yol.max(1), "Low": yol.min(1), "Close": yol[:, -1],
                                          "Adj Close": yol[:, -1], "Volume": rng.uniform(1e5, 1e6, T)}, index=tarih)
    P = IA.ia_panel_kur(veri, ad=f"sent_tik_{tohum}", kesik=None)
    Hf = np.column_stack([veri[s]["High"].to_numpy() for s in P["sem"]])
    Lf = np.column_stack([veri[s]["Low"].to_numpy() for s in P["sem"]])
    return {"P": P, "Hf": Hf, "Lf": Lf}


def s7_sent_M_panel(S: Dict[str, Any], pazar: str = "ABD") -> Dict[str, Any]:
    P = S["P"]
    K = IA.ia_kova(P, S7_DV_ESIK)
    return s7_pazar_kur(P, K, S["Hf"], S["Lf"], pazar, B7.B7_GIRIS_BAS if pazar == "ABD" else S7_AVR_BAS)


def s7_sent_rastgele() -> Dict[str, Any]:
    """Rastgele yürüyüş + işaretsiz rastgele giriş: SEPET FARKI (SABİT-%10, SÜRE-20) sıfırdan ayırt edilemez;
    s7_nav yıl sonlarında b7_p2_deger ile aynı."""
    S = s7_tik_panel(150, 1500, 50, 11)
    M = s7_sent_M_panel(S)
    rng = np.random.default_rng(12)
    rs = (rng.random(M["sig"].shape) < 0.01) & M["K"]["ev"] & M["P"]["gec"]
    sj, st = np.nonzero(rs.T)
    M["sj"], M["st"] = sj.astype(np.int64), st.astype(np.int64)
    R: Dict[str, Any] = {}
    t0, _ = s7_simule(M, {})
    t0 = t0[~t0["cikis_gecersiz"]].reset_index(drop=True)
    r0, r1 = M["rbas"], M["son"]
    ok = True
    for ad in ("SABIT_10", "SURE_20"):
        t1, _ = s7_simule(M, s7_spec(ad))
        t1 = t1[~t1["cikis_gecersiz"]].reset_index(drop=True)
        f = s7_fark(M, t1, t0, r0, r1)
        bo = s7_boot_birlesik({"SENT": f}, 2000, 5)
        R[ad] = {"islem": int(len(t1)), "yillik": bo["yillik"], "alt": bo["alt"], "ust": bo["ust"]}
        ok &= bool(bo["alt"] <= 0 <= bo["ust"]) and len(t1) >= 500
    # s7_nav == b7_p2_deger (yıl sonları)
    tarih = M["tarih"]
    Yr = s7_yil_sonlari(tarih, int(tarih[r0].year), int(tarih[r1].year))
    g = t0["g"].to_numpy(np.int64); x = t0["x"].to_numpy(np.int64); r = t0["r"].to_numpy(float)
    jj = t0["j"].to_numpy(np.int64)
    ai, as_ = B7.b7_p2_sec(g, x, np.random.default_rng(1))
    V = B7.b7_p2_deger(ai, as_, g, x, r, jj, Yr, M["P"]["ACf"], M["P"]["AO"], S7_MALIYET)
    nav = s7_nav(ai, as_, g, x, r, jj, M["P"]["ACf"], M["P"]["AO"], S7_MALIYET, r0, Yr[-1])
    R["nav_esit"] = bool(np.allclose(nav[Yr - r0], V, rtol=1e-12, atol=1e-12))
    R["gecti"] = bool(ok and R["nav_esit"])
    return R


def s7_sent_model() -> Dict[str, Any]:
    """y yalnız bir özelliğe bağlı -> Z-B o özelliği bulur; y saf gürültü -> D sıfıra yakın; Z-A / Z-C çalışır."""
    from sklearn.inspection import permutation_importance
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(21)
    n, p = 30_000, len(S7_OZ)
    X = rng.normal(size=(n, p)); X[rng.random((n, p)) < 0.05] = np.nan
    z = np.where(np.isfinite(X[:, 7]), X[:, 7], 0.0)
    y = (rng.random(n) < 1 / (1 + np.exp(-(-3.5 + 2.0 * z)))).astype(float)
    ic = np.zeros(n, bool); ic[:20_000] = True
    dog = np.zeros(n, bool); dog[20_000:25_000] = True
    egit = ic | dog
    te = ~egit
    B = s7_egit_B(X, y, ic, dog, egit)
    pt = B["model"].predict_proba(X[te])[:, 1]
    auc = float(roc_auc_score(y[te], pt))
    pi = permutation_importance(B["model"], X[te], y[te], scoring="neg_log_loss", n_repeats=3, random_state=0)
    en = int(np.argmax(pi.importances_mean))
    R: Dict[str, Any] = {"auc": auc, "en_onemli": en, "ayar": list(B["ayar"])}
    ok = auc > 0.75 and en == 7
    # gürültü: y = r <= -0,20, r bağımsız
    r = rng.normal(0.0, 0.15, n)
    y2 = (r <= S7_Y_ESIK).astype(float)
    B2 = s7_egit_B(X, y2, ic, dog, egit)
    p2 = B2["model"].predict_proba(X[te])[:, 1]
    E = p2 > np.percentile(B2["model"].predict_proba(X[egit])[:, 1], S7_YUZDELIK)
    ay = (np.arange(n) // 100)[te]
    kid = pd.factorize(ay)[0]
    D = M7.m7_ayirma(r[te], ~E, kid, B7.b7_W(int(kid.max()) + 1, 2000, 3))
    R["gurultu_D"] = D
    ok &= bool(D["alt"] <= 0 <= D["ust"])
    A = s7_egit_A(X, y, egit)["model"]
    R["ZA_auc"] = float(roc_auc_score(y[te], A.predict_proba1(X[te])))
    ok &= R["ZA_auc"] > 0.75
    torch = M7.m7_torch()
    if torch is not None:
        Sq = rng.normal(size=(n, S7_DIZI, 4)).astype(np.float32)
        C = s7_egit_C(Sq, X, y, ic, dog, egit)
        pc = s7_tahmin_C(C["model"], Sq, X, np.flatnonzero(te))
        R["ZC_auc"] = float(roc_auc_score(y[te], pc)); R["ZC_tur"] = C["tur"]
        ok &= R["ZC_auc"] > 0.70
        mm = pickle.loads(pickle.dumps(C["model"]))
        R["ZC_pickle_ayni"] = bool(np.allclose(s7_tahmin_C(mm, Sq, X, np.flatnonzero(te)[:500]), pc[:500]))
        ok &= R["ZC_pickle_ayni"]
    else:
        R["ZC"] = "torch yok"
    R["gecti"] = bool(ok)
    return R


# ------------------------------------------------------------------ KESME TESTİ (S16)
S7_KES_VARYANT = ["STOPSUZ"] + S7_FIYAT_V + S7_SURE_V + ["SABIT_10+SURE_40"]
S7_KES_ANAHTAR = ["j", "t", "g", "x", "tur", "cikis", "r"]


def s7_kapanmis(tab: pd.DataFrame, c: int, sutun: List[str] = S7_KES_ANAHTAR) -> pd.DataFrame:
    m = (~tab["acik"].to_numpy(bool)) & (tab["x"].to_numpy() <= c)
    return tab.loc[m, sutun].sort_values(["j", "t"]).reset_index(drop=True)


def s7_df_fark(a: pd.DataFrame, b: pd.DataFrame) -> int:
    """Satır kümesi farkı (tam eşitlik; NaN eşit sayılır)."""
    if len(a) != len(b):
        return abs(len(a) - len(b)) + 1
    fark = 0
    for c in a.columns:
        x = a[c].to_numpy(); y = b[c].to_numpy()
        if x.dtype.kind == "f" or y.dtype.kind == "f":
            fark += int((~((x == y) | (np.isnan(x.astype(float)) & np.isnan(y.astype(float))))).sum())
        else:
            fark += int((x != y).sum())
    return fark


def s7_anahtar(j: np.ndarray, t: np.ndarray) -> np.ndarray:
    return np.asarray(j, np.int64) * 100_000 + np.asarray(t, np.int64)


def s7_kesme_1(M: Dict[str, Any], tam: Dict[str, pd.DataFrame], ana_tam: pd.DataFrame) -> Dict[str, Any]:
    """Kesme 1. kısım: işaret, 13 varyant + STOPSUZ + bir birleşik, stopsuz ana tablo (eş dahil); kesik özellikler
    t7s/kesme_<kesim>.parquet (+ dizi) olarak yazılır (karşılaştırma `ozellik`te)."""
    tv = M["tarih"].to_numpy("datetime64[ns]")
    R: Dict[str, Any] = {"gecti": True}
    for kes in S7_KESIMLER:
        t0 = time.time()
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        Mk = s7_kesik_pazar(M, c)
        r: Dict[str, Any] = {"kesim_satiri": c, "isaret_fark": int((Mk["sig"] != M["sig"][:c + 1]).sum()),
                             "nx_fark": 0}
        for ad in S7_KES_VARYANT:
            tk, _ = s7_simule(Mk, s7_spec(ad))
            a = s7_kapanmis(tam[ad], c); b = s7_kapanmis(tk, c)
            r[f"{ad}_kapanmis"] = int(len(a))
            r[f"{ad}_fark"] = s7_df_fark(a, b)
            if ad == "STOPSUZ":
                ak, ek, _ = s7_ana(Mk, tk)
                ak["n_es"] = ek["n"]; ak["es_ort"] = s7_es_ort(ek)
                sut = ["j", "t", "g", "x", "r", "n_es", "es_ort"]
                r["ana_kapanmis"] = int(len(s7_kapanmis(ana_tam, c, sut)))
                r["ana_fark"] = s7_df_fark(s7_kapanmis(ana_tam, c, sut), s7_kapanmis(ak, c, sut))
                D, S = s7_isaret_ozellik(Mk, s7_gecmis_tab(ak), dizi=True)
                D.to_parquet(s7_yol(f"kesme_{kes}.parquet"), index=False)
                np.save(s7_yol(f"kesme_{kes}_dizi.npy"), S)
                r["ozellik_isaret"] = int(len(D))
                del D, S, ak, ek
            del tk
            gc.collect()
        top = sum(v for k, v in r.items() if k.endswith("_fark"))
        r["toplam_fark"] = int(top); r["sure_sn"] = round(time.time() - t0, 1)
        R[kes] = r
        R["gecti"] &= top == 0
        s7_kesik_temizle(Mk)
        del Mk
        gc.collect()
        s7_log.info("kesme-1 %s: fark %d (%.0f sn)", kes, top, r["sure_sn"])
    return R


def s7_kesme_ozellik(isaret: pd.DataFrame, dizi) -> Dict[str, Any]:
    """Kesme (özellik kısmı): kesik veriyle hesaplanan bütün kesim öncesi işaret özellikleri + dizi = tam veri."""
    R: Dict[str, Any] = {"gecti": True}
    key_full = s7_anahtar(isaret["j"], isaret["t"])
    pos = pd.Series(np.arange(len(isaret)), index=key_full)
    for kes in S7_KESIMLER:
        D = pd.read_parquet(s7_yol(f"kesme_{kes}.parquet"))
        S = np.load(s7_yol(f"kesme_{kes}_dizi.npy"), mmap_mode="r")
        k = s7_anahtar(D["j"], D["t"])
        if not pd.Index(k).isin(pos.index).all():
            R[kes] = {"eksik_isaret": int((~pd.Index(k).isin(pos.index)).sum())}
            R["gecti"] = False
            continue
        ii = pos.loc[k].to_numpy()
        f = s7_df_fark(D[S7_OZ].reset_index(drop=True), isaret.iloc[ii][S7_OZ].reset_index(drop=True))
        df = 0
        for a, b in M7.m7_parca(len(ii), 50_000):
            x = np.asarray(S[a:b]); y = np.asarray(dizi[ii[a:b]])
            df += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        R[kes] = {"isaret": int(len(D)), "ozellik_fark": f, "dizi_fark": df}
        R["gecti"] &= (f == 0 and df == 0)
    return R


def s7_kesme_2(M: Dict[str, Any], isaret: pd.DataFrame, MOD: Dict[str, Any], yedek: Dict[str, float]) -> Dict[str, Any]:
    """Kesme 2. kısım (egit): kesik özelliklerden Z-B / Z-A tahmin, eşik, ELENEN (rastgele 500 işaret) ve Z-B KALAN
    simülasyonunun kesim öncesi kapanan işlemleri = tam veri."""
    tv = M["tarih"].to_numpy("datetime64[ns]")
    R: Dict[str, Any] = {"gecti": True}
    key_full = s7_anahtar(isaret["j"], isaret["t"])
    pos = pd.Series(np.arange(len(isaret)), index=key_full)
    tam_kalan, _ = s7_simule(M, {}, ele=isaret["elenen_ZB"].to_numpy(bool))
    for ki, kes in enumerate(S7_KESIMLER):
        t0 = time.time()
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        D = pd.read_parquet(s7_yol(f"kesme_{kes}.parquet"))
        Xk = D[S7_OZ].to_numpy(float)
        Pk = {ad: s7_tahmin(ad, MOD[ad], Xk) for ad in ("Z-B", "Z-A")}
        Ek = s7_eleme_hepsi(None, D[["j", "t"] + S7_OZ], Pk, yedek)
        rng = np.random.default_rng(S7_KES_TOHUM + ki)
        sec = rng.choice(len(D), min(S7_KES_N, len(D)), replace=False)
        ii = pos.loc[s7_anahtar(D["j"].to_numpy()[sec], D["t"].to_numpy()[sec])].to_numpy()
        sut = ["p_ZB", "p_ZA", "esik_ZB", "esik_ZA", "elenen_ZB", "elenen_ZA"] + [f"elenen_B{i + 1}" for i in range(4)]
        f = s7_df_fark(Ek.iloc[sec][sut].reset_index(drop=True), isaret.iloc[ii][sut].reset_index(drop=True))
        Mk = s7_kesik_pazar(M, c)
        if not (np.array_equal(Mk["sj"], D["j"].to_numpy()) and np.array_equal(Mk["st"], D["t"].to_numpy())):
            raise S7Hata("kesik işaret sırası kesme özellik dosyasıyla hizalı değil")
        tk, _ = s7_simule(Mk, {}, ele=Ek["elenen_ZB"].to_numpy(bool))
        fk = s7_df_fark(s7_kapanmis(tam_kalan, c), s7_kapanmis(tk, c))
        R[kes] = {"kesim_satiri": c, "ornek": int(len(sec)), "tahmin_esik_eleme_fark": f, "kalan_kapanmis":
                  int(len(s7_kapanmis(tam_kalan, c))), "kalan_fark": fk, "sure_sn": round(time.time() - t0, 1)}
        R["gecti"] &= (f == 0 and fk == 0)
        s7_kesik_temizle(Mk)
        del Mk, D, Xk, Ek, tk
        gc.collect()
        s7_log.info("kesme-2 %s: fark %d / %d", kes, f, fk)
    return R


# ------------------------------------------------------------------ KOMUTLAR (AŞAMA 1)
def s7_json(yol_ad: str) -> str:
    return s7_yol(f"{yol_ad}.json")


def s7_cmd_veri() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("veri")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM}
    M = s7_pazar("ABD")
    z = np.load(S7_ISARET_C1)
    R["ABD"] = {"T": len(M["tarih"]), "N": len(M["P"]["sem"]), "ham_isaret": int(len(M["st"])),
                "isaret_C1_esit": bool(np.array_equal(z["sig"], M["sig"])),
                "alt_esit": bool(np.array_equal(z["alt"], M["alt"])), "ust_esit": bool(np.array_equal(z["ust"], M["ust"])),
                "giris_satir": [int(M["rbas"]), int(M["rson"])]}
    del M; gc.collect()
    M = s7_pazar("AVR")
    P = M["P"]
    with np.errstate(invalid="ignore"):
        R["AVR"] = {"T": len(M["tarih"]), "N": len(P["sem"]), "ilk_gun": str(M["tarih"][0].date()),
                    "son_gun": str(M["tarih"][-1].date()), "gecerli_bar": int(P["gec"].sum()),
                    "adj_yok": int(P.get("adj_yok", -1)), "ham_isaret": int(len(M["st"])),
                    "isaret_giris_araliginda": int(((M["st"] + 1 >= M["rbas"]) & (M["st"] + 1 <= M["rson"])).sum()),
                    "ev_gunluk_ortanca": float(np.median(M["K"]["ev"].sum(1))),
                    "dv_ortanca_eur": float(np.nanmedian(np.where(P["gec"], P["DV"], np.nan))),
                    "giris_satir": [int(M["rbas"]), int(M["rson"])],
                    "x3_gun": int(M["cs"][-1].sum())}
    R["gecti"] = bool(R["ABD"]["isaret_C1_esit"])
    R["sure_sn"] = round(time.time() - t0, 1)
    s7_json_yaz(R, s7_json("veri"))
    return R


def s7_cmd_test() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("test")
    s7_sira_kontrol([("veri", s7_json("veri"))])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM}
    R["sentetik"] = {"motor": s7_sent_motor(), "sepet": s7_sent_sepet(), "esik": s7_sent_esik()}
    s7_log.info("sentetik motor / sepet / eşik: %s %s %s", R["sentetik"]["motor"]["gecti"], R["sentetik"]["sepet"]["gecti"],
                R["sentetik"]["esik"]["gecti"])
    R["sentetik"]["rastgele"] = s7_sent_rastgele()
    s7_log.info("sentetik rastgele yürüyüş: %s", R["sentetik"]["rastgele"])
    R["sentetik"]["model"] = s7_sent_model()
    s7_log.info("sentetik model: %s", R["sentetik"]["model"])
    R["sentetik"]["kuru_kos"] = s7_kuru_kos()
    s7_log.info("kuru koşu (sentetik iki pazar): %s", R["sentetik"]["kuru_kos"].get("gecti"))
    sen_ok = all(v.get("gecti") for v in R["sentetik"].values())
    # gerçek veri: işaret, STOPSUZ = islem_C1 / islem_ham_C1, eş
    M = s7_pazar("ABD")
    z = np.load(S7_ISARET_C1)
    G: Dict[str, Any] = {"isaret_fark": int((z["sig"] != M["sig"]).sum())}
    tab, say = s7_simule(M, {})
    ham = pd.read_parquet(S7_ISLEM_HAM_C1)
    sut = ["j", "t", "g", "x", "acik", "cikis_gecersiz"]
    G["ham_islem"] = [int(len(tab)), int(len(ham))]
    G["ham_fark"] = s7_df_fark(tab[sut].reset_index(drop=True), ham[sut].reset_index(drop=True)) \
        if len(tab) == len(ham) else abs(len(tab) - len(ham)) + 1
    ana, es, say2 = s7_ana(M, tab)
    ana["n_es"] = es["n"]; ana["es_ort"] = s7_es_ort(es)
    c1 = pd.read_parquet(S7_ISLEM_C1)
    G["ana_islem"] = [int(len(ana)), int(len(c1))]
    sut = ["j", "t", "g", "x", "r", "acik", "n_es", "es_ort"]
    G["ana_fark"] = s7_df_fark(ana[sut].reset_index(drop=True), c1[sut].reset_index(drop=True)) \
        if len(ana) == len(c1) else abs(len(ana) - len(c1)) + 1
    G["giris_cikis_fiyat_fark"] = s7_df_fark(ana[["giris", "cikis"]].reset_index(drop=True),
                                             c1[["giris", "cikis"]].reset_index(drop=True)) if len(ana) == len(c1) else -1
    G["sayim"] = say; G["ana_sayim"] = say2
    # Ç387 özellik eşitliği (kol C2; 500 rastgele satır)
    oz = pd.read_parquet(S7_M7_OZ)
    seq = np.load(S7_M7_SEQ, mmap_mode="r")
    sec = np.sort(np.random.default_rng(S7_KES_TOHUM).choice(len(oz), S7_KES_N, replace=False))
    g2 = pd.read_parquet(S7_ISLEM_C2)
    D, S = s7_ozellik_hesap(M["P"], M["K"], M["Hf"], M["Lf"], oz.iloc[sec][["j", "t"]].reset_index(drop=True),
                            g2[["j", "t", "x", "r", "sure", "acik"]], kol="C2", dizi=True, yeni=False)
    G["c387_ozellik_fark"] = s7_df_fark(D[list(M7.M7_OZ)], oz.iloc[sec][list(M7.M7_OZ)].reset_index(drop=True))
    Sx = np.asarray(seq[sec])
    G["c387_dizi_fark"] = int((~((S == Sx) | (np.isnan(S) & np.isnan(Sx)))).sum())
    del oz, seq, D, S, g2
    gc.collect()
    # kesme 1. kısım
    tam = {"STOPSUZ": tab}
    for ad in S7_KES_VARYANT[1:]:
        tam[ad], _ = s7_simule(M, s7_spec(ad))
    G["kesme_1"] = s7_kesme_1(M, tam, ana)
    G["gecti"] = bool(G["isaret_fark"] == 0 and G["ham_fark"] == 0 and G["ana_fark"] == 0
                      and G["giris_cikis_fiyat_fark"] == 0 and G["c387_ozellik_fark"] == 0 and G["c387_dizi_fark"] == 0
                      and G["kesme_1"]["gecti"])
    R["gercek"] = G
    R["gecti"] = bool(sen_ok and G["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    s7_json_yaz(R, s7_json("test"))
    if not R["gecti"]:
        raise S7Hata("test geçmedi (ayrıntı t7s/test.json)")
    return R


def s7_ana_dosya(pazar: str, ad: str) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    yol = s7_yol(f"islem_{pazar}_{ad}.parquet")
    if not os.path.exists(yol):
        raise S7Hata(f"satır dosyası yok: {yol}")
    z = np.load(s7_yol(f"es_{pazar}_{ad}.npz"))
    tab = s7_islem_geri(pd.read_parquet(yol))
    es = {k: z[k] for k in z.files}
    if len(es["n"]) != len(tab):
        raise S7Hata(f"eş yapısı hizalı değil: {pazar} {ad}")
    return tab, es


def s7_cmd_stop_egit() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("stop_egit")
    s7_sira_kontrol([("test", s7_json("test"))])
    t0 = time.time()
    M = s7_pazar("ABD")
    R = s7_asama_stop(M, sira=S7_SIRA_EGIT, yaz="ABD")
    R.update({"zaman": s7_simdi(), "surum": S7_SURUM, "donem": "ABD EĞİTİM (giriş 2014-01-02 .. 2019-12-31)",
              "sure_sn": round(time.time() - t0, 1), "gecti": True})
    s7_json_yaz(R, s7_json("stop_egit"))
    return R


def s7_cmd_ozellik() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("ozellik")
    s7_sira_kontrol([("test", s7_json("test")), ("stop_egit", s7_json("stop_egit"))])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM}
    M = s7_pazar("ABD")
    ana, _ = s7_ana_dosya("ABD", "STOPSUZ")
    D, S = s7_isaret_ozellik(M, s7_gecmis_tab(ana), dizi=True)
    D.to_parquet(s7_yol("isaret_ABD.parquet"), index=False)
    np.save(s7_yol("dizi_ABD.npy"), S)
    R["ABD"] = {"isaret": int(len(D)), "nan_payi": {k: float(np.mean(~np.isfinite(D[k].to_numpy()))) for k in S7_OZ}}
    del S; gc.collect()
    R["kesme_ozellik"] = s7_kesme_ozellik(D, np.load(s7_yol("dizi_ABD.npy"), mmap_mode="r"))
    s7_log.info("kesme özellik: %s", R["kesme_ozellik"])
    del D, M, ana; gc.collect()
    M = s7_pazar("AVR")
    tab, say = s7_simule(M, {})
    ana, es, say2 = s7_ana(M, tab)
    ana["es_ort"] = s7_es_ort(es); ana["n_es"] = es["n"]
    s7_islem_df(M, ana).to_parquet(s7_yol("islem_AVR_STOPSUZ.parquet"), index=False)
    np.savez(s7_yol("es_AVR_STOPSUZ.npz"), **es)
    D, S = s7_isaret_ozellik(M, s7_gecmis_tab(ana), dizi=True)
    D.to_parquet(s7_yol("isaret_AVR.parquet"), index=False)
    np.save(s7_yol("dizi_AVR.npy"), S)
    R["AVR"] = {"isaret": int(len(D)), "stopsuz_sayim": say, "stopsuz_ana_sayim": say2,
                "nan_payi": {k: float(np.mean(~np.isfinite(D[k].to_numpy()))) for k in S7_OZ}}
    R["gecti"] = bool(R["kesme_ozellik"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    s7_json_yaz(R, s7_json("ozellik"))
    if not R["gecti"]:
        raise S7Hata("kesme (özellik) geçmedi")
    return R


def s7_cmd_egit() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("egit")
    s7_sira_kontrol([("test", s7_json("test")), ("stop_egit", s7_json("stop_egit")), ("ozellik", s7_json("ozellik"))])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM}
    M = s7_pazar("ABD")
    isa = pd.read_parquet(s7_yol("isaret_ABD.parquet"))
    if not (np.array_equal(isa["j"].to_numpy(), M["sj"]) and np.array_equal(isa["t"].to_numpy(), M["st"])):
        raise S7Hata("işaret tablosu pazarla hizalı değil (ABD)")
    S = np.load(s7_yol("dizi_ABD.npy"), mmap_mode="r")
    ana, _ = s7_ana_dosya("ABD", "STOPSUZ")
    X = isa[S7_OZ].to_numpy(float)
    V = s7_egitim_veri(M, ana, X)
    E = s7_modelleri_egit(V, S)
    MOD = E["MOD"]; R["model"] = E["rapor"]
    s7_log.info("model: %s", {k: v for k, v in E["rapor"].items() if k != "Z-C"})
    P_abd = s7_tahmin_hepsi(MOD, X, S)
    yed = s7_yedekler(M, isa, P_abd)
    isa = s7_eleme_hepsi(M, isa, P_abd, yed)
    eg = V["egit"]
    R["basit"] = s7_en_iyi_basit(ana, isa, eg)
    R["yedek_esik"] = yed
    R["ABD_sayim"] = {"isaret": int(len(isa)), **{f"elenen_{k}": int(isa[f"elenen_{k}"].sum()) for k in
                                                   [m.replace("-", "") for m in MOD if m in S7_MODELLER] + ["B1", "B2", "B3", "B4"]},
                      **{f"pencere_yedek_{k}": int((isa[f"npen_{k}"] < S7_PENCERE_MIN).sum()) for k in
                         [m.replace("-", "") for m in MOD if m in S7_MODELLER]}}
    isa.to_parquet(s7_yol("isaret_ABD.parquet"), index=False)
    with open(S7_MODEL, "wb") as f:
        pickle.dump({"MOD": MOD, "yedek": yed, "oz": S7_OZ}, f)
    R["kesme_2"] = s7_kesme_2(M, isa, MOD, yed)
    del S, X, M; gc.collect()
    # AVRUPA: mühürlenecek model / eşik yedekleri AYNEN (yalnız tahmin + eleme; getiri yok)
    Ma = s7_pazar("AVR")
    isv = pd.read_parquet(s7_yol("isaret_AVR.parquet"))
    if not (np.array_equal(isv["j"].to_numpy(), Ma["sj"]) and np.array_equal(isv["t"].to_numpy(), Ma["st"])):
        raise S7Hata("işaret tablosu pazarla hizalı değil (AVR)")
    Sa = np.load(s7_yol("dizi_AVR.npy"), mmap_mode="r")
    Pa = s7_tahmin_hepsi(MOD, isv[S7_OZ].to_numpy(float), Sa)
    isv = s7_eleme_hepsi(Ma, isv, Pa, yed)
    isv.to_parquet(s7_yol("isaret_AVR.parquet"), index=False)
    R["AVR_sayim"] = {"isaret": int(len(isv)), **{c: int(isv[c].sum()) for c in isv.columns if c.startswith("elenen_")}}
    R["gecti"] = bool(R["kesme_2"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    s7_json_yaz(R, s7_json("egit"))
    if not R["gecti"]:
        raise S7Hata("kesme (2. kısım) geçmedi")
    return R


# ------------------------------------------------------------------ PLASEBO / KALİBRASYON (S9, S15)
def s7_yeniden_egit(ad: str, MOD: Dict[str, Any], V: Dict[str, Any], y: np.ndarray, X_all: np.ndarray, S_all,
                    t_all: np.ndarray, egit_t: np.ndarray, tohum: int) -> np.ndarray:
    """Seçilmiş ayarla yeniden eğitim (ızgara / tur aranmaz) -> bütün işaretlerde ELENEN."""
    eg = V["egit"]
    if ad == "Z-B":
        m = s7_hgb(MOD["ayar_B"][0], MOD["ayar_B"][1], tohum).fit(V["X"][eg], y[eg])
        p = m.predict_proba(X_all)[:, 1]
    elif ad == "Z-C":
        C = s7_egit_C(S_all[V["idx"]], V["X"], y, V["ic"], V["dog"], eg, sabit_tur=MOD["tur_C"])
        p = s7_tahmin_C(C["model"], S_all, X_all, np.arange(len(X_all)))
    else:
        raise S7Hata(ad)
    yed = float(np.percentile(p[egit_t], S7_YUZDELIK))
    e, _ = s7_esik_pencere(t_all, p, yed)
    return p > e


def s7_pl_hazir() -> Dict[str, Any]:
    M = s7_pazar("ABD")
    isa = pd.read_parquet(s7_yol("isaret_ABD.parquet"))
    S = np.load(s7_yol("dizi_ABD.npy"), mmap_mode="r")
    ana, _ = s7_ana_dosya("ABD", "STOPSUZ")
    X = isa[S7_OZ].to_numpy(float)
    V = s7_egitim_veri(M, ana, X)
    with open(S7_MODEL, "rb") as f:
        MOD = pickle.load(f)["MOD"]
    sin = V["bolme"] == "sinama"
    kid = pd.factorize(V["ay"][sin], sort=True)[0]
    t_all = isa["t"].to_numpy(np.int64)
    return {"M": M, "isa": isa, "S": S, "ana": ana, "X": X, "V": V, "MOD": MOD, "sin": sin, "kid": kid,
            "W": B7.b7_W(int(kid.max()) + 1, S7_B_PL, S7_BOOT_TOHUM + 5), "t_all": t_all,
            "egit_t": s7_egitim_ici_t(M, t_all)}


def s7_karistir_r(H: Dict[str, Any], rng: np.random.Generator) -> np.ndarray:
    V = H["V"]; r = V["r"].copy()
    for m in (V["egit"], H["sin"]):
        ii = np.flatnonzero(m)
        r[ii] = M7.m7_karistir(V["r"][ii], V["ay"][ii], rng)
    return r


def s7_cmd_plasebo() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("plasebo")
    s7_sira_kontrol([("test", s7_json("test")), ("egit", s7_json("egit"))])
    t0 = time.time()
    H = s7_pl_hazir()
    V = H["V"]; sin = H["sin"]
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM, "S2": {}}
    for ad, tek in S7_PL_TEKRAR.items():
        if ad not in H["MOD"]:
            R["S2"][ad] = {"durum": "UYGULANAMADI"}
            continue
        evet = 0
        for k in range(tek):
            rng = np.random.default_rng(S7_PL_TOHUM + k + (0 if ad == "Z-B" else 1000))
            r = s7_karistir_r(H, rng)
            y = (r <= S7_Y_ESIK).astype(float)
            E_all = s7_yeniden_egit(ad, H["MOD"], V, y, H["X"], H["S"], H["t_all"], H["egit_t"], S7_TOHUM)
            E = E_all[V["idx"]][sin]
            b = s7_b_hizli(r[sin], E, H["kid"], H["W"])
            evet += int(b)
            s7_log.info("plasebo %s %d/%d: (b) %s", ad, k + 1, tek, b)
        R["S2"][ad] = {"tekrar": tek, "b_evet": evet, "pay": evet / tek, "kirli": bool(evet / tek > S7_PL_PAY),
                       "sart": "(b) EVET payı <= %10"}
    # S1 plasebo / kalibrasyon (AŞAMA 1: ABD EĞİTİM sepet farkı; karar serisi üzerinde kos'ta yeniden)
    se = s7_joku(s7_json("stop_egit"))
    M = H["M"]
    e0, e1 = s7_aralik(M, "egitim")
    a_m, _ = s7_ana_dosya("ABD", se["makul_stop"])
    f = s7_fark(M, a_m, H["ana"], e0, e1)
    R["S1_egitim"] = s7_s1_plasebo({"ABD": f})
    R["S1_egitim"]["not"] = "ABD eğitim sepet farkı (makul - stopsuz) üzerinde; yalnız paylar"
    R["gecti"] = True
    R["sure_sn"] = round(time.time() - t0, 1)
    s7_json_yaz(R, s7_json("plasebo"))
    return R


def s7_cmd_kalibrasyon() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("kalibrasyon")
    s7_sira_kontrol([("test", s7_json("test")), ("egit", s7_json("egit"))])
    t0 = time.time()
    H = s7_pl_hazir()
    V = H["V"]; sin = H["sin"]
    e1 = H["isa"]["elenen_B1"].to_numpy(bool)[V["idx"]]
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM, "tekrar": S7_KAL_TEKRAR, "gom": S7_KAL_GOM,
                         "kural_i_kapsama": {"egitim": float(e1[V["egit"]].mean()), "sinama": float(e1[sin].mean())}}
    yak = 0
    for k in range(S7_KAL_TEKRAR):
        rng = np.random.default_rng(S7_KAL_TOHUM + k)
        r = s7_karistir_r(H, rng)
        m = (V["egit"] | sin) & e1
        r = np.where(m, r + S7_KAL_GOM, r)
        y = (r <= S7_Y_ESIK).astype(float)
        E_all = s7_yeniden_egit("Z-B", H["MOD"], V, y, H["X"], H["S"], H["t_all"], H["egit_t"], S7_TOHUM)
        b = s7_b_hizli(r[sin], E_all[V["idx"]][sin], H["kid"], H["W"])
        yak += int(b)
        s7_log.info("kalibrasyon %d/%d: (b) %s", k + 1, S7_KAL_TEKRAR, b)
    R.update({"yakalanan": yak, "tamam": bool(yak >= S7_KAL_GEREK), "gecti": True,
              "sure_sn": round(time.time() - t0, 1)})
    s7_json_yaz(R, s7_json("kalibrasyon"))
    return R


# ------------------------------------------------------------------ DÜZELTİLMİŞ KALİBRASYON (ön kayıt eki 4b8dc79)
# Kusur (ilk kurgu): etki r'ye -3 puan gömülüyordu; model y'yi (r <= -%20) öğrenir, -3 puan y'yi neredeyse değiştirmez.
# Düzeltme: kural (i) ELENEN işlemlerinin tohumlu rastgele %5'inde r := min(r, -%25); y yeniden hesaplanır.
S7_KAL2_PAY = 0.05
S7_KAL2_SEVIYE = -0.25


def s7_kal2_gom(r: np.ndarray, m: np.ndarray, rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray]:
    """m içindeki işlemlerin round(%5)'i tohumlu rastgele (yerine koymadan) seçilir; r := min(r, -%25)."""
    ii = np.flatnonzero(m)
    k = int(round(S7_KAL2_PAY * len(ii)))
    sec = np.zeros(len(r), bool)
    if k > 0:
        sec[rng.choice(ii, k, replace=False)] = True
    r2 = r.copy()
    r2[sec] = np.minimum(r2[sec], S7_KAL2_SEVIYE)
    return r2, sec


def s7_cmd_kalibrasyon2() -> Dict[str, Any]:
    """Düzeltilmiş S2 kalibrasyonu (Z-B; 5 tekrar; tohumlar ilk kalibrasyonla aynı sırada)."""
    s7_kapi(); s7_dosya_log("kalibrasyon2")
    s7_sira_kontrol([("test", s7_json("test")), ("egit", s7_json("egit")), ("kalibrasyon", s7_json("kalibrasyon"))])
    t0 = time.time()
    H = s7_pl_hazir()
    V = H["V"]; sin = H["sin"]
    e1 = H["isa"]["elenen_B1"].to_numpy(bool)[V["idx"]]
    m = (V["egit"] | sin) & e1
    R: Dict[str, Any] = {"zaman": s7_simdi(), "surum": S7_SURUM, "ek_on_kayit": "4b8dc79", "tekrar": S7_KAL_TEKRAR,
                         "gom": f"kural (i) ELENEN işlemlerinin %{S7_KAL2_PAY * 100:.0f}'inde r := min(r, {S7_KAL2_SEVIYE})",
                         "kural_i_kapsama": {"egitim": float(e1[V["egit"]].mean()), "sinama": float(e1[sin].mean())},
                         "tekrarlar": []}
    yak = 0
    for k in range(S7_KAL_TEKRAR):
        rng = np.random.default_rng(S7_KAL_TOHUM + k)
        r0 = s7_karistir_r(H, rng)
        r, sec = s7_kal2_gom(r0, m, rng)
        y0 = (r0 <= S7_Y_ESIK); y = (r <= S7_Y_ESIK).astype(float)
        E_all = s7_yeniden_egit("Z-B", H["MOD"], V, y, H["X"], H["S"], H["t_all"], H["egit_t"], S7_TOHUM)
        E = E_all[V["idx"]][sin]
        D = M7.m7_ayirma(r[sin], ~E, H["kid"], H["W"])
        b = s7_b_hizli(r[sin], E, H["kid"], H["W"])
        yak += int(b)
        # gömülen grup (kural (i) ELENEN; eğitim + sınama): yalnız DEĞİŞİMLER yazılır (düzey değil)
        R["tekrarlar"].append({"b": bool(b), "D_KALAN_eksi_ELENEN": D["fark"], "D_alt": D["alt"], "D_ust": D["ust"],
                               "D_top10_cikinca": s7_top10_D(r[sin], E), "gomulen_n": int(sec.sum()),
                               "grup_n": int(m.sum()), "grup_y_payi_degisim": float(y[m].mean() - y0[m].mean()),
                               "grup_ort_r_degisim": float(r[m].mean() - r0[m].mean()),
                               "ELENEN_ile_gomulen_ortusme_sinama": float(E[sec[sin]].mean()) if sec[sin].any() else None})
        s7_log.info("kalibrasyon2 %d/%d: (b) %s; D %.4f [%.4f; %.4f]", k + 1, S7_KAL_TEKRAR, b, D["fark"], D["alt"], D["ust"])
    R.update({"yakalanan": yak, "tamam": bool(yak >= S7_KAL_GEREK), "gecti": True, "sure_sn": round(time.time() - t0, 1)})
    s7_json_yaz(R, s7_json("kalibrasyon2"))
    return R


def s7_sent_kal2() -> Dict[str, Any]:
    """Elle: 1.000 işlemin 200'ü grupta; %5 = 10 işlem seçilir, yalnız grup içinden; r := min(r, -0,25); y yeniden."""
    r = np.linspace(-0.3, 0.3, 1000)
    m = np.zeros(1000, bool); m[100:300] = True
    r2, sec = s7_kal2_gom(r, m, np.random.default_rng(1))
    y0 = r <= S7_Y_ESIK; y = r2 <= S7_Y_ESIK
    ok = (sec.sum() == 10 and not sec[~m].any() and np.all(r2[sec] <= -0.25 + 1e-15)
          and np.all(r2[sec] == np.minimum(r[sec], -0.25)) and np.array_equal(r2[~sec], r[~sec])
          and np.all(y[sec]) and int(y.sum() - y0.sum()) == int((~y0[sec]).sum()))
    # aynı tohum -> aynı seçim
    _, sec2 = s7_kal2_gom(r, m, np.random.default_rng(1))
    return {"gecti": bool(ok and np.array_equal(sec, sec2)), "secilen": int(sec.sum()),
            "y_artis": int(y.sum() - y0.sum())}


# ------------------------------------------------------------------ MÜHÜR
def s7_muhur_dosyalar() -> List[str]:
    ad = [os.path.join(S7_KOD_DIZIN, "iz_ara7_stop.py"), S7_KONTROL,
          os.path.join(S7_KOD_DIZIN, "IZ_ARA7_STOP_IS_TANIMI_2026-12-10.md"), S7_MODEL,
          s7_yol("isaret_ABD.parquet"), s7_yol("isaret_AVR.parquet"), s7_yol("dizi_ABD.npy"), s7_yol("dizi_AVR.npy"),
          s7_yol("islem_AVR_STOPSUZ.parquet"), s7_yol("es_AVR_STOPSUZ.npz")]
    se = s7_joku(s7_json("stop_egit"))
    for v in ["STOPSUZ"] + S7_FIYAT_V + S7_SURE_V + [se["FZ"]]:
        ad += [s7_yol(f"islem_ABD_{v}.parquet"), s7_yol(f"es_ABD_{v}.npz")]
    for k in ("veri", "test", "stop_egit", "ozellik", "egit", "plasebo", "kalibrasyon", "kalibrasyon2"):
        ad.append(s7_json(k))
    return ad


def s7_cmd_muhur() -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("muhur")
    gerek = [(k, s7_json(k)) for k in ("veri", "test", "stop_egit", "ozellik", "egit", "plasebo", "kalibrasyon",
                                       "kalibrasyon2")]
    s7_sira_kontrol(gerek)
    se = s7_joku(s7_json("stop_egit")); eg = s7_joku(s7_json("egit"))
    pl = s7_joku(s7_json("plasebo")); kal = s7_joku(s7_json("kalibrasyon")); ts = s7_joku(s7_json("test"))
    oz = s7_joku(s7_json("ozellik")); kal2 = s7_joku(s7_json("kalibrasyon2"))
    if not (ts["gecti"] and oz["kesme_ozellik"]["gecti"] and eg["kesme_2"]["gecti"]):
        raise S7Hata("kesme testi / test geçmeden mühür yazılmaz")
    R = {"surum": S7_SURUM, "on_kayit": S7_ON_KAYIT, "zaman": s7_simdi(),
         "makul_stop": se["makul_stop"], "F_yildiz": se["F_yildiz"], "Z_yildiz": se["Z_yildiz"], "FZ": se["FZ"],
         "makul_stopsuzu_geciyor_egitim": se["makul_stopsuzu_geciyor"], "secim_olcusu": se["olcu"],
         "stop_egitim_tablosu": se["tablo"],
         "model": {"Z-B": eg["model"]["Z-B"], "Z-C": {k: v for k, v in eg["model"].get("Z-C", {}).items() if k != "bilgi"},
                   "Z-A": {"C": S7_LOJ_C}, "dogrulama_logkayip": eg["model"]["dog_logkayip"],
                   "n_egitim": eg["model"]["n_egitim"], "y_egitim": eg["model"]["y_egitim"]},
         "basit": eg["basit"], "yedek_esik": eg["yedek_esik"],
         "plasebo": {"S2": pl["S2"], "S1_egitim": pl["S1_egitim"]},
         "kalibrasyon": {"ilk_kurgu_kusurlu": {k: kal[k] for k in ("tekrar", "gom", "yakalanan", "tamam",
                                                                   "kural_i_kapsama")},
                         "duzeltilmis": {k: kal2[k] for k in ("ek_on_kayit", "tekrar", "gom", "yakalanan", "tamam",
                                                              "kural_i_kapsama", "tekrarlar")},
                         "karar_okumasi": "duzeltilmis (ön kayıt eki 4b8dc79)"},
         "kesme": {"test": ts["gercek"]["kesme_1"]["gecti"], "ozellik": oz["kesme_ozellik"]["gecti"],
                   "egit": eg["kesme_2"]["gecti"]},
         "dosya_sha256": {}}
    for y in s7_muhur_dosyalar():
        if not os.path.exists(y):
            raise S7Hata(f"mühür dosyası yok: {y}")
        R["dosya_sha256"][os.path.relpath(y, S7_IA_SCR) if y.startswith(S7_IA_SCR) else os.path.relpath(y, S7_REPO)] = s7_sha(y)
    s7_json_yaz(R, S7_MUHUR)
    return R


# ------------------------------------------------------------------ AŞAMA 2: kos (TEK KEZ)
def s7_muhur_dogrula(commit: str) -> Dict[str, Any]:
    if not commit or len(commit) < 7:
        raise S7Hata("kos: mühür commit kimliği gerekli (--muhur <commit>)")
    if os.path.exists(S7_KOS_KILIT):
        raise S7Hata(f"kos daha önce koştu ({S7_KOS_KILIT}); ikinci koşu yok")
    rel = os.path.relpath(S7_MUHUR, S7_REPO)
    try:
        icerik = subprocess.run(["git", "-C", S7_REPO, "show", f"{commit}:{rel}"], check=True, capture_output=True).stdout
    except subprocess.CalledProcessError as e:
        raise S7Hata(f"kos: mühür commit'te yok ({commit}:{rel}): {e.stderr.decode(errors='ignore')[:200]}")
    with open(S7_MUHUR, "rb") as f:
        yerel = f.read()
    if icerik != yerel:
        raise S7Hata("kos: commit'teki mühür yerel mühür dosyasıyla aynı değil")
    mu = json.loads(yerel.decode("utf-8"))
    for rel_y, sha in mu["dosya_sha256"].items():
        y = os.path.join(S7_IA_SCR, rel_y) if os.path.exists(os.path.join(S7_IA_SCR, rel_y)) else os.path.join(S7_REPO, rel_y)
        if not os.path.exists(y) or s7_sha(y) != sha:
            raise S7Hata(f"kos: mühürdeki dosya değişmiş ya da yok: {rel_y}")
    return mu


def s7_k11(R: Dict[str, Any]) -> Dict[str, Any]:
    """K11: iki hücre satır dosyalarından bağımsız kısa kodla (pandas) yeniden üretilir."""
    out: Dict[str, Any] = {}
    for ad in ("STOPSUZ", R["makul_stop"]):
        d = pd.read_parquet(s7_yol(f"islem_ABD_{ad}.parquet"))
        d = d[pd.to_datetime(d["giris_gunu"]) >= S7_SIN_BAS]
        v = R["tablo"][ad]["ABD_sinama"]
        out[ad] = {"n_dosya": int(len(d)), "n_rapor": v["n"], "ort_dosya": float(d["r"].mean()), "ort_rapor": v["ort"],
                   "esit": bool(len(d) == v["n"] and abs(d["r"].mean() - v["ort"]) < 1e-12)}
    i = pd.read_parquet(s7_yol("isaret_ABD.parquet"), columns=["isaret", "elenen_ZB"])
    d = pd.read_parquet(s7_yol("islem_ABD_STOPSUZ.parquet"), columns=["isaret", "giris_gunu", "r"])
    d = d[pd.to_datetime(d["giris_gunu"]) >= S7_SIN_BAS].merge(i, on="isaret", how="left")
    ey = float((d.loc[d["elenen_ZB"], "r"] <= S7_Y_ESIK).mean())
    rap = R["S2"].get("Z-B", {}).get("pazar", {}).get("ABD", {}).get("elenen_y")
    out["ZB_elenen_y_ABD"] = {"dosya": ey, "rapor": rap, "esit": bool(rap is not None and abs(ey - rap) < 1e-12)}
    out["hepsi_esit"] = all(v.get("esit") for v in out.values() if isinstance(v, dict))
    return out


def s7_cmd_kos(commit: str) -> Dict[str, Any]:
    s7_kapi(); s7_dosya_log("kos")
    mu = s7_muhur_dogrula(commit)
    with open(S7_KOS_KILIT, "w", encoding="utf-8") as f:
        f.write(f"kos {s7_simdi()} mühür {commit}\n")
    t0 = time.time()
    Mh = {"ABD": s7_pazar("ABD"), "AVR": s7_pazar("AVR")}
    isr = {pz: pd.read_parquet(s7_yol(f"isaret_{pz}.parquet")) for pz in Mh}
    for pz in Mh:
        if not (np.array_equal(isr[pz]["j"].to_numpy(), Mh[pz]["sj"]) and np.array_equal(isr[pz]["t"].to_numpy(), Mh[pz]["st"])):
            raise S7Hata(f"işaret tablosu pazarla hizalı değil ({pz})")
    with open(S7_MODEL, "rb") as f:
        MODp = pickle.load(f)

    def ana_al(pz: str, ad: str):
        if pz == "ABD" or os.path.exists(s7_yol(f"islem_{pz}_{ad}.parquet")):
            tab, es = s7_ana_dosya(pz, ad)
            return tab, es, {"kaynak": "dosya"}
        ana, es, say = s7_varyant(Mh[pz], ad)
        s7_islem_df(Mh[pz], ana).to_parquet(s7_yol(f"islem_{pz}_{ad}.parquet"), index=False)
        np.savez(s7_yol(f"es_{pz}_{ad}.npz"), **es)
        return ana, es, say

    def onem() -> Dict[str, float]:
        from sklearn.inspection import permutation_importance
        ana, _ = s7_ana_dosya("ABD", "STOPSUZ")
        V = s7_egitim_veri(Mh["ABD"], ana, isr["ABD"][S7_OZ].to_numpy(float))
        ii = np.flatnonzero(V["egit"])
        ii = np.sort(np.random.default_rng(S7_PI_TOHUM).choice(ii, min(50_000, len(ii)), replace=False))
        pi = permutation_importance(MODp["MOD"]["Z-B"], V["X"][ii], V["y"][ii], scoring="neg_log_loss",
                                    n_repeats=S7_PI_TEKRAR, random_state=S7_PI_TOHUM)
        o = np.argsort(-pi.importances_mean)[:10]
        return {S7_OZ[k]: float(pi.importances_mean[k]) for k in o}

    pl = s7_joku(s7_json("plasebo")); kal1 = s7_joku(s7_json("kalibrasyon"))
    kal = s7_joku(s7_json("kalibrasyon2"))  # karar: düzeltilmiş kalibrasyon (ön kayıt eki 4b8dc79)
    ctx = {"M": Mh, "isaret": isr, "muhur": mu, "ana_al": ana_al, "B": S7_B, "sira": S7_SIRA, "kg": S7_KG_TEKRAR,
           "plasebo": pl["S2"], "kalibrasyon": kal, "yaz": True, "onem": onem}
    R = s7_asama_kos(ctx)
    R.update({"zaman": s7_simdi(), "surum": S7_SURUM, "muhur_commit": commit, "plasebo": pl["S2"],
              "kalibrasyon": {"duzeltilmis_karar": {k: kal[k] for k in ("tekrar", "gom", "yakalanan", "tamam",
                                                                        "kural_i_kapsama", "tekrarlar")},
                              "ilk_kurgu_kusurlu": {k: kal1[k] for k in ("tekrar", "gom", "yakalanan", "tamam",
                                                                         "kural_i_kapsama")}},
              "sure_sn": round(time.time() - t0, 1)})
    R["K11"] = s7_k11(R)
    s7_json_yaz(R, S7_SONUC)
    s7_rapor_yaz(R, mu, S7_RAPOR)
    return R


# ------------------------------------------------------------------ KURU KOŞU (sentetik iki pazar; uçtan uca kod yolu)
def s7_kuru_kos() -> Dict[str, Any]:
    """YALNIZ sentetik veri: stop seçimi, özellik, model, eleme ve kos çekirdeği uçtan uca koşar (kod yolu testi)."""
    t0 = time.time()
    Mh = {"ABD": s7_sent_M_panel(s7_tik_panel(320, 3436, 20, 31), "ABD"),
          "AVR": s7_sent_M_panel(s7_tik_panel(320, 3436, 20, 32), "AVR")}
    st = s7_asama_stop(Mh["ABD"], sira=2, yaz=None)
    ana0, _, _ = s7_varyant(Mh["ABD"], "STOPSUZ")
    isr: Dict[str, pd.DataFrame] = {}; S: Dict[str, np.ndarray] = {}
    for pz, M in Mh.items():
        a0 = ana0 if pz == "ABD" else s7_varyant(M, "STOPSUZ")[0]
        isr[pz], S[pz] = s7_isaret_ozellik(M, s7_gecmis_tab(a0), dizi=True)
    X = isr["ABD"][S7_OZ].to_numpy(float)
    V = s7_egitim_veri(Mh["ABD"], ana0, X)
    E = s7_modelleri_egit(V, S["ABD"])
    MOD = E["MOD"]
    P_abd = s7_tahmin_hepsi(MOD, X, S["ABD"])
    yed = s7_yedekler(Mh["ABD"], isr["ABD"], P_abd)
    isr["ABD"] = s7_eleme_hepsi(Mh["ABD"], isr["ABD"], P_abd, yed)
    isr["AVR"] = s7_eleme_hepsi(Mh["AVR"], isr["AVR"], s7_tahmin_hepsi(MOD, isr["AVR"][S7_OZ].to_numpy(float), S["AVR"]), yed)
    basit = s7_en_iyi_basit(ana0, isr["ABD"], V["egit"])
    mu = {"makul_stop": st["makul_stop"], "F_yildiz": st["F_yildiz"], "Z_yildiz": st["Z_yildiz"], "FZ": st["FZ"],
          "basit": basit}
    onb: Dict[Tuple[str, str], Any] = {}

    def ana_al(pz, ad):
        if (pz, ad) not in onb:
            onb[(pz, ad)] = s7_varyant(Mh[pz], ad)
        return onb[(pz, ad)]

    ctx = {"M": Mh, "isaret": isr, "muhur": mu, "ana_al": ana_al, "B": 200, "sira": 2, "kg": 2, "s1pl_tekrar": 20,
           "plasebo": {"Z-B": {"kirli": False}, "Z-C": {"kirli": False}}, "kalibrasyon": {"yakalanan": 5}, "yaz": False}
    R = s7_asama_kos(ctx)
    R.update({"muhur_commit": "KURU", "zaman": s7_simdi(), "plasebo": {}, "kalibrasyon": {}})
    yol = s7_yol("kuru_kos_rapor.md")
    s7_rapor_yaz(R, mu, yol)
    s7_json_yaz(R, s7_yol("kuru_kos_sonuc.json"))
    ok = all(k in R for k in ("S1", "S2", "S3", "tablo")) and "etiket" in R["S1"] and \
        all("etiket" in R["S2"][m] for m in ("Z-B", "Z-A")) and os.path.getsize(yol) > 1000
    for pz in list(IA._IA_BELLEK):
        if "sent_tik" in pz:
            IA._IA_BELLEK.pop(pz, None)
    return {"gecti": bool(ok), "makul_stop": st["makul_stop"], "S1_etiket": R["S1"]["etiket"],
            "S2_etiket": {m: R["S2"][m].get("etiket") for m in S7_MODELLER}, "model": E["rapor"].get("Z-B"),
            "sure_sn": round(time.time() - t0, 1), "not": "sentetik rastgele yürüyüş; etiketler anlamsızdır (kod yolu)"}


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_s7(_once=_CK_ONCE_S7, _dosya="iz_ara7_stop.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_S7", {})
    atla = ("_CK_ONCE_S7", "_CK_KAYIT_S7", "_cakisma_kontrol_s7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "pickle", "hashlib", "logging", "argparse", "subprocess",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "IA", "B7", "M7", "_v", "_s", "_k", "_n", "_ana")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_s7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 — Bollinger kuralına makul stop + büyük zararı önceden tanıma")
    ap.add_argument("komut", choices=["veri", "test", "stop_egit", "ozellik", "egit", "plasebo", "kalibrasyon",
                                      "kalibrasyon2", "muhur",
                                      "kos"])
    ap.add_argument("--muhur", default=None, help="kos: mühür commit kimliği")
    a = ap.parse_args(argv)
    os.makedirs(S7_DIR, exist_ok=True)
    if a.komut == "kos":
        if not a.muhur:
            raise S7Hata("kos: --muhur <commit> zorunlu")
        s7_cmd_kos(a.muhur)
        print(f"kos bitti -> {S7_SONUC}, {S7_RAPOR}")
        return 0
    fn = {"veri": s7_cmd_veri, "test": s7_cmd_test, "stop_egit": s7_cmd_stop_egit, "ozellik": s7_cmd_ozellik,
          "egit": s7_cmd_egit, "plasebo": s7_cmd_plasebo, "kalibrasyon": s7_cmd_kalibrasyon,
          "kalibrasyon2": s7_cmd_kalibrasyon2, "muhur": s7_cmd_muhur}[a.komut]
    sonuc = fn()
    print(json.dumps(B7.b7_json(sonuc), ensure_ascii=False)[:8000])
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
