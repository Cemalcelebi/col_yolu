# -*- coding: utf-8 -*-
"""
kucuk_mum_iki_gorunum.py - KÜÇÜK MUM "AYNI KOD, İKİ GÖRÜNÜM" (kanıt gösterimi; ölçüm değil) - 6 Aralık 2026 gece

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_IKI_GORUNUM_IS_TANIMI_2026-12-06.md (07d5a09)
Her sayfada AYNI kutu iki panelde: SOL = kodun kutuyu ilk gördüğü hafta (▲; veri orada fiziksel kesik; kör set görünümü),
SAĞ = aynı kutunun son hali ve sonrası (26 geçerli hafta; çalışma örneği görünümü). Dedektör yeniden yazılmaz (kucuk_mum_yuruyen).
Getiri, isabet, kutudan sonraki hareketin sayısı hesaplanmaz.

Komut (KM_SCR=<scratchpad>/oneri_iki zorunlu; oneri / oneri_kor yalnız okunur; oneri/yuruyen/anahtar.json AÇILMAZ):
  python arastirma_cikti/oneri/kucuk_mum_iki_gorunum.py pdf
Denetim (EXIT 1 ile durur): sol panelin son haftası = ▲ (28 / 28); sağ panelin ▲'ye kadarki dizisi = sol panel (fark 0);
1. bölüm kutuları = KUCUK_MUM_ORNEK_2026-12-06.md (sayı ve satır); 2. bölüm sol panel = kör set sayfası (dizi ve çerçeve);
2. bölüm sayfalarının PDF metninde sembol / ad / tarih yok.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import random
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_IG = {k: id(v) for k, v in globals().items()}

try:
    _IG_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _IG_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_iki_gorunum.py"))
IG_KLASOR = os.path.dirname(_IG_DOSYA)
IG_KOK = os.path.dirname(os.path.dirname(IG_KLASOR))
for _p in (IG_KOK, IG_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
IG_SCR = os.environ.get("KM_SCR", "").strip()
if not IG_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_iki)")
IG_SCR = os.path.abspath(IG_SCR)
if os.path.basename(os.path.normpath(IG_SCR)) != "oneri_iki":
    raise RuntimeError("KM_SCR oneri_iki olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = IG_SCR
_IG_UST = os.path.dirname(IG_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur; kör set sayfa verisi, y ekseni, metin taraması)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur; dedektör YK4: yr_haftalik, yr_yuru, yr_donemler)
import kucuk_mum_kesme_denetim as BD      # noqa: E402  (yalnız okunur; fiziksel kesme)

IG_SURUM = "kucuk_mum_iki_gorunum 1.0 (2026-12-06)"
IG_ETIKET = "2026-12-06"
IG_DIR = os.path.join(IG_SCR, "iki")
os.makedirs(IG_DIR, exist_ok=True)
IG_PDF = os.path.join(IG_KLASOR, f"KUCUK_MUM_IKI_GORUNUM_{IG_ETIKET}.pdf")
IG_MD = os.path.join(IG_KLASOR, f"KUCUK_MUM_IKI_GORUNUM_{IG_ETIKET}.md")
IG_B2_PDF = os.path.join(IG_DIR, "yalniz_2_bolum_sayfalari.pdf")       # metin taraması için (yalnız 2. bölüm)
IG_META = os.path.join(IG_DIR, "pdf_meta_iki.json")
IG_GUNLUK = os.path.join(IG_DIR, "komut_gunlugu_iki.json")
IG_BITTI = os.path.join(IG_DIR, "BITTI_IKI.md")
# kaynaklar (yalnız okunur)
IG_FIYAT_ORN = os.path.join(_IG_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")     # çalışma örneğinin verisi (`ornek`)
IG_FIYAT_KOR = os.path.join(_IG_UST, "oneri_kor", "kor", "fiyat_kor.pkl")       # kör set 1 verisi
IG_KOR_ANAHTAR = os.path.join(IG_KLASOR, f"kucuk_mum_kor_anahtar_{IG_ETIKET}.json")
IG_ORNEKLER = os.path.join(IG_KLASOR, "kucuk_mum_ornekler.json")
IG_ORN_MD = os.path.join(IG_KLASOR, f"KUCUK_MUM_ORNEK_{IG_ETIKET}.md")
IG_SEMBOL_1 = ("TEHOL", "KOCMT", "GSDDE", "OZYSR", "ESAB", "RKLB")
IG_DUZEY = ((0.75, "SIKI"), (1.00, "GEVŞEK"))
IG_E: Dict[str, Any] = {"tohum": 20261210, "gevsek_n": 5, "siki_cizilen": 7, "toplam": 52, "ciz_bas": "2019-01-01",
                        "sonrasi_n": 26, "goster_n": KS.KS_E["goster_n"], "sayfa_inc": (15.0, 7.6), "levha_n": 4, "levha_gen": 1700}
IG_KAPAK = [   # iş tanımı §6 aynen
    ("Aynı kod, iki görünüm (6 Aralık 2026)", True),
    ("", False),
    ("Soru: önce \"çok iyi\" görünen kutular kör sette neden ilgisiz göründü?", True),
    ("Her sayfada AYNI kutu iki kez çizili:", False),
    ("SOL: kodun kutuyu ilk gördüğü hafta; grafik orada kesik (kör sette gördüğün görünüm).", False),
    ("SAĞ: aynı kutunun son hali ve sonrası (çalışma örneğinde gördüğün görünüm).", False),
    ("1. bölüm (12 sayfa): çalışma örneğindeki 6 hissenin kutuları.", False),
    ("2. bölüm (16 sayfa): kör setteki 16 kutu; verdiğin ✓ / ✗ üstte yazılı.", False),
    ("Kod ve eşikler iki bölümde aynıdır. Sağdaki \"sonrası\" yalnız gösterimdir; ölçüm değildir.", False),
]
IG_SOL_BASLIK = "KODUN İLK GÖRDÜĞÜ HAFTA (grafik burada kesik)"
IG_SAG_BASLIK = "AYNI KUTU: SON HALİ VE SONRASI"
IG_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_set2.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_set3.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_secki.py", "arastirma_cikti/oneri/kucuk_mum_yuruyen.py",
                          "arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py", "arastirma_cikti/oneri/kucuk_mum_ornekler.json",
                          f"arastirma_cikti/oneri/kucuk_mum_kor_anahtar_{IG_ETIKET}.json", f"arastirma_cikti/oneri/KUCUK_MUM_ORNEK_{IG_ETIKET}.md"]
IG_HATA: List[str] = []
IG_NOT: List[str] = []

log_ig = logging.getLogger("kucuk_mum_iki_gorunum")
if not log_ig.handlers:
    log_ig.setLevel(logging.INFO)
    log_ig.propagate = False
    _fmt_ig = logging.Formatter("%(asctime)s %(levelname)s iki: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(IG_DIR, "iki.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_ig)
        log_ig.addHandler(_h)


class IGHata(RuntimeError):
    pass


def _ig_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _ig_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _ig_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(IG_GUNLUK, encoding="utf-8")) if os.path.exists(IG_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:400]})
    _ig_json(IG_GUNLUK, G)


def _ig_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + IG_YASAK, cwd=IG_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=IG_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x or "_KONTROL" in x) and not x.startswith("??")]
    return deg


def _d(x: Any) -> str:
    return str(pd.Timestamp(x).date())


# ============================================================ 1) dönemler (dedektör aynen)
def ig_donemler(g: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[float, List[Dict[str, Any]]]]:
    w = YR.yr_haftalik(g)
    Y = YR.yr_yuru(w)
    return w, Y, {p: YR.yr_donemler(w, Y, p) for p, _a in IG_DUZEY}


def _ig_ilk_pencere(Y: pd.DataFrame, t_ilk: int, p: float) -> Tuple[int, int]:
    r = Y[Y["t"] == t_ilk]
    if len(r) != 1 or not bool(r.iloc[0][f"aktif_{p}"]):
        raise IGHata(f"t={t_ilk}: yürüyüşte aktif değil")
    return int(r.iloc[0][f"L_{p}"]), int(r.iloc[0][f"s_{p}"])


def ig_orn_md_oku() -> Dict[str, Any]:
    """Çalışma örneği raporu: hisse başına sayılar + çizilen kutu satırları (hisse, düzey, baş, T_son, L, T_ilk)."""
    m = open(IG_ORN_MD, encoding="utf-8").read()
    say, satir = {}, set()
    for r in re.finditer(r"^\| (\w+) \| (BIST|ABD) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", m, re.M):
        say[r.group(1)] = tuple(int(r.group(i)) for i in range(3, 7))
    for r in re.finditer(r"^\| (\w+) \| ([Kg]\d+) \| (SIKI|GEVŞEK) \| (\d{4}-\d\d-\d\d) \.\. (\d{4}-\d\d-\d\d) \| (\d+) \|.*\| (\d{4}-\d\d-\d\d) \| [^|]+ \|$",
                         m, re.M):
        satir.add((r.group(1), r.group(3), r.group(4), r.group(5), int(r.group(6)), r.group(7)))
    return {"say": say, "satir": satir}


def ig_bolum1() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    if not os.path.exists(IG_FIYAT_ORN):
        raise IGHata("çalışma örneği fiyat dosyası yok (indirme yapılmaz; DUR)")
    X = pd.read_pickle(IG_FIYAT_ORN)
    son = pd.Timestamp(YR.YR_ESIK["veri_son"])
    c0 = pd.Timestamp(IG_E["ciz_bas"])
    tum: List[Dict[str, Any]] = []
    say: Dict[str, Tuple[int, int, int, int]] = {}
    seri: Dict[str, Any] = {}
    for s in IG_SEMBOL_1:
        if s not in X["veri"]:
            raise IGHata(f"{s}: fiyat dosyasında yok (DUR)")
        g = X["veri"][s]
        if len(g) and g.index.max() > son:
            raise IGHata(f"K2: {s} verisinde {son.date()} sonrası bar var")
        w, Y, D = ig_donemler(g)
        seri[s] = (g, w, Y)
        k = []
        for p, ad in IG_DUZEY:
            for x in D[p]:
                k.append({**x, "sembol": s, "duzey": ad, "cizilen": x["T_son"] >= c0})
        say[s] = (sum(1 for x in k if x["duzey"] == "SIKI" and x["cizilen"]), sum(1 for x in k if x["duzey"] == "SIKI"),
                  sum(1 for x in k if x["duzey"] == "GEVŞEK" and x["cizilen"]), sum(1 for x in k if x["duzey"] == "GEVŞEK"))
        tum += k
    # denetim: çalışma örneği raporuyla birebir
    R = ig_orn_md_oku()
    satir = {(x["sembol"], x["duzey"], _d(x["bas"]), _d(x["T_son"]), int(x["L"]), _d(x["T_ilk"])) for x in tum if x["cizilen"]}
    siki_c = sum(v[0] for v in say.values())
    toplam = len(tum)
    den = {"say_esit": say == R["say"], "satir_esit": satir == R["satir"], "md_satir": len(R["satir"]), "kod_satir": len(satir),
           "siki_cizilen": siki_c, "toplam": toplam, "say": say}
    if not (den["say_esit"] and den["satir_esit"] and siki_c == IG_E["siki_cizilen"] and toplam == IG_E["toplam"]):
        fark = sorted(satir ^ R["satir"])[:6]
        raise IGHata(f"1. bölüm kutuları çalışma örneği raporuyla TUTMUYOR (DUR): {den} fark {fark}")
    # sayfalar: 7 SIKI (çizilen) + 5 GEVŞEK (tohum; SIKI ile çakışmayan)
    siki = [x for x in tum if x["duzey"] == "SIKI" and x["cizilen"]]

    def _cakisir(x: Dict[str, Any]) -> bool:
        for y in siki:
            if y["sembol"] != x["sembol"]:
                continue
            if x["t_ilk"] <= y["t_son"] and y["t_ilk"] <= x["t_son"]:          # aktif dönemler kesişiyor
                return True
            if x["s"] <= y["t_son"] and y["s"] <= x["t_son"]:                  # son hal pencereleri kesişiyor
                return True
        return False
    uygun = sorted([x for x in tum if x["duzey"] == "GEVŞEK" and x["cizilen"] and not _cakisir(x)],
                   key=lambda x: (x["sembol"], x["T_ilk"], x["T_son"], x["s"]))
    sec = random.Random(IG_E["tohum"]).sample(uygun, IG_E["gevsek_n"])
    den["gevsek_cizilen"] = sum(1 for x in tum if x["duzey"] == "GEVŞEK" and x["cizilen"])
    den["gevsek_uygun"] = len(uygun)
    S = sorted(siki + sec, key=lambda x: (IG_SEMBOL_1.index(x["sembol"]), x["T_ilk"], x["esik"]))
    out = []
    for x in S:
        g, w, Y = seri[x["sembol"]]
        L_ilk, s_ilk = _ig_ilk_pencere(Y, x["t_ilk"], x["esik"])
        out.append({"bolum": 1, "sembol": x["sembol"], "duzey": x["duzey"], "esik": x["esik"], "t_ilk": x["t_ilk"], "t_son": x["t_son"],
                    "T_ilk": x["T_ilk"], "T_son": x["T_son"], "L_ilk": L_ilk, "s_ilk": s_ilk, "L_son": int(x["L"]), "s_son": int(x["s"]),
                    "donem": int(x["aktif_hafta"]), "_g": g, "_w": w})
    return out, den


def ig_bolum2() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    for f in (IG_FIYAT_KOR, IG_KOR_ANAHTAR, IG_ORNEKLER):
        if not os.path.exists(f):
            raise IGHata(f"kaynak yok (DUR): {os.path.basename(f)}")
    A = sorted([p for p in json.load(open(IG_KOR_ANAHTAR, encoding="utf-8"))["sayfalar"] if p["kol"] == "S"], key=lambda p: p["sayfa"])
    if len(A) != 16:
        raise IGHata(f"kör set SIKI kolu {len(A)} sayfa (16 bekleniyor)")
    C = {int(m["sayfa"]): m["karar"] for m in json.load(open(IG_ORNEKLER, encoding="utf-8"))["cemal_kor_set_2026_12_06"]["isaretler"]}
    X = pd.read_pickle(IG_FIYAT_KOR)
    out = []
    den = {"ilk_aktif": 0, "T_son_esit": 0, "aktif_esit": 0, "L_esit": 0}
    for p in A:
        if p["esik"] != 0.75:
            raise IGHata(f"kör set s.{p['sayfa']}: SIKI kolunun eşiği {p['esik']}")
        g = X["veri"][p["sembol"]]
        w, Y, D = ig_donemler(g)
        t = int(p["t"])
        x = [d for d in D[0.75] if d["t_ilk"] <= t <= d["t_son"]]
        if len(x) != 1:
            raise IGHata(f"kör set s.{p['sayfa']}: dönem bulunamadı")
        x = x[0]
        den["ilk_aktif"] += int(x["t_ilk"] == t)
        den["T_son_esit"] += int(_d(x["T_son"]) == _d(p["donem_T_son"]))
        den["aktif_esit"] += int(int(x["aktif_hafta"]) == int(p["donem_aktif_hafta"]))
        L_ilk, s_ilk = _ig_ilk_pencere(Y, t, 0.75)
        den["L_esit"] += int(L_ilk == int(p["L"]) and s_ilk == int(p["s"]))
        if x["t_ilk"] != t:
            IG_NOT.append(f"kör set s.{p['sayfa']}: sayfa haftası dönemin ilk aktif haftası değil (t {t}, t_ilk {x['t_ilk']}); ▲ = sayfa haftası")
        out.append({"bolum": 2, "sembol": p["sembol"], "duzey": "SIKI", "esik": 0.75, "t_ilk": t, "t_son": int(x["t_son"]),
                    "T_ilk": pd.Timestamp(p["T"]), "T_son": x["T_son"], "L_ilk": int(p["L"]), "s_ilk": int(p["s"]), "L_son": int(x["L"]),
                    "s_son": int(x["s"]), "donem": int(x["aktif_hafta"]), "kor_sayfa": int(p["sayfa"]), "karar": C.get(int(p["sayfa"]), "?"),
                    "_g": g, "_w": w})
    if any(v != 16 for v in den.values()):
        raise IGHata(f"2. bölüm kaynak denetimi tutmuyor: {den}")
    return out, den


# ============================================================ 2) panel verisi + denetim
def ig_panel(p: Dict[str, Any]) -> None:
    g, w = p["_g"], p["_w"]
    T = pd.Timestamp(p["T_ilk"])
    sol = KS.ks_sayfa_veri(g, T, p["t_ilk"])                 # kör set sayfa verisiyle AYNI işlev: T'de fiziksel kesik, son 104 hafta
    if sol.index[-1] != T:
        raise IGHata(f"{p['sembol']}: sol panelin son haftası ▲ değil")
    a = p["t_ilk"] - len(sol) + 1                            # sol panelin başladığı hafta (tam serideki sıra)
    b = min(p["t_son"] + IG_E["sonrasi_n"], len(w) - 1)
    sag = w.iloc[a:b + 1].copy()
    kol = ["Open", "High", "Low", "Close", "Volume"]
    on = sag.loc[:T]
    fark = int(not (on.index.equals(sol.index) and np.array_equal(on[kol].to_numpy(float), sol[kol].to_numpy(float))))
    p.update({"_sol": sol, "_sag": sag, "a": a, "b": b, "sol_son_T": int(sol.index[-1] == T), "fark_sag_sol": fark,
              "sonrasi": b - p["t_son"], "sol_hafta": len(sol)})
    if p["s_ilk"] < a or p["s_son"] < a:
        raise IGHata(f"{p['sembol']}: kutu penceresi sol panelin başından önce")


def ig_kor_sayfa_esit(p: Dict[str, Any]) -> int:
    """2. bölüm: sol panel = kör set sayfası (kör set pdf'inin kullandığı veri ve çerçeve; anahtar + fiyat_kor)."""
    ks = KS.ks_sayfa_veri(p["_g"], pd.Timestamp(p["T_ilk"]), p["t_ilk"])
    kol = ["Open", "High", "Low", "Close", "Volume"]
    ayni = ks.index.equals(p["_sol"].index) and np.array_equal(ks[kol].to_numpy(float), p["_sol"][kol].to_numpy(float))
    cer = (len(ks) - p["L_ilk"]) == (p["s_ilk"] - p["a"])
    return int(not (ayni and cer))


# ============================================================ 3) çizim
def _ig_mum(ax: Any, axv: Any, x: np.ndarray, O: np.ndarray, H: np.ndarray, Lo: np.ndarray, C: np.ndarray, V: np.ndarray) -> None:
    from matplotlib.patches import Rectangle
    yesil, kirmizi = "#1b9e77", "#d95f02"
    for i in range(len(x)):
        renk = yesil if C[i] >= O[i] else kirmizi
        ax.plot([x[i], x[i]], [Lo[i], H[i]], color=renk, lw=0.8, zorder=2)
        alt, ust = min(O[i], C[i]), max(O[i], C[i])
        if ust / alt < 1.0005:
            ax.plot([x[i] - 0.33, x[i] + 0.33], [alt, alt], color=renk, lw=1.0, zorder=3)
        else:
            ax.add_patch(Rectangle((x[i] - 0.33, alt), 0.66, ust - alt, facecolor=renk, edgecolor=renk, lw=0.5, zorder=3))
        axv.bar(x[i], V[i], width=0.7, color="#9a9a9a", lw=0)


def _ig_cerceve(ax: Any, x: np.ndarray, O: np.ndarray, C: np.ndarray, k0: int, k1: int) -> None:
    from matplotlib.patches import Rectangle
    ust = float(np.maximum(O[k0:k1 + 1], C[k0:k1 + 1]).max())
    alt = float(np.minimum(O[k0:k1 + 1], C[k0:k1 + 1]).min())
    ax.add_patch(Rectangle((x[k0] - 0.5, alt), x[k1] - x[k0] + 1.0, ust - alt, facecolor="#1f4e9c", alpha=0.10, edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((x[k0] - 0.5, alt), x[k1] - x[k0] + 1.0, ust - alt, facecolor="none", edgecolor="#1f4e9c", lw=1.8, zorder=4))


def ig_sayfa_ciz(plt: Any, p: Dict[str, Any], no: int, toplam: int) -> Any:
    sol, sag = p["_sol"], p["_sag"]
    c0 = float(sol["Close"].iloc[-1])                        # ▲ haftası kapanışı = 100 (iki panelde aynı)
    t0 = p["t_ilk"]

    def _diz(w: pd.DataFrame) -> Tuple[np.ndarray, ...]:
        return (w["Open"].to_numpy(float) / c0 * 100, w["High"].to_numpy(float) / c0 * 100, w["Low"].to_numpy(float) / c0 * 100,
                w["Close"].to_numpy(float) / c0 * 100, w["Volume"].to_numpy(float))
    xs = np.arange(p["a"], p["a"] + len(sol)) - t0
    xr = np.arange(p["a"], p["b"] + 1) - t0
    Os, Hs, Ls, Cs, Vs = _diz(sol)
    Or, Hr, Lr, Cr, Vr = _diz(sag)
    fig = plt.figure(figsize=IG_E["sayfa_inc"])
    if p["bolum"] == 1:
        ust = (f"Sayfa {no} / {toplam}   ·   1. bölüm   ·   {p['sembol']}   ·   {p['duzey']}   ·   ▲ {_d(p['T_ilk'])}   ·   "
               f"ilk gördüğünde kutu {p['L_ilk']} hafta   ·   son hali {p['L_son']} hafta   ·   kod {p['donem']} hafta boyunca 'kutu' saydı")
    else:
        ust = (f"Sayfa {no} / {toplam}   ·   2. bölüm   ·   {p['duzey']}   ·   ilk gördüğünde kutu {p['L_ilk']} hafta   ·   son hali "
               f"{p['L_son']} hafta   ·   kod {p['donem']} hafta boyunca 'kutu' saydı   ·   Kör sette sayfa {p['kor_sayfa']}: verdiğin karar {p['karar']}")
    fig.text(0.5, 0.965, ust, ha="center", va="center", fontsize=11, fontweight="bold")
    lo, hi = float(min(Ls.min(), Lr.min())), float(max(Hs.max(), Hr.max()))
    pay = (hi / lo) ** 0.04
    tk = KS._ks_ytik(lo / pay, hi * pay)
    vmax = float(max(Vs.max(), Vr.max())) * 1.05
    xmin, xmax = float(xr[0]) - 1.0, float(xr[-1]) + 1.0
    for j, (bas, X, (O, H, Lo, C, V), son_k) in enumerate((
            (IG_SOL_BASLIK, xs, (Os, Hs, Ls, Cs, Vs), None), (IG_SAG_BASLIK, xr, (Or, Hr, Lr, Cr, Vr), True))):
        x0 = 0.055 + j * 0.475
        ax = fig.add_axes([x0, 0.25, 0.43, 0.63])
        axv = fig.add_axes([x0, 0.10, 0.43, 0.13], sharex=ax)
        _ig_mum(ax, axv, X, O, H, Lo, C, V)
        if son_k:
            _ig_cerceve(ax, X, O, C, p["s_son"] - p["a"], p["t_son"] - p["a"])
            ax.axvline(0, color="#444444", ls="--", lw=1.1, zorder=5)
            axv.axvline(0, color="#444444", ls="--", lw=1.1, zorder=5)
        else:
            _ig_cerceve(ax, X, O, C, p["s_ilk"] - p["a"], len(X) - 1)
        ax.set_yscale("log")
        ax.set_ylim(lo / pay, hi * pay)
        ax.set_yticks(tk)
        ax.set_yticklabels([KS._ks_sayi(v) for v in tk], fontsize=9)
        ax.yaxis.set_minor_locator(__import__("matplotlib").ticker.NullLocator())
        ax.plot([0], [lo / pay * (pay ** 0.45)], marker="^", color="#1f4e9c", ms=11, zorder=6, clip_on=False)
        ax.set_xlim(xmin, xmax)
        axv.set_ylim(0, vmax)
        ax.grid(True, axis="y", color="#e3e3e3", lw=0.6, zorder=0)
        ax.tick_params(axis="x", labelbottom=False)
        ax.set_title(bas, fontsize=12, fontweight="bold")
        if j == 0:
            ax.set_ylabel("fiyat (▲ haftası kapanışı = 100)", fontsize=9)
            axv.set_ylabel("hacim", fontsize=8)
        axv.set_yticks([])
        axv.set_xlabel("hafta (0 = ▲, kodun kutuyu ilk gördüğü hafta)", fontsize=9)
        axv.tick_params(axis="x", labelsize=9)
        for a_ in (ax, axv):
            for sp in ("top", "right"):
                a_.spines[sp].set_visible(False)
    return fig


def ig_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=IG_E["sayfa_inc"])
    y = 0.86
    for m, kalin in IG_KAPAK:
        fig.text(0.07, y, m, ha="left", va="top", fontsize=15 if kalin else 13, fontweight="bold" if kalin else "normal")
        y -= 0.075
    return fig


def ig_levha(pdf: str, n: int) -> List[str]:
    from PIL import Image
    kl = os.path.join(IG_DIR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(IG_DIR):
        if f.startswith("iki_levha_") and f.endswith(".png"):
            os.remove(os.path.join(IG_DIR, f))
    dpi = int(round(IG_E["levha_gen"] / IG_E["sayfa_inc"][0]))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", "2", "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise IGHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    if len(S) != n:
        raise IGHata(f"levha: {len(S)} PNG ({n} bekleniyor)")
    out = []
    for i in range(0, n, IG_E["levha_n"]):
        im = [Image.open(x) for x in S[i:i + IG_E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw, gh * len(im)), "white")
        for j, x in enumerate(im):
            lv.paste(x, (0, j * gh))
        yol = os.path.join(IG_DIR, f"iki_levha_{i // IG_E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


# ============================================================ 4) md + pdf
def ig_md(S: List[Dict[str, Any]], den1: Dict[str, Any], den2: Dict[str, Any], meta: Dict[str, Any]) -> None:
    s = [f"# Küçük mum: aynı kod, iki görünüm ({IG_ETIKET})", "",
         f"Sürüm: {IG_SURUM} · iş tanımı KUCUK_MUM_IKI_GORUNUM_IS_TANIMI_{IG_ETIKET}.md (07d5a09) · dedektör kucuk_mum_yuruyen YK4 "
         "(SIKI 0,75; GEVŞEK 1,00), yeniden yazılmadı.",
         "GÖSTERİM, ÖLÇÜM DEĞİL: getiri, isabet ve kutudan sonraki hareketin sayısı hesaplanmadı ve yazılmadı.",
         f"PDF: KUCUK_MUM_IKI_GORUNUM_{IG_ETIKET}.pdf ({meta['pdf_sayfa']} sayfa: kapak + {meta['pdf_sayfa'] - 1}; yatay; {meta['pdf_mb']} MB).", "",
         "Sütunlar: ilk = kodun kutuyu ilk gördüğü haftada kutu uzunluğu (L, hafta); son = dönemin son aktif haftasındaki kutu uzunluğu; "
         "dönem = kodun 'kutu' dediği art arda hafta sayısı; ▲→son = ▲ haftasından dönemin son aktif haftasına kaç hafta; "
         "sonrası = sağ panelde dönemin son haftasından sonra çizilen geçerli hafta (en çok 26; veri sonu).", "",
         "## 1. bölüm: çalışma örneğinin kutuları", "",
         "| sayfa | hisse | düzey | ▲ tarihi | L ilk | L son | dönem | ▲→son | sonrası |", "|---|---|---|---|---|---|---|---|---|"]
    for p in S:
        if p["bolum"] == 1:
            s.append(f"| {p['no']} | {p['sembol']} | {p['duzey']} | {_d(p['T_ilk'])} | {p['L_ilk']} | {p['L_son']} | {p['donem']} | "
                     f"{p['t_son'] - p['t_ilk']} | {p['sonrasi']} |")
    s += ["", "## 2. bölüm: kör set 1'in 16 SIKI sayfası", "",
          "| sayfa | kör set sayfa | Cemal'in kararı | düzey | L ilk | L son | dönem | ▲→son | sonrası |", "|---|---|---|---|---|---|---|---|---|"]
    for p in S:
        if p["bolum"] == 2:
            s.append(f"| {p['no']} | {p['kor_sayfa']} | {p['karar']} | {p['duzey']} | {p['L_ilk']} | {p['L_son']} | {p['donem']} | "
                     f"{p['t_son'] - p['t_ilk']} | {p['sonrasi']} |")
    d = meta["denetim"]
    s += ["", "## Denetim (kodun içinde; biri tutmasa EXIT 1)", "",
          f"- Sol panelin son çizilen haftası = ▲: {d['sol_son_T']} / {d['sayfa']}.",
          f"- Sağ panelin ▲'ye kadarki dizisi = sol panel (tam seri ile fiziksel kesik seri; OHLCV): fark {d['fark_sag_sol']}.",
          f"- 1. bölüm: çalışma örneği raporuyla hisse başına sayılar aynı ({den1['say_esit']}); çizilen kutu satırları (hisse, düzey, baş, son, L, "
          f"T_ilk) aynı ({den1['kod_satir']} / {den1['md_satir']}); SIKI çizilen {den1['siki_cizilen']}, toplam dönem {den1['toplam']}.",
          f"- 1. bölüm GEVŞEK seçimi: çizilen {den1['gevsek_cizilen']} GEVŞEK kutudan SIKI ile çakışmayan {den1['gevsek_uygun']}; tohum "
          f"{IG_E['tohum']} ile {IG_E['gevsek_n']}.",
          f"- 2. bölüm sol panel = kör set sayfası (ks_sayfa_veri; dizi ve çerçeve): fark {d['fark_kor']}; kaynak denetimi: sayfa haftası "
          f"dönemin ilk aktif haftası {den2['ilk_aktif']} / 16, dönem sonu anahtarla aynı {den2['T_son_esit']} / 16, dönem uzunluğu aynı "
          f"{den2['aktif_esit']} / 16, ilk pencere (s, L) aynı {den2['L_esit']} / 16.",
          f"- 2. bölüm sayfalarının PDF metni (ayrı, yalnız 2. bölüm): sembol {meta['tarama_b2']['sembol']}, "
          + ", ".join(f"{k} {v}" for k, v in meta["tarama_b2"]["bulgu"].items()) + f": {'TEMİZ' if meta['tarama_b2']['temiz'] else 'TEMİZ DEĞİL'}.",
          "", "## Gösterim notları", "",
          "- İki panelin yatay ekseni aynı (hafta; 0 = ▲); sol panel ▲'de kesik, sağı boş. Dikey eksen aynı (log; ▲ haftası kapanışı = 100).",
          "- Sol çerçeve: ▲ haftasındaki kutu penceresi (kör set görünümü). Sağ çerçeve: dönemin son aktif haftasındaki kutu penceresi "
          "(çalışma örneğinin çizdiği son hal); kesikli dikey çizgi ve ▲ = ilk görülen hafta. Çerçeve yüksekliği gövde uçlarından.",
          "- Sol panel kör set sayfasıyla aynı uzunlukta (▲'den önceki en çok 104 geçerli hafta); sağ panel aynı haftadan başlar.",
          "- 1. bölüm GEVŞEK seçiminde 'SIKI ile çakışan' = aktif haftaları ya da son hal pencereleri aynı hissedeki bir SIKI kutuyla kesişen.",
          "- BIST'te 31.08.2026 sonrası (fon krizi) sağ panelde işaretlenmedi; ilgili sayfa: 1. bölüm TEHOL 2026 kutusu."]
    s += [f"- {n}" for n in IG_NOT]
    s += ["", "## HATA", ""] + ([f"- {h}" for h in IG_HATA] or ["- Yok."])
    with open(IG_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")


def ig_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    for yol in (IG_PDF, IG_MD):
        if os.path.exists(yol):
            r = subprocess.run(["git", "ls-files", "--error-unmatch", yol], cwd=IG_KOK, capture_output=True, timeout=60)
            if r.returncode == 0:
                raise IGHata(f"commit'li dosyanın üzerine yazılmaz: {os.path.basename(yol)}")
    B1, den1 = ig_bolum1()
    log_ig.info("1. bölüm: %s", {k: v for k, v in den1.items() if k != "say"})
    B2, den2 = ig_bolum2()
    log_ig.info("2. bölüm: %s", den2)
    S = B1 + B2
    if len(B1) != 12 or len(B2) != 16:
        raise IGHata(f"sayfa sayısı {len(B1)} + {len(B2)} (12 + 16 bekleniyor)")
    for i, p in enumerate(S):
        p["no"] = i + 1
        ig_panel(p)
        p["fark_kor"] = ig_kor_sayfa_esit(p) if p["bolum"] == 2 else 0
    d = {"sayfa": len(S), "sol_son_T": sum(p["sol_son_T"] for p in S), "fark_sag_sol": sum(p["fark_sag_sol"] for p in S),
         "fark_kor": sum(p["fark_kor"] for p in S)}
    if d["sol_son_T"] != 28 or d["fark_sag_sol"] or d["fark_kor"]:
        raise IGHata(f"denetim tutmuyor: {d}")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    md_ = {"Title": "Aynı kod, iki görünüm", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}
    gec, gec2 = IG_PDF + ".yaziliyor.pdf", IG_B2_PDF + ".yaziliyor.pdf"
    with PdfPages(gec, metadata=md_) as pp, PdfPages(gec2, metadata=md_) as pp2:
        f = ig_kapak(plt); pp.savefig(f); plt.close(f)
        for p in S:
            f = ig_sayfa_ciz(plt, p, p["no"], len(S))
            pp.savefig(f)
            if p["bolum"] == 2:
                pp2.savefig(f)
            plt.close(f)
    os.replace(gec, IG_PDF); os.replace(gec2, IG_B2_PDF)
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", IG_PDF], capture_output=True, text=True).stdout).group(1))
    if npg != 29:
        raise IGHata(f"PDF {npg} sayfa (29 bekleniyor)")
    tar = KS.ks_metin_tara(IG_B2_PDF)
    # iş tanımı §2'nin aynen istediği panel başlıklarındaki Türkçe sözcük havuzdaki bir sembolle aynı yazılıyorsa (ör. 'SON') izinlidir;
    # ancak o sözcük 2. bölümün kendi hisselerinden biri değilse ve sayfada başka hiçbir bulgu yoksa (ad sızıntısı değil, başlık sözcüğü)
    baslik_tok = set(re.findall(r"[^\W_]+", IG_SOL_BASLIK + " " + IG_SAG_BASLIK))
    kendi = {p["sembol"] for p in B2}
    izinli = sorted(t for t in tar["_sembol"] if t in baslik_tok and t not in kendi)
    kalan = [t for t in tar["_sembol"] if t not in izinli]
    if izinli:
        IG_NOT.append(f"2. bölüm metin taramasında {izinli} sembol havuzunda eşleşti; sözcük iş tanımı §2'nin aynen istediği panel başlığından "
                      f"('{IG_SAG_BASLIK}'), 2. bölümün hisselerinden biri değil: izinli sayıldı (başlık değiştirilmedi)")
    tar = {**tar, "temiz": (not kalan) and not any(tar["_bulgu"].values()), "sembol_sayi": len(kalan), "_sembol": kalan, "_izinli": izinli}
    lev = ig_levha(IG_PDF, len(S))
    meta = {"pdf_sayfa": npg, "pdf_mb": round(os.path.getsize(IG_PDF) / 1e6, 2), "pdf_sha256": _ig_sha(IG_PDF), "denetim": d,
            "bolum1": {k: v for k, v in den1.items()}, "bolum2": den2,
            "tarama_b2": {"temiz": tar["temiz"], "sembol": tar["sembol_sayi"], "bulgu": tar["bulgu_sayi"], "_sembol": tar["_sembol"],
                          "baslik_izinli": tar["_izinli"],
                          "_bulgu": tar["_bulgu"]},
            "levha": [os.path.basename(x) for x in lev], "not": IG_NOT, "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
            "sayfalar": [{k: (str(v) if isinstance(v, pd.Timestamp) else v) for k, v in p.items() if not k.startswith("_")} for p in S]}
    _ig_json(IG_META, meta)
    ig_md(S, den1, den2, meta)
    if not tar["temiz"]:
        raise IGHata(f"2. bölüm PDF metin taraması TEMİZ DEĞİL: {tar['_sembol']} {tar['_bulgu']}")
    yasak = _ig_git_yasak()
    if yasak:
        raise IGHata(f"yasak dosyalar değişmiş: {yasak}")
    log_ig.info("pdf: %d sayfa, %.2f MB, levha %d; denetim %s", npg, meta["pdf_mb"], len(lev), d)
    return meta


def ig_bitti() -> str:
    G = json.load(open(IG_GUNLUK, encoding="utf-8")) if os.path.exists(IG_GUNLUK) else []
    M = json.load(open(IG_META, encoding="utf-8")) if os.path.exists(IG_META) else None
    s = [f"# BITTI_IKI ({IG_SURUM})", "",
         "Yalnız gösterim (iş tanımı KUCUK_MUM_IKI_GORUNUM_IS_TANIMI_2026-12-06.md, 07d5a09): yeni kural / eşik / kutu araması yok; "
         "getiri, isabet, sonrası sayısı yok.", ""]
    if M:
        d, b1, b2 = M["denetim"], M["bolum1"], M["bolum2"]
        s += ["## Çıktı", "",
              f"- arastirma_cikti/oneri/KUCUK_MUM_IKI_GORUNUM_{IG_ETIKET}.pdf: {M['pdf_sayfa']} sayfa (kapak + {M['pdf_sayfa'] - 1}; 1. bölüm 12, "
              f"2. bölüm 16), yatay, {M['pdf_mb']} MB; sha256 `{M['pdf_sha256']}`.",
              f"- arastirma_cikti/oneri/KUCUK_MUM_IKI_GORUNUM_{IG_ETIKET}.md: sayfa tablosu (getiri sütunu yok).",
              f"- Levhalar: KM_SCR/iki/{', '.join(M['levha'])} (dörder sayfa alt alta).", "",
              "## Denetim", "",
              f"- Sol panelin son haftası = ▲: {d['sol_son_T']} / {d['sayfa']}.",
              f"- Sağ panelin ▲'ye kadarki dizisi = sol panel: fark {d['fark_sag_sol']}.",
              f"- 1. bölüm kutuları = çalışma örneği raporu: hisse başına sayılar {'aynı' if b1['say_esit'] else 'FARKLI'}; çizilen satırlar "
              f"{b1['kod_satir']} / {b1['md_satir']} {'aynı' if b1['satir_esit'] else 'FARKLI'}; SIKI çizilen {b1['siki_cizilen']}; toplam dönem "
              f"{b1['toplam']}. GEVŞEK: çizilen {b1['gevsek_cizilen']}, SIKI ile çakışmayan {b1['gevsek_uygun']}, tohum {IG_E['tohum']} ile 5.",
              f"- 2. bölüm sol panel = kör set sayfası: fark {d['fark_kor']}; sayfa haftası = dönemin ilk aktif haftası {b2['ilk_aktif']} / 16; "
              f"dönem sonu ve uzunluğu anahtarla aynı {b2['T_son_esit']} / 16, {b2['aktif_esit']} / 16; ilk pencere (s, L) {b2['L_esit']} / 16.",
              f"- 2. bölüm PDF metni (yalnız 2. bölüm sayfaları): sembol {M['tarama_b2']['sembol']}, "
              + ", ".join(f"{k} {v}" for k, v in M["tarama_b2"]["bulgu"].items()) + f": {'TEMİZ' if M['tarama_b2']['temiz'] else 'TEMİZ DEĞİL'}.",
              "- Yasak dosyalar (defterler, .claude, ornekler.json, kör anahtar, mevcut modüller, iş tanımları): git status temiz.", ""]
    s += ["## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | Gösterim; ölçüm ve kontrol kolu yok |",
          "| K2 | geleceğe bakma | EVET | Sol panel ▲'de fiziksel kesik veriden (ks_sayfa_veri; son hafta = ▲ 28 / 28); sağ panelin 'sonrası' yalnız gösterim, "
          "iş tanımının istediği; hiçbir karar / sayı sonrasından üretilmedi; veri 2026-12-04 sonrası bar içermez (denetlendi) |",
          "| K3 | geçerli bar | EVET | Haftalık bar yalnız geçerli günlerden (yr_haftalik) |",
          "| K4 | tekilleştirme | EVET | 1. bölüm: 7 SIKI + 5 GEVŞEK (SIKI ile çakışan GEVŞEK alınmadı); 2. bölüm 16 ayrı kör set sayfası |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Kaynakla aynı tek kip düzeltilmiş fiyat; iki panel ▲ kapanışı = 100 |",
          "| K7 | hayatta kalma | UYGULANMAZ | Ölçüm yok |",
          "| K8 | örneklem ve dönem | EVET | 28 sayfa gösterim; 'bulgu' denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı commit'li (07d5a09) koşudan önce; tohum 20261210 sabit; sayfa seçimi görüntüye bakılarak değişmedi |",
          "| K10 | ayrıştırma | EVET | 1. bölüm kutuları çalışma örneği md'sinden ayrıştırılan sayı ve satırlarla birebir; 2. bölüm anahtar alanları (t, L, s, dönem sonu, "
          "dönem uzunluğu) yeniden yürüyüşle 16 / 16 |",
          "| K11 | yeniden üretim | EVET | Dönemler aynı işlevlerle yeniden üretildi; sol panel kör set sayfa işleviyle, sağ panel tam seriyle karşılaştırıldı (fark 0) |",
          "| K12 | ifade | EVET | Kapak iş tanımı §6 aynen; getiri / yüzde / 'sonrasında şu kadar' yok |",
          "| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar değişmedi; eski köklere yazılmadı; oneri/yuruyen/anahtar.json açılmadı; ağ isteği yok; "
          "commit / push yok; e-posta taraması |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "",
          "## HATA", ""] + ([f"- {h}" for h in IG_HATA] or ["- Yok."])
    s += ["", "## Not", "",
          "- Kapak §6 başlığı '(6 Aralık 2026)' içerir ve 1. bölüm sayfalarında hisse adı ve ▲ tarihi yazılıdır (iş tanımı §2); metin taraması bu yüzden "
          "yalnız 2. bölüm sayfalarından kurulan ayrı PDF'te yapılır (§4) ve TEMİZ olmalıdır.",
          "- kucuk_mum_kor_set ve kucuk_mum_yuruyen içe aktarılırken KM_SCR altında kendi günlük klasörlerini açar (kor/, yuruyen/; yalnız günlük)."]
    s += [f"- {n}" for n in (M or {}).get("not", [])]
    s += ["", "## Komutlar ve EXIT", ""] + [f"- {g['zaman'][:19]} `{g['komut']}` EXIT {g['exit']}" + (f" ({g['not']})" if g.get("not") else "") for g in G]
    metin = "\n".join(s) + "\n"
    with open(IG_BITTI, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_ig(_once=_CK_ONCE_IG, _dosya="kucuk_mum_iki_gorunum.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_IG", {})
    atla = ("_CK_ONCE_IG", "_CK_KAYIT_IG", "_cakisma_kontrol_ig", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "random", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Tuple", "KS", "YR", "BD", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ig()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: aynı kod, iki görünüm (gösterim)")
    ap.add_argument("komut", choices=["pdf"])
    a = ap.parse_args()
    kod = 0
    try:
        M = ig_pdf()
        _ig_gunluk("pdf", 0, f"{M['pdf_sayfa']} sayfa; denetim {M['denetim']}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_ig.error("HATA: %s\n%s", e, traceback.format_exc())
        _ig_gunluk(a.komut, 1, str(e))
    try:
        ig_bitti()                                           # BITTI en son (EXIT dahil)
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_ig.error("BITTI yazılamadı: %s", e)
    sys.exit(kod)
