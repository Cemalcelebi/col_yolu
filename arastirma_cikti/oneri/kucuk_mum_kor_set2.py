# -*- coding: utf-8 -*-
"""
kucuk_mum_kor_set2.py - KÜÇÜK MUM KUTUSU: KÖR ONAY SETİ 2 (dedektör YK5 ADAYI) - 6 Aralık 2026 gece

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_IS_TANIMI_2026-12-06.md (77450d3)
Ön kayıt + kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_KONTROL.md (`kos` başında IZ_KARNE.ik_kontrol_kapisi).

YK5 = YK4 SIKI (G1, G2' 0,75, G4 gövde 2,50, G5 +1,00) + KS (YON_S >= -0,50) + KI (DUSUS_S > 0 ve YUK_S / DUSUS_S <= 0,25).
Mevcut modüller DEĞİŞMEZ, yalnız içe aktarılır: kucuk_mum_yuruyen (haftalama, yr_karar / yr_matris YK4, yükseklik), kucuk_mum_kor_set
(havuz, dışlama a-d, Yahoo adı, sayfa çizimi, metin taraması), kucuk_mum_kor_betim (anahtar ölçüleri kb_olcu), kucuk_mum_kesme_denetim
(kes, bağımsız haftalama).

Komutlar (KM_SCR=<scratchpad>/oneri_kor2 zorunlu; yeni dosyalar KM_SCR/kor2/ altında; eski kök <scratchpad>/oneri_kor yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_kor_set2.py insample   eski 40 hisse: YK5 dönemleri, karıştırılmış seri, kör set 1 S sayfaları (✓ aktif değilse DUR)
  python arastirma_cikti/oneri/kucuk_mum_kor_set2.py indir      tohum 20261207; pazar başına 40 yeni uygun hisse
  python arastirma_cikti/oneri/kucuk_mum_kor_set2.py kos        kontrol kapısı -> YK5 / YK4 dönemleri -> 28 sayfa seçimi -> anahtar
  python arastirma_cikti/oneri/kucuk_mum_kor_set2.py kesme      (i) - (iv) kesme ve bağımsız yazım denetimi (EXIT 0 şart)
  python arastirma_cikti/oneri/kucuk_mum_kor_set2.py pdf        kapak + sayfalar, metin taraması, 7 levha, rapor, BITTI_KOR2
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
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_K2 = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _K2_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _K2_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kor_set2.py"))
K2_KLASOR = os.path.dirname(_K2_DOSYA)
K2_KOK = os.path.dirname(os.path.dirname(K2_KLASOR))
for _p in (K2_KOK, K2_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
K2_SCR = os.environ.get("KM_SCR", "").strip()
if not K2_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için YENİ kök: <scratchpad>/oneri_kor2)")
K2_SCR = os.path.abspath(K2_SCR)
K2_ESKI = os.path.join(os.path.dirname(K2_SCR), "oneri_kor")
if os.path.normpath(K2_SCR) in (os.path.normpath(K2_ESKI), os.path.normpath(os.path.join(os.path.dirname(K2_SCR), "oneri"))):
    raise RuntimeError("KM_SCR eski bir köke işaret ediyor; bu iş yalnız oneri_kor2 köküne yazar")
os.environ["KM_SCR"] = K2_SCR

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kesme_denetim as BD      # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur; kb_olcu)

KMH = YR.KMH
K2_SURUM = "kucuk_mum_kor_set2 1.0 (2026-12-06)"
K2_ETIKET = "2026-12-06"
K2_KOR = os.path.join(K2_SCR, "kor2")
os.makedirs(K2_KOR, exist_ok=True)
K2_KONTROL = os.path.join(K2_KLASOR, "KUCUK_MUM_KOR_SET2_KONTROL.md")
K2_RAPOR = os.path.join(K2_KLASOR, f"KUCUK_MUM_KOR_SET2_{K2_ETIKET}.md")
K2_PDF = os.path.join(K2_KLASOR, f"KUCUK_MUM_KOR_SET2_{K2_ETIKET}.pdf")
K2_FIYAT = os.path.join(K2_KOR, "fiyat_kor2.pkl")
K2_INDIR = os.path.join(K2_KOR, "indir_durum2.json")
K2_ILERLEME = os.path.join(K2_KOR, "ilerleme2.txt")
K2_INSAMPLE = os.path.join(K2_KOR, "insample.json")
K2_KOS = os.path.join(K2_KOR, "kos_sonuc2.pkl")
K2_ANAHTAR = os.path.join(K2_KOR, "anahtar_kor2.json")
K2_KESME = os.path.join(K2_KOR, "kesme_sonuc2.json")
K2_PDF_META = os.path.join(K2_KOR, "pdf_meta2.json")
K2_GUNLUK = os.path.join(K2_KOR, "komut_gunlugu2.json")
K2_BITTI = os.path.join(K2_KOR, "BITTI_KOR2.md")
K2_ESKI_KOR = os.path.join(K2_ESKI, "kor")       # yalnız okunur
K2_ORNEK = os.path.join(K2_KLASOR, "kucuk_mum_ornekler.json")

# ---------------------------------------------------------------- SABİTLER (iş tanımı; sonuca göre DEĞİŞMEZ)
K2_E: Dict[str, Any] = {
    "tohum": 20261207, "veri_bas": "2013-01-01", "veri_son": "2026-12-04", "uygun_son": "2026-05-29", "uygun_hafta": 261,
    "hedef": 40, "basari_min": 0.80, "ara_bas": "2016-01-01", "ara_son": "2026-05-29",
    "p": 0.75, "p_gevsek": 1.00, "ks": -0.50, "ki": 0.25, "n_104": 104, "tepe_min": 52,
    "Y_n": 8, "E_n": 4, "R_n": 2, "Y_min": 12, "ikinci_aralik": 104, "E_pay": 13, "R_once": 13, "karar_min": 60,
    "kesme_son": 10, "kesme_ii_n": 4, "sizinti": 4, "levha_n": 4, "sayfa_n": 28,
}
K2_HAVUZ_BEKLENEN = {"BIST": 445, "ABD": 1158}
K2_ONAY_S1 = (2, 13, 16, 19)                    # kör set 1'in ✓ S sayfaları (iş tanımı §3.1)
K2_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py"]
K2_HATA: List[str] = []          # koşuda bulunan hatalar (rapora 'HATA'; ana model IK_HATA'ya işler)

log_k2 = logging.getLogger("kucuk_mum_kor_set2")
if not log_k2.handlers:
    log_k2.setLevel(logging.INFO)
    log_k2.propagate = False
    _fmt_k2 = logging.Formatter("%(asctime)s %(levelname)s k2: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(K2_KOR, "kor_set2.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_k2)
        log_k2.addHandler(_h)


class K2Hata(RuntimeError):
    pass


class K2Dur(RuntimeError):
    """İş tanımındaki DUR koşulu (BITTI_KOR2 'DURDU: <neden>' ile yazılır)."""


# ============================================================ 0) YARDIMCI
def _k2_ser(x: Any) -> Any:
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return x.date().isoformat()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


def _k2_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=_k2_ser)
    os.replace(gec, yol)


def _k2_pkl(obj: Any, yol: str) -> None:
    gec = yol + ".yaziliyor"
    pd.to_pickle(obj, gec)
    os.replace(gec, yol)


def _k2_yaz(yol: str, metin: str) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _k2_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _k2_ilerleme(m: str) -> None:
    with open(K2_ILERLEME, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {m}\n")


def _k2_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(K2_GUNLUK, encoding="utf-8")) if os.path.exists(K2_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:400]})
    _k2_json(K2_GUNLUK, G)


def _k2_aralik(T: Any) -> bool:
    return pd.Timestamp(K2_E["ara_bas"]) <= pd.Timestamp(T) <= pd.Timestamp(K2_E["ara_son"])


def _k2_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + K2_YASAK, cwd=K2_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=K2_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if "_IS_TANIMI_" in x and not x.startswith("??")]
    return deg


def _k2_donem(M: np.ndarray) -> List[Tuple[int, int]]:
    D, t = [], 0
    while t < len(M):
        if M[t] > 0:
            u = t
            while u + 1 < len(M) and M[u + 1] > 0:
                u += 1
            D.append((t, u))
            t = u + 1
        else:
            t += 1
    return D


# ============================================================ 1) DEDEKTÖR YK5 (döngü + vektör)
def k2_karar(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, t: Optional[int] = None,
             sizinti: int = 0) -> Optional[Tuple[int, int]]:
    """YK5 DÖNGÜ kararı: t haftasında YK4 SIKI (G3 yerine KS) + KI'yı geçen EN UZUN pencere (s, L); yoksa None.
    sizinti > 0 YALNIZ `kesme` (iii): YON = ln(C[t + sizinti] / O_s), P = C[s : t + 1 + sizinti] (bilerek geleceğe bakar)."""
    E, E2 = YR.YR_ESIK, K2_E
    t = len(b) - 1 if t is None else t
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
        dus = math.log(float(hp.max()) / float(np.median(C[s:t + 1 + sizinti])))
        if not (dus > 0 and yuk <= E2["ki"] * dus + E["eps"]):                                       # KI (S sadeleşir)
            continue
        win = b[s:t + 1]
        es = E2["p"] * S + E["eps"]
        if win[0] > es:
            continue
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        if L - int((win <= es).sum()) <= izin:
            return (s, L)
    return None


def k2_matris(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray) -> np.ndarray:
    """YK5 VEKTÖR sürümü: her t için en uzun geçen L (0 = yok); t < 52 sıfır. `insample` ve `kesme` döngüyle birebir denetler."""
    from numpy.lib.stride_tricks import sliding_window_view
    E, E2 = YR.YR_ESIK, K2_E
    n = len(b)
    U, A = np.maximum(O, C), np.minimum(O, C)
    RM = pd.Series(b).rolling(E["ref_n"], min_periods=E["ref_min"]).median().to_numpy()
    TP = pd.Series(H).rolling(E2["n_104"], min_periods=E2["tepe_min"]).max().to_numpy()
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
            yuk = (sliding_window_view(U, L).max(1) - sliding_window_view(A, L).min(1)) / np.median(sliding_window_view(C, L), axis=1)
            g4 = yuk <= YR.YR_YUK_ESIK * S + E["eps"]
            dus = np.log(tp / np.median(sliding_window_view(C, L), axis=1))
            gki = np.isfinite(dus) & (dus > 0) & (yuk <= E2["ki"] * dus + E["eps"])
            es = E2["p"] * S + E["eps"]
            ks = (W <= es[:, None]).sum(1)
            izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
            ok = ok_s & g35 & g4 & gki & (W[:, 0] <= es) & ((L - ks) <= izin)
        best[t[ok]] = L
    best[:E["yuru_bas"]] = 0
    return best


def k2_bagimsiz(O: List[float], H: List[float], Lo: List[float], C: List[float], t: int) -> Optional[Tuple[int, int]]:
    """BAĞIMSIZ YK5 (iş tanımı §2'den ikinci yazım; düz Python listeleri; yr_ / kb_ / k2_karar çağrılmaz).
    b = (H - L) / C; S = pencere başından önceki en çok 156 haftanın b ortancası (en az 52); küçük = b <= 0,75 S;
    G2' ilk küçük ve küçük olmayan <= max(2, floor(0,2 L)); YON = ln(C_t / O_s); KS YON >= -0,5 S; G5 YON <= +1 S;
    YUK = (en yüksek max(O, C) - en düşük min(O, C)) / kapanış ortancası; G4 YUK <= 2,5 S; KI: TEPE104 (en az 52 hafta) = önceki 104
    haftanın en yüksek H'si, P = kapanış ortancası, DUS = ln(TEPE / P) > 0 ve (YUK / S) / (DUS / S) <= 0,25. En uzun L (30 .. 9)."""
    def orta(x: List[float]) -> float:
        y = sorted(x); n = len(y)
        return y[n // 2] if n % 2 else (y[n // 2 - 1] + y[n // 2]) / 2.0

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
        buyuk = sum(1 for x in pen if x > 0.75 * S + 1e-12)
        if buyuk > max(2, int(0.2 * L + 1e-9)):
            continue
        yon = math.log(C[t] / O[s])
        if yon < -0.5 * S - 1e-12 or yon > 1.0 * S + 1e-12:
            continue
        ust = max(max(O[i], C[i]) for i in range(s, t + 1)); alt = min(min(O[i], C[i]) for i in range(s, t + 1))
        P = orta(C[s:t + 1])
        yuk = (ust - alt) / P
        if yuk > 2.5 * S + 1e-12:
            continue
        hp = H[max(0, s - 104):s]
        if len(hp) < 52:
            continue
        dus = math.log(max(hp) / P)
        if dus <= 0 or (yuk / S) / (dus / S) > 0.25 + 1e-9:
            continue
        return (s, L)
    return None


def k2_yk(w: pd.DataFrame) -> Dict[str, np.ndarray]:
    """YK5 (vektör) + YK4 SIKI / GEVŞEK (modülün yr_matris'i)."""
    a = YR.yr_dizi(w)
    M4 = YR.yr_matris(*a, p_list=(K2_E["p"], K2_E["p_gevsek"]))
    return {"YK5": k2_matris(*a), "SIKI": M4[K2_E["p"]], "GEVSEK": M4[K2_E["p_gevsek"]]}


def _k2_karistir_pay(W: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """Karıştırılmış seri (kucuk_mum_yuruyen.yr_rastgele yöntemi; tohum ve tekrar modülden): YK5 aktif hafta payı (t >= 60)."""
    rng = np.random.default_rng(YR.YR_ESIK["rastgele_tohum"])
    hazir = {}
    for s, w in W.items():
        b, O, C, H, Lo = YR.yr_dizi(w)
        hazir[s] = (np.log(O[1:] / C[:-1]), np.log(C[1:] / C[:-1]), b[1:], H[1:] / C[1:], Lo[1:] / C[1:], C[0], O[0], b[0], H[0], Lo[0])
    pay = []
    for k in range(YR.YR_ESIK["rastgele_n"]):
        a_, n_ = 0, 0
        for s, (gp, rt, bb, hh, ll, c0, o0, b0, h0, l0) in hazir.items():
            ix = rng.permutation(len(rt))
            Cn = c0 * np.exp(np.concatenate([[0.0], np.cumsum(rt[ix])]))
            On = np.concatenate([[o0], Cn[:-1] * np.exp(gp[ix])])
            bn = np.concatenate([[b0], bb[ix]])
            Hn = np.concatenate([[h0], Cn[1:] * hh[ix]])
            Ln = np.concatenate([[l0], Cn[1:] * ll[ix]])
            kv = np.arange(len(bn)) >= K2_E["karar_min"]
            M = k2_matris(bn, On, Cn, Hn, Ln)
            a_ += int((M[kv] > 0).sum()); n_ += int(kv.sum())
        pay.append(a_ / max(n_, 1))
        if (k + 1) % 50 == 0:
            log_k2.info("karıştırma %d / %d", k + 1, YR.YR_ESIK["rastgele_n"])
    return {"ort": float(np.mean(pay)), "q05": float(np.quantile(pay, 0.05)), "q95": float(np.quantile(pay, 0.95)), "pay": pay}


# ============================================================ 2) INSAMPLE (eski kök; yalnız okuma)
def k2_insample() -> Dict[str, Any]:
    E2 = K2_E
    for f in ("fiyat_kor.pkl", "kos_sonuc.pkl", "anahtar_kor.json"):
        if not os.path.exists(os.path.join(K2_ESKI_KOR, f)):
            raise K2Hata(f"eski kökte {f} yok")
    X = pd.read_pickle(os.path.join(K2_ESKI_KOR, "fiyat_kor.pkl"))
    K = pd.read_pickle(os.path.join(K2_ESKI_KOR, "kos_sonuc.pkl"))
    if _k2_sha(os.path.join(K2_ESKI_KOR, "anahtar_kor.json")) != K["sonuc"]["anahtar_sha256"]:
        raise K2Hata("eski anahtar sha256 kos sonucuyla uyuşmuyor")
    A = json.load(open(os.path.join(K2_ESKI_KOR, "anahtar_kor.json"), encoding="utf-8"))["sayfalar"]
    J = json.load(open(K2_ORNEK, encoding="utf-8"))
    cem = {int(o["sayfa"]): o["karar"] for o in J["cemal_kor_set_2026_12_06"]["isaretler"]}
    U = K["sonuc"]["uygun"]
    W = {s: YR.yr_haftalik(X["veri"][s]) for pz in ("BIST", "ABD") for s in U[pz]}
    M = {s: k2_matris(*YR.yr_dizi(W[s])) for s in W}
    # vektör = döngü (40 hisse, her hafta)
    fark = 0; nk = 0
    for s, w in W.items():
        a = YR.yr_dizi(w)
        for t in range(YR.YR_ESIK["yuru_bas"], len(w)):
            k = k2_karar(*a, t=t)
            nk += 1
            fark += int((k[1] if k else 0) != M[s][t])
    out: Dict[str, Any] = {"surum": K2_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "dongu_vektor": {"karar": nk, "fark": fark}, "pazar": {}}
    for pz in ("BIST", "ABD", "Toplam"):
        ss = [s for s in W if pz == "Toplam" or s in U[pz]]
        don = [(s, a) for s in ss for a, _ in _k2_donem(M[s]) if _k2_aralik(W[s].index[a])]
        ar = np.concatenate([np.array([_k2_aralik(x) for x in W[s].index]) & (np.arange(len(W[s])) >= E2["karar_min"]) for s in ss])
        kv = np.concatenate([np.arange(len(W[s])) >= E2["karar_min"] for s in ss])
        ak = np.concatenate([M[s] > 0 for s in ss])
        out["pazar"][pz] = {"hisse": len(ss), "donem": len(don), "donem_hisse": len({s for s, _ in don}),
                            "aktif_pay_aralik": float(ak[ar].mean()), "aktif_pay_tum": float(ak[kv].mean())}
    log_k2.info("insample: %s", out["pazar"]["Toplam"])
    kr = _k2_karistir_pay(W)
    out["karistirma"] = {k: v for k, v in kr.items() if k != "pay"}
    out["karistirma"]["ust_oran"] = float((np.array(kr["pay"]) >= out["pazar"]["Toplam"]["aktif_pay_tum"]).mean())
    S = []
    for p in sorted([p for p in A if p["kol"] == "S"], key=lambda x: x["sayfa"]):
        t = int(p["t"]); m = M[p["sembol"]]
        S.append({"sayfa": p["sayfa"], "cemal": cem[p["sayfa"]], "yk5_t_aktif": bool(m[t] > 0), "yk5_L": int(m[t]),
                  "sayfa_penceresi_ayni": bool(m[t] == int(p["L"]))})
    out["S_sayfa"] = S
    eksik = [r["sayfa"] for r in S if r["sayfa"] in K2_ONAY_S1 and not r["yk5_t_aktif"]]
    out["onay_hepsi_aktif"] = not eksik
    out["ret_aktif"] = [r["sayfa"] for r in S if r["cemal"] == "✗" and r["yk5_t_aktif"]]
    out["gecti"] = bool(not eksik and fark == 0)
    _k2_json(K2_INSAMPLE, out)
    if fark:
        raise K2Hata(f"insample: döngü / vektör farkı {fark}")
    if eksik:
        raise K2Dur(f"kör set 1'in ✓ S sayfaları t'de YK5 aktif değil: {eksik}")
    log_k2.info("insample GEÇTİ; ✗ ama aktif: %s", out["ret_aktif"])
    return out


# ============================================================ 3) İNDİR
def k2_dislama_sira() -> Tuple[Dict[str, List[str]], Dict[str, Any], Dict[str, List[str]]]:
    havuz = KS.ks_havuz()
    dis = KS.ks_dislama(havuz)                                # (a, b, c1, c2, d): SET 1 kuralları, aynı işlev
    X1 = pd.read_pickle(os.path.join(K2_ESKI_KOR, "fiyat_kor.pkl"))
    e = {str(s).upper() for s in X1["durum"].keys()}           # (e) SET 1'de denenmiş / indirilmiş bütün adlar
    e_pz = {pz: sum(1 for v in X1["durum"].values() if v["pazar"] == pz) for pz in ("BIST", "ABD")}
    del X1
    hepsi = set(dis["hepsi"]) | e
    sira: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        L = sorted(havuz[pz])
        random.Random(K2_E["tohum"]).shuffle(L)
        sira[pz] = [s for s in L if s not in hepsi]
        b = K2_HAVUZ_BEKLENEN[pz]
        if abs(len(sira[pz]) - b) > 0.10 * b:
            raise K2Dur(f"{pz}: dışlama sonrası havuz {len(sira[pz])}, beklenen ~{b} (%10'dan fazla sapma)")
    bilgi = {"kaynak_sayi": dict(dis["kaynak_sayi"], e_set1_denenen=len(e)), "e_pazar": e_pz, "toplam": len(hepsi),
             "havuzda": {pz: len(set(havuz[pz]) & hepsi) for pz in havuz}, "csv": dis["csv"]}
    return havuz, bilgi, sira


def k2_indir() -> Dict[str, Any]:
    E = K2_E
    havuz, dis, sira = k2_dislama_sira()
    log_k2.info("dışlama sonrası havuz: BIST %d, ABD %d", len(sira["BIST"]), len(sira["ABD"]))
    X = pd.read_pickle(K2_FIYAT) if os.path.exists(K2_FIYAT) else {"veri": {}, "pazar": {}, "durum": {}}
    son = pd.Timestamp(E["veri_son"])
    bit = (son + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    t0 = time.time()
    for pz in ("BIST", "ABD"):
        uygun = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")]
        i = 0
        while len(uygun) < E["hedef"]:
            if i >= len(sira[pz]):
                raise K2Dur(f"{pz}: havuz bitti, {len(uygun)} uygun hisse (hedef {E['hedef']})")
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
            _k2_ilerleme(f"indir {pz} #{i} basari={st['basari']} hafta={st['hafta']} uygun={len(uygun)}/{E['hedef']}")
            if i % 5 == 0:
                _k2_pkl(X, K2_FIYAT)
        _k2_pkl(X, K2_FIYAT)
    oz: Dict[str, Any] = {"hedef": E["hedef"], "tohum": E["tohum"], "dislama": dis, "havuz": {pz: len(havuz[pz]) for pz in havuz},
                          "dislama_sonrasi": {pz: len(sira[pz]) for pz in sira}, "pazar": {}, "sure_sn": round(time.time() - t0, 1)}
    for pz in ("BIST", "ABD"):
        Uy = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")][:E["hedef"]]
        son_sira = X["durum"][Uy[-1]]["sira"] if Uy else 0
        den = sira[pz][:son_sira]
        bas = sum(1 for s in den if X["durum"].get(s, {}).get("basari"))
        oz["pazar"][pz] = {"deneme": len(den), "basari": bas, "uygun": len(Uy), "basari_pay": bas / len(den) if den else 0.0, "uygun_liste": Uy}
        if den and bas / len(den) < E["basari_min"]:
            _k2_json(K2_INDIR, oz)
            raise K2Dur(f"{pz}: indirme başarısı {bas}/{len(den)} < %80")
    _k2_json(K2_INDIR, oz)
    log_k2.info("indir: %s", {pz: {k: v for k, v in x.items() if k != "uygun_liste"} for pz, x in oz["pazar"].items()})
    return oz


# ============================================================ 4) KOS: dönemler + sayfa seçimi
def k2_kos() -> Dict[str, Any]:
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(K2_KONTROL)
    log_k2.info("kontrol kapısı açık (%s)", os.path.basename(K2_KONTROL))
    E = K2_E
    if not (os.path.exists(K2_INSAMPLE) and json.load(open(K2_INSAMPLE, encoding="utf-8")).get("gecti")):
        raise K2Hata("önce `insample` (geçmiş olmalı)")
    if not os.path.exists(K2_INDIR):
        raise K2Hata("önce `indir`")
    oz = json.load(open(K2_INDIR, encoding="utf-8"))
    X = pd.read_pickle(K2_FIYAT)
    son = pd.Timestamp(E["veri_son"])
    U = {pz: oz["pazar"][pz]["uygun_liste"] for pz in ("BIST", "ABD")}
    if any(len(U[pz]) != E["hedef"] for pz in U):
        raise K2Hata(f"uygun hisse sayısı {[(pz, len(U[pz])) for pz in U]} != {E['hedef']}")
    R: Dict[str, Dict[str, Any]] = {}
    for pz in ("BIST", "ABD"):
        for s in U[pz]:
            d = X["veri"][s]
            if d.index.max() > son:
                raise K2Hata(f"K2: {s} {son.date()} sonrası bar")
            w = YR.yr_haftalik(d)
            M = k2_yk(w)
            D = {k: [(a, b_) for a, b_ in _k2_donem(M[k]) if _k2_aralik(w.index[a])] for k in M}
            R[s] = {"pazar": pz, "w_index": list(w.index), "M": M, "D": D}
    don = {pz: {k: sum(len(R[s]["D"][k]) for s in U[pz]) for k in ("YK5", "SIKI", "GEVSEK")} for pz in U}
    don_hisse = {pz: {k: sum(1 for s in U[pz] if R[s]["D"][k]) for k in ("YK5", "SIKI", "GEVSEK")} for pz in U}
    log_k2.info("dönemler: %s; hisse: %s", don, don_hisse)
    rng = random.Random(E["tohum"])
    sayfalar: List[Dict[str, Any]] = []
    notlar: List[str] = []

    def sayfa(s: str, kol: str, t: int, L: int, dbilgi: Dict[str, Any]) -> Dict[str, Any]:
        w = YR.yr_haftalik(X["veri"][s])
        sp = t - L + 1
        o = KB.kb_olcu(w, sp, t)
        return {"sembol": s, "pazar": R[s]["pazar"], "kol": kol, "t": t, "T": w.index[t], "s": sp, "pencere_bas": w.index[sp], "L": L,
                "donem": dbilgi, "olcu": {"S": o["S"], "YON_S": o["M10_YON_S"], "YUK_S": o["M11_YUK_S"], "DUSUS_S": o["M6_DUSUS_S"],
                                          "INCELIK": o["M9_INCELIK"], "KS_sayi": int(round(o["M17_KS_ORAN"] * o["L"])), "KI_gecer": bool(
                                              np.isfinite(o["M9_INCELIK"]) and o["M9_INCELIK"] <= E["ki"] + 1e-9), "KS_gecer": bool(o["KS"])}}
    # ---- KOL Y
    aday_sayi: Dict[str, Any] = {}
    Ysec: Dict[str, List[Tuple[str, Tuple[int, int]]]] = {}
    for pz in ("BIST", "ABD"):
        h = sorted(s for s in U[pz] if R[s]["D"]["YK5"])
        rng.shuffle(h)
        aday_sayi[f"Y_{pz}"] = len(h)
        sec = [(s, rng.choice(R[s]["D"]["YK5"])) for s in h[:E["Y_n"]]]
        if len(sec) < E["Y_n"]:
            for s in h:
                if len(sec) >= E["Y_n"]:
                    break
                alinan = [d[0] for x, d in sec if x == s]
                c = [d for d in R[s]["D"]["YK5"] if all(abs(d[0] - a) >= E["ikinci_aralik"] for a in alinan)]
                if c:
                    sec.append((s, rng.choice(c)))
            if len(sec) < E["Y_n"]:
                notlar.append(f"Y {pz}: {len(sec)} sayfa (< {E['Y_n']}; hisse / dönem yetmedi)")
        Ysec[pz] = sec
    nY = sum(len(v) for v in Ysec.values())
    if nY < E["Y_min"]:
        raise K2Dur(f"Y kolu {nY} sayfa < {E['Y_min']}")
    Yhisse = {s for pz in Ysec for s, _ in Ysec[pz]}
    for pz in ("BIST", "ABD"):
        for s, (a, b_) in Ysec[pz]:
            L = int(R[s]["M"]["YK5"][a])
            sayfalar.append(sayfa(s, "Y", a, L, {"tur": "YK5", "T_ilk": R[s]["w_index"][a], "T_son": R[s]["w_index"][b_], "aktif_hafta": b_ - a + 1}))
    # ---- KOL E
    Ead: Dict[str, List[str]] = {}
    Edon: Dict[str, List[Tuple[int, int]]] = {}
    for pz in ("BIST", "ABD"):
        h = []
        for s in U[pz]:
            m5 = R[s]["M"]["YK5"]
            c = [(a, b_) for a, b_ in R[s]["D"]["SIKI"]
                 if not (m5[max(0, a - E["E_pay"]):b_ + E["E_pay"] + 1] > 0).any()]
            if c:
                Edon[s] = c
                h.append(s)
        k1 = sorted(s for s in h if s not in Yhisse); k2 = sorted(s for s in h if s in Yhisse)
        rng.shuffle(k1); rng.shuffle(k2)
        Ead[pz] = k1 + k2
    aday_sayi["E"] = {pz: len(Ead[pz]) for pz in Ead}
    Esec = _k2_tamamla(Ead, E["E_n"])
    kullan = set(Yhisse)
    for pz, s in Esec:
        a, b_ = rng.choice(Edon[s])
        if s in Yhisse:
            notlar.append("E: bir sayfa Y sayfası olan hisseden (aday yetmedi)")
        L = int(R[s]["M"]["SIKI"][a])
        sayfalar.append(sayfa(s, "E", a, L, {"tur": "YK4 SIKI", "T_ilk": R[s]["w_index"][a], "T_son": R[s]["w_index"][b_], "aktif_hafta": b_ - a + 1}))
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
            ak = (M["YK5"] > 0) | (M["SIKI"] > 0) | (M["GEVSEK"] > 0)
            c = [t for t in range(max(E["karar_min"], E["R_once"]), len(wi))
                 if _k2_aralik(wi[t]) and not ak[t - E["R_once"]:t + 1].any()]
            if c:
                Rhaf[s] = c
                h.append(s)
        h = sorted(h)
        rng.shuffle(h)
        Rad[pz] = h
    aday_sayi["R"] = {pz: len(Rad[pz]) for pz in Rad}
    Rsec = _k2_tamamla(Rad, E["R_n"])
    for pz, s in Rsec:
        t = rng.choice(Rhaf[s])
        L = rng.choice(Ls)
        if t - L + 1 < 0:
            raise K2Hata("R: pencere başı < 0")
        sayfalar.append(sayfa(s, "R", t, L, {"tur": "rastgele"}))
    rng.shuffle(sayfalar)
    for i, p in enumerate(sayfalar):
        p["sayfa"] = i + 1
    kol_sayi = {k: sum(1 for p in sayfalar if p["kol"] == k) for k in ("Y", "E", "R")}
    kol_pazar = {k: {pz: sum(1 for p in sayfalar if p["kol"] == k and p["pazar"] == pz) for pz in ("BIST", "ABD")} for k in ("Y", "E", "R")}
    for k in ("E", "R"):
        hs = [p["sembol"] for p in sayfalar if p["kol"] == k]
        if len(hs) != len(set(hs)):
            raise K2Hata(f"kol {k}: hisse başına en çok 1 kuralı bozuldu")
    Aj = {"surum": K2_SURUM, "tohum": E["tohum"], "aciklama": "sayfa -> sembol, pazar, kol, t, s, L, T, ölçüler, dönem. YALNIZ ana model açar.",
          "sayfalar": sayfalar}
    _k2_json(K2_ANAHTAR, Aj)
    sha = _k2_sha(K2_ANAHTAR)
    Lall = sorted(p["L"] for p in sayfalar)
    sonuc = {"uygun": U, "donem": don, "donem_hisse": don_hisse, "aday_sayi": aday_sayi, "kol_sayi": kol_sayi, "kol_pazar": kol_pazar,
             "L_dagilim": {str(k): Lall.count(k) for k in sorted(set(Lall))}, "notlar": notlar, "anahtar_sha256": sha,
             "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    _k2_pkl({"sonuc": sonuc, "R": {s: {"M": R[s]["M"], "w_index": R[s]["w_index"], "pazar": R[s]["pazar"]} for s in R}}, K2_KOS)
    log_k2.info("kos bitti: kol %s; L %s; not %s", kol_sayi, sonuc["L_dagilim"], notlar)
    return sonuc


def _k2_tamamla(aday: Dict[str, List[str]], n: int) -> List[Tuple[str, str]]:
    """Pazar başına n; bir pazar yetmezse öteki tamamlar (SET 1 ile aynı)."""
    sec = {pz: aday[pz][:n] for pz in ("BIST", "ABD")}
    eksik = 2 * n - sum(len(v) for v in sec.values())
    for pz in ("BIST", "ABD"):
        if eksik <= 0:
            break
        al = aday[pz][len(sec[pz]):][:eksik]
        sec[pz] = sec[pz] + al
        eksik -= len(al)
    if eksik > 0:
        raise K2Dur(f"kol için yeterli hisse yok ({2 * n - eksik} < {2 * n})")
    return [(pz, s) for pz in ("BIST", "ABD") for s in sec[pz]]


# ============================================================ 5) KESME
def _k2_kesik(g: pd.DataFrame, T: pd.Timestamp, t: int) -> Dict[str, Any]:
    gk = BD.kes(g, T)
    if len(gk) and gk.index.max() > T:
        raise K2Hata("kesme başarısız")
    wk = YR.yr_haftalik(gk)
    if wk.index[-1] != T or len(wk) != t + 1:
        raise K2Hata(f"kesik haftalık seri uyuşmuyor ({wk.index[-1].date()} / {len(wk)} != {t + 1})")
    a = YR.yr_dizi(wk)
    k4 = YR.yr_karar(*a, p_list=(K2_E["p"], K2_E["p_gevsek"]))
    wb = BD.haftalik(BD.gunluk_gecerli(BD.kes(g, T)))
    bar_esit = (len(wb) == len(wk) and bool((wb.index == wk.index).all())
                and all(np.allclose(wk[x].to_numpy(float), wb[y].to_numpy(float), rtol=1e-10, atol=0)
                        for x, y in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C"))))
    bag = k2_bagimsiz(wb["O"].tolist(), wb["H"].tolist(), wb["L"].tolist(), wb["C"].tolist(), len(wb) - 1)
    tup = lambda k: None if k is None else (int(k["s"]), int(k["L"]))   # noqa: E731
    return {"YK5": k2_karar(*a), "SIKI": tup(k4[K2_E["p"]]), "GEVSEK": tup(k4[K2_E["p_gevsek"]]), "BAG": bag, "bar_esit": bar_esit}


def _k2_tam(R: Dict[str, Any], t: int) -> Dict[str, Optional[Tuple[int, int]]]:
    return {k: ((t - int(R["M"][k][t]) + 1, int(R["M"][k][t])) if R["M"][k][t] > 0 else None) for k in ("YK5", "SIKI", "GEVSEK")}


def k2_kesme() -> Dict[str, Any]:
    E = K2_E
    K = pd.read_pickle(K2_KOS)
    if _k2_sha(K2_ANAHTAR) != K["sonuc"]["anahtar_sha256"]:
        raise K2Hata("anahtar sha256 kos sonucuyla uyuşmuyor")
    A = json.load(open(K2_ANAHTAR, encoding="utf-8"))["sayfalar"]
    X = pd.read_pickle(K2_FIYAT)
    t0 = time.time()
    out: Dict[str, Any] = {"i": {"karar": 0, "fark": 0, "dongu_fark": 0, "kosul_fark": 0, "bar_fark": 0},
                           "ii": {"hisse": [], "hafta": 0, "fark": 0, "vektor_fark": 0},
                           "iii": {"karar": 0, "fark": 0}, "iv": {"karar": 0, "fark": 0}, "ayrinti": []}

    def fk(b: str, s: str, T: Any, n: str) -> None:
        out["ayrinti"].append({"bolum": b, "sembol": s, "hafta": str(pd.Timestamp(T).date()), "neden": n})

    for p in A:
        s = p["sembol"]; g = X["veri"][s]; Rs = K["R"][s]
        wfull = YR.yr_haftalik(g)
        af = YR.yr_dizi(wfull)
        t = int(p["t"])
        if str(wfull.index[t].date()) != p["T"]:
            raise K2Hata("anahtar T haftası veriyle uyuşmuyor")
        ded = {"Y": ("YK5",), "E": ("SIKI", "YK5"), "R": ("YK5", "SIKI", "GEVSEK")}[p["kol"]]
        for tt in range(t - E["kesme_son"] + 1, t + 1):
            Tt = wfull.index[tt]
            kk = _k2_kesik(g, Tt, tt)
            tam = _k2_tam(Rs, tt)
            if not kk["bar_esit"]:
                out["i"]["bar_fark"] += 1; fk("i-bar", s, Tt, "haftalık bar modül / bağımsız farklı")
            for q in ded:
                out["i"]["karar"] += 1
                if kk[q] != tam[q]:
                    out["i"]["fark"] += 1; fk("i", s, Tt, f"{q}: kesik {kk[q]} != tam {tam[q]}")
            kd = k2_karar(*af, t=tt)
            if kd != tam["YK5"]:
                out["i"]["dongu_fark"] += 1; fk("i-dongu", s, Tt, f"YK5 tam döngü {kd} != vektör {tam['YK5']}")
            out["iv"]["karar"] += 1
            if kk["BAG"] != kk["YK5"]:
                out["iv"]["fark"] += 1; fk("iv", s, Tt, f"bağımsız {kk['BAG']} != YK5 {kk['YK5']}")
            if p["kol"] in ("Y", "E"):
                out["iii"]["karar"] += 1
                if k2_karar(*af, t=tt, sizinti=E["sizinti"]) != kd:
                    out["iii"]["fark"] += 1
            # koşullar
            pen = (int(p["s"]), int(p["L"]))
            if p["kol"] == "Y":
                if tt == t and kk["YK5"] != pen:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, f"Y: pencere {pen} != {kk['YK5']}")
                if tt == t - 1 and kk["YK5"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "Y: ▲'den önceki hafta YK5 var")
            elif p["kol"] == "E":
                if tt == t and (kk["SIKI"] != pen or kk["YK5"] is not None):
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, f"E: SIKI {kk['SIKI']} / YK5 {kk['YK5']}")
                if tt == t - 1 and kk["SIKI"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "E: ▲'den önceki hafta SIKI var")
            else:
                if any(kk[q] is not None for q in ded) or kk["BAG"] is not None:
                    out["i"]["kosul_fark"] += 1; fk("i-kosul", s, Tt, "R: kontrol penceresinde kutu var")
        _k2_ilerleme(f"kesme i sayfa {p['sayfa']} tamam")
    # (ii) tohumlu hisseler, bütün karar haftaları
    rng2 = random.Random(E["tohum"] + 1)
    U = K["sonuc"]["uygun"]
    for pz in ("BIST", "ABD"):
        for s in rng2.sample(sorted(U[pz]), E["kesme_ii_n"]):
            g = X["veri"][s]; Rs = K["R"][s]
            wfull = YR.yr_haftalik(g); af = YR.yr_dizi(wfull)
            for tt in range(YR.YR_ESIK["yuru_bas"], len(wfull)):
                Tt = wfull.index[tt]
                gk = BD.kes(g, Tt)
                wk = YR.yr_haftalik(gk)
                if wk.index[-1] != Tt or len(wk) != tt + 1:
                    raise K2Hata("ii: kesik seri uyuşmuyor")
                kk = k2_karar(*YR.yr_dizi(wk))
                tam = _k2_tam(Rs, tt)["YK5"]
                out["ii"]["hafta"] += 1
                if kk != tam:
                    out["ii"]["fark"] += 1; fk("ii", s, Tt, f"kesik {kk} != tam {tam}")
                if k2_karar(*af, t=tt) != tam:
                    out["ii"]["vektor_fark"] += 1
                out["iii"]["karar"] += 1
                if k2_karar(*af, t=tt, sizinti=E["sizinti"]) != tam:
                    out["iii"]["fark"] += 1
            out["ii"]["hisse"].append(pz)
            _k2_ilerleme(f"kesme ii {pz} ({time.time() - t0:.0f} sn)")
    out["ii"]["hisse_sayi"] = {pz: out["ii"]["hisse"].count(pz) for pz in ("BIST", "ABD")}
    out["gecti"] = bool(out["i"]["fark"] == 0 and out["i"]["dongu_fark"] == 0 and out["i"]["kosul_fark"] == 0 and out["i"]["bar_fark"] == 0
                        and out["ii"]["fark"] == 0 and out["ii"]["vektor_fark"] == 0 and out["iii"]["fark"] > 0 and out["iv"]["fark"] == 0
                        and len(out["ii"]["hisse"]) >= 8)
    out["anahtar_sha256"] = K["sonuc"]["anahtar_sha256"]
    out["sure_sn"] = round(time.time() - t0, 1)
    out["zaman"] = pd.Timestamp.now(tz="UTC").isoformat()
    _k2_json(K2_KESME, out)
    log_k2.info("kesme: i %s; ii %s; iii %s; iv %s; GEÇTİ=%s", out["i"], {k: v for k, v in out["ii"].items() if k != "hisse"}, out["iii"],
                out["iv"], out["gecti"])
    if not out["gecti"]:
        raise K2Hata(f"kesme GEÇMEDİ ({len(out['ayrinti'])} fark; ayrıntı {K2_KESME}); PDF üretilmez")
    return out


# ============================================================ 6) PDF + levha + rapor
def k2_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=KS.KS_E["sayfa_inc"])
    sat = [
        ("Küçük mum kutusu: kör onay seti 2", True),
        ("", False),
        (f"{K2_E['sayfa_n']} sayfa; hepsi kural yazılırken bakılmamış yeni hisseler.", False),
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


def k2_levha(pdf: str, n_sayfa: int) -> List[str]:
    from PIL import Image
    kl = os.path.join(K2_KOR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(K2_KOR):
        if f.startswith("kor2_levha_") and f.endswith(".png"):
            os.remove(os.path.join(K2_KOR, f))
    dpi = int(round(KS.KS_E["levha_uzun"] / 2 / KS.KS_E["sayfa_inc"][1]))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", "2", "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise K2Hata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    if len(S) != n_sayfa:
        raise K2Hata(f"levha: {len(S)} sayfa PNG ({n_sayfa} bekleniyor)")
    out = []
    for i in range(0, len(S), K2_E["levha_n"]):
        im = [Image.open(x) for x in S[i:i + K2_E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(K2_KOR, f"kor2_levha_{i // K2_E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def k2_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    if not os.path.exists(K2_KESME) or not json.load(open(K2_KESME, encoding="utf-8")).get("gecti"):
        raise K2Hata("önce `kesme` (EXIT 0)")
    KZ = json.load(open(K2_KESME, encoding="utf-8"))
    sha = _k2_sha(K2_ANAHTAR)
    if sha != KZ["anahtar_sha256"]:
        raise K2Hata("anahtar kesme denetiminden sonra değişmiş")
    A = sorted(json.load(open(K2_ANAHTAR, encoding="utf-8"))["sayfalar"], key=lambda p: p["sayfa"])
    X = pd.read_pickle(K2_FIYAT)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    meta: Dict[str, Any] = {"sayfa": [], "gosterilen_hafta": []}
    gec = K2_PDF + ".yaziliyor.pdf"
    with PdfPages(gec, metadata={"Title": "Kör onay seti 2", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}) as pp:
        f = k2_kapak(plt); pp.savefig(f); plt.close(f)
        for p in A:
            T = pd.Timestamp(p["T"])
            gk = BD.kes(X["veri"][p["sembol"]], T)
            wk = YR.yr_haftalik(gk)
            if wk.index[-1] != T or len(wk) != int(p["t"]) + 1 or gk.index.max() > T:
                raise K2Hata("sayfa verisi kesmesi uyuşmuyor")
            wk = wk.iloc[max(0, len(wk) - KS.KS_E["goster_n"]):].copy()
            f = KS.ks_sayfa_ciz(plt, p["sayfa"], wk, int(p["L"]))
            pp.savefig(f); plt.close(f)
            meta["sayfa"].append(p["sayfa"]); meta["gosterilen_hafta"].append(len(wk))
    os.replace(gec, K2_PDF)
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", K2_PDF], capture_output=True, text=True).stdout).group(1))
    if npg != len(A) + 1:
        raise K2Hata(f"PDF {npg} sayfa ({len(A) + 1} bekleniyor)")
    tar = KS.ks_metin_tara(K2_PDF)
    lev = k2_levha(K2_PDF, len(A))
    meta.update({"pdf_sayfa": npg, "pdf_mb": round(os.path.getsize(K2_PDF) / 1e6, 2), "pdf_sha256": _k2_sha(K2_PDF),
                 "tarama": {k: v for k, v in tar.items() if not k.startswith("_")}, "levha": [os.path.basename(x) for x in lev],
                 "anahtar_sha256": sha, "kisa_sayfa": int(sum(1 for n in meta["gosterilen_hafta"] if n < KS.KS_E["goster_n"])),
                 "zaman": pd.Timestamp.now(tz="UTC").isoformat()})
    _k2_json(K2_PDF_META, meta)
    if not tar["temiz"]:
        raise K2Hata(f"PDF metin taraması TEMİZ DEĞİL: {tar['bulgu_sayi']} / sembol {tar['sembol_sayi']}")
    yasak = _k2_git_yasak()
    if yasak:
        raise K2Hata(f"yasak dosyalar değişmiş: {yasak}")
    _k2_yaz(K2_RAPOR, k2_rapor())
    log_k2.info("pdf: %d sayfa, %.2f MB, levha %d, tarama temiz", npg, meta["pdf_mb"], len(lev))
    return meta


def _k2_oku(y: str) -> Optional[Dict[str, Any]]:
    return json.load(open(y, encoding="utf-8")) if os.path.exists(y) else None


def _k2_insample_md(I: Dict[str, Any]) -> List[str]:
    f, yz = YR._f, YR._yuz
    s = ["| pazar | hisse | YK5 dönem (▲ aralıkta) | dönemli hisse | aktif hafta payı (aralık) | aktif hafta payı (bütün karar haftaları) |",
         "|---|---|---|---|---|---|"]
    for pz, r in I["pazar"].items():
        s.append(f"| {pz} | {r['hisse']} | {r['donem']} | {r['donem_hisse']} | {yz(r['aktif_pay_aralik'], 2)} | {yz(r['aktif_pay_tum'], 2)} |")
    k = I["karistirma"]
    s += ["", f"Karıştırılmış seri (yr_rastgele yöntemi, 200 tekrar): YK5 aktif hafta payı ortalama {yz(k['ort'], 2)} [%5 {yz(k['q05'], 2)} .. "
          f"%95 {yz(k['q95'], 2)}]; gerçek {yz(I['pazar']['Toplam']['aktif_pay_tum'], 2)}; karıştırılmış >= gerçek payı {f(k['ust_oran'])}.",
          f"Döngü / vektör: {I['dongu_vektor']['karar']} karar, fark {I['dongu_vektor']['fark']}.", "",
          "Kör set 1'in 16 S sayfası (t'de YK5; in-sample: eşik bu sayfalara bakılarak yazıldı):", "",
          "| sayfa | Cemal | YK5 t'de aktif | YK5 L | sayfa penceresiyle aynı |", "|---|---|---|---|---|"]
    for r in I["S_sayfa"]:
        s.append(f"| {r['sayfa']} | {r['cemal']} | {'evet' if r['yk5_t_aktif'] else 'hayır'} | {r['yk5_L'] or '-'} | "
                 f"{'evet' if r['sayfa_penceresi_ayni'] else 'hayır'} |")
    s += ["", f"✓ sayfalar (2, 13, 16, 19) hepsi aktif: {'EVET' if I['onay_hepsi_aktif'] else 'HAYIR'}; ✗ olup t'de aktif: "
          f"{', '.join(map(str, I['ret_aktif'])) or '-'}."]
    return s


def _k2_kesme_md(KZ: Dict[str, Any]) -> List[str]:
    i, ii, iii, iv = KZ["i"], KZ["ii"], KZ["iii"], KZ["iv"]
    return [f"- (i) sayfa başına son 10 hafta, fiziksel kesik veriden karar = tam koşu kararı (Y: YK5; E: YK4 SIKI + YK5; R: üçü): {i['karar']} "
            f"karar, fark {i['fark']}; tam veride döngü / vektör YK5 fark {i['dongu_fark']}; koşul ihlali {i['kosul_fark']}; kesik haftalık bar "
            f"modül / bağımsız haftalama farkı {i['bar_fark']}.",
            f"- (ii) tohumlu {len(ii['hisse'])} hisse (BIST {ii['hisse_sayi']['BIST']}, ABD {ii['hisse_sayi']['ABD']}), bütün karar haftaları "
            f"({ii['hafta']}): YK5 kesik = tam fark {ii['fark']}; döngü / vektör fark {ii['vektor_fark']}.",
            f"- (iii) bilerek sızıntılı kopya (YON ve P'ye 4 hafta gelecek): {iii['karar']} karar, fark {iii['fark']} (> 0 olmalı).",
            f"- (iv) bağımsız YK5 yazımı (düz Python + bağımsız haftalama; k2_karar / yr_ / kb_ çağrılmaz): {iv['karar']} karar, fark {iv['fark']}.",
            f"- Sonuç: {'GEÇTİ' if KZ['gecti'] else 'GEÇMEDİ'} ({KZ['sure_sn']:.0f} sn)."]


def k2_rapor() -> str:
    I = _k2_oku(K2_INSAMPLE); oz = _k2_oku(K2_INDIR); KZ = _k2_oku(K2_KESME); M = _k2_oku(K2_PDF_META)
    K = pd.read_pickle(K2_KOS)["sonuc"]
    s = [f"# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ 2 (YK5 ADAYI) - seçim günlüğü ({K2_ETIKET})", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_kor_set2.py ({K2_SURUM}). İş tanımı: KUCUK_MUM_KOR_SET2_IS_TANIMI_2026-12-06.md (77450d3). "
         "Ön kayıt + kontrol: KUCUK_MUM_KOR_SET2_KONTROL.md. Dedektör YK5 = YK4 SIKI + KS (YON_S >= -0,50) + KI (DUSUS_S > 0, YUK_S / DUSUS_S "
         "<= 0,25). KI eşiği kör set 1'e bakılarak yazıldı (in-sample); bu set temiz sınavdır.", "",
         "TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Sayfa -> kol -> hisse eşlemesi yalnız KM_SCR/kor2/anahtar_kor2.json'da; "
         "bu raporda yalnız kol başına sayılar ve bütün sayfaların L dağılımı var.", "", "## 1. In-sample (eski 40 hisse; kör set 1)", ""]
    s += _k2_insample_md(I) + ["", "## 2. Hisse seçimi", ""]
    d = oz["dislama"]
    s.append(f"- Havuz: BIST {oz['havuz']['BIST']}, ABD {oz['havuz']['ABD']}. Dışlama kaynakları (ad): "
             + ", ".join(f"{k} {v}" for k, v in d["kaynak_sayi"].items()) + f"; birleşik {d['toplam']}; havuzda düşen BIST "
             f"{d['havuzda']['BIST']}, ABD {d['havuzda']['ABD']}. (e) SET 1'de denenen: BIST {d['e_pazar']['BIST']}, ABD {d['e_pazar']['ABD']}.")
    s.append(f"- Dışlama sonrası (tohum {oz['tohum']}): BIST {oz['dislama_sonrasi']['BIST']}, ABD {oz['dislama_sonrasi']['ABD']} "
             f"(beklenen ~{K2_HAVUZ_BEKLENEN['BIST']} / ~{K2_HAVUZ_BEKLENEN['ABD']}; %10 içinde).")
    s += ["", "| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |", "|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        x = oz["pazar"][pz]
        s.append(f"| {pz} | {x['deneme']} | {x['basari']} | %{100 * x['basari_pay']:.1f} | {x['uygun']} |")
    s += ["", "## 3. Dönemler (80 hisse; ▲ 2016-01-01 .. 2026-05-29)", "",
          "| Pazar | YK5 dönem (hisse) | YK4 SIKI dönem (hisse) | YK4 GEVŞEK dönem (hisse) |", "|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        s.append(f"| {pz} | {K['donem'][pz]['YK5']} ({K['donem_hisse'][pz]['YK5']}) | {K['donem'][pz]['SIKI']} ({K['donem_hisse'][pz]['SIKI']}) | "
                 f"{K['donem'][pz]['GEVSEK']} ({K['donem_hisse'][pz]['GEVSEK']}) |")
    a = K["aday_sayi"]
    s += ["", f"Aday hisse: Y BIST {a['Y_BIST']} / ABD {a['Y_ABD']}; E BIST {a['E']['BIST']} / ABD {a['E']['ABD']}; R BIST {a['R']['BIST']} / ABD {a['R']['ABD']}.",
          "", "## 4. Kollar (sayfa numarası verilmez)", "", "| Kol | Sayfa | BIST | ABD |", "|---|---|---|---|"]
    ad = {"Y": "Y (YK5 kutusu, ▲ haftası)", "E": "E (eski kural YK4 SIKI kutusu, YK5'siz)", "R": "R (kontrol: kutusuz rastgele pencere)"}
    for k in ("Y", "E", "R"):
        s.append(f"| {ad[k]} | {K['kol_sayi'][k]} | {K['kol_pazar'][k]['BIST']} | {K['kol_pazar'][k]['ABD']} |")
    s += ["", f"Toplam {sum(K['kol_sayi'].values())} sayfa, tohumla karıştırıldı. L dağılımı (bütün sayfalar; kol ayrımı verilmez): "
          + ", ".join(f"L {k}: {v}" for k, v in K["L_dagilim"].items()) + ".",
          f"Seçim notları: {'; '.join(K['notlar']) or 'yok'}.", f"Anahtar sha256: `{K['anahtar_sha256']}`", "", "## 5. Kesme denetimi", ""]
    s += _k2_kesme_md(KZ)
    if M:
        tar = M["tarama"]
        s += ["", "## 6. PDF", "",
              f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_{K2_ETIKET}.pdf: {M['pdf_sayfa']} sayfa (kapak + {M['pdf_sayfa'] - 1}), {M['pdf_mb']} MB; sha256 `{M['pdf_sha256']}`.",
              f"- Sayfa biçimi SET 1 ile aynı (kucuk_mum_kor_set.ks_sayfa_ciz); veri sayfa haftasının Cuma'sında fiziksel kesik; 104 haftadan kısa geçmişli sayfa: {M['kisa_sayfa']}.",
              f"- Metin taraması: havuz sembolü {tar['sembol_sayi']}; " + ", ".join(f"{k} {v}" for k, v in tar["bulgu_sayi"].items())
              + f": {'TEMİZ' if tar['temiz'] else 'TEMİZ DEĞİL'}.",
              f"- Levhalar: KM_SCR/kor2/kor2_levha_01..{len(M['levha']):02d}.png (4 sayfa / levha).",
              "- Kapak: SET 1 kapağı; 'yazmadıkların ✓ sayılır' cümlesi §4 ('işaretsiz sayfa işaretsiz sayılır') gereği çıkarıldı; §3.3'teki iki cümle eklendi."]
    s += ["", "## 7. Karar ölçütü (iş tanımı §4; değişmez)", "",
          "- Y kolunda ✓ >= 13 / 16 (n < 16 ise ✓ >= tavan(0,80 x n)) -> TESPİT GEÇERLİ (YK5); değilse TESPİT GEÇERSİZ.",
          "- R kolunda ✓ >= 2 / 4 -> set ÖLÇÜLEMEDİ. E kolu bilgi: ✓ >= 4 / 8 -> kapılar dar. İşaretsiz sayfa ✓ sayılmaz.", "",
          "## 8. Sınırlar", "", "- Düzeltilmiş fiyat indirildiği günün çarpanlarını taşır (SET 1 ile aynı sınır). Havuz bugünün listeleri (hayatta kalma).",
          "- 28 sayfa küçük örneklemdir; sonuç ölçüte göre okunur.", "", "## KONTROL LİSTESİ", ""]
    for m in open(K2_KONTROL, encoding="utf-8").read().splitlines():
        if m.startswith("| K") or m.startswith("|---"):
            s.append(m)
    s += ["", "## HATA", ""] + ([f"- {h}" for h in K2_HATA] or ["- Yok (kodda kayıtlı)."])
    return "\n".join(s) + "\n"


def k2_bitti(durdu: Optional[str] = None) -> str:
    G = _k2_oku(K2_GUNLUK) or []
    I = _k2_oku(K2_INSAMPLE); oz = _k2_oku(K2_INDIR); KZ = _k2_oku(K2_KESME); M = _k2_oku(K2_PDF_META)
    K = pd.read_pickle(K2_KOS)["sonuc"] if os.path.exists(K2_KOS) else None
    s = [f"# {'DURDU: ' + durdu if durdu else 'BITTI_KOR2'} ({K2_SURUM})", ""]
    if I:
        s += ["## In-sample", ""] + _k2_insample_md(I) + [""]
    if oz:
        s += ["## Havuz ve indirme", "",
              f"- Dışlama sonrası havuz: BIST {oz['dislama_sonrasi']['BIST']}, ABD {oz['dislama_sonrasi']['ABD']} (beklenen ~445 / ~1.158).",
              *[f"- {pz}: deneme {oz['pazar'][pz]['deneme']}, başarılı {oz['pazar'][pz]['basari']} (%{100 * oz['pazar'][pz]['basari_pay']:.1f}), "
                f"uygun {oz['pazar'][pz]['uygun']}." for pz in ("BIST", "ABD") if pz in oz.get("pazar", {})], ""]
    if K:
        s += ["## Dönemler (▲ aralıkta; dönem (hisse))", ""]
        for pz in ("BIST", "ABD"):
            s.append(f"- {pz}: YK5 {K['donem'][pz]['YK5']} ({K['donem_hisse'][pz]['YK5']}); YK4 SIKI {K['donem'][pz]['SIKI']} "
                     f"({K['donem_hisse'][pz]['SIKI']}); GEVŞEK {K['donem'][pz]['GEVSEK']} ({K['donem_hisse'][pz]['GEVSEK']}).")
        s += ["", "## Kol başına sayfa", "", *[f"- {k}: {K['kol_sayi'][k]} (BIST {K['kol_pazar'][k]['BIST']}, ABD {K['kol_pazar'][k]['ABD']})"
                                                  for k in ("Y", "E", "R")],
              f"- L dağılımı (bütün sayfalar): " + ", ".join(f"{k}: {v}" for k, v in K["L_dagilim"].items()),
              f"- Seçim notları: {'; '.join(K['notlar']) or 'yok'}", f"- Anahtar: KM_SCR/kor2/anahtar_kor2.json (sha256 {K['anahtar_sha256']})", ""]
    if KZ:
        s += ["## Kesme", ""] + _k2_kesme_md(KZ) + [""]
    if M:
        s += ["## PDF", "", f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_{K2_ETIKET}.pdf ({M['pdf_sayfa']} sayfa, {M['pdf_mb']} MB); metin taraması "
              f"{'TEMİZ' if M['tarama']['temiz'] else 'TEMİZ DEĞİL'}; levha {len(M['levha'])} (KM_SCR/kor2/kor2_levha_NN.png).",
              f"- Rapor: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET2_{K2_ETIKET}.md", ""]
    s += ["## KONTROL LİSTESİ", "", "KUCUK_MUM_KOR_SET2_KONTROL.md: K1-K4, K6-K13 EVET; K5, K14 UYGULANMAZ; `kos` kontrol kapısından geçti"
          + (" (koşmadıysa: DURDU)." if durdu else "."), f"Yasak dosyalar: {'değişmedi' if not _k2_git_yasak() else 'DEĞİŞMİŞ'} (git status).", "",
          "## HATA", ""] + ([f"- {h}" for h in K2_HATA] or ["- Yok (kodda kayıtlı)."])
    s += ["", "## Komutlar ve EXIT", ""] + [f"- {g['zaman'][:19]} `{g['komut']}` EXIT {g['exit']}" + (f" ({g['not']})" if g.get("not") else "") for g in G]
    s += ["- Getiri / isabet / sonrası hesaplanmadı; sayfa-kol eşlemesi bu dosyada yok."]
    metin = "\n".join(s) + "\n"
    _k2_yaz(K2_BITTI, metin)
    return metin


# ============================================================ 7) çakışma kapısı + ana
def _cakisma_kontrol_k2(_once=_CK_ONCE_K2, _dosya="kucuk_mum_kor_set2.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_K2", {})
    atla = ("_CK_ONCE_K2", "_CK_KAYIT_K2", "_cakisma_kontrol_k2", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "math", "re", "time", "random", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "KS", "YR", "BD", "KB", "KMH", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_k2()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=K2_SURUM)
    ap.add_argument("komut", choices=["insample", "indir", "kos", "kesme", "pdf"])
    a = ap.parse_args()
    try:
        {"insample": k2_insample, "indir": k2_indir, "kos": k2_kos, "kesme": k2_kesme, "pdf": k2_pdf}[a.komut]()
        _k2_gunluk(a.komut, 0)
        if a.komut == "pdf":
            k2_bitti()
    except K2Dur as ex:
        log_k2.error("DUR (%s): %s", a.komut, ex)
        _k2_gunluk(a.komut, 2, f"DUR: {ex}")
        k2_bitti(durdu=str(ex))
        sys.exit(2)
    except Exception as ex:
        log_k2.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        try:
            _k2_gunluk(a.komut, 1, str(ex))
        except Exception:
            pass
        sys.exit(1)
