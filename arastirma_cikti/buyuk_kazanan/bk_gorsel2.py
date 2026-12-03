"""BK GÖRSEL 2 (çok zaman dilimli grafik sayfası): Cemal'in grafik okuma biçimi (aylık + haftalık + günlük birlikte) için tek hisse,
tek sayfa, sonrası yok. Bu dosya şimdilik yalnız BİÇİM ÖRNEĞİ üretir; ölçüm ya da test seti değildir. Test seti (`uret`) Cemal biçimi
onaylayınca ayrı ön kayıtla eklenecek: sayfa çizimi `bkg2_sayfa(V, j, t_i, yol)` tek çağrısıdır, set üretici bunu döngüyle kullanır.

Komutlar:
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py ornek     -> arastirma_cikti/buyuk_kazanan/gorsel2/ORNEK_COK_ZAMAN.png
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py dogrula   -> aylık / haftalık toplama ve geleceğe bakma sınamaları (yalnız ekrana)

Veri: KEŞİF paketi (/root/.kasa/ham/bk/kesif: O/H/L/C/V.npy (gün, sembol), tarih.npy, sembol.npy, olaylar.pkl). Yalnız sinyal günü
t_i ve öncesi okunur (dilim [: t_i + 1], assert ile korunur). Örnek olay eski KÖR-48 setinden (anahtar.json 'kor') yalnız olay_id ve
tarihle seçilir; sınıf / sonrası alanları okunmaz. Sayfada hisse adı, tarih, gerçek fiyat yok; PNG metaverisi temizlenir.
Ölçek: doğrusal, sinyal günü kapanışı = 100 (üç panelde aynı birim). Göstergeler her zaman diliminin kendi mumlarından, yalnız geçmişle.
Colab'da kod değişirse çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKG2 = {k: id(v) for k, v in globals().items()}

import io  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_BKG2_DIZIN = os.path.dirname(os.path.abspath(__file__))

bkg2log = logging.getLogger("col.bk_gorsel2")
if not bkg2log.handlers:
    _bkg2_h = logging.StreamHandler(sys.stderr)
    _bkg2_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_gorsel2: %(message)s", "%H:%M:%S"))
    bkg2log.addHandler(_bkg2_h)
    bkg2log.setLevel(logging.INFO)
    bkg2log.propagate = False

BKG2_SURUM = "BK_GORSEL2 v1.0 (2026-12-03): aylık + haftalık + günlük tek sayfa (biçim örneği)"
BKG2_AYAR: Dict[str, Any] = {
    "kesif": os.environ.get("BKG2_KESIF", "/root/.kasa/ham/bk/kesif"),
    "anahtar": os.environ.get("BKG2_ANAHTAR", "/root/.kasa/ham/bk/gorsel/anahtar.json"),
    "ornek": {"set": "kor", "tarih_min": "2023-01-01"},
    "px": (1700, 3000), "dpi": 200,
    "panel": [  # (anahtar, başlık, pencere (mum; None = bütün geçmiş), x etiket birimi, adım)
        ("A", "AYLIK (bütün geçmiş)", None, "yil", 1),
        ("H", "HAFTALIK (son 3 yıl)", 156, "yil", 1),
        ("G", "GÜNLÜK (son 1 yıl)", 250, "ay", 3),
    ],
    "bb": (20, 2.0), "ema": (50, 200),
    "sag_bosluk": 0.06,
    "renk": {"yuk": "#1a9850", "dus": "#d73027", "hyuk": "#7fbf7b", "hdus": "#f4a582", "bb": "#7b3294", "ema50": "#f28e2b",
             "ema200": "#1f4e9c"},
    "font": {"eksen": 11.5, "baslik": 15.5, "lejant": 10.5, "ust": 13},
    "gecerli_bar": "O/H/L/C sonlu, H >= L, V > 0 (işlem yok / bayat gün atlanır)",
}
GORSEL2_DIZIN = os.path.join(_BKG2_DIZIN, "gorsel2")
ORNEK_YOL = os.path.join(GORSEL2_DIZIN, "ORNEK_COK_ZAMAN.png")


class BKG2Hata(RuntimeError):
    """Durdurucu hata: veri / olay / geleceğe bakma / metaveri sızıntısı."""


# ================================================================ 1) VERİ
def bkg2_veri(kesif: Optional[str] = None) -> Dict[str, Any]:
    """KEŞİF dizilerini (bellek eşlemeli) ve olay tablosunu yükler."""
    d = kesif or BKG2_AYAR["kesif"]
    V: Dict[str, Any] = {}
    try:
        for a in ("O", "H", "L", "C", "V"):
            V[a] = np.load(os.path.join(d, f"{a}.npy"), mmap_mode="r")
        V["tarih"] = pd.DatetimeIndex(np.load(os.path.join(d, "tarih.npy"), allow_pickle=True))
        V["sembol"] = np.load(os.path.join(d, "sembol.npy"), allow_pickle=True)
        V["olaylar"] = pd.read_pickle(os.path.join(d, "olaylar.pkl"))
    except (OSError, ValueError) as ex:
        raise BKG2Hata(f"KEŞİF verisi okunamadı ({d}): {ex}") from ex
    sek = V["C"].shape
    if any(V[a].shape != sek for a in ("O", "H", "L", "V")) or len(V["tarih"]) != sek[0] or len(V["sembol"]) != sek[1]:
        raise BKG2Hata(f"dizi şekilleri uyuşmuyor: {sek}, tarih {len(V['tarih'])}, sembol {len(V['sembol'])}")
    if not V["tarih"].is_monotonic_increasing:
        raise BKG2Hata("tarih ekseni artan değil")
    bkg2log.info("KEŞİF: %d gün x %d sembol, %d olay", sek[0], sek[1], len(V["olaylar"]))
    return V


def bkg2_ornek_olay(V: Dict[str, Any], anahtar_yol: Optional[str] = None) -> Tuple[str, int, int]:
    """Eski KÖR-48 setinden tarihi >= tarih_min olan EN KÜÇÜK numaralı olay -> (eski numara, j, t_i).
    Anahtardan yalnız olay_id ve tarih okunur (sınıf / sonrası alanlarına dokunulmaz)."""
    yol = anahtar_yol or BKG2_AYAR["anahtar"]
    try:
        with open(yol, encoding="utf-8") as f:
            kor = json.load(f)[BKG2_AYAR["ornek"]["set"]]
    except (OSError, ValueError, KeyError) as ex:
        raise BKG2Hata(f"anahtar okunamadı: {ex}") from ex
    tmin = pd.Timestamp(BKG2_AYAR["ornek"]["tarih_min"])
    adaylar = sorted((int(n), kor[n]["olay_id"], pd.Timestamp(kor[n]["tarih"])) for n in kor)
    sec = next(((n, oid, t) for n, oid, t in adaylar if t >= tmin), None)
    if sec is None:
        raise BKG2Hata(f"{tmin.date()} ve sonrası olay yok")
    n, oid, t = sec
    O = V["olaylar"]
    r = O[O.olay_id == oid]
    if len(r) != 1:
        raise BKG2Hata(f"eski #{n}: olay tablosunda {len(r)} satır")
    j, ti = int(r.j.iloc[0]), int(r.t_i.iloc[0])
    if V["tarih"][ti] != t or V["sembol"][j] != r.sembol.iloc[0]:
        raise BKG2Hata(f"eski #{n}: t_i / j olay tarihi ya da sembolüyle uyuşmuyor")
    return str(n), j, ti


def bkg2_gunluk(V: Dict[str, Any], j: int, ti: int) -> pd.DataFrame:
    """Sembol j'nin t_i dahil ÖNCESİ geçerli günlük barları (tarih indeksli). Sinyal günü geçerli değilse durur."""
    if not (0 <= ti < len(V["tarih"])):
        raise BKG2Hata(f"t_i aralık dışı: {ti}")
    dil = slice(0, ti + 1)
    D = pd.DataFrame({a: np.asarray(V[a][dil, j], dtype=float) for a in ("O", "H", "L", "C", "V")}, index=V["tarih"][dil])
    assert len(D) == ti + 1 and D.index[-1] == V["tarih"][ti], "günlük dilim t_i'de bitmiyor"
    g = np.isfinite(D[["O", "H", "L", "C", "V"]]).all(axis=1) & (D.H >= D.L) & (D.V > 0)
    D = D[g]
    if D.empty or D.index[-1] != V["tarih"][ti]:
        raise BKG2Hata("sinyal günü geçerli bar değil (işlem yok / bozuk)")
    return D


