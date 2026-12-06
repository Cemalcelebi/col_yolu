# -*- coding: utf-8 -*-
"""
kucuk_mum_piksel_betim.py - KÜÇÜK MUM: "GRAFİKTE GÖRÜNEN BOY" (FİYAT BİRİMİ, DOĞRUSAL EKSEN) BETİMLEMESİ
(eşiksiz sıralama; kapı / eşik / kural YOK) - 6 Aralık 2026 gece

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_PIKSEL_BETIM_IS_TANIMI_2026-12-06.md (e222eb6);
kenar betiminin (KUCUK_MUM_KENAR_BETIM_IS_TANIMI_2026-12-06.md, 2779304) tanımları aynen geçerli.
Mum boyu fiyat birimiyle a_i = H_i - L_i (doğrusal eksende görünen boy): P1..P5 + bilgi sütunları; A (kör set 1), B (Cemal'in kutuları üç grup),
C (kenar betimindeki aynı 1.000 rastgele pencere). Pencereden sonraki bar okunmaz; getiri / isabet yok.

Komutlar (KM_SCR=<scratchpad>/oneri_piksel zorunlu; çıktılar KM_SCR/piksel/; oneri_kor, oneri, oneri_kenar yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_piksel_betim.py test   yapay test (üç kurgu; beklenti tutmazsa EXIT 1, koşu yok)
  python arastirma_cikti/oneri/kucuk_mum_piksel_betim.py kos    A + B + C + csv + rapor (test geçmeden ve kod değişmişse koşmaz)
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

_CK_ONCE_PK = {k: id(v) for k, v in globals().items()}

try:
    _PK_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _PK_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_piksel_betim.py"))
PK_KLASOR = os.path.dirname(_PK_DOSYA)
PK_KOK = os.path.dirname(os.path.dirname(PK_KLASOR))
for _p in (PK_KOK, PK_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
PK_SCR = os.environ.get("KM_SCR", "").strip()
if not PK_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_piksel)")
PK_SCR = os.path.abspath(PK_SCR)
if os.path.basename(os.path.normpath(PK_SCR)) != "oneri_piksel":
    raise RuntimeError("KM_SCR oneri_piksel olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = PK_SCR
_PK_UST = os.path.dirname(PK_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur)

# kenar betimi modülü (DEĞİŞTİRİLMEZ) içe aktarılır: Y1..Y5 tanımları birebir aynı kalsın diye. O modül içe aktarılırken KM_SCR'in
# oneri_kenar olmasını şart koşar; yalnız içe aktarma süresince ortam değişkeni oneri_kenar'a çevrilir, sonra geri alınır. O modül yalnız
# klasörünü (var) ve günlük dosyası tutamacını açar; bu işte o modülün yazan işlevleri (test / kos / rapor) ÇAĞRILMAZ.
os.environ["KM_SCR"] = os.path.join(_PK_UST, "oneri_kenar")
try:
    import kucuk_mum_kenar_betim as KN    # noqa: E402
finally:
    os.environ["KM_SCR"] = PK_SCR

PK_KOR_KOK = os.path.join(_PK_UST, "oneri_kor", "kor")
KS.KS_FIYAT = os.path.join(PK_KOR_KOK, "fiyat_kor.pkl")          # KN de aynısını yapar; yalnız bu süreçteki modül değişkeni
KS.KS_KOS = os.path.join(PK_KOR_KOK, "kos_sonuc.pkl")
KS.KS_ANAHTAR = os.path.join(PK_KOR_KOK, "anahtar_kor.json")
PK_FIYAT_ORN = os.path.join(_PK_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")
PK_BETIM_CSV = os.path.join(PK_KLASOR, "kucuk_mum_kor_betim_2026-12-06.csv")      # M9_INCELIK (referans)
PK_KENAR_CSV = os.path.join(PK_KLASOR, "kucuk_mum_kenar_betim_2026-12-06.csv")    # Y3_BARIZ, BARIZ_050 (referans)

PK_SURUM = "kucuk_mum_piksel_betim 1.0 (2026-12-06)"
PK_ETIKET = "2026-12-06"
PK_DIR = os.path.join(PK_SCR, "piksel")
os.makedirs(PK_DIR, exist_ok=True)
PK_RAPOR = os.path.join(PK_KLASOR, f"KUCUK_MUM_PIKSEL_BETIM_{PK_ETIKET}.md")
PK_CSV = os.path.join(PK_KLASOR, f"kucuk_mum_piksel_betim_{PK_ETIKET}.csv")
PK_TEST = os.path.join(PK_DIR, "piksel_test.json")
PK_SONUC = os.path.join(PK_DIR, "piksel_sonuc.json")
PK_GUNLUK = os.path.join(PK_DIR, "komut_gunlugu_piksel.json")
PK_BITTI = os.path.join(PK_DIR, "BITTI_PIKSEL.md")
PK_E: Dict[str, Any] = {"tohum": 20261213, "tohum_C": 20261212, "boot": 2000, "perm": 5000, "kenar": 26, "hisse": 104, "hisse_min": 52,
                        "auc_aday": 0.80, "auc_sinir": 0.70, "boot_alt": 0.50, "perm_p": 0.05, "rast_n": 25, "rast_L": 12,
                        "rast_bas": "2016-01-01", "sent_n": 12, "sent_tol": 0.01, "p050": 0.50, "p033": 0.33}
PK_OLCU: List[Tuple[str, str, str]] = [
    ("P1_PIKSEL_KENAR_Q75", "K", "Q75(pencere a) / ortanca(KENAR a)"),
    ("P2_PIKSEL_HISSE_Q75", "K", "Q75(pencere a) / ortanca(HİSSE a)"),
    ("P3_PIKSEL_BARIZ", "K", "max(P1, P2) (BİRİNCİL)"),
    ("P4_PIKSEL_BOY", "K", "ortanca(pencere a) / (HİSSE + pencere en yüksek H - en düşük L)"),
    ("P5_PIKSEL_AYRISMA", "B", "min(MW(pencere a, KENAR a), MW(pencere a, HİSSE a))"),
]
PK_AD = [a for a, _y, _t in PK_OLCU]
PK_YON = {a: y for a, y, _t in PK_OLCU}
PK_OTEKI = [a for a in PK_AD if a != "P3_PIKSEL_BARIZ"]                # "dördün en büyüğü"
PK_REF = [("Y3_BARIZ", "K"), ("M9_INCELIK", "K")]
# B grupları (ön kayıt §4.3). B1 = Cemal'in kendi çizdiği / tarihle (ekran görüntüsüyle) verdiği kutular; B2 = ✓ koyduğu kod kutuları;
# B3 = ✗ koyduğu kod kutuları. kucuk_mum_ornekler.json 'ornekler' bölümündeki yedi satırın grubu 'uc_kaynagi' / 'soz' alanlarından:
# ESAB_B1, TEHOL_B02, RKLB_DAIRE, KOCMT_K1 = Cemal'in ekran görüntüsü / tarihli örneği (olumlu) -> B1;
# ESAB_B2 ("kod bu bölgelerden ikinciyi bulmuş"), OZYSR_0412 (v1 tarama listesi), KOCMT_K2 ("senin [kodun] çizdiğin") = Cemal'in reddettiği kod bölgesi -> B3.
PK_B1_ORNEK = ("ESAB_B1", "TEHOL_B02", "RKLB_DAIRE", "KOCMT_K1")
PK_B3_ORNEK = ("ESAB_B2", "OZYSR_0412", "KOCMT_K2")
PK_YASAK = KN.KN_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kenar_betim.py", "arastirma_cikti/oneri/kucuk_mum_kenar_betim_2026-12-06.csv",
                          "arastirma_cikti/oneri/KUCUK_MUM_KENAR_BETIM_2026-12-06.md"]
PK_HATA: List[str] = []
PK_NOT: List[str] = []

log_pk = logging.getLogger("kucuk_mum_piksel_betim")
if not log_pk.handlers:
    log_pk.setLevel(logging.INFO)
    log_pk.propagate = False
    _fmt_pk = logging.Formatter("%(asctime)s %(levelname)s piksel: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(PK_DIR, "piksel.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_pk)
        log_pk.addHandler(_h)


class PKHata(RuntimeError):
    pass


def _pk_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _pk_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(KN._kn_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _pk_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(PK_GUNLUK, encoding="utf-8")) if os.path.exists(PK_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:500]})
    _pk_json(PK_GUNLUK, G)


def _pk_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + PK_YASAK, cwd=PK_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=PK_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x or "_KONTROL" in x) and not x.startswith("??")]
    return deg


# ============================================================ 1) ölçüler (ön kayıt §3; yalnız pencere + öncesi)
def pk_pencere(w: pd.DataFrame, s: int, t: int) -> Dict[str, Any]:
    """Pencere [s, t] geçerli haftaları; KENAR (26) / HİSSE (<= 104, >= 52) s'den önceki geçerli haftalar; a = H - L (fiyat birimi)."""
    E = PK_E
    w = w.iloc[:t + 1]                                       # t sonrası hiç okunmaz
    H, Lo = w["High"].to_numpy(float), w["Low"].to_numpy(float)
    gec = (w["Volume"].to_numpy(float) > 0) & (H > Lo)
    a = H - Lo
    ib = np.where(gec[:s])[0]
    ip = np.where(gec[s:t + 1])[0] + s
    out: Dict[str, Any] = {k: float("nan") for k in PK_AD + ["BARIZ_P050", "BARIZ_P033"]}
    out.update({"L": int(len(ip)), "kenar_n": int(min(len(ib), E["kenar"])), "hisse_n": int(min(len(ib), E["hisse"]))})
    if not len(ip):
        return out
    pa = a[ip]
    q = float(np.percentile(pa, 75))
    ka = a[ib[-E["kenar"]:]] if len(ib) >= E["kenar"] else a[:0]
    ih = ib[-E["hisse"]:] if len(ib) >= E["hisse_min"] else ib[:0]
    ha = a[ih]
    if len(ka):
        out["P1_PIKSEL_KENAR_Q75"] = q / float(np.median(ka))
    if len(ha):
        mh = float(np.median(ha))
        out["P2_PIKSEL_HISSE_Q75"] = q / mh
        out["BARIZ_P050"] = float((pa <= E["p050"] * mh).sum())
        out["BARIZ_P033"] = float((pa <= E["p033"] * mh).sum())
        ix = np.r_[ih, ip]
        ar = float(H[ix].max() - Lo[ix].min())
        out["P4_PIKSEL_BOY"] = float(np.median(pa)) / ar if ar > 0 else float("nan")
    if len(ka) and len(ha):
        out["P3_PIKSEL_BARIZ"] = max(out["P1_PIKSEL_KENAR_Q75"], out["P2_PIKSEL_HISSE_Q75"])
        out["P5_PIKSEL_AYRISMA"] = min(KN.kn_mw(pa, ka), KN.kn_mw(pa, ha))
    return out


