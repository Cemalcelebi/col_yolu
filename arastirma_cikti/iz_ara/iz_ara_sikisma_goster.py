# -*- coding: utf-8 -*-
"""
HAFTALIK SIKIŞMA — ÖLÇÜLEN BÖLGELERİN GÖSTERİM DOSYASI (rastgele 100). ÖLÇÜM DEĞİLDİR.

İş tanımı: arastirma_cikti/iz_ara/IZ_ARA_SIKISMA_GOSTER_IS_TANIMI_2026-12-08.md
Olay tanımı: IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md (ölçüm kodu iz_ara_sikisma.py; yalnız
okunur ve işlevleri içe aktarılır, DEĞİŞTİRİLMEZ).

Komutlar:  python iz_ara_sikisma_goster.py test | r100 | pdf [--bakilan N]
- r100: ölçülmüş nüfustan (IA_SCR/sikisma/satir_H1.csv) tohumlu, hücre paylarına orantılı 100 olay;
  her olayda tanım yeniden sınanır; anahtar arastirma_cikti/iz_ara/iz_ara_sikisma_r100_anahtar.json.
- pdf : IA_SCR/sikisma/goster/SIKISMA_RASTGELE100_2026-12-08.pdf + ilk 6 sayfanın 110 dpi PNG levhaları.
- test: tohum -> aynı örnek; orantılı paylar; 1. bölümde olay haftasından sonrası yok (mekanik);
  1. bölüm metninde sembol ve yıl yok; seçilen 100 olayda tanım tutuyor.
Haftalık mumlar: ölçüm kodunun ürettiği IA_SCR/sikisma/hafta_<pazar>.npz (sk_panel) okunur; Bollinger
ve sıkışma payı sk `_sk_tek_seri` ile (geçerli haftalar dizisinde) hesaplanır.
Önek `gs_`; yüklenirken bellekteki bir adı ezerse duran çakışma kapısı.
"""
from __future__ import annotations

_CK_ONCE_GS = {k: id(v) for k, v in globals().items()}

import io
import os
import re
import sys
import json
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, MaxNLocator

_GS_BURA = os.path.dirname(os.path.abspath(__file__))
if _GS_BURA not in sys.path:
    sys.path.insert(0, _GS_BURA)
import iz_ara_sikisma as SK  # noqa: E402  (değiştirilmez; yalnız okunur)

GS_SURUM = "iz_ara_sikisma_goster 1.0 (2026-12-08)"
GS_TOHUM = 20261208
GS_N = 100
GS_GERI = 60            # 1. bölüm: son 60 hafta (t dahil)
GS_ILERI = 26           # 2. bölüm: sonraki 26 hafta
GS_DPI = 140            # sayfa raster çözünürlüğü
GS_LEVHA_DPI = 110
GS_A4 = (8.27, 11.69)
GS_SATIR = os.path.join(SK.SK_DIR, "satir_H1.csv")
GS_CIKTI = os.path.join(SK.SK_DIR, "goster")
GS_PDF = os.path.join(GS_CIKTI, "SIKISMA_RASTGELE100_2026-12-08.pdf")
GS_ANAHTAR = os.path.join(_GS_BURA, "iz_ara_sikisma_r100_anahtar.json")
GS_ASPN_T = pd.Timestamp("2026-04-10")
GS_NUFUS_N = 15935

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

gs_log = logging.getLogger("iz_ara_sikisma_goster")
if not gs_log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s gs %(levelname)s %(message)s", "%H:%M:%S"))
    gs_log.addHandler(_h)
    gs_log.setLevel(logging.INFO)


class GSHata(RuntimeError):
    """Gösterim dosyası hatası (veri / tanım / test)."""


# ------------------------------------------------------------------ YARDIMCI
def gs_sayi(x: float, ond: int = 1) -> str:
    """Türkçe sayı biçimi: ondalık virgül, binlik nokta."""
    if x is None or not np.isfinite(x):
        return "-"
    s = f"{x:,.{ond}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def gs_yuzde(x: float, ond: int = 1, isaret: bool = True) -> str:
    if x is None or not np.isfinite(x):
        return "-"
    v = 100 * x
    s = gs_sayi(abs(v), ond)
    if not isaret:
        return "%" + gs_sayi(v, ond)
    return ("+" if v >= 0 else "-") + "%" + s


def _fiyat_bicim(v, _pos=None):
    a = abs(v)
    ond = 0 if a >= 100 else (1 if a >= 10 else (2 if a >= 1 else 3))
    return gs_sayi(v, ond)


# ------------------------------------------------------------------ VERİ
_GS_PANEL: Dict[str, Dict[str, Any]] = {}


def gs_panel(pazar: str) -> Dict[str, Any]:
    """Ölçüm kodunun haftalık paneli (npz; yeniden kurulmaz)."""
    if pazar not in _GS_PANEL:
        P = SK.sk_panel(pazar)
        if P.get("C") is None:
            raise GSHata(f"{pazar} paneli okunamadı")
        _GS_PANEL[pazar] = P
    return _GS_PANEL[pazar]


