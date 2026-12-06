# -*- coding: utf-8 -*-
"""
kucuk_mum_kenar_betim.py - KÜÇÜK MUM: "KENARINDAN BARİZ AYRILAN, 10 - 15 MUMLUK, ÇOĞU BARİZ KÜÇÜK MUMLU BÖLGE" BETİMLEMESİ
(eşiksiz sıralama; kapı / eşik / kural YOK) - 6 Aralık 2026 gece

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md (2779304)
Altı ön kayıtlı ölçü (Y1, Y2, Y3 birincil, Y5, Y6, G3) + bilgi sütunları (L, BARIZ_050, BARIZ_067, Y3_12, Y5_12) kör set 1'in 32 sayfasında
Cemal'in kör ✓ / ✗'lerine karşı: A (AUC + bootstrap + permütasyon), D (düz sayılar), B (Cemal'in kendi kutuları, geriye bakışlı),
C (rastgele 12 haftalık taban). Pencereden sonraki bar okunmaz (veri karar haftasında fiziksel kesik); getiri / isabet yok.

Komutlar (KM_SCR=<scratchpad>/oneri_kenar zorunlu; çıktılar KM_SCR/kenar/; oneri_kor ve oneri yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_kenar_betim.py test   yapay test (beş pencere; beklenti tutmazsa EXIT 1, koşu yok)
  python arastirma_cikti/oneri/kucuk_mum_kenar_betim.py kos    A + D + B + C + csv + rapor (test geçmeden ve kod değişmişse koşmaz)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KN = {k: id(v) for k, v in globals().items()}

try:
    _KN_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _KN_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kenar_betim.py"))
KN_KLASOR = os.path.dirname(_KN_DOSYA)
KN_KOK = os.path.dirname(os.path.dirname(KN_KLASOR))
for _p in (KN_KOK, KN_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
KN_SCR = os.environ.get("KM_SCR", "").strip()
if not KN_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_kenar)")
KN_SCR = os.path.abspath(KN_SCR)
if os.path.basename(os.path.normpath(KN_SCR)) != "oneri_kenar":
    raise RuntimeError("KM_SCR oneri_kenar olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = KN_SCR
_KN_UST = os.path.dirname(KN_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur; kb_veri, kb_etiket, kb_kesik_w, kb_ornek_liste)

# Kör set kaynakları: modüller KM_SCR'e göre yol kurar; bu iş eski köke YAZMAZ, bu yüzden yalnız okunan üç yol oneri_kor'a çevrilir
# (dosyalar değişmez; yalnız bu süreçteki modül değişkeni). Önceki iş (kucuk_mum_duzen_betim.py) ile aynı çözüm.
KN_KOR_KOK = os.path.join(_KN_UST, "oneri_kor", "kor")
KS.KS_FIYAT = os.path.join(KN_KOR_KOK, "fiyat_kor.pkl")
KS.KS_KOS = os.path.join(KN_KOR_KOK, "kos_sonuc.pkl")
KS.KS_ANAHTAR = os.path.join(KN_KOR_KOK, "anahtar_kor.json")
KN_FIYAT_ORN = os.path.join(_KN_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")       # Cemal'in kutularının hisseleri (yalnız okunur)
KN_BETIM_CSV = os.path.join(KN_KLASOR, "kucuk_mum_kor_betim_2026-12-06.csv")      # referans satırları (M1, M5, M9)

KN_SURUM = "kucuk_mum_kenar_betim 1.0 (2026-12-06)"
KN_ETIKET = "2026-12-06"
KN_DIR = os.path.join(KN_SCR, "kenar")
os.makedirs(KN_DIR, exist_ok=True)
KN_RAPOR = os.path.join(KN_KLASOR, f"KUCUK_MUM_KENAR_BETIM_{KN_ETIKET}.md")
KN_CSV = os.path.join(KN_KLASOR, f"kucuk_mum_kenar_betim_{KN_ETIKET}.csv")
KN_TEST = os.path.join(KN_DIR, "kenar_test.json")
KN_SONUC = os.path.join(KN_DIR, "kenar_sonuc.json")
KN_GUNLUK = os.path.join(KN_DIR, "komut_gunlugu_kenar.json")
KN_BITTI = os.path.join(KN_DIR, "BITTI_KENAR.md")
KN_E: Dict[str, Any] = {"tohum": 20261212, "boot": 2000, "perm": 5000, "kenar": 26, "hisse": 104, "hisse_min": 52, "adim": 4,
                        "auc_aday": 0.80, "auc_sinir": 0.70, "boot_alt": 0.50, "perm_p": 0.05, "rast_n": 25, "rast_L": 12,
                        "rast_bas": "2016-01-01", "sent_n": 12, "sent_tol": 0.005, "b050": 0.50, "b067": 0.67}
# ön kayıt §3 (değişmez): ad, yön ("K" = küçük iyi, "B" = büyük iyi), tanım
KN_OLCU: List[Tuple[str, str, str]] = [
    ("Y1_KENAR_Q75", "K", "Q75(pencere b) / ortanca(KENAR b)"),
    ("Y2_HISSE_Q75", "K", "Q75(pencere b) / ortanca(HİSSE b)"),
    ("Y3_BARIZ", "K", "max(Y1, Y2) (BİRİNCİL)"),
    ("Y5_AYRISMA", "B", "min(MW(pencere b, KENAR b), MW(pencere b, HİSSE b))"),
    ("Y6_KENAR_ADIM", "B", "ortanca(önceki 4 hafta b) / ortanca(pencerenin ilk 4 haftası b)"),
    ("G3_GOVDE_BARIZ", "K", "max(Q75(pencere g) / ortanca(KENAR g), Q75(pencere g) / ortanca(HİSSE g))"),
]
KN_AD = [a for a, _y, _t in KN_OLCU]
KN_YON = {a: y for a, y, _t in KN_OLCU}
KN_OTEKI = [a for a in KN_AD if a != "Y3_BARIZ"]                    # "beş ölçünün en büyüğü" permütasyonu
KN_BILGI = ["L", "BARIZ_050", "BARIZ_067", "Y3_12", "Y5_12"]
KN_REF = [("M5_KARSITLIK", "K"), ("M1_KUCUKLUK", "K"), ("M9_INCELIK", "K")]
KN_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_set2.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_set3.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_secki.py", "arastirma_cikti/oneri/kucuk_mum_iki_gorunum.py",
                          "arastirma_cikti/oneri/kucuk_mum_duzen_betim.py", "arastirma_cikti/oneri/kucuk_mum_yuruyen.py",
                          "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json"]
KN_HATA: List[str] = [
    "(alt ajan; kod) ilk `kos` EXIT 1: Y3 sıralamasında geçici '_y3' sütunu itertuples'ta yeniden adlandırıldı (AttributeError); sıralama doğrudan "
    "Y3_BARIZ ile yapıldı, `test` + `kos` yeniden koşuldu (ölçü tanımı değişmedi; ilk koşu hiçbir çıktı dosyası yazmadan durdu).",
    "(alt ajan; kod; bulan: alt ajan, ikinci `kos` raporunu okurken) C'de Y3_12 / Y5_12'si boş olan ✓ sayfasının (HİSSE < 52) yüzdelik sırası "
    "NaN karşılaştırması yüzünden 0,00 yazılıyordu (yanlış: 'en uçta' gibi okunurdu); boş değer için yüzdelik boş yazıldı, `test` + `kos` yeniden "
    "koşuldu.",
]
KN_NOT: List[str] = []

log_kn = logging.getLogger("kucuk_mum_kenar_betim")
if not log_kn.handlers:
    log_kn.setLevel(logging.INFO)
    log_kn.propagate = False
    _fmt_kn = logging.Formatter("%(asctime)s %(levelname)s kenar: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(KN_DIR, "kenar.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_kn)
        log_kn.addHandler(_h)


class KNHata(RuntimeError):
    pass


def _kn_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _kn_ser(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _kn_ser(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_kn_ser(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    return x


def _kn_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(_kn_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _kn_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(KN_GUNLUK, encoding="utf-8")) if os.path.exists(KN_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:500]})
    _kn_json(KN_GUNLUK, G)


def _kn_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + KN_YASAK, cwd=KN_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=KN_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x or "_KONTROL" in x) and not x.startswith("??")]
    return deg


# ============================================================ 1) ölçüler (ön kayıt §3; yalnız pencere + öncesi)
def kn_mw(a: np.ndarray, b: np.ndarray) -> float:
    """MW(A, B) = P(rastgele A elemanı < rastgele B elemanı); eşitlik 0,5."""
    if not len(a) or not len(b):
        return float("nan")
    d = a[:, None] - b[None, :]
    return float(((d < 0).sum() + 0.5 * (d == 0).sum()) / d.size)


def kn_olcu_dizi(pb: np.ndarray, pg: np.ndarray, kb: np.ndarray, kg: np.ndarray, hb: np.ndarray, hg: np.ndarray) -> Dict[str, float]:
    """pb / pg = pencere b / g; kb / kg = KENAR (26 geçerli hafta); hb / hg = HİSSE (en çok 104, en az 52; KENAR dahil). Sıra zamana göre."""
    E = KN_E
    out: Dict[str, float] = {a: float("nan") for a in KN_AD}
    out.update({"BARIZ_050": float("nan"), "BARIZ_067": float("nan")})
    n = len(pb)
    if n < 1:
        return out
    q = float(np.percentile(pb, 75))
    if len(kb) >= E["kenar"]:
        mk = float(np.median(kb))
        if mk > 0:
            out["Y1_KENAR_Q75"] = q / mk
            out["BARIZ_050"] = float((pb <= E["b050"] * mk).sum())
            out["BARIZ_067"] = float((pb <= E["b067"] * mk).sum())
    if len(hb) >= E["hisse_min"]:
        mh = float(np.median(hb))
        if mh > 0:
            out["Y2_HISSE_Q75"] = q / mh
    if np.isfinite(out["Y1_KENAR_Q75"]) and np.isfinite(out["Y2_HISSE_Q75"]):
        out["Y3_BARIZ"] = max(out["Y1_KENAR_Q75"], out["Y2_HISSE_Q75"])
        out["Y5_AYRISMA"] = min(kn_mw(pb, kb), kn_mw(pb, hb))
    if len(kb) >= E["adim"] and n >= E["adim"]:
        m4 = float(np.median(pb[:E["adim"]]))
        out["Y6_KENAR_ADIM"] = float(np.median(kb[-E["adim"]:]) / m4) if m4 > 0 else float("nan")
    if len(kg) >= E["kenar"] and len(hg) >= E["hisse_min"]:
        mkg, mhg = float(np.median(kg)), float(np.median(hg))
        if mkg > 0 and mhg > 0:
            qg = float(np.percentile(pg, 75))
            out["G3_GOVDE_BARIZ"] = max(qg / mkg, qg / mhg)
    return out


def _kn_bg(w: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    O, H, Lo, C = (w[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    V = w["Volume"].to_numpy(float)
    gec = (V > 0) & (H > Lo)
    with np.errstate(divide="ignore", invalid="ignore"):
        b = (H - Lo) / C
        g = np.abs(C - O) / O
    return b, g, gec


def kn_pencere(w: pd.DataFrame, s: int, t: int) -> Dict[str, Any]:
    """Haftalık seride pencere [s, t] (geçerli haftalar) + KENAR / HİSSE (s'den önceki geçerli haftalar). t sonrası okunmaz."""
    E = KN_E
    w = w.iloc[:t + 1]                                       # t sonrası hiç okunmaz
    b, g, gec = _kn_bg(w)
    ib = np.where(gec[:s])[0]
    ip = np.where(gec[s:t + 1])[0] + s
    kb, kg = b[ib[-E["kenar"]:]], g[ib[-E["kenar"]:]]
    hb, hg = b[ib[-E["hisse"]:]], g[ib[-E["hisse"]:]]
    o: Dict[str, Any] = {"L": int(len(ip)), "atilan": int((~gec[s:t + 1]).sum()), "kenar_n": int(min(len(ib), E["kenar"])),
                         "hisse_n": int(min(len(ib), E["hisse"]))}
    o.update(kn_olcu_dizi(b[ip], g[ip], kb if len(kb) >= E["kenar"] else kb[:0], kg if len(kg) >= E["kenar"] else kg[:0],
                          hb if len(hb) >= E["hisse_min"] else hb[:0], hg if len(hg) >= E["hisse_min"] else hg[:0]))
    return o


def kn_son12(w: pd.DataFrame, t: int) -> Dict[str, Any]:
    """Y3_12 / Y5_12: pencere = t'de biten son 12 geçerli hafta (kutudan bağımsız)."""
    w = w.iloc[:t + 1]
    _b, _g, gec = _kn_bg(w)
    ix = np.where(gec)[0]
    if len(ix) < KN_E["rast_L"]:
        return {"Y3_12": float("nan"), "Y5_12": float("nan")}
    s = int(ix[-KN_E["rast_L"]])
    o = kn_pencere(w, s, t)
    return {"Y3_12": o["Y3_BARIZ"], "Y5_12": o["Y5_AYRISMA"]}


# ============================================================ 2) istatistik
def kn_auc(pos: np.ndarray, neg: np.ndarray, yon: str) -> float:
    pos = pos[np.isfinite(pos)]; neg = neg[np.isfinite(neg)]
    if not len(pos) or not len(neg):
        return float("nan")
    d = pos[:, None] - neg[None, :]
    if yon == "K":
        d = -d
    return float(((d > 0).sum() + 0.5 * (d == 0).sum()) / d.size)


def kn_boot(pos: np.ndarray, neg: np.ndarray, yon: str, rng: np.random.Generator) -> Tuple[float, float]:
    pos = pos[np.isfinite(pos)]; neg = neg[np.isfinite(neg)]
    if not len(pos) or not len(neg):
        return float("nan"), float("nan")
    v = [kn_auc(rng.choice(pos, len(pos)), rng.choice(neg, len(neg)), yon) for _ in range(KN_E["boot"])]
    return float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))


