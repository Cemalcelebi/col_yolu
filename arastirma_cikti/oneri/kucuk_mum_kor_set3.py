# -*- coding: utf-8 -*-
"""
kucuk_mum_kor_set3.py - KÜÇÜK MUM KUTUSU: KÖR ONAY SETİ 3 (dedektör YK6 ADAYI) - 6 Aralık 2026 gece

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_IS_TANIMI_2026-12-06.md (9cea87a)
Ön kayıt + kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_KONTROL.md (`kos` başında IZ_KARNE.ik_kontrol_kapisi).

YK6 = YK5 (set 2 §2 aynen) + KD (GERI_ALMA <= 0,50) + KB (KARSITLIK <= 0,75) + KC (ONCE8_S >= -2,00) + KV (son 104 takvim haftasında
geçerli bar payı >= 0,90). Düşürme kuralı: kör set 1'in ✓ S sayfalarından (2, 13, 16, 19) birini kendi t haftasında eleyen kapı YK6'ya
girmez (insample.json 'kapilar_aktif'; kos / kesme / pdf onu okur).
Mevcut modüller DEĞİŞMEZ, yalnız içe aktarılır: kucuk_mum_kor_set2 (YK5 döngü / vektör), kucuk_mum_yuruyen (haftalama, YK4),
kucuk_mum_kor_set (havuz, dışlama, Yahoo adı, sayfa çizimi, metin taraması), kucuk_mum_kor_betim (kb_olcu), kucuk_mum_kesme_denetim.

Komutlar (KM_SCR=<scratchpad>/oneri_kor3 zorunlu; yeni dosyalar KM_SCR/kor3/; oneri_kor ve oneri_kor2 yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_kor_set3.py insample   set 1 (32 sayfa, Cemal) + set 2 (28 sayfa, ana model gözü) + sıklık
  python arastirma_cikti/oneri/kucuk_mum_kor_set3.py indir      tohum 20261208; BIST 60, ABD 150 yeni uygun hisse
  python arastirma_cikti/oneri/kucuk_mum_kor_set3.py kos        kontrol kapısı -> YK6 / YK5 / YK4 dönemleri -> 28 sayfa -> anahtar
  python arastirma_cikti/oneri/kucuk_mum_kor_set3.py kesme      (i) - (iv) kesme ve bağımsız yazım denetimi (EXIT 0 şart)
  python arastirma_cikti/oneri/kucuk_mum_kor_set3.py pdf        kapak + sayfalar, metin taraması, 7 levha, rapor, BITTI_KOR3
TESPİT ONAYI: getiri / isabet / sonrası hesaplanmaz; sayfa haftasından sonraki bar hiçbir çıktıya girmez.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import random
import re
import subprocess
import sys
import time
import traceback
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_K3 = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _K3_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _K3_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kor_set3.py"))
K3_KLASOR = os.path.dirname(_K3_DOSYA)
K3_KOK = os.path.dirname(os.path.dirname(K3_KLASOR))
for _p in (K3_KOK, K3_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
K3_SCR = os.environ.get("KM_SCR", "").strip()
if not K3_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için YENİ kök: <scratchpad>/oneri_kor3)")
K3_SCR = os.path.abspath(K3_SCR)
_K3_UST = os.path.dirname(K3_SCR)
if os.path.basename(os.path.normpath(K3_SCR)) != "oneri_kor3":
    raise RuntimeError("KM_SCR oneri_kor3 olmalı (oneri / oneri_kor / oneri_kor2 yalnız okunur)")
os.environ["KM_SCR"] = K3_SCR

import kucuk_mum_kor_set2 as K2           # noqa: E402  (yalnız okunur; YK5)
import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kesme_denetim as BD      # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur; kb_olcu)

KMH = YR.KMH
K3_SURUM = "kucuk_mum_kor_set3 1.0 (2026-12-06)"
K3_ETIKET = "2026-12-06"
K3_KOR = os.path.join(K3_SCR, "kor3")
os.makedirs(K3_KOR, exist_ok=True)
K3_S1 = os.path.join(_K3_UST, "oneri_kor", "kor")      # yalnız okunur (set 1)
K3_S2 = os.path.join(_K3_UST, "oneri_kor2", "kor2")    # yalnız okunur (set 2)
K3_KONTROL = os.path.join(K3_KLASOR, "KUCUK_MUM_KOR_SET3_KONTROL.md")
K3_GOZ2 = os.path.join(K3_KLASOR, "KUCUK_MUM_KOR_SET2_GOZ_2026-12-06.md")
K3_ORNEK = os.path.join(K3_KLASOR, "kucuk_mum_ornekler.json")
K3_RAPOR = os.path.join(K3_KLASOR, f"KUCUK_MUM_KOR_SET3_{K3_ETIKET}.md")
K3_PDF = os.path.join(K3_KLASOR, f"KUCUK_MUM_KOR_SET3_{K3_ETIKET}.pdf")
K3_FIYAT = os.path.join(K3_KOR, "fiyat_kor3.pkl")
K3_INDIR = os.path.join(K3_KOR, "indir_durum3.json")
K3_ILERLEME = os.path.join(K3_KOR, "ilerleme3.txt")
K3_INSAMPLE = os.path.join(K3_KOR, "insample3.json")
K3_KOS = os.path.join(K3_KOR, "kos_sonuc3.pkl")
K3_ANAHTAR = os.path.join(K3_KOR, "anahtar_kor3.json")
K3_KESME = os.path.join(K3_KOR, "kesme_sonuc3.json")
K3_PDF_META = os.path.join(K3_KOR, "pdf_meta3.json")
K3_GUNLUK = os.path.join(K3_KOR, "komut_gunlugu3.json")
K3_BITTI = os.path.join(K3_KOR, "BITTI_KOR3.md")

# ---------------------------------------------------------------- SABİTLER (iş tanımı; sonuca göre DEĞİŞMEZ)
K3_E: Dict[str, Any] = {
    "tohum": 20261208, "veri_bas": "2013-01-01", "veri_son": "2026-12-04", "uygun_son": "2026-05-29", "uygun_hafta": 261,
    "hedef": {"BIST": 60, "ABD": 150}, "basari_min": 0.80, "ara_bas": "2016-01-01", "ara_son": "2026-05-29",
    "p": 0.75, "p_gevsek": 1.00,
    "kd": 0.50, "kb": 0.75, "kc": -2.00, "kv": 0.90, "n_104": 104, "tepe_min": 52, "n_26": 26, "min_13": 13, "n_8": 8,
    "Y_n": 8, "E_n": 4, "R_n": 2, "Y_min": 12, "E_pay": 13, "R_once": 13, "karar_min": 60,
    "kesme_son": 10, "kesme_ii_n": 4, "sizinti": 4, "levha_n": 4, "sayfa_n": 28,
}
K3_KAPILAR_TUM: Tuple[str, ...] = ("KD", "KB", "KC", "KV")
K3_HAVUZ_BEKLENEN = {"BIST": 384, "ABD": 1113}
K3_ONAY_S1 = (2, 13, 16, 19)
K3_YASAK = K2.K2_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set2.py"]
K3_HATA: List[str] = []          # koşuda bulunan hatalar (rapora 'HATA'; ana model IK_HATA'ya işler)

log_k3 = logging.getLogger("kucuk_mum_kor_set3")
if not log_k3.handlers:
    log_k3.setLevel(logging.INFO)
    log_k3.propagate = False
    _fmt_k3 = logging.Formatter("%(asctime)s %(levelname)s k3: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(K3_KOR, "kor_set3.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_k3)
        log_k3.addHandler(_h)


class K3Hata(RuntimeError):
    pass


class K3Dur(RuntimeError):
    """İş tanımındaki DUR koşulu (BITTI_KOR3 'DURDU: <neden>' ile yazılır)."""


# ============================================================ 0) YARDIMCI
_k3_json = K2._k2_json
_k3_pkl = K2._k2_pkl
_k3_yaz = K2._k2_yaz
_k3_sha = K2._k2_sha
_k3_donem = K2._k2_donem


def _k3_ilerleme(m: str) -> None:
    with open(K3_ILERLEME, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {m}\n")


def _k3_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(K3_GUNLUK, encoding="utf-8")) if os.path.exists(K3_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:400]})
    _k3_json(K3_GUNLUK, G)


def _k3_aralik(T: Any) -> bool:
    return pd.Timestamp(K3_E["ara_bas"]) <= pd.Timestamp(T) <= pd.Timestamp(K3_E["ara_son"])


def _k3_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + K3_YASAK, cwd=K3_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=K3_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x) and not x.startswith("??")]
    return deg


def _k3_oku(y: str) -> Optional[Any]:
    return json.load(open(y, encoding="utf-8")) if os.path.exists(y) else None


def _k3_kapilar() -> Tuple[str, ...]:
    I = _k3_oku(K3_INSAMPLE)
    if not I or not I.get("gecti"):
        raise K3Hata("önce `insample` (geçmiş olmalı; aktif kapılar oradan okunur)")
    return tuple(I["kapilar_aktif"])


# ============================================================ 1) KAPI DEĞERLERİ + DEDEKTÖR YK6
def k3_kv(idx: Sequence[pd.Timestamp]) -> np.ndarray:
    """KV payı her t için: [max(ilk hafta, T - 103 hafta), T] aralığındaki haftalık geçerli bar / takvim haftası (<= 104). Yalnız <= T."""
    d = pd.DatetimeIndex(idx).values.astype("datetime64[D]").astype(np.int64)
    if len(d) and (np.diff(d) % 7 != 0).any():
        raise K3Hata("haftalık etiketler Cuma düzeninde değil")
    pay = np.zeros(len(d))
    for t in range(len(d)):
        lo = max(d[0], d[t] - 103 * 7)
        ncal = (d[t] - lo) // 7 + 1
        nbar = t - int(np.searchsorted(d, lo, "left")) + 1
        pay[t] = nbar / ncal
    return pay


def k3_deger(b: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, s: int, t: int, S: float, P: float) -> Dict[str, float]:
    """KD / KB / KC ölçüleri (pencere [s, t]; P = pencere kapanış ortancası, sızıntıda sızıntılı P)."""
    E = K3_E
    o: Dict[str, float] = {"GERI_ALMA": float("nan"), "KARSITLIK": float("nan"), "ONCE8_S": float("nan"), "TEPE104": float("nan"),
                           "DIP_ARA": float("nan")}
    lo = max(0, s - E["n_104"])
    hp = H[lo:s]
    if len(hp) >= E["tepe_min"]:
        i_tepe = lo + (len(hp) - 1 - int(np.argmax(hp[::-1])))
        tepe = float(H[i_tepe]); dip = float(Lo[i_tepe:s].min())
        o["TEPE104"], o["DIP_ARA"] = tepe, dip
        o["GERI_ALMA"] = float(np.log(P / dip) / np.log(tepe / dip))
    r26 = b[max(0, s - E["n_26"]):s]
    if len(r26) >= E["min_13"]:
        o["KARSITLIK"] = float(np.median(b[s:t + 1]) / np.median(r26))
    if s - 1 - E["n_8"] >= 0 and S > 0:
        o["ONCE8_S"] = float(np.log(C[s - 1] / C[s - 1 - E["n_8"]]) / S)
    return o


def k3_gecer(o: Dict[str, float], kvpay: float) -> Dict[str, bool]:
    E, eps = K3_E, YR.YR_ESIK["eps"]
    return {"KD": bool(np.isfinite(o["GERI_ALMA"]) and o["GERI_ALMA"] <= E["kd"] + eps),
            "KB": bool(np.isfinite(o["KARSITLIK"]) and o["KARSITLIK"] <= E["kb"] + eps),
            "KC": bool(np.isfinite(o["ONCE8_S"]) and o["ONCE8_S"] >= E["kc"] - eps),
            "KV": bool(kvpay >= E["kv"] - eps)}


def k3_karar(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, kvpay: np.ndarray, kapilar: Sequence[str],
             t: Optional[int] = None, sizinti: int = 0) -> Optional[Tuple[int, int]]:
    """YK6 DÖNGÜ kararı: t haftasında YK5 + aktif kapıları geçen EN UZUN pencere (s, L); yoksa None.
    sizinti > 0 YALNIZ `kesme` (iii): YON ve P geleceğe bakar (set 2 ile aynı bozuk kopya)."""
    E, E2 = YR.YR_ESIK, K2.K2_E
    t = len(b) - 1 if t is None else t
    if "KV" in kapilar and not (kvpay[t] >= K3_E["kv"] - E["eps"]):
        return None
    if sizinti == 0:
        b, O, C, H, Lo = b[:t + 1], O[:t + 1], C[:t + 1], H[:t + 1], Lo[:t + 1]
    for L in range(E["L_max"], E["L_min"] - 1, -1):
        s = t - L + 1
        if s < E["ref_min"]:
            continue
        ref = b[max(0, s - E["ref_n"]):s]
        if len(ref) < E["ref_min"]:
            continue
        S = float(np.median(ref))
        yon = float(np.log(C[min(t + sizinti, len(C) - 1)] / O[s]))
        if not (S > 0 and yon >= E2["ks"] * S - E["eps"] and yon <= E["g5"] * S + E["eps"]):        # KS + G5
            continue
        yuk = YR.yr_yukseklik(O, C, H, Lo, s, t, "govde")
        if yuk > YR.YR_YUK_ESIK * S + E["eps"]:                                                     # G4
            continue
        hp = H[max(0, s - E2["n_104"]):s]
        if len(hp) < E2["tepe_min"]:
            continue
        P = float(np.median(C[s:t + 1 + sizinti]))
        dus = math.log(float(hp.max()) / P)
        if not (dus > 0 and yuk <= E2["ki"] * dus + E["eps"]):                                       # KI
            continue
        win = b[s:t + 1]
        es = E2["p"] * S + E["eps"]
        if win[0] > es:
            continue
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        if L - int((win <= es).sum()) > izin:                                                       # G2'
            continue
        g = k3_gecer(k3_deger(b, C, H, Lo, s, t, S, P), float(kvpay[t]))
        if all(g[k] for k in kapilar if k != "KV"):
            return (s, L)
    return None


def _k3_s_dizi(b: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pencere başı s'e bağlı diziler (vektör): DIP_ARA[s], R26[s] (b ortancası, en az 13), C8[s] = ln(C[s-1] / C[s-9])."""
    from numpy.lib.stride_tricks import sliding_window_view
    E = K3_E
    n = len(H); N = E["n_104"]
    Hp = np.concatenate([np.full(N, -np.inf), H]); Lp = np.concatenate([np.full(N, np.inf), Lo])
    WH = sliding_window_view(Hp, N)[:n]            # satır s: H[s - 104 : s]
    WL = sliding_window_view(Lp, N)[:n]
    j = N - 1 - np.argmax(WH[:, ::-1], axis=1)     # son en yüksek (pencere içi konum)
    suf = np.minimum.accumulate(WL[:, ::-1], axis=1)[:, ::-1]      # suf[s, k] = min WL[s, k:]
    DIP = suf[np.arange(n), j]
    cnt = np.minimum(np.arange(n), N)
    DIP = np.where(cnt >= E["tepe_min"], DIP, np.nan)
    r = pd.Series(b).rolling(E["n_26"], min_periods=E["min_13"]).median().to_numpy()
    R26 = np.full(n, np.nan); R26[1:] = r[:-1]
    C8 = np.full(n, np.nan)
    ii = np.arange(E["n_8"] + 1, n)
    C8[ii] = np.log(C[ii - 1] / C[ii - 1 - E["n_8"]])
    return DIP, R26, C8


