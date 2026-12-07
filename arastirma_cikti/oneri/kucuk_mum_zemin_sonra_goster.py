# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin_sonra_goster.py - ZEMİN sonrası ABD: Ç358 ölçümüne giren BÜTÜN bölgelerin GÖSTERİM PDF'i - 7 Aralık 2026

İş tanımı (commit'li): arastirma_cikti/oneri/ZEMIN_SONRA_ABD_GOSTER_IS_TANIMI_2026-12-07.md
GÖSTERİMDİR: ölçüm, eşik, süzgeç YOK. Bölgeler Ç358 karar satırının 'ilk görüş' (G) olaylarıdır (günlük 1.308 + haftalık 948).
Kaynaklar yalnız okunur: kucuk_mum_zemin_sonra_abd.py (zs_seriler, zs_tara, zs_kapanis, zs_bolge_bilgi; DEĞİŞTİRİLMEZ), olay csv'si,
olay_sira.pkl (kutu sınırları lo / hi, bölge başı s), fiyat_2013.pkl (yeniden indirme yok).

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çıktı KM_SCR/zemin_sonra_abd/goster/):
  python arastirma_cikti/oneri/kucuk_mum_zemin_sonra_goster.py test
  python arastirma_cikti/oneri/kucuk_mum_zemin_sonra_goster.py pdf [--deneme 10] [--is 4]
EXIT: 0 tamam; 1 hata; 3 kapı (test geçmedi / kod testten sonra değişti / sayı tutmadı).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_ZG = {k: id(v) for k, v in globals().items()}

try:
    _ZG_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZG_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin_sonra_goster.py"))
ZG_KLASOR = os.path.dirname(_ZG_DOSYA)
ZG_KOK = os.path.dirname(os.path.dirname(ZG_KLASOR))
for _p in (ZG_KOK, ZG_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin_sonra_abd as ZS   # noqa: E402  (DEĞİŞTİRİLMEZ; yalnız import)

ZG_SURUM = "kucuk_mum_zemin_sonra_goster 1.0 (2026-12-07)"
ZG_TARIH = "2026-12-07"
ZG_CSV = os.path.join(ZG_KLASOR, "zemin_sonra_abd", "zemin_sonra_abd_olaylar.csv.gz")
ZG_E: Dict[str, Any] = {
    "beklenen": {"haftalik": 948, "gunluk": 1308},
    "sol_once": {"gunluk": 90, "haftalik": 60},      # sol panel: bölgeden önce (mum)
    "sag_once": {"gunluk": 20, "haftalik": 15},      # sağ panel: bölge başından önce
    "sag_sonra": {"gunluk": 60, "haftalik": 30},     # sağ panel: olay mumundan sonra
    "bb_n": 20, "bb_k": 2.0, "sayfa_bolge": 5, "parca_sayfa": 12, "is_n": 4,
    "test_k2_n": 50, "tohum": 20261207, "kutu_tol": 1e-9, "max_mb": 45.0,
    "renk_yesil": "#2e7d32", "renk_kirmizi": "#c62828", "renk_kutu": "#ff8c00", "renk_bb": "#cccccc", "renk_bb_cizgi": "#999999",
    "renk_sonra": "#e6eef8",
}
ZG_BOLUM = {"haftalik": "HAFTALIK", "gunluk": "GÜNLÜK"}
ZG_MUM = {"haftalik": "hafta", "gunluk": "gün"}
ZG_CIKIS = {"YUKARI": "yukarı çıktı", "ASAGI": "aşağı çıktı", "GECERSIZ": "bozuldu", "SURE": "süre doldu", "ACIK": "açık",
            "BILINMIYOR": "açık", "DIGER": "kutu içinde kapandı"}
ZG_YASAK = list(ZS.ZS_YASAK) + ["arastirma_cikti/oneri/kucuk_mum_zemin_sonra_abd.py", "arastirma_cikti/oneri/zemin_sonra_abd",
                                "arastirma_cikti/oneri/ZEMIN_SONRA_ABD_GOSTER_IS_TANIMI_2026-12-07.md"]


def zg_yollar() -> Dict[str, str]:
    scr = os.path.join(ZS.ZM.ZM_SCR, "zemin_sonra_abd")
    g = os.path.join(scr, "goster")
    os.makedirs(g, exist_ok=True)
    return {"scr": scr, "goster": g, "fiyat": os.path.join(scr, "fiyat_2013.pkl"), "olay_sira": os.path.join(scr, "olay_sira.pkl"),
            "anahtar": os.path.join(scr, "levha", "levha_anahtar.json"), "test": os.path.join(g, "zg_test.json"),
            "pdf": os.path.join(g, f"ZEMIN_SONRA_ABD_BOLGELER_{ZG_TARIH}.pdf"),
            "pdf_h": os.path.join(g, f"ZEMIN_SONRA_ABD_BOLGELER_HAFTALIK_{ZG_TARIH}.pdf"),
            "pdf_g": os.path.join(g, f"ZEMIN_SONRA_ABD_BOLGELER_GUNLUK_{ZG_TARIH}.pdf"),
            "deneme": os.path.join(g, "deneme_10sayfa.pdf"), "parca": os.path.join(g, "parca"),
            "ozet": os.path.join(g, "goster_ozet.json"), "ilerleme": os.path.join(g, "ilerleme.txt"),
            "log": os.path.join(g, "goster.log"), "bitti": os.path.join(g, "BITTI"), "bitti_hata": os.path.join(g, "BITTI_HATA")}


log_zg = logging.getLogger("kucuk_mum_zemin_sonra_goster")
if not log_zg.handlers:
    log_zg.setLevel(logging.INFO)
    log_zg.propagate = False
    _fmt_zg = logging.Formatter("%(asctime)s %(levelname)s goster: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(zg_yollar()["log"], encoding="utf-8")):
        _h.setFormatter(_fmt_zg)
        log_zg.addHandler(_h)


class ZGHata(RuntimeError):
    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def zg_ilerleme(metin: str) -> None:
    with open(zg_yollar()["ilerleme"], "a", encoding="utf-8") as f:
        f.write(f"{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')} {metin}\n")
    log_zg.info(metin)


def _zg_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=ZS._zs_ser)
    os.replace(gec, yol)


def _zg_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def zg_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZG_YASAK, cwd=ZG_KOK, capture_output=True, text=True, timeout=60)
    return [x for x in r.stdout.splitlines() if x.strip()]