# ================================================================ 2) TOPLAMA + GÖSTERGE
def bkg2_topla(D: pd.DataFrame, siklik: str) -> pd.DataFrame:
    """Günlükten takvimle mum: 'H' = hafta (Pzt-Paz), 'A' = takvim ayı. Açılış ilk gün, yüksek max, düşük min, kapanış son gün,
    hacim toplam. Dizin = dönemin SON işlem günü (yarım kalan son dönem olduğu gibi kalır; gelecek gün eklenmez)."""
    if siklik == "G":
        return D.copy()
    per = {"H": "W-SUN", "A": "M"}.get(siklik)
    if per is None:
        raise BKG2Hata(f"bilinmeyen sıklık: {siklik}")
    k = D.index.to_period(per)
    g = D.groupby(k, sort=True)
    T = pd.DataFrame({"O": g.O.first(), "H": g.H.max(), "L": g.L.min(), "C": g.C.last(), "V": g.V.sum()})
    T.index = g.apply(lambda x: x.index[-1]).values
    return T


def bkg2_gosterge(T: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """Bollinger (20, 2) ve EMA50 / EMA200, yalnız geçmiş mumlardan. Yetersiz mumda sütun NaN kalır; çizilemeyenler listelenir."""
    T = T.copy()
    n, s = BKG2_AYAR["bb"]
    T["bb_orta"] = T.C.rolling(n, min_periods=n).mean()
    sd = T.C.rolling(n, min_periods=n).std(ddof=0)
    T["bb_ust"] = T.bb_orta + s * sd
    T["bb_alt"] = T.bb_orta - s * sd
    yok: List[str] = []
    if len(T) < n:
        yok.append(f"Bollinger ({n}, {s:g}): {len(T)} mum < {n}")
    for m in BKG2_AYAR["ema"]:
        e = T.C.ewm(span=m, adjust=False).mean()
        e[np.arange(len(T)) < m - 1] = np.nan  # en az pencere kadar mum
        T[f"ema{m}"] = e
        if len(T) < m:
            yok.append(f"EMA{m}: {len(T)} mum < {m}")
    return T, yok


# ================================================================ 3) ÇİZİM
def _bkg2_x_etiket(tarihler: pd.DatetimeIndex, birim: str, adim: int) -> Tuple[List[float], List[str]]:
    """Göreli etiket: son mum = 0; geriye takvim yılı / ayı adımlarıyla en yakın mumun konumu."""
    n = len(tarihler)
    son = tarihler[-1]
    xs, ls = [0.0], ["0"]
    k = adim
    while True:
        hedef = son - (pd.DateOffset(years=k) if birim == "yil" else pd.DateOffset(months=k))
        if hedef < tarihler[0]:
            break
        i = int(np.argmin(np.abs((tarihler - hedef).values.astype("int64"))))
        xs.append(float(i - (n - 1)))
        ls.append(f"-{k} yıl" if birim == "yil" else f"-{k} ay")
        k += adim
    return xs, ls


def _bkg2_panel(ax, axv, T: pd.DataFrame, baslik: str, birim: str, adim: int) -> None:
    from matplotlib.patches import Rectangle
    R, F = BKG2_AYAR["renk"], BKG2_AYAR["font"]
    n = len(T)
    x = np.arange(-n + 1, 1, dtype=float)
    gen = 0.62 if n > 120 else 0.7
    for xi, o, h, lo, c in zip(x, T.O.values, T.H.values, T.L.values, T.C.values):
        col = R["yuk"] if c >= o else R["dus"]
        ax.vlines(xi, lo, h, color=col, linewidth=0.8, zorder=3)
        alt, ust = (o, c) if c >= o else (c, o)
        if ust - alt < 1e-9 * max(1.0, ust):
            ax.hlines(alt, xi - gen / 2, xi + gen / 2, color=col, linewidth=1.0, zorder=4)
        else:
            ax.add_patch(Rectangle((xi - gen / 2, alt), gen, ust - alt, facecolor=col, edgecolor=col, linewidth=0.4, zorder=4))
    if T.bb_orta.notna().any():
        ax.fill_between(x, T.bb_alt, T.bb_ust, color=R["bb"], alpha=0.07, zorder=1)
        ax.plot(x, T.bb_ust, color=R["bb"], lw=0.9, ls="--", label="Bollinger (20, 2)", zorder=2)
        ax.plot(x, T.bb_alt, color=R["bb"], lw=0.9, ls="--", zorder=2)
    for m in BKG2_AYAR["ema"]:
        if T[f"ema{m}"].notna().any():
            ax.plot(x, T[f"ema{m}"], color=R[f"ema{m}"], lw=1.5, label=f"EMA{m}", zorder=2)
    ax.axhline(100.0, color="#555555", lw=0.8, ls=(0, (4, 3)), zorder=2)
    lo, hi = float(np.nanmin(T.L.values)), float(np.nanmax(T.H.values))
    pay = 0.05 * (hi - lo) if hi > lo else 1.0
    ax.set_ylim(max(0.0, lo - pay), hi + pay)
    W = n / (1.0 - BKG2_AYAR["sag_bosluk"])
    xl = (-n + 0.5, -n + 0.5 + W)
    ax.set_xlim(*xl)
    ax.grid(True, alpha=0.25, lw=0.5)
    ax.tick_params(labelsize=F["eksen"], labelbottom=False)
    ax.set_title(baslik, fontsize=F["baslik"], fontweight="bold", loc="left", pad=4)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(loc="upper left", fontsize=F["lejant"], framealpha=0.85, ncol=3, borderaxespad=0.3, handlelength=1.6)
    renk = np.where(T.C.values >= T.O.values, R["hyuk"], R["hdus"])
    vmax = float(np.nanmax(T.V.values)) or 1.0
    axv.bar(x, T.V.values / vmax, width=gen + 0.1, color=renk, edgecolor="none")
    axv.set_xlim(*xl)
    axv.set_ylim(0, 1.05)
    axv.set_yticks([])
    axv.set_ylabel("hacim", fontsize=F["eksen"] * 0.85)
    xs, ls = _bkg2_x_etiket(T.index, birim, adim)
    axv.set_xticks(xs)
    axv.set_xticklabels(ls)
    axv.tick_params(labelsize=F["eksen"])
    axv.grid(True, axis="x", alpha=0.25, lw=0.5)
    ax.set_xticks(xs)


def _bkg2_png_temiz(fig, yol: str) -> None:
    """Kaydet; PIL ile yeniden kodla (metin / zaman / yazılım parçası yok). bk_gorsel._png_temiz ile aynı, dpi bu sayfanın."""
    from PIL import Image
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=BKG2_AYAR["dpi"], facecolor="white", metadata={"Software": None})
    b.seek(0)
    im = Image.open(b).convert("RGB")
    im.info.clear()
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    im.save(yol, format="PNG", optimize=False)


