# -*- coding: utf-8 -*-
"""
kucuk_mum_duzen_betim.py - KÜÇÜK MUM "ÖBEK DİZİLİMİ / DÜZEN" BETİMLEMESİ (eşiksiz sıralama; kapı / eşik / kural YOK) - 6 Aralık 2026 gece

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_DUZEN_BETIM_IS_TANIMI_2026-12-06.md (3a811de) + EK 1 (2d0f0a2; §4.1)
Sekiz ön kayıtlı aday ölçü (D1..D8) kör set 1'in 32 sayfasında Cemal'in kör ✓ / ✗'lerine karşı AUC (ön kayıtlı yön) + sınıf içi bootstrap +
en büyük AUC için permütasyon; A2 (inceliği ✓ aralığında ✗'ler), B (Cemal'in daire içine aldığı 6 öbek / 5 kod kutusu), C (rastgele taban),
göz levhası. Pencereden sonraki bar okunmaz (veri karar haftasında fiziksel kesik); getiri / isabet yok.

Komutlar (KM_SCR=<scratchpad>/oneri_duzen zorunlu; çıktılar KM_SCR/duzen/; oneri_kor, oneri, oneri_iki yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_duzen_betim.py test   sentetik test (4 yapay pencere; beklenti tutmazsa EXIT 1)
  python arastirma_cikti/oneri/kucuk_mum_duzen_betim.py kos    A + A2 + B + C + levha + csv + rapor + BITTI (test geçmeden koşmaz)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_DZ = {k: id(v) for k, v in globals().items()}

try:
    _DZ_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _DZ_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_duzen_betim.py"))
DZ_KLASOR = os.path.dirname(_DZ_DOSYA)
DZ_KOK = os.path.dirname(os.path.dirname(DZ_KLASOR))
for _p in (DZ_KOK, DZ_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
DZ_SCR = os.environ.get("KM_SCR", "").strip()
if not DZ_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_duzen)")
DZ_SCR = os.path.abspath(DZ_SCR)
if os.path.basename(os.path.normpath(DZ_SCR)) != "oneri_duzen":
    raise RuntimeError("KM_SCR oneri_duzen olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = DZ_SCR
_DZ_UST = os.path.dirname(DZ_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur; kb_veri, kb_etiket, kb_kesik_w)

# Kör set kaynakları: modüller KM_SCR'e göre yol kurar; bu iş eski köke YAZMAZ, bu yüzden yalnız okunan üç yol oneri_kor'a çevrilir
# (dosyalar değişmez; yalnız bu süreçteki modül değişkeni).
DZ_KOR_KOK = os.path.join(_DZ_UST, "oneri_kor", "kor")
KS.KS_FIYAT = os.path.join(DZ_KOR_KOK, "fiyat_kor.pkl")
KS.KS_KOS = os.path.join(DZ_KOR_KOK, "kos_sonuc.pkl")
KS.KS_ANAHTAR = os.path.join(DZ_KOR_KOK, "anahtar_kor.json")
DZ_FIYAT_ORN = os.path.join(_DZ_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")       # 6 hisse (yalnız okunur)
DZ_IKI_META = os.path.join(_DZ_UST, "oneri_iki", "iki", "pdf_meta_iki.json")     # iki görünüm sayfa eşlemesi
DZ_BETIM_CSV = os.path.join(DZ_KLASOR, "kucuk_mum_kor_betim_2026-12-06.csv")      # şerit inceliği (M9) kaynağı
DZ_ORNEKLER = os.path.join(DZ_KLASOR, "kucuk_mum_ornekler.json")

DZ_SURUM = "kucuk_mum_duzen_betim 1.0 (2026-12-06)"
DZ_ETIKET = "2026-12-06"
DZ_DIR = os.path.join(DZ_SCR, "duzen")
os.makedirs(DZ_DIR, exist_ok=True)
DZ_RAPOR = os.path.join(DZ_KLASOR, f"KUCUK_MUM_DUZEN_BETIM_{DZ_ETIKET}.md")
DZ_CSV = os.path.join(DZ_KLASOR, f"kucuk_mum_duzen_betim_{DZ_ETIKET}.csv")
DZ_LEVHA = os.path.join(DZ_DIR, "duzen_levha.png")
DZ_TEST = os.path.join(DZ_DIR, "duzen_test.json")
DZ_SONUC = os.path.join(DZ_DIR, "duzen_sonuc.json")
DZ_GUNLUK = os.path.join(DZ_DIR, "komut_gunlugu_duzen.json")
DZ_BITTI = os.path.join(DZ_DIR, "BITTI_DUZEN.md")
DZ_E: Dict[str, Any] = {"tohum": 20261211, "boot": 2000, "perm": 2000, "n_once": 156, "min_once": 26, "auc_aday": 0.80, "perm_p": 0.10,
                        "rho_ayri": 0.5, "rast_n": 25, "rast_L": 9, "rast_bas": "2016-01-01", "levha_n": 6, "sent_n": 12, "sent_S": 0.06,
                        "p_kucuk": 0.75}
# ön kayıt §3 (değişmez): ad, yön ("K" = küçük düzen, "B" = büyük düzen), tanım
DZ_OLCU: List[Tuple[str, str, str]] = [
    ("D1_HIZA_DOGRU", "K", "m_i'nin doğrudan artık std / S"), ("D2_HIZA_YATAY", "K", "m_i std / S"),
    ("D3_ORTUSME", "B", "ardışık [L, H] kesişim / birleşim ortalaması"), ("D4_ADIM", "K", "|Δm| ortancası / S"),
    ("D5_ADIM_VERIMI", "K", "|m_n - m_1| / Σ|Δm|"), ("D6_DIP_HIZA", "K", "ln(L) std / S"),
    ("D7_BOY_TEKDUZE", "K", "b'nin (Q75 - Q25) / ortanca"), ("D8_ORTUSME_KOK", "B", "Σ(H - L) / (maxH - minL) / √n"),
]
DZ_AD = [a for a, _y, _t in DZ_OLCU]
DZ_YON = {a: y for a, y, _t in DZ_OLCU}
DZ_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_set2.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_set3.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_secki.py", "arastirma_cikti/oneri/kucuk_mum_iki_gorunum.py",
                          "arastirma_cikti/oneri/kucuk_mum_yuruyen.py", "arastirma_cikti/oneri/kucuk_mum_ornekler.json",
                          "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json"]
DZ_HATA: List[str] = [
    "(ön kayıt beklentisi; bulan: sentetik test, ilk `test` EXIT 1) asıl §4.1'de (i) 'D1 en küçük' ile (ii) 'merdivende D1 küçük' birlikte "
    "sağlanamıyordu (D1 doğruya uyumu ölçer; gürültüsüz merdiven D1 = 0); EK 1 (2d0f0a2) kör etiketlere bakılmadan düzeltti.",
    "(alt ajan; kurgu) ilk testte (iii) '± 2 S sıçrıyor' rastgele işaretli ± 2 S diye kuruldu; aynı işaret art arda gelen haftalar aynı seviyede "
    "kalıp D3'ü şişirdi (0,545). EK 1 kurguyu i.i.d. U(-2 S; +2 S) diye yazılı belirledi.",
    "(alt ajan; eksik) ilk `kos` raporunda §5'in ek satırı (A2'de ✓'leri öne koyuyor mu) yoktu; A2 içi AUC ve ek satır eklendi, `test` + `kos` "
    "yeniden koşuldu (ölçü tanımı ve sonuç değişmedi).",
]
DZ_NOT: List[str] = []

log_dz = logging.getLogger("kucuk_mum_duzen_betim")
if not log_dz.handlers:
    log_dz.setLevel(logging.INFO)
    log_dz.propagate = False
    _fmt_dz = logging.Formatter("%(asctime)s %(levelname)s duzen: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(DZ_DIR, "duzen.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_dz)
        log_dz.addHandler(_h)


class DZHata(RuntimeError):
    pass


def _dz_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _dz_ser(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _dz_ser(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_dz_ser(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    return x


def _dz_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(_dz_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _dz_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(DZ_GUNLUK, encoding="utf-8")) if os.path.exists(DZ_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:500]})
    _dz_json(DZ_GUNLUK, G)


def _dz_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + DZ_YASAK, cwd=DZ_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=DZ_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x or "_KONTROL" in x) and not x.startswith("??")]
    return deg


# ============================================================ 1) ölçüler (ön kayıt §3; yalnız pencere + öncesi)
def dz_olcu_dizi(O: np.ndarray, H: np.ndarray, Lo: np.ndarray, C: np.ndarray, S: float) -> Dict[str, float]:
    """D1..D8; girdiler YALNIZ pencerenin geçerli haftaları (i = 1..n), S verilmiş."""
    n = len(C)
    out = {a: float("nan") for a in DZ_AD}
    if n < 2 or not np.isfinite(S) or S <= 0:
        return out
    m = np.log((O + C) / 2.0)
    i = np.arange(1, n + 1, dtype=float)
    k = np.polyfit(i, m, 1)
    out["D1_HIZA_DOGRU"] = float(np.std(m - np.polyval(k, i)) / S)
    out["D2_HIZA_YATAY"] = float(np.std(m) / S)
    kes = np.maximum(0.0, np.minimum(H[1:], H[:-1]) - np.maximum(Lo[1:], Lo[:-1]))
    bir = np.maximum(H[1:], H[:-1]) - np.minimum(Lo[1:], Lo[:-1])
    out["D3_ORTUSME"] = float(np.mean(np.where(bir > 0, kes / np.where(bir > 0, bir, 1.0), 0.0)))
    dm = np.abs(np.diff(m))
    out["D4_ADIM"] = float(np.median(dm) / S)
    tp = float(dm.sum())
    out["D5_ADIM_VERIMI"] = float(abs(m[-1] - m[0]) / tp) if tp > 0 else 0.0
    out["D6_DIP_HIZA"] = float(np.std(np.log(Lo)) / S)
    b = (H - Lo) / C
    med = float(np.median(b))
    out["D7_BOY_TEKDUZE"] = float((np.quantile(b, 0.75) - np.quantile(b, 0.25)) / med) if med > 0 else float("nan")
    ar = float(H.max() - Lo.min())
    out["D8_ORTUSME_KOK"] = float((H - Lo).sum() / ar / np.sqrt(n)) if ar > 0 else float("nan")
    return out


def dz_pencere(w: pd.DataFrame, s: int, t: int) -> Dict[str, Any]:
    """Haftalık seride pencere [s, t]: geçerli haftalar (V > 0, H > L); S = s'den önceki 156 geçerli haftanın b ortancası (en az 26)."""
    w = w.iloc[:t + 1]                                       # t sonrası hiç okunmaz
    gec = (w["Volume"].to_numpy(float) > 0) & (w["High"].to_numpy(float) > w["Low"].to_numpy(float))
    once = w.iloc[:s][gec[:s]]
    ref = ((once["High"] - once["Low"]) / once["Close"]).to_numpy(float)[-DZ_E["n_once"]:]
    pw = w.iloc[s:t + 1][gec[s:t + 1]]
    o: Dict[str, Any] = {"n": len(pw), "atilan": int((~gec[s:t + 1]).sum()), "ref_n": len(ref)}
    if len(ref) < DZ_E["min_once"]:
        o["S"] = float("nan")
        o.update({a: float("nan") for a in DZ_AD})
        o["not"] = f"skala yok (önceki {len(ref)} < {DZ_E['min_once']})"
        return o
    S = float(np.median(ref))
    o["S"] = S
    o.update(dz_olcu_dizi(pw["Open"].to_numpy(float), pw["High"].to_numpy(float), pw["Low"].to_numpy(float), pw["Close"].to_numpy(float), S))
    o["kucuk_075"] = int((((pw["High"] - pw["Low"]) / pw["Close"]).to_numpy(float) <= DZ_E["p_kucuk"] * S).sum())
    return o


