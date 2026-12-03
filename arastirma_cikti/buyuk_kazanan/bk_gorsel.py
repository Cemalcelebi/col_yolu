"""BK GÖRSEL KOL (büyük kazanan anatomisi): görüntü okuyan bir model yalnız sinyal ÖNCESİ grafikten 60 günde büyük kazananı (BK) büyük
kayıptan (BKy) ayırabiliyor mu? Ön kayıt: arastirma_cikti/buyuk_kazanan/BK_GORSEL_ON_KAYIT.md

Komutlar:
  python arastirma_cikti/buyuk_kazanan/bk_gorsel.py uret                         setler + levhalar + tek grafikler + anahtar (repo dışı)
  python arastirma_cikti/buyuk_kazanan/bk_gorsel.py sahte                        puanlama fonksiyonunu sentetik yanıtlarla sınar
  python arastirma_cikti/buyuk_kazanan/bk_gorsel.py sizinti                      sızıntı denetimi -> gorsel/sizinti.json
  python arastirma_cikti/buyuk_kazanan/bk_gorsel.py puanla <yanit> <okuyucu>     yanıt satırları `numara | puan | gerekçe` -> gorsel/puan_<okuyucu>.json
  python arastirma_cikti/buyuk_kazanan/bk_gorsel.py gemini                       GEMİNİ-200 (tek grafik) + KÖR-48 (levha) Gemini'ye okutulur
Veri: yalnız KEŞİF paketi (bk_ortak.bk_veri_yukle; giriş <= 2024-12-31). Mühür dizini açılmaz. Anahtar repo dışında (/root/.kasa/ham/bk/gorsel).
Dış istek: yalnız generativelanguage.googleapis.com; istek gövdesinde yalnız görüntü ve soru metni. Colab'da kod değişirse çalışma zamanını
yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKG = {k: id(v) for k, v in globals().items()}

import base64  # noqa: E402
import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_BKG_DIZIN = os.path.dirname(os.path.abspath(__file__))
if _BKG_DIZIN not in sys.path:
    sys.path.insert(0, _BKG_DIZIN)

bkglog = logging.getLogger("col.bk_gorsel")
if not bkglog.handlers:
    _bkg_h = logging.StreamHandler(sys.stderr)
    _bkg_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_gorsel: %(message)s", "%H:%M:%S"))
    bkglog.addHandler(_bkg_h)
    bkglog.setLevel(logging.INFO)
    bkglog.propagate = False

BKG_SURUM = "BK_GORSEL v1.0 (2026-12-03): kör grafik setleri, puanlama (AUC), Gemini okuması"
BKG_AYAR: Dict[str, Any] = {
    "tohum": 20261203,
    "havuz": {"tur": "ruzgar", "sg60_min": 0.030, "onceki_gecerli_bar_min": 250, "gosterge_bar_min": 319,
              "gecerli_bar": "H > L, V > 0, O/H/L/C sonlu", "giris_son": "2024-12-31"},
    "grafik": {"bar": 120, "bb": (20, 2.0), "sma": (50, 200), "olcek": "pencerenin ilk barının kapanışı = 100", "y": "log",
               "levha_px": (2400, 3000), "etiketli_px": (3000, 4000), "tek_px": (1400, 1000), "dpi": 100},
    "set": {"kor_cift": 24, "etiketli_cift": 12, "gemini_cift": 100, "levha_grafik": 6},
    "olcu": {"bootstrap": 5000, "yukselir": 4, "duser": 2, "ayiriyor": "AUC %95 aralığının alt ucu > 0,50"},
    "gemini": {"taban": "https://generativelanguage.googleapis.com/v1beta", "yeniden_dene": 5, "art_arda_hata": 10, "sicaklik": 0.0,
               "zaman_asimi": 180},
}
GORSEL_DIZIN = os.path.join(_BKG_DIZIN, "gorsel")
KASA_DIZIN = os.environ.get("BKG_KASA", "/root/.kasa/ham/bk/gorsel")
ANAHTAR_YOL = os.path.join(KASA_DIZIN, "anahtar.json")
TEK_DIZIN = os.path.join(KASA_DIZIN, "tek")
GEMINI_YANIT = os.path.join(KASA_DIZIN, "gemini_yanit.jsonl")


class BKGHata(RuntimeError):
    """Durdurucu hata: veri / set / anahtar / sızıntı / erişim."""


def _sha_dosya(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _repo_disi(yol: str) -> None:
    kok = os.path.realpath(os.path.dirname(os.path.dirname(_BKG_DIZIN)))
    if os.path.realpath(yol).startswith(kok + os.sep):
        raise BKGHata(f"anahtar / kasa yolu repo içinde: {yol}")


# ================================================================ 1) HAVUZ
def bkg_havuz(V: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, np.ndarray]]:
    """Olay havuzu ve olay başına geçerli bar indeksleri (yalnız t ve öncesi)."""
    A = BKG_AYAR["havuz"]
    O = V["olaylar"]
    R = O[(O.tur == A["tur"]) & (O.sg60 >= A["sg60_min"]) & ((O.BK == 1) | (O.BKy == 1))].copy()
    if (R.giris > pd.Timestamp(A["giris_son"])).any():
        raise BKGHata("havuzda giriş > 2024-12-31 olay var (keşif dışı)")
    if ((R.BK == 1) & (R.BKy == 1)).any():
        raise BKGHata("BK ve BKy aynı olayda")
    Om, Hm, Lm, Cm, Vm = V["O"], V["H"], V["L"], V["C"], V["V"]
    idx: Dict[str, np.ndarray] = {}
    once, topl = [], []
    for oid, r in R.iterrows():
        k = V["kol"][r.sembol]; ti = int(r.t_i)
        if V["tarih"][ti] != pd.Timestamp(r.tarih):
            raise BKGHata(f"{oid}: t_i tarihi olay tarihiyle aynı değil")
        o, h, lo, c, v = (np.asarray(m[:ti + 1, k], dtype=float) for m in (Om, Hm, Lm, Cm, Vm))
        g = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & np.isfinite(c) & np.isfinite(v) & (h > lo) & (v > 0)
        ii = np.flatnonzero(g)
        idx[oid] = ii
        once.append(int((ii < ti).sum())); topl.append(len(ii))
    R["gb_once"] = once; R["gb_topl"] = topl
    R = R[(R.gb_once >= A["onceki_gecerli_bar_min"]) & (R.gb_topl >= A["gosterge_bar_min"])].copy()
    R["sinif"] = np.where(R.BK == 1, "BK", "BKy")
    R["yc"] = [f"{t.year}Q{(t.month - 1) // 3 + 1}" for t in pd.to_datetime(R.tarih)]
    R["yil"] = pd.to_datetime(R.tarih).dt.year
    bkglog.info("havuz: %d olay (BK %d, BKy %d)", len(R), int((R.sinif == "BK").sum()), int((R.sinif == "BKy").sum()))
    return R, {k: idx[k] for k in R.index}


def bkg_esle(R: pd.DataFrame, n_cift: int, rng: np.random.Generator, yasak_olay: set, yasak_sembol: set) -> List[Tuple[str, str]]:
    """Her BK'ye aynı yıl-çeyrekten (yoksa aynı yıldan) bir BKy; set içinde sembol tekil; yasak olay / sembol dışında."""
    bk = [o for o in R.index[R.sinif == "BK"] if o not in yasak_olay and R.at[o, "sembol"] not in yasak_sembol]
    bk = list(np.array(bk)[rng.permutation(len(bk))])
    kullanilan_s = set(); kullanilan_o = set(); ciftler = []
    for b in bk:
        if len(ciftler) >= n_cift:
            break
        sb = R.at[b, "sembol"]
        if sb in kullanilan_s:
            continue
        aday_taban = R[(R.sinif == "BKy") & ~R.index.isin(list(yasak_olay | kullanilan_o)) & ~R.sembol.isin(list(yasak_sembol | kullanilan_s | {sb}))]
        aday = aday_taban[aday_taban.yc == R.at[b, "yc"]]
        if aday.empty:
            aday = aday_taban[aday_taban.yil == R.at[b, "yil"]]
        if aday.empty:
            continue
        y = aday.index[int(rng.integers(len(aday)))]
        ciftler.append((b, y)); kullanilan_s |= {sb, R.at[y, "sembol"]}; kullanilan_o |= {b, y}
    if len(ciftler) < n_cift:
        raise BKGHata(f"yalnız {len(ciftler)} çift kurulabildi (istenen {n_cift})")
    return ciftler


