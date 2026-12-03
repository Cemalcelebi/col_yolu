"""BK aile F5 — SEKTÖR DÜZEYİ (aile/F5_sektor.py). Şablon: bk_aile_sablon.py; ölçü ve kapılar bk_ortak.py (değiştirilmez).

Bütün özellikler sektör-gün düzeyindedir: aynı alt sektör (D9 rüzgârının kullandığı 'endustri') ve aynı t satırındaki bütün olaylarda
aynı değeri alır. Yalnız `veri` sözlüğünden ve olayın t_i satırına kadarki matris satırlarından okunur (t kapanışı dahil).
Sektör listesi BUGÜNKÜ listedir (ön kayıt §9 sınırı): üye sayısı da bu listeden sayılır.

Komutlar (sıra değişmez):
  python aile/F5_sektor.py onliste      ön liste (bir kez; değiştirilemez)
  python aile/F5_sektor.py hazirla      özellikler + gelecek testi + özellik pkl + özellik denetimi (sonuca BAKMAZ)
  python aile/F5_sektor.py degerlendir  her özellik bk_degerlendir ile bir kez -> aile/F5_sonuc.json
  python aile/F5_sektor.py ek           §13 ek bilgi tablosu (en çok büyük kazanan çıkaran alt sektörler; test değil) -> aile/F5_ek.json
Colab: exec(open('.../aile/F5_sektor.py').read())  (kod değiştiyse çalışma zamanını yeniden başlat)
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_F5 = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bk_ortak as BK  # noqa: E402

AILE = "F5"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_F5: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

# ================================================================ PARAMETRELER (ön listeyle birlikte sabit)
F5_PARAM: Dict[str, Any] = {
    "ffill": 5,            # k gün önceki kapanış: [t-k-5, t-k] satırlarındaki son geçerli kapanış
    "min_uye": 3,          # sektör ortalaması / payı için en az dolu üye
    "min_uye_dag": 5,      # dağılım (std, ort - ortanca) için en az dolu üye
    "ruz_esik": 0.10,      # D9_PARAM RUZ_ESIK (sektör bayrağı)
    "ruz_mutlak": 0.0,     # D9_PARAM RUZ_MUTLAK
    "zirve_oran": 0.90,    # 250 gün zirvesine yakın: C_t >= 0,90 x max
    "pencere_oyn": 60, "min_oyn": 40, "pencere_dd": 250, "min_dd": 200,
    "sma": 50, "min_sma": 40, "zirve_w": 250, "min_zirve": 200,
    "dv_kisa": 20, "dv_uzun": 60, "min_dv_kisa": 15, "min_dv_uzun": 45,
}

_UYE = "Üye kümesi U(t, e): veri['sektor'] (BUGÜNKÜ liste) içinde endustri == e olan, t satırında kapanışı sonlu ve t >= evren_bas_i olan hisseler. "
_RK = "r_k(j) = C[t,j] / C*[t-k,j] - 1; C*[t-k] = [t-k-5, t-k] satırlarındaki son sonlu kapanış (satır = birleşik takvim). "

ONLISTE: List[Dict[str, Any]] = [
    {"ad": "ruz_sek", "formul": "D9 sektör rüzgârı, BÜTÜN üyelerle: ortalama(veri['sepet'][t, j], j sektörde ve sepet sonlu) - veri['piy'][t] "
     "(bırak-birini-dışarıda sepetlerin ortalaması = bütün üyelerin eşit ağırlıklı 60 bar getirisi; D9 tanımı). Eşik üstü fazlası (ruz_sek - 0,10) "
     "ay içi sırada bununla aynıdır, ayrı test edilmez.", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "rüzgârın gücü: güçlü rüzgâr sürer (sanayi momentumu, BK_WEB_AKADEMIK H6 / BK_WEB_UYGULAYICI H10) ya da aşırı uzamış rüzgâr geri döner; yön bilinmiyor"},
    {"ad": "sek_r60_d9", "formul": "ortalama(veri['sepet'][t, j]) sektör üyelerinde (D9 60 bar sepet getirisi, mutlak; piyasa çıkarılmadan)",
     "yon": "iki", "duzey": "sektor", "tur": "surekli", "hipotez": "sepet mutlak getirisi (piyasa düzeyi karışık); H6 ham sanayi getirisi"},
    {"ad": "sek_r20_faz", "formul": _UYE + _RK + "k=20: ortalama r_20 (üyelerde, >= 3 dolu) - ortanca r_20 (t'de geçerli bütün evren)",
     "yon": "iki", "duzey": "sektor", "tur": "surekli", "hipotez": "kısa vadeli sektör ivmesi: rüzgâr hızlanıyor mu, yavaşlıyor mu (akıl yürütme)"},
    {"ad": "sek_r120_faz", "formul": _UYE + _RK + "k=120: ortalama r_120 (üyelerde, >= 3 dolu) - ortanca r_120 (evren)",
     "yon": "yuksek", "duzey": "sektor", "tur": "surekli", "hipotez": "H6 / H10: 6 ay sanayi momentumu ortalama getiriyi artırır (Moskowitz-Grinblatt 1999)"},
    {"ad": "sek_r250_faz", "formul": _UYE + _RK + "k=250: ortalama r_250 (üyelerde, >= 3 dolu) - ortanca r_250 (evren)",
     "yon": "yuksek", "duzey": "sektor", "tur": "surekli", "hipotez": "H6 / H10: 12 ay sanayi momentumu"},
    {"ad": "yay_pos20", "formul": _UYE + _RK + "pay(r_20 > 0) üyelerde (>= 3 dolu)", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "yaygınlık: rüzgâr bütün sektöre yayılmışsa gerçek tema, azsa birkaç hissenin taşıdığı rüzgâr (akıl yürütme)"},
    {"ad": "yay_pos60", "formul": _UYE + _RK + "pay(r_60 > 0) üyelerde (>= 3 dolu)", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "yaygınlık (60 gün; rüzgâr ufkuyla aynı)"},
    {"ad": "yay_sma50", "formul": _UYE + "pay(C[t] > [t-49, t] satırlarındaki sonlu kapanışların ortalaması; >= 40 sonlu) üyelerde (>= 3 dolu üye)",
     "yon": "iki", "duzey": "sektor", "tur": "surekli", "hipotez": "yaygınlık: üyelerin kaçı kendi 50 gün ortalamasının üstünde (genişlik göstergesi)"},
    {"ad": "yay_zirve250", "formul": _UYE + "pay(C[t] >= 0,90 x max(C[t-249..t]); >= 200 sonlu) üyelerde (>= 3 dolu üye)", "yon": "iki", "duzey": "sektor",
     "tur": "surekli", "hipotez": "yaygınlık: üyelerin kaçı 250 gün zirvesine yakın (H6 S6 zirveye yakınlık; sektör düzeyinde)"},
    {"ad": "uye_n", "formul": "|U(t, e)| (bugünkü listeden; sınır: geçmişte listede olmayan / silinen hisseler yok)", "yon": "iki",
     "duzey": "sektor", "tur": "surekli", "hipotez": "küçük sektörde rüzgâr birkaç hisseyle oluşur (gürültü, iki kuyruk), büyük sektörde geniş tema"},
    {"ad": "yas_gun", "formul": "sektör bayrağı B(d, e) = ruz_sek(d, e) >= 0,10 VE ortalama sepet(d, e) > 0 (D9 eşikleri, bütün üyeli); "
     "t'den geriye B'nin kesintisiz açık olduğu satır sayısı (t dahil; t'de kapalıysa 0; veri yoksa kapalı)", "yon": "iki", "duzey": "sektor",
     "tur": "surekli", "hipotez": "rüzgârın yaşı: genç rüzgâr (yeni tema) mı olgun rüzgâr mı büyük kazanan çıkarır (akıl yürütme)"},
    {"ad": "yas_pay250", "formul": "B(d, e) açık satır payı, d = t-249..t (t >= 249)", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "son bir yılda rüzgârın açık olduğu gün payı: kalıcı rüzgârlı sektör mü, seyrek rüzgâr mı"},
    {"ad": "yas_acilis_say", "formul": "B'nin kapalı->açık geçiş sayısı, d = t-249..t (önceki durum t-250); bayrak t'de açıksa bu açılışın son "
     "250 günde kaçıncı olduğudur", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "ilk açılış (yeni tema) ile tekrar eden açılış (dalgalı sektör) farkı"},
    {"ad": "sek_oyn60", "formul": "sepet günlük getirisi b_d = ortalama(C[d]/C[d-1]-1) U(t, e) üyelerinde (ikisi de sonlu, >= 3 üye), "
     "d = t-59..t; std(ln(1+b_d), ddof 1), >= 40 gün", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "oynak sektör iki kuyruğu birden büyütür (BK_WEB_UYGULAYICI simetri notu)"},
    {"ad": "uye_oyn60", "formul": "ortanca_j std(ln(C[d]/C[d-1]), d = t-59..t, ikisi de sonlu, >= 40) U(t, e) üyelerinde (>= 3 dolu üye)",
     "yon": "iki", "duzey": "sektor", "tur": "surekli", "hipotez": "üyelerin tipik oynaklığı (sektör sepetinden ayrı: çeşitlenme)"},
    {"ad": "dagilim60", "formul": _UYE + _RK + "std(r_60, ddof 1) üyelerde (>= 5 dolu)", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "sektör içi dağılım: herkes mi gidiyor, birkaç hisse mi (yüksek dağılım = seçim önemli, kuyruk geniş)"},
    {"ad": "ort_ortanca60", "formul": _UYE + _RK + "ortalama(r_60) - ortanca(r_60) üyelerde (>= 5 dolu)", "yon": "iki", "duzey": "sektor",
     "tur": "surekli", "hipotez": "rüzgârı birkaç büyük kazanan mı çekiyor (sağa çarpık) yoksa tabana mı yayılmış"},
    {"ad": "sek_tepe_dusus", "formul": "sepet endeksi I: I_{t-250} = 1, I_d = I_{d-1} x (1 + b_d), d = t-249..t (b_d yoksa 0; >= 200 dolu b_d); "
     "I_t / max(I) - 1", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "sektör tepeden ne kadar düşük: düşüş sonrası toparlanan sektör (dipte rüzgâr) mı, zirvedeki sektör mü"},
    {"ad": "sek_dip_topar", "formul": "aynı I ile I_t / min(I) - 1", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "sektörün 250 gün dibinden toparlanma büyüklüğü"},
    {"ad": "ust_sek_ruz_pay", "formul": "aynı üst sektördeki (veri['sektor'].sektor) ÖTEKİ alt sektörlerden ruz_sek'i sonlu olanların içinde "
     "B(t, .) açık olanların payı; öteki alt sektör yoksa NaN", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "geniş tema (üst sektörün çoğu rüzgârlı) mı, dar alt sektör hikâyesi mi (akıl yürütme)"},
    {"ad": "islem_artis", "formul": "ln( sum_j ort(C*V, t-19..t) / sum_j ort(C*V, t-79..t-20) ), U(t, e) üyelerinde iki pencerede de yeterli "
     "(>= 15 / >= 45) sonlu C*V olanlar; >= 3 üye", "yon": "iki", "duzey": "sektor", "tur": "surekli",
     "hipotez": "sektöre para girişi (toplam işlem değeri artışı) rüzgârı besliyor mu"},
]


# ================================================================ ÖZELLİK HESABI
def _sektor_kod(veri: Dict[str, Any]) -> Dict[str, Any]:
    """Sembol sütunu -> alt sektör kodu (-1 = yok) ve alt sektör -> üst sektör kodu."""
    S = list(veri["sembol"]); T = veri["sektor"]
    T = T[T.sembol.isin(set(S)) & T.endustri.notna()].drop_duplicates("sembol")
    end = sorted(T.endustri.unique()); ek = {e: i for i, e in enumerate(end)}
    st = T.set_index("sembol")
    kod = np.array([ek[st.endustri[s]] if s in st.index else -1 for s in S], dtype=int)
    ust_ad = T.groupby("endustri").sektor.agg(lambda x: x.mode().iloc[0] if x.notna().any() else "")
    uk = {u: i for i, u in enumerate(sorted(set(ust_ad.values)))}
    ust = np.array([uk[ust_ad[e]] for e in end], dtype=int)
    return {"kod": kod, "ad": end, "ust": ust, "n": len(end)}


def _ort_grup(deger: np.ndarray, kod: np.ndarray, m: np.ndarray, n: int, min_n: int) -> np.ndarray:
    """Alt sektör ortalaması (m & sonlu üyeler; < min_n üye -> NaN)."""
    ok = m & np.isfinite(deger) & (kod >= 0)
    s = np.bincount(kod[ok], weights=deger[ok], minlength=n); c = np.bincount(kod[ok], minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(c >= min_n, s / np.maximum(c, 1), np.nan)


def _sek_bayrak_matris(veri: Dict[str, Any], SK: Dict[str, Any]) -> Dict[str, np.ndarray]:
    """Bütün satırlar d için alt sektör düzeyinde ruz_sek ve ortalama sepet (yalnız d satırı; nedensel)."""
    SEP = veri["sepet"]; PIY = np.asarray(veri["piy"], float); n_d = SEP.shape[0]; kod = SK["kod"]; n = SK["n"]
    ortsep = np.full((n_d, n), np.nan)
    for d in range(n_d):
        ortsep[d] = _ort_grup(np.asarray(SEP[d], float), kod, np.ones(len(kod), bool), n, 1)
    ruz = ortsep - PIY[:, None]
    with np.errstate(invalid="ignore"):
        B = (ruz >= F5_PARAM["ruz_esik"]) & (ortsep > F5_PARAM["ruz_mutlak"])
    return {"ortsep": ortsep, "ruz": ruz, "B": B}


def _gecmis_kapanis(Cs: np.ndarray, k: int, ff: int) -> np.ndarray:
    """Cs: dilim (son satır = t). k satır önceki kapanış: [t-k-ff, t-k] içindeki son sonlu değer."""
    son = Cs.shape[0] - 1; a = son - k
    if a < 0:
        return np.full(Cs.shape[1], np.nan)
    seg = Cs[max(0, a - ff):a + 1]
    out = np.full(Cs.shape[1], np.nan)
    for r in range(seg.shape[0]):     # ileri doğru: son sonlu değer kalır
        v = seg[r]; ok = np.isfinite(v); out[ok] = v[ok]
    return out


def _gun_ozellik(veri: Dict[str, Any], t: int, SK: Dict[str, Any], BM: Dict[str, np.ndarray], evb: np.ndarray) -> Dict[str, np.ndarray]:
    """t satırında BÜTÜN alt sektörlerin özellikleri (yalnız satır <= t)."""
    P = F5_PARAM; kod = SK["kod"]; n = SK["n"]; ff = P["ffill"]
    w0 = max(0, t - 260)
    Cs = np.asarray(veri["C"][w0:t + 1], float); Vs = np.asarray(veri["V"][w0:t + 1], float)
    ct = Cs[-1]
    evr = np.isfinite(ct) & (t >= evb)
    uye = evr & (kod >= 0)
    out: Dict[str, np.ndarray] = {}
    sep_t = np.asarray(veri["sepet"][t], float)
    ortsep = _ort_grup(sep_t, kod, np.ones(len(kod), bool), n, 1)
    out["ruz_sek"] = ortsep - float(veri["piy"][t])
    out["sek_r60_d9"] = ortsep
    r = {}
    for k in (20, 60, 120, 250):
        c0 = _gecmis_kapanis(Cs, k, ff)
        with np.errstate(invalid="ignore", divide="ignore"):
            rk = np.where(np.isfinite(c0) & (c0 > 0), ct / c0 - 1, np.nan)
        rk = np.where(evr, rk, np.nan); r[k] = rk
    for k in (20, 120, 250):
        rr = r[k]
        piy = float(np.median(rr[np.isfinite(rr)])) if np.isfinite(rr).any() else np.nan
        out[f"sek_r{k}_faz"] = _ort_grup(rr, kod, uye, n, P["min_uye"]) - piy
    for k in (20, 60):
        rr = r[k]; d = np.isfinite(rr)
        out[f"yay_pos{k}"] = _ort_grup(np.where(d, (rr > 0).astype(float), np.nan), kod, uye, n, P["min_uye"])
    # 50 gün ortalaması
    seg = Cs[-P["sma"]:]
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        cnt = np.isfinite(seg).sum(0); sma = np.where(cnt >= P["min_sma"], np.nanmean(np.where(np.isfinite(seg), seg, np.nan), axis=0), np.nan) \
            if seg.size else np.full(len(ct), np.nan)
    ust = np.where(np.isfinite(sma), (ct > sma).astype(float), np.nan)
    out["yay_sma50"] = _ort_grup(ust, kod, uye, n, P["min_uye"])
    seg = Cs[-P["zirve_w"]:] if Cs.shape[0] >= P["zirve_w"] else None
    if seg is not None:
        cnt = np.isfinite(seg).sum(0)
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mx = np.nanmax(seg, axis=0)
        z = np.where((cnt >= P["min_zirve"]) & np.isfinite(mx), (ct >= P["zirve_oran"] * mx).astype(float), np.nan)
        out["yay_zirve250"] = _ort_grup(z, kod, uye, n, P["min_uye"])
    else:
        out["yay_zirve250"] = np.full(n, np.nan)
    out["uye_n"] = np.bincount(kod[uye], minlength=n).astype(float)
    # yaş (bütün geçmiş, <= t)
    B = BM["B"][:t + 1]
    acik_t = B[t]
    kap = ~B[::-1]                                         # t'den geriye
    ilk_kap = np.where(kap.any(0), kap.argmax(0), t + 1)
    out["yas_gun"] = np.where(acik_t, ilk_kap, 0).astype(float)
    if t >= 250:
        W = B[t - 250:t + 1]
        out["yas_pay250"] = W[1:].mean(0).astype(float)
        out["yas_acilis_say"] = ((~W[:-1]) & W[1:]).sum(0).astype(float)
    elif t >= 249:
        out["yas_pay250"] = B[t - 249:t + 1].mean(0).astype(float); out["yas_acilis_say"] = np.full(n, np.nan)
    else:
        out["yas_pay250"] = np.full(n, np.nan); out["yas_acilis_say"] = np.full(n, np.nan)
    # günlük getiriler (son 250 + 1 satır)
    with np.errstate(invalid="ignore", divide="ignore"):
        gr = Cs[1:] / Cs[:-1] - 1                           # satır i: d = w0+1+i
    gr = np.where(np.isfinite(gr), gr, np.nan)
    m_uye = uye[None, :]
    G = np.where(m_uye, gr, np.nan)                        # yalnız t'deki üyeler
    nb = np.zeros((G.shape[0], n)); sb = np.zeros((G.shape[0], n))
    for i in range(G.shape[0]):
        ok = np.isfinite(G[i])
        sb[i] = np.bincount(kod[ok], weights=G[i][ok], minlength=n); nb[i] = np.bincount(kod[ok], minlength=n)
    with np.errstate(invalid="ignore", divide="ignore"):
        bd = np.where(nb >= P["min_uye"], sb / np.maximum(nb, 1), np.nan)   # sepet günlük getirisi
    b60 = bd[-P["pencere_oyn"]:]
    lb = np.log1p(b60)
    c60 = np.isfinite(lb).sum(0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        out["sek_oyn60"] = np.where(c60 >= P["min_oyn"], np.nanstd(lb, axis=0, ddof=1), np.nan)
        lg = np.log1p(gr[-P["pencere_oyn"]:])
        cj = np.isfinite(lg).sum(0)
        sj = np.where(cj >= P["min_oyn"], np.nanstd(lg, axis=0, ddof=1), np.nan)
    sj = np.where(uye, sj, np.nan)
    uo = np.full(n, np.nan)
    for e in np.unique(kod[uye & np.isfinite(sj)]):
        v = sj[(kod == e) & uye & np.isfinite(sj)]
        if len(v) >= P["min_uye"]:
            uo[e] = float(np.median(v))
    out["uye_oyn60"] = uo
    # dağılım
    r60 = r[60]; dg = np.full(n, np.nan); oo = np.full(n, np.nan)
    ok = uye & np.isfinite(r60)
    for e in np.unique(kod[ok]):
        v = r60[ok & (kod == e)]
        if len(v) >= P["min_uye_dag"]:
            dg[e] = float(np.std(v, ddof=1)); oo[e] = float(np.mean(v) - np.median(v))
    out["dagilim60"] = dg; out["ort_ortanca60"] = oo
    # tepe / dip (sepet endeksi)
    if bd.shape[0] >= P["pencere_dd"]:
        bw = bd[-P["pencere_dd"]:]
        dolu = np.isfinite(bw).sum(0)
        I = np.vstack([np.ones((1, n)), np.cumprod(1 + np.nan_to_num(bw, nan=0.0), axis=0)])
        It = I[-1]
        out["sek_tepe_dusus"] = np.where(dolu >= P["min_dd"], It / I.max(0) - 1, np.nan)
        out["sek_dip_topar"] = np.where(dolu >= P["min_dd"], It / I.min(0) - 1, np.nan)
    else:
        out["sek_tepe_dusus"] = np.full(n, np.nan); out["sek_dip_topar"] = np.full(n, np.nan)
    # üst sektör
    ruz_t = BM["ruz"][t]; b_t = BM["B"][t]; ust = SK["ust"]; usp = np.full(n, np.nan)
    for e in range(n):
        o = (ust == ust[e]) & np.isfinite(ruz_t); o[e] = False
        if o.any():
            usp[e] = float(b_t[o].mean())
    out["ust_sek_ruz_pay"] = usp
    # işlem değeri artışı
    DV = Cs * Vs
    k1 = DV[-P["dv_kisa"]:]; k0 = DV[-(P["dv_kisa"] + P["dv_uzun"]):-P["dv_kisa"]] if DV.shape[0] >= P["dv_kisa"] + P["dv_uzun"] else None
    if k0 is not None:
        n1 = np.isfinite(k1).sum(0); n0 = np.isfinite(k0).sum(0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            m1 = np.nanmean(k1, axis=0); m0 = np.nanmean(k0, axis=0)
        okd = uye & (n1 >= P["min_dv_kisa"]) & (n0 >= P["min_dv_uzun"]) & np.isfinite(m1) & np.isfinite(m0)
        s1 = np.bincount(kod[okd], weights=m1[okd], minlength=n); s0 = np.bincount(kod[okd], weights=m0[okd], minlength=n)
        cc = np.bincount(kod[okd], minlength=n)
        with np.errstate(invalid="ignore", divide="ignore"):
            out["islem_artis"] = np.where((cc >= P["min_uye"]) & (s0 > 0) & (s1 > 0), np.log(s1 / s0), np.nan)
    else:
        out["islem_artis"] = np.full(n, np.nan)
    return out


def ozellik(veri: Dict[str, Any]) -> pd.DataFrame:
    """Rüzgâr ve kontrol olaylarının hepsi için F5 özellikleri (index olay_id). Yalnız veri sözlüğü; olayın t_i satırından sonrası okunmaz."""
    t0 = time.time()
    O = veri["olaylar"]; SK = _sektor_kod(veri)
    ek = {e: i for i, e in enumerate(SK["ad"])}
    BM = _sek_bayrak_matris(veri, SK)
    evb = veri["evren"].sort_values("j").evren_bas_i.to_numpy()
    adlar = [o["ad"] for o in ONLISTE]
    F = pd.DataFrame(np.nan, index=O.index, columns=adlar, dtype=float)
    e_ol = O.endustri.map(ek)
    for t, g in O.groupby("t_i"):
        t = int(t)
        if t >= veri["C"].shape[0]:
            continue
        D = _gun_ozellik(veri, t, SK, BM, evb)
        ee = e_ol.reindex(g.index)
        okm = ee.notna().to_numpy(); ei = ee.fillna(-1).astype(int).to_numpy()
        for a in adlar:
            v = np.full(len(g), np.nan); v[okm] = D[a][ei[okm]]
            F.loc[g.index, a] = v
    F = F.replace([np.inf, -np.inf], np.nan)
    log.info("özellik: %d olay, %d sütun (%.0f sn)", len(F), F.shape[1], time.time() - t0)
    return F


# ================================================================ ADIMLAR
def adim_onliste() -> Dict[str, Any]:
    yol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol):
        L = BK.bk_onliste_oku(AILE)
        log.info("ön liste zaten var (sha %s)", L["sha"][:12]); return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def _ozet_denetim(F: pd.DataFrame, O: pd.DataFrame) -> Dict[str, Any]:
    out = {}
    for c in F.columns:
        x = F[c]; d = {}
        for tur in ("ruzgar", "kontrol"):
            for h in ("K1", "K2"):
                m = (O.tur == tur) & (O.hucre == h)
                d[f"dolu_{tur}_{h}"] = float(x[m].notna().mean())
        v = x[O.tur == "ruzgar"].dropna()
        d["yuzdelik_ruzgar"] = {str(q): float(np.quantile(v, q / 100)) for q in (1, 25, 50, 75, 99)} if len(v) else {}
        d["sonsuz"] = int(np.isinf(x.to_numpy(float)).sum()); d["essiz"] = int(v.nunique())
        out[c] = d
    return out


def adim_hazirla() -> Dict[str, Any]:
    L = BK.bk_onliste_oku(AILE)
    if [o["ad"] for o in L["liste"]] != [o["ad"] for o in ONLISTE]:
        raise BK.BKHata("koddaki ONLISTE yazılı ön listeyle aynı değil")
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    if G["red"]:
        log.warning("gelecek testi reddetti: %s", G["red"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    den = {"gelecek": {"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"]}, "denetim": _ozet_denetim(F, V["olaylar"])}
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_denetim.json"), "w", encoding="utf-8") as f:
        json.dump(den, f, ensure_ascii=False, indent=1, default=str)
    return den


def adim_degerlendir() -> Dict[str, Any]:
    L = BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    F = pd.read_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    G = json.load(open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_denetim.json"), encoding="utf-8"))["gelecek"]
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}, "tam": {}}
    for o in L["liste"]:
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in R["testler"]]
        sonuc["tam"][o["ad"]] = [{"yon": t["yon"], "ruzgar": t["ruzgar"], "kontrol": t["kontrol"]} for t in R["testler"]]
        log.info("değerlendirildi: %s", o["ad"])
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


def adim_ek() -> Dict[str, Any]:
    """§13 ek bilgi tablosu (test değil; doğrudan sayım; rüzgâr olayları)."""
    V = BK.bk_veri_yukle(); O = V["olaylar"]; O = O[O.tur == "ruzgar"].copy()
    O["ay"] = pd.DatetimeIndex(O.tarih).to_period("M").astype(str)
    out: Dict[str, Any] = {}
    for h in ("K1", "K2"):
        x = O[O.hucre == h]
        g = x.groupby("endustri").agg(olay=("BK", "size"), BK=("BK", "sum"), BKy=("BKy", "sum"), ort_fark=("fark", "mean"))
        g["BK_pay"] = g.BK / g.olay; g["BKy_pay"] = g.BKy / g.olay
        g = g.sort_values(["BK", "olay"], ascending=[False, True])
        top10 = g.head(10); top5 = list(g.head(5).index)
        tb = int(x.BK.sum())
        km = x[x.BK == 1].groupby(["endustri", "ay"]).size().sort_values(ascending=False)
        out[h] = {"olay": int(len(x)), "BK": tb, "BKy": int(x.BKy.sum()),
                  "ilk10": [{"endustri": i, **{k: (float(v) if k in ("ort_fark", "BK_pay", "BKy_pay") else int(v)) for k, v in r.items()}}
                            for i, r in top10.iterrows()],
                  "ilk5_BK": int(x[x.endustri.isin(top5)].BK.sum()),
                  "kume_ilk10": [{"endustri": a, "ay": b, "BK": int(v)} for (a, b), v in km.head(10).items()],
                  "kume_ilk10_BK": int(km.head(10).sum()), "kume_en_buyuk_BK": int(km.iloc[0]) if len(km) else 0,
                  "kume_sayisi": int(len(km)), "sektor_sayisi": int(x.endustri.nunique())}
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_ek.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    return out


def calistir() -> Dict[str, Any]:
    adim_onliste(); adim_hazirla(); s = adim_degerlendir(); adim_ek()
    return s


def _cakisma_kontrol_f5(_once=_CK_ONCE_F5, _dosya="F5_sektor.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    atla = ("_CK_ONCE_F5", "_cakisma_kontrol_f5", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "warnings", "BK", "log", "annotations", "Any", "Dict", "List", "Optional",
           "AILE", "ONLISTE", "ozellik", "calistir")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_f5()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description="BK F5 sektör düzeyi")
    ap.add_argument("komut", choices=["onliste", "hazirla", "degerlendir", "ek", "hepsi"])
    a_ = ap.parse_args()
    try:
        f_ = {"onliste": adim_onliste, "hazirla": adim_hazirla, "degerlendir": adim_degerlendir, "ek": adim_ek, "hepsi": calistir}[a_.komut]
        r_ = f_()
        if a_.komut in ("onliste", "ek"):
            print(json.dumps(r_, ensure_ascii=False, indent=1, default=str)[:6000])
        else:
            print(f"{a_.komut} tamam")
    except BK.BKHata as ex:
        log.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        log.exception("beklenmeyen hata: %s", ex); sys.exit(2)
