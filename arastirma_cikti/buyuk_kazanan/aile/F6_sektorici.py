"""BK aile F6 — HİSSENİN SEKTÖR İÇİNDEKİ YERİ (aile/F6_sektorici.py; 3 Aralık 2026).

Ön kayıt: arastirma_cikti/buyuk_kazanan/BK_ON_KAYIT.md (§5 ölçü, §6 F6). İş tanımı: BK_AILE_IS_TANIMI.md. Şablon: bk_aile_sablon.py.

Özellikler hisse düzeyindedir ama hep hissenin kendi ALT SEKTÖRÜNE göre, sinyal günü t satırında ölçülür:
  alt sektör = veri['sektor'].endustri (rüzgâr panelinin kullandığı alt sektör; bugünkü liste — ön kayıt §9 sınırı).
  üye(t)     = aynı endustri, t satırında geçerli bar (C sonlu), t >= evren_bas_i. Bir özellikte değeri dolu üye (hisse dahil) < 5 ise NaN.
  Cff        = C, en çok 5 satır ileri doldurulmuş (yalnız geçmiş satırlardan); r_w = Cff[t] / Cff[t-w] - 1 (t-w >= evren_bas_i).
  g_d        = ln Cff[d] - ln Cff[d-1] (C[d] sonluysa; yoksa NaN). Sektör sepeti (günlük) = t günündeki ÖTEKİ üyelerin g_d eşit ağırlıklı ortalaması.
  sıra       = (orta sıra - 0,5) / n (üyeler arasında; hisse dahil).
Yalnız t_i ve öncesindeki matris satırları okunur; olay sayıları yalnız t'den önceki rüzgâr olaylarından. Rüzgâr ve kontrol olaylarının hepsi için.

Komutlar:
  python arastirma_cikti/buyuk_kazanan/aile/F6_sektorici.py onliste   ön listeyi yazar (bir kez)
  python arastirma_cikti/buyuk_kazanan/aile/F6_sektorici.py denetim   özellik denetimi (sonuca bakmadan: doluluk, yüzdelikler, elle yeniden hesap)
  python arastirma_cikti/buyuk_kazanan/aile/F6_sektorici.py kos       gelecek testi + değerlendirme + sonuç json + pkl
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit. Ağ isteği yok.
Colab'da kod değişirse çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bk_ortak as BK  # noqa: E402

AILE = "F6"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s F6: %(message)s", "%H:%M:%S"))
    log.addHandler(_h); log.setLevel(logging.INFO); log.propagate = False

MIN_UYE = 5          # özelliği dolu üye (hisse dahil) en az
FFILL = 5            # Cff ileri doldurma sınırı (satır)
GERI = 260           # okunan en eski satır: t - GERI - FFILL

_ORTAK = ("Ortak tanımlar: alt sektör = veri['sektor'].endustri; üye(t) = aynı endustri, t satırında C sonlu, t >= evren_bas_i; "
          "Cff = C en çok 5 satır ileri doldurulmuş; r_w = Cff[t]/Cff[t-w]-1 (t-w >= evren_bas_i); sıra = (orta sıra-0,5)/n üyeler "
          "arasında (hisse dahil); değeri dolu üye < 5 ise NaN; g_d = ln Cff[d]-ln Cff[d-1] (C[d] sonlu); sektör sepeti günlük = öteki "
          "üyelerin g_d ortalaması. ")

ONLISTE: List[Dict[str, Any]] = [
    {"ad": "sic_r20", "formul": _ORTAK + "r_20'nin üyeler arasındaki sırası", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "lider devam eder (O'Neil göreli güç; Moskowitz-Grinblatt) ya da geride kalan yakalar (lider-geride kalan); çelişkili -> iki"},
    {"ad": "sic_r60", "formul": _ORTAK + "r_60'ın üyeler arasındaki sırası", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "BK_WEB_AKADEMIK H7 (60-126 gün sektör içi yer); lider / geride kalan çelişkisi -> iki"},
    {"ad": "sic_r120", "formul": _ORTAK + "r_120'nin üyeler arasındaki sırası", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H7 (126 gün); UYGULAYICI H10 sektör içi sıra; çelişkili -> iki"},
    {"ad": "sic_r250", "formul": _ORTAK + "r_250'nin üyeler arasındaki sırası", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "12 ay sektör içi göreli güç (UYGULAYICI H6 'sektör içi sıra ayrıca'); çelişkili -> iki"},
    {"ad": "sic_r250_21", "formul": _ORTAK + "Cff[t-21]/Cff[t-250]-1 (12-1 ay getirisi, son ay hariç) üyeler arasındaki sırası",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "UYGULAYICI H6: 12 ay getirisi (son ay hariç) sektör içi sırası (O'Neil RS); kısa dönem tersine dönüşü dışarıda; iki"},
    {"ad": "fark_r20", "formul": _ORTAK + "r_20(hisse) - öteki üyelerin r_20 eşit ağırlıklı ortalaması", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "sektör sepetine göre göreli güç (20 gün); lider / geride kalan çelişkisi -> iki"},
    {"ad": "fark_r60", "formul": _ORTAK + "r_60(hisse) - öteki üyelerin r_60 ortalaması", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "AKADEMIK H7 (hisse getirisi - alt sektör ortalaması, 60 gün); iki"},
    {"ad": "fark_r120", "formul": _ORTAK + "r_120(hisse) - öteki üyelerin r_120 ortalaması", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "AKADEMIK H7 (126 gün; Moskowitz-Grinblatt: sektör dışı kalan momentum zayıf); iki"},
    {"ad": "katki20", "formul": _ORTAK + "(r_20(hisse) - öteki üyelerin r_20 ortalaması) / n (n = r_20 dolu üye, hisse dahil) = hissenin "
     "sektörün eşit ağırlıklı 20 gün getirisine katkısının sepetten farkı (sürükleyen > 0, sürüklenen < 0)", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "sürükleyen hisse (rüzgârı taşıyan) mı, rüzgârla sürüklenen mi büyük kazanır; kaynak yok, akıl yürütme -> iki"},
    {"ad": "kor60", "formul": _ORTAK + "son 60 satırda (t-59..t) g_d(hisse) ile sektör sepeti günlük getirisi Pearson korelasyonu (ikisi de "
     "dolu gün >= 40)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "sektörle birlikte hareket: düşük korelasyon = kendine özgü hikâye (büyük kuyruk) ya da sektöre bağlı rüzgârı az alır; iki"},
    {"ad": "kor120", "formul": _ORTAK + "son 120 satırda aynı korelasyon (dolu gün >= 80)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "kor60 ile aynı, uzun pencere; iki"},
    {"ad": "beta60", "formul": _ORTAK + "son 60 satırda cov(g_hisse, g_sepet)/var(g_sepet) (dolu gün >= 40)", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "sektör betası yüksek hisse rüzgârı kaldıraçlı taşır (iki kuyruk) ya da düşük beta kendine özgü; iki"},
    {"ad": "beta120", "formul": _ORTAK + "son 120 satırda sektör betası (dolu gün >= 80)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "beta60 ile aynı, uzun pencere; iki"},
    {"ad": "sic_islem", "formul": _ORTAK + "son 20 satırın geçerli barlarında C*V ortalaması (en az 10 bar) üyeler arasındaki sırası",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "sektörün küçüğü (keşfedilmemiş, büyük kuyruk) ya da sektörün büyüğü (kurumsal akış önce lidere) ; iki"},
    {"ad": "sic_fiyat", "formul": _ORTAK + "C[t] (fiyat düzeyi) üyeler arasındaki sırası", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "sektör içinde düşük fiyatlı hisse (piyango) iki kuyruğu büyütür ya da yüksek fiyat kalite; iki"},
    {"ad": "sic_oyn", "formul": _ORTAK + "son 60 satırın g_d standart sapması (ddof 1; dolu gün >= 40) üyeler arasındaki sırası", "yon": "iki",
     "duzey": "hisse", "tur": "surekli",
     "hipotez": "sektörün en oynağı rüzgârda en çok gider (ve düşer); sektöre göre oynaklık; iki"},
    {"ad": "zirve_fark", "formul": _ORTAK + "z = C[t] / max(H[t-249..t]) (dolu H >= 120); z(hisse) - öteki üyelerin z ortancası",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "George-Hwang (AKADEMIK S6) 52 hafta zirvesine yakınlık, sektör ortancasına göre; S4 çok katlayanlar dipten; iki"},
    {"ad": "once_hareket", "formul": _ORTAK + "x_h = ln Cff(hisse), x_s = sektör sepeti günlük getirilerinin birikimi (boş gün 0), son 119 satır; "
     "yeni zirve günü d: x[d] >= max(x[d-59..d]) (dolu >= 40); ilk_h / ilk_s = t-59..t içinde ilk yeni zirve gününün t'ye uzaklığı (satır); "
     "özellik = ilk_h - ilk_s (> 0: hisse sektörden ÖNCE yeni 60 gün zirvesi yaptı); birinde yeni zirve yoksa NaN", "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": "öncü hisse (sektörden önce kıran) lider devam eder; ya da geç katılan yakalar; iki"},
    {"ad": "ruz_olay250", "formul": "veri['olaylar'] içindeki aynı sembolün tur=='ruzgar' olaylarından t_i - 250 <= t_i' < t_i olanların sayısı "
     "(yalnız geçmiş olaylar; olay kendisi sayılmaz)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "tekrar eden rüzgâr = sürekli sektör lideri (devam) ya da yorgun hikâye; kaynak yok; iki"},
    {"ad": "ruz_olay750", "formul": "aynı sayım, t_i - 750 <= t_i' < t_i", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "ruz_olay250 ile aynı, 3 yıl; iki (not: olay tablosu 2016 başında başlar, K1 başında sayım kesik)"},
    {"ad": "ruz_son_gun", "formul": "t_i - (aynı sembolün t_i' < t_i olan son rüzgâr olayının t_i'si) (satır); önceki olay yoksa NaN",
     "yon": "iki", "duzey": "hisse", "tur": "surekli", "hipotez": "yeni / taze rüzgâr mı, yakın zamanda yine gelen mi; iki"},
    {"ad": "ilk3_r60", "formul": _ORTAK + "hissenin r_60'ı üyeler arasında en büyük 3 içinde ise 1 (azalan sıra 'min' <= 3), değilse 0",
     "yon": "iki", "duzey": "hisse", "tur": "ikili", "hipotez": "sektörün en güçlü 3 hissesi (lider; O'Neil 'sektörün lideri') ya da değil; iki"},
    {"ad": "ilk3_r120", "formul": _ORTAK + "r_120'ye göre sektörün en güçlü 3 hissesinden biri ise 1, değilse 0", "yon": "iki", "duzey": "hisse",
     "tur": "ikili", "hipotez": "ilk3_r60 ile aynı, 120 gün; iki"},
    {"ad": "alt5_r60", "formul": _ORTAK + "r_60'ın üyeler arası sırası <= 0,20 ise 1 (sektörün en zayıf beşte biri), değilse 0", "yon": "iki",
     "duzey": "hisse", "tur": "ikili", "hipotez": "geride kalan yakalar (lider-geride kalan çalışmaları) ya da zayıf kalır; iki"},
]
_ADLAR = [o["ad"] for o in ONLISTE]


# ================================================================ YARDIMCI
def _sira(v: np.ndarray, i: int) -> float:
    """v: üye değerleri, i: hissenin konumu. Dolu üye >= MIN_UYE ve hisse dolu ise (orta sıra - 0,5) / n."""
    ok = np.isfinite(v)
    if not ok[i] or ok.sum() < MIN_UYE:
        return np.nan
    w = v[ok]; x = v[i]
    r = (w < x).sum() + 0.5 * ((w == x).sum() + 1)   # orta sıra (1 tabanlı)
    return float((r - 0.5) / ok.sum())


def _loo_ort(v: np.ndarray, i: int) -> float:
    ok = np.isfinite(v)
    if not ok[i] or ok.sum() < MIN_UYE:
        return np.nan
    return float(v[i] - (np.nansum(v) - v[i]) / (ok.sum() - 1))


def _kor_beta(a: np.ndarray, b: np.ndarray, en_az: int):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < en_az:
        return np.nan, np.nan
    x = a[ok]; y = b[ok]
    sx = x.std(ddof=1); sy = y.std(ddof=1)
    if not (sx > 0 and sy > 0):
        return np.nan, np.nan
    c = float(((x - x.mean()) * (y - y.mean())).sum() / (len(x) - 1))
    return c / (sx * sy), c / (sy * sy)


def _ilk_zirve(x: np.ndarray) -> float:
    """x: son 119 satır (indeks 0 = t-118, 118 = t). t-59..t içindeki ilk yeni 60 gün zirvesinin t'ye uzaklığı (satır)."""
    L = len(x)
    for d in range(L - 60, L):
        w = x[d - 59:d + 1]
        ok = np.isfinite(w)
        if ok.sum() < 40 or not np.isfinite(x[d]):
            continue
        if x[d] >= np.nanmax(w):
            return float(L - 1 - d)
    return np.nan


