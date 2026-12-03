"""cetvel_duyarlilik — CETVEL DUYARLILIĞI (3 Aralık 2026; IZ_KARNE Ç310 cetvel kusuru kaydının ardından).

Soru: yapı ölçümlerinde kullanılan karar ölçüsü (cetvel '15 mumda önce +%5 / önce -%5') gerçek getiriye gömülü bir üstünlüğü ne kadar
yakalıyor; aday ölçüler (oynaklık birimli çizgi, oynaklık birimli 15 mum getirisi, hücre içi sıra, net elverişli hareket) arasından
ÖNCEDEN YAZILI kuralla biri seçilir; soba (Bollinger toparlanma) olayları seçilen ölçüyle BİR KEZ yeniden ölçülür.
Ön kayıt: CETVEL_ON_KAYIT.md (bu klasör). Mevcut modüller DEĞİŞMEZ; yalnız içe alınır (bt_ileri yükleyicisi, bt_sonrasi bootstrap).

Komutlar:  python arastirma_cikti/cetvel_duyarlilik/cetvel_duyarlilik.py say        sayım (olay sonucu HESAPLANMAZ) + kontrol havuzu ölçüleri
           python arastirma_cikti/cetvel_duyarlilik/cetvel_duyarlilik.py kalibre    AŞAMA A (yalnız kontrol barları; bir kez)
           python arastirma_cikti/cetvel_duyarlilik/cetvel_duyarlilik.py olc_sahte  AŞAMA B kod yolu, sonuç sütunları karıştırılmış (ekrana sonuç yok)
           python arastirma_cikti/cetvel_duyarlilik/cetvel_duyarlilik.py olc        AŞAMA B (bir kez; başta IZ_KARNE kontrol kapısı)
Colab: exec(open(...).read()) (kod değiştiyse çalışma zamanını yeniden başlat).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_CV = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

CV_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "arastirma_cikti", "cetvel_duyarlilik")
CV_KOK = os.path.abspath(os.path.join(CV_DIZIN, "..", ".."))
for _p in (CV_KOK, os.path.join(CV_KOK, "arastirma_cikti", "bollinger_toparlanma"), os.path.join(CV_KOK, "arastirma_cikti", "kasa_acilis")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

cvlog = logging.getLogger("col.cetvel_duyarlilik")
if not cvlog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s cetvel: %(message)s", "%H:%M:%S"))
    cvlog.addHandler(_h)
    cvlog.setLevel(logging.INFO)
    cvlog.propagate = False


class CVHata(RuntimeError):
    """Durdurucu hata (tutarlılık, kesik aşımı, ikinci koşu, kapı, şema)."""


CV_SURUM = "cetvel_duyarlilik v1.0 (2026-12-03)"

# ================================================================ AYAR (SABİT; ön kayıt)
CV_AYAR: Dict[str, Any] = {
    "ufuk": 15, "sg_geri": 60, "sg_en_kucuk": 1e-10,
    "Z_kirp": 4.0, "N3_kirp": 8.0,
    "cizgi": {"M0": ("sabit", 0.05), "M0b": ("sabit", 0.10), "M1a": ("sg", 2.0), "M1b": ("sg", 3.0)},
    "olcu": ["M0", "M0b", "M1a", "M1b", "M2", "M2r", "M3"],
    "secim_sira": ["M2r", "M2", "M3", "M1b", "M1a", "M0"],                 # M0b yalnız bilgi (seçime girmez)
    "secim_yakin": 0.03, "fa_esik": 0.05,
    "hucre": {"2016-19": (2016, 2019), "2020-22": (2020, 2022), "2023-24": (2023, 2024), "2025-26": (2025, 2026)},
    "kesik": "2026-08-31", "ileri_bas": "2023-01-01", "acik_son": "2022-12-31",
    "es_en_az": 10, "n_hucre": 30, "z_donem": 1.96,
    "tanimlar": [["BT-2", 1], ["BT-2D", 3], ["BT-2D", 5]], "ana": ["BT-2D", 3], "dok_esik": 0.50,
    "kal": {"tohum": 20261203, "S0": 1000, "S": 500, "d": [0.03, 0.05, 0.10], "bicim": ["DUZGUN", "GEC"],
            "boyut": {"i": {"hucre": ["2023-24", "2025-26"], "hucre_basi": 300},
                      "ii": {"hucre": ["2016-19", "2020-22", "2023-24", "2025-26"], "hucre_basi": None},
                      "iii": {"hucre": ["2023-24", "2025-26"], "hucre_basi": 60}},
            "secim_boyut": "ii", "secim_d": 0.05},
    "boot": 2000, "boot_tohum": 2921, "plasebo": 200, "plasebo_tohum": 2921,
    "siradan_ay_en_cok": 3000, "siradan_tohum": 20261204, "sahte_tohum": 20261205,
}
CV_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/cv"
CV_YOL = {"onkayit": os.path.join(CV_DIZIN, "CETVEL_ON_KAYIT.md"), "kod": os.path.join(CV_DIZIN, "cetvel_duyarlilik.py"),
          "sayim": os.path.join(CV_DIZIN, "cetvel_sayim.json"), "kal_json": os.path.join(CV_DIZIN, "cetvel_kalibrasyon.json"),
          "kal_md": os.path.join(CV_DIZIN, "CETVEL_KALIBRASYON.md"), "olc_json": os.path.join(CV_DIZIN, "cetvel_olcum.json"),
          "rapor": os.path.join(CV_DIZIN, "CETVEL_RAPOR.md"),
          "ham": os.environ.get("CV_HAM", "/root/.kasa/ham/cetvel"), "sahte": os.path.join(CV_SCR, "sahte"),
          "bt2_olay": "/root/.kasa/ham/bollinger_toparlanma/bt2_olay.pkl", "bt2_kontrol": "/root/.kasa/ham/bollinger_toparlanma/bt2_kontrol.pkl",
          "bi_olay": "/root/.kasa/ham/kasa_acilis/bt_ileri_olay.pkl", "bi_kontrol": "/root/.kasa/ham/kasa_acilis/bt_ileri_kontrol.pkl",
          "tam": "/root/.kasa/ham/kasa_acilis/tam/V_ABD.pkl"}


def _pkl_yaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yol + ".tmp", yol)


def _jyaz(yol: str, J: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    metin = json.dumps(J, ensure_ascii=False, indent=1, default=_json_def)
    _sizinti(metin, yol)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(yol + ".tmp", yol)


def _myaz(yol: str, metin: str) -> None:
    _sizinti(metin, yol)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(yol + ".tmp", yol)


def _sizinti(metin: str, yol: str) -> None:
    import re
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", metin) or re.search(r"(api[_-]?key|token|sk-[A-Za-z0-9]{20,})", metin, re.I):
        raise CVHata(f"sızıntı taraması: e-posta / anahtar benzeri metin ({yol})")


def _json_def(o: Any) -> Any:
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    return str(o)


def cv_sha(yol: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def cv_git() -> Dict[str, Any]:
    try:
        sha = subprocess.run(["git", "-C", CV_KOK, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
        dur = subprocess.run(["git", "-C", CV_KOK, "status", "--porcelain", "--", CV_DIZIN], capture_output=True, text=True, timeout=10).stdout.strip()
        return {"HEAD": sha, "klasor_degisik": dur.splitlines()[:20]}
    except Exception as ex:                                                  # git yoksa koşu durmaz
        cvlog.warning("git okunamadı: %s", ex)
        return {"hata": str(ex)}


def _hucre(tarih: Any) -> np.ndarray:
    y = pd.DatetimeIndex(tarih).year; out = np.full(len(y), "", dtype=object)
    for ad, (a, b) in CV_AYAR["hucre"].items():
        out[(y >= a) & (y <= b)] = ad
    return out


# ================================================================ 1) VERİ + YOL
_V: Dict[str, pd.DataFrame] = {}


def cv_veri() -> Dict[str, pd.DataFrame]:
    """bt_ileri.bi_veri (MUM_IZI.mi_veri + bt_veri süzgeci: H > L, V > 0, L > 0, sonlu OHLC; kesik 2026-08-31). Bar indeksleri olay / kontrol dosyalarıyla aynı."""
    global _V
    if not _V:
        import bt_ileri as BI
        _V = BI.bi_veri()
        kes = pd.Timestamp(CV_AYAR["kesik"])
        if max(d.index.max() for d in _V.values()) > kes:
            raise CVHata("KESİK AŞIMI")
    return _V


def cv_sg_dizi(C: np.ndarray) -> np.ndarray:
    """sg[t] = son 60 barın (t dahil) günlük ln kapanış getirilerinin std'si (ddof 0): ln(C[j]/C[j-1]), j = t-59 .. t. t < 60 -> nan."""
    n = len(C); G = CV_AYAR["sg_geri"]; out = np.full(n, np.nan)
    if n <= G:
        return out
    lr = np.diff(np.log(C))                                                  # lr[j-1] = ln(C[j]/C[j-1])
    w = np.lib.stride_tricks.sliding_window_view(lr, G)                      # w[p] = lr[p .. p+G-1] -> bar t = p + G
    out[G:] = w.std(axis=1, ddof=0)
    return out