# ============================================================ 2) istatistik
def dz_auc(pos: np.ndarray, neg: np.ndarray, yon: str) -> float:
    pos = pos[np.isfinite(pos)]; neg = neg[np.isfinite(neg)]
    if not len(pos) or not len(neg):
        return float("nan")
    d = pos[:, None] - neg[None, :]
    if yon == "K":
        d = -d
    return float(((d > 0).sum() + 0.5 * (d == 0).sum()) / d.size)


def dz_boot(pos: np.ndarray, neg: np.ndarray, yon: str, rng: np.random.Generator) -> Tuple[float, float]:
    pos = pos[np.isfinite(pos)]; neg = neg[np.isfinite(neg)]
    v = [dz_auc(rng.choice(pos, len(pos)), rng.choice(neg, len(neg)), yon) for _ in range(DZ_E["boot"])]
    return float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))


def dz_spearman(a: np.ndarray, b: np.ndarray) -> float:
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return float("nan")
    return float(pd.Series(a[m]).rank().corr(pd.Series(b[m]).rank()))


# ============================================================ 3) sentetik test (§4.1, EK 1 ile düzeltilmiş)
def _dz_sent_kur(tohum: int) -> Dict[str, Dict[str, float]]:
    """EK 1 §4.1 kurgusu: n = 12, S = 0,06; mum boyu 0,30 S (<= 0,5 S), gövde ~0,017 S (<= 0,1 S)."""
    E = DZ_E
    n, S = E["sent_n"], E["sent_S"]
    rng = np.random.default_rng(tohum)
    i = np.arange(n)
    ofs = {
        "i_duz": rng.uniform(-0.1 * S, 0.1 * S, n),
        "ii_merdiven": 0.5 * S * i,
        "iii_daginik_doji": rng.uniform(-2.0 * S, 2.0 * S, n),        # haftalar bağımsız U(-2 S; +2 S) (EK 1)
        "iv_zikzak": np.where(i % 2 == 0, 0.0, 1.0 * S),                 # bir yukarı bir aşağı 1 S
    }
    R: Dict[str, Dict[str, float]] = {}
    for ad, f in ofs.items():
        mid = 100.0 * np.exp(f)
        O = mid * np.exp(-0.0005); C = mid * np.exp(0.0005)
        H = mid * np.exp(0.15 * S); Lo = mid * np.exp(-0.15 * S)
        r = dz_olcu_dizi(O, H, Lo, C, S)
        r["kucuk_075"] = int((((H - Lo) / C) <= E["p_kucuk"] * S).sum())
        R[ad] = r
    return R