# ============================================================ 1) BÖLGE LİSTESİ (Ç358 karar satırı; süzgeç yok)
def zg_bolgeler() -> pd.DataFrame:
    """csv'den Ç358 karar satırı (tur G; likit, ufuk var; bayraklı / devralma / tekil atılan değil; sira_P1 dolu) + olay_sira.pkl'den
    kutu (lo, hi) ve bölge başı (s), olay mumu (t). Sıra: haftalık önce, b90 küçükten büyüğe (eşitte hisse, tarih). Sayı tutmazsa DUR."""
    Y = zg_yollar()
    c = pd.read_csv(ZG_CSV, parse_dates=["tarih", "ilk", "giris_tarih"])
    m = ((c["tur"] == "G") & c["likit"].astype(bool) & c["ufuk_var"].astype(bool) & ~c["bayrak"].astype(bool) & ~c["devralma"].astype(bool)
         & ~c["tekil_atildi"].astype(bool) & c["sira_P1"].notna() & c["periyot"].isin(["gunluk", "haftalik"]))
    A = c[m].copy()
    say = A["periyot"].value_counts().to_dict()
    if {k: int(say.get(k, 0)) for k in ZG_E["beklenen"]} != ZG_E["beklenen"]:
        raise ZGHata(f"bölge sayısı tutmadı: {say} (beklenen {ZG_E['beklenen']})", 3)
    S = pd.read_pickle(Y["olay_sira"])
    S = S[(S["tur"] == "G") & S["periyot"].isin(["gunluk", "haftalik"])][["periyot", "hisse", "tarih", "s", "t", "lo", "hi", "r15", "b90", "ilk"]]
    S = S.rename(columns={"r15": "r15_pkl", "b90": "b90_pkl", "ilk": "ilk_pkl"})
    S["tarih"] = pd.to_datetime(S["tarih"])
    if S.duplicated(["periyot", "hisse", "tarih"]).any():
        raise ZGHata("olay_sira.pkl: aynı (periyot, hisse, tarih) iki kez")
    B = A.merge(S, on=["periyot", "hisse", "tarih"], how="left", validate="one_to_one")
    if B["lo"].isna().any():
        raise ZGHata(f"{int(B['lo'].isna().sum())} bölgenin kutusu olay_sira.pkl'de yok")
    if not (np.allclose(B["r15"], B["r15_pkl"], rtol=0, atol=1e-5) and (pd.to_datetime(B["ilk_pkl"]) == B["ilk"]).all()):
        raise ZGHata("csv ile olay_sira.pkl uyuşmuyor (r15 / ilk)")
    B["_p"] = B["periyot"].map({"haftalik": 0, "gunluk": 1})
    B["_b"] = B["b90"].fillna(np.inf)
    B = B.sort_values(["_p", "_b", "hisse", "tarih"], kind="mergesort").reset_index(drop=True)
    B["no"] = np.arange(1, len(B) + 1)
    return B.drop(columns=["_p", "_b"])


def zg_yuzde(r: float) -> str:
    return ("%" + f"{r * 100:+.1f}".replace(".", ",")) if np.isfinite(r) else "% ?"


def zg_baslik(o: Dict[str, Any]) -> str:
    per = o["periyot"]
    etk = o.get("etiket") or f"#{int(o['no']):04d}"
    return (f"{etk} · {ZG_BOLUM[per]} · {o['hisse']} · {pd.Timestamp(o['ilk']).date()} – {pd.Timestamp(o['tarih']).date()} · "
            f"{int(o['n'])} mum ({int(o['k'])} küçük) · 15 {ZG_MUM[per]} sonra {zg_yuzde(float(o['r15']))} · "
            f"{ZG_CIKIS.get(str(o['bolge_cikis']), 'açık')}")