def bkg2_paneller(V: Dict[str, Any], j: int, ti: int) -> Tuple[List[Tuple[str, pd.DataFrame, str, int]], Dict[str, Any]]:
    """Üç panelin ölçeklenmiş, pencereye kesilmiş mumları (gösterge ısınması pencere öncesiyle) + özet."""
    D = bkg2_gunluk(V, j, ti)
    t_son = V["tarih"][ti]
    olc = 100.0 / float(D.C.iloc[-1])
    out, ozet = [], {"panel": {}, "cizilemedi": {}}
    for sik, baslik, pencere, birim, adim in BKG2_AYAR["panel"]:
        T, yok = bkg2_gosterge(bkg2_topla(D, sik))
        if pencere is not None:
            T = T.iloc[-pencere:]
        assert T.index.max() <= t_son, f"{sik}: t_i sonrası mum"
        for c in ("O", "H", "L", "C", "bb_orta", "bb_ust", "bb_alt", "ema50", "ema200"):
            T[c] = T[c] * olc
        # pencere içinde 2'den az değer taşıyan gösterge çizgi olamaz: çizilemedi sayılır (lejanta da girmez)
        for ad, sut in (("Bollinger (20, 2)", "bb_orta"), ("EMA50", "ema50"), ("EMA200", "ema200")):
            if T[sut].notna().sum() < 2:
                T[sut] = np.nan
                if sut == "bb_orta":
                    T["bb_ust"] = np.nan
                    T["bb_alt"] = np.nan
                if not any(y.startswith(ad.split(" ")[0]) for y in yok):
                    yok.append(f"{ad}: pencerede 2'den az değer (yalnız {len(T)} mum)")
        ozet["panel"][baslik] = len(T)
        ozet["cizilemedi"][baslik] = yok
        out.append((baslik, T, birim, adim))
    G = out[-1][1]
    assert G.index[-1] == t_son and abs(G.C.iloc[-1] - 100.0) < 1e-9, "son günlük mum sinyal günü değil ya da kapanış != 100"
    return out, ozet