# ============================================================ 3) yapay test (§4.1)
def _kn_sent_w(onc: np.ndarray, pen: np.ndarray) -> pd.DataFrame:
    """O = C = 100; H / L = 100 (1 ± b / 2) -> b birebir; hacim 1. Gövde 0 olduğu için G3 boş (payda 0)."""
    b = np.concatenate([onc, pen])
    idx = pd.date_range("2018-01-05", periods=len(b), freq="W-FRI")
    return pd.DataFrame({"Open": 100.0, "High": 100.0 * (1 + b / 2), "Low": 100.0 * (1 - b / 2), "Close": 100.0, "Volume": 1.0}, index=idx)


def kn_sentetik() -> Dict[str, Any]:
    n = KN_E["sent_n"]
    tol = KN_E["sent_tol"]
    pen_ii = np.full(n, 0.06); pen_ii[4:7] = 0.02                       # 5., 6., 7. mum
    pen_v = np.full(n, 0.02); pen_v[[3, 8]] = 0.10                      # on mum 0,02, iki mum 0,10
    kur = {
        "i": (np.full(104, 0.06), np.full(n, 0.02)),
        "ii": (np.full(104, 0.06), pen_ii),
        "iii": (np.r_[np.full(78, 0.03), np.full(26, 0.12)], np.full(n, 0.04)),
        "iv": (np.r_[np.full(78, 0.06), np.full(26, 0.02)], np.full(n, 0.02)),
        "v": (np.full(104, 0.06), pen_v),
    }
    bek = {
        "i": {"Y1_KENAR_Q75": 1 / 3, "Y2_HISSE_Q75": 1 / 3, "Y3_BARIZ": 1 / 3, "Y5_AYRISMA": 1.0, "Y6_KENAR_ADIM": 3.0, "BARIZ_050": 12},
        "ii": {"Y3_BARIZ": 1.0, "Y5_AYRISMA": 0.625, "Y6_KENAR_ADIM": 1.0, "BARIZ_050": 3},
        "iii": {"Y1_KENAR_Q75": 1 / 3, "Y2_HISSE_Q75": 4 / 3, "Y3_BARIZ": 4 / 3, "Y5_AYRISMA": 0.25},
        "iv": {"Y1_KENAR_Q75": 1.0, "Y2_HISSE_Q75": 1 / 3, "Y3_BARIZ": 1.0, "Y5_AYRISMA": 0.5, "Y6_KENAR_ADIM": 1.0},
        "v": {"Y3_BARIZ": 1 / 3, "Y5_AYRISMA": 5 / 6, "BARIZ_050": 10},
    }
    R: Dict[str, Dict[str, Any]] = {}
    for ad, (onc, pen) in kur.items():
        w = _kn_sent_w(onc, pen)
        R[ad] = kn_pencere(w, 104, 104 + n - 1)
    B: List[Dict[str, Any]] = []
    for ad, d in bek.items():
        for k, v in d.items():
            g = R[ad][k]
            B.append({"madde": f"({ad}) {k} = {v:.3f}", "olculen": g, "gecti": bool(np.isfinite(g) and abs(g - v) <= tol)})
    y3 = {k: R[k]["Y3_BARIZ"] for k in R}
    y5 = {k: R[k]["Y5_AYRISMA"] for k in R}
    e = 1e-9
    B.append({"madde": "Y3 sırası (i) = (v) < (ii) = (iv) < (iii)", "olculen": None,
              "gecti": bool(abs(y3["i"] - y3["v"]) < e and abs(y3["ii"] - y3["iv"]) < e and y3["v"] < y3["ii"] < y3["iii"])})
    B.append({"madde": "Y5 sırası (i) > (v) > (ii) > (iv) > (iii)", "olculen": None,
              "gecti": bool(y5["i"] > y5["v"] > y5["ii"] > y5["iv"] > y5["iii"])})
    B.append({"madde": "her pencerede L = 12", "olculen": None, "gecti": all(R[k]["L"] == n for k in R)})
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": KN_SURUM, "kod_sha256": _kn_sha(_KN_DOSYA), "olcu": R,
             "beklenti": B, "gecti": all(b["gecti"] for b in B),
             "okuma": "Gürültüsüz kurgu: O = C = 100, H / L = 100 (1 ± b / 2); önceki 104 hafta + 12 haftalık pencere; tolerans ± 0,005. "
                      "Gövde 0 olduğu için G3 yapay testte boştur (payda 0; ön kayıt §3 'payda 0 ise boş'); G3 beklentisi ön kayıtta yok."}
    _kn_json(KN_TEST, sonuc)
    return sonuc