def cv_yol(d: pd.DataFrame, t: np.ndarray, sg: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """t barları için E = O[t+1], yol t+1 .. t+15 (H, L, C mutlak), sg[t]. t + 15 > n - 1 -> CVHata."""
    U = CV_AYAR["ufuk"]; O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    t = np.asarray(t, int)
    if len(t) and (t + U > len(C) - 1).any():
        raise CVHata("15 mumluk yol seriyi aşıyor")
    if sg is None:
        sg = cv_sg_dizi(C)
    ix = t[:, None] + 1 + np.arange(U)[None, :]
    return {"E": O[t + 1], "H": H[ix], "L": L[ix], "C": C[ix], "sg": sg[t]}


def cv_carpan(d: float, bicim: str) -> np.ndarray:
    j = np.arange(1, CV_AYAR["ufuk"] + 1, dtype=float)
    if bicim == "DUZGUN":
        g = j / 15.0
    elif bicim == "GEC":
        g = np.where(j <= 5, 0.0, (j - 5) / 10.0)
    else:
        raise CVHata(f"bilinmeyen biçim {bicim}")
    return np.exp(d * g)


def cv_olcu(Y: Dict[str, np.ndarray], f: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """Bütün ölçüler (rank hariç). f: üstünlük çarpanı (yolun H, L, C'si bar j'de f[j] ile çarpılır; E değişmez)."""
    E, sg = Y["E"], Y["sg"]; H, L, C = Y["H"], Y["L"], Y["C"]
    if f is not None:
        H = H * f[None, :]; L = L * f[None, :]; C = C * f[None, :]
    U = H.shape[1]; BIG = U + 10; out: Dict[str, np.ndarray] = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for ad, (tip, k) in CV_AYAR["cizgi"].items():
            h = np.full(len(E), k) if tip == "sabit" else k * sg
            hk = H >= ((1 + h) * E)[:, None]; hz = L <= ((1 - h) * E)[:, None]
            ik = np.where(hk.any(1), hk.argmax(1), BIG); iz = np.where(hz.any(1), hz.argmax(1), BIG)
            out[ad] = (ik < iz).astype(float)                                # aynı mum / hiçbiri = 0
            ilk = np.minimum(ik, iz)
            out["ilk_" + ad] = np.where(ilk < BIG, ilk + 1, 0).astype(int)    # 0 = hiç vurulmadı
        out["M2"] = np.clip(np.log(C[:, -1] / E) / (sg * math.sqrt(U)), -CV_AYAR["Z_kirp"], CV_AYAR["Z_kirp"])
        A = (H.max(1) / E - 1) / sg; Bv = (1 - L.min(1) / E) / sg
        out["A3"] = A; out["B3"] = Bv
        out["M3"] = np.clip(A - Bv, -CV_AYAR["N3_kirp"], CV_AYAR["N3_kirp"])
        out["R15"] = C[:, -1] / E - 1
    return out


_TEMEL = ["M0", "M0b", "M1a", "M1b", "M2", "M3"]                            # M2r eşten (sıra) üretilir


# ================================================================ 2) KONTROL HAVUZU ve OLAY LİSTESİ
def cv_kontrol_ham() -> pd.DataFrame:
    """N = 1 / 3 / 5 kontrol barları: u <= 2022 bt2_kontrol.pkl (günlük), u >= 2023 bt_ileri_kontrol.pkl ('iki kontrol dosyası birleşik')."""
    a = pd.read_pickle(CV_YOL["bt2_kontrol"]); a = a[a.zd == "gunluk"]
    a = a[a.tarih <= pd.Timestamp(CV_AYAR["acik_son"])]
    b = pd.read_pickle(CV_YOL["bi_kontrol"]); b = b[b.tarih >= pd.Timestamp(CV_AYAR["ileri_bas"])]
    sut = ["N", "sembol", "u", "tarih", "DOk", "dd", "kova", "ay", "E", "sinif5"]
    K = pd.concat([a[sut].assign(kaynak="bt2"), b[sut].assign(kaynak="bt_ileri")], ignore_index=True)
    K["hucre"] = _hucre(K.tarih)
    if (K.hucre == "").any():
        raise CVHata("hücresiz kontrol barı")
    return K


def cv_olay_liste() -> pd.DataFrame:
    """Olaylar (SONUÇ SÜTUNU YOK): t <= 2022 bt2_olay.pkl V1 günlük; t >= 2023 bt_ileri_olay.pkl (tam seri, aynı süzgeç)."""
    a = pd.read_pickle(CV_YOL["bt2_olay"]); a = a[(a.grup == "V1") & (a.zd == "gunluk")]
    b = pd.read_pickle(CV_YOL["bi_olay"]); b = b[b.t_tarih >= pd.Timestamp(CV_AYAR["ileri_bas"])]
    for X in (a, b):
        if any(c in X.columns for c in ("E", "sinif5", "R15")):
            raise CVHata("olay listesinde sonuç sütunu var (olmamalı)")
    sut = ["tanim", "N", "sembol", "s", "t", "t_tarih", "DO"]
    S = pd.concat([a[sut].assign(kaynak="bt2"), b[sut].assign(kaynak="bt_ileri")], ignore_index=True)
    S = S[[(tn, N) in {tuple(x) for x in CV_AYAR["tanimlar"]} for tn, N in zip(S.tanim, S.N)]].reset_index(drop=True)
    S["hucre"] = _hucre(S.t_tarih); S["ay"] = pd.DatetimeIndex(S.t_tarih).to_period("M").astype(str)
    return S


def cv_dd_kova(V: Dict[str, pd.DataFrame], S: pd.DataFrame) -> pd.DataFrame:
    """Olayın t'deki düşüş kovası (bt_sonrasi tanımı: C[t] / 250 bar geri en yüksek H (shift 1) - 1); yalnız <= t verisi."""
    import bt_sonrasi as BTS
    dd = np.full(len(S), np.nan)
    for sem, ix in S.groupby("sembol").groups.items():
        d = V[sem]; H = d.High.to_numpy(float); C = d.Close.to_numpy(float)
        hmax = pd.Series(H).rolling(BTS.BTS_AYAR["dd_geri"]["gunluk"]).max().shift(1).to_numpy()
        t = S.loc[ix, "t"].to_numpy(int)
        with np.errstate(invalid="ignore", divide="ignore"):
            dd[S.index.get_indexer(ix)] = C[t] / hmax[t] - 1
    S = S.assign(dd=dd, kova=BTS.bts_kova(dd))
    return S


def cv_tutarlilik_kontrol(V: Dict[str, pd.DataFrame], K: pd.DataFrame) -> Dict[str, Any]:
    """Kontrol: tar[u] = tarih, O[u+1] = E (dosyadaki) ve M0 göstergesi = (sinif5 == 0) (bts_sinif ile aynı cetvel)."""
    hata_t = hata_e = 0
    for sem, g in K.groupby("sembol"):
        d = V[sem]; u = g.u.to_numpy(int)
        if (u + 1 >= len(d)).any():
            raise CVHata(f"{sem}: kontrol barı seri dışında")
        hata_t += int((d.index[u] != pd.DatetimeIndex(g.tarih)).sum())
        hata_e += int((np.abs(d.Open.to_numpy(float)[u + 1] - g.E.to_numpy(float)) > 1e-9 * np.abs(g.E.to_numpy(float))).sum())
    return {"tarih_esit_degil": hata_t, "E_esit_degil": hata_e}


def cv_kontrol_olc(V: Dict[str, pd.DataFrame], K: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    """Kontrol barlarının ölçüleri + yol dizileri (kalibrasyon için). sg hesaplanamayan bar 'sg_ok' False."""
    K = K.reset_index(drop=True); P = len(K); U = CV_AYAR["ufuk"]
    Ya = {"E": np.full(P, np.nan), "sg": np.full(P, np.nan), "H": np.full((P, U), np.nan), "L": np.full((P, U), np.nan), "C": np.full((P, U), np.nan)}
    for sem, ix in K.groupby("sembol").groups.items():
        d = V[sem]; ii = K.index.get_indexer(ix)
        Y = cv_yol(d, K.loc[ix, "u"].to_numpy(int))
        for k in Ya:
            Ya[k][ii] = Y[k]
    ok = np.isfinite(Ya["sg"]) & (Ya["sg"] > CV_AYAR["sg_en_kucuk"])
    M = cv_olcu(Ya)
    K = K.assign(sg=Ya["sg"], sg_ok=ok, **{k: v for k, v in M.items()})
    if not ((K.M0 == (K.sinif5 == 0).astype(float)).all()):
        raise CVHata(f"M0 göstergesi kontrol dosyasındaki sinif5 ile eşit değil ({int((K.M0 != (K.sinif5 == 0)).sum())} bar)")
    return K, Ya


def cv_havuz(K: pd.DataFrame, N: int, tanim: str) -> pd.DataFrame:
    k = K[(K.N == N) & K.sg_ok]
    if tanim == "BT-2D":
        k = k[np.isfinite(k.DOk) & (k.DOk <= CV_AYAR["dok_esik"])]
    return k


# ================================================================ 3) EŞLEME (eş ortalaması + hücre içi sıra)
def _sira(ev_z: np.ndarray, ev_h: np.ndarray, ko_z: np.ndarray, ko_h: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Olay Z'sinin kendi hücresindeki kontrol Z'leri içinde yüzdelik sırası (eşitlikte orta sıra). Hücre kodları tamsayı. Döner: sıra, hücre kontrol sayısı."""
    off = 2 * CV_AYAR["Z_kirp"] + 10.0; W = 4 * off
    kk = np.sort(ko_h * W + off + ko_z)
    ke = ev_h * W + off + ev_z
    lo = np.searchsorted(kk, ev_h * W, "left"); hi = np.searchsorted(kk, ev_h * W + W, "left")
    l = np.searchsorted(kk, ke, "left") - lo; e = np.searchsorted(kk, ke, "right") - lo - l
    m = hi - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (l + 0.5 * e) / m
    return r, m


def cv_esle(X: pd.DataFrame, Kp: pd.DataFrame, anah: List[str]) -> pd.DataFrame:
    """Olaya eş hücre (anah) kontrol ortalamaları (es_<ölçü>), es_n, M2r sırası; d_<ölçü> = olay - eş (M2r: sıra - 0,50)."""
    g = Kp.groupby(anah).agg(es_n=("u", "size"), **{f"es_{m}": (m, "mean") for m in _TEMEL + ["R15"]}).reset_index()
    M = X.drop(columns=[c for c in X.columns if c.startswith("es_") or c.startswith("d_")]).merge(g, on=anah, how="left")
    M["es_n"] = M.es_n.fillna(0).astype(int)
    kod = pd.concat([M[anah], Kp[anah]]).astype(str).agg("|".join, axis=1)
    codes = pd.factorize(kod)[0]; ce, ck = codes[:len(M)], codes[len(M):]
    r, m = _sira(M.M2.to_numpy(float), ce, Kp.M2.to_numpy(float), ck)
    M["sira"] = r
    for m_ in _TEMEL:
        M[f"d_{m_}"] = M[m_] - M[f"es_{m_}"]
    M["d_M2r"] = M.sira - 0.5
    M["d_R15"] = M.R15 - M.es_R15
    return M


# ================================================================ 4) KARAR KURALI
def kume_se(d: np.ndarray, ay: np.ndarray) -> Tuple[float, float]:
    n = len(d)
    if n < 2:
        return float(np.mean(d)) if n else float("nan"), float("nan")
    mu = float(d.mean()); t = pd.Series(d - mu).groupby(ay).sum().to_numpy()
    return mu, float(np.sqrt((t ** 2).sum()) / n)


def cv_boot(df: pd.DataFrame, col: str) -> Dict[str, float]:
    """Ay kümeli bootstrap 2.000 (bt_sonrasi.bts_boot_ort; tohum 2921)."""
    import bt_sonrasi as BTS
    if len(df) < 2:
        return {"ort": float(df[col].mean()) if len(df) else float("nan"), "alt": float("nan"), "ust": float("nan"), "se": float("nan")}
    return BTS.bts_boot_ort(df[["ay", col]].reset_index(drop=True), col, CV_AYAR["boot_tohum"])


def cv_karar(df: pd.DataFrame, col: str, etki: Optional[float], hucreler: List[str], gecti: str = "ADAY (yöntem 2; kör değil)",
             tutmadi: str = "TUTMADI (yöntem 2)", olcemedi: str = "ÖLÇÜLEMEDİ (yöntem 2)", kotu: Optional[str] = None) -> Dict[str, Any]:
    """Karar kuralı (CLAUDE.md 2 Ara): hücreler birleşik tek fark (olay ağırlıklı), ay kümeli %95 alt uç > 0 VE n >= 30 olan hiçbir hücrenin
    %95 üst ucu < 0 değil -> gecti; değilse birleşik üst uç < etki -> tutmadi, öteki -> ÖLÇÜLEMEDİ. kotu verilirse (B2): birleşik üst uç < 0 ve
    n >= 30 hiçbir hücrenin alt ucu > 0 değil -> kotu, geçmeyen öteki -> olcemedi. Dönemsel: en yüksek / en düşük hücre farkı z >= 1,96."""
    hs = []
    for h in hucreler:
        g = df[df.hucre == h]; b = cv_boot(g, col)
        hs.append({"hucre": h, "n": int(len(g)), "fark": b["ort"], "GA": [b["alt"], b["ust"]], "se": b["se"]})
    b = cv_boot(df, col)
    bir = {"n": int(len(df)), "fark": b["ort"], "GA": [b["alt"], b["ust"]], "se": b["se"], "ay": int(df.ay.nunique()) if len(df) else 0}
    ters = [h["hucre"] for h in hs if h["n"] >= CV_AYAR["n_hucre"] and np.isfinite(h["GA"][1]) and h["GA"][1] < 0]
    arti = [h["hucre"] for h in hs if h["n"] >= CV_AYAR["n_hucre"] and np.isfinite(h["GA"][0]) and h["GA"][0] > 0]
    if bir["n"] < 2 or not np.isfinite(bir["GA"][0]):
        et = olcemedi
    elif bir["GA"][0] > 0 and not ters:
        et = gecti
    elif kotu is not None:
        et = kotu if (bir["GA"][1] < 0 and not arti) else olcemedi
    elif etki is not None and bir["GA"][1] < etki:
        et = tutmadi
    else:
        et = olcemedi
    dz = None; donemsel = False
    hh = [h for h in hs if h["n"] >= CV_AYAR["n_hucre"] and np.isfinite(h["se"]) and h["se"] > 0]
    if len(hh) >= 2:
        a = max(hh, key=lambda h: h["fark"]); c = min(hh, key=lambda h: h["fark"])
        z = (a["fark"] - c["fark"]) / math.sqrt(a["se"] ** 2 + c["se"] ** 2)
        dz = {"en_yuksek": a["hucre"], "en_dusuk": c["hucre"], "fark": a["fark"] - c["fark"], "z": z}
        donemsel = bool(z >= CV_AYAR["z_donem"])
    if donemsel and et == gecti:
        et = et + " (DÖNEMSEL)"
    return {"etiket": et, "hucre": hs, "birlesik": bir, "ters_hucre": ters, "donem_z": dz, "donemsel": donemsel}


# ================================================================ 5) AŞAMA A — KALİBRASYON (yalnız kontrol barları)
def _dagilim(sayi: pd.Series, toplam: int) -> pd.Series:
    """Gerçek olay sayılarına orantılı en büyük kalan dağıtımı (sayı yalnız SAYIM)."""
    if toplam is None:
        return sayi.astype(int)
    q = sayi / sayi.sum() * toplam; t = np.floor(q).astype(int); kalan = toplam - int(t.sum())
    if kalan > 0:
        t.iloc[np.argsort(-(q - t).to_numpy(), kind="stable")[:kalan]] += 1
    return t


def cv_kal_hedef(P: pd.DataFrame, Sana: pd.DataFrame, boyut: Dict[str, Any]) -> np.ndarray:
    """Hücre (ay x kova) başına sahte olay sayısı: gerçek ANA olay sayısı (ii) ya da dönem başına sabit toplama orantılı (i / iii);
    havuzda en az 10 eş kalacak biçimde kırpılır: k = min(hedef, max(0, m - 10))."""
    hedef = pd.Series(0, index=pd.MultiIndex.from_frame(P[["ay", "kova"]].drop_duplicates()), dtype=int)
    for h in boyut["hucre"]:
        s = Sana[Sana.hucre == h].groupby(["ay", "kova"]).size()
        t = _dagilim(s, boyut["hucre_basi"])
        for k, v in t.items():
            if k in hedef.index:
                hedef.loc[k] += int(v)
    m = P.groupby(["ay", "kova"]).size()
    k = np.minimum(hedef.reindex(m.index).fillna(0).astype(int).to_numpy(), np.maximum(0, m.to_numpy() - CV_AYAR["es_en_az"]))
    return pd.Series(k, index=m.index)


def cv_kalibre_kos(P: pd.DataFrame, Ya: Dict[str, np.ndarray], Sana: pd.DataFrame) -> Dict[str, Any]:
    KA = CV_AYAR["kal"]; rng = np.random.default_rng(KA["tohum"])
    P = P.reset_index(drop=True)
    hk = pd.factorize(P.ay.astype(str) + "|" + P.kova.astype(str))[0]; nh = hk.max() + 1
    ayk = pd.factorize(P.ay)[0]; na = ayk.max() + 1
    dk_ad = list(CV_AYAR["hucre"]); dk = np.array([dk_ad.index(h) for h in P.hucre])
    Y = {k: v[P["_i"].to_numpy()] for k, v in Ya.items()}
    taban = cv_olcu(Y)
    senaryo = {"S0": None}
    for d in KA["d"]:
        for b in KA["bicim"]:
            senaryo[f"{b}|{d:+.2f}"] = cv_carpan(d, b)
    sen_olcu = {s: (taban if f is None else cv_olcu(Y, f)) for s, f in senaryo.items()}
    olc = CV_AYAR["olcu"]
    cs = {m: np.bincount(hk, taban[m if m != "M2r" else "M2"], nh) for m in _TEMEL}
    cn = np.bincount(hk, minlength=nh).astype(float)
    srt = np.argsort(hk, kind="stable"); hk_s = hk[srt]; bas = np.searchsorted(hk_s, np.arange(nh), "left")
    off = 2 * CV_AYAR["Z_kirp"] + 10.0; W = 4 * off
    anah_t = pd.MultiIndex.from_arrays([P.ay, P.kova])
    out: Dict[str, Any] = {"boyut": {}, "senaryo": list(senaryo)}
    for bad, boy in KA["boyut"].items():
        hedef = cv_kal_hedef(P, Sana, boy)
        kh = np.zeros(nh, int)
        kod_ix = pd.Series(hk, index=anah_t).groupby(level=[0, 1]).first()
        for key, v in hedef.items():
            kh[kod_ix.loc[key]] = int(v)
        R: Dict[str, Any] = {"hedef_toplam": int(kh.sum()), "hucre_hedef": {h: int(kh[np.unique(hk[dk == i])].sum()) for i, h in enumerate(dk_ad)},
                             "sen": {}}
        for sad in senaryo:
            T = KA["S0"] if sad == "S0" else KA["S"]; SO = sen_olcu[sad]
            gec = {m: 0 for m in olc}; ort = {m: [] for m in olc}; nn = []
            for _ in range(T):
                r = rng.random(len(P)); o = np.lexsort((r, hk)); pos = np.arange(len(P)) - bas[hk[o]]
                sec = o[pos < kh[hk[o]]]
                kal = np.ones(len(P), bool); kal[sec] = False
                cnr = cn - np.bincount(hk[sec], minlength=nh)
                hs = hk[sec]; nn.append(len(sec))
                for m in olc:
                    if m == "M2r":
                        kk = np.sort(hk[kal] * W + off + taban["M2"][kal])
                        ke = hs * W + off + SO["M2"][sec]
                        lo = np.searchsorted(kk, hs * W, "left")
                        l_ = np.searchsorted(kk, ke, "left") - lo; e_ = np.searchsorted(kk, ke, "right") - lo - l_
                        dd = (l_ + 0.5 * e_) / cnr[hs] - 0.5
                    else:
                        esr = (cs[m] - np.bincount(hs, taban[m][sec], nh)) / cnr
                        dd = SO[m][sec] - esr[hs]
                    ok, mu = _kural_hizli(dd, ayk[sec], dk[sec], na)
                    gec[m] += int(ok); ort[m].append(mu)
            R["sen"][sad] = {"T": T, "n_ort": float(np.mean(nn)), "yakalama": {m: gec[m] / T for m in olc},
                             "ort_fark": {m: float(np.mean(ort[m])) for m in olc}}
            cvlog.info("kalibre %s %s: n %.0f | %s", bad, sad, np.mean(nn), " ".join(f"{m} {100 * gec[m] / T:.1f}" for m in olc))
        out["boyut"][bad] = R
    return out


def _kural_hizli(d: np.ndarray, ay: np.ndarray, dk: np.ndarray, na: int) -> Tuple[bool, float]:
    """Kalibrasyonda karar kuralı: analitik ay kümeli se (se = sqrt(sum_ay (sum(d - ort))^2) / n); birleşik alt uç > 0 ve n >= 30 hücrelerin
    hiçbirinin üst ucu < 0 değil."""
    n = len(d)
    if n < 2:
        return False, float("nan")
    mu = d.mean(); t = np.bincount(ay, d - mu, na); se = math.sqrt(float((t ** 2).sum())) / n
    if not (mu - 1.96 * se > 0):
        return False, float(mu)
    for h in np.unique(dk):
        m = dk == h; nh = int(m.sum())
        if nh < CV_AYAR["n_hucre"]:
            continue
        x = d[m]; mh = x.mean(); th = np.bincount(ay[m], x - mh, na); sh = math.sqrt(float((th ** 2).sum())) / nh
        if mh + 1.96 * sh < 0:
            return False, float(mu)
    return True, float(mu)


def cv_ilk_vurus(P: pd.DataFrame) -> Dict[str, Any]:
    out = {}
    for m in ("M0", "M1a", "M1b"):
        x = P[f"ilk_{m}"].to_numpy(int); v = x[x > 0]
        out[m] = {"n": int(len(x)), "ortanca_vurulan": float(np.median(v)) if len(v) else None,
                  "ilk1": float(np.mean((x >= 1) & (x <= 1))), "ilk3": float(np.mean((x >= 1) & (x <= 3))),
                  "ilk5": float(np.mean((x >= 1) & (x <= 5))), "ilk15": float(np.mean(x >= 1)), "hic": float(np.mean(x == 0)),
                  "once_ust_payi": float(P[m].mean())}
    return out


def cv_secim(K: Dict[str, Any]) -> Dict[str, Any]:
    """SEÇİM KURALI (ön kayıt): S0 yanlış alarmı (herhangi bir boyutta) %5'i aşan elenir; kalan (M0b hariç) ölçüler içinde (ii) boyutunda
    'DUZGUN +0,05' yakalaması en yüksek olan; en yükseğe 3 puandan yakın olanlar arasında öncelik sırası M2r, M2, M3, M1b, M1a, M0.
    İkinci ölçü: (ii) 'GEC +0,05' yakalaması en yüksek (aynı yakınlık / öncelik). ANLAMLI ETKİ: (ii) 'DUZGUN +0,05' ortalama fark."""
    A = CV_AYAR; sb = A["kal"]["secim_boyut"]; B = K["boyut"]
    fa = {m: max(B[b]["sen"]["S0"]["yakalama"][m] for b in B) for m in A["olcu"]}
    elenen = [m for m in A["secim_sira"] if fa[m] > A["fa_esik"]]
    kalan = [m for m in A["secim_sira"] if m not in elenen]

    def sec(anahtar: str) -> Tuple[Optional[str], Dict[str, float]]:
        y = {m: B[sb]["sen"][anahtar]["yakalama"][m] for m in kalan}
        if not y:
            return None, y
        en = max(y.values()); yakin = [m for m in A["secim_sira"] if m in y and y[m] >= en - A["secim_yakin"] - 1e-12]
        return yakin[0], y
    k1 = f"DUZGUN|{A['kal']['secim_d']:+.2f}"; k2 = f"GEC|{A['kal']['secim_d']:+.2f}"
    s1, y1 = sec(k1); s2, y2 = sec(k2)
    etki = {m: B[sb]["sen"][k1]["ort_fark"][m] for m in A["olcu"]}
    return {"yanlis_alarm_en_yuksek": fa, "elenen": elenen, "kalan": kalan, "yakalama_duzgun5": y1, "yakalama_gec5": y2,
            "secilen": s1, "ikinci": s2, "anlamli_etki": etki}


# ================================================================ 6) AŞAMA B — SIRADAN BARLAR
def cv_siradan(V: Dict[str, pd.DataFrame], aylar: List[str]) -> pd.DataFrame:
    """Aynı evren, aynı takvim ayı, yalnız likidite / fiyat süzgeci (20 gün ort. işlem değeri >= 500 bin USD, C >= 1; bt_ileri ile aynı); ölçü için
    t + 15 <= son bar ve sg hesaplanabilir. Her ay en çok 3.000 rastgele bar (tohum sabit). Kapı / bant / kalıp şartı YOK."""
    import BOLLINGER_TOPARLANMA as B
    Lq = B.BT_AYAR["likidite"]; ays = set(aylar); U = CV_AYAR["ufuk"]
    sem_l: List[str] = []; idx_l: List[np.ndarray] = []; ay_l: List[np.ndarray] = []; sg_c: Dict[str, np.ndarray] = {}
    for sem in sorted(V):
        d = V[sem]; n = len(d)
        if n < CV_AYAR["sg_geri"] + U + 2:
            continue
        C = d.Close.to_numpy(float); deg = pd.Series(d["Deger"].to_numpy(float)).rolling(Lq["geri"]).mean().to_numpy()
        sg = cv_sg_dizi(C); idx = np.arange(n); ay = d.index.to_period("M").astype(str).to_numpy()
        with np.errstate(invalid="ignore"):
            ok = (np.isfinite(deg) & (deg >= Lq["gunluk"]) & (C >= Lq["fiyat_en_az"]) & (idx <= n - 1 - U) & np.isfinite(sg)
                  & (sg > CV_AYAR["sg_en_kucuk"]) & np.isin(ay, list(ays)))
        if ok.any():
            sem_l.append(sem); idx_l.append(idx[ok]); ay_l.append(ay[ok])
    sem_a = np.repeat(np.array(sem_l, dtype=object), [len(x) for x in idx_l]); idx_a = np.concatenate(idx_l); ay_a = np.concatenate(ay_l)
    rng = np.random.default_rng(CV_AYAR["siradan_tohum"]); r = rng.random(len(idx_a))
    T = pd.DataFrame({"sembol": sem_a, "t": idx_a, "ay": ay_a, "r": r})
    aday = T.groupby("ay").size()
    T = T.sort_values(["ay", "r"]).groupby("ay").head(CV_AYAR["siradan_ay_en_cok"]).drop(columns="r").reset_index(drop=True)
    cvlog.info("sıradan bar: aday %d, seçilen %d (%d ay)", len(idx_a), len(T), T.ay.nunique())
    T.attrs["aday_ay"] = aday.to_dict()
    return T


def cv_bar_olc(V: Dict[str, pd.DataFrame], X: pd.DataFrame, tcol: str = "t") -> pd.DataFrame:
    X = X.reset_index(drop=True); P = len(X); U = CV_AYAR["ufuk"]
    Ya = {"E": np.full(P, np.nan), "sg": np.full(P, np.nan), "H": np.full((P, U), np.nan), "L": np.full((P, U), np.nan), "C": np.full((P, U), np.nan)}
    for sem, ix in X.groupby("sembol").groups.items():
        ii = X.index.get_indexer(ix); Y = cv_yol(V[sem], X.loc[ix, tcol].to_numpy(int))
        for k in Ya:
            Ya[k][ii] = Y[k]
    ok = np.isfinite(Ya["sg"]) & (Ya["sg"] > CV_AYAR["sg_en_kucuk"])
    M = cv_olcu(Ya)
    return X.assign(E=Ya["E"], sg=Ya["sg"], sg_ok=ok, **{k: v for k, v in M.items()})


# ================================================================ 7) SAY
def cv_say() -> Dict[str, Any]:
    t0 = time.time(); V = cv_veri()
    K = cv_kontrol_ham(); tk = cv_tutarlilik_kontrol(V, K)
    if tk["tarih_esit_degil"] or tk["E_esit_degil"]:
        raise CVHata(f"kontrol barları veriyle tutarsız: {tk}")
    Ko, Ya = cv_kontrol_olc(V, K)
    Ko["_i"] = np.arange(len(Ko))
    _pkl_yaz(os.path.join(CV_YOL["ham"], "cv_kontrol.pkl"), {"K": Ko, "Y": Ya})
    S = cv_olay_liste()
    hata_t = 0; sgv = np.full(len(S), np.nan)
    for sem, ix in S.groupby("sembol").groups.items():
        d = V[sem]; t = S.loc[ix, "t"].to_numpy(int); ii = S.index.get_indexer(ix)
        if (t + CV_AYAR["ufuk"] > len(d) - 1).any():
            raise CVHata(f"{sem}: olayın 15 mumluk yolu seriyi aşıyor")
        hata_t += int((d.index[t] != pd.DatetimeIndex(S.loc[ix, "t_tarih"])).sum())
        sgv[ii] = cv_sg_dizi(d.Close.to_numpy(float))[t]                     # yalnız <= t verisi; sonuç hesaplanmaz
    if hata_t:
        raise CVHata(f"olay t_tarih veriyle tutarsız: {hata_t}")
    S = cv_dd_kova(V, S).assign(sg=sgv, sg_ok=np.isfinite(sgv) & (sgv > CV_AYAR["sg_en_kucuk"]))
    J: Dict[str, Any] = {"surum": CV_SURUM, "kontrol_tutarlilik": tk, "olay": [], "havuz": [], "M0_sinif5_esit": True}
    for tn, N in CV_AYAR["tanimlar"]:
        Kp = cv_havuz(Ko, N, tn); kc = Kp.groupby(["ay", "kova"]).size()
        Kall = Ko[(Ko.N == N) & ((Ko.DOk <= CV_AYAR["dok_esik"]) if tn == "BT-2D" else True)]
        for h in CV_AYAR["hucre"]:
            x = S[(S.tanim == tn) & (S.N == N) & (S.hucre == h)]; xs = x[x.sg_ok]
            es = np.array([int(kc.get((a, k), 0)) for a, k in zip(xs.ay, xs.kova)])
            J["olay"].append({"tanim": tn, "N": N, "hucre": h, "olay": int(len(x)), "sg_yok": int((~x.sg_ok).sum()),
                              "esli": int((es >= CV_AYAR["es_en_az"]).sum()), "essiz": int((es < CV_AYAR["es_en_az"]).sum()),
                              "es_ortanca": float(np.median(es)) if len(es) else None})
            kh = Kall[Kall.hucre == h]
            J["havuz"].append({"tanim": tn, "N": N, "hucre": h, "kontrol_bar": int(len(kh)), "sg_yok": int((~kh.sg_ok).sum()),
                               "sg_ortanca": float(kh.sg[kh.sg_ok].median()) if kh.sg_ok.any() else None})
    J["kontrol_kaynak"] = {f"N={a}|{b}": int(v) for (a, b), v in Ko.groupby(["N", "kaynak"]).size().items()}
    J["sure_sn"] = round(time.time() - t0, 1); J["kod_sha"] = cv_sha(CV_YOL["kod"]); J["git"] = cv_git(); J["zaman"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _pkl_yaz(os.path.join(CV_YOL["ham"], "cv_olay_liste.pkl"), S)
    _jyaz(CV_YOL["sayim"], J)
    return J


def _kontrol_yukle() -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    yol = os.path.join(CV_YOL["ham"], "cv_kontrol.pkl")
    if not os.path.exists(yol):
        raise CVHata("cv_kontrol.pkl yok (önce `say`)")
    X = pd.read_pickle(yol)
    return X["K"], X["Y"]


# ================================================================ 8) KALİBRE
def cv_kalibre() -> Dict[str, Any]:
    if os.path.exists(CV_YOL["kal_json"]):
        raise CVHata("cetvel_kalibrasyon.json zaten var (ikinci koşu DURUR)")
    import IZ_KARNE
    kapi = IZ_KARNE.ik_kontrol_kapisi(CV_YOL["onkayit"])
    t0 = time.time(); Ko, Ya = _kontrol_yukle()
    S = pd.read_pickle(os.path.join(CV_YOL["ham"], "cv_olay_liste.pkl"))
    if any(c in S.columns for c in ("E", "R15", "M0", "M2", "sinif5")):
        raise CVHata("olay listesinde sonuç sütunu var (kalibrasyonda olmamalı)")
    tn, N = CV_AYAR["ana"]; P = cv_havuz(Ko, N, tn)
    Sana = S[(S.tanim == tn) & (S.N == N)]                                     # yalnız SAYIM (ay, kova, hücre)
    J: Dict[str, Any] = {"surum": CV_SURUM, "kapi": {"gecti": kapi["gecti"], "n": kapi["n"]}, "onkayit_sha": cv_sha(CV_YOL["onkayit"]),
                         "kod_sha": cv_sha(CV_YOL["kod"]), "git": cv_git(), "havuz_n": int(len(P)),
                         "havuz_hucre": P.groupby("hucre").size().to_dict(), "ilk_vurus": cv_ilk_vurus(P)}
    J["kal"] = cv_kalibre_kos(P, Ya, Sana)
    J["secim"] = cv_secim(J["kal"])
    J["sure_sn"] = round(time.time() - t0, 1); J["zaman"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _jyaz(CV_YOL["kal_json"], J)
    cv_kal_md(J)
    return J


_OAD = {"M0": "M0 (±%5 önce)", "M0b": "M0b (±%10 önce)", "M1a": "M1a (±2 sg önce)", "M1b": "M1b (±3 sg önce)", "M2": "M2 (Z15)",
        "M2r": "M2r (hücre içi sıra)", "M3": "M3 (net elverişli hareket)"}


def _yz(x: Any) -> str:
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"%{100 * x:.1f}".replace(".", ",")


def _sy(x: Any, k: int = 3) -> str:
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{k}f}".replace(".", ",")


def cv_kal_md(J: Dict[str, Any]) -> str:
    A = CV_AYAR; K = J["kal"]; Sx = J["secim"]
    L = ["# CETVEL KALİBRASYONU (Aşama A; yalnız kontrol barları, gerçek olay sonucu okunmadı)", "",
         f"Havuz: ANA tanımın (BT-2D N = 3, DOk <= 0,50) kontrol barları 2016-2026, sg hesaplanabilen {J['havuz_n']} bar "
         f"({', '.join(f'{k} {v}' for k, v in J['havuz_hucre'].items())}). Kod sha {J['kod_sha'][:12]}; ön kayıt sha {J['onkayit_sha'][:12]}; "
         f"kontrol kapısı açık ({J['kapi']['n']} madde). Aralık: analitik ay kümeli se (hız için; ön kayıtta yazılı). Tohum {A['kal']['tohum']}.", ""]
    for bad, R in K["boyut"].items():
        L += [f"## Boyut ({bad}): hedef sahte olay {R['hedef_toplam']} ({', '.join(f'{h} {v}' for h, v in R['hucre_hedef'].items() if v)})", "",
              "Yakalama oranı (karar kuralı 'geçti' payı; S0 = yanlış alarm):", "",
              "| ölçü | " + " | ".join(x.replace("|", " ") for x in K["senaryo"]) + " |", "|---|" + "---|" * len(K["senaryo"])]
        for m in A["olcu"]:
            L.append(f"| {_OAD[m]} | " + " | ".join(_yz(R["sen"][s]["yakalama"][m]) for s in K["senaryo"]) + " |")
        L += ["", "Ortalama fark (ölçü biriminde; gösterge ölçülerinde pay farkı, M2 / M3 sg birimi, M2r sıra − 0,50):", "",
              "| ölçü | " + " | ".join(x.replace("|", " ") for x in K["senaryo"]) + " |", "|---|" + "---|" * len(K["senaryo"])]
        for m in A["olcu"]:
            L.append(f"| {_OAD[m]} | " + " | ".join(_sy(R["sen"][s]["ort_fark"][m]) for s in K["senaryo"]) + " |")
        L.append(f"\nOrtalama gerçekleşen sahte olay: " + ", ".join(f"{s} {R['sen'][s]['n_ort']:.0f}" for s in K["senaryo"][:1]) + "\n")
    L += ["## İlk vuruş mumu (benzetimsiz; havuzun bütün barları)", "", "| çizgi | ortanca vuruş mumu (vurulanlarda) | ilk 1 mumda | ilk 3 | ilk 5 | 15 mumda | hiç vurulmayan | 'önce üst' payı |",
          "|---|---|---|---|---|---|---|---|"]
    for m, v in J["ilk_vurus"].items():
        L.append(f"| {_OAD[m]} | {v['ortanca_vurulan']} | {_yz(v['ilk1'])} | {_yz(v['ilk3'])} | {_yz(v['ilk5'])} | {_yz(v['ilk15'])} | {_yz(v['hic'])} | {_yz(v['once_ust_payi'])} |")
    L += ["", "## Seçim kuralının mekanik uygulaması", "",
          f"1. Yanlış alarm (S0, üç boyutun en yükseği): " + ", ".join(f"{m} {_yz(v)}" for m, v in Sx["yanlis_alarm_en_yuksek"].items())
          + f". %5'i aşan (elenen): {Sx['elenen'] or 'yok'}.",
          f"2. Kalan (M0b seçime girmez): {Sx['kalan']}; (ii) boyutunda 'DÜZGÜN +%5' yakalama: " + ", ".join(f"{m} {_yz(v)}" for m, v in Sx["yakalama_duzgun5"].items()) + ".",
          f"3. En yükseğe 3 puandan yakın olanlar içinde öncelik sırası {A['secim_sira']} -> **SEÇİLEN ÖLÇÜ: {Sx['secilen']}**.",
          f"4. İkinci ölçü ((ii) 'GEÇ +%5' en yüksek, aynı yakınlık / öncelik): " + ", ".join(f"{m} {_yz(v)}" for m, v in Sx["yakalama_gec5"].items())
          + f" -> **{Sx['ikinci']}**.", "",
          "## ANLAMLI ETKİ (her ölçü; (ii) boyutunda d = +%5 DÜZGÜN gömülünce ortalama fark; TUTMADI / ÖLÇÜLEMEDİ ayrımında kullanılır)", "",
          "| ölçü | anlamlı etki |", "|---|---|"]
    for m, v in Sx["anlamli_etki"].items():
        L.append(f"| {_OAD[m]} | {_sy(v)} |")
    metin = "\n".join(L) + "\n"
    _myaz(CV_YOL["kal_md"], metin)
    return metin


# ================================================================ 9) ÖLÇ (Aşama B)
def cv_olc(sahte: bool = False) -> Dict[str, Any]:
    import IZ_KARNE
    kapi = IZ_KARNE.ik_kontrol_kapisi(CV_YOL["onkayit"])
    jyol = os.path.join(CV_YOL["sahte"], "cetvel_olcum.json") if sahte else CV_YOL["olc_json"]
    ham = os.path.join(CV_YOL["sahte"], "ham") if sahte else CV_YOL["ham"]
    if not sahte and os.path.exists(CV_YOL["olc_json"]):
        raise CVHata("cetvel_olcum.json zaten var (ikinci koşu DURUR)")
    if os.path.exists(CV_YOL["kal_json"]):
        KJ = json.load(open(CV_YOL["kal_json"], encoding="utf-8")); sec = KJ["secim"]
    elif sahte:
        sec = {"secilen": "M2", "ikinci": "M3", "anlamli_etki": {m: 0.1 for m in CV_AYAR["olcu"]}, "_sahte_yer_tutucu": True}
    else:
        raise CVHata("kalibrasyon yok: önce `kalibre`")
    if not sahte and not sec.get("secilen"):
        raise CVHata("kalibrasyonda seçilen ölçü yok (bütün ölçüler elendi): DUR")
    t0 = time.time(); V = cv_veri(); Ko, _ = _kontrol_yukle()
    S0 = pd.read_pickle(os.path.join(CV_YOL["ham"], "cv_olay_liste.pkl"))
    S = cv_bar_olc(V, S0[S0.sg_ok].drop(columns=["sg", "sg_ok"]))                # SONUÇ burada hesaplanır (Aşama B)
    tn0, N0 = CV_AYAR["ana"]
    Kb = cv_havuz(Ko, N0, tn0).copy()                                         # BAĞLAM barları = ANA kontrol havuzu
    T = cv_siradan(V, sorted(set(Kb.ay) | set(S.ay)))
    T = cv_bar_olc(V, T); T = T[T.sg_ok].reset_index(drop=True)
    oz_kaynak = None
    if sahte:                                                                 # sonuç sütunları karıştırılır (olay + kontrol; bağlam + sıradan)
        rng = np.random.default_rng(CV_AYAR["sahte_tohum"]); cols = _TEMEL + ["R15", "A3", "B3"]
        oz_kaynak = S.copy()
        for tn, N in CV_AYAR["tanimlar"]:
            mS = ((S.tanim == tn) & (S.N == N)).to_numpy(); Kp = cv_havuz(Ko, N, tn)
            Y = pd.concat([S.loc[mS, cols], Kp[cols]], ignore_index=True).iloc[rng.permutation(mS.sum() + len(Kp))].to_numpy()
            S.loc[mS, cols] = Y[:mS.sum()]
        Y = pd.concat([Kb[cols], T[cols]], ignore_index=True).iloc[rng.permutation(len(Kb) + len(T))].to_numpy()
        Kb[cols] = Y[:len(Kb)]; T[cols] = Y[len(Kb):]
    J: Dict[str, Any] = {"surum": CV_SURUM, "sahte": sahte, "kapi": {"gecti": kapi["gecti"], "n": kapi["n"]}, "secim": sec,
                         "onkayit_sha": cv_sha(CV_YOL["onkayit"]), "kod_sha": cv_sha(CV_YOL["kod"]), "git": cv_git(), "B1": {}, "B2": {}}
    hucreler = list(CV_AYAR["hucre"]); etki = sec["anlamli_etki"]; secilen = sec["secilen"]
    Ms = []
    for tn, N in CV_AYAR["tanimlar"]:
        X = S[(S.tanim == tn) & (S.N == N)]; Kp = cv_havuz(Ko, N, tn)
        M = cv_esle(X, Kp, ["ay", "kova"]); g = M[M.es_n >= CV_AYAR["es_en_az"]].copy()
        r: Dict[str, Any] = {"olay": int(len(S0[(S0.tanim == tn) & (S0.N == N)])), "sg_yok": int((~S0[(S0.tanim == tn) & (S0.N == N)].sg_ok).sum()),
                             "essiz": int(len(M) - len(g)), "esli": int(len(g)), "olcu": {}}
        for m in CV_AYAR["olcu"]:
            r["olcu"][m] = cv_karar(g, f"d_{m}", etki.get(m), hucreler)
        r["R15"] = {"olay_ort": float(g.R15.mean()), "olay_ortanca": float(g.R15.median()), "es_ort": float(g.es_R15.mean()),
                    "hucre": {h: {"olay_ort": float(g[g.hucre == h].R15.mean()), "olay_ortanca": float(g[g.hucre == h].R15.median()),
                                  "es_ort": float(g[g.hucre == h].es_R15.mean())} for h in hucreler if (g.hucre == h).any()}}
        r["plasebo"] = cv_plasebo(g, Kp, secilen, r["olcu"][secilen]["birlesik"]["fark"])
        J["B1"][f"{tn}|N={N}"] = r; Ms.append(g.assign(tanim=tn, N=N))
    a = f"{tn0}|N={N0}"; J["karar_ana"] = J["B1"][a]["olcu"][secilen]["etiket"]
    # B2: bağlam - sıradan (aynı ay); soba olayı - sıradan (aynı ay)
    Kb2 = cv_esle(Kb.assign(t=Kb.u), T.rename(columns={"t": "u"}), ["ay"])
    Kb2 = Kb2[Kb2.es_n >= CV_AYAR["es_en_az"]]
    Sa = S[(S.tanim == tn0) & (S.N == N0)]
    Sa2 = cv_esle(Sa, T.rename(columns={"t": "u"}), ["ay"]); Sa2 = Sa2[Sa2.es_n >= CV_AYAR["es_en_az"]]
    for ad, D in (("baglam_eksi_siradan", Kb2), ("soba_eksi_siradan", Sa2)):
        J["B2"][ad] = {"n": int(len(D)), "olcu": {}}
        for m in dict.fromkeys([secilen, sec.get("ikinci"), "M0"]):
            if m is None:
                continue
            J["B2"][ad]["olcu"][m] = cv_karar(D, f"d_{m}", None, hucreler, gecti="BAĞLAM: sıradan bardan iyi", kotu="BAĞLAM: sıradan bardan kötü",
                                              olcemedi="BAĞLAM: ayrışmıyor")
        J["B2"][ad]["R15"] = {"ort": float(D.R15.mean()), "ortanca": float(D.R15.median()), "siradan_ort": float(D.es_R15.mean())}
    J["B2"]["siradan"] = {"bar": int(len(T)), "ay": int(T.ay.nunique()), "aday_ay_ortanca": float(np.median(list(T.attrs.get("aday_ay", {0: 0}).values())))
                          if T.attrs.get("aday_ay") else None}
    sat = pd.concat(Ms, ignore_index=True)
    _pkl_yaz(os.path.join(ham, "cv_satir.pkl"), sat)
    _pkl_yaz(os.path.join(ham, "cv_baglam.pkl"), {"baglam": Kb2, "soba": Sa2, "siradan": T})
    J["satir_sha"] = cv_sha(os.path.join(ham, "cv_satir.pkl"))
    try:
        J["oz"] = cv_oz(oz_kaynak if sahte else sat, Ko, secilen, sat)
    except Exception as ex:                                                   # öz denetim hatası rapora yazılır
        cvlog.error("öz denetim hatası: %s", ex)
        J["oz"] = {"hata": f"{type(ex).__name__}: {ex}"}
    J["sure_sn"] = round(time.time() - t0, 1); J["zaman"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _jyaz(jyol, J)
    cv_rapor(J, os.path.join(CV_YOL["sahte"], "CETVEL_RAPOR.md") if sahte else CV_YOL["rapor"])
    return J


def cv_plasebo(g: pd.DataFrame, Kp: pd.DataFrame, m: str, gercek: float) -> Dict[str, Any]:
    """Her olay yerine kendi eş hücresinden (ay x kova) rastgele kontrol barı; 200 sahte setin farkı. Kontrolün değeri: v - hücre ortalaması
    (bts_plasebo ile aynı; kendisi dahil); M2r'de kendisi dışındaki hücre kontrolleri içinde sırası - 0,50."""
    rng = np.random.default_rng(CV_AYAR["plasebo_tohum"]); P = CV_AYAR["plasebo"]; top = np.zeros(P); n = 0
    Kg = {}
    for k, x in Kp.groupby(["ay", "kova"]):
        if m == "M2r":
            z = x.M2.to_numpy(float); zs = np.sort(z)
            l_ = np.searchsorted(zs, z, "left"); e_ = np.searchsorted(zs, z, "right") - l_ - 1
            Kg[k] = (l_ + 0.5 * e_) / (len(z) - 1) - 0.5 if len(z) > 1 else np.zeros(1)
        else:
            v = x[m].to_numpy(float); Kg[k] = v - v.mean()
    for k, x in g.groupby(["ay", "kova"]):
        kk = Kg[k]; sec = kk[rng.integers(0, len(kk), size=(P, len(x)))]
        top += sec.sum(1); n += len(x)
    pl = top / max(n, 1)
    return {"ort": float(pl.mean()), "sd": float(pl.std(ddof=1)), "p5": float(np.percentile(pl, 5)), "p95": float(np.percentile(pl, 95)),
            "gercek_sira": float((np.sum(pl < gercek) + 0.5 * np.sum(pl == gercek)) / P)}


# ================================================================ 10) ÖZ DENETİM (ayrı kod; ham kopyadan, yükleyicisiz)
def _el_seri(raw: Dict[str, pd.DataFrame], s: str) -> pd.DataFrame:
    d = raw[s][["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
    d.index = pd.DatetimeIndex(d.index)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    d = d[d.index <= pd.Timestamp(CV_AYAR["kesik"])]
    tut = []
    for o, h, l, c, v in d.itertuples(index=False):
        tut.append(all(math.isfinite(x) for x in (o, h, l, c, v)) and h > l and v > 0 and l > 0 and o > 0 and c > 0)
    d = d[np.array(tut, bool)].copy(); d["Open"] = d.Open.clip(d.Low, d.High)
    return d


def _el_olc(d: pd.DataFrame, t: int) -> Dict[str, float]:
    C = list(d.Close); H = list(d.High); L = list(d.Low); O = list(d.Open)
    r = [math.log(C[j] / C[j - 1]) for j in range(t - 59, t + 1)]
    mu = sum(r) / 60; sg = math.sqrt(sum((x - mu) ** 2 for x in r) / 60)
    E = O[t + 1]; out = {"E": E, "sg": sg}
    for ad, (tip, k) in CV_AYAR["cizgi"].items():
        h = k if tip == "sabit" else k * sg; g = 0.0
        for j in range(t + 1, t + 16):
            up = H[j] >= (1 + h) * E; dn = L[j] <= (1 - h) * E
            if up and not dn:
                g = 1.0; break
            if up or dn:
                break
        out[ad] = g
    z = math.log(C[t + 15] / E) / (sg * math.sqrt(15)); out["M2"] = max(-4.0, min(4.0, z))
    a = (max(H[t + 1:t + 16]) / E - 1) / sg; b = (1 - min(L[t + 1:t + 16]) / E) / sg; out["M3"] = max(-8.0, min(8.0, a - b))
    out["R15"] = C[t + 15] / E - 1
    return out


def cv_oz(sat_dogru: pd.DataFrame, Ko: pd.DataFrame, secilen: str, sat: pd.DataFrame) -> Dict[str, Any]:
    raw = pd.read_pickle(CV_YOL["tam"]); raw = raw["veri"] if isinstance(raw, dict) and "veri" in raw else raw
    rng = np.random.default_rng(CV_AYAR["boot_tohum"] + 31)
    X = sat_dogru[(sat_dogru.tanim == CV_AYAR["ana"][0]) & (sat_dogru.N == CV_AYAR["ana"][1])] if "tanim" in sat_dogru.columns else sat_dogru
    X = X.reset_index(drop=True); out: Dict[str, Any] = {"olay": [], "hucre": []}
    for i in rng.choice(len(X), min(5, len(X)), replace=False):
        o = X.iloc[int(i)]; d = _el_seri(raw, o.sembol); t = int(o.t)
        el = _el_olc(d, t)
        el_kes = _el_olc(d.iloc[:t + 16], t)["sg"]                              # sg yalnız <= t: yolu kesik seride aynı
        sg_t = cv_sg_dizi(d.Close.to_numpy(float)[:t + 1])[t]
        ok = {k: bool(abs(el[k] - float(o[k])) <= 1e-9 * max(1.0, abs(el[k]))) for k in ("E", "sg", "M0", "M0b", "M1a", "M1b", "M2", "M3", "R15")}
        ok["tarih"] = bool(d.index[t] == pd.Timestamp(o.t_tarih)); ok["sg_kesik"] = bool(abs(sg_t - el["sg"]) < 1e-12 and abs(el_kes - el["sg"]) < 1e-12)
        kp = cv_havuz(Ko, int(o.N), o.tanim); kp = kp[(kp.ay == o.ay) & (kp.kova == o.kova)]
        z = kp.M2.to_numpy(float); rr = (sum(1 for x in z if x < o.M2) + 0.5 * sum(1 for x in z if x == o.M2)) / len(z) if len(z) else float("nan")
        ok["M2r"] = bool(abs(rr - float(o.sira)) < 1e-12) if "sira" in o else None
        out["olay"].append({"t_tarih": str(pd.Timestamp(o.t_tarih).date()), "esit": ok, "tum": all(v for v in ok.values() if v is not None)})
    for h in ("2023-24", "2025-26"):
        a = sat[(sat.tanim == CV_AYAR["ana"][0]) & (sat.N == CV_AYAR["ana"][1]) & (sat.hucre == h)]
        kp = cv_havuz(Ko, CV_AYAR["ana"][1], CV_AYAR["ana"][0])
        if secilen == "M2r":
            vals = []
            for _, o in a.iterrows():
                z = kp[(kp.ay == o.ay) & (kp.kova == o.kova)].M2.to_numpy(float)
                vals.append(((z < o.M2).sum() + 0.5 * (z == o.M2).sum()) / len(z) - 0.5)
            f = float(np.mean(vals)) if vals else float("nan")
        else:
            es = kp.groupby(["ay", "kova"])[secilen].mean().rename("es_y"); b = a.join(es, on=["ay", "kova"])
            f = float((b[secilen] - b.es_y).mean())
        out["hucre"].append({"hucre": h, "n": int(len(a)), "fark_yeniden": f, "fark_satir": float(a[f"d_{secilen}"].mean()) if len(a) else None,
                             "esit": bool(len(a) and abs(f - a[f"d_{secilen}"].mean()) < 1e-9)})
    out["tum_olay_esit"] = all(x["tum"] for x in out["olay"]); out["tum_hucre_esit"] = all(x["esit"] for x in out["hucre"])
    return out


# ================================================================ 11) RAPOR (json'dan)
def cv_rapor(J: Dict[str, Any], ryol: str) -> str:
    sec = J["secim"]; s = sec["secilen"]; s2 = sec.get("ikinci"); tn0, N0 = CV_AYAR["ana"]
    L = [f"# CETVEL DUYARLILIĞI — SONUÇ (Aşama B){' — SAHTE (karıştırılmış sonuç; kod yolu denemesi)' if J['sahte'] else ''}", "",
         f"Seçilen ölçü (kalibrasyondan): **{_OAD.get(s, s)}**; ikinci ölçü {_OAD.get(s2, s2)}; ANLAMLI ETKİ {_sy(sec['anlamli_etki'].get(s))}. "
         f"Kod sha {J['kod_sha'][:12]}; ön kayıt sha {J['onkayit_sha'][:12]}; koşu {J['zaman']}.", "",
         f"## B1 — soba ANA (BT-2D N = 3): **{J['karar_ana']}**", ""]
    for k, r in J["B1"].items():
        L += [f"### {k} (olay {r['olay']}, sg yok {r['sg_yok']}, eşli {r['esli']}, eşsiz {r['essiz']})", "",
              "| ölçü | " + " | ".join(CV_AYAR["hucre"]) + " | BİRLEŞİK | karar |", "|---|" + "---|" * (len(CV_AYAR["hucre"]) + 2)]
        for m in CV_AYAR["olcu"]:
            o = r["olcu"][m]
            hc = " | ".join(f"n {h['n']}: {_sy(h['fark'])} [{_sy(h['GA'][0])}; {_sy(h['GA'][1])}]" for h in o["hucre"])
            b = o["birlesik"]
            L.append(f"| {_OAD[m]}{' (SEÇİLEN)' if m == s else ''} | {hc} | n {b['n']}: {_sy(b['fark'])} [{_sy(b['GA'][0])}; {_sy(b['GA'][1])}] | {o['etiket']} |")
        p = r["plasebo"]; R = r["R15"]
        L += ["", f"Plasebo (seçilen ölçü, 200 set): ort {_sy(p['ort'])}, %95 {_sy(p['p95'])}, gerçek sıra {_yz(p['gercek_sira'])}. "
              f"Ham R15: olay ort {_yz(R['olay_ort'])}, ortanca {_yz(R['olay_ortanca'])}; eş ort {_yz(R['es_ort'])}.", ""]
    L += ["## B2 — bağlam (ANA kontrol havuzu) ve soba olayı, aynı ayın sıradan barlarına karşı", "",
          f"Sıradan bar: {J['B2']['siradan']['bar']} ({J['B2']['siradan']['ay']} ay).", ""]
    for ad in ("baglam_eksi_siradan", "soba_eksi_siradan"):
        x = J["B2"][ad]
        L += [f"### {ad} (n {x['n']})", "", "| ölçü | " + " | ".join(CV_AYAR["hucre"]) + " | BİRLEŞİK | etiket |", "|---|" + "---|" * (len(CV_AYAR["hucre"]) + 2)]
        for m, o in x["olcu"].items():
            hc = " | ".join(f"n {h['n']}: {_sy(h['fark'])} [{_sy(h['GA'][0])}; {_sy(h['GA'][1])}]" for h in o["hucre"])
            b = o["birlesik"]
            L.append(f"| {_OAD[m]} | {hc} | n {b['n']}: {_sy(b['fark'])} [{_sy(b['GA'][0])}; {_sy(b['GA'][1])}] | {o['etiket']} |")
        L += ["", f"Ham R15: ort {_yz(x['R15']['ort'])}, ortanca {_yz(x['R15']['ortanca'])}; sıradan ort {_yz(x['R15']['siradan_ort'])}.", ""]
    Z = J.get("oz", {})
    L += ["## Öz denetim", ""]
    if "hata" in Z:
        L.append(f"HATA: {Z['hata']}")
    else:
        L += [f"- 5 ANA olayın bütün ölçüleri ham kopyadan ayrı kodla (+ sg kesik seride): {'hepsi eşit' if Z['tum_olay_esit'] else 'EŞİT DEĞİL'}.",
              "- Seçilen ölçünün iki hücresi satır dosyasından bağımsız kodla: " + "; ".join(f"{h['hucre']} n {h['n']} {_sy(h['fark_yeniden'])} ({'eşit' if h['esit'] else 'EŞİT DEĞİL'})" for h in Z["hucre"])]
    L += ["", "## KONTROL LİSTESİ", "", "CETVEL_ON_KAYIT.md tablosu; kapı `kalibre` ve `olc` başında açıldı.", "", "## HATA", "", "(koşu sonrası notlar aşağıya eklenir)", ""]
    metin = "\n".join(L) + "\n"
    os.makedirs(os.path.dirname(ryol), exist_ok=True)
    _myaz(ryol, metin)
    return metin


def _cakisma_kontrol_cv(_once=_CK_ONCE_CV, _dosya="cetvel_duyarlilik.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_cv()


def _cv_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="cetvel_duyarlilik")
    ap.add_argument("komut", choices=["say", "kalibre", "olc_sahte", "olc"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "say":
            J = cv_say(); print(json.dumps({k: J[k] for k in ("kontrol_tutarlilik", "olay", "havuz", "kontrol_kaynak")}, ensure_ascii=False, indent=1, default=_json_def))
        elif a.komut == "kalibre":
            J = cv_kalibre(); print(json.dumps({"secim": J["secim"], "ilk_vurus": J["ilk_vurus"]}, ensure_ascii=False, indent=1, default=_json_def))
        elif a.komut == "olc_sahte":
            J = cv_olc(sahte=True)
            print("SAHTE koşu bitti (sonuç basılmaz). B1 anahtarları:", sorted(J["B1"]), "| B2:", sorted(J["B2"]),
                  "| öz denetim:", {k: v for k, v in J.get("oz", {}).items() if k.startswith("tum") or k == "hata"})
        elif a.komut == "olc":
            J = cv_olc(sahte=False)
            print(json.dumps({"karar_ana": J["karar_ana"], "oz": {k: v for k, v in J["oz"].items() if k.startswith("tum")}}, ensure_ascii=False, indent=1))
    except (CVHata, RuntimeError, AssertionError) as ex:
        cvlog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_cv_ana())
