# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 5 — ZIPLAMA NEDENİ (A NEDEN DÖKÜMÜ; N1 BULAŞMA / N2 İYİ TEMEL + BULAŞMA / N3 TEKRAR) — 9 Aralık 2026.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA6_NEDEN_IS_TANIMI_2026-12-09.md (a9da4a4c; değişmez); uygulama ayrıntıları
IZ_ARA6_NEDEN_KONTROL.md (U1-U23; kod ve getiriden önce yazıldı). Önek `n6_`; yüklenirken bellekteki bir adı ezerse
duran çakışma kapısı. iz_ara_cetvel.py (1.1), iz_ara5_periyot.py, iz_ara4_oynak.py yalnız İÇE AKTARILIR (değişmez).

Komutlar (sıra bağlayıcı; U22):
  python -I iz_ara6_neden.py sepet        eş sepetleri + karar satırı etiketleri (NZ, durum, kova), GETİRİSİZ sayımlar
  python -I iz_ara6_neden.py dokum        XBRL + iyi temel + kaçınma işaretleri + A döküm etiketleri (getirisiz)
  python -I iz_ara6_neden.py test         sentetik test + kesme testi (3 kesim, fark 0)
  python -I iz_ara6_neden.py kalibrasyon  PL-SEPET yapısında yanlış aday / yakalama (300 tekrar)
  python -I iz_ara6_neden.py plasebo      PL1 + PL-SEPET (FARK_K, FARK_T3; N1 ve N2)
  python -I iz_ara6_neden.py kos          gerçek ölçüm BİR KEZ (kos_bitti.json)
Ortam: SCR (scratchpad kökü), IA_SCR = $SCR/iz_ara. Ara dosyalar $IA_SCR/t6n/ (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_N6 = {k: id(v) for k, v in globals().items()}

import os
import sys
import gc
import json
import math
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ YOLLAR
_N6_SCR_VARSAYILAN = "/tmp/claude-0/s/332912054668/scratchpad"
N6_SCR = os.environ.get("SCR", _N6_SCR_VARSAYILAN).rstrip("/")
os.environ.setdefault("IA_SCR", os.path.join(N6_SCR, "iz_ara"))
N6_IA_SCR = os.environ["IA_SCR"].rstrip("/")
N6_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
N6_REPO = os.path.dirname(os.path.dirname(N6_KOD_DIZIN))
if N6_KOD_DIZIN not in sys.path:
    sys.path.insert(0, N6_KOD_DIZIN)
import iz_ara_cetvel as IA  # noqa: E402  (ortak cetvel; değiştirilmez)
import iz_ara5_periyot as P5  # noqa: E402  (aylık tablo / ölçüler; değiştirilmez)

N6_DIR = os.path.join(N6_IA_SCR, "t6n")
N6_VERI2 = os.path.join(N6_IA_SCR, "veri2")
N6_FIYAT = P5.P5_FIYAT
N6_SEC = os.path.join(N6_VERI2, "sec_tum.parquet")
N6_SIRKET = os.path.join(N6_VERI2, "sirket.parquet")
N6_KONTROL = os.path.join(N6_KOD_DIZIN, "IZ_ARA6_NEDEN_KONTROL.md")
N6_SONUC = os.path.join(N6_KOD_DIZIN, "iz_ara6_neden_sonuc.json")
N6_SEPET_PQ = os.path.join(N6_DIR, "sepet_N.parquet")          # uzun: sembol, ay, es, korelasyon
N6_SEPET_GEN = os.path.join(N6_DIR, "sepet_genis_N.parquet")   # iç: mi, j, es0..9, kor0..9, k1
N6_ETIKET_PQ = os.path.join(N6_DIR, "etiket_N.parquet")        # iç: karar satırları (getirisiz)
N6_KIMLIK_PQ = os.path.join(N6_DIR, "kimlik_N.parquet")
N6_DOKUM_PQ = os.path.join(N6_DIR, "dokum_N.parquet")
N6_SATIR_PQ = os.path.join(N6_DIR, "satir_N.parquet")
N6_TEMEL_PQ = os.path.join(N6_DIR, "temel_N.parquet")          # sembol, gun, iyi_temel (ay sonları)
N6_XBRL_PQ = os.path.join(N6_DIR, "xbrl_N.parquet")
N6_ISARET_PQ = os.path.join(N6_DIR, "isaret_N.parquet")
N6_OLCU_PQ = os.path.join(N6_DIR, "olcu_N.parquet")            # bütün satırların ölçüleri (plasebo / kal. / kos)
N6_SEPET_JSON = os.path.join(N6_DIR, "sepet.json")
N6_DOKUM_JSON = os.path.join(N6_DIR, "dokum.json")
N6_TEST_JSON = os.path.join(N6_DIR, "test.json")
N6_KAL_JSON = os.path.join(N6_DIR, "kalibrasyon.json")
N6_PL_JSON = os.path.join(N6_DIR, "plasebo.json")
N6_KOS_BITTI = os.path.join(N6_DIR, "kos_bitti.json")

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değişmez)
N6_SURUM = "iz_ara6_neden 1.0 (2026-12-09; ön kayıt a9da4a4c)"
N6_ESIK = 0.50
N6_PENCERE = 250
N6_MIN_BAR = 230
N6_KIRP = 0.20
N6_ES_SAYI = 10
N6_ES_KOR = 0.20
N6_ES_MIN = 5
N6_NZ_DALGA = 2
N6_KARAR_BAS = "2015-01"
N6_KARAR_SON = "2025-08"
N6_DOKUM_BAS = "2014-02"
N6_DOKUM_SON = "2026-08"
N6_DV_ESIK = 500_000.0
N6_MIN_ES = 15
N6_B = 10_000
N6_TOHUM = 1
N6_HUCRELER = (("2015-17", 2015, 2017), ("2018-22", 2018, 2022), ("2023-25", 2023, 2025))
N6_ANLAMLI_K = 0.03
N6_ANLAMLI_T = 0.02
N6_Z_UST = 0.010
N6_HUCRE_MIN = 30
N6_PL_ESIK_PAY = 0.10
N6_PL_ESIK_YAN = 0.005
N6_PLS_TEKRAR = 200
N6_PLS_TOHUM = 20261212
N6_PL1_TOHUM = 20261209
N6_KAL_TEKRAR = 300
N6_KAL_TOHUM = 20261213
N6_KAL_YANLIS = 0.05
N6_KAL_YAKALA = 0.80
N6_KAL_K = 0.03
N6_KAL_T = 0.02
N6_PIYASA = 0.03
N6_TEK_GUN = 0.6
N6_OYNAK = 0.030
N6_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
N6_TEMEL_TAZE = 270
N6_TEMEL_ALT = 1100
N6_TEMEL_BUY = 0.10
N6_TEMEL_ONCE_MIN = 1e6
N6_ORT_DALGA = 0.25
N6_SIC_MIN = 20
N6_SIC_PAY = 0.05
N6_SIC_ZIP = 3
N6_EL_SEPET = ("MARA", "RIOT", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTBT", "HIVE", "APLD", "SLNH", "BTCS", "COIN",
               "MSTR")
N6_ORNEK_SABIT = ("MARA", "NVDA", "XOM", "VRTX", "TGT", "SKYW")
N6_ORNEK_AY = "2025-08"
N6_ORNEK_TOHUM = 9
N6_ELLE_TOHUM = 11
N6_DURUM = {"KONTROL": 0, "HEDEF": 1, "DOZ": 3}
# A döküm formları (U17)
N6_DEVRALMA = ("SC TO-T", "SC TO-C", "SC 14D9", "DEFM14A", "PREM14A", "DEFM14C", "PREM14C", "SC 13E3", "425")
N6_FIN_FORM = ("424B1", "424B2", "424B3", "424B4", "424B5", "S-1", "S-3", "F-1", "F-3")
N6_424B = ("424B1", "424B2", "424B3", "424B4", "424B5")
N6_ETIKETLER = ("DEVRALMA", "BİLANÇO", "SÖZLEŞME", "FİNANSMAN", "DİĞER BİLDİRİM", "BİLDİRİMSİZ")

n6_log = logging.getLogger("iz_ara6_neden")
if not n6_log.handlers:
    _n6_h = logging.StreamHandler(sys.stderr)
    _n6_h.setFormatter(logging.Formatter("%(asctime)s n6 %(levelname)s %(message)s", "%H:%M:%S"))
    n6_log.addHandler(_n6_h)
    n6_log.setLevel(logging.INFO)


class N6Hata(RuntimeError):
    """Zıplama nedeni ölçümü hatası (veri / sıra / kapı)."""


# ------------------------------------------------------------------ YARDIMCI
def n6_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satırda komut başlamaz."""
    if N6_REPO not in sys.path:
        sys.path.insert(0, N6_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(N6_KONTROL)


def n6_dosya_log(ad: str) -> None:
    os.makedirs(N6_DIR, exist_ok=True)
    for h in list(n6_log.handlers):
        if isinstance(h, logging.FileHandler):
            n6_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(N6_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s n6 %(levelname)s %(message)s", "%H:%M:%S"))
    n6_log.addHandler(fh)


def n6_json_yaz(obj: Any, yol: str) -> str:
    return P5.p5_json_yaz(obj, yol)


def n6_joku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def n6_simdi() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def n6_boot(deger, kume, B: int = N6_B, seed: int = N6_TOHUM, ref: float = 0.0) -> Dict[str, Any]:
    return P5.p5_boot(np.asarray(deger, float), np.asarray(kume), B=B, seed=seed, ref=ref)


def n6_ay_indeks(AM: Dict[str, np.ndarray], ay: str) -> int:
    k = P5.p5_ay_kod(ay)
    i = int(np.searchsorted(AM["ay_kod"], k))
    if i >= len(AM["ay_kod"]) or AM["ay_kod"][i] != k:
        raise N6Hata(f"ay panelde yok: {ay}")
    return i


def n6_hucre(tarih) -> np.ndarray:
    y = pd.to_datetime(pd.Series(tarih)).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in N6_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    return out


# ------------------------------------------------------------------ GETİRİ / SEPET (U4)
def n6_getiri(ACf: np.ndarray, gec: np.ndarray, r0: int, r1: int) -> np.ndarray:
    """Satır r0 .. r1 için günlük getiri; geçersiz = NaN (gec[t] ve ACf[t-1] sonlu olmalı)."""
    a = max(r0, 1)
    out = np.full((r1 - r0 + 1, ACf.shape[1]), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = ACf[a:r1 + 1] / ACf[a - 1:r1] - 1.0
    q = np.where(gec[a:r1 + 1] & np.isfinite(q), q, np.nan)
    out[a - r0:] = q
    return out


def n6_arindir(R: np.ndarray, aday: np.ndarray) -> np.ndarray:
    """R (gün x N), aday maskesi -> e (gün x N, float32): getiri - adayların kesit ortancası, kırpılmış, NaN -> 0."""
    Ra = R[:, aday]
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(Ra, axis=1)
    E = R - med[:, None]
    E = np.clip(E, -N6_KIRP, N6_KIRP)
    E = np.where(np.isfinite(E), E, 0.0).astype(np.float32)
    return E


def n6_birim(E: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Sütunları ortalamadan arındırıp birim norma böler (float32); std 0 olan sütun geçersiz."""
    Z = E - E.mean(0, keepdims=True)
    nrm = np.sqrt((Z.astype(np.float64) ** 2).sum(0)).astype(np.float32)
    ok = nrm > 1e-12
    Z = np.where(ok[None, :], Z / np.where(ok, nrm, 1.0)[None, :], 0.0).astype(np.float32)
    return Z, ok


def n6_sepet_ay(R: np.ndarray, aday: np.ndarray, ekstra: Sequence[int] = ()) -> Dict[str, Any]:
    """Bir ayın sepetleri. R: pencere getirileri (250 x N, NaN geçersiz), aday: (N,) bool.
    Dönen: aday j listesi, es (n x 10, -1 dolgu; global j), kor (n x 10), sepet_var (n,), ekstra için aynı."""
    idx = np.nonzero(aday)[0]
    E = n6_arindir(R, aday)
    Zc, okc = n6_birim(E[:, idx])
    n = len(idx)
    C = Zc.T @ Zc
    C[:, ~okc] = -np.inf
    np.fill_diagonal(C, -np.inf)
    k = min(N6_ES_SAYI, max(n - 1, 0))
    srt = np.argsort(-C, axis=1, kind="stable")[:, :k]
    kor = np.take_along_axis(C, srt, axis=1)
    es = np.full((n, N6_ES_SAYI), -1, np.int32)
    kr = np.full((n, N6_ES_SAYI), np.nan, np.float32)
    tut = np.isfinite(kor) & (kor >= N6_ES_KOR)
    es[:, :k] = np.where(tut, idx[srt], -1)
    kr[:, :k] = np.where(tut, kor, np.nan)
    es, kr = n6_sikistir(es, kr)
    var = ((es >= 0).sum(1) >= N6_ES_MIN) & okc
    es[~var] = -1
    kr[~var] = np.nan
    out = {"j": idx.astype(np.int32), "es": es, "kor": kr, "var": var}
    if len(ekstra):
        ex = np.asarray(ekstra, np.int64)
        Ze, oke = n6_birim(E[:, ex])
        Ce = Ze.T @ Zc
        Ce[:, ~okc] = -np.inf
        for a_, jx in enumerate(ex):
            Ce[a_, idx == jx] = -np.inf
        s2 = np.argsort(-Ce, axis=1, kind="stable")[:, :k]
        k2 = np.take_along_axis(Ce, s2, axis=1)
        t2 = np.isfinite(k2) & (k2 >= N6_ES_KOR)
        e2 = np.full((len(ex), N6_ES_SAYI), -1, np.int32)
        r2 = np.full((len(ex), N6_ES_SAYI), np.nan, np.float32)
        e2[:, :k] = np.where(t2, idx[s2], -1)
        r2[:, :k] = np.where(t2, k2, np.nan)
        e2, r2 = n6_sikistir(e2, r2)
        v2 = ((e2 >= 0).sum(1) >= N6_ES_MIN) & oke
        out["ekstra"] = {"j": ex, "es": e2, "kor": r2, "var": v2}
    return out