def k3_matris(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, kvpay: np.ndarray,
              kapilar: Sequence[str]) -> np.ndarray:
    """YK6 VEKTÖR sürümü: her t için en uzun geçen L (0 = yok); t < 52 sıfır. Döngüyle birebir denetlenir."""
    from numpy.lib.stride_tricks import sliding_window_view
    E, E2, E3 = YR.YR_ESIK, K2.K2_E, K3_E
    n = len(b)
    U, A = np.maximum(O, C), np.minimum(O, C)
    RM = pd.Series(b).rolling(E["ref_n"], min_periods=E["ref_min"]).median().to_numpy()
    TP = pd.Series(H).rolling(E2["n_104"], min_periods=E2["tepe_min"]).max().to_numpy()
    DIP, R26, C8 = _k3_s_dizi(b, C, H, Lo)
    best = np.zeros(n, dtype=int)
    for L in range(E["L_min"], E["L_max"] + 1):
        if n < L:
            break
        W = sliding_window_view(b, L)
        t = np.arange(L - 1, n); s = t - L + 1
        ok_s = s >= E["ref_min"]
        S = np.where(ok_s, RM[np.maximum(s - 1, 0)], np.nan)
        tp = np.where(ok_s, TP[np.maximum(s - 1, 0)], np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            yon = np.log(C[t] / O[s])
            g35 = (S > 0) & (yon >= E2["ks"] * S - E["eps"]) & (yon <= E["g5"] * S + E["eps"])
            P = np.median(sliding_window_view(C, L), axis=1)
            yuk = (sliding_window_view(U, L).max(1) - sliding_window_view(A, L).min(1)) / P
            g4 = yuk <= YR.YR_YUK_ESIK * S + E["eps"]
            dus = np.log(tp / P)
            gki = np.isfinite(dus) & (dus > 0) & (yuk <= E2["ki"] * dus + E["eps"])
            es = E2["p"] * S + E["eps"]
            ks = (W <= es[:, None]).sum(1)
            izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
            ok = ok_s & g35 & g4 & gki & (W[:, 0] <= es) & ((L - ks) <= izin)
            if "KD" in kapilar:
                dp = DIP[s]
                geri = np.log(P / dp) / np.log(tp / dp)
                ok &= np.isfinite(geri) & (geri <= E3["kd"] + E["eps"])
            if "KB" in kapilar:
                kars = np.median(W, axis=1) / R26[s]
                ok &= np.isfinite(kars) & (kars <= E3["kb"] + E["eps"])
            if "KC" in kapilar:
                o8 = C8[s] / S
                ok &= np.isfinite(o8) & (o8 >= E3["kc"] - E["eps"])
            if "KV" in kapilar:
                ok &= kvpay[t] >= E3["kv"] - E["eps"]
        best[t[ok]] = L
    best[:E["yuru_bas"]] = 0
    return best


def k3_bagimsiz(gun: List[int], O: List[float], H: List[float], Lo: List[float], C: List[float], t: int,
                kapilar: Sequence[str]) -> Optional[Tuple[int, int]]:
    """BAĞIMSIZ YK6 (iş tanımı §2 + set 2 §2'den ikinci yazım; düz Python listeleri; yr_ / kb_ / k2_ / k3_ karar işlevleri çağrılmaz).
    gun = haftalık etiketlerin gün sırası (toordinal; Cuma). YK5: b = (H - L) / C; S = önceki en çok 156 hafta b ortancası (en az 52);
    küçük = b <= 0,75 S; ilk küçük, küçük olmayan <= max(2, floor(0,2 L)); YON = ln(C_t / O_s) -0,5 S .. +1 S; YUK gövde <= 2,5 S;
    TEPE (önceki 104, en az 52) / P: DUS > 0, YUK / DUS <= 0,25. KD: son en yüksek haftadan pencereye kadar en düşük L = DIP;
    ln(P / DIP) / ln(TEPE / DIP) <= 0,5. KB: pencere b ortancası / önceki 26 (en az 13) b ortancası <= 0,75. KC: ln(C[s-1] / C[s-9]) / S
    >= -2. KV: [max(ilk, T - 103 x 7 gün), T] haftalık bar / takvim haftası >= 0,9. En uzun L (30 .. 9)."""
    def orta(x: List[float]) -> float:
        y = sorted(x); n = len(y)
        return y[n // 2] if n % 2 else (y[n // 2 - 1] + y[n // 2]) / 2.0

    if "KV" in kapilar:
        alt_gun = max(gun[0], gun[t] - 103 * 7)
        ncal = (gun[t] - alt_gun) // 7 + 1
        nbar = sum(1 for i in range(t + 1) if gun[i] >= alt_gun)
        if nbar / ncal < 0.90 - 1e-12:
            return None
    b = [(H[i] - Lo[i]) / C[i] for i in range(t + 1)]
    for L in range(30, 8, -1):
        s = t - L + 1
        if s < 52:
            continue
        ref = b[max(0, s - 156):s]
        if len(ref) < 52:
            continue
        S = orta(ref)
        if S <= 0:
            continue
        pen = b[s:t + 1]
        if pen[0] > 0.75 * S + 1e-12:
            continue
        if sum(1 for x in pen if x > 0.75 * S + 1e-12) > max(2, int(0.2 * L + 1e-9)):
            continue
        yon = math.log(C[t] / O[s])
        if yon < -0.5 * S - 1e-12 or yon > 1.0 * S + 1e-12:
            continue
        ust = max(max(O[i], C[i]) for i in range(s, t + 1)); alt = min(min(O[i], C[i]) for i in range(s, t + 1))
        P = orta(C[s:t + 1])
        yuk = (ust - alt) / P
        if yuk > 2.5 * S + 1e-12:
            continue
        bas = max(0, s - 104)
        hp = H[bas:s]
        if len(hp) < 52:
            continue
        tepe = max(hp)
        dus = math.log(tepe / P)
        if dus <= 0 or (yuk / S) / (dus / S) > 0.25 + 1e-9:
            continue
        if "KD" in kapilar:
            i_tepe = max(i for i in range(bas, s) if H[i] == tepe)
            dip = min(Lo[i_tepe:s])
            if P > dip and math.log(P / dip) / math.log(tepe / dip) > 0.50 + 1e-9:
                continue
        if "KB" in kapilar:
            r26 = b[max(0, s - 26):s]
            if len(r26) < 13 or orta(pen) / orta(r26) > 0.75 + 1e-9:
                continue
        if "KC" in kapilar:
            if s - 9 < 0 or math.log(C[s - 1] / C[s - 9]) / S < -2.0 - 1e-9:
                continue
        return (s, L)
    return None


def k3_yk(w: pd.DataFrame, kapilar: Sequence[str]) -> Dict[str, np.ndarray]:
    """YK6 + YK5 (set 2 vektör) + YK4 SIKI / GEVŞEK (yr_matris); KV payı."""
    a = YR.yr_dizi(w)
    kv = k3_kv(w.index)
    M4 = YR.yr_matris(*a, p_list=(K3_E["p"], K3_E["p_gevsek"]))
    return {"YK6": k3_matris(*a, kv, kapilar), "YK5": K2.k2_matris(*a), "SIKI": M4[K3_E["p"]], "GEVSEK": M4[K3_E["p_gevsek"]], "KV": kv}


def k3_olcu_pencere(w: pd.DataFrame, s: int, t: int, kv: Optional[np.ndarray] = None) -> Dict[str, Any]:
    """Sayfa penceresi [s, t] için kapı ölçüleri ve geçer / kalır (S = YK ile aynı 156 haftalık ortanca)."""
    b, O, C, H, Lo = YR.yr_dizi(w)
    kv = k3_kv(w.index) if kv is None else kv
    ref = b[max(0, s - YR.YR_ESIK["ref_n"]):s]
    S = float(np.median(ref)) if len(ref) else float("nan")
    P = float(np.median(C[s:t + 1]))
    o = k3_deger(b, C, H, Lo, s, t, S, P)
    o["KV_PAY"] = float(kv[t]); o["S"] = S
    o.update({f"{k}_gecer": v for k, v in k3_gecer(o, float(kv[t])).items()})
    return o


def _k3_karistir_pay(W: Dict[str, pd.DataFrame], kapilar: Sequence[str]) -> Dict[str, Any]:
    """Karıştırılmış seri (yr_rastgele yöntemi; tohum ve tekrar modülden); KV maskesi gerçek tarihlerden; YK6 aktif pay (t >= 60)."""
    rng = np.random.default_rng(YR.YR_ESIK["rastgele_tohum"])
    hazir = {}
    for s, w in W.items():
        b, O, C, H, Lo = YR.yr_dizi(w)
        hazir[s] = (np.log(O[1:] / C[:-1]), np.log(C[1:] / C[:-1]), b[1:], H[1:] / C[1:], Lo[1:] / C[1:], C[0], O[0], b[0], H[0], Lo[0],
                    k3_kv(w.index))
    pay = []
    for k in range(YR.YR_ESIK["rastgele_n"]):
        a_, n_ = 0, 0
        for s, (gp, rt, bb, hh, ll, c0, o0, b0, h0, l0, kv) in hazir.items():
            ix = rng.permutation(len(rt))
            Cn = c0 * np.exp(np.concatenate([[0.0], np.cumsum(rt[ix])]))
            On = np.concatenate([[o0], Cn[:-1] * np.exp(gp[ix])])
            bn = np.concatenate([[b0], bb[ix]])
            Hn = np.concatenate([[h0], Cn[1:] * hh[ix]])
            Ln = np.concatenate([[l0], Cn[1:] * ll[ix]])
            kvm = np.arange(len(bn)) >= K3_E["karar_min"]
            M = k3_matris(bn, On, Cn, Hn, Ln, kv, kapilar)
            a_ += int((M[kvm] > 0).sum()); n_ += int(kvm.sum())
        pay.append(a_ / max(n_, 1))
        if (k + 1) % 25 == 0:
            log_k3.info("karıştırma %d / %d", k + 1, YR.YR_ESIK["rastgele_n"])
    return {"ort": float(np.mean(pay)), "q05": float(np.quantile(pay, 0.05)), "q95": float(np.quantile(pay, 0.95)), "pay": pay}


# ============================================================ 2) INSAMPLE (set 1 + set 2; yalnız okuma)
def _k3_goz2() -> Dict[int, str]:
    G: Dict[int, str] = {}
    for m in open(K3_GOZ2, encoding="utf-8").read().splitlines():
        r = re.match(r"^\|\s*(\d+)\s*\|\s*(KUTU|KISMEN|DEĞİL)\s*\|", m)
        if r:
            G[int(r.group(1))] = r.group(2)
    if sorted(G) != list(range(1, 29)):
        raise K3Hata(f"set 2 göz etiketi tablosu 28 satır değil ({len(G)})")
    return G


def k3_insample() -> Dict[str, Any]:
    E = K3_E
    # --- set 1
    for f in ("fiyat_kor.pkl", "kos_sonuc.pkl", "anahtar_kor.json"):
        if not os.path.exists(os.path.join(K3_S1, f)):
            raise K3Hata(f"set 1 kökünde {f} yok")
    for f in ("fiyat_kor2.pkl", "kos_sonuc2.pkl", "anahtar_kor2.json"):
        if not os.path.exists(os.path.join(K3_S2, f)):
            raise K3Hata(f"set 2 kökünde {f} yok")
    X1 = pd.read_pickle(os.path.join(K3_S1, "fiyat_kor.pkl")); K1 = pd.read_pickle(os.path.join(K3_S1, "kos_sonuc.pkl"))
    if _k3_sha(os.path.join(K3_S1, "anahtar_kor.json")) != K1["sonuc"]["anahtar_sha256"]:
        raise K3Hata("set 1 anahtar sha256 uyuşmuyor")
    A1 = json.load(open(os.path.join(K3_S1, "anahtar_kor.json"), encoding="utf-8"))["sayfalar"]
    cem = {int(o["sayfa"]): o["karar"] for o in json.load(open(K3_ORNEK, encoding="utf-8"))["cemal_kor_set_2026_12_06"]["isaretler"]}
    X2 = pd.read_pickle(os.path.join(K3_S2, "fiyat_kor2.pkl")); K2s = pd.read_pickle(os.path.join(K3_S2, "kos_sonuc2.pkl"))
    if _k3_sha(os.path.join(K3_S2, "anahtar_kor2.json")) != K2s["sonuc"]["anahtar_sha256"]:
        raise K3Hata("set 2 anahtar sha256 uyuşmuyor")
    A2 = json.load(open(os.path.join(K3_S2, "anahtar_kor2.json"), encoding="utf-8"))["sayfalar"]
    goz = _k3_goz2()
    U1, U2 = K1["sonuc"]["uygun"], K2s["sonuc"]["uygun"]
    W: Dict[str, pd.DataFrame] = {}
    kume: Dict[str, Tuple[str, str]] = {}
    for kn, X, U in (("set1", X1, U1), ("set2", X2, U2)):
        for pz in ("BIST", "ABD"):
            for s in U[pz]:
                if s in W:
                    raise K3Hata(f"{s} iki sette de var")
                W[s] = YR.yr_haftalik(X["veri"][s]); kume[s] = (kn, pz)
    KV = {s: k3_kv(W[s].index) for s in W}
    # --- düşürme kuralı (set 1 ✓ S sayfaları, kendi pencereleri)
    S1 = {int(p["sayfa"]): p for p in A1}
    dus: Dict[str, List[int]] = {k: [] for k in K3_KAPILAR_TUM}
    onay = []
    M5_1 = {}
    for n in K3_ONAY_S1:
        p = S1[n]
        if p["kol"] != "S" or cem[n] != "✓":
            raise K3Hata(f"set 1 sayfa {n}: kol {p['kol']} / işaret {cem[n]} beklenenle uyuşmuyor")
        w = W[p["sembol"]]; t = int(p["t"]); s0 = int(p["s"])
        if p["sembol"] not in M5_1:
            M5_1[p["sembol"]] = K2.k2_matris(*YR.yr_dizi(w))
        if int(M5_1[p["sembol"]][t]) != int(p["L"]):
            raise K3Hata(f"set 1 sayfa {n}: YK5 penceresi sayfa penceresiyle aynı değil")
        o = k3_olcu_pencere(w, s0, t, KV[p["sembol"]])
        onay.append({"sayfa": n, **{k: o[k] for k in ("GERI_ALMA", "KARSITLIK", "ONCE8_S", "KV_PAY")},
                     **{f"{k}_gecer": o[f"{k}_gecer"] for k in K3_KAPILAR_TUM}})
        for k in K3_KAPILAR_TUM:
            if not o[f"{k}_gecer"]:
                dus[k].append(n)
    aktif = tuple(k for k in K3_KAPILAR_TUM if not dus[k])
    log_k3.info("düşürme: %s; aktif kapılar %s", {k: v for k, v in dus.items() if v}, aktif)
    # --- YK6 matrisi ve döngü = vektör
    M = {s: k3_matris(*YR.yr_dizi(W[s]), KV[s], aktif) for s in W}
    fark = 0; nk = 0
    for s, w in W.items():
        a = YR.yr_dizi(w)
        for t in range(YR.YR_ESIK["yuru_bas"], len(w)):
            k = k3_karar(*a, KV[s], aktif, t=t)
            nk += 1
            fark += int((k[1] if k else 0) != M[s][t])
    log_k3.info("döngü / vektör: %d karar, fark %d", nk, fark)

    def satir(p: Dict[str, Any], etiket: str) -> Dict[str, Any]:
        w = W[p["sembol"]]; t = int(p["t"]); s0 = int(p["s"])
        o = k3_olcu_pencere(w, s0, t, KV[p["sembol"]])
        m = M[p["sembol"]]
        return {"sayfa": int(p["sayfa"]), "kol": p["kol"], "etiket": etiket, "L": int(p["L"]),
                **{k: o[k] for k in ("GERI_ALMA", "KARSITLIK", "ONCE8_S", "KV_PAY")},
                **{f"{k}_gecer": o[f"{k}_gecer"] for k in K3_KAPILAR_TUM},
                "yk6_t_aktif": bool(m[t] > 0), "yk6_L": int(m[t]), "yk6_pencere_ayni": bool(m[t] == int(p["L"]))}

    Ta = [satir(p, cem[int(p["sayfa"])]) for p in sorted(A1, key=lambda x: x["sayfa"])]
    Tb = [satir(p, goz[int(p["sayfa"])]) for p in sorted(A2, key=lambda x: x["sayfa"])]

    def capraz(T: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        out = []
        for kol in sorted({r["kol"] for r in T}):
            for et in sorted({r["etiket"] for r in T if r["kol"] == kol}):
                rr = [r for r in T if r["kol"] == kol and r["etiket"] == et]
                out.append({"kol": kol, "etiket": et, "n": len(rr), "yk6_aktif": sum(r["yk6_t_aktif"] for r in rr)})
        return out

    out: Dict[str, Any] = {"surum": K3_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "dusen": {k: v for k, v in dus.items() if v},
                           "kapilar_aktif": list(aktif), "onay_s1": onay, "dongu_vektor": {"karar": nk, "fark": fark},
                           "a": Ta, "a_capraz": capraz(Ta), "b": Tb, "b_capraz": capraz(Tb)}
    # --- (c) sıklık
    C_: Dict[str, Any] = {}
    for kn in ("set1", "set2", "Toplam"):
        for pz in ("BIST", "ABD", "Toplam"):
            ss = [s for s in W if (kn == "Toplam" or kume[s][0] == kn) and (pz == "Toplam" or kume[s][1] == pz)]
            if not ss:
                continue
            don = [(s, a) for s in ss for a, _ in _k3_donem(M[s]) if _k3_aralik(W[s].index[a])]
            kv_ = np.concatenate([np.arange(len(W[s])) >= E["karar_min"] for s in ss])
            ar = np.concatenate([np.array([_k3_aralik(x) for x in W[s].index]) & (np.arange(len(W[s])) >= E["karar_min"]) for s in ss])
            ak = np.concatenate([M[s] > 0 for s in ss])
            C_[f"{kn}|{pz}"] = {"hisse": len(ss), "donem": len(don), "donem_hisse": len({s for s, _ in don}),
                                "aktif_pay_aralik": float(ak[ar].mean()), "aktif_pay_tum": float(ak[kv_].mean())}
    out["c"] = C_
    kr = _k3_karistir_pay(W, aktif)
    out["karistirma"] = {k: v for k, v in kr.items() if k != "pay"}
    out["karistirma"]["ust_oran"] = float((np.array(kr["pay"]) >= C_["Toplam|Toplam"]["aktif_pay_tum"]).mean())
    eksik = [r["sayfa"] for r in Ta if r["sayfa"] in K3_ONAY_S1 and not r["yk6_t_aktif"]]
    out["onay_hepsi_aktif"] = not eksik
    out["gecti"] = bool(not eksik and fark == 0)
    _k3_json(K3_INSAMPLE, out)
    if fark:
        raise K3Hata(f"insample: döngü / vektör farkı {fark}")
    if eksik:
        raise K3Dur(f"düşürmeden sonra set 1'in ✓ S sayfaları t'de YK6 aktif değil: {eksik}")
    log_k3.info("insample GEÇTİ; sıklık toplam %s", C_["Toplam|Toplam"])
    return out


# ============================================================ 3) İNDİR
def k3_dislama_sira() -> Tuple[Dict[str, List[str]], Dict[str, Any], Dict[str, List[str]]]:
    havuz = KS.ks_havuz()
    dis = KS.ks_dislama(havuz)                                # (a, b, c1, c2, d): SET 1 kuralları
    e1, e2 = set(), set()
    epz: Dict[str, Dict[str, int]] = {}
    for kn, yol, kume in (("set1", os.path.join(K3_S1, "fiyat_kor.pkl"), e1), ("set2", os.path.join(K3_S2, "fiyat_kor2.pkl"), e2)):
        X = pd.read_pickle(yol)
        kume |= {str(s).upper() for s in X["durum"].keys()}
        epz[kn] = {pz: sum(1 for v in X["durum"].values() if v["pazar"] == pz) for pz in ("BIST", "ABD")}
        del X
    hepsi = set(dis["hepsi"]) | e1 | e2
    sira: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        L = sorted(havuz[pz])
        random.Random(K3_E["tohum"]).shuffle(L)
        sira[pz] = [s for s in L if s not in hepsi]
        b = K3_HAVUZ_BEKLENEN[pz]
        if abs(len(sira[pz]) - b) > 0.10 * b:
            raise K3Dur(f"{pz}: dışlama sonrası havuz {len(sira[pz])}, beklenen ~{b} (%10'dan fazla sapma)")
    bilgi = {"kaynak_sayi": dict(dis["kaynak_sayi"], set1_denenen=len(e1), set2_denenen=len(e2)), "denenen_pazar": epz, "toplam": len(hepsi),
             "havuzda": {pz: len(set(havuz[pz]) & hepsi) for pz in havuz}}
    return havuz, bilgi, sira


def k3_indir() -> Dict[str, Any]:
    E = K3_E
    havuz, dis, sira = k3_dislama_sira()
    log_k3.info("dışlama sonrası havuz: BIST %d, ABD %d", len(sira["BIST"]), len(sira["ABD"]))
    X = pd.read_pickle(K3_FIYAT) if os.path.exists(K3_FIYAT) else {"veri": {}, "pazar": {}, "durum": {}}
    son = pd.Timestamp(E["veri_son"])
    bit = (son + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    t0 = time.time()
    for pz in ("BIST", "ABD"):
        hedef = E["hedef"][pz]
        uygun = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")]
        i = 0
        while len(uygun) < hedef:
            if i >= len(sira[pz]):
                raise K3Dur(f"{pz}: havuz bitti, {len(uygun)} uygun hisse (hedef {hedef})")
            s = sira[pz][i]
            i += 1
            if s in X["durum"]:
                continue
            tk = KS._ks_yahoo(s, pz)
            d = KMH._km_yf_parti([tk], E["veri_bas"], bit, False).get(tk)
            if d is None or not len(d):
                time.sleep(2.0)
                d = KMH._km_yf_parti([tk], E["veri_bas"], bit, False).get(tk)
            st: Dict[str, Any] = {"pazar": pz, "sira": i, "basari": False, "uygun": False, "hafta": 0}
            if d is not None and len(d) and {"Open", "High", "Low", "Close", "Adj Close", "Volume"} <= set(d.columns):
                d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].astype(float)
                d = d[d.index <= son]
                if len(d):
                    st["basari"] = True
                    try:
                        w = YR.yr_haftalik(d)
                        st["hafta"] = int((w.index <= pd.Timestamp(E["uygun_son"])).sum())
                    except Exception as ex:
                        st["hafta"] = 0
                        st["not"] = f"haftalama hatası: {type(ex).__name__}"
                    st["uygun"] = st["hafta"] >= E["uygun_hafta"]
                    X["veri"][s] = d
                    X["pazar"][s] = pz
            X["durum"][s] = st
            if st["uygun"]:
                uygun.append(s)
            _k3_ilerleme(f"indir {pz} #{i} basari={st['basari']} hafta={st['hafta']} uygun={len(uygun)}/{hedef}")
            if i % 10 == 0:
                _k3_pkl(X, K3_FIYAT)
        _k3_pkl(X, K3_FIYAT)
    oz: Dict[str, Any] = {"hedef": E["hedef"], "tohum": E["tohum"], "dislama": dis, "havuz": {pz: len(havuz[pz]) for pz in havuz},
                          "dislama_sonrasi": {pz: len(sira[pz]) for pz in sira}, "pazar": {}, "sure_sn": round(time.time() - t0, 1)}
    for pz in ("BIST", "ABD"):
        Uy = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")][:E["hedef"][pz]]
        son_sira = X["durum"][Uy[-1]]["sira"] if Uy else 0
        den = sira[pz][:son_sira]
        bas = sum(1 for s in den if X["durum"].get(s, {}).get("basari"))
        oz["pazar"][pz] = {"deneme": len(den), "basari": bas, "uygun": len(Uy), "basari_pay": bas / len(den) if den else 0.0, "uygun_liste": Uy}
        if den and bas / len(den) < E["basari_min"]:
            _k3_json(K3_INDIR, oz)
            raise K3Dur(f"{pz}: indirme başarısı {bas}/{len(den)} < %80")
    _k3_json(K3_INDIR, oz)
    log_k3.info("indir: %s", {pz: {k: v for k, v in x.items() if k != "uygun_liste"} for pz, x in oz["pazar"].items()})
    return oz


# ============================================================ 4) KOS: dönemler + sayfa seçimi
def _k3_tamamla(aday: Dict[str, List[Any]], n: int, ad: str) -> Dict[str, List[Any]]:
    """Pazar başına n; bir pazar yetmezse öteki pazarın kalanından (sırayla)."""
    sec = {pz: list(aday[pz][:n]) for pz in ("BIST", "ABD")}
    for pz, op in (("BIST", "ABD"), ("ABD", "BIST")):
        eksik = n - len(sec[pz])
        if eksik > 0:
            kalan = [x for x in aday[op] if x not in sec[op] and x not in sec[pz]]
            sec[pz] += kalan[:eksik]
    return sec


def k3_kos() -> Dict[str, Any]:
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(K3_KONTROL)
    log_k3.info("kontrol kapısı açık (%s)", os.path.basename(K3_KONTROL))
    E = K3_E
    kap = _k3_kapilar()
    if not os.path.exists(K3_INDIR):
        raise K3Hata("önce `indir`")
    oz = json.load(open(K3_INDIR, encoding="utf-8"))
    X = pd.read_pickle(K3_FIYAT)
    son = pd.Timestamp(E["veri_son"])
    U = {pz: oz["pazar"][pz]["uygun_liste"] for pz in ("BIST", "ABD")}
    if any(len(U[pz]) != E["hedef"][pz] for pz in U):
        raise K3Hata(f"uygun hisse sayısı {[(pz, len(U[pz])) for pz in U]} != {E['hedef']}")
    R: Dict[str, Dict[str, Any]] = {}
    for pz in ("BIST", "ABD"):
        for s in U[pz]:
            d = X["veri"][s]
            if d.index.max() > son:
                raise K3Hata(f"K2: {s} {son.date()} sonrası bar")
            w = YR.yr_haftalik(d)
            M = k3_yk(w, kap)
            D = {k: [(a, b_) for a, b_ in _k3_donem(M[k]) if _k3_aralik(w.index[a])] for k in ("YK6", "YK5", "SIKI", "GEVSEK")}
            R[s] = {"pazar": pz, "w": w, "w_index": list(w.index), "M": M, "D": D}
    tur = ("YK6", "YK5", "SIKI", "GEVSEK")
    don = {pz: {k: sum(len(R[s]["D"][k]) for s in U[pz]) for k in tur} for pz in U}
    don_hisse = {pz: {k: sum(1 for s in U[pz] if R[s]["D"][k]) for k in tur} for pz in U}
    log_k3.info("dönemler: %s; hisse: %s", don, don_hisse)
    rng = random.Random(E["tohum"])
    sayfalar: List[Dict[str, Any]] = []
    notlar: List[str] = []

    def sayfa(s: str, kol: str, t: int, L: int, dbilgi: Dict[str, Any]) -> Dict[str, Any]:
        w = R[s]["w"]
        sp = t - L + 1
        o = KB.kb_olcu(w, sp, t)
        q = k3_olcu_pencere(w, sp, t, R[s]["M"]["KV"])
        return {"sembol": s, "pazar": R[s]["pazar"], "kol": kol, "t": t, "T": w.index[t], "s": sp, "pencere_bas": w.index[sp], "L": L,
                "donem": dbilgi, "olcu": {"S": o["S"], "YON_S": o["M10_YON_S"], "YUK_S": o["M11_YUK_S"], "DUSUS_S": o["M6_DUSUS_S"],
                                          "INCELIK": o["M9_INCELIK"], "GERI_ALMA": q["GERI_ALMA"], "KARSITLIK": q["KARSITLIK"],
                                          "ONCE8_S": q["ONCE8_S"], "KV_PAY": q["KV_PAY"],
                                          **{f"{k}_gecer": q[f"{k}_gecer"] for k in K3_KAPILAR_TUM}}}
    # ---- KOL Y (YK6; hisse başına 1; pazar başına 8; eksik öteki pazardan)
    aday_sayi: Dict[str, Any] = {}
    Yh: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        h = sorted(s for s in U[pz] if R[s]["D"]["YK6"])
        rng.shuffle(h)
        Yh[pz] = h
        aday_sayi[f"Y_{pz}"] = len(h)
    Ysec = _k3_tamamla(Yh, E["Y_n"], "Y")
    for pz in ("BIST", "ABD"):
        dis_ = [s for s in Ysec[pz] if R[s]["pazar"] != pz]
        if dis_:
            notlar.append(f"Y {pz}: {len(dis_)} sayfa öteki pazardan tamamlandı")
    nY = sum(len(v) for v in Ysec.values())
    if nY < E["Y_min"]:
        raise K3Dur(f"Y kolu {nY} sayfa < {E['Y_min']}")
    if nY < 2 * E["Y_n"]:
        notlar.append(f"Y: {nY} sayfa (< 16; YK6 dönemli hisse yetmedi)")
    Yhisse = {s for pz in Ysec for s in Ysec[pz]}
    for pz in ("BIST", "ABD"):
        for s in Ysec[pz]:
            a, b_ = rng.choice(R[s]["D"]["YK6"])
            L = int(R[s]["M"]["YK6"][a])
            sayfalar.append(sayfa(s, "Y", a, L, {"tur": "YK6", "T_ilk": R[s]["w_index"][a], "T_son": R[s]["w_index"][b_], "aktif_hafta": b_ - a + 1}))
    # ---- KOL E (E1: YK5 geçer YK6 eler; E2 yedek: YK4 SIKI, YK5 ve YK6 yok)
    E1d: Dict[str, List[Tuple[int, int]]] = {}
    E2d: Dict[str, List[Tuple[int, int]]] = {}
    Esira: Dict[str, List[Tuple[str, str]]] = {}
    for pz in ("BIST", "ABD"):
        for s in U[pz]:
            m6, m5 = R[s]["M"]["YK6"], R[s]["M"]["YK5"]
            c1 = [(a, b_) for a, b_ in R[s]["D"]["YK5"] if not (m6[max(0, a - E["E_pay"]):b_ + E["E_pay"] + 1] > 0).any()]
            c2 = [(a, b_) for a, b_ in R[s]["D"]["SIKI"]
                  if not ((m6[max(0, a - E["E_pay"]):b_ + E["E_pay"] + 1] > 0) | (m5[max(0, a - E["E_pay"]):b_ + E["E_pay"] + 1] > 0)).any()]
            if c1:
                E1d[s] = c1
            if c2:
                E2d[s] = c2
        sr = []
        for tip, Dd in (("E1", E1d), ("E2", E2d)):
            h = [s for s in U[pz] if s in Dd]
            k1 = sorted(s for s in h if s not in Yhisse); k2 = sorted(s for s in h if s in Yhisse)
            rng.shuffle(k1); rng.shuffle(k2)
            sr += [(tip, s) for s in k1 + k2]
        Esira[pz] = sr
        aday_sayi[f"E_{pz}"] = {"E1": sum(1 for s in U[pz] if s in E1d), "E2": sum(1 for s in U[pz] if s in E2d)}

    def e_sec(sira_: List[Tuple[str, str]], n: int, alinan: set) -> List[Tuple[str, str]]:
        out_ = []
        for tip, s in sira_:
            if len(out_) >= n:
                break
            if s in alinan:
                continue
            out_.append((tip, s)); alinan.add(s)
        return out_

    alinan: set = set()
    Esec = {pz: e_sec(Esira[pz], E["E_n"], alinan) for pz in ("BIST", "ABD")}
    for pz, op in (("BIST", "ABD"), ("ABD", "BIST")):
        eksik = E["E_n"] - len(Esec[pz])
        if eksik > 0:
            ek = e_sec(Esira[op], eksik, alinan)
            Esec[pz] += ek
            if ek:
                notlar.append(f"E {pz}: {len(ek)} sayfa öteki pazardan tamamlandı")
    nE = sum(len(v) for v in Esec.values())
    if nE < 2 * E["E_n"]:
        raise K3Dur(f"E kolu için yeterli hisse yok ({nE} < {2 * E['E_n']})")
    kullan = set(Yhisse)
    for pz in ("BIST", "ABD"):
        for tip, s in Esec[pz]:
            if tip == "E1":
                a, b_ = rng.choice(E1d[s]); L = int(R[s]["M"]["YK5"][a]); tr = "YK5 (YK6'sız)"
            else:
                a, b_ = rng.choice(E2d[s]); L = int(R[s]["M"]["SIKI"][a]); tr = "YK4 SIKI (YK5 / YK6'sız; yedek)"
                notlar.append("E: bir sayfa YK4 SIKI yedeğinden (E1 yetmedi)")
            if s in Yhisse:
                notlar.append("E: bir sayfa Y sayfası olan hisseden (aday yetmedi)")
            p = sayfa(s, "E", a, L, {"tur": tr, "T_ilk": R[s]["w_index"][a], "T_son": R[s]["w_index"][b_], "aktif_hafta": b_ - a + 1})
            p["etur"] = tip
            sayfalar.append(p)
            kullan.add(s)
    # ---- KOL R
    Ls = [p["L"] for p in sayfalar if p["kol"] == "Y"]
    Rad: Dict[str, List[str]] = {}
    Rhaf: Dict[str, List[int]] = {}
    for pz in ("BIST", "ABD"):
        h = []
        for s in U[pz]:
            if s in kullan:
                continue
            M = R[s]["M"]; wi = R[s]["w_index"]
            ak = (M["YK6"] > 0) | (M["YK5"] > 0) | (M["SIKI"] > 0) | (M["GEVSEK"] > 0)
            c = [t for t in range(max(E["karar_min"], E["R_once"]), len(wi))
                 if _k3_aralik(wi[t]) and not ak[t - E["R_once"]:t + 1].any() and M["KV"][t] >= E["kv"] - YR.YR_ESIK["eps"]]
            if c:
                Rhaf[s] = c
                h.append(s)
        h = sorted(h)
        rng.shuffle(h)
        Rad[pz] = h
    aday_sayi["R"] = {pz: len(Rad[pz]) for pz in Rad}
    Rsec = _k3_tamamla(Rad, E["R_n"], "R")
    if sum(len(v) for v in Rsec.values()) < 2 * E["R_n"]:
        raise K3Dur("R kolu için yeterli hisse yok")
    for pz in ("BIST", "ABD"):
        for s in Rsec[pz]:
            t = rng.choice(Rhaf[s])
            L = rng.choice(Ls)
            if t - L + 1 < 0:
                raise K3Hata("R: pencere başı < 0")
            sayfalar.append(sayfa(s, "R", t, L, {"tur": "rastgele"}))
    rng.shuffle(sayfalar)
    for i, p in enumerate(sayfalar):
        p["sayfa"] = i + 1
    kol_sayi = {k: sum(1 for p in sayfalar if p["kol"] == k) for k in ("Y", "E", "R")}
    kol_pazar = {k: {pz: sum(1 for p in sayfalar if p["kol"] == k and p["pazar"] == pz) for pz in ("BIST", "ABD")} for k in ("Y", "E", "R")}
    for k in ("Y", "E", "R"):
        hs = [p["sembol"] for p in sayfalar if p["kol"] == k]
        if len(hs) != len(set(hs)):
            raise K3Hata(f"kol {k}: hisse başına en çok 1 kuralı bozuldu")
    if len({p["sembol"] for p in sayfalar if p["kol"] == "R"} & {p["sembol"] for p in sayfalar if p["kol"] != "R"}):
        raise K3Hata("R hissesi Y / E'de de var")
    Aj = {"surum": K3_SURUM, "tohum": E["tohum"], "kapilar_aktif": list(kap),
          "aciklama": "sayfa -> sembol, pazar, kol (E: etur E1 / E2), t, s, L, T, ölçüler, dönem. YALNIZ ana model açar.", "sayfalar": sayfalar}
    _k3_json(K3_ANAHTAR, Aj)
    sha = _k3_sha(K3_ANAHTAR)
    Lall = sorted(p["L"] for p in sayfalar)
    sonuc = {"uygun": U, "kapilar_aktif": list(kap), "donem": don, "donem_hisse": don_hisse, "aday_sayi": aday_sayi, "kol_sayi": kol_sayi,
             "kol_pazar": kol_pazar, "E_tur": {t_: sum(1 for p in sayfalar if p.get("etur") == t_) for t_ in ("E1", "E2")},
             "L_dagilim": {str(k): Lall.count(k) for k in sorted(set(Lall))}, "notlar": sorted(set(notlar)), "anahtar_sha256": sha,
             "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    _k3_pkl({"sonuc": sonuc, "R": {s: {"M": R[s]["M"], "w_index": R[s]["w_index"], "pazar": R[s]["pazar"]} for s in R}}, K3_KOS)
    log_k3.info("kos bitti: kol %s; E tür %s; L %s; not %s", kol_sayi, sonuc["E_tur"], sonuc["L_dagilim"], sonuc["notlar"])
    return sonuc


# ============================================================ 5) KESME
def _k3_kesik(g: pd.DataFrame, T: pd.Timestamp, t: int, kap: Sequence[str]) -> Dict[str, Any]:
    gk = BD.kes(g, T)
    if len(gk) and gk.index.max() > T:
        raise K3Hata("kesme başarısız")
    wk = YR.yr_haftalik(gk)
    if wk.index[-1] != T or len(wk) != t + 1:
        raise K3Hata(f"kesik haftalık seri uyuşmuyor ({wk.index[-1].date()} / {len(wk)} != {t + 1})")
    a = YR.yr_dizi(wk)
    kv = k3_kv(wk.index)
    k4 = YR.yr_karar(*a, p_list=(K3_E["p"], K3_E["p_gevsek"]))
    wb = BD.haftalik(BD.gunluk_gecerli(BD.kes(g, T)))
    bar_esit = (len(wb) == len(wk) and bool((wb.index == wk.index).all())
                and all(np.allclose(wk[x].to_numpy(float), wb[y].to_numpy(float), rtol=1e-10, atol=0)
                        for x, y in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C"))))
    gun = [x.toordinal() for x in wb.index]
    bag = k3_bagimsiz(gun, wb["O"].tolist(), wb["H"].tolist(), wb["L"].tolist(), wb["C"].tolist(), len(wb) - 1, kap)
    tup = lambda k: None if k is None else (int(k["s"]), int(k["L"]))   # noqa: E731
    return {"YK6": k3_karar(*a, kv, kap), "YK5": K2.k2_karar(*a), "SIKI": tup(k4[K3_E["p"]]), "GEVSEK": tup(k4[K3_E["p_gevsek"]]),
            "BAG": bag, "bar_esit": bar_esit}


def _k3_tam(R: Dict[str, Any], t: int) -> Dict[str, Optional[Tuple[int, int]]]:
    return {k: ((t - int(R["M"][k][t]) + 1, int(R["M"][k][t])) if R["M"][k][t] > 0 else None) for k in ("YK6", "YK5", "SIKI", "GEVSEK")}


def k3_kesme() -> Dict[str, Any]:
    E = K3_E
    kap = _k3_kapilar()
    K = pd.read_pickle(K3_KOS)
    if _k3_sha(K3_ANAHTAR) != K["sonuc"]["anahtar_sha256"]:
        raise K3Hata("anahtar sha256 kos sonucuyla uyuşmuyor")
    if tuple(K["sonuc"]["kapilar_aktif"]) != kap:
        raise K3Hata("kos ile insample aktif kapıları farklı")
    A = json.load(open(K3_ANAHTAR, encoding="utf-8"))["sayfalar"]
    X = pd.read_pickle(K3_FIYAT)
    t0 = time.time()
    out: Dict[str, Any] = {"i": {"karar": 0, "fark": 0, "dongu_fark": 0, "kosul_fark": 0, "bar_fark": 0},
                           "ii": {"hisse": [], "hafta": 0, "fark": 0, "vektor_fark": 0},
                           "iii": {"karar": 0, "fark": 0}, "iv": {"karar": 0, "fark": 0}, "ayrinti": []}

    def fk(b: str, s: str, T: Any, n: str) -> None:
        out["ayrinti"].append({"bolum": b, "sembol": s, "hafta": str(pd.Timestamp(T).date()), "neden": n})

    for p in A:
        s = p["sembol"]; g = X["veri"][s]; Rs = K["R"][s]
        wfull = YR.yr_haftalik(g)
        af = YR.yr_dizi(wfull); kvf = k3_kv(wfull.index)
        t = int(p["t"])
        if str(wfull.index[t].date()) != p["T"]:
            raise K3Hata("anahtar T haftası veriyle uyuşmuyor")
        ded = {"Y": ("YK6",), "E": ("SIKI", "YK5", "YK6"), "R": ("YK6", "YK5", "SIKI", "GEVSEK")}[p["kol"]]
        for tt in range(t - E["kesme_son"] + 1, t + 1):
            Tt = wfull.index[tt]
            kk = _k3_kesik(g, Tt, tt, kap)
            tam = _k3_tam(Rs, tt)
            if not kk["bar_esit"]:
                out["i"]["bar_fark"] += 1; fk("i-bar", s, Tt, "haftalık bar modül / bağımsız farklı")
            for q in ded:
                out["i"]["karar"] += 1
                if kk[q] != tam[q]:
                    out["i"]["fark"] += 1; fk("i", s, Tt, f"{q}: kesik {kk[q]} != tam {tam[q]}")
            kd = k3_karar(*af, kvf, kap, t=tt)
            if kd != tam["YK6"]:
                out["i"]["dongu_fark"] += 1; fk("i-dongu", s, Tt, f"YK6 tam döngü {kd} != vektör {tam['YK6']}")
            out["iv"]["karar"] += 1
            if kk["BAG"] != kk["YK6"]:
                out["iv"]["fark"] += 1; fk("iv", s, Tt, f"bağımsız {kk['BAG']} != YK6 {kk['YK6']}")
            if p["kol"] in ("Y", "E"):
                out["iii"]["karar"] += 1
                if k3_karar(*af, kvf, kap, t=tt, sizinti=E["sizinti"]) != kd:
                    out["iii"]["fark"] += 1
            pen = (int(p["s"]), int(p["L"]))
            if p["kol"] == "Y":
                if tt == t and kk["YK6"] != pen:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, f"Y: pencere {pen} != {kk['YK6']}")
                if tt == t - 1 and kk["YK6"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "Y: ▲'den önceki hafta YK6 var")
            elif p["kol"] == "E" and p.get("etur") == "E1":
                if tt == t and (kk["YK5"] != pen or kk["YK6"] is not None):
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, f"E1: YK5 {kk['YK5']} / YK6 {kk['YK6']}")
                if tt == t - 1 and kk["YK5"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "E1: ▲'den önceki hafta YK5 var")
            elif p["kol"] == "E":
                if tt == t and (kk["SIKI"] != pen or kk["YK5"] is not None or kk["YK6"] is not None):
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, f"E2: SIKI {kk['SIKI']} / YK5 {kk['YK5']} / YK6 {kk['YK6']}")
                if tt == t - 1 and kk["SIKI"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "E2: ▲'den önceki hafta SIKI var")
            else:
                if any(kk[q] is not None for q in ded) or kk["BAG"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "R: kontrol penceresinde kutu var")
        _k3_ilerleme(f"kesme i sayfa {p['sayfa']} tamam")
    rng2 = random.Random(E["tohum"] + 1)
    U = K["sonuc"]["uygun"]
    for pz in ("BIST", "ABD"):
        for s in rng2.sample(sorted(U[pz]), E["kesme_ii_n"]):
            g = X["veri"][s]; Rs = K["R"][s]
            wfull = YR.yr_haftalik(g); af = YR.yr_dizi(wfull); kvf = k3_kv(wfull.index)
            for tt in range(YR.YR_ESIK["yuru_bas"], len(wfull)):
                Tt = wfull.index[tt]
                wk = YR.yr_haftalik(BD.kes(g, Tt))
                if wk.index[-1] != Tt or len(wk) != tt + 1:
                    raise K3Hata("ii: kesik seri uyuşmuyor")
                kk = k3_karar(*YR.yr_dizi(wk), k3_kv(wk.index), kap)
                tam = _k3_tam(Rs, tt)["YK6"]
                out["ii"]["hafta"] += 1
                if kk != tam:
                    out["ii"]["fark"] += 1; fk("ii", s, Tt, f"kesik {kk} != tam {tam}")
                if k3_karar(*af, kvf, kap, t=tt) != tam:
                    out["ii"]["vektor_fark"] += 1
                out["iii"]["karar"] += 1
                if k3_karar(*af, kvf, kap, t=tt, sizinti=E["sizinti"]) != tam:
                    out["iii"]["fark"] += 1
            out["ii"]["hisse"].append(pz)
            _k3_ilerleme(f"kesme ii {pz} ({time.time() - t0:.0f} sn)")
    out["ii"]["hisse_sayi"] = {pz: out["ii"]["hisse"].count(pz) for pz in ("BIST", "ABD")}
    out["gecti"] = bool(out["i"]["fark"] == 0 and out["i"]["dongu_fark"] == 0 and out["i"]["kosul_fark"] == 0 and out["i"]["bar_fark"] == 0
                        and out["ii"]["fark"] == 0 and out["ii"]["vektor_fark"] == 0 and out["iii"]["fark"] > 0 and out["iv"]["fark"] == 0
                        and len(out["ii"]["hisse"]) >= 8)
    out["anahtar_sha256"] = K["sonuc"]["anahtar_sha256"]
    out["sure_sn"] = round(time.time() - t0, 1)
    out["zaman"] = pd.Timestamp.now(tz="UTC").isoformat()
    _k3_json(K3_KESME, out)
    log_k3.info("kesme: i %s; ii %s; iii %s; iv %s; GEÇTİ=%s", out["i"], {k: v for k, v in out["ii"].items() if k != "hisse"}, out["iii"],
                out["iv"], out["gecti"])
    if not out["gecti"]:
        raise K3Hata(f"kesme GEÇMEDİ ({len(out['ayrinti'])} fark; ayrıntı {K3_KESME}); PDF üretilmez")
    return out


# ============================================================ 6) PDF + levha + rapor
def k3_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=KS.KS_E["sayfa_inc"])
    sat = [
        ("Küçük mum kutusu: kör onay seti 3", True),
        ("", False),
        (f"{K3_E['sayfa_n']} sayfa; hepsi kural yazılırken bakılmamış yeni hisseler.", False),
        ("Hisse adı, pazar, tarih ve gerçek fiyat yok (son hafta kapanışı = 100).", False),
        ("Sonrası yok: her grafik kodun o hafta gördüğü kadar; sağ uç o hafta.", False),
        ("", False),
        ("Soru: Çerçevedeki bölge senin aradığın kutu mu?", True),
        ("İşaret: sayfa numarasına ✓ ya da ✗ (istersen tek kelime neden).", False),
        ("İşareti grafiğin üstüne büyükçe çizmen yeter.", False),
        ("Çerçeve yanlış yerdeyse doğru yeri çiz.", False),
        ("Bazı sayfalarda çerçeve bilerek rastgele yere ya da", False),
        ("eski kuralın kutusuna kondu.", False),
        ("", False),
        ("Tespit denemesi; getiri / isabet yok; karar senin.", True),
    ]
    y = 0.86
    for m, kalin in sat:
        fig.text(0.07, y, m, ha="left", va="top", fontsize=13 if kalin else 12, fontweight="bold" if kalin else "normal")
        y -= 0.052
    return fig


def k3_levha(pdf: str, n_sayfa: int) -> List[str]:
    from PIL import Image
    kl = os.path.join(K3_KOR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(K3_KOR):
        if f.startswith("kor3_levha_") and f.endswith(".png"):
            os.remove(os.path.join(K3_KOR, f))
    dpi = int(round(KS.KS_E["levha_uzun"] / 2 / KS.KS_E["sayfa_inc"][1]))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", "2", "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise K3Hata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    if len(S) != n_sayfa:
        raise K3Hata(f"levha: {len(S)} sayfa PNG ({n_sayfa} bekleniyor)")
    out = []
    for i in range(0, len(S), K3_E["levha_n"]):
        im = [Image.open(x) for x in S[i:i + K3_E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(K3_KOR, f"kor3_levha_{i // K3_E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def k3_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    KZ = _k3_oku(K3_KESME)
    if not KZ or not KZ.get("gecti"):
        raise K3Hata("önce `kesme` (EXIT 0)")
    sha = _k3_sha(K3_ANAHTAR)
    if sha != KZ["anahtar_sha256"]:
        raise K3Hata("anahtar kesme denetiminden sonra değişmiş")
    A = sorted(json.load(open(K3_ANAHTAR, encoding="utf-8"))["sayfalar"], key=lambda p: p["sayfa"])
    X = pd.read_pickle(K3_FIYAT)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    meta: Dict[str, Any] = {"sayfa": [], "gosterilen_hafta": []}
    gec = K3_PDF + ".yaziliyor.pdf"
    with PdfPages(gec, metadata={"Title": "Kör onay seti 3", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}) as pp:
        f = k3_kapak(plt); pp.savefig(f); plt.close(f)
        for p in A:
            T = pd.Timestamp(p["T"])
            gk = BD.kes(X["veri"][p["sembol"]], T)
            wk = YR.yr_haftalik(gk)
            if wk.index[-1] != T or len(wk) != int(p["t"]) + 1 or gk.index.max() > T:
                raise K3Hata("sayfa verisi kesmesi uyuşmuyor")
            wk = wk.iloc[max(0, len(wk) - KS.KS_E["goster_n"]):].copy()
            f = KS.ks_sayfa_ciz(plt, p["sayfa"], wk, int(p["L"]))
            pp.savefig(f); plt.close(f)
            meta["sayfa"].append(p["sayfa"]); meta["gosterilen_hafta"].append(len(wk))
    os.replace(gec, K3_PDF)
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", K3_PDF], capture_output=True, text=True).stdout).group(1))
    if npg != len(A) + 1:
        raise K3Hata(f"PDF {npg} sayfa ({len(A) + 1} bekleniyor)")
    tar = KS.ks_metin_tara(K3_PDF)
    lev = k3_levha(K3_PDF, len(A))
    meta.update({"pdf_sayfa": npg, "pdf_mb": round(os.path.getsize(K3_PDF) / 1e6, 2), "pdf_sha256": _k3_sha(K3_PDF),
                 "tarama": {k: v for k, v in tar.items() if not k.startswith("_")}, "levha": [os.path.basename(x) for x in lev],
                 "anahtar_sha256": sha, "kisa_sayfa": int(sum(1 for n in meta["gosterilen_hafta"] if n < KS.KS_E["goster_n"])),
                 "zaman": pd.Timestamp.now(tz="UTC").isoformat()})
    _k3_json(K3_PDF_META, meta)
    if not tar["temiz"]:
        raise K3Hata(f"PDF metin taraması TEMİZ DEĞİL: {tar['bulgu_sayi']} / sembol {tar['sembol_sayi']}")
    yasak = _k3_git_yasak()
    if yasak:
        raise K3Hata(f"yasak dosyalar değişmiş: {yasak}")
    _k3_yaz(K3_RAPOR, k3_rapor())
    log_k3.info("pdf: %d sayfa, %.2f MB, levha %d, tarama temiz", npg, meta["pdf_mb"], len(lev))
    return meta


def _f(x: Any, n: int = 2, isaret: bool = False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    s = f"{x:+.{n}f}" if isaret else f"{x:.{n}f}"
    return s.replace(".", ",")


def _yz(x: float) -> str:
    return f"%{100 * x:.2f}".replace(".", ",")


def _k3_insample_md(I: Dict[str, Any]) -> List[str]:
    ev = lambda v: "geçer" if v else "KALIR"   # noqa: E731
    s = ["### Düşürme kuralı (set 1'in ✓ S sayfaları, kendi pencereleri)", "",
         "| sayfa | GERI_ALMA | KARSITLIK | ONCE8_S | KV payı | KD | KB | KC | KV |", "|---|---|---|---|---|---|---|---|---|"]
    for r in I["onay_s1"]:
        s.append(f"| {r['sayfa']} | {_f(r['GERI_ALMA'])} | {_f(r['KARSITLIK'])} | {_f(r['ONCE8_S'], 2, True)} | {_f(r['KV_PAY'])} | "
                 + " | ".join(ev(r[f'{k}_gecer']) for k in K3_KAPILAR_TUM) + " |")
    dus = I["dusen"]
    s += ["", "Düşen kapı: " + ("; ".join(f"{k} (sayfa {', '.join(map(str, v))})" for k, v in dus.items()) if dus else "YOK")
          + f". YK6'da aktif kapılar: YK5 + {' + '.join(I['kapilar_aktif']) or '-'}.",
          f"Döngü / vektör (120 hisse, bütün karar haftaları): {I['dongu_vektor']['karar']} karar, fark {I['dongu_vektor']['fark']}.", ""]
    for ad, T, C, baslik in (("a", I["a"], I["a_capraz"], "(a) Set 1'in 32 sayfası (etiket = Cemal'in işareti; kol S = YK4 SIKI, G = yalnız GEVŞEK, R = rastgele)"),
                             ("b", I["b"], I["b_capraz"], "(b) Set 2'nin 28 sayfası (etiket = ANA MODELİN GÖZÜ, Cemal'in onayı DEĞİL; kol Y = YK5, E = YK4 geçer YK5 eler, R = rastgele)")):
        s += [f"### {baslik}", "", "| sayfa | kol | etiket | L | GERI_ALMA | KARSITLIK | ONCE8_S | KV payı | KD | KB | KC | KV | YK6 t'de | YK6 L |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in T:
            s.append(f"| {r['sayfa']} | {r['kol']} | {r['etiket']} | {r['L']} | {_f(r['GERI_ALMA'])} | {_f(r['KARSITLIK'])} | "
                     f"{_f(r['ONCE8_S'], 2, True)} | {_f(r['KV_PAY'])} | " + " | ".join(ev(r[f'{k}_gecer']) for k in K3_KAPILAR_TUM)
                     + f" | {'aktif' if r['yk6_t_aktif'] else '-'} | {r['yk6_L'] or '-'} |")
        s += ["", "Çapraz tablo (kol x etiket: sayfa sayısı / YK6 t'de aktif):", "", "| kol | etiket | sayfa | YK6 aktif |", "|---|---|---|---|"]
        for r in C:
            s.append(f"| {r['kol']} | {r['etiket']} | {r['n']} | {r['yk6_aktif']} |")
        s.append("")
    s += ["### (c) Sıklık (▲ 2016-01-01 .. 2026-05-29; aktif pay t >= 60)", "",
          "| küme | pazar | hisse | YK6 dönem | dönemli hisse | aktif hafta payı (aralık) | aktif hafta payı (bütün karar haftaları) |",
          "|---|---|---|---|---|---|---|"]
    for k, r in I["c"].items():
        kn, pz = k.split("|")
        s.append(f"| {kn} | {pz} | {r['hisse']} | {r['donem']} | {r['donem_hisse']} | {_yz(r['aktif_pay_aralik'])} | {_yz(r['aktif_pay_tum'])} |")
    k = I["karistirma"]
    s += ["", f"Karıştırılmış seri (120 hisse; yr_rastgele yöntemi, 200 tekrar; KV gerçek tarihlerden): YK6 aktif pay ortalama {_yz(k['ort'])} "
          f"[%5 {_yz(k['q05'])} .. %95 {_yz(k['q95'])}]; gerçek {_yz(I['c']['Toplam|Toplam']['aktif_pay_tum'])}; karıştırılmış >= gerçek payı {_f(k['ust_oran'])}.",
          f"Set 1 ✓ S sayfaları (2, 13, 16, 19) YK6'da t'de aktif: {'EVET' if I['onay_hepsi_aktif'] else 'HAYIR'}."]
    return s


def _k3_kesme_md(KZ: Dict[str, Any]) -> List[str]:
    i, ii, iii, iv = KZ["i"], KZ["ii"], KZ["iii"], KZ["iv"]
    return [f"- (i) sayfa başına son 10 hafta, fiziksel kesik veriden karar = tam koşu kararı (Y: YK6; E: YK4 SIKI + YK5 + YK6; R: dördü): "
            f"{i['karar']} karar, fark {i['fark']}; tam veride döngü / vektör YK6 fark {i['dongu_fark']}; koşul ihlali {i['kosul_fark']}; "
            f"kesik haftalık bar modül / bağımsız haftalama farkı {i['bar_fark']}.",
            f"- (ii) tohumlu {len(ii['hisse'])} hisse (BIST {ii['hisse_sayi']['BIST']}, ABD {ii['hisse_sayi']['ABD']}), bütün karar haftaları "
            f"({ii['hafta']}): YK6 kesik = tam fark {ii['fark']}; döngü / vektör fark {ii['vektor_fark']}.",
            f"- (iii) bilerek sızıntılı kopya (YON ve P'ye 4 hafta gelecek): {iii['karar']} karar, fark {iii['fark']} (> 0 olmalı).",
            f"- (iv) bağımsız YK6 yazımı (düz Python + bağımsız haftalama; KV tarihleri kendisi sayar; k2_ / k3_ / yr_ / kb_ karar işlevleri "
            f"çağrılmaz): {iv['karar']} karar, fark {iv['fark']}.",
            f"- Sonuç: {'GEÇTİ' if KZ['gecti'] else 'GEÇMEDİ'} ({KZ['sure_sn']:.0f} sn)."]


def _k3_kos_md(K: Dict[str, Any]) -> List[str]:
    s = ["| Pazar | YK6 dönem (hisse) | YK5 dönem (hisse) | YK4 SIKI dönem (hisse) | YK4 GEVŞEK dönem (hisse) |", "|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        s.append(f"| {pz} | " + " | ".join(f"{K['donem'][pz][k]} ({K['donem_hisse'][pz][k]})" for k in ("YK6", "YK5", "SIKI", "GEVSEK")) + " |")
    a = K["aday_sayi"]
    s += ["", f"Aday hisse: Y BIST {a['Y_BIST']} / ABD {a['Y_ABD']}; E BIST E1 {a['E_BIST']['E1']}, E2 {a['E_BIST']['E2']} / ABD E1 "
          f"{a['E_ABD']['E1']}, E2 {a['E_ABD']['E2']}; R BIST {a['R']['BIST']} / ABD {a['R']['ABD']}.", "",
          "| Kol | Sayfa | BIST | ABD |", "|---|---|---|---|"]
    ad = {"Y": "Y (YK6 kutusu, ▲ haftası)", "E": "E (YK5 geçer, YK6 eler; yedek YK4 SIKI)", "R": "R (kontrol: kutusuz rastgele pencere, KV geçer)"}
    for k in ("Y", "E", "R"):
        s.append(f"| {ad[k]} | {K['kol_sayi'][k]} | {K['kol_pazar'][k]['BIST']} | {K['kol_pazar'][k]['ABD']} |")
    s += ["", f"E kolunun türü: E1 (YK5 kutusu) {K['E_tur']['E1']}, E2 (YK4 SIKI yedeği) {K['E_tur']['E2']}.",
          f"Toplam {sum(K['kol_sayi'].values())} sayfa, tohumla karıştırıldı. L dağılımı (bütün sayfalar; kol ayrımı verilmez): "
          + ", ".join(f"L {k}: {v}" for k, v in K["L_dagilim"].items()) + ".",
          f"Seçim notları: {'; '.join(K['notlar']) or 'yok'}.", f"Anahtar: KM_SCR/kor3/anahtar_kor3.json (sha256 `{K['anahtar_sha256']}`)."]
    return s


def k3_rapor() -> str:
    I = _k3_oku(K3_INSAMPLE); oz = _k3_oku(K3_INDIR); KZ = _k3_oku(K3_KESME); M = _k3_oku(K3_PDF_META)
    K = pd.read_pickle(K3_KOS)["sonuc"]
    s = [f"# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 3 (YK6 ADAYI) - seçim günlüğü ({K3_ETIKET})", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_kor_set3.py ({K3_SURUM}). İş tanımı: KUCUK_MUM_KOR_SET3_IS_TANIMI_2026-12-06.md (9cea87a). "
         "Ön kayıt + kontrol: KUCUK_MUM_KOR_SET3_KONTROL.md. YK6 = YK5 + KD (GERI_ALMA <= 0,50) + KB (KARSITLIK <= 0,75) + KC (ONCE8_S "
         ">= -2,00) + KV (geçerli bar payı >= 0,90), düşürme kuralından sonra aktif kapılar: " + " + ".join(I["kapilar_aktif"]) + ".", "",
         "TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Set 3'ün sayfa -> kol -> hisse eşlemesi yalnız KM_SCR/kor3/anahtar_kor3.json'da; "
         "bu raporda yalnız kol başına sayılar ve bütün sayfaların L dağılımı var.", "", "## 1. In-sample (set 1 ve set 2; anahtarları açık)", ""]
    s += _k3_insample_md(I) + ["", "## 2. Hisse seçimi", ""]
    d = oz["dislama"]
    s.append(f"- Havuz: BIST {oz['havuz']['BIST']}, ABD {oz['havuz']['ABD']}. Dışlama kaynakları (ad): "
             + ", ".join(f"{k} {v}" for k, v in d["kaynak_sayi"].items()) + f"; birleşik {d['toplam']}; havuzda düşen BIST "
             f"{d['havuzda']['BIST']}, ABD {d['havuzda']['ABD']}. Set 1'de denenen: BIST {d['denenen_pazar']['set1']['BIST']}, ABD "
             f"{d['denenen_pazar']['set1']['ABD']}; set 2'de denenen: BIST {d['denenen_pazar']['set2']['BIST']}, ABD {d['denenen_pazar']['set2']['ABD']}.")
    s.append(f"- Dışlama sonrası (tohum {oz['tohum']}): BIST {oz['dislama_sonrasi']['BIST']}, ABD {oz['dislama_sonrasi']['ABD']} "
             f"(beklenen ~{K3_HAVUZ_BEKLENEN['BIST']} / ~{K3_HAVUZ_BEKLENEN['ABD']}; %10 içinde).")
    s += ["", "| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |", "|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        x = oz["pazar"][pz]
        s.append(f"| {pz} | {x['deneme']} | {x['basari']} | %{100 * x['basari_pay']:.1f} | {x['uygun']} |")
    s += ["", "## 3. Dönemler ve kollar (210 hisse; ▲ 2016-01-01 .. 2026-05-29)", ""] + _k3_kos_md(K) + ["", "## 4. Kesme denetimi", ""]
    s += _k3_kesme_md(KZ)
    if M:
        tar = M["tarama"]
        s += ["", "## 5. PDF", "",
              f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_{K3_ETIKET}.pdf: {M['pdf_sayfa']} sayfa (kapak + {M['pdf_sayfa'] - 1}), {M['pdf_mb']} MB; sha256 `{M['pdf_sha256']}`.",
              f"- Sayfa biçimi set 1 / 2 ile aynı (kucuk_mum_kor_set.ks_sayfa_ciz); veri sayfa haftasının Cuma'sında fiziksel kesik; 104 haftadan kısa geçmişli sayfa: {M['kisa_sayfa']}.",
              f"- Metin taraması: havuz sembolü {tar['sembol_sayi']}; " + ", ".join(f"{k} {v}" for k, v in tar["bulgu_sayi"].items())
              + f": {'TEMİZ' if tar['temiz'] else 'TEMİZ DEĞİL'}.",
              f"- Levhalar: KM_SCR/kor3/kor3_levha_01..{len(M['levha']):02d}.png (4 sayfa / levha).",
              "- Kapak: set 2 kapağı; yalnız başlık 'kör onay seti 3'."]
    s += ["", "## 6. Karar ölçütü (iş tanımı §4; değişmez)", "",
          "- Y kolunda ✓ >= 13 / 16 (n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK6); değilse GEÇERSİZ, sonrası ölçülmez.",
          "- R kolunda ✓ >= 2 / 4 -> set ÖLÇÜLEMEDİ. E kolu bilgi: ✓ >= 4 / 8 -> yeni kapılar dar. İşaretsiz sayfa ✓ sayılmaz.",
          "- Ana model levhalara anahtar açılmadan bakar, ön etiketini commit eder; Y'nin yarıdan fazlası gözünde KUTU değilse set gönderilmez.", "",
          "## 7. Sınırlar", "", "- Düzeltilmiş fiyat indirildiği günün çarpanlarını taşır. Havuz bugünün listeleri (hayatta kalma).",
          "- 28 sayfa küçük örneklemdir; sonuç ölçüte göre okunur. Set 2 tablosundaki etiket ana modelin gözüdür, Cemal'in onayı değildir.",
          "- kucuk_mum_kor_set2 içe aktarılırken kendi günlük klasörlerini KM_SCR altında açar (KM_SCR/kor2, KM_SCR/kor; yalnız günlük).", "",
          "## KONTROL LİSTESİ", ""]
    for m in open(K3_KONTROL, encoding="utf-8").read().splitlines():
        if m.startswith("| K") or m.startswith("|---"):
            s.append(m)
    s += ["", "## HATA", ""] + ([f"- {h}" for h in K3_HATA] or ["- Yok (kodda kayıtlı)."])
    return "\n".join(s) + "\n"


def k3_bitti(durdu: Optional[str] = None) -> str:
    G = _k3_oku(K3_GUNLUK) or []
    I = _k3_oku(K3_INSAMPLE); oz = _k3_oku(K3_INDIR); KZ = _k3_oku(K3_KESME); M = _k3_oku(K3_PDF_META)
    K = pd.read_pickle(K3_KOS)["sonuc"] if os.path.exists(K3_KOS) else None
    s = [f"# {'DURDU: ' + durdu if durdu else 'BITTI_KOR3'} ({K3_SURUM})", ""]
    if I:
        s += ["## In-sample", ""] + _k3_insample_md(I) + [""]
    if oz:
        s += ["## Havuz ve indirme", "",
              f"- Dışlama sonrası havuz: BIST {oz['dislama_sonrasi']['BIST']}, ABD {oz['dislama_sonrasi']['ABD']} (beklenen ~384 / ~1.113).",
              *[f"- {pz}: deneme {oz['pazar'][pz]['deneme']}, başarılı {oz['pazar'][pz]['basari']} (%{100 * oz['pazar'][pz]['basari_pay']:.1f}), "
                f"uygun {oz['pazar'][pz]['uygun']}." for pz in ("BIST", "ABD") if pz in oz.get("pazar", {})], ""]
    if K:
        s += ["## Dönemler ve kol başına sayfa", ""] + _k3_kos_md(K) + [""]
    if KZ:
        s += ["## Kesme", ""] + _k3_kesme_md(KZ) + [""]
    if M:
        s += ["## PDF", "", f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_{K3_ETIKET}.pdf ({M['pdf_sayfa']} sayfa, {M['pdf_mb']} MB); metin taraması "
              f"{'TEMİZ' if M['tarama']['temiz'] else 'TEMİZ DEĞİL'}; levha {len(M['levha'])} (KM_SCR/kor3/kor3_levha_NN.png).",
              f"- Rapor: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET3_{K3_ETIKET}.md", ""]
    s += ["## KONTROL LİSTESİ", "", "KUCUK_MUM_KOR_SET3_KONTROL.md (koddan ve indirmeden önce yazıldı): K1-K4, K6-K13 EVET; K5, K14 UYGULANMAZ; "
          "`kos` kontrol kapısından geçti" + (" (koşmadıysa: DURDU)." if durdu else "."),
          f"Yasak dosyalar: {'değişmedi' if not _k3_git_yasak() else 'DEĞİŞMİŞ'} (git status).", "", "## HATA", ""] + \
         ([f"- {h}" for h in K3_HATA] or ["- Yok (kodda kayıtlı)."])
    s += ["", "## Komutlar ve EXIT", ""] + [f"- {g['zaman'][:19]} `{g['komut']}` EXIT {g['exit']}" + (f" ({g['not']})" if g.get("not") else "") for g in G]
    s += ["- Getiri / isabet / sonrası hesaplanmadı; set 3 sayfa-kol eşlemesi bu dosyada yok."]
    metin = "\n".join(s) + "\n"
    _k3_yaz(K3_BITTI, metin)
    return metin


# ============================================================ 7) çakışma kapısı + ana
def _cakisma_kontrol_k3(_once=_CK_ONCE_K3, _dosya="kucuk_mum_kor_set3.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_K3", {})
    atla = ("_CK_ONCE_K3", "_CK_KAYIT_K3", "_cakisma_kontrol_k3", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "math", "re", "time", "random", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Sequence", "Tuple", "KS", "YR", "BD", "KB", "K2", "KMH", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_k3()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=K3_SURUM)
    ap.add_argument("komut", choices=["insample", "indir", "kos", "kesme", "pdf"])
    a = ap.parse_args()
    try:
        {"insample": k3_insample, "indir": k3_indir, "kos": k3_kos, "kesme": k3_kesme, "pdf": k3_pdf}[a.komut]()
        _k3_gunluk(a.komut, 0)
        if a.komut == "pdf":
            k3_bitti()
    except (K3Dur, K2.K2Dur) as ex:
        log_k3.error("DUR (%s): %s", a.komut, ex)
        _k3_gunluk(a.komut, 2, f"DUR: {ex}")
        k3_bitti(durdu=str(ex))
        sys.exit(2)
    except Exception as ex:
        log_k3.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        try:
            _k3_gunluk(a.komut, 1, str(ex))
        except Exception:
            pass
        sys.exit(1)