# ================================================================ ÖZELLİK
def ozellik(veri: dict) -> pd.DataFrame:
    """Yalnız veri sözlüğü; olayın t_i satırından sonrası okunmaz. Olaylar (t_i, endustri) gruplarıyla hesaplanır."""
    t0 = time.time()
    O = veri["olaylar"]
    C, H, Vm = veri["C"], veri["H"], veri["V"]
    nS = len(veri["sembol"])
    Ev = veri["evren"].sort_values("j"); evb = Ev.evren_bas_i.to_numpy(int)
    if len(evb) != nS:
        raise BK.BKHata("evren tablosu sembol sayısıyla aynı değil")
    sek = veri["sektor"].set_index("sembol").endustri
    endj = np.array([sek.get(s, None) for s in veri["sembol"]], dtype=object)
    uyeler: Dict[Any, np.ndarray] = {}
    for e in pd.unique(endj[pd.notna(endj)]):
        uyeler[e] = np.where(endj == e)[0]
    out = {a: np.full(len(O), np.nan) for a in _ADLAR}
    pos = {oid: k for k, oid in enumerate(O.index)}
    oj = O.j.to_numpy(int); oti = O.t_i.to_numpy(int)
    oe = np.array([endj[j] for j in oj], dtype=object)

    # --- olay sayıları (yalnız geçmiş rüzgâr olayları)
    R = O[O.tur == "ruzgar"]
    rt = {s: np.sort(g.t_i.to_numpy(int)) for s, g in R.groupby("sembol")}
    osym = O.sembol.to_numpy()
    for k in range(len(O)):
        a = rt.get(osym[k])
        if a is None:
            out["ruz_olay250"][k] = 0.0; out["ruz_olay750"][k] = 0.0; continue
        t = oti[k]; hi = np.searchsorted(a, t, side="left")
        out["ruz_olay250"][k] = float(hi - np.searchsorted(a, t - 250, side="left"))
        out["ruz_olay750"][k] = float(hi - np.searchsorted(a, t - 750, side="left"))
        if hi > 0:
            out["ruz_son_gun"][k] = float(t - a[hi - 1])

    # --- sektör içi ölçüler: (t_i, endustri) grupları
    gidx = pd.DataFrame({"t": oti, "e": oe, "k": np.arange(len(O))})
    gidx = gidx[pd.notna(gidx.e)]
    n_grup = 0
    for (t, e), g in gidx.groupby(["t", "e"], sort=True):
        t = int(t); cand = uyeler[e]
        Ct = np.asarray(C[t, cand], float)
        m = np.isfinite(Ct) & (t >= evb[cand])
        mem = cand[m]
        if len(mem) < MIN_UYE:
            continue
        n_grup += 1
        a0 = max(0, t - GERI - FFILL)
        Cw = np.asarray(C[a0:t + 1][:, mem], float)          # satır a0..t (t sonrası okunmaz)
        Hw = np.asarray(H[a0:t + 1][:, mem], float)
        Vw = np.asarray(Vm[a0:t + 1][:, mem], float)
        Cf = pd.DataFrame(Cw).ffill(limit=FFILL).to_numpy()
        T = Cw.shape[0] - 1                                    # t'nin yerel indeksi
        ev_l = evb[mem] - a0                                   # yerel evren başı
        lnC = np.log(np.where(Cf > 0, Cf, np.nan))
        g_d = np.full_like(lnC, np.nan); g_d[1:] = lnC[1:] - lnC[:-1]
        g_d[~np.isfinite(Cw)] = np.nan
        # evren başından önceki satırlar kullanılmaz
        rows = np.arange(Cw.shape[0])[:, None]
        g_d[rows < ev_l[None, :]] = np.nan
        g_d[rows - 1 < ev_l[None, :]] = np.nan

        def rw(w: int, son: int = 0) -> np.ndarray:
            b, s_ = T - w, T - son
            if t - w < 0 or b < 0:
                return np.full(len(mem), np.nan)
            with np.errstate(invalid="ignore", divide="ignore"):
                r = Cf[s_] / Cf[b] - 1.0
            r[(t - w) < evb[mem]] = np.nan
            return r
        r20, r60, r120, r250 = rw(20), rw(60), rw(120), rw(250)
        r250_21 = rw(250, 21)
        # sepet günlük getirisi (hisse hariç) -> her hisse için ayrı; toplam / sayı ile
        gs = np.nansum(g_d, axis=1); gn = np.isfinite(g_d).sum(axis=1)
        # oynaklık (60), işlem değeri (20), zirveye yakınlık (250)
        g60 = g_d[T - 59:T + 1] if T >= 59 else g_d[:T + 1]
        n60 = np.isfinite(g60).sum(axis=0)
        with np.errstate(invalid="ignore"):
            oyn = np.where(n60 >= 40, np.nanstd(np.where(np.isfinite(g60), g60, np.nan), axis=0, ddof=1) if g60.shape[0] > 1 else np.nan, np.nan)
        cv = (Cw * Vw)[max(0, T - 19):T + 1]
        ncv = np.isfinite(cv).sum(axis=0)
        with np.errstate(invalid="ignore"):
            islem = np.where(ncv >= 10, np.nanmean(cv, axis=0), np.nan)
        hw = Hw[max(0, T - 249):T + 1]
        nh = np.isfinite(hw).sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            hmax = np.where(nh >= 120, np.nanmax(np.where(np.isfinite(hw), hw, -np.inf), axis=0), np.nan)
            z = Cw[T] / hmax
        for k in g.k.to_numpy(int):
            i = int(np.where(mem == oj[k])[0][0]) if (mem == oj[k]).any() else -1
            if i < 0:
                continue
            out["sic_r20"][k] = _sira(r20, i); out["sic_r60"][k] = _sira(r60, i)
            out["sic_r120"][k] = _sira(r120, i); out["sic_r250"][k] = _sira(r250, i)
            out["sic_r250_21"][k] = _sira(r250_21, i)
            out["fark_r20"][k] = _loo_ort(r20, i); out["fark_r60"][k] = _loo_ort(r60, i); out["fark_r120"][k] = _loo_ort(r120, i)
            if np.isfinite(out["fark_r20"][k]):
                out["katki20"][k] = out["fark_r20"][k] / np.isfinite(r20).sum()
            # sepet (hisse hariç) günlük getirisi
            gi = g_d[:, i]; gi0 = np.where(np.isfinite(gi), gi, 0.0)
            nn = gn - np.isfinite(gi)
            with np.errstate(invalid="ignore", divide="ignore"):
                sep = np.where(nn > 0, (gs - gi0) / nn, np.nan)
            if T >= 59:
                out["kor60"][k], out["beta60"][k] = _kor_beta(gi[T - 59:T + 1], sep[T - 59:T + 1], 40)
            if T >= 119:
                out["kor120"][k], out["beta120"][k] = _kor_beta(gi[T - 119:T + 1], sep[T - 119:T + 1], 80)
            out["sic_islem"][k] = _sira(islem, i); out["sic_fiyat"][k] = _sira(Cw[T], i); out["sic_oyn"][k] = _sira(oyn, i)
            if np.isfinite(z[i]):
                zo = np.delete(z, i); zo = zo[np.isfinite(zo)]
                if len(zo) >= MIN_UYE - 1:
                    out["zirve_fark"][k] = float(z[i] - np.median(zo))
            if T >= 118:
                xh = lnC[T - 118:T + 1, i]
                xs = np.cumsum(np.where(np.isfinite(sep[T - 118:T + 1]), sep[T - 118:T + 1], 0.0))
                ih, is_ = _ilk_zirve(xh), _ilk_zirve(xs)
                if np.isfinite(ih) and np.isfinite(is_):
                    out["once_hareket"][k] = ih - is_
            v60 = r60; v120 = r120
            for ad, v in (("ilk3_r60", v60), ("ilk3_r120", v120)):
                ok = np.isfinite(v)
                if ok[i] and ok.sum() >= MIN_UYE:
                    out[ad][k] = float((v[ok] > v[i]).sum() + 1 <= 3)
            s60 = out["sic_r60"][k]
            if np.isfinite(s60):
                out["alt5_r60"][k] = float(s60 <= 0.20)
    log.info("ozellik: %d olay, %d (t, sektör) grubu, %.0f sn (kesik=%s)", len(O), n_grup, time.time() - t0, veri.get("kesik"))
    return pd.DataFrame(out, index=O.index)[_ADLAR]