def n6_sikistir(es: np.ndarray, kr: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """-1 dolguları sona iter (sıra korunur)."""
    o = np.argsort(es < 0, axis=1, kind="stable")
    return np.take_along_axis(es, o, axis=1), np.take_along_axis(kr, o, axis=1)


def n6_sepet_tum(P: Dict[str, Any], K: Dict[str, np.ndarray], AM: Dict[str, np.ndarray], disla: np.ndarray,
                 m0: int, m1: int, ekstra: Sequence[int] = (), tK_ust: Optional[int] = None
                 ) -> Tuple[pd.DataFrame, Dict[int, Dict[str, Any]]]:
    """Ay indeksleri m0 .. m1 (dahil) için sepet geniş tablosu (mi, j, es0..9, kor0..9, k1, var)."""
    parca = []
    ek: Dict[int, Dict[str, Any]] = {}
    for M in range(m0, m1 + 1):
        t1 = int(AM["satir_son"][M - 1])
        if tK_ust is not None and t1 > tK_ust:
            break
        if t1 < N6_PENCERE - 1:
            continue
        r0 = t1 - N6_PENCERE + 1
        ngw = P["gec"][r0:t1 + 1].sum(0)
        aday = K["ev"][t1] & (ngw >= N6_MIN_BAR) & ~disla
        if aday.sum() < N6_ES_SAYI + 1:
            continue
        R = n6_getiri(P["ACf"], P["gec"], r0, t1)
        exl = [j for j in ekstra if K["ev"][t1, j] and ngw[j] >= N6_MIN_BAR]
        S = n6_sepet_ay(R, aday, exl)
        d = {"mi": np.full(len(S["j"]), M, np.int32), "j": S["j"], "k1": K["k1"][t1, S["j"]].astype(np.int8),
             "var": S["var"]}
        for c in range(N6_ES_SAYI):
            d[f"es{c}"] = S["es"][:, c]
            d[f"kor{c}"] = S["kor"][:, c]
        parca.append(pd.DataFrame(d))
        if "ekstra" in S:
            ek[M] = S["ekstra"]
        del R
    W = pd.concat(parca, ignore_index=True) if parca else pd.DataFrame()
    return W, ek


def n6_es_matris(W: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    return (W[[f"es{c}" for c in range(N6_ES_SAYI)]].to_numpy(np.int32),
            W[[f"kor{c}" for c in range(N6_ES_SAYI)]].to_numpy(np.float32))


def n6_nz(es: np.ndarray, mi: np.ndarray, Zm: np.ndarray) -> np.ndarray:
    ok = es >= 0
    z = Zm[np.repeat(mi[:, None], es.shape[1], 1), np.where(ok, es, 0)] & ok
    return z.sum(1).astype(np.int16)


def n6_sepet_uzun(W: pd.DataFrame, sem: Sequence[str], AM: Dict[str, np.ndarray]) -> pd.DataFrame:
    Wv = W[W["var"]]
    es, kr = n6_es_matris(Wv)
    rr, cc = np.nonzero(es >= 0)
    s = np.asarray(sem, dtype=object)
    return pd.DataFrame({"sembol": s[Wv["j"].to_numpy()[rr]],
                         "ay": [P5.p5_ay_str(int(AM["ay_kod"][m])) for m in Wv["mi"].to_numpy()[rr]],
                         "es": s[es[rr, cc]], "korelasyon": kr[rr, cc].astype(float), "sira": cc + 1})


# ------------------------------------------------------------------ KARAR SATIRLARI (U6, U7)
def n6_karar(P: Dict[str, Any], K: Dict[str, np.ndarray], AM: Dict[str, np.ndarray], Zm: np.ndarray,
             disla: np.ndarray, W: pd.DataFrame, m0: int, m1: int, tK_ust: Optional[int] = None) -> pd.DataFrame:
    """Karar satırları (giriş şartı ÖNCESİ; sütun giris_gec). Sepetsiz satırlar sepet_var = False ile kalır."""
    tarih = P["tarih"]
    T = len(tarih)
    sem = np.asarray(P["sem"], dtype=object)
    es_all, kr_all = n6_es_matris(W)
    key = pd.Series(np.arange(len(W)), index=pd.MultiIndex.from_arrays([W["mi"].to_numpy(), W["j"].to_numpy()]))
    parca = []
    for M in range(m0, m1 + 1):
        tK = int(AM["satir_son"][M])
        if tK_ust is not None and tK > tK_ust:
            break
        sec = K["ev"][tK] & AM["gecerli"][M] & ~Zm[M] & ~disla
        jj = np.nonzero(sec)[0]
        if len(jj) == 0:
            continue
        pos = key.reindex(pd.MultiIndex.from_arrays([np.full(len(jj), M), jj])).to_numpy()
        bulundu = np.isfinite(pos)
        p_ = np.where(bulundu, pos, 0).astype(np.int64)
        var = bulundu & W["var"].to_numpy()[p_]
        es = np.where(var[:, None], es_all[p_], -1)
        nz = n6_nz(es, np.full(len(jj), M), Zm)
        nz = np.where(var, nz, -1).astype(np.int16)
        durum = np.where(nz >= N6_NZ_DALGA, N6_DURUM["HEDEF"], np.where(nz == 0, N6_DURUM["KONTROL"],
                                                                        np.where(nz == 1, N6_DURUM["DOZ"], -1)))
        gg = P["gec"][tK + 1, jj] if tK + 1 < T else np.zeros(len(jj), bool)
        d = pd.DataFrame({"j": jj.astype(np.int32), "mi": np.full(len(jj), M, np.int32),
                          "tK": np.full(len(jj), tK, np.int32), "NZ": nz, "durum": durum.astype(np.int8),
                          "sepet_var": var, "sepet_poz": np.where(var, p_, -1),
                          "k1": K["k1"][tK, jj].astype(np.int8), "k2": K["k2"][tK, jj].astype(np.int8),
                          "k3": K["k3"][tK, jj].astype(np.int8), "oyn60": P["oyn60"][tK, jj],
                          "giris_gec": gg})
        parca.append(d)
    D = pd.concat(parca, ignore_index=True)
    D["sembol"] = sem[D["j"].to_numpy()]
    D["karar_gunu"] = tarih[D["tK"].to_numpy()]
    ok = D["tK"].to_numpy() + 1 < T
    gi = np.full(len(D), np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    gi[ok] = tarih[D["tK"].to_numpy()[ok] + 1].values
    D["giris_gunu"] = gi
    D["ay"] = [P5.p5_ay_str(int(AM["ay_kod"][m])) for m in D["mi"].to_numpy()]
    # p5 ölçü / kontrol işlevleri için kova sütunları (p5_grup_kod: tam = hucre, alt = oyn)
    D["hucre"] = D["k3"]
    D["oyn"] = D["k2"]
    return D.sort_values(["karar_gunu", "sembol"]).reset_index(drop=True)


def n6_kontrol(V: Dict[str, np.ndarray], kont: np.ndarray, tam: np.ndarray, alt: np.ndarray,
               min_es: int = N6_MIN_ES) -> Dict[str, Dict[str, np.ndarray]]:
    """Her ölçü için hücre kontrol ortalaması (kontrol satırının kendisi çıkarılır), düzey (2 tam, 1 alt, 0 yok),
    kontrol sayısı. tam / alt: grup kodları (aynı gün içinde)."""
    out = {}
    tam_u = np.unique(tam, return_inverse=True)[1]
    alt_u = np.unique(alt, return_inverse=True)[1]
    for c, v in V.items():
        v = np.asarray(v, float)
        cm = kont & np.isfinite(v)
        vm = np.where(cm, v, 0.0)
        m = np.full(len(v), np.nan)
        dz = np.zeros(len(v), np.int8)
        nn = np.zeros(len(v), np.int32)
        for inv, duz in ((tam_u, 2), (alt_u, 1)):
            S = np.bincount(inv, weights=vm)
            Nn = np.bincount(inv, weights=cm.astype(float))
            s_i = S[inv] - vm
            n_i = Nn[inv] - cm
            uyg = (dz == 0) & (n_i >= min_es)
            with np.errstate(invalid="ignore", divide="ignore"):
                m[uyg] = s_i[uyg] / n_i[uyg]
            dz[uyg] = duz
            nn[uyg] = n_i[uyg].astype(np.int32)
        out[c] = {"kont": m, "duz": dz, "n": nn}
    return out


def n6_kod(D: pd.DataFrame, tam_sutun: str = "k3", alt_sutun: str = "k2") -> Tuple[np.ndarray, np.ndarray]:
    tK = D["tK"].to_numpy(np.int64)
    return tK * 1000 + D[tam_sutun].to_numpy(np.int64), tK * 1000 + D[alt_sutun].to_numpy(np.int64)


# ------------------------------------------------------------------ PANEL
def n6_panel():
    P = IA.ia_panel_yukle(N6_FIYAT)
    K = IA.ia_kova(P, N6_DV_ESIK)
    return P, K


def n6_ortam():
    P, K = n6_panel()
    AM = P5.p5_ay_matris(P["tarih"], P["ACf"], P["gec"])
    Zm = P5.p5_zip(AM, N6_ESIK)
    disla, dz = P5.p5_disla_maske(P["sem"])
    return P, K, AM, Zm, disla, dz


# ------------------------------------------------------------------ İYİ TEMEL (U9)
def _n6_ov():
    import iz_ara4_oynak as OV
    return OV


def n6_aday_erken(OV, gk_: Dict[str, pd.DataFrame], kavramlar: Sequence[str]) -> Dict[int, List]:
    """Kavramların çeyrek adayları birleşir; her çeyrek sonunda EN ERKEN BİLİNEN önce (bilgi, kavram sırası,
    doğrudan / türetilmiş)."""
    out: Dict[int, List] = {}
    for r_, k in enumerate(kavramlar):
        for e, L in OV.ov_ceyrek_aday(gk_.get(k), r_).items():
            out.setdefault(e, []).extend(L)
    for e in out:
        out[e].sort(key=lambda z: (z[2], z[0], z[1]))
    return out


def n6_ttm_iki(OV, aday: Dict[int, List], t: int) -> Tuple[Optional[float], Optional[float]]:
    """(TTM_şimdi, TTM_önce) t gününde bilinen çeyreklerden (U9)."""
    q = OV.ov_ceyrek_degeri(aday, t, t - N6_TEMEL_ALT)
    if not q or q[-1][0] < t - N6_TEMEL_TAZE:
        return None, None
    simdi = OV.ov_ttm(q)
    once = None
    if simdi is not None and len(q) >= 8:
        o = OV.ov_ttm(q[:-4])
        if o is not None and 80 <= q[-4][0] - q[-5][0] <= 100:
            once = o
    return simdi, once


def n6_temel_sirket(args) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Bir şirketin satırları için (gelir TTM şimdi, gelir TTM önce, faaliyet kârı TTM)."""
    idx, tg, X = args
    OV = _n6_ov()
    n = len(tg)
    gs = np.full(n, np.nan); go = np.full(n, np.nan); fk = np.full(n, np.nan)
    if X is None or len(X) == 0:
        return idx, gs, go, fk
    gk_ = {k: g for k, g in X.groupby("kavram")}
    ga = n6_aday_erken(OV, gk_, OV.OV_GELIR)
    fa = n6_aday_erken(OV, gk_, ("OperatingIncomeLoss",))
    onbel: Dict[int, Tuple] = {}
    for q in range(n):
        t = int(tg[q])
        if t not in onbel:
            a, b = n6_ttm_iki(OV, ga, t)
            f_, _ = n6_ttm_iki(OV, fa, t)
            onbel[t] = (a, b, f_)
        a, b, f_ = onbel[t]
        if a is not None:
            gs[q] = a
        if b is not None:
            go[q] = b
        if f_ is not None:
            fk[q] = f_
    return idx, gs, go, fk


def n6_iyi_temel(gs: np.ndarray, go: np.ndarray, fk: np.ndarray) -> np.ndarray:
    """1 iyi, 0 bilinen bir şart sağlanmıyor, NaN bilinmiyor."""
    gs, go, fk = (np.asarray(x, float) for x in (gs, go, fk))
    bv = np.isfinite(gs) & np.isfinite(go) & (go >= N6_TEMEL_ONCE_MIN)
    with np.errstate(invalid="ignore", divide="ignore"):
        buy = np.where(bv, (gs / go - 1.0 >= N6_TEMEL_BUY).astype(float), np.nan)
    kar = np.where(np.isfinite(fk), (fk > 0).astype(float), np.nan)
    out = np.where(np.isfinite(buy) & np.isfinite(kar), buy * kar, np.nan)
    out = np.where((buy == 0) | (kar == 0), 0.0, out)
    return out


def n6_temel_hesapla(H: pd.DataFrame, X: pd.DataFrame, isci: int = 4) -> pd.DataFrame:
    """H: sembol, gun -> gelir TTM şimdi / önce, FK TTM, iyi_temel (şirket başına paralel)."""
    from multiprocessing import get_context
    OV = _n6_ov()
    Ks = pd.read_parquet(N6_SIRKET, columns=["cik", "sembol"])
    sem_cik = dict(zip(Ks["sembol"].astype(str), Ks["cik"].astype(int)))
    Xg = {c: g.drop(columns=["cik"]) for c, g in X.groupby("cik")}
    isler = []
    for s, idx in H.groupby("sembol").indices.items():
        c = sem_cik.get(s)
        isler.append((idx, OV.ov_gun(H["gun"].iloc[idx]), Xg.get(c) if c is not None else None))
    gs = np.full(len(H), np.nan); go = gs.copy(); fk = gs.copy()
    with get_context("fork").Pool(isci) as pool:
        for idx, a, b, c in pool.imap_unordered(n6_temel_sirket, isler, chunksize=8):
            gs[idx] = a; go[idx] = b; fk[idx] = c
    T = H[["sembol", "gun"]].copy()
    T["gelir_ttm"] = gs; T["gelir_ttm_once"] = go; T["fk_ttm"] = fk
    T["iyi_temel"] = n6_iyi_temel(gs, go, fk)
    return T


# ------------------------------------------------------------------ KOMUT: sepet (U4 - U7, U19)
def n6_cmd_sepet() -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("sepet")
    t0 = time.time()
    P, K, AM, Zm, disla, dz = n6_ortam()
    sem = P["sem"]
    m0 = n6_ay_indeks(AM, N6_DOKUM_BAS); m1 = n6_ay_indeks(AM, N6_DOKUM_SON)
    dj = P["j"].get("DGXX")
    W, ek = n6_sepet_tum(P, K, AM, disla, m0, m1, ekstra=[dj] if dj is not None else ())
    W.to_parquet(N6_SEPET_GEN)
    n6_sepet_uzun(W, sem, AM).to_parquet(N6_SEPET_PQ)
    n6_log.info("sepet: %d aday-ay, %.0f sn", len(W), time.time() - t0)
    k0 = n6_ay_indeks(AM, N6_KARAR_BAS); k1 = n6_ay_indeks(AM, N6_KARAR_SON)
    D = n6_karar(P, K, AM, Zm, disla, W, k0, k1)
    D.to_parquet(N6_ETIKET_PQ)
    Dg = D[D["giris_gec"] & D["sepet_var"]]
    Dg[["sembol", "karar_gunu", "NZ", "durum"]].assign(iyi_temel=np.nan).to_parquet(N6_KIMLIK_PQ)
    # temel istek tablosu: ay sonları (2014-01 .. 2026-08), ev & dışlama dışı
    tar = P["tarih"]
    ist = []
    for M in range(m0 - 1, m1 + 1):
        t = int(AM["satir_son"][M])
        jj = np.nonzero(K["ev"][t] & ~disla)[0]
        ist.append(pd.DataFrame({"sembol": np.asarray(sem, dtype=object)[jj], "gun": np.repeat(tar[t], len(jj))}))
    pd.concat(ist, ignore_index=True).to_parquet(os.path.join(N6_DIR, "temel_istek.parquet"))
    # SAYIMLAR (getirisiz)
    oz: Dict[str, Any] = {"zaman": n6_simdi(), "surum": N6_SURUM,
                          "dislama": {k: v for k, v in dz.items() if k != "sic2"}}
    Wv = W["var"].to_numpy()
    es, kr = n6_es_matris(W)
    oz["sepet"] = {"aday_ay": int(len(W)), "sepetli": int(Wv.sum()), "sepetsiz_aday": int((~Wv).sum()),
                   "es_sayisi_dagilim": pd.Series((es[Wv] >= 0).sum(1)).value_counts().sort_index().to_dict(),
                   "kor_ortanca": float(np.nanmedian(kr[Wv])), "kor_yuzdelik_10_90":
                       [float(x) for x in np.nanpercentile(kr[Wv], [10, 90])],
                   "aday_ay_basina_ortanca": float(W.groupby("mi").size().median())}
    dur = D["durum"].to_numpy()
    oz["karar"] = {"satir_toplam": int(len(D)), "giris_gecersiz": int((~D["giris_gec"]).sum()),
                   "sepetsiz_satir": int((D["giris_gec"] & ~D["sepet_var"]).sum()),
                   "HEDEF": int((Dg["durum"] == 1).sum()), "KONTROL": int((Dg["durum"] == 0).sum()),
                   "DOZ_NZ1": int((Dg["durum"] == 3).sum()),
                   "HEDEF_sirket": int(Dg.loc[Dg["durum"] == 1, "sembol"].nunique()),
                   "KONTROL_sirket": int(Dg.loc[Dg["durum"] == 0, "sembol"].nunique()),
                   "NZ_dagilim": Dg["NZ"].value_counts().sort_index().to_dict()}
    ay_say = Dg.groupby("ay")["durum"].agg(hedef=lambda x: int((x == 1).sum()), kontrol=lambda x: int((x == 0).sum()),
                                           doz=lambda x: int((x == 3).sum()))
    oz["ay_basina"] = {"hedef_ortanca": float(ay_say["hedef"].median()), "hedef_min": int(ay_say["hedef"].min()),
                       "hedef_max": int(ay_say["hedef"].max()), "kontrol_ortanca": float(ay_say["kontrol"].median()),
                       "hedef_sifir_ay": int((ay_say["hedef"] == 0).sum()),
                       "en_cok_hedef_5ay": ay_say["hedef"].sort_values(ascending=False).head(5).to_dict()}
    hc = n6_hucre(Dg["karar_gunu"])
    oz["hucre"] = {ad: {"HEDEF": int(((Dg["durum"] == 1).to_numpy() & (hc == ad)).sum()),
                        "KONTROL": int(((Dg["durum"] == 0).to_numpy() & (hc == ad)).sum())} for ad, _, _ in N6_HUCRELER}
    oz["ay_tablosu"] = ay_say.reset_index().to_dict("records")
    # 12 hissenin sepeti (U19)
    Mx = n6_ay_indeks(AM, N6_ORNEK_AY)
    Wm = W[(W["mi"] == Mx) & W["var"]]
    smap = np.asarray(sem, dtype=object)
    sepetli = smap[Wm["j"].to_numpy()].tolist()
    secilen = [s for s in N6_ORNEK_SABIT if s in sepetli]
    eksik = [s for s in N6_ORNEK_SABIT if s not in sepetli]
    rng = np.random.default_rng(N6_ORNEK_TOHUM)
    kalan = [s for s in sepetli if s not in secilen]
    secilen += [kalan[i] for i in rng.choice(len(kalan), size=12 - len(secilen), replace=False)]
    orn = {}
    for s in secilen:
        r = Wm[Wm["j"] == P["j"][s]].iloc[0]
        e_ = [(smap[int(r[f"es{c}"])], round(float(r[f"kor{c}"]), 3)) for c in range(N6_ES_SAYI) if r[f"es{c}"] >= 0]
        orn[s] = {"es": e_, "sic": None if not np.isfinite(dz["sic2"][P["j"][s]]) else int(dz["sic2"][P["j"][s]])}
    oz["ornek_12"] = {"ay": N6_ORNEK_AY, "sabitten_sepetsiz": eksik, "sepet": orn}
    # DGXX sepeti (bilgi; her yılın Ocak'ı)
    dg = {}
    if dj is not None:
        for M, S in ek.items():
            ay = P5.p5_ay_str(int(AM["ay_kod"][M]))
            if not ay.endswith("-01"):
                continue
            e2 = S["es"][0]; r2 = S["kor"][0]
            dg[ay] = {"sepet_var": bool(S["var"][0]),
                      "es": [(smap[int(e2[c])], round(float(r2[c]), 3)) for c in range(N6_ES_SAYI) if e2[c] >= 0],
                      "NZ": int(Zm[M, e2[e2 >= 0]].sum()) if S["var"][0] else None}
        dg["zip_aylari"] = [P5.p5_ay_str(int(AM["ay_kod"][m])) for m in np.nonzero(Zm[:, dj])[0]]
    oz["dgxx"] = dg
    oz["sure_sn"] = round(time.time() - t0, 1)
    n6_json_yaz(oz, N6_SEPET_JSON)
    return oz


# ------------------------------------------------------------------ A DÖKÜM ETİKETLERİ (U17)
def n6_madde(items: pd.Series, madde: str) -> np.ndarray:
    return np.array([madde in [m.strip() for m in str(x).split(",")] for x in items], dtype=bool)


def n6_sec_kategori(S: pd.DataFrame, tarih: pd.DatetimeIndex) -> Dict[str, Dict[str, np.ndarray]]:
    """sec_tum satırları -> sembol başına kategori -> sıralı panel satırı (filingDate'e eşit / sonraki ilk satır)."""
    f = S["form"].astype(str).to_numpy()
    it = S["items"].fillna("").astype(str)
    k8 = f == "8-K"
    m202 = k8 & n6_madde(it, "2.02")
    m101 = k8 & n6_madde(it, "1.01")
    m302 = k8 & n6_madde(it, "3.02")
    kat = {"dev": np.isin(f, N6_DEVRALMA),
           "bil": m202 | np.isin(f, ("10-Q", "10-K")),
           "soz": m101,
           "fin": m302 | np.isin(f, N6_FIN_FORM),
           "dig": np.isin(f, ("8-K", "6-K")),
           "son": m302 | np.isin(f, N6_424B)}
    satir = np.searchsorted(tarih.values.astype("datetime64[ns]"),
                            pd.to_datetime(S["filingDate"]).values.astype("datetime64[ns]"), side="left")
    sem = S["sembol"].astype(str).to_numpy()
    out: Dict[str, Dict[str, np.ndarray]] = {}
    for ad, m in kat.items():
        df = pd.DataFrame({"s": sem[m], "r": satir[m]})
        for s, g in df.groupby("s"):
            out.setdefault(s, {})[ad] = np.sort(g["r"].to_numpy(np.int64))
    return out


def _n6_var(a: Optional[np.ndarray], lo: int, hi: int) -> bool:
    if a is None or len(a) == 0:
        return False
    i = np.searchsorted(a, lo, side="left")
    return bool(i < len(a) and a[i] <= hi)


def n6_etiket(kat: Dict[str, np.ndarray], d: int) -> Tuple[str, bool]:
    """Şirket etiketi (ilk tutan) ve SONRADAN FİNANSMAN işareti; d = zıplama günü panel satırı."""
    g = kat.get
    if _n6_var(g("dev"), d - 1, d + 20):
        e = "DEVRALMA"
    elif _n6_var(g("bil"), d - 1, d + 1):
        e = "BİLANÇO"
    elif _n6_var(g("soz"), d - 1, d + 1):
        e = "SÖZLEŞME"
    elif _n6_var(g("fin"), d - 1, d + 5):
        e = "FİNANSMAN"
    elif _n6_var(g("dig"), d - 1, d + 1):
        e = "DİĞER BİLDİRİM"
    else:
        e = "BİLDİRİMSİZ"
    return e, _n6_var(g("son"), d + 1, d + 20)


def n6_sec_oku() -> pd.DataFrame:
    S = pd.read_parquet(N6_SEC, columns=["sembol", "form", "filingDate", "items"])
    S = S[S["filingDate"].notna()]
    return S.reset_index(drop=True)


def n6_dokum_kur(P, K, AM, Zm, disla, W: pd.DataFrame, kat: Dict[str, Dict[str, np.ndarray]],
                 temel: Optional[pd.DataFrame] = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Zıplama ayı satırları (etiket + bağlam; getirisiz) ve ay başına piyasa payı tablosu."""
    tarih = P["tarih"]
    sem = np.asarray(P["sem"], dtype=object)
    m0 = n6_ay_indeks(AM, N6_DOKUM_BAS); m1 = n6_ay_indeks(AM, N6_DOKUM_SON)
    DM = P5.p5_durum_matris(AM, N6_ESIK)
    es_all, _ = n6_es_matris(W)
    key = pd.Series(np.arange(len(W)), index=pd.MultiIndex.from_arrays([W["mi"].to_numpy(), W["j"].to_numpy()]))
    tm = None
    if temel is not None:
        tm = pd.Series(temel["iyi_temel"].to_numpy(float),
                       index=pd.MultiIndex.from_arrays([temel["sembol"].astype(str).to_numpy(),
                                                        pd.to_datetime(temel["gun"]).values]))
    satir, piyasa = [], []
    for M in range(m0, m1 + 1):
        t1 = int(AM["satir_son"][M - 1])
        evr = K["ev"][t1] & ~disla
        gt = evr & np.isfinite(AM["g"][M])
        zz = gt & Zm[M]
        pay = float(zz.sum() / gt.sum()) if gt.sum() else float("nan")
        piyasa.append({"mi": M, "ay": P5.p5_ay_str(int(AM["ay_kod"][M])), "evren": int(gt.sum()),
                       "zip": int(zz.sum()), "pay": pay})
        jj = np.nonzero(evr & Zm[M])[0]
        if len(jj) == 0:
            continue
        r0, r1 = int(AM["satir_bas"][M]), int(AM["satir_son"][M])
        R = n6_getiri(P["ACf"], P["gec"], r0, r1)[:, jj]
        Rn = np.where(np.isfinite(R), R, -np.inf)
        dl = Rn.argmax(0)
        rmax = Rn[dl, np.arange(len(jj))]
        g = AM["g"][M, jj]
        with np.errstate(invalid="ignore", divide="ignore"):
            tek = np.log1p(rmax) >= N6_TEK_GUN * np.log1p(g)
        pos = key.reindex(pd.MultiIndex.from_arrays([np.full(len(jj), M), jj])).to_numpy()
        bul = np.isfinite(pos)
        p_ = np.where(bul, pos, 0).astype(np.int64)
        var = bul & W["var"].to_numpy()[p_]
        es = np.where(var[:, None], es_all[p_], -1)
        nz = np.where(var, n6_nz(es, np.full(len(jj), M), Zm), -1)
        for a, j in enumerate(jj):
            d = r0 + int(dl[a])
            et, son = n6_etiket(kat.get(sem[j], {}), d)
            satir.append((sem[j], int(j), M, P5.p5_ay_str(int(AM["ay_kod"][M])), float(g[a]), d, tarih[d],
                          float(rmax[a]), bool(tek[a]), et, bool(son), int(nz[a]), bool(var[a]),
                          bool(DM["nzip"][M, j] >= 2 and DM["ngec"][M, j] >= 18), tarih[t1]))
        del R, Rn
    Dk = pd.DataFrame(satir, columns=["sembol", "j", "mi", "ay", "g_M", "d_satir", "d_gun", "d_getiri", "tek_gun",
                                      "etiket", "sonradan_finansman", "NZ", "sepet_var", "ZH", "t1_gun"])
    Pz = pd.DataFrame(piyasa)
    pz = Pz.set_index("mi")["pay"]
    Dk["piyasa_payi"] = Dk["mi"].map(pz).to_numpy()
    Dk["piyasa_dalga"] = Dk["piyasa_payi"] >= N6_PIYASA
    Dk["sepet_dalga"] = Dk["sepet_var"] & (Dk["NZ"] >= N6_NZ_DALGA)
    Dk["dalga"] = Dk["sepet_dalga"] | Dk["piyasa_dalga"]
    Dk["ozet"] = np.where(Dk["dalga"], "DALGAYLA BİRLİKTE",
                          np.where(Dk["etiket"] != "BİLDİRİMSİZ", "YALNIZ ŞİRKETE ÖZGÜ BİLDİRİM", "HİÇBİRİ"))
    if tm is not None:
        Dk["iyi_temel"] = tm.reindex(pd.MultiIndex.from_arrays([Dk["sembol"].astype(str).to_numpy(),
                                                                pd.to_datetime(Dk["t1_gun"]).values])).to_numpy()
    else:
        Dk["iyi_temel"] = np.nan
    return Dk, Pz


def n6_elle_etiket(S: pd.DataFrame, sembol: str, tarih: pd.DatetimeIndex, d: int) -> Tuple[str, bool]:
    """Bağımsız düz kod (K10): ham sec_tum satırlarından tarih karşılaştırmasıyla etiket."""
    X = S[S["sembol"] == sembol]
    fd = pd.to_datetime(X["filingDate"])

    def pencere(lo, hi):
        # filingDate'ten sonraki (eşit) ilk işlem günü [tarih[lo], tarih[hi]] içinde <=> tarih[lo-1] < fd <= tarih[hi]
        alt = tarih[lo - 1] if lo - 1 >= 0 else pd.Timestamp("1900-01-01")
        ust = tarih[min(hi, len(tarih) - 1)]
        return (fd > alt) & (fd <= ust)

    form = X["form"].astype(str)
    mad = X["items"].fillna("").astype(str).apply(lambda s: [m.strip() for m in s.split(",")])
    is8 = form == "8-K"
    c = {"dev": form.isin(N6_DEVRALMA), "bil": (is8 & mad.apply(lambda L: "2.02" in L)) | form.isin(["10-Q", "10-K"]),
         "soz": is8 & mad.apply(lambda L: "1.01" in L),
         "fin": (is8 & mad.apply(lambda L: "3.02" in L)) | form.isin(N6_FIN_FORM),
         "dig": form.isin(["8-K", "6-K"]), "son": (is8 & mad.apply(lambda L: "3.02" in L)) | form.isin(N6_424B)}
    if (c["dev"] & pencere(d - 1, d + 20)).any():
        e = "DEVRALMA"
    elif (c["bil"] & pencere(d - 1, d + 1)).any():
        e = "BİLANÇO"
    elif (c["soz"] & pencere(d - 1, d + 1)).any():
        e = "SÖZLEŞME"
    elif (c["fin"] & pencere(d - 1, d + 5)).any():
        e = "FİNANSMAN"
    elif (c["dig"] & pencere(d - 1, d + 1)).any():
        e = "DİĞER BİLDİRİM"
    else:
        e = "BİLDİRİMSİZ"
    return e, bool((c["son"] & pencere(d + 1, d + 20)).any())


# ------------------------------------------------------------------ KOMUT: dokum (U9, U10, U17)
def n6_cmd_dokum(isci: int = 4) -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("dokum")
    t0 = time.time()
    if not os.path.exists(N6_ETIKET_PQ):
        raise N6Hata("önce `sepet`")
    OV = _n6_ov()
    kesik = pd.Timestamp("2026-08-31")
    meta = n6_joku(os.path.join(N6_IA_SCR, "cetvel", "panel_meta.json"))
    takvim = pd.DatetimeIndex(pd.to_datetime(meta["tarih"]))
    oz: Dict[str, Any] = {"zaman": n6_simdi()}
    # 1) XBRL
    if os.path.exists(N6_XBRL_PQ):
        X = pd.read_parquet(N6_XBRL_PQ); xoz = n6_joku(os.path.join(N6_DIR, "xbrl.json"))
    else:
        X, xoz = OV.ov_xbrl_kur(bilgi_son=kesik, takvim=takvim, isci=isci)
        X.to_parquet(N6_XBRL_PQ)
        n6_json_yaz(xoz, os.path.join(N6_DIR, "xbrl.json"))
    oz["xbrl"] = xoz
    n6_log.info("xbrl %d olgu, %.0f sn", len(X), time.time() - t0)
    # 2) iyi temel (ay sonları)
    if os.path.exists(N6_TEMEL_PQ):
        T = pd.read_parquet(N6_TEMEL_PQ)
    else:
        H = pd.read_parquet(os.path.join(N6_DIR, "temel_istek.parquet"))
        T = n6_temel_hesapla(H, X, isci=isci)
        T.to_parquet(N6_TEMEL_PQ)
    oz["temel"] = {"satir": int(len(T)), "iyi": int((T["iyi_temel"] == 1).sum()), "degil": int((T["iyi_temel"] == 0).sum()),
                   "bilinmiyor": int(T["iyi_temel"].isna().sum()),
                   "gelir_ttm_bilinen": int(np.isfinite(T["gelir_ttm"]).sum()),
                   "gelir_once_bilinen": int(np.isfinite(T["gelir_ttm_once"]).sum()),
                   "fk_bilinen": int(np.isfinite(T["fk_ttm"]).sum())}
    n6_log.info("temel: %s (%.0f sn)", oz["temel"], time.time() - t0)
    # 3) kaçınma işaretleri (karar satırları; U10)
    D = pd.read_parquet(N6_ETIKET_PQ)
    D = D[D["giris_gec"] & D["sepet_var"]].reset_index(drop=True)
    if not os.path.exists(N6_ISARET_PQ):
        try:
            H = pd.DataFrame({"sembol": D["sembol"].astype(str).to_numpy(), "r": D["tK"].to_numpy(np.int64),
                              "t": pd.to_datetime(D["karar_gunu"]).to_numpy()})
            S = OV.ov_sec_oku(kesik)
            B = OV.ov_bolunme()
            bl = OV.ov_bildirim(H, takvim, S, B, kesik)
            del S
            gc.collect()
            with open(N6_FIYAT, "rb") as f:
                ham = pickle.load(f)["veri"]
            gk = np.full(len(H), np.nan)
            for s, idx in H.groupby("sembol").indices.items():
                df = ham.get(s)
                if df is None:
                    continue
                df = df[~df.index.duplicated(keep="last")].sort_index()
                df = df[df.index <= kesik]
                A = df["Adj Close"].astype(float)
                gm = ((df["Volume"] > 0) & (df["High"] > df["Low"]) & np.isfinite(df["Open"]) & np.isfinite(df["Close"])
                      & np.isfinite(A) & (df["Close"] > 0) & (A > 0) & (df["Open"] > 0)).to_numpy()
                ti = df.index.to_numpy()[gm].astype("datetime64[ns]")
                cl = df["Close"].to_numpy(float)[gm]
                tt = H["t"].to_numpy()[idx].astype("datetime64[ns]")
                k = np.searchsorted(ti, tt, side="right") - 1
                ok = k >= 0
                v = np.full(len(idx), np.nan)
                v[ok] = cl[k[ok]]
                v = v * OV.ov_gercek_carpan(OV.ov_gun(pd.Series(tt)), B[B["sembol"] == s])
                gk[idx] = v
            del ham
            gc.collect()
            H["gercek_kapanis"] = gk
            Tp = OV.ov_temel(H[["sembol", "t", "gercek_kapanis"]], X, B, isci=isci)
            I = pd.DataFrame({"sembol": H["sembol"], "karar_gunu": D["karar_gunu"], "b_tb": bl["b_tb"],
                              "b_gb": bl["b_gb"], "pd": Tp["pd"].to_numpy()})
            I["pd50"] = np.where(np.isfinite(I["pd"]), (I["pd"] < 5e7).astype(float), np.nan)
            I["isaretli"] = np.where((I["b_tb"] > 0) | (I["b_gb"] > 0) | (I["pd50"] == 1), 1.0,
                                     np.where(np.isfinite(I["pd"]), 0.0, np.nan))
            I.to_parquet(N6_ISARET_PQ)
            del Tp
        except Exception as e:  # noqa: BLE001
            n6_log.exception("işaret adımı UYGULANAMADI")
            oz["isaret"] = {"durum": "UYGULANAMADI", "neden": repr(e)}
    if os.path.exists(N6_ISARET_PQ):
        I = pd.read_parquet(N6_ISARET_PQ)
        oz["isaret"] = {"durum": "TAMAM", "satir": int(len(I)), "isaretli_pay_bilinen": float(np.nanmean(I["isaretli"])),
                        "pd_bilinmeyen": int(I["pd"].isna().sum()), "b_tb_pay": float(I["b_tb"].mean()),
                        "b_gb_pay": float(I["b_gb"].mean())}
    del X
    gc.collect()
    n6_log.info("işaret bitti %.0f sn", time.time() - t0)
    # 4) kimlik + temel
    tm = pd.Series(T["iyi_temel"].to_numpy(float),
                   index=pd.MultiIndex.from_arrays([T["sembol"].astype(str).to_numpy(), pd.to_datetime(T["gun"]).values]))
    it = tm.reindex(pd.MultiIndex.from_arrays([D["sembol"].astype(str).to_numpy(),
                                               pd.to_datetime(D["karar_gunu"]).values])).to_numpy()
    Kd = D[["sembol", "karar_gunu", "NZ", "durum"]].copy()
    Kd["iyi_temel"] = it
    Kd.to_parquet(N6_KIMLIK_PQ)
    dur = D["durum"].to_numpy()
    oz["kimlik_temel"] = {g: {"iyi": int(((it == 1) & (dur == c)).sum()), "degil": int(((it == 0) & (dur == c)).sum()),
                              "bilinmiyor": int((np.isnan(it) & (dur == c)).sum())}
                          for g, c in (("HEDEF", 1), ("KONTROL", 0), ("DOZ", 3))}
    oz["N2_hedef_sirket"] = int(D.loc[(it == 1) & (dur == 1), "sembol"].nunique())
    # 5) A döküm etiketleri
    P, K, AM, Zm, disla, dz = n6_ortam()
    W = pd.read_parquet(N6_SEPET_GEN)
    S = n6_sec_oku()
    kat = n6_sec_kategori(S, P["tarih"])
    Dk, Pz = n6_dokum_kur(P, K, AM, Zm, disla, W, kat, T)
    Dk.to_parquet(N6_DOKUM_PQ)
    Pz.to_parquet(os.path.join(N6_DIR, "piyasa_N.parquet"))
    oz["dokum_sayim"] = {"zip_ay": int(len(Dk)), "sirket": int(Dk["sembol"].nunique()),
                         "etiket": Dk["etiket"].value_counts().to_dict(),
                         "ozet": Dk["ozet"].value_counts().to_dict(),
                         "tek_gun_pay": float(Dk["tek_gun"].mean()), "sepet_yok": int((~Dk["sepet_var"]).sum()),
                         "sepet_dalga": int(Dk["sepet_dalga"].sum()), "piyasa_dalga": int(Dk["piyasa_dalga"].sum()),
                         "piyasa_dalga_ay": int((Pz["pay"] >= N6_PIYASA).sum()), "ay": int(len(Pz)),
                         "sonradan_finansman": int(Dk["sonradan_finansman"].sum()),
                         "iyi_temel": int((Dk["iyi_temel"] == 1).sum()), "temel_bilinmiyor": int(Dk["iyi_temel"].isna().sum()),
                         "ZH": int(Dk["ZH"].sum())}
    # 6) elle doğrulama (K10): 3 rastgele + 3 rastgele bildirimli satır
    rng = np.random.default_rng(N6_ELLE_TOHUM)
    a = rng.choice(len(Dk), 3, replace=False)
    bb = np.nonzero((Dk["etiket"] != "BİLDİRİMSİZ").to_numpy())[0]
    b = rng.choice(bb, 3, replace=False)
    elle = []
    for i in np.r_[a, b]:
        r = Dk.iloc[int(i)]
        e, s_ = n6_elle_etiket(S, r["sembol"], P["tarih"], int(r["d_satir"]))
        elle.append({"sembol": r["sembol"], "ay": r["ay"], "d_gun": str(pd.Timestamp(r["d_gun"]).date()),
                     "kod": [r["etiket"], bool(r["sonradan_finansman"])], "elle": [e, s_],
                     "esit": bool(e == r["etiket"] and s_ == bool(r["sonradan_finansman"]))})
    oz["elle"] = elle
    oz["elle_esit"] = int(sum(x["esit"] for x in elle))
    oz["sure_sn"] = round(time.time() - t0, 1)
    n6_json_yaz(oz, N6_DOKUM_JSON)
    return oz


# ------------------------------------------------------------------ KOMUT: test (U20, U21)
def n6_sentetik_veri(n_gun: int = 900, seed: int = 0, sicrama: Optional[Dict[int, int]] = None
                     ) -> Dict[str, pd.DataFrame]:
    """12 hisse, iki 6'lı küme (küme içi ortak etken). sicrama: {hisse no: ay no} -> o ayın 5., 6., 7. işlem
    gününde x1,20 (ay getirisi ~ +%73; günlük x3 sınırının altında)."""
    rng = np.random.default_rng(seed)
    tarih = pd.bdate_range("2013-01-01", periods=n_gun)
    fA = rng.normal(0, 0.02, n_gun); fB = rng.normal(0, 0.02, n_gun)
    ym = (tarih.year * 12 + tarih.month).to_numpy(); ym = ym - ym[0]
    veri = {}
    for i in range(12):
        f = fA if i < 6 else fB
        lr = 0.8 * f + rng.normal(0, 0.008, n_gun)
        if sicrama and i in sicrama:
            rows = np.nonzero(ym == sicrama[i])[0]
            lr[rows[4:7]] += np.log(1.20)
        p = 20.0 * np.exp(np.cumsum(lr))
        veri[f"S{i:02d}"] = pd.DataFrame({"Open": p, "High": p * 1.01, "Low": p * 0.99, "Close": p, "Adj Close": p,
                                          "Volume": np.full(n_gun, 1e6)}, index=tarih)
    return veri


def n6_test_sentetik() -> Dict[str, Any]:
    r: Dict[str, Any] = {}
    Mj = 30   # sıçrama ayı (panel ayı indeksi)
    veri = n6_sentetik_veri(sicrama={1: Mj, 2: Mj})
    P = IA.ia_panel_kur(veri, ad="n6_sentetik", kesik=None)
    K = IA.ia_kova(P, N6_DV_ESIK)
    AM = P5.p5_ay_matris(P["tarih"], P["ACf"], P["gec"])
    Zm = P5.p5_zip(AM, N6_ESIK)
    disla = np.zeros(12, bool)
    W, _ = n6_sepet_tum(P, K, AM, disla, Mj, Mj + 2)
    es, kr = n6_es_matris(W)
    w0 = W[(W["mi"] == Mj)].set_index("j")
    es_M = {int(j): sorted(int(x) for x in es[W.index[(W["mi"] == Mj) & (W["j"] == j)][0]] if x >= 0)
            for j in w0.index}
    r["zip_M"] = np.nonzero(Zm[Mj])[0].tolist()
    r["sepet_kume"] = bool(all(es_M[j] == [k for k in (range(6) if j < 6 else range(6, 12)) if k != j]
                               for j in range(12)))
    # M ayı verisi değişince M sepeti aynı (sepet M verisini görmez)
    veri2 = n6_sentetik_veri(sicrama={1: Mj, 2: Mj})
    tar = veri2["S00"].index
    m_bas = P["tarih"][int(AM["satir_bas"][Mj])]
    for s in ("S00", "S03", "S07"):
        df = veri2[s].copy()
        sc = np.where(df.index >= m_bas, np.linspace(1.0, 2.5, len(df)), 1.0)
        for c in ("Open", "High", "Low", "Close", "Adj Close"):
            df[c] = df[c] * sc
        veri2[s] = df
    P2 = IA.ia_panel_kur(veri2, ad="n6_sentetik2", kesik=None)
    K2 = IA.ia_kova(P2, N6_DV_ESIK)
    AM2 = P5.p5_ay_matris(P2["tarih"], P2["ACf"], P2["gec"])
    W2, _ = n6_sepet_tum(P2, K2, AM2, disla, Mj, Mj)
    a = W[W["mi"] == Mj].reset_index(drop=True); b = W2.reset_index(drop=True)
    e1, k1_ = n6_es_matris(a); e2, k2_ = n6_es_matris(b)
    r["sepet_M_degismez"] = bool(np.array_equal(e1, e2) and np.allclose(np.nan_to_num(k1_), np.nan_to_num(k2_),
                                                                         atol=1e-6))
    # NZ ve etiket
    D = n6_karar(P, K, AM, Zm, disla, W, Mj, Mj)
    dd = D.set_index("sembol")
    r["S00_NZ_durum"] = (int(dd.loc["S00", "NZ"]), int(dd.loc["S00", "durum"]))
    r["S01_satir_yok"] = bool("S01" not in dd.index)
    r["S07_NZ_durum"] = (int(dd.loc["S07", "NZ"]), int(dd.loc["S07", "durum"]))
    r["etiket_gecti"] = bool(r["sepet_kume"] and r["zip_M"] == [1, 2] and r["S00_NZ_durum"] == (2, 1)
                             and r["S01_satir_yok"] and r["S07_NZ_durum"] == (0, 0))
    # T3 penceresi M+1 .. M+3 (p5_olcu)
    Dt = D[D["sembol"] == "S00"].reset_index(drop=True)
    cs = np.zeros(P["ACf"].shape, np.int32)
    t3 = {}
    for h in (3, 4):
        Zx = np.zeros_like(Zm); Zx[Mj + h, 0] = True
        t3[h] = float(P5.p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Zx, Dt)["T3"].iloc[0])
    r["T3_h3"] = t3[3]; r["T3_h4"] = t3[4]
    r["t3_gecti"] = bool(t3[3] == 1.0 and t3[4] == 0.0)
    # kontrol kovası elle (k3 -> k2 düşmesi, bir-dışarıda)
    rng = np.random.default_rng(3)
    n = 60
    tam = np.r_[np.zeros(20), np.ones(20), np.full(20, 2)].astype(np.int64)
    alt = np.r_[np.zeros(40), np.ones(20)].astype(np.int64)
    v = rng.random(n)
    kont = np.ones(n, bool); kont[[0, 20, 40]] = False
    Kt = n6_kontrol({"v": v}, kont, tam, alt)["v"]
    r["kontrol_tam"] = bool(abs(Kt["kont"][0] - v[1:20].mean()) < 1e-12 and Kt["duz"][0] == 2)
    r["kontrol_loo"] = bool(abs(Kt["kont"][5] - (v[1:20].sum() - v[5]) / 18) < 1e-12)
    kont2 = kont.copy(); kont2[21:31] = False
    Kt2 = n6_kontrol({"v": v}, kont2, tam, alt)["v"]
    r["kontrol_dus"] = bool(abs(Kt2["kont"][20] - np.r_[v[1:20], v[31:40]].mean()) < 1e-12 and Kt2["duz"][20] == 1)
    kont3 = kont.copy(); kont3[41:60] = False; kont3[41:45] = True
    Kt3 = n6_kontrol({"v": v}, kont3, tam, alt)["v"]
    r["kontrol_atilir"] = bool(not np.isfinite(Kt3["kont"][40]) and Kt3["duz"][40] == 0)
    # etiket sırası (6 elle örnek)
    d = 100
    ornek = [({"dev": np.array([d + 10]), "bil": np.array([d])}, ("DEVRALMA", False)),
             ({"bil": np.array([d + 1]), "soz": np.array([d])}, ("BİLANÇO", False)),
             ({"soz": np.array([d - 1]), "fin": np.array([d + 3])}, ("SÖZLEŞME", False)),
             ({"fin": np.array([d + 5]), "son": np.array([d + 2])}, ("FİNANSMAN", True)),
             ({"dig": np.array([d])}, ("DİĞER BİLDİRİM", False)),
             ({"bil": np.array([d + 2]), "dev": np.array([d + 21]), "son": np.array([d + 21])}, ("BİLDİRİMSİZ", False))]
    r["etiket_ornek"] = [n6_etiket(k_, d) for k_, _ in ornek]
    r["etiket_sira"] = bool(all(n6_etiket(k_, d) == b_ for k_, b_ in ornek))
    # kategori ayrıştırma (8-K maddeleri, /A, hafta sonu)
    tk = pd.bdate_range("2020-01-01", periods=30)
    S = pd.DataFrame({"sembol": ["X"] * 5, "form": ["8-K", "8-K/A", "10-Q", "SC TO-T", "424B5"],
                      "filingDate": pd.to_datetime(["2020-01-04", "2020-01-06", "2020-01-07", "2020-01-08",
                                                    "2020-01-09"]), "items": ["1.01,2.02", "2.02", "", "", ""]})
    kk = n6_sec_kategori(S, tk)["X"]
    r["kategori"] = {k_: v_.tolist() for k_, v_ in kk.items()}
    r["kategori_gecti"] = bool(kk["bil"].tolist() == [3, 4] and kk["soz"].tolist() == [3] and kk["dev"].tolist() == [5]
                               and kk["fin"].tolist() == [6] and kk["son"].tolist() == [6]
                               and kk["dig"].tolist() == [3])
    r["iyi_temel"] = n6_iyi_temel(np.array([120e6, 105e6, np.nan, 120e6, 2e6]),
                                  np.array([100e6, 100e6, 100e6, 100e6, 0.5e6]),
                                  np.array([1.0, 5.0, 3.0, -1.0, 1.0])).tolist()
    it = r["iyi_temel"]
    r["iyi_temel_gecti"] = bool(it[0] == 1 and it[1] == 0 and np.isnan(it[2]) and it[3] == 0 and np.isnan(it[4]))
    r["gecti"] = bool(r["etiket_gecti"] and r["sepet_M_degismez"] and r["t3_gecti"] and r["kontrol_tam"]
                      and r["kontrol_loo"] and r["kontrol_dus"] and r["kontrol_atilir"] and r["etiket_sira"]
                      and r["kategori_gecti"] and r["iyi_temel_gecti"])
    for k_ in [k_ for k_ in IA._IA_BELLEK if "n6_sentetik" in k_]:
        IA._IA_BELLEK.pop(k_, None)
    return r


def n6_test_kesme(kesimler: Sequence[str] = N6_KESIMLER) -> Dict[str, Any]:
    """Gerçek veride 3 kesim: kesimden sonraki fiyat silinir; tK <= kesim olan karar aylarının sepeti (eş, kor),
    NZ, durum, k3, k2 ve satır kümesi tam tabloyla aynı olmalı (fark 0)."""
    P, K, AM, Zm, disla, _ = n6_ortam()
    sem = P["sem"]
    tamE = pd.read_parquet(N6_ETIKET_PQ)
    tamW = pd.read_parquet(N6_SEPET_GEN)
    out: Dict[str, Any] = {}
    k0 = n6_ay_indeks(AM, N6_KARAR_BAS); k1 = n6_ay_indeks(AM, N6_KARAR_SON)
    for kes in kesimler:
        ks = pd.Timestamp(kes)
        T1 = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(ks), side="right"))
        Pc = {"ad": f"kesme{kes}", "tarih": P["tarih"][:T1], "sem": sem, "j": P["j"],
              "AO": P["AO"][:T1], "ACf": P["ACf"][:T1], "gec": P["gec"][:T1], "DV": P["DV"][:T1]}
        IA._turet(Pc)
        IA._kimlik_ver(Pc)
        Kc = IA.ia_kova(Pc, N6_DV_ESIK)
        AMc = P5.p5_ay_matris(Pc["tarih"], Pc["ACf"], Pc["gec"])
        Zc = P5.p5_zip(AMc, N6_ESIK)
        # karşılaştırılan aylar: tam tablodaki ay sonu <= kesim
        tam_son = AM["satir_son"]
        Mler = [M for M in range(k0, k1 + 1) if tam_son[M] <= T1 - 1]
        if not Mler:
            continue
        Wc, _ = n6_sepet_tum(Pc, Kc, AMc, disla, Mler[0], Mler[-1])
        Dc = n6_karar(Pc, Kc, AMc, Zc, disla, Wc, Mler[0], Mler[-1], tK_ust=T1 - 1)
        # sepet karşılaştırması
        a = tamW[tamW["mi"].isin(Mler)].sort_values(["mi", "j"]).reset_index(drop=True)
        b = Wc[Wc["mi"].isin(Mler)].sort_values(["mi", "j"]).reset_index(drop=True)
        ayni_kume = bool(len(a) == len(b) and np.array_equal(a[["mi", "j"]].to_numpy(), b[["mi", "j"]].to_numpy()))
        sep_fark = -1
        if ayni_kume:
            ea, ka = n6_es_matris(a); eb, kb = n6_es_matris(b)
            kfark = np.abs(np.nan_to_num(ka, nan=-9) - np.nan_to_num(kb, nan=-9)) > 1e-6
            sep_fark = int(((ea != eb).any(1) | kfark.any(1) | (a["var"].to_numpy() != b["var"].to_numpy())).sum())
        # etiket karşılaştırması
        cols = ["NZ", "durum", "k3", "k2", "sepet_var"]
        ta = tamE[tamE["mi"].isin(Mler)].set_index(["sembol", "karar_gunu"])[cols].sort_index()
        tb = Dc.set_index(["sembol", "karar_gunu"])[cols].sort_index()
        ortak = ta.index.intersection(tb.index)
        fark = int((ta.loc[ortak].to_numpy() != tb.loc[ortak].to_numpy()).any(1).sum())
        out[kes] = {"ay": len(Mler), "sepet_satir": int(len(a)), "sepet_ayni_kume": ayni_kume, "sepet_fark": sep_fark,
                    "etiket_tam": int(len(ta)), "etiket_kesik": int(len(tb)),
                    "yalniz_tam": int(len(ta.index.difference(tb.index))),
                    "yalniz_kesik": int(len(tb.index.difference(ta.index))), "etiket_fark": fark}
        n6_log.info("kesme %s: %s", kes, out[kes])
        del Pc, Kc, AMc, Zc, Wc, Dc
        for k_ in [k_ for k_ in IA._IA_BELLEK if f"kesme{kes}" in k_]:
            IA._IA_BELLEK.pop(k_, None)
        gc.collect()
    out["gecti"] = bool(all(v["sepet_ayni_kume"] and v["sepet_fark"] == 0 and v["etiket_fark"] == 0
                            and v["yalniz_tam"] == 0 and v["yalniz_kesik"] == 0
                            for k, v in out.items() if isinstance(v, dict)))
    return out


def n6_cmd_test() -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("test")
    t0 = time.time()
    s = n6_test_sentetik()
    n6_log.info("sentetik: %s", s["gecti"])
    k = n6_test_kesme()
    oz = {"zaman": n6_simdi(), "sentetik": s, "kesme": k, "gecti": bool(s["gecti"] and k["gecti"]),
          "sure_sn": round(time.time() - t0, 1)}
    n6_json_yaz(oz, N6_TEST_JSON)
    return oz


# ------------------------------------------------------------------ ÖLÇÜ TABLOSU (U8; toplanmaz)
N6_OLCULER = ("T3", "K", "Z", "r250", "Hup", "Hdn", "Hno", "K_x3", "Z_x3", "r250_x3", "r12ay")


def n6_olcu_kur(P=None, AM=None, Zm=None) -> pd.DataFrame:
    """Bütün karar satırlarının (giriş barı geçerli; sepetli VE sepetsiz) ölçüleri + iyi temel + işaret.
    Gerçek etiketli TOPLAM burada yok (yalnız satır ölçüleri)."""
    if os.path.exists(N6_OLCU_PQ):
        return pd.read_parquet(N6_OLCU_PQ)
    if P is None:
        P, K, AM, Zm, disla, _ = n6_ortam()
    cs = IA.ia_sicrama_cs(P, "yukari")
    D = pd.read_parquet(N6_ETIKET_PQ)
    D = D[D["giris_gec"]].reset_index(drop=True)
    O = P5.p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Zm, D)
    D = pd.concat([D, O], axis=1)
    T = pd.read_parquet(N6_TEMEL_PQ, columns=["sembol", "gun", "iyi_temel"])
    T = T.rename(columns={"gun": "karar_gunu"})
    T["karar_gunu"] = pd.to_datetime(T["karar_gunu"]).astype("datetime64[ns]")
    D["karar_gunu"] = pd.to_datetime(D["karar_gunu"]).astype("datetime64[ns]")
    n0 = len(D)
    D = D.merge(T, on=["sembol", "karar_gunu"], how="left")
    if os.path.exists(N6_ISARET_PQ):
        I = pd.read_parquet(N6_ISARET_PQ, columns=["sembol", "karar_gunu", "isaretli", "b_tb", "b_gb", "pd50"])
        I["karar_gunu"] = pd.to_datetime(I["karar_gunu"]).astype("datetime64[ns]")
        D = D.merge(I, on=["sembol", "karar_gunu"], how="left")
    if len(D) != n0:
        raise N6Hata("temel / işaret birleşimi satır sayısını değiştirdi")
    D["g_M"] = AM["g"][D["mi"].to_numpy(), D["j"].to_numpy()]
    D["hucre_donem"] = n6_hucre(D["karar_gunu"])
    D = D.sort_values(["karar_gunu", "sembol"]).reset_index(drop=True)
    D.to_parquet(N6_OLCU_PQ)
    return D


# ------------------------------------------------------------------ KARAR ŞARTLARI (U12, U13)
def n6_sartlar(F_K, F_Z, SIRA, ay, sirket, donem, kisa: bool = False, B: int = N6_B, seed: int = N6_TOHUM
               ) -> Dict[str, Any]:
    """N1 / N2 şart (1) - (5). kisa: bir şart HAYIR olunca dur."""
    r: Dict[str, Any] = {}
    F_K = np.asarray(F_K, float)
    bA = n6_boot(F_K, ay, B=B, seed=seed)
    r["FK_ay"] = bA
    if kisa and not (bA["alt"] is not None and bA["alt"] > 0):
        r["s1"] = False
        return r
    bS = n6_boot(F_K, sirket, B=B, seed=seed)
    r["FK_sirket"] = bS
    r["s1"] = bool(bA["alt"] is not None and bA["alt"] > 0 and bS["alt"] > 0)
    if kisa and not r["s1"]:
        return r
    bZ = n6_boot(F_Z, ay, B=B, seed=seed)
    r["FZ_ay"] = bZ
    r["s2"] = bool(bZ["ust"] is not None and bZ["ust"] <= N6_Z_UST)
    if kisa and not r["s2"]:
        return r
    if SIRA is None:
        r["s3"] = None
        return r
    bR = n6_boot(SIRA, ay, B=B, seed=seed, ref=0.5)
    r["SIRA_ay"] = bR
    r["s3"] = bool(bR["alt"] is not None and bR["alt"] > 0.5)
    if kisa and not r["s3"]:
        return r
    hc = {}
    s4 = True
    m = np.isfinite(F_K)
    for ad, _, _ in N6_HUCRELER:
        mm = m & (np.asarray(donem) == ad)
        b_ = n6_boot(F_K[mm], np.asarray(ay)[mm], B=B, seed=seed)
        hc[ad] = b_
        if b_["n"] >= N6_HUCRE_MIN and b_["ust"] is not None and b_["ust"] < 0:
            s4 = False
    r["hucre"] = hc
    r["s4"] = s4
    if kisa and not s4:
        return r
    df = pd.DataFrame({"s": np.asarray(sirket)[m], "f": F_K[m], "i": np.nonzero(m)[0]})
    ilk = df.sort_values("i").drop_duplicates("s", keep="first")
    r["ilk_satir"] = {"n": int(len(ilk)), "ort": float(ilk["f"].mean()) if len(ilk) else None}
    r["s5"] = bool(len(ilk) and ilk["f"].mean() > 0)
    return r


def n6_n12_etiket(r: Dict[str, Any], s6: bool) -> str:
    if not r["s1"]:
        u = r["FK_ay"]["ust"]
        return "TUTMADI" if (u is not None and u < N6_ANLAMLI_K) else "ÖLÇÜLEMEDİ"
    if not r["s2"]:
        return "İKİ UCU BİRLİKTE BÜYÜTÜYOR; KULLANILABİLİR DEĞİL"
    if not r["s3"]:
        return "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL"
    if not (r["s4"] and r["s5"]):
        return "KIRILGAN ADAY"
    if not s6:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    return "YÜKSELİŞ ADAYI (iz değil; ileri test ve kasa kuralı)"


def n6_n3_etiket(bA: Dict[str, Any], bS: Dict[str, Any], temiz: bool) -> str:
    alt_ok = bA["alt"] is not None and bA["alt"] > 0 and bS["alt"] > 0
    if alt_ok and temiz:
        return "NEDEN GÖRÜLÜNCE ZIPLAMA OLASILIĞI ARTIYOR"
    if alt_ok and not temiz:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if max(bA["ust"], bS["ust"]) < N6_ANLAMLI_T:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


# ------------------------------------------------------------------ PL-SEPET (U15)
def n6_pls_hazir(D: pd.DataFrame, W: pd.DataFrame) -> Dict[str, Any]:
    """Sahte sepet için: her satırın eşleri, eşlerin k1 grubu ve (ay, k1) aday listeleri."""
    es_all, _ = n6_es_matris(W)
    es = es_all[D["sepet_poz"].to_numpy(np.int64)]
    mi = D["mi"].to_numpy(np.int64)
    wmi = W["mi"].to_numpy(np.int64); wj = W["j"].to_numpy(np.int64); wk = W["k1"].to_numpy(np.int64)
    gw = wmi * 5 + wk
    o = np.argsort(gw, kind="stable")
    gs = gw[o]; flat = wj[o]
    ug, st, sz = np.unique(gs, return_index=True, return_counts=True)
    kidx = pd.Index(wmi * 100000 + wj)
    ok = es >= 0
    pos = kidx.get_indexer((mi[:, None] * 100000 + np.where(ok, es, 0)).ravel()).reshape(es.shape)
    if np.any(ok & (pos < 0)):
        raise N6Hata("eş aday tablosunda yok")
    gslot = np.where(ok, mi[:, None] * 5 + wk[np.maximum(pos, 0)], -1)
    gi = np.searchsorted(ug, np.where(ok, gslot, ug[0]))
    return {"ok": ok, "mi": mi, "self": D["j"].to_numpy(np.int64), "bas": st[gi], "boy": sz[gi], "flat": flat}


def n6_pls_cek(H: Dict[str, Any], Zm: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Bir sahte sepet çekilişi -> sahte NZ."""
    ok = H["ok"]
    u = rng.random(ok.shape)
    yeni = H["flat"][H["bas"] + np.floor(u * H["boy"]).astype(np.int64)]
    for _ in range(50):
        ayni = ok & (yeni == H["self"][:, None])
        if not ayni.any():
            break
        u2 = rng.random(int(ayni.sum()))
        yeni[ayni] = H["flat"][H["bas"][ayni] + np.floor(u2 * H["boy"][ayni]).astype(np.int64)]
    z = Zm[np.repeat(H["mi"][:, None], ok.shape[1], 1), np.where(ok, yeni, 0)] & ok
    return z.sum(1)


def n6_sahte_fark(D: pd.DataFrame, nz: np.ndarray, olcu: Sequence[str], alt_maske: Optional[np.ndarray] = None
                  ) -> Tuple[np.ndarray, Dict[str, np.ndarray], Dict[str, Dict[str, np.ndarray]]]:
    """Sahte NZ -> (hedef maskesi, {ölçü: fark (yalnız hedefte)}, kontrol sözlüğü)."""
    hed = nz >= N6_NZ_DALGA
    kon = nz == 0
    if alt_maske is not None:
        hed = hed & alt_maske; kon = kon & alt_maske
    tam, alt = n6_kod(D)
    Kt = n6_kontrol({c: D[c].to_numpy(float) for c in olcu}, kon, tam, alt)
    F = {c: np.where(hed, D[c].to_numpy(float) - Kt[c]["kont"], np.nan) for c in olcu}
    return hed, F, Kt


def n6_pl_sepet(D: pd.DataFrame, H: Dict[str, Any], Zm: np.ndarray, olcu: str, alt_maske=None,
                tekrar: int = N6_PLS_TEKRAR, seed: int = N6_PLS_TOHUM) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    ortlar, alt_pos, nler = [], [], []
    ay = D["mi"].to_numpy()
    for r in range(tekrar):
        nz = n6_pls_cek(H, Zm, rng)
        hed, F, _ = n6_sahte_fark(D, nz, (olcu,), alt_maske)
        v = F[olcu][hed]
        b = n6_boot(v, ay[hed], seed=N6_TOHUM + r)
        if b["n"] == 0:
            continue
        ortlar.append(b["ort"]); alt_pos.append(b["alt"] > 0); nler.append(b["n"])
    yan = float(np.mean(ortlar)); pay = float(np.mean(alt_pos))
    return {"olcu": olcu, "tekrar": len(ortlar), "satir_ortanca": float(np.median(nler)), "ort_yanlilik": yan,
            "yanlilik_se": float(np.std(ortlar, ddof=1) / math.sqrt(len(ortlar))), "alt_uc_pozitif_pay": pay,
            "temiz": bool(pay <= N6_PL_ESIK_PAY and abs(yan) <= N6_PL_ESIK_YAN)}


def n6_pl1(D: pd.DataFrame, olcu: str, alt_maske=None, seed: int = N6_PL1_TOHUM) -> Dict[str, Any]:
    kon = (D["durum"] == 0).to_numpy(); hed = (D["durum"] == 1).to_numpy()
    if alt_maske is not None:
        kon = kon & alt_maske; hed = hed & alt_maske
    D0 = D.loc[kon, ["tK", "hucre", "oyn", olcu]].reset_index(drop=True)
    D0[f"F_{olcu}"] = np.nan   # p5_pl1 yalnız ham ölçüyü okur (bir-dışarıda farkı kendisi kurar)
    Dh = D.loc[hed, ["tK", "hucre", "oyn", "mi"]].reset_index(drop=True)
    return P5.p5_pl1(D0, Dh, olcu, seed=seed)


def n6_gizli(D: pd.DataFrame) -> pd.DataFrame:
    """Plasebo / kalibrasyon için gerçek HEDEF satırlarının ölçüleri okunmaz: ölçü sütunları NaN yapılmaz ama
    gerçek etiketle hiçbir toplam kurulmaz; bu işlev yalnız gerekli sütunları seçer."""
    D = D[D["sepet_var"].to_numpy(bool)]
    return D[["sembol", "j", "mi", "tK", "karar_gunu", "durum", "NZ", "k3", "k2", "hucre", "oyn", "sepet_poz",
              "iyi_temel", "hucre_donem"] + list(N6_OLCULER)].reset_index(drop=True)


# ------------------------------------------------------------------ KOMUT: kalibrasyon (U16)
def n6_cmd_kalibrasyon() -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("kalibrasyon")
    t0 = time.time()
    if not os.path.exists(N6_TEST_JSON) or not n6_joku(N6_TEST_JSON).get("gecti"):
        raise N6Hata("önce `test` geçmeli")
    P, K, AM, Zm, disla, _ = n6_ortam()
    D = n6_gizli(n6_olcu_kur(P, AM, Zm))
    del P, K
    IA._IA_BELLEK.clear()
    gc.collect()
    W = pd.read_parquet(N6_SEPET_GEN)
    H = n6_pls_hazir(D, W)
    rng = np.random.default_rng(N6_KAL_TOHUM)
    ay = D["mi"].to_numpy(); sir = D["sembol"].astype(str).to_numpy(); don = D["hucre_donem"].to_numpy()
    iyi = (D["iyi_temel"] == 1).to_numpy()
    sonuc = {k: [] for k in ("N1_yanlis", "N1_yakala", "N2_yanlis", "N2_yakala", "N3_yakala", "N3_yanlis",
                             "N1_n", "N2_n")}
    for r in range(N6_KAL_TEKRAR):
        nz = n6_pls_cek(H, Zm, rng)
        for ad, am in (("N1", None), ("N2", iyi)):
            hed, F, Kt = n6_sahte_fark(D, nz, ("K", "Z", "T3", "r250"), am)
            sonuc[f"{ad}_n"].append(int(np.isfinite(F["K"][hed]).sum()))
            SIRA = None
            A = n6_sartlar(F["K"][hed], F["Z"][hed], None, ay[hed], sir[hed], don[hed], kisa=True, seed=N6_TOHUM + r)
            if A.get("s1") and A.get("s2"):
                kon = (nz == 0) & (am if am is not None else True)
                SIRA = P5.p5_sira(D, kon, Kt["r250"]["duz"])
                A = n6_sartlar(F["K"][hed], F["Z"][hed], SIRA[hed], ay[hed], sir[hed], don[hed], kisa=True,
                               seed=N6_TOHUM + r)
            sonuc[f"{ad}_yanlis"].append(bool(all(A.get(f"s{i}", False) for i in range(1, 6))))
            # +3 puan K
            kv = D["K"].to_numpy(float)[hed].copy()
            mk = np.isfinite(kv)
            pK = float(kv[mk].mean()) if mk.any() else 0.0
            flip = mk & (kv == 0) & (rng.random(len(kv)) < N6_KAL_K / max(1e-9, 1 - pK))
            kv[flip] = 1.0
            fk2 = kv - Kt["K"]["kont"][hed]
            b1 = n6_boot(fk2, ay[hed], seed=N6_TOHUM + r)
            ok = b1["alt"] is not None and b1["alt"] > 0 and n6_boot(fk2, sir[hed], seed=N6_TOHUM + r)["alt"] > 0
            sonuc[f"{ad}_yakala"].append(bool(ok))
            if ad == "N1":
                tv = D["T3"].to_numpy(float)[hed].copy()
                mt = np.isfinite(tv)
                pT = float(tv[mt].mean()) if mt.any() else 0.0
                fl = mt & (tv == 0) & (rng.random(len(tv)) < N6_KAL_T / max(1e-9, 1 - pT))
                ft0 = F["T3"][hed]
                tv[fl] = 1.0
                ft = tv - Kt["T3"]["kont"][hed]
                bA = n6_boot(ft, ay[hed], seed=N6_TOHUM + r)
                sonuc["N3_yakala"].append(bool(bA["alt"] is not None and bA["alt"] > 0
                                               and n6_boot(ft, sir[hed], seed=N6_TOHUM + r)["alt"] > 0))
                b0 = n6_boot(ft0, ay[hed], seed=N6_TOHUM + r)
                sonuc["N3_yanlis"].append(bool(b0["alt"] is not None and b0["alt"] > 0
                                               and n6_boot(ft0, sir[hed], seed=N6_TOHUM + r)["alt"] > 0))
        if (r + 1) % 25 == 0:
            n6_log.info("kalibrasyon %d / %d: %s (%.0f sn)", r + 1, N6_KAL_TEKRAR,
                        {k: round(float(np.mean(v)), 3) for k, v in sonuc.items() if v}, time.time() - t0)
    oz: Dict[str, Any] = {"zaman": n6_simdi(), "tekrar": N6_KAL_TEKRAR}
    for ad in ("N1", "N2"):
        oz[ad] = {"yanlis_aday_pay": float(np.mean(sonuc[f"{ad}_yanlis"])),
                  "yakalama_pay_K3": float(np.mean(sonuc[f"{ad}_yakala"])),
                  "sahte_hedef_n_ortanca": float(np.median(sonuc[f"{ad}_n"]))}
        oz[ad]["yanlis_gecti"] = bool(oz[ad]["yanlis_aday_pay"] <= N6_KAL_YANLIS)
        oz[ad]["yakala_gecti"] = bool(oz[ad]["yakalama_pay_K3"] >= N6_KAL_YAKALA)
    oz["N3"] = {"yakalama_pay_T2": float(np.mean(sonuc["N3_yakala"])),
                "yanlis_alarm_pay": float(np.mean(sonuc["N3_yanlis"]))}
    oz["N3"]["yakala_gecti"] = bool(oz["N3"]["yakalama_pay_T2"] >= N6_KAL_YAKALA)
    oz["sure_sn"] = round(time.time() - t0, 1)
    n6_json_yaz(oz, N6_KAL_JSON)
    return oz


# ------------------------------------------------------------------ KOMUT: plasebo (U14, U15)
def n6_cmd_plasebo() -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("plasebo")
    t0 = time.time()
    if not os.path.exists(N6_KAL_JSON):
        raise N6Hata("önce `kalibrasyon`")
    P, K, AM, Zm, disla, _ = n6_ortam()
    D = n6_gizli(n6_olcu_kur(P, AM, Zm))
    del P, K
    IA._IA_BELLEK.clear()
    gc.collect()
    W = pd.read_parquet(N6_SEPET_GEN)
    H = n6_pls_hazir(D, W)
    iyi = (D["iyi_temel"] == 1).to_numpy()
    oz: Dict[str, Any] = {"zaman": n6_simdi()}
    for ad, am in (("N1", None), ("N2", iyi)):
        for olcu in ("K", "T3"):
            if ad == "N2" and olcu == "T3":
                continue
            oz[f"{ad}_PL1_{olcu}"] = n6_pl1(D, olcu, am)
            n6_log.info("%s PL1 %s: %s", ad, olcu, oz[f"{ad}_PL1_{olcu}"])
            oz[f"{ad}_PLS_{olcu}"] = n6_pl_sepet(D, H, Zm, olcu, am)
            n6_log.info("%s PL-SEPET %s: %s (%.0f sn)", ad, olcu, oz[f"{ad}_PLS_{olcu}"], time.time() - t0)
    oz["N1_temiz_K"] = bool(oz["N1_PL1_K"]["temiz"] and oz["N1_PLS_K"]["temiz"])
    oz["N1_temiz_T3"] = bool(oz["N1_PL1_T3"]["temiz"] and oz["N1_PLS_T3"]["temiz"])
    oz["N2_temiz_K"] = bool(oz["N2_PL1_K"]["temiz"] and oz["N2_PLS_K"]["temiz"])
    oz["sure_sn"] = round(time.time() - t0, 1)
    n6_json_yaz(oz, N6_PL_JSON)
    return oz


# ------------------------------------------------------------------ KOS YARDIMCILARI (yalnız `kos`)
N6_ANALIZ_OLCU = ("K", "Z", "T3", "r250", "Hup", "Hdn", "Hno")


def n6_sira(v: np.ndarray, kon: np.ndarray, duz: np.ndarray, tam: np.ndarray, alt: np.ndarray) -> np.ndarray:
    """SIRA250 (p5_sira yazımı; grup kodu dışarıdan): kendi düzeyindeki hücre kontrolleri içinde yüzdelik sıra."""
    cm = kon & np.isfinite(v)
    out = np.full(len(v), np.nan)
    for kod, d in ((tam, 2), (alt, 1)):
        ist = np.nonzero((duz == d) & np.isfinite(v))[0]
        if len(ist) == 0:
            continue
        ci = np.nonzero(cm)[0]
        o = np.lexsort((v[ci], kod[ci]))
        ks = kod[ci][o]; vs = v[ci][o]
        lo = np.searchsorted(ks, kod[ist], "left"); hi = np.searchsorted(ks, kod[ist], "right")
        for a, i in enumerate(ist):
            arr = vs[lo[a]:hi[a]]
            if len(arr) == 0:
                continue
            az = np.searchsorted(arr, v[i], "left"); ae = np.searchsorted(arr, v[i], "right")
            es = ae - az - (1 if cm[i] else 0)
            nn = len(arr) - (1 if cm[i] else 0)
            if nn > 0:
                out[i] = (az + 0.5 * es) / nn
    return out


def n6_kont_medyan(v: np.ndarray, kon: np.ndarray, duz: np.ndarray, tam: np.ndarray, alt: np.ndarray,
                   hed: np.ndarray) -> Optional[float]:
    """Eşleşik kontrol ortancası (p5_kont_medyan yazımı): her hedef satırı için hücre kontrollerine 1 / n ağırlık."""
    cm = kon & np.isfinite(v)
    deg, agr = [], []
    for kod, d in ((tam, 2), (alt, 1)):
        ist = hed & (duz == d) & np.isfinite(v)
        if not ist.any():
            continue
        say = pd.Series(1.0, index=kod[ist]).groupby(level=0).sum()
        ci = np.nonzero(cm & np.isin(kod, say.index.to_numpy()))[0]
        nk = pd.Series(1.0, index=kod[ci]).groupby(level=0).sum()
        w = say.reindex(kod[ci]).to_numpy() / nk.reindex(kod[ci]).to_numpy()
        deg.append(v[ci]); agr.append(w)
    if not deg:
        return None
    x = np.concatenate(deg); w = np.concatenate(agr)
    if len(x) == 0:
        return None
    o = np.argsort(x)
    cw = np.cumsum(w[o])
    return float(x[o][np.searchsorted(cw, cw[-1] / 2.0)])


def _n6_b(b: Dict[str, Any]) -> Dict[str, Any]:
    return {k: b.get(k) for k in ("n", "kume", "ort", "alt", "ust", "p")}


def n6_analiz(D: pd.DataFrame, hed: np.ndarray, kon: np.ndarray, tam: Optional[np.ndarray] = None,
              alt: Optional[np.ndarray] = None, karar: bool = False, B: int = N6_B) -> Dict[str, Any]:
    """Hedef / kontrol karşılaştırması: FARK (ay ve şirket kümeli), SIRA, hücreler, ilk satır, mutlak paylar,
    medyan r250, en büyük 10 r250 satırının etkisi, kova düşmesi. karar=True: N1 / N2 şart tablosu da."""
    if tam is None:
        tam, alt = n6_kod(D)
    V = {c: D[c].to_numpy(float) for c in N6_ANALIZ_OLCU}
    Kt = n6_kontrol(V, kon, tam, alt)
    ay = D["mi"].to_numpy(); sir = D["sembol"].astype(str).to_numpy(); don = D["hucre_donem"].to_numpy()
    r: Dict[str, Any] = {"hedef_satir": int(hed.sum()), "hedef_sirket": int(pd.Series(sir[hed]).nunique()),
                         "kontrol_satir": int(kon.sum())}
    dK = Kt["K"]["duz"][hed & np.isfinite(V["K"])]
    r["kova_K"] = {"k3": int((dK == 2).sum()), "k2": int((dK == 1).sum()), "atilan": int((dK == 0).sum()),
                   "x3_ya_da_250_yok": int((hed & ~np.isfinite(V["K"])).sum())}
    F = {c: np.where(hed, V[c] - Kt[c]["kont"], np.nan) for c in N6_ANALIZ_OLCU}
    for c in ("K", "T3", "Z", "r250", "Hup", "Hdn"):
        r[f"FARK_{c}_ay"] = _n6_b(n6_boot(F[c][hed], ay[hed], B=B))
    for c in ("K", "T3"):
        r[f"FARK_{c}_sirket"] = _n6_b(n6_boot(F[c][hed], sir[hed], B=B))
    duz = Kt["r250"]["duz"]
    SIRA = n6_sira(V["r250"], kon, duz, tam, alt)
    r["SIRA_ay"] = _n6_b(n6_boot(SIRA[hed], ay[hed], B=B, ref=0.5))
    hc = {}
    for ad, _, _ in N6_HUCRELER:
        mm = hed & (don == ad)
        hc[ad] = {"K": _n6_b(n6_boot(F["K"][mm], ay[mm], B=B)), "T3": _n6_b(n6_boot(F["T3"][mm], ay[mm], B=B)),
                  "hedef_K_pay": float(np.nanmean(V["K"][mm])) if np.isfinite(V["K"][mm]).any() else None,
                  "hedef_T3_pay": float(np.nanmean(V["T3"][mm])) if np.isfinite(V["T3"][mm]).any() else None}
    r["hucre"] = hc
    mut = {}
    for c in ("K", "Z", "T3", "Hup", "Hdn", "Hno"):
        ok = hed & np.isfinite(F[c])
        mut[c] = {"hedef": float(V[c][ok].mean()) if ok.any() else None,
                  "kontrol": float(Kt[c]["kont"][ok].mean()) if ok.any() else None, "n": int(ok.sum())}
    T3h = hed & np.isfinite(V["T3"])
    r["T3_mutlak_ay"] = _n6_b(n6_boot(V["T3"][T3h], ay[T3h], B=B, ref=0.5))
    okr = hed & np.isfinite(F["r250"])
    mut["r250_medyan"] = {"hedef": float(np.median(V["r250"][okr])) if okr.any() else None,
                          "kontrol": n6_kont_medyan(V["r250"], kon, duz, tam, alt, okr)}
    r["mutlak"] = mut
    if okr.sum() > 20:
        ii = np.nonzero(okr)[0]
        top = ii[np.argsort(-V["r250"][ii])[:10]]
        m2 = hed & np.isfinite(F["K"]); m2[top] = False
        r["en_buyuk10_haric"] = {"FARK_K_ort": float(F["K"][m2].mean()), "FARK_r250_ort": float(F["r250"][
            okr & ~np.isin(np.arange(len(okr)), top)].mean()),
            "en_buyuk10_r250": [float(x) for x in V["r250"][top]]}
    if karar:
        S = n6_sartlar(F["K"][hed], F["Z"][hed], SIRA[hed], ay[hed], sir[hed], don[hed], kisa=False, B=B)
        r["sart"] = {k: (v if isinstance(v, bool) or v is None else v) for k, v in S.items()}
    r["_F"] = F; r["_Kt"] = Kt; r["_SIRA"] = SIRA
    return r


def n6_temizle(r: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in r.items() if not k.startswith("_")}


def n6_kisa(r: Dict[str, Any]) -> Dict[str, Any]:
    """Bilgi satırı özeti."""
    m = r["mutlak"]
    return {"hedef_satir": r["hedef_satir"], "hedef_sirket": r["hedef_sirket"], "kontrol_satir": r["kontrol_satir"],
            "FARK_K_ay": r["FARK_K_ay"], "FARK_K_sirket": r["FARK_K_sirket"], "FARK_Z_ay": r["FARK_Z_ay"],
            "FARK_T3_ay": r["FARK_T3_ay"], "FARK_T3_sirket": r["FARK_T3_sirket"],
            "K_pay": m["K"], "Z_pay": m["Z"], "T3_pay": m["T3"], "r250_medyan": m["r250_medyan"]}


def n6_dokum_sonrasi(Dk: pd.DataFrame, AM: Dict[str, np.ndarray], Zm: np.ndarray) -> pd.DataFrame:
    """A döküm SONRASI (U17): r12, ikiye katlama, yarıya inme, geri dönme, 6 ayda yeniden zıplama."""
    Mn = Zm.shape[0]
    mi = Dk["mi"].to_numpy(); j = Dk["j"].to_numpy()
    C = AM["C"]; G = AM["gecerli"]; X3 = AM["x3"]
    r12 = np.full(len(Dk), np.nan); geri = np.full(len(Dk), np.nan); yz = np.full(len(Dk), np.nan)
    for a in range(len(Dk)):
        M, jj = int(mi[a]), int(j[a])
        if M + 12 < Mn:
            if G[M + 12, jj] and not X3[M + 1:M + 13, jj].any():
                r12[a] = C[M + 12, jj] / C[M, jj] - 1.0
            gm = G[M + 1:M + 13, jj]
            if gm.any() and np.isfinite(C[M - 1, jj]):
                geri[a] = float((C[M + 1:M + 13, jj][gm] < C[M - 1, jj]).any())
        if M + 6 < Mn:
            yz[a] = float(Zm[M + 1:M + 7, jj].any())
    Dk = Dk.copy()
    Dk["r12"] = r12
    Dk["ikiye"] = np.where(np.isfinite(r12), (r12 >= 1.0).astype(float), np.nan)
    Dk["yariya"] = np.where(np.isfinite(r12), (r12 <= -0.5).astype(float), np.nan)
    Dk["geri_donme"] = geri
    Dk["yeniden_zip6"] = yz
    Dk["baglam"] = np.where(Dk["sepet_dalga"], "SEPET DALGASI",
                            np.where(Dk["piyasa_dalga"], "YALNIZ PİYASA DALGASI", "DALGA YOK"))
    return Dk


def n6_dokum_tablo(Dk: pd.DataFrame, by: Sequence[str]) -> List[Dict[str, Any]]:
    out = []
    n_t = len(Dk)
    for k, g in Dk.groupby(list(by), sort=True):
        k = k if isinstance(k, tuple) else (k,)
        out.append({**{b: v for b, v in zip(by, k)}, "n": int(len(g)), "pay": float(len(g) / n_t) if n_t else None,
                    "r12_n": int(g["r12"].notna().sum()),
                    "r12_medyan": float(g["r12"].median()) if g["r12"].notna().any() else None,
                    "ikiye_pay": float(g["ikiye"].mean()) if g["ikiye"].notna().any() else None,
                    "yariya_pay": float(g["yariya"].mean()) if g["yariya"].notna().any() else None,
                    "geri_donme_pay": float(g["geri_donme"].mean()) if g["geri_donme"].notna().any() else None,
                    "yeniden_zip6_pay": float(g["yeniden_zip6"].mean()) if g["yeniden_zip6"].notna().any() else None,
                    "tek_gun_pay": float(g["tek_gun"].mean())})
    return out


def n6_dokum_hepsi(Dk: pd.DataFrame) -> Dict[str, Any]:
    return {"n": int(len(Dk)), "ozet": n6_dokum_tablo(Dk, ["ozet"]), "etiket": n6_dokum_tablo(Dk, ["etiket"]),
            "etiket_x_baglam": n6_dokum_tablo(Dk, ["etiket", "baglam"]), "baglam": n6_dokum_tablo(Dk, ["baglam"]),
            "tek_gun": n6_dokum_tablo(Dk, ["tek_gun"]),
            "sonradan_finansman": n6_dokum_tablo(Dk, ["sonradan_finansman"]),
            "hepsi": n6_dokum_tablo(Dk.assign(_h="HEPSİ"), ["_h"])}


# ------------------------------------------------------------------ KOMUT: kos (TEK KEZ)
def n6_cmd_kos() -> Dict[str, Any]:
    n6_kapi()
    n6_dosya_log("kos")
    t0 = time.time()
    if os.path.exists(N6_KOS_BITTI):
        raise N6Hata("kos daha önce koştu (kos_bitti.json); ikinci koşu yok")
    if not os.path.exists(N6_TEST_JSON) or not n6_joku(N6_TEST_JSON).get("gecti"):
        raise N6Hata("test geçmemiş")
    for y in (N6_KAL_JSON, N6_PL_JSON):
        if not os.path.exists(y):
            raise N6Hata(f"önce kalibrasyon / plasebo: {y}")
    KAL = n6_joku(N6_KAL_JSON); PL = n6_joku(N6_PL_JSON)
    with open(N6_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi": n6_simdi(), "surum": N6_SURUM}, f, ensure_ascii=False)
    with open(os.path.join(N6_DIR, "kos_yapildi.txt"), "w", encoding="utf-8") as f:
        f.write(f"kos başladı {n6_simdi()}\n")
    P, K, AM, Zm, disla, dz = n6_ortam()
    Dall = n6_olcu_kur(P, AM, Zm)
    DM = P5.p5_durum_matris(AM, N6_ESIK)
    mi_a = Dall["mi"].to_numpy(); j_a = Dall["j"].to_numpy()
    Dall["ZH"] = (DM["nzip"][mi_a, j_a] >= 2) & (DM["ngec"][mi_a, j_a] >= 18)
    sic2 = np.floor(np.asarray(dz["sic2"], float) / 100.0)
    Dall["sic2"] = sic2[j_a]
    D = Dall[Dall["sepet_var"].to_numpy(bool)].reset_index(drop=True)
    sem = D["sembol"].astype(str).to_numpy()
    du = D["durum"].to_numpy(); nz = D["NZ"].to_numpy()
    iyi = (D["iyi_temel"] == 1).to_numpy()
    HED = du == 1; KON = du == 0
    R: Dict[str, Any] = {"zaman": n6_simdi(), "surum": N6_SURUM, "on_kayit": "a9da4a4c"}
    # --- N1 / N2
    A1 = n6_analiz(D, HED, KON, karar=True)
    A2 = n6_analiz(D, HED & iyi, KON & iyi, karar=True)
    s6_1 = bool(PL["N1_temiz_K"]); s6_2 = bool(PL["N2_temiz_K"])
    R["N1"] = n6_temizle(A1); R["N1"]["etiket"] = n6_n12_etiket(A1["sart"], s6_1); R["N1"]["s6_plasebo"] = s6_1
    R["N2"] = n6_temizle(A2); R["N2"]["etiket"] = n6_n12_etiket(A2["sart"], s6_2); R["N2"]["s6_plasebo"] = s6_2
    R["N2"]["temel_bilinmeyen_hedef"] = int((HED & D["iyi_temel"].isna().to_numpy()).sum())
    # kalibrasyon okuması
    for ad in ("N1", "N2"):
        kal = KAL[ad]
        e = R[ad]["etiket"]
        if e == "TUTMADI" and not kal["yakala_gecti"]:
            R[ad]["etiket_kal"] = "ÖLÇÜLEMEDİ (kalibrasyon yakalama < %80)"
        elif e.startswith("YÜKSELİŞ ADAYI") and not kal["yanlis_gecti"]:
            R[ad]["etiket_kal"] = "ÖLÇÜLEMEDİ (CETVEL KUSURLU; kalibrasyon yanlış aday > %5)"
        else:
            R[ad]["etiket_kal"] = e
    # --- N3
    bA = A1["FARK_T3_ay"]; bS = A1["FARK_T3_sirket"]
    temiz3 = bool(PL["N1_temiz_T3"])
    m3 = A1["T3_mutlak_ay"]
    mut3 = "%50'DEN FAZLA: TUTTU" if m3["alt"] > 0.5 else ("TUTMADI" if m3["ust"] < 0.5 else "SINIRDA")
    e3 = n6_n3_etiket(bA, bS, temiz3)
    if e3 == "TUTMADI" and not KAL["N3"]["yakala_gecti"]:
        e3k = "ÖLÇÜLEMEDİ (kalibrasyon yakalama < %80)"
    else:
        e3k = e3
    R["N3"] = {"hedef_satir": A1["hedef_satir"], "hedef_sirket": A1["hedef_sirket"], "T3_mutlak_ay": m3,
               "mutlak_etiket": mut3, "FARK_T3_ay": bA, "FARK_T3_sirket": bS, "plasebo_temiz": temiz3,
               "goreli_etiket": e3, "goreli_etiket_kal": e3k, "T3_pay": A1["mutlak"]["T3"],
               "hucre": {k: v["T3"] for k, v in A1["hucre"].items()}}
    R["aile_p"] = {"N1_FARK_K": A1["FARK_K_ay"]["p"], "N2_FARK_K": A2["FARK_K_ay"]["p"],
                   "N3_FARK_T3": bA["p"]}
    n6_log.info("birinciller bitti %.0f sn: N1 %s / N2 %s / N3 %s %s", time.time() - t0, R["N1"]["etiket"],
                R["N2"]["etiket"], mut3, e3)
    # --- OLASILIK TABLOSU
    R["olasilik"] = {ad: A["mutlak"] for ad, A in (("N1", A1), ("N2", A2))}
    R["taban"] = {c: float(np.nanmean(D[c].to_numpy(float)[HED | KON | (du == 3)])) for c in ("T3", "K", "Z", "Hup",
                                                                                                "Hdn")}
    # --- satir_N
    F1 = A1["_F"]; K1 = A1["_Kt"]
    S = D[["sembol", "karar_gunu", "giris_gunu", "NZ", "durum", "k1", "k2", "k3", "iyi_temel", "T3", "T6", "r250",
           "r250_x3", "Z", "K", "Hup", "Hdn", "Hno", "r12ay", "g_M", "isaretli", "ZH", "oyn60", "hucre_donem"]].copy()
    S["SIRA250"] = A1["_SIRA"]
    for c in ("K", "Z", "T3", "r250"):
        S[f"kont_{c}"] = K1[c]["kont"]; S[f"duz_{c}"] = K1[c]["duz"]; S[f"kn_{c}"] = K1[c]["n"]
        S[f"FARK_{c}"] = F1[c]
    S.to_parquet(N6_SATIR_PQ)
    # --- BİLGİ SATIRLARI
    BL: Dict[str, Any] = {}
    tam, alt = n6_kod(D)
    for ad, hm in (("NZ_1", nz == 1), ("NZ_2", nz == 2), ("NZ_3plus", nz >= 3)):
        BL[f"doz_{ad}"] = n6_kisa(n6_analiz(D, hm & (du >= 0), KON))
    # ortalama dalgası
    es_all, _ = n6_es_matris(pd.read_parquet(N6_SEPET_GEN))
    es = es_all[D["sepet_poz"].to_numpy(np.int64)]
    gE = np.where(es >= 0, AM["g"][np.repeat(D["mi"].to_numpy()[:, None], es.shape[1], 1), np.maximum(es, 0)], np.nan)
    with np.errstate(invalid="ignore"):
        ort = np.nanmean(gE, 1)
    ziplamamis = du >= 0
    BL["ortalama_dalgasi"] = n6_kisa(n6_analiz(D, ziplamamis & (ort >= N6_ORT_DALGA),
                                               ziplamamis & (nz == 0) & (ort < N6_ORT_DALGA)))
    # SIC-2 dalgası (sepet şartı yok: bütün giriş geçerli karar satırları)
    BL["sic2_dalgasi"] = n6_bilgi_sic2(Dall, P, K, AM, Zm, disla, sic2)
    # hedefin kendi g_M'ine göre
    gM = D["g_M"].to_numpy(float)
    for ad, lo, hi in (("g_lt10", -np.inf, 0.10), ("g_10_25", 0.10, 0.25), ("g_25_50", 0.25, 0.50)):
        BL[f"hedef_{ad}"] = n6_kisa(n6_analiz(D, HED & (gM >= lo) & (gM < hi), KON))
    # g beşte biri kovaya eklenince
    q = pd.Series(gM).groupby(D["tK"].to_numpy()).rank(pct=True).to_numpy()
    q5 = np.where(np.isfinite(q), np.minimum(4, np.floor(q * 5 - 1e-12)).astype(float), np.nan)
    okq = np.isfinite(q5)
    q5i = np.where(okq, q5, 0).astype(np.int64)
    tK = D["tK"].to_numpy(np.int64)
    tamq = tK * 1000 + D["k3"].to_numpy(np.int64) * 5 + q5i
    altq = tK * 1000 + 500 + D["k2"].to_numpy(np.int64) * 5 + q5i
    BL["kova_g_beste"] = n6_kisa(n6_analiz(D, HED & okq, KON & okq, tam=tamq, alt=altq))
    # gecikmeli giriş
    BL["gecikmeli_giris"] = n6_bilgi_gecikme(D, P, AM, Zm)
    # ZH ve sepet dalgası
    zh = D["ZH"].to_numpy(bool)
    BL["ZH_ve_sepet_dalgasi__kontrol_ZH_NZ0"] = n6_kisa(n6_analiz(D, HED & zh, KON & zh))
    BL["ZH_ve_sepet_dalgasi__kontrol_NZ0"] = n6_kisa(n6_analiz(D, HED & zh, KON))
    BL["iyi_ZH_sepet_dalgasi"] = n6_kisa(n6_analiz(D, HED & zh & iyi, KON & zh & iyi))
    # kaçınma işaretsiz
    isz = (D["isaretli"] == 0).to_numpy()
    BL["isaretsiz_N1"] = n6_kisa(n6_analiz(D, HED & isz, KON & isz))
    BL["isaretli_N1"] = n6_kisa(n6_analiz(D, HED & (D["isaretli"] == 1).to_numpy(), KON & (D["isaretli"] == 1).to_numpy()))
    # oynak havuz
    oy = D["oyn60"].to_numpy(float) >= N6_OYNAK
    BL["oynak_havuz"] = n6_kisa(n6_analiz(D, HED & oy, KON & oy))
    # T3 gerçekleşen hedeflerde 12 ay
    r12 = D["r12ay"].to_numpy(float); T3v = D["T3"].to_numpy(float)
    def _r12(m):
        x = r12[m & (T3v == 1) & np.isfinite(r12)]
        return {"n": int(len(x)), "medyan": float(np.median(x)) if len(x) else None,
                "giris_alti_pay": float((x < 0).mean()) if len(x) else None}
    BL["T3_gerceklesen_r12ay"] = {"hedef": _r12(HED), "kontrol": _r12(KON)}
    # el sepeti çıkarılınca
    el = np.isin(sem, N6_EL_SEPET)
    a_el = n6_analiz(D, HED & ~el, KON & ~el)
    BL["el_sepeti_haric"] = n6_kisa(a_el)
    BL["el_sepeti_hedef_satir"] = int((HED & el).sum())
    # piyasa dalgası zaman serisi
    Pz = pd.read_parquet(os.path.join(N6_DIR, "piyasa_N.parquet")).sort_values("mi")
    pay = Pz["pay"].to_numpy(float)
    once = np.r_[np.nan, pay[:-1]]
    dal = once >= N6_PIYASA
    ok = np.isfinite(once)
    BL["piyasa_dalgasi_seri"] = {"ay": int(len(pay)), "gecen_ay_dalga_ay": int((dal & ok).sum()),
                                 "bu_ay_pay_gecen_dalga": float(np.mean(pay[dal & ok])) if (dal & ok).any() else None,
                                 "bu_ay_pay_gecen_dalgasiz": float(np.mean(pay[~dal & ok])),
                                 "dalga_ay_sayisi": int((pay >= N6_PIYASA).sum()),
                                 "dalga_aylari": Pz.loc[pay >= N6_PIYASA, "ay"].tolist()}
    # bilanço ayı
    BL["bilanco_ayi"] = n6_bilgi_bilanco(P, K, AM, Zm, disla, DM)
    # DGXX
    BL["DGXX"] = n6_joku(N6_SEPET_JSON).get("dgxx")
    R["bilgi"] = BL
    n6_log.info("bilgi satırları bitti %.0f sn", time.time() - t0)
    # --- A DÖKÜM SONRASI
    Dk = n6_dokum_sonrasi(pd.read_parquet(N6_DOKUM_PQ), AM, Zm)
    Dk.to_parquet(N6_DOKUM_PQ)
    R["dokum"] = {"hepsi": n6_dokum_hepsi(Dk), "iyi_temel": n6_dokum_hepsi(Dk[Dk["iyi_temel"] == 1]),
                  "ZH": n6_dokum_hepsi(Dk[Dk["ZH"]])}
    R["plasebo"] = PL; R["kalibrasyon"] = KAL
    R["test"] = n6_joku(N6_TEST_JSON)
    R["sure_sn"] = round(time.time() - t0, 1)
    n6_json_yaz(R, N6_SONUC)
    with open(N6_KOS_BITTI, "w", encoding="utf-8") as f:
        json.dump({"basladi_bitti": n6_simdi(), "surum": N6_SURUM, "sonuc": N6_SONUC}, f, ensure_ascii=False)
    return R


def n6_bilgi_sic2(Dall: pd.DataFrame, P, K, AM, Zm, disla, sic2: np.ndarray) -> Dict[str, Any]:
    """SIC-2 dalgası (U18): sektörde L evreni + g_M tanımlı >= 20 hisse, zıplayan pay >= 0,05 VE >= 3 hisse."""
    mi = Dall["mi"].to_numpy(); j = Dall["j"].to_numpy(); tK = Dall["tK"].to_numpy()
    dal = np.zeros(len(Dall), bool); bil = np.isfinite(sic2[j])
    for M in np.unique(mi):
        t = int(AM["satir_son"][M])
        evr = K["ev"][t] & ~disla & np.isfinite(AM["g"][M]) & np.isfinite(sic2)
        s = sic2[evr]; z = Zm[M][evr]
        if len(s) == 0:
            continue
        df = pd.DataFrame({"s": s, "z": z}).groupby("s")["z"].agg(["sum", "count"])
        d_set = df.index[(df["count"] >= N6_SIC_MIN) & (df["sum"] / df["count"] >= N6_SIC_PAY)
                         & (df["sum"] >= N6_SIC_ZIP)].to_numpy()
        mm = mi == M
        dal[mm] = np.isin(sic2[j[mm]], d_set)
    ziplamamis = ~Zm[mi, j]
    hed = bil & dal & ziplamamis
    kon = bil & ~dal & ziplamamis
    r = n6_kisa(n6_analiz(Dall, hed, kon))
    r["not"] = "sepet şartı yok; SIC'i bilinmeyen dışarıda; kontrol dalgasız sektör, aynı kova"
    r["sic_bilinmeyen_satir"] = int((~bil).sum())
    return r


def n6_bilgi_gecikme(D: pd.DataFrame, P, AM, Zm) -> Dict[str, Any]:
    """Giriş bir ay gecikince (U18): karar M+1'in son günü, giriş M+2'nin ilk açılışı; T3 = M+2 .. M+4."""
    Mn = Zm.shape[0]
    m1 = D["mi"].to_numpy() + 1
    ok = m1 < Mn
    E = D.loc[ok, ["j", "mi", "tK", "sembol", "durum", "NZ", "k3", "k2", "hucre_donem"]].copy()
    E["mi"] = m1[ok]
    E["tK"] = AM["satir_son"][E["mi"].to_numpy()].astype(np.int64)
    T = P["ACf"].shape[0]
    t1 = E["tK"].to_numpy() + 1
    E["giris_gec"] = np.where(t1 < T, P["gec"][np.minimum(t1, T - 1), E["j"].to_numpy()], False)
    E = E[E["giris_gec"]].reset_index(drop=True)
    cs = IA.ia_sicrama_cs(P, "yukari")
    O = P5.p5_olcu(P["ACf"], P["AO"], P["gec"], cs, AM, Zm, E)
    E = pd.concat([E, O], axis=1)
    du = E["durum"].to_numpy()
    r = n6_kisa(n6_analiz(E, du == 1, du == 0))
    r["not"] = "etiket ve kova M'deki gibi; kontrol aynı M+1 günü, aynı kova"
    return r


def n6_bilgi_bilanco(P, K, AM, Zm, disla, DM) -> Dict[str, Any]:
    """Bilanço ayı (U18): M-12 takvim ayında 8-K madde 2.02 bildirimi olan hisse-ay; zıplama payı."""
    S = n6_sec_oku()
    S = S[(S["form"].astype(str) == "8-K") & n6_madde(S["items"].fillna(""), "2.02")]
    fd = pd.to_datetime(S["filingDate"])
    kod = (fd.dt.year * 12 + fd.dt.month - 1).to_numpy()
    bset = set(zip(S["sembol"].astype(str).to_numpy(), kod.tolist()))
    sem = np.asarray(P["sem"], dtype=object)
    T = pd.read_parquet(N6_TEMEL_PQ, columns=["sembol", "gun", "iyi_temel"])
    tm = pd.Series(T["iyi_temel"].to_numpy(float), index=pd.MultiIndex.from_arrays(
        [T["sembol"].astype(str).to_numpy(), pd.to_datetime(T["gun"]).values.astype("datetime64[ns]")]))
    m0 = n6_ay_indeks(AM, N6_DOKUM_BAS); m1 = n6_ay_indeks(AM, N6_DOKUM_SON)
    rows = []
    for M in range(m0, m1 + 1):
        t1 = int(AM["satir_son"][M - 1])
        evr = K["ev"][t1] & ~disla & np.isfinite(AM["g"][M])
        jj = np.nonzero(evr)[0]
        ak = int(AM["ay_kod"][M]) - 12
        b = np.array([(s, ak) in bset for s in sem[jj]], bool)
        zh = (DM["nzip"][M, jj] >= 2) & (DM["ngec"][M, jj] >= 18)
        it = tm.reindex(pd.MultiIndex.from_arrays([sem[jj].astype(str),
                                                   np.full(len(jj), P["tarih"][t1]).astype("datetime64[ns]")])).to_numpy()
        rows.append(pd.DataFrame({"b": b, "z": Zm[M, jj], "zh": zh, "iyi": it == 1}))
    X = pd.concat(rows, ignore_index=True)
    out = {}
    for ad, m in (("hepsi", np.ones(len(X), bool)), ("ZH", X["zh"].to_numpy()), ("iyi_temel", X["iyi"].to_numpy())):
        Y = X[m]
        out[ad] = {"bilanco_ayi_n": int(Y["b"].sum()), "bilanco_ayi_zip_pay": float(Y.loc[Y["b"], "z"].mean()),
                   "oteki_n": int((~Y["b"]).sum()), "oteki_zip_pay": float(Y.loc[~Y["b"], "z"].mean())}
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_n6(_once=_CK_ONCE_N6, _dosya="iz_ara6_neden.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_N6", {})
    atla = ("_CK_ONCE_N6", "_CK_KAYIT_N6", "_cakisma_kontrol_n6", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "math", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "IA", "P5")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_n6()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARA 6 — zıplama nedeni")
    ap.add_argument("komut", choices=["sepet", "dokum", "test", "kalibrasyon", "plasebo", "kos"])
    a = ap.parse_args(argv)
    os.makedirs(N6_DIR, exist_ok=True)
    fn = {"sepet": n6_cmd_sepet, "dokum": n6_cmd_dokum, "test": n6_cmd_test, "kalibrasyon": n6_cmd_kalibrasyon,
          "plasebo": n6_cmd_plasebo, "kos": n6_cmd_kos}[a.komut]
    sonuc = fn()
    if a.komut in ("sepet", "dokum", "test", "kalibrasyon", "plasebo"):
        print(json.dumps(P5.p5_json(sonuc), ensure_ascii=False)[:4000])
    else:
        print(f"kos bitti -> {N6_SONUC}")
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
