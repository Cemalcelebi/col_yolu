"""BK aile F2 — OYNAKLIK VE PİYANGO (aile/F2_oynaklik.py; şablon: bk_aile_sablon.py).

Sıra (değişmez): (1) ön liste (bir kez) -> (2) ozellik(veri) -> (3) gelecek testi (3 kesik) -> (4) özellik denetimi (sonuca bakmadan)
-> (5) değerlendirme (her özellik bir kez) -> (6) sonuç json + rapor md + özellik pkl (repo dışı) + §13 ek bilgi tablosu.

Komutlar:  python aile/F2_oynaklik.py onliste | gelecek | denetim | degerlendir | ek | hepsi
Veri yalnız BK.bk_veri_yukle() ile gelir. Özellik t_i satırından sonraki hiçbir matris satırını okumaz.

Tanımlar (ortak):
- Geçerli kapanış dizisi: hissenin C sütununda t_i dahil sonlu kapanışlar (geçersiz bar NaN; K3). 'Son w getiri' = son w+1 geçerli kapanışın
  ardışık ln farkları (bk_sg60 ile aynı tanım).
- Hizalı günlük getiri matrisi R[d, j] = ln C[d, j] - ln C[d-1, j] (iki satır da geçerli ise; değilse NaN).
- Piyasa günlük getirisi PM[d] = R[d, :] ortancası (geçerli ve evrene girmiş hisseler; d >= evren_bas_i). NOT: veri['piy'] 60 günlük ortanca
  getiri DÜZEYİDİR (günlük getiri değil); beta onunla kurulamaz, bu yüzden aynı 'piyasa ortancası' kavramı günlük kesitten kuruldu.
- Sektör sepeti SK[d, j] = aynı sektördeki (veri['sektor']; BILINMIYOR hariç) öteki hisselerin R[d] ortalaması (hisse hariç; en az 3 öteki).
"""
from __future__ import annotations

import json
import logging
import math
import os
import sys
import time
from typing import Any, Dict, List

import numpy as np
import pandas as pd

_BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_BURA))
import bk_ortak as BK  # noqa: E402

AILE = "F2"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