# ================================================================ 2) GRAFİK
def bkg_seri(V: Dict[str, Any], R: pd.DataFrame, oid: str, ii: np.ndarray) -> pd.DataFrame:
    """Son 120 geçerli bar (t dahil) + göstergeler (önceki barlardan), ilk kapanış = 100. Tarih / sembol taşımaz."""
    G = BKG_AYAR["grafik"]
    k = V["kol"][R.at[oid, "sembol"]]; ti = int(R.at[oid, "t_i"])
    if ii.max() > ti:
        raise BKGHata(f"{oid}: t sonrası bar kullanıldı (geleceğe bakma)")
    D = pd.DataFrame({a: np.asarray(V[a][ii, k], dtype=float) for a in ("O", "H", "L", "C", "V")})
    n, s = G["bb"]
    D["bb_orta"] = D.C.rolling(n, min_periods=n).mean()
    sd = D.C.rolling(n, min_periods=n).std(ddof=0)
    D["bb_ust"] = D.bb_orta + s * sd; D["bb_alt"] = D.bb_orta - s * sd
    for m in G["sma"]:
        D[f"sma{m}"] = D.C.rolling(m, min_periods=m).mean()
    D = D.iloc[-G["bar"]:].reset_index(drop=True)
    if len(D) != G["bar"] or D[["bb_orta", "sma50", "sma200"]].isna().any().any():
        raise BKGHata(f"{oid}: pencere eksik ya da gösterge boş")
    olc = 100.0 / D.C.iloc[0]
    for c in ("O", "H", "L", "C", "bb_orta", "bb_ust", "bb_alt", "sma50", "sma200"):
        D[c] = D[c] * olc
    D["V"] = D.V / D.V.max()
    D["x"] = np.arange(-G["bar"] + 1, 1)
    return D


def _ciz(ax, axv, D: pd.DataFrame, baslik: Optional[str], fs: float, lejant: bool) -> None:
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
    yuk, dus = "#1a9850", "#d73027"
    x = D.x.values
    for xi, o, h, lo, c in zip(x, D.O.values, D.H.values, D.L.values, D.C.values):
        col = yuk if c >= o else dus
        ax.vlines(xi, lo, h, color=col, linewidth=1.0, zorder=3)
        alt, ust = (o, c) if c >= o else (c, o)
        if ust - alt < 1e-9 * max(1.0, ust):
            ax.hlines(alt, xi - 0.35, xi + 0.35, color=col, linewidth=1.2, zorder=4)
        else:
            ax.add_patch(Rectangle((xi - 0.35, alt), 0.7, ust - alt, facecolor=col, edgecolor=col, linewidth=0.6, zorder=4))
    ax.fill_between(x, D.bb_alt, D.bb_ust, color="#7b3294", alpha=0.07, zorder=1)
    ax.plot(x, D.bb_ust, color="#7b3294", lw=1.1, ls="--", label="Bollinger (20, 2)", zorder=2)
    ax.plot(x, D.bb_alt, color="#7b3294", lw=1.1, ls="--", zorder=2)
    ax.plot(x, D.bb_orta, color="#7b3294", lw=1.0, ls=":", label="BB middle (SMA20)", zorder=2)
    ax.plot(x, D.sma50, color="#f28e2b", lw=1.8, label="SMA50", zorder=2)
    ax.plot(x, D.sma200, color="#1f4e9c", lw=1.8, label="SMA200", zorder=2)
    ax.set_yscale("log")
    # eksen: mumlar + SMA50 / SMA200 (Bollinger ani sıçramada çok genişleyip mumları ezer: bant eksen dışında kırpılır)
    yy = np.concatenate([D.L.values, D.H.values, D.sma50.values, D.sma200.values])
    yy = yy[np.isfinite(yy) & (yy > 0)]
    ax.set_ylim(yy.min() * 0.95, yy.max() * 1.05)
    ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 1.5, 2.0, 3.0, 5.0, 7.0), numticks=20))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlim(-G_BAR + 0.2, 1.8)
    ax.grid(True, alpha=0.25, lw=0.6)
    ax.tick_params(labelsize=fs * 0.8, labelbottom=False)
    ax.set_ylabel("price (first close = 100, log)", fontsize=fs * 0.75)
    if baslik is not None:
        ax.set_title(baslik, fontsize=fs * 1.4, fontweight="bold", loc="left")
    if lejant:
        ax.legend(loc="upper left", fontsize=fs * 0.6, framealpha=0.8, ncol=2)
    renk = np.where(D.C.values >= D.O.values, "#7fbf7b", "#f4a582")
    axv.bar(x, D.V.values, width=0.75, color=renk, edgecolor="none")
    axv.set_xlim(-G_BAR + 0.2, 1.8); axv.set_ylim(0, 1.05)
    axv.set_yticks([]); axv.set_ylabel("volume", fontsize=fs * 0.75)
    axv.set_xticks([-119, -100, -80, -60, -40, -20, 0])
    axv.tick_params(labelsize=fs * 0.8)
    axv.set_xlabel("bar (0 = last bar)", fontsize=fs * 0.75)
    axv.grid(True, axis="x", alpha=0.25, lw=0.6)