# ============================================================ 2) BÖLGE VERİSİ (sol: kesik; sağ: sonrası)
def _zg_bb(C: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    s = pd.Series(C)
    mo = s.rolling(ZG_E["bb_n"], min_periods=ZG_E["bb_n"]).mean()
    sd = s.rolling(ZG_E["bb_n"], min_periods=ZG_E["bb_n"]).std(ddof=0)
    return mo.to_numpy(), (mo + ZG_E["bb_k"] * sd).to_numpy(), (mo - ZG_E["bb_k"] * sd).to_numpy()


def zg_bolge_veri(o: Dict[str, Any], d_raw: pd.DataFrame) -> Dict[str, Any]:
    """SOL: veri olay mumunda (tarih) fiziksel kesilir, zs_seriler(kesik) (Ç358 levhasıyla aynı); pencere bölgeden önce 90 gün / 60 hafta
    + bölge, son mum = olay mumu. SAĞ: tam seri (zs_seriler(tüm veri)), olay mumunda kesik seriye ölçeklenir (sonraki boşluk düzeltmesi
    yalnız ölçeği değiştirir); bölge başından 20 / 15 mum önce .. olaydan 60 gün / 30 hafta sonra (eldeki kadar)."""
    per = o["periyot"]
    tarih = pd.Timestamp(o["tarih"])
    dk = d_raw[d_raw.index <= tarih]
    xc = ZS.zs_seriler(dk)["V"][per]
    t = len(xc) - 1
    if t < 0 or xc.index[t] != tarih:
        raise ZGHata(f"{o['hisse']} {tarih.date()}: kesik seride son mum olay mumu değil")
    s = int(xc.index.get_loc(pd.Timestamp(o["ilk"])))
    if s != int(o["s"]) or t != int(o["t"]):
        raise ZGHata(f"{o['hisse']} {tarih.date()}: bölge başı / olay mumu dizini olay_sira ile farklı (s {s} / {o['s']}, t {t} / {o['t']})")
    a0 = max(0, s - ZG_E["sol_once"][per])
    Oc, Hc, Lc, Cc = (xc[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    mo, ust, alt = _zg_bb(Cc)
    sol = {"O": Oc[a0:t + 1], "H": Hc[a0:t + 1], "L": Lc[a0:t + 1], "C": Cc[a0:t + 1], "mo": mo[a0:t + 1], "ust": ust[a0:t + 1],
           "alt": alt[a0:t + 1], "tarih": xc.index[a0:t + 1], "s": s - a0, "t": t - a0}
    xf = ZS.zs_seriler(d_raw)["V"][per]
    tf = int(xf.index.get_loc(tarih))
    f = float(Cc[t] / xf["Close"].iloc[tf])
    sf = s + (tf - t)
    r0 = max(0, sf - ZG_E["sag_once"][per])
    r1 = min(len(xf) - 1, tf + ZG_E["sag_sonra"][per])
    Of, Hf, Lf, Cf = (xf[k].to_numpy(float) * f for k in ("Open", "High", "Low", "Close"))
    mf, uf, af = _zg_bb(Cf)
    sag = {"O": Of[r0:r1 + 1], "H": Hf[r0:r1 + 1], "L": Lf[r0:r1 + 1], "C": Cf[r0:r1 + 1], "mo": mf[r0:r1 + 1], "ust": uf[r0:r1 + 1],
           "alt": af[r0:r1 + 1], "s": sf - r0, "t": tf - r0, "sonra_n": r1 - tf, "bitis": None}
    # bölgenin bittiği mum: g_cikis_mum = tc - t (zs_hisse: tam seriden aynı bölge başlı bölgenin tc'si; zs_kapanis: tc = bölgenin artık
    # sürmediği ilk mum). Tam seride dizin tf + g; pencere içindeyse çizilir.
    g = o.get("g_cikis_mum")
    if g is not None and np.isfinite(float(g)):
        b = tf + int(g) - r0
        if 0 <= b < len(sag["C"]):
            sag["bitis"] = int(b)
    return {"sol": sol, "sag": sag, "lo": float(o["lo"]), "hi": float(o["hi"]), "olcek": f}


# ============================================================ 3) ÇİZİM (vektör; LineCollection)
def _zg_mpl():
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams.update({"pdf.compression": 9, "pdf.fonttype": 42, "font.family": "DejaVu Sans", "axes.linewidth": 0.4,
                                "ytick.major.width": 0.3, "ytick.major.size": 1.5, "ytick.major.pad": 1.0})
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle
    return plt, PdfPages, LineCollection, Rectangle


def zg_panel(ax, P: Dict[str, Any], lo: float, hi: float, sag: bool, LineCollection, Rectangle, gen_in: float) -> None:
    E = ZG_E
    n = len(P["C"])
    xs = np.arange(n, dtype=float)
    H, L, O, C = P["H"], P["L"], P["O"], P["C"]
    ymin, ymax = float(np.nanmin(L)), float(np.nanmax(H))
    pad = (ymax - ymin) * 0.04 if ymax > ymin else max(abs(ymax) * 0.01, 1e-6)
    y0, y1 = ymin - pad, ymax + pad
    if sag:
        ax.axvspan(P["t"] + 0.5, n + 1.0, color=E["renk_sonra"], lw=0, zorder=0)
    ok = np.isfinite(P["ust"]) & np.isfinite(P["alt"])
    if ok.any():
        ax.fill_between(xs, P["alt"], P["ust"], where=ok, color=E["renk_bb"], alpha=0.45, linewidth=0, zorder=1)
        ax.plot(xs, P["ust"], color=E["renk_bb_cizgi"], lw=0.35, zorder=1)
        ax.plot(xs, P["alt"], color=E["renk_bb_cizgi"], lw=0.35, zorder=1)
        ax.plot(xs, P["mo"], color=E["renk_bb_cizgi"], lw=0.3, ls=(0, (3, 2)), zorder=1)
    adim = gen_in * 72.0 / (n + 2)
    lw_g = float(np.clip(0.68 * adim, 0.35, 7.0))
    lw_f = float(np.clip(0.16 * adim, 0.25, 0.7))
    renk = np.where(C >= O, E["renk_yesil"], E["renk_kirmizi"])
    fit = np.stack([np.stack([xs, L], 1), np.stack([xs, H], 1)], 1)
    g0, g1 = np.minimum(O, C), np.maximum(O, C)
    en_az = (y1 - y0) * 0.004
    orta = (g0 + g1) / 2
    kis = (g1 - g0) < en_az
    g0 = np.where(kis, orta - en_az / 2, g0)
    g1 = np.where(kis, orta + en_az / 2, g1)
    gov = np.stack([np.stack([xs, g0], 1), np.stack([xs, g1], 1)], 1)
    ax.add_collection(LineCollection(fit, colors=renk, linewidths=lw_f, capstyle="butt", zorder=2))
    ax.add_collection(LineCollection(gov, colors=renk, linewidths=lw_g, capstyle="butt", zorder=3))
    ax.add_patch(Rectangle((P["s"] - 0.5, lo), P["t"] - P["s"] + 1, max(hi - lo, 1e-9), facecolor="none", edgecolor=E["renk_kutu"], lw=1.1,
                           zorder=4))
    if sag:
        ax.axvline(P["t"], color="#333333", lw=0.5, ls=(0, (2, 2)), zorder=5)
        if P.get("bitis") is not None:
            ax.axvline(P["bitis"], color="#1f3f99", lw=0.45, ls=(0, (0.6, 1.2)), zorder=5)
    ax.set_xlim(-1, n + 0.5 if not sag else n + 0.5)
    ax.set_ylim(y0, y1)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=4.5, length=1.5, pad=1)
    ax.yaxis.get_offset_text().set_fontsize(4)
    ax.text(0.01, 0.97, "sonrası (gösterim)" if sag else "kodun gördüğü an (sonrası yok)", transform=ax.transAxes, fontsize=4.8,
            color="#555555", va="top", ha="left", zorder=6)


def zg_sayfa_tek(plt, LineCollection, Rectangle, satirlar: List[Tuple[Dict[str, Any], Dict[str, Any]]], sayfa_no: int, sayfa_top: int,
                 alt_yazi: str, n_satir: int = 3):
    """Kör sayfa: tam genişlik tek panel (kodun gördüğü an; olay mumunda kesik); başlıkta YALNIZ numara + periyot; ✓ / ✗ kutusu."""
    W, Hh = 8.27, 11.69
    fig = plt.figure(figsize=(W, Hh))
    ust_bos, alt_bos, sol_bos = 0.32, 0.42, 0.42
    satir_h = (Hh - ust_bos - alt_bos) / n_satir
    bas_h, ara = 0.34, 0.16
    gen = W - sol_bos - 0.35
    for i, (o, V) in enumerate(satirlar):
        ytop = Hh - ust_bos - i * satir_h
        yb_ = ytop - 0.2
        fig.text(sol_bos / W, yb_ / Hh, f"{o['etiket']} · {ZG_BOLUM[o['periyot']]}", fontsize=10, ha="left", va="center", fontweight="bold")
        for j, isaret in enumerate(("✓", "✗")):
            x0 = W - 0.35 - 1.9 + j * 0.95
            fig.text(x0 / W, yb_ / Hh, isaret, fontsize=11, ha="left", va="center")
            fig.patches.append(Rectangle(((x0 + 0.25) / W, (yb_ - 0.12) / Hh), 0.3 / W, 0.24 / Hh, transform=fig.transFigure, fill=False,
                                         edgecolor="#222222", lw=0.8))
        ax_h = satir_h - bas_h - ara
        ax = fig.add_axes([sol_bos / W, (ytop - bas_h - ax_h) / Hh, gen / W, ax_h / Hh])
        zg_panel(ax, V["sol"], V["lo"], V["hi"], False, LineCollection, Rectangle, gen)
    fig.text(0.5, 0.18 / Hh, f"s. {sayfa_no} / {sayfa_top} · {alt_yazi}", fontsize=5.5, ha="center", color="#666666")
    return fig


def zg_sayfa(fig_yap, plt, LineCollection, Rectangle, satirlar: List[Tuple[Dict[str, Any], Dict[str, Any]]], sayfa_no: int, sayfa_top: int,
             bolum: str, n_satir: Optional[int] = None, alt_yazi: Optional[str] = None):
    W, Hh = 8.27, 11.69
    fig = plt.figure(figsize=(W, Hh))
    ust_bos, alt_bos, sol_bos = 0.32, 0.42, 0.42
    satir_h = (Hh - ust_bos - alt_bos) / (n_satir or ZG_E["sayfa_bolge"])
    bas_h, ara = 0.20, 0.10
    sol_w, sag_w, orta = 3.95, 3.35, 0.40
    for i, (o, V) in enumerate(satirlar):
        ytop = Hh - ust_bos - i * satir_h
        fig.text(sol_bos / W, (ytop - 0.13) / Hh, zg_baslik(o), fontsize=6.6, ha="left", va="center", fontweight="bold")
        ax_h = satir_h - bas_h - ara
        yb = ytop - bas_h - ax_h
        ax1 = fig.add_axes([sol_bos / W, yb / Hh, sol_w / W, ax_h / Hh])
        ax2 = fig.add_axes([(sol_bos + sol_w + orta) / W, yb / Hh, sag_w / W, ax_h / Hh])
        zg_panel(ax1, V["sol"], V["lo"], V["hi"], False, LineCollection, Rectangle, sol_w)
        zg_panel(ax2, V["sag"] | {}, V["lo"], V["hi"], True, LineCollection, Rectangle, sag_w)
    fig.text(0.5, 0.18 / Hh, f"s. {sayfa_no} / {sayfa_top} · {alt_yazi or bolum} · kodun tek başına bulduğu bölgeler; öneri değildir · sağ panel "
             "gösterimdir, ölçüm değildir", fontsize=5, ha="center", color="#666666")
    return fig


_ZG_F: Dict[str, pd.DataFrame] = {}


def _zg_parca_is(arg: Tuple[str, List[Tuple[int, str, List[Dict[str, Any]]]], int]) -> Tuple[str, int, Optional[str]]:
    yol, sayfalar, top = arg
    try:
        plt, PdfPages, LineCollection, Rectangle = _zg_mpl()
        with PdfPages(yol) as pdf:
            for sp in sayfalar:
                sno, bolum, rows = sp[0], sp[1], sp[2]
                kip = sp[3] if len(sp) > 3 else {}
                sat = [(o, zg_bolge_veri(o, _ZG_F[o["hisse"]])) for o in rows]
                if kip.get("tek"):
                    fig = zg_sayfa_tek(plt, LineCollection, Rectangle, sat, sno, top, kip["alt"], kip["n"])
                else:
                    fig = zg_sayfa(None, plt, LineCollection, Rectangle, sat, sno, top, bolum, kip.get("n"), kip.get("alt"))
                pdf.savefig(fig)
                plt.close(fig)
        return yol, len(sayfalar), None
    except Exception as e:  # noqa: BLE001
        return yol, 0, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}"


def zg_kapak(plt, Rectangle, sayi: Dict[str, int], sayfa_top: int):
    W, Hh = 8.27, 11.69
    fig = plt.figure(figsize=(W, Hh))
    y = [Hh - 0.8]

    def yaz(m: str, fs: float = 9.0, kalin: bool = False, bosluk: float = 0.24, renk: str = "#111111"):
        fig.text(0.6 / W, y[0] / Hh, m, fontsize=fs, ha="left", va="top", fontweight="bold" if kalin else "normal", color=renk)
        y[0] -= bosluk

    yaz("ZEMİN bölgeleri, ABD: kodun bulduğu BÜTÜN bölgeler", 15, True, 0.42)
    yaz(f"Ç358 ölçümüne giren 'ilk görüş' bölgeleri · hazırlanma {ZG_TARIH}", 9, False, 0.45, "#444444")
    yaz("NE", 10.5, True, 0.26)
    _bin = lambda v: f"{v:,}".replace(",", ".")  # noqa: E731
    for m in [f"Haftalık {_bin(sayi['haftalik'])} + günlük {_bin(sayi['gunluk'])} = {_bin(sayi['haftalik'] + sayi['gunluk'])} bölge; "
              f"{sayfa_top} sayfa (bu kapak dahil), sayfada 5 bölge.",
              "Kodun (ZEMİN v3, sabit ölçüler) TEK BAŞINA bulduğu bölgelerdir; öneri değildir. Hiçbir bölge elenmedi.",
              "Ç358'in sayıları bu dosyayla değişmez; bu dosya ölçüm değil, gösterimdir."]:
        yaz("•  " + m)
    y[0] -= 0.15
    yaz("NASIL OKUNUR", 10.5, True, 0.26)
    for m in ["Her satır bir bölge: üstte başlık, altta iki panel. Fiyat ekseni doğrusal; gri bant Bollinger (20, 2).",
              "SOL panel = kodun bölgeyi İLK gördüğü an: bölgeden önce 90 gün (haftalıkta 60 hafta) + bölge; grafik olay mumunda",
              "     KESİK, sonrası yok. Turuncu kutu: kodun o andaki kutusu (bölgedeki küçük mumların gövdeleri).",
              "SAĞ panel = SONRASI: bölge başından 20 gün (15 hafta) önce .. olaydan 60 gün (30 hafta) sonra, eldeki kadar.",
              "     Kesik dikey çizgi olay mumu; açık mavi zemin sonrası; ince noktalı mavi çizgi bölgenin bittiği mum (pencere",
              "     içindeyse). Sağ panel gösterimdir, ölçüm değildir.",
              "Başlık: sıra no · periyot · hisse · bölgenin ilk mumu – kodun gördüğü mum · mum sayısı (küçük mum sayısı) ·",
              "     15 mum sonra kapanış getirisi (giriş = ertesi mum açılışı) · bölge nasıl bitti.",
              "Bölge nasıl bitti: yukarı çıktı / aşağı çıktı (kapanış kutunun üstünde / altında) · bozuldu (bölge geçersiz kaldı) ·",
              "     süre doldu (küçük mum gelmedi) · kutu içinde kapandı · açık (veri sonunda sürüyordu)."]:
        yaz(("•  " if not m.startswith("     ") else "") + m, 8.6, False, 0.22)
    # küçük şema
    y[0] -= 0.12
    sy = y[0] - 0.9
    for xo, w, ad, zemin in ((0.8, 3.2, "SOL: kodun gördüğü an (olay mumunda kesik)", None),
                             (4.3, 3.2, "SAĞ: sonrası (gösterim)", ZG_E["renk_sonra"])):
        ax = fig.add_axes([xo / W, sy / Hh, w / W, 0.8 / Hh])
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 4)
        ax.set_xticks([])
        ax.set_yticks([])
        if zemin:
            ax.axvspan(6.2, 10, color=zemin, lw=0)
            ax.axvline(6.0, color="#333333", lw=0.6, ls=(0, (2, 2)))
            ax.add_patch(Rectangle((3.5, 1.4), 2.5, 0.8, facecolor="none", edgecolor=ZG_E["renk_kutu"], lw=1.2))
            ax.plot([6.2, 7.5, 8.5, 9.8], [2.0, 2.8, 2.4, 3.3], color="#2e7d32", lw=0.8)
        else:
            ax.add_patch(Rectangle((6.3, 1.4), 3.5, 0.8, facecolor="none", edgecolor=ZG_E["renk_kutu"], lw=1.2))
            ax.plot([0.3, 2.5, 4.5, 6.3], [3.6, 3.0, 2.0, 1.8], color="#c62828", lw=0.8)
        ax.text(0.15, 3.85, ad, fontsize=6.5, va="top")
    y[0] = sy - 0.35
    yaz("SIRA", 10.5, True, 0.26)
    for m in ["Önce HAFTALIK, sonra GÜNLÜK. Her birinde 'bölge mumu / ekrandaki büyük mumlar' oranı küçükten büyüğe:",
              "     mumu en bariz küçük olan önce. Bu yalnız sıradır; hiçbir bölge elenmedi."]:
        yaz(("•  " if not m.startswith("     ") else "") + m, 8.6, False, 0.22)
    y[0] -= 0.15
    yaz("SINIRLAR", 10.5, True, 0.26)
    for m in ["Kod tek başına: ana model bunların yalnız rastgele 24'üne baktı (1 çöl, 8 kısmen, 15 değil); hepsine bakmadı.",
              "Sağ panel gösterimdir, ölçüm değildir.",
              "Evren bugün yaşayan ABD hisseleridir (batan şirketler yok); fiyatlar 31.08.2026'da kesik.",
              "Bu sayfalara işaret konursa sonrası göründüğü için KÖR ETİKET sayılmaz."]:
        yaz("•  " + m, 8.6, False, 0.22)
    fig.text(0.5, 0.18 / Hh, f"s. 1 / {sayfa_top} · KAPAK", fontsize=5, ha="center", color="#666666")
    return fig