def gs_seri(pazar: str, j: int, son: Optional[int] = None) -> Dict[str, np.ndarray]:
    """Bir hissenin haftalık O/H/L/C + göstergeleri. `son` verilirse son'dan sonraki haftalar SİLİNİR
    (kesik veri; göstergeler yalnız kalan veriyle)."""
    P = gs_panel(pazar)
    out = {k: P[k][:, j].astype(float).copy() for k in ("O", "H", "L", "C", "V")}
    if son is not None:
        for k in out:
            out[k][son + 1:] = np.nan
    g = SK._sk_tek_seri(out["C"], out["V"])
    out.update(g)
    return out


def gs_nufus() -> pd.DataFrame:
    d = pd.read_csv(GS_SATIR)
    if len(d) != GS_NUFUS_N:
        raise GSHata(f"nüfus {len(d)} satır; beklenen {GS_NUFUS_N}")
    d["sira0"] = np.arange(len(d))
    return d


def gs_paylar(say: pd.Series, n: int = GS_N) -> Dict[str, int]:
    """En büyük kalan yöntemi; her hücreden en az 1."""
    tam = say / say.sum() * n
    k = np.floor(tam).astype(int).clip(lower=1)
    kalan = (tam - np.floor(tam)).sort_values(ascending=False)
    fark = n - int(k.sum())
    for h in kalan.index:
        if fark <= 0:
            break
        k[h] += 1; fark -= 1
    while fark < 0:                       # 'en az 1' taşırsa en büyük kalanı en küçük olandan düş
        h = kalan.index[::-1][0]
        if k[h] > 1:
            k[h] -= 1; fark += 1
        kalan = kalan.drop(h)
    return {str(h): int(v) for h, v in k.items()}


def gs_tanim(pazar: str, w: int, j: int) -> Dict[str, Any]:
    """Tanımı yeniden sınar (yalnız t'ye kadarki veriyle): sıkışma payı <= 0,10 ve son üç kapanış
    orta <= kapanış <= üst."""
    s = gs_seri(pazar, j, son=w)
    C = s["C"]
    ix = np.nonzero(np.isfinite(C[: w + 1]))[0]
    if len(ix) < 3 or ix[-1] != w:
        return {"tutar": False, "neden": "olay haftası geçersiz"}
    son3 = ix[-3:]
    kon = bool(all(s["mid"][k] <= C[k] <= s["up"][k] for k in son3))
    pay = float(s["pay52"][w]); bw = float(s["bw"][w])
    return {"tutar": bool(np.isfinite(pay) and pay <= SK.SK_PAY_ESIK and kon), "pay52": pay, "bw": bw,
            "kon3": kon, "neden": "" if (pay <= SK.SK_PAY_ESIK and kon) else "tanım tutmuyor"}


def gs_bozuk(pazar: str, w: int, j: int) -> Optional[str]:
    """Çizilemeyen bozuk veri: 60 haftalık pencerede 30'dan az geçerli hafta ya da sayısal sorun."""
    P = gs_panel(pazar)
    a = max(0, w - GS_GERI + 1)
    sl = slice(a, w + 1)
    O, H, L, C = (P[k][sl, j] for k in ("O", "H", "L", "C"))
    ok = np.isfinite(O) & np.isfinite(H) & np.isfinite(L) & np.isfinite(C)
    if ok.sum() < 30:
        return f"pencerede {int(ok.sum())} geçerli hafta"
    if np.any(H[ok] < L[ok]) or np.any(L[ok] <= 0):
        return "en yüksek < en düşük ya da fiyat <= 0"
    return None