def _dz_sent_beklenti(R: Dict[str, Dict[str, float]]) -> List[Tuple[str, bool]]:
    n = DZ_E["sent_n"]
    v = lambda o, a: R[o][a]                                               # noqa: E731
    k = list(R)
    return [
        ("(i) D2 dördün en küçüğü", min(k, key=lambda o: v(o, "D2_HIZA_YATAY")) == "i_duz"),
        ("(i) D3 dördün en büyüğü", max(k, key=lambda o: v(o, "D3_ORTUSME")) == "i_duz"),
        ("(i) D1 < (iii) D1 ve < (iv) D1", v("i_duz", "D1_HIZA_DOGRU") < min(v("iii_daginik_doji", "D1_HIZA_DOGRU"), v("iv_zikzak", "D1_HIZA_DOGRU"))),
        ("(ii) D1 < (iii) D1 ve < (iv) D1", v("ii_merdiven", "D1_HIZA_DOGRU") < min(v("iii_daginik_doji", "D1_HIZA_DOGRU"), v("iv_zikzak", "D1_HIZA_DOGRU"))),
        ("(ii) D2 > (i) D2", v("ii_merdiven", "D2_HIZA_YATAY") > v("i_duz", "D2_HIZA_YATAY")),
        ("(ii) D5 > 0,9", v("ii_merdiven", "D5_ADIM_VERIMI") > 0.9),
        ("(iii) D1 dördün en büyüğü", max(k, key=lambda o: v(o, "D1_HIZA_DOGRU")) == "iii_daginik_doji"),
        ("(iii) D2 > (i) D2 ve > (iv) D2", v("iii_daginik_doji", "D2_HIZA_YATAY") > max(v("i_duz", "D2_HIZA_YATAY"), v("iv_zikzak", "D2_HIZA_YATAY"))),
        ("(iii) D3 < (i) D3", v("iii_daginik_doji", "D3_ORTUSME") < v("i_duz", "D3_ORTUSME")),
        ("(iii) D4 > (i) D4", v("iii_daginik_doji", "D4_ADIM") > v("i_duz", "D4_ADIM")),
        ("(iii) YK4 küçük mum sayımı 12 / 12 (küçük mum kapısı düzeni görmez)", R["iii_daginik_doji"]["kucuk_075"] == n),
        ("(iv) D5 < 0,2", v("iv_zikzak", "D5_ADIM_VERIMI") < 0.2),
        ("(iv) D2 > (i) D2 ve < (iii) D2", v("i_duz", "D2_HIZA_YATAY") < v("iv_zikzak", "D2_HIZA_YATAY") < v("iii_daginik_doji", "D2_HIZA_YATAY")),
    ]