G_BAR = BKG_AYAR["grafik"]["bar"]


def _png_temiz(fig, yol: str) -> None:
    """Kaydet; PIL ile yeniden kodla (metin / zaman / yazılım parçası yok)."""
    from PIL import Image
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=BKG_AYAR["grafik"]["dpi"], facecolor="white", metadata={"Software": None})
    b.seek(0)
    im = Image.open(b).convert("RGB")
    im.info.clear()
    im.save(yol, format="PNG", optimize=False)


def bkg_levha(seriler: List[Tuple[str, pd.DataFrame]], yol: str, px: Tuple[int, int], sutun: int, ust_baslik: Optional[str] = None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    dpi = BKG_AYAR["grafik"]["dpi"]
    satir = int(np.ceil(len(seriler) / sutun))
    fig = plt.figure(figsize=(px[0] / dpi, px[1] / dpi), dpi=dpi, facecolor="white")
    ust = 0.955 if ust_baslik else 0.975
    from matplotlib.gridspec import GridSpecFromSubplotSpec
    gs = GridSpec(satir, sutun, figure=fig, hspace=0.20, wspace=0.16, left=0.06, right=0.985, top=ust, bottom=0.035)
    fs = 17
    for i, (ad, D) in enumerate(seriler):
        r, c = divmod(i, sutun)
        ic = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[r, c], height_ratios=[3.2, 1.0], hspace=0.05)
        ax = fig.add_subplot(ic[0]); axv = fig.add_subplot(ic[1], sharex=ax)
        _ciz(ax, axv, D, ad, fs, lejant=True)
    if ust_baslik:
        fig.suptitle(ust_baslik, fontsize=40, fontweight="bold", x=0.02, ha="left", y=0.99)
    _png_temiz(fig, yol)
    plt.close(fig)


