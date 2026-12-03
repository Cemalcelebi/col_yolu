"""BK GÖRSEL 2 (çok zaman dilimli grafik sayfası): Cemal'in grafik okuma biçimi (aylık + haftalık + günlük birlikte) için tek hisse,
tek sayfa, sonrası yok. Bu dosya şimdilik yalnız BİÇİM ÖRNEĞİ üretir; ölçüm ya da test seti değildir. Test seti (`uret`) Cemal biçimi
onaylayınca ayrı ön kayıtla eklenecek: sayfa çizimi `bkg2_sayfa(V, j, t_i, yol)` tek çağrısıdır, set üretici bunu döngüyle kullanır.

Komutlar:
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py ornek     -> arastirma_cikti/buyuk_kazanan/gorsel2/ORNEK_COK_ZAMAN.png
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py dogrula   -> aylık / haftalık toplama ve geleceğe bakma sınamaları (yalnız ekrana)
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py ornek_canli -> canlı grafik sayfası (tek HTML, 3 olay, Tiingo uzun geçmiş;
                                                                   yol BKG2_CANLI_AYAR['cikti'], repo dışı)
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py dogrula_canli -> uzun geçmiş kesim kapısı sentetik sınaması (assert) +
                                                                   önbellekteki Tiingo serilerinde kural sayımı
  KÖR-2 (ön kayıt BK_GORSEL2_ON_KAYIT.md):
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py kor2_sec [--tekrar] -> anahtar2.json (repo dışı) + gorsel2/KOR2_uygunluk.json,
                                                                   KOR2_muhur.json; --tekrar: Tiingo'suz yeniden kur, sha256 aynı mı
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py kor2_uret        -> KOR2.html + v/01.js..v/60.js (repo dışı) + sızıntı taraması
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py kor2_levha       -> levha/g01..g60.png, ozet_1..3.png, tarama.json (repo dışı)
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py kor2_kalibrasyon -> gorsel2/KOR2_KALIBRASYON.json (sahte okuyucu)
  python arastirma_cikti/buyuk_kazanan/bk_gorsel2.py kor2_puan <yanıt> <okuyucu> -> gorsel2/KOR2_PUAN_<okuyucu>.json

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


# ================================================================ 5b) CANLI GRAFİK SAYFASI (tek HTML; biçim örneği)
# Cemal (3 Ara 2026, statik örnek için): "daha uzun geçmiş, mumlar daha büyük, zoom". Çözüm: telefonda açılan canlı grafik.
# Uzun geçmiş Tiingo günlük düzeltilmiş fiyatından (2005'ten sinyal gününe; endDate = sinyal günü, sonrası İNDİRİLMEZ).
# Kimlik bilgisi ağ vekilince eklenir; kodda anahtar yok. Ham yanıt önbelleği yalnız repo dışında (/root/.kasa).
BKG2_CANLI_AYAR: Dict[str, Any] = {
    "tiingo_url": "https://api.tiingo.com/tiingo/daily/{kod}/prices?startDate={bas}&endDate={bit}&format=json",
    "bas": "2005-01-01",
    "onbellek": os.environ.get("BKG2_TIINGO_ONBELLEK", "/root/.kasa/ham/bk/gorsel2/tiingo"),
    "bekle_sn": 1.5,
    "tarih_min": "2021-01-01", "olay_say": 3, "min_yil": 10,
    "kimlik_kor": 0.98, "kimlik_ortak": 200,
    "cikti": os.environ.get("BKG2_CANLI_YOL", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/"
                                             "scratchpad/gorsel2/ORNEK_CANLI.html"),
    "set_kimlik": "ornek-canli-v1",
    "lwc": "https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.3/dist/lightweight-charts.standalone.production.js",
    "acilis_mum": 120, "sag_bosluk_mum": 7,
    "anlamli_basamak": 4,
    "oran_sabit_tavan": 1.05,   # Tiingo adjClose / KEŞİF kapanışı oranı max/min (yalnız rapor; eleme şartı değil)
}
# Uzun geçmiş veri kusuru kapısı (3 Ara 2026): kayıtsız ters bölünme / kabuk şirket dönemi aylık grafikte sahte sıçrama yapıyordu.
# Kurallar yalnız geçmişe bakar (sinyal günü dahil öncesi); eşikler sabit, sonuca göre oynanmaz.
BKG2_KESIM_AYAR: Dict[str, Any] = {
    "oran_ust": 4.0,             # ardışık iki geçerli kapanış oranı >= 4 ya da <= 1/4 -> kopukluk
    "bosluk_gun": 30,            # ardışık iki geçerli gün arasında takvim boşluğu > 30 gün -> kopukluk
    "ince_pencere": 60,          # baş kısım: 60 günlük ortanca işlem değeri (adjClose x adjVolume; ilk 60 günde eldeki günler)
    "ince_esik_usd": 50_000.0,   # bu değerin altında kalan BAŞ kısım atılır (ilk kez üstüne çıktığı günden başlanır)
    "min_yil": 3.0,              # kesimden sonra geçmiş bundan kısaysa olay uygun değil
    # başlangıç yeri: oran kopukluğunda sıçrama mumu da atılır (açılışı eski düzeyden olabilir) -> sıçrama gününden SONRA;
    # takvim boşluğunda boşluktan sonraki ilk gün yeni dönemin ilk mumudur -> o gün dahil.
    # KOPUKLUK SINIFI (3 Ara 2026, KÖR-2 ön kaydı B bölümü; eski kural hacimli gerçek çöküşü de kesiyordu). Sıçrama günü k:
    # a = TV_k / ortanca(TV, k-20..k-1); b = V_k / ortanca(V, k-20..k-1); d = TV_k / ortanca(TV, k+2..k+21); TV = ham kapanış x ham adet.
    "kop_once": 20, "kop_sonra_bas": 2, "kop_sonra": 20, "kop_min_gun": 5,
    "gercek_a": 3.0, "gercek_b": 3.0, "gercek_d": 1.5,      # GERÇEK: a >= 3, b >= 3, (sonra < 5 gün ya da d >= 1,5)
    "kusur_a": 2.5, "kusur_b": 1.5, "kusur_d": 1.25,        # KUSUR: önce < 5 gün, a < 2,5, b < 1,5 ya da d < 1,25
}
_bkg2_tiingo_sayac = {"istek": 0, "onbellek": 0}


def bkg2_kopukluk_sinifla(D: pd.DataFrame, k: int) -> Dict[str, Any]:
    """Tek bir kapanış sıçramasını (gün k = yeni düzeyin ilk kapanışı) sınıflar: KUSUR (kayıtsız bölünme / birim / kabuk: öncesi kesilir),
    GERCEK (hacimli gerçek hareket: dokunulmaz), BELIRSIZ (olay uygun değil). İşlem değeri TV = ham kapanış x ham adet ('TV' sütunu;
    yoksa C x V), adet = V (düzeltilmiş adet). Yalnız D'nin içindeki günler kullanılır (D sinyal gününde biter: geleceğe bakmaz)."""
    K = BKG2_KESIM_AYAR
    if not (1 <= k < len(D)):
        raise BKG2Hata(f"kopukluk: gün aralık dışı ({k})")
    tv = (D["TV"] if "TV" in D.columns else D.C * D.V).to_numpy(dtype=float)
    v = D.V.to_numpy(dtype=float)
    q = float(D.C.iloc[k] / D.C.iloc[k - 1])
    once = slice(max(0, k - K["kop_once"]), k)
    sonra = slice(k + K["kop_sonra_bas"], min(len(D), k + K["kop_sonra_bas"] + K["kop_sonra"]))
    n_once, n_sonra = once.stop - once.start, max(0, sonra.stop - sonra.start)
    out: Dict[str, Any] = {"gun": int(k), "oran": round(q, 4), "a": None, "b": None, "d": None, "n_once": int(n_once), "n_sonra": int(n_sonra)}

    def _oran(x: float, taban: float) -> float:
        return float(x / taban) if np.isfinite(taban) and taban > 0 else float("inf") if x > 0 else float("nan")

    if n_once < K["kop_min_gun"]:
        out["sinif"] = "KUSUR"
        out["neden"] = "önce penceresi kısa"
        return out
    a = _oran(tv[k], float(np.median(tv[once])))
    b = _oran(v[k], float(np.median(v[once])))
    d = _oran(tv[k], float(np.median(tv[sonra]))) if n_sonra >= K["kop_min_gun"] else float("nan")
    out.update({"a": round(a, 3), "b": round(b, 3), "d": None if not np.isfinite(d) else round(d, 3)})
    sonra_var = n_sonra >= K["kop_min_gun"]
    if a >= K["gercek_a"] and b >= K["gercek_b"] and (not sonra_var or d >= K["gercek_d"]):
        out["sinif"], out["neden"] = "GERCEK", "değer ve adet sıçradı"
    elif (not np.isfinite(a)) or a < K["kusur_a"] or (not np.isfinite(b)) or b < K["kusur_b"] or (sonra_var and d < K["kusur_d"]):
        out["sinif"], out["neden"] = "KUSUR", "değer / adet sıçramadı ya da değer kalıcı kaydı"
    else:
        out["sinif"], out["neden"] = "BELIRSIZ", "eşikler arası"
    return out