# ============================================================ 4) kör set 1 (A, D), B, C
def kn_kor() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    X, K, A = KB.kb_veri()
    cem, _goz = KB.kb_etiket()
    I = pd.read_csv(KN_BETIM_CSV, dtype={"sembol": str, "T": str})
    ref = {int(r["sayfa"]): {a: float(r[a]) for a, _y in KN_REF} for _i, r in I.iterrows()}
    rows = []
    for p in sorted(A, key=lambda x: x["sayfa"]):
        T = pd.Timestamp(p["T"]); t = int(p["t"]); s = int(p["s"])
        wk = KB.kb_kesik_w(X["veri"][p["sembol"]], T, t)          # T'de fiziksel kesik: pencereden sonraki bar yok
        if str(wk.index[s].date()) != str(pd.Timestamp(p["pencere_bas"]).date()) or s != t - int(p["L"]) + 1:
            raise KNHata(f"s.{p['sayfa']}: pencere anahtarla uyuşmuyor")
        o = kn_pencere(wk, s, t)
        o.update(kn_son12(wk, t))
        rows.append({"sayfa": int(p["sayfa"]), "kol": p["kol"], "cemal": cem[int(p["sayfa"])], "L_anahtar": int(p["L"]),
                     **{k: o[k] for k in KN_AD + KN_BILGI + ["kenar_n", "hisse_n", "atilan"]}, **ref.get(int(p["sayfa"]), {})})
    return pd.DataFrame(rows), {"X": X, "K": K}