def bkg2_sayfa(V: Dict[str, Any], j: int, ti: int, yol: str, ust_baslik: Optional[str] = None) -> Dict[str, Any]:
    """Tek sayfa: üç panel (aylık / haftalık / günlük) + hacim şeritleri. Hisse adı / tarih / gerçek fiyat yazılmaz."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
    paneller, ozet = bkg2_paneller(V, j, ti)
    px, dpi = BKG2_AYAR["px"], BKG2_AYAR["dpi"]
    fig = plt.figure(figsize=(px[0] / dpi, px[1] / dpi), dpi=dpi, facecolor="white")
    try:
        gs = GridSpec(3, 1, figure=fig, hspace=0.17, left=0.085, right=0.985, top=0.952, bottom=0.025)
        for i, (baslik, T, birim, adim) in enumerate(paneller):
            ic = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[i], height_ratios=[4.0, 0.85], hspace=0.04)
            ax = fig.add_subplot(ic[0])
            axv = fig.add_subplot(ic[1], sharex=ax)
            _bkg2_panel(ax, axv, T, baslik, birim, adim)
            ax.set_ylabel("fiyat (son kapanış = 100)", fontsize=BKG2_AYAR["font"]["eksen"] * 0.85)
        if ust_baslik:
            fig.text(0.02, 0.995, ust_baslik, fontsize=BKG2_AYAR["font"]["ust"], ha="left", va="top", color="#333333")
        _bkg2_png_temiz(fig, yol)
    finally:
        plt.close(fig)
    ozet["yol"] = yol
    return ozet


# ================================================================ 4) SINAMA
def bkg2_metaveri_denetim(yol: str, yasak: List[str]) -> Dict[str, Any]:
    """PNG baytlarında yasak metin (sembol, olay_id, tarih) ve metin / zaman parçası (tEXt, iTXt, zTXt, tIME) arar."""
    with open(yol, "rb") as f:
        b = f.read()
    bul = [s for s in yasak if s and s.encode("utf-8") in b]
    parca = [p for p in (b"tEXt", b"iTXt", b"zTXt", b"tIME", b"eXIf") if p in b]
    if bul or parca:
        raise BKG2Hata(f"PNG sızıntı: metin {bul}, parça {parca}")
    return {"bayt": len(b), "yasak_aranan": len(yasak), "bulunan": 0}


def bkg2_dogrula(V: Dict[str, Any], j: int, ti: int, tohum: int = 20261203) -> Dict[str, Any]:
    """Rastgele bir hafta ve bir ayın mumunu günlükten elle (döngüyle) hesaplayıp bkg2_topla ile karşılaştırır; geleceğe bakma sınaması."""
    rng = np.random.default_rng(tohum)
    D = bkg2_gunluk(V, j, ti)
    sonuc: Dict[str, Any] = {}
    for sik in ("H", "A"):
        T = bkg2_topla(D, sik)
        i = int(rng.integers(len(T) - 1))
        son = T.index[i]
        # elle: aynı takvim haftası (Pzt-Paz) / ayı içindeki geçerli günler
        if sik == "H":
            bas = (son - pd.Timedelta(days=son.weekday())).normalize()
            bit = bas + pd.Timedelta(days=6)
        else:
            bas = son.replace(day=1)
            bit = bas + pd.offsets.MonthEnd(0)
        o = h = lo = c = None
        v = 0.0
        for t, r in D.iterrows():
            if bas <= t <= bit:
                o = r.O if o is None else o
                h = r.H if h is None else max(h, r.H)
                lo = r.L if lo is None else min(lo, r.L)
                c = r.C
                v += r.V
        elle = np.array([o, h, lo, c, v], dtype=float)
        fonk = T.iloc[i][["O", "H", "L", "C", "V"]].to_numpy(dtype=float)
        assert np.allclose(elle, fonk, rtol=1e-6), f"{sik} toplama uyuşmuyor: elle {elle} fonk {fonk}"
        sonuc[sik] = {"sira": i, "elle": elle.round(6).tolist(), "fonk": fonk.round(6).tolist(), "esit": True}
    # yarım son dönem: son hafta / ay sinyal gününde biter
    for sik in ("H", "A"):
        assert bkg2_topla(D, sik).index[-1] == V["tarih"][ti], f"{sik}: son mum sinyal gününde bitmiyor"
    paneller, ozet = bkg2_paneller(V, j, ti)
    for baslik, T, _, _ in paneller:
        assert T.index.max() <= V["tarih"][ti], f"{baslik}: t_i sonrası"
    G = paneller[-1][1]
    sonuc["son_gunluk_kapanis"] = float(G.C.iloc[-1])
    sonuc["son_gunluk_sinyal_gunu"] = bool(G.index[-1] == V["tarih"][ti])
    sonuc["t_i_sonrasi_mum"] = 0
    sonuc["panel_mum"] = ozet["panel"]
    return sonuc


# ================================================================ 5) KOMUTLAR
def bkg2_ornek() -> Dict[str, Any]:
    """Biçim örneği: eski KÖR-48'den tek olay, tek sayfa."""
    V = bkg2_veri()
    n, j, ti = bkg2_ornek_olay(V)
    oz = bkg2_sayfa(V, j, ti, ORNEK_YOL, ust_baslik="ÖRNEK (biçim denemesi; test değil)")
    sem = str(V["sembol"][j])
    t = V["tarih"][ti]
    oid = V["olaylar"].loc[(V["olaylar"].j == j) & (V["olaylar"].t_i == ti), "olay_id"].tolist()
    yasak = [sem, *oid, t.strftime("%Y-%m-%d"), t.strftime("%Y%m%d"), t.strftime("%d.%m.%Y"), "matplotlib", "Software"]
    oz["metaveri"] = bkg2_metaveri_denetim(ORNEK_YOL, yasak)
    oz["eski_numara"] = n
    oz["yol"] = os.path.relpath(ORNEK_YOL, os.path.dirname(os.path.dirname(_BKG2_DIZIN)))
    bkg2log.info("örnek yazıldı: %s (eski KÖR-48 #%s)", oz["yol"], n)
    return oz


def bkg2_dogrula_komut() -> Dict[str, Any]:
    V = bkg2_veri()
    n, j, ti = bkg2_ornek_olay(V)
    s = bkg2_dogrula(V, j, ti)
    s["eski_numara"] = n
    return s


# ================================================================ 6) ÇAKIŞMA KAPISI
def _cakisma_kontrol_bkg2(_once=_CK_ONCE_BKG2, _dosya="bk_gorsel2.py"):
    g = globals()
    atla = ("_CK_ONCE_BKG2", "_cakisma_kontrol_bkg2", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "io", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bkg2()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=BKG2_SURUM)
    ap.add_argument("komut", choices=["ornek", "dogrula"])
    a_ = ap.parse_args()
    try:
        R_ = bkg2_ornek() if a_.komut == "ornek" else bkg2_dogrula_komut()
        print(json.dumps(R_, ensure_ascii=False, indent=1, default=str))
    except (BKG2Hata, AssertionError) as ex:
        bkg2log.error("DURDU: %s", ex)
        sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        bkg2log.exception("beklenmeyen hata: %s", ex)
        sys.exit(2)