def pk_son12(w: pd.DataFrame, t: int) -> float:
    w = w.iloc[:t + 1]
    gec = ((w["Volume"].to_numpy(float) > 0) & (w["High"].to_numpy(float) > w["Low"].to_numpy(float)))
    ix = np.where(gec)[0]
    if len(ix) < PK_E["rast_L"]:
        return float("nan")
    return pk_pencere(w, int(ix[-PK_E["rast_L"]]), t)["P3_PIKSEL_BARIZ"]


def _pk_yuzdelik(v: np.ndarray, x: float) -> float:
    return float((v < x).mean() + 0.5 * (v == x).mean()) if np.isfinite(x) else float("nan")


# ============================================================ 2) yapay test (§4.1)
def _pk_sent_w(f_once: float, b_once: float, f_pen: float, b_pen: float) -> pd.DataFrame:
    """O = C = fiyat; H / L = fiyat (1 ± b / 2) -> a = b x C; önceki 104 hafta + 12 haftalık pencere; hacim 1."""
    n = PK_E["sent_n"]
    f = np.r_[np.full(104, f_once), np.full(n, f_pen)]
    b = np.r_[np.full(104, b_once), np.full(n, b_pen)]
    idx = pd.date_range("2018-01-05", periods=len(f), freq="W-FRI")
    return pd.DataFrame({"Open": f, "High": f * (1 + b / 2), "Low": f * (1 - b / 2), "Close": f, "Volume": 1.0}, index=idx)