def bkg2_kesim(D: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Uzun geçmişi veri kusurlarından arındırır (yalnız geçmişe bakar): (1) KOPUKLUK: oran >= 4 / <= 1/4 kapanış sıçramaları
    bkg2_kopukluk_sinifla ile sınıflanır; yalnız KUSUR sıçrama (ve > 30 günlük takvim boşluğu) keser, GERCEK dokunulmaz, BELIRSIZ olayı
    uygunsuz yapar; sondan geriye en son kesen noktadan sonra geçmiş başlar; (2) İNCE ÖN EK: kalan serinin başında
    60 günlük ortanca işlem değeri < 50.000 USD olan kısım atılır (ortadaki ince dönemlere dokunulmaz).
    D: geçerli günlük barlar (O/H/L/C/V; tarih artan). Döner: (kesilmiş D, bilgi)."""
    K = BKG2_KESIM_AYAR
    bilgi: Dict[str, Any] = {"bas_once": None, "bas_sonra": None, "kural": [], "atilan_yil": 0.0, "atilan_gun": 0,
                             "kopukluk": [], "kopukluk_sinif": "YOK"}
    if D.empty:
        return D, bilgi
    if not D.index.is_monotonic_increasing:
        raise BKG2Hata("kesim: tarih artan değil")
    n = len(D)
    bas = 0
    c = D.C.to_numpy(dtype=float)
    if n > 1:
        o = c[1:] / c[:-1]
        sicrama_tum = np.flatnonzero((o >= K["oran_ust"]) | (o <= 1.0 / K["oran_ust"])) + 1   # sıçrama günü (yeni düzeyin ilk kapanışı)
        sinif = [bkg2_kopukluk_sinifla(D, int(k)) for k in sicrama_tum]
        bilgi["kopukluk"] = sinif
        siniflar = {s["sinif"] for s in sinif}
        bilgi["kopukluk_sinif"] = ("BELIRSIZ" if "BELIRSIZ" in siniflar else "KUSUR" if "KUSUR" in siniflar
                                   else "GERCEK" if "GERCEK" in siniflar else "YOK")
        sicrama = np.array([s["gun"] for s in sinif if s["sinif"] == "KUSUR"], dtype=int)   # yalnız KUSUR keser
        gun = np.diff(D.index.values).astype("timedelta64[D]").astype(int)
        bosluk = np.flatnonzero(gun > K["bosluk_gun"]) + 1                                 # boşluk sonrası ilk gün
        aday = []
        if len(sicrama):
            aday.append((int(sicrama[-1]) + 1, f"kopukluk: kapanış oranı {o[sicrama[-1] - 1]:.3g} (KUSUR)"))
        if len(bosluk):
            aday.append((int(bosluk[-1]), f"kopukluk: takvim boşluğu {int(gun[bosluk[-1] - 1])} gün"))
        if aday:
            b, kural = max(aday)
            bas = b
            bilgi["kural"].append(kural)
    if bas < n:
        R = D.iloc[bas:]
        tv = (R.C * R.V).rolling(K["ince_pencere"], min_periods=1).median().to_numpy()
        ust = np.flatnonzero(tv >= K["ince_esik_usd"])
        ilk = int(ust[0]) if len(ust) else len(R)
        if ilk > 0:
            bilgi["kural"].append(f"ince ön ek: {ilk} gün ortanca işlem değeri < {K['ince_esik_usd']:,.0f}")
        bas += ilk
    S = D.iloc[bas:]
    bilgi["bas_once"] = D.index[0]
    bilgi["bas_sonra"] = S.index[0] if len(S) else None
    bilgi["atilan_gun"] = int(bas)
    bilgi["atilan_yil"] = round(((S.index[0] if len(S) else D.index[-1]) - D.index[0]).days / 365.25, 2)
    bilgi["kalan_yil"] = round((D.index[-1] - S.index[0]).days / 365.25, 2) if len(S) else 0.0
    bilgi["uygun"] = bool(len(S) and bilgi["kalan_yil"] >= K["min_yil"] and bilgi["kopukluk_sinif"] != "BELIRSIZ")
    return S, bilgi


def bkg2_tiingo(kod: str, bitis: pd.Timestamp) -> pd.DataFrame:
    """Tiingo günlük düzeltilmiş mumlar (O/H/L/C/V), bas .. bitis (sinyal günü) dahil. Önbellek repo dışında.
    429 (hız sınırı) ya da HTTP hatasında DURUR (BKG2Hata). Sinyal sonrası bar varsa durur."""
    import time
    import urllib.error
    import urllib.parse
    import urllib.request
    A = BKG2_CANLI_AYAR
    bit = pd.Timestamp(bitis).strftime("%Y-%m-%d")
    os.makedirs(A["onbellek"], exist_ok=True)
    yol = os.path.join(A["onbellek"], f"{kod}_{A['bas']}_{bit}.json")
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            ham = json.load(f)
        _bkg2_tiingo_sayac["onbellek"] += 1
    else:
        if _bkg2_tiingo_sayac["istek"]:
            time.sleep(A["bekle_sn"])
        url = A["tiingo_url"].format(kod=urllib.parse.quote(kod.replace(".", "-")), bas=A["bas"], bit=bit)
        _bkg2_tiingo_sayac["istek"] += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=60) as y:
                ham = json.loads(y.read().decode("utf-8"))
        except urllib.error.HTTPError as ex:
            if ex.code == 429:
                raise BKG2Hata("Tiingo hız sınırı (429): duruldu") from ex
            raise BKG2Hata(f"Tiingo HTTP {ex.code}") from ex
        except (urllib.error.URLError, ValueError, OSError) as ex:
            raise BKG2Hata(f"Tiingo isteği başarısız: {ex}") from ex
        if not isinstance(ham, list):
            raise BKG2Hata(f"Tiingo beklenmeyen yanıt türü: {type(ham).__name__}")
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(ham, f)
    if not ham:
        return pd.DataFrame(columns=["O", "H", "L", "C", "V"], dtype=float)
    D = pd.DataFrame({"O": [r.get("adjOpen") for r in ham], "H": [r.get("adjHigh") for r in ham],
                      "L": [r.get("adjLow") for r in ham], "C": [r.get("adjClose") for r in ham],
                      "V": [r.get("adjVolume") for r in ham]},
                     index=pd.DatetimeIndex([pd.Timestamp(r["date"][:10]) for r in ham]), dtype=float)
    D = D[~D.index.duplicated(keep="last")].sort_index()
    assert D.index.max() <= pd.Timestamp(bit), "Tiingo: sinyal günü sonrası bar"
    g = np.isfinite(D).all(axis=1) & (D.H >= D.L) & (D.V > 0)
    return D[g]


def bkg2_kimlik(V: Dict[str, Any], j: int, ti: int, T: pd.DataFrame) -> Dict[str, Any]:
    """Tiingo serisi ile KEŞİF kapanışının ortak günlerdeki günlük log getiri korelasyonu (yanlış şirket / kod değişimi koruması)."""
    K = pd.Series(np.asarray(V["C"][: ti + 1, j], dtype=float), index=V["tarih"][: ti + 1])
    K = K[np.isfinite(K) & (K > 0)]
    B = pd.concat([K.rename("k"), T.C.rename("t")], axis=1, join="inner").dropna()
    r = np.log(B).diff().dropna()
    r = r[np.isfinite(r).all(axis=1)]
    kor = float(r.k.corr(r.t)) if len(r) > 2 else float("nan")
    A = BKG2_CANLI_AYAR
    # oran sabitliği (yalnız rapor): adjClose / KEŞİF kapanışı ortak günlerde sabit mi (temettü düzeltmesi farkı küçük kayma yapar)
    q = (B.t / B.k).to_numpy(dtype=float)
    q = q[np.isfinite(q) & (q > 0)]
    oran = float(q.max() / q.min()) if len(q) else float("nan")
    return {"ortak": int(len(r)), "kor": round(kor, 4),
            "gecti": bool(len(r) >= A["kimlik_ortak"] and np.isfinite(kor) and kor >= A["kimlik_kor"]),
            "oran_max_min": round(oran, 4), "oran_sabit": bool(np.isfinite(oran) and oran <= A["oran_sabit_tavan"])}


def bkg2_ay_once(idx: pd.DatetimeIndex, t_son: pd.Timestamp) -> List[int]:
    """Her mumun sinyal ayından kaç takvim ayı önce olduğu (tam sayı; sinyal ayı = 0)."""
    return [int((t_son.year - t.year) * 12 + (t_son.month - t.month)) for t in idx]


def bkg2_canli_seri(D: pd.DataFrame, t_son: pd.Timestamp) -> Dict[str, Any]:
    """Günlük / haftalık / aylık mumlar; sinyal günü kapanışı = 100, 4 anlamlı basamak (düşük fiyatlı eski dönemde mum basamaklı
    görünmesin); hacim zaman dilimi içinde max = 1000 (tam sayı). Haftalık / aylık her mum kendi ilk ve son GÜNLÜK sırasını taşır
    ('gb', 'gs'; bölge işaretleme üç zaman diliminde aynı yere düşsün). Gerçek tarih çıkmaz: yalnız sıra ve 'ay önce'."""
    if D.empty or D.index[-1] != t_son:
        raise BKG2Hata("seri sinyal gününde bitmiyor")
    olc = 100.0 / float(D.C.iloc[-1])
    ab = BKG2_CANLI_AYAR["anlamli_basamak"]

    def _yuv(x: float) -> float:
        return float(f"{float(x) * olc:.{ab}g}")

    out: Dict[str, Any] = {}
    sira = np.arange(len(D))
    for sik in ("G", "H", "A"):
        T = bkg2_topla(D, sik)
        assert T.index.max() <= t_son, f"{sik}: sinyal sonrası mum"
        assert T.index[-1] == t_son, f"{sik}: son mum sinyal gününde bitmiyor"
        vmax = float(T.V.max()) or 1.0
        out[sik] = {a.lower(): [_yuv(x) for x in T[a].values] for a in ("O", "H", "L", "C")}
        out[sik]["v"] = [int(round(1000.0 * float(x) / vmax)) for x in T.V.values]
        out[sik]["ay"] = bkg2_ay_once(T.index, t_son)
        if sik != "G":
            k = D.index.to_period({"H": "W-SUN", "A": "M"}[sik])
            g = pd.Series(sira, index=D.index).groupby(k, sort=True)
            gb, gs = g.min().to_numpy(), g.max().to_numpy()
            assert len(gb) == len(T) and (D.index[gs] == T.index).all(), f"{sik}: günlük sıra eşlemesi uyuşmuyor"
            out[sik]["gb"] = [int(x) for x in gb]
            out[sik]["gs"] = [int(x) for x in gs]
        assert abs(out[sik]["c"][-1] - 100.0) < 1e-9
    return out


def bkg2_canli_olaylar(V: Dict[str, Any], anahtar_yol: Optional[str] = None) -> List[Dict[str, Any]]:
    """Eski KÖR-48 'kor' sözlüğünden (yalnız olay_id ve tarih okunur) tarih >= tarih_min, küçük numaradan başlayarak; Tiingo'da
    sinyalden önce >= min_yil yıl verisi olan ve kimlik doğrulamasını geçen ilk olay_say olay."""
    A = BKG2_CANLI_AYAR
    try:
        with open(anahtar_yol or BKG2_AYAR["anahtar"], encoding="utf-8") as f:
            kor = json.load(f)["kor"]
    except (OSError, ValueError, KeyError) as ex:
        raise BKG2Hata(f"anahtar okunamadı: {ex}") from ex
    tmin = pd.Timestamp(A["tarih_min"])
    adaylar = sorted((int(n), kor[n]["olay_id"], pd.Timestamp(kor[n]["tarih"])) for n in kor)
    O = V["olaylar"]
    secilen, elenen = [], []
    for n, oid, t in adaylar:
        if t < tmin:
            continue
        if len(secilen) >= A["olay_say"]:
            break
        r = O[O.olay_id == oid]
        if len(r) != 1:
            elenen.append({"eski": n, "neden": f"olay tablosunda {len(r)} satır"})
            continue
        j, ti, sem = int(r.j.iloc[0]), int(r.t_i.iloc[0]), str(r.sembol.iloc[0])
        if V["tarih"][ti] != t or V["sembol"][j] != sem:
            elenen.append({"eski": n, "neden": "t_i / j uyuşmuyor"})
            continue
        T = bkg2_tiingo(sem, t)
        if T.empty or T.index[-1] != t:
            elenen.append({"eski": n, "neden": "Tiingo'da sinyal günü yok / boş"})
            continue
        yil_once = (t - T.index[0]).days / 365.25
        T, kes = bkg2_kesim(T)
        if kes["kural"]:
            bkg2log.info("kesim: eski #%s, %.1f yıl atıldı (%s); kalan %.1f yıl", n, kes["atilan_yil"], "; ".join(kes["kural"]),
                         kes["kalan_yil"])
        if not kes["uygun"]:
            elenen.append({"eski": n, "neden": f"kesim sonrası geçmiş {kes['kalan_yil']:.1f} yıl < {BKG2_KESIM_AYAR['min_yil']:g}"})
            continue
        yil = (t - T.index[0]).days / 365.25
        if yil < A["min_yil"]:
            elenen.append({"eski": n, "neden": f"geçmiş {yil:.1f} yıl < {A['min_yil']} (kesim öncesi {yil_once:.1f})"})
            continue
        kim = bkg2_kimlik(V, j, ti, T)
        if not kim["gecti"]:
            elenen.append({"eski": n, "neden": f"uyuşmuyor (kor {kim['kor']}, ortak {kim['ortak']})"})
            continue
        if not kim["oran_sabit"]:
            bkg2log.warning("eski #%s: Tiingo / KEŞİF kapanış oranı sabit değil (max/min %.4f; yalnız rapor)", n, kim["oran_max_min"])
        secilen.append({"eski": n, "j": j, "ti": ti, "D": T, "t": t, "yil": round(yil, 1), "yil_once": round(yil_once, 1),
                        "kesim": [k for k in kes["kural"]], "kimlik": kim, "_yasak": [sem, oid]})
    for e in elenen:
        bkg2log.info("elendi: eski #%s (%s)", e["eski"], e["neden"])
    if len(secilen) < A["olay_say"]:
        raise BKG2Hata(f"yalnız {len(secilen)} olay uygun")
    return secilen + [{"_elenen": elenen}]


def bkg2_canli_html(olaylar: List[Dict[str, Any]], yol: str, baslik: str = "Kör Grafik Örneği") -> Dict[str, Any]:
    """Tek dosya canlı grafik sayfası (lightweight-charts 4.2.3, CDN). olaylar: her biri {'seri': bkg2_canli_seri çıktısı}.
    Sayfada sembol / olay_id / tarih / gerçek fiyat yok; zaman ekseni göreli ('-14 ay')."""
    A = BKG2_CANLI_AYAR
    veri = {"set": A["set_kimlik"], "acilis": A["acilis_mum"], "sag": A["sag_bosluk_mum"],
            "olay": [o["seri"] for o in olaylar]}
    js_veri = json.dumps(veri, separators=(",", ":"), ensure_ascii=True)
    if "</" in js_veri:
        raise BKG2Hata("veri içinde '</' var")
    h = _BKG2_HTML.replace("__BASLIK__", baslik).replace("__LWC__", A["lwc"]).replace("__VERI__", js_veri)
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(h)
    return {"yol": yol, "bayt": len(h.encode("utf-8")), "olay": len(olaylar)}


def bkg2_html_denetim(yol: str, yasak: List[str]) -> Dict[str, Any]:
    """HTML baytlarında yasak metin (sembol: tam sözcük; olay_id; tarih) ve YYYY-MM-DD / 'sinif' araması."""
    import re
    with open(yol, "rb") as f:
        b = f.read()
    s = b.decode("utf-8")
    bul = []
    for y in yasak:
        if y and re.search(r"(?<![A-Za-z0-9])" + re.escape(y) + r"(?![A-Za-z0-9])", s):
            bul.append(y)
    tarih = re.findall(r"(?:19|20)\d\d-\d\d-\d\d", s)
    sinif = "sinif" in s.lower()
    r60 = "r60" in s.lower()
    tiingo = "tiingo" in s.lower()
    if bul or tarih or sinif or r60 or tiingo:
        raise BKG2Hata(f"HTML sızıntı: yasak {len(bul)}, tarih {tarih[:3]}, sinif {sinif}, r60 {r60}, tiingo {tiingo}")
    return {"bayt": len(b), "yasak_aranan": len(yasak), "bulunan": 0, "tarih_kalibi": 0, "sinif": 0, "r60": 0, "tiingo": 0}


def bkg2_kesim_dogrula(tohum: int = 20261203) -> Dict[str, Any]:
    """Sentetik sınama (assert): 30 katlık tek günlük sıçrama, başta 200 günlük hacimsiz dönem, 45 günlük boşluk ve ikisi birlikte;
    sıradan seride (en büyük günlük oran 2,5) hiçbir şey kesilmez. Ayrıca önbellekteki bütün Tiingo serilerinde kural sayımı."""
    rng = np.random.default_rng(tohum)
    n = 1500
    idx = pd.bdate_range("2001-01-01", periods=n)

    def seri(c: np.ndarray, v: np.ndarray, ix: pd.DatetimeIndex = idx) -> pd.DataFrame:
        return pd.DataFrame({"O": c, "H": c * 1.01, "L": c * 0.99, "C": c, "V": v}, index=ix)

    def yuru(oyn: float = 0.02) -> np.ndarray:
        return 20.0 * np.exp(np.cumsum(rng.normal(0, oyn, n)))

    s: Dict[str, Any] = {}
    # (1) sıradan seri: en büyük günlük oran tam 2,5 (eşiğin altında), hacim baştan yeterli -> kesim yok
    c = yuru()
    c[700:] = c[700:] / c[700] * c[699] * 2.5
    v = np.full(n, 1e5)
    oran_max = float(np.max(np.maximum(c[1:] / c[:-1], c[:-1] / c[1:])))
    S, b = bkg2_kesim(seri(c, v))
    assert 2.4 < oran_max <= 2.5 + 1e-9 and len(S) == n and not b["kural"], f"sıradan seri kesildi: {b}"
    s["sirada"] = {"oran_max": round(oran_max, 3), "atilan_gun": b["atilan_gun"]}
    # (2) yalnız sıçrama: gün 900'de kapanış 30 kat -> geçmiş gün 901'den
    c = yuru()
    c[900:] *= 30.0
    S, b = bkg2_kesim(seri(c, v))
    assert b["atilan_gun"] == 901 and S.index[0] == idx[901] and len(b["kural"]) == 1, f"sıçrama yanlış kesildi: {b}"
    s["sicrama"] = {"atilan_gun": b["atilan_gun"], "kural": b["kural"]}
    # (2b) ters yönde 1/30 (ters bölünme sonrası düzeltilmemiş düşüş benzeri) -> aynı
    c = yuru()
    c[900:] /= 30.0
    S, b = bkg2_kesim(seri(c, v))
    assert b["atilan_gun"] == 901, f"1/30 sıçrama yanlış kesildi: {b}"
    # (3) yalnız ince ön ek: ilk 200 gün işlem değeri ~ 100 USD -> geçmiş, 60 günlük ortancanın 50.000'i ilk geçtiği günden
    c = yuru()
    v = np.full(n, 1e5)
    v[:200] = 100.0 / c[:200]
    tv = pd.Series(c * v).rolling(60, min_periods=1).median().to_numpy()
    beklenen = int(np.flatnonzero(tv >= 5e4)[0])
    S, b = bkg2_kesim(seri(c, v))
    assert 200 <= beklenen <= 231 and b["atilan_gun"] == beklenen and len(b["kural"]) == 1, f"ince ön ek yanlış: {b}, beklenen {beklenen}"
    s["ince"] = {"atilan_gun": b["atilan_gun"], "kural": b["kural"]}
    # (3b) ortadaki ince dönem atılmaz
    v2 = np.full(n, 1e5)
    v2[600:800] = 1.0
    S, b = bkg2_kesim(seri(c, v2))
    assert b["atilan_gun"] == 0 and not b["kural"], f"ortadaki ince dönem kesildi: {b}"
    # (4) ikisi birlikte: hacimsiz baş 0-299 ve gün 100'de 30 kat sıçrama -> önce 101'den, sonra ince ön ek (~gün 330)
    c = yuru()
    c[100:] *= 30.0
    v = np.full(n, 1e5)
    v[:300] = 100.0 / c[:300]
    S, b = bkg2_kesim(seri(c, v))
    tv = pd.Series(c[101:] * v[101:]).rolling(60, min_periods=1).median().to_numpy()
    beklenen = 101 + int(np.flatnonzero(tv >= 5e4)[0])
    assert b["atilan_gun"] == beklenen and 300 <= beklenen <= 331 and len(b["kural"]) == 2, f"birlikte yanlış: {b}, beklenen {beklenen}"
    s["birlikte"] = {"atilan_gun": b["atilan_gun"], "kural": b["kural"]}
    # (4b) sıçrama hacimsiz dönemden SONRA: sıçrama kuralı tek başına keser, ince ön ek kalmaz
    c = yuru()
    c[400:] *= 30.0
    v = np.full(n, 1e5)
    v[:200] = 100.0 / c[:200]
    S, b = bkg2_kesim(seri(c, v))
    assert b["atilan_gun"] == 401 and len(b["kural"]) == 1, f"sıçrama sonrası yanlış: {b}"
    # (5) takvim boşluğu 45 gün (gün 500'den sonra) -> geçmiş boşluk sonrası ilk günden
    ix = idx.copy()
    ix = pd.DatetimeIndex(list(idx[:500]) + list(idx[500:] + pd.Timedelta(days=45)))
    c = yuru()
    S, b = bkg2_kesim(seri(c, np.full(n, 1e5), ix))
    assert b["atilan_gun"] == 500 and S.index[0] == ix[500], f"boşluk yanlış: {b}"
    s["bosluk"] = {"atilan_gun": b["atilan_gun"], "kural": b["kural"]}
    # (6) kısa kalan: kesim sonrası < 3 yıl -> uygun değil
    c = yuru()
    c[n - 300:] *= 30.0
    S, b = bkg2_kesim(seri(c, np.full(n, 1e5)))
    assert not b["uygun"], f"kısa kalan seri uygun sayıldı: {b}"
    s["kisa"] = {"kalan_yil": b["kalan_yil"], "uygun": b["uygun"]}
    # önbellek taraması (sayım; sembol yazılmaz)
    import glob
    say = {"seri": 0, "kopukluk": 0, "ince_on_ek": 0, "uygun_degil": 0, "atilan_yil": []}
    for yol in sorted(glob.glob(os.path.join(BKG2_CANLI_AYAR["onbellek"], "*.json"))):
        try:
            with open(yol, encoding="utf-8") as f:
                ham = json.load(f)
        except (OSError, ValueError) as ex:
            raise BKG2Hata(f"önbellek okunamadı: {ex}") from ex
        if not ham:
            continue
        D = pd.DataFrame({"O": [r.get("adjOpen") for r in ham], "H": [r.get("adjHigh") for r in ham],
                          "L": [r.get("adjLow") for r in ham], "C": [r.get("adjClose") for r in ham],
                          "V": [r.get("adjVolume") for r in ham]},
                         index=pd.DatetimeIndex([pd.Timestamp(r["date"][:10]) for r in ham]), dtype=float)
        D = D[~D.index.duplicated(keep="last")].sort_index()
        D = D[np.isfinite(D).all(axis=1) & (D.H >= D.L) & (D.V > 0)]
        _, b = bkg2_kesim(D)
        say["seri"] += 1
        say["kopukluk"] += any(k.startswith("kopukluk") for k in b["kural"])
        say["ince_on_ek"] += any(k.startswith("ince") for k in b["kural"])
        say["uygun_degil"] += not b["uygun"]
        say["atilan_yil"].append(b["atilan_yil"])
    s["onbellek"] = say
    return s


def bkg2_ornek_canli() -> Dict[str, Any]:
    """Biçim örneği (prova): 3 olay, tek canlı HTML."""
    V = bkg2_veri()
    sec = bkg2_canli_olaylar(V)
    elenen = sec.pop()["_elenen"]
    yasak: List[str] = []
    oz: Dict[str, Any] = {"olay": [], "elenen": elenen}
    for o in sec:
        o["seri"] = bkg2_canli_seri(o["D"], o["t"])
        t = o["t"]
        yasak += o.pop("_yasak") + [t.strftime("%Y-%m-%d"), t.strftime("%Y%m%d"), t.strftime("%d.%m.%Y")]
        oz["olay"].append({"eski": o["eski"], "yil_once": o["yil_once"], "yil": o["yil"], "kesim": o["kesim"], "kimlik": o["kimlik"],
                           "mum": {k: len(v["c"]) for k, v in o["seri"].items()}})
    oz["html"] = bkg2_canli_html(sec, BKG2_CANLI_AYAR["cikti"])
    oz["denetim"] = bkg2_html_denetim(BKG2_CANLI_AYAR["cikti"], yasak)
    oz["tiingo"] = dict(_bkg2_tiingo_sayac)
    bkg2log.info("canlı örnek yazıldı: %s (%d bayt)", oz["html"]["yol"], oz["html"]["bayt"])
    return oz


_BKG2_HTML = r"""<title>__BASLIK__</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Yerleşim: tek sütun, telefon önce; üstte gezinme, ortada büyük grafik, altta kontroller ve işaretler */
:root{
  --zemin:#f6f7f5; --yuzey:#ffffff; --yazi:#1d2321; --soluk:#66706b; --cizgi:#dfe3e0;
  --vurgu:#1f4e9c; --yuk:#1a9850; --dus:#d73027; --hyuk:rgba(26,152,80,.35); --hdus:rgba(215,48,39,.35);
  --ema50:#f28e2b; --ema200:#1f4e9c; --bb:#7b3294; --izgara:rgba(0,0,0,.06); --yuz:#444b48;
  --sec-zemin:#1d2321; --sec-yazi:#ffffff;
  --b-dus:rgba(215,48,39,.18); --b-yuk:rgba(26,152,80,.18); --b-bel:rgba(102,112,107,.20); --b-cizgi:#1d2321;
  --b-kenar-dus:rgba(215,48,39,.55); --b-kenar-yuk:rgba(26,152,80,.55); --b-kenar-bel:rgba(102,112,107,.55);
  --isk-vurgu:#c26a00; --isk-yazi:#ffffff; --renkli-yazi:#ffffff; --rozet-zemin:#1d2321; --rozet-yazi:#ffffff;
  --yazi-f:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --zemin:#111413; --yuzey:#181c1a; --yazi:#e7ebe9; --soluk:#98a29d; --cizgi:#2b322f;
  --vurgu:#7aa7f0; --yuk:#3cc46f; --dus:#f0605a; --hyuk:rgba(60,196,111,.35); --hdus:rgba(240,96,90,.35);
  --ema50:#f5a35a; --ema200:#7aa7f0; --bb:#c08ae0; --izgara:rgba(255,255,255,.06); --yuz:#b9c2be;
  --sec-zemin:#e7ebe9; --sec-yazi:#111413;
  --b-dus:rgba(240,96,90,.22); --b-yuk:rgba(60,196,111,.20); --b-bel:rgba(152,162,157,.20); --b-cizgi:#e7ebe9;
  --b-kenar-dus:rgba(240,96,90,.6); --b-kenar-yuk:rgba(60,196,111,.6); --b-kenar-bel:rgba(152,162,157,.6);
  --isk-vurgu:#f0a040; --isk-yazi:#111413; --renkli-yazi:#ffffff; --rozet-zemin:#e7ebe9; --rozet-yazi:#111413; color-scheme:dark}}
:root[data-theme="dark"]{
  --zemin:#111413; --yuzey:#181c1a; --yazi:#e7ebe9; --soluk:#98a29d; --cizgi:#2b322f;
  --vurgu:#7aa7f0; --yuk:#3cc46f; --dus:#f0605a; --hyuk:rgba(60,196,111,.35); --hdus:rgba(240,96,90,.35);
  --ema50:#f5a35a; --ema200:#7aa7f0; --bb:#c08ae0; --izgara:rgba(255,255,255,.06); --yuz:#b9c2be;
  --sec-zemin:#e7ebe9; --sec-yazi:#111413;
  --b-dus:rgba(240,96,90,.22); --b-yuk:rgba(60,196,111,.20); --b-bel:rgba(152,162,157,.20); --b-cizgi:#e7ebe9;
  --b-kenar-dus:rgba(240,96,90,.6); --b-kenar-yuk:rgba(60,196,111,.6); --b-kenar-bel:rgba(152,162,157,.6);
  --isk-vurgu:#f0a040; --isk-yazi:#111413; --renkli-yazi:#ffffff; --rozet-zemin:#e7ebe9; --rozet-yazi:#111413; color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{background:var(--zemin);color:var(--yazi);font-family:var(--yazi-f);font-size:15px;overflow-x:hidden}
.sar{max-width:900px;margin:0 auto;display:flex;flex-direction:column;gap:10px;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));
  padding-block:10px 28px}
.ust{display:flex;align-items:center;justify-content:space-between;gap:8px}
.ust h1{font-size:19px;margin:0;font-variant-numeric:tabular-nums;text-wrap:balance}
.durum{font-size:13px;color:var(--soluk);min-height:1em}
.not{font-size:13px;color:var(--soluk);margin:0;line-height:1.4}
button{font:inherit;min-height:44px;min-width:44px;padding:0 12px;border-radius:10px;border:1px solid var(--cizgi);
  background:var(--yuzey);color:var(--yazi);cursor:pointer;touch-action:manipulation}
button:focus-visible{outline:2px solid var(--vurgu);outline-offset:2px}
button[aria-pressed="true"]{background:var(--sec-zemin);color:var(--sec-yazi);border-color:var(--sec-zemin)}
button:disabled{opacity:.35;cursor:not-allowed}
.gez{font-size:24px;line-height:1;width:52px}
#grafik{height:60vh;min-height:300px;width:100%;border:1px solid var(--cizgi);border-radius:10px;overflow:hidden;
  background:var(--yuzey);position:relative}
