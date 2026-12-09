# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 6 EK — BOLLINGER SALINIM KURALI (alt banttan dönünce al, üst bantta sat) — 9 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA7_BOLL_IS_TANIMI_2026-12-09.md (44570aa; değişmez); uygulama ayrıntıları
IZ_ARA7_BOLL_KONTROL.md (B1-B20; kod ve getiriden önce yazıldı). Önek `b7_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py (1.1) yalnız İÇE AKTARILIR (değişmez).

Soru (Cemal, JBS günlük grafiği): Bollinger(20, 2) alt bandına değip yeşil dönen hisseyi ertesi açılışta al, ilk üst
bant temasından sonraki açılışta sat; stop yok. ~2.000 ABD hissesinde 2014'ten bugüne kâr / zarar ne olurdu; işlemler
aynı günlerde aynı türden hisseyi tutmaktan iyi mi. İki birincil: C1 SIKI (temas) ve C2 YAKIN (bandın alt / üst %15'i).

Komutlar (sıra bağlayıcı; B19):
  python -I iz_ara7_boll.py veri          Hf / Lf (hl.npz) + 3 hissede çarpan denetimi + elle doğrulama ham örneği
  python -I iz_ara7_boll.py sinyal        bant, temas, sinyal, işlem tablosu (GETİRİSİZ) + sayımlar + elle doğrulama
  python -I iz_ara7_boll.py test          sentetik test + kesme testi (3 kesim, fark 0)
  python -I iz_ara7_boll.py kalibrasyon   eş yapısı + yanlış ADAY payı + +1 puan yakalama (300 tekrar)
  python -I iz_ara7_boll.py plasebo       PL-EŞ (500 tekrar; gerekirse 2.000'e kadar)
  python -I iz_ara7_boll.py kos           gerçek ölçüm BİR KEZ (kos_yapildi.txt)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t7b/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_B7 = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")
import sys
import gc
import json
import time
import heapq
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_B7_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
B7_SCR = os.environ.get("SCR", _B7_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(B7_SCR, "iz_ara"))
B7_IA_SCR = os.environ["IA_SCR"].rstrip("/")
B7_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
B7_REPO = os.path.dirname(os.path.dirname(B7_KOD_DIZIN))
if B7_KOD_DIZIN not in sys.path:
    sys.path.insert(0, B7_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)

B7_DIR = os.path.join(B7_IA_SCR, "t7b")
B7_FIYAT = os.path.join(B7_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
B7_KONTROL = os.path.join(B7_KOD_DIZIN, "IZ_ARA7_BOLL_KONTROL.md")
B7_SONUC = os.path.join(B7_KOD_DIZIN, "iz_ara7_boll_sonuc.json")
B7_RAPOR = os.path.join(B7_KOD_DIZIN, "IZ_ARA7_BOLL_RAPOR.md")
B7_HL = os.path.join(B7_DIR, "hl.npz")
B7_ELLE_HAM = os.path.join(B7_DIR, "elle_ham.pkl")
B7_VERI_JSON = os.path.join(B7_DIR, "veri.json")
B7_SINYAL_JSON = os.path.join(B7_DIR, "sinyal.json")
B7_TEST_JSON = os.path.join(B7_DIR, "test.json")
B7_KAL_JSON = os.path.join(B7_DIR, "kalibrasyon.json")
B7_PL_JSON = os.path.join(B7_DIR, "plasebo.json")
B7_KOS_KILIT = os.path.join(B7_DIR, "kos_yapildi.txt")
B7_KIMLIK_PQ = os.path.join(B7_DIR, "kimlik_C.parquet")
B7_P2_PQ = os.path.join(B7_DIR, "portfoy_P2.parquet")


def b7_ham_pq(kol: str) -> str:
    return os.path.join(B7_DIR, f"islem_ham_{kol}.parquet")      # getirisiz iç tablo


def b7_islem_pq(kol: str) -> str:
    return os.path.join(B7_DIR, f"islem_{kol}.parquet")          # kos çıktısı (getirili)


def b7_es_npz(kol: str) -> str:
    return os.path.join(B7_DIR, f"es_{kol}.npz")


def b7_isaret_npz(kol: str) -> str:
    return os.path.join(B7_DIR, f"isaret_{kol}.npz")


# ------------------------------------------------------------------ SABİTLER (ön kayıt; değişmez)
B7_SURUM = "iz_ara7_boll 1.0 (2026-12-09; ön kayıt 44570aa)"
B7_KOLLAR = ("C1", "C2")
B7_W = 20
B7_KAT = 2.0
B7_YAKIN_ALT = 0.15
B7_YAKIN_UST = 0.85
B7_GERI = 5
B7_GIRIS_BAS = pd.Timestamp("2014-01-02")
B7_GIRIS_SON = pd.Timestamp("2026-05-29")
B7_DV_ESIK = 500_000.0
B7_MIN_ES = 15
B7_MIN_N = 100
B7_HUCRE_MIN = 30
B7_B = 10_000
B7_B_ALT = 2_000
B7_PL_B = 1_000
B7_TOHUM = 20261209
B7_PL_TEKRAR = 500
B7_PL_MAX = 2_000
B7_PL_TOHUM = 20261210
B7_PL_PAY = 0.10
B7_PL_YAN = 0.001
B7_KAL_TEKRAR = 300
B7_KAL_TOHUM = 20261211
B7_KAL_YANLIS = 0.05
B7_KAL_YAKALA = 0.80
B7_GOM = 0.010
B7_TUTMADI_UST = 0.010
B7_YUVA = 10
B7_SIRALAMA = 200
B7_P2_TOHUM = 20261212
B7_KG_TEKRAR = 200
B7_KG_TOHUM = 20261213
B7_MALIYET = 0.002
B7_OYNAK = 0.030
B7_LIK = 5_000_000.0
B7_SURE_SINIR = 60
B7_SMA_UZUN = 200
B7_SMA_EGIM = 20
B7_KESIMLER = ("2019-06-28", "2021-12-31", "2024-11-29")
B7_HUCRELER = (("2014-19", 2014, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026))
B7_ELLE_SEMBOL = 12
B7_ELLE_TOHUM = 13
B7_ES_PARCA = 1500

b7_log = logging.getLogger("iz_ara7_boll")
if not b7_log.handlers:
    _b7_h = logging.StreamHandler(sys.stderr)
    _b7_h.setFormatter(logging.Formatter("%(asctime)s b7 %(levelname)s %(message)s", "%H:%M:%S"))
    b7_log.addHandler(_b7_h)
    b7_log.setLevel(logging.INFO)


class B7Hata(RuntimeError):
    """Bollinger salınım ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def b7_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if B7_REPO not in sys.path:
        sys.path.insert(0, B7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(B7_KONTROL)


def b7_dosya_log(ad: str) -> None:
    os.makedirs(B7_DIR, exist_ok=True)
    for h in list(b7_log.handlers):
        if isinstance(h, logging.FileHandler):
            b7_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(B7_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s b7 %(levelname)s %(message)s", "%H:%M:%S"))
    b7_log.addHandler(fh)


def b7_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): b7_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [b7_json(v) for v in x]
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if not np.isfinite(v) else v
    if isinstance(x, np.ndarray):
        return b7_json(x.tolist())
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    return x


def b7_json_yaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(b7_json(obj), f, ensure_ascii=False, indent=1)
    os.replace(tmp, yol)
    return yol


def b7_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def b7_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ------------------------------------------------------------------ ÇEKİRDEK (gerçek, sentetik ve kesik panelde aynı)
def b7_bant(ACf: np.ndarray, gec: np.ndarray, w: int = B7_W, kat: float = B7_KAT, parca: int = 200
            ) -> Tuple[np.ndarray, np.ndarray]:
    """ALT, ÜST (T x N): satır s'de s-w+1 .. s kapanışlarının ortalaması -+ kat x std (N'e bölünen); pencerenin hepsi
    geçerli bar değilse NaN. Her pencere bağımsız hesaplanır (B2)."""
    from numpy.lib.stride_tricks import sliding_window_view as swv
    T, N = ACf.shape
    ALT = np.full((T, N), np.nan); UST = np.full((T, N), np.nan)
    if T < w:
        return ALT, UST
    for c0 in range(0, N, parca):
        c1 = min(N, c0 + parca)
        A = ACf[:, c0:c1]
        G = gec[:, c0:c1]
        V = swv(A, w, axis=0)                      # (T-w+1, n, w)
        with np.errstate(invalid="ignore"):
            m = V.mean(axis=-1)
            s = V.std(axis=-1)
        tam = swv(G, w, axis=0).all(axis=-1)
        ALT[w - 1:, c0:c1] = np.where(tam, m - kat * s, np.nan)
        UST[w - 1:, c0:c1] = np.where(tam, m + kat * s, np.nan)
    return ALT, UST


def b7_konum(x: np.ndarray, ALT: np.ndarray, UST: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        gen = UST - ALT
        return np.where(gen > 0, (x - ALT) / np.where(gen > 0, gen, 1.0), np.nan)


def b7_temas(Hf: np.ndarray, Lf: np.ndarray, ALT: np.ndarray, UST: np.ndarray, gec: np.ndarray, kol: str
             ) -> Tuple[np.ndarray, np.ndarray]:
    """ALT TEMAS, ÜST TEMAS (bool T x N; B3)."""
    with np.errstate(invalid="ignore"):
        bant = gec & np.isfinite(ALT) & np.isfinite(UST)
        if kol == "C1":
            alt = bant & (Lf <= ALT)
            ust = bant & (Hf >= UST)
        elif kol == "C2":
            ok = bant & ((UST - ALT) > 0)
            alt = ok & (b7_konum(Lf, ALT, UST) <= B7_YAKIN_ALT)
            ust = ok & (b7_konum(Hf, ALT, UST) >= B7_YAKIN_UST)
        else:
            raise B7Hata(f"kol C1 / C2 olmalı: {kol}")
    return alt, ust


def b7_son_temas(alt: np.ndarray, geri: int = B7_GERI) -> np.ndarray:
    """t-geri .. t-1 satırlarında ALT TEMAS var mı."""
    S = np.zeros_like(alt)
    for k in range(1, geri + 1):
        S[k:] |= alt[:-k]
    return S


def b7_ham_sinyal(ACf: np.ndarray, AO: np.ndarray, gec: np.ndarray, ALT: np.ndarray, alt: np.ndarray,
                  ev: np.ndarray) -> np.ndarray:
    """AL SİNYALİ (ham; açık işlem şartı hariç; B4)."""
    son5 = b7_son_temas(alt)
    onceki = np.vstack([np.full((1, ACf.shape[1]), np.nan), ACf[:-1]])
    with np.errstate(invalid="ignore"):
        return son5 & gec & np.isfinite(ALT) & (ACf > ALT) & (ACf > AO) & (ACf > onceki) & ev


def b7_havuz(sig: np.ndarray, alt: np.ndarray, ev: np.ndarray) -> np.ndarray:
    """Eş havuzu (B7): L evreni, o gün ham sinyal yok, t-5 .. t ALT TEMAS yok."""
    return ev & ~sig & ~(b7_son_temas(alt) | alt)


def b7_sonraki(M: np.ndarray) -> np.ndarray:
    """nx[r, j] = r'den başlayarak M'nin ilk doğru olduğu satır (yoksa T)."""
    T, N = M.shape
    nx = np.empty((T, N), np.int32)
    cur = np.full(N, T, np.int32)
    for r in range(T - 1, -1, -1):
        cur = np.where(M[r], np.int32(r), cur)
        nx[r] = cur
    return nx


def b7_satir_sinir(tarih: pd.DatetimeIndex) -> Tuple[int, int]:
    """Giriş satırı aralığı [rbas, rson] (2014-01-02 .. 2026-05-29)."""
    tv = pd.DatetimeIndex(tarih).to_numpy("datetime64[ns]")
    rbas = int(np.searchsorted(tv, np.datetime64(B7_GIRIS_BAS), side="left"))
    rson = int(np.searchsorted(tv, np.datetime64(B7_GIRIS_SON), side="right") - 1)
    return rbas, rson


def b7_islemler(sig: np.ndarray, nx_ust: np.ndarray, gec: np.ndarray, rbas: int, rson: int
                ) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Durum makinesi (B5). Döner: j, t, g, x, acik, cikis_gecersiz (satır indeksleri)."""
    T, N = sig.shape
    son = T - 1
    sj, st = np.nonzero(sig.T)                  # sembol sırasıyla, her sembolde satır artan
    bas = np.searchsorted(sj, np.arange(N), side="left")
    bit = np.searchsorted(sj, np.arange(N), side="right")
    out_j, out_t, out_g, out_x, out_a, out_cg = [], [], [], [], [], []
    say = {"ham_sinyal": int(len(st)), "ham_sinyal_giris_araliginda": 0, "giris_gecersiz_atilan": 0,
           "acik_islem_varken_atlanan": 0}
    for j in range(N):
        ts = st[bas[j]:bit[j]]
        if len(ts) == 0:
            continue
        ts = ts[(ts + 1 >= rbas) & (ts + 1 <= rson)]
        say["ham_sinyal_giris_araliginda"] += int(len(ts))
        k = 0
        n = len(ts)
        while k < n:
            t = int(ts[k]); g = t + 1
            if not gec[g, j]:
                say["giris_gecersiz_atilan"] += 1
                k += 1
                continue
            u = int(nx_ust[g, j])
            if u >= son:
                x = son; acik = True
            else:
                x = u + 1; acik = False
            out_j.append(j); out_t.append(t); out_g.append(g); out_x.append(x); out_a.append(acik)
            out_cg.append((not acik) and (not bool(gec[x, j])))
            if acik:
                say["acik_islem_varken_atlanan"] += int(n - k - 1)
                break
            k2 = int(np.searchsorted(ts, x, side="left"))       # yeni sinyal t >= x
            say["acik_islem_varken_atlanan"] += int(k2 - k - 1)
            k = k2
    df = pd.DataFrame({"j": np.array(out_j, np.int64), "t": np.array(out_t, np.int64),
                       "g": np.array(out_g, np.int64), "x": np.array(out_x, np.int64),
                       "acik": np.array(out_a, bool), "cikis_gecersiz": np.array(out_cg, bool)})
    say["islem"] = int(len(df))
    return df, say


def b7_kol_kur(ACf, AO, gec, Hf, Lf, ev, ALT, UST, kol: str, tarih) -> Dict[str, Any]:
    """Bir kol için temas, sinyal, havuz, sonraki ÜST TEMAS ve işlem tablosu (getirisiz)."""
    alt, ust = b7_temas(Hf, Lf, ALT, UST, gec, kol)
    sig = b7_ham_sinyal(ACf, AO, gec, ALT, alt, ev)
    nx = b7_sonraki(ust)
    rbas, rson = b7_satir_sinir(tarih)
    tab, say = b7_islemler(sig, nx, gec, rbas, rson)
    say["alt_temas_evrende"] = int((alt & ev).sum())
    say["ust_temas"] = int(ust.sum())
    return {"alt": alt, "ust": ust, "sig": sig, "nx": nx, "tab": tab, "say": say}


# ------------------------------------------------------------------ PANEL / VERİ
def b7_panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = IA.ia_panel_yukle()
    K = IA.ia_kova(P, B7_DV_ESIK)
    return P, K


def b7_hl_yukle(P: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray]:
    if not os.path.exists(B7_HL):
        raise B7Hata("önce `veri` (hl.npz yok)")
    z = np.load(B7_HL)
    if list(z["sem"]) != list(P["sem"]) or len(z["Hf"]) != len(P["tarih"]):
        raise B7Hata("hl.npz panelle hizalı değil")
    return z["Hf"], z["Lf"]


def b7_cmd_veri() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("veri")
    t0 = time.time()
    meta = b7_joku(os.path.join(B7_IA_SCR, "cetvel", "panel_meta.json"))
    tarih = pd.DatetimeIndex(pd.to_datetime(meta["tarih"]))
    sem = list(meta["sem"])
    b7_log.info("ham fiyat okunuyor: %s", B7_FIYAT)
    with open(B7_FIYAT, "rb") as f:
        d = pickle.load(f)
    veri = d["veri"]
    T, N = len(tarih), len(sem)
    Hf = np.full((T, N), np.nan); Lf = np.full((T, N), np.nan)
    eksik = 0
    for j, s in enumerate(sem):
        df = veri.get(s)
        if df is None:
            eksik += 1
            continue
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        with np.errstate(invalid="ignore", divide="ignore"):
            f_ = df["Adj Close"].to_numpy(float) / df["Close"].to_numpy(float)
            Hf[:, j] = df["High"].to_numpy(float) * f_
            Lf[:, j] = df["Low"].to_numpy(float) * f_
    np.savez(B7_HL, Hf=Hf, Lf=Lf, sem=np.array(sem))
    # 3 hissede çarpan denetimi (AO ile aynı çarpan) + elle doğrulama ham örneği
    z = np.load(os.path.join(B7_IA_SCR, "cetvel", "panel.npz"))
    AO = z["AO"]; gec = z["gec"]
    rng = np.random.default_rng(B7_ELLE_TOHUM)
    adaylar = [j for j in range(N) if gec[:, j].sum() > 1500]
    secim = rng.choice(adaylar, 3, replace=False)
    denet = []
    for j in secim:
        s = sem[j]
        df = veri[s][~veri[s].index.duplicated(keep="last")].reindex(tarih)
        rows = rng.choice(np.nonzero(gec[:, j])[0], 5, replace=False)
        for r in rows:
            o, h, l = df["Open"].iloc[r], df["High"].iloc[r], df["Low"].iloc[r]
            fa = AO[r, j] / o; fh = Hf[r, j] / h; fl = Lf[r, j] / l
            denet.append({"sembol": s, "tarih": str(tarih[r].date()), "carpan_AO": fa, "carpan_Hf": fh, "carpan_Lf": fl,
                          "esit": bool(abs(fa - fh) < 1e-12 * max(1, abs(fa)) and abs(fa - fl) < 1e-12 * max(1, abs(fa)))})
    elle_sem = [sem[j] for j in rng.choice(adaylar, B7_ELLE_SEMBOL, replace=False)]
    with open(B7_ELLE_HAM, "wb") as f:
        pickle.dump({s: veri[s].copy() for s in elle_sem}, f)
    R = {"zaman": b7_simdi(), "T": T, "N": N, "sembol_eksik": eksik, "carpan_denetimi": denet,
         "carpan_hepsi_esit": all(x["esit"] for x in denet), "elle_semboller": elle_sem,
         "Hf_dolu": int(np.isfinite(Hf).sum()), "sure_sn": round(time.time() - t0, 1)}
    b7_json_yaz(R, B7_VERI_JSON)
    if not R["carpan_hepsi_esit"]:
        raise B7Hata("Hf / Lf çarpanı AO ile aynı değil")
    return R


def b7_ortam(kollar=B7_KOLLAR):
    """Gerçek panel + bant + kollar (getirisiz)."""
    P, K = b7_panel()
    Hf, Lf = b7_hl_yukle(P)
    t0 = time.time()
    ALT, UST = b7_bant(P["ACf"], P["gec"])
    b7_log.info("bant %.1f sn", time.time() - t0)
    kol = {}
    for c in kollar:
        t0 = time.time()
        kol[c] = b7_kol_kur(P["ACf"], P["AO"], P["gec"], Hf, Lf, K["ev"], ALT, UST, c, P["tarih"])
        b7_log.info("kol %s: %d işlem (%.1f sn)", c, len(kol[c]["tab"]), time.time() - t0)
    return P, K, Hf, Lf, ALT, UST, kol


def b7_x3(P, tab: pd.DataFrame) -> np.ndarray:
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    j = tab["j"].to_numpy(); t = tab["t"].to_numpy(); x = tab["x"].to_numpy()
    return (cs[x, j] - cs[t, j]) > 0


def b7_hucre(yil: np.ndarray) -> np.ndarray:
    out = np.full(len(yil), "", dtype=object)
    for ad, a, b in B7_HUCRELER:
        out[(yil >= a) & (yil <= b)] = ad
    return out


# ------------------------------------------------------------------ SİNYAL (GETİRİSİZ)
def b7_elle_dogrula(P, K, kol_tab: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """K10: ham fiyattan bağımsız düz pandas koduyla bant, temas, sinyal ve işlem günleri (elle_ham.pkl hisseleri)."""
    with open(B7_ELLE_HAM, "rb") as f:
        ham = pickle.load(f)
    tarih = P["tarih"]
    rbas, rson = b7_satir_sinir(tarih)
    T = len(tarih)
    R: Dict[str, Any] = {}
    for c, tab in kol_tab.items():
        esit = 0; fark = []; islem_say = 0
        for s, df in ham.items():
            j = P["j"][s]
            d = df[~df.index.duplicated(keep="last")].reindex(tarih)
            gecerli = (d["Volume"] > 0) & (d["High"] > d["Low"]) & (d["Close"] > 0) & (d["Adj Close"] > 0) \
                & (d["Open"] > 0)
            fc = d["Adj Close"] / d["Close"]
            C = d["Adj Close"]; O = d["Open"] * fc; H = d["High"] * fc; L = d["Low"] * fc
            orta = C.rolling(20).mean(); sd = C.rolling(20).std(ddof=0)
            tam = gecerli.astype(float).rolling(20).sum() == 20
            alt_b = (orta - 2 * sd).where(tam); ust_b = (orta + 2 * sd).where(tam)
            if c == "C1":
                at = gecerli & (L <= alt_b); ut = gecerli & (H >= ust_b)
            else:
                gen = ust_b - alt_b
                at = gecerli & (gen > 0) & ((L - alt_b) / gen <= 0.15)
                ut = gecerli & (gen > 0) & ((H - alt_b) / gen >= 0.85)
            at = at.fillna(False).to_numpy(bool); ut = ut.fillna(False).to_numpy(bool)
            ev = K["ev"][:, j]
            Cv = C.to_numpy(float); Ov = O.to_numpy(float); Av = alt_b.to_numpy(float); gv = gecerli.to_numpy(bool)
            beklenen = []
            mesgul = -1
            for t in range(T - 1):
                g = t + 1
                if g < rbas or g > rson or t < mesgul:
                    continue
                if not (at[max(0, t - 5):t].any() and gv[t] and np.isfinite(Av[t]) and Cv[t] > Av[t] and Cv[t] > Ov[t]
                        and Cv[t] > Cv[t - 1] and ev[t]):
                    continue
                if not gv[g]:
                    continue
                u = g
                while u < T and not ut[u]:
                    u += 1
                if u >= T - 1:
                    beklenen.append((t, g, T - 1, True)); mesgul = 10 ** 9
                else:
                    beklenen.append((t, g, u + 1, False)); mesgul = u + 1
            kod = tab[tab["j"] == j]
            kodlar = list(zip(kod["t"].tolist(), kod["g"].tolist(), kod["x"].tolist(), kod["acik"].tolist()))
            islem_say += len(beklenen)
            if kodlar == beklenen:
                esit += 1
            else:
                fark.append({"sembol": s, "kod": len(kodlar), "bagimsiz": len(beklenen),
                             "ilk_fark": next(((a, b) for a, b in zip(kodlar, beklenen) if a != b), None)})
        R[c] = {"hisse": len(ham), "birebir_esit_hisse": esit, "bagimsiz_islem_sayisi": islem_say, "farklar": fark}
    return R


def b7_cmd_sinyal() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("sinyal")
    t0 = time.time()
    P, K, Hf, Lf, ALT, UST, kol = b7_ortam()
    tarih = P["tarih"]
    R: Dict[str, Any] = {"zaman": b7_simdi(), "surum": B7_SURUM}
    kimlik = []
    for c in B7_KOLLAR:
        tab = kol[c]["tab"].copy()
        tab["x3"] = b7_x3(P, tab)
        tab["sembol"] = [P["sem"][j] for j in tab["j"]]
        tab["sinyal_gunu"] = tarih[tab["t"].to_numpy()]
        tab["giris_gunu"] = tarih[tab["g"].to_numpy()]
        tab["cikis_gunu"] = tarih[tab["x"].to_numpy()]
        tab.to_parquet(b7_ham_pq(c), index=False)
        np.savez_compressed(b7_isaret_npz(c), alt=kol[c]["alt"], ust=kol[c]["ust"], sig=kol[c]["sig"])
        k = tab[["sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu"]].copy(); k["kol"] = c
        kimlik.append(k)
        yil = pd.DatetimeIndex(tab["giris_gunu"]).year
        s = dict(kol[c]["say"])
        s.update({"hisse": int(tab["j"].nunique()), "acik_veri_sonunda": int(tab["acik"].sum()),
                  "cikis_acilisi_gecersiz": int(tab["cikis_gecersiz"].sum()), "x3_pencereli": int(tab["x3"].sum()),
                  "yil_islem": {int(y): int(n) for y, n in pd.Series(yil).value_counts().sort_index().items()},
                  "gunluk_evren_ortancasi": int(np.median(K["ev"][b7_satir_sinir(tarih)[0]:].sum(1)))})
        R[c] = s
    pd.concat(kimlik, ignore_index=True).to_parquet(B7_KIMLIK_PQ, index=False)
    R["elle_dogrulama"] = b7_elle_dogrula(P, K, {c: kol[c]["tab"] for c in B7_KOLLAR})
    R["sure_sn"] = round(time.time() - t0, 1)
    b7_json_yaz(R, B7_SINYAL_JSON)
    return R


# ------------------------------------------------------------------ SENTETİK TEST
def b7_sent_seri(bars: List[Tuple[float, float, float, float]]):
    a = np.array(bars, float)
    O, H, L, C = a[:, 0:1], a[:, 1:2], a[:, 2:3], a[:, 3:4]
    return O, H, L, C


def b7_sent_kos(bars, kol="C1", tarih0="2014-01-01"):
    """Tek hisselik sentetik seri: ev her gün doğru, gec her gün doğru; işlem tablosu ve ara diziler."""
    O, H, L, C = b7_sent_seri(bars)
    T = len(bars)
    tarih = pd.bdate_range(tarih0, periods=T + 1)[1:]   # ilk satır 2014-01-02
    gec = np.ones((T, 1), bool)
    ev = np.ones((T, 1), bool)
    ALT, UST = b7_bant(C, gec)
    k = b7_kol_kur(C, O, gec, H, L, ev, ALT, UST, kol, tarih)
    k["ALT"], k["UST"] = ALT, UST
    return k


def b7_taban() -> List[Tuple[float, float, float, float]]:
    """20 gün: kapanış 9 / 11 dönüşümlü (gün 0 = 9); ORTA 10, SAPMA 1 (elle)."""
    out = []
    for d in range(20):
        c = 9.0 if d % 2 == 0 else 11.0
        out.append((10.0, max(c, 10.0) + 0.05, min(c, 10.0) - 0.05, c))
    return out


def b7_sentetik() -> Dict[str, Any]:
    """Elle kurulmuş seriler (iş tanımı SENTETİK TEST (1) - (7)) + rastgele yürüyüş paneli."""
    R: Dict[str, Any] = {}
    gecti = True

    def kayit(ad, kosul, ayr):
        nonlocal gecti
        R[ad] = {"gecti": bool(kosul), **ayr}
        gecti &= bool(kosul)

    # elle bant: gün 19 penceresi (gün 0..19) ORTA 10, SAPMA 1 -> ALT 8, ÜST 12
    k = b7_sent_kos(b7_taban())
    kayit("bant_elle", abs(k["ALT"][19, 0] - 8.0) < 1e-12 and abs(k["UST"][19, 0] - 12.0) < 1e-12
          and np.isnan(k["ALT"][18, 0]), {"ALT19": k["ALT"][19, 0], "UST19": k["UST"][19, 0]})
    # (1) alt banda değ + yeşil dön + üst banda çık: 1 işlem
    s1 = b7_taban() + [(10.0, 10.2, 7.5, 9.0),        # 20: temas (ALT 8; pencere 1..20 -> ORTA 10, SAPMA 1)
                       (9.0, 10.3, 8.9, 10.0),        # 21: yeşil, C > önceki, C > ALT -> sinyal
                       (10.2, 10.4, 10.0, 10.3),      # 22: giriş açılışı 10,2
                       (10.5, 12.8, 10.4, 12.5),      # 23: üst bant teması
                       (12.6, 12.7, 12.4, 12.5),      # 24: çıkış açılışı 12,6
                       (12.5, 12.6, 12.4, 12.45)]
    k = b7_sent_kos(s1)
    cl = np.array([b[3] for b in s1])
    alt20 = cl[1:21].mean() - 2 * cl[1:21].std(); ust23 = cl[4:24].mean() + 2 * cl[4:24].std()
    ust22 = cl[3:23].mean() + 2 * cl[3:23].std()
    tab = k["tab"]
    bek = [(21, 22, 24, False)]
    kayit("s1_tek_islem", list(zip(tab.t, tab.g, tab.x, tab.acik)) == bek and abs(alt20 - 8.0) < 1e-12
          and 12.8 >= ust23 and 10.4 < ust22,
          {"islem": tab.to_dict("records"), "ALT20_elle": alt20, "UST23_elle": ust23,
           "r_elle": 12.6 / 10.2 - 1})
    # (2) alt banda değ, kırmızı sürer: sinyal yok
    s2 = b7_taban() + [(10.0, 10.2, 7.5, 9.0)] + [(9.0 - 0.1 * i, 9.05 - 0.1 * i, 8.0 - 0.1 * i, 8.9 - 0.1 * i)
                                                  for i in range(8)]
    k = b7_sent_kos(s2)
    kayit("s2_kirmizi", len(k["tab"]) == 0 and not k["sig"].any(), {"ham_sinyal": int(k["sig"].sum())})
    # (3) dönüş mumu 6. günde (pencere dışı): C1'de sinyal yok
    s3 = b7_taban() + [(10.0, 10.2, 7.5, 9.0)] + [(9.6 - 0.05 * i, 9.7 - 0.05 * i, 9.45 - 0.05 * i, 9.5 - 0.05 * i)
                                                  for i in range(5)] + [(9.3, 9.9, 9.25, 9.8)]
    k = b7_sent_kos(s3)
    alt_say = k["alt"][:, 0].nonzero()[0].tolist()
    kayit("s3_pencere_disi", len(k["tab"]) == 0 and alt_say == [20] and not k["sig"][26, 0],
          {"alt_temas_gunleri": alt_say, "gun26_alt": k["ALT"][26, 0]})
    # (4) işlem açıkken ikinci sinyal sayılmaz
    s4 = b7_taban() + [(10.0, 10.2, 7.5, 9.0), (9.0, 10.3, 8.9, 10.0), (10.2, 10.4, 10.0, 10.3),
                       (10.2, 10.25, 6.5, 7.0),        # 23: ikinci temas
                       (7.0, 8.2, 6.9, 8.0),           # 24: yeşil dönüş -> ikinci ham sinyal (işlem açık)
                       (8.1, 9.0, 8.0, 8.9), (9.0, 10.0, 8.9, 9.9), (10.0, 13.9, 9.9, 13.5),  # 27: üst temas
                       (13.6, 13.7, 13.3, 13.5), (13.5, 13.6, 13.3, 13.4)]
    k = b7_sent_kos(s4)
    tab = k["tab"]
    hs = k["sig"][:, 0].nonzero()[0].tolist()
    kayit("s4_acikken_ikinci", len(tab) == 1 and tab.g.iloc[0] == 22 and 24 in hs and 21 in hs
          and k["say"]["acik_islem_varken_atlanan"] >= 1,
          {"ham_sinyal_gunleri": hs, "islem": tab.to_dict("records")})
    # (5) zararla kapanan: giriş sonrası düşüş, daha aşağıdaki üst banda değme
    s5 = b7_taban() + [(10.0, 10.2, 7.5, 9.0), (9.0, 10.3, 8.9, 10.0), (10.2, 10.4, 10.0, 10.3)]
    p = 10.3
    for i in range(6):
        p2 = p - 0.5
        s5.append((p, p + 0.05, p2 - 0.05, p2)); p = p2      # sert düşüş (kırmızı)
    for i in range(20):
        s5.append((p, p + 0.02, p - 0.02, p))                # yatay: bant daralır
    s5.append((p, p + 0.6, p - 0.02, p + 0.01))              # üst temas (fiyat girişin çok altında)
    s5.append((p + 0.01, p + 0.05, p - 0.02, p))             # çıkış açılışı
    s5.append((p, p + 0.02, p - 0.02, p))
    k = b7_sent_kos(s5)
    tab = k["tab"]
    ok = len(tab) >= 1
    r5 = None
    if ok:
        x = int(tab.x.iloc[0]); g = int(tab.g.iloc[0])
        r5 = s5[x][0] / s5[g][0] - 1
    kayit("s5_zarar", ok and tab.g.iloc[0] == 22 and not tab.acik.iloc[0] and r5 < 0,
          {"islem": tab.head(1).to_dict("records"), "r": r5})
    # (6) veri sonunda açık kalan
    s6 = b7_taban() + [(10.0, 10.2, 7.5, 9.0), (9.0, 10.3, 8.9, 10.0), (10.2, 10.4, 10.0, 10.3),
                       (10.25, 10.3, 10.1, 10.2), (10.2, 10.25, 10.05, 10.1)]
    k = b7_sent_kos(s6)
    tab = k["tab"]
    kayit("s6_acik", len(tab) == 1 and bool(tab.acik.iloc[0]) and tab.x.iloc[0] == len(s6) - 1,
          {"islem": tab.to_dict("records")})
    # (7) YAKIN sınırı: ALT 8, ÜST 12 -> Lf 8,6 KONUM 0,15 (temas), 8,61 (yok); Hf 11,4 KONUM 0,85 (temas), 11,39 (yok)
    ALT = np.full((4, 1), 8.0); UST = np.full((4, 1), 12.0); g7 = np.ones((4, 1), bool)
    Lf = np.array([[8.6], [8.61], [9.0], [9.0]]); Hf = np.array([[10.0], [10.0], [11.4], [11.39]])
    a, u = b7_temas(Hf, Lf, ALT, UST, g7, "C2")
    a1, u1 = b7_temas(Hf, Lf, ALT, UST, g7, "C1")
    kayit("s7_yakin_sinir", a[:, 0].tolist() == [True, False, False, False] and u[:, 0].tolist() == [False, False, True, False]
          and not a1.any() and not u1.any(),
          {"alt": a[:, 0].tolist(), "ust": u[:, 0].tolist(), "konum_8_6": float(b7_konum(np.array(8.6), 8.0, 12.0)),
           "konum_11_4": float(b7_konum(np.array(11.4), 8.0, 12.0))})
    # (8) geleceğe bakma: s1'in 25. gününden sonrası değişince 0 .. 24 sinyali / bant aynı
    s8 = s1[:25] + [(1.0, 50.0, 0.5, 40.0), (40.0, 41.0, 39.0, 40.5)]
    ka = b7_sent_kos(s1); kb = b7_sent_kos(s8)
    kayit("s8_gelecek", np.array_equal(ka["sig"][:25], kb["sig"][:25])
          and np.allclose(ka["ALT"][:25], kb["ALT"][:25], equal_nan=True), {})
    # (9) bağımsız döngülü referansla birebir (rastgele seriler, iki kol)
    rng = np.random.default_rng(7)
    esit = 0; top = 0
    for _ in range(30):
        n = 300
        c = 20 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
        o = c * np.exp(rng.normal(0, 0.01, n)); h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.01, n)))
        l_ = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.01, n)))
        bars = list(zip(o, h, l_, c))
        for kol in B7_KOLLAR:
            k = b7_sent_kos(bars, kol)
            ref = b7_referans(bars, kol)
            top += 1
            esit += int(list(zip(k["tab"].t, k["tab"].g, k["tab"].x, k["tab"].acik)) == ref)
    kayit("s9_referans", esit == top, {"esit": esit, "toplam": top})
    # (10) rastgele yürüyüş panelinde uçtan uca eşli fark sıfıra yakın
    R["s10_rastgele_panel"] = b7_rastgele_panel()
    gecti &= bool(R["s10_rastgele_panel"]["gecti"])
    R["gecti"] = gecti
    return R


def b7_referans(bars, kol: str) -> List[Tuple[int, int, int, bool]]:
    """Döngülü bağımsız referans (tek hisse; ev ve gec her gün doğru)."""
    a = np.array(bars, float)
    O, H, L, C = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
    T = len(a)
    alt_b = [np.nan] * T; ust_b = [np.nan] * T
    for s in range(19, T):
        w = C[s - 19:s + 1]
        m = sum(w) / 20.0
        sd = (sum((v - m) ** 2 for v in w) / 20.0) ** 0.5
        alt_b[s] = m - 2 * sd; ust_b[s] = m + 2 * sd

    def at(s):
        if np.isnan(alt_b[s]):
            return False
        if kol == "C1":
            return L[s] <= alt_b[s]
        gen = ust_b[s] - alt_b[s]
        return gen > 0 and (L[s] - alt_b[s]) / gen <= 0.15

    def ut(s):
        if np.isnan(ust_b[s]):
            return False
        if kol == "C1":
            return H[s] >= ust_b[s]
        gen = ust_b[s] - alt_b[s]
        return gen > 0 and (H[s] - alt_b[s]) / gen >= 0.85

    out = []; mesgul = -1
    for t in range(1, T - 1):
        if t < mesgul:
            continue
        if np.isnan(alt_b[t]):
            continue
        if not any(at(s) for s in range(max(0, t - 5), t)):
            continue
        if not (C[t] > alt_b[t] and C[t] > O[t] and C[t] > C[t - 1]):
            continue
        g = t + 1
        u = g
        while u < T and not ut(u):
            u += 1
        if u >= T - 1:
            out.append((t, g, T - 1, True)); break
        out.append((t, g, u + 1, False)); mesgul = u + 1
    return out


def b7_sent_panel(N: int = 300, T: int = 1500, seed: int = 3) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    tarih = pd.bdate_range("2013-01-02", periods=T)
    veri = {}
    for i in range(N):
        sig = rng.uniform(0.01, 0.04)
        c = 30 * np.exp(np.cumsum(rng.normal(0, sig, T)))
        o = c * np.exp(rng.normal(0, sig / 2, T))
        h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, sig / 2, T)))
        l_ = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, sig / 2, T)))
        v = rng.uniform(1e5, 1e6, T)
        veri[f"S{i:03d}"] = pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Adj Close": c, "Volume": v},
                                         index=tarih)
    P = IA.ia_panel_kur(veri, ad="sentetik", kesik=None)
    Hf = np.column_stack([veri[s]["High"].to_numpy() for s in P["sem"]])
    Lf = np.column_stack([veri[s]["Low"].to_numpy() for s in P["sem"]])
    return {"P": P, "Hf": Hf, "Lf": Lf}


def b7_rastgele_panel() -> Dict[str, Any]:
    """Uçtan uca kuru koşu (YALNIZ sentetik panel): işlem, eş, eşli fark; %95 aralık sıfırı içermeli."""
    S = b7_sent_panel()
    P = S["P"]
    K = IA.ia_kova(P, B7_DV_ESIK)
    ALT, UST = b7_bant(P["ACf"], P["gec"])
    R: Dict[str, Any] = {}
    ok = True
    for c in B7_KOLLAR:
        k = b7_kol_kur(P["ACf"], P["AO"], P["gec"], S["Hf"], S["Lf"], K["ev"], ALT, UST, c, P["tarih"])
        tab = k["tab"]
        tab = tab[~tab["cikis_gecersiz"]].reset_index(drop=True)
        hv = b7_havuz(k["sig"], k["alt"], K["ev"])
        es = b7_es_kur(P, K, hv, tab, None)
        r = b7_islem_r(P, tab)
        m = es["n"] > 0
        f = r[m] - es["S"][m] / es["n"][m]
        kid = pd.factorize(pd.DatetimeIndex(P["tarih"][tab["g"].to_numpy()[m]]).to_period("M"))[0]
        W = b7_W(int(kid.max()) + 1, 2000, 5)
        bo = b7_boot(f, kid, W)
        R[c] = {"islem": int(len(tab)), "esli": int(m.sum()), "ort": float(f.mean()), "alt": bo["alt"], "ust": bo["ust"]}
        ok &= bool(bo["alt"] <= 0 <= bo["ust"]) and m.sum() >= 100
    R["gecti"] = ok
    return R


# ------------------------------------------------------------------ KESME TESTİ
def b7_kesme(P, K, Hf, Lf, ALT, UST, kol) -> Dict[str, Any]:
    tv = P["tarih"].to_numpy("datetime64[ns]")
    R: Dict[str, Any] = {"gecti": True}
    for kes in B7_KESIMLER:
        t0 = time.time()
        c = int(np.searchsorted(tv, np.datetime64(pd.Timestamp(kes)), side="right") - 1)
        Pk = {"ad": "kesik", "tarih": P["tarih"][:c + 1], "sem": P["sem"], "j": P["j"],
              "AO": P["AO"][:c + 1].copy(), "ACf": P["ACf"][:c + 1].copy(), "gec": P["gec"][:c + 1].copy(),
              "DV": P["DV"][:c + 1].copy()}
        IA._turet(Pk)
        IA._kimlik_ver(Pk)
        Kk = IA.ia_kova(Pk, B7_DV_ESIK)
        Hk = Hf[:c + 1].copy(); Lk = Lf[:c + 1].copy()
        Ak, Uk = b7_bant(Pk["ACf"], Pk["gec"])
        r = {"kesim_satiri": c, "ev_fark": int((Kk["ev"] != K["ev"][:c + 1]).sum()),
             "k3_fark": int((Kk["k3"] != K["k3"][:c + 1]).sum()), "k2_fark": int((Kk["k2"] != K["k2"][:c + 1]).sum()),
             "bant_fark": int((~np.isclose(Ak, ALT[:c + 1], rtol=0, atol=0, equal_nan=True)).sum()
                              + (~np.isclose(Uk, UST[:c + 1], rtol=0, atol=0, equal_nan=True)).sum())}
        for kn in B7_KOLLAR:
            kk = b7_kol_kur(Pk["ACf"], Pk["AO"], Pk["gec"], Hk, Lk, Kk["ev"], Ak, Uk, kn, Pk["tarih"])
            r[f"{kn}_sinyal_fark"] = int((kk["sig"] != kol[kn]["sig"][:c + 1]).sum())
            tf = kol[kn]["tab"]; tk = kk["tab"]
            a = set(map(tuple, tf.loc[(~tf.acik) & (tf.x <= c), ["j", "t", "g", "x"]].to_numpy().tolist()))
            b = set(map(tuple, tk.loc[(~tk.acik) & (tk.x <= c), ["j", "t", "g", "x"]].to_numpy().tolist()))
            r[f"{kn}_kapanmis_islem"] = len(a)
            r[f"{kn}_islem_fark"] = len(a ^ b)
        top = sum(v for kk_, v in r.items() if kk_.endswith("_fark"))
        r["toplam_fark"] = int(top); r["sure_sn"] = round(time.time() - t0, 1)
        R[kes] = r
        R["gecti"] &= top == 0
        for a_ in [a_ for a_ in list(IA._IA_BELLEK) if Pk["_kimlik"] in a_]:
            IA._IA_BELLEK.pop(a_, None)
        del Pk, Kk, Hk, Lk, Ak, Uk
        gc.collect()
        b7_log.info("kesim %s: fark %d (%.0f sn)", kes, top, r["sure_sn"])
    return R


def b7_cmd_test() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("test")
    t0 = time.time()
    R: Dict[str, Any] = {"zaman": b7_simdi(), "surum": B7_SURUM}
    R["sentetik"] = b7_sentetik()
    b7_log.info("sentetik: %s", R["sentetik"]["gecti"])
    P, K, Hf, Lf, ALT, UST, kol = b7_ortam()
    R["kesme"] = b7_kesme(P, K, Hf, Lf, ALT, UST, kol)
    R["gecti"] = bool(R["sentetik"]["gecti"] and R["kesme"]["gecti"])
    R["sure_sn"] = round(time.time() - t0, 1)
    b7_json_yaz(R, B7_TEST_JSON)
    return R


# ------------------------------------------------------------------ EŞ YAPISI
def b7_es_kur(P, K, havuz: np.ndarray, tab: pd.DataFrame, cs: Optional[np.ndarray]) -> Dict[str, np.ndarray]:
    """Her işlem için eş üyeleri (B7): sembol indeksleri jm ve getirileri Rm (ofsetli düz dizi), n, toplam S, düzey."""
    T = len(P["tarih"])
    son = T - 1
    tt = tab["t"].to_numpy(np.int64); tx = tab["x"].to_numpy(np.int64); ta = tab["acik"].to_numpy(bool)
    tj = tab["j"].to_numpy(np.int64)
    n_tr = len(tab)
    key = tt * (2 * (T + 1)) + tx * 2 + ta.astype(np.int64)
    ukey, inv = np.unique(key, return_inverse=True)
    pt = ukey // (2 * (T + 1)); rem = ukey % (2 * (T + 1)); px = rem // 2; pa = (rem % 2).astype(bool)
    sira = np.argsort(inv, kind="stable")
    sinv = inv[sira]
    n = np.zeros(n_tr, np.int64); S = np.zeros(n_tr); duz = np.zeros(n_tr, np.int8)
    off = np.zeros(n_tr, np.int64)
    jm_l: List[np.ndarray] = []; rm_l: List[np.ndarray] = []
    pos = 0
    AO = P["AO"]; ACf = P["ACf"]; gec = P["gec"]
    for c0 in range(0, len(ukey), B7_ES_PARCA):
        c1 = min(len(ukey), c0 + B7_ES_PARCA)
        t_ = pt[c0:c1]; x_ = px[c0:c1]; a_ = pa[c0:c1]
        AOg = AO[t_ + 1]
        EX = np.where(a_[:, None], ACf[x_], AO[x_])
        with np.errstate(invalid="ignore", divide="ignore"):
            Rr = EX / AOg - 1.0
        M = havuz[t_] & gec[t_ + 1] & (a_[:, None] | gec[x_]) & np.isfinite(Rr)
        if cs is not None:
            M &= (cs[x_] - cs[t_]) == 0
        k3 = K["k3"][t_]; k2 = K["k2"][t_]
        bi = np.searchsorted(sinv, c0, side="left"); bs = np.searchsorted(sinv, c1, side="left")
        for q in sira[bi:bs]:
            p = inv[q] - c0; j = tj[q]
            m = M[p] & (k3[p] == k3[p, j]); d = 3
            if m.sum() < B7_MIN_ES:
                m = M[p] & (k2[p] == k2[p, j]); d = 2
                if m.sum() < B7_MIN_ES:
                    off[q] = pos; continue
            idx = np.nonzero(m)[0]
            v = Rr[p, idx]
            jm_l.append(idx.astype(np.int32)); rm_l.append(v)
            off[q] = pos; n[q] = len(idx); S[q] = float(v.sum()); duz[q] = d
            pos += len(idx)
    jm = np.concatenate(jm_l) if jm_l else np.zeros(0, np.int32)
    Rm = np.concatenate(rm_l) if rm_l else np.zeros(0)
    return {"n": n, "S": S, "duz": duz, "off": off, "jm": jm, "Rm": Rm}


def b7_islem_r(P, tab: pd.DataFrame) -> np.ndarray:
    j = tab["j"].to_numpy(); g = tab["g"].to_numpy(); x = tab["x"].to_numpy(); a = tab["acik"].to_numpy(bool)
    ex = np.where(a, P["ACf"][x, j], P["AO"][x, j])
    with np.errstate(invalid="ignore", divide="ignore"):
        return ex / P["AO"][g, j] - 1.0


def b7_es_hazir(kol_ad: str, P=None, K=None) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    """Ana tablo (çıkış geçerli) + eş yapısı; yoksa kurulur ve es_<kol>.npz'ye yazılır (getiri yalnız üyelerin)."""
    tab = pd.read_parquet(b7_ham_pq(kol_ad))
    tab = tab[~tab["cikis_gecersiz"]].reset_index(drop=True)
    yol = b7_es_npz(kol_ad)
    if os.path.exists(yol):
        z = np.load(yol)
        es = {k: z[k] for k in z.files}
        if len(es["n"]) != len(tab):
            raise B7Hata("eş yapısı işlem tablosuyla hizalı değil")
        return tab, es
    if P is None:
        P, K = b7_panel()
    z = np.load(b7_isaret_npz(kol_ad))
    hv = b7_havuz(z["sig"], z["alt"], K["ev"])
    t0 = time.time()
    es = b7_es_kur(P, K, hv, tab, IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD))
    b7_log.info("eş yapısı %s: %d işlem, %d üye (%.0f sn)", kol_ad, len(tab), len(es["jm"]), time.time() - t0)
    np.savez(yol, **es)
    return tab, es


# ------------------------------------------------------------------ İSTATİSTİK
def b7_W(K: int, B: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.multinomial(K, np.full(K, 1.0 / K), size=B).astype(np.float64)


def b7_boot(f: np.ndarray, kid: np.ndarray, W: np.ndarray) -> Dict[str, Any]:
    """Ay kümeli bootstrap (küme toplamları önceden): ortalama, %95, tek yanlı p."""
    m = np.isfinite(f)
    K = W.shape[1]
    if m.sum() == 0:
        return {"n": 0, "ort": None, "alt": np.nan, "ust": np.nan, "p_tek": np.nan}
    s = np.bincount(kid[m], weights=f[m], minlength=K); c = np.bincount(kid[m], minlength=K).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = (W @ s) / (W @ c)
    b = b[np.isfinite(b)]
    return {"n": int(m.sum()), "ort": float(f[m].mean()) if m.any() else None,
            "alt": float(np.percentile(b, 2.5)), "ust": float(np.percentile(b, 97.5)),
            "p_tek": float((np.sum(b <= 0) + 1) / (len(b) + 1))}


def b7_kume(gun: pd.Series) -> Tuple[np.ndarray, int]:
    d = pd.to_datetime(gun)
    kid = pd.factorize((d.dt.year * 12 + d.dt.month).to_numpy(), sort=True)[0]
    return kid, int(kid.max()) + 1


def b7_kosul(f: np.ndarray, kid: np.ndarray, W: np.ndarray, hkid: List[Tuple[np.ndarray, np.ndarray, np.ndarray]]
             ) -> Dict[str, Any]:
    """(a) - (e) şartları. hkid: hücre başına (maske, hücre küme kimliği, hücre W)."""
    m = np.isfinite(f)
    v = f[m]
    n = len(v)
    bo = b7_boot(f, kid, W)
    med = float(np.median(v)) if n else np.nan
    if n > 10:
        top = np.argpartition(-v, 10)[:10]
        kal = np.delete(v, top)
        ilk10 = float(kal.mean())
    else:
        ilk10 = np.nan
    ters = []; H = {}
    for ad, (hm, hk, hW) in zip([h[0] for h in B7_HUCRELER], hkid):
        mm = hm & m
        if mm.sum() == 0:
            H[ad] = {"n": 0}; continue
        hb = b7_boot(np.where(mm, f, np.nan)[hm], hk, hW)
        H[ad] = hb
        if hb["n"] >= B7_HUCRE_MIN and hb["ust"] < 0:
            ters.append(ad)
    return {"n": n, "boot": bo, "medyan": med, "ilk10_haric": ilk10, "hucre": H, "ters": ters,
            "a": n >= B7_MIN_N, "b": bo["alt"] > 0, "c": med > 0, "d": ilk10 > 0, "e": len(ters) == 0}


def b7_hucre_kid(gun: pd.Series, B: int, seed: int):
    yil = pd.to_datetime(gun).dt.year.to_numpy()
    out = []
    for i, (ad, a, b) in enumerate(B7_HUCRELER):
        hm = (yil >= a) & (yil <= b)
        if hm.sum() == 0:
            out.append((hm, np.zeros(0, np.int64), np.zeros((B, 1))))
            continue
        hk, Kh = b7_kume(pd.Series(pd.to_datetime(gun).to_numpy()[hm]))
        out.append((hm, hk, b7_W(Kh, B, seed + 100 + i)))
    return out


def b7_pl_fark(es: Dict[str, np.ndarray], rng: np.random.Generator) -> np.ndarray:
    """PL-EŞ: her işlem yerine eş kümesinden rastgele üye; farkı = üye - kalan üyelerin ortalaması."""
    n = es["n"]
    u = rng.random(len(n))
    k = np.minimum((u * n).astype(np.int64), np.maximum(n - 1, 0))
    idx = es["off"] + k
    v = es["Rm"][np.minimum(idx, max(len(es["Rm"]) - 1, 0))] if len(es["Rm"]) else np.full(len(n), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        f = v - (es["S"] - v) / (n - 1)
    f[(n - 1) < B7_MIN_ES] = np.nan
    return f


def b7_ana_maske(tab: pd.DataFrame, es: Dict[str, np.ndarray]) -> np.ndarray:
    """Ana tablo: çıkış geçerli (tab zaten süzülü), x3'süz, eşli."""
    return (~tab["x3"].to_numpy(bool)) & (es["n"] > 0)


def b7_cmd_kalibrasyon() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("kalibrasyon")
    if not os.path.exists(B7_TEST_JSON) or not b7_joku(B7_TEST_JSON).get("gecti"):
        raise B7Hata("test geçmemiş")
    t0 = time.time()
    P, K = b7_panel()
    R: Dict[str, Any] = {"zaman": b7_simdi(), "surum": B7_SURUM, "tekrar": B7_KAL_TEKRAR, "B": B7_PL_B}
    for c in B7_KOLLAR:
        tab, es = b7_es_hazir(c, P, K)
        am = b7_ana_maske(tab, es)
        tab = tab[am].reset_index(drop=True)
        es = b7_es_alt(es, am)
        kid, Kc = b7_kume(tab["giris_gunu"])
        W = b7_W(Kc, B7_PL_B, B7_KAL_TOHUM)
        hk = b7_hucre_kid(tab["giris_gunu"], B7_PL_B, B7_KAL_TOHUM)
        rng = np.random.default_rng(B7_KAL_TOHUM + (0 if c == "C1" else 1))
        yanlis = 0; yakala_b = 0; yakala_aday = 0; alt_l = []
        for r in range(B7_KAL_TEKRAR):
            f = b7_pl_fark(es, rng)
            k0 = b7_kosul(f, kid, W, hk)
            yanlis += int(k0["a"] and k0["b"] and k0["c"] and k0["d"] and k0["e"])
            k1 = b7_kosul(f + B7_GOM, kid, W, hk)
            yakala_b += int(k1["b"])
            yakala_aday += int(k1["a"] and k1["b"] and k1["c"] and k1["d"] and k1["e"])
            alt_l.append(k0["boot"]["alt"])
        R[c] = {"n_islem": int(len(tab)), "yanlis_aday_payi": yanlis / B7_KAL_TEKRAR,
                "yakalama_b_payi": yakala_b / B7_KAL_TEKRAR, "yakalama_aday_payi": yakala_aday / B7_KAL_TEKRAR,
                "yanlis_tamam": yanlis / B7_KAL_TEKRAR <= B7_KAL_YANLIS,
                "yakalama_tamam": yakala_b / B7_KAL_TEKRAR >= B7_KAL_YAKALA,
                "bos_alt_uc_ortancasi": float(np.median(alt_l))}
        b7_log.info("kalibrasyon %s: %s", c, R[c])
    R["sure_sn"] = round(time.time() - t0, 1)
    b7_json_yaz(R, B7_KAL_JSON)
    return R


def b7_es_alt(es: Dict[str, np.ndarray], m: np.ndarray) -> Dict[str, np.ndarray]:
    return {"n": es["n"][m], "S": es["S"][m], "duz": es["duz"][m], "off": es["off"][m], "jm": es["jm"], "Rm": es["Rm"]}


def b7_cmd_plasebo() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("plasebo")
    if not os.path.exists(B7_TEST_JSON) or not b7_joku(B7_TEST_JSON).get("gecti"):
        raise B7Hata("test geçmemiş")
    if not os.path.exists(B7_KAL_JSON):
        raise B7Hata("önce kalibrasyon")
    t0 = time.time()
    P, K = b7_panel()
    R: Dict[str, Any] = {"zaman": b7_simdi(), "surum": B7_SURUM, "B": B7_PL_B}
    for c in B7_KOLLAR:
        tab, es = b7_es_hazir(c, P, K)
        am = b7_ana_maske(tab, es)
        tab = tab[am].reset_index(drop=True)
        es = b7_es_alt(es, am)
        kid, Kc = b7_kume(tab["giris_gunu"])
        W = b7_W(Kc, B7_PL_B, B7_PL_TOHUM)
        rng = np.random.default_rng(B7_PL_TOHUM + (0 if c == "C1" else 1))
        ort_l, alt_l, ust_l = [], [], []
        tekrar = 0
        while True:
            for _ in range(B7_PL_TEKRAR if tekrar == 0 else 500):
                f = b7_pl_fark(es, rng)
                bo = b7_boot(f, kid, W)
                ort_l.append(bo["ort"]); alt_l.append(bo["alt"]); ust_l.append(bo["ust"])
                tekrar += 1
            se = float(np.std(ort_l) / np.sqrt(len(ort_l)))
            if se <= B7_PL_YAN / 3 or tekrar >= B7_PL_MAX:
                break
        ort = np.array(ort_l); alt = np.array(alt_l); ust = np.array(ust_l)
        pay = float(np.mean(alt > 0)); yan = float(ort.mean())
        R[c] = {"n_islem": int(len(tab)), "tekrar": tekrar, "alt_uc_pozitif_payi": pay,
                "ust_uc_negatif_payi": float(np.mean(ust < 0)), "ortalama_yanlilik": yan,
                "yanlilik_se": se, "temiz": bool(pay <= B7_PL_PAY and abs(yan) <= B7_PL_YAN),
                "se_tamam": bool(se <= B7_PL_YAN / 3)}
        b7_log.info("plasebo %s: %s", c, R[c])
    R["sure_sn"] = round(time.time() - t0, 1)
    b7_json_yaz(R, B7_PL_JSON)
    return R


# ------------------------------------------------------------------ P2 PORTFÖY
def b7_p2_sec(g: np.ndarray, x: np.ndarray, rng: np.random.Generator, yuva: int = B7_YUVA
              ) -> Tuple[np.ndarray, np.ndarray]:
    """Yuvaya giren işlemler (indeks) ve yuvaları; aynı gün sıra rastgele; x <= g ise yuva boşalır."""
    o = np.argsort(g, kind="stable")
    gs = g[o]
    ug, bas = np.unique(gs, return_index=True)
    bit = np.append(bas[1:], len(gs))
    yigin: List[Tuple[int, int]] = []
    bos = list(range(yuva))
    acc_i: List[int] = []; acc_s: List[int] = []
    for k in range(len(ug)):
        gg = int(ug[k])
        while yigin and yigin[0][0] <= gg:
            _, s = heapq.heappop(yigin); bos.append(s)
        if not bos:
            continue
        aday = o[bas[k]:bit[k]]
        f = len(bos)
        sec = rng.permutation(aday)[:f] if len(aday) > 1 else aday
        bos.sort()
        for i in sec:
            s = bos.pop(0)
            acc_i.append(int(i)); acc_s.append(s)
            heapq.heappush(yigin, (int(x[i]), s))
    return np.array(acc_i, np.int64), np.array(acc_s, np.int64)


def b7_p2_deger(acc_i, acc_s, g, x, r, jj, Yr, ACf, AO, maliyet: float = 0.0, yuva: int = B7_YUVA) -> np.ndarray:
    """Yıl sonu portföy değerleri (len(Yr)); açık işlem yıl sonu kapanışıyla değerlenir."""
    V = np.zeros(len(Yr))
    for s in range(yuva):
        sel = acc_i[acc_s == s]
        if len(sel) == 0:
            V += 1.0 / yuva; continue
        sel = sel[np.argsort(g[sel], kind="stable")]
        gs = g[sel]; xs = x[sel]
        carp = (1.0 + r[sel]) * (1.0 - maliyet)
        cap_son = (1.0 / yuva) * np.cumprod(carp)
        cap_once = np.concatenate([[1.0 / yuva], cap_son[:-1]])
        for yi, Y in enumerate(Yr):
            k = int(np.searchsorted(gs, Y, side="right") - 1)
            if k < 0:
                V[yi] += 1.0 / yuva
            elif xs[k] <= Y:
                V[yi] += cap_son[k]
            else:
                i = sel[k]
                V[yi] += cap_once[k] * ACf[Y, jj[i]] / AO[g[i], jj[i]]
    return V


def b7_yillik(V: np.ndarray) -> np.ndarray:
    return V / np.concatenate([[1.0], V[:-1]]) - 1.0


def b7_hep_tut_L(P, K, rbas: int) -> pd.Series:
    """L evreni eşit ağırlıklı günlük açılıştan açılışa ortalama (B14); yıllık bileşik."""
    AO = P["AO"]; gec = P["gec"]; ev = K["ev"]
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    T = len(P["tarih"])
    yil = P["tarih"].year.to_numpy()
    gun = np.full(T, np.nan)
    for d in range(rbas, T - 1):
        m = ev[d - 1] & gec[d] & gec[d + 1] & ((cs[d + 1] - cs[d]) == 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            v = AO[d + 1, m] / AO[d, m] - 1.0
        v = v[np.isfinite(v)]
        gun[d] = v.mean() if len(v) else 0.0
    s = pd.Series(gun[rbas:T - 1], index=yil[rbas:T - 1])
    return (1 + s).groupby(level=0).prod() - 1


def b7_p2(P, K, tab: pd.DataFrame, es: Dict[str, np.ndarray], r: np.ndarray, kol_ad: str) -> Dict[str, Any]:
    T = len(P["tarih"])
    tarih = P["tarih"]
    rbas, _ = b7_satir_sinir(tarih)
    yillar = list(range(2014, 2027))
    yil = tarih.year.to_numpy()
    Yr = np.array([int(np.nonzero(yil == y)[0].max()) for y in yillar])
    g = tab["g"].to_numpy(np.int64); x = tab["x"].to_numpy(np.int64); jj = tab["j"].to_numpy(np.int64)
    ACf, AO = P["ACf"], P["AO"]
    kural, kural_m, rast = [], [], []
    rng_r = np.random.default_rng(B7_P2_TOHUM + 999 + (0 if kol_ad == "C1" else 1))
    yuvaya_giren = []
    for k in range(B7_SIRALAMA):
        rng = np.random.default_rng(B7_P2_TOHUM + k + (0 if kol_ad == "C1" else 10_000))
        ai, as_ = b7_p2_sec(g, x, rng)
        yuvaya_giren.append(len(ai))
        kural.append(b7_p2_deger(ai, as_, g, x, r, jj, Yr, ACf, AO))
        kural_m.append(b7_p2_deger(ai, as_, g, x, r, jj, Yr, ACf, AO, B7_MALIYET))
        # rastgele portföy: yuvaya giren her işlem yerine eş kümesinden rastgele üye
        n = es["n"][ai]
        kk = np.minimum((rng_r.random(len(ai)) * n).astype(np.int64), n - 1)
        idx = es["off"][ai] + kk
        rr = np.zeros(len(r)); jr = jj.copy()
        rr[ai] = es["Rm"][idx]; jr[ai] = es["jm"][idx]
        rast.append(b7_p2_deger(ai, as_, g, x, rr, jr, Yr, ACf, AO))
    kural = np.array(kural); kural_m = np.array(kural_m); rast = np.array(rast)
    hep = b7_hep_tut_L(P, K, rbas)
    ky = np.array([b7_yillik(v) for v in kural]); kmy = np.array([b7_yillik(v) for v in kural_m])
    ry = np.array([b7_yillik(v) for v in rast])
    yil_sayi = (tarih[-1] - tarih[rbas]).days / 365.25
    tablo = []
    for i, y in enumerate(yillar):
        tablo.append({"yil": str(y), "kural_ortanca": float(np.median(ky[:, i])), "kural_p5": float(np.percentile(ky[:, i], 5)),
                      "kural_p95": float(np.percentile(ky[:, i], 95)), "kural_maliyetli": float(np.median(kmy[:, i])),
                      "hep_tut_L": float(hep.get(y, np.nan)), "rastgele_p5": float(np.percentile(ry[:, i], 5)),
                      "rastgele_p50": float(np.median(ry[:, i])), "rastgele_p90": float(np.percentile(ry[:, i], 90)),
                      "rastgele_p95": float(np.percentile(ry[:, i], 95))})
    kt = kural[:, -1] - 1; kmt = kural_m[:, -1] - 1; rt = rast[:, -1] - 1
    hep_top = float(np.prod(1 + hep.to_numpy()) - 1)
    kural_ort = float(np.median(kt))
    top = {"yil": "toplam", "kural_ortanca": kural_ort, "kural_p5": float(np.percentile(kt, 5)),
           "kural_p95": float(np.percentile(kt, 95)), "kural_maliyetli": float(np.median(kmt)),
           "hep_tut_L": hep_top, "rastgele_p5": float(np.percentile(rt, 5)), "rastgele_p50": float(np.median(rt)),
           "rastgele_p90": float(np.percentile(rt, 90)), "rastgele_p95": float(np.percentile(rt, 95))}
    tablo.append(top)

    def cagr(v):
        return float((1 + v) ** (1 / yil_sayi) - 1)
    return {"tablo": tablo, "yil_sayisi": yil_sayi, "kural_toplam_ortanca": kural_ort,
            "kural_yillik_bilesik": cagr(kural_ort), "kural_maliyetli_toplam": float(np.median(kmt)),
            "kural_maliyetli_yillik": cagr(float(np.median(kmt))), "hep_tut_L_toplam": hep_top,
            "hep_tut_L_yillik": cagr(hep_top), "rastgele_ortanca_toplam": float(np.median(rt)),
            "rastgele_ortanca_yillik": cagr(float(np.median(rt))),
            "kural_rastgele_yuzdelik": float(np.mean(rt < kural_ort)),
            "g_sarti": bool(kural_ort > np.percentile(rt, 90)),
            "yuvaya_giren_ortanca": float(np.median(yuvaya_giren))}


# ------------------------------------------------------------------ P1
def b7_p1(P, K, tab_tum: pd.DataFrame, r_tum: np.ndarray) -> Dict[str, Any]:
    """Hisse başına hesap (B13). tab_tum: çıkışı geçerli bütün işlemler (x3 dahil), r_tum getirileri."""
    T = len(P["tarih"]); son = T - 1
    rbas, _ = b7_satir_sinir(P["tarih"])
    ev = K["ev"]; gec = P["gec"]; AO = P["AO"]; ACf = P["ACf"]
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    evb = ev.copy(); evb[:max(0, rbas - 1)] = False
    ilk = np.where(evb.any(0), evb.argmax(0), -1)
    tr = tab_tum.assign(r=r_tum)
    grp = {j: d for j, d in tr.groupby("j")}
    satir = []
    x3_disi = 0
    for j in np.nonzero(ilk >= 0)[0]:
        s0 = int(ilk[j])
        h0 = s0 + 1
        while h0 <= son and not gec[h0, j]:
            h0 += 1
        if h0 >= son:
            continue
        if cs[son, j] - cs[h0 - 1, j] > 0:
            x3_disi += 1; continue
        hep = ACf[son, j] / AO[h0, j] - 1.0
        d = grp.get(j)
        if d is None or len(d) == 0:
            k0 = k1 = 0.0; sure = 0; nis = 0
        else:
            rr = d["r"].to_numpy()
            k0 = float(np.prod(1 + rr) - 1); k1 = float(np.prod((1 + rr) * (1 - B7_MALIYET)) - 1)
            sure = int((d["x"] - d["g"]).sum()); nis = len(d)
        satir.append((j, hep, k0, k1, sure, son - h0, nis))
    D = pd.DataFrame(satir, columns=["j", "hep", "kural", "kural_m", "sure", "gun", "islem"])

    def oz(v):
        return {"ortanca": float(np.median(v)), "ortalama": float(np.mean(v)), "karda_pay": float(np.mean(v > 0))}
    return {"hisse": int(len(D)), "x3_nedeniyle_disarida": x3_disi, "kural": oz(D["kural"]),
            "kural_maliyetli": oz(D["kural_m"]), "hep_tut": oz(D["hep"]),
            "kural_hep_tutu_gecen_pay": float(np.mean(D["kural"] > D["hep"])),
            "kural_maliyetli_hep_tutu_gecen_pay": float(np.mean(D["kural_m"] > D["hep"])),
            "islemde_gun_payi_havuz": float(D["sure"].sum() / D["gun"].sum()),
            "islemde_gun_payi_hisse_ortancasi": float(np.median(D["sure"] / D["gun"])),
            "hisse_basi_islem_ortancasi": float(np.median(D["islem"]))}


# ------------------------------------------------------------------ İŞLEM TABLOSU / BİLGİ
def b7_islem_ozet(r: np.ndarray, sure: np.ndarray, acik: np.ndarray, hisse: Optional[np.ndarray] = None
                  ) -> Dict[str, Any]:
    m = np.isfinite(r)
    r = r[m]; sure = sure[m]; acik = acik[m]
    if len(r) == 0:
        return {"n": 0}
    out = {"n": int(len(r)), "kazanan_payi": float(np.mean(r > 0)), "ortalama": float(r.mean()),
           "ortanca": float(np.median(r)), "en_kotu_5": float(np.percentile(r, 5)),
           "en_kotu_1": float(np.percentile(r, 1)), "en_iyi_5": float(np.percentile(r, 95)),
           "r_le_eksi20_payi": float(np.mean(r <= -0.20)), "sure_ortanca": float(np.median(sure)),
           "sure_p90": float(np.percentile(sure, 90)), "sure_gt60_payi": float(np.mean(sure > 60)),
           "acik_kalan": int(acik.sum()), "acik_kalan_payi": float(acik.mean())}
    if hisse is not None:
        out["hisse"] = int(len(np.unique(hisse[m])))
    return out


def b7_bilgi_cikis(P, tab: pd.DataFrame, LEV: np.ndarray, Hf: np.ndarray, Lf: np.ndarray) -> Dict[str, np.ndarray]:
    """Alternatif çıkışlar (bilgi; B16): limit, stop, 60 gün sınırı; kapanıştan giriş."""
    T = len(P["tarih"]); son = T - 1
    AO = P["AO"]; ACf = P["ACf"]; gec = P["gec"]
    j = tab["j"].to_numpy(); t = tab["t"].to_numpy(); g = tab["g"].to_numpy(); x = tab["x"].to_numpy()
    a = tab["acik"].to_numpy(bool)
    ex = np.where(a, ACf[x, j], AO[x, j])
    with np.errstate(invalid="ignore", divide="ignore"):
        r_kapanis = ex / ACf[t, j] - 1.0
    # limit: ilk u' >= g ki Hf[u'] >= LEV[u'-1]; fiyat max(AO[u'], LEV[u'-1])
    LEVp = np.vstack([np.full((1, LEV.shape[1]), np.nan), LEV[:-1]])
    with np.errstate(invalid="ignore"):
        lim = gec & np.isfinite(LEVp) & (Hf >= LEVp)
    nxl = b7_sonraki(lim)
    del lim
    u2 = nxl[g, j].astype(np.int64)
    del nxl
    var = u2 <= son
    u2c = np.minimum(u2, son)
    with np.errstate(invalid="ignore", divide="ignore"):
        r_lim = np.where(var, np.maximum(AO[u2c, j], LEVp[u2c, j]), ACf[son, j]) / AO[g, j] - 1.0
    del LEVp
    # stop: g .. u arasında kapanış < min(Lf[t-5 .. t-1]) -> ertesi açılış
    ACfT = np.ascontiguousarray(P["ACf"].T)
    with np.errstate(invalid="ignore"):
        sev = np.nanmin(np.stack([Lf[np.maximum(t - k, 0), j] for k in range(1, B7_GERI + 1)]), axis=0)
    r_stop = np.full(len(tab), np.nan)
    for i in range(len(tab)):
        jj = j[i]; gg = g[i]
        u_son = (x[i] - 1) if not a[i] else son
        cc = ACfT[jj, gg:u_son + 1]
        st = np.flatnonzero(cc < sev[i])
        if len(st) and gg + int(st[0]) < (u_son if not a[i] else son + 1):
            d = gg + int(st[0])
            if d + 1 <= son:
                r_stop[i] = AO[d + 1, jj] / AO[gg, jj] - 1.0 if gec[d + 1, jj] else np.nan
            else:
                r_stop[i] = ACf[son, jj] / AO[gg, jj] - 1.0
        else:
            r_stop[i] = ex[i] / AO[gg, jj] - 1.0
    del ACfT
    # 60 gün sınırı
    sure = x - g
    r60 = ex / AO[g, j] - 1.0
    uz = sure > B7_SURE_SINIR
    g60 = np.minimum(g + B7_SURE_SINIR, son)
    with np.errstate(invalid="ignore", divide="ignore"):
        alt60 = np.where(gec[g60, j], AO[g60, j] / AO[g, j] - 1.0, np.nan)
    r60 = np.where(uz, alt60, r60)
    return {"r_kapanistan_giris": r_kapanis, "r_limit": r_lim, "r_stop": r_stop, "r_60gun": r60}


def b7_bilgi_alt(f: np.ndarray, r: np.ndarray, gun: pd.Series, maske: np.ndarray, seed: int) -> Dict[str, Any]:
    if maske.sum() == 0:
        return {"n": 0}
    kid, Kc = b7_kume(gun[maske].reset_index(drop=True))
    bo = b7_boot(f[maske], kid, b7_W(Kc, B7_B_ALT, seed))
    rr = r[maske]
    return {"n": int(maske.sum()), "esli_fark": bo, "r_ortalama": float(np.mean(rr)), "r_ortanca": float(np.median(rr)),
            "kazanan_payi": float(np.mean(rr > 0))}


def b7_karar(ko: Dict[str, Any], pl_temiz: bool, g_sarti: bool, kal: Dict[str, Any]) -> Dict[str, Any]:
    s = {k: bool(ko[k]) for k in "abcde"}
    s["f"] = bool(pl_temiz); s["g"] = bool(g_sarti)
    ust = ko["boot"]["ust"]
    if not s["a"]:
        et = "ÖLÇÜLEMEDİ (örneklem yetersiz)"
    elif not s["e"]:
        et = "TUTMADI (anlamlı ters hücre)"
    elif not s["b"]:
        et = "TUTMADI" if ust < B7_TUTMADI_UST else "ÖLÇÜLEMEDİ"
    elif not s["f"]:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif not (s["c"] and s["d"]):
        et = "ÖLÇÜLEMEDİ (çarpıklık / tek işlem)"
    elif not s["g"]:
        et = "GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL"
    else:
        et = "ADAY"
    not_ = []
    if et.startswith("TUTMADI") and not kal.get("yakalama_tamam", True):
        et = "ÖLÇÜLEMEDİ (kalibrasyon: +1 puan yakalama < %80)"; not_.append("kalibrasyon bağı")
    if et == "ADAY" and not kal.get("yanlis_tamam", True):
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU; yanlış ADAY > %5)"; not_.append("kalibrasyon bağı")
    return {"sartlar": s, "etiket": et, "not": not_}


# ------------------------------------------------------------------ KOŞU
def b7_cmd_kos() -> Dict[str, Any]:
    b7_kapi()
    b7_dosya_log("kos")
    if os.path.exists(B7_KOS_KILIT):
        raise B7Hata("kos daha önce koştu (kos_yapildi.txt); ikinci koşu yok")
    if not os.path.exists(B7_TEST_JSON) or not b7_joku(B7_TEST_JSON).get("gecti"):
        raise B7Hata("test geçmemiş")
    for y in (B7_KAL_JSON, B7_PL_JSON):
        if not os.path.exists(y):
            raise B7Hata(f"önce kalibrasyon / plasebo: {y}")
    KAL = b7_joku(B7_KAL_JSON); PL = b7_joku(B7_PL_JSON)
    with open(B7_KOS_KILIT, "w", encoding="utf-8") as f:
        f.write(f"kos başladı {b7_simdi()} ({B7_SURUM})\n")
    t0 = time.time()
    P, K = b7_panel()
    Hf, Lf = b7_hl_yukle(P)
    ALT, UST = b7_bant(P["ACf"], P["gec"])
    T = len(P["tarih"]); son = T - 1
    tarih = P["tarih"]
    sma = pd.DataFrame(P["ACf"]).rolling(B7_SMA_UZUN, min_periods=B7_SMA_UZUN).mean().to_numpy()
    R: Dict[str, Any] = {"zaman": b7_simdi(), "surum": B7_SURUM, "on_kayit": "44570aa"}
    for c in B7_KOLLAR:
        tc = time.time()
        tab_all, es_all = b7_es_hazir(c, P, K)
        tab_all = tab_all.copy()
        r_all = b7_islem_r(P, tab_all)
        tab_all["r"] = r_all
        tab_all["sure"] = tab_all["x"] - tab_all["g"]
        with np.errstate(invalid="ignore", divide="ignore"):
            tab_all["es_ort"] = np.where(es_all["n"] > 0, es_all["S"] / np.maximum(es_all["n"], 1), np.nan)
        tab_all["n_es"] = es_all["n"]
        tab_all["fark"] = tab_all["r"] - tab_all["es_ort"]
        tab_all["k3"] = K["k3"][tab_all["t"].to_numpy(), tab_all["j"].to_numpy()]
        tab_all["k2"] = K["k2"][tab_all["t"].to_numpy(), tab_all["j"].to_numpy()]
        yil = pd.DatetimeIndex(tab_all["giris_gunu"]).year.to_numpy()
        tab_all["hucre"] = b7_hucre(yil)
        tab_all["es_duzey"] = es_all["duz"]
        am = b7_ana_maske(tab_all, es_all) & np.isfinite(tab_all["r"].to_numpy())
        ham_say = pd.read_parquet(b7_ham_pq(c))
        sayim = {"islem_durum_makinesi": int(len(ham_say)), "cikis_acilisi_gecersiz": int(ham_say["cikis_gecersiz"].sum()),
                 "x3_atilan": int(tab_all["x3"].sum()), "es_yok_atilan": int(((es_all["n"] == 0) & ~tab_all["x3"]).sum()),
                 "es_duzey_k2": int(((es_all["duz"] == 2) & am).sum()), "ana_tablo": int(am.sum())}
        ana = tab_all[am].reset_index(drop=True)
        es = b7_es_alt(es_all, am)
        cols = ["sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu", "r", "sure", "acik", "x3", "k3", "k2", "hucre",
                "es_ort", "n_es", "fark", "es_duzey", "j", "t", "g", "x"]
        out = ana.copy()
        out["giris"] = P["AO"][ana["g"].to_numpy(), ana["j"].to_numpy()]
        out["cikis"] = np.where(ana["acik"], P["ACf"][ana["x"].to_numpy(), ana["j"].to_numpy()],
                                P["AO"][ana["x"].to_numpy(), ana["j"].to_numpy()])
        out[["sembol", "sinyal_gunu", "giris_gunu", "cikis_gunu", "giris", "cikis"] + cols[4:]].to_parquet(
            b7_islem_pq(c), index=False)
        r = ana["r"].to_numpy(); f = ana["fark"].to_numpy()
        sure = ana["sure"].to_numpy(); acik = ana["acik"].to_numpy(bool)
        # (1) İŞLEM TABLOSU
        it = b7_islem_ozet(r, sure, acik, ana["j"].to_numpy())
        it["yillar"] = {}
        ygy = pd.DatetimeIndex(ana["giris_gunu"]).year.to_numpy()
        for y in sorted(set(ygy)):
            mm = ygy == y
            it["yillar"][int(y)] = b7_islem_ozet(r[mm], sure[mm], acik[mm], ana["j"].to_numpy()[mm])
        # (2) KARAR İSTATİSTİĞİ
        kid, Kc = b7_kume(ana["giris_gunu"])
        W = b7_W(Kc, B7_B, B7_TOHUM)
        hk = b7_hucre_kid(ana["giris_gunu"], B7_B, B7_TOHUM)
        ko = b7_kosul(f, kid, W, hk)
        # (3) P2 ve (g)
        p2 = b7_p2(P, K, ana, es, r, c)
        kr = b7_karar(ko, PL[c]["temiz"], p2["g_sarti"], KAL[c])
        # (4) P1 (çıkışı geçerli bütün işlemler, x3'lü hisseler P1 dışında)
        fin = np.isfinite(tab_all["r"].to_numpy())
        p1 = b7_p1(P, K, tab_all[fin].reset_index(drop=True), tab_all["r"].to_numpy()[fin])
        # (5) KONTROL-G
        z = np.load(b7_isaret_npz(c))
        nx_ust = b7_sonraki(z["ust"])
        rng = np.random.default_rng(B7_KG_TOHUM + (0 if c == "C1" else 1))
        n = es["n"]; g = ana["g"].to_numpy()
        kg_r = np.empty((B7_KG_TEKRAR, len(ana)), np.float32); kg_s = np.empty((B7_KG_TEKRAR, len(ana)), np.int16)
        for k in range(B7_KG_TEKRAR):
            kk = np.minimum((rng.random(len(n)) * n).astype(np.int64), n - 1)
            jr = es["jm"][es["off"] + kk].astype(np.int64)
            u = nx_ust[g, jr].astype(np.int64)
            ac = u >= son
            xr = np.where(ac, son, u + 1)
            exr = np.where(ac, P["ACf"][son, jr], np.where(P["gec"][np.minimum(xr, son), jr],
                                                             P["AO"][np.minimum(xr, son), jr], np.nan))
            with np.errstate(invalid="ignore", divide="ignore"):
                kg_r[k] = exr / P["AO"][g, jr] - 1.0
            kg_s[k] = xr - g
        v = kg_r.ravel(); fm = np.isfinite(v)
        kg = {"tekrar": B7_KG_TEKRAR, "n_deger": int(fm.sum()), "kazanan_payi": float(np.mean(v[fm] > 0)),
              "ortalama": float(np.mean(v[fm])), "ortanca": float(np.median(v[fm])),
              "sure_ortanca": float(np.median(kg_s.ravel()[fm])), "sure_p90": float(np.percentile(kg_s.ravel()[fm], 90)),
              "r_le_eksi20_payi": float(np.mean(v[fm] <= -0.20)), "en_kotu_5": float(np.percentile(v[fm], 5))}
        del kg_r, kg_s, v, nx_ust
        gc.collect()
        # (6) BİLGİ SATIRLARI
        if c == "C1":
            LEV = UST
        else:
            LEV = ALT + B7_YAKIN_UST * (UST - ALT)
        alt_c = b7_bilgi_cikis(P, ana, LEV, Hf, Lf)
        del LEV
        bil: Dict[str, Any] = {}
        for ad, rv in alt_c.items():
            bil[ad] = b7_islem_ozet(rv, sure, acik)
        tt = ana["t"].to_numpy(); jj = ana["j"].to_numpy()
        ust200 = P["ACf"][tt, jj] > sma[tt, jj]
        egim = sma[tt, jj] > sma[np.maximum(tt - B7_SMA_EGIM, 0), jj]
        sma_var = np.isfinite(sma[tt, jj]) & np.isfinite(sma[np.maximum(tt - B7_SMA_EGIM, 0), jj])
        oyn = P["oyn60"][tt, jj] >= B7_OYNAK
        lik = P["dv20"][tt, jj] >= B7_LIK
        gun = ana["giris_gunu"]
        sira = ana.groupby("j").cumcount().to_numpy() + 1
        maskeler = {"sma200_ustu": sma_var & ust200, "sma200_alti": sma_var & ~ust200,
                    "sma200_yukselen": sma_var & egim, "sma200_dusen": sma_var & ~egim,
                    "oynak": oyn, "oynak_degil": ~oyn, "dv20_5M_ustu": lik, "dv20_5M_alti": ~lik,
                    "sirket_ilk_islem": sira == 1, "sira_1": sira == 1, "sira_2": sira == 2, "sira_3": sira == 3,
                    "sira_4_ve_ustu": sira >= 4}
        for i, (ad, mm) in enumerate(maskeler.items()):
            bil[ad] = b7_bilgi_alt(f, r, gun, mm, B7_TOHUM + 50 + i)
        # x3 duyarlılığı: x3'lü işlemler atılmadan (eşli olanlar)
        x3m = (es_all["n"] > 0) & np.isfinite(tab_all["r"].to_numpy())
        bil["x3_duyarlilik"] = b7_bilgi_alt(tab_all["fark"].to_numpy()[x3m], tab_all["r"].to_numpy()[x3m],
                                            tab_all["giris_gunu"][x3m].reset_index(drop=True),
                                            np.ones(int(x3m.sum()), bool), B7_TOHUM + 90)
        # K11 yeniden üretim (parquet'ten bağımsız kısa kod)
        q = pd.read_parquet(b7_islem_pq(c))
        yu = {"n": int(len(q)), "ort_fark": float((q["r"] - q["es_ort"]).mean()),
              "kazanan_payi": float((q["cikis"] / q["giris"] - 1 > 0).mean()),
              "ortanca_r": float((q["cikis"] / q["giris"] - 1).median())}
        R[c] = {"sayim": sayim, "islem_tablosu": it, "karar_istatistigi": ko, "karar": kr, "P1": p1, "P2": p2,
                "kontrol_G": kg, "bilgi": bil, "plasebo": PL[c], "kalibrasyon": KAL[c], "yeniden_uretim": yu,
                "es_ortalama_r": float(np.nanmean(ana["es_ort"])), "sure_sn": round(time.time() - tc, 1)}
        pd.DataFrame(p2["tablo"]).assign(kol=c).to_parquet(B7_P2_PQ.replace(".parquet", f"_{c}.parquet"), index=False)
        b7_log.info("kol %s bitti: %s (%.0f sn)", c, kr["etiket"], time.time() - tc)
        b7_json_yaz(R, B7_SONUC)
        del es, es_all, tab_all, ana
        gc.collect()
    pd.concat([pd.read_parquet(B7_P2_PQ.replace(".parquet", f"_{c}.parquet")) for c in B7_KOLLAR],
              ignore_index=True).to_parquet(B7_P2_PQ, index=False)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["veri"] = b7_joku(B7_VERI_JSON) if os.path.exists(B7_VERI_JSON) else None
    R["sinyal"] = b7_joku(B7_SINYAL_JSON) if os.path.exists(B7_SINYAL_JSON) else None
    R["test"] = {k: v for k, v in b7_joku(B7_TEST_JSON).items() if k in ("gecti", "kesme")}
    b7_json_yaz(R, B7_SONUC)
    with open(B7_KOS_KILIT, "a", encoding="utf-8") as f:
        f.write(f"kos bitti {b7_simdi()}\n")
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_b7(_once=_CK_ONCE_B7, _dosya="iz_ara7_boll.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_B7", {})
    atla = ("_CK_ONCE_B7", "_CK_KAYIT_B7", "_cakisma_kontrol_b7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "heapq", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "IA", "_v")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_b7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 7 — Bollinger salınım kuralı")
    ap.add_argument("komut", choices=["veri", "sinyal", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(B7_DIR, exist_ok=True)
    fn = {"veri": b7_cmd_veri, "sinyal": b7_cmd_sinyal, "test": b7_cmd_test, "kalibrasyon": b7_cmd_kalibrasyon,
          "plasebo": b7_cmd_plasebo, "kos": b7_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut != "kos":
        print(json.dumps(b7_json(sonuc), ensure_ascii=False)[:8000])
    else:
        print(f"kos bitti -> {B7_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