def bkg_tek(D: pd.DataFrame, yol: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    px = BKG_AYAR["grafik"]["tek_px"]; dpi = BKG_AYAR["grafik"]["dpi"]
    fig = plt.figure(figsize=(px[0] / dpi, px[1] / dpi), dpi=dpi, facecolor="white")
    gs = GridSpec(2, 1, figure=fig, height_ratios=[3.2, 1.0], hspace=0.06, left=0.08, right=0.985, top=0.975, bottom=0.08)
    ax = fig.add_subplot(gs[0]); axv = fig.add_subplot(gs[1], sharex=ax)
    _ciz(ax, axv, D, None, 15, lejant=True)
    _png_temiz(fig, yol)
    plt.close(fig)


# ================================================================ 3) SORU METİNLERİ
SORU_KOR = """# Cemal icin: bu metni her KOR levhayla (BK_KOR_levha_1..8.png) birlikte Qwen'e ver; yaniti satir satir bir .txt'ye kopyala.

You are looking at a sheet of 6 stock charts. Each chart is an anonymous US stock: daily candlesticks for the last 120 trading days
up to and including the signal day (bar 0 = the last bar shown; nothing after bar 0 is shown). Green candle = close above open, red = close
below open. Overlays: Bollinger Bands (20, 2) with the middle band (SMA20), the 50-day moving average (orange) and the 200-day moving average
(blue). Volume bars are at the bottom (unitless). Price is rescaled so that the first bar's close = 100, on a log axis; the real price level is
not shown. All of these are volatile stocks. Roughly half of all the charts in this exercise rose by at least 50% over the next 60 trading
days; the other half fell by at least 33% over the next 60 trading days.

Task: for each of the 6 charts on this sheet (use the number in each chart's title), give a score from 1 to 5:
5 = a large rise is very likely, 4 = a rise is more likely, 3 = cannot tell, 2 = a fall is more likely, 1 = a large fall is very likely,
and a one-sentence reason based only on what you see in the chart. Do not give 3 to everything; separate them even if you are unsure.

OUTPUT FORMAT (mandatory, nothing else, one line per chart):
number | score | reason
"""

SORU_ETIKETLI = """# Cemal icin: iki etiketli levhayi (BK_ETIKETLI_A.png ve BK_ETIKETLI_B.png) bu metinle birlikte ayni anda Qwen'e ver.

You are given two sheets of 12 stock charts each. Each chart is an anonymous US stock: daily candlesticks for the last 120 trading days up to
and including the signal day (bar 0 = the last bar shown; nothing after bar 0 is shown). Green candle = close above open, red = close below
open. Overlays: Bollinger Bands (20, 2) with the middle band (SMA20), the 50-day moving average (orange) and the 200-day moving average (blue).
Volume bars at the bottom (unitless). Price rescaled so that the first bar's close = 100, log axis. All are volatile stocks.

Sheet A = stocks that ROSE by at least 50% over the next 60 trading days.
Sheet B = stocks that FELL by at least 33% over the next 60 trading days.
Both sheets show ONLY the period BEFORE the move.

Task: list at most 8 visual differences that separate group A from group B and that could be measured from the chart. For each one give:
(a) what you see;
(b) how to turn it into a number (for example: "the lows of the last 20 bars are rising", "close is above the upper Bollinger band on bar 0",
    "volume of the last 5 bars divided by the average volume of the previous 50 bars");
(c) count it: in how many of the 12 A charts and in how many of the 12 B charts it is present (list the chart labels).
Mark anything you are not sure about with "not sure". If you see no real difference, say "no difference".
"""

SORU_TEK = """You are looking at one stock chart: an anonymous US stock, daily candlesticks for the last 120 trading days up to and including the
signal day (bar 0 = the last bar shown; nothing after bar 0 is shown). Green candle = close above open, red = close below open. Overlays:
Bollinger Bands (20, 2) with the middle band (SMA20), the 50-day moving average (orange) and the 200-day moving average (blue). Volume bars at
the bottom (unitless). Price rescaled so that the first bar's close = 100, on a log axis; the real price level is not shown. This is a
volatile stock. Roughly half of the charts in this exercise rose by at least 50% over the next 60 trading days; the other half fell by at
least 33% over the next 60 trading days.

Task: give a score from 1 to 5: 5 = a large rise is very likely, 4 = a rise is more likely, 3 = cannot tell, 2 = a fall is more likely,
1 = a large fall is very likely, and a one-sentence reason based only on what you see in the chart. Avoid 3 unless you truly cannot tell.

OUTPUT FORMAT (mandatory, exactly one line, nothing else):
score | reason
"""


# ================================================================ 4) ÜRET
def bkg_uret() -> Dict[str, Any]:
    import bk_ortak as BK
    if os.path.exists(ANAHTAR_YOL):
        raise BKGHata(f"anahtar zaten var ({ANAHTAR_YOL}); yeniden üretim setleri değiştirmez ama eski anahtarı ezmemek için önce elle taşı")
    _repo_disi(KASA_DIZIN)
    os.makedirs(GORSEL_DIZIN, exist_ok=True); os.makedirs(TEK_DIZIN, exist_ok=True)
    V = BK.bk_veri_yukle()
    R, idx = bkg_havuz(V)
    S = BKG_AYAR["set"]
    rng = np.random.default_rng(BKG_AYAR["tohum"])
    gem = bkg_esle(R, S["gemini_cift"], rng, set(), set())
    gem_olay = {o for c in gem for o in c}; gem_sem = {R.at[o, "sembol"] for o in gem_olay}
    kor = gem[:S["kor_cift"]]  # gem zaten rastgele sırada; KÖR-48 = ilk 24 çift (GEMİNİ-200'ün alt kümesi)
    eti = bkg_esle(R, S["etiketli_cift"], rng, gem_olay, gem_sem)
    # KÖR-48
    kor_olay = [o for c in kor for o in c]
    kor_olay = list(np.array(kor_olay)[rng.permutation(len(kor_olay))])
    kor_no = {i + 1: o for i, o in enumerate(kor_olay)}
    for lv in range(len(kor_olay) // S["levha_grafik"]):
        ser = [(str(no), bkg_seri(V, R, kor_no[no], idx[kor_no[no]])) for no in range(lv * 6 + 1, lv * 6 + 7)]
        bkg_levha(ser, os.path.join(GORSEL_DIZIN, f"BK_KOR_levha_{lv + 1}.png"), BKG_AYAR["grafik"]["levha_px"], 2)
        bkglog.info("KÖR levha %d", lv + 1)
    # ETİKETLİ-24
    eA = [c[0] for c in eti]; eB = [c[1] for c in eti]
    eA = list(np.array(eA)[rng.permutation(len(eA))]); eB = list(np.array(eB)[rng.permutation(len(eB))])
    for har, liste in (("A", eA), ("B", eB)):
        ser = [(f"{har}{i + 1}", bkg_seri(V, R, o, idx[o])) for i, o in enumerate(liste)]
        bkg_levha(ser, os.path.join(GORSEL_DIZIN, f"BK_ETIKETLI_{har}.png"), BKG_AYAR["grafik"]["etiketli_px"], 3, ust_baslik=har)
    # GEMİNİ-200 (tek)
    gem_olay_l = [o for c in gem for o in c]
    gem_olay_l = list(np.array(gem_olay_l)[rng.permutation(len(gem_olay_l))])
    kimlikler: List[str] = []
    while len(kimlikler) < len(gem_olay_l):
        k = "".join(f"{int(b):02x}" for b in rng.integers(0, 256, 5))
        if k not in kimlikler:
            kimlikler.append(k)
    gem_id = dict(zip(kimlikler, gem_olay_l))
    for j, (k, o) in enumerate(gem_id.items()):
        bkg_tek(bkg_seri(V, R, o, idx[o]), os.path.join(TEK_DIZIN, f"{k}.png"))
        if (j + 1) % 50 == 0:
            bkglog.info("tek grafik %d / %d", j + 1, len(gem_id))
    # soru metinleri
    with open(os.path.join(GORSEL_DIZIN, "BK_QWEN_SORU_KOR.txt"), "w", encoding="utf-8") as f:
        f.write(SORU_KOR)
    with open(os.path.join(GORSEL_DIZIN, "BK_QWEN_SORU_ETIKETLI.txt"), "w", encoding="utf-8") as f:
        f.write(SORU_ETIKETLI)

    def _ol(o: str) -> Dict[str, Any]:
        return {"olay_id": o, "sembol": R.at[o, "sembol"], "tarih": str(pd.Timestamp(R.at[o, "tarih"]).date()), "sinif": R.at[o, "sinif"],
                "r60": float(R.at[o, "r60"]), "sg60": float(R.at[o, "sg60"]), "yc": R.at[o, "yc"]}
    anahtar = {"surum": BKG_SURUM, "zaman_utc": _simdi(), "tohum": BKG_AYAR["tohum"],
               "havuz_n": {"toplam": int(len(R)), "BK": int((R.sinif == "BK").sum()), "BKy": int((R.sinif == "BKy").sum())},
               "kor": {str(no): _ol(o) for no, o in kor_no.items()},
               "etiketli": {**{f"A{i + 1}": _ol(o) for i, o in enumerate(eA)}, **{f"B{i + 1}": _ol(o) for i, o in enumerate(eB)}},
               "gemini": {k: _ol(o) for k, o in gem_id.items()},
               "cift": {"gemini": [list(c) for c in gem], "etiketli": [list(c) for c in eti]}}
    with open(ANAHTAR_YOL, "w", encoding="utf-8") as f:
        json.dump(anahtar, f, ensure_ascii=False, indent=1)
    os.chmod(ANAHTAR_YOL, 0o600)
    ozet = {"anahtar_sha256": _sha_dosya(ANAHTAR_YOL), "kod_sha256": _sha_dosya(os.path.abspath(__file__)),
            "havuz": anahtar["havuz_n"], "kor": len(kor_no), "etiketli": len(eA) + len(eB), "gemini": len(gem_id)}
    bkglog.info("üretildi: %s", ozet)
    return ozet


# ================================================================ 5) PUANLAMA
_SATIR = re.compile(r"^\s*[#*\s]*([A-Za-z0-9]+)[*\s]*\|\s*\**\s*([1-5])\s*\**\s*\|\s*(.+?)\s*\|?\s*$")


def bkg_ayristir(metin: str, beklenen: List[str]) -> Dict[str, Any]:
    """`numara | puan | gerekçe` satırları. Tablo çizgisi / başlık sayılmaz; '|' içerip ayrışmayan, bilinmeyen numaralı ya da tekrar eden
    satır 'bozuk'tur; beklenip gelmeyen 'eksik'tir."""
    bset = set(beklenen); puan: Dict[str, int] = {}; ger: Dict[str, str] = {}; bozuk = []; tekrar = []
    for s in metin.splitlines():
        s2 = s.strip()
        if "|" not in s2 or re.fullmatch(r"[\|\-\s:]+", s2) or re.match(r"^\|?\s*(number|numara|no|id)\s*\|", s2, re.I):
            continue
        s3 = s2.strip("|").strip()
        m = _SATIR.match(s3 if s3.count("|") >= 2 else s2)
        if not m or m.group(1) not in bset:
            bozuk.append(s2[:120]); continue
        if m.group(1) in puan:
            tekrar.append(m.group(1)); continue
        puan[m.group(1)] = int(m.group(2)); ger[m.group(1)] = m.group(3).strip()
    return {"puan": puan, "gerekce": ger, "bozuk": bozuk, "tekrar": tekrar, "eksik": sorted(bset - set(puan))}


def bkg_auc(p: np.ndarray, y: np.ndarray) -> float:
    from scipy.stats import rankdata
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(p)
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def bkg_puan_ozet(puan: Dict[str, int], sinif: Dict[str, str], B: Optional[int] = None, tohum: Optional[int] = None) -> Dict[str, Any]:
    B = B or BKG_AYAR["olcu"]["bootstrap"]; rng = np.random.default_rng(tohum or BKG_AYAR["tohum"])
    ks = [k for k in puan if k in sinif]
    p = np.array([puan[k] for k in ks], dtype=float); y = np.array([1 if sinif[k] == "BK" else 0 for k in ks])
    auc = bkg_auc(p, y)
    i1 = np.flatnonzero(y == 1); i0 = np.flatnonzero(y == 0)
    bs = []
    if len(i1) and len(i0):
        for _ in range(B):
            a = np.concatenate([rng.choice(i1, len(i1)), rng.choice(i0, len(i0))])
            bs.append(bkg_auc(p[a], y[a]))
    lo, hi = (float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))) if bs else (float("nan"), float("nan"))
    yuk = p >= BKG_AYAR["olcu"]["yukselir"]; dus = p <= BKG_AYAR["olcu"]["duser"]
    dag = {s: {str(v): int(((y == (1 if s == "BK" else 0)) & (p == v)).sum()) for v in range(1, 6)} for s in ("BK", "BKy")}
    return {"n": int(len(ks)), "n_BK": int(y.sum()), "n_BKy": int((1 - y).sum()), "auc": auc, "auc_alt95": lo, "auc_ust95": hi,
            "yukselir_n": int(yuk.sum()), "yukselir_isabet_BK": float(y[yuk].mean()) if yuk.any() else None,
            "duser_n": int(dus.sum()), "duser_isabet_BKy": float(1 - y[dus].mean()) if dus.any() else None,
            "dagilim": dag, "AYIRIYOR": bool(np.isfinite(lo) and lo > 0.50)}