.sira{display:flex;flex-wrap:wrap;gap:8px}
.sira > button{flex:1 1 0;min-width:0;padding:0 6px}
.etiket{font-size:12px;color:var(--soluk);letter-spacing:.04em;text-transform:uppercase;margin:4px 0 -2px}
.isaret > button{font-weight:600}
.isaret > button[data-i="✗"][aria-pressed="true"]{background:var(--dus);border-color:var(--dus);color:var(--renkli-yazi)}
.isaret > button[data-i="?"][aria-pressed="true"]{background:var(--soluk);border-color:var(--soluk);color:var(--renkli-yazi)}
.isaret > button[data-i="✓"][aria-pressed="true"]{background:var(--yuk);border-color:var(--yuk);color:var(--renkli-yazi)}
.lejant{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:var(--soluk)}
.lejant i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:4px;border-radius:2px}
textarea{width:100%;min-height:96px;font:14px ui-monospace,Menlo,Consolas,monospace;background:var(--yuzey);color:var(--yazi);
  border:1px solid var(--cizgi);border-radius:10px;padding:8px;resize:vertical}
.yanit{display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--cizgi);padding-top:12px;margin-top:4px}
.yanit h2{font-size:16px;margin:0}
/* bölge işaretleme */
#grafik.isk{border-color:var(--isk-vurgu);box-shadow:0 0 0 2px var(--isk-vurgu)}
#bolge-ac{font-weight:600}
#bolge-ac[aria-pressed="true"]{background:var(--isk-vurgu);border-color:var(--isk-vurgu);color:var(--isk-yazi)}
.katman{position:absolute;left:0;top:0;pointer-events:none;overflow:hidden;z-index:3}
.bant{position:absolute;top:0;bottom:0;border-left:1px solid;border-right:1px solid}
.bant.dus{background:var(--b-dus);border-color:var(--b-kenar-dus)}
.bant.yuk{background:var(--b-yuk);border-color:var(--b-kenar-yuk)}
.bant.bel{background:var(--b-bel);border-color:var(--b-kenar-bel)}
.dikey{position:absolute;top:0;bottom:0;width:0;border-left:1.5px dashed var(--b-cizgi)}
.ipucu{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:14px;padding:6px 6px 6px 12px;
  border:1px solid var(--isk-vurgu);border-radius:10px;background:var(--yuzey)}
.etsec{display:flex;flex-direction:column;gap:8px;padding:10px;border:1px solid var(--isk-vurgu);border-radius:10px;background:var(--yuzey)}
.etsec .etiket{margin:0}
.etiketler{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.etiketler button{min-height:56px;font-weight:600;line-height:1.2;padding:6px 8px;text-wrap:balance}
.etiketler button[data-e="b"]{grid-column:1 / -1}
.etiketler .e-dus{border-color:var(--b-kenar-dus);background:var(--b-dus);color:var(--yazi)}
.etiketler .e-yuk{border-color:var(--b-kenar-yuk);background:var(--b-yuk);color:var(--yazi)}
.etiketler .e-bel{border-color:var(--b-kenar-bel);background:var(--b-bel);color:var(--yazi)}
.bolgeler{display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--cizgi);padding-top:12px;margin-top:4px}
.bolgeler h2{font-size:16px;margin:0}
#blist{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
#blist li{display:flex;align-items:center;gap:10px;border:1px solid var(--cizgi);border-radius:10px;padding:6px 6px 6px 10px;background:var(--yuzey)}
.bnokta{flex:0 0 12px;height:28px;border-radius:4px;border:1px solid}
.bnokta.dus{background:var(--b-dus);border-color:var(--b-kenar-dus)}
.bnokta.yuk{background:var(--b-yuk);border-color:var(--b-kenar-yuk)}
.bnokta.bel{background:var(--b-bel);border-color:var(--b-kenar-bel)}
.bmetin{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}
.bmetin b{font-size:14px}
.bmetin span{font-size:12px;color:var(--soluk)}
.bmetin .rozet{align-self:flex-start;font-size:11px;font-weight:700;letter-spacing:.03em;color:var(--rozet-yazi);
  background:var(--rozet-zemin);border-radius:6px;padding:2px 6px}
</style>
<div class="sar">
  <div class="ust">
    <button id="geri" class="gez" aria-label="Önceki grafik">‹</button>
    <div style="text-align:center;min-width:0">
      <h1 id="sayac">Grafik 1 / 1</h1>
      <div class="durum" id="durum">işaret yok</div>
    </div>
    <button id="ileri" class="gez" aria-label="Sonraki grafik">›</button>
  </div>
  <p class="not">ÖRNEK (prova; test değil). Sonrası yok. Kaydır, yakınlaştır; gördüğün bölgeyi işaretle.</p>
  <div id="grafik" role="img" aria-label="Mum grafiği; son mum sinyal günü, kapanış 100"></div>
  <div class="lejant" id="lejant"></div>
  <div class="sira"><button id="bolge-ac" aria-pressed="false">Bölge işaretle</button></div>
  <div class="ipucu" id="bipucu" hidden><span id="bipucu-yazi">Bölgenin BAŞ mumuna dokun.</span><button id="bvazgec">Vazgeç</button></div>
  <div class="etsec" id="etsec" hidden>
    <div class="etiket" id="etsec-baslik">Bu bölge ne?</div>
    <div class="etiketler">
      <button data-e="dA" class="e-dus">Düşer: aşağı eğim</button><button data-e="dT" class="e-dus">Düşer: tavan savunması</button>
      <button data-e="yT" class="e-yuk">Yükselir: taban savunması</button><button data-e="yB" class="e-yuk">Yükselir: başka</button>
      <button data-e="b" class="e-bel">Belirsiz</button>
    </div>
    <button id="evazgec">Vazgeç</button>
  </div>
  <div class="sira" id="zd">
    <button id="zd-G" data-z="G">Günlük</button><button id="zd-H" data-z="H">Haftalık</button><button id="zd-A" data-z="A">Aylık</button>
  </div>
  <div class="sira">
    <button id="olcek">Doğrusal</button><button id="tumu">Tümünü göster</button><button id="son">Son 120 mum</button>
  </div>
  <div class="sira" id="gst">
    <button id="g-ema50" data-g="ema50">EMA50</button><button id="g-ema200" data-g="ema200">EMA200</button><button id="g-bb" data-g="bb">Bollinger</button>
  </div>
  <div class="etiket">İşaretin</div>
  <div class="sira isaret" id="isr">
    <button id="i-x" data-i="✗">✗ Olmaz</button><button id="i-q" data-i="?">? Kararsız</button><button id="i-v" data-i="✓">✓ Yükselir</button>
  </div>
  <div class="bolgeler">
    <h2>Bölgelerim</h2>
    <ul id="blist"></ul>
    <p class="not" id="bbos">Bu grafikte bölge yok. [Bölge işaretle] ile baş ve son mumuna dokun.</p>
  </div>
  <div class="yanit">
    <h2>Yanıtlarım</h2>
    <textarea id="yanitlar" readonly aria-label="Yanıtlarım"></textarea>
    <button id="kopyala">Yanıtları kopyala</button>
    <div class="durum" id="kdurum"></div>
  </div>