def gs_ornek(d: Optional[pd.DataFrame] = None, tohum: int = GS_TOHUM) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Hücre paylarına orantılı tohumlu örnek; bozuk veri aynı hücreden sıradaki rastgele olayla değişir.
    Tanım tutmayan olay -> GSHata (DUR)."""
    d = gs_nufus() if d is None else d
    say = d.groupby("hucre").size()
    pay = gs_paylar(say)
    rng = np.random.default_rng(tohum)
    sec, atilan = [], []
    for h in sorted(pay):
        alt = d[d["hucre"] == h].sort_values("sira0")
        perm = rng.permutation(len(alt))
        k, i = pay[h], 0
        while k > 0:
            if i >= len(perm):
                raise GSHata(f"{h}: yeterli çizilebilir olay yok")
            r = alt.iloc[perm[i]]; i += 1
            neden = gs_bozuk(r["pazar"], int(r["w"]), int(r["j"]))
            if neden:
                atilan.append({"hucre": h, "sembol": r["sembol"], "t": r["t"], "neden": neden}); continue
            sec.append(r); k -= 1
    S = pd.DataFrame(sec).reset_index(drop=True)
    S = S.iloc[rng.permutation(len(S))].reset_index(drop=True)      # dosya sırası da rastgele
    S["no"] = np.arange(1, len(S) + 1)
    return S, {"paylar": pay, "nufus": {str(k): int(v) for k, v in say.items()}, "atilan": atilan}


# ------------------------------------------------------------------ ÇİZİM
GS_YESIL, GS_KIRMIZI = "#1a9850", "#d73027"


def gs_ciz(ax, s: Dict[str, np.ndarray], a: int, b: int, t: int, x0: int, vurgu: bool = True,
           ek_cizgi: Optional[Dict[str, float]] = None, x_etiket: bool = True) -> Dict[str, Any]:
    """[a, b] haftalarını çizer; x = hafta - t (x0 = t). Döner: çizilen haftaların listesi (test için)."""
    ix = np.arange(a, b + 1)
    x = ix - x0
    O, H, L, C = s["O"][ix], s["H"][ix], s["L"][ix], s["C"][ix]
    mid, up, lo = s["mid"][ix], s["up"][ix], s["lo"][ix]
    ok = np.isfinite(O) & np.isfinite(H) & np.isfinite(L) & np.isfinite(C)
    if vurgu:
        # son üç geçerli hafta (t dahil, t'ye kadar)
        k3 = [k for k in ix[ok] if k <= t][-3:]
        if k3:
            ax.axvspan(min(k3) - x0 - 0.5, max(k3) - x0 + 0.5, color="#fff2b3", zorder=0, lw=0)
    bm = np.isfinite(up) & np.isfinite(lo)
    ax.fill_between(x, np.where(bm, lo, np.nan), np.where(bm, up, np.nan), color="#bbbbbb", alpha=0.35,
                    lw=0, zorder=1)
    ax.plot(x, up, color="#888888", lw=0.8, zorder=2)
    ax.plot(x, lo, color="#888888", lw=0.8, zorder=2)
    ax.plot(x, mid, color="#555555", lw=0.9, ls="-", zorder=2)
    w_g = 0.62
    for xi, o, h, l_, c, g in zip(x, O, H, L, C, ok):
        if not g:
            continue
        renk = GS_YESIL if c >= o else GS_KIRMIZI
        ax.vlines(xi, l_, h, color=renk, lw=0.9, zorder=3)
        alt, yuk = min(o, c), max(o, c)
        if yuk - alt <= 0:
            ax.hlines(o, xi - w_g / 2, xi + w_g / 2, color=renk, lw=1.1, zorder=4)
        else:
            ax.add_patch(Rectangle((xi - w_g / 2, alt), w_g, yuk - alt, facecolor=renk, edgecolor=renk,
                                   lw=0.5, zorder=4))
    vals = np.concatenate([H[ok], L[ok], up[bm], lo[bm]])
    ymin, ymax = float(np.nanmin(vals)), float(np.nanmax(vals))
    pad = (ymax - ymin) * 0.06 or ymax * 0.05
    ylim = (max(ymin - pad, 0.0), ymax + pad)
    if ek_cizgi:
        for ad, (deg, stil) in ek_cizgi.items():
            if deg is not None and ylim[0] <= deg <= ylim[1]:
                ax.axhline(deg, color="#1f4e9c", ls=stil, lw=1.0, zorder=5)
                ax.text(x[-1] + 0.3, deg, ad, fontsize=6.5, color="#1f4e9c", va="center", ha="left",
                        clip_on=False)
    ax.set_ylim(*ylim)
    ax.set_xlim(x[0] - 1, x[-1] + 1)
    ax.set_yscale("linear")
    ax.yaxis.set_major_formatter(FuncFormatter(_fiyat_bicim))
    ax.yaxis.set_major_locator(MaxNLocator(6))
    ax.xaxis.set_major_locator(MaxNLocator(8, integer=True))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: str(int(round(v)))))
    ax.tick_params(labelsize=7)
    ax.grid(True, color="#eeeeee", lw=0.5, zorder=0)
    if x_etiket:
        ax.set_xlabel("hafta (0 = olay haftası)", fontsize=7)
    return {"haftalar": ix[ok].tolist(), "x_max": int(x[ok].max()) if ok.any() else None, "ylim": ylim}


def gs_metinler(fig) -> List[str]:
    """Şekildeki bütün görünür metinler (başlık, eksen etiketleri, tik etiketleri, notlar)."""
    fig.canvas.draw()
    return [t.get_text() for t in fig.findobj(matplotlib.text.Text) if t.get_visible() and t.get_text()]


def gs_raster_sayfa(fig, pdf: PdfPages) -> None:
    """Sayfayı GS_DPI'de PNG'ye çevirip tek görüntü olarak PDF sayfasına gömer."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=GS_DPI)
    plt.close(fig)
    buf.seek(0)
    img = plt.imread(buf)
    f2 = plt.figure(figsize=GS_A4)
    ax = f2.add_axes([0, 0, 1, 1]); ax.imshow(img, interpolation="none"); ax.axis("off")
    pdf.savefig(f2, dpi=GS_DPI)
    plt.close(f2)


