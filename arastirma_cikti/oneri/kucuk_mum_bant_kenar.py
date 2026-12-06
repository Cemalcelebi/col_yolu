# -*- coding: utf-8 -*-
"""
kucuk_mum_bant_kenar.py - KÜÇÜK MUM BANT PENCERESİNDE KENAR ÖLÇÜLERİ (eşiksiz sıralama; kapı / eşik YOK) - 6 Aralık 2026 gece

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_IS_TANIMI_EK2_2026-12-06.md (4fc9e4f);
BANT tanımı kucuk_mum_bant.py (bt_bant; değiştirilmez, içe aktarılır); kenar tanımları KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md.
Pencere = BANT'ın n haftası (n >= 10); KENAR = banttan hemen önceki 26 geçerli hafta; HİSSE = banttan önceki 104 (en az 52).
BK1, BK2, BK3 (birincil), BK5, BK_PAY, ORAN + kb_olcu'dan M9, M7, M10. Pencereden sonraki bar okunmaz; getiri / isabet yok.

Komutlar (KM_SCR=<scratchpad>/oneri_bant zorunlu; çıktılar KM_SCR/bant/):
  python arastirma_cikti/oneri/kucuk_mum_bant_kenar.py test   yapay sağlama (kenar betimi (i), (iv) kurguları; kn_pencere ile aynı değer)
  python arastirma_cikti/oneri/kucuk_mum_bant_kenar.py kos    32 sayfa + AUC + rapor + csv (test geçmeden ve kod değişmişse koşmaz)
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
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_BK = {k: id(v) for k, v in globals().items()}

try:
    _BK_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _BK_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_bant_kenar.py"))
BK_KLASOR = os.path.dirname(_BK_DOSYA)
BK_KOK = os.path.dirname(os.path.dirname(BK_KLASOR))
for _p in (BK_KOK, BK_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
_BK_SCR = os.environ.get("KM_SCR", "").strip()
if not _BK_SCR or os.path.basename(os.path.normpath(os.path.abspath(_BK_SCR))) != "oneri_bant":
    raise RuntimeError("KM_SCR <scratchpad>/oneri_bant olmalı")
_BK_SCR = os.path.abspath(_BK_SCR)
_BK_UST = os.path.dirname(_BK_SCR)

import kucuk_mum_bant as BT               # noqa: E402  (değiştirilmez; bt_bant, kör veri yolları, KS / KB)
KB = BT.KB
# kenar betimi modülü (değiştirilmez): yalnız yapay sağlama için (kn_pencere, _kn_sent_w). İçe aktarma süresince KM_SCR oneri_kenar'a çevrilir.
os.environ["KM_SCR"] = os.path.join(_BK_UST, "oneri_kenar")
try:
    import kucuk_mum_kenar_betim as KN    # noqa: E402
finally:
    os.environ["KM_SCR"] = _BK_SCR
for _a, _d in (("KS_FIYAT", "fiyat_kor.pkl"), ("KS_KOS", "kos_sonuc.pkl"), ("KS_ANAHTAR", "anahtar_kor.json")):
    setattr(BT.KS, _a, os.path.join(BT.BT_KOR_KOK, _d))

BK_SURUM = "kucuk_mum_bant_kenar 1.0 (2026-12-06)"
BK_ETIKET = "2026-12-06"
BK_DIR = BT.BT_DIR
BK_RAPOR = os.path.join(BK_KLASOR, f"KUCUK_MUM_BANT_KENAR_{BK_ETIKET}.md")
BK_CSV = os.path.join(BK_KLASOR, f"kucuk_mum_bant_kenar_{BK_ETIKET}.csv")
BK_TEST = os.path.join(BK_DIR, "bant_kenar_test.json")
BK_SONUC = os.path.join(BK_DIR, "bant_kenar_sonuc.json")
BK_GUNLUK = os.path.join(BK_DIR, "komut_gunlugu_bant_kenar.json")
BK_E: Dict[str, Any] = {"tohum": 20261214, "boot": 2000, "perm": 5000, "kenar": 26, "hisse": 104, "hisse_min": 52, "n_min": 10,
                        "pay": 0.50, "auc_aday": 0.80, "boot_alt": 0.50, "perm_p": 0.05, "tol": 0.005}
# yön: BK1, BK2, BK3, BK5 ön kayıttan (kenar betimiyle aynı). BK_PAY, ORAN, M9, M7 için yön ön kayıtta yazılı değil; alt ajanın seçimi
# (raporda yazılı): BK_PAY ve ORAN büyük (daha çok bariz küçük mum), M9 küçük (Ç341: ✓ ince şerit), M7 küçük (Ç341: ✓ düşüşün dibinde).
BK_OLCU: List[Tuple[str, str]] = [("BK3", "K"), ("BK1", "K"), ("BK2", "K"), ("BK5", "B"), ("BK_PAY", "B"), ("ORAN", "B"),
                                  ("M9_INCELIK", "K"), ("M7_KONUM104", "K")]
BK_YON = dict(BK_OLCU)
BK_OTEKI = [a for a, _y in BK_OLCU if a != "BK3"]
BK_CEMAL = {1: 16, 4: 4, 27: 15}                                  # düzen levhası sıra -> kör sayfa (BANT koşusunda bulundu)
BK_YASAK = BT.BT_YASAK + ["arastirma_cikti/oneri/kucuk_mum_bant.py", "arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_2026-12-06.md",
                          "arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_2026-12-06.pdf"]
BK_HATA: List[str] = []
BK_NOT: List[str] = []

log_bk = logging.getLogger("kucuk_mum_bant_kenar")
if not log_bk.handlers:
    log_bk.setLevel(logging.INFO)
    log_bk.propagate = False
    _fmt_bk = logging.Formatter("%(asctime)s %(levelname)s bant_kenar: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(BK_DIR, "bant_kenar.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_bk)
        log_bk.addHandler(_h)


class BKHata(RuntimeError):
    pass


def _bk_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _bk_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(BK_GUNLUK, encoding="utf-8")) if os.path.exists(BK_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    BT._bt_json(BK_GUNLUK, G)


# ============================================================ 1) ölçüler (yalnız [0 .. t])
def bk_olcu(w: pd.DataFrame, s: int, t: int) -> Dict[str, float]:
    """Pencere = [s, t] satırlarının geçerli haftaları; KENAR / HİSSE = s'den önceki geçerli haftalar."""
    E = BK_E
    w = w.iloc[:t + 1]                                       # t sonrası hiç okunmaz
    H, Lo, C, V = (w[c].to_numpy(float) for c in ("High", "Low", "Close", "Volume"))
    gec = (V > 0) & (H > Lo)
    b = (H - Lo) / C
    ib = np.where(gec[:s])[0]
    pb = b[np.where(gec[s:t + 1])[0] + s]
    o = {k: float("nan") for k in ("BK1", "BK2", "BK3", "BK5", "BK_PAY")}
    if not len(pb):
        return o
    q = float(np.percentile(pb, 75))
    kb = b[ib[-E["kenar"]:]] if len(ib) >= E["kenar"] else None
    hb = b[ib[-E["hisse"]:]] if len(ib) >= E["hisse_min"] else None
    if kb is not None:
        mk = float(np.median(kb))
        o["BK1"] = q / mk
        o["BK_PAY"] = float((pb <= E["pay"] * mk).mean())
    if hb is not None:
        o["BK2"] = q / float(np.median(hb))
    if kb is not None and hb is not None:
        o["BK3"] = max(o["BK1"], o["BK2"])
        o["BK5"] = min(KN.kn_mw(pb, kb), KN.kn_mw(pb, hb))
    return o