</div>
<script id="veri" type="application/json">__VERI__</script>
<script src="__LWC__"></script>
<script>
(function(){
"use strict";
var V=JSON.parse(document.getElementById("veri").textContent);
var N=V.olay.length, KEY="korgrafik:"+V.set;
var st={i:0,z:"G",log:false,g:{ema50:true,ema200:true,bb:false},isr:{},bolge:{}};
function oku(k){try{return localStorage.getItem(k)}catch(e){return null}}
function yaz(k,v){try{localStorage.setItem(k,v)}catch(e){}}
try{var s=JSON.parse(oku(KEY)||"null");if(s&&typeof s==="object"){if(s.isr)st.isr=s.isr;if(typeof s.i==="number"&&s.i>=0&&s.i<N)st.i=s.i;
  if(s.z&&"GHA".indexOf(s.z)>=0)st.z=s.z;if(typeof s.log==="boolean")st.log=s.log;if(s.g)for(var k in st.g)if(typeof s.g[k]==="boolean")st.g[k]=s.g[k];
  if(s.bolge&&typeof s.bolge==="object")for(var bk in s.bolge){var gn=parseInt(bk,10);if(!(gn>=1&&gn<=N)||!Array.isArray(s.bolge[bk]))continue;
    var nG=V.olay[gn-1].G.c.length;st.bolge[bk]=s.bolge[bk].filter(function(B){return B&&typeof B.b==="number"&&typeof B.s==="number"&&
      B.b>=0&&B.s<nG&&B.b<=B.s&&typeof B.e==="string"&&"GHA".indexOf(B.z)>=0&&B.z.length===1})}}}catch(e){}
function sakla(){yaz(KEY,JSON.stringify(st))}
var $=function(id){return document.getElementById(id)};
if(typeof LightweightCharts==="undefined"){$("grafik").textContent="Grafik kütüphanesi yüklenemedi; bağlantıyı denetleyip sayfayı yenile.";return;}
function tok(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
/* sahte zaman: sinyal ayı = 2200-01; ay önce k -> (2200-01) - k ay; ay içinde sıra = gün. Gerçek tarih yok. */
function sahte(ay,sira){return Date.UTC(2200,-ay,1+sira)/1000}
function ayOnce(t){var d=new Date(t*1000);return (2200-d.getUTCFullYear())*12-d.getUTCMonth()}
function ayYazi(a){if(a<=0)return "sinyal ayı";if(a<12)return "-"+a+" ay";var y=Math.floor(a/12),m=a%12;return "-"+y+" yıl"+(m?" "+m+" ay":"")}
var zIdx=new Map(), zN=0;
function fiyat(p){if(!(p>=0))return "";return p>=1000?p.toFixed(0):p>=100?p.toFixed(1):p>0?p.toPrecision(4):"0"}
var FMT={type:"price",precision:4,minMove:0.0001};
var ch=LightweightCharts.createChart($("grafik"),{autoSize:true,
  layout:{background:{type:"solid",color:tok("--yuzey")},textColor:tok("--yuz"),fontSize:12},
  grid:{vertLines:{color:tok("--izgara")},horzLines:{color:tok("--izgara")}},
  rightPriceScale:{borderColor:tok("--cizgi"),scaleMargins:{top:0.06,bottom:0.22}},
  timeScale:{borderColor:tok("--cizgi"),rightOffset:V.sag,barSpacing:8,minBarSpacing:0.3,
    tickMarkFormatter:function(t,tip){var a=ayOnce(t);if(tip===0){return a<=0?"0":"-"+Math.round(a/12)+" yıl"}if(tip===1){return a<=0?"0":"-"+a+" ay"}return ""}},
  localization:{locale:"tr-TR",priceFormatter:fiyat,
    timeFormatter:function(t){var i=zIdx.get(t);var a=ayOnce(t);return ayYazi(a)+(i!==undefined?" · "+(zN-1-i)+" mum önce":"")}},
  crosshair:{mode:0},
  handleScroll:{mouseWheel:true,pressedMouseMove:true,horzTouchDrag:true,vertTouchDrag:false},
  handleScale:{mouseWheel:true,pinch:true,axisPressedMouseMove:true,axisDoubleClickReset:true}});
var sMum=ch.addCandlestickSeries({borderVisible:false,priceLineVisible:false,lastValueVisible:true,priceFormat:FMT});
var sHac=ch.addHistogramSeries({priceScaleId:"hacim",priceFormat:{type:"volume"},priceLineVisible:false,lastValueVisible:false});
ch.priceScale("hacim").applyOptions({scaleMargins:{top:0.8,bottom:0}});
function cizgi(){return ch.addLineSeries({lineWidth:2,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,priceFormat:FMT})}
var sE50=cizgi(),sE200=cizgi(),sBu=cizgi(),sBo=cizgi(),sBa=cizgi();
[sBu,sBa].forEach(function(s){s.applyOptions({lineWidth:1,lineStyle:2})});sBo.applyOptions({lineWidth:1});
var cizgi100=null;
function renkle(){
  ch.applyOptions({layout:{background:{type:"solid",color:tok("--yuzey")},textColor:tok("--yuz")},
    grid:{vertLines:{color:tok("--izgara")},horzLines:{color:tok("--izgara")}},
    rightPriceScale:{borderColor:tok("--cizgi")},timeScale:{borderColor:tok("--cizgi")}});
  sMum.applyOptions({upColor:tok("--yuk"),downColor:tok("--dus"),wickUpColor:tok("--yuk"),wickDownColor:tok("--dus")});
  sE50.applyOptions({color:tok("--ema50")});sE200.applyOptions({color:tok("--ema200")});
  [sBu,sBo,sBa].forEach(function(s){s.applyOptions({color:tok("--bb")})});
  if(cizgi100)sMum.removePriceLine(cizgi100);
  cizgi100=sMum.createPriceLine({price:100,color:tok("--soluk"),lineWidth:1,lineStyle:1,axisLabelVisible:false,title:""});
  $("lejant").innerHTML='<span><i style="background:'+tok("--ema50")+'"></i>EMA50</span><span><i style="background:'+tok("--ema200")+'"></i>EMA200</span><span><i style="background:'+tok("--bb")+'"></i>Bollinger (20, 2)</span><span>Son kapanış = 100</span>';
}
function ema(c,m){if(c.length<m)return null;var k=2/(m+1),e=c[0],o=new Array(c.length);for(var i=0;i<c.length;i++){e=i?c[i]*k+e*(1-k):c[0];o[i]=i<m-1?null:e}return o}
function bb(c,n,s){var u=[],o=[],a=[];for(var i=0;i<c.length;i++){if(i<n-1){u.push(null);o.push(null);a.push(null);continue}
  var t=0,q=0;for(var j=i-n+1;j<=i;j++){t+=c[j];q+=c[j]*c[j]}var m=t/n,sd=Math.sqrt(Math.max(0,q/n-m*m));o.push(m);u.push(m+s*sd);a.push(m-s*sd)}return {u:u,o:o,a:a}}
function hazirla(S){var n=S.c.length,t=new Array(n),sira=0;for(var i=0;i<n;i++){sira=(i>0&&S.ay[i]===S.ay[i-1])?sira+1:0;t[i]=sahte(S.ay[i],sira)}return t}
function cizgiVeri(t,x){var o=[];if(!x)return o;for(var i=0;i<t.length;i++)if(x[i]!==null)o.push({time:t[i],value:x[i]});return o}
var ind={};
function goster(acilis){
  var S=V.olay[st.i][st.z],t=hazirla(S),n=S.c.length;
  zIdx=new Map();for(var i=0;i<n;i++)zIdx.set(t[i],i);zN=n;
  var up=tok("--hyuk"),dn=tok("--hdus"),m=[],h=[];
  for(i=0;i<n;i++){m.push({time:t[i],open:S.o[i],high:S.h[i],low:S.l[i],close:S.c[i]});
    h.push({time:t[i],value:S.v[i],color:S.c[i]>=S.o[i]?up:dn})}
  sMum.setData(m);sHac.setData(h);
  ind={ema50:ema(S.c,50),ema200:ema(S.c,200)};var b=bb(S.c,20,2);ind.bb=S.c.length>=20?b:null;
  sE50.setData(st.g.ema50&&ind.ema50?cizgiVeri(t,ind.ema50):[]);
  sE200.setData(st.g.ema200&&ind.ema200?cizgiVeri(t,ind.ema200):[]);
  var bon=st.g.bb&&ind.bb;sBu.setData(bon?cizgiVeri(t,b.u):[]);sBo.setData(bon?cizgiVeri(t,b.o):[]);sBa.setData(bon?cizgiVeri(t,b.a):[]);
  ch.priceScale("right").applyOptions({mode:st.log?1:0});
  eslem(S);
  if(acilis)sonGoster();
  arayuz();
  ciz();
}
function sonGoster(){var n=zN;ch.timeScale().setVisibleLogicalRange({from:Math.max(-0.5,n-V.acilis),to:n-1+V.sag})}
function arayuz(){
  $("sayac").textContent="Grafik "+(st.i+1)+" / "+N;
  $("geri").disabled=st.i===0;$("ileri").disabled=st.i===N-1;
  ["G","H","A"].forEach(function(z){$("zd-"+z).setAttribute("aria-pressed",String(st.z===z))});
  $("olcek").textContent=st.log?"Log":"Doğrusal";$("olcek").setAttribute("aria-pressed",String(st.log));
  ["ema50","ema200","bb"].forEach(function(g){var b=$("g-"+g);b.disabled=!ind[g];b.setAttribute("aria-pressed",String(!!(st.g[g]&&ind[g])));
    b.title=ind[g]?"":"Bu zaman diliminde yeterli mum yok"});
  var cur=st.isr[String(st.i+1)]||"";
  Array.prototype.forEach.call(document.querySelectorAll("#isr button"),function(b){b.setAttribute("aria-pressed",String(b.dataset.i===cur))});
  $("durum").textContent=cur?("işaretin: "+cur):"işaret yok";
  var sat=[];for(var k=1;k<=N;k++){if(st.isr[String(k)])sat.push(k+"|"+st.isr[String(k)]);
    (st.bolge[String(k)]||[]).forEach(function(B){sat.push(k+"|bölge|"+B.z+"|"+B.b+"-"+B.s+"|"+(ETK[B.e]||ETK.b).ad+(sonMu(k-1,B)?"|son":""))})}
  $("yanitlar").value=sat.join("\n");
  liste();
}
/* ---- bölge işaretleme: Cemal grafikte kendisi seçer; bölge GÜNLÜK mum sırasıyla (baş, son) saklanır ---- */
var ETK={dA:{ad:"düşer: aşağı eğim",s:"dus"},dT:{ad:"düşer: tavan savunması",s:"dus"},yT:{ad:"yükselir: taban savunması",s:"yuk"},
  yB:{ad:"yükselir: başka",s:"yuk"},b:{ad:"belirsiz",s:"bel"}};
var ZAD={G:"Günlük",H:"Haftalık",A:"Aylık"};
var isk={acik:false,bas:null,z:null,aday:null};
var gb=null,gs=null,gun2bar=null;
function eslem(S){var n=S.c.length,nG=V.olay[st.i].G.c.length,i,d;
  if(S.gb){gb=S.gb;gs=S.gs}else{gb=new Array(n);for(i=0;i<n;i++)gb[i]=i;gs=gb}
  gun2bar=new Int32Array(nG);for(i=0;i<n;i++)for(d=gb[i];d<=gs[i];d++)gun2bar[d]=i}
function sonMu(oi,B){return B.s>=V.olay[oi].G.c.length-5}
var kat=document.createElement("div");kat.className="katman";kat.setAttribute("aria-hidden","true");$("grafik").appendChild(kat);
function ciz(){
  kat.textContent="";var ts=ch.timeScale(),w=ts.width(),h=$("grafik").clientHeight-ts.height();
  if(!(w>0)||!(h>0)||!gun2bar)return;kat.style.width=w+"px";kat.style.height=h+"px";
  function x(k){return ts.logicalToCoordinate(k)}
  var a0=x(0),a1=x(1),sp=(a0!==null&&a1!==null)?Math.abs(a1-a0):6;
  (st.bolge[String(st.i+1)]||[]).forEach(function(B,ix){var x1=x(gun2bar[B.b]),x2=x(gun2bar[B.s]);if(x1===null||x2===null)return;
    var l=x1-sp/2,r=x2+sp/2;if(r<0||l>w)return;var d=document.createElement("div");d.className="bant "+(ETK[B.e]||ETK.b).s;
    d.dataset.b=String(B.b);d.dataset.s=String(B.s);d.dataset.k=String(ix);d.style.left=l+"px";d.style.width=Math.max(2,r-l)+"px";kat.appendChild(d)});
  if(isk.bas){var xb=x(gun2bar[isk.bas[0]]);if(xb!==null&&xb>=0&&xb<=w){var v=document.createElement("div");v.className="dikey";v.id="bas-cizgi";
    v.style.left=(xb-sp/2)+"px";kat.appendChild(v)}}
}
var ts0=ch.timeScale();ts0.subscribeVisibleLogicalRangeChange(ciz);ts0.subscribeSizeChange(ciz);
function iskDurum(){
  $("bolge-ac").setAttribute("aria-pressed",String(isk.acik));$("bolge-ac").textContent=isk.acik?"Bölge işaretleme: AÇIK":"Bölge işaretle";
  $("grafik").classList.toggle("isk",isk.acik);
  $("bipucu").hidden=!isk.acik||!!isk.aday;$("etsec").hidden=!isk.aday;
  $("bipucu-yazi").textContent=isk.bas?"Bitişi seç: bölgenin SON mumuna dokun.":"Bölgenin BAŞ mumuna dokun. Kaydırma ve yakınlaştırma çalışır.";
  $("bvazgec").hidden=!isk.bas;
}
function iskSifirla(){isk.bas=null;isk.z=null;isk.aday=null;iskDurum();ciz()}
$("bolge-ac").onclick=function(){isk.acik=!isk.acik;iskSifirla()};
$("bvazgec").onclick=iskSifirla;$("evazgec").onclick=iskSifirla;
function dokun(lg){
  if(!isk.acik||isk.aday)return;
  var i=Math.round(lg);
  if(typeof i!=="number"||!isFinite(i))return;i=Math.max(0,Math.min(zN-1,i));
  var r=[gb[i],gs[i]];
  if(!isk.bas){isk.bas=r;isk.z=st.z;iskDurum();ciz();return}
  var b=Math.min(isk.bas[0],r[0]),s=Math.max(isk.bas[1],r[1]);
  isk.aday={b:b,s:s,z:isk.z};
  $("etsec-baslik").textContent="Bu bölge ne? ("+(s-b+1)+" günlük mum)";
  iskDurum();ciz();
  try{$("etsec").scrollIntoView({block:"nearest",behavior:"smooth"})}catch(e){}
}
/* Dokunuşu kütüphanenin tıklama olayıyla değil kendi işaretçi olaylarımızla algılarız: kütüphane 0,5 sn içindeki ikinci
   dokunuşu (başka yerde olsa da) yutuyor. Dokunuş = tek parmak, < 10 px kayma, < 600 ms; sürükleme ve iki parmak seçim yapmaz
   (kaydırma / yakınlaştırma kütüphanede aynen çalışır). */
var dk={id:null,x:0,y:0,t:0,cok:false,n:0};
var gEl=$("grafik");
gEl.addEventListener("pointerdown",function(e){dk.n++;if(dk.n>1){dk.cok=true;return}dk.cok=false;dk.id=e.pointerId;dk.x=e.clientX;dk.y=e.clientY;dk.t=Date.now()},true);
function dkBit(e,iptal){dk.n=Math.max(0,dk.n-1);if(iptal||e.pointerId!==dk.id||dk.cok){if(!dk.n)dk.cok=false;return}dk.id=null;
  if(Math.abs(e.clientX-dk.x)>10||Math.abs(e.clientY-dk.y)>10||Date.now()-dk.t>600)return;
  var r=gEl.getBoundingClientRect(),ts=ch.timeScale(),x=e.clientX-r.left,y=e.clientY-r.top;
  if(x<0||x>ts.width()||y<0||y>r.height-ts.height())return;
  var lg=ts.coordinateToLogical(x);if(lg!==null)dokun(lg)}
gEl.addEventListener("pointerup",function(e){dkBit(e,false)},true);
gEl.addEventListener("pointercancel",function(e){dkBit(e,true)},true);
Array.prototype.forEach.call(document.querySelectorAll("#etsec .etiketler button"),function(bt){bt.onclick=function(){
  if(!isk.aday)return;var k=String(st.i+1);(st.bolge[k]=st.bolge[k]||[]).push({b:isk.aday.b,s:isk.aday.s,e:bt.dataset.e,z:isk.aday.z});
  st.bolge[k].sort(function(p,q){return p.b-q.b||p.s-q.s});sakla();iskSifirla();arayuz()}});
function liste(){
  var ul=$("blist"),L=st.bolge[String(st.i+1)]||[];ul.textContent="";$("bbos").hidden=L.length>0;
  L.forEach(function(B,ix){var e=ETK[B.e]||ETK.b,li=document.createElement("li"),nk=document.createElement("span"),m=document.createElement("div"),
    t=document.createElement("b"),a=document.createElement("span"),sil=document.createElement("button");
    nk.className="bnokta "+e.s;m.className="bmetin";t.textContent=e.ad.charAt(0).toLocaleUpperCase("tr-TR")+e.ad.slice(1);
    a.textContent=(B.s-B.b+1)+" günlük mum · "+ZAD[B.z]+" grafikte çizildi";m.appendChild(t);m.appendChild(a);
    if(sonMu(st.i,B)){var rz=document.createElement("span");rz.className="rozet";rz.textContent="SON BÖLGE (sonrası gizli)";m.appendChild(rz)}
    sil.textContent="Sil";sil.setAttribute("aria-label","Bölgeyi sil: "+e.ad);
    sil.onclick=function(){var k=String(st.i+1);st.bolge[k].splice(ix,1);if(!st.bolge[k].length)delete st.bolge[k];sakla();arayuz();ciz()};
    li.appendChild(nk);li.appendChild(m);li.appendChild(sil);ul.appendChild(li)});
}
$("geri").onclick=function(){if(st.i>0){st.i--;sakla();isk.bas=null;isk.aday=null;iskDurum();goster(true)}};
$("ileri").onclick=function(){if(st.i<N-1){st.i++;sakla();isk.bas=null;isk.aday=null;iskDurum();goster(true)}};
document.addEventListener("keydown",function(e){if(e.target.tagName==="TEXTAREA")return;if(e.key==="ArrowLeft")$("geri").click();if(e.key==="ArrowRight")$("ileri").click()});
Array.prototype.forEach.call(document.querySelectorAll("#zd button"),function(b){b.onclick=function(){st.z=b.dataset.z;sakla();goster(true)}});
$("olcek").onclick=function(){st.log=!st.log;sakla();goster(false)};
$("tumu").onclick=function(){ch.timeScale().fitContent()};
$("son").onclick=sonGoster;
Array.prototype.forEach.call(document.querySelectorAll("#gst button"),function(b){b.onclick=function(){st.g[b.dataset.g]=!st.g[b.dataset.g];sakla();goster(false)}});
Array.prototype.forEach.call(document.querySelectorAll("#isr button"),function(b){b.onclick=function(){var k=String(st.i+1);
  if(st.isr[k]===b.dataset.i)delete st.isr[k];else st.isr[k]=b.dataset.i;sakla();arayuz()}});
$("kopyala").onclick=function(){var ta=$("yanitlar"),m=ta.value;
  function sec(){ta.focus();ta.select();$("kdurum").textContent="Metin seçildi; kopyalamak için basılı tut."}
  if(!m){$("kdurum").textContent="Henüz işaret yok.";return}
  try{navigator.clipboard.writeText(m).then(function(){$("kdurum").textContent="Kopyalandı ("+m.split("\n").length+" satır)."},sec)}catch(e){sec()}};
renkle();iskDurum();goster(true);
try{window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change",function(){renkle();goster(false)})}catch(e){}
new MutationObserver(function(){renkle();goster(false)}).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
window.__grafik=ch;
})();
</script>
"""


# ================================================================ 5c) KÖR-2 (KOR2): gerçek kör set (ön kayıt: BK_GORSEL2_ON_KAYIT.md)
# 30 çift (BK + aynı çeyrekten BKy), 60 canlı grafik; sayfa verisi grafik başına ayrı dosya (v/NN.js); yanıt sayfa veritabanına.
# Anahtar repo dışında (anahtar2.json, 0600); repoda yalnız uygunluk listesi (sınıfsız), mühür (sha256, sayımlar) ve kalibrasyon.
KOR2_AYAR: Dict[str, Any] = {
    "surum": "KOR2 v1.0 (2026-12-03)",
    "tohum": 20261204, "cift": 30,
    "kasa": os.environ.get("BKG2_KOR2_KASA", "/root/.kasa/ham/bk/gorsel2"),
    "cikti": os.environ.get("BKG2_KOR2_CIKTI", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/"
                                               "scratchpad/gorsel2/kor2"),
    "set_kimlik": "kor2-v1", "baslik": "Kör Grafik Seti 2",
    "havuz": {"tur": "ruzgar", "bolum": "kesif", "sg60_min": 0.03, "bk_r60": 0.50, "bky_r60": -1.0 / 3.0, "giris_son": "2024-12-31"},
    "dislama_olay": ("kor", "etiketli", "gemini"), "dislama_sembol": ("kor", "etiketli"),
    "bootstrap": 2000, "karistirma": 10000, "min_yanit": 40, "alt_esik": 0.50, "ust_esik": 0.65,
    "bekle_429_sn": 120, "bekle_429_tekrar": 40, "bekle_5xx_tekrar": 3,
    "kalibrasyon": {"isabet": (0.50, 0.55, 0.60, 0.65, 0.70, 0.80), "kararsiz": (0.0, 0.20), "n": (40, 48, 60), "deneme": 1000,
                    "tohum": 20261205},
    "levha": {"mum": 250, "px": (3600, 1250), "dpi": 150, "ozet_px": (2400, 3000), "ozet_grafik": 20},
    "tarama": {"oran_supheli": 3.0, "eksik_supheli": 0.05, "yil_supheli": 4.0},
}
KOR2_ANAHTAR = os.path.join(KOR2_AYAR["kasa"], "anahtar2.json")
KOR2_UYGUNLUK = os.path.join(GORSEL2_DIZIN, "KOR2_uygunluk.json")
KOR2_MUHUR = os.path.join(GORSEL2_DIZIN, "KOR2_muhur.json")
KOR2_KALIBRASYON = os.path.join(GORSEL2_DIZIN, "KOR2_KALIBRASYON.json")


def _kor2_sha(yol: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _kor2_repo_disi(yol: str) -> None:
    kok = os.path.realpath(os.path.dirname(os.path.dirname(_BKG2_DIZIN)))
    if os.path.realpath(yol).startswith(kok + os.sep):
        raise BKG2Hata(f"repo dışında olması gereken yol repo içinde: {yol}")


def _kor2_json_yaz(yol: str, veri: Any) -> bytes:
    """Belirlenimci JSON (sıralı anahtar, sabit girinti): aynı veri -> aynı bayt -> aynı sha256."""
    b = (json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol, "wb") as f:
        f.write(b)
    return b


def bkg2_tiingo_tv(kod: str, bitis: pd.Timestamp) -> pd.DataFrame:
    """bkg2_tiingo (düzeltilmiş O/H/L/C/V; önbellek) + 'TV' = HAM kapanış x HAM adet (Tiingo close x volume; bölünmeye duyarsız).
    Ham alan eksikse o gün düzeltilmiş C x V kullanılır (sayısı attrs['tv_yedek'])."""
    T = bkg2_tiingo(kod, bitis)
    if T.empty:
        T = T.copy()
        T["TV"] = pd.Series(dtype=float)
        return T
    bit = pd.Timestamp(bitis).strftime("%Y-%m-%d")
    yol = os.path.join(BKG2_CANLI_AYAR["onbellek"], f"{kod}_{BKG2_CANLI_AYAR['bas']}_{bit}.json")
    try:
        with open(yol, encoding="utf-8") as f:
            ham = json.load(f)
    except (OSError, ValueError) as ex:
        raise BKG2Hata(f"Tiingo önbelleği okunamadı: {ex}") from ex
    tv = pd.Series([(r.get("close") or np.nan) * (r.get("volume") or np.nan) if r.get("close") is not None and r.get("volume") is not None
                    else np.nan for r in ham], index=pd.DatetimeIndex([pd.Timestamp(r["date"][:10]) for r in ham]), dtype=float)
    tv = tv[~tv.index.duplicated(keep="last")].reindex(T.index)
    yedek = ~(np.isfinite(tv) & (tv > 0))
    T = T.copy()
    T["TV"] = np.where(yedek, T.C * T.V, tv)
    T.attrs["tv_yedek"] = int(yedek.sum())
    return T


def _kor2_tiingo(kod: str, t: pd.Timestamp) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """Tiingo uzun geçmiş; 429'da bekleyip yeniden dener, 5xx / ağ hatasında birkaç kez dener sonra DURUR (geçici hata olayı uygunsuz
    yapmaz: sonuç ağ durumuna bağlı olmasın). HTTP 4xx (429 dışı) -> (None, neden): olay uygun değil."""
    import time
    A = KOR2_AYAR
    n429 = n5 = 0
    while True:
        try:
            return bkg2_tiingo_tv(kod, t), None
        except BKG2Hata as ex:
            m = str(ex)
            if "429" in m and n429 < A["bekle_429_tekrar"]:
                n429 += 1
                bkg2log.warning("Tiingo hız sınırı; %d sn bekleniyor (%d / %d)", A["bekle_429_sn"], n429, A["bekle_429_tekrar"])
                time.sleep(A["bekle_429_sn"])
                continue
            kod_http = None
            if m.startswith("Tiingo HTTP "):
                try:
                    kod_http = int(m.split()[2])
                except (IndexError, ValueError):
                    kod_http = None
            if kod_http is not None and 400 <= kod_http < 500 and kod_http != 429:
                return None, f"Tiingo HTTP {kod_http}"
            if n5 < A["bekle_5xx_tekrar"]:
                n5 += 1
                bkg2log.warning("Tiingo geçici hata (%s); 30 sn sonra yeniden (%d)", m, n5)
                time.sleep(30)
                continue
            raise


def kor2_dislama(anahtar_yol: Optional[str] = None) -> Tuple[set, set]:
    """Eski KÖR-48 anahtarından YALNIZ olay_id ve sembol okunur (sınıf / sonuç alanlarına dokunulmaz)."""
    try:
        with open(anahtar_yol or BKG2_AYAR["anahtar"], encoding="utf-8") as f:
            A = json.load(f)
    except (OSError, ValueError) as ex:
        raise BKG2Hata(f"eski anahtar okunamadı: {ex}") from ex
    yo, ys = set(), set()
    for s in KOR2_AYAR["dislama_olay"]:
        if s not in A:
            raise BKG2Hata(f"eski anahtarda '{s}' bölümü yok")
        yo |= {str(v["olay_id"]) for v in A[s].values()}
    for liste in A.get("cift", {}).values():
        for c in liste:
            yo |= {str(x) for x in c}
    for s in KOR2_AYAR["dislama_sembol"]:
        ys |= {str(v["sembol"]) for v in A[s].values()}
    return yo, ys


def kor2_havuz(V: Dict[str, Any], anahtar_yol: Optional[str] = None) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Ön kayıt 3-4: ruzgar, keşif, sg60 >= 0,03, BK / BKy; eski setlerin olayları ve 'kor' / 'etiketli' sembolleri dışlı."""
    H = KOR2_AYAR["havuz"]
    O = V["olaylar"]
    R = O[(O.tur == H["tur"]) & (O.bolum == H["bolum"]) & (O.sg60 >= H["sg60_min"])].copy()
    if (R.giris > pd.Timestamp(H["giris_son"])).any():
        raise BKG2Hata("havuzda giriş > 2024-12-31 olay var")
    bk = R.r60 >= H["bk_r60"]
    bky = R.r60 <= H["bky_r60"]
    if not (((R.BK == 1) == bk).all() and ((R.BKy == 1) == bky).all()):
        raise BKG2Hata("paket BK / BKy bayrakları r60 eşikleriyle uyuşmuyor")
    R = R[bk | bky].copy()
    R["sinif"] = np.where(R.r60 >= H["bk_r60"], "BK", "BKy")
    yo, ys = kor2_dislama(anahtar_yol)
    say = {"havuz_once": int(len(R)), "dislanan_olay": int(R.olay_id.isin(yo).sum()),
           "dislanan_sembol_olay": int((~R.olay_id.isin(yo) & R.sembol.isin(ys)).sum())}
    R = R[~R.olay_id.isin(yo) & ~R.sembol.isin(ys)].copy()
    t = pd.to_datetime(R.tarih)
    R["yc"] = [f"{x.year}Q{(x.month - 1) // 3 + 1}" for x in t]
    R = R.set_index("olay_id", drop=False).sort_index()
    if R.index.duplicated().any():
        raise BKG2Hata("havuzda yinelenen olay_id")
    for oid, r in R.iterrows():
        if V["tarih"][int(r.t_i)] != pd.Timestamp(r.tarih) or V["sembol"][int(r.j)] != r.sembol:
            raise BKG2Hata(f"{oid}: t_i / j olay tarihi ya da sembolüyle uyuşmuyor")
    say.update({"havuz": int(len(R)), "havuz_BK": int((R.sinif == "BK").sum()), "havuz_BKy": int((R.sinif == "BKy").sum())})
    bkg2log.info("KOR2 havuz: %d olay (BK %d, BKy %d)", say["havuz"], say["havuz_BK"], say["havuz_BKy"])
    return R, say


def kor2_uygunluk(V: Dict[str, Any], r: pd.Series) -> Dict[str, Any]:
    """Ön kayıt 6: yalnız sinyal günü ve öncesi. Döner: uygun, neden, (uygunsa) kesilmiş seri D ve bilgiler."""
    t = pd.Timestamp(r.tarih)
    T, hata = _kor2_tiingo(str(r.sembol), t)
    if T is None:
        return {"uygun": False, "neden": f"Tiingo yok ({hata})"}
    if T.empty or T.index[-1] != t:
        return {"uygun": False, "neden": "Tiingo'da sinyal günü yok / boş"}
    assert T.index.max() <= t, "sinyal sonrası bar"
    S, kes = bkg2_kesim(T)
    if kes["kopukluk_sinif"] == "BELIRSIZ":
        return {"uygun": False, "neden": "kopukluk belirsiz"}
    if not kes["uygun"]:
        return {"uygun": False, "neden": f"kesim sonrası geçmiş < {BKG2_KESIM_AYAR['min_yil']:g} yıl"}
    kim = bkg2_kimlik(V, int(r.j), int(r.t_i), S)
    if not kim["gecti"]:
        return {"uygun": False, "neden": "kimlik sınaması geçmedi"}
    return {"uygun": True, "neden": "uygun", "D": S, "kesim": kes, "kimlik": kim}


def kor2_sec(tekrar: bool = False, anahtar_yol: Optional[str] = None) -> Dict[str, Any]:
    """Ön kayıt 3-6 seçimi (belirlenimci). tekrar=True: Tiingo'ya gitmeden KOR2_uygunluk.json + keşif verisiyle anahtarı yeniden kurar;
    sha256 mühürdekiyle aynı olmalı (anahtar dosyası yoksa yeniden yazılır, varsa baytları karşılaştırılır)."""
    A = KOR2_AYAR
    yol = anahtar_yol or KOR2_ANAHTAR
    _kor2_repo_disi(yol)
    if not tekrar and os.path.exists(yol):
        raise BKG2Hata(f"anahtar zaten var ({yol}); yeniden kurmak için --tekrar")
    V = bkg2_veri()
    R, say = kor2_havuz(V)
    kayit: Dict[str, Dict[str, Any]] = {}
    if tekrar:
        try:
            with open(KOR2_UYGUNLUK, encoding="utf-8") as f:
                eski = {d["olay_id"]: d for d in json.load(f)["aday"]}
        except (OSError, ValueError, KeyError) as ex:
            raise BKG2Hata(f"KOR2_uygunluk.json okunamadı: {ex}") from ex

    def uygun_mu(oid: str) -> bool:
        if oid in kayit:
            return bool(kayit[oid]["uygun"])
        if tekrar:
            if oid not in eski:
                raise BKG2Hata(f"tekrar: uygunluk kaydında olmayan aday istendi ({len(kayit)}. inceleme)")
            kayit[oid] = {"olay_id": oid, "uygun": bool(eski[oid]["uygun"]), "neden": eski[oid]["neden"]}
        else:
            u = kor2_uygunluk(V, R.loc[oid])
            kayit[oid] = {"olay_id": oid, "uygun": bool(u["uygun"]), "neden": u["neden"]}
            if len(kayit) % 10 == 0:
                bkg2log.info("KOR2: %d aday incelendi", len(kayit))
        return bool(kayit[oid]["uygun"])

    rng = np.random.default_rng(A["tohum"])
    bk = list(R.index[R.sinif == "BK"])
    bk = [bk[i] for i in rng.permutation(len(bk))]
    kul_s: set = set()
    kul_o: set = set()
    ciftler: List[Tuple[str, str]] = []
    ciftsiz = 0
    for b in bk:
        if len(ciftler) >= A["cift"]:
            break
        sb = R.at[b, "sembol"]
        if sb in kul_s:
            continue
        if not uygun_mu(b):
            continue
        aday = R[(R.sinif == "BKy") & (R.yc == R.at[b, "yc"]) & ~R.index.isin(list(kul_o)) & ~R.sembol.isin(list(kul_s | {sb}))]
        aday_l = list(aday.index)
        aday_l = [aday_l[i] for i in rng.permutation(len(aday_l))]
        es = None
        for y in aday_l:
            if uygun_mu(y):
                es = y
                break
        if es is None:
            ciftsiz += 1
            continue
        ciftler.append((b, es))
        kul_s |= {sb, R.at[es, "sembol"]}
        kul_o |= {b, es}
    if len(ciftler) < A["cift"]:
        raise BKG2Hata(f"yalnız {len(ciftler)} çift kurulabildi (istenen {A['cift']})")
    olay = [o for c in ciftler for o in c]
    sira = rng.permutation(len(olay))
    grafik: Dict[str, Any] = {}
    cift_no = {o: i + 1 for i, c in enumerate(ciftler) for o in c}
    for no, ix in enumerate(sira, start=1):
        o = olay[int(ix)]
        r = R.loc[o]
        grafik[f"{no:02d}"] = {"olay_id": o, "sembol": str(r.sembol), "sinif": str(r.sinif), "cift": int(cift_no[o]),
                               "t_i": int(r.t_i), "j": int(r.j), "tarih": str(pd.Timestamp(r.tarih).date()),
                               "r60": round(float(r.r60), 6), "sg60": round(float(r.sg60), 6), "yc": str(r.yc)}
    anahtar = {"surum": A["surum"], "tohum": A["tohum"], "on_kayit": "arastirma_cikti/buyuk_kazanan/BK_GORSEL2_ON_KAYIT.md",
               "grafik": grafik, "cift": {str(i + 1): list(c) for i, c in enumerate(ciftler)}}
    b_anahtar = (json.dumps(anahtar, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
    import hashlib
    sha = hashlib.sha256(b_anahtar).hexdigest()
    # sayım (sınıf başına atlama: yalnız toplam; hangi olayın hangi sınıfta olduğu repoya yazılmaz)
    atl: Dict[str, Dict[str, int]] = {"BK": {}, "BKy": {}}
    for oid, k in kayit.items():
        if not k["uygun"]:
            s = R.at[oid, "sinif"]
            atl[s][k["neden"]] = atl[s].get(k["neden"], 0) + 1
    incelenen = {s: int(sum(1 for oid in kayit if R.at[oid, "sinif"] == s)) for s in ("BK", "BKy")}
    sayim = {**say, "incelenen": len(kayit), "uygun": int(sum(k["uygun"] for k in kayit.values())),
             "atlanan": int(sum(not k["uygun"] for k in kayit.values())), "incelenen_sinif": incelenen,
             "atlanan_sinif": {s: int(sum(v.values())) for s, v in atl.items()}, "atlanan_sinif_neden": atl,
             "ciftsiz_kalan_BK": ciftsiz, "cift": len(ciftler), "grafik": len(grafik)}
    if tekrar:
        try:
            with open(KOR2_MUHUR, encoding="utf-8") as f:
                muhur = json.load(f)
        except (OSError, ValueError) as ex:
            raise BKG2Hata(f"KOR2_muhur.json okunamadı: {ex}") from ex
        esit = sha == muhur.get("anahtar_sha256")
        if os.path.exists(yol):
            with open(yol, "rb") as f:
                esit_dosya = f.read() == b_anahtar
        else:
            os.makedirs(os.path.dirname(yol), exist_ok=True)
            with open(yol, "wb") as f:
                f.write(b_anahtar)
            os.chmod(yol, 0o600)
            esit_dosya = None
        if not esit:
            raise BKG2Hata(f"tekrar: sha256 mühürden farklı ({sha[:12]} != {str(muhur.get('anahtar_sha256'))[:12]})")
        bkg2log.info("KOR2 tekrar: sha256 aynı (%s)", sha)
        return {"tekrar": True, "anahtar_sha256": sha, "muhur_ile_esit": esit, "dosya_ile_esit": esit_dosya,
                "incelenen": len(kayit), "uygunluk_kaydi": len(eski)}
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "wb") as f:
        f.write(b_anahtar)
    os.chmod(yol, 0o600)
    uyg = {"surum": A["surum"], "aciklama": "incelenen her aday (olay_id sırasıyla); sınıf ve sonuç YOK",
           "aday": [kayit[k] for k in sorted(kayit)]}
    _kor2_json_yaz(KOR2_UYGUNLUK, uyg)
    muhur = {"surum": A["surum"], "tohum": A["tohum"], "anahtar_sha256": sha, "anahtar_yol": yol, "sayim": sayim,
             "kod_sha256": _kor2_sha(os.path.abspath(__file__)), "uygunluk_sha256": _kor2_sha(KOR2_UYGUNLUK),
             "kesim_ayar": {k: v for k, v in BKG2_KESIM_AYAR.items()}, "kimlik": {"kor": BKG2_CANLI_AYAR["kimlik_kor"],
                                                                                "ortak": BKG2_CANLI_AYAR["kimlik_ortak"]},
             "tiingo": dict(_bkg2_tiingo_sayac)}
    _kor2_json_yaz(KOR2_MUHUR, muhur)
    bkg2log.info("KOR2 seçildi: %d çift, anahtar sha256 %s", len(ciftler), sha)
    return {"anahtar_sha256": sha, "sayim": sayim}


def _kor2_anahtar(yol: Optional[str] = None) -> Dict[str, Any]:
    y = yol or KOR2_ANAHTAR
    try:
        with open(y, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as ex:
        raise BKG2Hata(f"KOR2 anahtarı okunamadı ({y}): {ex}") from ex


def _kor2_seri(V: Dict[str, Any], g: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, Any], Dict[str, Any]]:
    """Anahtardaki bir grafiğin kesilmiş günlük serisi (Tiingo önbelleğinden), kesim bilgisi ve sayfa serisi."""
    t = pd.Timestamp(g["tarih"])
    T, hata = _kor2_tiingo(g["sembol"], t)
    if T is None or T.empty or T.index[-1] != t:
        raise BKG2Hata(f"grafik: Tiingo serisi yok ({hata})")
    S, kes = bkg2_kesim(T)
    if not kes["uygun"]:
        raise BKG2Hata("grafik: kesim sonrası uygun değil (seçimle çelişki)")
    seri = bkg2_canli_seri(S[["O", "H", "L", "C", "V"]], t)
    return S, kes, seri


def kor2_v_js(no: int, seri: Dict[str, Any]) -> str:
    js = json.dumps(seri, separators=(",", ":"), ensure_ascii=True)
    if "</" in js:
        raise BKG2Hata("veri içinde '</'")
    return f"window.__KOR2_V=window.__KOR2_V||{{}};window.__KOR2_V[{int(no)}]={js};\n"


def kor2_denetim(dizin: str, yasak: List[str], n: int = 60) -> Dict[str, Any]:
    """KOR2.html + v/NN.js bayt taraması: yasak metin (sembol tam sözcük, olay_id, tarih biçimleri), ISO tarih / 8 haneli tarih kalıbı,
    'sinif' / 'r60' / 'tiingo' / 'BKy'; v dosyalarında son günlük kapanış 100 ve üç zaman diliminde son mum = 100."""
    import re
    yollar = [os.path.join(dizin, "KOR2.html")] + [os.path.join(dizin, "v", f"{i:02d}.js") for i in range(1, n + 1)]
    sorun: List[str] = []
    for y in yollar:
        if not os.path.exists(y):
            sorun.append(f"{os.path.basename(y)}: yok")
            continue
        with open(y, "rb") as f:
            s = f.read().decode("utf-8")
        bul = [x for x in yasak if x and re.search(r"(?<![A-Za-z0-9])" + re.escape(x) + r"(?![A-Za-z0-9])", s)]
        if bul:
            sorun.append(f"{os.path.basename(y)}: yasak metin {len(bul)}")
        if re.search(r"(?:19|20)\d\d-\d\d-\d\d", s) or re.search(r"(?<!\d)(?:19|20)\d{6}(?!\d)", s):
            sorun.append(f"{os.path.basename(y)}: tarih kalıbı")
        for k in ("sinif", "r60", "tiingo", "bky", "olay_id", "sembol"):
            if k in s.lower():
                sorun.append(f"{os.path.basename(y)}: '{k}'")
        if y.endswith(".js"):
            m = re.search(r"window\.__KOR2_V\[(\d+)\]=(\{.*\});\s*$", s, re.S)
            if not m or int(m.group(1)) != int(os.path.basename(y)[:2]):
                sorun.append(f"{os.path.basename(y)}: biçim")
                continue
            d = json.loads(m.group(2))
            for z in ("G", "H", "A"):
                if abs(d[z]["c"][-1] - 100.0) > 1e-9 or d[z]["ay"][-1] != 0:
                    sorun.append(f"{os.path.basename(y)}: {z} son mum sinyal günü değil")
            if d["H"]["gs"][-1] != len(d["G"]["c"]) - 1 or d["A"]["gs"][-1] != len(d["G"]["c"]) - 1:
                sorun.append(f"{os.path.basename(y)}: üst zaman dilimi son günü aşıyor")
    return {"dosya": len(yollar), "yasak_aranan": len(yasak), "sorun": sorun, "GECTI": not sorun}


def kor2_uret(cikti: Optional[str] = None) -> Dict[str, Any]:
    """60 grafik verisi (v/NN.js) + KOR2.html (repo dışı) + bayt denetimi."""
    A = KOR2_AYAR
    d = cikti or A["cikti"]
    _kor2_repo_disi(d)
    K = _kor2_anahtar()
    V = bkg2_veri()
    os.makedirs(os.path.join(d, "v"), exist_ok=True)
    yasak: List[str] = []
    boy: List[int] = []
    for no, g in sorted(K["grafik"].items()):
        S, kes, seri = _kor2_seri(V, g)
        assert S.index[-1] == pd.Timestamp(g["tarih"]), "son günlük mum sinyal günü değil"
        assert len(seri["G"]["c"]) == len(S), "günlük mum sayısı uyuşmuyor"
        js = kor2_v_js(int(no), seri)
        with open(os.path.join(d, "v", f"{int(no):02d}.js"), "w", encoding="utf-8") as f:
            f.write(js)
        boy.append(len(js.encode("utf-8")))
        t = pd.Timestamp(g["tarih"])
        yasak += [g["sembol"], g["olay_id"], t.strftime("%Y-%m-%d"), t.strftime("%Y%m%d"), t.strftime("%d.%m.%Y")]
    h = (_KOR2_HTML.replace("__BASLIK__", A["baslik"]).replace("__LWC__", BKG2_CANLI_AYAR["lwc"])
         .replace("__N__", str(len(K["grafik"]))).replace("__SET__", A["set_kimlik"]))
    with open(os.path.join(d, "KOR2.html"), "w", encoding="utf-8") as f:
        f.write(h)
    den = kor2_denetim(d, sorted(set(yasak)), n=len(K["grafik"]))
    if not den["GECTI"]:
        raise BKG2Hata(f"KOR2 sızıntı denetimi geçmedi: {den['sorun'][:5]}")
    out = {"dizin": d, "html_bayt": len(h.encode("utf-8")), "v_bayt_toplam": int(sum(boy)), "v_bayt_min": int(min(boy)),
           "v_bayt_max": int(max(boy)), "denetim": {k: v for k, v in den.items() if k != "sorun"}, "tiingo": dict(_bkg2_tiingo_sayac)}
    bkg2log.info("KOR2 sayfa: %s", out)
    return out


# ---------------------------------------------------------------- KOR2 statik levhalar + veri taraması (model okuyucu, bozuk sayfa denetimi)
def _kor2_sahte_index(ay: List[int]) -> pd.DatetimeIndex:
    """Gerçek tarih yerine göreli takvim: sinyal ayı = 2200-01; ay içi sıra = gün (eksen etiketi yalnız '-k yıl / ay')."""
    out, onceki, sira = [], None, 0
    for a in ay:
        sira = sira + 1 if a == onceki else 0
        onceki = a
        out.append(pd.Timestamp(2200, 1, 1) - pd.DateOffset(months=int(a)) + pd.Timedelta(days=sira))
    return pd.DatetimeIndex(out)


def _kor2_tf_df(seri: Dict[str, Any], z: str, mum: Optional[int]) -> pd.DataFrame:
    S = seri[z]
    T = pd.DataFrame({"O": S["o"], "H": S["h"], "L": S["l"], "C": S["c"], "V": S["v"]}, index=_kor2_sahte_index(S["ay"]), dtype=float)
    T, _ = bkg2_gosterge(T)
    T["bb_orta"] = np.nan
    T["bb_ust"] = np.nan
    T["bb_alt"] = np.nan
    if mum:
        T = T.iloc[-mum:]
    for sut in ("ema50", "ema200"):
        if T[sut].notna().sum() < 2:
            T[sut] = np.nan
    return T


def kor2_levha(cikti: Optional[str] = None) -> Dict[str, Any]:
    """g01..g60.png (aylık | haftalık | günlük, her biri son 250 mum; sayfadaki veriyle aynı) + ozet_1..3.png (20'şer küçük resim:
    bütün geçmiş haftalık kapanış, log ölçek) + veri taraması. Yalnız grafik numarası yazılır; PNG metaverisi temiz."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
    A = KOR2_AYAR
    L = A["levha"]
    d = os.path.join(cikti or A["cikti"], "levha")
    _kor2_repo_disi(d)
    os.makedirs(d, exist_ok=True)
    K = _kor2_anahtar()
    V = bkg2_veri()
    tarama: Dict[str, Any] = {}
    seriler: Dict[int, Dict[str, Any]] = {}
    yasak: List[str] = []
    for no, g in sorted(K["grafik"].items()):
        S, kes, seri = _kor2_seri(V, g)
        n = int(no)
        seriler[n] = seri
        t = pd.Timestamp(g["tarih"])
        yasak += [g["sembol"], g["olay_id"], t.strftime("%Y-%m-%d")]
        # sayfadaki veriyle aynı mı (v dosyası varsa)
        vy = os.path.join(cikti or A["cikti"], "v", f"{n:02d}.js")
        ayni = None
        if os.path.exists(vy):
            with open(vy, encoding="utf-8") as f:
                ayni = f.read() == kor2_v_js(n, seri)
        c = S.C.to_numpy(dtype=float)
        o = np.maximum(c[1:] / c[:-1], c[:-1] / c[1:]) if len(c) > 1 else np.array([1.0])
        # sıfır / eksik mum payı: kesim sonrası dönemde ham Tiingo satırlarından geçersiz olanlar + iş günü örtüşmesi
        bit = t.strftime("%Y-%m-%d")
        hy = os.path.join(BKG2_CANLI_AYAR["onbellek"], f"{g['sembol']}_{BKG2_CANLI_AYAR['bas']}_{bit}.json")
        with open(hy, encoding="utf-8") as f:
            ham = json.load(f)
        H = pd.DataFrame({"O": [r.get("adjOpen") for r in ham], "H": [r.get("adjHigh") for r in ham], "L": [r.get("adjLow") for r in ham],
                          "C": [r.get("adjClose") for r in ham], "V": [r.get("adjVolume") for r in ham]},
                         index=pd.DatetimeIndex([pd.Timestamp(r["date"][:10]) for r in ham]), dtype=float)
        H = H[(H.index >= S.index[0]) & (H.index <= t)]
        gecersiz = ~(np.isfinite(H).all(axis=1) & (H.H >= H.L) & (H.V > 0))
        isgunu = len(pd.bdate_range(S.index[0], t))
        tarama[f"{n:02d}"] = {"kopukluk": kes["kopukluk_sinif"], "kesildi": bool(kes["atilan_gun"] > 0),
                              "en_buyuk_gunluk_oran": round(float(o.max()), 3), "yil": round((t - S.index[0]).days / 365.25, 1),
                              "gecersiz_pay": round(float(gecersiz.mean()) if len(H) else 1.0, 4),
                              "eksik_isgunu_pay": round(1.0 - len(S) / isgunu, 4) if isgunu else 1.0, "sayfa_verisiyle_ayni": ayni,
                              "gunluk_mum": int(len(S))}
        fig = plt.figure(figsize=(L["px"][0] / L["dpi"], L["px"][1] / L["dpi"]), dpi=L["dpi"], facecolor="white")
        try:
            gs = GridSpec(1, 3, figure=fig, wspace=0.12, left=0.035, right=0.995, top=0.90, bottom=0.07)
            for i, (z, ad, birim, adim) in enumerate((("A", "AYLIK", "yil", 2), ("H", "HAFTALIK", "yil", 1), ("G", "GÜNLÜK", "ay", 3))):
                T = _kor2_tf_df(seri, z, L["mum"])
                ic = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[i], height_ratios=[4.0, 0.9], hspace=0.04)
                ax = fig.add_subplot(ic[0])
                axv = fig.add_subplot(ic[1], sharex=ax)
                _bkg2_panel(ax, axv, T, f"{ad} (son {len(T)} mum)", birim, adim)
            fig.text(0.005, 0.985, f"{n:02d}", fontsize=22, fontweight="bold", ha="left", va="top")
            _bkg2_png_temiz(fig, os.path.join(d, f"g{n:02d}.png"))
        finally:
            plt.close(fig)
    # özet levhalar
    nos = sorted(seriler)
    per = L["ozet_grafik"]
    for p in range(0, len(nos), per):
        fig = plt.figure(figsize=(L["ozet_px"][0] / L["dpi"], L["ozet_px"][1] / L["dpi"]), dpi=L["dpi"], facecolor="white")
        try:
            gs = GridSpec(5, 4, figure=fig, hspace=0.35, wspace=0.18, left=0.04, right=0.99, top=0.97, bottom=0.03)
            for i, n in enumerate(nos[p:p + per]):
                ax = fig.add_subplot(gs[i // 4, i % 4])
                c = np.asarray(seriler[n]["H"]["c"], dtype=float)
                ax.plot(np.arange(-len(c) + 1, 1), c, color="#1f4e9c", lw=0.9)
                ax.set_yscale("log")
                ax.axhline(100.0, color="#888888", lw=0.6, ls=":")
                ax.set_title(f"{n:02d}", fontsize=13, fontweight="bold", loc="left")
                ax.tick_params(labelsize=7)
                ax.grid(True, alpha=0.25, lw=0.4)
            _bkg2_png_temiz(fig, os.path.join(d, f"ozet_{p // per + 1}.png"))
        finally:
            plt.close(fig)
    pngs = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    for f in pngs:
        # sıkıştırılmış PNG baytlarında kısa dizgi rastlantıyla geçer: bayt aramasında yalnız >= 5 karakterliler; metin / zaman parçası ayrıca
        bkg2_metaveri_denetim(os.path.join(d, f), sorted(x for x in set(yasak) if len(x) >= 5) + ["matplotlib", "Software"])
    TA = A["tarama"]
    supheli = {k: [x for x, kosul in (("en büyük günlük oran >= 3", v["en_buyuk_gunluk_oran"] >= TA["oran_supheli"]),
                                      ("geçersiz / eksik mum payı > %5", max(v["gecersiz_pay"], v["eksik_isgunu_pay"]) > TA["eksik_supheli"]),
                                      ("geçmiş < 4 yıl", v["yil"] < TA["yil_supheli"]),
                                      ("GERÇEK sıçrama içeriyor", v["kopukluk"] == "GERCEK"),
                                      ("sayfa verisiyle aynı değil", v["sayfa_verisiyle_ayni"] is False)) if kosul]
               for k, v in tarama.items()}
    supheli = {k: v for k, v in supheli.items() if v}
    with open(os.path.join(d, "tarama.json"), "w", encoding="utf-8") as f:
        json.dump({"tarama": tarama, "supheli": supheli, "esik": TA}, f, ensure_ascii=False, indent=1)
    return {"dizin": d, "png": len(pngs), "supheli": supheli, "tarama_ozet": {
        "yil_min": min(v["yil"] for v in tarama.values()), "yil_ortanca": float(np.median([v["yil"] for v in tarama.values()])),
        "oran_max": max(v["en_buyuk_gunluk_oran"] for v in tarama.values()),
        "kopukluk": {s: sum(v["kopukluk"] == s for v in tarama.values()) for s in ("YOK", "KUSUR", "GERCEK")},
        "kesilen": sum(v["kesildi"] for v in tarama.values()),
        "sayfa_ayni": sum(v["sayfa_verisiyle_ayni"] is True for v in tarama.values())}}


# ---------------------------------------------------------------- KOR2 ölçü: AUC, çift kümeli bootstrap, karar (ön kayıt 7-8)
def kor2_auc(p: np.ndarray, y: np.ndarray) -> float:
    """AUC = P(BK puanı > BKy puanı) + 0,5 P(eşit); y: 1 = BK, 0 = BKy."""
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=int)
    a, b = p[y == 1], p[y == 0]
    if not len(a) or not len(b):
        return float("nan")
    return float(((a[:, None] > b[None, :]).sum() + 0.5 * (a[:, None] == b[None, :]).sum()) / (len(a) * len(b)))


def kor2_bootstrap(p: np.ndarray, y: np.ndarray, kume: np.ndarray, B: int, rng: np.random.Generator) -> np.ndarray:
    """Küme (çift) yerine koyarak çekilir; her çekimde AUC. Ayrık puan düzeyleriyle vektörel (sayım çarpımı)."""
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=int)
    kume = np.asarray(kume)
    duz = np.unique(p)
    lv = np.searchsorted(duz, p)
    ku = np.unique(kume)
    ki = np.searchsorted(ku, kume)
    nk, nl = len(ku), len(duz)
    MB = np.zeros((nk, nl))
    MY = np.zeros((nk, nl))
    np.add.at(MB, (ki[y == 1], lv[y == 1]), 1.0)
    np.add.at(MY, (ki[y == 0], lv[y == 0]), 1.0)
    cek = rng.integers(0, nk, size=(B, nk)) + (np.arange(B) * nk)[:, None]
    W = np.bincount(cek.ravel(), minlength=B * nk).reshape(B, nk).astype(float)
    cB = W @ MB
    cY = W @ MY
    alt = np.cumsum(cY, axis=1) - cY
    pay = (cB * (alt + 0.5 * cY)).sum(axis=1)
    payda = cB.sum(axis=1) * cY.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(payda > 0, pay / payda, np.nan)


def kor2_karar(auc_alt: float, auc_ust: float, n: int) -> str:
    A = KOR2_AYAR
    if n < A["min_yanit"]:
        return "YETERSİZ YANIT"
    if np.isfinite(auc_alt) and auc_alt > A["alt_esik"]:
        return "TUTTU (ADAY)"
    if np.isfinite(auc_ust) and auc_ust < A["ust_esik"]:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


def kor2_olc(p: np.ndarray, y: np.ndarray, kume: np.ndarray, B: Optional[int] = None, tohum: Optional[int] = None) -> Dict[str, Any]:
    A = KOR2_AYAR
    rng = np.random.default_rng(A["tohum"] if tohum is None else tohum)
    auc = kor2_auc(p, y)
    bs = kor2_bootstrap(p, y, kume, B or A["bootstrap"], rng)
    lo, hi = (float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))) if np.isfinite(bs).any() else (np.nan, np.nan)
    return {"n": int(len(p)), "n_BK": int((np.asarray(y) == 1).sum()), "n_BKy": int((np.asarray(y) == 0).sum()),
            "auc": auc, "auc_alt95": lo, "auc_ust95": hi, "karar": kor2_karar(lo, hi, int(len(p)))}


def kor2_kalibrasyon(deneme: Optional[int] = None, yaz: bool = True) -> Dict[str, Any]:
    """Ön kayıt 9: sahte okuyucu (gerçek isabet x kararsız oranı x n) ile TUTTU / TUTMADI / ÖLÇÜLEMEDİ oranları. n yanıtlı grafik = n/2 tam
    çift. Kararsız -> 0; karar verilende doğru olasılığı = isabet (BK için +1, BKy için -1)."""
    import time
    A = KOR2_AYAR
    C = A["kalibrasyon"]
    D = deneme or C["deneme"]
    rng = np.random.default_rng(C["tohum"])
    t0 = time.time()
    tablo = []
    for n in C["n"]:
        nc = n // 2
        y = np.r_[np.ones(nc, int), np.zeros(nc, int)]
        kume = np.r_[np.arange(nc), np.arange(nc)]
        for u in C["kararsiz"]:
            for pi in C["isabet"]:
                say = {"TUTTU (ADAY)": 0, "TUTMADI": 0, "ÖLÇÜLEMEDİ": 0, "YETERSİZ YANIT": 0}
                aucs = []
                for _ in range(D):
                    karar_var = rng.random(n) >= u
                    dogru = rng.random(n) < pi
                    isaret = np.where(y == 1, 1, -1)
                    p = np.where(karar_var, np.where(dogru, isaret, -isaret), 0)
                    auc = kor2_auc(p, y)
                    bs = kor2_bootstrap(p, y, kume, A["bootstrap"], rng)
                    lo, hi = np.nanpercentile(bs, 2.5), np.nanpercentile(bs, 97.5)
                    say[kor2_karar(lo, hi, n)] += 1
                    aucs.append(auc)
                tablo.append({"n": n, "kararsiz": u, "isabet": pi, "deneme": D,
                              "TUTTU": round(say["TUTTU (ADAY)"] / D, 4), "TUTMADI": round(say["TUTMADI"] / D, 4),
                              "OLCULEMEDI": round(say["ÖLÇÜLEMEDİ"] / D, 4), "auc_ortalama": round(float(np.mean(aucs)), 4)})
                bkg2log.info("kalibrasyon n %d u %.2f isabet %.2f: TUTTU %.3f TUTMADI %.3f", n, u, pi, tablo[-1]["TUTTU"],
                             tablo[-1]["TUTMADI"])
    out = {"surum": KOR2_AYAR["surum"], "tohum": C["tohum"], "bootstrap": A["bootstrap"], "deneme": D,
           "karar": f"alt uç > {A['alt_esik']} TUTTU; üst uç < {A['ust_esik']} TUTMADI; aksi ÖLÇÜLEMEDİ; n < {A['min_yanit']} YETERSİZ",
           "tablo": tablo,
           "yanlis_alarm_isabet_050": {f"n{r['n']}_u{r['kararsiz']}": r["TUTTU"] for r in tablo if r["isabet"] == 0.50},
           "sure_sn": round(time.time() - t0, 1)}
    if yaz:
        _kor2_json_yaz(KOR2_KALIBRASYON, out)
    return out


# ---------------------------------------------------------------- KOR2 yanıt ayrıştırma + puanlama (GERÇEK anahtarla yalnız yanıtlar commit edildikten sonra)
_KOR2_KARAR = {"✓": 1, "✗": -1, "?": 0}


def _kor2_bolge_isaret(etiket: Any) -> Optional[int]:
    if not isinstance(etiket, str):
        return None
    e = etiket.strip().lower()
    if e.startswith("yükselir"):
        return 1
    if e.startswith("düşer"):
        return -1
    if e.startswith("belirsiz"):
        return 0
    return None


def kor2_yanit_belge(belgeler: Any) -> Dict[str, Any]:
    """Veritabanı dökümü (belge listesi; {'docs': [...]}, {'gNN': {...}} ya da [{'id', 'data'}]) -> grafik no -> puan + sayım."""
    if isinstance(belgeler, dict):
        if "docs" in belgeler and isinstance(belgeler["docs"], list):
            belgeler = belgeler["docs"]
        elif "yanit" in belgeler and isinstance(belgeler["yanit"], list):
            belgeler = belgeler["yanit"]
        else:
            belgeler = [dict(v, _id=k) if isinstance(v, dict) else v for k, v in belgeler.items()]
    if not isinstance(belgeler, list):
        raise BKG2Hata("yanıt dökümü liste değil")
    puan: Dict[str, int] = {}
    say = {"belge": 0, "bozuk": 0, "genel": 0, "son_bolge_kullanilan": 0, "celiski": 0, "yanitsiz": 0, "kararsiz": 0, "tekrar": 0}
    sb_isaret: Dict[str, int] = {}
    for b in belgeler:
        if isinstance(b, dict) and isinstance(b.get("data"), dict):
            b = dict(b["data"], _id=b.get("id"))
        if not isinstance(b, dict):
            say["bozuk"] += 1
            continue
        say["belge"] += 1
        try:
            no = int(b.get("no") if b.get("no") is not None else str(b.get("_id", ""))[1:])
        except (TypeError, ValueError):
            say["bozuk"] += 1
            continue
        k = f"{no:02d}"
        if k in puan or k in sb_isaret:
            say["tekrar"] += 1
            continue
        genel = _KOR2_KARAR.get(b.get("karar")) if b.get("karar") is not None else None
        if b.get("karar") is not None and genel is None:
            say["bozuk"] += 1
        sb = [_kor2_bolge_isaret(x.get("etiket")) for x in (b.get("bolgeler") or []) if isinstance(x, dict) and x.get("sonBolge")]
        sb = [x for x in sb if x is not None]
        sbi = None
        if sb:
            sbi = sb[0] if all(x == sb[0] for x in sb) else 0
            sb_isaret[k] = sbi
        if genel is not None:
            puan[k] = genel
            say["genel"] += 1
            if sbi is not None and sbi != genel:
                say["celiski"] += 1
        elif sbi is not None:
            puan[k] = sbi
            say["son_bolge_kullanilan"] += 1
        else:
            say["yanitsiz"] += 1
    say["kararsiz"] = int(sum(v == 0 for v in puan.values()))
    return {"puan": puan, "son_bolge": sb_isaret, "sayim": say}


def kor2_yanit_metin(metin: str) -> Dict[str, Any]:
    """Model okuyucu: `no|puan|gerekçe` (puan 1-5). Bozuk / tekrar / aralık dışı sayılır."""
    import re
    puan: Dict[str, int] = {}
    say = {"satir": 0, "bozuk": 0, "tekrar": 0}
    for s in metin.splitlines():
        s = s.strip()
        if not s or "|" not in s or re.fullmatch(r"[\|\-\s:]+", s) or re.match(r"^\|?\s*(no|numara|number)\s*\|", s, re.I):
            continue
        say["satir"] += 1
        m = re.match(r"^\|?\s*\**\s*(\d{1,2})\s*\**\s*\|\s*\**\s*([1-5])\s*\**\s*\|", s)
        if not m or not (1 <= int(m.group(1)) <= 60):
            say["bozuk"] += 1
            continue
        k = f"{int(m.group(1)):02d}"
        if k in puan:
            say["tekrar"] += 1
            continue
        puan[k] = int(m.group(2))
    return {"puan": puan, "son_bolge": {}, "sayim": say}


def kor2_puan(yanit_yol: str, okuyucu: str, anahtar_yol: Optional[str] = None, yaz: bool = True,
              cikti_dizin: Optional[str] = None, B: Optional[int] = None, karistirma: Optional[int] = None) -> Dict[str, Any]:
    """Ön kayıt 7-8. Yanıt: .json -> veritabanı dökümü (Cemal), aksi metin `no|puan|gerekçe` (model okuyucu; karar 'bilgi').
    Çıktı yalnız toplu ölçü (grafik başına sınıf yazılmaz)."""
    import re
    from scipy.stats import binomtest
    A = KOR2_AYAR
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", okuyucu):
        raise BKG2Hata("okuyucu adı yalnız harf / rakam / _ -")
    K = _kor2_anahtar(anahtar_yol)
    G = K["grafik"]
    try:
        with open(yanit_yol, encoding="utf-8") as f:
            ham = f.read()
    except OSError as ex:
        raise BKG2Hata(f"yanıt okunamadı: {ex}") from ex
    json_mu = yanit_yol.lower().endswith(".json")
    if json_mu:
        try:
            Y = kor2_yanit_belge(json.loads(ham))
        except ValueError as ex:
            raise BKG2Hata(f"yanıt JSON değil: {ex}") from ex
    else:
        Y = kor2_yanit_metin(ham)
    ks = sorted(k for k in Y["puan"] if k in G)
    bilinmeyen = sorted(k for k in Y["puan"] if k not in G)
    p = np.array([Y["puan"][k] for k in ks], dtype=float)
    y = np.array([1 if G[k]["sinif"] == "BK" else 0 for k in ks], dtype=int)
    kume = np.array([G[k]["cift"] for k in ks], dtype=int)
    oz = kor2_olc(p, y, kume, B=B) if len(ks) else {"n": 0, "auc": float("nan"), "auc_alt95": float("nan"),
                                                     "auc_ust95": float("nan"), "karar": "YETERSİZ YANIT"}
    sonuc: Dict[str, Any] = {"surum": A["surum"], "okuyucu": okuyucu, "bicim": "veritabanı" if json_mu else "metin 1-5",
                             "anahtar_sha256": _kor2_sha(anahtar_yol or KOR2_ANAHTAR), "yanit_sha256": _kor2_sha(yanit_yol),
                             "beklenen": len(G), "yanitli": len(ks), "bilinmeyen_no": len(bilinmeyen), "sayim": Y["sayim"], "olcu": oz}
    if not json_mu:
        sonuc["olcu"]["karar"] = "bilgi (model okuyucu): " + oz["karar"]
    if oz["n"] >= 1 and np.isfinite(oz.get("auc", np.nan)):
        orta = 3 if not json_mu else 0
        karar_ver = p != orta
        if karar_ver.any():
            dogru = ((p > orta) & (y == 1)) | ((p < orta) & (y == 0))
            k_d, k_n = int(dogru[karar_ver].sum()), int(karar_ver.sum())
            sonuc["isabet"] = {"karar_verilen": k_n, "dogru": k_d, "isabet": round(k_d / k_n, 4),
                               "binom_p_iki_yanli": float(binomtest(k_d, k_n, 0.5, alternative="two-sided").pvalue)}
        rng = np.random.default_rng(A["tohum"] + 1)
        Rn = karistirma or A["karistirma"]
        gozlenen = abs(oz["auc"] - 0.5)
        ust = 0
        for _ in range(Rn):
            ust += abs(kor2_auc(p, rng.permutation(y)) - 0.5) >= gozlenen - 1e-12
        sonuc["karistirma_p"] = round((ust + 1) / (Rn + 1), 5)
        sb = {k: v for k, v in Y["son_bolge"].items() if k in G}
        sonuc["son_bolge"] = {f"isaret_{s:+d}": {"n": int(sum(v == s for v in sb.values())),
                                                 "BK_payi": (round(float(np.mean([G[k]["sinif"] == "BK" for k, v in sb.items() if v == s])), 4)
                                                             if any(v == s for v in sb.values()) else None)} for s in (1, 0, -1)}
    if yaz:
        d = cikti_dizin or GORSEL2_DIZIN
        _kor2_json_yaz(os.path.join(d, f"KOR2_PUAN_{okuyucu}.json"), sonuc)
    bkg2log.info("KOR2 puan %s: n %d, AUC %s, karar %s", okuyucu, oz["n"], oz.get("auc"), sonuc["olcu"]["karar"])
    return sonuc


_KOR2_HTML = r"""<title>__BASLIK__</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Yerleşim: tek sütun, telefon önce; üstte ilerleme ve gezinme, ortada büyük grafik, altta kontroller, işaretler ve yanıt kaydı */
:root{
  --zemin:#f6f7f5; --yuzey:#ffffff; --yazi:#1d2321; --soluk:#66706b; --cizgi:#dfe3e0;
  --vurgu:#1f4e9c; --yuk:#1a9850; --dus:#d73027; --hyuk:rgba(26,152,80,.35); --hdus:rgba(215,48,39,.35);
  --ema50:#f28e2b; --ema200:#1f4e9c; --bb:#7b3294; --izgara:rgba(0,0,0,.06); --yuz:#444b48;
  --sec-zemin:#1d2321; --sec-yazi:#ffffff;
  --b-dus:rgba(215,48,39,.18); --b-yuk:rgba(26,152,80,.18); --b-bel:rgba(102,112,107,.20); --b-cizgi:#1d2321;
  --b-kenar-dus:rgba(215,48,39,.55); --b-kenar-yuk:rgba(26,152,80,.55); --b-kenar-bel:rgba(102,112,107,.55);
  --isk-vurgu:#c26a00; --isk-yazi:#ffffff; --renkli-yazi:#ffffff; --rozet-zemin:#1d2321; --rozet-yazi:#ffffff;
  --uyari-zemin:#fff4e0; --uyari-kenar:#c26a00; --hata:#b3261e; --tamam:#1a7f45; --ortu:rgba(246,247,245,.92);
  --yazi-f:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --zemin:#111413; --yuzey:#181c1a; --yazi:#e7ebe9; --soluk:#98a29d; --cizgi:#2b322f;
  --vurgu:#7aa7f0; --yuk:#3cc46f; --dus:#f0605a; --hyuk:rgba(60,196,111,.35); --hdus:rgba(240,96,90,.35);
  --ema50:#f5a35a; --ema200:#7aa7f0; --bb:#c08ae0; --izgara:rgba(255,255,255,.06); --yuz:#b9c2be;
  --sec-zemin:#e7ebe9; --sec-yazi:#111413;
  --b-dus:rgba(240,96,90,.22); --b-yuk:rgba(60,196,111,.20); --b-bel:rgba(152,162,157,.20); --b-cizgi:#e7ebe9;
  --b-kenar-dus:rgba(240,96,90,.6); --b-kenar-yuk:rgba(60,196,111,.6); --b-kenar-bel:rgba(152,162,157,.6);
  --isk-vurgu:#f0a040; --isk-yazi:#111413; --renkli-yazi:#ffffff; --rozet-zemin:#e7ebe9; --rozet-yazi:#111413;
  --uyari-zemin:#2a2216; --uyari-kenar:#f0a040; --hata:#ff8a80; --tamam:#5fd08f; --ortu:rgba(24,28,26,.92); color-scheme:dark}}
:root[data-theme="dark"]{
  --zemin:#111413; --yuzey:#181c1a; --yazi:#e7ebe9; --soluk:#98a29d; --cizgi:#2b322f;
  --vurgu:#7aa7f0; --yuk:#3cc46f; --dus:#f0605a; --hyuk:rgba(60,196,111,.35); --hdus:rgba(240,96,90,.35);
  --ema50:#f5a35a; --ema200:#7aa7f0; --bb:#c08ae0; --izgara:rgba(255,255,255,.06); --yuz:#b9c2be;
  --sec-zemin:#e7ebe9; --sec-yazi:#111413;
  --b-dus:rgba(240,96,90,.22); --b-yuk:rgba(60,196,111,.20); --b-bel:rgba(152,162,157,.20); --b-cizgi:#e7ebe9;
  --b-kenar-dus:rgba(240,96,90,.6); --b-kenar-yuk:rgba(60,196,111,.6); --b-kenar-bel:rgba(152,162,157,.6);
  --isk-vurgu:#f0a040; --isk-yazi:#111413; --renkli-yazi:#ffffff; --rozet-zemin:#e7ebe9; --rozet-yazi:#111413;
  --uyari-zemin:#2a2216; --uyari-kenar:#f0a040; --hata:#ff8a80; --tamam:#5fd08f; --ortu:rgba(24,28,26,.92); color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{background:var(--zemin);color:var(--yazi);font-family:var(--yazi-f);font-size:15px;overflow-x:hidden}
.sar{max-width:900px;margin:0 auto;display:flex;flex-direction:column;gap:10px;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));
  padding-block:10px 28px}
.ilerleme{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.ilerleme b{font-size:15px;font-variant-numeric:tabular-nums}
.cubuk{flex:1 1 100%;height:6px;border-radius:3px;background:var(--cizgi);overflow:hidden}
.cubuk i{display:block;height:100%;background:var(--yuk);width:0}
.ust{display:flex;align-items:center;justify-content:space-between;gap:8px}
.ust h1{font-size:19px;margin:0;font-variant-numeric:tabular-nums;text-wrap:balance}
.durum{font-size:13px;color:var(--soluk);min-height:1em}
.kayit{font-size:13px;color:var(--soluk);min-height:1em}
.kayit.tamam{color:var(--tamam)} .kayit.hata{color:var(--hata)}
.uyari{font-size:13px;line-height:1.4;padding:8px 10px;border-radius:10px;border:1px solid var(--uyari-kenar);background:var(--uyari-zemin);color:var(--yazi)}
.not{font-size:13px;color:var(--soluk);margin:0;line-height:1.4}
button{font:inherit;min-height:44px;min-width:44px;padding:0 12px;border-radius:10px;border:1px solid var(--cizgi);
  background:var(--yuzey);color:var(--yazi);cursor:pointer;touch-action:manipulation}
button:focus-visible{outline:2px solid var(--vurgu);outline-offset:2px}
button[aria-pressed="true"]{background:var(--sec-zemin);color:var(--sec-yazi);border-color:var(--sec-zemin)}
button:disabled{opacity:.35;cursor:not-allowed}
.gez{font-size:24px;line-height:1;width:52px}
#grafik{height:60vh;min-height:300px;width:100%;border:1px solid var(--cizgi);border-radius:10px;overflow:hidden;
  background:var(--yuzey);position:relative}
.yukleme{position:absolute;inset:0;z-index:5;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;
  background:var(--ortu);color:var(--yazi);font-size:15px;text-align:center;padding:16px}
.sira{display:flex;flex-wrap:wrap;gap:8px}
.sira > button{flex:1 1 0;min-width:0;padding:0 6px}
.etiket{font-size:12px;color:var(--soluk);letter-spacing:.04em;text-transform:uppercase;margin:4px 0 -2px}
.isaret > button{font-weight:600}
.isaret > button[data-i="✗"][aria-pressed="true"]{background:var(--dus);border-color:var(--dus);color:var(--renkli-yazi)}
.isaret > button[data-i="?"][aria-pressed="true"]{background:var(--soluk);border-color:var(--soluk);color:var(--renkli-yazi)}
.isaret > button[data-i="✓"][aria-pressed="true"]{background:var(--yuk);border-color:var(--yuk);color:var(--renkli-yazi)}
.lejant{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;color:var(--soluk)}
.lejant i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:4px;border-radius:2px}
textarea{width:100%;min-height:96px;font:14px ui-monospace,Menlo,Consolas,monospace;background:var(--yuzey);color:var(--yazi);
  border:1px solid var(--cizgi);border-radius:10px;padding:8px;resize:vertical}
.yanit{display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--cizgi);padding-top:12px;margin-top:4px}
.yanit h2{font-size:16px;margin:0}
#grafik.isk{border-color:var(--isk-vurgu);box-shadow:0 0 0 2px var(--isk-vurgu)}
#bolge-ac{font-weight:600}
#bolge-ac[aria-pressed="true"]{background:var(--isk-vurgu);border-color:var(--isk-vurgu);color:var(--isk-yazi)}
.katman{position:absolute;left:0;top:0;pointer-events:none;overflow:hidden;z-index:3}
.bant{position:absolute;top:0;bottom:0;border-left:1px solid;border-right:1px solid}
.bant.dus{background:var(--b-dus);border-color:var(--b-kenar-dus)}
.bant.yuk{background:var(--b-yuk);border-color:var(--b-kenar-yuk)}
.bant.bel{background:var(--b-bel);border-color:var(--b-kenar-bel)}
.dikey{position:absolute;top:0;bottom:0;width:0;border-left:1.5px dashed var(--b-cizgi)}
.ipucu{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:14px;padding:6px 6px 6px 12px;
  border:1px solid var(--isk-vurgu);border-radius:10px;background:var(--yuzey)}