def gs_kutu(ax):
    ax.text(1.0, 1.02, "✓ □     ✗ □", transform=ax.transAxes, fontsize=11, ha="right", va="bottom")


def gs_bolum1_sayfa(satirlar: List[pd.Series], sayfa_no: int) -> Tuple[Any, Dict[str, Any]]:
    fig = plt.figure(figsize=GS_A4)
    fig.text(0.5, 0.975, "1. BÖLÜM — BÖLGE DOĞRU MU?  (ad yok, tarih yok, sonrası yok)", ha="center",
             fontsize=10, weight="bold")
    kayit = {"cizilen": []}
    for i, r in enumerate(satirlar):
        ax = fig.add_axes([0.10, 0.70 - i * 0.315, 0.84, 0.235])
        w, j = int(r["w"]), int(r["j"])
        s = gs_seri(r["pazar"], j, son=w)          # kesik veri: t'den sonrası fiziksel olarak yok
        c = gs_ciz(ax, s, max(0, w - GS_GERI + 1), w, w, w)
        ax.set_title(f"Bölge {int(r['no'])}   bant genişliği %{gs_sayi(100 * r['bw'], 0)}; "
                     f"son 52 haftanın en dar %{gs_sayi(100 * r['pay52'], 0)}'si", fontsize=9, loc="left")
        gs_kutu(ax)
        kayit["cizilen"].append({"no": int(r["no"]), "w": w, "son_hafta": max(c["haftalar"]),
                                 "x_max": c["x_max"]})
    fig.text(0.5, 0.012, f"sayfa {sayfa_no}   ·   sarı şerit: son üç hafta   ·   gri: Bollinger(20; 2) bandı ve orta çizgi",
             ha="center", fontsize=7, color="#555555")
    kayit["metin"] = gs_metinler(fig)
    return fig, kayit


def gs_bolum2_sayfa(satirlar: List[pd.Series], P_son: Dict[str, int], sayfa_no: int):
    fig = plt.figure(figsize=GS_A4)
    fig.text(0.5, 0.975, "2. BÖLÜM — SONRASI  (gösterimdir, ölçüm değildir)", ha="center", fontsize=10,
             weight="bold")
    for i, r in enumerate(satirlar):
        w, j, pz = int(r["w"]), int(r["j"]), r["pazar"]
        y0 = 0.68 - i * 0.315
        axl = fig.add_axes([0.08, y0, 0.36, 0.215])
        axr = fig.add_axes([0.52, y0, 0.40, 0.215])
        sk = gs_seri(pz, j, son=w)
        gs_ciz(axl, sk, max(0, w - GS_GERI + 1), w, w, w, x_etiket=False)
        sf = gs_seri(pz, j)
        b = min(w + GS_ILERI, P_son[pz])
        gir = float(r["giris"])
        gs_ciz(axr, sf, max(0, w - GS_GERI + 1), b, w, w, x_etiket=False,
               ek_cizgi={"giriş": (gir, "-"), "x2": (2 * gir, "--"), "x0,5": (0.5 * gir, "--")})
        axr.axvline(SK.SK_H1, color="#7b3294", lw=0.9, ls=":")
        axr.axvline(0, color="#333333", lw=0.6, ls="-")
        t = pd.Timestamp(r["t"])
        bitti = "" if b == w + GS_ILERI else "  (veri burada bitiyor)"
        fig.text(0.08, y0 + 0.235,
                 f"{int(r['no'])}.  {r['sembol']}  ({pz})   olay haftası {t.day:02d}.{t.month:02d}.{t.year}{bitti}",
                 fontsize=9, weight="bold")
        fig.text(0.08, y0 + 0.222,
                 f"15 hafta: olay {gs_yuzde(r['r'])}; benzer hisseler {gs_yuzde(r['es_r'])}",
                 fontsize=8.5)
        axl.set_title("kodun gördüğü an (kesik)", fontsize=7.5, loc="left")
        axr.set_title("sonrası dahil (26 hafta); mor: 15. hafta", fontsize=7.5, loc="left")
    fig.text(0.5, 0.012, f"sayfa {sayfa_no}   ·   x ekseni: olay haftasına göre hafta   ·   mavi: giriş, giriş x 2, giriş x 0,5",
             ha="center", fontsize=7, color="#555555")
    return fig


