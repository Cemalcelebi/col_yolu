# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 7 EK — BÖLÜM B (UYUM): Bollinger salınım kuralının (C1 SIKI; (20; 2); stopsuz; Ç386) işlemlerinde
banda dokunup geri dönmeye en iyi uyan hisseyi ÖNCEDEN bulan ölçü (16 ölçü x 2 yön = 32 aday; EK 4 267b421) ve makine
(ağaç Y-B, LSTM Y-C, lojistik Y-A) — 10 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA7_AYAR_UYUM_IS_TANIMI_2026-12-10.md (05b2d8c; değişmez); uygulama ayrıntıları
IZ_ARA7_UYUM_KONTROL.md (U1-U21; koddan ve eğitimden önce yazıldı). Önek `u7_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py, iz_ara7_boll.py, iz_ara7_makine.py yalnız İÇE AKTARILIR (değişmez).

Komutlar (sıra bağlayıcı; U20):
  python -I iz_ara7_uyum.py veri          ABD birim tablosu + geçmiş havuzu; AVRUPA paneli, C1 işlemleri, eşler (getiri basılmaz)
  python -I iz_ara7_uyum.py olcu          16 ölçü x her ay sonu + beşte birler + işlemlere bağlama (getirisiz)
  python -I iz_ara7_uyum.py test          sentetik (16 ölçü, bağlama, model) + (20; 2) eşitliği + Ç387 eşitliği + kesme
  python -I iz_ara7_uyum.py kesif         28 adayın ABD keşif tablosu + M* seçimi + tür kontrolünün keşif sütunu
  python -I iz_ara7_uyum.py ozellik       48 özellik + LSTM dizisi (ABD + AVRUPA; getirisiz)
  python -I iz_ara7_uyum.py egit          Y-B ızgarası / Y-A / Y-C (ABD eğitim) + doğrulama log kaybı + permütasyon önemi
  python -I iz_ara7_uyum.py plasebo       karıştırma plasebosu (Y-B 20, Y-C 3); yalnız sayı
  python -I iz_ara7_uyum.py kalibrasyon   Y-B 5 tekrar, verim en düşük beşte birde gömülü etki; yalnız sayı
  python -I iz_ara7_uyum.py muhur         iz_ara7_uyum_muhur.json (AŞAMA 1 sonu)
  python -I iz_ara7_uyum.py kos --muhur <commit>   AŞAMA 2: ABD sınama + AVRUPA, TEK KEZ (kos_yapildi.txt)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t7u/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_U7 = {k: id(v) for k, v in globals().items()}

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

U7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if U7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, U7_KOD_DIZIN)
import iz_ara7_makine as M7  # noqa: E402  (özellik, LSTM mimarisi; değiştirilmez)
B7 = M7.B7                   # iz_ara7_boll (bant, temas, sinyal, işlem, eş, portföy; değiştirilmez)
IA = B7.IA                   # iz_ara_cetvel (değiştirilmez)

# ------------------------------------------------------------------ YOLLAR
U7_REPO = os.path.dirname(os.path.dirname(U7_KOD_DIZIN))
U7_IA_SCR = B7.B7_IA_SCR
U7_DIR = os.path.join(U7_IA_SCR, "t7u")
U7_AVR_DIR = os.path.join(U7_DIR, "avr")
U7_AVR_VERI = "/tmp/veri/V_AVR.pkl"
U7_KONTROL = os.path.join(U7_KOD_DIZIN, "IZ_ARA7_UYUM_KONTROL.md")
U7_MUHUR = os.path.join(U7_KOD_DIZIN, "iz_ara7_uyum_muhur.json")
U7_MUHUR_REL = "arastirma_cikti/iz_ara/iz_ara7_uyum_muhur.json"
U7_SONUC = os.path.join(U7_KOD_DIZIN, "iz_ara7_uyum_sonuc.json")
U7_KOD_DOSYA = os.path.join(U7_KOD_DIZIN, "iz_ara7_uyum.py")


def u7_yol(ad: str) -> str:
    return os.path.join(U7_DIR, ad)


U7_BIRIM = {"ABD": u7_yol("birim_abd.parquet"), "AVR": os.path.join(U7_AVR_DIR, "birim_avr.parquet")}
U7_HAVUZ = {"ABD": u7_yol("havuz_abd.parquet"), "AVR": os.path.join(U7_AVR_DIR, "havuz_avr.parquet")}
U7_OLCU_NPZ = {"ABD": u7_yol("olcu_abd.npz"), "AVR": os.path.join(U7_AVR_DIR, "olcu_avr.npz")}
U7_OLCU_ISLEM = {"ABD": u7_yol("olcu_islem_abd.parquet"), "AVR": os.path.join(U7_AVR_DIR, "olcu_islem_avr.parquet")}
U7_OZ_PQ = {"ABD": u7_yol("ozellik_abd.parquet"), "AVR": os.path.join(U7_AVR_DIR, "ozellik_avr.parquet")}
U7_DIZI = {"ABD": u7_yol("dizi_abd.npy"), "AVR": os.path.join(U7_AVR_DIR, "dizi_avr.npy")}
U7_AVR_HL = os.path.join(U7_AVR_DIR, "hl.npz")
U7_AVR_ISARET = os.path.join(U7_AVR_DIR, "isaret.npz")
U7_AVR_ES = os.path.join(U7_AVR_DIR, "es_birim.npz")
U7_VERI_JSON = u7_yol("veri.json")
U7_OLCU_JSON = u7_yol("olcu.json")
U7_TEST_JSON = u7_yol("test.json")
U7_KESIF_JSON = u7_yol("kesif.json")
U7_KESIF_PQ = u7_yol("kesif_tablo.parquet")
U7_TUR_KESIF_PQ = u7_yol("rastgele_gun_kesif.parquet")
U7_OZ_JSON = u7_yol("ozellik.json")
U7_EGIT_JSON = u7_yol("egit.json")
U7_PL_JSON = u7_yol("plasebo.json")
U7_KAL_JSON = u7_yol("kalibrasyon.json")
U7_MODEL = u7_yol("modeller.pkl")
U7_TEST_OZ = u7_yol("test_oz_tam.parquet")
U7_KOS_KILIT = u7_yol("kos_yapildi.txt")
U7_TAHMIN = u7_yol("tahmin.parquet")


def u7_kesme_oz(kes: str) -> str:
    return u7_yol(f"kesme_oz_{kes}.parquet")


# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
U7_SURUM = "iz_ara7_uyum 1.0 (2026-12-10; ön kayıt 05b2d8c)"
U7_ON_KAYIT = "05b2d8c"
U7_KESIF_BAS = pd.Timestamp("2014-01-02")
U7_KESIF_SON = pd.Timestamp("2019-12-31")
U7_EGIT_CIKIS = pd.Timestamp("2020-06-30")
U7_DOG_BAS = pd.Timestamp("2018-01-01")
U7_SIN_BAS = pd.Timestamp("2021-01-04")
U7_SIN_SON = pd.Timestamp("2026-05-29")
U7_AVR_SIN_BAS = pd.Timestamp("2017-01-02")
U7_PENCERE = 250
U7_PENCERE_MIN = 200
U7_GECMIS = 500
U7_DONUS_UFUK = 20
U7_OLAY_ARA = 5
U7_UYDU_SURE = 40
U7_M1_MIN = 3
U7_M3_MIN = 4
U7_M8_MIN = 4
U7_CIFT_MIN = 100
U7_EGIM_GERI = 120
U7_OLCULER = ["gk_pay", "gk_ort", "donus_pay", "oto1", "vr5", "ar1", "sal_say", "sal_dk", "verim", "sicrama",
              "bosluk", "egim200", "oyn", "piyasa_kor", "tasma_derinlik", "tasma_gun"]   # M15, M16: EK 4 (267b421)
U7_NO = len(U7_OLCULER)
U7_SAYGI_PENCERE = 500
U7_SAYGI_ARA = 5
U7_SAYGI_MIN = 4
U7_YONLER = ("yuksek", "dusuk")
U7_OZ_OLCU = ["u_" + a for a in U7_OLCULER]   # özellik tablosunda ölçü sütunları (Ç387'nin 'sal_dk'sı ayrı özellik)
U7_OZ = U7_OZ_OLCU + list(M7.M7_OZ)
U7_KESIF_YILLAR = (2014, 2015, 2016, 2017, 2018, 2019)
U7_SECIM_YIL_MIN = 5
U7_SECIM_N_MIN = 3000
U7_TOHUM = 20261220
U7_TUR_TOHUM = 20261230
U7_PL_TOHUM = 20261231
U7_KAL_TOHUM = 20261240
U7_PI_TOHUM = 20261250
U7_BOOT_TOHUM = 20261260
U7_KES_TOHUM = 20261270
U7_P2_TOHUM = 20261280
U7_IZGARA = [(3, 200), (3, 400), (5, 200), (5, 400)]
U7_HGB_LR = 0.05
U7_HGB_YAPRAK = 200
U7_LOJ_C = 1.0
U7_LSTM_BIRIM = 32
U7_LSTM_TUR = 8
U7_LSTM_SABIR = 2
U7_LSTM_YIGIN = 512
U7_LSTM_LR = 1e-3
U7_LSTM_TOHUMLAR = (U7_TOHUM, U7_TOHUM + 1, U7_TOHUM + 2)
U7_LSTM_DAKIKA = 45.0
U7_DIZI_UZUN = 250
U7_DIZI_KISA = 120
U7_KANAL = ("R1", "KON", "BW", "VR")
U7_YUZDELIK = 80.0
U7_ESIK_PENCERE = 250
U7_ESIK_MIN = 200
U7_B = 10_000
U7_B_PL = 1_000
U7_B_ALT = 2_000
U7_PL_TEKRAR = {"Y-B": 20, "Y-C": 3}
U7_PL_PAY = 0.10
U7_KAL_TEKRAR = 5
U7_KAL_GOM = 0.015
U7_KAL_UYDU = 0.15
U7_KAL_GEREK = 4
U7_KAL_KAPSAMA = 0.10
U7_D_TUTMADI_UST = 0.010
U7_PAZAR_MIN = 30
U7_PI_TEKRAR = 5
U7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
U7_KES_N = 500
U7_MALIYET = B7.B7_MALIYET
U7_SIRALAMA = B7.B7_SIRALAMA
U7_MODELLER = ("Y-B", "Y-C", "Y-A")

u7_log = logging.getLogger("iz_ara7_uyum")
if not u7_log.handlers:
    _u7_h = logging.StreamHandler(sys.stderr)
    _u7_h.setFormatter(logging.Formatter("%(asctime)s u7 %(levelname)s %(message)s", "%H:%M:%S"))
    u7_log.addHandler(_u7_h)
    u7_log.setLevel(logging.INFO)


class U7Hata(RuntimeError):
    """Uyum ölçümü hatası (veri / sıra / kapı / mühür)."""


# ------------------------------------------------------------------ YARDIMCI
def u7_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if U7_REPO not in sys.path:
        sys.path.insert(0, U7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(U7_KONTROL)


def u7_dosya_log(ad: str) -> None:
    os.makedirs(U7_DIR, exist_ok=True)
    for h in list(u7_log.handlers):
        if isinstance(h, logging.FileHandler):
            u7_log.removeHandler(h)
    fh = logging.FileHandler(u7_yol(f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s u7 %(levelname)s %(message)s", "%H:%M:%S"))
    u7_log.addHandler(fh)


def u7_json_yaz(obj: Any, yol: str) -> str:
    return B7.b7_json_yaz(obj, yol)


def u7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def u7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def u7_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 22), b""):
            h.update(blok)
    return h.hexdigest()


def u7_sira_kontrol(gerek: List[Tuple[str, str]]) -> None:
    for yol, ad in gerek:
        if not os.path.exists(yol):
            raise U7Hata(f"önce `{ad}` ({yol} yok)")
        if yol.endswith(".json"):
            j = u7_joku(yol)
            if "gecti" in j and not j["gecti"]:
                raise U7Hata(f"`{ad}` geçmemiş")


def u7_bellek_bekle(gb: float = 5.0, en_cok_sn: int = 3600) -> None:
    """Ağır adımdan önce: boş bellek gb'den azsa bekler (aynı makinede başka işler var)."""
    t0 = time.time()
    while True:
        try:
            with open("/proc/meminfo") as f:
                mi = {l.split(":")[0]: int(l.split()[1]) for l in f}
            bos = mi.get("MemAvailable", 0) / 1024 / 1024
        except Exception:
            return
        if bos >= gb or time.time() - t0 > en_cok_sn:
            if bos < gb:
                u7_log.warning("boş bellek %.1f GB (< %.1f) ama bekleme süresi doldu", bos, gb)
            return
        u7_log.info("boş bellek %.1f GB < %.1f GB; bekleniyor", bos, gb)
        time.sleep(30)


# ------------------------------------------------------------------ PANEL / TAKVİM
def u7_abd_panel():
    P, K = B7.b7_panel()
    Hf, Lf = B7.b7_hl_yukle(P)
    return P, K, Hf, Lf


def u7_avr_panel():
    """AVRUPA paneli (ad 'panel_avr_u'); AC = Close (temettü düzeltmesiz) -> Hf = High, Lf = Low (çarpan 1)."""
    with open(U7_AVR_VERI, "rb") as f:
        veri = pickle.load(f)
    if not isinstance(veri, dict) or not veri:
        raise U7Hata("V_AVR.pkl beklenen yapıda değil")
    P = IA.ia_panel_kur(veri, ad="panel_avr_u")
    K = IA.ia_kova(P, B7.B7_DV_ESIK)
    tarih = P["tarih"]
    T, N = len(tarih), len(P["sem"])
    Hf = np.full((T, N), np.nan); Lf = np.full((T, N), np.nan)
    for j, s in enumerate(P["sem"]):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        with np.errstate(invalid="ignore", divide="ignore"):
            if "Adj Close" in df.columns:
                fc = df["Adj Close"].to_numpy(float) / df["Close"].to_numpy(float)
            else:
                fc = 1.0
            Hf[:, j] = df["High"].to_numpy(float) * fc
            Lf[:, j] = df["Low"].to_numpy(float) * fc
    del veri
    gc.collect()
    return P, K, Hf, Lf


def u7_panel(pazar: str):
    return u7_abd_panel() if pazar == "ABD" else u7_avr_panel()


def u7_ay_sonlari(tarih: pd.DatetimeIndex) -> np.ndarray:
    """Her takvim ayının son panel satırı (U3)."""
    t = pd.DatetimeIndex(tarih)
    per = (t.year * 12 + t.month).to_numpy()
    son = np.flatnonzero(np.r_[per[1:] != per[:-1], True])
    return son.astype(np.int64)


def u7_D_bagla(Ds: np.ndarray, t: np.ndarray) -> np.ndarray:
    """İşlemin karar günü indeksi: sinyal satırından ÖNCEKİ son ay sonu (t'nin kendi ayının sonu değil; U3)."""
    return np.searchsorted(Ds, np.asarray(t, np.int64), side="left") - 1


# ------------------------------------------------------------------ BİRİM / HAVUZ
def u7_bolme_ekle(d: pd.DataFrame, pazar: str) -> pd.DataFrame:
    gi = pd.to_datetime(d["giris_gunu"]); ci = pd.to_datetime(d["cikis_gunu"])
    n = len(d)
    if pazar == "ABD":
        kesif = ((gi >= U7_KESIF_BAS) & (gi <= U7_KESIF_SON)).to_numpy()
        egit = kesif & (ci <= U7_EGIT_CIKIS).to_numpy()
        dog = egit & (gi >= U7_DOG_BAS).to_numpy()
        sin = ((gi >= U7_SIN_BAS) & (gi <= U7_SIN_SON)).to_numpy()
    else:
        kesif = np.zeros(n, bool); egit = np.zeros(n, bool); dog = np.zeros(n, bool)
        sin = ((gi >= U7_AVR_SIN_BAS) & (gi <= U7_SIN_SON)).to_numpy()
    d = d.copy()
    d["kesif"] = kesif; d["egitim"] = egit; d["dog"] = dog; d["ic"] = egit & ~dog; d["sinama"] = sin
    d["pazar"] = pazar
    return d


def u7_uydu(d: pd.DataFrame) -> np.ndarray:
    return ((~d["acik"].to_numpy(bool)) & (d["r"].to_numpy(float) > 0)
            & ((d["x"].to_numpy(np.int64) - d["g"].to_numpy(np.int64)) <= U7_UYDU_SURE))


def u7_havuz_kur(P, tab: pd.DataFrame) -> pd.DataFrame:
    """U6: durum makinesinin işlemleri -> çıkışı geçerli, x3'süz, sonlu r (j, t, g, x, r, sure, acik)."""
    t = tab[~tab["cikis_gecersiz"].to_numpy(bool)].reset_index(drop=True)
    if "x3" not in t.columns:
        t["x3"] = B7.b7_x3(P, t)
    t = t[~t["x3"].to_numpy(bool)].reset_index(drop=True)
    r = B7.b7_islem_r(P, t)
    h = pd.DataFrame({"j": t["j"].to_numpy(np.int64), "t": t["t"].to_numpy(np.int64), "g": t["g"].to_numpy(np.int64),
                      "x": t["x"].to_numpy(np.int64), "r": r, "sure": (t["x"] - t["g"]).to_numpy(np.int64),
                      "acik": t["acik"].to_numpy(bool)})
    return h[np.isfinite(h["r"].to_numpy())].reset_index(drop=True)


def u7_birim_abd(P=None, K=None, denetle: bool = False) -> pd.DataFrame:
    d = pd.read_parquet(B7.b7_islem_pq("C1"))
    gerek = ["sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu", "r", "sure", "acik", "x3", "fark", "es_ort", "j", "t",
             "g", "x"]
    eks = [c for c in gerek if c not in d.columns]
    if eks:
        raise U7Hata(f"islem_C1.parquet'te sütun yok: {eks}")
    if d["x3"].any() or (~np.isfinite(d["fark"].to_numpy())).any():
        raise U7Hata("islem_C1.parquet ana tablo değil (x3 / eşsiz satır)")
    d = d.reset_index(drop=True)
    if denetle:
        tab, es = B7.b7_es_hazir("C1", P, K)
        r = B7.b7_islem_r(P, tab)
        am = B7.b7_ana_maske(tab, es) & np.isfinite(r)
        ta = tab[am].reset_index(drop=True)
        if len(ta) != len(d) or not (np.array_equal(ta["j"].to_numpy(), d["j"].to_numpy())
                                     and np.array_equal(ta["t"].to_numpy(), d["t"].to_numpy())):
            raise U7Hata("islem_C1 eş yapısıyla hizalı değil")
    d["i"] = np.arange(len(d))
    d["uydu"] = u7_uydu(d)
    return u7_bolme_ekle(d, "ABD")


def u7_es_abd(P, K) -> Dict[str, np.ndarray]:
    """ABD birim tablosuna hizalı eş yapısı (b7_es_alt)."""
    tab, es = B7.b7_es_hazir("C1", P, K)
    r = B7.b7_islem_r(P, tab)
    am = B7.b7_ana_maske(tab, es) & np.isfinite(r)
    return B7.b7_es_alt(es, am)


def u7_es_avr() -> Dict[str, np.ndarray]:
    z = np.load(U7_AVR_ES)
    return {k: z[k] for k in z.files}


def u7_isaret(pazar: str) -> Dict[str, np.ndarray]:
    z = np.load(B7.b7_isaret_npz("C1") if pazar == "ABD" else U7_AVR_ISARET)
    return {k: z[k] for k in ("alt", "ust", "sig")}


def u7_birim(pazar: str) -> pd.DataFrame:
    if not os.path.exists(U7_BIRIM[pazar]):
        raise U7Hata("önce `veri`")
    return pd.read_parquet(U7_BIRIM[pazar])


# ------------------------------------------------------------------ 14 ÖLÇÜ (U4 - U5)
def u7_piyasa_getiri(P, K) -> np.ndarray:
    """L evreni eşit ağırlıklı günlük getiri (Ç387 p_ret20 serisi)."""
    ACf, gec, ev = P["ACf"], P["gec"], K["ev"]
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    T = ACf.shape[0]
    mret = np.full(T, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        for d in range(1, T):
            r1 = ACf[d] / ACf[d - 1] - 1.0
            m = ev[d] & gec[d] & gec[d - 1] & ((cs[d] - cs[d - 1]) == 0) & np.isfinite(r1)
            if m.any():
                mret[d] = r1[m].mean()
    return mret


def u7_salinim_listesi(a: np.ndarray, u: np.ndarray, w0: int, w1: int) -> List[Tuple[int, int]]:
    """[w0, w1] satırlarında ALT -> ilk ÜST salınımları (aynı satırda önce ÜST denetlenir; U5 M7)."""
    a = a[np.searchsorted(a, w0, "left"):np.searchsorted(a, w1, "right")]
    u = u[np.searchsorted(u, w0, "left"):np.searchsorted(u, w1, "right")]
    out: List[Tuple[int, int]] = []
    i = j = 0
    st = -1
    na, nu = len(a), len(u)
    while i < na or j < nu:
        if j < nu and (i >= na or u[j] <= a[i]):
            if st >= 0:
                out.append((st, int(u[j]))); st = -1
            j += 1
        else:
            if st < 0:
                st = int(a[i])
            i += 1
    return out


def _u7_satir_kor(x: np.ndarray, y: np.ndarray, en_az: int) -> np.ndarray:
    m = np.isfinite(x) & np.isfinite(y)
    n = m.sum(1).astype(float)
    xs = np.where(m, x, 0.0); ys = np.where(m, y, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mx = xs.sum(1) / n; my = ys.sum(1) / n
        dx = np.where(m, x - mx[:, None], 0.0); dy = np.where(m, y - my[:, None], 0.0)
        r = (dx * dy).sum(1) / np.sqrt((dx * dx).sum(1) * (dy * dy).sum(1))
    return np.where(n >= en_az, r, np.nan)


def _u7_satir_egim(yv: np.ndarray, xv: np.ndarray, en_az: int) -> np.ndarray:
    """yv = a + b xv EKK eğimi (satır başına)."""
    m = np.isfinite(xv) & np.isfinite(yv)
    n = m.sum(1).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mx = np.where(m, xv, 0.0).sum(1) / n; my = np.where(m, yv, 0.0).sum(1) / n
        dx = np.where(m, xv - mx[:, None], 0.0); dy = np.where(m, yv - my[:, None], 0.0)
        b = (dx * dy).sum(1) / (dx * dx).sum(1)
    return np.where(n >= en_az, b, np.nan)


def _u7_satir_var(X: np.ndarray) -> np.ndarray:
    m = np.isfinite(X)
    n = m.sum(1).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = np.where(m, X, 0.0).sum(1) / n
        v = (np.where(m, X - mu[:, None], 0.0) ** 2).sum(1) / (n - 1)
    return np.where(n >= 2, v, np.nan)


def u7_saygi_olaylar(alt_c: np.ndarray, tas_c: np.ndarray, kalt_c: np.ndarray) -> Tuple[np.ndarray, ...]:
    """Geçerli satırlarda (sıkıştırılmış) ALT TEMAS OLAYLARI: iki temas arasında en çok 4 temassız gün -> aynı olay.
    Dönüş: başlangıç, son temas, en derin taşma, kapanışı ALT altında gün sayısı (olay aralığı başlangıç..son)."""
    a = np.flatnonzero(alt_c)
    if len(a) == 0:
        z = np.zeros(0, np.int64)
        return z, z, np.zeros(0), np.zeros(0)
    yeni = np.r_[True, np.diff(a) > U7_SAYGI_ARA]
    bas = a[yeni]; son = a[np.r_[yeni[1:], True]]
    derin = np.array([np.nanmax(tas_c[b:e + 1]) for b, e in zip(bas, son)])
    alt_gun = np.array([float(np.sum(kalt_c[b:e + 1])) for b, e in zip(bas, son)])
    return bas, son, derin, alt_gun


def u7_saygi(gec_j, alt_j, tas_j, kalt_j, Ds) -> np.ndarray:
    """M15 tasma_derinlik, M16 tasma_gun (EK 4): pencere D'ye kadar son 500 geçerli gün; yalnız D'den önce BİTMİŞ
    olaylar (son temas <= D - 5 geçerli gün); olay penceredeyse (başlangıcı pencere içinde) sayılır; en az 4 olay."""
    out = np.full((len(Ds), 2), np.nan)
    v = np.flatnonzero(gec_j)
    if len(v) == 0:
        return out
    bas, son, derin, alt_gun = u7_saygi_olaylar(alt_j[v], tas_j[v], kalt_j[v])
    if len(bas) < U7_SAYGI_MIN:
        return out
    kd = np.searchsorted(v, np.asarray(Ds, np.int64), "right") - 1
    for q in range(len(Ds)):
        k = int(kd[q])
        if k < 0:
            continue
        m = (son <= k - U7_SAYGI_ARA) & (bas >= k - (U7_SAYGI_PENCERE - 1))
        if m.sum() >= U7_SAYGI_MIN:
            out[q, 0] = float(np.median(derin[m])); out[q, 1] = float(np.mean(alt_gun[m]))
    return out


def u7_olcu_hisse(gec_j, C_j, O_j, Z_j, R1_j, mret, alt_j, ust_j, px, pr, SMA_j, oyn_j, Ds,
                  tas_j=None, kalt_j=None) -> np.ndarray:
    """Tek hisse, bütün karar günleri: (nD, 16) ölçü matrisi (sıra U7_OLCULER). Yalnız satır <= D verisi.
    tas_j: taşma (ALT - Lf) / (ORTA - ALT); kalt_j: kapanış < ALT (M15, M16; EK 4)."""
    Ds = np.asarray(Ds, np.int64)
    nD = len(Ds)
    out = np.full((nD, U7_NO), np.nan)
    if nD == 0:
        return out
    if tas_j is not None:
        out[:, 14:16] = u7_saygi(gec_j, alt_j, tas_j, kalt_j, Ds)
    # M1, M2: D - 500 < x <= D kapanmış işlemler (px artan, kapanmış)
    if len(px):
        hi = np.searchsorted(px, Ds, "right"); lo = np.searchsorted(px, Ds - U7_GECMIS, "right")
        cnt = hi - lo
        cw = np.r_[0, np.cumsum(pr > 0)]; cr = np.r_[0.0, np.cumsum(pr)]
        ok = cnt >= U7_M1_MIN
        with np.errstate(invalid="ignore", divide="ignore"):
            out[ok, 0] = (cw[hi] - cw[lo])[ok] / cnt[ok]
            out[ok, 1] = (cr[hi] - cr[lo])[ok] / cnt[ok]
    a = np.flatnonzero(alt_j).astype(np.int64)
    u = np.flatnonzero(ust_j).astype(np.int64)
    # M3: olay başlangıcı s (s-5 .. s-1'de ALT yok), D-499 <= s <= D-20; s+1 .. s+20'de ÜST
    if len(a):
        once = np.r_[np.int64(-10 ** 9), a[:-1]]
        bas = a[(a - once) > U7_OLAY_ARA]
        k = np.searchsorted(u, bas, "right")
        kk = np.minimum(k, max(len(u) - 1, 0))
        bas_ok = (k < len(u)) & (u[kk] <= bas + U7_DONUS_UFUK) if len(u) else np.zeros(len(bas), bool)
        hi = np.searchsorted(bas, Ds - U7_DONUS_UFUK, "right"); lo = np.searchsorted(bas, Ds - (U7_GECMIS - 1), "left")
        cnt = hi - lo
        cb = np.r_[0, np.cumsum(bas_ok)]
        ok = cnt >= U7_M3_MIN
        with np.errstate(invalid="ignore", divide="ignore"):
            out[ok, 2] = (cb[hi] - cb[lo])[ok] / cnt[ok]
    # M8: D-499 .. D salınım süreleri
    for q in range(nD):
        D = int(Ds[q])
        sl = u7_salinim_listesi(a, u, D - (U7_GECMIS - 1), D)
        if len(sl) >= U7_M8_MIN:
            s = np.array([e - b for b, e in sl], float)
            out[q, 7] = s.std() / s.mean() if s.mean() > 0 else np.nan
    # M12, M13
    ok12 = Ds - U7_EGIM_GERI >= 0
    with np.errstate(invalid="ignore", divide="ignore"):
        out[ok12, 11] = np.abs(SMA_j[Ds[ok12]] / SMA_j[Ds[ok12] - U7_EGIM_GERI] - 1.0)
    out[:, 12] = oyn_j[Ds]
    # pencere ölçüleri
    v = np.flatnonzero(gec_j)
    if len(v) < U7_PENCERE_MIN:
        return out
    kD = np.searchsorted(v, Ds, "right")
    n = np.minimum(kD, U7_PENCERE)
    okp = kD >= U7_PENCERE_MIN
    if not okp.any():
        return out
    C = C_j[v]; O = O_j[v]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full(len(v), np.nan); lr[1:] = np.log(C[1:] / C[:-1])
        on = np.full(len(v), np.nan); on[1:] = np.log(O[1:] / C[:-1])
    z = Z_j[v]; rs = R1_j[v]; rm = mret[v]
    rows = np.flatnonzero(okp)
    Kc = kD[rows][:, None]; nc = n[rows][:, None]
    I = Kc - U7_PENCERE + np.arange(U7_PENCERE)[None, :]
    pen = I >= (Kc - nc)
    get = I > (Kc - nc)
    Ic = np.clip(I, 0, None)
    LR = np.where(get, lr[Ic], np.nan)
    ON = np.where(get, on[Ic], np.nan)
    ZW = np.where(pen, z[Ic], np.nan)
    RS = np.where(get, rs[Ic], np.nan)
    RM = np.where(get, rm[Ic], np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        # M4
        out[rows, 3] = _u7_satir_kor(LR[:, 1:], LR[:, :-1], 3)
        # M5
        f = np.isfinite(LR)
        cs = np.cumsum(np.where(f, LR, 0.0), axis=1); cc = np.cumsum(f, axis=1)
        S5 = np.full(LR.shape, np.nan)
        S5[:, 4:] = cs[:, 4:] - np.c_[np.zeros(len(rows)), cs[:, :-5]]
        c5 = np.full(LR.shape, 0); c5[:, 4:] = cc[:, 4:] - np.c_[np.zeros(len(rows), dtype=cc.dtype), cc[:, :-5]]
        S5 = np.where(c5 == 5, S5, np.nan)
        vl = _u7_satir_var(LR)
        out[rows, 4] = _u7_satir_var(S5) / (5.0 * vl)
        # M6
        out[rows, 5] = _u7_satir_egim(ZW[:, 1:], ZW[:, :-1], U7_CIFT_MIN)
        # M9, M10, M11
        top = np.nansum(LR, axis=1); mut = np.nansum(np.abs(LR), axis=1)
        out[rows, 8] = np.abs(top) / mut
        L2 = np.where(f, LR * LR, -np.inf)
        L2s = -np.sort(-L2, axis=1)
        t5 = np.where(np.isfinite(L2s[:, :5]), L2s[:, :5], 0.0).sum(1)
        out[rows, 9] = t5 / np.where(f, LR * LR, 0.0).sum(1)
        out[rows, 10] = _u7_satir_var(ON) / vl
        # M14
        out[rows, 13] = _u7_satir_kor(RS, RM, U7_CIFT_MIN)
    # M7: pencere ilk satırı .. D
    for q, rr in zip(rows, range(len(rows))):
        w0 = int(v[kD[q] - n[q]])
        out[q, 6] = len(u7_salinim_listesi(a, u, w0, int(Ds[q])))
    return out


def u7_olcu_hesap(P, K, Hf, Lf, havuz: pd.DataFrame, Ds: np.ndarray) -> Dict[str, np.ndarray]:
    """Panel: her ölçü için (nD, N) matris."""
    t0 = time.time()
    ACf, AO, gec = P["ACf"], P["AO"], P["gec"]
    T, N = ACf.shape
    ALT, UST = B7.b7_bant(ACf, gec)
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, "C1")
    with np.errstate(invalid="ignore", divide="ignore"):
        HW = (UST - ALT) / 2.0
        Z = np.where(HW > 0, (ACf - (UST + ALT) / 2.0) / np.where(HW > 0, HW, 1.0), np.nan)
        TAS = np.where(HW > 0, (ALT - Lf) / np.where(HW > 0, HW, 1.0), np.nan)   # M15 taşma (yarı genişlik birimi)
        KALT = gec & (ACf < ALT)                                                # M16 kapanış ALT altında
    del ALT, UST, HW
    SMA = pd.DataFrame(ACf).rolling(200, min_periods=200).mean().to_numpy()
    mret = u7_piyasa_getiri(P, K)
    R1 = np.full((T, N), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        R1[1:] = np.where(gec[1:] & gec[:-1], ACf[1:] / ACf[:-1] - 1.0, np.nan)
    oyn = P["oyn60"]
    h = havuz[~havuz["acik"].to_numpy(bool)]
    grp = {int(j): (d["x"].to_numpy(np.int64), d["r"].to_numpy(float))
           for j, d in h.sort_values(["j", "x"], kind="stable").groupby("j")}
    bos = (np.zeros(0, np.int64), np.zeros(0))
    O = np.full((U7_NO, len(Ds), N), np.nan)
    TAST = np.ascontiguousarray(TAS.T); del TAS
    KALTT = np.ascontiguousarray(KALT.T); del KALT
    ACfT = np.ascontiguousarray(ACf.T); AOT = np.ascontiguousarray(AO.T); gT = np.ascontiguousarray(gec.T)
    ZT = np.ascontiguousarray(Z.T); del Z
    R1T = np.ascontiguousarray(R1.T); del R1
    SMAT = np.ascontiguousarray(SMA.T); del SMA
    oT = np.ascontiguousarray(oyn.T)
    aT = np.ascontiguousarray(alt.T); uT = np.ascontiguousarray(ust.T); del alt, ust
    for j in range(N):
        px, pr = grp.get(j, bos)
        O[:, :, j] = u7_olcu_hisse(gT[j], ACfT[j], AOT[j], ZT[j], R1T[j], mret, aT[j], uT[j], px, pr, SMAT[j], oT[j],
                                   Ds, TAST[j], KALTT[j]).T
    u7_log.info("ölçüler %d hisse x %d karar günü: %.0f sn", N, len(Ds), time.time() - t0)
    return {ad: O[k] for k, ad in enumerate(U7_OLCULER)}


def u7_beste(Od: Dict[str, np.ndarray], ev: np.ndarray, Ds: np.ndarray) -> Dict[str, np.ndarray]:
    evD = ev[Ds]
    return {ad: IA._kesit_dilim(X, evD & np.isfinite(X), 5) for ad, X in Od.items()}


def u7_olcu_bagla(d: pd.DataFrame, Ds: np.ndarray, Od: Dict[str, np.ndarray], Qd: Dict[str, np.ndarray]
                  ) -> pd.DataFrame:
    tt = d["t"].to_numpy(np.int64); jj = d["j"].to_numpy(np.int64)
    k = u7_D_bagla(Ds, tt)
    ok = k >= 0
    kk = np.maximum(k, 0)
    out = {"i": d["i"].to_numpy(), "D": np.where(ok, Ds[kk], -1)}
    for ad in U7_OLCULER:
        out[ad] = np.where(ok, Od[ad][kk, jj], np.nan)
    for ad in U7_OLCULER:
        out["q_" + ad] = np.where(ok, Qd[ad][kk, jj], -1).astype(np.int8)
    return pd.DataFrame(out)


def u7_olcu_yukle(pazar: str):
    z = np.load(U7_OLCU_NPZ[pazar])
    Ds = z["Ds"]
    Od = {ad: z["O_" + ad] for ad in U7_OLCULER}
    Qd = {ad: z["Q_" + ad] for ad in U7_OLCULER}
    return Ds, Od, Qd


# ------------------------------------------------------------------ ÖZELLİKLER (U11 - U12)
def u7_oz34(P, K, Hf, Lf, hedef: pd.DataFrame, gecmis: pd.DataFrame) -> pd.DataFrame:
    """Ç387'nin 34 özelliği (m7_ozellik_hesap aynen; geçmiş havuzu parametre)."""
    D, _ = M7.m7_ozellik_hesap(P, K, Hf, Lf, hedef[["j", "t"]].reset_index(drop=True),
                               gecmis[["j", "t", "x", "r", "sure", "acik"]], dizi=False)
    return D


def u7_ozellik_tablo(P, K, Hf, Lf, d: pd.DataFrame, havuz: pd.DataFrame, oi: pd.DataFrame) -> pd.DataFrame:
    if not np.array_equal(oi["i"].to_numpy(), d["i"].to_numpy()):
        raise U7Hata("ölçü tablosu birimle hizalı değil")
    D34 = u7_oz34(P, K, Hf, Lf, d, havuz)
    Xo = oi[U7_OLCULER].reset_index(drop=True)
    Xo.columns = U7_OZ_OLCU
    X = pd.concat([Xo, D34.reset_index(drop=True)], axis=1)
    if len(X.columns) != len(set(X.columns)) or len(U7_OZ) != 50:
        raise U7Hata("özellik adları tekil değil / 50 değil")
    return X[U7_OZ]


def u7_dizi(P, K, Hf, Lf, hedef: pd.DataFrame, L: int = U7_DIZI_UZUN, yol: Optional[str] = None) -> np.ndarray:
    """(n, L, 4) float32: t-L+1 .. t satırları; kanallar Ç387 m7_matrisler R1, KON, BW, VR (U12)."""
    M = M7.m7_matrisler(P, K, Hf, Lf)
    Mk = {ad: M[ad] for ad in U7_KANAL}
    del M
    gc.collect()
    tt = hedef["t"].to_numpy(np.int64); jj = hedef["j"].to_numpy(np.int64)
    n = len(tt)
    if yol is not None:
        S = np.lib.format.open_memmap(yol, mode="w+", dtype=np.float32, shape=(n, L, 4))
    else:
        S = np.empty((n, L, 4), np.float32)
    for a, b in M7.m7_parca(n, 10_000):
        for c, ad in enumerate(U7_KANAL):
            S[a:b, :, c] = M7.m7_pencere(Mk[ad], tt[a:b], jj[a:b], L).astype(np.float32)
    if yol is not None:
        S.flush()
    del Mk
    gc.collect()
    return S


# ------------------------------------------------------------------ MODELLER (U13)
def u7_hgb(derinlik: int, tur: int, tohum: int = U7_TOHUM):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_depth=derinlik, max_iter=tur, learning_rate=U7_HGB_LR,
                                          min_samples_leaf=U7_HGB_YAPRAK, early_stopping=False, random_state=tohum)


class U7Loj:
    """Y-A: ABD eğitim ortancasıyla doldurma + eğitim ortalama / sapmasıyla ölçek + lojistik regresyon (C = 1)."""

    def fit(self, X: np.ndarray, y: np.ndarray):
        from sklearn.linear_model import LogisticRegression
        self.st = M7.m7_hazirla_AB(X, X)
        self.m = LogisticRegression(C=U7_LOJ_C, max_iter=2000).fit(M7.m7_donustur(X, self.st), y.astype(int))
        return self

    def predict_proba1(self, X: np.ndarray) -> np.ndarray:
        return self.m.predict_proba(M7.m7_donustur(X, self.st))[:, 1]


def u7_p1(m, X: np.ndarray) -> np.ndarray:
    if isinstance(m, U7Loj):
        return m.predict_proba1(X)
    return m.predict_proba(X)[:, 1]


def u7_logkayip(y: np.ndarray, p: np.ndarray) -> float:
    from sklearn.metrics import log_loss
    return float(log_loss(y.astype(int), np.clip(p, 1e-7, 1 - 1e-7), labels=[0, 1]))


def u7_torch():
    try:
        import torch
        torch.set_num_threads(2)
        return torch
    except Exception as e:  # kurulamadı
        u7_log.warning("torch yok: %s", e)
        return None


class U7SureAsimi(U7Hata):
    pass


class U7LSTM:
    """Y-C: m7_lstm_ag mimarisi (LSTM 4 -> 32 + 48 sabit özellik -> 32 ReLU -> 1 logit), BCE; 3 tohum."""

    def __init__(self, L: int):
        self.L = int(L)
        self.ep: Dict[int, int] = {}
        self.durumlar: List[Dict[str, np.ndarray]] = []
        self.nf = None

    def olcek(self, S: np.ndarray, X: np.ndarray):
        self.st = M7.m7_hazirla_AB(X, X)
        Sf = np.asarray(S[:, -self.L:, :], np.float64).reshape(-1, S.shape[2])
        fin = np.isfinite(Sf)
        mu = np.array([Sf[fin[:, c], c].mean() for c in range(S.shape[2])])
        sd = np.array([Sf[fin[:, c], c].std() for c in range(S.shape[2])])
        self.smu = mu; self.ssd = np.where(sd > 0, sd, 1.0)
        self.nf = X.shape[1]

    def tensor(self, torch, S, X):
        Ss = (np.asarray(S[:, -self.L:, :], np.float64) - self.smu) / self.ssd
        Ss = np.where(np.isfinite(Ss), Ss, 0.0).astype(np.float32)
        Xs = M7.m7_donustur(X, self.st).astype(np.float32)
        return torch.from_numpy(Ss), torch.from_numpy(Xs)

    @staticmethod
    def _tur(torch, ag, opt, S_t, X_t, y_t, rng):
        ag.train()
        n = len(y_t)
        o = torch.from_numpy(rng.permutation(n))
        for a in range(0, n, U7_LSTM_YIGIN):
            b = o[a:a + U7_LSTM_YIGIN]
            opt.zero_grad()
            k = torch.nn.functional.binary_cross_entropy_with_logits(ag(S_t[b], X_t[b]), y_t[b])
            k.backward()
            opt.step()

    @staticmethod
    def _olasilik(torch, ag, S_t, X_t) -> np.ndarray:
        ag.eval()
        out = []
        with torch.no_grad():
            for a in range(0, len(X_t), 8192):
                out.append(torch.sigmoid(ag(S_t[a:a + 8192], X_t[a:a + 8192])).numpy())
        return np.concatenate(out).astype(np.float64) if out else np.zeros(0)

    def egit(self, torch, S: np.ndarray, X: np.ndarray, y: np.ndarray, ic: np.ndarray, dog: np.ndarray,
             sabit_tur: Optional[Dict[int, int]] = None, sure_sinir: float = U7_LSTM_DAKIKA * 60) -> Dict[str, Any]:
        """S, X, y: eğitim satırları (bellekte); ic / dog: bu satırlardaki maske."""
        t0 = time.time()
        self.olcek(S, X)
        S_t, X_t = self.tensor(torch, S, X)
        y_t = torch.from_numpy(y.astype(np.float32))
        bilgi: Dict[str, Any] = {"L": self.L}
        self.durumlar = []
        ici = torch.from_numpy(np.flatnonzero(ic)); doi = torch.from_numpy(np.flatnonzero(dog))
        p_dog = []
        for tohum in U7_LSTM_TOHUMLAR:
            if sabit_tur is None:
                torch.manual_seed(tohum); rng = np.random.default_rng(tohum)
                ag = M7.m7_lstm_ag(torch, X.shape[1]); opt = torch.optim.Adam(ag.parameters(), lr=U7_LSTM_LR)
                en_iyi = np.inf; e_iyi = 1; sabir = 0; ll = []; en_iyi_p = None
                for e in range(1, U7_LSTM_TUR + 1):
                    self._tur(torch, ag, opt, S_t[ici], X_t[ici], y_t[ici], rng)
                    p = self._olasilik(torch, ag, S_t[doi], X_t[doi])
                    l_ = u7_logkayip(y[dog], p)
                    ll.append(l_)
                    if l_ < en_iyi - 1e-12:
                        en_iyi = l_; e_iyi = e; sabir = 0; en_iyi_p = p
                    else:
                        sabir += 1
                    if time.time() - t0 > sure_sinir:
                        raise U7SureAsimi(f"LSTM süre sınırı aşıldı (L {self.L})")
                    if sabir >= U7_LSTM_SABIR:
                        break
                self.ep[tohum] = e_iyi
                p_dog.append(en_iyi_p)
                bilgi[str(tohum)] = {"dogrulama_log_kayip": ll, "en_iyi_tur": e_iyi, "durdugu_tur": len(ll)}
            else:
                self.ep[tohum] = int(sabit_tur[tohum])
            torch.manual_seed(tohum + 1000); rng = np.random.default_rng(tohum + 1000)
            ag = M7.m7_lstm_ag(torch, X.shape[1]); opt = torch.optim.Adam(ag.parameters(), lr=U7_LSTM_LR)
            for _ in range(self.ep[tohum]):
                self._tur(torch, ag, opt, S_t, X_t, y_t, rng)
                if time.time() - t0 > sure_sinir:
                    raise U7SureAsimi(f"LSTM süre sınırı aşıldı (L {self.L})")
            self.durumlar.append({k: v.detach().cpu().numpy().copy() for k, v in ag.state_dict().items()})
        if p_dog:
            bilgi["dogrulama_log_kayip_topluluk"] = u7_logkayip(y[dog], np.mean(p_dog, axis=0))
        bilgi["sure_sn"] = round(time.time() - t0, 1)
        return bilgi

    def _aglar(self, torch):
        out = []
        for sd in self.durumlar:
            ag = M7.m7_lstm_ag(torch, self.nf)
            ag.load_state_dict({k: torch.from_numpy(np.asarray(v)) for k, v in sd.items()})
            ag.eval()
            out.append(ag)
        return out

    def olasilik(self, torch, S, X: np.ndarray, idx: Optional[np.ndarray] = None, parca: int = 20_000) -> np.ndarray:
        """S bellek ya da memmap (bütün işlemler); idx verilirse yalnız o satırlar."""
        aglar = self._aglar(torch)
        idx = np.arange(len(X)) if idx is None else np.asarray(idx)
        out = np.empty(len(idx))
        for a, b in M7.m7_parca(len(idx), parca):
            ii = idx[a:b]
            S_t, X_t = self.tensor(torch, np.asarray(S[ii]), X[ii])
            out[a:b] = np.mean([self._olasilik(torch, ag, S_t, X_t) for ag in aglar], axis=0)
        return out


def u7_lstm_kur(torch, S_all, X: np.ndarray, y: np.ndarray, egit: np.ndarray, ic: np.ndarray, dog: np.ndarray,
                sabit: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Y-C eğitimi; 45 dakikayı aşarsa dizi 120 satıra iner; yine aşarsa UYGULANAMADI (U13)."""
    eg = np.flatnonzero(egit)
    Le = [U7_DIZI_UZUN, U7_DIZI_KISA] if sabit is None else [int(sabit["L"])]
    Se = np.asarray(S_all[eg])
    for L in Le:
        m = U7LSTM(L)
        try:
            bilgi = m.egit(torch, Se, X[eg], y[eg], ic[eg], dog[eg],
                           sabit_tur=None if sabit is None else {int(k): v for k, v in sabit["tur"].items()})
            del Se
            gc.collect()
            return {"durum": "eğitildi", "model": m, "L": L, "bilgi": bilgi, "tur": {str(k): v for k, v in m.ep.items()}}
        except U7SureAsimi as e:
            u7_log.warning("%s", e)
            continue
    return {"durum": "UYGULANAMADI (45 dakika sınırı; 250 ve 120 satır)"}


# ------------------------------------------------------------------ SEÇİLEN (U14)
def u7_secilen(p: np.ndarray, t: np.ndarray, pazar: np.ndarray, esik_egitim: float
               ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    p = np.asarray(p, float); t = np.asarray(t, np.int64); pazar = np.asarray(pazar)
    esik = np.full(len(p), np.nan); kaynak = np.zeros(len(p), np.int8)
    for pz in pd.unique(pazar):
        ix = np.flatnonzero(pazar == pz)
        o = ix[np.argsort(t[ix], kind="stable")]
        ts = t[o]; ps = p[o]
        ut, inv = np.unique(ts, return_inverse=True)
        lo = np.searchsorted(ts, ut - U7_ESIK_PENCERE, "left"); hi = np.searchsorted(ts, ut, "left")
        e = np.full(len(ut), esik_egitim); kk = np.zeros(len(ut), np.int8)
        for q in range(len(ut)):
            if hi[q] - lo[q] >= U7_ESIK_MIN:
                e[q] = np.percentile(ps[lo[q]:hi[q]], U7_YUZDELIK); kk[q] = 1
        esik[o] = e[inv]; kaynak[o] = kk[inv]
    return p > esik, esik, kaynak


# ------------------------------------------------------------------ İSTATİSTİK (U15)
def u7_kume(pazar, gun) -> Tuple[np.ndarray, int]:
    d = pd.DatetimeIndex(pd.to_datetime(np.asarray(gun)))
    ay = (d.year * 12 + d.month).to_numpy()
    anah = pd.Series(np.asarray(pazar)).astype(str).to_numpy().astype(object) + "_" + ay.astype(str).astype(object)
    kid = pd.factorize(anah, sort=True)[0]
    return kid.astype(np.int64), int(kid.max()) + 1 if len(kid) else 0


def u7_fark_boot(v: np.ndarray, a: np.ndarray, b: np.ndarray, kid: np.ndarray, W: np.ndarray) -> Dict[str, Any]:
    """mean(v[a]) - mean(v[b]); aynı küme ağırlıklarıyla iki grubun oranları (Ç387 m7_ayirma biçimi)."""
    K = W.shape[1]
    m = np.isfinite(v)
    a = a & m; b = b & m
    if a.sum() == 0 or b.sum() == 0:
        return {"fark": np.nan, "alt": np.nan, "ust": np.nan, "p_tek": np.nan, "na": int(a.sum()), "nb": int(b.sum())}
    sa = np.bincount(kid[a], weights=v[a], minlength=K); ca = np.bincount(kid[a], minlength=K).astype(float)
    sb = np.bincount(kid[b], weights=v[b], minlength=K); cb = np.bincount(kid[b], minlength=K).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = (W @ sa) / (W @ ca) - (W @ sb) / (W @ cb)
    bt = bt[np.isfinite(bt)]
    return {"fark": float(v[a].mean() - v[b].mean()), "alt": float(np.percentile(bt, 2.5)),
            "ust": float(np.percentile(bt, 97.5)), "p_tek": float((np.sum(bt <= 0) + 1) / (len(bt) + 1)),
            "na": int(a.sum()), "nb": int(b.sum())}


def u7_karar_ab(uydu: np.ndarray, f: np.ndarray, r: np.ndarray, sec: np.ndarray, pazar: np.ndarray, gun,
                B: int, tohum: int) -> Dict[str, Any]:
    """(a) TANIYOR ve (b) KAZANDIRIYOR (U15)."""
    kid, Kc = u7_kume(pazar, gun)
    W = B7.b7_W(Kc, B, tohum)
    A = u7_fark_boot(uydu.astype(float), sec, ~sec, kid, W)
    Dd = u7_fark_boot(f, sec, ~sec, kid, W)
    rf = float(np.nanmean(r[sec]) - np.nanmean(r[~sec])) if sec.any() and (~sec).any() else np.nan
    fs = np.where(sec, f, -np.inf)
    d10 = np.nan
    if sec.sum() > 10:
        top = np.argpartition(-fs, 10)[:10]
        s2 = sec.copy(); s2[top] = False
        d10 = float(np.mean(f[s2]) - np.mean(f[~sec]))
    pz_out: Dict[str, Any] = {}
    ters = []
    for i, pz in enumerate(pd.unique(np.asarray(pazar))):
        pm = np.asarray(pazar) == pz
        if (sec & pm).sum() < U7_PAZAR_MIN or ((~sec) & pm).sum() < U7_PAZAR_MIN:
            pz_out[str(pz)] = {"n_sec": int((sec & pm).sum()), "not": "n < 30"}
            continue
        k2, K2 = u7_kume(np.asarray(pazar)[pm], np.asarray(gun)[pm])
        W2 = B7.b7_W(K2, B, tohum + 7 + i)
        dd = u7_fark_boot(f[pm], sec[pm], ~sec[pm], k2, W2)
        aa = u7_fark_boot(uydu[pm].astype(float), sec[pm], ~sec[pm], k2, W2)
        pz_out[str(pz)] = {"D": dd, "uydu_farki": aa, "r_farki": float(np.mean(r[pm & sec]) - np.mean(r[pm & ~sec]))}
        if dd["ust"] < 0:
            ters.append(str(pz))
    a_ = bool(A["alt"] > 0)
    b_ = bool(Dd["alt"] > 0 and rf > 0 and d10 > 0 and not ters)
    return {"uydu_farki": A, "D": Dd, "r_farki": rf, "D_ilk10_haric": d10, "pazar": pz_out, "ters_pazar": ters,
            "a": a_, "b": b_, "p_tek": Dd["p_tek"], "n_sec": int(sec.sum()), "n_secilmeyen": int((~sec).sum())}


def u7_etiket(a: bool, b: bool, D_ust: float, c: Optional[bool], tur_ok: Optional[bool] = None,
              pl_temiz: Optional[bool] = None, kal_tamam: Optional[bool] = None) -> Dict[str, Any]:
    if not a:
        et = "TANIMIYOR"
    elif not b:
        et = "TANIYOR AMA KAZANDIRMIYOR: " + ("TUTMADI" if D_ust < U7_D_TUTMADI_UST else "ÖLÇÜLEMEDİ")
    elif tur_ok is False:
        et = "HİSSE TÜRÜ ETKİSİ (kuraldan değil)"
    elif c is False:
        et = "KAZANDIRIYOR AMA KULLANILABİLİR DEĞİL"
    elif c is None:
        et = "KAZANDIRIYOR (kullanılabilirlik ölçülemedi)"
    else:
        et = "ADAY"
    ham = et
    notlar = []
    if pl_temiz is False:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"; notlar.append(f"plasebo kirli; ham etiket: {ham}")
    elif "TUTMADI" in et and kal_tamam is False:
        et = "ÖLÇÜLEMEDİ (kalibrasyon: yakalama < 4 / 5)"; notlar.append(f"kalibrasyon bağı; ham etiket: {ham}")
    return {"etiket": et, "ham_etiket": ham, "not": notlar}


def u7_mutlak(r: np.ndarray, sure: np.ndarray, uydu: Optional[np.ndarray] = None) -> Dict[str, Any]:
    m = np.isfinite(r)
    r = r[m]; sure = sure[m]
    if len(r) == 0:
        return {"n": 0}
    o = {"n": int(len(r)), "kazanan_payi": float(np.mean(r > 0)), "ortalama": float(r.mean()),
         "ortanca": float(np.median(r)), "en_kotu_5": float(np.percentile(r, 5)),
         "r_le_eksi20_payi": float(np.mean(r <= -0.20)), "r_ge_arti20_payi": float(np.mean(r >= 0.20)),
         "sure_ortanca": float(np.median(sure))}
    if uydu is not None:
        o["uydu_payi"] = float(np.mean(uydu[m]))
    return o


# ------------------------------------------------------------------ PORTFÖY (U16)
def u7_p2(P, K, tab: pd.DataFrame, es: Dict[str, np.ndarray], r: np.ndarray, bas_satir: int, tohum: int,
          hep: Optional[pd.Series] = None) -> Dict[str, Any]:
    """b7_p2 sarmalı: pazarın sınama başlangıcından yıllar; maliyet kural ve rastgele portföylere aynı."""
    tarih = P["tarih"]
    yil = tarih.year.to_numpy()
    yillar = [y for y in range(int(tarih[bas_satir].year), int(yil[-1]) + 1) if (yil == y).any()]
    Yr = np.array([int(np.nonzero(yil == y)[0].max()) for y in yillar])
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); jj = tab["j"].to_numpy(np.int64)
    ACf, AO = P["ACf"], P["AO"]
    km, rm_ = [], []
    rng_r = np.random.default_rng(tohum + 999)
    for k in range(U7_SIRALAMA):
        rng = np.random.default_rng(tohum + k)
        ai, as_ = B7.b7_p2_sec(g, x, rng)
        km.append(B7.b7_p2_deger(ai, as_, g, x, r, jj, Yr, ACf, AO, U7_MALIYET))
        n = es["n"][ai]
        kk = np.minimum((rng_r.random(len(ai)) * n).astype(np.int64), np.maximum(n - 1, 0))
        idx = es["off"][ai] + kk
        rr = np.zeros(len(r)); jr = jj.copy()
        rr[ai] = es["Rm"][idx]; jr[ai] = es["jm"][idx]
        rm_.append(B7.b7_p2_deger(ai, as_, g, x, rr, jr, Yr, ACf, AO, U7_MALIYET))
    km = np.array(km); rm_ = np.array(rm_)
    if hep is None:
        hep = B7.b7_hep_tut_L(P, K, bas_satir)
    hep_top = float(np.prod(1 + hep.to_numpy()) - 1)
    kt = km[:, -1] - 1; rt = rm_[:, -1] - 1
    yil_sayi = (tarih[-1] - tarih[bas_satir]).days / 365.25
    yol_ = np.median(km, axis=0)
    yol_ = np.r_[1.0, yol_]
    dd = float(np.min(yol_ / np.maximum.accumulate(yol_)) - 1)
    kort = float(np.median(kt))
    return {"kural_maliyetli_toplam": kort, "kural_maliyetli_yillik": float((1 + kort) ** (1 / yil_sayi) - 1),
            "kural_en_buyuk_dusus_yil_sonu": dd, "rastgele_maliyetli_p50": float(np.median(rt)),
            "rastgele_maliyetli_p90": float(np.percentile(rt, 90)), "kural_rastgele_yuzdelik": float(np.mean(rt < kort)),
            "hep_tut_L_toplam": hep_top, "hep_tut_L_yillik": float((1 + hep_top) ** (1 / yil_sayi) - 1),
            "yillar": [int(y) for y in yillar], "yil_sayisi": yil_sayi,
            "kural_yillik_ortanca": [float(v) for v in np.median(np.array([B7.b7_yillik(v) for v in km]), axis=0)]}


# ------------------------------------------------------------------ TÜR KONTROLÜ (U10)
def u7_rastgele_gun(P, K, isaret: Dict[str, np.ndarray], d: pd.DataFrame, tohum: int) -> pd.DataFrame:
    """Her işlem için aynı hisse, aynı takvim ayı, işaretsiz rastgele gün işlemi ve eşli farkı."""
    tarih = P["tarih"]
    T = len(tarih); son = T - 1
    gec = P["gec"]
    rbas, rson = B7.b7_satir_sinir(tarih)
    hv = B7.b7_havuz(isaret["sig"], isaret["alt"], K["ev"])
    per = (tarih.year * 12 + tarih.month).to_numpy()
    ay_bas = np.searchsorted(per, per, "left"); ay_son = np.searchsorted(per, per, "right") - 1
    rng = np.random.default_rng(tohum)
    tt = d["t"].to_numpy(np.int64); jj = d["j"].to_numpy(np.int64)
    tr = np.full(len(d), -1, np.int64)
    for q in range(len(d)):
        m0, m1 = int(ay_bas[tt[q]]), int(ay_son[tt[q]])
        rows = np.arange(m0, m1 + 1)
        ok = (rows + 1 <= min(son, rson)) & (rows + 1 >= rbas)
        rows = rows[ok]
        if len(rows) == 0:
            continue
        j = jj[q]
        c = rows[hv[rows, j] & gec[rows + 1, j]]
        if len(c):
            tr[q] = int(c[rng.integers(len(c))])
    var = tr >= 0
    nx_ust = B7.b7_sonraki(isaret["ust"])
    g = np.where(var, tr + 1, 0)
    u = nx_ust[np.minimum(g, son), jj].astype(np.int64)
    del nx_ust
    acik = u >= son
    x = np.where(acik, son, u + 1)
    cg = (~acik) & ~gec[np.minimum(x, son), jj]
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    x3 = (cs[x, jj] - cs[np.maximum(tr, 0), jj]) > 0
    gecerli = var & ~cg & ~x3
    out = pd.DataFrame({"i": d["i"].to_numpy(), "j": jj, "t": tr, "g": g, "x": x, "acik": acik,
                        "var": var, "cikis_gecersiz": cg & var, "x3": x3 & var, "gecerli": gecerli})
    out["r"] = np.nan; out["es_n"] = 0; out["es_ort"] = np.nan; out["fark"] = np.nan
    ix = np.flatnonzero(gecerli)
    if len(ix):
        tab = out.iloc[ix][["j", "t", "g", "x", "acik"]].reset_index(drop=True)
        es = B7.b7_es_kur(P, K, hv, tab, cs)
        r = B7.b7_islem_r(P, tab)
        n = es["n"].astype(np.int64); S = es["S"].astype(float)
        rep = np.repeat(np.arange(len(tab)), n)
        pos = np.repeat(es["off"], n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
        kendi = es["jm"][pos].astype(np.int64) == tab["j"].to_numpy()[rep]
        n2 = n - np.bincount(rep[kendi], minlength=len(tab))
        S2 = S - np.bincount(rep[kendi], weights=es["Rm"][pos][kendi], minlength=len(tab))
        ok = n2 >= B7.B7_MIN_ES
        with np.errstate(invalid="ignore", divide="ignore"):
            eo = np.where(ok, S2 / np.maximum(n2, 1), np.nan)
        out.loc[ix, "r"] = r; out.loc[ix, "es_n"] = n2; out.loc[ix, "es_ort"] = eo
        out.loc[ix, "fark"] = r - eo
        out.loc[ix, "kendi_es_cikarildi"] = kendi.any() if False else np.bincount(rep[kendi], minlength=len(tab)) > 0
    return out


def u7_tur_payi(f_kural: np.ndarray, f_rast: np.ndarray, uc: np.ndarray) -> Dict[str, Any]:
    def grup(m):
        fr = f_rast[m]
        return {"n_kural": int(m.sum()), "kural_esli_fark": float(np.nanmean(f_kural[m])) if m.any() else None,
                "n_rastgele": int(np.isfinite(fr).sum()),
                "rastgele_esli_fark": float(np.nanmean(fr)) if np.isfinite(fr).any() else None,
                "kural_payi": float(np.nanmean(f_kural[m]) - np.nanmean(fr)) if np.isfinite(fr).any() else None}
    U = grup(uc); O = grup(~uc)
    ok = None
    if U["kural_payi"] is not None and O["kural_payi"] is not None:
        ok = bool(U["kural_payi"] > O["kural_payi"])
    return {"UC": U, "OTEKILER": O, "uc_kural_payi_otekilerden_buyuk": ok}


# ------------------------------------------------------------------ KOMUT: VERİ
def u7_avr_kur() -> Dict[str, Any]:
    """AVRUPA: panel, C1 işlemleri, eşler, birim tablosu, geçmiş havuzu (getiriler dosyada; basılmaz)."""
    os.makedirs(U7_AVR_DIR, exist_ok=True)
    P, K, Hf, Lf = u7_avr_panel()
    np.savez(U7_AVR_HL, Hf=Hf, Lf=Lf, sem=np.array(P["sem"]))
    ALT, UST = B7.b7_bant(P["ACf"], P["gec"])
    kol = B7.b7_kol_kur(P["ACf"], P["AO"], P["gec"], Hf, Lf, K["ev"], ALT, UST, "C1", P["tarih"])
    del ALT, UST
    np.savez_compressed(U7_AVR_ISARET, alt=kol["alt"], ust=kol["ust"], sig=kol["sig"])
    tab = kol["tab"].copy()
    tab["x3"] = B7.b7_x3(P, tab)
    havuz = u7_havuz_kur(P, tab)
    havuz.to_parquet(U7_HAVUZ["AVR"], index=False)
    t2 = tab[~tab["cikis_gecersiz"].to_numpy(bool)].reset_index(drop=True)
    hv = B7.b7_havuz(kol["sig"], kol["alt"], K["ev"])
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    es = B7.b7_es_kur(P, K, hv, t2, cs)
    r = B7.b7_islem_r(P, t2)
    am = (~t2["x3"].to_numpy(bool)) & (es["n"] > 0) & np.isfinite(r)
    esa = B7.b7_es_alt(es, am)
    np.savez(U7_AVR_ES, **esa)
    d = t2[am].reset_index(drop=True)
    tarih = P["tarih"]
    d["r"] = r[am]
    d["sure"] = (d["x"] - d["g"]).to_numpy(np.int64)
    d["es_ort"] = esa["S"] / esa["n"]
    d["n_es"] = esa["n"]
    d["fark"] = d["r"] - d["es_ort"]
    d["sembol"] = [P["sem"][j] for j in d["j"]]
    d["sinyal_gunu"] = tarih[d["t"].to_numpy()]
    d["giris_gunu"] = tarih[d["g"].to_numpy()]
    d["cikis_gunu"] = tarih[d["x"].to_numpy()]
    d["i"] = np.arange(len(d))
    d["uydu"] = u7_uydu(d)
    d = u7_bolme_ekle(d, "AVR")
    d.to_parquet(U7_BIRIM["AVR"], index=False)
    say = dict(kol["say"])
    say.update({"T": len(tarih), "N": len(P["sem"]), "tarih_ilk": str(tarih[0].date()), "tarih_son": str(tarih[-1].date()),
                "cikis_gecersiz": int(tab["cikis_gecersiz"].sum()), "x3": int(t2["x3"].sum()),
                "es_yok": int(((es["n"] == 0) & ~t2["x3"].to_numpy(bool)).sum()), "birim": int(len(d)),
                "birim_sinama": int(d["sinama"].sum()), "havuz": int(len(havuz)),
                "gunluk_evren_ortancasi": int(np.median(K["ev"].sum(1))), "adj_yok": int(P.get("adj_yok", 0))})
    del P, K, Hf, Lf, kol, es, esa
    gc.collect()
    return say


def u7_cmd_veri() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("veri")
    t0 = time.time()
    os.makedirs(U7_AVR_DIR, exist_ok=True)
    P, K, Hf, Lf = u7_abd_panel()
    d = u7_birim_abd(P, K, denetle=True)
    d.to_parquet(U7_BIRIM["ABD"], index=False)
    ham = pd.read_parquet(B7.b7_ham_pq("C1"))
    havuz = u7_havuz_kur(P, ham)
    havuz.to_parquet(U7_HAVUZ["ABD"], index=False)
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM}
    R["ABD"] = {"birim": int(len(d)), "kesif": int(d["kesif"].sum()), "egitim": int(d["egitim"].sum()),
                "ic_egitim": int(d["ic"].sum()), "dogrulama": int(d["dog"].sum()), "sinama": int(d["sinama"].sum()),
                "ambargo_ve_disi": int((~d["kesif"] & ~d["sinama"]).sum()),
                "kesif_cikisi_2020_06_sonrasi": int((d["kesif"] & ~d["egitim"]).sum()),
                "havuz": int(len(havuz)), "havuz_acik": int(havuz["acik"].sum()), "ham_islem": int(len(ham)),
                "uydu_payi_kesif": float(d.loc[d["kesif"], "uydu"].mean()),
                "hizalama": "islem_C1 ile b7_es_hazir('C1') + ana maske (j, t) birebir"}
    del P, K, Hf, Lf
    gc.collect()
    u7_bellek_bekle()
    R["AVR"] = u7_avr_kur()
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = True
    u7_json_yaz(R, U7_VERI_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: ÖLÇÜ
def u7_cmd_olcu() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("olcu")
    u7_sira_kontrol([(U7_VERI_JSON, "veri")])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM}
    for pazar in ("ABD", "AVR"):
        u7_bellek_bekle()
        P, K, Hf, Lf = u7_panel(pazar)
        havuz = pd.read_parquet(U7_HAVUZ[pazar])
        Ds = u7_ay_sonlari(P["tarih"])
        Od = u7_olcu_hesap(P, K, Hf, Lf, havuz, Ds)
        Qd = u7_beste(Od, K["ev"], Ds)
        kay = {"Ds": Ds}
        for ad in U7_OLCULER:
            kay["O_" + ad] = Od[ad]; kay["Q_" + ad] = Qd[ad]
        np.savez(U7_OLCU_NPZ[pazar], **kay)
        d = u7_birim(pazar)
        oi = u7_olcu_bagla(d, Ds, Od, Qd)
        oi.to_parquet(U7_OLCU_ISLEM[pazar], index=False)
        evD = K["ev"][Ds]
        R[pazar] = {"karar_gunu": int(len(Ds)), "ilk": str(P["tarih"][Ds[0]].date()), "son": str(P["tarih"][Ds[-1]].date()),
                    "evren_hucre": int(evD.sum()),
                    "evrende_dolu_payi": {ad: float(np.isfinite(Od[ad])[evD].mean()) for ad in U7_OLCULER},
                    "islem_dolu_payi": {ad: float(np.isfinite(oi[ad].to_numpy()).mean()) for ad in U7_OLCULER},
                    "islem_D_yok": int((oi["D"] < 0).sum())}
        del P, K, Hf, Lf, Od, Qd, kay
        gc.collect()
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = True
    u7_json_yaz(R, U7_OLCU_JSON)
    return R


# ------------------------------------------------------------------ SENTETİK TEST
def u7_sent_panel(seriler: List[Dict[str, np.ndarray]], tarih0: str = "2014-01-01"):
    T = len(seriler[0]["C"]); N = len(seriler)
    tarih = pd.bdate_range(tarih0, periods=T)
    C = np.column_stack([s["C"] for s in seriler]).astype(float)
    O = np.column_stack([s.get("O", s["C"]) for s in seriler]).astype(float)
    H = np.column_stack([s.get("H", np.maximum(O[:, k], C[:, k]) * 1.01) for k, s in enumerate(seriler)])
    L = np.column_stack([s.get("L", np.minimum(O[:, k], C[:, k]) * 0.99) for k, s in enumerate(seriler)])
    V = np.full((T, N), 1e6)
    P = {"ad": "sentetik_u7", "tarih": tarih, "sem": [f"S{k}" for k in range(N)], "j": {f"S{k}": k for k in range(N)},
         "AO": O, "ACf": C, "gec": np.ones((T, N), bool), "DV": C * V}
    IA._turet(P)
    IA._kimlik_ver(P)
    K = IA.ia_kova(P, 1.0)
    return P, K, H, L


def u7_sent_olcu() -> Dict[str, Any]:
    """14 ölçünün elle kurulmuş serilerde elle hesaplanan değeri (iş tanımı B SENTETİK TEST)."""
    T = 700
    d = np.arange(T)
    rng = np.random.default_rng(11)
    A = {"C": np.where(d % 2 == 1, 11.0, 9.0)}                      # zikzak, açılış = kapanış
    lrB = 0.01 + 0.001 * np.where(d % 2 == 1, 1.0, -1.0); lrB[0] = 0.0
    CB = 100.0 * np.exp(np.cumsum(lrB))
    Bs = {"C": CB, "O": np.r_[CB[0], CB[:-1]]}                       # trend; açılış = önceki kapanış (gecelik 0)
    CR = 50.0 * np.exp(np.cumsum(rng.normal(0, 0.02, T)))
    Rs = {"C": CR, "O": CR * np.exp(rng.normal(0, 0.005, T))}        # rastgele yürüyüş
    p = np.zeros(T)
    for k in range(1, T):
        p[k] = 0.5 * p[k - 1] + rng.normal(0, 0.02)
    Ms = {"C": 40.0 * np.exp(p)}                                    # ortalamaya dönen
    P, K, H, L = u7_sent_panel([A, Bs, Rs, Ms])
    Ds = np.array([T - 1])
    bos = pd.DataFrame({"j": pd.Series([], dtype=np.int64), "t": pd.Series([], dtype=np.int64),
                        "g": pd.Series([], dtype=np.int64), "x": pd.Series([], dtype=np.int64),
                        "r": pd.Series([], dtype=float), "sure": pd.Series([], dtype=np.int64),
                        "acik": pd.Series([], dtype=bool)})
    Od = u7_olcu_hesap(P, K, H, L, bos, Ds)
    v = {ad: Od[ad][0] for ad in U7_OLCULER}
    sat: List[Dict[str, Any]] = []

    def kayit(ad, seri, beklenen, bulunan, tol=1e-9, kosul=None):
        ok = bool(kosul) if kosul is not None else (abs(bulunan - beklenen) <= tol)
        sat.append({"olcu": ad, "seri": seri, "beklenen": beklenen, "bulunan": float(bulunan), "gecti": ok})

    # elle: son 250 geçerli satır = 450 .. 699; getiriler 451 .. 699 (249)
    def pencere_lr(C):
        c = C[T - 250:]
        return np.diff(np.log(c))
    for k, ser in enumerate([A, Bs, Rs, Ms]):
        lr = pencere_lr(ser["C"])
        O_ = ser.get("O", ser["C"])[T - 250:]; c = ser["C"][T - 250:]
        on = np.log(O_[1:] / c[:-1])
        x, y = lr[1:], lr[:-1]
        if np.std(x) > 0:
            kayit("oto1", k, float(np.corrcoef(x, y)[0, 1]), v["oto1"][k], 1e-9)
        s5 = np.array([lr[i - 4:i + 1].sum() for i in range(4, len(lr))])
        if np.var(lr) > 0:
            kayit("vr5", k, float(np.var(s5, ddof=1) / (5 * np.var(lr, ddof=1))), v["vr5"][k], 1e-9)
            kayit("bosluk", k, float(np.var(on, ddof=1) / np.var(lr, ddof=1)), v["bosluk"][k], 1e-9)
        kayit("verim", k, float(abs(lr.sum()) / np.abs(lr).sum()), v["verim"][k], 1e-9)
        kayit("sicrama", k, float(np.sort(lr ** 2)[-5:].sum() / (lr ** 2).sum()), v["sicrama"][k], 1e-9)
        sma = pd.Series(ser["C"]).rolling(200).mean().to_numpy()
        kayit("egim200", k, float(abs(sma[T - 1] / sma[T - 1 - 120] - 1)), v["egim200"][k], 1e-12)
        lr_all = np.diff(np.log(ser["C"]))
        kayit("oyn", k, float(np.std(lr_all[-60:], ddof=1)), v["oyn"][k], 1e-12)
        # ar1 (bağımsız: pandas rolling ile bant)
        cs_ = pd.Series(ser["C"])
        orta = cs_.rolling(20).mean(); sd = cs_.rolling(20).std(ddof=0)
        z = ((cs_ - orta) / (2 * sd)).to_numpy()[T - 250:]
        zx, zy = z[:-1], z[1:]
        mm = np.isfinite(zx) & np.isfinite(zy)
        if mm.sum() >= 100 and np.var(zx[mm]) > 0:
            b = np.polyfit(zx[mm], zy[mm], 1)[0]
            kayit("ar1", k, float(b), v["ar1"][k], 1e-7)
    # beklenen değerler (tanımdan)
    kayit("oto1_zikzak_eksi1", 0, -1.0, v["oto1"][0], 1e-9)
    kayit("ar1_zikzak_eksi1", 0, -1.0, v["ar1"][0], 1e-9)
    kayit("verim_zikzak_1/249", 0, 1 / 249, v["verim"][0], 1e-12)
    kayit("sicrama_zikzak_5/249", 0, 5 / 249, v["sicrama"][0], 1e-12)
    kayit("bosluk_zikzak_1", 0, 1.0, v["bosluk"][0], 1e-12)
    kayit("verim_trend_1", 1, 1.0, v["verim"][1], 1e-12)
    kayit("bosluk_trend_0", 1, 0.0, v["bosluk"][1], 1e-12)
    kayit("oto1_rastgele_yuruyus", 2, 0.0, v["oto1"][2], kosul=abs(v["oto1"][2]) < 0.2)
    kayit("vr5_rastgele_yuruyus", 2, 1.0, v["vr5"][2], kosul=0.6 < v["vr5"][2] < 1.4)
    kayit("vr5_ortalamaya_donen_<1", 3, 0.39, v["vr5"][3], kosul=v["vr5"][3] < 0.8)
    kayit("ar1_ortalamaya_donen_<_rastgele", 3, v["ar1"][2], v["ar1"][3], kosul=v["ar1"][3] < v["ar1"][2] - 0.2)
    kayit("verim_trend_>_rastgele", 1, v["verim"][2], v["verim"][1], kosul=v["verim"][1] > v["verim"][2])
    # piyasa_kor: bağımsız piyasa serisi (4 hisse hepsi evrende ise)
    ev = K["ev"]
    Cm = P["ACf"]
    r1 = Cm[1:] / Cm[:-1] - 1
    mret = np.array([np.nan] + [r1[k - 1][ev[k]].mean() if ev[k].any() else np.nan for k in range(1, T)])
    for k in range(4):
        rs = np.r_[np.nan, r1[:, k]][T - 249:]; rm = mret[T - 249:]
        mm = np.isfinite(rs) & np.isfinite(rm)
        kayit("piyasa_kor", k, float(np.corrcoef(rs[mm], rm[mm])[0, 1]), v["piyasa_kor"][k], 1e-9)
    # salınım ölçüleri zikzakta: H = 11,11 < ÜST 12, L = 8,91 > ALT 8 -> temas yok
    kayit("sal_say_zikzak_0", 0, 0.0, v["sal_say"][0], 0.0)
    kayit("donus_pay_zikzak_yok", 0, np.nan, v["donus_pay"][0], kosul=np.isnan(v["donus_pay"][0]))
    kayit("tasma_zikzak_yok", 0, np.nan, v["tasma_derinlik"][0], kosul=np.isnan(v["tasma_derinlik"][0]))
    # M15 / M16 bağımsız yazım (pandas bant + düz döngü; EK 4)
    for k in (2, 3):
        cs_ = pd.Series(P["ACf"][:, k])
        orta = cs_.rolling(20).mean().to_numpy(); sd = cs_.rolling(20).std(ddof=0).to_numpy()
        alt_ = orta - 2 * sd
        Lk = L[:, k]
        dok = [i for i in range(T) if np.isfinite(alt_[i]) and Lk[i] <= alt_[i]]
        olay = []
        for i in dok:
            if olay and i - olay[-1][-1] <= 5:
                olay[-1].append(i)
            else:
                olay.append([i])
        say = [o for o in olay if o[-1] <= (T - 1) - 5 and o[0] >= (T - 1) - 499]
        if len(say) >= 4:
            der = [max((alt_[i] - Lk[i]) / (orta[i] - alt_[i]) for i in range(o[0], o[-1] + 1)) for o in say]
            gun = [sum(1 for i in range(o[0], o[-1] + 1) if P["ACf"][i, k] < alt_[i]) for o in say]
            kayit("tasma_derinlik_bagimsiz", k, float(np.median(der)), v["tasma_derinlik"][k], 1e-9)
            kayit("tasma_gun_bagimsiz", k, float(np.mean(gun)), v["tasma_gun"][k], 1e-12)
        else:
            kayit("tasma_bagimsiz_olay_yetersiz", k, np.nan, v["tasma_derinlik"][k],
                  kosul=np.isnan(v["tasma_derinlik"][k]))
    return {"satirlar": sat, "gecti": all(s["gecti"] for s in sat), "degerler": v}


def u7_sent_olay() -> Dict[str, Any]:
    """M1 - M3, M7, M8: elle kurulmuş temas / işlem listesi; yalnız D'den önce kapanmış / başlamış olanlar."""
    T = 1200
    D = 1100
    alt = np.zeros(T, bool); ust = np.zeros(T, bool)
    for s in (590, 650, 651, 652, 655, 700, 760, 820, 900, 1081):
        alt[s] = True
    for s in (660, 725, 770, 845, 905, 1090):
        ust[s] = True
    px = np.array([D - 600, D - 499, D - 300, D, D + 1], np.int64)
    pr = np.array([0.5, 0.10, -0.05, 0.02, 0.9])
    C = 100 + np.sin(np.arange(T)) * 0.0 + np.arange(T) * 0.01
    gec = np.ones(T, bool)
    out = u7_olcu_hisse(gec, C, C, np.zeros(T), np.zeros(T), np.zeros(T), alt, ust, px, pr,
                        np.full(T, np.nan), np.full(T, np.nan), np.array([D]))[0]
    sure = np.array([10, 25, 10, 25, 5, 9], float)
    bek = {"gk_pay": 2 / 3, "gk_ort": (0.10 - 0.05 + 0.02) / 3, "donus_pay": 3 / 5,
           "sal_dk": float(sure.std() / sure.mean()), "sal_say": 2.0}
    sat = []
    for ad, b in bek.items():
        k = U7_OLCULER.index(ad)
        sat.append({"olcu": ad, "beklenen": b, "bulunan": float(out[k]), "gecti": abs(out[k] - b) < 1e-12})
    # D'den sonra kapanan işlem eklenirse değişmez; D-19'da başlayan olay sayılmaz (sınır)
    alt2 = alt.copy(); alt2[D - 19] = True
    out2 = u7_olcu_hisse(gec, C, C, np.zeros(T), np.zeros(T), np.zeros(T), alt2, ust, np.r_[px, D + 5],
                         np.r_[pr, 0.7], np.full(T, np.nan), np.full(T, np.nan), np.array([D]))[0]
    sat.append({"olcu": "sizinti_yok", "beklenen": 0.0,
                "bulunan": float(abs(out2[0] - out[0]) + abs(out2[1] - out[1]) + abs(out2[2] - out[2])),
                "gecti": bool(out2[0] == out[0] and out2[1] == out[1] and out2[2] == out[2])})
    alt3 = alt.copy(); alt3[D - 20] = True   # D-20'de başlayan olay sayılır (1090'da ÜST var -> başarılı; 4 / 6)
    alt3[D - 19 + 0] = False
    out3 = u7_olcu_hisse(gec, C, C, np.zeros(T), np.zeros(T), np.zeros(T), alt3, ust, px, pr,
                         np.full(T, np.nan), np.full(T, np.nan), np.array([D]))[0]
    sat.append({"olcu": "donus_pay_D-20_sayilir", "beklenen": 4 / 6, "bulunan": float(out3[2]),
                "gecti": abs(out3[2] - 4 / 6) < 1e-12})
    # M15 / M16 (EK 4): elle kurulmuş olaylar; bitmemiş ve pencere dışı olay sayılmaz
    T2 = 1200; D2 = 1100
    g2 = np.ones(T2, bool); a2 = np.zeros(T2, bool); tas = np.full(T2, -0.5); kal = np.zeros(T2, bool)
    def olay(gunler, tasmalar, kalt):
        for g_, t_ in zip(gunler, tasmalar):
            a2[g_] = True; tas[g_] = t_
        for g_ in kalt:
            kal[g_] = True
    olay([590], [9.0], [590])                       # pencere dışı (başlangıç < D - 499)
    olay([700, 702], [0.2, 0.6], [700, 701])        # 0,6 / 2 (701 temassız, olay içinde)
    olay([708], [0.1], [])                          # 702'den 6 gün sonra: yeni olay; 0,1 / 0
    olay([800, 801, 802, 803], [0.3, 0.9, 0.3, 0.3], [801, 802, 803])   # 0,9 / 3
    olay([900], [0.0], [900])                       # tam dokunuş 0,0 / 1
    olay([1094, 1097], [7.0, 5.0], [1094, 1097])    # 1094 + 1097 aynı olay; son temas 1097 > D - 5: BİTMEMİŞ
    s1 = u7_saygi(g2, a2, tas, kal, np.array([D2]))[0]
    sat.append({"olcu": "tasma_derinlik", "beklenen": 0.35, "bulunan": float(s1[0]), "gecti": abs(s1[0] - 0.35) < 1e-12})
    sat.append({"olcu": "tasma_gun", "beklenen": 1.5, "bulunan": float(s1[1]), "gecti": abs(s1[1] - 1.5) < 1e-12})
    a2[1094] = a2[1097] = False; kal[1094] = kal[1097] = False
    olay([1095], [0.5], [])                         # son temas tam D - 5: biter, sayılır
    s2 = u7_saygi(g2, a2, tas, kal, np.array([D2]))[0]
    sat.append({"olcu": "tasma_derinlik_sinir_D-5", "beklenen": 0.5, "bulunan": float(s2[0]),
                "gecti": abs(s2[0] - 0.5) < 1e-12})
    sat.append({"olcu": "tasma_gun_sinir_D-5", "beklenen": 1.2, "bulunan": float(s2[1]), "gecti": abs(s2[1] - 1.2) < 1e-12})
    a3 = a2.copy(); a3[1095] = False; a3[1096] = True; tas[1096] = 0.5
    s3 = u7_saygi(g2, a3, tas, kal, np.array([D2]))[0]   # son temas D - 4: bitmemiş -> 4 olay
    sat.append({"olcu": "tasma_bitmemis_D-4", "beklenen": 0.35, "bulunan": float(s3[0]), "gecti": abs(s3[0] - 0.35) < 1e-12})
    a4 = np.zeros(T2, bool); a4[[700, 800, 900]] = True
    s4 = u7_saygi(g2, a4, tas, kal, np.array([D2]))[0]   # 3 olay < 4 -> eksik
    sat.append({"olcu": "tasma_en_az_4", "beklenen": np.nan, "bulunan": float(s4[0]), "gecti": bool(np.isnan(s4[0]))})
    return {"satirlar": sat, "gecti": all(s["gecti"] for s in sat)}


def u7_sent_bagla() -> Dict[str, Any]:
    tarih = pd.bdate_range("2014-01-01", "2014-06-30")
    Ds = u7_ay_sonlari(tarih)
    i_mar_son = int(np.flatnonzero(tarih == pd.Timestamp("2014-03-31"))[0])
    i_nis_ilk = int(np.flatnonzero(tarih == pd.Timestamp("2014-04-01"))[0])
    i_nis_orta = int(np.flatnonzero(tarih == pd.Timestamp("2014-04-15"))[0])
    k = u7_D_bagla(Ds, np.array([i_mar_son, i_nis_ilk, i_nis_orta, 0]))
    bag = [str(tarih[Ds[x]].date()) if x >= 0 else None for x in k]
    bek = ["2014-02-28", "2014-03-31", "2014-03-31", None]
    return {"bagli": bag, "beklenen": bek, "gecti": bag == bek}


def u7_sent_secilen() -> Dict[str, Any]:
    t = np.arange(600)
    p = np.arange(600, dtype=float)
    sec, esik, kay = u7_secilen(p, t, np.array(["A"] * 600), 1000.0)
    # t = 300: pencere 50 .. 299 (250 işlem) -> 80. yüzdelik = 50 + 0,8 x 249 = 249,2 -> seçilir
    ok = (not sec[100]) and kay[100] == 0 and esik[100] == 1000.0 and abs(esik[300] - 249.2) < 1e-9 and sec[300] \
        and kay[300] == 1
    # ileri bakma yok: t = 300'ün eşiği t >= 300 tahminlerinden bağımsız
    p2 = p.copy(); p2[300:] = -1e9
    _, esik2, _ = u7_secilen(p2, t, np.array(["A"] * 600), 1000.0)
    ok &= esik2[300] == esik[300]
    return {"esik_300": float(esik[300]), "gecti": bool(ok)}


def u7_sent_model() -> Dict[str, Any]:
    """y yalnız bir özelliğe bağlı -> Y-B onu buluyor ((a) ve önem); saf gürültüde D sıfıra yakın."""
    from sklearn.inspection import permutation_importance
    rng = np.random.default_rng(7)
    n = 30_000
    gun = pd.to_datetime("2014-01-02") + pd.to_timedelta(np.sort(rng.integers(0, 365 * 12, n)), unit="D")
    gun = pd.Series(gun)
    t = ((gun - gun.min()).dt.days).to_numpy(np.int64)
    X = rng.normal(size=(n, len(U7_OZ)))
    X[rng.random(X.shape) < 0.05] = np.nan
    k = U7_OZ.index("u_verim")
    egit = ((gun >= U7_KESIF_BAS) & (gun <= U7_KESIF_SON)).to_numpy()
    dog = egit & (gun >= U7_DOG_BAS).to_numpy(); ic = egit & ~dog
    sin = (gun >= U7_SIN_BAS).to_numpy()
    R: Dict[str, Any] = {}
    for ad in ("tek_ozellik", "gurultu"):
        if ad == "tek_ozellik":
            pr = 1 / (1 + np.exp(-2.0 * np.nan_to_num(X[:, k])))
            y = rng.random(n) < pr
            f = 0.02 * y + rng.normal(0, 0.05, n)
        else:
            y = rng.random(n) < 0.6
            f = rng.normal(0, 0.05, n)
        r = f + rng.normal(0, 0.02, n)
        m = u7_hgb(3, 200).fit(X[egit], y[egit])
        pe = u7_p1(m, X[egit]); esik_e = float(np.percentile(pe, U7_YUZDELIK))
        p = u7_p1(m, X)
        sec, _, _ = u7_secilen(p, t, np.array(["ABD"] * n), esik_e)
        ki = u7_karar_ab(y[sin], f[sin], r[sin], sec[sin], np.array(["ABD"] * int(sin.sum())),
                         gun[sin].to_numpy(), 1000, 3)
        o = {"secilen_n": ki["n_sec"], "uydu_farki": ki["uydu_farki"], "D": ki["D"], "a": ki["a"], "b": ki["b"]}
        if ad == "tek_ozellik":
            pi = permutation_importance(m, X[sin], y[sin], scoring="neg_log_loss", n_repeats=2, random_state=1, n_jobs=1)
            o["en_onemli"] = U7_OZ[int(np.argmax(pi.importances_mean))]
            o["gecti"] = bool(o["en_onemli"] == "u_verim" and ki["a"] and ki["D"]["alt"] > 0)
        else:
            o["gecti"] = bool(abs(ki["D"]["fark"]) < 0.003 and ki["D"]["alt"] < 0 < ki["D"]["ust"] and not ki["a"])
        R[ad] = o
    R["etiket_kuru"] = u7_etiket(R["gurultu"]["a"], R["gurultu"]["b"], R["gurultu"]["D"]["ust"], None)["etiket"]
    R["gecti"] = bool(R["tek_ozellik"]["gecti"] and R["gurultu"]["gecti"])
    return R


def u7_sent_salinim() -> Dict[str, Any]:
    a = np.array([1, 3, 6, 9]); u = np.array([2, 3, 4, 9, 12])
    sl = u7_salinim_listesi(a, u, 0, 20)
    # 1 -> 2; 3 (aynı satırda önce ÜST: st yok, sonra ALT 3) -> 4; 6 -> 9 (9'da önce ÜST sayılır, sonra ALT 9) ; 9 -> 12
    bek = [(1, 2), (3, 4), (6, 9), (9, 12)]
    # Ç387 m7_salinim ile aynı sayı
    A = np.zeros((1, 21), bool); U = np.zeros((1, 21), bool)
    A[0, a] = True; U[0, u] = True
    return {"liste": sl, "m7_salinim": int(M7.m7_salinim(A, U)[0]), "gecti": sl == bek and M7.m7_salinim(A, U)[0] == 4}


# ------------------------------------------------------------------ KESME TESTİ (U19)
def u7_kesik_panel(P, Hf, Lf, c: int):
    Pk = {"ad": "kesik_u7", "tarih": P["tarih"][:c + 1], "sem": P["sem"], "j": P["j"],
          "AO": P["AO"][:c + 1].copy(), "ACf": P["ACf"][:c + 1].copy(), "gec": P["gec"][:c + 1].copy(),
          "DV": P["DV"][:c + 1].copy()}
    IA._turet(Pk)
    IA._kimlik_ver(Pk)
    Kk = IA.ia_kova(Pk, B7.B7_DV_ESIK)
    return Pk, Kk, Hf[:c + 1].copy(), Lf[:c + 1].copy()


def u7_kesik_havuz(Pk, Kk, Hk, Lk) -> pd.DataFrame:
    ALT, UST = B7.b7_bant(Pk["ACf"], Pk["gec"])
    kol = B7.b7_kol_kur(Pk["ACf"], Pk["AO"], Pk["gec"], Hk, Lk, Kk["ev"], ALT, UST, "C1", Pk["tarih"])
    tab = kol["tab"].copy()
    tab["x3"] = B7.b7_x3(Pk, tab)
    del kol, ALT, UST
    return u7_havuz_kur(Pk, tab)


def u7_esit_say(a: np.ndarray, b: np.ndarray) -> int:
    a = np.asarray(a); b = np.asarray(b)
    if a.shape != b.shape:
        return int(max(a.size, b.size))
    if a.dtype.kind in "fc" or b.dtype.kind in "fc":
        return int((~((a == b) | (np.isnan(a.astype(float)) & np.isnan(b.astype(float))))).sum())
    return int((a != b).sum())


U7_TAHMIN_TOL = 1e-12   # tahmin karşılaştırması: girdi birebir aynı, matris çarpımının toplama sırası bellek düzenine bağlı


def u7_tahmin_fark(a: np.ndarray, b: np.ndarray) -> int:
    a = np.asarray(a, float); b = np.asarray(b, float)
    if a.shape != b.shape:
        return int(max(a.size, b.size))
    return int((~((np.abs(a - b) <= U7_TAHMIN_TOL) | (np.isnan(a) & np.isnan(b)))).sum())


def u7_bellek_temizle(Pk) -> None:
    for a_ in [a_ for a_ in list(IA._IA_BELLEK) if Pk["_kimlik"] in a_]:
        IA._IA_BELLEK.pop(a_, None)


def u7_kesme(P, K, Hf, Lf, d: pd.DataFrame, havuz: pd.DataFrame, Xtam: pd.DataFrame,
             Ds: np.ndarray, Od: Dict[str, np.ndarray], Qd: Dict[str, np.ndarray]) -> Dict[str, Any]:
    """Not: bellek için tam panel dizilerden sonra bırakılır; her kesimde yeniden yüklenip kesilir (çağıran P'yi
    bu işlevden sonra kullanmamalı)."""
    tv = P["tarih"].to_numpy("datetime64[ns]")
    R: Dict[str, Any] = {"gecti": True}
    # geçici modeller (U19): Y-B 3 x 200 + Y-A, tam özelliklerle ABD eğitim satırlarında
    eg = d["egitim"].to_numpy(bool)
    Xa = Xtam[U7_OZ].to_numpy(float); ya = d["uydu"].to_numpy(bool)
    mB = u7_hgb(3, 200).fit(Xa[eg], ya[eg])
    mA = U7Loj().fit(Xa[eg], ya[eg])
    eB = float(np.percentile(u7_p1(mB, Xa[eg]), U7_YUZDELIK)); eA = float(np.percentile(u7_p1(mA, Xa[eg]), U7_YUZDELIK))
    pB = u7_p1(mB, Xa); pA = u7_p1(mA, Xa)
    rng = np.random.default_rng(U7_KES_TOHUM)
    tt = d["t"].to_numpy(np.int64)
    ornek = {}
    for kes in U7_KESIMLER:
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        aday = np.flatnonzero(tt <= c)
        ornek[kes] = np.sort(rng.choice(aday, min(U7_KES_N, len(aday)), replace=False))
    hep = np.unique(np.concatenate(list(ornek.values())))
    S_tam = u7_dizi(P, K, Hf, Lf, d.iloc[hep][["j", "t"]], U7_DIZI_UZUN)
    S_tam = {int(i): S_tam[k] for k, i in enumerate(hep)}
    del P, K, Hf, Lf
    gc.collect()
    for kes in U7_KESIMLER:
        t0 = time.time()
        u7_bellek_bekle()
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        P_, K_, H_, L_ = u7_abd_panel()
        Pk, Kk, Hk, Lk = u7_kesik_panel(P_, H_, L_, c)
        ev_fark = u7_esit_say(Kk["ev"], K_["ev"][:c + 1])
        for a_ in [a_ for a_ in list(IA._IA_BELLEK) if P_["_kimlik"] in a_]:
            IA._IA_BELLEK.pop(a_, None)
        del P_, K_, H_, L_
        gc.collect()
        r: Dict[str, Any] = {"kesim_satiri": c, "ev_fark": ev_fark}
        hk = u7_kesik_havuz(Pk, Kk, Hk, Lk)
        hk_k = hk[(~hk["acik"]) & (hk["x"] <= c)]
        ht_k = havuz[(~havuz["acik"]) & (havuz["x"] <= c)]
        a = set(map(tuple, hk_k[["j", "t", "g", "x"]].to_numpy().tolist()))
        b = set(map(tuple, ht_k[["j", "t", "g", "x"]].to_numpy().tolist()))
        rk = hk_k.sort_values(["j", "t"])["r"].to_numpy(); rt = ht_k.sort_values(["j", "t"])["r"].to_numpy()
        r["havuz_kapanmis"] = len(a)
        r["havuz_fark"] = len(a ^ b) + (u7_esit_say(rk, rt) if len(rk) == len(rt) else max(len(rk), len(rt)))
        Dk = Ds[Ds <= c]
        Ok = u7_olcu_hesap(Pk, Kk, Hk, Lk, hk, Dk)
        Qk = u7_beste(Ok, Kk["ev"], Dk)
        r["karar_gunu"] = int(len(Dk))
        r["olcu_fark"] = {ad: u7_esit_say(Ok[ad], Od[ad][:len(Dk)]) for ad in U7_OLCULER}
        r["beste_fark"] = {ad: u7_esit_say(Qk[ad], Qd[ad][:len(Dk)]) for ad in U7_OLCULER}
        ix = np.flatnonzero(tt <= c)
        dk = d.iloc[ix].reset_index(drop=True)
        oik = u7_olcu_bagla(dk, Dk, Ok, Qk)
        Xk = u7_ozellik_tablo(Pk, Kk, Hk, Lk, dk, hk, oik)
        Xk.assign(i=dk["i"].to_numpy()).to_parquet(u7_kesme_oz(kes), index=False)
        Xt = Xtam.iloc[ix].reset_index(drop=True)
        fo = {k_: u7_esit_say(Xk[k_].to_numpy(), Xt[k_].to_numpy()) for k_ in U7_OZ}
        r["islem"] = int(len(ix))
        r["ozellik_fark"] = {k_: v_ for k_, v_ in fo.items() if v_}
        so = ornek[kes]
        Sk = u7_dizi(Pk, Kk, Hk, Lk, d.iloc[so][["j", "t"]], U7_DIZI_UZUN)
        Sf = np.stack([S_tam[int(i)] for i in so])
        r["dizi_ornek"] = int(len(so)); r["dizi_fark"] = u7_esit_say(Sk, Sf)
        r["ornek_ozellik_fark"] = int(sum(u7_esit_say(Xk[k_].to_numpy()[np.searchsorted(ix, so)],
                                                       Xt[k_].to_numpy()[np.searchsorted(ix, so)]) for k_ in U7_OZ))
        Xkn = Xk[U7_OZ].to_numpy(float)
        pBk = u7_p1(mB, Xkn); pAk = u7_p1(mA, Xkn)
        r["tahmin_fark_YB"] = u7_tahmin_fark(pBk, pB[ix]); r["tahmin_fark_YA"] = u7_tahmin_fark(pAk, pA[ix])
        r["tahmin_en_buyuk_mutlak_fark"] = float(max(np.nanmax(np.abs(pBk - pB[ix])), np.nanmax(np.abs(pAk - pA[ix]))))
        pz = np.array(["ABD"] * len(ix))
        sBk, _, _ = u7_secilen(pBk, tt[ix], pz, eB); sBt, _, _ = u7_secilen(pB[ix], tt[ix], pz, eB)
        sAk, _, _ = u7_secilen(pAk, tt[ix], pz, eA); sAt, _, _ = u7_secilen(pA[ix], tt[ix], pz, eA)
        r["secilen_fark_YB"] = u7_esit_say(sBk, sBt); r["secilen_fark_YA"] = u7_esit_say(sAk, sAt)
        top = (r["ev_fark"] + r["havuz_fark"] + sum(r["olcu_fark"].values()) + sum(r["beste_fark"].values())
               + sum(fo.values()) + r["dizi_fark"] + r["tahmin_fark_YB"] + r["tahmin_fark_YA"] + r["secilen_fark_YB"]
               + r["secilen_fark_YA"])
        r["toplam_fark"] = int(top); r["sure_sn"] = round(time.time() - t0, 1)
        R[kes] = r
        R["gecti"] &= top == 0
        u7_bellek_temizle(Pk)
        del Pk, Kk, Hk, Lk, Ok, Qk, Xk, Sk
        gc.collect()
        u7_log.info("kesim %s: fark %d (%.0f sn)", kes, top, r["sure_sn"])
    return R


def u7_cmd_test() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("test")
    u7_sira_kontrol([(U7_VERI_JSON, "veri"), (U7_OLCU_JSON, "olcu")])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM}
    R["olcu_elle"] = u7_sent_olcu()
    R["olay_elle"] = u7_sent_olay()
    R["bagla"] = u7_sent_bagla()
    R["secilen"] = u7_sent_secilen()
    R["salinim"] = u7_sent_salinim()
    R["model"] = u7_sent_model()
    sent = all(R[k]["gecti"] for k in ("olcu_elle", "olay_elle", "bagla", "secilen", "salinim", "model"))
    u7_log.info("sentetik: %s", sent)
    u7_json_yaz(R, U7_TEST_JSON)
    u7_bellek_bekle()
    P, K, Hf, Lf = u7_abd_panel()
    # (20; 2) = islem_ham_C1 (fark 0)
    ALT, UST = B7.b7_bant(P["ACf"], P["gec"])
    kol = B7.b7_kol_kur(P["ACf"], P["AO"], P["gec"], Hf, Lf, K["ev"], ALT, UST, "C1", P["tarih"])
    del ALT, UST
    ham = pd.read_parquet(B7.b7_ham_pq("C1"))
    a = list(map(tuple, kol["tab"][["j", "t", "g", "x", "acik"]].to_numpy().tolist()))
    b = list(map(tuple, ham[["j", "t", "g", "x", "acik"]].to_numpy().tolist()))
    R["c1_esitlik"] = {"islem": len(a), "islem_ham_C1": len(b), "fark": len(set(a) ^ set(b)) + abs(len(a) - len(b)),
                       "gecti": a == b}
    del kol
    gc.collect()
    # Ç387 34 özelliği: C2 ana tablo + C2 havuzu -> t7m/ozellik.parquet (fark 0)
    c2 = M7.m7_islem_oku()
    oz387 = pd.read_parquet(M7.M7_OZ_PQ)
    D34 = u7_oz34(P, K, Hf, Lf, c2[["j", "t"]], c2[["j", "t", "x", "r", "sure", "acik"]])
    fk = {k_: u7_esit_say(D34[k_].to_numpy(), oz387[k_].to_numpy()) for k_ in M7.M7_OZ}
    R["c387_esitlik"] = {"islem": int(len(c2)), "fark": {k_: v_ for k_, v_ in fk.items() if v_},
                         "gecti": bool(len(D34) == len(oz387) and sum(fk.values()) == 0)}
    del c2, oz387, D34
    gc.collect()
    u7_json_yaz(R, U7_TEST_JSON)
    # tam özellikler + kesme
    d = u7_birim("ABD")
    havuz = pd.read_parquet(U7_HAVUZ["ABD"])
    Ds, Od, Qd = u7_olcu_yukle("ABD")
    oi = pd.read_parquet(U7_OLCU_ISLEM["ABD"])
    Xtam = u7_ozellik_tablo(P, K, Hf, Lf, d, havuz, oi)
    Xtam.assign(i=d["i"].to_numpy()).to_parquet(U7_TEST_OZ, index=False)
    R["kesme"] = u7_kesme(P, K, Hf, Lf, d, havuz, Xtam, Ds, Od, Qd)
    del P, K, Hf, Lf
    R["sentetik_gecti"] = bool(sent)
    R["gecti"] = bool(sent and R["c1_esitlik"]["gecti"] and R["c387_esitlik"]["gecti"] and R["kesme"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    u7_json_yaz(R, U7_TEST_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: KEŞİF (U8 - U10)
def u7_kesif_tablo(d: pd.DataFrame, oi: pd.DataFrame) -> pd.DataFrame:
    f = d["fark"].to_numpy(float); r = d["r"].to_numpy(float); uy = d["uydu"].to_numpy(bool)
    yil = pd.to_datetime(d["giris_gunu"]).dt.year.to_numpy()
    satir = []
    for ad in U7_OLCULER:
        q = oi["q_" + ad].to_numpy()
        ort5 = [float(np.mean(f[q == k])) if (q == k).any() else np.nan for k in range(5)]
        from scipy.stats import spearmanr
        rho = float(spearmanr(np.arange(5), ort5).correlation) if np.all(np.isfinite(ort5)) else np.nan
        for yon in U7_YONLER:
            uc = q == (4 if yon == "yuksek" else 0)
            ot = ~uc
            Dy = {}
            for y in U7_KESIF_YILLAR:
                my = yil == y
                Dy[y] = float(f[uc & my].mean() - f[ot & my].mean()) if (uc & my).any() and (ot & my).any() else np.nan
            satir.append({
                "aday": f"{ad}:{yon}", "olcu": ad, "yon": yon, "n_uc": int(uc.sum()), "n_otekiler": int(ot.sum()),
                "uydu_uc": float(uy[uc].mean()) if uc.any() else np.nan, "uydu_otekiler": float(uy[ot].mean()),
                "kazanan_uc": float(np.mean(r[uc] > 0)) if uc.any() else np.nan, "kazanan_otekiler": float(np.mean(r[ot] > 0)),
                "r_ort_uc": float(r[uc].mean()) if uc.any() else np.nan, "r_ort_otekiler": float(r[ot].mean()),
                "esli_uc": float(f[uc].mean()) if uc.any() else np.nan, "esli_otekiler": float(f[ot].mean()),
                "r_le_eksi20_uc": float(np.mean(r[uc] <= -0.2)) if uc.any() else np.nan,
                "r_le_eksi20_otekiler": float(np.mean(r[ot] <= -0.2)),
                "r_ge_arti20_uc": float(np.mean(r[uc] >= 0.2)) if uc.any() else np.nan,
                "r_ge_arti20_otekiler": float(np.mean(r[ot] >= 0.2)),
                "D": float(f[uc].mean() - f[ot].mean()) if uc.any() else np.nan,
                "D_yil": {str(k): v for k, v in Dy.items()},
                "D_pozitif_yil": int(sum(1 for v in Dy.values() if np.isfinite(v) and v > 0)),
                "tekduzelik_rho": rho if yon == "yuksek" else (-rho if np.isfinite(rho) else np.nan),
                "besli_esli_ort": ort5})
    T = pd.DataFrame(satir)
    T["sart_yil"] = T["D_pozitif_yil"] >= U7_SECIM_YIL_MIN
    T["sart_uydu"] = T["uydu_uc"] > T["uydu_otekiler"]
    T["sart_n"] = T["n_uc"] >= U7_SECIM_N_MIN
    T["sartlar"] = T["sart_yil"] & T["sart_uydu"] & T["sart_n"]
    return T


def u7_secim(T: pd.DataFrame) -> Dict[str, Any]:
    uy = T[T["sartlar"]]
    if len(uy):
        s = uy.sort_values("D", ascending=False, kind="stable").iloc[0]
        return {"aday": s["aday"], "olcu": s["olcu"], "yon": s["yon"], "D": float(s["D"]), "sartlari_sagladi": True,
                "sart_saglayan_aday_sayisi": int(len(uy))}
    s = T.sort_values("D", ascending=False, kind="stable").iloc[0]
    return {"aday": s["aday"], "olcu": s["olcu"], "yon": s["yon"], "D": float(s["D"]), "sartlari_sagladi": False,
            "sart_saglayan_aday_sayisi": 0, "not": "şartı sağlayan aday yok; D'si en yüksek aday (U9)"}


def u7_uc_maske(oi: pd.DataFrame, olcu: str, yon: str) -> np.ndarray:
    return oi["q_" + olcu].to_numpy() == (4 if yon == "yuksek" else 0)


def u7_cmd_kesif() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("kesif")
    u7_sira_kontrol([(U7_VERI_JSON, "veri"), (U7_OLCU_JSON, "olcu"), (U7_TEST_JSON, "test")])
    t0 = time.time()
    d = u7_birim("ABD"); oi = pd.read_parquet(U7_OLCU_ISLEM["ABD"])
    if not np.array_equal(oi["i"].to_numpy(), d["i"].to_numpy()):
        raise U7Hata("ölçü tablosu birimle hizalı değil")
    k = d["kesif"].to_numpy(bool)
    dk = d[k].reset_index(drop=True); ok_ = oi[k].reset_index(drop=True)
    T = u7_kesif_tablo(dk, ok_)
    T.to_parquet(U7_KESIF_PQ, index=False)
    sec = u7_secim(T)
    u7_log.info("M* = %s", sec)
    # tür kontrolü (keşif sütunu)
    u7_bellek_bekle()
    P, K, Hf, Lf = u7_abd_panel()
    rg = u7_rastgele_gun(P, K, u7_isaret("ABD"), dk, U7_TUR_TOHUM)
    rg.to_parquet(U7_TUR_KESIF_PQ, index=False)
    uc = u7_uc_maske(ok_, sec["olcu"], sec["yon"])
    tur = u7_tur_payi(dk["fark"].to_numpy(float), rg["fark"].to_numpy(float), uc)
    tur["rastgele_gun_sayim"] = {"islem": int(len(rg)), "gun_bulunan": int(rg["var"].sum()),
                                 "cikis_gecersiz": int(rg["cikis_gecersiz"].sum()), "x3": int(rg["x3"].sum()),
                                 "esli": int(np.isfinite(rg["fark"].to_numpy()).sum())}
    # K11: M* UÇ n ve D bağımsız kısa kodla (parquet'lerden)
    a = pd.read_parquet(U7_BIRIM["ABD"], columns=["i", "giris_gunu", "r", "es_ort"])
    b = pd.read_parquet(U7_OLCU_ISLEM["ABD"], columns=["i", "q_" + sec["olcu"]])
    m = a.merge(b, on="i")
    m = m[(m["giris_gunu"] >= "2014-01-02") & (m["giris_gunu"] <= "2019-12-31")]
    hedef = 4 if sec["yon"] == "yuksek" else 0
    g = (m["r"] - m["es_ort"]).groupby(m["q_" + sec["olcu"]] == hedef).mean()
    yu = {"uc_n": int((m["q_" + sec["olcu"]] == hedef).sum()), "D": float(g.get(True) - g.get(False))}
    yu["esit"] = bool(yu["uc_n"] == int(T.loc[T["aday"] == sec["aday"], "n_uc"].iloc[0])
                      and abs(yu["D"] - sec["D"]) < 1e-12)
    R = {"zaman": u7_simdi(), "surum": U7_SURUM, "n_kesif": int(k.sum()),
         "tablo": T.drop(columns=["besli_esli_ort"]).to_dict("records"),
         "besli_esli_ort": dict(zip(T["aday"], T["besli_esli_ort"])), "M_yildiz": sec, "tur_kontrolu_kesif": tur,
         "yeniden_uretim": yu, "sure_sn": round(time.time() - t0, 1), "gecti": bool(yu["esit"])}
    u7_json_yaz(R, U7_KESIF_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: ÖZELLİK
def u7_cmd_ozellik() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("ozellik")
    u7_sira_kontrol([(U7_VERI_JSON, "veri"), (U7_OLCU_JSON, "olcu"), (U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif")])
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM}
    for pazar in ("ABD", "AVR"):
        u7_bellek_bekle()
        P, K, Hf, Lf = u7_panel(pazar)
        d = u7_birim(pazar); havuz = pd.read_parquet(U7_HAVUZ[pazar]); oi = pd.read_parquet(U7_OLCU_ISLEM[pazar])
        X = u7_ozellik_tablo(P, K, Hf, Lf, d, havuz, oi)
        out = pd.concat([d[["i", "pazar", "j", "t", "kesif", "egitim", "dog", "ic", "sinama"]].reset_index(drop=True),
                         X.reset_index(drop=True)], axis=1)
        out.to_parquet(U7_OZ_PQ[pazar], index=False)
        r_: Dict[str, Any] = {"n": int(len(out)), "nan_payi": {k_: float(np.mean(~np.isfinite(X[k_].to_numpy())))
                                                                for k_ in U7_OZ}}
        if pazar == "ABD":
            tz = pd.read_parquet(U7_TEST_OZ)
            r_["test_tablosuyla_fark"] = int(sum(u7_esit_say(tz[k_].to_numpy(), X[k_].to_numpy()) for k_ in U7_OZ))
        del X
        gc.collect()
        u7_bellek_bekle()
        S = u7_dizi(P, K, Hf, Lf, d[["j", "t"]], U7_DIZI_UZUN, yol=U7_DIZI[pazar])
        r_["dizi_sekil"] = list(S.shape)
        r_["dizi_nan_payi_son120"] = float(np.mean(~np.isfinite(np.asarray(S[:2000, -U7_DIZI_KISA:, :]))))
        del S, P, K, Hf, Lf
        gc.collect()
        R[pazar] = r_
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = bool(R["ABD"].get("test_tablosuyla_fark", 1) == 0)
    u7_json_yaz(R, U7_OZ_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: EĞİT
def u7_veri(pazar: str = "ABD") -> Dict[str, Any]:
    oz = pd.read_parquet(U7_OZ_PQ[pazar])
    d = u7_birim(pazar)
    if not np.array_equal(oz["i"].to_numpy(), d["i"].to_numpy()):
        raise U7Hata("özellik tablosu birimle hizalı değil")
    X = oz[U7_OZ].to_numpy(float)
    return {"oz": oz, "d": d, "X": X, "y": d["uydu"].to_numpy(bool), "egit": d["egitim"].to_numpy(bool),
            "dog": d["dog"].to_numpy(bool), "ic": d["ic"].to_numpy(bool), "sin": d["sinama"].to_numpy(bool),
            "kesif": d["kesif"].to_numpy(bool), "t": d["t"].to_numpy(np.int64),
            "ay": pd.to_datetime(d["giris_gunu"]).dt.to_period("M").astype("int64").to_numpy(),
            "S": np.load(U7_DIZI[pazar], mmap_mode="r")}


def u7_egit_B(X, y, ic, dog, egit, ayar: Optional[Tuple[int, int]] = None, tohum: int = U7_TOHUM) -> Dict[str, Any]:
    izg: Dict[str, float] = {}
    ic_model = None
    if ayar is None:
        modeller = {}
        for dp, it in U7_IZGARA:
            m = u7_hgb(dp, it, tohum).fit(X[ic], y[ic])
            izg[f"{dp}x{it}"] = u7_logkayip(y[dog], u7_p1(m, X[dog]))
            modeller[(dp, it)] = m
        ayar = min(U7_IZGARA, key=lambda a: izg[f"{a[0]}x{a[1]}"])
        ic_model = modeller[ayar]
    m = u7_hgb(ayar[0], ayar[1], tohum).fit(X[egit], y[egit])
    pe = u7_p1(m, X[egit])
    return {"model": m, "ic_model": ic_model, "ayar": ayar, "izgara_log_kayip": izg,
            "esik": float(np.percentile(pe, U7_YUZDELIK)), "pe": pe}


def u7_tahmin(MOD: Dict[str, Any], ad: str, V: Dict[str, Any], torch=None, idx: Optional[np.ndarray] = None
              ) -> np.ndarray:
    X = V["X"]
    idx = np.arange(len(X)) if idx is None else idx
    if ad == "Y-C":
        return MOD["Y-C"]["model"].olasilik(torch, V["S"], X, idx)
    return u7_p1(MOD[ad]["model"], X[idx])


def u7_egitim_tablosu(V: Dict[str, Any], p: np.ndarray, esik: float, B: int, tohum: int) -> Dict[str, Any]:
    """Eğitim dönemi (iç örneklem) tablosu: SEÇİLEN U14 kuralıyla (yalnız giriş <= 2019 işlemlerin tahminleri)."""
    d = V["d"]
    k = V["kesif"]
    sec_k, _, _ = u7_secilen(p[k], V["t"][k], np.array(["ABD"] * int(k.sum())), esik)
    sec = np.zeros(len(d), bool); sec[np.flatnonzero(k)] = sec_k
    eg = V["egit"]
    de = d[eg]
    s = sec[eg]
    ki = u7_karar_ab(de["uydu"].to_numpy(bool), de["fark"].to_numpy(float), de["r"].to_numpy(float), s,
                     np.array(["ABD"] * int(eg.sum())), de["giris_gunu"].to_numpy(), B, tohum)
    r = de["r"].to_numpy(float); su = de["sure"].to_numpy(float); uy = de["uydu"].to_numpy(bool)
    return {"karar": ki, "mutlak": {"SECILEN": u7_mutlak(r[s], su[s], uy[s]), "SECILMEYEN": u7_mutlak(r[~s], su[~s], uy[~s]),
                                    "TUMU": u7_mutlak(r, su, uy)}}


def u7_kural_i(oz: pd.DataFrame) -> np.ndarray:
    n = oz["g250_n"].to_numpy(); kz = oz["g250_kaz"].to_numpy()
    with np.errstate(invalid="ignore"):
        return (n >= 3) & (kz >= 2.0 / 3.0 - 1e-12)


def u7_besli_tablo(x: np.ndarray, uy, r, f) -> List[Dict[str, Any]]:
    m = np.isfinite(x)
    out = []
    if m.sum() < 5:
        return out
    qs = np.percentile(x[m], [20, 40, 60, 80])
    q = np.where(m, np.searchsorted(qs, x, "right"), -1)
    for k in range(5):
        s = q == k
        out.append({"besli": k, "n": int(s.sum()), "uydu": float(uy[s].mean()) if s.any() else None,
                    "r_ort": float(r[s].mean()) if s.any() else None, "esli": float(f[s].mean()) if s.any() else None,
                    "r_le_eksi20": float(np.mean(r[s] <= -0.2)) if s.any() else None,
                    "r_ge_arti20": float(np.mean(r[s] >= 0.2)) if s.any() else None})
    return out


def u7_cmd_egit() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("egit")
    u7_sira_kontrol([(U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif"), (U7_OZ_JSON, "ozellik")])
    t0 = time.time()
    u7_bellek_bekle()
    V = u7_veri("ABD")
    X, y, egit, ic, dog = V["X"], V["y"], V["egit"], V["ic"], V["dog"]
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM, "n_egitim": int(egit.sum()), "n_ic": int(ic.sum()),
                         "n_dogrulama": int(dog.sum()), "uydu_payi_ic": float(y[ic].mean()),
                         "uydu_payi_dogrulama": float(y[dog].mean()), "uydu_payi_egitim": float(y[egit].mean())}
    R["dogrulama_log_kayip_sabit"] = u7_logkayip(y[dog], np.full(int(dog.sum()), y[ic].mean()))
    MOD: Dict[str, Any] = {}
    eB = u7_egit_B(X, y, ic, dog, egit)
    MOD["Y-B"] = {"model": eB["model"], "esik_egitim": eB["esik"], "ayar": list(eB["ayar"])}
    R["Y-B"] = {"ayar": list(eB["ayar"]), "izgara_dogrulama_log_kayip": eB["izgara_log_kayip"],
                "dogrulama_log_kayip": eB["izgara_log_kayip"][f"{eB['ayar'][0]}x{eB['ayar'][1]}"],
                "esik_egitim": eB["esik"]}
    u7_log.info("Y-B ayar %s ızgara %s", eB["ayar"], eB["izgara_log_kayip"])
    from sklearn.inspection import permutation_importance
    pi = permutation_importance(eB["ic_model"], X[dog], y[dog].astype(int), scoring="neg_log_loss",
                                n_repeats=U7_PI_TEKRAR, random_state=U7_PI_TOHUM, n_jobs=1)
    o = np.argsort(-pi.importances_mean)
    R["Y-B"]["permutasyon_onemi_dogrulama_ilk15"] = [
        {"ozellik": U7_OZ[k], "log_kayip_artisi": float(pi.importances_mean[k]), "sapma": float(pi.importances_std[k])}
        for k in o[:15]]
    R["Y-B"]["permutasyon_onemi_dogrulama_tum"] = {U7_OZ[k]: float(pi.importances_mean[k]) for k in o}
    eA_ic = U7Loj().fit(X[ic], y[ic])
    R["Y-A"] = {"dogrulama_log_kayip": u7_logkayip(y[dog], eA_ic.predict_proba1(X[dog]))}
    mA = U7Loj().fit(X[egit], y[egit])
    MOD["Y-A"] = {"model": mA, "esik_egitim": float(np.percentile(mA.predict_proba1(X[egit]), U7_YUZDELIK))}
    R["Y-A"]["esik_egitim"] = MOD["Y-A"]["esik_egitim"]
    torch = u7_torch()
    if torch is None:
        R["Y-C"] = {"durum": "UYGULANAMADI (torch kurulamadı)"}
    else:
        u7_bellek_bekle()
        eC = u7_lstm_kur(torch, V["S"], X, y.astype(np.float32), egit, ic, dog)
        if eC["durum"] == "eğitildi":
            pe = eC["model"].olasilik(torch, V["S"], X, np.flatnonzero(egit))
            MOD["Y-C"] = {"model": eC["model"], "esik_egitim": float(np.percentile(pe, U7_YUZDELIK)), "L": eC["L"],
                          "tur": eC["tur"]}
            R["Y-C"] = {"durum": "eğitildi", "L": eC["L"], "tur": eC["tur"], "bilgi": eC["bilgi"],
                        "dogrulama_log_kayip": eC["bilgi"].get("dogrulama_log_kayip_topluluk"),
                        "esik_egitim": MOD["Y-C"]["esik_egitim"],
                        "not": "L 120 ise 45 dakika sınırı nedeniyle (U13)" if eC["L"] != U7_DIZI_UZUN else ""}
        else:
            R["Y-C"] = {"durum": eC["durum"]}
    # eğitim dönemi tabloları (ezber göstergesi) + makinesiz taban
    R["egitim_tablolari"] = {}
    for ad in ("Y-B", "Y-A", "Y-C"):
        if ad not in MOD:
            continue
        p = np.full(len(X), np.nan)
        ki = np.flatnonzero(V["kesif"])
        p[ki] = u7_tahmin(MOD, ad, V, torch, ki)
        R["egitim_tablolari"][ad] = u7_egitim_tablosu(V, p, MOD[ad]["esik_egitim"], U7_B, U7_BOOT_TOHUM)
    KS = u7_joku(U7_KESIF_JSON)["M_yildiz"]
    oiA = pd.read_parquet(U7_OLCU_ISLEM["ABD"])
    eg = egit
    de = V["d"][eg]
    tab_taban = {}
    for ad, msk in (("M*_UC", u7_uc_maske(oiA, KS["olcu"], KS["yon"])), ("C387_kural_i", u7_kural_i(V["oz"]))):
        s = msk[eg]
        tab_taban[ad] = u7_karar_ab(de["uydu"].to_numpy(bool), de["fark"].to_numpy(float), de["r"].to_numpy(float), s,
                                    np.array(["ABD"] * int(eg.sum())), de["giris_gunu"].to_numpy(), U7_B, U7_BOOT_TOHUM)
    R["egitim_makinesiz_taban"] = tab_taban
    # en önemli 5 özelliğin beşte bir tabloları (eğitim; bilgi)
    ilk5 = [x_["ozellik"] for x_ in R["Y-B"]["permutasyon_onemi_dogrulama_ilk15"][:5]]
    R["egitim_ilk5_besli"] = {k_: u7_besli_tablo(V["oz"].loc[eg, k_].to_numpy(float), de["uydu"].to_numpy(bool),
                                                 de["r"].to_numpy(float), de["fark"].to_numpy(float)) for k_ in ilk5}
    # kesme: son modellerin tahminleri / SEÇİLEN kesik özelliklerle aynı
    kes: Dict[str, Any] = {"gecti": True}
    for ks in U7_KESIMLER:
        Xk = pd.read_parquet(u7_kesme_oz(ks))
        ix = Xk["i"].to_numpy()
        fr = {}
        for ad in ("Y-B", "Y-A"):
            pk = u7_p1(MOD[ad]["model"], Xk[U7_OZ].to_numpy(float)); pt = u7_p1(MOD[ad]["model"], X[ix])
            sk, _, _ = u7_secilen(pk, V["t"][ix], np.array(["ABD"] * len(ix)), MOD[ad]["esik_egitim"])
            st, _, _ = u7_secilen(pt, V["t"][ix], np.array(["ABD"] * len(ix)), MOD[ad]["esik_egitim"])
            fr[ad] = {"tahmin_fark": u7_tahmin_fark(pk, pt), "secilen_fark": u7_esit_say(sk, st),
                      "tahmin_en_buyuk_mutlak_fark": float(np.nanmax(np.abs(pk - pt)))}
            kes["gecti"] &= fr[ad]["tahmin_fark"] == 0 and fr[ad]["secilen_fark"] == 0
        kes[ks] = fr
    R["kesme_son_modeller"] = kes
    with open(U7_MODEL, "wb") as f:
        pickle.dump(MOD, f)
    R["model_sha256"] = u7_sha(U7_MODEL)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = bool(kes["gecti"])
    u7_json_yaz(R, U7_EGIT_JSON)
    return R


class _U7Unpickler(pickle.Unpickler):
    """Model dosyası `python iz_ara7_uyum.py egit` ile yazıldığında sınıflar '__main__' adıyla saklanır; bu yükleyici
    U7Loj / U7LSTM'i hangi adla içe aktarılırsa aktarılsın bu modülden çözer."""

    def find_class(self, module, name):
        if module in ("__main__", "iz_ara7_uyum") and name in ("U7Loj", "U7LSTM"):
            return globals()[name]
        return super().find_class(module, name)


def u7_modeller() -> Dict[str, Any]:
    if not os.path.exists(U7_MODEL):
        raise U7Hata("önce `egit`")
    with open(U7_MODEL, "rb") as f:
        return _U7Unpickler(f).load()


# ------------------------------------------------------------------ KOMUT: PLASEBO / KALİBRASYON (U17 - U18)
def u7_karistir_uclu(V: Dict[str, Any], rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(UYDU, eşli fark, r) üçlüsü bütün ABD işlemlerinde aynı giriş ayı içinde birlikte karıştırılır."""
    ay = V["ay"]
    n = len(ay)
    base = np.argsort(ay, kind="stable")
    perm = np.lexsort((rng.random(n), ay))
    src = np.empty(n, np.int64); src[base] = perm
    d = V["d"]
    return (d["uydu"].to_numpy(bool)[src], d["fark"].to_numpy(float)[src], d["r"].to_numpy(float)[src])


def u7_yeniden(ad: str, MOD: Dict[str, Any], V: Dict[str, Any], ys: np.ndarray, torch) -> Tuple[np.ndarray, float]:
    """Seçili ayarla yeniden eğit; BÜTÜN ABD işlemlerine tahmin ve eğitim eşiği."""
    X, egit, ic, dog = V["X"], V["egit"], V["ic"], V["dog"]
    if ad == "Y-B":
        e = u7_egit_B(X, ys, ic, dog, egit, ayar=tuple(MOD["Y-B"]["ayar"]))
        return u7_p1(e["model"], X), e["esik"]
    eC = u7_lstm_kur(torch, V["S"], X, ys.astype(np.float32), egit, ic, dog,
                     sabit={"L": MOD["Y-C"]["L"], "tur": MOD["Y-C"]["tur"]})
    if eC["durum"] != "eğitildi":
        raise U7Hata("Y-C plasebo eğitimi süre sınırını aştı")
    p = eC["model"].olasilik(torch, V["S"], X)
    return p, float(np.percentile(p[egit], U7_YUZDELIK))


def u7_b_abd(V: Dict[str, Any], p: np.ndarray, esik: float, uy, f, r, B: int, tohum: int) -> Dict[str, Any]:
    sec, _, _ = u7_secilen(p, V["t"], np.array(["ABD"] * len(p)), esik)
    sin = V["sin"]
    ki = u7_karar_ab(uy[sin], f[sin], r[sin], sec[sin], np.array(["ABD"] * int(sin.sum())),
                     V["d"]["giris_gunu"].to_numpy()[sin], B, tohum)
    return {"b": ki["b"], "a": ki["a"], "n_sec": ki["n_sec"]}


def u7_cmd_plasebo() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("plasebo")
    u7_sira_kontrol([(U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif"), (U7_OZ_JSON, "ozellik"), (U7_EGIT_JSON, "egit")])
    t0 = time.time()
    u7_bellek_bekle()
    V = u7_veri("ABD"); MOD = u7_modeller()
    torch = u7_torch() if "Y-C" in MOD else None
    R: Dict[str, Any] = {"zaman": u7_simdi(), "surum": U7_SURUM, "B": U7_B_PL}
    for mi, ad in enumerate(("Y-B", "Y-C")):
        if ad not in MOD:
            R[ad] = {"durum": "UYGULANAMADI"}
            continue
        tm = time.time()
        say_b = 0; say_a = 0; n_sec = []
        for k in range(U7_PL_TEKRAR[ad]):
            rng = np.random.default_rng(U7_PL_TOHUM + 100 * mi + k)
            uy, f, r = u7_karistir_uclu(V, rng)
            p, esik = u7_yeniden(ad, MOD, V, uy, torch)
            o = u7_b_abd(V, p, esik, uy, f, r, U7_B_PL, U7_PL_TOHUM + 100 * mi + k)
            say_b += int(o["b"]); say_a += int(o["a"]); n_sec.append(o["n_sec"])
            u7_log.info("plasebo %s %d: (b) birikimli %d", ad, k, say_b)
        pay = say_b / U7_PL_TEKRAR[ad]
        R[ad] = {"tekrar": U7_PL_TEKRAR[ad], "b_evet_sayisi": say_b, "b_evet_payi": pay, "a_evet_sayisi": say_a,
                 "temiz": bool(pay <= U7_PL_PAY), "secilen_n_ortanca": float(np.median(n_sec)),
                 "sure_sn": round(time.time() - tm, 1)}
        u7_json_yaz(R, U7_PL_JSON)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["gecti"] = True
    u7_json_yaz(R, U7_PL_JSON)
    return R


def u7_cmd_kalibrasyon() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("kalibrasyon")
    u7_sira_kontrol([(U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif"), (U7_OZ_JSON, "ozellik"), (U7_EGIT_JSON, "egit")])
    t0 = time.time()
    u7_bellek_bekle()
    V = u7_veri("ABD"); MOD = u7_modeller()
    oi = pd.read_parquet(U7_OLCU_ISLEM["ABD"])
    qv = oi["q_verim"].to_numpy()
    kapsam_alan = V["egit"] | V["sin"]
    hedef = (qv == 0)
    kapsama = float(hedef[kapsam_alan].mean())
    besli = [0]
    if kapsama < U7_KAL_KAPSAMA:
        hedef = (qv == 0) | (qv == 1); besli = [0, 1]
    hedef &= kapsam_alan
    say = 0; n_sec = []
    for k in range(U7_KAL_TEKRAR):
        rng = np.random.default_rng(U7_KAL_TOHUM + k)
        uy, f, r = u7_karistir_uclu(V, rng)
        f = f + U7_KAL_GOM * hedef; r = r + U7_KAL_GOM * hedef
        aday = np.flatnonzero(hedef & ~uy)
        cev = aday[rng.random(len(aday)) < U7_KAL_UYDU]
        uy = uy.copy(); uy[cev] = True
        p, esik = u7_yeniden("Y-B", MOD, V, uy, None)
        o = u7_b_abd(V, p, esik, uy, f, r, U7_B_PL, U7_KAL_TOHUM + k)
        say += int(o["b"]); n_sec.append(o["n_sec"])
        u7_log.info("kalibrasyon %d: yakalanan birikimli %d", k, say)
    R = {"zaman": u7_simdi(), "surum": U7_SURUM, "tekrar": U7_KAL_TEKRAR, "gom": U7_KAL_GOM, "uydu_cevir": U7_KAL_UYDU,
         "beste_birler": besli, "kapsama_payi_en_dusuk_beste": kapsama,
         "kapsama_payi_kullanilan": float(hedef[kapsam_alan].mean()),
         "kapsama_payi_egitim": float(hedef[V["egit"]].mean()), "kapsama_payi_sinama": float(hedef[V["sin"]].mean()),
         "yakalanan": say, "tamam": bool(say >= U7_KAL_GEREK), "secilen_n_ortanca": float(np.median(n_sec)),
         "sure_sn": round(time.time() - t0, 1), "gecti": True}
    u7_json_yaz(R, U7_KAL_JSON)
    return R


# ------------------------------------------------------------------ KOMUT: MÜHÜR
def u7_cmd_muhur() -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("muhur")
    gerek = [(U7_VERI_JSON, "veri"), (U7_OLCU_JSON, "olcu"), (U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif"),
             (U7_OZ_JSON, "ozellik"), (U7_EGIT_JSON, "egit"), (U7_PL_JSON, "plasebo"), (U7_KAL_JSON, "kalibrasyon")]
    u7_sira_kontrol(gerek)
    if os.path.exists(U7_KOS_KILIT):
        raise U7Hata("kos koşmuş; mühür yeniden yazılamaz")
    KS = u7_joku(U7_KESIF_JSON); EG = u7_joku(U7_EGIT_JSON); TS = u7_joku(U7_TEST_JSON)
    dosyalar = [U7_MODEL, U7_BIRIM["ABD"], U7_BIRIM["AVR"], U7_HAVUZ["ABD"], U7_HAVUZ["AVR"], U7_OLCU_NPZ["ABD"],
                U7_OLCU_NPZ["AVR"], U7_OLCU_ISLEM["ABD"], U7_OLCU_ISLEM["AVR"], U7_OZ_PQ["ABD"], U7_OZ_PQ["AVR"],
                U7_DIZI["ABD"], U7_DIZI["AVR"], U7_KESIF_PQ, U7_TUR_KESIF_PQ, U7_AVR_ES, U7_AVR_ISARET, U7_AVR_HL]
    M = {"surum": U7_SURUM, "on_kayit": U7_ON_KAYIT, "zaman": u7_simdi(),
         "kod_sha256": u7_sha(U7_KOD_DOSYA), "kontrol_sha256": u7_sha(U7_KONTROL),
         "test_sha256": u7_sha(os.path.join(U7_KOD_DIZIN, "test_iz_ara7_uyum.py"))
         if os.path.exists(os.path.join(U7_KOD_DIZIN, "test_iz_ara7_uyum.py")) else None,
         "dosya_sha256": {os.path.relpath(y, U7_IA_SCR): u7_sha(y) for y in dosyalar},
         "olcu_listesi": U7_OLCULER, "ozellik_listesi": U7_OZ,
         "test": {"gecti": TS["gecti"], "sentetik_gecti": TS.get("sentetik_gecti"),
                  "c1_esitlik": TS["c1_esitlik"], "c387_esitlik": TS["c387_esitlik"],
                  "kesme": {k: (v if k == "gecti" else {kk: vv for kk, vv in v.items()
                                                         if kk in ("toplam_fark", "islem", "karar_gunu", "dizi_ornek",
                                                                   "havuz_kapanmis")})
                            for k, v in TS["kesme"].items()}},
         "kesif": {"n_kesif": KS["n_kesif"], "tablo": KS["tablo"], "M_yildiz": KS["M_yildiz"],
                   "tur_kontrolu_kesif": KS["tur_kontrolu_kesif"], "yeniden_uretim": KS["yeniden_uretim"]},
         "egit": {k: EG.get(k) for k in ("n_egitim", "n_ic", "n_dogrulama", "uydu_payi_ic", "uydu_payi_dogrulama",
                                         "dogrulama_log_kayip_sabit", "Y-B", "Y-A", "Y-C", "kesme_son_modeller",
                                         "model_sha256")},
         "plasebo": u7_joku(U7_PL_JSON), "kalibrasyon": u7_joku(U7_KAL_JSON),
         "veri": u7_joku(U7_VERI_JSON)}
    if isinstance(M["egit"].get("Y-B"), dict):
        M["egit"]["Y-B"] = {k: v for k, v in M["egit"]["Y-B"].items() if k != "permutasyon_onemi_dogrulama_tum"}
    u7_json_yaz(M, U7_MUHUR)
    return {"muhur": U7_MUHUR, "kod_sha256": M["kod_sha256"], "M_yildiz": KS["M_yildiz"], "gecti": True}


# ------------------------------------------------------------------ KOMUT: KOŞ (AŞAMA 2; TEK KEZ)
def u7_git(*arg) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", U7_REPO] + list(arg), capture_output=True)


def u7_muhur_dogrula(commit: Optional[str]) -> Dict[str, Any]:
    if not commit:
        raise U7Hata("kos için mühür commit kimliği gerekir: kos --muhur <commit>")
    if os.path.exists(U7_KOS_KILIT):
        raise U7Hata("kos daha önce koştu (kos_yapildi.txt); ikinci koşu yok")
    if not os.path.exists(U7_MUHUR):
        raise U7Hata("mühür dosyası yok")
    if u7_git("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
        raise U7Hata(f"commit bulunamadı: {commit}")
    g = u7_git("show", f"{commit}:{U7_MUHUR_REL}")
    if g.returncode != 0:
        raise U7Hata(f"mühür dosyası {commit} commit'inde yok")
    with open(U7_MUHUR, "rb") as f:
        simdi = f.read()
    if g.stdout != simdi:
        raise U7Hata("mühür dosyası commit'tekinden farklı")
    M = json.loads(simdi.decode("utf-8"))
    if M.get("kod_sha256") != u7_sha(U7_KOD_DOSYA):
        raise U7Hata("kod mühürden sonra değişmiş (kod_sha256 farklı)")
    if M.get("kontrol_sha256") != u7_sha(U7_KONTROL):
        raise U7Hata("kontrol dosyası mühürden sonra değişmiş")
    for rel, sha in M.get("dosya_sha256", {}).items():
        y = os.path.join(U7_IA_SCR, rel)
        if not os.path.exists(y) or u7_sha(y) != sha:
            raise U7Hata(f"mühürlü dosya değişmiş ya da yok: {rel}")
    return M


def u7_kos_pazar_hazirla(pazar: str, MOD: Dict[str, Any], torch, KS: Dict[str, Any]) -> Dict[str, Any]:
    V = u7_veri(pazar)
    oi = pd.read_parquet(U7_OLCU_ISLEM[pazar])
    p = {}
    for ad in U7_MODELLER:
        if ad in MOD:
            p[ad] = u7_tahmin(MOD, ad, V, torch)
    V["oi"] = oi
    V["p"] = p
    V["uc"] = u7_uc_maske(oi, KS["olcu"], KS["yon"])
    return V


def u7_kos_cekirdek(Z: Dict[str, Dict[str, Any]], MOD: Dict[str, Any], KS: Dict[str, Any], TAB: pd.DataFrame,
                    PL: Dict[str, Any], KAL: Dict[str, Any], EG: Dict[str, Any], panel_fn, B: int = U7_B,
                    sira: int = U7_SIRALAMA, torch=None) -> Dict[str, Any]:
    """AŞAMA 2 çekirdeği. Z[pazar] = {d, oz, X, oi, p, uc, sin, t, ...}; panel_fn(pazar) -> P, K, Hf, Lf, isaret, es."""
    global U7_SIRALAMA
    eski_sira = U7_SIRALAMA
    U7_SIRALAMA = sira
    try:
        return _u7_kos_cekirdek(Z, MOD, KS, TAB, PL, KAL, EG, panel_fn, B, torch)
    finally:
        U7_SIRALAMA = eski_sira


def _u7_birlestir(Z, alan: str) -> np.ndarray:
    return np.concatenate([np.asarray(Z[pz][alan]) for pz in Z])


def _u7_kos_cekirdek(Z, MOD, KS, TAB, PL, KAL, EG, panel_fn, B, torch) -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    pazarlar = list(Z.keys())
    # birleşik sınama satırları
    S: Dict[str, Any] = {}
    for pz in pazarlar:
        s = Z[pz]["sin"]
        S[pz] = {"d": Z[pz]["d"][s].reset_index(drop=True), "oz": Z[pz]["oz"][s].reset_index(drop=True),
                 "oi": Z[pz]["oi"][s].reset_index(drop=True), "uc": Z[pz]["uc"][s],
                 "p": {ad: v[s] for ad, v in Z[pz]["p"].items()}, "X": Z[pz]["X"][s], "idx": np.flatnonzero(s)}
    pazar = np.concatenate([np.array([pz] * len(S[pz]["d"])) for pz in pazarlar])
    d_all = pd.concat([S[pz]["d"] for pz in pazarlar], ignore_index=True)
    uy = d_all["uydu"].to_numpy(bool); f = d_all["fark"].to_numpy(float); r = d_all["r"].to_numpy(float)
    su = d_all["sure"].to_numpy(float); gun = d_all["giris_gunu"].to_numpy()
    uc = np.concatenate([S[pz]["uc"] for pz in pazarlar])
    R["n_sinama"] = {pz: int(len(S[pz]["d"])) for pz in pazarlar}
    # SEÇİLEN (U14): tahmin ve eşik pazarın bütün işlemlerinden
    secler: Dict[str, np.ndarray] = {}
    for ad in U7_MODELLER:
        if ad not in MOD:
            continue
        parca = []
        for pz in pazarlar:
            s_, _, kay = u7_secilen(Z[pz]["p"][ad], Z[pz]["t"], np.array([pz] * len(Z[pz]["t"])), MOD[ad]["esik_egitim"])
            parca.append(s_[Z[pz]["sin"]])
            R.setdefault("esik_kaynagi_egitim_payi", {})[f"{ad}_{pz}"] = float(np.mean(kay[Z[pz]["sin"]] == 0))
        secler[ad] = np.concatenate(parca)
    # portföy yardımcıları (pazar başına)
    port_cache: Dict[str, Any] = {}

    def portfoy(pz: str, maske_pz: np.ndarray, tohum: int) -> Dict[str, Any]:
        if pz not in port_cache:
            port_cache[pz] = panel_fn(pz)
        P, K, Hf, Lf, isr, es = port_cache[pz][:6]
        idx = S[pz]["idx"][maske_pz]
        es_s = B7.b7_es_alt(es, np.isin(np.arange(len(es["n"])), idx))
        tab = Z[pz]["d"].iloc[idx]
        bas = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"),
                                  np.datetime64(U7_SIN_BAS if pz == "ABD" else U7_AVR_SIN_BAS), "left"))
        if "hep" not in port_cache:
            port_cache["hep"] = {}
        if pz not in port_cache["hep"]:
            port_cache["hep"][pz] = B7.b7_hep_tut_L(P, K, bas)
        return u7_p2(P, K, tab, es_s, tab["r"].to_numpy(float), bas, tohum, hep=port_cache["hep"][pz])

    def c_sarti(sec_full: np.ndarray, tohum: int, uc_karsi: bool) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        ok = True
        for i, pz in enumerate(pazarlar):
            pm = pazar == pz
            ms = sec_full[pm]
            if ms.sum() == 0:
                out[pz] = {"not": "seçilen yok"}; ok = False; continue
            kp = portfoy(pz, ms, tohum + 10 * i)
            tp = portfoy(pz, np.ones(int(pm.sum()), bool), tohum + 10 * i + 1)
            o = {"kural": kp, "TUMU_maliyetli_toplam": tp["kural_maliyetli_toplam"]}
            c = (kp["kural_maliyetli_toplam"] > tp["kural_maliyetli_toplam"]
                 and kp["kural_maliyetli_toplam"] > kp["hep_tut_L_toplam"]
                 and kp["kural_maliyetli_toplam"] > kp["rastgele_maliyetli_p90"])
            if uc_karsi:
                up = portfoy(pz, uc[pm], tohum + 10 * i + 2)
                o["M*_UC_maliyetli_toplam"] = up["kural_maliyetli_toplam"]
                c = c and kp["kural_maliyetli_toplam"] > up["kural_maliyetli_toplam"]
            o["c"] = bool(c)
            out[pz] = o
            ok &= bool(c)
        out["c"] = bool(ok)
        return out

    # ---- U2 (M*)
    kU = u7_karar_ab(uy, f, r, uc, pazar, gun, B, U7_BOOT_TOHUM)
    tur_parca = []
    for pz in pazarlar:
        if pz not in port_cache:
            port_cache[pz] = panel_fn(pz)
        P, K, Hf, Lf, isr, es = port_cache[pz][:6]
        rg = u7_rastgele_gun(P, K, isr, S[pz]["d"], U7_TUR_TOHUM + (0 if pz == "ABD" else 1))
        tur_parca.append(rg["fark"].to_numpy(float))
    tur = u7_tur_payi(f, np.concatenate(tur_parca), uc)
    cU = c_sarti(uc, U7_P2_TOHUM, False) if (kU["a"] and kU["b"]) else {"c": None, "not": "(a) / (b) HAYIR; ölçülmedi"}
    if cU.get("c") is None and kU["a"] and kU["b"]:
        cU = c_sarti(uc, U7_P2_TOHUM, False)
    etU = u7_etiket(kU["a"], kU["b"], kU["D"]["ust"], cU.get("c"), tur_ok=tur["uc_kural_payi_otekilerden_buyuk"])
    R["U2"] = {"M_yildiz": KS, "karar": kU, "tur_kontrolu": tur, "portfoy": cU, "etiket": etU, "p_tek_D": kU["p_tek"],
               "mutlak": {"UC": u7_mutlak(r[uc], su[uc], uy[uc]), "OTEKILER": u7_mutlak(r[~uc], su[~uc], uy[~uc]),
                          "TUMU": u7_mutlak(r, su, uy)}}
    # ---- U2 BİLGİ: 32 adayın sınama tablosu
    oi_all = pd.concat([S[pz]["oi"] for pz in pazarlar], ignore_index=True)
    TS_ = u7_kesif_tablo(d_all.assign(giris_gunu=d_all["giris_gunu"]), oi_all)
    from scipy.stats import spearmanr
    TAB2 = TAB.set_index("aday").loc[TS_["aday"]]
    R["U2_bilgi_32_aday_sinama"] = TS_.drop(columns=["besli_esli_ort", "D_yil"]).to_dict("records")
    R["U2_bilgi_kesif_sinama_sira_kor"] = float(spearmanr(TAB2["D"].to_numpy(), TS_["D"].to_numpy()).correlation)
    pz_tab = {}
    for pz in pazarlar:
        pm = pazar == pz
        Tp = u7_kesif_tablo(d_all[pm].reset_index(drop=True), oi_all[pm].reset_index(drop=True))
        pz_tab[pz] = Tp[["aday", "n_uc", "uydu_uc", "uydu_otekiler", "esli_uc", "esli_otekiler", "D"]].to_dict("records")
    R["U2_bilgi_32_aday_pazar"] = pz_tab
    # iki kuyruk aynı ay içi oyn60 beşte birleri içinde
    oyn = np.concatenate([S[pz]["oz"]["oyn60"].to_numpy(float) for pz in pazarlar])
    ayk = pd.DatetimeIndex(pd.to_datetime(gun)).to_period("M").astype("int64").to_numpy()
    qo = np.full(len(oyn), -1)
    for a_ in np.unique(ayk):
        m = (ayk == a_) & np.isfinite(oyn)
        if m.sum() >= 5:
            qs = np.percentile(oyn[m], [20, 40, 60, 80])
            qo[m] = np.searchsorted(qs, oyn[m], "right")
    kuy = []
    for k in range(5):
        m = qo == k
        kuy.append({"oyn_besli": k, "n_uc": int((m & uc).sum()), "n_otekiler": int((m & ~uc).sum()),
                    "uc_r_le_eksi20": float(np.mean(r[m & uc] <= -0.2)) if (m & uc).any() else None,
                    "otekiler_r_le_eksi20": float(np.mean(r[m & ~uc] <= -0.2)) if (m & ~uc).any() else None,
                    "uc_r_ge_arti20": float(np.mean(r[m & uc] >= 0.2)) if (m & uc).any() else None,
                    "otekiler_r_ge_arti20": float(np.mean(r[m & ~uc] >= 0.2)) if (m & ~uc).any() else None,
                    "uc_esli": float(np.mean(f[m & uc])) if (m & uc).any() else None,
                    "otekiler_esli": float(np.mean(f[m & ~uc])) if (m & ~uc).any() else None})
    R["U2_bilgi_iki_kuyruk_oyn"] = kuy
    # M* hisse düzeyinde kalıcılık
    kal: Dict[str, Any] = {}
    for pz in pazarlar:
        if "olcu" not in port_cache:
            port_cache["olcu"] = {}
        Ds, Od, Qd = u7_olcu_yukle(pz)
        if pz not in port_cache:
            port_cache[pz] = panel_fn(pz)
        P = port_cache[pz][0]
        yil = P["tarih"][Ds].year.to_numpy()
        Q = Qd[KS["olcu"]]
        hedef = 4 if KS["yon"] == "yuksek" else 0
        bas_y = 2021 if pz == "ABD" else 2017
        kal_y = []
        for y in range(bas_y, int(yil.max())):
            a = np.flatnonzero(yil == y); b = np.flatnonzero(yil == y + 1)
            if len(a) == 0 or len(b) == 0:
                continue
            qa = Q[a[-1]]; qb = Q[b[-1]]
            m = (qa >= 0) & (qb >= 0)
            if (m & (qa == hedef)).sum() == 0:
                continue
            kal_y.append({"yil": y, "n_uc": int((m & (qa == hedef)).sum()),
                          "gelecek_yil_uc_payi": float(np.mean(qb[m & (qa == hedef)] == hedef))})
        kal[pz] = {"yillar": kal_y, "sans_payi": 0.2}
    R["U2_bilgi_kalicilik"] = kal
    # ---- Y-B, Y-C (birincil), Y-A (bilgi)
    for ad in U7_MODELLER:
        if ad not in MOD:
            R[ad] = {"durum": EG.get(ad, {}).get("durum", "UYGULANAMADI")}
            continue
        sec = secler[ad]
        ki = u7_karar_ab(uy, f, r, sec, pazar, gun, B, U7_BOOT_TOHUM + 1)
        cc = c_sarti(sec, U7_P2_TOHUM + 100, True) if (ki["a"] and ki["b"]) else {"c": None,
                                                                                   "not": "(a) / (b) HAYIR; ölçülmedi"}
        pl_t = PL.get(ad, {}).get("temiz") if ad != "Y-A" else None
        et = u7_etiket(ki["a"], ki["b"], ki["D"]["ust"], cc.get("c"), pl_temiz=pl_t,
                       kal_tamam=KAL.get("tamam") if ad != "Y-A" else None)
        R[ad] = {"karar": ki, "portfoy": cc, "etiket": et, "p_tek_D": ki["p_tek"], "plasebo": PL.get(ad),
                 "mutlak": {"SECILEN": u7_mutlak(r[sec], su[sec], uy[sec]),
                            "SECILMEYEN": u7_mutlak(r[~sec], su[~sec], uy[~sec])},
                 "secilen_payi_pazar": {pz: float(sec[pazar == pz].mean()) for pz in pazarlar}}
    # makinesiz taban (aynı tablo): M* UÇ ve Ç387 (i)
    oz_all = pd.concat([S[pz]["oz"] for pz in pazarlar], ignore_index=True)
    ki_i = u7_kural_i(oz_all)
    R["makinesiz_taban"] = {"M*_UC": {"karar": {k: kU[k] for k in ("uydu_farki", "D", "r_farki", "a", "b")}},
                            "C387_kural_i": {"karar": u7_karar_ab(uy, f, r, ki_i, pazar, gun, B, U7_BOOT_TOHUM + 2)}}
    # ---- ÖLÇÜ ÇIKTISI
    out_ol: Dict[str, Any] = {}
    if "Y-B" in MOD and "ABD" in pazarlar:
        from sklearn.inspection import permutation_importance
        pi = permutation_importance(MOD["Y-B"]["model"], S["ABD"]["X"], S["ABD"]["d"]["uydu"].to_numpy(int),
                                    scoring="neg_log_loss", n_repeats=U7_PI_TEKRAR, random_state=U7_PI_TOHUM, n_jobs=1)
        o = np.argsort(-pi.importances_mean)
        out_ol["Y-B_permutasyon_onemi_sinama_ABD_ilk15"] = [
            {"ozellik": U7_OZ[k], "log_kayip_artisi": float(pi.importances_mean[k]), "sapma": float(pi.importances_std[k])}
            for k in o[:15]]
        ilk5 = [U7_OZ[k] for k in o[:5]]
        out_ol["ilk5_besli_sinama"] = {k_: u7_besli_tablo(oz_all[k_].to_numpy(float), uy, r, f) for k_ in ilk5}
    if "Y-C" in MOD:
        from scipy.stats import spearmanr as _sp
        pc = np.concatenate([S[pz]["p"]["Y-C"] for pz in pazarlar])
        kor = []
        for k_ in U7_OZ:
            x_ = oz_all[k_].to_numpy(float); m = np.isfinite(x_)
            kor.append((k_, float(_sp(pc[m], x_[m]).correlation) if m.sum() > 10 else np.nan))
        kor = sorted(kor, key=lambda z: -abs(z[1]) if np.isfinite(z[1]) else 0)
        out_ol["Y-C_ozellik_sira_kor_ilk10"] = [{"ozellik": a, "rho": b} for a, b in kor[:10]]
        # artık: LSTM tahmini ~ 48 özellik (ağaç, ABD eğitim); sınamada artık > eğitim artıklarının 80. yüzdeliği
        from sklearn.ensemble import HistGradientBoostingRegressor
        VA = Z["ABD"] if "ABD" in Z else None
        if VA is not None and "egit" in VA:
            eg = VA["egit"]
            reg = HistGradientBoostingRegressor(max_depth=3, max_iter=200, learning_rate=U7_HGB_LR,
                                                min_samples_leaf=U7_HGB_YAPRAK, early_stopping=False,
                                                random_state=U7_TOHUM).fit(VA["X"][eg], VA["p"]["Y-C"][eg])
            res_e = VA["p"]["Y-C"][eg] - reg.predict(VA["X"][eg])
            es_res = float(np.percentile(res_e, U7_YUZDELIK))
            res_s = np.concatenate([S[pz]["p"]["Y-C"] - reg.predict(S[pz]["X"]) for pz in pazarlar])
            sr = res_s > es_res
            ka = u7_karar_ab(uy, f, r, sr, pazar, gun, B, U7_BOOT_TOHUM + 3)
            out_ol["Y-C_artik_ayirma"] = {"esik_egitim_artik_80": es_res, "karar": ka}
    R["olcu_ciktisi"] = out_ol
    R["egitim_sinama_yan_yana"] = {"egitim": EG.get("egitim_tablolari"), "egitim_makinesiz": EG.get("egitim_makinesiz_taban")}
    return R


def u7_cmd_kos(commit: Optional[str]) -> Dict[str, Any]:
    u7_kapi()
    u7_dosya_log("kos")
    M = u7_muhur_dogrula(commit)
    gerek = [(U7_VERI_JSON, "veri"), (U7_OLCU_JSON, "olcu"), (U7_TEST_JSON, "test"), (U7_KESIF_JSON, "kesif"),
             (U7_OZ_JSON, "ozellik"), (U7_EGIT_JSON, "egit"), (U7_PL_JSON, "plasebo"), (U7_KAL_JSON, "kalibrasyon")]
    u7_sira_kontrol(gerek)
    with open(U7_KOS_KILIT, "w", encoding="utf-8") as f:
        f.write(f"kos başladı {u7_simdi()} ({U7_SURUM}; mühür {commit})\n")
    t0 = time.time()
    MOD = u7_modeller()
    KS = u7_joku(U7_KESIF_JSON)["M_yildiz"]
    TAB = pd.read_parquet(U7_KESIF_PQ)
    PL = u7_joku(U7_PL_JSON); KAL = u7_joku(U7_KAL_JSON); EG = u7_joku(U7_EGIT_JSON)
    torch = u7_torch() if "Y-C" in MOD else None
    Z = {pz: u7_kos_pazar_hazirla(pz, MOD, torch, KS) for pz in ("ABD", "AVR")}

    def panel_fn(pz):
        u7_bellek_bekle()
        P, K, Hf, Lf = u7_panel(pz)
        es = u7_es_abd(P, K) if pz == "ABD" else u7_es_avr()
        return P, K, Hf, Lf, u7_isaret(pz), es

    R = {"zaman": u7_simdi(), "surum": U7_SURUM, "on_kayit": U7_ON_KAYIT, "muhur_commit": commit}
    R.update(u7_kos_cekirdek(Z, MOD, KS, TAB, PL, KAL, EG, panel_fn, torch=torch))
    # tahminler + K11 yeniden üretim
    tah = []
    for pz in Z:
        t_ = pd.DataFrame({"pazar": pz, "i": Z[pz]["d"]["i"].to_numpy(), "sinama": Z[pz]["sin"]})
        for ad, p in Z[pz]["p"].items():
            t_["tahmin_" + ad] = p
            s_, _, _ = u7_secilen(p, Z[pz]["t"], np.array([pz] * len(p)), MOD[ad]["esik_egitim"])
            t_["secilen_" + ad] = s_
        tah.append(t_)
    tah = pd.concat(tah, ignore_index=True)
    tah.to_parquet(U7_TAHMIN, index=False)
    if "secilen_Y-B" in tah.columns:
        w = pd.concat([pd.read_parquet(U7_BIRIM[pz], columns=["i", "r", "es_ort"]).assign(pazar=pz) for pz in Z],
                      ignore_index=True)
        q = tah.merge(w, on=["pazar", "i"])
        m = q["sinama"] & q["secilen_Y-B"]
        R["yeniden_uretim"] = {"Y-B_secilen_n": int(m.sum()), "Y-B_secilen_ort_esli": float((q["r"] - q["es_ort"])[m].mean()),
                               "Y-B_secilmeyen_ort_esli": float((q["r"] - q["es_ort"])[q["sinama"] & ~q["secilen_Y-B"]].mean())}
    R["muhur"] = {"commit": commit, "kod_sha256": M["kod_sha256"]}
    R["sure_sn"] = round(time.time() - t0, 1)
    u7_json_yaz(R, U7_SONUC)
    with open(U7_KOS_KILIT, "a", encoding="utf-8") as f:
        f.write(f"kos bitti {u7_simdi()}\n")
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_u7(_once=_CK_ONCE_U7, _dosya="iz_ara7_uyum.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_U7", {})
    atla = ("_CK_ONCE_U7", "_CK_KAYIT_U7", "_cakisma_kontrol_u7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "pickle", "hashlib", "logging", "argparse", "subprocess",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "IA", "B7", "M7", "_v")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_u7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 EK — BÖLÜM B (UYUM)")
    ap.add_argument("komut", choices=["veri", "olcu", "test", "kesif", "ozellik", "egit", "plasebo", "kalibrasyon",
                                      "muhur", "kos"])
    ap.add_argument("--muhur", default=None, help="kos için mühür commit kimliği")
    a = ap.parse_args(argv)
    os.makedirs(U7_DIR, exist_ok=True)
    if a.komut == "kos":
        u7_cmd_kos(a.muhur)
        print(f"kos bitti -> {U7_SONUC}")
        return 0
    fn = {"veri": u7_cmd_veri, "olcu": u7_cmd_olcu, "test": u7_cmd_test, "kesif": u7_cmd_kesif,
          "ozellik": u7_cmd_ozellik, "egit": u7_cmd_egit, "plasebo": u7_cmd_plasebo,
          "kalibrasyon": u7_cmd_kalibrasyon, "muhur": u7_cmd_muhur}[a.komut]
    sonuc = fn()
    print(json.dumps(B7.b7_json(sonuc), ensure_ascii=False)[:8000])
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