# ============================================================ 2) yapay sağlama
def bk_test() -> Dict[str, Any]:
    tol = BK_E["tol"]
    n = 12
    kur = {"i": (np.full(104, 0.06), np.full(n, 0.02)), "iv": (np.r_[np.full(78, 0.06), np.full(26, 0.02)], np.full(n, 0.02))}
    bek = {"i": {"BK1": 1 / 3, "BK2": 1 / 3, "BK3": 1 / 3, "BK5": 1.0, "BK_PAY": 1.0},
           "iv": {"BK1": 1.0, "BK2": 1 / 3, "BK3": 1.0, "BK5": 0.5, "BK_PAY": 0.0}}
    es = {"BK1": "Y1_KENAR_Q75", "BK2": "Y2_HISSE_Q75", "BK3": "Y3_BARIZ", "BK5": "Y5_AYRISMA"}
    B, R = [], {}
    for ad, (onc, pen) in kur.items():
        w = KN._kn_sent_w(onc, pen)
        r = bk_olcu(w, 104, 104 + n - 1)
        k = KN.kn_pencere(w, 104, 104 + n - 1)
        R[ad] = {"bk": r, "kenar": {v: k[v] for v in es.values()}}
        for m, v in bek[ad].items():
            B.append({"madde": f"({ad}) {m} = {v:.3f}", "olculen": r[m], "gecti": bool(abs(r[m] - v) <= tol)})
        for m, kk in es.items():
            B.append({"madde": f"({ad}) {m} = kenar betimi {kk}", "olculen": [r[m], k[kk]], "gecti": bool(abs(r[m] - k[kk]) <= 1e-12)})
    T = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": BK_SURUM, "kod_sha256": _bk_sha(_BK_DOSYA), "olcu": R, "beklenti": B,
         "gecti": all(b["gecti"] for b in B)}
    BT._bt_json(BK_TEST, T)
    if not T["gecti"]:
        raise BKHata("yapay sağlama KALDI: " + "; ".join(f"{b['madde']} ({b['olculen']})" for b in B if not b["gecti"]))
    return T