def kn_A(D: pd.DataFrame) -> Dict[str, Any]:
    E = KN_E
    rng = np.random.default_rng(E["tohum"])
    y = (D["cemal"] == "✓").to_numpy()
    siki = (D["kol"] == "S").to_numpy()
    tab = {}
    for a, yon in [(x, KN_YON[x]) for x in KN_AD] + KN_REF:
        v = D[a].to_numpy(float)
        lo, hi = kn_boot(v[y], v[~y], yon, rng)
        xv = v[~y][np.isfinite(v[~y])]
        tab[a] = {"yon": yon, "tik": [float(x) for x in v[y]], "tik_sayfa": D["sayfa"][y].tolist(), "x_n": int(len(xv)),
                  "x_ort": float(np.median(xv)) if len(xv) else float("nan"),
                  "x_q25": float(np.quantile(xv, 0.25)) if len(xv) else float("nan"),
                  "x_q75": float(np.quantile(xv, 0.75)) if len(xv) else float("nan"),
                  "auc32": kn_auc(v[y], v[~y], yon), "auc_siki": kn_auc(v[y & siki], v[~y & siki], yon), "boot": [lo, hi]}
    V = {a: D[a].to_numpy(float) for a in KN_AD}
    rp = np.random.default_rng(E["tohum"] + 1)
    gy3 = tab["Y3_BARIZ"]["auc32"]
    go = {a: tab[a]["auc32"] for a in KN_OTEKI}
    gmax = max(go.values())
    say3 = 0; saymax = 0
    perm_max: List[float] = []
    for _ in range(E["perm"]):
        yp = rp.permutation(y)
        say3 += int(kn_auc(V["Y3_BARIZ"][yp], V["Y3_BARIZ"][~yp], "K") >= gy3 - 1e-12)
        mx = max(kn_auc(V[a][yp], V[a][~yp], KN_YON[a]) for a in KN_OTEKI)
        perm_max.append(mx)
        saymax += int(mx >= gmax - 1e-12)
    pm = np.array(perm_max)
    p_y3 = (say3 + 1) / (E["perm"] + 1)
    p_max = (saymax + 1) / (E["perm"] + 1)
    p_duz = {a: float((int((pm >= go[a] - 1e-12).sum()) + 1) / (E["perm"] + 1)) for a in KN_OTEKI}   # tek adım maxT düzeltmeli p
    r3 = tab["Y3_BARIZ"]
    aday = r3["auc32"] >= E["auc_aday"] and r3["boot"][0] > E["boot_alt"] and p_y3 < E["perm_p"]
    if aday:
        karar = "ADAY SIRALAMA ÖLÇÜSÜ (Y3)"
    else:
        karar = "BU ETİKETLERLE AYIRMIYOR (Y3)"
        if E["auc_sinir"] <= r3["auc32"] < E["auc_aday"]:
            karar += " - sınırda (AUC 0,70 - 0,80)"
    Ds = D.sort_values("Y3_BARIZ", na_position="last", kind="mergesort")
    sira = [{"sira": i + 1, "sayfa": int(r["sayfa"]), "kol": r["kol"], "cemal": r["cemal"], "Y3": float(r["Y3_BARIZ"])}
            for i, (_k, r) in enumerate(Ds.iterrows())]
    return {"tab": tab, "p_y3": p_y3, "p_max_bes": p_max, "max_bes_olcu": max(go, key=go.get), "max_bes_auc": gmax, "p_duz": p_duz,
            "karar": karar, "sira": sira, "n_tik": int(y.sum()), "n_x": int((~y).sum()),
            "n_tik_siki": int((y & siki).sum()), "n_x_siki": int((~y & siki).sum())}


def kn_D(D: pd.DataFrame) -> Dict[str, Any]:
    c = ["L", "BARIZ_050", "BARIZ_067", "Y1_KENAR_Q75", "Y2_HISSE_Q75"]
    kol = {}
    for k, g in [("SIKI (S)", D[D["kol"] == "S"]), ("GEVŞEK (G)", D[D["kol"] == "G"]), ("rastgele (R)", D[D["kol"] == "R"]),
                 ("✓", D[D["cemal"] == "✓"]), ("✗", D[D["cemal"] == "✗"]), ("hepsi", D)]:
        kol[k] = {"n": int(len(g)), **{x: float(np.nanmedian(g[x].to_numpy(float))) for x in c}}
    yari = D["BARIZ_050"].to_numpy(float) >= D["L"].to_numpy(float) / 2.0
    tik = (D["cemal"] == "✓").to_numpy()
    return {"kol": kol, "L_lt10": int((D["L"] < 10).sum()), "L_lt10_tik": int(((D["L"] < 10) & tik).sum()),
            "L_lt10_x": int(((D["L"] < 10) & ~tik).sum()), "yari_tik": int((yari & tik).sum()), "yari_x": int((yari & ~tik).sum()),
            "satir": D[["sayfa", "kol", "cemal"] + c].to_dict("records")}