# ================================================================ DENETİM (sonuca bakmadan)
def _elle(veri: dict, oid: str) -> Dict[str, float]:
    """Bağımsız yeniden hesap (döngüsüz pandas; ayrı yol): sic_r60, fark_r60, sic_fiyat, kor60, beta60, ruz_olay250, zirve_fark."""
    o = veri["olaylar"].loc[oid]; t = int(o.t_i); j = int(o.j)
    S = veri["sektor"]; e = S.set_index("sembol").endustri.get(o.sembol)
    ev = veri["evren"].set_index("sembol").evren_bas_i
    js = [veri["kol"][s] for s in S[S.endustri == e].sembol if s in veri["kol"]]
    js = [x for x in js if np.isfinite(float(veri["C"][t, x])) and t >= ev[veri["sembol"][x]]]
    D = pd.DataFrame(np.asarray(veri["C"][max(0, t - 300):t + 1][:, js], float), columns=js)
    Df = D.ffill(limit=5)
    r60 = Df.iloc[-1] / Df.iloc[-61] - 1
    r60 = r60[[(t - 60) >= ev[veri["sembol"][x]] for x in r60.index]].dropna()
    sr = (r60.rank().loc[j] - 0.5) / len(r60) if j in r60.index and len(r60) >= 5 else np.nan
    fr = r60.loc[j] - r60.drop(j).mean() if j in r60.index and len(r60) >= 5 else np.nan
    px = D.iloc[-1]; sf = (px.rank().loc[j] - 0.5) / px.notna().sum()
    L = np.log(Df); G = L.diff(); G[D.isna()] = np.nan
    gi = G[j]; sep = G.drop(columns=[j]).mean(axis=1)
    w = pd.concat([gi, sep], axis=1).iloc[-60:].dropna()
    kor = w.corr().iloc[0, 1] if len(w) >= 40 else np.nan
    beta = w.cov().iloc[0, 1] / w.iloc[:, 1].var() if len(w) >= 40 else np.nan
    R = veri["olaylar"]; R = R[(R.tur == "ruzgar") & (R.sembol == o.sembol)]
    n250 = int(((R.t_i >= t - 250) & (R.t_i < t)).sum())
    Hh = pd.DataFrame(np.asarray(veri["H"][max(0, t - 249):t + 1][:, js], float), columns=js)
    z = D.iloc[-1] / Hh.max().where(Hh.notna().sum() >= 120)
    zf = z.loc[j] - z.drop(j).dropna().median() if np.isfinite(z.loc[j]) else np.nan
    return {"sic_r60": sr, "fark_r60": fr, "sic_fiyat": sf, "kor60": kor, "beta60": beta, "ruz_olay250": n250, "zirve_fark": zf}