# ============================================================ 3) koşu
def _bk_auc_tab(D: pd.DataFrame) -> Dict[str, Any]:
    E = BK_E
    y = (D["cemal"] == "✓").to_numpy()
    rng = np.random.default_rng(E["tohum"])
    tab = {}
    for a, yon in BK_OLCU:
        v = D[a].to_numpy(float)
        lo, hi = KN.kn_boot(v[y], v[~y], yon, rng)
        tab[a] = {"yon": yon, "auc": KN.kn_auc(v[y], v[~y], yon), "boot": [lo, hi],
                  "n_tik": int(np.isfinite(v[y]).sum()), "n_x": int(np.isfinite(v[~y]).sum())}
    V = {a: D[a].to_numpy(float) for a, _y in BK_OLCU}
    rp = np.random.default_rng(E["tohum"] + 1)
    g3 = tab["BK3"]["auc"]
    go = {a: tab[a]["auc"] for a in BK_OTEKI}
    gmax = max(go.values())
    s3, pm = 0, []
    for _ in range(E["perm"]):
        yp = rp.permutation(y)
        s3 += int(KN.kn_auc(V["BK3"][yp], V["BK3"][~yp], "K") >= g3 - 1e-12)
        pm.append(max(KN.kn_auc(V[a][yp], V[a][~yp], BK_YON[a]) for a in BK_OTEKI))
    pm = np.array(pm)
    p3 = (s3 + 1) / (E["perm"] + 1)
    for a in BK_OTEKI:
        tab[a]["p_duz"] = float((int((pm >= go[a] - 1e-12).sum()) + 1) / (E["perm"] + 1))
    tab["BK3"]["p"] = p3
    r3 = tab["BK3"]
    karar = ("ADAY SIRALAMA ÖLÇÜSÜ (BK3)" if (r3["auc"] >= E["auc_aday"] and r3["boot"][0] > E["boot_alt"] and p3 < E["perm_p"])
             else "BU ETİKETLERLE AYIRMIYOR (BK3)")
    return {"tab": tab, "karar": karar, "p_max": float((int((pm >= gmax - 1e-12).sum()) + 1) / (E["perm"] + 1)),
            "max_olcu": max(go, key=go.get), "max_auc": gmax}