def kn_B(D: pd.DataFrame) -> Dict[str, Any]:
    F = pd.read_pickle(KN_FIYAT_ORN)
    son_veri = pd.Timestamp(YR.YR_ESIK["veri_son"])
    out = []
    for c in KB.kb_ornek_liste():
        r = {k: c[k] for k in ("kod", "sembol", "ilk", "son", "etiket", "kaynak", "ek")}
        d = F["veri"].get(c["sembol"])
        if d is None or not len(d):
            r["durum"] = "VERİ YOK"
            out.append(r)
            continue
        if d.index.max() > son_veri:
            raise KNHata(f"K2: {c['sembol']} {son_veri.date()} sonrası bar")
        gk = d[d.index <= pd.Timestamp(c["son"])]               # kutunun SON GÜNÜNDE fiziksel kesik (sonrası yok)
        w = YR.yr_haftalik(gk)
        fi = YR._yr_cuma(c["ilk"])
        ix = [i for i, tt in enumerate(w.index) if tt >= fi]
        if not ix:
            r["durum"] = "VERİ YOK (kutu haftası yok)"
            out.append(r)
            continue
        s, t = ix[0], len(w) - 1
        o = kn_pencere(w, s, t)
        r.update({k: o[k] for k in ["L", "kenar_n", "hisse_n", "Y1_KENAR_Q75", "Y2_HISSE_Q75", "Y3_BARIZ", "Y5_AYRISMA", "BARIZ_050"]})
        r["durum"] = "ok" if np.isfinite(o["Y3_BARIZ"]) else f"ölçü boş (KENAR {o['kenar_n']}, HİSSE {o['hisse_n']})"
        out.append(r)
    oz = {}
    sut = ["Y1_KENAR_Q75", "Y2_HISSE_Q75", "Y3_BARIZ", "Y5_AYRISMA", "L", "BARIZ_050"]
    for grup, f in (("olumlu (ana)", lambda r: not r["ek"] and r["etiket"].startswith("olumlu")),
                    ("olumsuz (ana)", lambda r: not r["ek"] and r["etiket"].startswith("olumsuz")),
                    ("EK (cemal_yuruyen)", lambda r: r["ek"])):
        g = [r for r in out if f(r) and r["durum"] == "ok"]
        oz[grup] = {"n": len(g), **{k: [float(np.median([r[k] for r in g])), float(np.quantile([r[k] for r in g], 0.25)),
                                         float(np.quantile([r[k] for r in g], 0.75))] if g else [float("nan")] * 3 for k in sut}}
    x = D[D["cemal"] == "✗"]
    oz["kör ✗ ortanca"] = {"n": int(len(x)), **{k: [float(np.nanmedian(x[k if k != "L" else "L"].to_numpy(float)))] for k in sut}}
    return {"kutu": out, "oz": oz, "olcolemeyen": [f"{r['kod']} ({r['durum']})" for r in out if r["durum"] != "ok"]}


def kn_C(KOR: Dict[str, Any], D: pd.DataFrame) -> Dict[str, Any]:
    E = KN_E
    U = KOR["K"]["sonuc"]["uygun"]
    hisse = sorted(set(U["BIST"]) | set(U["ABD"]))
    rng = np.random.default_rng(E["tohum"])
    bas = pd.Timestamp(E["rast_bas"])
    R = []
    for h in hisse:
        w = YR.yr_haftalik(KOR["X"]["veri"][h])
        _b, _g, gec = _kn_bg(w)
        gix = np.where(gec)[0]
        aday = []
        for j in range(E["rast_L"] - 1 + E["hisse_min"], len(gix)):    # 12 geçerli haftalık pencere; önünde en az 52 geçerli hafta
            s, t = int(gix[j - E["rast_L"] + 1]), int(gix[j])
            if w.index[s] >= bas:
                aday.append((s, t))
        if not aday:
            continue
        sec = rng.choice(len(aday), min(E["rast_n"], len(aday)), replace=False)
        for k in sorted(int(x) for x in sec):
            s, t = aday[k]
            o = kn_pencere(w, s, t)
            if np.isfinite(o["Y3_BARIZ"]) and np.isfinite(o["Y5_AYRISMA"]):
                R.append({"Y3": o["Y3_BARIZ"], "Y5": o["Y5_AYRISMA"]})
    Rd = pd.DataFrame(R)
    tik = D[D["cemal"] == "✓"]
    oz = {}
    for a, k in (("Y3", "Y3_12"), ("Y5", "Y5_12")):
        v = Rd[a].to_numpy(float)
        oz[a] = {"q10": float(np.quantile(v, 0.10)), "q25": float(np.quantile(v, 0.25)), "q50": float(np.quantile(v, 0.50)),
                 "q75": float(np.quantile(v, 0.75)), "q90": float(np.quantile(v, 0.90)),
                 "tik_deger": [float(x) for x in tik[k].to_numpy(float)],
                 "tik_yuzdelik": [float((v < x).mean() + 0.5 * (v == x).mean()) if np.isfinite(x) else float("nan")
                                  for x in tik[k].to_numpy(float)]}
    return {"hisse": len(hisse), "pencere": len(Rd), "oz": oz, "tik_sayfa": tik["sayfa"].tolist()}


# ============================================================ 5) rapor
def _f(v: Any, k: int = 2) -> str:
    try:
        v = float(v)
    except Exception:
        return str(v)
    return "-" if not np.isfinite(v) else f"{v:.{k}f}".replace(".", ",")


def _fi(v: Any) -> str:
    try:
        v = float(v)
    except Exception:
        return str(v)
    return "-" if not np.isfinite(v) else f"{v:.0f}"