def gs_aspn_seri() -> Tuple[Dict[str, np.ndarray], int, pd.DatetimeIndex]:
    """ASPN (Yahoo, düzeltilmemiş; ön kayıttaki kapı gibi kurulur)."""
    d = pd.read_csv(SK.SK_ASPN, index_col=0, parse_dates=True)
    d = d[["Open", "High", "Low", "Close", "Volume"]].copy()
    d["Adj Close"] = d["Close"]
    grid = SK.sk_grid(pd.Timestamp("2026-12-04"))           # son tam hafta
    P = SK.sk_panel_kur({"ASPN": d}, "TEST", kesik=None, grid=grid)
    s = {k: P[k][:, 0].astype(float) for k in ("O", "H", "L", "C", "V")}
    w = int(np.nonzero(P["grid"] == GS_ASPN_T)[0][0])
    return s, w, P["grid"]


def gs_aspn_sayfa(sayfa_no: int):
    s_tam, w, grid = gs_aspn_seri()
    sk = {k: v.copy() for k, v in s_tam.items()}
    for k in sk:
        sk[k][w + 1:] = np.nan
    sk.update(SK._sk_tek_seri(sk["C"], sk["V"]))
    st = dict(s_tam); st.update(SK._sk_tek_seri(s_tam["C"], s_tam["V"]))
    fig = plt.figure(figsize=GS_A4)
    fig.text(0.5, 0.975, "ÖRNEK — ASPN (Cemal'in gösterdiği; rastgele 100'e dahil değil)", ha="center",
             fontsize=10, weight="bold")
    ax1 = fig.add_axes([0.10, 0.55, 0.84, 0.37])
    gs_ciz(ax1, sk, w - GS_GERI + 1, w, w, w)
    ax1.set_title(f"10.04.2026 haftasında kesik (son 60 hafta). bant genişliği %{gs_sayi(100 * sk['bw'][w], 0)}; "
                  f"son 52 haftanın en dar %{gs_sayi(100 * sk['pay52'][w], 0)}'si", fontsize=8.5, loc="left")
    ax2 = fig.add_axes([0.10, 0.08, 0.84, 0.37])
    b = min(w + GS_ILERI, len(grid) - 1)
    gir = float(s_tam["O"][w + 1])
    gs_ciz(ax2, st, w - GS_GERI + 1, b, w, w,
           ek_cizgi={"giriş": (gir, "-"), "x2": (2 * gir, "--"), "x0,5": (0.5 * gir, "--")})
    ax2.axvline(SK.SK_H1, color="#7b3294", lw=0.9, ls=":"); ax2.axvline(0, color="#333333", lw=0.6)
    c15 = s_tam["C"][w + SK.SK_H1]
    ax2.set_title(f"sonrası dahil (26 hafta). giriş {gs_sayi(gir, 2)} (17.04 haftası açılışı); "
                  f"15. hafta kapanışı {gs_sayi(c15, 2)} ({gs_yuzde(c15 / gir - 1)})", fontsize=8.5, loc="left")
    fig.text(0.10, 0.495, "Yahoo, düzeltilmemiş fiyat; sarı şerit: son üç hafta (27.03, 03.04, 10.04); "
             "mor: 15. hafta", fontsize=7.5, color="#555555")
    fig.text(0.5, 0.012, f"sayfa {sayfa_no}", ha="center", fontsize=7, color="#555555")
    return fig