def denetim(V: Optional[dict] = None, F: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    V = V if V is not None else BK.bk_veri_yukle()
    F = F if F is not None else ozellik(V)
    O = V["olaylar"]; out: Dict[str, Any] = {"ozellik": {}, "elle": {}}
    for c in F.columns:
        x = F[c]; d = {}
        for tur in ("ruzgar", "kontrol"):
            for h in ("K1", "K2"):
                m = (O.tur == tur) & (O.hucre == h)
                d[f"dolu_{tur}_{h}"] = float(x[m].notna().mean())
        v = x.dropna().to_numpy(float)
        d["yuzdelik_1_25_50_75_99"] = [float(q) for q in np.quantile(v, [0.01, 0.25, 0.5, 0.75, 0.99])] if len(v) else None
        d["sonsuz"] = int(np.isinf(v).sum()); d["essiz"] = int(len(np.unique(v)))
        out["ozellik"][c] = d
    rng = np.random.default_rng(606)
    secim = list(rng.choice(O[O.tur == "ruzgar"].index, 2, replace=False)) + list(rng.choice(O[O.tur == "kontrol"].index, 1, replace=False))
    for oid in secim:
        e = _elle(V, oid)
        out["elle"][oid] = {k: {"elle": None if not np.isfinite(v) else float(v),
                                "kod": None if not np.isfinite(F.loc[oid, k]) else float(F.loc[oid, k]),
                                "esit": bool((not np.isfinite(v) and not np.isfinite(F.loc[oid, k])) or abs(v - F.loc[oid, k]) <= 1e-6 * max(1, abs(v)))}
                            for k, v in e.items()}
    return out


# ================================================================ KOŞU
def calistir() -> dict:
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if not os.path.exists(yol_ol):
        raise BK.BKHata("ön liste yok: önce 'onliste' komutu")
    L = BK.bk_onliste_oku(AILE)
    if [o["ad"] for o in L["liste"]] != _ADLAR:
        raise BK.BKHata("koddaki özellik adları ön listeyle aynı değil")
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    if G["red"]:
        log.warning("gelecek testi reddetti: %s", G["red"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}, "tablo": {}}
    for o in L["liste"]:
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in R["testler"]]
        sonuc["tablo"][o["ad"]] = [{"yon": t["yon"], "UC": t["ruzgar"]["birlesik"]["UC"], "DIS": t["ruzgar"]["birlesik"]["DIS"]}
                                   for t in R["testler"]]
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else "kos"
    if kom == "onliste":
        print(json.dumps({k: v for k, v in BK.bk_onliste_yaz(AILE, ONLISTE).items() if k != "liste"}, ensure_ascii=False))
    elif kom == "denetim":
        d = denetim()
        p = os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_denetim.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1, default=str)
        print(json.dumps(d, ensure_ascii=False, indent=1, default=str)[:6000])
    elif kom == "kos":
        s = calistir()
        print(json.dumps({"gelecek": s["gelecek"]}, ensure_ascii=False, default=str))
    else:
        raise SystemExit(f"bilinmeyen komut: {kom}")