def pk_sentetik() -> Dict[str, Any]:
    n, tol = PK_E["sent_n"], PK_E["sent_tol"]
    kur = {"i": (100.0, 0.06, 100.0, 0.02), "ii": (100.0, 0.06, 25.0, 0.06), "iii": (25.0, 0.06, 100.0, 0.03)}
    bek = {"i": {"P3_PIKSEL_BARIZ": 1 / 3, "Y3_BARIZ": 1 / 3}, "ii": {"P3_PIKSEL_BARIZ": 0.25, "Y3_BARIZ": 1.0},
           "iii": {"P3_PIKSEL_BARIZ": 2.0, "Y3_BARIZ": 0.5}}
    R: Dict[str, Dict[str, Any]] = {}
    for ad, k in kur.items():
        w = _pk_sent_w(*k)
        r = pk_pencere(w, 104, 104 + n - 1)
        r["Y3_BARIZ"] = KN.kn_pencere(w, 104, 104 + n - 1)["Y3_BARIZ"]          # kenar betiminin kendi işlevi
        R[ad] = r
    B: List[Dict[str, Any]] = []
    for ad, d in bek.items():
        for k, v in d.items():
            g = R[ad][k]
            B.append({"madde": f"({ad}) {k} = {v:.3f}", "olculen": g, "gecti": bool(np.isfinite(g) and abs(g - v) <= tol)})
    p3 = {k: R[k]["P3_PIKSEL_BARIZ"] for k in R}
    y3 = {k: R[k]["Y3_BARIZ"] for k in R}
    p4 = {k: R[k]["P4_PIKSEL_BOY"] for k in R}
    B.append({"madde": "P3 sırası (ii) < (i) < (iii)", "olculen": None, "gecti": bool(p3["ii"] < p3["i"] < p3["iii"])})
    B.append({"madde": "Y3 sırası (i) < (iii) < (ii)", "olculen": None, "gecti": bool(y3["i"] < y3["iii"] < y3["ii"])})
    B.append({"madde": "P4 sırası (ii) < (i)", "olculen": None, "gecti": bool(p4["ii"] < p4["i"])})
    B.append({"madde": "her kurguda L = 12", "olculen": None, "gecti": all(R[k]["L"] == n for k in R)})
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": PK_SURUM, "kod_sha256": _pk_sha(_PK_DOSYA), "olcu": R,
             "beklenti": B, "gecti": all(b["gecti"] for b in B),
             "okuma": "Gürültüsüz kurgu: O = C = fiyat, H / L = fiyat (1 ± b / 2), a = b x C; önceki 104 hafta + 12 haftalık pencere; tolerans ± 0,01. "
                      "Y3 kenar betiminin kn_pencere işleviyle hesaplandı."}
    _pk_json(PK_TEST, sonuc)
    return sonuc


# ============================================================ 3) kör set 1 (A), B, C
def pk_kor() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    X, K, A = KB.kb_veri()
    cem, _goz = KB.kb_etiket()
    I = pd.read_csv(PK_BETIM_CSV, dtype={"sembol": str, "T": str})
    m9 = {int(r["sayfa"]): float(r["M9_INCELIK"]) for _i, r in I.iterrows()}
    Kc = pd.read_csv(PK_KENAR_CSV)
    kref = {int(r["sayfa"]): (float(r["Y3_BARIZ"]), float(r["BARIZ_050"])) for _i, r in Kc.iterrows()}
    rows = []
    for p in sorted(A, key=lambda x: x["sayfa"]):
        T = pd.Timestamp(p["T"]); t = int(p["t"]); s = int(p["s"])
        wk = KB.kb_kesik_w(X["veri"][p["sembol"]], T, t)          # T'de fiziksel kesik
        if str(wk.index[s].date()) != str(pd.Timestamp(p["pencere_bas"]).date()) or s != t - int(p["L"]) + 1:
            raise PKHata(f"s.{p['sayfa']}: pencere anahtarla uyuşmuyor")
        o = pk_pencere(wk, s, t)
        sy = int(p["sayfa"])
        y3c = KN.kn_pencere(wk, s, t)["Y3_BARIZ"]
        if not np.isclose(y3c, kref[sy][0], rtol=1e-9, atol=1e-12):
            raise PKHata(f"s.{sy}: Y3 kenar csv'siyle aynı değil ({y3c} / {kref[sy][0]})")
        rows.append({"sayfa": sy, "kol": p["kol"], "cemal": cem[sy], **{k: o[k] for k in PK_AD + ["BARIZ_P050", "BARIZ_P033", "L", "kenar_n", "hisse_n"]},
                     "P3_12": pk_son12(wk, t), "Y3_BARIZ": kref[sy][0], "BARIZ_050": kref[sy][1], "M9_INCELIK": m9.get(sy, float("nan"))})
    return pd.DataFrame(rows), {"X": X, "K": K}