def gs_kapak(bakilan: int, nufus_n: int):
    fig = plt.figure(figsize=GS_A4)
    y = [0.94]
    def yaz(m, fs=9.5, w="normal", ara=0.028, renk="black"):
        fig.text(0.07, y[0], m, fontsize=fs, weight=w, va="top", color=renk, wrap=True)
        y[0] -= ara
    yaz("HAFTALIK BOLLINGER SIKIŞMASI", 15, "bold", 0.04)
    yaz("Ölçülmüş olaylardan rastgele 100 — gösterim dosyası (8 Aralık 2026)", 10.5, "normal", 0.05)
    yaz("NE BU?", 10.5, "bold")
    yaz(f"Ölçümü biten {gs_sayi(nufus_n, 0)} olaydan (ABD ve Avrupa, 2014 - 2026) tohumlu rastgele 100'ü.", ara=0.024)
    yaz("Pazar ve dönem payları nüfustaki gibi; sıra da rastgele. Hiçbir olay elenmedi; hiçbir ölçüye göre", ara=0.024)
    yaz("sıralanmadı (yalnız çizilemeyen bozuk veri değiştirilir; sayısı son sayfada).", ara=0.045)
    yaz("TANIM (düz dille)", 10.5, "bold")
    yaz("Haftalık mum; Bollinger bandı (20 hafta, 2 sapma). Bant genişliği, hissenin son 52 haftasının", ara=0.024)
    yaz("en dar %10'unda VE son üç haftanın kapanışı orta bant ile üst bant arasında. Olay = bu şartın", ara=0.024)
    yaz("ilk tuttuğu hafta (aynı hissede 15 hafta içinde ikinci olay yok).", ara=0.045)
    yaz("NASIL İŞARETLENİR", 10.5, "bold")
    yaz("1. bölüm (bölge doğru mu): her grafikte ✓ (aradığım sıkışma bu) ya da ✗ (değil). Ad, tarih ve", ara=0.024)
    yaz("sonrası yok; grafik olay haftasında kesik. Sarı şerit son üç hafta.", ara=0.024)
    yaz("2. bölüm (sonrası): aynı numara; solda kodun gördüğü an, sağda sonraki 26 hafta.", ara=0.045)
    yaz("ÖLÇÜT (işaretlerden önce yazılı)", 10.5, "bold")
    yaz("1. bölümde ✓ en az 80 / 100 ise tanım, Cemal'in gösterdiği sıkışmayı buluyor sayılır.", ara=0.024)
    yaz("1. bölüm 2. bölüme bakılmadan işaretlendiyse kör etiket, değilse çalışma etiketi.", ara=0.045)
    yaz("ÖLÇÜMÜN SONUCU (tek cümle)", 10.5, "bold")
    yaz("Bu olaylardan sonra 15 haftada ortalama +%2,1, benzer hisselerde +%2,1; 26 haftada ikiye", ara=0.024)
    yaz("katlayan %1,8, benzerlerde %1,9.", ara=0.045)
    yaz("2. bölüm gösterimdir, ölçüm değildir.", 9.5, "bold", 0.03)
    yaz(f"Ana model {bakilan} bölgeye düzen denetimi için baktı; eleme yapmadı.", ara=0.045)
    yaz("NOTLAR", 10.5, "bold")
    yaz("Fiyat ekseni doğrusal. Grafikler düzeltilmiş fiyattır (bölünme ve temettü); ekrandaki fiyattan", ara=0.024, fs=8.5)
    yaz("farklı olabilir. Evren yalnız bugün yaşayan hisseler (ABD) ve bugünün endeks üyeleri (Avrupa).", ara=0.024, fs=8.5)
    yaz("Veri 31.08.2026'da kesik. Bu dosya öneri değildir.", ara=0.024, fs=8.5)
    return fig


def gs_tablo_sayfalari(S: pd.DataFrame, N: pd.DataFrame, bilgi: Dict[str, Any], ilk_sayfa: int) -> List[Any]:
    figs = []
    satir_sayfa = 50
    for p0 in range(0, len(S), satir_sayfa):
        fig = plt.figure(figsize=GS_A4)
        fig.text(0.5, 0.975, "100 OLAYIN TABLOSU" + (" (devam)" if p0 else ""), ha="center", fontsize=11,
                 weight="bold")
        ax = fig.add_axes([0.05, 0.04, 0.9, 0.91]); ax.axis("off")
        parca = S.iloc[p0:p0 + satir_sayfa]
        hucre = [[str(int(r["no"])), r["pazar"], r["sembol"], pd.Timestamp(r["t"]).strftime("%d.%m.%Y"),
                  gs_yuzde(r["r"]), gs_yuzde(r["es_r"])] for _, r in parca.iterrows()]
        tb = ax.table(cellText=hucre, colLabels=["no", "pazar", "ad", "olay haftası", "15 hafta olay",
                                                  "15 hafta benzer"],
                      loc="upper center", cellLoc="center", colLoc="center")
        tb.auto_set_font_size(False); tb.set_fontsize(7.5); tb.scale(1, 1.08)
        fig.text(0.5, 0.012, f"sayfa {ilk_sayfa + len(figs)}", ha="center", fontsize=7, color="#555555")
        figs.append(fig)
    # özet
    fig = plt.figure(figsize=GS_A4)
    fig.text(0.5, 0.975, "ÖRNEĞİN ÖZETİ", ha="center", fontsize=11, weight="bold")
    satirlar = [["", "örnek (100)", f"nüfus ({gs_sayi(len(N), 0)})"],
                ["15 hafta, olay ortalaması", gs_yuzde(S["r"].mean()), gs_yuzde(N["r"].mean())],
                ["15 hafta, olay ortancası", gs_yuzde(S["r"].median()), gs_yuzde(N["r"].median())],
                ["15 hafta, benzer hisseler ortalaması", gs_yuzde(S["es_r"].mean()), gs_yuzde(N["es_r"].mean())],
                ["15 hafta, artıda biten olay payı", gs_yuzde((S["r"] > 0).mean(), isaret=False),
                 gs_yuzde((N["r"] > 0).mean(), isaret=False)]]
    ax = fig.add_axes([0.07, 0.70, 0.86, 0.22]); ax.axis("off")
    tb = ax.table(cellText=satirlar, loc="upper center", cellLoc="center")
    tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.6)
    pay_s = ["Pazar x dönem payları (örnek / nüfus):"]
    for h in sorted(bilgi["paylar"]):
        pay_s.append(f"   {h}: {bilgi['paylar'][h]} / {gs_sayi(bilgi['nufus'][h], 0)}")
    pay_s.append(f"Çizilemeyen bozuk veri yüzünden değiştirilen olay: {len(bilgi['atilan'])}")
    pay_s.append("Bu sayılar gösterimdir; ölçüm sonucu kapaktaki cümledir (eşlerle karşılaştırma ölçüm raporunda).")
    for k, m in enumerate(pay_s):
        fig.text(0.07, 0.62 - k * 0.028, m, fontsize=9, va="top")
    fig.text(0.5, 0.012, f"sayfa {ilk_sayfa + len(figs)}", ha="center", fontsize=7, color="#555555")
    figs.append(fig)
    return figs