def dz_sentetik() -> Dict[str, Any]:
    E = DZ_E
    R = _dz_sent_kur(E["tohum"])
    B = _dz_sent_beklenti(R)
    bes = {}                                                               # bilgi satırı (kapı değil): 5 tohumda kaç kez tuttu
    for tt in range(E["tohum"], E["tohum"] + 5):
        for a, g in _dz_sent_beklenti(_dz_sent_kur(tt)):
            bes[a] = bes.get(a, 0) + int(g)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": DZ_SURUM, "kod_sha256": _dz_sha(_DZ_DOSYA), "olcu": R,
             "beklenti": [{"madde": a, "gecti": bool(g), "bes_tohum": bes[a]} for a, g in B], "gecti": all(g for _a, g in B),
             "okuma": "EK 1 (2d0f0a2): (iii) haftalar bağımsız U(-2 S; +2 S); (iv) 0 / 1 S sırayla; mum boyu 0,30 S, gövde ~0,017 S. "
                      "İlk `test` (asıl ön kayıt beklentileriyle) EXIT 1 verdi; `kos` o zaman koşmadı."}
    _dz_json(DZ_TEST, sonuc)
    return sonuc


# ============================================================ 4) kör set 1 (A, A2), B, C, levha
def dz_kor() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    X, K, A = KB.kb_veri()
    cem, _goz = KB.kb_etiket()
    I = pd.read_csv(DZ_BETIM_CSV, dtype={"sembol": str, "T": str})
    inc = {int(r.sayfa): float(r.M9_INCELIK) for r in I.itertuples()}
    rows, W = [], {}
    for p in sorted(A, key=lambda x: x["sayfa"]):
        T = pd.Timestamp(p["T"]); t = int(p["t"]); s = int(p["s"])
        wk = KB.kb_kesik_w(X["veri"][p["sembol"]], T, t)          # T'de fiziksel kesik: pencereden sonraki bar yok
        if str(wk.index[s].date()) != str(pd.Timestamp(p["pencere_bas"]).date()) or s != t - int(p["L"]) + 1:
            raise DZHata(f"s.{p['sayfa']}: pencere anahtarla uyuşmuyor")
        o = dz_pencere(wk, s, t)
        rows.append({"sayfa": int(p["sayfa"]), "kol": p["kol"], "cemal": cem[int(p["sayfa"])], "L": int(p["L"]), "n": o["n"], "S": o["S"],
                     **{a: o[a] for a in DZ_AD}, "M9_INCELIK": inc.get(int(p["sayfa"]), float("nan"))})
        W[int(p["sayfa"])] = (wk, s, t)
    D = pd.DataFrame(rows)
    return D, {"W": W, "X": X, "K": K}


def dz_A(D: pd.DataFrame) -> Dict[str, Any]:
    E = DZ_E
    rng = np.random.default_rng(E["tohum"])
    y = (D["cemal"] == "✓").to_numpy()
    siki = (D["kol"] == "S").to_numpy()
    tab = {}
    for a in DZ_AD + ["M9_INCELIK"]:
        yon = DZ_YON.get(a, "K")
        v = D[a].to_numpy(float)
        auc = dz_auc(v[y], v[~y], yon)
        lo, hi = dz_boot(v[y], v[~y], yon, rng)
        tab[a] = {"yon": yon, "tik": [float(x) for x in v[y]], "tik_sayfa": D["sayfa"][y].tolist(),
                  "x_ort": float(np.nanmedian(v[~y])), "x_q25": float(np.nanquantile(v[~y], 0.25)), "x_q75": float(np.nanquantile(v[~y], 0.75)),
                  "auc32": auc, "auc_siki": dz_auc(v[y & siki], v[~y & siki], yon), "boot": [lo, hi],
                  "rho_incelik": dz_spearman(v, D["M9_INCELIK"].to_numpy(float)) if a != "M9_INCELIK" else 1.0}
    # permütasyon: sekiz ölçünün en büyük AUC'si (çoklu deneme düzeltmesi)
    V = {a: D[a].to_numpy(float) for a in DZ_AD}
    gozlenen = max(tab[a]["auc32"] for a in DZ_AD)
    en_iyi = max(DZ_AD, key=lambda a: tab[a]["auc32"])
    rp = np.random.default_rng(E["tohum"] + 1)
    say = 0
    for _ in range(E["perm"]):
        yp = rp.permutation(y)
        mx = max(dz_auc(V[a][yp], V[a][~yp], DZ_YON[a]) for a in DZ_AD)
        say += int(mx >= gozlenen - 1e-12)
    p = (say + 1) / (E["perm"] + 1)
    karar = {}
    for a in DZ_AD:
        r = tab[a]
        aday = r["auc32"] >= E["auc_aday"] and r["boot"][0] > 0.50 and p < E["perm_p"]
        karar[a] = "ADAY SIRALAMA ÖLÇÜSÜ" if aday else "BU ETİKETLERLE AYIRMIYOR"
    return {"tab": tab, "perm_p_enbuyuk": p, "enbuyuk_olcu": en_iyi, "enbuyuk_auc": gozlenen, "karar": karar,
            "n_tik": int(y.sum()), "n_x": int((~y).sum()), "n_tik_siki": int((y & siki).sum()), "n_x_siki": int((~y & siki).sum())}