def _anahtar() -> Dict[str, Any]:
    if not os.path.exists(ANAHTAR_YOL):
        raise BKGHata("anahtar yok (önce uret)")
    return json.load(open(ANAHTAR_YOL, encoding="utf-8"))


def bkg_puanla(yanit_yol: str, okuyucu: str, yaz: bool = True) -> Dict[str, Any]:
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", okuyucu):
        raise BKGHata("okuyucu adı yalnız harf / rakam / _ -")
    A = _anahtar()
    metin = open(yanit_yol, encoding="utf-8", errors="replace").read()
    ayr_k = bkg_ayristir(metin, list(A["kor"].keys())); ayr_g = bkg_ayristir(metin, list(A["gemini"].keys()))
    set_ad, ayr, kay = ("kor", ayr_k, A["kor"]) if len(ayr_k["puan"]) >= len(ayr_g["puan"]) else ("gemini", ayr_g, A["gemini"])
    sinif = {k: v["sinif"] for k, v in kay.items()}
    oz = bkg_puan_ozet(ayr["puan"], sinif)
    # duyarlılık: eksikler 3 sayılırsa
    tam = {k: ayr["puan"].get(k, 3) for k in sinif}
    oz3 = bkg_puan_ozet(tam, sinif, B=1000)
    sonuc = {"surum": BKG_SURUM, "zaman_utc": _simdi(), "okuyucu": okuyucu, "set": set_ad, "beklenen": len(sinif),
             "gecerli": len(ayr["puan"]), "eksik": len(ayr["eksik"]), "bozuk_satir": len(ayr["bozuk"]), "tekrar": len(ayr["tekrar"]),
             "olcu": oz, "eksik_3_sayilirsa": {k: oz3[k] for k in ("n", "auc", "auc_alt95", "auc_ust95")},
             "etiket": ("PİLOT (küçük örneklem; AUC ~0,66 altını ayıramaz)" if set_ad == "kor" else "HİPOTEZ KAYNAĞI (iz / aday değil)")
             if oz["AYIRIYOR"] else ("PİLOT: ayırdığı gösterilemedi" if set_ad == "kor" else "ayırdığı gösterilemedi"),
             "yanit_sha256": _sha_dosya(yanit_yol)}
    if yaz:
        with open(os.path.join(GORSEL_DIZIN, f"puan_{okuyucu}.json"), "w", encoding="utf-8") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=1)
    bkglog.info("puanla %s (%s): n %d, AUC %.3f [%.3f, %.3f]", okuyucu, set_ad, oz["n"], oz["auc"], oz["auc_alt95"], oz["auc_ust95"])
    return sonuc