.etsec{display:flex;flex-direction:column;gap:8px;padding:10px;border:1px solid var(--isk-vurgu);border-radius:10px;background:var(--yuzey)}
.etsec .etiket{margin:0}
.etiketler{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.etiketler button{min-height:56px;font-weight:600;line-height:1.2;padding:6px 8px;text-wrap:balance}
.etiketler button[data-e="b"]{grid-column:1 / -1}
.etiketler .e-dus{border-color:var(--b-kenar-dus);background:var(--b-dus);color:var(--yazi)}
.etiketler .e-yuk{border-color:var(--b-kenar-yuk);background:var(--b-yuk);color:var(--yazi)}
.etiketler .e-bel{border-color:var(--b-kenar-bel);background:var(--b-bel);color:var(--yazi)}
.bolgeler{display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--cizgi);padding-top:12px;margin-top:4px}
.bolgeler h2{font-size:16px;margin:0}
#blist{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
#blist li{display:flex;align-items:center;gap:10px;border:1px solid var(--cizgi);border-radius:10px;padding:6px 6px 6px 10px;background:var(--yuzey)}
.bnokta{flex:0 0 12px;height:28px;border-radius:4px;border:1px solid}
.bnokta.dus{background:var(--b-dus);border-color:var(--b-kenar-dus)}
.bnokta.yuk{background:var(--b-yuk);border-color:var(--b-kenar-yuk)}
.bnokta.bel{background:var(--b-bel);border-color:var(--b-kenar-bel)}
.bmetin{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}
.bmetin b{font-size:14px}
.bmetin span{font-size:12px;color:var(--soluk)}
.bmetin .rozet{align-self:flex-start;font-size:11px;font-weight:700;letter-spacing:.03em;color:var(--rozet-yazi);
  background:var(--rozet-zemin);border-radius:6px;padding:2px 6px}