def zg_sayfa_plani(B: pd.DataFrame, bolumler: Tuple[str, ...] = ("haftalik", "gunluk"), ilk_sayfa: int = 2) -> List[Tuple[int, str, List[Dict[str, Any]]]]:
    plan = []
    sno = ilk_sayfa
    for per in bolumler:
        rows = B[B["periyot"] == per].to_dict("records")
        for i in range(0, len(rows), ZG_E["sayfa_bolge"]):
            plan.append((sno, ZG_BOLUM[per], rows[i:i + ZG_E["sayfa_bolge"]]))
            sno += 1
    return plan


def _zg_birlestir(parcalar: List[str], cikis: str) -> None:
    from pypdf import PdfWriter
    w = PdfWriter()
    for p in parcalar:
        w.append(p)
    try:
        w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    except Exception as e:  # noqa: BLE001
        log_zg.warning("compress_identical_objects: %s", e)
    gec = cikis + ".yaziliyor"
    with open(gec, "wb") as f:
        w.write(f)
    os.replace(gec, cikis)


def _zg_test_kapi() -> None:
    Y = zg_yollar()
    if not os.path.exists(Y["test"]):
        raise ZGHata("önce `test` (EXIT 0)", 3)
    T = json.load(open(Y["test"], encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != _zg_sha(_ZG_DOSYA):
        raise ZGHata("önce `test` (EXIT 0; kod testten sonra değişmemeli)", 3)


def zg_pdf(deneme: int = 0, is_n: int = 4) -> Dict[str, Any]:
    global _ZG_F
    Y = zg_yollar()
    _zg_test_kapi()
    t0 = time.time()
    B = zg_bolgeler()
    sayi = B["periyot"].value_counts().to_dict()
    zg_ilerleme(f"pdf: bölge {len(B)} (haftalık {sayi['haftalik']}, günlük {sayi['gunluk']}){' DENEME ' + str(deneme) if deneme else ''}")
    _ZG_F = pd.read_pickle(Y["fiyat"])["veri"]
    zg_ilerleme(f"pdf: fiyat yüklendi ({time.time() - t0:.0f} sn)")
    plan = zg_sayfa_plani(B)
    top = len(plan) + 1
    if deneme:
        orta = len(plan) // 2
        plan = plan[:deneme // 2] + plan[orta:orta + deneme - deneme // 2]
    if os.path.isdir(Y["parca"]):
        shutil.rmtree(Y["parca"])
    os.makedirs(Y["parca"])
    plt, PdfPages, LineCollection, Rectangle = _zg_mpl()
    kapak_yol = os.path.join(Y["parca"], "p0000_kapak.pdf")
    with PdfPages(kapak_yol) as pdf:
        fig = zg_kapak(plt, Rectangle, {"haftalik": int(sayi["haftalik"]), "gunluk": int(sayi["gunluk"])}, top)
        pdf.savefig(fig)
        plt.close(fig)
    K = ZG_E["parca_sayfa"] if not deneme else max(1, deneme // is_n)
    isler = []
    for bol in (ZG_BOLUM["haftalik"], ZG_BOLUM["gunluk"]):   # parça bölüm sınırını aşmaz (gerekirse iki dosya)
        pb = [p for p in plan if p[1] == bol]
        for i in range(0, len(pb), K):
            isler.append((os.path.join(Y["parca"], f"p{len(isler) + 1:04d}.pdf"), pb[i:i + K], top))
    hatalar = []
    bitti_s = 0
    ctx = mp.get_context("fork")
    with ctx.Pool(is_n) as havuz:
        for yol, ns, h in havuz.imap(_zg_parca_is, isler):
            if h:
                hatalar.append((yol, h))
                log_zg.error("parça %s: %s", yol, h)
            bitti_s += ns
            if not deneme and (bitti_s % 60 < K):
                zg_ilerleme(f"pdf: {bitti_s} / {len(plan)} sayfa ({time.time() - t0:.0f} sn)")
    if hatalar:
        raise ZGHata(f"{len(hatalar)} parça hatalı; ilk: {hatalar[0][1][:400]}")
    parcalar = [kapak_yol] + [p for p, _, _ in isler]
    if deneme:
        _zg_birlestir(parcalar, Y["deneme"])
        mb = os.path.getsize(Y["deneme"]) / 1e6
        R = {"deneme_sayfa": len(plan), "mb": round(mb, 3), "sure_sn": round(time.time() - t0, 1), "kestirim_mb": round(mb / (len(plan) + 1) * top, 1),
             "toplam_sayfa": top}
        zg_ilerleme(f"deneme: {R}")
        return R
    _zg_birlestir(parcalar, Y["pdf"])
    mb = os.path.getsize(Y["pdf"]) / 1e6
    dosyalar = [Y["pdf"]]
    iki = {}
    if mb > ZG_E["max_mb"]:
        zg_ilerleme(f"pdf: tek dosya {mb:.1f} MB > {ZG_E['max_mb']}; iki dosyaya bölünüyor (sayfa numaraları bütün dosyaya göre kalır)")
        for bol, yk in ((ZG_BOLUM["haftalik"], "pdf_h"), (ZG_BOLUM["gunluk"], "pdf_g")):
            pp = [kapak_yol] + [p for p, sl, _ in isler if sl and sl[0][1] == bol]
            _zg_birlestir(pp, Y[yk])
            iki[yk] = round(os.path.getsize(Y[yk]) / 1e6, 2)
        dosyalar = [Y["pdf_h"], Y["pdf_g"]]
    zg_ilerleme(f"pdf: yazıldı {mb:.1f} MB, {top} sayfa ({time.time() - t0:.0f} sn){' iki dosya ' + str(iki) if iki else ''}")
    # önizleme
    prev = {}
    ilk_bolge = 2
    orta_sayfa = 1 + sum(1 for p in plan if p[1] == ZG_BOLUM["haftalik"]) + (sum(1 for p in plan if p[1] == ZG_BOLUM["gunluk"]) + 1) // 2
    for ad, sno in (("onizleme_kapak", 1), ("onizleme_ilk", ilk_bolge), ("onizleme_orta", orta_sayfa)):
        cik = os.path.join(Y["goster"], ad)
        subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", str(sno), "-l", str(sno), "-singlefile", Y["pdf"], cik], check=True, timeout=300)
        prev[ad] = {"sayfa": sno, "yol": cik + ".png"}
    from pypdf import PdfReader
    sayfa_n = len(PdfReader(Y["pdf"]).pages)
    if sayfa_n != top:
        raise ZGHata(f"PDF sayfa sayısı {sayfa_n} != plan {top}")
    shutil.rmtree(Y["parca"], ignore_errors=True)
    R = {"surum": ZG_SURUM, "dosyalar": dosyalar, "sayfa": sayfa_n, "mb": round(mb, 2), "bolge": {"haftalik": int(sayi["haftalik"]),
         "gunluk": int(sayi["gunluk"]), "toplam": int(len(B))}, "bolum_sayfa": {"haftalik": sum(1 for p in plan if p[1] == ZG_BOLUM["haftalik"]),
         "gunluk": sum(1 for p in plan if p[1] == ZG_BOLUM["gunluk"])}, "onizleme": prev, "sure_sn": round(time.time() - t0, 1),
         "kod_sha": _zg_sha(_ZG_DOSYA), "pdf_sha": _zg_sha(Y["pdf"]), "is_n": is_n, "iki_dosya_mb": iki}
    _zg_json(Y["ozet"], R)
    return R


# ============================================================ 3b) RASTGELE 100 (EK iş tanımı; önce üretilir)
ZG_R = {"n": {"haftalik": 42, "gunluk": 58}, "b1_satir": 3, "b2_satir": 4,
        "b1_alt": "1. bölüm: bölge doğru mu · ✓ / ✗ turuncu kutu içindir",
        "b2_alt": "2. bölüm: sonrası ne oldu (aynı numara)"}


def zg_r100_ornek(B: pd.DataFrame) -> pd.DataFrame:
    """42 haftalık + 58 günlük: levha anahtarındaki (karar nüfusundaki) bölgeler içinde; kalanı periyot içinde default_rng(20261207) ile
    yinelenmeden; sıra aynı üreteçle karışık; numara R001..R100. Eleme yok."""
    Y = zg_yollar()
    A = json.load(open(Y["anahtar"], encoding="utf-8"))["levha"]
    lev = {(L["periyot"], L["hisse"], pd.Timestamp(L["olay_tarih"])) for L in A}
    rng = np.random.default_rng(ZG_E["tohum"])
    parca = []
    for per in ("haftalik", "gunluk"):
        P = B[B["periyot"] == per]
        icinde = np.array([(per, h, t) in lev for h, t in zip(P["hisse"], P["tarih"])], bool)
        kalan = ZG_R["n"][per] - int(icinde.sum())
        if kalan < 0:
            raise ZGHata(f"r100: {per} levha bölgesi ({int(icinde.sum())}) örnek payından çok")
        aday = np.flatnonzero(~icinde)
        sec = rng.choice(aday, size=kalan, replace=False)
        parca.append(P[icinde])
        parca.append(P.iloc[np.sort(sec)])
    R = pd.concat(parca).reset_index(drop=True)
    R = R.iloc[rng.permutation(len(R))].reset_index(drop=True)
    R["etiket"] = [f"R{i:03d}" for i in range(1, len(R) + 1)]
    R["levha"] = [(p, h, t) in lev for p, h, t in zip(R["periyot"], R["hisse"], R["tarih"])]
    return R


def zg_r100_kapak(plt, Rectangle, R: pd.DataFrame, top: int, b1: Tuple[int, int], b2: Tuple[int, int]):
    W, Hh = 8.27, 11.69
    fig = plt.figure(figsize=(W, Hh))
    y = [Hh - 0.8]

    def yaz(m: str, fs: float = 9.0, kalin: bool = False, bosluk: float = 0.24, renk: str = "#111111"):
        fig.text(0.6 / W, y[0] / Hh, m, fontsize=fs, ha="left", va="top", fontweight="bold" if kalin else "normal", color=renk)
        y[0] -= bosluk

    nh, ng = int((R["periyot"] == "haftalik").sum()), int((R["periyot"] == "gunluk").sum())
    yaz("ZEMİN bölgeleri, ABD: rastgele 100 bölge", 15, True, 0.42)
    yaz(f"Ç358 ölçümüne giren 2.256 'ilk görüş' bölgesinden · hazırlanma {ZG_TARIH}", 9, False, 0.45, "#444444")
    yaz("ÖNCE 1. BÖLÜMÜ İŞARETLE", 10.5, True, 0.28)
    for m in ["✓ = aradığım bölge, ✗ = değil. ✓ / ✗ turuncu kutu içindir; başka bir bölgeyi beğenirsen daire içine al.",
              "Sonra 2. bölümde aynı numarayla sonrasına bak."]:
        yaz("•  " + m, 9.2, False, 0.25)
    y[0] -= 0.15
    yaz("NE", 10.5, True, 0.26)
    for m in [f"100 bölge: {nh} haftalık + {ng} günlük (nüfus payı); rastgele seçildi, hiçbiri elenmedi; sıra karışık, numara R001 .. R100.",
              f"1. bölüm 'bölge doğru mu' (s. {b1[0]} - {b1[1]}): sayfada 3 bölge; yalnız kodun bölgeyi İLK gördüğü an;",
              "     grafik olay mumunda KESİK, sonrası yok; hisse adı, tarih, getiri yazmaz.",
              f"2. bölüm 'sonrası ne oldu' (s. {b2[0]} - {b2[1]}): aynı numara ve sıra; sayfada 4 bölge; sol = kodun gördüğü an,",
              "     sağ = sonrası; başlıkta hisse, tarihler, mum sayısı, 15 mum sonra kapanış getirisi, bölge nasıl bitti."]:
        yaz(("•  " if not m.startswith("     ") else "") + m, 8.6, False, 0.22)
    y[0] -= 0.15
    yaz("NASIL OKUNUR", 10.5, True, 0.26)
    for m in ["Fiyat ekseni doğrusal; gri bant Bollinger (20, 2); turuncu kutu: kodun o andaki kutusu (küçük mumların gövdeleri).",
              "Sol panel: bölgeden önce 90 gün (haftalıkta 60 hafta) + bölge. Sağ panel: bölge başından 20 gün (15 hafta) önce ..",
              "     olaydan 60 gün (30 hafta) sonra; kesik çizgi olay mumu, açık mavi zemin sonrası, ince noktalı mavi çizgi",
              "     bölgenin bittiği mum (pencere içindeyse)."]:
        yaz(("•  " if not m.startswith("     ") else "") + m, 8.6, False, 0.22)
    y[0] -= 0.15
    yaz("SINIRLAR", 10.5, True, 0.26)
    for m in ["Kod tek başına (ZEMİN v3, sabit ölçüler); kodun bölgeyi İLK gördüğü an gösterilir. Öneri değildir.",
              "Ana model bunların yalnız 24'üne önceden baktı (1 çöl, 8 kısmen, 15 değil); hepsine bakmadı.",
              "Sağ panel gösterimdir, ölçüm değildir. Evren bugün yaşayan ABD hisseleri; fiyatlar 31.08.2026'da kesik.",
              "1. bölüm işaretleri, 2. bölüme bakmadan konduysa kör etiket sayılır; ✓ payı %80 ve üstü ise 'kod tek başına,",
              "     ABD, ilk görüş anı' tespiti geçerli, altı geçersiz (ölçüt işaretlerden önce yazıldı)."]:
        yaz(("•  " if not m.startswith("     ") else "") + m, 8.6, False, 0.22)
    fig.text(0.5, 0.18 / Hh, f"s. 1 / {top} · kapak", fontsize=5.5, ha="center", color="#666666")
    return fig


def zg_r100_metin_denetim(yol: str, R: pd.DataFrame, b1: Tuple[int, int]) -> Dict[str, Any]:
    """1. bölüm sayfalarının metninde hisse kodu (tam sözcük, büyük harf) ve tarih (YYYY-AA-GG ya da GG.AA.YYYY) yok."""
    import re
    from pypdf import PdfReader
    rd = PdfReader(yol)
    hisse = set(R["hisse"].astype(str))
    bul = []
    for i in range(b1[0] - 1, b1[1]):
        tx = rd.pages[i].extract_text() or ""
        sozc = {w.strip(".-") for w in re.findall(r"[\w.\-]+", tx)}
        h = sorted(hisse & sozc)
        dt = re.findall(r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}", tx)
        if h or dt:
            bul.append({"sayfa": i + 1, "hisse": h[:5], "tarih": dt[:3]})
    # pozitif kontrol: aynı denetim 2. bölümün ilk sayfasında hisse kodu ve tarihi BULMALI (denetim kör değil)
    tx2 = rd.pages[b1[1]].extract_text() or ""
    poz = sorted(hisse & {w.strip(".-") for w in re.findall(r"[\w.\-]+", tx2)})
    poz_t = re.findall(r"\d{4}-\d{2}-\d{2}", tx2)
    return {"sayfa_n": b1[1] - b1[0] + 1, "bulgu": bul, "pozitif_kontrol": {"hisse": poz[:6], "tarih_n": len(poz_t)},
            "gecti": (not bul) and len(poz) > 0 and len(poz_t) > 0}


def zg_r100(is_n: int = 4) -> Dict[str, Any]:
    global _ZG_F
    Y = zg_yollar()
    _zg_test_kapi()
    t0 = time.time()
    B = zg_bolgeler()
    R = zg_r100_ornek(B)
    _ZG_F = pd.read_pickle(Y["fiyat"])["veri"]
    rows = R.to_dict("records")
    n1, n2 = ZG_R["b1_satir"], ZG_R["b2_satir"]
    p1 = [rows[i:i + n1] for i in range(0, len(rows), n1)]
    p2 = [rows[i:i + n2] for i in range(0, len(rows), n2)]
    top = 1 + len(p1) + len(p2)
    b1, b2 = (2, 1 + len(p1)), (2 + len(p1), top)
    plan = [(2 + i, "1. BÖLÜM", r, {"tek": True, "n": n1, "alt": ZG_R["b1_alt"]}) for i, r in enumerate(p1)]
    plan += [(b2[0] + i, "2. BÖLÜM", r, {"n": n2, "alt": ZG_R["b2_alt"]}) for i, r in enumerate(p2)]
    dz = os.path.join(Y["goster"], "parca_r100")
    if os.path.isdir(dz):
        shutil.rmtree(dz)
    os.makedirs(dz)
    plt, PdfPages, LineCollection, Rectangle = _zg_mpl()
    kp = os.path.join(dz, "p0000_kapak.pdf")
    with PdfPages(kp) as pdf:
        fig = zg_r100_kapak(plt, Rectangle, R, top, b1, b2)
        pdf.savefig(fig)
        plt.close(fig)
    K = 8
    isler = [(os.path.join(dz, f"p{i // K + 1:04d}.pdf"), plan[i:i + K], top) for i in range(0, len(plan), K)]
    ctx = mp.get_context("fork")
    with ctx.Pool(is_n) as havuz:
        sonuc = list(havuz.imap(_zg_parca_is, isler))
    hata = [h for _, _, h in sonuc if h]
    if hata:
        raise ZGHata(f"r100: {len(hata)} parça hatalı; ilk: {hata[0][:400]}")
    yol = os.path.join(Y["goster"], f"ZEMIN_SONRA_ABD_RASTGELE100_{ZG_TARIH}.pdf")
    _zg_birlestir([kp] + [p for p, _, _ in isler], yol)
    from pypdf import PdfReader
    sn = len(PdfReader(yol).pages)
    if sn != top:
        raise ZGHata(f"r100: sayfa {sn} != {top}")
    MD = zg_r100_metin_denetim(yol, R, b1)
    if not MD["gecti"]:
        raise ZGHata(f"r100: 1. bölüm metninde hisse / tarih var: {MD['bulgu'][:3]}", 3)
    anahtar = {"tohum": ZG_E["tohum"], "not": "ANAHTAR: numara -> bölge; Cemal'in 1. bölüm işaretleri commit edilmeden kör ölçüm için açılmaz",
               "bolum1_sayfa": list(b1), "bolum2_sayfa": list(b2),
               "bolge": [{"etiket": r["etiket"], "periyot": r["periyot"], "hisse": r["hisse"], "bolge_ilk": str(pd.Timestamp(r["ilk"]).date()),
                          "olay_tarih": str(pd.Timestamp(r["tarih"]).date()), "n": int(r["n"]), "k": int(r["k"]), "b90": float(r["b90"]),
                          "r15": float(r["r15"]), "bolge_cikis": r["bolge_cikis"],
                          "g_cikis_mum": None if pd.isna(r["g_cikis_mum"]) else int(r["g_cikis_mum"]), "levha_24": bool(r["levha"]),
                          "genel_no": int(r["no"])} for r in rows]}
    _zg_json(os.path.join(Y["goster"], "rastgele100_anahtar.json"), anahtar)
    prev = {}
    for ad, sno in (("onizleme_r100_kapak", 1), ("onizleme_r100_b1", b1[0]), ("onizleme_r100_b2", b2[0])):
        cik = os.path.join(Y["goster"], ad)
        subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", str(sno), "-l", str(sno), "-singlefile", yol, cik], check=True, timeout=300)
        prev[ad] = {"sayfa": sno, "yol": cik + ".png"}
    shutil.rmtree(dz, ignore_errors=True)
    O = {"surum": ZG_SURUM, "dosya": yol, "sayfa": sn, "mb": round(os.path.getsize(yol) / 1e6, 2), "bolum1": list(b1), "bolum2": list(b2),
         "haftalik": int((R["periyot"] == "haftalik").sum()), "gunluk": int((R["periyot"] == "gunluk").sum()), "levha_24_icinde": int(R["levha"].sum()),
         "metin_denetim": MD, "onizleme": prev, "sure_sn": round(time.time() - t0, 1), "pdf_sha": _zg_sha(yol), "kod_sha": _zg_sha(_ZG_DOSYA)}
    _zg_json(os.path.join(Y["goster"], "rastgele100_ozet.json"), O)
    return O


# ============================================================ 4) TEST (EXIT 0 olmadan pdf yok)
def zg_test() -> Dict[str, Any]:
    Y = zg_yollar()
    t0 = time.time()
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, gecti: bool, ayrinti: Any) -> None:
        bek.append({"ad": ad, "gecti": bool(gecti), "ayrinti": ayrinti})
        log_zg.info("test %-28s %s  %s", ad, "GEÇTİ" if gecti else "KALDI", str(ayrinti)[:300])

    # (a) sayı
    try:
        B = zg_bolgeler()
        say = B["periyot"].value_counts().to_dict()
        ekle("a_sayi_1308_948", say.get("gunluk") == 1308 and say.get("haftalik") == 948 and len(B) == 2256, say)
    except ZGHata as e:
        ekle("a_sayi_1308_948", False, str(e))
        raise
    F = pd.read_pickle(Y["fiyat"])["veri"]
    # (b) K2: rastgele 50 bölgede sol panel olay mumunda bitiyor; kesik veride olay mumundan sonra mum yok
    rng = np.random.default_rng(ZG_E["tohum"])
    sec = rng.choice(len(B), size=ZG_E["test_k2_n"], replace=False)
    kot = []
    for j in sec:
        o = B.iloc[int(j)].to_dict()
        V = zg_bolge_veri(o, F[o["hisse"]])
        sol = V["sol"]
        tr = pd.Timestamp(o["tarih"])
        bad = (sol["tarih"][-1] != tr or (sol["tarih"] > tr).any() or sol["t"] != len(sol["C"]) - 1
               or len(sol["C"]) != sol["t"] - sol["s"] + 1 + min(ZG_E["sol_once"][o["periyot"]], int(o["s"])))
        # sol panelin fiyatı, sağ panelin aynı mumlarıyla aynı (ölçek tutarlı) ve sağ panelde olay sonrası mum var
        sg = V["sag"]
        k = min(len(sol["C"]), sg["t"] + 1)
        bad = bad or not np.allclose(sol["C"][-k:], sg["C"][sg["t"] - k + 1:sg["t"] + 1], rtol=1e-7, atol=0) or sg["sonra_n"] < 15
        if bad:
            kot.append((o["hisse"], str(tr.date()), o["periyot"]))
    ekle("b_sol_panel_kesik_50", len(kot) == 0, {"n": len(sec), "kotu": kot[:5]})
    # (c) kutu: levha anahtarındaki 24 bölge; Ç358 levha işleviyle (kesik veri -> zs_tara -> son bölge -> zs_bolge_bilgi) aynı
    A = json.load(open(Y["anahtar"], encoding="utf-8"))["levha"]
    farklar = []
    bulunan = 0
    for L in A:
        r = B[(B["periyot"] == L["periyot"]) & (B["hisse"] == L["hisse"]) & (B["tarih"] == pd.Timestamp(L["olay_tarih"]))]
        if len(r) != 1:
            farklar.append((L["L"], "listede yok"))
            continue
        bulunan += 1
        o = r.iloc[0].to_dict()
        per = o["periyot"]
        d = F[o["hisse"]]
        dk = d[d.index <= pd.Timestamp(o["tarih"])]
        S = ZS.zs_seriler(dk)
        x = S["V"][per]
        T = ZS.zs_tara(x, S["V"]["haftalik"], ZS.ZS_PERLER[per][1])
        ZS.zs_kapanis(x, T)
        rr = T["bolge"][-1]
        t = len(x) - 1
        Bb = ZS.zs_bolge_bilgi(x, T, rr, t, per, S["V"]["gunluk"])
        V = zg_bolge_veri(o, d)
        ok = (rr["ilk_gecerli"] == t and rr["s"] == int(o["s"]) and abs(Bb["lo"] - V["lo"]) <= ZG_E["kutu_tol"] * abs(Bb["lo"])
              and abs(Bb["hi"] - V["hi"]) <= ZG_E["kutu_tol"] * abs(Bb["hi"]) and int(Bb["n"]) == int(L["n"]) and int(Bb["k"]) == int(L["k"])
              and str(o["ilk"].date()) == L["bolge_ilk"] and V["sol"]["s"] + (int(o["s"]) - V["sol"]["s"]) == int(o["s"]))
        if not ok:
            farklar.append((L["L"], {"lo": (Bb["lo"], V["lo"]), "hi": (Bb["hi"], V["hi"]), "s": (rr["s"], o["s"])}))
    ekle("c_kutu_levha_24", bulunan == 24 and not farklar, {"bulunan": bulunan, "fark": farklar[:5]})
    # (d) sıra: haftalık önce; her bölümde b90 küçükten büyüğe; numara 1..2256
    p = B["periyot"].to_numpy()
    ilk_g = int(np.argmax(p == "gunluk"))
    d_ok = bool((p[:ilk_g] == "haftalik").all() and (p[ilk_g:] == "gunluk").all() and ilk_g == 948)
    for per in ("haftalik", "gunluk"):
        b = B.loc[B["periyot"] == per, "b90"].to_numpy(float)
        b = b[np.isfinite(b)]
        d_ok = d_ok and bool(np.all(np.diff(b) >= 0))
    d_ok = d_ok and bool((B["no"].to_numpy() == np.arange(1, len(B) + 1)).all())
    plan = zg_sayfa_plani(B)
    duz = [o["no"] for _, _, rows in plan for o in rows]
    d_ok = d_ok and duz == list(range(1, len(B) + 1))
    ekle("d_sira_anahtari", d_ok, {"ilk_gunluk_sira": ilk_g, "b90_nan": int(B["b90"].isna().sum()), "sayfa": len(plan) + 1})
    # (e) başlıktaki getiri csv ile aynı (csv'yi bağımsız okuyarak)
    c = pd.read_csv(ZG_CSV, parse_dates=["tarih"])
    c = c[c["tur"] == "G"].set_index(["periyot", "hisse", "tarih"])["r15"]
    kotu_e = 0
    for o in B.to_dict("records"):
        bs = zg_baslik(o)
        parca = bs.split(" sonra ")[1].split(" · ")[0]
        v = float(parca.replace("%", "").replace(",", "."))
        ref = round(float(c.loc[(o["periyot"], o["hisse"], o["tarih"])]) * 100, 1)
        if abs(v - ref) > 0.051:
            kotu_e += 1
    ekle("e_baslik_r15_csv", kotu_e == 0, {"n": len(B), "kotu": kotu_e, "ornek": zg_baslik(B.iloc[0].to_dict())})
    # (f) r100 örneği: 100 tekil, karar nüfusunda; levha anahtarındaki (nüfustaki) 24 içinde; 42 / 58; R001..R100
    Rr = zg_r100_ornek(B)
    A2 = json.load(open(Y["anahtar"], encoding="utf-8"))["levha"]
    anahtar_kume = {(L["periyot"], L["hisse"], pd.Timestamp(L["olay_tarih"])) for L in A2}
    nufus = set(zip(B["periyot"], B["hisse"], B["tarih"]))
    orn = list(zip(Rr["periyot"], Rr["hisse"], Rr["tarih"]))
    lev_nufus = anahtar_kume & nufus
    f_ok = (len(orn) == 100 and len(set(orn)) == 100 and set(orn) <= nufus and lev_nufus <= set(orn)
            and int((Rr["periyot"] == "haftalik").sum()) == 42 and int((Rr["periyot"] == "gunluk").sum()) == 58
            and list(Rr["etiket"]) == [f"R{i:03d}" for i in range(1, 101)] and Rr["periyot"].iloc[:10].nunique() == 2)
    ekle("f_r100_ornek", f_ok, {"n": len(orn), "tekil": len(set(orn)), "levha_nufusta": len(lev_nufus), "levha_icinde": int(Rr["levha"].sum()),
                                "haftalik": int((Rr["periyot"] == "haftalik").sum()), "gunluk": int((Rr["periyot"] == "gunluk").sum())})
    # (g) 'bölge bitti' çizgisi: g_cikis_mum = (tam seride aynı başlı bölgenin tc) - t; 20 rastgele bölgede bağımsız yeniden hesap
    rng2 = np.random.default_rng(ZG_E["tohum"] + 1)
    kot_g = []
    for j in rng2.choice(len(B), size=20, replace=False):
        o = B.iloc[int(j)].to_dict()
        per = o["periyot"]
        S = ZS.zs_seriler(F[o["hisse"]])
        x = S["V"][per]
        T = ZS.zs_tara(x, S["V"]["haftalik"], ZS.ZS_PERLER[per][1])
        ZS.zs_kapanis(x, T)
        tf = int(x.index.get_loc(pd.Timestamp(o["tarih"])))
        sf = int(x.index.get_loc(pd.Timestamp(o["ilk"])))
        rr = [r for r in T["bolge"] if r["s"] == sf]
        bek_g = (rr[0]["tc"] - tf) if (rr and rr[0]["tc"] is not None) else None
        gv = None if pd.isna(o["g_cikis_mum"]) else int(o["g_cikis_mum"])
        cik = rr[0]["cikis"] if rr else "BILINMIYOR"
        if bek_g != gv or cik != o["bolge_cikis"]:
            kot_g.append((o["hisse"], str(pd.Timestamp(o["tarih"]).date()), per, bek_g, gv, cik, o["bolge_cikis"]))
    ekle("g_bitis_cizgisi_anlam", not kot_g, {"n": 20, "kotu": kot_g[:5]})
    gecti = all(b["gecti"] for b in bek)
    R = {"surum": ZG_SURUM, "gecti": gecti, "beklenti": bek, "kod_sha": _zg_sha(_ZG_DOSYA), "sure_sn": round(time.time() - t0, 1)}
    _zg_json(Y["test"], R)
    if not gecti:
        raise ZGHata(f"test KALDI: {[b['ad'] for b in bek if not b['gecti']]}", 3)
    return R


# ============================================================ ÇAKIŞMA KAPISI
def _cakisma_kontrol_zg(_once=_CK_ONCE_ZG, _dosya="kucuk_mum_zemin_sonra_goster.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZG", {})
    atla = ("_CK_ONCE_ZG", "_CK_KAYIT_ZG", "_cakisma_kontrol_zg", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "subprocess", "logging", "argparse", "traceback", "time", "hashlib", "shutil", "mp",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "ZS", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zg()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="ZEMİN sonrası ABD: bütün bölgelerin gösterim PDF'i")
    ap.add_argument("komut", choices=["test", "pdf", "r100"])
    ap.add_argument("--deneme", type=int, default=0)
    ap.add_argument("--is", dest="is_n", type=int, default=ZG_E["is_n"])
    a = ap.parse_args()
    kod = 0
    Yy = zg_yollar()
    try:
        if a.komut == "test":
            T = zg_test()
            zg_ilerleme(f"test: {sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} GEÇTİ")
        elif a.komut == "r100":
            R = zg_r100(a.is_n)
            zg_ilerleme(f"r100: {R['sayfa']} sayfa, {R['mb']} MB, {R['sure_sn']} sn, metin denetimi {'GEÇTİ' if R['metin_denetim']['gecti'] else 'KALDI'}")
            open(os.path.join(Yy["goster"], "BITTI_R100"), "w").close()
        else:
            R = zg_pdf(a.deneme, a.is_n)
            if not a.deneme:
                open(Yy["bitti"], "w").close()
        yasak = zg_git_yasak()
        if yasak:
            raise ZGHata(f"yasak dosyalar değişmiş: {yasak}")
    except ZGHata as e:
        kod = e.kod
        log_zg.error("DUR (EXIT %d): %s", kod, e)
        zg_ilerleme(f"DUR (EXIT {kod}): {e}")
        if a.komut in ("pdf", "r100") and not a.deneme:
            with open(Yy["bitti_hata"], "w", encoding="utf-8") as f:
                f.write(f"[{a.komut}] {e}\n")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zg.error("HATA: %s\n%s", e, traceback.format_exc())
        if a.komut in ("pdf", "r100") and not a.deneme:
            with open(Yy["bitti_hata"], "w", encoding="utf-8") as f:
                f.write(f"[{a.komut}] {type(e).__name__}: {e}\n")
    sys.exit(kod)