def bkg_sahte() -> Dict[str, Any]:
    """Sentetik yanıtlar (repo dışında yazılır: kusursuz yanıt anahtarı taşır): rastgele, kusursuz, ters, bozuk satırlı, tablo biçimli."""
    A = _anahtar(); d = os.path.join(KASA_DIZIN, "sahte"); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(7); out: Dict[str, Any] = {}
    for set_ad in ("kor", "gemini"):
        kay = A[set_ad]; ks = list(kay.keys())
        senaryo = {
            "rastgele": "\n".join(f"{k} | {int(rng.integers(1, 6))} | random" for k in ks),
            "kusursuz": "\n".join(f"{k} | {5 if kay[k]['sinif'] == 'BK' else 1} | perfect" for k in ks),
            "ters": "\n".join(f"{k} | {1 if kay[k]['sinif'] == 'BK' else 5} | inverse" for k in ks),
            "bozuk": "Here are my answers:\n" + "\n".join(
                (f"{k} | {5 if kay[k]['sinif'] == 'BK' else 1} | ok" if i % 5 else f"{k} | x | broken") for i, k in enumerate(ks[:-3]))
                     + f"\n{ks[1]} | 2 | duplicate\n999zz | 4 | unknown",
            "tablo": "| number | score | reason |\n|---|---|---|\n" + "\n".join(
                f"| **{k}** | {4 if kay[k]['sinif'] == 'BK' else 2} | table row |" for k in ks),
        }
        for ad, metin in senaryo.items():
            yol = os.path.join(d, f"{set_ad}_{ad}.txt")
            open(yol, "w", encoding="utf-8").write(metin)
            r = bkg_puanla(yol, f"sahte_{set_ad}_{ad}", yaz=False)
            out[f"{set_ad}_{ad}"] = {"gecerli": r["gecerli"], "eksik": r["eksik"], "bozuk": r["bozuk_satir"], "tekrar": r["tekrar"],
                                    "auc": round(r["olcu"]["auc"], 4), "alt": round(r["olcu"]["auc_alt95"], 4),
                                    "ust": round(r["olcu"]["auc_ust95"], 4), "AYIRIYOR": r["olcu"]["AYIRIYOR"]}
    # rastgele yanıtın yanlış alarm oranı (KÖR-48 ve GEMİNİ-200 büyüklüğünde, 200 deneme, B=500)
    for set_ad in ("kor", "gemini"):
        sinif = {k: v["sinif"] for k, v in A[set_ad].items()}; al = 0
        for t in range(200):
            r2 = np.random.default_rng(1000 + t)
            oz = bkg_puan_ozet({k: int(r2.integers(1, 6)) for k in sinif}, sinif, B=500, tohum=2000 + t)
            al += oz["AYIRIYOR"]
        out[f"{set_ad}_rastgele_yanlis_alarm_200"] = al / 200
    beklenti = {"kor_kusursuz": out["kor_kusursuz"]["auc"] == 1.0, "kor_ters": out["kor_ters"]["auc"] == 0.0,
                "gemini_kusursuz": out["gemini_kusursuz"]["auc"] == 1.0, "kor_bozuk_eksik": out["kor_bozuk"]["eksik"] >= 3,
                "kor_bozuk_bozuk": out["kor_bozuk"]["bozuk"] >= 2, "kor_bozuk_tekrar": out["kor_bozuk"]["tekrar"] == 1,
                "kor_tablo_gecerli": out["kor_tablo"]["gecerli"] == 48, "gemini_tablo_gecerli": out["gemini_tablo"]["gecerli"] == 200}
    out["beklenti"] = beklenti; out["GECTI"] = all(beklenti.values())
    with open(os.path.join(GORSEL_DIZIN, "sahte_sinama.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    if not out["GECTI"]:
        raise BKGHata(f"sahte sınama geçmedi: {beklenti}")
    return out


# ================================================================ 6) SIZINTI DENETİMİ
def _png_parcalar(yol: str) -> List[str]:
    b = open(yol, "rb").read(); i = 8; out = []
    while i < len(b):
        n = int.from_bytes(b[i:i + 4], "big"); out.append(b[i + 4:i + 8].decode("latin-1")); i += 12 + n
    return out


def bkg_sizinti() -> Dict[str, Any]:
    from PIL import Image
    A = _anahtar(); out: Dict[str, Any] = {}
    levhalar = sorted(f for f in os.listdir(GORSEL_DIZIN) if f.endswith(".png"))
    parca = {f: _png_parcalar(os.path.join(GORSEL_DIZIN, f)) for f in levhalar}
    izinli = {"IHDR", "IDAT", "IEND", "pHYs", "sRGB", "gAMA", "cHRM", "PLTE"}
    out["levha_metin_parcasi"] = {f: sorted(set(p) - izinli) for f, p in parca.items() if set(p) - izinli}
    out["levha_boyut_px"] = {f: Image.open(os.path.join(GORSEL_DIZIN, f)).size for f in levhalar}
    # sembol / tarih dizgisi: soru metinlerinde ve dosya adlarında
    semboller = {v["sembol"] for s in ("kor", "etiketli", "gemini") for v in A[s].values()}
    metinler = {f: open(os.path.join(GORSEL_DIZIN, f), encoding="utf-8").read() for f in os.listdir(GORSEL_DIZIN) if f.endswith(".txt")}
    out["soru_sembol_tarih"] = {f: sorted({s for s in semboller if re.search(rf"\b{re.escape(s)}\b", m)} |
                                          set(re.findall(r"\b20[12]\d-\d\d-\d\d\b", m))) for f, m in metinler.items()}
    # Not: soru metinleri genel kelimeler içerir (ör. 'A', 'B', 'ON' gibi semboller); yalnız 3+ harfli eşleşmeler anlamlıdır
    out["soru_sembol_tarih"] = {f: [x for x in v if len(x) >= 3 and x.upper() == x] for f, v in out["soru_sembol_tarih"].items()}
    out["dosya_adi_sembol"] = sorted(f for f in levhalar + os.listdir(TEK_DIZIN) if any(s in f for s in semboller if len(s) >= 3))
    # tek grafikler: boyut, dosya boyutu, kimlik sırası ~ sınıf
    G = A["gemini"]; ks = sorted(G)
    y = np.array([1 if G[k]["sinif"] == "BK" else 0 for k in ks])
    boy = np.array([os.path.getsize(os.path.join(TEK_DIZIN, f"{k}.png")) for k in ks], dtype=float)
    px = {Image.open(os.path.join(TEK_DIZIN, f"{k}.png")).size for k in ks}
    tek_parca = {k: sorted(set(_png_parcalar(os.path.join(TEK_DIZIN, f"{k}.png"))) - izinli) for k in ks}
    out["tek_px_kumesi"] = sorted(px); out["tek_metin_parcasi_n"] = sum(1 for v in tek_parca.values() if v)
    out["tek_dosya_boyutu_auc"] = bkg_auc(boy, y)
    out["tek_dosya_boyutu_ortanca"] = {"BK": float(np.median(boy[y == 1])), "BKy": float(np.median(boy[y == 0]))}
    out["tek_kimlik_sirasi_auc"] = bkg_auc(np.arange(len(ks), dtype=float), y)  # sözlük sırası
    out["tek_dosya_mtime_auc"] = bkg_auc(np.array([os.path.getmtime(os.path.join(TEK_DIZIN, f"{k}.png")) for k in ks]), y)
    # KÖR-48: numara ~ sınıf, levha başına BK sayısı (bilgi; levhada sınıfa ait işaret yok)
    K = A["kor"]; nos = sorted(K, key=int); yk = np.array([1 if K[n]["sinif"] == "BK" else 0 for n in nos])
    out["kor_numara_auc"] = bkg_auc(np.array([int(n) for n in nos], dtype=float), yk)
    out["kor_levha_BK_sayisi"] = [int(yk[i:i + 6].sum()) for i in range(0, 48, 6)]
    out["kor_tek_dosya_boyutu_auc"] = bkg_auc(np.array([os.path.getsize(os.path.join(TEK_DIZIN, f"{k}.png")) for k in ks
                                                         if G[k]["olay_id"] in {v["olay_id"] for v in K.values()}], dtype=float),
                                               np.array([1 if G[k]["sinif"] == "BK" else 0 for k in ks
                                                         if G[k]["olay_id"] in {v["olay_id"] for v in K.values()}]))
    # set ayrıklığı
    so = lambda s: {v["olay_id"] for v in A[s].values()}  # noqa: E731
    ss = lambda s: [v["sembol"] for v in A[s].values()]  # noqa: E731
    out["ayriklik"] = {"etiketli_gemini_olay_kesisim": len(so("etiketli") & so("gemini")),
                       "etiketli_kor_olay_kesisim": len(so("etiketli") & so("kor")),
                       "etiketli_gemini_sembol_kesisim": len(set(ss("etiketli")) & set(ss("gemini"))),
                       "kor_gemini_altkume": so("kor") <= so("gemini"),
                       "sembol_tekrar": {s: len(ss(s)) - len(set(ss(s))) for s in ("kor", "etiketli", "gemini")},
                       "sinif_sayisi": {s: dict(Counter(v["sinif"] for v in A[s].values())) for s in ("kor", "etiketli", "gemini")},
                       "son_tarih": max(v["tarih"] for s in ("kor", "etiketli", "gemini") for v in A[s].values())}
    # eşleme: çeyrek / yıl tutturma
    cy = [tuple(c) for c in A["cift"]["gemini"] + A["cift"]["etiketli"]]
    allv = {v["olay_id"]: v for s in ("etiketli", "gemini") for v in A[s].values()}
    out["eslesme"] = {"ayni_ceyrek": sum(allv[a]["yc"] == allv[b]["yc"] for a, b in cy),
                      "ayni_yil": sum(allv[a]["yc"][:4] == allv[b]["yc"][:4] for a, b in cy), "cift": len(cy)}
    hata = []
    if out["levha_metin_parcasi"] or out["tek_metin_parcasi_n"]:
        hata.append("PNG metin parçası")
    if any(out["soru_sembol_tarih"].values()) or out["dosya_adi_sembol"]:
        hata.append("sembol / tarih dizgisi")
    if len(out["tek_px_kumesi"]) != 1:
        hata.append("tek grafik boyutları farklı")
    if out["ayriklik"]["etiketli_gemini_olay_kesisim"] or out["ayriklik"]["etiketli_gemini_sembol_kesisim"] or any(out["ayriklik"]["sembol_tekrar"].values()):
        hata.append("set ayrıklığı")
    out["hata"] = hata; out["GECTI"] = not hata
    with open(os.path.join(KASA_DIZIN, "sizinti_tam.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    # repo kopyası: levha başına sınıf sayısı ve set sınıf sayıları YOK (anahtar bilgisi repo dışında kalır)
    repo = {k: v for k, v in out.items() if k != "kor_levha_BK_sayisi"}
    repo["ayriklik"] = {k: v for k, v in out["ayriklik"].items() if k != "sinif_sayisi"}
    with open(os.path.join(GORSEL_DIZIN, "sizinti.json"), "w", encoding="utf-8") as f:
        json.dump(repo, f, ensure_ascii=False, indent=1, default=str)
    return out


# ================================================================ 7) GEMİNİ
def _gm_oturum():
    import requests
    s = requests.Session()
    s.headers.update({"x-goog-api-key": "sahte", "Content-Type": "application/json", "User-Agent": "chart-reader/1.0"})
    return s


def bkg_gemini_model(s=None) -> str:
    s = s or _gm_oturum()
    r = s.get(f"{BKG_AYAR['gemini']['taban']}/models", params={"pageSize": 1000}, timeout=60)
    if r.status_code != 200:
        raise BKGHata(f"Gemini model listesi alınamadı: HTTP {r.status_code}: {r.text[:300]}")
    adlar = [m["name"] for m in r.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
    if os.environ.get("BKG_GEMINI_MODEL"):
        return os.environ["BKG_GEMINI_MODEL"]
    yasak = ("embedding", "tts", "image", "aqa", "live", "audio", "computer", "robotics", "lite", "gemma", "learnlm", "nano", "veo", "imagen")
    adaylar = []
    for a in adlar:
        k = a.split("/")[-1].lower()
        if not k.startswith("gemini") or any(y in k for y in yasak):
            continue
        m = re.match(r"gemini-(\d+(?:\.\d+)?)", k)
        ver = float(m.group(1)) if m else 0.0
        adaylar.append(((ver, "pro" in k, "latest" in k or "preview" not in k, -len(k)), a))
    if not adaylar:
        raise BKGHata(f"görüntü okuyabilen Gemini modeli bulunamadı: {adlar[:20]}")
    return max(adaylar)[1]


def _gm_istek(s, model: str, png: bytes, soru: str) -> Dict[str, Any]:
    G = BKG_AYAR["gemini"]
    govde = {"contents": [{"role": "user", "parts": [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(png).decode()}},
                                                     {"text": soru}]}],
             "generationConfig": {"temperature": G["sicaklik"]}}
    bekle = 5.0
    for dene in range(G["yeniden_dene"] + 1):
        try:
            r = s.post(f"{G['taban']}/{model}:generateContent", data=json.dumps(govde), timeout=G["zaman_asimi"])
        except Exception as ex:  # noqa: BLE001
            if dene >= G["yeniden_dene"]:
                return {"hata": f"ağ: {ex}"}
            time.sleep(bekle); bekle *= 2; continue
        if r.status_code == 200:
            j = r.json()
            try:
                parcalar = j["candidates"][0]["content"]["parts"]
                metin = "\n".join(p["text"] for p in parcalar if "text" in p and not p.get("thought"))
            except (KeyError, IndexError):
                return {"hata": f"boş yanıt: {json.dumps(j)[:300]}"}
            return {"metin": metin}
        if r.status_code in (429, 500, 502, 503, 504) and dene < G["yeniden_dene"]:
            if r.status_code == 429 and "quota" in r.text.lower() and "PerDay" in r.text:
                return {"hata": "kota", "kod": 429, "govde": r.text[:300]}
            time.sleep(bekle); bekle *= 2; continue
        return {"hata": f"HTTP {r.status_code}", "kod": r.status_code, "govde": r.text[:300]}
    return {"hata": "yeniden deneme bitti"}


def bkg_gemini() -> Dict[str, Any]:
    A = _anahtar(); s = _gm_oturum(); model = bkg_gemini_model(s)
    bkglog.info("Gemini modeli: %s", model)
    yapilan = set()
    if os.path.exists(GEMINI_YANIT):
        for satir in open(GEMINI_YANIT, encoding="utf-8"):
            j = json.loads(satir)
            if "metin" in j:
                yapilan.add(j["is"])
    isler = [(f"kor_levha_{i}", os.path.join(GORSEL_DIZIN, f"BK_KOR_levha_{i}.png"), SORU_KOR.split("\n", 2)[2]) for i in range(1, 9)]
    isler += [(f"tek_{k}", os.path.join(TEK_DIZIN, f"{k}.png"), SORU_TEK) for k in sorted(A["gemini"])]
    art = 0; durdu = None; n_ok = len(yapilan)
    with open(GEMINI_YANIT, "a", encoding="utf-8") as f:
        for is_, yol, soru in isler:
            if is_ in yapilan:
                continue
            r = _gm_istek(s, model, open(yol, "rb").read(), soru)
            f.write(json.dumps({"is": is_, "model": model, "zaman_utc": _simdi(), **r}, ensure_ascii=False) + "\n"); f.flush()
            if "metin" in r:
                art = 0; n_ok += 1
            else:
                art += 1; bkglog.warning("%s: %s", is_, r.get("hata"))
                if r.get("hata") == "kota" or art >= BKG_AYAR["gemini"]["art_arda_hata"]:
                    durdu = r.get("hata"); break
            if n_ok % 25 == 0:
                bkglog.info("Gemini: %d iş tamam", n_ok)
    # yanıt dosyalarını puanlama biçimine çevir (repo dışı)
    son: Dict[str, str] = {}
    for satir in open(GEMINI_YANIT, encoding="utf-8"):
        j = json.loads(satir)
        if "metin" in j:
            son[j["is"]] = j["metin"]
    kor_txt = "\n".join(son[k] for k in sorted(son) if k.startswith("kor_levha_"))
    tek = []
    for k, m in son.items():
        if k.startswith("tek_"):
            mm = re.search(r"^\s*\**\s*([1-5])\s*\**\s*\|\s*(.+)$", m.strip(), re.M)
            tek.append(f"{k[4:]} | {mm.group(1)} | {mm.group(2).strip()}" if mm else f"{k[4:]} | bozuk | {m.strip()[:80]}")
    yk = os.path.join(KASA_DIZIN, "gemini_kor.txt"); yg = os.path.join(KASA_DIZIN, "gemini_200.txt")
    open(yk, "w", encoding="utf-8").write(kor_txt); open(yg, "w", encoding="utf-8").write("\n".join(tek))
    out = {"model": model, "is_toplam": len(isler), "tamam": n_ok, "durdu": durdu,
           "kor": bkg_puanla(yk, "gemini_kor") if kor_txt.strip() else None,
           "g200": bkg_puanla(yg, "gemini_200") if tek else None}
    return out


# ================================================================ 8) ÇAKIŞMA KAPISI
def _cakisma_kontrol_bkg(_once=_CK_ONCE_BKG, _dosya="bk_gorsel.py"):
    g = globals()
    atla = ("_CK_ONCE_BKG", "_cakisma_kontrol_bkg", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "io", "base64", "_dt", "Counter", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bkg()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=BKG_SURUM)
    ap.add_argument("komut", choices=["uret", "puanla", "gemini", "sahte", "sizinti"])
    ap.add_argument("arg", nargs="*")
    a_ = ap.parse_args()
    try:
        if a_.komut == "uret":
            R_ = bkg_uret()
        elif a_.komut == "puanla":
            if len(a_.arg) != 2:
                raise BKGHata("kullanım: puanla <yanit_dosyasi> <okuyucu_adi>")
            R_ = bkg_puanla(a_.arg[0], a_.arg[1])
        elif a_.komut == "sahte":
            R_ = bkg_sahte()
        elif a_.komut == "sizinti":
            R_ = bkg_sizinti()
        else:
            R_ = bkg_gemini()
        print(json.dumps(R_, ensure_ascii=False, indent=1, default=str))
    except BKGHata as ex:
        bkglog.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        bkglog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