def kn_rapor(T: Dict[str, Any], A: Dict[str, Any], Dd: Dict[str, Any], B: Dict[str, Any], C: Dict[str, Any]) -> str:
    E = KN_E
    s = [f"# Küçük mum: 'kenarından bariz ayrılan, 10 - 15 mumluk, çoğu bariz küçük mumlu bölge' betimlemesi ({KN_ETIKET})", "",
         f"Sürüm: {KN_SURUM} · iş tanımı (ön kayıt) KUCUK_MUM_KENAR_BETIM_IS_TANIMI_{KN_ETIKET}.md (2779304) · BETİMLEME: kapı / eşik / kural "
         "yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.", "",
         "UYARI: bu 32 kör sayfa daha önce Ç341 (şerit inceliği) ve Ç345 (düzen) çalışmalarında ÖLÇÜ SEÇİMİNDE kullanıldı; buradaki AUC'ler "
         "temiz sınav değildir. ✓ n = 5 (SIKI kolda 4): örneklem yetersiz, sonuç 'bulgu' değildir.", "",
         "## Yapay test (§4.1)", "", f"Sonuç: {'GEÇTİ' if T['gecti'] else 'KALDI'} ({sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}).", "",
         "| pencere | L | Y1 | Y2 | Y3 | Y5 | Y6 | G3 | BARIZ_050 | BARIZ_067 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for ad, r in T["olcu"].items():
        s.append(f"| ({ad}) | {r['L']} | " + " | ".join(_f(r[a], 3) for a in KN_AD) + f" | {_fi(r['BARIZ_050'])} | {_fi(r['BARIZ_067'])} |")
    s += [""] + [f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['madde']}" + (f" (ölçülen {_f(b['olculen'], 3)})" if b["olculen"] is not None else "")
                 for b in T["beklenti"]] + [f"- Okuma: {T['okuma']}", ""]
    s += [f"## A: kör set 1 (32 sayfa; ✓ {A['n_tik']}, ✗ {A['n_x']}; SIKI kol ✓ {A['n_tik_siki']}, ✗ {A['n_x_siki']})", "",
          "AUC ön kayıtlı yönde (K = küçük değer ✓'ye yakın, B = büyük değer; 0,50 = ayırmıyor); aralık sınıf içi bootstrap %95 (2.000; tohum 20261212). "
          "Y3: etiket permütasyonu p (5.000). Öteki beş ölçü: 'beşin en büyüğü' permütasyonu (5.000) ve buna dayalı tek adım maxT düzeltmeli p.", "",
          "| ölçü | yön | ✓ değerleri (s." + ", ".join(str(x) for x in A["tab"]["Y3_BARIZ"]["tik_sayfa"]) + ") | ✗ ortanca [Q25; Q75] (n) | AUC 32 | AUC SIKI | bootstrap %95 | p |",
          "|---|---|---|---|---|---|---|---|"]
    for a, _y in [(x, KN_YON[x]) for x in KN_AD] + KN_REF:
        r = A["tab"][a]
        if a == "Y3_BARIZ":
            p = f"{_f(A['p_y3'], 4)} (etiket perm.)"
        elif a in A["p_duz"]:
            p = f"{_f(A['p_duz'][a], 4)} (maxT düzeltmeli)"
        else:
            p = "referans (kucuk_mum_kor_betim csv)"
        s.append(f"| {a} | {r['yon']} | " + "; ".join(_f(x) for x in r["tik"]) + f" | {_f(r['x_ort'])} [{_f(r['x_q25'])}; {_f(r['x_q75'])}] ({r['x_n']}) | "
                 f"{_f(r['auc32'])} | {_f(r['auc_siki'])} | [{_f(r['boot'][0])}; {_f(r['boot'][1])}] | {p} |")
    s += ["", f"- Beş ölçünün (Y1, Y2, Y5, Y6, G3) en büyük AUC'si: {A['max_bes_olcu']} {_f(A['max_bes_auc'])}; 'beşin en büyüğü' permütasyon p = "
          f"{_f(A['p_max_bes'], 4)}.", "", "Y3'e göre 32 sayfanın sıralaması (küçükten büyüğe; ✓ = Cemal'in kör ✓'si):", "",
          "| sıra | sayfa | kol | Cemal | Y3 |", "|---|---|---|---|---|"]
    for r in A["sira"]:
        s.append(f"| {r['sira']} | {r['sayfa']} | {r['kol']} | {r['cemal']} | {_f(r['Y3'])} |")
    s += ["", f"## KARAR ETİKETİ (ön kayıt §5): {A['karar']}", "",
          f"- Şart: AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. Y3: AUC {_f(A['tab']['Y3_BARIZ']['auc32'])}, "
          f"alt uç {_f(A['tab']['Y3_BARIZ']['boot'][0])}, p {_f(A['p_y3'], 4)}. Kapı / eşik yazılmadı.", ""]
    s += ["## D: bilgi tablosu (Cemal'e düz sayılar; adsız, tarihsiz)", "",
          "BARIZ_050 = kutuda boyu (fitiller dahil) kenardaki 26 haftanın normal mumunun yarısı ya da daha küçük olan mum sayısı; BARIZ_067 = üçte ikisi.", "",
          "| sayfa | kol | Cemal | L (mum) | BARIZ_050 | BARIZ_067 | Y1 | Y2 |", "|---|---|---|---|---|---|---|---|"]
    for et in ("✓", "✗"):
        for r in [x for x in Dd["satir"] if x["cemal"] == et]:
            s.append(f"| {r['sayfa']} | {r['kol']} | {r['cemal']} | {r['L']} | {_fi(r['BARIZ_050'])} | {_fi(r['BARIZ_067'])} | "
                     f"{_f(r['Y1_KENAR_Q75'])} | {_f(r['Y2_HISSE_Q75'])} |")
    s += ["", "| grup | n | L ortanca | BARIZ_050 ortanca | BARIZ_067 ortanca | Y1 ortanca | Y2 ortanca |", "|---|---|---|---|---|---|---|"]
    for k, r in Dd["kol"].items():
        s.append(f"| {k} | {r['n']} | {_f(r['L'], 1)} | {_f(r['BARIZ_050'], 1)} | {_f(r['BARIZ_067'], 1)} | {_f(r['Y1_KENAR_Q75'])} | {_f(r['Y2_HISSE_Q75'])} |")
    s += ["", f"- L < 10 olan sayfa: {Dd['L_lt10']} / 32 (✓ {Dd['L_lt10_tik']}, ✗ {Dd['L_lt10_x']}).",
          f"- Kutudaki mumların en az yarısı BARIZ_050 olan sayfa: ✓ {Dd['yari_tik']} / 5, ✗ {Dd['yari_x']} / 27.", ""]
    s += ["## B: Cemal'in kendi kutuları (GERİYE BAKIŞLI etiket; veri kutunun son gününde kesik; hüküm yok)", "",
          "| grup | n | Y1 | Y2 | Y3 | Y5 | L | BARIZ_050 |", "|---|---|---|---|---|---|---|---|"]
    for g, r in B["oz"].items():
        if g == "kör ✗ ortanca":
            s.append(f"| {g} (karşılaştırma) | {r['n']} | " + " | ".join(_f(r[k][0]) for k in ["Y1_KENAR_Q75", "Y2_HISSE_Q75", "Y3_BARIZ", "Y5_AYRISMA", "L", "BARIZ_050"]) + " |")
        else:
            s.append(f"| {g} | {r['n']} | " + " | ".join(f"{_f(r[k][0])} [{_f(r[k][1])}; {_f(r[k][2])}]"
                                                          for k in ["Y1_KENAR_Q75", "Y2_HISSE_Q75", "Y3_BARIZ", "Y5_AYRISMA", "L", "BARIZ_050"]) + " |")
    s += ["", "| kutu | hisse | ilk .. son | etiket | L | Y1 | Y2 | Y3 | Y5 | BARIZ_050 | durum |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in B["kutu"]:
        s.append(f"| {r['kod']}{' (EK)' if r['ek'] else ''} | {r['sembol']} | {r['ilk']} .. {r['son']} | {r['etiket']} | {r.get('L', '-')} | "
                 f"{_f(r.get('Y1_KENAR_Q75'))} | {_f(r.get('Y2_HISSE_Q75'))} | {_f(r.get('Y3_BARIZ'))} | {_f(r.get('Y5_AYRISMA'))} | "
                 f"{_fi(r.get('BARIZ_050'))} | {r['durum']} |")
    s += ["", f"## C: rastgele taban ({C['hisse']} hisse x en çok 25 rastgele 12 geçerli haftalık pencere, 2016 sonrası, tohum 20261212; "
          f"ölçü hesaplanabilen {C['pencere']})", "",
          "| ölçü | Q10 | Q25 | ortanca | Q75 | Q90 | ✓ sayfaların değeri (Y3_12 / Y5_12; s." + ", ".join(str(x) for x in C["tik_sayfa"])
          + ") | ✓ sayfaların yüzdelik sırası |", "|---|---|---|---|---|---|---|---|"]
    for a in ("Y3", "Y5"):
        o = C["oz"][a]
        s.append(f"| {a} | {_f(o['q10'])} | {_f(o['q25'])} | {_f(o['q50'])} | {_f(o['q75'])} | {_f(o['q90'])} | "
                 + "; ".join(_f(x) for x in o["tik_deger"]) + " | " + "; ".join(_f(x) for x in o["tik_yuzdelik"]) + " |")
    s += ["", "Yüzdelik sırası = rastgele pencerelerin bu değerden küçük olan payı (Y3'te küçük = barizce küçük; Y5'te büyük = ayrışmış).", ""]
    s += ["## Notlar", ""] + [f"- {x}" for x in KN_NOT] + [
        "- Kör set kaynakları (fiyat, kos sonucu, anahtar) <scratchpad>/oneri_kor/kor/'dan okundu: kucuk_mum_kor_set modül değişkenleri KS_FIYAT / KS_KOS / "
        "KS_ANAHTAR bu süreçte o yollara çevrildi (dosya değişmedi; kucuk_mum_duzen_betim.py ile aynı çözüm); kb_veri anahtar sha256'sını kos sonucuyla "
        "denetledi. Cemal'in kutuları: <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl (kb_ornek_liste'nin hisseleri).",
        "- B'de veri kutunun SON GÜNÜNDE kesildi (kb_ornek'ten farkı: orada son haftanın Cuma'sına kadar kesiliyordu; son gün Cuma değilse son haftaya "
        "kutudan sonraki 1 - 4 gün giriyordu, KB-H2). Pencere = kutunun ilk gününün haftasından kesik serinin son haftasına kadar.",
        "- L = pencerenin geçerli mum sayısı (hacim > 0 ve H > L); anahtardaki L ile fark varsa csv'de L_anahtar sütunu.",
        "- G3 (gövde) yapay testte boştur (kurgu gövdesiz); kör sayfalarda payda 0 olan sayfa yoktur (varsa notlarda yazılır)."]
    s += ["", "## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | EVET | Getiri yok; taban: aynı 40 hissede rastgele 12 haftalık pencereler (C), kör setin rastgele kolu, etiket permütasyonu |",
          "| K2 | geleceğe bakma | EVET | Kör sayfalar T'de fiziksel kesik veriden (kb_kesik_w); B kutunun son gününde kesik; kn_pencere girişte w.iloc[:t + 1]; "
          "KENAR / HİSSE yalnız pencere öncesinden |",
          "| K3 | geçerli bar | EVET | Günlük geçerli bar (yr_haftalik) + haftalık hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |",
          "| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Kaynakla aynı tek kip; ölçüler oran (birimsiz) |",
          "| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler (kör set raporunda yazılı); sonuç yalnız bu 32 sayfa için |",
          "| K8 | örneklem ve dönem | EVET | ✓ n = 5 (SIKI'da 4): yetersiz; ✓ değerleri tek tek; beş ikincil ölçüde çoklu deneme düzeltmesi; 32 sayfa önceden ölçü seçiminde "
          "kullanıldı (raporun başında); 'bulgu' denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı 2779304 koşudan önce commit'li; ölçü / yön / eşik (0,80; 0,50; 0,05) / tohum / tekrar sayıları oradan; yapay test "
          "koşudan önce geçti ve kos kod sha'sını testle denetler |",
          "| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere_bas ve s = t - L + 1 her sayfada denetlendi; Cemal etiketi kb_etiket (32 / 32; "
          "✓ = 2, 9, 13, 16, 19 denetlendi); referans sütunları kor_betim csv'sinden sayfa no ile |",
          "| K11 | yeniden üretim | EVET | İki hücre modülden bağımsız betikle yeniden hesaplandı (BITTI_KENAR.md) ; M5 / M1 / M9 AUC'si Ç341 sayılarıyla karşılaştırıldı |",
          "| K12 | ifade | EVET | Karar etiketi ön kayıt §5 sözcükleriyle; kapı / eşik / kural yazılmadı |",
          "| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); eski köklere yazılmadı; anahtar.json / seçki / set 2-3 anahtarları açılmadı; "
          "ağ yok; commit yok; e-posta taraması |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "", "## HATA", ""] + ([f"- {h}" for h in KN_HATA] or ["- Yok."])
    s += ["", "## ÖNERİ (koşulmadı)", "",
          "- Kenar yalnız SOL taraf (öncesi) ile ölçüldü; Cemal'in gözü grafikte sağdaki mumları da görüyor ('bölgeler bir arada olunca'). Sağ kenar ancak "
          "geriye bakışlı ölçülebilir; karar anı kuralı olamaz, ayrı satır olarak betimlenebilir.",
          "- BARIZ_050'nin pencere içindeki dizilimi (bariz küçük mumların ardışık mı dağınık mı olduğu; en uzun ardışık bariz küçük dizi) Cemal'in "
          "'3 küçük, arada büyük' itirazını doğrudan ölçer; yeni ön kayıtla ve YENİ kör etiketle.",
          "- Kenar boyu 26 hafta sabit; Cemal'in grafik ekranında görünen kenar (ör. 52 hafta) ile karşılaştırma yeni ön kayıt ister."]
    metin = "\n".join(s) + "\n"
    with open(KN_RAPOR, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ============================================================ 6) komutlar
def kn_test() -> Dict[str, Any]:
    T = kn_sentetik()
    log_kn.info("yapay: %d / %d", sum(b["gecti"] for b in T["beklenti"]), len(T["beklenti"]))
    if not T["gecti"]:
        raise KNHata("yapay test KALDI; koşu yok: " + "; ".join(f"{b['madde']} (ölçülen {b['olculen']})" for b in T["beklenti"] if not b["gecti"]))
    return T


def kn_kos() -> Dict[str, Any]:
    if not os.path.exists(KN_TEST):
        raise KNHata("önce `test`")
    T = json.load(open(KN_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha256") != _kn_sha(_KN_DOSYA):
        raise KNHata("yapay test geçmemiş ya da kod testten sonra değişmiş (yeniden `test`)")
    for yol in (KN_RAPOR, KN_CSV):
        if os.path.exists(yol) and subprocess.run(["git", "ls-files", "--error-unmatch", yol], cwd=KN_KOK, capture_output=True).returncode == 0:
            raise KNHata(f"commit'li dosyanın üzerine yazılmaz: {os.path.basename(yol)}")
    D, KOR = kn_kor()
    if len(D) != 32 or (D["cemal"] == "✓").sum() != 5:
        raise KNHata("kör set 32 sayfa / 5 ✓ değil")
    if sorted(D.loc[D["cemal"] == "✓", "sayfa"]) != [2, 9, 13, 16, 19]:
        raise KNHata("✓ sayfaları ön kayıttan farklı")
    bos = D.loc[D[KN_AD].isna().any(axis=1), "sayfa"].tolist()
    bos12 = D.loc[D[["Y3_12", "Y5_12"]].isna().any(axis=1), "sayfa"].tolist()
    if bos12:
        KN_NOT.append(f"Y3_12 / Y5_12 boş sayfa (son 12 geçerli haftadan önce 52 geçerli hafta yok): {bos12}")
    if bos:
        KN_NOT.append(f"en az bir ölçüsü boş sayfa: {bos}")
    if (D["L"] != D["L_anahtar"]).any():
        KN_NOT.append(f"geçerli mum sayısı anahtardaki L'den farklı sayfa: {D.loc[D['L'] != D['L_anahtar'], 'sayfa'].tolist()}")
    A = kn_A(D)
    Dd = kn_D(D)
    B = kn_B(D)
    if B["olcolemeyen"]:
        KN_NOT.append("B'de ölçülemeyen kutu: " + "; ".join(B["olcolemeyen"]))
    C = kn_C(KOR, D)
    D[["sayfa", "kol", "cemal", "L", "L_anahtar", "kenar_n", "hisse_n"] + KN_AD + ["BARIZ_050", "BARIZ_067", "Y3_12", "Y5_12"]
      + [a for a, _y in KN_REF]].to_csv(KN_CSV, index=False)
    kn_rapor(T, A, Dd, B, C)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": KN_SURUM, "A": A, "D": Dd, "B": B, "C": C, "karar": A["karar"], "not": KN_NOT}
    _kn_json(KN_SONUC, sonuc)
    yasak = _kn_git_yasak()
    if yasak:
        raise KNHata(f"yasak dosyalar değişmiş: {yasak}")
    log_kn.info("kos: %s; Y3 AUC %.3f, p %.4f", A["karar"], A["tab"]["Y3_BARIZ"]["auc32"], A["p_y3"])
    return sonuc


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_kn(_once=_CK_ONCE_KN, _dosya="kucuk_mum_kenar_betim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_KN", {})
    atla = ("_CK_ONCE_KN", "_CK_KAYIT_KN", "_cakisma_kontrol_kn", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "KS", "YR", "KB", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_kn()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: kenardan bariz ayrılan bölge betimlemesi")
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = kn_test()
            _kn_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        else:
            S = kn_kos()
            _kn_gunluk("kos", 0, f"{S['karar']}; Y3 AUC {S['A']['tab']['Y3_BARIZ']['auc32']:.3f}, p {S['A']['p_y3']:.4f}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_kn.error("HATA: %s\n%s", e, traceback.format_exc())
        _kn_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