_H = "hisse"; _S = "surekli"
ONLISTE: List[Dict[str, Any]] = [
    {"ad": "sg20", "formul": "son 20 geçerli günlük ln getirinin std (ddof 1; 21 geçerli kapanış yoksa NaN)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_UYGULAYICI H2 (Krieger vd. 2012): yüksek oynaklık iki kuyruğu birden büyütür; yön bilinmiyor"},
    {"ad": "sg60", "formul": "son 60 geçerli günlük ln getirinin std (ddof 1; bk_sg60 tanımı)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_UYGULAYICI H2; BK_WEB_AKADEMIK H2 (toplam oynaklık beşlik farkı -%1,04/ay); yön bilinmiyor"},
    {"ad": "sg250", "formul": "son 250 geçerli günlük ln getirinin std (ddof 1; 251 geçerli kapanış yoksa NaN)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "uzun dönem oynaklık (hisse türü; piyango hissesi kalıcılığı, BCW onluk kalıcılığı %35-68); yön bilinmiyor"},
    {"ad": "oyn_degisim", "formul": "sg20 / sg250 (<1 daralma, >1 genişleme)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_UYGULAYICI H9 (VCP / sıkışma: daralma sonrası büyük hareket, ölçülmemiş görüş) ve karşıtı (oynaklık genişlemesi = haber / rejim değişimi)"},
    {"ad": "daralma_aralik", "formul": "ortanca((H-L)/C) son 10 geçerli bar / ortanca((H-L)/C) son 60 geçerli bar", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_UYGULAYICI H9 tanımı (10 gün (H-L)/C ortancası / 60 gün; ATR oranı düşük = sıkışma)"},
    {"ad": "max21", "formul": "son 21 geçerli günlük basit getirinin en büyüğü (C_d / C_önceki geçerli - 1)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_AKADEMIK H1 / UYGULAYICI H4 (Bali-Cakici-Whitelaw MAX): yüksek MAX ortalamayı düşürür, kuyruğu kalınlaştırır"},
    {"ad": "max5ort21", "formul": "son 21 geçerli günlük basit getirinin en büyük 5'inin ortalaması", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BCW MAX(5) sağlamlık sürümü (UYGULAYICI H4 'ilk 5 günün ortalaması')"},
    {"ad": "min21", "formul": "son 21 geçerli günlük basit getirinin en küçüğü (negatif sayı; düşük = sert düşüş günü)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "MIN (BCW'nin ters kuyruğu): yakın sert düşüş günü kayıp kuyruğu ya da tepki yükselişi; yön bilinmiyor"},
    {"ad": "carp60", "formul": "son 60 geçerli günlük ln getirinin çarpıklığı g1 = m3 / m2^1,5 (yanlılık düzeltmesiz)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_AKADEMIK H4 / H3 (çarpıklık; geçmiş çarpıklık geleceği zayıf tahmin eder, BMV 2010)"},
    {"ad": "carp250", "formul": "son 250 geçerli günlük ln getirinin çarpıklığı g1", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_AKADEMIK H4 (Bessembinder 2018: getiri çarpıklığı); uzun pencere"},
    {"ad": "bekl_carp", "formul": "t günü evren kesitinde OLS: carp(R, t-59..t) ~ 1 + carp(t-119..t-60) + std(t-119..t-60) + toplam ln getiri(t-119..t-60) "
     "(hizalı R; her pencerede >= 45 geçerli getiri; >= 100 hisse); katsayılar olayın [1, carp(t-59..t), std(t-59..t), ln getiri(t-59..t)] değerine uygulanır",
     "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_AKADEMIK H3 (Boyer-Mitton-Vorkink 2010 beklenen özgül çarpıklık; sadeleştirilmiş: toplam std, ciro yok; yalnız <= t veri)"},
    {"ad": "aralik20", "formul": "ortalama((H-L)/C) son 20 geçerli bar (H, L, C aynı barda sonlu)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "gün içi oynaklık (Parkinson tipi; piyango hissesi vekili); yön bilinmiyor"},
    {"ad": "bosluk_siklik60", "formul": "son 60 geçerli barda |ln(O_d / C_önceki geçerli)| > 0,02 olan bar payı", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "boşluk sıklığı = gece haber akışı / ilgi (UYGULAYICI H17 bildirim günü boşluğu ile ilişkili); yön bilinmiyor"},
    {"ad": "bosluk_max60", "formul": "son 60 geçerli barda en büyük ln(O_d / C_önceki geçerli) (en büyük yukarı boşluk)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "en büyük açılış boşluğu (katalizör / haber şoku; UYGULAYICI H17); yön bilinmiyor"},
    {"ad": "beta120", "formul": "son 120 satırda R_j ~ 1 + PM OLS eğimi (>= 90 hizalı gün)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "piyasa betası (yüksek beta = piyasa yükselişinde büyük kazanan, düşüşünde büyük kayıp; iki kuyruk)"},
    {"ad": "beta250", "formul": "son 250 satırda R_j ~ 1 + PM OLS eğimi (>= 180 hizalı gün)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "piyasa betası, uzun pencere"},
    {"ad": "ivol60_piy", "formul": "son 60 satırda R_j ~ 1 + PM OLS artığının std (ddof 2; >= 45 hizalı gün)", "yon": "iki", "duzey": _H, "tur": _S,
     "hipotez": "BK_WEB_AKADEMIK H2 (Ang vd. kendine özgü oynaklık; 'abysmally low' ortalama getiri; kuyruk kalın)"},
    {"ad": "ivol60_sek", "formul": "son 60 satırda R_j ~ 1 + PM + SK (sektör sepeti, hisse hariç) OLS artığının std (ddof 3; >= 45 hizalı gün)", "yon": "iki",
     "duzey": _H, "tur": _S, "hipotez": "BK_WEB_AKADEMIK H2 (piyasa VEYA sektör regresyonu artığı)"},
    {"ad": "yukari_asagi_oyn", "formul": "son 60 geçerli ln getiride sqrt(ortalama(r^2 | r > 0)) / sqrt(ortalama(r^2 | r < 0))", "yon": "iki", "duzey": _H,
     "tur": _S, "hipotez": "yukarı / aşağı yarı oynaklık oranı (yukarı sıçramalı hisse vs aşağı çöküşlü hisse); yön bilinmiyor"},
    {"ad": "n_art10_250", "formul": "son 250 geçerli günlük basit getiride >= +0,10 olan gün sayısı (251 geçerli kapanış yoksa NaN)", "yon": "iki",
     "duzey": _H, "tur": _S, "hipotez": "piyango geçmişi: büyük yukarı günlerin sıklığı (MAX'in uzun pencere sayımı)"},
    {"ad": "n_eks10_250", "formul": "son 250 geçerli günlük basit getiride <= -0,10 olan gün sayısı (251 geçerli kapanış yoksa NaN)", "yon": "iki",
     "duzey": _H, "tur": _S, "hipotez": "çöküş geçmişi: büyük aşağı günlerin sıklığı (kayıp kuyruğu)"},
]


# ================================================================ YARDIMCILAR
def _carp(r: np.ndarray) -> float:
    r = np.asarray(r, float)
    if len(r) < 3:
        return np.nan
    m = r.mean(); d = r - m; m2 = float(np.mean(d * d)); m3 = float(np.mean(d * d * d))
    return m3 / m2 ** 1.5 if m2 > 0 else np.nan


def _ols_artik_std(y: np.ndarray, X: np.ndarray) -> float:
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; dof = len(y) - X.shape[1]
    return float(np.sqrt(np.sum(e * e) / dof)) if dof > 0 else np.nan


def _getiri_matrisi(veri: dict, n: int) -> Dict[str, np.ndarray]:
    """R (hizalı günlük ln getiri), PM (piyasa ortancası), SK (sektör sepeti, hisse hariç). Satırlar 0..n-1 (n = en büyük t_i + 1)."""
    C = np.asarray(veri["C"][:n], dtype=np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        L = np.log(np.where(C > 0, C, np.nan))
    R = np.full_like(L, np.nan); R[1:] = L[1:] - L[:-1]
    ev = veri["evren"].sort_values("j"); evb = ev.evren_bas_i.to_numpy(int)
    S = list(veri["sembol"])
    if len(evb) != len(S) or not (ev.j.to_numpy() == np.arange(len(S))).all():
        raise BK.BKHata("evren tablosu sembol sırasıyla hizalı değil")
    gir = np.arange(n)[:, None] >= evb[None, :]
    R = np.where(gir, R, np.nan)
    import warnings
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        PM = np.nanmedian(np.where(np.isfinite(R), R, np.nan), axis=1)
    say = np.isfinite(R).sum(1); PM[say < 20] = np.nan
    sek = veri["sektor"].set_index("sembol").sektor.to_dict()
    adlar = sorted({v for v in sek.values() if isinstance(v, str) and v and v != "BILINMIYOR"})
    kod = {a: i for i, a in enumerate(adlar)}
    sc = np.array([kod.get(sek.get(s), -1) for s in S]); nk = len(adlar)
    SK = np.full_like(R, np.nan)
    ms = sc >= 0
    for d in range(n):
        r = R[d]; ok = np.isfinite(r) & ms
        if not ok.any():
            continue
        top = np.bincount(sc[ok], weights=r[ok], minlength=nk); cnt = np.bincount(sc[ok], minlength=nk)
        jj = np.where(ms)[0]; t_ = top[sc[jj]]; c_ = cnt[sc[jj]]
        kendi = np.isfinite(r[jj]); t_ = t_ - np.where(kendi, r[jj], 0.0); c_ = c_ - kendi.astype(int)
        val = np.where(c_ >= 3, t_ / np.maximum(c_, 1), np.nan)
        SK[d, jj] = val
    return {"R": R, "PM": PM, "SK": SK}


def _bekl_carp_katsayi(R: np.ndarray, gunler: np.ndarray) -> Dict[int, np.ndarray]:
    """Her t için kesit OLS katsayıları (yalnız R[t-119..t]; t dahil)."""
    out: Dict[int, np.ndarray] = {}

    def _mom(W):
        ok = np.isfinite(W); k = ok.sum(0)
        X = np.where(ok, W, 0.0)
        with np.errstate(all="ignore"):
            m = X.sum(0) / k; d = np.where(ok, W - m, 0.0)
            m2 = (d * d).sum(0) / k; m3 = (d * d * d).sum(0) / k
            sk = m3 / m2 ** 1.5; sd = np.sqrt((d * d).sum(0) / (k - 1)); tp = X.sum(0)
        g = (k >= 45) & (m2 > 0)
        return sk, sd, tp, g
    for t in gunler:
        t = int(t)
        if t < 119:
            continue
        sk0, sd0, tp0, g0 = _mom(R[t - 119:t - 59]); sk1, sd1, tp1, g1 = _mom(R[t - 59:t + 1])
        ok = g0 & g1 & np.isfinite(sk0) & np.isfinite(sk1) & np.isfinite(sd0) & np.isfinite(tp0)
        if ok.sum() < 100:
            continue
        X = np.column_stack([np.ones(ok.sum()), sk0[ok], sd0[ok], tp0[ok]])
        b, *_ = np.linalg.lstsq(X, sk1[ok], rcond=None)
        out[t] = b
    return out


# ================================================================ ÖZELLİK
def ozellik(veri: dict) -> pd.DataFrame:
    """F2 özellikleri; her olay için yalnız t_i satırına kadar (dahil) okur."""
    t0 = time.time()
    O = veri["olaylar"]
    adlar = [o["ad"] for o in ONLISTE]
    F = pd.DataFrame(np.nan, index=O.index, columns=adlar, dtype=float)
    if not len(O):
        return F
    n = int(O.t_i.max()) + 1
    if n > len(veri["tarih"]):
        raise BK.BKHata("olay t_i matris boyunu aşıyor")
    G = _getiri_matrisi(veri, n); R, PM, SK = G["R"], G["PM"], G["SK"]
    katsayi = _bekl_carp_katsayi(R, np.unique(O.t_i.to_numpy(int)))
    Cm, Om, Hm, Lm = veri["C"], veri["O"], veri["H"], veri["L"]
    satir = {a: np.full(len(O), np.nan) for a in adlar}
    pos = {oid: k for k, oid in enumerate(O.index)}
    for j, g in O.groupby("j"):
        j = int(j)
        c = np.asarray(Cm[:n, j], float); o_ = np.asarray(Om[:n, j], float); h = np.asarray(Hm[:n, j], float); l_ = np.asarray(Lm[:n, j], float)
        rj = R[:, j]; skj = SK[:, j]
        gec = np.where(np.isfinite(c) & (c > 0))[0]
        for oid, t in zip(g.index, g.t_i.to_numpy(int)):
            k = pos[oid]
            gi = gec[gec <= t]
            if len(gi) < 2:
                continue
            cc = c[gi]; lr = np.diff(np.log(cc)); sr = cc[1:] / cc[:-1] - 1.0
            # oynaklık
            for w, ad in ((20, "sg20"), (60, "sg60"), (250, "sg250")):
                if len(lr) >= w:
                    satir[ad][k] = float(np.std(lr[-w:], ddof=1))
            if np.isfinite(satir["sg20"][k]) and np.isfinite(satir["sg250"][k]) and satir["sg250"][k] > 0:
                satir["oyn_degisim"][k] = satir["sg20"][k] / satir["sg250"][k]
            # MAX / MIN
            if len(sr) >= 21:
                s21 = sr[-21:]
                satir["max21"][k] = float(s21.max()); satir["min21"][k] = float(s21.min())
                satir["max5ort21"][k] = float(np.sort(s21)[-5:].mean())
            if len(lr) >= 60:
                satir["carp60"][k] = _carp(lr[-60:])
                r60 = lr[-60:]; up = r60[r60 > 0]; dn = r60[r60 < 0]
                if len(up) >= 5 and len(dn) >= 5:
                    satir["yukari_asagi_oyn"][k] = float(np.sqrt(np.mean(up * up)) / np.sqrt(np.mean(dn * dn)))
            if len(lr) >= 250:
                satir["carp250"][k] = _carp(lr[-250:])
                s250 = sr[-250:]
                satir["n_art10_250"][k] = float((s250 >= 0.10).sum()); satir["n_eks10_250"][k] = float((s250 <= -0.10).sum())
            # aralık (geçerli barlar; H, L, C sonlu)
            ab = gi[np.isfinite(h[gi]) & np.isfinite(l_[gi])]
            ar = (h[ab] - l_[ab]) / c[ab]
            if len(ar) >= 20:
                satir["aralik20"][k] = float(ar[-20:].mean())
            if len(ar) >= 60:
                m60 = float(np.median(ar[-60:]))
                if m60 > 0:
                    satir["daralma_aralik"][k] = float(np.median(ar[-10:])) / m60
            # boşluk: geçerli bar d'nin açılışı / önceki geçerli kapanış
            if len(gi) >= 61:
                d_ = gi[-60:]; p_ = gi[-61:-1]
                op = o_[d_]; okb = np.isfinite(op) & (op > 0)
                if okb.sum() >= 45:
                    gp = np.log(op[okb] / c[p_][okb])
                    satir["bosluk_siklik60"][k] = float(np.mean(np.abs(gp) > 0.02)); satir["bosluk_max60"][k] = float(gp.max())
            # beta / ivol (hizalı satırlar)
            for w, mn, ad in ((120, 90, "beta120"), (250, 180, "beta250")):
                if t + 1 >= w:
                    y = rj[t - w + 1:t + 1]; x = PM[t - w + 1:t + 1]; ok = np.isfinite(y) & np.isfinite(x)
                    if ok.sum() >= mn and np.var(x[ok]) > 0:
                        xm = x[ok] - x[ok].mean(); satir[ad][k] = float(np.sum(xm * (y[ok] - y[ok].mean())) / np.sum(xm * xm))
            if t + 1 >= 60:
                y = rj[t - 59:t + 1]; x = PM[t - 59:t + 1]; s = skj[t - 59:t + 1]
                ok = np.isfinite(y) & np.isfinite(x)
                if ok.sum() >= 45:
                    satir["ivol60_piy"][k] = _ols_artik_std(y[ok], np.column_stack([np.ones(ok.sum()), x[ok]]))
                ok2 = ok & np.isfinite(s)
                if ok2.sum() >= 45:
                    satir["ivol60_sek"][k] = _ols_artik_std(y[ok2], np.column_stack([np.ones(ok2.sum()), x[ok2], s[ok2]]))
                b = katsayi.get(int(t))
                if b is not None:
                    w1 = rj[t - 59:t + 1]; w1 = w1[np.isfinite(w1)]
                    if len(w1) >= 45:
                        sd1 = float(np.std(w1, ddof=1)); sk1 = _carp(w1)
                        if np.isfinite(sk1) and sd1 > 0:
                            satir["bekl_carp"][k] = float(b @ np.array([1.0, sk1, sd1, float(w1.sum())]))
    for a in adlar:
        F[a] = satir[a]
    log.info("ozellik: %d olay, %.1f sn (kesik=%s)", len(O), time.time() - t0, veri.get("kesik"))
    return F


# ================================================================ İŞ ADIMLARI
def _yol(ad: str) -> str:
    return os.path.join(BK.BK_AYAR["yol"]["aile"], ad)


def adim_onliste() -> dict:
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol_ol):
        L = BK.bk_onliste_oku(AILE)
        if [o["ad"] for o in L["liste"]] != [o["ad"] for o in ONLISTE]:
            raise BK.BKHata("dosyadaki ön liste koddaki ONLISTE ile aynı değil (ön liste değiştirilemez)")
        return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def adim_gelecek(V: dict) -> dict:
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    with open(_yol(f"{AILE}_gelecek.json"), "w", encoding="utf-8") as f:
        json.dump({"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"], "olay_kesik": G["olay_kesik"]}, f, ensure_ascii=False, indent=1)
    log.info("gelecek testi: geçti %d, red %s", len(G["gecti"]), sorted(G["red"]))
    return G


def _ozellik_oku() -> pd.DataFrame:
    return pd.read_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))


def adim_denetim(V: dict) -> dict:
    """Sonuca bakmadan: dolu payı (K1, K2; rüzgâr ve kontrol ayrı), yüzdelikler, sonsuz / sabit sütun."""
    F = _ozellik_oku(); O = V["olaylar"]
    out = {}
    for a in F.columns:
        x = F[a]; d = {}
        for tur in ("ruzgar", "kontrol"):
            for h in ("K1", "K2"):
                m = (O.tur == tur) & (O.hucre == h)
                d[f"dolu_{tur}_{h}"] = float(x[m].notna().mean())
        v = x.to_numpy(float); f_ = v[np.isfinite(v)]
        d["sonsuz"] = int(np.isinf(v).sum()); d["essiz"] = int(len(np.unique(f_)))
        d["yuzdelik"] = {str(q): float(np.quantile(f_, q / 100)) for q in (1, 25, 50, 75, 99)} if len(f_) else {}
        out[a] = d
    with open(_yol(f"{AILE}_denetim.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


def adim_degerlendir(V: dict) -> dict:
    L = BK.bk_onliste_oku(AILE)
    if os.path.exists(_yol(f"{AILE}_sonuc.json")):
        raise BK.BKHata("F2 değerlendirmesi zaten yapılmış (yalnız bir kez)")
    G = json.load(open(_yol(f"{AILE}_gelecek.json"), encoding="utf-8"))
    F = _ozellik_oku()
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}, "tablo": {}}
    for o in L["liste"]:
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in R["testler"]]
        sonuc["tablo"][o["ad"]] = [{"yon": t["yon"], "birlesik": t["ruzgar"]["birlesik"], "K1": t["ruzgar"]["K1"], "K2": t["ruzgar"]["K2"],
                                    "kapsama": t["ruzgar"]["kapsama"]} for t in R["testler"]]
        log.info("değerlendirildi: %s", o["ad"])
    with open(_yol(f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


def adim_ek(V: dict) -> dict:
    """§13 ek bilgi tablosu (test değil): rüzgâr vs kontrol, sg60 üçlük / beşlik içinde (kesimler iki grup birlikte)."""
    O = V["olaylar"].copy()
    O = O[np.isfinite(O.sg60) & O.r60.notna()]
    C = V["C"]; O["fiyat"] = [float(C[int(t), int(j)]) for t, j in zip(O.t_i, O.j)]

    def _g(x):
        return {"n": int(len(x)), "P_BK": float(x.BK.mean()) if len(x) else None, "P_BKy": float(x.BKy.mean()) if len(x) else None,
                "ort_r60": float(x.r60.mean()) if len(x) else None, "ortanca_r60": float(x.r60.median()) if len(x) else None}
    out: Dict[str, Any] = {}
    for kap, m in (("K1", O.hucre == "K1"), ("K2", O.hucre == "K2"), ("birlesik", np.ones(len(O), bool))):
        X = O[m]; d: Dict[str, Any] = {}
        for ad, q in (("uclu", 3), ("beslik", 5)):
            kes = np.quantile(X.sg60, np.linspace(0, 1, q + 1))
            kova = np.clip(np.searchsorted(kes[1:-1], X.sg60.to_numpy(), side="right"), 0, q - 1)
            d[ad] = {"kesim": [float(v) for v in kes],
                     "kova": [{tur: _g(X[(kova == i) & (X.tur == tur).to_numpy()]) for tur in ("ruzgar", "kontrol")} for i in range(q)]}
        d["tum"] = {tur: _g(X[X.tur == tur]) for tur in ("ruzgar", "kontrol")}
        d["sg60_dagilim"] = {tur: {"q25": float(X[X.tur == tur].sg60.quantile(.25)), "ortanca": float(X[X.tur == tur].sg60.median()),
                                   "q75": float(X[X.tur == tur].sg60.quantile(.75))} for tur in ("ruzgar", "kontrol")}
        d["fiyat_ortanca"] = {tur: float(X[X.tur == tur].fiyat.median()) for tur in ("ruzgar", "kontrol")}
        out[kap] = d
    with open(_yol(f"{AILE}_ek_tablo.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


def calistir(adim: str = "hepsi") -> dict:
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    L = adim_onliste()
    if adim == "onliste":
        return {"onliste_sha": L["sha"]}
    V = BK.bk_veri_yukle()
    out: Dict[str, Any] = {}
    if adim in ("gelecek", "hepsi"):
        G = adim_gelecek(V); out["gelecek"] = {"gecti": G["gecti"], "red": G["red"]}
    if adim in ("denetim", "hepsi"):
        out["denetim"] = adim_denetim(V)
    if adim in ("degerlendir", "hepsi"):
        out["sonuc"] = adim_degerlendir(V)
    if adim in ("ek", "hepsi"):
        out["ek"] = adim_ek(V)
    return out


if __name__ == "__main__":
    try:
        r = calistir(sys.argv[1] if len(sys.argv) > 1 else "hepsi")
        print(json.dumps(r, ensure_ascii=False, indent=1, default=str)[:6000])
    except Exception:  # noqa: BLE001
        log.exception("F2 hata")
        raise