# ------------------------------------------------------------------ KOMUTLAR
def gs_r100() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    S, bilgi = gs_ornek()
    tut = []
    for _, r in S.iterrows():
        T = gs_tanim(r["pazar"], int(r["w"]), int(r["j"]))
        P = gs_panel(r["pazar"])
        if str(P["grid"][int(r["w"])].date()) != str(r["t"]) or P["sem"][int(r["j"])] != r["sembol"]:
            raise GSHata(f"kimlik uyuşmuyor: {r['sembol']} {r['t']}")
        if not T["tutar"]:
            raise GSHata(f"TANIM TUTMUYOR (DUR): {r['pazar']} {r['sembol']} {r['t']} {T}")
        tut.append(T)
    S["bw"] = [x["bw"] for x in tut]; S["pay52"] = [x["pay52"] for x in tut]
    anahtar = [{"numara": int(r["no"]), "pazar": r["pazar"], "sembol": r["sembol"], "t": str(r["t"]),
                "hucre": r["hucre"], "bant_genisligi": round(float(r["bw"]), 6),
                "sikisma_payi": round(float(r["pay52"]), 6), "r": round(float(r["r"]), 6),
                "es_r": round(float(r["es_r"]), 6)} for _, r in S.iterrows()]
    json.dump({"surum": GS_SURUM, "tohum": GS_TOHUM, "nufus": GS_SATIR.split("/iz_ara/")[-1],
               "paylar": bilgi["paylar"], "nufus_hucre": bilgi["nufus"], "atilan": bilgi["atilan"],
               "olaylar": anahtar}, open(GS_ANAHTAR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    gs_log.info("anahtar yazıldı: %s (%d olay; değiştirilen %d)", GS_ANAHTAR, len(S), len(bilgi["atilan"]))
    return S, bilgi


def gs_pdf(bakilan: int = 12) -> Dict[str, Any]:
    S, bilgi = gs_r100()
    N = gs_nufus()
    os.makedirs(GS_CIKTI, exist_ok=True)
    P_son = {pz: len(gs_panel(pz)["grid"]) - 1 for pz in ("ABD", "AVR")}
    levha = []
    kayit1 = []
    sayfa = 0

    def ekle(fig, pdf):
        nonlocal sayfa
        sayfa += 1
        if sayfa <= 6:
            p = os.path.join(GS_CIKTI, f"levha_{sayfa:02d}.png")
            fig.savefig(p, dpi=GS_LEVHA_DPI); levha.append(p)
        gs_raster_sayfa(fig, pdf)

    satirlar = [r for _, r in S.iterrows()]
    with PdfPages(GS_PDF) as pdf:
        ekle(gs_kapak(bakilan, len(N)), pdf)
        ekle(gs_aspn_sayfa(sayfa + 1), pdf)
        for i in range(0, len(satirlar), 3):
            fig, k = gs_bolum1_sayfa(satirlar[i:i + 3], sayfa + 1)
            kayit1.append(k); ekle(fig, pdf)
        for i in range(0, len(satirlar), 3):
            ekle(gs_bolum2_sayfa(satirlar[i:i + 3], P_son, sayfa + 1), pdf)
        for fig in gs_tablo_sayfalari(S, N, bilgi, sayfa + 1):
            ekle(fig, pdf)
        m = pdf.infodict(); m["Title"] = "Haftalık sıkışma — rastgele 100"; m["Author"] = ""
    boy = os.path.getsize(GS_PDF)
    gs_log.info("PDF: %s (%d sayfa, %.1f MB)", GS_PDF, sayfa, boy / 1e6)
    return {"pdf": GS_PDF, "sayfa": sayfa, "boy_mb": boy / 1e6, "levha": levha, "kayit1": kayit1, "S": S,
            "bilgi": bilgi}


def gs_bolum1_denetim(S: pd.DataFrame, kayit1: List[Dict[str, Any]]) -> Dict[str, bool]:
    """1. bölüm: olay haftasından sonrası çizilmedi; metinde sembol ve yıl yok."""
    sonra_yok, x_ok = True, True
    for k in kayit1:
        for c in k["cizilen"]:
            sonra_yok &= c["son_hafta"] <= c["w"]
            x_ok &= c["x_max"] is not None and c["x_max"] <= 0
    metin = " ".join(" ".join(k["metin"]) for k in kayit1)
    jetonlar = set(re.findall(r"[A-Za-z0-9.\-]+", metin))
    sem_yok = not any(s in jetonlar for s in set(S["sembol"]))
    yil_yok = re.search(r"(?<!\d)(19\d\d|20\d\d)(?!\d)", metin) is None
    return {"sonrasi_cizilmedi": bool(sonra_yok and x_ok), "sembol_yok": bool(sem_yok), "yil_yok": bool(yil_yok)}


def gs_test() -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    d = gs_nufus()
    S1, b1 = gs_ornek(d); S2, _ = gs_ornek(d)
    R["tohum_ayni_ornek"] = bool((S1[["sembol", "t"]].values == S2[["sembol", "t"]].values).all())
    say = d.groupby("hucre").size()
    beklenen = say / say.sum() * GS_N
    R["paylar_orantili"] = bool(all(abs(b1["paylar"][h] - beklenen[h]) < 1.0 and b1["paylar"][h] >= 1
                                    for h in b1["paylar"]) and sum(b1["paylar"].values()) == GS_N
                                and all((S1["hucre"] == h).sum() == k for h, k in b1["paylar"].items()))
    # kesik veri mekanik sınaması: t'den sonrası silinmiş seri ile tam seri t'ye kadar aynı; kesikte t+1.. NaN
    kes_ok, tanim_ok = True, True
    for _, r in S1.iterrows():
        w, j, pz = int(r["w"]), int(r["j"]), r["pazar"]
        sk = gs_seri(pz, j, son=w); st = gs_seri(pz, j)
        for k in ("O", "H", "L", "C", "mid", "up", "lo", "pay52"):
            a, b = sk[k][: w + 1], st[k][: w + 1]
            kes_ok &= bool(np.allclose(a, b, equal_nan=True))
            kes_ok &= bool(np.all(~np.isfinite(sk[k][w + 1:]))) if k in ("O", "H", "L", "C") else True
        tanim_ok &= gs_tanim(pz, w, j)["tutar"]
    R["kesik_veri_ayni_ve_sonrasi_yok"] = kes_ok
    R["tanim_100_olayda_tutuyor"] = bool(tanim_ok)
    # 1. bölüm sayfaları (bellekte üretilir, kaydedilmez)
    S1["bw"] = [gs_tanim(r["pazar"], int(r["w"]), int(r["j"]))["bw"] for _, r in S1.iterrows()]
    S1["pay52"] = [gs_tanim(r["pazar"], int(r["w"]), int(r["j"]))["pay52"] for _, r in S1.iterrows()]
    satir = [r for _, r in S1.iterrows()]
    kay = []
    for i in range(0, len(satir), 3):
        fig, k = gs_bolum1_sayfa(satir[i:i + 3], i // 3 + 3); plt.close(fig); kay.append(k)
    R.update(gs_bolum1_denetim(S1, kay))
    # negatif sınama: denetim, sızıntılı sayfayı yakalamalı
    sahte = [{"cizilen": [{"w": 10, "son_hafta": 12, "x_max": 2}], "metin": [f"Bölge 1 {S1['sembol'].iloc[0]} 2019"]}]
    n = gs_bolum1_denetim(S1, sahte)
    R["negatif_sizinti_yakalandi"] = bool(not n["sonrasi_cizilmedi"] and not n["sembol_yok"] and not n["yil_yok"])
    R["gecti"] = bool(all(v for k, v in R.items()))
    print(json.dumps(R, ensure_ascii=False, indent=1))
    return R


def _cakisma_kontrol_gs(_once=_CK_ONCE_GS):
    ezilen = [k for k in _once if k.startswith("gs_") or k.startswith("GS_")]
    if ezilen:
        raise GSHata("çakışma kapısı: bellekte zaten var olan adlar ezilecekti: " + ", ".join(sorted(ezilen)[:10]))


_cakisma_kontrol_gs()


def _ana(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kom = argv[0] if argv else ""
    try:
        if kom == "test":
            return 0 if gs_test()["gecti"] else 2
        if kom == "r100":
            S, b = gs_r100()
            print(S[["no", "pazar", "sembol", "t", "hucre"]].to_string(index=False)); return 0
        if kom == "pdf":
            bak = 12
            if "--bakilan" in argv:
                bak = int(argv[argv.index("--bakilan") + 1])
            R = gs_pdf(bak)
            D = gs_bolum1_denetim(R["S"], R["kayit1"])
            print(json.dumps({"pdf": R["pdf"], "sayfa": R["sayfa"], "boy_mb": round(R["boy_mb"], 2),
                              "levha": R["levha"], "bolum1_denetim": D}, ensure_ascii=False, indent=1))
            return 0 if all(D.values()) else 2
    except GSHata as e:
        gs_log.error("%s", e); return 3
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(_ana())