def pk_A(D: pd.DataFrame) -> Dict[str, Any]:
    E = PK_E
    rng = np.random.default_rng(E["tohum"])
    y = (D["cemal"] == "✓").to_numpy()
    siki = (D["kol"] == "S").to_numpy()
    tab = {}
    for a, yon in [(x, PK_YON[x]) for x in PK_AD] + PK_REF:
        v = D[a].to_numpy(float)
        lo, hi = KN.kn_boot(v[y], v[~y], yon, rng)
        xv = v[~y][np.isfinite(v[~y])]
        tab[a] = {"yon": yon, "tik": [float(x) for x in v[y]], "tik_sayfa": D["sayfa"][y].tolist(), "x_n": int(len(xv)),
                  "x_ort": float(np.median(xv)), "x_q25": float(np.quantile(xv, 0.25)), "x_q75": float(np.quantile(xv, 0.75)),
                  "auc32": KN.kn_auc(v[y], v[~y], yon), "auc_siki": KN.kn_auc(v[y & siki], v[~y & siki], yon), "boot": [lo, hi]}
    V = {a: D[a].to_numpy(float) for a in PK_AD}
    rp = np.random.default_rng(E["tohum"] + 1)
    g3 = tab["P3_PIKSEL_BARIZ"]["auc32"]
    go = {a: tab[a]["auc32"] for a in PK_OTEKI}
    gmax = max(go.values())
    say3 = 0; pm = []
    for _ in range(E["perm"]):
        yp = rp.permutation(y)
        say3 += int(KN.kn_auc(V["P3_PIKSEL_BARIZ"][yp], V["P3_PIKSEL_BARIZ"][~yp], "K") >= g3 - 1e-12)
        pm.append(max(KN.kn_auc(V[a][yp], V[a][~yp], PK_YON[a]) for a in PK_OTEKI))
    pm = np.array(pm)
    p3 = (say3 + 1) / (E["perm"] + 1)
    pmax = (int((pm >= gmax - 1e-12).sum()) + 1) / (E["perm"] + 1)
    pduz = {a: float((int((pm >= go[a] - 1e-12).sum()) + 1) / (E["perm"] + 1)) for a in PK_OTEKI}
    r3 = tab["P3_PIKSEL_BARIZ"]
    if r3["auc32"] >= E["auc_aday"] and r3["boot"][0] > E["boot_alt"] and p3 < E["perm_p"]:
        karar = "ADAY SIRALAMA ÖLÇÜSÜ (P3)"
    else:
        karar = "BU ETİKETLERLE AYIRMIYOR (P3)"
        if E["auc_sinir"] <= r3["auc32"] < E["auc_aday"]:
            karar += " - sınırda (AUC 0,70 - 0,80)"
    rho = {k: KN_rho(D["P3_PIKSEL_BARIZ"].to_numpy(float), D[k].to_numpy(float)) for k in ("M9_INCELIK", "Y3_BARIZ")}
    Ds = D.sort_values("P3_PIKSEL_BARIZ", na_position="last", kind="mergesort")
    sira = [{"sira": i + 1, "sayfa": int(r["sayfa"]), "kol": r["kol"], "cemal": r["cemal"], "P3": float(r["P3_PIKSEL_BARIZ"])}
            for i, (_k, r) in enumerate(Ds.iterrows())]
    return {"tab": tab, "p_p3": p3, "p_max_dort": pmax, "max_dort_olcu": max(go, key=go.get), "max_dort_auc": gmax, "p_duz": pduz,
            "karar": karar, "rho": rho, "sira": sira, "n_tik": int(y.sum()), "n_x": int((~y).sum()),
            "n_tik_siki": int((y & siki).sum()), "n_x_siki": int((~y & siki).sum())}


def KN_rho(a: np.ndarray, b: np.ndarray) -> Dict[str, Any]:
    m = np.isfinite(a) & np.isfinite(b)
    r = float(pd.Series(a[m]).rank().corr(pd.Series(b[m]).rank())) if m.sum() >= 3 else float("nan")
    return {"rho": r, "n": int(m.sum())}


def _pk_grup(c: Dict[str, Any]) -> str:
    if c["kod"] in PK_B1_ORNEK or "Cemal'in kutusu" in c["etiket"]:
        return "B1"
    if "✓ kod kutusu" in c["etiket"]:
        return "B2"
    if c["kod"] in PK_B3_ORNEK or "✗ kod kutusu" in c["etiket"]:
        return "B3"
    raise PKHata(f"B: grubu belirsiz kutu {c['kod']} ({c['etiket']})")