def dz_A2(D: pd.DataFrame) -> pd.DataFrame:
    tik = D[D["cemal"] == "✓"]
    sinir = float(tik["M9_INCELIK"].max())
    x = D[(D["cemal"] == "✗") & (D["M9_INCELIK"] <= sinir)]
    return pd.concat([tik, x]).sort_values(["cemal", "M9_INCELIK"], ascending=[False, True])


def dz_B(KOR: Dict[str, Any]) -> List[Dict[str, Any]]:
    M = json.load(open(DZ_IKI_META, encoding="utf-8"))
    sy = {int(p["no"]): p for p in M["sayfalar"]}
    J = json.load(open(DZ_ORNEKLER, encoding="utf-8"))["cemal_iki_gorunum_2026_12_06"]["sayfalar"]
    F = pd.read_pickle(DZ_FIYAT_ORN)
    out = []
    for o in J:
        if "cemal_obek_hafta" not in o:
            continue
        p = sy[int(o["sayfa"])]
        T = pd.Timestamp(p["T_ilk"]); t = int(p["t_ilk"])
        g = F["veri"][p["sembol"]] if p["bolum"] == 1 else KOR["X"]["veri"][p["sembol"]]
        wk = KB.kb_kesik_w(g, T, t)                                 # ▲'de kesik; öbekler ▲ öncesinde (hafta <= 0)
        kod = dz_pencere(wk, int(p["s_ilk"]), t)
        for j, (h0, h1) in enumerate(o["cemal_obek_hafta"]):
            if h1 > 0:
                raise DZHata("öbek ▲'den sonra")
            ob = dz_pencere(wk, t + int(h0), t + int(h1))
            et = f"iki görünüm s.{o['sayfa']}" + (f" öbek {j + 1}" if len(o["cemal_obek_hafta"]) > 1 else "")
            if p["bolum"] == 2:
                et += f" (kör set s.{p['kor_sayfa']})"
            out.append({"etiket": et, "sembol": p["sembol"] if p["bolum"] == 1 else "(kör)", "obek_hafta": [h0, h1],
                        "obek": {k: ob[k] for k in ["n", "S"] + DZ_AD}, "kod": {k: kod[k] for k in ["n", "S"] + DZ_AD}})
    if len(out) != 6:
        raise DZHata(f"B: {len(out)} öbek (6 bekleniyor)")
    return out


def dz_C(KOR: Dict[str, Any], D: pd.DataFrame) -> Dict[str, Any]:
    E = DZ_E
    U = KOR["K"]["sonuc"]["uygun"]
    hisse = sorted(set(U["BIST"]) | set(U["ABD"]))
    rng = np.random.default_rng(E["tohum"])
    bas = pd.Timestamp(E["rast_bas"])
    R = []
    for h in hisse:
        w = YR.yr_haftalik(KOR["X"]["veri"][h])
        L = E["rast_L"]
        aday = [t for t in range(L - 1 + E["min_once"], len(w)) if w.index[t - L + 1] >= bas]
        if not aday:
            continue
        sec = rng.choice(aday, min(E["rast_n"], len(aday)), replace=False)
        for t in sorted(int(x) for x in sec):
            o = dz_pencere(w, t - L + 1, t)
            if np.isfinite(o["S"]):
                R.append({a: o[a] for a in DZ_AD})
    Rd = pd.DataFrame(R)
    tik = D[D["cemal"] == "✓"]
    oz = {}
    for a in DZ_AD:
        v = Rd[a].to_numpy(float); v = v[np.isfinite(v)]
        oz[a] = {"q10": float(np.quantile(v, 0.10)), "q50": float(np.quantile(v, 0.50)), "q90": float(np.quantile(v, 0.90)),
                 "tik_yuzdelik": [float((v < x).mean() + 0.5 * (v == x).mean()) for x in tik[a].to_numpy(float)]}
    return {"hisse": len(hisse), "pencere": len(Rd), "oz": oz, "tik_sayfa": tik["sayfa"].tolist()}