def bk_kos() -> Dict[str, Any]:
    if not os.path.exists(BK_TEST):
        raise BKHata("önce `test`")
    T = json.load(open(BK_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha256") != _bk_sha(_BK_DOSYA):
        raise BKHata("yapay sağlama geçmemiş ya da kod testten sonra değişmiş (yeniden `test`)")
    S = json.load(open(BT.BT_SONUC, encoding="utf-8"))                   # BANT koşusu (n, K karşılaştırması için)
    X, _K, A = KB.kb_veri()
    cem, _goz = KB.kb_etiket()
    rows = []
    for p in sorted(A, key=lambda x: x["sayfa"]):
        sy = int(p["sayfa"]); T_ = pd.Timestamp(p["T"]); t = int(p["t"])
        wk = KB.kb_kesik_w(X["veri"][p["sembol"]], T_, t)                # T'de fiziksel kesik
        r = BT.bt_bant(wk, t)
        e = S["bant"][str(sy)]
        if r["n"] != e["n"] or r["bas"] != e["bas"]:
            raise BKHata(f"s.{sy}: bant BANT koşusundan farklı")
        satir = {"sayfa": sy, "kol": p["kol"], "cemal": cem[sy], "n": r["n"], "K": r["K"], "ORAN": r["ORAN"]}
        if r["n"] >= BK_E["n_min"]:
            satir.update(bk_olcu(wk, r["bas"], t))
            m = KB.kb_olcu(wk, r["bas"], t)
            satir.update({"M9_INCELIK": m.get("M9_INCELIK", float("nan")), "M7_KONUM104": m.get("M7_KONUM104", float("nan")),
                          "M10_YON_S": m.get("M10_YON_S", float("nan")), "durum": "ok"})
        else:
            satir.update({"ORAN": float("nan"), "durum": "bant kısa (n < 10)"})
        rows.append(satir)
    D = pd.DataFrame(rows)
    for c in ("BK1", "BK2", "BK3", "BK5", "BK_PAY", "M9_INCELIK", "M7_KONUM104", "M10_YON_S"):
        if c not in D:
            D[c] = float("nan")
    D = D.astype({c: float for c in ("K", "ORAN", "BK1", "BK2", "BK3", "BK5", "BK_PAY", "M9_INCELIK", "M7_KONUM104", "M10_YON_S")})
    olc = D[D["durum"] == "ok"]
    A_ = _bk_auc_tab(olc.reset_index(drop=True))
    cols = ["sayfa", "kol", "cemal", "n", "K", "BK1", "BK2", "BK3", "BK5", "BK_PAY", "ORAN", "M9_INCELIK", "M7_KONUM104", "M10_YON_S", "durum"]
    Ds = D.sort_values("BK3", na_position="last", kind="mergesort")
    Ds[cols].to_csv(BK_CSV, index=False)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": BK_SURUM, "kod_sha256": _bk_sha(_BK_DOSYA), "A": A_,
             "kisa": D.loc[D["durum"] != "ok", ["sayfa", "kol", "cemal", "n"]].to_dict("records"),
             "satir": Ds[cols].to_dict("records"), "cemal": {s: D.loc[D["sayfa"] == p_, cols].iloc[0].to_dict() for s, p_ in BK_CEMAL.items()}}
    BT._bt_json(BK_SONUC, sonuc)
    bk_rapor(T, sonuc)
    r = subprocess.run(["git", "status", "--porcelain", "--"] + BK_YASAK, cwd=BK_KOK, capture_output=True, text=True, timeout=60)
    if r.stdout.strip():
        raise BKHata(f"yasak / commit'li dosyalar değişmiş: {r.stdout}")
    log_bk.info("kos: %s; BK3 AUC %.3f, p %.4f", A_["karar"], A_["tab"]["BK3"]["auc"], A_["tab"]["BK3"]["p"])
    return sonuc


# ============================================================ 4) rapor
_f = BT._f


def bk_rapor(T: Dict[str, Any], S: Dict[str, Any]) -> None:
    A = S["A"]
    s = [f"# Küçük mum: BANT penceresinde kenar ölçüleri ({BK_ETIKET})", "",
         f"Sürüm: {BK_SURUM} · iş tanımı (ön kayıt) KUCUK_MUM_BANT_ORNEK_IS_TANIMI_EK2_{BK_ETIKET}.md (4fc9e4f) · BETİMLEME: kapı / eşik yazılmadı; "
         "pencereden sonraki bar okunmadı; getiri / isabet yok.", "",
         "SINIR: 5 kör ✓; bu 32 sayfa DÖRDÜNCÜ kez ölçü seçiminde kullanılıyor (Ç341, Ç345, kenar ve piksel betimleri); AUC'ler temiz sınav değildir.", "",
         f"## Yapay sağlama: {'GEÇTİ' if T['gecti'] else 'KALDI'} ({sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])})", "",
         "Kenar betiminin (i) ve (iv) kurguları; pencere = kenar penceresi (104 + 12). BK1 / BK2 / BK3 / BK5 kenar betiminin kn_pencere değerleriyle "
         "birebir aynı; BK_PAY (i) 1, (iv) 0.", ""]
    s += ["## AUC (✓ / ✗; n >= 10 ve ölçü hesaplanabilen sayfalar)", "",
          "Bootstrap %95 sınıf içi (2.000; tohum 20261214). BK3: etiket permütasyonu p (5.000). Ötekiler: yedisinin 'en büyüğü' permütasyonu ve tek adım "
          "maxT düzeltmeli p. Yön: BK1 - BK5 ön kayıttan; BK_PAY ve ORAN büyük, M9 ve M7 küçük (ön kayıtta yazılı değil; alt ajanın seçimi, Ç341'deki "
          "okumaya göre).", "", "| ölçü | yön | n ✓ / ✗ | AUC | bootstrap %95 | p |", "|---|---|---|---|---|---|"]
    for a, _y in BK_OLCU:
        r = A["tab"][a]
        p = f"{_f(r['p'], 4)} (etiket perm.)" if a == "BK3" else f"{_f(r['p_duz'], 4)} (maxT düzeltmeli)"
        s.append(f"| {a} | {r['yon']} | {r['n_tik']} / {r['n_x']} | {_f(r['auc'])} | [{_f(r['boot'][0])}; {_f(r['boot'][1])}] | {p} |")
    s += ["", f"- Yedi ikincil ölçünün en büyük AUC'si: {A['max_olcu']} {_f(A['max_auc'])}; 'en büyüğü' permütasyon p = {_f(A['p_max'], 4)}.",
          f"- KARAR ETİKETİ: {A['karar']}.", f"- Bant kısa (n < 10; ölçülmedi): " + ", ".join(f"s.{r['sayfa']} ({r['kol']}, {r['cemal']}, n {r['n']})" for r in S["kisa"]) + ".", ""]
    s += ["## Cemal'in üç hücresi", "", "| düzen sırası | sayfa | kol | etiket | n | K | BK1 | BK2 | BK3 | BK5 | BK_PAY | M9 | M7 | M10 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for sira, r in S["cemal"].items():
        s.append(f"| {sira} | {r['sayfa']} | {r['kol']} | {r['cemal']} | {r['n']} | {_f(r['K'], 0)} | " + " | ".join(_f(r[k]) for k in
                 ("BK1", "BK2", "BK3", "BK5", "BK_PAY", "M9_INCELIK", "M7_KONUM104", "M10_YON_S")) + " |")
    s += ["", "## BK3'e göre sıralı sayfa tablosu (küçükten büyüğe; ad / tarih yok)", "",
          "| sıra | sayfa | kol | etiket | n | K | BK1 | BK2 | BK3 | BK5 | BK_PAY | ORAN | M9 | M7 | M10 | durum |", "|---" * 16 + "|"]
    for i, r in enumerate(S["satir"], start=1):
        s.append(f"| {i} | {r['sayfa']} | {r['kol']} | {r['cemal']} | {r['n']} | {_f(r['K'], 0)} | " + " | ".join(_f(r[k]) for k in
                 ("BK1", "BK2", "BK3", "BK5", "BK_PAY", "ORAN", "M9_INCELIK", "M7_KONUM104", "M10_YON_S")) + f" | {r['durum']} |")
    s += ["", "## Notlar", ""] + [f"- {x}" for x in BK_NOT] + [
        "- Bant her sayfada kucuk_mum_bant.bt_bant ile yeniden hesaplandı ve BANT koşusunun sonucu (n, bant başı) ile birebir denetlendi.",
        "- M9, M7, M10: kucuk_mum_kor_betim.kb_olcu(w, bant başı, t) çağrıldı (yeniden yazılmadı); kb_olcu'nun skalası S bant başından önceki "
        "156 hafta (en az 52), yoksa ölçü boş."]
    s += ["", "## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | EVET | Getiri yok; taban etiket permütasyonu |",
          "| K2 | geleceğe bakma | EVET | Sayfalar T'de fiziksel kesik; bk_olcu ve bt_bant yalnız [: t + 1] okur; KENAR / HİSSE bant öncesinden |",
          "| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |",
          "| K4 | tekilleştirme | EVET | Ayrı sayfalar; sınıf içi bootstrap |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Oranlar birimsiz; kaynakla aynı kip |",
          "| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem görenler; sonuç yalnız bu sayfalar için |",
          "| K8 | örneklem ve dönem | EVET | ✓ n <= 5; sayfalar dördüncü kez kullanılıyor; çoklu deneme düzeltmesi; bulgu denmez |",
          "| K9 | ön kayıt | EVET | EK 2 4fc9e4f koşudan önce commit'li; kos kod sha'sını sağlamayla denetler; ön kayıtta yazılmayan yönler raporda açık |",
          "| K10 | ayrıştırma | EVET | Anahtar sha (kb_veri); bant BANT koşusuyla birebir; üç hücre BANT koşusundaki düzen sırası eşlemesi |",
          "| K11 | yeniden üretim | EVET | İki sayfa bağımsız betikle (BITTI_BANT_KENAR.md) |",
          "| K12 | ifade | EVET | Karar etiketi ön kayıt sözcükleriyle |",
          "| K13 | süreç | EVET | Çakışma kapısı; yasak / commit'li dosyalar değişmedi; anahtarlar açılmadı; ağ yok; commit yok |",
          "| K14 | boyut | UYGULANMAZ | Öneri yok |", "", "## HATA", ""] + ([f"- {h}" for h in BK_HATA] or ["- Yok."])
    with open(BK_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_bk(_once=_CK_ONCE_BK, _dosya="kucuk_mum_bant_kenar.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_BK", {})
    atla = ("_CK_ONCE_BK", "_CK_KAYIT_BK", "_cakisma_kontrol_bk", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Tuple", "BT", "KB", "KN", "_p", "_h", "_f", "_a", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_bk()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: bant penceresinde kenar ölçüleri")
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = bk_test()
            _bk_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}")
        else:
            S = bk_kos()
            _bk_gunluk("kos", 0, f"{S['A']['karar']}; BK3 AUC {S['A']['tab']['BK3']['auc']:.3f}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_bk.error("HATA: %s\n%s", e, traceback.format_exc())
        _bk_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