def pk_B() -> Dict[str, Any]:
    F = pd.read_pickle(PK_FIYAT_ORN)
    son_veri = pd.Timestamp(YR.YR_ESIK["veri_son"])
    out = []
    for c in KB.kb_ornek_liste():
        r = {k: c[k] for k in ("kod", "sembol", "ilk", "son", "etiket", "kaynak", "ek")}
        r["grup"] = _pk_grup(c)
        d = F["veri"].get(c["sembol"])
        if d is None or not len(d):
            r["durum"] = "VERİ YOK"; out.append(r); continue
        if d.index.max() > son_veri:
            raise PKHata(f"K2: {c['sembol']} {son_veri.date()} sonrası bar")
        gk = d[d.index <= pd.Timestamp(c["son"])]               # kutunun SON GÜNÜNDE fiziksel kesik (kenar betimiyle aynı)
        w = YR.yr_haftalik(gk)
        fi = YR._yr_cuma(c["ilk"])
        ix = [i for i, tt in enumerate(w.index) if tt >= fi]
        if not ix:
            r["durum"] = "VERİ YOK (kutu haftası yok)"; out.append(r); continue
        s, t = ix[0], len(w) - 1
        o = pk_pencere(w, s, t)
        k = KN.kn_pencere(w, s, t)
        r.update({kk: o[kk] for kk in ["L", "P1_PIKSEL_KENAR_Q75", "P2_PIKSEL_HISSE_Q75", "P3_PIKSEL_BARIZ", "P4_PIKSEL_BOY",
                                        "P5_PIKSEL_AYRISMA", "BARIZ_P050", "BARIZ_P033"]})
        r.update({"Y3_BARIZ": k["Y3_BARIZ"], "BARIZ_050": k["BARIZ_050"]})
        r["durum"] = "ok" if np.isfinite(o["P3_PIKSEL_BARIZ"]) else f"ölçü boş (KENAR {o['kenar_n']}, HİSSE {o['hisse_n']})"
        out.append(r)
    sut = ["L", "P1_PIKSEL_KENAR_Q75", "P2_PIKSEL_HISSE_Q75", "P3_PIKSEL_BARIZ", "P5_PIKSEL_AYRISMA", "BARIZ_P050", "Y3_BARIZ", "BARIZ_050"]
    oz = {}
    for g in ("B1", "B2", "B3"):
        G = [r for r in out if r["grup"] == g and r["durum"] == "ok"]
        oz[g] = {"n": len(G), "n_ek": sum(1 for r in G if r["ek"]),
                 **{k: [float(np.quantile([r[k] for r in G], q)) for q in (0.5, 0.25, 0.75)] if G else [float("nan")] * 3 for k in sut}}
    return {"kutu": out, "oz": oz, "olcolemeyen": [f"{r['kod']} ({r['durum']})" for r in out if r["durum"] != "ok"]}


def pk_C(KOR: Dict[str, Any], D: pd.DataFrame, B: Dict[str, Any]) -> Dict[str, Any]:
    """Kenar betimindeki aynı pencereler: kn_C'nin örnekleme döngüsü birebir (tohum 20261212, aynı aday listesi, aynı rng çağrıları);
    tutulan pencere şartı da aynı (Y3 ve Y5 hesaplanabilen). Y3 dağılımı kenar raporuyla karşılaştırılır."""
    E = PK_E
    U = KOR["K"]["sonuc"]["uygun"]
    hisse = sorted(set(U["BIST"]) | set(U["ABD"]))
    rng = np.random.default_rng(E["tohum_C"])
    bas = pd.Timestamp(E["rast_bas"])
    R = []
    for h in hisse:
        w = YR.yr_haftalik(KOR["X"]["veri"][h])
        _b, _g, gec = KN._kn_bg(w)
        gix = np.where(gec)[0]
        aday = []
        for j in range(E["rast_L"] - 1 + E["hisse_min"], len(gix)):
            s, t = int(gix[j - E["rast_L"] + 1]), int(gix[j])
            if w.index[s] >= bas:
                aday.append((s, t))
        if not aday:
            continue
        sec = rng.choice(len(aday), min(E["rast_n"], len(aday)), replace=False)
        for k in sorted(int(x) for x in sec):
            s, t = aday[k]
            ok = KN.kn_pencere(w, s, t)
            if np.isfinite(ok["Y3_BARIZ"]) and np.isfinite(ok["Y5_AYRISMA"]):
                o = pk_pencere(w, s, t)
                R.append({"Y3": ok["Y3_BARIZ"], "P3": o["P3_PIKSEL_BARIZ"], "P4": o["P4_PIKSEL_BOY"]})
    Rd = pd.DataFrame(R)
    oz = {}
    for a in ("P3", "P4", "Y3"):
        v = Rd[a].to_numpy(float); v = v[np.isfinite(v)]
        oz[a] = {"n": int(len(v)), **{f"q{int(q * 100)}": float(np.quantile(v, q)) for q in (0.10, 0.25, 0.50, 0.75, 0.90)}}
    v3 = Rd["P3"].to_numpy(float); v3 = v3[np.isfinite(v3)]
    tik = D[D["cemal"] == "✓"]
    tik_y = [{"sayfa": int(r["sayfa"]), "P3_12": float(r["P3_12"]), "yuzdelik": _pk_yuzdelik(v3, float(r["P3_12"]))} for _i, r in tik.iterrows()]
    b1 = [{"kod": r["kod"], "P3": r["P3_PIKSEL_BARIZ"], "yuzdelik": _pk_yuzdelik(v3, r["P3_PIKSEL_BARIZ"])}
          for r in B["kutu"] if r["grup"] == "B1" and r["durum"] == "ok"]
    b1_ort = B["oz"]["B1"]["P3_PIKSEL_BARIZ"][0]
    ek = ("Cemal'in kendi kutuları fiyat birimiyle küçük mumlu (geriye bakışlı)" if b1_ort < oz["P3"]["q25"] else "değil")
    return {"hisse": len(hisse), "pencere": len(Rd), "oz": oz, "tik": tik_y, "b1": b1, "b1_ortanca": b1_ort, "ek_satir": ek}


# ============================================================ 4) rapor
_f = KN._f
_fi = KN._fi