def dz_levha(D: pd.DataFrame, KOR: Dict[str, Any]) -> List[int]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    Ds = D[np.isfinite(D["D1_HIZA_DOGRU"])].sort_values("D1_HIZA_DOGRU")
    n = DZ_E["levha_n"]
    sec = list(Ds["sayfa"].iloc[:n]) + list(Ds["sayfa"].iloc[-n:])
    fig, axs = plt.subplots(4, 3, figsize=(18, 20))
    for k, (ax, sy) in enumerate(zip(axs.flat, sec)):
        wk, s, t = KOR["W"][int(sy)]
        g = wk.iloc[max(0, t - 51):t + 1]                          # pencere + öncesi (en çok 52 hafta); sonrası yok
        c0 = float(g["Close"].iloc[-1])
        O, H, Lo, C = (g[c].to_numpy(float) / c0 * 100 for c in ("Open", "High", "Low", "Close"))
        x = np.arange(len(g)) - (len(g) - 1)
        for i in range(len(g)):
            r = "#1b9e77" if C[i] >= O[i] else "#d95f02"
            ax.plot([x[i], x[i]], [Lo[i], H[i]], color=r, lw=0.9)
            ax.add_patch(Rectangle((x[i] - 0.33, min(O[i], C[i])), 0.66, max(abs(C[i] - O[i]), 1e-6), color=r))
        k0 = len(g) - (t - s + 1)
        ax.add_patch(Rectangle((x[k0] - 0.5, Lo[k0:].min()), (t - s + 1), H[k0:].max() - Lo[k0:].min(), fill=False, ec="#1f4e9c", lw=1.6))
        ax.set_yscale("log")
        ax.set_xticks([]); ax.set_yticks([]); ax.minorticks_off()
        dv = float(D.loc[D["sayfa"] == sy, "D1_HIZA_DOGRU"].iloc[0])
        bolum = "en düzenli" if k < n else "en düzensiz"
        sira = k + 1 if k < n else len(Ds) - (2 * n - 1 - k)
        ax.set_title(f"{bolum} · sıra {sira} / {len(Ds)} · D1 = {dv:.2f}", fontsize=13)
    fig.suptitle("Düzen levhası (D1 HIZA_DOGRU; kesik pencere, adsız, tarihsiz; çerçeve = sayfanın penceresi)", fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(DZ_LEVHA, dpi=80)
    plt.close(fig)
    return [int(x) for x in sec]


# ============================================================ 5) rapor
def _f(v: Any, k: int = 2) -> str:
    try:
        v = float(v)
    except Exception:
        return str(v)
    return "-" if not np.isfinite(v) else f"{v:.{k}f}".replace(".", ",")


def dz_rapor(T: Dict[str, Any], A: Dict[str, Any], A2: pd.DataFrame, B: List[Dict[str, Any]], C: Dict[str, Any], lev: List[int]) -> str:
    s = [f"# Küçük mum: 'öbek dizilimi / düzen' betimlemesi ({DZ_ETIKET})", "",
         f"Sürüm: {DZ_SURUM} · iş tanımı (ön kayıt) KUCUK_MUM_DUZEN_BETIM_IS_TANIMI_{DZ_ETIKET}.md (3a811de) · BETİMLEME: kapı / eşik / kural "
         "yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.", "",
         "## Sentetik test (§4.1, EK 1 ile)", "", "İlk `test` asıl ön kayıt beklentileriyle EXIT 1 verdi ((i) D1 ve (iii) D3 beklentileri ölçü tanımıyla çelişiyordu; (iii) kurgusu yazılı değildi); `kos` koşmadı. EK 1 (2d0f0a2) kör etiketlere bakılmadan beklentileri ve (iii) kurgusunu düzeltti.", "", "| pencere | " + " | ".join(DZ_AD) + " | küçük mum (0,75 S) |", "|---" * (len(DZ_AD) + 2) + "|"]
    for ad, r in T["olcu"].items():
        s.append(f"| {ad} | " + " | ".join(_f(r[a]) for a in DZ_AD) + f" | {r['kucuk_075']} / {DZ_E['sent_n']} |")
    s += [""] + [f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['madde']} (5 tohumda {b.get('bes_tohum', '-')} / 5; bilgi)" for b in T["beklenti"]] + [f"- Okuma: {T['okuma']}", ""]
    s += ["## A: kör set 1 (32 sayfa; ✓ 5, ✗ 27; SIKI kol ✓ 4, ✗ 12)", "",
          "AUC ön kayıtlı yönde (K = küçük düzen, B = büyük düzen; 0,50 = ayırmıyor); aralık sınıf içi bootstrap %95 (2.000; tohum 20261211).", "",
          "| ölçü | yön | ✓ değerleri (s.2, 9, 13, 16, 19 sırasıyla) | ✗ ortanca [Q25; Q75] | AUC 32 | AUC SIKI | bootstrap %95 | rho (incelik) | karar |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a in DZ_AD + ["M9_INCELIK"]:
        r = A["tab"][a]
        s.append(f"| {a if a != 'M9_INCELIK' else 'şerit inceliği (M9; referans)'} | {r['yon']} | " + "; ".join(_f(x) for x in r["tik"])
                 + f" | {_f(r['x_ort'])} [{_f(r['x_q25'])}; {_f(r['x_q75'])}] | {_f(r['auc32'])} | {_f(r['auc_siki'])} | "
                 f"[{_f(r['boot'][0])}; {_f(r['boot'][1])}] | {_f(r['rho_incelik'])} | {A['karar'].get(a, 'referans')} |")
    s += ["", f"- En büyük AUC: {A['enbuyuk_olcu']} ({_f(A['enbuyuk_auc'])}); permütasyon p (sekiz ölçünün en büyüğü, 2.000) = {_f(A['perm_p_enbuyuk'], 3)}.",
          f"- KARAR ETİKETİ: {dz_karar_ozet(A)}", ""]
    s += ["## A2: inceliği ✓ aralığında olan ✗ sayfalar (incelik <= ✓'lerin en büyüğü; yalnız tablo, n küçük)", "",
          "| sayfa | kol | Cemal | incelik | " + " | ".join(DZ_AD) + " |", "|---" * (len(DZ_AD) + 4) + "|"]
    for r in A2.itertuples():
        s.append(f"| {r.sayfa} | {r.kol} | {r.cemal} | {_f(r.M9_INCELIK)} | " + " | ".join(_f(getattr(r, a)) for a in DZ_AD) + " |")
    y2 = (A2["cemal"] == "✓").to_numpy()
    a2auc = {a: dz_auc(A2[a].to_numpy(float)[y2], A2[a].to_numpy(float)[~y2], DZ_YON[a]) for a in DZ_AD}
    s += ["", "A2 içinde AUC (ön kayıtlı yön; ✓ 5 / ✗ " + str(int((~y2).sum())) + "): " + "; ".join(f"{a} {_f(a2auc[a])}" for a in DZ_AD) + "."]
    for a in [x for x, k in A["karar"].items() if k.startswith("ADAY")]:
        ayri = abs(A["tab"][a]["rho_incelik"]) < DZ_E["rho_ayri"] and a2auc[a] > 0.5
        s.append(f"- Ek satır (§5) {a}: incelikle |rho| = {_f(abs(A['tab'][a]['rho_incelik']))}; A2'de AUC {_f(a2auc[a])} -> "
                 + ("incelikten ayrı bilgi taşıyor (n küçük)." if ayri else "incelikten ayrı bilgi taşıdığı gösterilemedi."))
    s += ["", "## B: Cemal'in daire içine aldığı 6 öbek / aynı sayfadaki kod kutusu (GERİYE BAKIŞLI, ± 2 hafta, n = 6; hüküm yok)", "",
          "| öbek | hisse | hafta (0 = ▲) | taraf | n | " + " | ".join(DZ_AD) + " |", "|---" * (len(DZ_AD) + 5) + "|"]
    for b in B:
        for taraf in ("obek", "kod"):
            r = b[taraf]
            s.append(f"| {b['etiket']} | {b['sembol']} | {b['obek_hafta'][0]} .. {b['obek_hafta'][1]} | {'Cemal öbeği' if taraf == 'obek' else 'kod kutusu'} | "
                     f"{r['n']} | " + " | ".join(_f(r[a]) for a in DZ_AD) + " |")
    s += ["", f"## C: rastgele taban ({C['hisse']} hisse x 25 rastgele 9 haftalık pencere, 2016 sonrası, tohum 20261211; geçerli {C['pencere']})", "",
          "| ölçü | Q10 | ortanca | Q90 | ✓ sayfaların yüzdelik sırası (s." + ", ".join(str(x) for x in C["tik_sayfa"]) + ") |", "|---|---|---|---|---|"]
    for a in DZ_AD:
        o = C["oz"][a]
        s.append(f"| {a} | {_f(o['q10'])} | {_f(o['q50'])} | {_f(o['q90'])} | " + "; ".join(_f(x) for x in o["tik_yuzdelik"]) + " |")
    s += ["", "## Göz levhası", "", f"- KM_SCR/duzen/duzen_levha.png: D1'e göre en düzenli 6 ve en düzensiz 6 kör sayfa (adsız, tarihsiz, ✓ / ✗ yazılmadı). "
          "Sayfa eşlemesi yalnız KM_SCR/duzen/duzen_sonuc.json'da.", ""]
    s += ["## Notlar", ""] + [f"- {x}" for x in DZ_NOT] + [
        "- Kör set kaynakları (fiyat, kos sonucu, anahtar) <scratchpad>/oneri_kor/kor/'dan okundu: kucuk_mum_kor_set modül değişkenleri KS_FIYAT / KS_KOS / "
        "KS_ANAHTAR bu süreçte o yollara çevrildi (dosya değişmedi); kb_veri anahtar sha256'sını kos sonucuyla denetledi. 6 hisse: <scratchpad>/oneri/yuruyen/"
        "fiyat_uzun.pkl; sayfa eşlemesi <scratchpad>/oneri_iki/iki/pdf_meta_iki.json; şerit inceliği kucuk_mum_kor_betim_2026-12-06.csv (M9).",
        "- S: pencereden önceki en çok 156 geçerli haftanın b ortancası, en az 26 (ön kayıt §3); kör set betimindeki S'den (en az 52) yalnız kısa geçmişte farklı olabilir."]
    s += ["", "## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | EVET | Getiri yok; taban: aynı havuzda rastgele 9 haftalık pencereler (C) ve kör setin rastgele kolu; permütasyon tabanı |",
          "| K2 | geleceğe bakma | EVET | Her kör sayfa ve öbek ▲ / T'de fiziksel kesik veriden (kb_kesik_w); dz_pencere girişte w.iloc[:t + 1]; S yalnız pencere öncesinden |",
          "| K3 | geçerli bar | EVET | Günlük geçerli bar (yr_haftalik) + pencere içinde haftalık V > 0 ve H > L olmayan hafta atılır (sayılır) |",
          "| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler verildi |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Kaynakla aynı düzeltilmiş tek kip; ölçüler oran / log fark (birimsiz) |",
          "| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler (kör set raporunda yazılı); sonuç yalnız bu 32 sayfa için |",
          "| K8 | örneklem ve dönem | EVET | ✓ n = 5 (SIKI'da 4): örneklem yetersiz; ✓ değerleri tek tek; sekiz ölçü için permütasyonla çoklu deneme düzeltmesi; 'bulgu' denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı 3a811de + EK 1 2d0f0a2 (yalnız sentetik test) koşudan önce commit'li; ölçü / yön / eşik (0,80; 0,50; 0,10) oradan; sentetik test koşudan önce geçti |",
          "| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere_bas ve s = t - L + 1 her sayfada denetlendi; Cemal etiketi kb_etiket (32 / 32) |",
          "| K11 | yeniden üretim | EVET | İki hücre (D1 ve D3, bir ✓ sayfası) modülden bağımsız betikle yeniden hesaplandı (BITTI'de) |",
          "| K12 | ifade | EVET | Karar etiketi ön kayıt §5 sözcükleriyle; kapı / eşik / kural yazılmadı |",
          "| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); eski köklere yazılmadı; anahtar.json / seçki anahtarı açılmadı; ağ yok; "
          "commit yok; e-posta taraması |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "", "## HATA", ""] + ([f"- {h}" for h in DZ_HATA] or ["- Yok."])
    s += ["", "## ÖNERİ (koşulmadı)", "",
          "- Düzen ölçüsünü kutu yüksekliğine göre değil, kutunun sağındaki / solundaki mumlara göre (grafik cetveli) ölçmek: Cemal'in 'bölgeler bir arada "
          "olunca görüyorum' sözü düzen için de geçerli olabilir.",
          "- Cemal'in 'düzen' tanımı gelince (ör. 'gövde ortaları tek çizgide', 'dipler aynı seviyede') o tanım ön kayıtla tek ölçü olarak yazılır ve YENİ kör "
          "etiketle sınanır (bu 32 sayfa artık ölçü seçmede kullanıldı)."]
    metin = "\n".join(s) + "\n"
    with open(DZ_RAPOR, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


def dz_karar_ozet(A: Dict[str, Any]) -> str:
    ad = [a for a, k in A["karar"].items() if k.startswith("ADAY")]
    if not ad:
        return "BU ETİKETLERLE AYIRMIYOR (sekiz ölçünün hiçbiri ön kayıt §5 şartlarını birlikte sağlamadı)."
    return "ADAY SIRALAMA ÖLÇÜSÜ: " + ", ".join(ad)


# ============================================================ 6) komutlar
def dz_test() -> Dict[str, Any]:
    T = dz_sentetik()
    log_dz.info("sentetik: %s", [(b["madde"], b["gecti"]) for b in T["beklenti"]])
    if not T["gecti"]:
        raise DZHata("sentetik test KALDI; koşu yok: " + "; ".join(b["madde"] for b in T["beklenti"] if not b["gecti"]))
    return T


def dz_kos() -> Dict[str, Any]:
    if not os.path.exists(DZ_TEST):
        raise DZHata("önce `test`")
    T = json.load(open(DZ_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha256") != _dz_sha(_DZ_DOSYA):
        raise DZHata("sentetik test geçmemiş ya da kod testten sonra değişmiş (yeniden `test`)")
    for yol in (DZ_RAPOR, DZ_CSV):
        if os.path.exists(yol) and subprocess.run(["git", "ls-files", "--error-unmatch", yol], cwd=DZ_KOK, capture_output=True).returncode == 0:
            raise DZHata(f"commit'li dosyanın üzerine yazılmaz: {os.path.basename(yol)}")
    D, KOR = dz_kor()
    if len(D) != 32 or (D["cemal"] == "✓").sum() != 5:
        raise DZHata("kör set 32 sayfa / 5 ✓ değil")
    if sorted(D.loc[D["cemal"] == "✓", "sayfa"]) != [2, 9, 13, 16, 19]:
        raise DZHata("✓ sayfaları ön kayıttan farklı")
    if D[DZ_AD].isna().any().any():
        DZ_NOT.append(f"ölçüsü boş sayfa: {D.loc[D[DZ_AD].isna().any(axis=1), 'sayfa'].tolist()}")
    A = dz_A(D)
    A2 = dz_A2(D)
    B = dz_B(KOR)
    C = dz_C(KOR, D)
    lev = dz_levha(D, KOR)
    D[["sayfa", "kol", "cemal", "L", "n", "S"] + DZ_AD + ["M9_INCELIK"]].to_csv(DZ_CSV, index=False)
    dz_rapor(T, A, A2, B, C, lev)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": DZ_SURUM, "A": A, "karar": dz_karar_ozet(A),
             "A2_sayfa": A2["sayfa"].tolist(), "B": B, "C": C, "levha_sayfa_sirasi": lev, "not": DZ_NOT}
    _dz_json(DZ_SONUC, sonuc)
    yasak = _dz_git_yasak()
    if yasak:
        raise DZHata(f"yasak dosyalar değişmiş: {yasak}")
    log_dz.info("kos: %s; en büyük AUC %s %.3f, p %.3f", sonuc["karar"], A["enbuyuk_olcu"], A["enbuyuk_auc"], A["perm_p_enbuyuk"])
    return sonuc


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_dz(_once=_CK_ONCE_DZ, _dosya="kucuk_mum_duzen_betim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_DZ", {})
    atla = ("_CK_ONCE_DZ", "_CK_KAYIT_DZ", "_cakisma_kontrol_dz", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "KS", "YR", "KB", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_dz()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: öbek dizilimi / düzen betimlemesi")
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = dz_test()
            _dz_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        else:
            S = dz_kos()
            _dz_gunluk("kos", 0, f"{S['karar']}; en büyük AUC {S['A']['enbuyuk_olcu']} {S['A']['enbuyuk_auc']:.3f}, p {S['A']['perm_p_enbuyuk']:.3f}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_dz.error("HATA: %s\n%s", e, traceback.format_exc())
        _dz_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