</style>
<div class="sar">
  <div class="ilerleme">
    <b id="ilerleme">0 / __N__ yanıtlandı</b>
    <button id="ilk-yanitsiz">İlk yanıtsıza git</button>
    <div class="cubuk" aria-hidden="true"><i id="cubuk"></i></div>
  </div>
  <p class="not">__N__ grafik. Son mum sinyal günüdür, sonrası gizli. Yarısı sonraki 60 günde +%50 ve üstü, yarısı -%33 ve altı kapattı. Her grafikte kararını ver; istersen bölge işaretle. Yanıtların kendiliğinden kaydedilir; ara verip sürdürebilirsin.</p>
  <div class="uyari" id="uyari" hidden>Yalnız bu cihazda kayıtlı; bitince [Yanıtları kopyala].</div>
  <div class="kayit" id="kayit" role="status" aria-live="polite"></div>
  <div class="ust">
    <button id="geri" class="gez" aria-label="Önceki grafik">‹</button>
    <div style="text-align:center;min-width:0">
      <h1 id="sayac">Grafik 1 / __N__</h1>
      <div class="durum" id="durum">işaret yok</div>
    </div>
    <button id="ileri" class="gez" aria-label="Sonraki grafik">›</button>
  </div>
  <div id="grafik" role="img" aria-label="Mum grafiği; son mum sinyal günü, kapanış 100">
    <div class="yukleme" id="yuk" hidden><span id="yuk-yazi">Grafik yükleniyor…</span><button id="yuk-tekrar" hidden>Yeniden dene</button></div>
  </div>
  <div class="lejant" id="lejant"></div>
  <div class="sira"><button id="bolge-ac" aria-pressed="false">Bölge işaretle</button></div>
  <div class="ipucu" id="bipucu" hidden><span id="bipucu-yazi">Bölgenin BAŞ mumuna dokun.</span><button id="bvazgec">Vazgeç</button></div>
  <div class="etsec" id="etsec" hidden>
    <div class="etiket" id="etsec-baslik">Bu bölge ne?</div>
    <div class="etiketler">
      <button data-e="dA" class="e-dus">Düşer: aşağı eğim</button><button data-e="dT" class="e-dus">Düşer: tavan savunması</button>
      <button data-e="yT" class="e-yuk">Yükselir: taban savunması</button><button data-e="yB" class="e-yuk">Yükselir: başka</button>
      <button data-e="b" class="e-bel">Belirsiz</button>
    </div>
    <button id="evazgec">Vazgeç</button>
  </div>
  <div class="sira" id="zd">
    <button id="zd-G" data-z="G">Günlük</button><button id="zd-H" data-z="H">Haftalık</button><button id="zd-A" data-z="A">Aylık</button>
  </div>
  <div class="sira">
    <button id="olcek">Doğrusal</button><button id="tumu">Tümünü göster</button><button id="son">Son 120 mum</button>
  </div>
  <div class="sira" id="gst">
    <button id="g-ema50" data-g="ema50">EMA50</button><button id="g-ema200" data-g="ema200">EMA200</button><button id="g-bb" data-g="bb">Bollinger</button>
  </div>
  <div class="etiket">Kararın</div>
  <div class="sira isaret" id="isr">
    <button id="i-x" data-i="✗">✗ Olmaz</button><button id="i-q" data-i="?">? Kararsız</button><button id="i-v" data-i="✓">✓ Yükselir</button>
  </div>
  <div class="bolgeler">
    <h2>Bölgelerim</h2>
    <ul id="blist"></ul>
    <p class="not" id="bbos">Bu grafikte bölge yok. [Bölge işaretle] ile baş ve son mumuna dokun.</p>
  </div>
  <div class="yanit">
    <h2>Yanıtlarım</h2>
    <textarea id="yanitlar" readonly aria-label="Yanıtlarım"></textarea>
    <button id="kopyala">Yanıtları kopyala</button>
    <div class="durum" id="kdurum"></div>
  </div>