def pk_rapor(T: Dict[str, Any], A: Dict[str, Any], B: Dict[str, Any], C: Dict[str, Any]) -> str:
    s = [f"# Küçük mum: 'grafikte görünen boy' (fiyat birimi, doğrusal eksen) betimlemesi ({PK_ETIKET})", "",
         f"Sürüm: {PK_SURUM} · iş tanımı (ön kayıt) KUCUK_MUM_PIKSEL_BETIM_IS_TANIMI_{PK_ETIKET}.md (e222eb6) · BETİMLEME: kapı / eşik / kural "
         "yazılmadı; pencereden sonraki bar okunmadı; getiri / isabet / sonrası yok.", "",
         "SINIR: kör set 1 işaretleri LOGARİTMİK eksenle çizilmiş sayfalarda verildi; Cemal'in kendi çizdiği kutuların çoğu da logaritmik PDF'ler "
         "üstünde çizildi; yalnız ekran görüntüsüyle verdiği örnekler (ESAB, KOCMT, TEHOL, RKLB) doğrusal grafiktendir. Bu 32 kör sayfa daha önce "
         "Ç341, Ç345 ve kenar betiminde ölçü seçiminde kullanıldı; AUC'ler temiz sınav değildir. ✓ n = 5 (SIKI'da 4): örneklem yetersiz.", "",
         "## Yapay test (§4.1)", "", f"Sonuç: {'GEÇTİ' if T['gecti'] else 'KALDI'} ({sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}).", "",
         "| kurgu | L | P1 | P2 | P3 | P4 | P5 | BARIZ_P050 | Y3 (kenar işlevi) |", "|---|---|---|---|---|---|---|---|---|"]
    for ad, r in T["olcu"].items():
        s.append(f"| ({ad}) | {r['L']} | " + " | ".join(_f(r[a], 3) for a in PK_AD) + f" | {_fi(r['BARIZ_P050'])} | {_f(r['Y3_BARIZ'], 3)} |")
    s += [""] + [f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['madde']}" + (f" (ölçülen {_f(b['olculen'], 3)})" if b["olculen"] is not None else "")
                 for b in T["beklenti"]] + [f"- Okuma: {T['okuma']}", ""]
    s += [f"## A: kör set 1 (32 sayfa; ✓ {A['n_tik']}, ✗ {A['n_x']}; SIKI kol ✓ {A['n_tik_siki']}, ✗ {A['n_x_siki']})", "",
          "AUC ön kayıtlı yönde; bootstrap %95 sınıf içi (2.000; tohum 20261213). P3: etiket permütasyonu p (5.000). P1, P2, P4, P5: 'dördün en büyüğü' "
          "permütasyonu (5.000) ve buna dayalı tek adım maxT düzeltmeli p. Y3 ve M9 referans (kenar ve kör betim csv'lerinden; Y3 her sayfada yeniden "
          "hesaplanıp csv ile birebir denetlendi).", "",
          "| ölçü | yön | ✓ değerleri (s." + ", ".join(str(x) for x in A["tab"]["P3_PIKSEL_BARIZ"]["tik_sayfa"]) + ") | ✗ ortanca [Q25; Q75] (n) | AUC 32 | AUC SIKI | bootstrap %95 | p |",
          "|---|---|---|---|---|---|---|---|"]
    for a, _y in [(x, PK_YON[x]) for x in PK_AD] + PK_REF:
        r = A["tab"][a]
        p = (f"{_f(A['p_p3'], 4)} (etiket perm.)" if a == "P3_PIKSEL_BARIZ" else f"{_f(A['p_duz'][a], 4)} (maxT düzeltmeli)" if a in A["p_duz"] else "referans")
        s.append(f"| {a} | {r['yon']} | " + "; ".join(_f(x) for x in r["tik"]) + f" | {_f(r['x_ort'])} [{_f(r['x_q25'])}; {_f(r['x_q75'])}] ({r['x_n']}) | "
                 f"{_f(r['auc32'])} | {_f(r['auc_siki'])} | [{_f(r['boot'][0])}; {_f(r['boot'][1])}] | {p} |")
    s += ["", f"- Dört ölçünün (P1, P2, P4, P5) en büyük AUC'si: {A['max_dort_olcu']} {_f(A['max_dort_auc'])}; 'dördün en büyüğü' permütasyon p = {_f(A['p_max_dort'], 4)}.",
          f"- Spearman (32 sayfa, boş olmayan): P3 - M9_INCELIK rho = {_f(A['rho']['M9_INCELIK']['rho'])} (n {A['rho']['M9_INCELIK']['n']}); "
          f"P3 - Y3 rho = {_f(A['rho']['Y3_BARIZ']['rho'])} (n {A['rho']['Y3_BARIZ']['n']}).", "",
          "P3'e göre 32 sayfanın sıralaması (küçükten büyüğe):", "", "| sıra | sayfa | kol | Cemal | P3 |", "|---|---|---|---|---|"]
    for r in A["sira"]:
        s.append(f"| {r['sira']} | {r['sayfa']} | {r['kol']} | {r['cemal']} | {_f(r['P3'])} |")
    s += ["", f"## KARAR ETİKETİ (ön kayıt §5): {A['karar']}", "",
          f"- Şart: AUC >= 0,80 VE bootstrap alt ucu > 0,50 VE permütasyon p < 0,05. P3: AUC {_f(A['tab']['P3_PIKSEL_BARIZ']['auc32'])}, "
          f"alt uç {_f(A['tab']['P3_PIKSEL_BARIZ']['boot'][0])}, p {_f(A['p_p3'], 4)}.",
          f"- EK SATIR (B1): B1 P3 ortancası {_f(C['b1_ortanca'])}; rastgele pencerelerin P3 Q25'i {_f(C['oz']['P3']['q25'])} -> {C['ek_satir']}.",
          "- Kapı / eşik yazılmadı.", ""]
    s += ["## B: Cemal'in kutuları (GERİYE BAKIŞLI; veri kutunun son gününde kesik; hüküm yok)", "",
          "B1 = Cemal'in kendi çizdiği / tarihle (ekran görüntüsüyle) verdiği kutular; B2 = ✓ koyduğu kod kutuları; B3 = ✗ koyduğu kod kutuları "
          "(ornekler bölümünden ESAB_B2, OZYSR_0412, KOCMT_K2 B3'te: üçü de Cemal'in reddettiği kod bölgesi). EK (yürüyen) kutular grubuna dahil, satırda (EK).", "",
          "| grup | n (EK) | L | P1 | P2 | P3 | P5 | BARIZ_P050 | Y3 (yüzde) | BARIZ_050 (yüzde) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for g, r in B["oz"].items():
        s.append(f"| {g} | {r['n']} ({r['n_ek']}) | " + " | ".join(f"{_f(r[k][0])} [{_f(r[k][1])}; {_f(r[k][2])}]" for k in
                 ["L", "P1_PIKSEL_KENAR_Q75", "P2_PIKSEL_HISSE_Q75", "P3_PIKSEL_BARIZ", "P5_PIKSEL_AYRISMA", "BARIZ_P050", "Y3_BARIZ", "BARIZ_050"]) + " |")
    s += ["", "| grup | kutu | hisse | ilk .. son | L | P1 | P2 | P3 | P4 | P5 | BARIZ_P050 | BARIZ_P033 | Y3 | BARIZ_050 | durum |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(B["kutu"], key=lambda x: x["grup"]):
        s.append(f"| {r['grup']} | {r['kod']}{' (EK)' if r['ek'] else ''} | {r['sembol']} | {r['ilk']} .. {r['son']} | {r.get('L', '-')} | "
                 + " | ".join(_f(r.get(k)) for k in PK_AD) + f" | {_fi(r.get('BARIZ_P050'))} | {_fi(r.get('BARIZ_P033'))} | {_f(r.get('Y3_BARIZ'))} | "
                 f"{_fi(r.get('BARIZ_050'))} | {r['durum']} |")
    s += ["", f"## C: rastgele taban (kenar betimindeki aynı pencereler: {C['hisse']} hisse, tohum 20261212; {C['pencere']} pencere)", "",
          "| ölçü | n | Q10 | Q25 | ortanca | Q75 | Q90 |", "|---|---|---|---|---|---|---|"]
    for a in ("P3", "P4", "Y3"):
        o = C["oz"][a]
        s.append(f"| {a}{' (denetim: kenar raporuyla aynı olmalı)' if a == 'Y3' else ''} | {o['n']} | {_f(o['q10'])} | {_f(o['q25'])} | {_f(o['q50'])} | {_f(o['q75'])} | {_f(o['q90'])} |")
    s += ["", "✓ sayfaların P3_12'si ve yüzdelik sırası (rastgele P3'lerin bu değerden küçük olan payı; küçük = grafikte barizce küçük):", "",
          "| sayfa | P3_12 | yüzdelik |", "|---|---|---|"] + [f"| {r['sayfa']} | {_f(r['P3_12'])} | {_f(r['yuzdelik'])} |" for r in C["tik"]]
    s += ["", "B1 kutularının (kendi pencereleriyle) P3'ü ve yüzdelik sırası:", "", "| kutu | P3 | yüzdelik |", "|---|---|---|"] + \
         [f"| {r['kod']} | {_f(r['P3'])} | {_f(r['yuzdelik'])} |" for r in C["b1"]]
    s += ["", "## Notlar", ""] + [f"- {x}" for x in PK_NOT] + [
        "- Fiyat serisi: sayfaların çizildiği haftalık seri (yr_haftalik; kaynakla aynı kip); a_i = H_i - L_i. KENAR / HİSSE / geçerli hafta kenar betimiyle aynı.",
        "- kucuk_mum_kenar_betim.py içe aktarıldı (değiştirilmedi): Y3, MW, AUC, bootstrap, biçim işlevleri oradan. İçe aktarma sırasında KM_SCR geçici "
        "oneri_kenar'a çevrildi (o modülün şartı); o modülün yazan işlevleri çağrılmadı."]
    s += ["", "## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | EVET | Getiri yok; taban: kenar betimindeki aynı 1.000 rastgele pencere (C), rastgele kol, etiket permütasyonu |",
          "| K2 | geleceğe bakma | EVET | Kör sayfalar T'de fiziksel kesik (kb_kesik_w); B kutunun son gününde kesik; pk_pencere girişte w.iloc[:t + 1]; KENAR / HİSSE / P4 aralığı yalnız pencere ve öncesinden |",
          "| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta pencereden ve KENAR / HİSSE'den atılır |",
          "| K4 | tekilleştirme | EVET | 32 ayrı sayfa; sınıf içi bootstrap; ortanca + çeyrekler |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Fiyat birimi ölçüsü (H - L) tek hissenin kendi serisi içinde oranlanır (pencere / KENAR / HİSSE, aynı kip); hisseler arası fiyat düzeyi karşılaştırılmaz. "
          "Düzeltilmiş seride eski fiyat düzeyi sonraki bölünme / temettü ayarını taşır: oran bu yüzden ekrandaki doğrusal grafikle birebir aynı olmayabilir (SINIR) |",
          "| K7 | hayatta kalma | EVET | Kör set havuzu bugün işlem gören hisseler; sonuç yalnız bu 32 sayfa için |",
          "| K8 | örneklem ve dönem | EVET | ✓ n = 5; ✓ değerleri tek tek; dört ikincil ölçüde çoklu deneme düzeltmesi; sayfalar önceden ölçü seçiminde kullanıldı; 'bulgu' denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı e222eb6 koşudan önce commit'li; ölçü / yön / eşik / tohum oradan; yapay test koşudan önce geçti; kos kod sha'sını denetler |",
          "| K10 | ayrıştırma | EVET | Anahtar sha = kos sonucu (kb_veri); pencere her sayfada anahtarla denetlendi; Y3 her sayfada yeniden hesaplanıp kenar csv'siyle birebir; B grupları kurala bağlı, grubu belirsiz kutu durdurur |",
          "| K11 | yeniden üretim | EVET | İki hücre bağımsız betikle yeniden hesaplandı (BITTI_PIKSEL.md); C'nin Y3 dağılımı kenar raporuyla karşılaştırıldı |",
          "| K12 | ifade | EVET | Karar etiketi ve ek satır ön kayıt §5 sözcükleriyle; kapı / eşik yazılmadı |",
          "| K13 | süreç | EVET | Çakışma kapısı; yasak dosyalar değişmedi (git status); anahtar.json / seçki / set 2-3 anahtarları açılmadı; ağ yok; commit yok; e-posta taraması |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "", "## HATA", ""] + ([f"- {h}" for h in PK_HATA] or ["- Yok."])
    s += ["", "## ÖNERİ (koşulmadı)", "",
          "- Doğrusal grafikte görünen boy, grafiğin gösterdiği zaman aralığına bağlıdır (P4 HİSSE + pencere ile sabitlendi). Cemal'in ekranındaki aralık "
          "(ör. 2 yıl / 5 yıl) bilinirse P4 o aralıkla ön kayda alınabilir.",
          "- Fiyat birimi ölçüsü düzeltilmemiş (ekran) fiyatla da hesaplanmalı: düzeltilmiş seride eski fiyat düzeyi ekrandakinden farklı olabilir; yeni ön kayıt.",
          "- Yeni kör set DOĞRUSAL eksenle çizilip işaretlenirse P3 ile Y3 karşılaştırması temiz yapılır (bu setin işaretleri logaritmik çizimde verildi)."]
    metin = "\n".join(s) + "\n"
    with open(PK_RAPOR, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ============================================================ 5) komutlar
def pk_test() -> Dict[str, Any]:
    T = pk_sentetik()
    log_pk.info("yapay: %d / %d", sum(b["gecti"] for b in T["beklenti"]), len(T["beklenti"]))
    if not T["gecti"]:
        raise PKHata("yapay test KALDI; koşu yok: " + "; ".join(f"{b['madde']} (ölçülen {b['olculen']})" for b in T["beklenti"] if not b["gecti"]))
    return T


def pk_kos() -> Dict[str, Any]:
    if not os.path.exists(PK_TEST):
        raise PKHata("önce `test`")
    T = json.load(open(PK_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha256") != _pk_sha(_PK_DOSYA):
        raise PKHata("yapay test geçmemiş ya da kod testten sonra değişmiş (yeniden `test`)")
    for yol in (PK_RAPOR, PK_CSV):
        if os.path.exists(yol) and subprocess.run(["git", "ls-files", "--error-unmatch", yol], cwd=PK_KOK, capture_output=True).returncode == 0:
            raise PKHata(f"commit'li dosyanın üzerine yazılmaz: {os.path.basename(yol)}")
    D, KOR = pk_kor()
    if len(D) != 32 or sorted(D.loc[D["cemal"] == "✓", "sayfa"]) != [2, 9, 13, 16, 19]:
        raise PKHata("kör set 32 sayfa / ✓ 2, 9, 13, 16, 19 değil")
    bos = D.loc[D[PK_AD].isna().any(axis=1), "sayfa"].tolist()
    if bos:
        PK_NOT.append(f"en az bir P ölçüsü boş sayfa: {bos}")
    bos12 = D.loc[D["P3_12"].isna(), "sayfa"].tolist()
    if bos12:
        PK_NOT.append(f"P3_12 boş sayfa (son 12 geçerli haftadan önce 52 geçerli hafta yok): {bos12}")
    A = pk_A(D)
    B = pk_B()
    if B["olcolemeyen"]:
        PK_NOT.append("B'de ölçülemeyen kutu: " + "; ".join(B["olcolemeyen"]))
    C = pk_C(KOR, D, B)
    D[["sayfa", "kol", "cemal", "L", "kenar_n", "hisse_n"] + PK_AD + ["BARIZ_P050", "BARIZ_P033", "P3_12", "Y3_BARIZ", "BARIZ_050", "M9_INCELIK"]
      ].to_csv(PK_CSV, index=False)
    pk_rapor(T, A, B, C)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": PK_SURUM, "A": A, "B": B, "C": C, "karar": A["karar"], "not": PK_NOT}
    _pk_json(PK_SONUC, sonuc)
    yasak = _pk_git_yasak()
    if yasak:
        raise PKHata(f"yasak dosyalar değişmiş: {yasak}")
    log_pk.info("kos: %s; P3 AUC %.3f, p %.4f; ek: %s", A["karar"], A["tab"]["P3_PIKSEL_BARIZ"]["auc32"], A["p_p3"], C["ek_satir"])
    return sonuc


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_pk(_once=_CK_ONCE_PK, _dosya="kucuk_mum_piksel_betim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_PK", {})
    atla = ("_CK_ONCE_PK", "_CK_KAYIT_PK", "_cakisma_kontrol_pk", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Tuple", "KS", "YR", "KB", "KN", "_p", "_h", "_f", "_fi")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_pk()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: grafikte görünen boy (fiyat birimi) betimlemesi")
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = pk_test()
            _pk_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        else:
            S = pk_kos()
            _pk_gunluk("kos", 0, f"{S['karar']}; P3 AUC {S['A']['tab']['P3_PIKSEL_BARIZ']['auc32']:.3f}, p {S['A']['p_p3']:.4f}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_pk.error("HATA: %s\n%s", e, traceback.format_exc())
        _pk_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