</div>
<script src="__LWC__"></script>
<script>
(function(){
"use strict";
var N=__N__, SET="__SET__", KEY="korgrafik:"+SET;
window.__KOR2_V=window.__KOR2_V||{};
var $=function(id){return document.getElementById(id)};
function pad(n){return (n<10?"0":"")+n}
var ETK={dA:{ad:"düşer: aşağı eğim",s:"dus"},dT:{ad:"düşer: tavan savunması",s:"dus"},yT:{ad:"yükselir: taban savunması",s:"yuk"},
  yB:{ad:"yükselir: başka",s:"yuk"},b:{ad:"belirsiz",s:"bel"}};
var ZAD={G:"Günlük",H:"Haftalık",A:"Aylık"};
var KARAR={"✓":1,"✗":1,"?":1};
/* ---- durum ---- yanıt: st.y["k"] = {karar, bolge:[{b,s,e,z,son}], guncel} ; bölge sırası GÜNLÜK mum sırası */
var st={i:0,z:"G",log:false,g:{ema50:true,ema200:true,bb:false},y:{}};
function oku(k){try{return localStorage.getItem(k)}catch(e){return null}}
function yaz(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function tamsayi(x){return typeof x==="number"&&isFinite(x)&&Math.floor(x)===x&&x>=0}
function bolgeGecerli(B){return B&&tamsayi(B.b)&&tamsayi(B.s)&&B.b<=B.s&&typeof B.e==="string"&&ETK.hasOwnProperty(B.e)&&
  typeof B.z==="string"&&B.z.length===1&&"GHA".indexOf(B.z)>=0}
function yGecerli(o){if(!o||typeof o!=="object")return null;var y={karar:(typeof o.karar==="string"&&KARAR.hasOwnProperty(o.karar))?o.karar:null,
  bolge:[],guncel:(typeof o.guncel==="number"&&isFinite(o.guncel))?o.guncel:0};
  if(Array.isArray(o.bolge))o.bolge.forEach(function(B){if(bolgeGecerli(B))y.bolge.push({b:B.b,s:B.s,e:B.e,z:B.z,son:!!B.son})});return y}
try{var s0=JSON.parse(oku(KEY)||"null");if(s0&&typeof s0==="object"){
  if(typeof s0.i==="number"&&s0.i>=0&&s0.i<N)st.i=Math.floor(s0.i);if(typeof s0.z==="string"&&s0.z.length===1&&"GHA".indexOf(s0.z)>=0)st.z=s0.z;
  if(typeof s0.log==="boolean")st.log=s0.log;if(s0.g)for(var gk in st.g)if(typeof s0.g[gk]==="boolean")st.g[gk]=s0.g[gk];
  if(s0.y&&typeof s0.y==="object")for(var yk0 in s0.y){var gn=parseInt(yk0,10);if(gn>=1&&gn<=N){var yy=yGecerli(s0.y[yk0]);if(yy)st.y[String(gn)]=yy}}}}catch(e){}
function sakla(){yaz(KEY,JSON.stringify(st))}
function yan(k){return st.y[String(k)]||null}
function yanitli(k){var y=yan(k);return !!(y&&(y.karar||y.bolge.some(function(B){return B.son})))}
function degisti(k){var y=st.y[String(k)];if(!y)return;y.guncel=Date.now();sakla();dbYaz(k)}
function yOl(k){return st.y[String(k)]||(st.y[String(k)]={karar:null,bolge:[],guncel:0})}
/* ---- kayıt: yerel + sayfa veritabanı (varsa) ---- */
var db=null,yzD={},hataVar=false;
function kayitDurum(m,tur){var e=$("kayit");e.textContent=m;e.className="kayit"+(tur?" "+tur:"")}
function zamanli(p,ms){return new Promise(function(ok,red){var t=setTimeout(function(){red({code:"zaman_asimi"})},ms);
  Promise.resolve(p).then(function(v){clearTimeout(t);ok(v)},function(e){clearTimeout(t);red(e)})})}
function belgeId(k){return "g"+pad(k)}
function belge(k){var y=yan(k)||{karar:null,bolge:[],guncel:0};
  return {no:k,karar:y.karar||null,bolgeler:y.bolge.map(function(B){return {zd:B.z,bas:B.b,son:B.s,etiket:(ETK[B.e]||ETK.b).ad,sonBolge:!!B.son}}),
    guncel:y.guncel||0,surum:SET}}
function etiketKod(t){for(var k in ETK)if(ETK[k].ad===t)return k;return "b"}
function belgedenY(d){if(!d||typeof d!=="object")return null;var o={karar:d.karar,guncel:d.guncel,bolge:[]};
  if(Array.isArray(d.bolgeler))d.bolgeler.forEach(function(x){if(x&&typeof x==="object")o.bolge.push({b:x.bas,s:x.son,z:x.zd,e:etiketKod(x.etiket),son:x.sonBolge===true})});
  return yGecerli(o)}
function yzOl(k){return yzD[k]||(yzD[k]={c:false,kirli:false,son:null,t:0,tekrar:0})}
function bekleyenYok(){for(var k in yzD){var d=yzD[k];if(d.c||d.kirli||d.t)return false}return true}
function dbYaz(k){if(!db)return;var d=yzOl(k);if(d.t)clearTimeout(d.t);d.t=setTimeout(function(){d.t=0;dbYazHemen(k)},600)}
function dbYazHemen(k){var d=yzOl(k);if(d.c){d.kirli=true;return}var b=belge(k),s=JSON.stringify(b);d.kirli=false;
  if(s===d.son){if(bekleyenYok()&&!hataVar)kayitDurum("kaydedildi ✓","tamam");return}
  d.c=true;kayitDurum("kaydediliyor…");var p;try{p=db.collection("yanit").doc(belgeId(k)).set(b)}catch(e){p=Promise.reject(e)}
  Promise.resolve(p).then(function(){d.c=false;d.son=s;d.tekrar=0;hataVar=false;
      if(d.kirli){dbYazHemen(k);return}if(bekleyenYok())kayitDurum("kaydedildi ✓","tamam")},
    function(e){d.c=false;var kod=e&&e.code;
      if(kod==="unavailable"&&d.tekrar<1){d.tekrar++;setTimeout(function(){dbYazHemen(k)},400+Math.floor(Math.random()*900));return}
      d.tekrar=0;hataVar=true;kayitDurum("kaydedilemedi, cihazda duruyor","hata");
      if(d.kirli){d.kirli=false;setTimeout(function(){dbYazHemen(k)},2000)}})}
function yerelMod(){db=null;$("uyari").hidden=false;kayitDurum("yalnız bu cihazda kayıtlı")}
function birlestir(docs){var gor={},ileri=[];
  (docs||[]).forEach(function(sn){try{if(!sn||sn.exists===false)return;var d=typeof sn.data==="function"?sn.data():null;if(!d)return;
    var k=parseInt(String(sn.id||"").replace(/^g/,""),10);if(!(k>=1&&k<=N)){k=d.no;if(!(typeof k==="number"&&k>=1&&k<=N))return}
    var y=belgedenY(d);if(!y)return;gor[k]=1;var yl=yan(k);
    if(!yl||y.guncel>yl.guncel){st.y[String(k)]=y;yzOl(k).son=JSON.stringify(belge(k))}
    else if(yl.guncel>y.guncel)ileri.push(k);else yzOl(k).son=JSON.stringify(belge(k))}catch(e){}});
  for(var kk in st.y){var n=parseInt(kk,10);if(!gor[n]&&st.y[kk].guncel>0)ileri.push(n)}
  sakla();goster(false);ileri.forEach(dbYaz);return ileri.length}
function dbBaslat(){var c=window.claude;
  if(!c||typeof c.use!=="function"){yerelMod();return}
  kayitDurum("kayıtlar okunuyor…");var u;try{u=c.use("db")}catch(e){yerelMod();return}
  zamanli(u,10000).then(function(x){if(!x){yerelMod();return}db=x;$("uyari").hidden=true;
    var q;try{q=db.collection("yanit").get()}catch(e){q=Promise.reject(e)}
    zamanli(q,10000).then(function(sn){var n=birlestir(sn&&sn.docs);if(!n)kayitDurum("kayıtlar yüklendi ✓","tamam")},
      function(){kayitDurum("kayıtlar okunamadı; yanıtların bu cihazda, yazma denenecek","hata")})},
    function(){yerelMod()})}
/* ---- grafik ---- */
if(typeof LightweightCharts==="undefined"){$("grafik").textContent="Grafik kütüphanesi yüklenemedi; bağlantıyı denetleyip sayfayı yenile.";}
var LW=typeof LightweightCharts!=="undefined";
function tok(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
function sahte(ay,sira){return Date.UTC(2200,-ay,1+sira)/1000}
function ayOnce(t){var d=new Date(t*1000);return (2200-d.getUTCFullYear())*12-d.getUTCMonth()}
function ayYazi(a){if(a<=0)return "sinyal ayı";if(a<12)return "-"+a+" ay";var y=Math.floor(a/12),m=a%12;return "-"+y+" yıl"+(m?" "+m+" ay":"")}
var zIdx=new Map(),zN=0;
function fiyat(p){if(!(p>=0))return "";return p>=1000?p.toFixed(0):p>=100?p.toFixed(1):p>0?p.toPrecision(4):"0"}
var FMT={type:"price",precision:4,minMove:0.0001};
var ch=null,sMum,sHac,sE50,sE200,sBu,sBo,sBa,cizgi100=null;
if(LW){
ch=LightweightCharts.createChart($("grafik"),{autoSize:true,
  layout:{background:{type:"solid",color:tok("--yuzey")},textColor:tok("--yuz"),fontSize:12},
  grid:{vertLines:{color:tok("--izgara")},horzLines:{color:tok("--izgara")}},
  rightPriceScale:{borderColor:tok("--cizgi"),scaleMargins:{top:0.06,bottom:0.22}},
  timeScale:{borderColor:tok("--cizgi"),rightOffset:7,barSpacing:8,minBarSpacing:0.3,
    tickMarkFormatter:function(t,tip){var a=ayOnce(t);if(tip===0){return a<=0?"0":"-"+Math.round(a/12)+" yıl"}if(tip===1){return a<=0?"0":"-"+a+" ay"}return ""}},
  localization:{locale:"tr-TR",priceFormatter:fiyat,
    timeFormatter:function(t){var i=zIdx.get(t);var a=ayOnce(t);return ayYazi(a)+(i!==undefined?" · "+(zN-1-i)+" mum önce":"")}},
  crosshair:{mode:0},
  handleScroll:{mouseWheel:true,pressedMouseMove:true,horzTouchDrag:true,vertTouchDrag:false},
  handleScale:{mouseWheel:true,pinch:true,axisPressedMouseMove:true,axisDoubleClickReset:true}});
sMum=ch.addCandlestickSeries({borderVisible:false,priceLineVisible:false,lastValueVisible:true,priceFormat:FMT});
sHac=ch.addHistogramSeries({priceScaleId:"hacim",priceFormat:{type:"volume"},priceLineVisible:false,lastValueVisible:false});
ch.priceScale("hacim").applyOptions({scaleMargins:{top:0.8,bottom:0}});
var cizgi=function(){return ch.addLineSeries({lineWidth:2,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,priceFormat:FMT})};
sE50=cizgi();sE200=cizgi();sBu=cizgi();sBo=cizgi();sBa=cizgi();
[sBu,sBa].forEach(function(s){s.applyOptions({lineWidth:1,lineStyle:2})});sBo.applyOptions({lineWidth:1});
}
function renkle(){if(!LW)return;
  ch.applyOptions({layout:{background:{type:"solid",color:tok("--yuzey")},textColor:tok("--yuz")},
    grid:{vertLines:{color:tok("--izgara")},horzLines:{color:tok("--izgara")}},
    rightPriceScale:{borderColor:tok("--cizgi")},timeScale:{borderColor:tok("--cizgi")}});
  sMum.applyOptions({upColor:tok("--yuk"),downColor:tok("--dus"),wickUpColor:tok("--yuk"),wickDownColor:tok("--dus")});
  sE50.applyOptions({color:tok("--ema50")});sE200.applyOptions({color:tok("--ema200")});
  [sBu,sBo,sBa].forEach(function(s){s.applyOptions({color:tok("--bb")})});
  if(cizgi100)sMum.removePriceLine(cizgi100);
  cizgi100=sMum.createPriceLine({price:100,color:tok("--soluk"),lineWidth:1,lineStyle:1,axisLabelVisible:false,title:""});
  $("lejant").innerHTML='<span><i style="background:'+tok("--ema50")+'"></i>EMA50</span><span><i style="background:'+tok("--ema200")+'"></i>EMA200</span><span><i style="background:'+tok("--bb")+'"></i>Bollinger (20, 2)</span><span>Son kapanış = 100</span>';
}
function ema(c,m){if(c.length<m)return null;var k=2/(m+1),e=c[0],o=new Array(c.length);for(var i=0;i<c.length;i++){e=i?c[i]*k+e*(1-k):c[0];o[i]=i<m-1?null:e}return o}
function bb(c,n,s){var u=[],o=[],a=[];for(var i=0;i<c.length;i++){if(i<n-1){u.push(null);o.push(null);a.push(null);continue}
  var t=0,q=0;for(var j=i-n+1;j<=i;j++){t+=c[j];q+=c[j]*c[j]}var m=t/n,sd=Math.sqrt(Math.max(0,q/n-m*m));o.push(m);u.push(m+s*sd);a.push(m-s*sd)}return {u:u,o:o,a:a}}
function hazirla(S){var n=S.c.length,t=new Array(n),sira=0;for(var i=0;i<n;i++){sira=(i>0&&S.ay[i]===S.ay[i-1])?sira+1:0;t[i]=sahte(S.ay[i],sira)}return t}
function cizgiVeri(t,x){var o=[];if(!x)return o;for(var i=0;i<t.length;i++)if(x[i]!==null)o.push({time:t[i],value:x[i]});return o}
/* ---- tembel veri yükleme: v/NN.js -> window.__KOR2_V[NN] ---- */
function veri(n){return window.__KOR2_V[n]||null}
var yk={},bekle={};
function yukle(n,cb){if(!(n>=1&&n<=N)){if(cb)cb(false);return}if(veri(n)){if(cb)cb(true);return}
  (bekle[n]=bekle[n]||[]);if(cb)bekle[n].push(cb);if(yk[n]==="y")return;yk[n]="y";
  var sc=document.createElement("script");sc.src="v/"+pad(n)+".js";sc.async=true;
  function bit(ok){yk[n]=ok?"t":"h";var L=bekle[n]||[];bekle[n]=[];L.forEach(function(f){try{f(ok)}catch(e){}})}
  sc.onload=function(){bit(!!veri(n))};sc.onerror=function(){try{sc.parentNode.removeChild(sc)}catch(e){}bit(false)};
  (document.head||document.documentElement).appendChild(sc)}
function yukDurum(d){$("yuk").hidden=!d;$("yuk-yazi").textContent=d==="h"?"Grafik verisi yüklenemedi.":"Grafik yükleniyor…";$("yuk-tekrar").hidden=d!=="h"}
$("yuk-tekrar").onclick=function(){var n=st.i+1;yk[n]=undefined;goster(true)};
var ind={},gb=null,gs=null,gun2bar=null,Dk=null;
function goster(acilis){
  var n=st.i+1,D=veri(n);Dk=D;
  arayuz();
  if(!LW)return;
  if(!D){yukDurum("y");gun2bar=null;sMum.setData([]);sHac.setData([]);[sE50,sE200,sBu,sBo,sBa].forEach(function(s){s.setData([])});ciz();
    yukle(n,function(ok){if(st.i+1!==n)return;if(ok)goster(true);else yukDurum("h")});return}
  yukDurum(null);
  var S=D[st.z],t=hazirla(S),m=[],h=[],i;
  zIdx=new Map();for(i=0;i<S.c.length;i++)zIdx.set(t[i],i);zN=S.c.length;
  var up=tok("--hyuk"),dn=tok("--hdus");
  for(i=0;i<zN;i++){m.push({time:t[i],open:S.o[i],high:S.h[i],low:S.l[i],close:S.c[i]});h.push({time:t[i],value:S.v[i],color:S.c[i]>=S.o[i]?up:dn})}
  sMum.setData(m);sHac.setData(h);
  ind={ema50:ema(S.c,50),ema200:ema(S.c,200)};var b=bb(S.c,20,2);ind.bb=S.c.length>=20?b:null;
  sE50.setData(st.g.ema50&&ind.ema50?cizgiVeri(t,ind.ema50):[]);
  sE200.setData(st.g.ema200&&ind.ema200?cizgiVeri(t,ind.ema200):[]);
  var bon=st.g.bb&&ind.bb;sBu.setData(bon?cizgiVeri(t,b.u):[]);sBo.setData(bon?cizgiVeri(t,b.o):[]);sBa.setData(bon?cizgiVeri(t,b.a):[]);
  ch.priceScale("right").applyOptions({mode:st.log?1:0});
  eslem(D,S);
  if(acilis)sonGoster();
  arayuz();ciz();
  yukle(n+1);yukle(n-1);
}
function sonGoster(){if(!LW||!zN)return;ch.timeScale().setVisibleLogicalRange({from:Math.max(-0.5,zN-120),to:zN-1+7})}
function ilerleme(){var c=0;for(var k=1;k<=N;k++)if(yanitli(k))c++;$("ilerleme").textContent=c+" / "+N+" yanıtlandı";$("cubuk").style.width=(100*c/N)+"%";
  $("ilk-yanitsiz").disabled=c===N}
function arayuz(){
  $("sayac").textContent="Grafik "+(st.i+1)+" / "+N;
  $("geri").disabled=st.i===0;$("ileri").disabled=st.i===N-1;
  ["G","H","A"].forEach(function(z){$("zd-"+z).setAttribute("aria-pressed",String(st.z===z))});
  $("olcek").textContent=st.log?"Log":"Doğrusal";$("olcek").setAttribute("aria-pressed",String(st.log));
  ["ema50","ema200","bb"].forEach(function(g){var b=$("g-"+g);var var_=!Dk||!!ind[g];b.disabled=!var_;b.setAttribute("aria-pressed",String(!!(st.g[g]&&var_)));
    b.title=var_?"":"Bu zaman diliminde yeterli mum yok"});
  var y=yan(st.i+1),cur=(y&&y.karar)||"";
  Array.prototype.forEach.call(document.querySelectorAll("#isr button"),function(b){b.setAttribute("aria-pressed",String(b.dataset.i===cur))});
  $("durum").textContent=cur?("kararın: "+cur):(yanitli(st.i+1)?"son bölge işaretli":"karar yok");
  var sat=[];for(var k=1;k<=N;k++){var yk2=yan(k);if(!yk2)continue;if(yk2.karar)sat.push(k+"|"+yk2.karar);
    yk2.bolge.forEach(function(B){sat.push(k+"|bölge|"+B.z+"|"+B.b+"-"+B.s+"|"+(ETK[B.e]||ETK.b).ad+(B.son?"|son":""))})}
  $("yanitlar").value=sat.join("\n");
  ilerleme();liste();
}
/* ---- bölge işaretleme (GÜNLÜK mum sırasıyla baş / son) ---- */
var isk={acik:false,bas:null,z:null,aday:null};
function eslem(D,S){var n=S.c.length,nG=D.G.c.length,i,d;
  if(S.gb){gb=S.gb;gs=S.gs}else{gb=new Array(n);for(i=0;i<n;i++)gb[i]=i;gs=gb}
  gun2bar=new Int32Array(nG);for(i=0;i<n;i++)for(d=gb[i];d<=gs[i];d++)gun2bar[d]=i}
var kat=document.createElement("div");kat.className="katman";kat.setAttribute("aria-hidden","true");$("grafik").appendChild(kat);
function ciz(){
  kat.textContent="";if(!LW||!gun2bar||!Dk)return;var ts=ch.timeScale(),w=ts.width(),h=$("grafik").clientHeight-ts.height();
  if(!(w>0)||!(h>0))return;kat.style.width=w+"px";kat.style.height=h+"px";var nG=Dk.G.c.length;
  function x(k){return ts.logicalToCoordinate(k)}
  var a0=x(0),a1=x(1),sp=(a0!==null&&a1!==null)?Math.abs(a1-a0):6;
  var y=yan(st.i+1);(y?y.bolge:[]).forEach(function(B,ix){if(B.s>=nG)return;var x1=x(gun2bar[B.b]),x2=x(gun2bar[B.s]);if(x1===null||x2===null)return;
    var l=x1-sp/2,r=x2+sp/2;if(r<0||l>w)return;var d=document.createElement("div");d.className="bant "+(ETK[B.e]||ETK.b).s;
    d.dataset.b=String(B.b);d.dataset.s=String(B.s);d.dataset.k=String(ix);d.style.left=l+"px";d.style.width=Math.max(2,r-l)+"px";kat.appendChild(d)});
  if(isk.bas){var xb=x(gun2bar[isk.bas[0]]);if(xb!==null&&xb>=0&&xb<=w){var v=document.createElement("div");v.className="dikey";v.id="bas-cizgi";
    v.style.left=(xb-sp/2)+"px";kat.appendChild(v)}}
}
if(LW){var ts0=ch.timeScale();ts0.subscribeVisibleLogicalRangeChange(ciz);ts0.subscribeSizeChange(ciz)}
function iskDurum(){
  $("bolge-ac").setAttribute("aria-pressed",String(isk.acik));$("bolge-ac").textContent=isk.acik?"Bölge işaretleme: AÇIK":"Bölge işaretle";
  $("grafik").classList.toggle("isk",isk.acik);
  $("bipucu").hidden=!isk.acik||!!isk.aday;$("etsec").hidden=!isk.aday;
  $("bipucu-yazi").textContent=isk.bas?"Bitişi seç: bölgenin SON mumuna dokun.":"Bölgenin BAŞ mumuna dokun. Kaydırma ve yakınlaştırma çalışır.";
  $("bvazgec").hidden=!isk.bas;
}
function iskSifirla(){isk.bas=null;isk.z=null;isk.aday=null;iskDurum();ciz()}
$("bolge-ac").onclick=function(){isk.acik=!isk.acik;iskSifirla()};
$("bvazgec").onclick=iskSifirla;$("evazgec").onclick=iskSifirla;
function dokun(lg){
  if(!isk.acik||isk.aday||!gun2bar||!Dk)return;
  var i=Math.round(lg);if(typeof i!=="number"||!isFinite(i))return;i=Math.max(0,Math.min(zN-1,i));
  var r=[gb[i],gs[i]];
  if(!isk.bas){isk.bas=r;isk.z=st.z;iskDurum();ciz();return}
  var b=Math.min(isk.bas[0],r[0]),s=Math.max(isk.bas[1],r[1]);
  isk.aday={b:b,s:s,z:isk.z};
  $("etsec-baslik").textContent="Bu bölge ne? ("+(s-b+1)+" günlük mum)";
  iskDurum();ciz();
  try{$("etsec").scrollIntoView({block:"nearest",behavior:"smooth"})}catch(e){}
}
/* Dokunuş = tek parmak, < 10 px kayma, < 600 ms (kütüphanenin tıklama olayı 0,5 sn içindeki ikinci dokunuşu yutuyor). */
var dk={id:null,x:0,y:0,t:0,cok:false,n:0};
var gEl=$("grafik");
gEl.addEventListener("pointerdown",function(e){dk.n++;if(dk.n>1){dk.cok=true;return}dk.cok=false;dk.id=e.pointerId;dk.x=e.clientX;dk.y=e.clientY;dk.t=Date.now()},true);
function dkBit(e,iptal){dk.n=Math.max(0,dk.n-1);if(iptal||e.pointerId!==dk.id||dk.cok){if(!dk.n)dk.cok=false;return}dk.id=null;
  if(!LW)return;if(Math.abs(e.clientX-dk.x)>10||Math.abs(e.clientY-dk.y)>10||Date.now()-dk.t>600)return;
  var r=gEl.getBoundingClientRect(),ts=ch.timeScale(),x=e.clientX-r.left,y=e.clientY-r.top;
  if(x<0||x>ts.width()||y<0||y>r.height-ts.height())return;
  var lg=ts.coordinateToLogical(x);if(lg!==null)dokun(lg)}
gEl.addEventListener("pointerup",function(e){dkBit(e,false)},true);
gEl.addEventListener("pointercancel",function(e){dkBit(e,true)},true);
Array.prototype.forEach.call(document.querySelectorAll("#etsec .etiketler button"),function(bt){bt.onclick=function(){
  if(!isk.aday||!Dk)return;var k=st.i+1,y=yOl(k),nG=Dk.G.c.length;
  y.bolge.push({b:isk.aday.b,s:isk.aday.s,e:bt.dataset.e,z:isk.aday.z,son:isk.aday.s>=nG-5});
  y.bolge.sort(function(p,q){return p.b-q.b||p.s-q.s});degisti(k);iskSifirla();arayuz()}});
function liste(){
  var ul=$("blist"),y=yan(st.i+1),L=y?y.bolge:[];ul.textContent="";$("bbos").hidden=L.length>0;
  L.forEach(function(B,ix){var e=ETK[B.e]||ETK.b,li=document.createElement("li"),nk=document.createElement("span"),m=document.createElement("div"),
    t=document.createElement("b"),a=document.createElement("span"),sil=document.createElement("button");
    nk.className="bnokta "+e.s;m.className="bmetin";t.textContent=e.ad.charAt(0).toLocaleUpperCase("tr-TR")+e.ad.slice(1);
    a.textContent=(B.s-B.b+1)+" günlük mum · "+ZAD[B.z]+" grafikte çizildi";m.appendChild(t);m.appendChild(a);
    if(B.son){var rz=document.createElement("span");rz.className="rozet";rz.textContent="SON BÖLGE (sonrası gizli)";m.appendChild(rz)}
    sil.textContent="Sil";sil.setAttribute("aria-label","Bölgeyi sil: "+e.ad);
    sil.onclick=function(){var k=st.i+1,yy=yan(k);if(!yy)return;yy.bolge.splice(ix,1);degisti(k);arayuz();ciz()};
    li.appendChild(nk);li.appendChild(m);li.appendChild(sil);ul.appendChild(li)});
}
function git(i){if(i<0||i>=N||i===st.i)return;st.i=i;sakla();isk.bas=null;isk.aday=null;iskDurum();goster(true)}
$("geri").onclick=function(){git(st.i-1)};
$("ileri").onclick=function(){git(st.i+1)};
$("ilk-yanitsiz").onclick=function(){for(var k=1;k<=N;k++)if(!yanitli(k)){git(k-1);return}};
document.addEventListener("keydown",function(e){if(e.target.tagName==="TEXTAREA")return;if(e.key==="ArrowLeft")$("geri").click();if(e.key==="ArrowRight")$("ileri").click()});
Array.prototype.forEach.call(document.querySelectorAll("#zd button"),function(b){b.onclick=function(){st.z=b.dataset.z;sakla();goster(true)}});
$("olcek").onclick=function(){st.log=!st.log;sakla();goster(false)};
$("tumu").onclick=function(){if(LW)ch.timeScale().fitContent()};
$("son").onclick=sonGoster;
Array.prototype.forEach.call(document.querySelectorAll("#gst button"),function(b){b.onclick=function(){st.g[b.dataset.g]=!st.g[b.dataset.g];sakla();goster(false)}});
Array.prototype.forEach.call(document.querySelectorAll("#isr button"),function(b){b.onclick=function(){var k=st.i+1,y=yOl(k);
  y.karar=(y.karar===b.dataset.i)?null:b.dataset.i;degisti(k);arayuz()}});
$("kopyala").onclick=function(){var ta=$("yanitlar"),m=ta.value;
  function sec(){ta.focus();ta.select();$("kdurum").textContent="Metin seçildi; kopyalamak için basılı tut."}
  if(!m){$("kdurum").textContent="Henüz işaret yok.";return}
  try{navigator.clipboard.writeText(m).then(function(){$("kdurum").textContent="Kopyalandı ("+m.split("\n").length+" satır)."},sec)}catch(e){sec()}};
renkle();iskDurum();goster(true);
kayitDurum("yanıtlar bu cihazda");
try{dbBaslat()}catch(e){yerelMod()}
try{window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change",function(){renkle();goster(false)})}catch(e){}
new MutationObserver(function(){renkle();goster(false)}).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
window.__grafik=ch;
})();
</script>
"""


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
    ap.add_argument("komut", choices=["ornek", "dogrula", "ornek_canli", "dogrula_canli", "kor2_sec", "kor2_uret", "kor2_levha",
                                      "kor2_kalibrasyon", "kor2_puan"])
    ap.add_argument("arg", nargs="*")
    ap.add_argument("--tekrar", action="store_true", help="kor2_sec: Tiingo'suz yeniden kur, sha256 karşılaştır")
    a_ = ap.parse_args()
    try:
        if a_.komut == "kor2_sec":
            R_ = kor2_sec(tekrar=a_.tekrar)
        elif a_.komut == "kor2_puan":
            if len(a_.arg) != 2:
                raise BKG2Hata("kullanım: kor2_puan <yanit dosyası> <okuyucu adı>")
            R_ = kor2_puan(a_.arg[0], a_.arg[1])
        else:
            R_ = {"ornek": bkg2_ornek, "dogrula": bkg2_dogrula_komut, "ornek_canli": bkg2_ornek_canli,
                  "dogrula_canli": bkg2_kesim_dogrula, "kor2_uret": kor2_uret, "kor2_levha": kor2_levha,
                  "kor2_kalibrasyon": kor2_kalibrasyon}[a_.komut]()
        print(json.dumps(R_, ensure_ascii=False, indent=1, default=str))
    except (BKG2Hata, AssertionError) as ex:
        bkg2log.error("DURDU: %s", ex)
        sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        bkg2log.exception("beklenmeyen hata: %s", ex)
        sys.exit(2)
