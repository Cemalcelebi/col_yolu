# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN — Kol A ilk adım (ön kayıt: arastirma_cikti/goz_ogren/GOZ_OGREN_ON_KAYIT_2026-12-17.md).

Etiket YALNIZ Cemal'in ✓ / ✗ işaretidir (goz_tohum_v1.csv). Sonrası / getiri HİÇBİR aşamada hesaplanmaz:
bütün özellikler, seçim ve çizim karar anına (bölgenin son mumu) kadarki veriyle yapılır.

Komutlar (sırayla):
  python arastirma_cikti/goz_ogren/goz_ogren.py test      # yapay seri sınamaları (özellik işlevi, kesme, boşluk süzgeci)
  python arastirma_cikti/goz_ogren/goz_ogren.py ozellik   # tohum özellikleri + 1.000 kararlık kesme testi
  python arastirma_cikti/goz_ogren/goz_ogren.py egit      # gruplu 5 kat CV, kör AUC, plasebo, taban modeller, önem, son model
  python arastirma_cikti/goz_ogren/goz_ogren.py aday      # ABD + BIST, 1D + 1W, 2016-01 .. 2026-08 ay sonu pencereleri, puan, tekilleştirme
  python arastirma_cikti/goz_ogren/goz_ogren.py tur1      # 80 sayfa seçimi, PDF, anahtar, 4 levha, rapor

Büyük ara çıktılar /tmp/goz_ogren altında (repoya girmez). Repoya: bu kod, rapor, PDF, anahtar, levhalar.
Mimari (KURAL_MOTORU): bütün sabitler GO_E'de; her adım bir işlev; hatalar GOHata ile durur; her adım loglanır.
"""
from __future__ import annotations

import json
import logging
import os
import pickle
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ============================================================ 0) KURALLAR (sabitler; sonuç görülmeden yazıldı)
GO_SURUM = "goz_ogren v1.0 (2026-12-17)"
GO_E: Dict[str, Any] = {
    "tohum": 20261217,
    "cerceve": {"1D": 90, "1W": 60},          # bölgeden önce ekranda görünen mum (ön kayıt §2 / §3)
    "bb_n": 20, "bb_k": 2.0,                    # Bollinger(20, 2)
    "sira_n": 250,                               # 'son 250 mum' pencereleri
    "sekil_n": 40,                               # şekil ailesi (g): 40 nokta
    "varsayilan_L": {"1D": 20, "1W": 10},        # uzunluk bilinmeyen tohumda (işaretlenir)
    "aday_bas": "2016-01-01", "aday_son": "2026-08-31",
    "islem_pencere": 20, "islem_min": 15,        # son 20 günün 15'inde işlem
    "bosluk": 0.25,                              # çerçevede |ln(açılış / önceki kapanış)| > 0,25 olan pencere hariç
    "tur": {"ust": 40, "kararsiz": 20, "alt": 8, "rastgele": 12},
    "ayni_hisse_max": 2,
    "cv_kat": 5, "plasebo_n": 3, "perm_tekrar": 5, "kesme_n": 1000,
    "son_tolerans_gun": 6,                       # tohum son tarihi ile verideki son mum arası en çok
}
GO_KOK = os.path.dirname(os.path.abspath(__file__))
GO_REPO = os.path.abspath(os.path.join(GO_KOK, "..", ".."))
GO_TMP = os.environ.get("GO_TMP", "/tmp/goz_ogren")
GO_VERI = os.environ.get("GO_VERI", "/tmp/veri")
GO_TOHUM = os.path.join(GO_KOK, "goz_tohum_v1.csv")
GO_PDF = os.path.join(GO_KOK, "GOZ_OGREN_TUR1_2026-12-17.pdf")
GO_ANAHTAR = os.path.join(GO_KOK, "goz_ogren_tur1_anahtar.json")
GO_RAPOR = os.path.join(GO_KOK, "GOZ_OGREN_TUR1_RAPOR.md")
GO_PAZAR_DOSYA = {"ABD": "V_ABD.pkl", "BIST": "V_BIST.pkl"}
GO_ADLAR = {"1D": "Günlük", "1W": "Haftalık"}


class GOHata(Exception):
    """Bu modülün bütün durdurucu hataları."""


os.makedirs(GO_TMP, exist_ok=True)
_LOG = logging.getLogger("goz_ogren")
if not _LOG.handlers:
    _LOG.setLevel(logging.INFO)
    _f = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    _h1 = logging.StreamHandler(sys.stdout)
    _h1.setFormatter(_f)
    _h2 = logging.FileHandler(os.path.join(GO_TMP, "goz_ogren.log"), encoding="utf-8")
    _h2.setFormatter(_f)
    _LOG.addHandler(_h1)
    _LOG.addHandler(_h2)


def _yaz_json(yol: str, obj: Any) -> None:
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)


def _oku_json(yol: str) -> Any:
    if not os.path.exists(yol):
        raise GOHata(f"dosya yok: {yol} (önceki komut koşulmadı mı?)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


# ============================================================ 1) VERİ
def go_veri_yukle(pazar: str) -> Dict[str, pd.DataFrame]:
    """Günlük veri; geçerli mum = OHLC sonlu ve > 0, hacim > 0, en yüksek >= en düşük."""
    yol = os.path.join(GO_VERI, GO_PAZAR_DOSYA[pazar])
    if not os.path.exists(yol):
        raise GOHata(f"veri yok: {yol} (islenmis-veri dalından açın: python FON_IZI.py vpac /tmp/iv/veri /tmp/veri)")
    with open(yol, "rb") as f:
        ham = pickle.load(f)
    out: Dict[str, pd.DataFrame] = {}
    for s, d in ham.items():
        if not isinstance(d, pd.DataFrame) or d.empty:
            continue
        x = d[["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
        x.index = pd.to_datetime(x.index).tz_localize(None) if getattr(x.index, "tz", None) else pd.to_datetime(x.index)
        x = x[~x.index.duplicated(keep="last")].sort_index()
        ok = np.isfinite(x[["Open", "High", "Low", "Close"]]).all(axis=1) & (x[["Open", "High", "Low", "Close"]] > 0).all(axis=1)
        ok &= x["Volume"].fillna(0) > 0
        ok &= x["High"] >= x["Low"]
        x = x[ok]
        if len(x) >= 40:
            out[str(s)] = x
    _LOG.info("veri %s: %d sembol", pazar, len(out))
    return out


def go_haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """W-FRI: ilk açılış, en yüksek, en düşük, son kapanış, toplam hacim; 'son_gun' = haftanın son işlem günü, 'ilk_gun'."""
    g = d.resample("W-FRI")
    w = pd.DataFrame({"Open": g["Open"].first(), "High": g["High"].max(), "Low": g["Low"].min(),
                      "Close": g["Close"].last(), "Volume": g["Volume"].sum()})
    gun = pd.Series(d.index, index=d.index)
    w["son_gun"] = gun.resample("W-FRI").last()
    w["ilk_gun"] = gun.resample("W-FRI").first()
    return w.dropna(subset=["Open", "Close"])


def go_hazirla(d: pd.DataFrame, per: str) -> Dict[str, Any]:
    """Seriye ait nedensel diziler (her değer yalnız o mum ve öncesinden). d günlük temiz veri."""
    x = go_haftalik(d) if per == "1W" else d.copy()
    O, H, L, C, V = (x[c].to_numpy(float) for c in ("Open", "High", "Low", "Close", "Volume"))
    cs = pd.Series(C)
    n, k = GO_E["bb_n"], GO_E["bb_k"]
    orta = cs.rolling(n, min_periods=n).mean().to_numpy()
    sd = cs.rolling(n, min_periods=n).std(ddof=0).to_numpy()
    if per == "1W":
        son_gun = pd.DatetimeIndex(x["son_gun"]).to_numpy()
        ilk_gun = pd.DatetimeIndex(x["ilk_gun"]).to_numpy()
    else:
        son_gun = x.index.to_numpy()
        ilk_gun = son_gun
    return {"per": per, "O": O, "H": H, "L": L, "C": C, "V": V, "orta": orta, "ust": orta + k * sd, "alt": orta - k * sd,
            "bbw": (2 * k * sd) / orta, "boy": (H - L) / C, "gov": np.abs(C - O) / O,
            "altf": (np.minimum(O, C) - L) / C, "ustf": (H - np.maximum(O, C)) / C,
            "son_gun": son_gun, "ilk_gun": ilk_gun, "idx": x.index.to_numpy()}


def go_bosluk_bayrak(d: pd.DataFrame) -> np.ndarray:
    """Günlük: |ln(açılış / önceki kapanış)| > eşik ise 1 (ilk mum 0)."""
    O, C = d["Open"].to_numpy(float), d["Close"].to_numpy(float)
    g = np.zeros(len(d), dtype=np.int64)
    g[1:] = (np.abs(np.log(O[1:] / C[:-1])) > GO_E["bosluk"]).astype(np.int64)
    return g


# ============================================================ 2) ÖZELLİK İŞLEVİ (ön kayıt §2; eşik yok)
def _q(a: np.ndarray, p: float) -> float:
    a = a[np.isfinite(a)]
    return float(np.quantile(a, p)) if a.size else np.nan


def _med(a: np.ndarray) -> float:
    a = a[np.isfinite(a)]
    return float(np.median(a)) if a.size else np.nan


def _sira(deger: float, havuz: np.ndarray) -> float:
    h = havuz[np.isfinite(havuz)]
    if not h.size or not np.isfinite(deger):
        return np.nan
    return float((np.sum(h < deger) + 0.5 * np.sum(h == deger)) / h.size)


def _maxdd(c: np.ndarray) -> float:
    if c.size < 2:
        return 0.0
    return float(np.max(1.0 - c / np.maximum.accumulate(c)))


GO_SEKIL_AD = [f"g_{s}{i:02d}" for s in ("c", "h", "l") for i in range(GO_E["sekil_n"])]


def go_ozellik(A: Dict[str, Any], s: int, e: int) -> Dict[str, float]:
    """Bölge s..e (e = karar anı). Bütün diziler ÖNCE [:e+1] ile kesilir: e'den sonraki hiçbir mum okunamaz."""
    per = A["per"]
    cer = GO_E["cerceve"][per]
    a = s - cer
    if e < s or a < GO_E["bb_n"] - 1:
        raise GOHata(f"özellik: çerçeve yetersiz (s={s}, e={e}, gereken önceki mum {cer + GO_E['bb_n'] - 1})")
    X = {k: A[k][:e + 1] for k in ("O", "H", "L", "C", "V", "bbw", "boy", "gov", "altf", "ustf")}
    O, H, L, C, V = X["O"], X["H"], X["L"], X["C"], X["V"]
    n = e - s + 1
    R = slice(s, e + 1)
    P = slice(a, s)
    q250 = slice(max(0, s - GO_E["sira_n"]), s)
    r, b = X["boy"][R], X["gov"][R]
    f: Dict[str, float] = {}
    # (a) mum boyu / gövde / fitiller
    mr = _med(r)
    f["a_boy_med"], f["a_boy_ort"], f["a_boy_p90"], f["a_boy_max"] = mr, float(np.mean(r)), _q(r, 0.9), float(np.max(r))
    f["a_boy_cv"] = float(np.std(r) / np.mean(r)) if np.mean(r) > 0 else np.nan
    f["a_gov_med"], f["a_gov_ort"], f["a_gov_p90"], f["a_gov_max"] = _med(b), float(np.mean(b)), _q(b, 0.9), float(np.max(b))
    rp = (H - L)[R]
    bp = np.abs(C - O)[R]
    f["a_gov_boy_med"] = _med(np.where(rp > 0, bp / np.where(rp > 0, rp, 1), np.nan))
    f["a_alt_med"], f["a_ust_med"] = _med(X["altf"][R]), _med(X["ustf"][R])
    sa, su = float(np.sum(X["altf"][R])), float(np.sum(X["ustf"][R]))
    f["a_alt_ust_log"] = float(np.log((sa + 1e-6) / (su + 1e-6)))
    pre_rp, pre_bp = (H - L)[P], np.abs(C - O)[P]
    mrp = _med(rp)
    f["a_ekran_p90"] = mrp / _q(pre_rp, 0.9) if _q(pre_rp, 0.9) > 0 else np.nan
    f["a_ekran_med"] = mrp / _med(pre_rp) if _med(pre_rp) > 0 else np.nan
    f["a_ekran_max"] = mrp / float(np.max(pre_rp)) if np.max(pre_rp) > 0 else np.nan
    f["a_ekran_gov_p90"] = _med(bp) / _q(pre_bp, 0.9) if _q(pre_bp, 0.9) > 0 else np.nan
    m250 = _med(X["boy"][q250])
    f["a_boy_250"] = mr / m250 if m250 and m250 > 0 else np.nan
    # (b) Bollinger genişliği
    w = X["bbw"]
    wr = w[R]
    f["b_bb_son"], f["b_bb_ort"] = float(w[e]), float(np.nanmean(wr))
    wp = float(np.nanmean(w[P]))
    f["b_bb_once_oran"] = f["b_bb_ort"] / wp if wp > 0 else np.nan
    havuz = w[max(0, e - GO_E["sira_n"] + 1):e + 1]
    f["b_bb_sira"] = _sira(float(w[e]), havuz)
    f["b_bb_min_sira"] = _sira(float(np.nanmin(wr)), havuz)
    # (c) öncesindeki düşüş ve yer
    hq = H[q250]
    tepe_i = int(np.argmax(hq)) + q250.start
    tepe = float(H[tepe_i])
    mc = _med(C[R])
    f["c_derinlik"] = 1.0 - mc / tepe
    f["c_tepe_uzak"] = float(s - tepe_i)
    f["c_hiz"] = f["c_derinlik"] / max(1.0, f["c_tepe_uzak"])
    f["c_cer_getiri"] = float(C[s - 1] / C[a] - 1.0)
    f["c_cer_tepeden"] = float(C[s - 1] / np.max(H[P]) - 1.0)
    y250 = slice(max(0, e - GO_E["sira_n"] + 1), e + 1)
    lo, hi = float(np.min(L[y250])), float(np.max(H[y250]))
    f["c_yer"] = (mc - lo) / (hi - lo) if hi > lo else np.nan
    f["c_dipten"] = float(mc / np.min(L[q250]) - 1.0)
    # (d) bölge içi yön
    lc = np.log(C[R])
    egim = float(np.polyfit(np.arange(n), lc, 1)[0]) if n >= 3 else np.nan
    f["d_egim"] = egim
    f["d_egim_boy"] = egim / mr if mr > 0 else np.nan
    f["d_kayma"] = float(C[e] / C[s] - 1.0)
    f["d_kayma_boy"] = float(np.log(C[e] / C[s]) / mr) if mr > 0 else np.nan
    h2 = n // 2
    Lr, Hr, Cr = L[R], H[R], C[R]
    if h2 >= 1:
        f["d_dip2_dip1"] = float(np.min(Lr[h2:]) / np.min(Lr[:h2]))
        f["d_tepe2_tepe1"] = float(np.max(Hr[h2:]) / np.max(Hr[:h2]))
        dd1, dd2 = _maxdd(Cr[:h2]), _maxdd(Cr[h2:])
        f["d_salinim_2_1"] = float(np.log((dd2 + 1e-4) / (dd1 + 1e-4)))
    else:
        f["d_dip2_dip1"] = f["d_tepe2_tepe1"] = f["d_salinim_2_1"] = np.nan
    gm = float(np.max(np.maximum(O[R], C[R])) - np.min(np.minimum(O[R], C[R])))
    f["d_yuks_govde"] = gm / mc
    f["d_yuks_govde_boy"] = (gm / mc) / mr if mr > 0 else np.nan
    f["d_yuks_fitil"] = float(np.max(Hr) - np.min(Lr)) / mc
    f["d_kapanis_yeri"] = _med(np.where(rp > 0, (Cr - Lr) / np.where(rp > 0, rp, 1), np.nan))
    # (e) uzunluk, küçük mum
    f["e_uzunluk"] = float(n)
    q_r = _q(X["boy"][q250], 0.25)
    q_b = _q(X["gov"][q250], 0.25)
    kr = r < q_r if np.isfinite(q_r) else np.zeros(n, bool)
    f["e_kucuk_say"] = float(np.sum(kr))
    f["e_kucuk_pay"] = float(np.mean(kr))
    f["e_kucuk_gov_pay"] = float(np.mean(b < q_b)) if np.isfinite(q_b) else np.nan
    # (f) hacim
    vp = _med(V[P])
    f["f_hacim_once"] = float(np.log(_med(V[R]) / vp)) if vp > 0 and _med(V[R]) > 0 else np.nan
    if h2 >= 1 and _med(V[R][:h2]) > 0 and _med(V[R][h2:]) > 0:
        f["f_hacim_2_1"] = float(np.log(_med(V[R][h2:]) / _med(V[R][:h2])))
    else:
        f["f_hacim_2_1"] = np.nan
    # (g) şekil: bölgenin son 40 mumu, bölge kapanış ortancasına bölünmüş, 40 noktaya örneklenmiş
    k = min(n, GO_E["sekil_n"])
    seg = slice(e - k + 1, e + 1)
    xs = np.linspace(0, 1, k) if k > 1 else np.array([0.0])
    xt = np.linspace(0, 1, GO_E["sekil_n"])
    for ad, arr in (("c", C), ("h", H), ("l", L)):
        y = arr[seg] / mc
        yy = np.interp(xt, xs, y) if k > 1 else np.full(GO_E["sekil_n"], float(y[0]))
        for i in range(GO_E["sekil_n"]):
            f[f"g_{ad}{i:02d}"] = float(yy[i])
    return f


def go_ozellik_adlari() -> List[str]:
    A = _sent_seri(np.random.default_rng(1), 400, "duz")
    return list(go_ozellik(go_hazirla(A, "1D"), 300, 319).keys())


# ============================================================ 3) TOHUM
def _uzunluk_notu(not_: Any) -> Optional[int]:
    import re
    if not isinstance(not_, str):
        return None
    m = re.search(r"son L = (\d+)", not_)
    if m:
        return int(m.group(1))
    m = re.search(r"t dahil son (\d+) geçerli", not_)
    if m:
        return int(m.group(1))
    return None


def go_tohum_bul(t: pd.Series, A: Dict[str, Any]) -> Tuple[Optional[Tuple[int, int, int, str]], str]:
    """Tohum satırını serideki (s, e, uzunluk, uzunluk_kaynagi) konumuna çevirir; olmazsa (None, neden)."""
    son = pd.Timestamp(t["son"])
    idx = pd.DatetimeIndex(A["son_gun"]) if A["per"] == "1D" else pd.DatetimeIndex(A["idx"])
    if A["per"] == "1W":
        hedef = son + pd.Timedelta(days=(4 - son.weekday()) % 7)
        if hedef not in idx:
            return None, f"haftalık mum yok ({hedef.date()}; veri {idx[0].date()}..{idx[-1].date()})"
        e = int(idx.get_loc(hedef))
    else:
        j = int(idx.searchsorted(son, side="right")) - 1
        if j < 0:
            return None, f"son tarihi veri başından önce ({idx[0].date()})"
        if (son - idx[j]).days > GO_E["son_tolerans_gun"]:
            return None, f"son tarihine yakın mum yok (son {son.date()}; en yakın {idx[j].date()}; veri {idx[0].date()}..{idx[-1].date()})"
        e = j
    if isinstance(t["ilk"], str) and t["ilk"]:
        ilk = pd.Timestamp(t["ilk"])
        if A["per"] == "1W":
            ilk = ilk + pd.Timedelta(days=(4 - ilk.weekday()) % 7)
        s = int(idx.searchsorted(ilk, side="left"))
        kay = "ilk"
    else:
        L = _uzunluk_notu(t.get("pencere_notu"))
        kay = "pencere_notu"
        if L is None:
            L, kay = GO_E["varsayilan_L"][A["per"]], "varsayilan"
        s = e - L + 1
    if s > e:
        return None, "ilk > son"
    if s - GO_E["cerceve"][A["per"]] < GO_E["bb_n"] - 1:
        return None, f"çerçeve için veri yetersiz (bölge başından önce {s} mum; gereken {GO_E['cerceve'][A['per']] + GO_E['bb_n'] - 1})"
    return (s, e, e - s + 1, kay), ""


def go_cmd_ozellik() -> Dict[str, Any]:
    t0 = time.time()
    T = pd.read_csv(GO_TOHUM, dtype={"ilk": str, "son": str})
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    satir, kullanilamadi = [], []
    onb: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    for _, t in T.iterrows():
        d = veri[t["pazar"]].get(t["sembol"])
        if d is None:
            kullanilamadi.append({"kimlik": t["kimlik"], "neden": "fiyat verisi yok (sembol evrende değil)"})
            continue
        key = (t["pazar"], t["sembol"], t["periyot"])
        if key not in onb:
            onb[key] = go_hazirla(d, t["periyot"])
        A = onb[key]
        try:
            konum, neden = go_tohum_bul(t, A)
            if konum is None:
                kullanilamadi.append({"kimlik": t["kimlik"], "neden": neden})
                continue
            s, e, n, kay = konum
            f = go_ozellik(A, s, e)
        except GOHata as h:
            kullanilamadi.append({"kimlik": t["kimlik"], "neden": str(h)})
            continue
        f.update({"kimlik": t["kimlik"], "pazar": t["pazar"], "sembol": t["sembol"], "periyot": t["periyot"],
                  "etiket": int(t["etiket"]), "kor": t["kor"], "uzunluk_kaynagi": kay,
                  "uzunluk_varsayilan": int(kay == "varsayilan"),
                  "s_tarih": str(pd.Timestamp(A["ilk_gun"][s]).date()), "e_tarih": str(pd.Timestamp(A["son_gun"][e]).date())})
        satir.append(f)
    F = pd.DataFrame(satir)
    F.to_csv(os.path.join(GO_TMP, "tohum_ozellik.csv"), index=False)
    pd.DataFrame(kullanilamadi).to_csv(os.path.join(GO_TMP, "tohum_kullanilamadi.csv"), index=False)
    _LOG.info("tohum: kullanılan %d, kullanılamadı %d", len(F), len(kullanilamadi))
    kes = go_kesme_testi(veri)
    sonuc = {"kullanilan": int(len(F)), "kullanilamadi": int(len(kullanilamadi)),
             "kullanilamadi_neden": pd.Series([k["neden"].split(" (")[0] for k in kullanilamadi]).value_counts().to_dict(),
             "uzunluk_kaynagi": F["uzunluk_kaynagi"].value_counts().to_dict(),
             "etiket_pazar_periyot": F.groupby(["pazar", "periyot", "etiket"]).size().rename("n").reset_index().to_dict("records"),
             "kor_etiket": F.groupby([F["kor"].fillna(-1).astype(int), "etiket"]).size().rename("n").reset_index().to_dict("records"),
             "kesme": kes, "sure_sn": round(time.time() - t0, 1)}
    _yaz_json(os.path.join(GO_TMP, "sonuc_ozellik.json"), sonuc)
    if kes["fark"] != 0:
        raise GOHata(f"KESME TESTİ: {kes['fark']} kararda fark var: geleceğe bakma; dur ve düzelt")
    return sonuc


def go_kesme_testi(veri: Dict[str, Dict[str, pd.DataFrame]]) -> Dict[str, Any]:
    """1.000 rastgele (pazar, sembol, periyot, gün, uzunluk): tam seriden hazırlanmış dizilerle (aday yolu) hesaplanan
    özellik == veri karar gününde FİZİKSEL kesilip baştan hazırlanmış dizilerle hesaplanan özellik."""
    rng = np.random.default_rng(GO_E["tohum"])
    kombi = [(p, s) for p in veri for s in veri[p]]
    fark, n_ok, n_dene, ornek = 0, 0, 0, []
    while n_ok < GO_E["kesme_n"] and n_dene < GO_E["kesme_n"] * 20:
        n_dene += 1
        p, sym = kombi[int(rng.integers(len(kombi)))]
        per = "1W" if rng.random() < 0.3 else "1D"
        d = veri[p][sym]
        A = go_hazirla(d, per)
        N = len(A["C"])
        L = int(rng.choice([10, 20, 40, 80] if per == "1D" else [6, 10, 16]))
        cer = GO_E["cerceve"][per]
        e_min = cer + GO_E["bb_n"] - 1 + L - 1
        if N - 1 <= e_min:
            continue
        e = int(rng.integers(e_min, N - 1))   # son mum değil: kesme bir şey atsın
        s = e - L + 1
        f_tam = go_ozellik(A, s, e)
        kes_gun = pd.Timestamp(A["son_gun"][e])
        d_kes = d[d.index <= kes_gun]
        A2 = go_hazirla(d_kes, per)
        if len(A2["C"]) != e + 1:
            fark += 1
            ornek.append(f"{p}/{sym}/{per}/{kes_gun.date()}: kesik seri boyu {len(A2['C'])} != {e + 1}")
            n_ok += 1
            continue
        f_kes = go_ozellik(A2, s, e)
        esit = all((np.isnan(f_tam[k]) and np.isnan(f_kes[k])) or f_tam[k] == f_kes[k] for k in f_tam)
        if not esit:
            fark += 1
            kotu = [k for k in f_tam if not ((np.isnan(f_tam[k]) and np.isnan(f_kes[k])) or f_tam[k] == f_kes[k])][:5]
            ornek.append(f"{p}/{sym}/{per}/{kes_gun.date()}: {kotu}")
        n_ok += 1
    _LOG.info("kesme testi: %d karar, fark %d", n_ok, fark)
    return {"karar": n_ok, "fark": fark, "ornek": ornek[:10], "olcut": "birebir eşitlik (NaN = NaN)"}


# ============================================================ 4) EĞİTİM
def _model(tohum: int):
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(random_state=tohum, max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                          min_samples_leaf=10, l2_regularization=1.0)


def _cv_oof(X: np.ndarray, y: np.ndarray, grup: np.ndarray, tohum: int) -> np.ndarray:
    from sklearn.model_selection import StratifiedGroupKFold
    oof = np.full(len(y), np.nan)
    kf = StratifiedGroupKFold(n_splits=GO_E["cv_kat"], shuffle=True, random_state=GO_E["tohum"])
    for tr, te in kf.split(X, y, grup):
        m = _model(tohum).fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
    return oof


def _auc(y: np.ndarray, p: np.ndarray) -> Optional[float]:
    from sklearn.metrics import roc_auc_score
    ok = np.isfinite(p)
    if len(np.unique(y[ok])) < 2:
        return None
    return round(float(roc_auc_score(y[ok], p[ok])), 3)


def go_cmd_egit() -> Dict[str, Any]:
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.inspection import permutation_importance
    F = pd.read_csv(os.path.join(GO_TMP, "tohum_ozellik.csv"))
    ad = go_ozellik_adlari()
    eksik = [c for c in ad if c not in F.columns]
    if eksik:
        raise GOHata(f"özellik sütunu eksik: {eksik[:5]}")
    X = F[ad].to_numpy(float)
    y = F["etiket"].to_numpy(int)
    grup = (F["pazar"] + "/" + F["sembol"]).to_numpy()
    T = GO_E["tohum"]
    oof = _cv_oof(X, y, grup, T)
    F["oof"] = oof
    kor = F["kor"].fillna(-1).astype(int).to_numpy() == 1
    sonuc: Dict[str, Any] = {"n": int(len(y)), "n_olumlu": int(y.sum()), "n_grup": int(len(set(grup))),
                             "auc_hepsi": _auc(y, oof), "auc_kor": _auc(y[kor], oof[kor]), "n_kor": int(kor.sum()),
                             "auc_kor_degil": _auc(y[~kor], oof[~kor])}
    kir = []
    for (p, per), g in F.groupby(["pazar", "periyot"]):
        gk = g[g["kor"].fillna(-1).astype(int) == 1]
        kir.append({"pazar": p, "periyot": per, "n": len(g), "olumlu": int(g["etiket"].sum()),
                    "auc": _auc(g["etiket"].to_numpy(), g["oof"].to_numpy()),
                    "n_kor": len(gk), "auc_kor": _auc(gk["etiket"].to_numpy(), gk["oof"].to_numpy()) if len(gk) else None})
    for p, g in F.groupby("pazar"):
        kir.append({"pazar": p, "periyot": "hepsi", "n": len(g), "olumlu": int(g["etiket"].sum()),
                    "auc": _auc(g["etiket"].to_numpy(), g["oof"].to_numpy()), "n_kor": None, "auc_kor": None})
    sonuc["kirilim"] = kir
    # plasebo
    rng = np.random.default_rng(T)
    pl = []
    for i in range(GO_E["plasebo_n"]):
        yk = rng.permutation(y)
        o = _cv_oof(X, yk, grup, T + i + 1)
        pl.append({"auc_hepsi": _auc(yk, o), "auc_kor": _auc(yk[kor], o[kor])})
    sonuc["plasebo"] = pl
    # taban modeller (tek özellik, aynı CV)
    tb = {}
    for nm, c in (("yalniz_uzunluk", "e_uzunluk"), ("yalniz_mum_boyu", "a_boy_med")):
        o = _cv_oof(F[[c]].to_numpy(float), y, grup, T)
        tb[nm] = {"ozellik": c, "auc_hepsi": _auc(y, o), "auc_kor": _auc(y[kor], o[kor])}
    sonuc["taban"] = tb
    # permütasyon önemi (dış katlarda)
    kf = StratifiedGroupKFold(n_splits=GO_E["cv_kat"], shuffle=True, random_state=T)
    imp = np.zeros(len(ad))
    for tr, te in kf.split(X, y, grup):
        m = _model(T).fit(X[tr], y[tr])
        r = permutation_importance(m, X[te], y[te], scoring="roc_auc", n_repeats=GO_E["perm_tekrar"], random_state=T)
        imp += r.importances_mean / GO_E["cv_kat"]
    sira = np.argsort(-imp)[:15]
    sonuc["onem15"] = [{"ozellik": ad[i], "auc_dusus": round(float(imp[i]), 4)} for i in sira]
    aile = {}
    for i, c in enumerate(ad):
        aile.setdefault(c.split("_")[0], 0.0)
        aile[c.split("_")[0]] += float(imp[i])
    sonuc["onem_aile"] = {k: round(v, 4) for k, v in sorted(aile.items())}
    # son model
    M = _model(T).fit(X, y)
    with open(os.path.join(GO_TMP, "model.pkl"), "wb") as f:
        pickle.dump({"model": M, "ozellik": ad, "surum": GO_SURUM}, f)
    sonuc["sentetik"] = go_sentetik_puan(M, ad)
    F[["kimlik", "pazar", "sembol", "periyot", "etiket", "kor", "oof"]].to_csv(os.path.join(GO_TMP, "tohum_oof.csv"), index=False)
    _yaz_json(os.path.join(GO_TMP, "sonuc_egit.json"), sonuc)
    _LOG.info("eğitim: AUC hepsi %s, kör %s, plasebo %s, taban %s", sonuc["auc_hepsi"], sonuc["auc_kor"],
              [p["auc_hepsi"] for p in pl], {k: v["auc_hepsi"] for k, v in tb.items()})
    return sonuc


# ============================================================ 5) YAPAY SERİLER (test)
def _sent_seri(rng: np.random.Generator, N: int, tur: str, serit_bas: int = 300, serit_n: int = 25) -> pd.DataFrame:
    """'duz': rastgele yürüyüş + sert düşüş + dipte ince düz şerit (serit_bas .. +serit_n); 'yuruyus': saf rastgele yürüyüş."""
    gun = pd.bdate_range("2018-01-01", periods=N)
    r = rng.normal(0, 0.02, N)
    if tur == "duz":
        r[serit_bas - 40:serit_bas] = rng.normal(-0.02, 0.025, 40)
        r[serit_bas:serit_bas + serit_n] = rng.normal(0, 0.002, serit_n)
    C = 100 * np.exp(np.cumsum(r))
    O = np.r_[C[0], C[:-1]] * (1 + rng.normal(0, 0.001, N))
    sp = np.abs(rng.normal(0, 0.012, N))
    if tur == "duz":
        sp[serit_bas:serit_bas + serit_n] = np.abs(rng.normal(0, 0.002, serit_n))
    H = np.maximum(O, C) * (1 + sp)
    L = np.minimum(O, C) * (1 - sp)
    return pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Volume": 1e6 + rng.random(N) * 1e5}, index=gun)


def go_sentetik_puan(M: Any, ad: List[str], n: int = 30) -> Dict[str, Any]:
    """Beklenti: düz ince şerit gömülü seri yüksek puan, rastgele yürüyüş düşük puan (tohum modelinde)."""
    rng = np.random.default_rng(GO_E["tohum"] + 7)
    p_duz, p_yur = [], []
    for _ in range(n):
        A = go_hazirla(_sent_seri(rng, 400, "duz"), "1D")
        p_duz.append(float(M.predict_proba(np.array([[go_ozellik(A, 300, 324)[c] for c in ad]]))[0, 1]))
        B = go_hazirla(_sent_seri(rng, 400, "yuruyus"), "1D")
        p_yur.append(float(M.predict_proba(np.array([[go_ozellik(B, 300, 324)[c] for c in ad]]))[0, 1]))
    md, my = float(np.median(p_duz)), float(np.median(p_yur))
    return {"n": n, "duz_serit_ortanca": round(md, 3), "rastgele_yuruyus_ortanca": round(my, 3),
            "duz_buyuk_pay": round(float(np.mean(np.array(p_duz)[:, None] > np.array(p_yur)[None, :])), 3),
            "beklenti_tuttu": bool(md > my)}


def go_cmd_test() -> Dict[str, Any]:
    rng = np.random.default_rng(3)
    sonuc = []

    def ekle(ad: str, ok: bool, bilgi: Any = None) -> None:
        sonuc.append({"test": ad, "gecti": bool(ok), "bilgi": bilgi})
        _LOG.info("TEST %s: %s %s", ad, "GEÇTİ" if ok else "KALDI", bilgi if bilgi is not None else "")

    d = _sent_seri(rng, 400, "duz")
    A = go_hazirla(d, "1D")
    f = go_ozellik(A, 300, 324)
    B = go_hazirla(_sent_seri(rng, 400, "yuruyus"), "1D")
    g = go_ozellik(B, 300, 324)
    ekle("özellik sayısı", len(f) == len(go_ozellik_adlari()), len(f))
    ekle("şerit: ekrandaki büyük mumlara oran küçük", f["a_ekran_p90"] < g["a_ekran_p90"], (round(f["a_ekran_p90"], 3), round(g["a_ekran_p90"], 3)))
    ekle("şerit: Bollinger sırası düşük", f["b_bb_sira"] < 0.2, round(f["b_bb_sira"], 3))
    ekle("şerit: düşüş derinliği > 0,3", f["c_derinlik"] > 0.3, round(f["c_derinlik"], 3))
    ekle("şerit: uzunluk 25", f["e_uzunluk"] == 25)
    # kesme: geleceği değiştirmek özelliği değiştirmez
    d2 = d.copy()
    d2.iloc[325:] = d2.iloc[325:] * 3.0
    f2 = go_ozellik(go_hazirla(d2, "1D"), 300, 324)
    ekle("gelecek değişince özellik aynı", all((np.isnan(f[k]) and np.isnan(f2[k])) or f[k] == f2[k] for k in f))
    # haftalık
    W = go_hazirla(_sent_seri(rng, 1000, "duz", serit_bas=800, serit_n=60), "1W")
    try:
        fw = go_ozellik(W, 150, 159)
        ekle("haftalık özellik hesaplanıyor", np.isfinite(fw["a_boy_med"]))
    except GOHata as h:
        ekle("haftalık özellik hesaplanıyor", False, str(h))
    # çerçeve yetersiz -> hata
    try:
        go_ozellik(A, 50, 60)
        ekle("çerçeve yetersizse durur", False)
    except GOHata:
        ekle("çerçeve yetersizse durur", True)
    # boşluk bayrağı
    d3 = d.copy()
    d3.iloc[200, d3.columns.get_loc("Open")] = d3.iloc[199]["Close"] * 1.4
    ekle("boşluk bayrağı", int(go_bosluk_bayrak(d3)[200]) == 1 and int(go_bosluk_bayrak(d3).sum()) >= 1)
    _yaz_json(os.path.join(GO_TMP, "sonuc_test.json"), sonuc)
    if not all(s["gecti"] for s in sonuc):
        raise GOHata("test kaldı")
    return {"test": len(sonuc), "gecti": sum(s["gecti"] for s in sonuc)}


# ============================================================ 6) ADAY ÜRETİMİ
def go_uzunluklar() -> Dict[str, List[int]]:
    F = pd.read_csv(os.path.join(GO_TMP, "tohum_ozellik.csv"))
    F = F[F["uzunluk_varsayilan"] == 0]
    out = {}
    for per in ("1D", "1W"):
        u = F.loc[F["periyot"] == per, "e_uzunluk"].to_numpy(float)
        out[per] = sorted(set(int(round(np.percentile(u, q))) for q in (25, 50, 75)))
    return out


def go_cmd_aday(P: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """P = None: tur 1 davranışı (değişmedi). P (tur 2+): 'model', 'dir', 'hisse_haric' (set), 'bolge_haric' (dict),
    'uzunluk' (dict), 'kilitli_esik' (bölge günlük mumlarında O = H = L = C payı bu eşiği aşarsa aday değil); çıktıya 'ham' (karar değeri) eklenir."""
    t0 = time.time()
    CD = P["dir"] if P else GO_TMP
    with open(P["model"] if P else os.path.join(GO_TMP, "model.pkl"), "rb") as f:
        MP = pickle.load(f)
    M, ad = MP["model"], MP["ozellik"]
    if ad != go_ozellik_adlari():
        raise GOHata("model özellik listesi koddakinden farklı")
    EK: List[Tuple[str, Any]] = []   # sınav: plasebo modelleri aynı pencereleri ayrıca puanlar (P['ek_model']; yoksa boş)
    if P and P.get("ek_model"):
        for nm_, yol_ in P["ek_model"].items():
            with open(yol_, "rb") as f:
                EM_ = pickle.load(f)
            if EM_["ozellik"] != ad:
                raise GOHata(f"ek model {nm_}: özellik listesi farklı")
            EK.append((nm_, EM_["model"]))
    T = pd.read_csv(GO_TOHUM, dtype={"ilk": str, "son": str})
    tohum_hisse = set(zip(T["pazar"], T["sembol"]))
    tohum_bolge = {}
    for _, t in T.iterrows():
        ilk = pd.Timestamp(t["ilk"]) if isinstance(t["ilk"], str) and t["ilk"] else pd.Timestamp(t["son"]) - pd.Timedelta(days=120)
        tohum_bolge.setdefault((t["pazar"], t["sembol"]), []).append((ilk, pd.Timestamp(t["son"])))
    if P:
        tohum_hisse |= set(P["hisse_haric"])
        for k_, v_ in P["bolge_haric"].items():
            tohum_bolge.setdefault(k_, []).extend(v_)
    UZ = P["uzunluk"] if P else go_uzunluklar()
    _LOG.info("aday pencere uzunlukları: %s", UZ)
    bas, son = pd.Timestamp(GO_E["aday_bas"]), pd.Timestamp(GO_E["aday_son"])
    kayit, say = [], {}

    def sayac(k: str, n: int = 1) -> None:
        say[k] = say.get(k, 0) + n

    for pazar in GO_PAZAR_DOSYA:
        veri = go_veri_yukle(pazar)
        takvim = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in veri.values()])))
        ay_son = pd.Series(takvim, index=takvim)
        ay_son = ay_son[(ay_son >= bas) & (ay_son <= son)].groupby([ay_son.dt.year, ay_son.dt.month]).max()
        ay_son = pd.DatetimeIndex(ay_son.values)
        tk_pos = {d: i for i, d in enumerate(takvim)}
        for sym, d in veri.items():
            if (pazar, sym) in tohum_hisse:
                sayac(f"{pazar}: tohum hissesi (hariç)")
                continue
            gun = d.index
            gb = np.cumsum(go_bosluk_bayrak(d))
            if P:
                duz = ((d["Open"] == d["High"]) & (d["High"] == d["Low"]) & (d["Low"] == d["Close"])).to_numpy(np.int64)
                duz_c = np.r_[0, np.cumsum(duz)]
            gidx = pd.DatetimeIndex(gun)
            for per in ("1D", "1W"):
                A = go_hazirla(d, per)
                X_e, meta = [], []
                for D in ay_son:
                    if per == "1D":
                        if D not in gidx:
                            sayac(f"{pazar} {per}: karar gününde mum yok")
                            continue
                        e = int(gidx.get_loc(D))
                        karar = D
                    else:
                        lab = pd.DatetimeIndex(A["idx"])
                        e = int(lab.searchsorted(D, side="right")) - 1
                        if e < 0 or lab[e].month != D.month or lab[e].year != D.year:
                            sayac(f"{pazar} {per}: ay içinde tamam hafta yok")
                            continue
                        karar = pd.Timestamp(A["son_gun"][e])
                    # son 20 günün 15'inde işlem (pazar takvimi)
                    kp = tk_pos.get(karar)
                    if kp is None:
                        continue
                    t20 = takvim[max(0, kp - GO_E["islem_pencere"] + 1):kp + 1]
                    if int(gidx.isin(t20).sum()) < GO_E["islem_min"]:
                        sayac(f"{pazar} {per}: işlem şartı (son 20 günün 15'i)")
                        continue
                    for L in UZ[per]:
                        s = e - L + 1
                        a = s - GO_E["cerceve"][per]
                        if a < GO_E["bb_n"] - 1:
                            sayac(f"{pazar} {per}: çerçeve için veri yetersiz")
                            continue
                        cer_bas = pd.Timestamp(A["ilk_gun"][a])
                        i0 = int(gidx.searchsorted(cer_bas, side="left"))
                        i1 = int(gidx.searchsorted(karar, side="right")) - 1
                        if gb[i1] - gb[i0] > 0:   # çerçevenin ilk mumundan sonraki her açılış (i0+1 .. i1)
                            sayac(f"{pazar} {per}: çerçevede açılış boşluğu > 0,25")
                            continue
                        bs, bsn = pd.Timestamp(A["ilk_gun"][s]), karar
                        if any(not (bsn < x0 or bs > x1) for x0, x1 in tohum_bolge.get((pazar, sym), [])):
                            sayac(f"{pazar} {per}: tohum bölgesiyle örtüşme (hariç)")
                            continue
                        if P:
                            j0 = int(gidx.searchsorted(bs, side="left"))
                            j1 = int(gidx.searchsorted(bsn, side="right"))
                            if j1 > j0 and (duz_c[j1] - duz_c[j0]) / (j1 - j0) > P["kilitli_esik"]:
                                sayac(f"{pazar} {per}: kilitli / tek fiyatlı mum > %20 (hariç)")
                                continue
                        try:
                            f = go_ozellik(A, s, e)
                        except GOHata:
                            sayac(f"{pazar} {per}: özellik hatası")
                            continue
                        X_e.append([f[c] for c in ad])
                        meta.append((pazar, sym, per, int(s), int(e), int(L), str(bs.date()), str(bsn.date()),
                                     f["a_boy_med"], f["a_gov_med"]))
                        sayac(f"{pazar} {per}: pencere")
                if X_e:
                    p = M.predict_proba(np.asarray(X_e, float))[:, 1]
                    if P:
                        hm = M.decision_function(np.asarray(X_e, float))
                        ekh = [EM_.decision_function(np.asarray(X_e, float)) for _, EM_ in EK]
                        for j_, (m_, pp, hh) in enumerate(zip(meta, p, hm)):
                            kayit.append(m_ + (float(pp), float(hh)) + tuple(float(x_[j_]) for x_ in ekh))
                    else:
                        for m_, pp in zip(meta, p):
                            kayit.append(m_ + (float(pp),))
        _LOG.info("aday %s bitti (%d kayıt, %.0f sn)", pazar, len(kayit), time.time() - t0)
    K = pd.DataFrame(kayit, columns=["pazar", "sembol", "periyot", "s", "e", "L", "ilk", "son", "boy_med", "gov_med", "puan"]
                     + (["ham"] if P else []) + [f"ham_{nm_}" for nm_, _ in EK])
    K.to_csv(os.path.join(CD, "aday_tum.csv.gz"), index=False)
    # tekilleştirme: aynı hissede (iki periyot birlikte) tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere
    K = K.sort_values("puan", ascending=False, kind="mergesort").reset_index(drop=True)
    tut = np.zeros(len(K), bool)
    kabul: Dict[Tuple[str, str], List[Tuple[pd.Timestamp, pd.Timestamp]]] = {}
    ilk = pd.to_datetime(K["ilk"]).to_numpy()
    sn = pd.to_datetime(K["son"]).to_numpy()
    for i, (pz, sy) in enumerate(zip(K["pazar"].to_numpy(), K["sembol"].to_numpy())):
        lst = kabul.setdefault((pz, sy), [])
        if all(sn[i] < x0 or ilk[i] > x1 for x0, x1 in lst):
            lst.append((ilk[i], sn[i]))
            tut[i] = True
    U = K[tut].reset_index(drop=True)
    U.to_csv(os.path.join(CD, "aday_tekil.csv.gz"), index=False)
    sonuc = {"uzunluklar": UZ, "sayac": say, "pencere_tum": int(len(K)), "tekil": int(len(U)),
             "tekil_pazar_periyot": U.groupby(["pazar", "periyot"]).size().to_dict(),
             "puan_dagilim_tekil": {str(q): round(float(U["puan"].quantile(q)), 3) for q in (0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99)},
             "tekil_hisse": int(U[["pazar", "sembol"]].drop_duplicates().shape[0]), "sure_sn": round(time.time() - t0, 1)}
    sonuc["tekil_pazar_periyot"] = {f"{k[0]} {k[1]}": int(v) for k, v in sonuc["tekil_pazar_periyot"].items()}
    _yaz_json(os.path.join(CD, "sonuc_aday.json"), sonuc)
    return sonuc


# ============================================================ 7) TUR 1 SEÇİMİ, PDF, ANAHTAR, LEVHA, RAPOR
def _paylar(toplam: int, w_pay: float) -> Dict[Tuple[str, str], int]:
    """Yarı ABD yarı BIST; her pazarda haftalık payı tohumdaki gibi (yuvarlanmış, en az 1 eğer toplam >= 4)."""
    out = {}
    for pz, n in (("ABD", toplam // 2), ("BIST", toplam - toplam // 2)):
        w = int(round(n * w_pay))
        if n >= 4 and w == 0:
            w = 1
        out[(pz, "1W")] = w
        out[(pz, "1D")] = n - w
    return out


def go_tur1_sec(U: pd.DataFrame, w_pay: float) -> pd.DataFrame:
    rng = np.random.default_rng(GO_E["tohum"])
    kullan: Dict[Tuple[str, str], int] = {}
    secili: List[int] = []
    U = U.copy()
    U["kararsizlik"] = (U["puan"] - 0.5).abs()

    def al(kol: str, n_kol: int, sirala) -> None:
        for (pz, per), n in _paylar(n_kol, w_pay).items():
            havuz = U[(U["pazar"] == pz) & (U["periyot"] == per) & (~U.index.isin(secili))]
            havuz = sirala(havuz)
            k = 0
            for i, r in havuz.iterrows():
                if k >= n:
                    break
                if kullan.get((pz, r["sembol"]), 0) >= GO_E["ayni_hisse_max"]:
                    continue
                kullan[(pz, r["sembol"])] = kullan.get((pz, r["sembol"]), 0) + 1
                secili.append(i)
                U.loc[i, "kol"] = kol
                k += 1
            if k < n:
                raise GOHata(f"tur1: {kol} {pz} {per} için yeterli aday yok ({k}/{n})")

    E = GO_E["tur"]
    al("ust", E["ust"], lambda h: h.sort_values("puan", ascending=False, kind="mergesort"))
    al("alt", E["alt"], lambda h: h.sort_values("puan", ascending=True, kind="mergesort"))
    al("kararsiz", E["kararsiz"], lambda h: h.sort_values("kararsizlik", ascending=True, kind="mergesort"))
    al("rastgele", E["rastgele"], lambda h: h.iloc[rng.permutation(len(h))])
    S = U.loc[secili].copy()
    S = S.iloc[np.random.default_rng(GO_E["tohum"] + 1).permutation(len(S))].reset_index(drop=True)
    S["sayfa"] = np.arange(1, len(S) + 1)
    return S


def go_ciz(plt: Any, A: Dict[str, Any], s: int, e: int, per: str, baslik: str, alt_baslik: str, figsize: Tuple[float, float],
           onay: bool = True) -> Any:
    """Cemal'in ekranı gibi: doğrusal eksen, gri Bollinger(20, 2); çerçeve bölgeden önce 60 hafta / 90 gün; grafik bölgenin
    son mumunda KESİK (e'den sonrası çizilmez); ince turuncu kutu (bölge gövdeleri); ad, tarih, fiyat etiketi yok."""
    from matplotlib.patches import Rectangle
    a = s - GO_E["cerceve"][per]
    sl = slice(a, e + 1)
    O, H, L, C = A["O"][sl], A["H"][sl], A["L"][sl], A["C"][sl]
    U_, M_, Al = A["ust"][sl], A["orta"][sl], A["alt"][sl]
    xs = np.arange(1, e - a + 2)
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([0.04, 0.17, 0.93, 0.70] if onay else [0.03, 0.06, 0.94, 0.78])
    ax.fill_between(xs, Al, U_, color="0.86", zorder=1, linewidth=0)
    for yv in (U_, M_, Al):
        ax.plot(xs, yv, color="0.35", linewidth=0.7, zorder=2)
    renk = np.where(C >= O, "#1a9850", "#d73027")
    ax.vlines(xs, L, H, colors=renk, linewidth=1.1, zorder=3)
    gen = 0.72 if len(xs) < 200 else 0.6
    for xi, o, c, rk in zip(xs, O, C, renk):
        ax.add_patch(Rectangle((xi - gen / 2, min(o, c)), gen, max(abs(c - o), 1e-12), facecolor=rk, edgecolor=rk,
                               linewidth=0.5, zorder=4))
    ylo, yhi = float(np.min(L)), float(np.max(H))
    pay = (yhi - ylo) * 0.04
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(0, len(xs) + 1)
    blo = float(np.min(np.minimum(A["O"][s:e + 1], A["C"][s:e + 1])))
    bhi = float(np.max(np.maximum(A["O"][s:e + 1], A["C"][s:e + 1])))
    if bhi - blo < (yhi - ylo) * 0.004:
        m = (blo + bhi) / 2
        blo, bhi = m - (yhi - ylo) * 0.002, m + (yhi - ylo) * 0.002
    ax.add_patch(Rectangle((s - a + 0.5, blo), e - s + 1, bhi - blo, facecolor="orange", alpha=0.15,
                           edgecolor="darkorange", linewidth=1.2, zorder=5))
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color("0.7")
    olc = min(1.0, figsize[1] / 13.3) ** 0.5
    fig.text(0.04, 0.975, baslik, fontsize=22 * olc, fontweight="bold", va="top")
    fig.text(0.04, 0.925 if onay else 0.905, alt_baslik, fontsize=13 * olc, va="top", color="0.25")
    if onay:
        fig.text(0.12, 0.07, "✓  ☐", fontsize=44, va="center")
        fig.text(0.60, 0.07, "✗  ☐", fontsize=44, va="center")
    return fig


def go_cmd_tur1() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    U = pd.read_csv(os.path.join(GO_TMP, "aday_tekil.csv.gz"))
    Ft = pd.read_csv(os.path.join(GO_TMP, "tohum_ozellik.csv"))
    w_pay = float((Ft["periyot"] == "1W").mean())
    S = go_tur1_sec(U, w_pay)
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    seri: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    for _, r in S.iterrows():
        k = (r["pazar"], r["sembol"], r["periyot"])
        if k not in seri:
            seri[k] = go_hazirla(veri[r["pazar"]][r["sembol"]], r["periyot"])
    # denetim: seçilen pencerenin uçları serideki tarihlerle aynı mı
    for _, r in S.iterrows():
        A = seri[(r["pazar"], r["sembol"], r["periyot"])]
        if str(pd.Timestamp(A["son_gun"][int(r["e"])]).date()) != r["son"]:
            raise GOHata(f"tur1: sayfa {r['sayfa']} uç tarihi tutmuyor")
    anahtar = {}
    with PdfPages(GO_PDF) as pdf:
        fig = plt.figure(figsize=(7.5, 13.3))
        fig.text(0.5, 0.62, "GÖZ ÖĞREN · TUR 1", ha="center", fontsize=26, fontweight="bold")
        fig.text(0.5, 0.52, "✓ = çöl, ✗ = değil; işaret turuncu kutu içindir;\nbaşka bir yeri beğenirsen daire içine al",
                 ha="center", fontsize=15, linespacing=1.6)
        pdf.savefig(fig)
        plt.close(fig)
        for _, r in S.iterrows():
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            s, e = int(r["s"]), int(r["e"])
            bas = f"Sayfa {int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}"
            alt = f"bölge mumu (ortanca): boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}"
            fig = go_ciz(plt, A, s, e, r["periyot"], bas, alt, (7.5, 13.3))
            pdf.savefig(fig)
            plt.close(fig)
            anahtar[str(int(r["sayfa"]))] = {"sembol": r["sembol"], "pazar": r["pazar"], "periyot": r["periyot"],
                                             "ilk": r["ilk"], "son": r["son"], "uzunluk": int(r["L"]), "kol": r["kol"],
                                             "puan": round(float(r["puan"]), 4),
                                             "kacinma_notu": "bilgi yok (Kol A'da aranmadı)" if r["pazar"] == "ABD" else None}
    _yaz_json(GO_ANAHTAR, {"surum": GO_SURUM, "pdf": os.path.relpath(GO_PDF, GO_REPO),
                           "not": "anahtar: Cemal'in işaretleri commit edilmeden kol bilgisiyle sonuç okunmaz", "sayfa": anahtar})
    # levhalar: 4 x 20 hücre, yalnız sayfa numarası
    levha = []
    hucre = os.path.join(GO_TMP, "_hucre.png")
    W, Hh = 2000, 2500
    cw, ch = W // 4, Hh // 5
    for li in range(4):
        lv = Image.new("RGB", (W, Hh), "white")
        for j in range(20):
            r = S.iloc[li * 20 + j]
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            fig = go_ciz(plt, A, int(r["s"]), int(r["e"]), r["periyot"], f"{int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}",
                         f"boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}", (5.0, 5.0), onay=False)
            fig.savefig(hucre, dpi=100)
            plt.close(fig)
            im = Image.open(hucre).convert("RGB").resize((cw - 6, ch - 6))
            lv.paste(im, ((j % 4) * cw + 3, (j // 4) * ch + 3))
        yol = os.path.join(GO_KOK, f"goz_ogren_tur1_levha_{li + 1}.png")
        lv.save(yol)
        levha.append(os.path.relpath(yol, GO_REPO))
    sonuc = {"sayfa": int(len(S)), "kol": S["kol"].value_counts().to_dict(),
             "kol_pazar_periyot": {f"{k[0]} {k[1]} {k[2]}": int(v) for k, v in S.groupby(["kol", "pazar", "periyot"]).size().items()},
             "w_pay_tohum": round(w_pay, 3), "en_cok_ayni_hisse": int(S.groupby(["pazar", "sembol"]).size().max()),
             "puan_kol": {k: [round(float(g["puan"].min()), 3), round(float(g["puan"].max()), 3)] for k, g in S.groupby("kol")},
             "levha": levha}
    _yaz_json(os.path.join(GO_TMP, "sonuc_tur1.json"), sonuc)
    go_rapor()
    return sonuc


def go_rapor() -> None:
    R = {k: _oku_json(os.path.join(GO_TMP, f"sonuc_{k}.json")) for k in ("test", "ozellik", "egit", "aday", "tur1")}
    o, g, a, t = R["ozellik"], R["egit"], R["aday"], R["tur1"]
    L = [f"# GÖZ ÖĞREN — Kol A, TUR 1 raporu ({GO_SURUM})", "",
         "Yalnız sayılar. Ön kayıt: GOZ_OGREN_ON_KAYIT_2026-12-17.md. Etiket = Cemal'in ✓ / ✗ (goz_tohum_v1.csv); sonrası / getiri hiçbir aşamada hesaplanmadı.",
         "Kod: arastirma_cikti/goz_ogren/goz_ogren.py (test / ozellik / egit / aday / tur1). Model: sklearn HistGradientBoosting (LightGBM kurulu değil), tohum 20261217.", "",
         "## 1. Tohum", "",
         f"- Tohum satırı 415; kullanılan **{o['kullanilan']}**, kullanılamadı **{o['kullanilamadi']}**", "",
         "| kullanılamama nedeni | n |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in o["kullanilamadi_neden"].items()]
    L += ["", "| uzunluk kaynağı | n |", "|---|---|"] + [f"| {k} | {v} |" for k, v in o["uzunluk_kaynagi"].items()]
    L += ["", "| pazar | periyot | etiket | n |", "|---|---|---|---|"] + [f"| {r['pazar']} | {r['periyot']} | {r['etiket']} | {r['n']} |" for r in o["etiket_pazar_periyot"]]
    L += ["", "| kör (1 kör, 0 değil, -1 boş) | etiket | n |", "|---|---|---|"] + [f"| {r['kor']} | {r['etiket']} | {r['n']} |" for r in o["kor_etiket"]]
    L += ["", "Ayrıntı (kimlik + neden): /tmp/goz_ogren/tohum_kullanilamadi.csv (repoya girmez).", "",
          "## 2. Kesme testi", "", f"- {o['kesme']['karar']} rastgele karar (pazar, sembol, periyot, gün, uzunluk); veri karar gününde fiziksel kesildi, diziler baştan hazırlandı: **fark {o['kesme']['fark']}** (ölçüt: birebir eşitlik)", "",
          "## 3. Eğitim / doğrulama (hisseye göre gruplanmış 5 kat CV; dış kat tahminleri)", "",
          f"- n {g['n']} (✓ {g['n_olumlu']}), hisse {g['n_grup']}", "",
          "| ölçü | AUC |", "|---|---|",
          f"| bütün satırlar | {g['auc_hepsi']} |", f"| yalnız kör (kor = 1; n {g['n_kor']}) | {g['auc_kor']} |", f"| kör olmayan + boş | {g['auc_kor_degil']} |"]
    for i, p in enumerate(g["plasebo"], 1):
        L.append(f"| plasebo {i} (etiket karıştırılmış): hepsi / kör | {p['auc_hepsi']} / {p['auc_kor']} |")
    for k, v in g["taban"].items():
        L.append(f"| taban: {k} ({v['ozellik']}): hepsi / kör | {v['auc_hepsi']} / {v['auc_kor']} |")
    L += ["", "| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['pazar']} | {r['periyot']} | {r['n']} | {r['olumlu']} | {r['auc']} | {r['n_kor'] if r['n_kor'] is not None else '-'} | {r['auc_kor'] if r['auc_kor'] is not None else '-'} |" for r in g["kirilim"]]
    L += ["", "En etkili 15 özellik (permütasyon; dış katlarda AUC düşüşü ortalaması):", "", "| özellik | AUC düşüşü |", "|---|---|"]
    L += [f"| {r['ozellik']} | {r['auc_dusus']} |" for r in g["onem15"]]
    L += ["", "Aile toplamı (a boy/gövde/fitil, b Bollinger, c düşüş/yer, d yön, e uzunluk/küçük mum, f hacim, g şekil):", "",
          "| aile | toplam AUC düşüşü |", "|---|---|"] + [f"| {k} | {v} |" for k, v in g["onem_aile"].items()]
    sn = g["sentetik"]
    L += ["", f"Yapay seri (son model; {sn['n']} + {sn['n']}): düz ince şerit ortanca puan {sn['duz_serit_ortanca']}, rastgele yürüyüş {sn['rastgele_yuruyus_ortanca']}; şerit > yürüyüş çift payı {sn['duz_buyuk_pay']}; beklenti {'TUTTU' if sn['beklenti_tuttu'] else 'TUTMADI'}", "",
          "## 4. Aday üretimi", "",
          f"- Pencere uzunlukları (kullanılan tohumların, varsayılan uzunluklu olanlar hariç, 25 / 50 / 75. yüzdelik): {a['uzunluklar']}",
          f"- Puanlanan pencere {a['pencere_tum']}; tekilleştirme sonrası {a['tekil']} ({a['tekil_hisse']} hisse)", "",
          "| sayaç | n |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(a["sayac"].items())]
    L += ["", "| tekil aday | n |", "|---|---|"] + [f"| {k} | {v} |" for k, v in a["tekil_pazar_periyot"].items()]
    L += ["", "Tekil aday puan dağılımı (yüzdelik: puan): " + ", ".join(f"{k}: {v}" for k, v in a["puan_dagilim_tekil"].items()), "",
          "## 5. Tur 1", "",
          f"- {t['sayfa']} sayfa; tohumdaki haftalık payı {t['w_pay_tohum']}; aynı hisse en çok {t['en_cok_ayni_hisse']} kez",
          "", "| kol | pazar | periyot | n |", "|---|---|---|---|"]
    L += [f"| {k.split()[0]} | {k.split()[1]} | {k.split()[2]} | {v} |" for k, v in t["kol_pazar_periyot"].items()]
    L += ["", "| kol | puan aralığı |", "|---|---|"] + [f"| {k} | {v[0]} .. {v[1]} |" for k, v in t["puan_kol"].items()]
    L += ["", f"- PDF: {os.path.relpath(GO_PDF, GO_REPO)}; anahtar: {os.path.relpath(GO_ANAHTAR, GO_REPO)}; levhalar: {', '.join(t['levha'])}",
          "- ABD adaylarında kaçınma notu: bilgi yok (Kol A'da aranmadı).", "",
          "## KONTROL LİSTESİ", "",
          f"- Geleceğe bakma yok: özellik işlevi bütün dizileri önce karar anında ([:e+1]) keser; Bollinger ve haftalık mum nedensel; kesme testi {o['kesme']['karar']} kararda fark {o['kesme']['fark']}; yapay testte karar anından sonraki fiyat 3 katına çıkarıldı, özellik değişmedi; PDF ve levha grafikleri karar mumunda biter; seçimde sonrası / getiri yok.",
          "- Kontrol grubu: tur 1'de makine kolları yanında 12 rastgele pencere (aynı tekil aday havuzundan, aynı pazar / periyot payıyla) ve 8 en düşük puanlı pencere; değerlendirmede plasebo (etiket karıştırılmış 3 eğitim) ve tek özellikli iki taban model.",
          "- Tekilleştirme: aynı hissede (iki periyot birlikte) tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere; tohum hisseleri adaydan tamamen hariç; tur 1'de aynı hisse en çok 2 kez.",
          "- Gruplu CV: aynı hisse eğitim ve sınama katında birlikte bulunmaz (StratifiedGroupKFold, grup = pazar/sembol).",
          "- Defter dosyaları, CLAUDE.md, .claude/ değiştirilmedi; commit / push yok.", "",
          "## HATA", ""]
    hata_yol = os.path.join(GO_TMP, "hata.json")
    hata = _oku_json(hata_yol) if os.path.exists(hata_yol) else []
    L += [f"- {h}" for h in hata] if hata else ["- (yok)"]
    with open(GO_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    _LOG.info("rapor yazıldı: %s", GO_RAPOR)


# ============================================================ 8) ÇAKIŞMA KAPISI + GİRİŞ
def _cakisma_kapisi() -> None:
    """Colab'da exec() ile yüklenirken bellekte aynı adda başka bir nesne varsa durur (bu modülün kendi adları hariç)."""
    g = globals()
    if g.get("__name__") == "__main__":
        return
    onceki = g.get("_GO_MODUL_ISARETI")
    if onceki not in (None, GO_SURUM):
        raise GOHata(f"çakışma kapısı: bellekte başka sürüm ({onceki}); çalışma zamanını yeniden başlatın")


_cakisma_kapisi()
_GO_MODUL_ISARETI = GO_SURUM

GO_KOMUT = {"test": go_cmd_test, "ozellik": go_cmd_ozellik, "egit": go_cmd_egit, "aday": go_cmd_aday, "tur1": go_cmd_tur1,
            "rapor": go_rapor}

# ============================================================ 9) TUR 2 (Cemal'in tur 1 işaretleri eğitime girer)
GO_T2_DIR = os.path.join(GO_TMP, "tur2")
GO_T2_ISARET = os.path.join(GO_KOK, "cemal_tur1_isaret_2026-12-17.json")
GO_T2_PDF = os.path.join(GO_KOK, "GOZ_OGREN_TUR2_2026-12-17.pdf")
GO_T2_ANAHTAR = os.path.join(GO_KOK, "goz_ogren_tur2_anahtar.json")
GO_T2_RAPOR = os.path.join(GO_KOK, "GOZ_OGREN_TUR2_RAPOR.md")
GO_T2_E: Dict[str, Any] = {"tur": {"emin": 40, "kararsiz": 30, "rastgele": 10}, "ay_pazar_max": 4, "kilitli_esik": 0.20}


def go_kaynak_seti(k: Any) -> str:
    """Tohumun kaynak SETİ: ilk kaynak dosyası; kucuk_mum_ornekler.json'da '#set' adıyla birlikte."""
    if not isinstance(k, str) or not k:
        return "bilinmiyor"
    ilk = k.split(";")[0]
    dosya, _, parca = ilk.partition("#")
    ad = os.path.basename(dosya)
    if ad == "kucuk_mum_ornekler.json":
        ad += "#" + parca.split("/")[0]
    return ad


def _duz_pay(d: pd.DataFrame, bas: str, son: str) -> float:
    w = d.loc[pd.Timestamp(bas):pd.Timestamp(son)]
    if w.empty:
        return np.nan
    return float(((w["Open"] == w["High"]) & (w["High"] == w["Low"]) & (w["Low"] == w["Close"])).mean())


def _cv_oof_gen(X: np.ndarray, y: np.ndarray, grup: np.ndarray, yap) -> np.ndarray:
    from sklearn.model_selection import StratifiedGroupKFold
    oof = np.full(len(y), np.nan)
    kf = StratifiedGroupKFold(n_splits=GO_E["cv_kat"], shuffle=True, random_state=GO_E["tohum"])
    for tr, te in kf.split(X, y, grup):
        oof[te] = yap().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return oof


def go_t2_egitim_seti(veri: Dict[str, Dict[str, pd.DataFrame]]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    ad = go_ozellik_adlari()
    T = pd.read_csv(GO_TOHUM, dtype={"ilk": str, "son": str})
    Ft = pd.read_csv(os.path.join(GO_TMP, "tohum_ozellik.csv"))
    Ft = Ft.merge(T[["kimlik", "kaynak"]], on="kimlik", how="left")
    Ft["kaynak_seti"] = Ft["kaynak"].map(go_kaynak_seti)
    Ft["tur1_eski_puan"] = np.nan
    isr = _oku_json(GO_T2_ISARET)["isaret"]
    K = _oku_json(GO_ANAHTAR)["sayfa"]
    if set(isr) != set(K):
        raise GOHata(f"işaret sayfaları anahtarla aynı değil ({len(isr)} / {len(K)})")
    U1 = pd.read_csv(os.path.join(GO_TMP, "aday_tekil.csv.gz"))
    with open(os.path.join(GO_TMP, "model.pkl"), "rb") as f:
        M0 = pickle.load(f)["model"]
    satir, fark_puan = [], []
    for sy, k in K.items():
        if isr[sy] not in ("✓", "✗"):
            raise GOHata(f"tur1 sayfa {sy}: işaret okunamadı ({isr[sy]})")
        r = U1[(U1["pazar"] == k["pazar"]) & (U1["sembol"] == k["sembol"]) & (U1["periyot"] == k["periyot"]) &
               (U1["ilk"] == k["ilk"]) & (U1["son"] == k["son"])]
        if len(r) != 1:
            raise GOHata(f"tur1 sayfa {sy}: aday tablosunda {len(r)} satır")
        r = r.iloc[0]
        A = go_hazirla(veri[k["pazar"]][k["sembol"]], k["periyot"])
        f = go_ozellik(A, int(r["s"]), int(r["e"]))
        p_yeni = float(M0.predict_proba(np.array([[f[c] for c in ad]]))[0, 1])
        fark_puan.append(abs(p_yeni - float(r["puan"])))
        f.update({"kimlik": f"TUR1_s{int(sy):02d}", "pazar": k["pazar"], "sembol": k["sembol"], "periyot": k["periyot"],
                  "etiket": int(isr[sy] == "✓"), "kor": 1, "uzunluk_kaynagi": "tur1", "uzunluk_varsayilan": 0,
                  "s_tarih": k["ilk"], "e_tarih": k["son"], "kaynak": "tur1", "kaynak_seti": "tur1", "kol": k["kol"],
                  "tur1_eski_puan": float(r["puan"])})
        satir.append(f)
    F = pd.concat([Ft, pd.DataFrame(satir)], ignore_index=True)
    F["kilitli_pay"] = [_duz_pay(veri[p_][s_], a_, b_) for p_, s_, a_, b_ in zip(F["pazar"], F["sembol"], F["s_tarih"], F["e_tarih"])]
    F["kilitli"] = (F["kilitli_pay"] > GO_T2_E["kilitli_esik"]).astype(int)
    T1 = F[F["kaynak_seti"] == "tur1"]
    y1, p1 = T1["etiket"].to_numpy(int), T1["tur1_eski_puan"].to_numpy(float)
    ust = (T1["kol"] == "ust").to_numpy()
    ileri = {"n": int(len(T1)), "n_isaret": {"✓": int(y1.sum()), "✗": int(len(y1) - y1.sum())},
             "auc_80": _auc(y1, p1), "auc_ust": _auc(y1[ust], p1[ust]), "n_ust": int(ust.sum()),
             "auc_diger": _auc(y1[~ust], p1[~ust]), "n_diger": int((~ust).sum()),
             "kol_isaret": {k_: {"n": int(len(g)), "✓": int(g["etiket"].sum())} for k_, g in T1.groupby("kol")},
             "pazar_periyot_isaret": {f"{a_} {b_}": {"n": int(len(g)), "✓": int(g["etiket"].sum())} for (a_, b_), g in T1.groupby(["pazar", "periyot"])},
             "puan_yeniden_hesap_max_fark": float(max(fark_puan)),
             "kilitli_tur1": int(T1["kilitli"].sum())}
    return F, ileri


def go_t2_egit(F: pd.DataFrame) -> Dict[str, Any]:
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import StratifiedGroupKFold
    ad = go_ozellik_adlari()
    X, y = F[ad].to_numpy(float), F["etiket"].to_numpy(int)
    grup = (F["pazar"] + "/" + F["sembol"]).to_numpy()
    T = GO_E["tohum"]
    kor = F["kor"].fillna(-1).astype(int).to_numpy() == 1
    oof = _cv_oof(X, y, grup, T)
    F = F.copy()
    F["oof"] = oof
    R: Dict[str, Any] = {"n": int(len(y)), "n_olumlu": int(y.sum()), "n_grup": int(len(set(grup))), "n_kor": int(kor.sum()),
                         "auc_hepsi": _auc(y, oof), "auc_kor": _auc(y[kor], oof[kor]), "auc_kor_degil": _auc(y[~kor], oof[~kor]),
                         "auc_tur1_satirlari_cv": _auc(y[F["kaynak_seti"].to_numpy() == "tur1"], oof[F["kaynak_seti"].to_numpy() == "tur1"])}
    kir = []
    for (p_, per), g in F.groupby(["pazar", "periyot"]):
        gk = g[g["kor"].fillna(-1).astype(int) == 1]
        kir.append({"pazar": p_, "periyot": per, "n": len(g), "olumlu": int(g["etiket"].sum()),
                    "auc": _auc(g["etiket"].to_numpy(), g["oof"].to_numpy()), "n_kor": len(gk),
                    "auc_kor": _auc(gk["etiket"].to_numpy(), gk["oof"].to_numpy()) if len(gk) else None})
    R["kirilim"] = kir
    rng = np.random.default_rng(T)
    R["plasebo"] = []
    for i in range(GO_E["plasebo_n"]):
        yk = rng.permutation(y)
        o = _cv_oof(X, yk, grup, T + i + 1)
        R["plasebo"].append({"auc_hepsi": _auc(yk, o), "auc_kor": _auc(yk[kor], o[kor])})
    tb = {}
    for nm, c in (("yalniz_uzunluk", "e_uzunluk"), ("yalniz_mum_boyu", "a_boy_med")):
        o = _cv_oof(F[[c]].to_numpy(float), y, grup, T)
        tb[nm] = {"ozellik": c, "auc_hepsi": _auc(y, o), "auc_kor": _auc(y[kor], o[kor])}
    kod = pd.Categorical(F["kaynak_seti"]).codes.reshape(-1, 1).astype(float)
    o = _cv_oof_gen(kod, y, grup, lambda: HistGradientBoostingClassifier(random_state=T, categorical_features=[0], max_iter=100))
    tb["yalniz_kaynak"] = {"ozellik": "kaynak_seti", "auc_hepsi": _auc(y, o), "auc_kor": _auc(y[kor], o[kor])}
    R["taban"] = tb
    ki, top_n, top_a = [], 0, 0.0
    for k_, g in F.groupby("kaynak_seti"):
        a_ = _auc(g["etiket"].to_numpy(), g["oof"].to_numpy())
        ki.append({"kaynak_seti": k_, "n": int(len(g)), "olumlu": int(g["etiket"].sum()), "auc": a_})
        if a_ is not None:
            top_n += len(g)
            top_a += a_ * len(g)
    R["kaynak_ici"] = {"agirlikli_auc": round(top_a / top_n, 3) if top_n else None, "n_kapsanan": int(top_n), "set": ki}
    kf = StratifiedGroupKFold(n_splits=GO_E["cv_kat"], shuffle=True, random_state=T)
    imp = np.zeros(len(ad))
    for tr, te in kf.split(X, y, grup):
        m = _model(T).fit(X[tr], y[tr])
        imp += permutation_importance(m, X[te], y[te], scoring="roc_auc", n_repeats=GO_E["perm_tekrar"], random_state=T).importances_mean / GO_E["cv_kat"]
    R["onem15"] = [{"ozellik": ad[i], "auc_dusus": round(float(imp[i]), 4)} for i in np.argsort(-imp)[:15]]
    aile: Dict[str, float] = {}
    for i, c in enumerate(ad):
        aile[c.split("_")[0]] = aile.get(c.split("_")[0], 0.0) + float(imp[i])
    R["onem_aile"] = {k_: round(v, 4) for k_, v in sorted(aile.items())}
    M = _model(T).fit(X, y)
    with open(os.path.join(GO_T2_DIR, "model.pkl"), "wb") as f:
        pickle.dump({"model": M, "ozellik": ad, "surum": GO_SURUM + " tur2"}, f)
    R["sentetik"] = go_sentetik_puan(M, ad)
    F[["kimlik", "pazar", "sembol", "periyot", "etiket", "kor", "kaynak_seti", "kilitli", "oof"]].to_csv(
        os.path.join(GO_T2_DIR, "egitim_oof.csv"), index=False)
    return R


def go_t2_uzunluk(F: pd.DataFrame) -> Tuple[Dict[str, List[int]], Dict[str, Any]]:
    G = F[F["uzunluk_varsayilan"] == 0]
    out, bilgi = {}, {}
    for per in ("1D", "1W"):
        u = G.loc[G["periyot"] == per, "e_uzunluk"].to_numpy(float)
        q = {k: int(round(np.percentile(u, k))) for k in (25, 50, 75, 90)}
        sec = [q[50], q[75], q[90]] if (per == "1W" and q[25] == q[50]) else [q[25], q[50], q[75]]
        out[per] = sorted(set(sec))
        bilgi[per] = {"yuzdelik": q, "secilen": out[per], "n": int(len(u))}
    return out, bilgi


def go_t2_sec(U: pd.DataFrame, w_pay: float) -> pd.DataFrame:
    rng = np.random.default_rng(GO_E["tohum"] + 2)
    kullan: Dict[Tuple[str, str], int] = {}
    hucre: Dict[Tuple[str, str], int] = {}
    secili: List[int] = []
    U = U.copy()
    U["kararsizlik"] = U["ham"].abs()
    U["ay"] = U["son"].str.slice(0, 7)

    def al(kol: str, n_kol: int, sirala, hucre_max: Optional[int] = None) -> None:
        for (pz, per), n in _paylar(n_kol, w_pay).items():
            havuz = sirala(U[(U["pazar"] == pz) & (U["periyot"] == per) & (~U.index.isin(secili))])
            k = 0
            for i, r in havuz.iterrows():
                if k >= n:
                    break
                if kullan.get((pz, r["sembol"]), 0) >= GO_E["ayni_hisse_max"]:
                    continue
                if hucre_max is not None and hucre.get((pz, r["ay"]), 0) >= hucre_max:
                    continue
                kullan[(pz, r["sembol"])] = kullan.get((pz, r["sembol"]), 0) + 1
                if hucre_max is not None:
                    hucre[(pz, r["ay"])] = hucre.get((pz, r["ay"]), 0) + 1
                secili.append(i)
                U.loc[i, "kol"] = kol
                k += 1
            if k < n:
                raise GOHata(f"tur2: {kol} {pz} {per} için yeterli aday yok ({k}/{n})")

    E = GO_T2_E["tur"]
    al("emin", E["emin"], lambda h: h.sort_values("ham", ascending=False, kind="mergesort"), GO_T2_E["ay_pazar_max"])
    al("kararsiz", E["kararsiz"], lambda h: h.sort_values("kararsizlik", ascending=True, kind="mergesort"))
    al("rastgele", E["rastgele"], lambda h: h.iloc[rng.permutation(len(h))])
    S = U.loc[secili].copy()
    S = S.iloc[np.random.default_rng(GO_E["tohum"] + 3).permutation(len(S))].reset_index(drop=True)
    S["sayfa"] = np.arange(1, len(S) + 1)
    return S


def go_t2_cizimler(S: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    seri = {}
    for _, r in S.iterrows():
        k = (r["pazar"], r["sembol"], r["periyot"])
        if k not in seri:
            seri[k] = go_hazirla(veri[r["pazar"]][r["sembol"]], r["periyot"])
        if str(pd.Timestamp(seri[k]["son_gun"][int(r["e"])]).date()) != r["son"]:
            raise GOHata(f"tur2: sayfa {r['sayfa']} uç tarihi tutmuyor")
    with PdfPages(GO_T2_PDF) as pdf:
        fig = plt.figure(figsize=(7.5, 13.3))
        fig.text(0.5, 0.62, "GÖZ ÖĞREN · TUR 2", ha="center", fontsize=26, fontweight="bold")
        fig.text(0.5, 0.52, "✓ = çöl, ✗ = değil; işaret turuncu kutu içindir;\nbaşka bir yeri beğenirsen daire içine al",
                 ha="center", fontsize=15, linespacing=1.6)
        pdf.savefig(fig)
        plt.close(fig)
        for _, r in S.iterrows():
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            fig = go_ciz(plt, A, int(r["s"]), int(r["e"]), r["periyot"], f"Sayfa {int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}",
                         f"bölge mumu (ortanca): boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}", (7.5, 13.3))
            pdf.savefig(fig)
            plt.close(fig)
    levha = []
    hucre = os.path.join(GO_T2_DIR, "_hucre.png")
    W, Hh = 2000, 2500
    cw, ch = W // 4, Hh // 5
    for li in range(4):
        lv = Image.new("RGB", (W, Hh), "white")
        for j in range(20):
            r = S.iloc[li * 20 + j]
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            fig = go_ciz(plt, A, int(r["s"]), int(r["e"]), r["periyot"], f"{int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}",
                         f"boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}", (5.0, 5.0), onay=False)
            fig.savefig(hucre, dpi=100)
            plt.close(fig)
            lv.paste(Image.open(hucre).convert("RGB").resize((cw - 6, ch - 6)), ((j % 4) * cw + 3, (j // 4) * ch + 3))
        yol = os.path.join(GO_KOK, f"goz_ogren_tur2_levha_{li + 1}.png")
        lv.save(yol)
        levha.append(os.path.relpath(yol, GO_REPO))
    return levha


def go_cmd_tur2() -> Dict[str, Any]:
    t0 = time.time()
    os.makedirs(GO_T2_DIR, exist_ok=True)
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    R: Dict[str, Any] = {}
    R["test"] = go_cmd_test()
    F, R["ileri"] = go_t2_egitim_seti(veri)
    if R["ileri"]["puan_yeniden_hesap_max_fark"] > 1e-9:
        raise GOHata(f"tur1 puanı yeniden hesapta tutmuyor ({R['ileri']['puan_yeniden_hesap_max_fark']})")
    F.to_csv(os.path.join(GO_T2_DIR, "egitim_ozellik.csv"), index=False)
    R["egitim_kilitli"] = {f"etiket {k}": int(v) for k, v in F.groupby("etiket")["kilitli"].sum().items()}
    R["kesme"] = go_kesme_testi(veri)
    if R["kesme"]["fark"] != 0:
        raise GOHata("kesme testi farkı var")
    R["egit"] = go_t2_egit(F)
    _yaz_json(os.path.join(GO_T2_DIR, "sonuc_egit.json"), R)
    UZ, R["uzunluk"] = go_t2_uzunluk(F)
    hisse = set(zip(F["pazar"], F["sembol"]))
    bolge: Dict[Tuple[str, str], List[Tuple[pd.Timestamp, pd.Timestamp]]] = {}
    for _, r in F[F["kaynak_seti"] == "tur1"].iterrows():
        bolge.setdefault((r["pazar"], r["sembol"]), []).append((pd.Timestamp(r["s_tarih"]), pd.Timestamp(r["e_tarih"])))
    del veri
    R["aday"] = go_cmd_aday({"model": os.path.join(GO_T2_DIR, "model.pkl"), "dir": GO_T2_DIR, "hisse_haric": hisse,
                             "bolge_haric": bolge, "uzunluk": UZ, "kilitli_esik": GO_T2_E["kilitli_esik"]})
    U = pd.read_csv(os.path.join(GO_T2_DIR, "aday_tekil.csv.gz"))
    if set(zip(U["pazar"], U["sembol"])) & hisse:
        raise GOHata("tur2: aday havuzunda eğitim hissesi var")
    w_pay = float((F["periyot"] == "1W").mean())
    S = go_t2_sec(U, w_pay)
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    levha = go_t2_cizimler(S, veri)
    _yaz_json(GO_T2_ANAHTAR, {"surum": GO_SURUM + " tur2", "pdf": os.path.relpath(GO_T2_PDF, GO_REPO),
                              "not": "anahtar: Cemal'in işaretleri commit edilmeden kol bilgisiyle sonuç okunmaz",
                              "sayfa": {str(int(r["sayfa"])): {"sembol": r["sembol"], "pazar": r["pazar"], "periyot": r["periyot"],
                                                               "ilk": r["ilk"], "son": r["son"], "uzunluk": int(r["L"]), "kol": r["kol"],
                                                               "puan": round(float(r["puan"]), 6), "ham": round(float(r["ham"]), 4),
                                                               "kacinma_notu": "bilgi yok (Kol A'da aranmadı)" if r["pazar"] == "ABD" else None}
                                        for _, r in S.iterrows()}})
    S["ay"] = S["son"].str.slice(0, 7)
    R["tur2"] = {"sayfa": int(len(S)), "w_pay_egitim": round(w_pay, 3),
                 "kol_pazar_periyot": {f"{a} {b} {c}": int(v) for (a, b, c), v in S.groupby(["kol", "pazar", "periyot"]).size().items()},
                 "en_cok_ayni_hisse": int(S.groupby(["pazar", "sembol"]).size().max()),
                 "emin_en_cok_ay_pazar": int(S[S["kol"] == "emin"].groupby(["pazar", "ay"]).size().max()),
                 "emin_ay_pazar_hucre": int(S[S["kol"] == "emin"].groupby(["pazar", "ay"]).ngroups),
                 "puan_kol": {k: [round(float(g["puan"].min()), 4), round(float(g["puan"].max()), 4)] for k, g in S.groupby("kol")},
                 "ham_kol": {k: [round(float(g["ham"].min()), 3), round(float(g["ham"].max()), 3)] for k, g in S.groupby("kol")},
                 "levha": levha}
    R["sure_sn"] = round(time.time() - t0, 1)
    _yaz_json(os.path.join(GO_T2_DIR, "sonuc_tur2.json"), R)
    go_t2_rapor()
    return {"ileri": R["ileri"], "auc": R["egit"]["auc_hepsi"]}


def go_t2_rapor() -> None:
    R = _oku_json(os.path.join(GO_T2_DIR, "sonuc_tur2.json"))
    i, g, a, t, k = R["ileri"], R["egit"], R["aday"], R["tur2"], R["kesme"]
    L = [f"# GÖZ ÖĞREN — Kol A, TUR 2 raporu ({GO_SURUM} tur2)", "",
         "Yalnız sayılar. Etiket = Cemal'in ✓ / ✗ (tohum + tur 1, 80 kör sayfa); sonrası / getiri hiçbir aşamada hesaplanmadı.",
         "Kod: arastirma_cikti/goz_ogren/goz_ogren.py tur2. Ara dosyalar /tmp/goz_ogren/tur2 (repoya girmez).", "",
         "## 1. Tur 1 işaretleri ve İLERİYE DÖNÜK TUTMA (tur 1'den önceki model; yeniden eğitim yok)", "",
         f"- Cemal tur 1: ✓ {i['n_isaret']['✓']}, ✗ {i['n_isaret']['✗']} (80 kör sayfa)", "",
         "| kol | n | ✓ |", "|---|---|---|"] + [f"| {k_} | {v['n']} | {v['✓']} |" for k_, v in i["kol_isaret"].items()]
    L += ["", "| pazar periyot | n | ✓ |", "|---|---|---|"] + [f"| {k_} | {v['n']} | {v['✓']} |" for k_, v in i["pazar_periyot_isaret"].items()]
    L += ["", "| eski model puanı ile Cemal'in işareti | n | AUC |", "|---|---|---|",
          f"| bütün 80 sayfa | {i['n']} | **{i['auc_80']}** |", f"| yalnız 'ust' kolu içinde | {i['n_ust']} | **{i['auc_ust']}** |",
          f"| yalnız rastgele + kararsız + alt | {i['n_diger']} | **{i['auc_diger']}** |", "",
          f"- Denetim: 80 sayfanın özellikleri ham fiyattan yeniden hesaplandı, eski model puanı en çok {i['puan_yeniden_hesap_max_fark']:.2e} farkla tuttu.",
          f"- Tur 1 sayfalarından kilitli / tek fiyatlı mum payı > %20 olan: {i['kilitli_tur1']}", "",
          "## 2. Kesme testi", "", f"- {k['karar']} karar; fark **{k['fark']}**", "",
          "## 3. Yeniden eğitim (tohum + tur 1; hisseye göre gruplanmış 5 kat CV)", "",
          f"- n {g['n']} (✓ {g['n_olumlu']}), hisse {g['n_grup']}, kör {g['n_kor']}; eğitim satırlarında kilitli işaretli (atılmadı): {R['egitim_kilitli']}", "",
          "| ölçü | AUC |", "|---|---|", f"| bütün satırlar | {g['auc_hepsi']} |", f"| yalnız kör | {g['auc_kor']} |",
          f"| kör olmayan + boş | {g['auc_kor_degil']} |", f"| yalnız tur 1 satırları (CV içinde) | {g['auc_tur1_satirlari_cv']} |"]
    L += [f"| plasebo {j} (hepsi / kör) | {p['auc_hepsi']} / {p['auc_kor']} |" for j, p in enumerate(g["plasebo"], 1)]
    L += [f"| taban: {k_} (hepsi / kör) | {v['auc_hepsi']} / {v['auc_kor']} |" for k_, v in g["taban"].items()]
    L += [f"| kaynak içi AUC (örnek ağırlıklı; iki sınıflı setler, n {g['kaynak_ici']['n_kapsanan']}) | {g['kaynak_ici']['agirlikli_auc']} |", "",
          "| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['pazar']} | {r['periyot']} | {r['n']} | {r['olumlu']} | {r['auc']} | {r['n_kor']} | {r['auc_kor']} |" for r in g["kirilim"]]
    L += ["", "| kaynak seti | n | ✓ | AUC (set içi) |", "|---|---|---|---|"]
    L += [f"| {r['kaynak_seti']} | {r['n']} | {r['olumlu']} | {r['auc'] if r['auc'] is not None else '-'} |" for r in g["kaynak_ici"]["set"]]
    L += ["", "| en etkili 15 özellik | AUC düşüşü |", "|---|---|"] + [f"| {r['ozellik']} | {r['auc_dusus']} |" for r in g["onem15"]]
    L += ["", "| aile | toplam |", "|---|---|"] + [f"| {k_} | {v} |" for k_, v in g["onem_aile"].items()]
    sn = g["sentetik"]
    L += ["", f"Yapay seri: düz şerit {sn['duz_serit_ortanca']}, rastgele yürüyüş {sn['rastgele_yuruyus_ortanca']}; beklenti {'TUTTU' if sn['beklenti_tuttu'] else 'TUTMADI'}", "",
          "## 4. Aday üretimi", "",
          "| periyot | 25 / 50 / 75 / 90. yüzdelik | seçilen uzunluk | n |", "|---|---|---|---|"]
    L += [f"| {p_} | {v['yuzdelik']} | {v['secilen']} | {v['n']} |" for p_, v in R["uzunluk"].items()]
    L += ["", f"- Puanlanan pencere {a['pencere_tum']}; tekil {a['tekil']} ({a['tekil_hisse']} hisse)", "", "| sayaç | n |", "|---|---|"]
    L += [f"| {k_} | {v} |" for k_, v in sorted(a["sayac"].items())]
    kil = sum(v for k_, v in a["sayac"].items() if "kilitli" in k_)
    L += ["", f"- Kilitli / tek fiyatlı mum süzgeciyle elenen pencere: **{kil}**", "", "| tekil | n |", "|---|---|"]
    L += [f"| {k_} | {v} |" for k_, v in a["tekil_pazar_periyot"].items()]
    L += ["", "Puan dağılımı: " + ", ".join(f"{k_}: {v}" for k_, v in a["puan_dagilim_tekil"].items()), "",
          "## 5. Tur 2", "", f"- {t['sayfa']} sayfa; eğitim setindeki haftalık payı {t['w_pay_egitim']}; aynı hisse en çok {t['en_cok_ayni_hisse']}; 'emin' kolu {t['emin_ay_pazar_hucre']} ay-pazar hücresine dağıldı, hücre başına en çok {t['emin_en_cok_ay_pazar']}", "",
          "| kol | pazar | periyot | n |", "|---|---|---|---|"]
    L += [f"| {k_.split()[0]} | {k_.split()[1]} | {k_.split()[2]} | {v} |" for k_, v in t["kol_pazar_periyot"].items()]
    L += ["", "| kol | puan aralığı | karar değeri (ham) aralığı |", "|---|---|---|"]
    L += [f"| {k_} | {v[0]} .. {v[1]} | {t['ham_kol'][k_][0]} .. {t['ham_kol'][k_][1]} |" for k_, v in t["puan_kol"].items()]
    L += ["", f"- PDF {os.path.relpath(GO_T2_PDF, GO_REPO)}; anahtar {os.path.relpath(GO_T2_ANAHTAR, GO_REPO)}; levhalar {', '.join(t['levha'])}",
          "- Kararsız kol: model karar değerinin (ham log-odds) mutlak değeri en küçük olanlar (sürekli; yuvarlama yok).", "",
          "## KONTROL LİSTESİ", "",
          f"- Geleceğe bakma yok: özellik işlevi değişmedi (diziler [:e+1] ile kesilir); kesme testi {k['karar']} kararda fark {k['fark']}; kilitli mum payı yalnız bölge mumlarından (karar gününe kadar); grafikler karar mumunda biter; seçimde sonrası / getiri yok.",
          "- Kontrol grubu: tur 2'de 10 rastgele pencere (aynı tekil havuz, aynı pazar / periyot payı); plasebo 3; üç taban model (uzunluk, mum boyu, kaynak seti); kaynak içi AUC.",
          "- Tekilleştirme: aynı hissede tarih aralığı örtüşen pencerelerden en yüksek puanlı tek pencere; tohum + tur 1 hisseleri adaydan tamamen hariç (havuzda eğitim hissesi yok: denetlendi); aynı hisse en çok 2; 'emin' kolunda ay-pazar hücresi en çok 4.",
          "- Gruplu CV (grup = pazar/sembol); ileriye dönük AUC, tur 1 işaretleri gelmeden eğitilmiş modelin kayıtlı puanıyla.",
          f"- tur1 komutu yeniden koşuldu: anahtar {R.get('tur1_ayni', 'denetim bekliyor')}.",
          "- Defter dosyaları, CLAUDE.md, .claude/ değiştirilmedi; commit / push yok.", "", "## HATA", ""]
    hy = os.path.join(GO_T2_DIR, "hata.json")
    h = _oku_json(hy) if os.path.exists(hy) else []
    L += [f"- {x}" for x in h] if h else ["- (yok)"]
    with open(GO_T2_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    _LOG.info("tur2 raporu yazıldı: %s", GO_T2_RAPOR)


GO_KOMUT.update({"tur2": go_cmd_tur2, "tur2_rapor": go_t2_rapor})

# ============================================================ 10) SINAV (ön kayıt §4 / §5; görülmemiş hisseler)
GO_S_DIR = os.path.join(GO_TMP, "sinav")
GO_S_ISARET = os.path.join(GO_KOK, "cemal_tur2_isaret_2026-12-17.json")
GO_S_PDF = os.path.join(GO_KOK, "GOZ_OGREN_SINAV_2026-12-17.pdf")
GO_S_ANAHTAR = os.path.join(GO_KOK, "goz_ogren_sinav_anahtar.json")
GO_S_RAPOR = os.path.join(GO_KOK, "GOZ_OGREN_SINAV_RAPOR.md")
GO_S_BELIRSIZ = os.path.join(GO_KOK, "goz_tohum_belirsiz_v1.csv")
GO_S_E: Dict[str, Any] = {"kol": {"evet": 24, "hayir": 8, "rastgele": 8}, "evet_haftalik_min": 4, "ayni_hisse_max": 1,
                          "ay_pazar_max": 4, "kilitli_esik": 0.20, "beklenen_ileri": {"auc_80": 0.916, "auc_emin": 0.834}}


def go_s_egitim_seti(veri: Dict[str, Dict[str, pd.DataFrame]]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Tur 2 eğitim kümesi (333) + tur 2 işaretleri (80). 'dinlenme_2' sayfaları ✓ etiketiyle, tur = 'dinlenme'.
    Ayrıca tur 2 modelinin ileriye dönük sıralama payı (tur 2 işaretleri gelmeden eğitilmiş, kayıtlı puanla)."""
    ad = go_ozellik_adlari()
    F0 = pd.read_csv(os.path.join(GO_T2_DIR, "egitim_ozellik.csv"))
    if len(F0) != 333:
        raise GOHata(f"tur 2 eğitim kümesi 333 satır değil ({len(F0)})")
    F0["tur"] = np.where(F0["kaynak_seti"] == "tur1", "tur1", "tohum")
    J = _oku_json(GO_S_ISARET)
    isr, din = J["isaret"], J.get("dinlenme_2", {})
    K = _oku_json(GO_T2_ANAHTAR)["sayfa"]
    if set(isr) != set(K):
        raise GOHata(f"tur 2 işaret sayfaları anahtarla aynı değil ({len(isr)} / {len(K)})")
    U2 = pd.read_csv(os.path.join(GO_T2_DIR, "aday_tekil.csv.gz"))
    with open(os.path.join(GO_T2_DIR, "model.pkl"), "rb") as f:
        M2 = pickle.load(f)["model"]
    satir, fark, din_degisen = [], [], []
    for sy, k in K.items():
        if isr[sy] not in ("✓", "✗"):
            raise GOHata(f"tur2 sayfa {sy}: işaret okunamadı ({isr[sy]})")
        r = U2[(U2["pazar"] == k["pazar"]) & (U2["sembol"] == k["sembol"]) & (U2["periyot"] == k["periyot"]) &
               (U2["ilk"] == k["ilk"]) & (U2["son"] == k["son"])]
        if len(r) != 1:
            raise GOHata(f"tur2 sayfa {sy}: aday tablosunda {len(r)} satır")
        r = r.iloc[0]
        A = go_hazirla(veri[k["pazar"]][k["sembol"]], k["periyot"])
        f = go_ozellik(A, int(r["s"]), int(r["e"]))
        fark.append(abs(float(M2.predict_proba(np.array([[f[c] for c in ad]]))[0, 1]) - float(r["puan"])))
        et = int(isr[sy] == "✓")
        tur = "tur2"
        if sy in din:
            tur = "dinlenme"
            if et != 1:
                din_degisen.append(sy)
            et = 1
        f.update({"kimlik": f"TUR2_s{int(sy):02d}", "pazar": k["pazar"], "sembol": k["sembol"], "periyot": k["periyot"],
                  "etiket": et, "kor": 1, "uzunluk_kaynagi": "tur2", "uzunluk_varsayilan": 0, "s_tarih": k["ilk"],
                  "e_tarih": k["son"], "kaynak": "tur2", "kaynak_seti": "tur2", "kol": k["kol"], "tur": tur,
                  "tur2_eski_puan": float(r["puan"]), "kilitli_pay": _duz_pay(veri[k["pazar"]][k["sembol"]], k["ilk"], k["son"])})
        satir.append(f)
    T2 = pd.DataFrame(satir)
    T2["kilitli"] = (T2["kilitli_pay"] > GO_S_E["kilitli_esik"]).astype(int)
    F = pd.concat([F0, T2], ignore_index=True).copy()
    y2, p2 = T2["etiket"].to_numpy(int), T2["tur2_eski_puan"].to_numpy(float)
    yi = np.array([int(isr[s_] == "✓") for s_ in K])   # Cemal'in ham işareti (dinlenme zorlaması olmadan)
    em = (T2["kol"] == "emin").to_numpy()
    ileri = {"n": int(len(T2)), "n_isaret": {"✓": int(yi.sum()), "✗": int(len(yi) - yi.sum())},
             "dinlenme": sorted(din, key=int), "dinlenme_etiket_degisen": din_degisen,
             "auc_80": _auc(yi, p2), "auc_emin": _auc(yi[em], p2[em]), "n_emin": int(em.sum()),
             "auc_diger": _auc(yi[~em], p2[~em]), "n_diger": int((~em).sum()),
             "kol_isaret": {k_: {"n": int(len(g)), "✓": int(yi[g.index].sum())} for k_, g in T2.groupby("kol")},
             "pazar_periyot_isaret": {f"{a_} {b_}": {"n": int(len(g)), "✓": int(yi[g.index].sum())} for (a_, b_), g in T2.groupby(["pazar", "periyot"])},
             "puan_yeniden_hesap_max_fark": float(max(fark)), "kilitli_tur2": int(T2["kilitli"].sum()),
             "beklenen": GO_S_E["beklenen_ileri"]}
    ileri["ana_model_ile_tuttu"] = bool(ileri["auc_80"] == GO_S_E["beklenen_ileri"]["auc_80"] and
                                        ileri["auc_emin"] == GO_S_E["beklenen_ileri"]["auc_emin"])
    return F, ileri


def go_s_egit(F: pd.DataFrame) -> Dict[str, Any]:
    """Aynı model, aynı ayarlar, tohum 20261217. Model + 3 plasebo modeli (etiket karıştırılmış, tam veri) GO_S_DIR'e."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.inspection import permutation_importance
    from sklearn.model_selection import StratifiedGroupKFold
    ad = go_ozellik_adlari()
    X, y = F[ad].to_numpy(float), F["etiket"].to_numpy(int)
    grup = (F["pazar"] + "/" + F["sembol"]).to_numpy()
    T = GO_E["tohum"]
    kor = F["kor"].fillna(-1).astype(int).to_numpy() == 1
    oof = _cv_oof(X, y, grup, T)
    F = F.copy()
    F["oof"] = oof
    tur = F["tur"].to_numpy()
    R: Dict[str, Any] = {"n": int(len(y)), "n_olumlu": int(y.sum()), "n_grup": int(len(set(grup))), "n_kor": int(kor.sum()),
                         "auc_hepsi": _auc(y, oof), "auc_kor": _auc(y[kor], oof[kor]), "auc_kor_degil": _auc(y[~kor], oof[~kor]),
                         "tur": {t_: {"n": int((tur == t_).sum()), "✓": int(y[tur == t_].sum()),
                                      "auc_cv": _auc(y[tur == t_], oof[tur == t_])} for t_ in ("tohum", "tur1", "tur2", "dinlenme")},
                         "auc_tur2_dinlenme_cv": _auc(y[np.isin(tur, ["tur2", "dinlenme"])], oof[np.isin(tur, ["tur2", "dinlenme"])])}
    kir = []
    for (p_, per), g in F.groupby(["pazar", "periyot"]):
        gk = g[g["kor"].fillna(-1).astype(int) == 1]
        kir.append({"pazar": p_, "periyot": per, "n": len(g), "olumlu": int(g["etiket"].sum()),
                    "auc": _auc(g["etiket"].to_numpy(), g["oof"].to_numpy()), "n_kor": len(gk),
                    "auc_kor": _auc(gk["etiket"].to_numpy(), gk["oof"].to_numpy()) if len(gk) else None})
    R["kirilim"] = kir
    rng = np.random.default_rng(T)
    R["plasebo"] = []
    for i in range(GO_E["plasebo_n"]):
        yk = rng.permutation(y)
        o = _cv_oof(X, yk, grup, T + i + 1)
        Mp = _model(T + i + 1).fit(X, yk)
        with open(os.path.join(GO_S_DIR, f"model_pl{i + 1}.pkl"), "wb") as f:
            pickle.dump({"model": Mp, "ozellik": ad, "surum": GO_SURUM + f" sinav plasebo {i + 1}"}, f)
        R["plasebo"].append({"auc_hepsi": _auc(yk, o), "auc_kor": _auc(yk[kor], o[kor]), "n_olumlu": int(yk.sum())})
    tb = {}
    for nm, c in (("yalniz_uzunluk", "e_uzunluk"), ("yalniz_mum_boyu", "a_boy_med")):
        o = _cv_oof(F[[c]].to_numpy(float), y, grup, T)
        tb[nm] = {"ozellik": c, "auc_hepsi": _auc(y, o), "auc_kor": _auc(y[kor], o[kor])}
    kod = pd.Categorical(F["kaynak_seti"]).codes.reshape(-1, 1).astype(float)
    o = _cv_oof_gen(kod, y, grup, lambda: HistGradientBoostingClassifier(random_state=T, categorical_features=[0], max_iter=100))
    tb["yalniz_kaynak"] = {"ozellik": "kaynak_seti", "auc_hepsi": _auc(y, o), "auc_kor": _auc(y[kor], o[kor])}
    R["taban"] = tb
    ki, top_n, top_a = [], 0, 0.0
    for k_, g in F.groupby("kaynak_seti"):
        a_ = _auc(g["etiket"].to_numpy(), g["oof"].to_numpy())
        ki.append({"kaynak_seti": k_, "n": int(len(g)), "olumlu": int(g["etiket"].sum()), "auc": a_})
        if a_ is not None:
            top_n += len(g)
            top_a += a_ * len(g)
    R["kaynak_ici"] = {"agirlikli_auc": round(top_a / top_n, 3) if top_n else None, "n_kapsanan": int(top_n), "set": ki}
    kf = StratifiedGroupKFold(n_splits=GO_E["cv_kat"], shuffle=True, random_state=T)
    imp = np.zeros(len(ad))
    for tr, te in kf.split(X, y, grup):
        m = _model(T).fit(X[tr], y[tr])
        imp += permutation_importance(m, X[te], y[te], scoring="roc_auc", n_repeats=GO_E["perm_tekrar"], random_state=T).importances_mean / GO_E["cv_kat"]
    R["onem15"] = [{"ozellik": ad[i], "auc_dusus": round(float(imp[i]), 4)} for i in np.argsort(-imp)[:15]]
    aile: Dict[str, float] = {}
    for i, c in enumerate(ad):
        aile[c.split("_")[0]] = aile.get(c.split("_")[0], 0.0) + float(imp[i])
    R["onem_aile"] = {k_: round(v, 4) for k_, v in sorted(aile.items())}
    M = _model(T).fit(X, y)
    with open(os.path.join(GO_S_DIR, "model.pkl"), "wb") as f:
        pickle.dump({"model": M, "ozellik": ad, "surum": GO_SURUM + " sinav"}, f)
    R["sentetik"] = go_sentetik_puan(M, ad)
    F[["kimlik", "pazar", "sembol", "periyot", "etiket", "kor", "kaynak_seti", "tur", "kilitli", "oof"]].to_csv(
        os.path.join(GO_S_DIR, "egitim_oof.csv"), index=False)
    return R


def go_s_haric(F: pd.DataFrame, veri_sembol: Dict[str, set]) -> Tuple[set, Dict[str, Any]]:
    """Eğitim kümesi, iki tohum dosyası, tur 1 ve tur 2 anahtarlarında ADI GEÇEN her sembol, İKİ pazarda da hariç (ada göre)."""
    adlar: Dict[str, set] = {}
    adlar["egitim"] = set(F["sembol"].astype(str))
    adlar["tohum_v1"] = set(pd.read_csv(GO_TOHUM, dtype=str)["sembol"].astype(str))
    adlar["tohum_belirsiz"] = set(pd.read_csv(GO_S_BELIRSIZ, dtype=str)["sembol"].astype(str))
    adlar["tur1_anahtar"] = {v["sembol"] for v in _oku_json(GO_ANAHTAR)["sayfa"].values()}
    adlar["tur2_anahtar"] = {v["sembol"] for v in _oku_json(GO_T2_ANAHTAR)["sayfa"].values()}
    hepsi = set().union(*adlar.values())
    haric = {(p_, s_) for p_ in GO_PAZAR_DOSYA for s_ in hepsi}
    bilgi = {"ad_sayisi": {k_: len(v) for k_, v in adlar.items()}, "ad_toplam": len(hepsi), "pazar": {}}
    for p_, ss in veri_sembol.items():
        cik = ss & hepsi
        bilgi["pazar"][p_] = {"veri_sembol": len(ss), "haric": len(cik), "kalan": len(ss - hepsi)}
    return haric, bilgi


def _s_tekil(K: pd.DataFrame, kolon: str) -> pd.DataFrame:
    """go_cmd_aday tekilleştirmesinin aynısı, verilen puan kolonuyla (plasebo için)."""
    K = K.sort_values(kolon, ascending=False, kind="mergesort").reset_index(drop=True)
    tut = np.zeros(len(K), bool)
    kabul: Dict[Tuple[str, str], List[Tuple[Any, Any]]] = {}
    ilk = pd.to_datetime(K["ilk"]).to_numpy()
    sn = pd.to_datetime(K["son"]).to_numpy()
    for i, (pz, sy) in enumerate(zip(K["pazar"].to_numpy(), K["sembol"].to_numpy())):
        lst = kabul.setdefault((pz, sy), [])
        if all(sn[i] < x0 or ilk[i] > x1 for x0, x1 in lst):
            lst.append((ilk[i], sn[i]))
            tut[i] = True
    return K[tut].reset_index(drop=True)


def _s_paylar(n_kol: int, w_pay: float, w_min_toplam: int) -> Dict[Tuple[str, str], int]:
    out = _paylar(n_kol, w_pay)
    if w_min_toplam:
        for pz in ("ABD", "BIST"):
            n = out[(pz, "1W")] + out[(pz, "1D")]
            w = max(out[(pz, "1W")], int(np.ceil(w_min_toplam / 2)))
            out[(pz, "1W")], out[(pz, "1D")] = w, n - w
    return out


def go_s_sec(U: pd.DataFrame, w_pay: float, kolon: str = "ham") -> pd.DataFrame:
    """24 EVET (en yüksek), 8 HAYIR (en düşük), 8 rastgele (kalan havuzdan düz rastgele); yarı ABD yarı BIST;
    hisse başına en çok 1 sayfa; EVET kolunda ay-pazar hücresi en çok 4 (tur 2 gibi); sayfalar karışık."""
    rng = np.random.default_rng(GO_E["tohum"])
    kullan: Dict[Tuple[str, str], int] = {}
    hucre: Dict[Tuple[str, str], int] = {}
    secili: List[int] = []
    U = U.copy()
    U["ay"] = U["son"].str.slice(0, 7)
    E = GO_S_E

    def al(kol: str, n_kol: int, sirala, w_min: int = 0, hucre_max: Optional[int] = None) -> None:
        for (pz, per), n in _s_paylar(n_kol, w_pay, w_min).items():
            havuz = sirala(U[(U["pazar"] == pz) & (U["periyot"] == per) & (~U.index.isin(secili))])
            k = 0
            for i, r in havuz.iterrows():
                if k >= n:
                    break
                if kullan.get((pz, r["sembol"]), 0) >= E["ayni_hisse_max"]:
                    continue
                if hucre_max is not None and hucre.get((pz, r["ay"]), 0) >= hucre_max:
                    continue
                kullan[(pz, r["sembol"])] = kullan.get((pz, r["sembol"]), 0) + 1
                if hucre_max is not None:
                    hucre[(pz, r["ay"])] = hucre.get((pz, r["ay"]), 0) + 1
                secili.append(i)
                U.loc[i, "kol"] = kol
                k += 1
            if k < n:
                raise GOHata(f"sınav: {kol} {pz} {per} için yeterli aday yok ({k}/{n})")

    al("evet", E["kol"]["evet"], lambda h: h.sort_values(kolon, ascending=False, kind="mergesort"), E["evet_haftalik_min"], E["ay_pazar_max"])
    al("hayir", E["kol"]["hayir"], lambda h: h.sort_values(kolon, ascending=True, kind="mergesort"))
    # rastgele: EVET / HAYIR'da kullanılmış hisseler de dışarıda (hisse başına 1 sayfa)
    al("rastgele", E["kol"]["rastgele"], lambda h: h.iloc[rng.permutation(len(h))])
    S = U.loc[secili].copy()
    S = S.iloc[np.random.default_rng(GO_E["tohum"] + 1).permutation(len(S))].reset_index(drop=True)
    S["sayfa"] = np.arange(1, len(S) + 1)
    return S


def go_s_sayfa_denetim(S: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]], M: Any) -> Dict[str, Any]:
    """Seçilen her sayfa: (1) karar mumundan sonraki bütün fiyat / hacim 3 katına çıkınca özellikler birebir aynı;
    (2) puan ham fiyattan yeniden hesapta aynı; (3) çerçevede |ln(açılış / önceki kapanış)| > 0,25 yok; (4) kilitli pay <= eşik."""
    ad = go_ozellik_adlari()
    fark_kes, fark_puan, bosluk, kilit = 0, 0.0, 0, 0
    for _, r in S.iterrows():
        d = veri[r["pazar"]][r["sembol"]]
        A = go_hazirla(d, r["periyot"])
        s, e = int(r["s"]), int(r["e"])
        f = go_ozellik(A, s, e)
        karar = pd.Timestamp(A["son_gun"][e])
        d2 = d.copy()
        d2.loc[d2.index > karar] = d2.loc[d2.index > karar] * 3.0
        f2 = go_ozellik(go_hazirla(d2, r["periyot"]), s, e)
        if not all((np.isnan(f[k]) and np.isnan(f2[k])) or f[k] == f2[k] for k in f):
            fark_kes += 1
        fark_puan = max(fark_puan, abs(float(M.predict_proba(np.array([[f[c] for c in ad]]))[0, 1]) - float(r["puan"])))
        a = s - GO_E["cerceve"][r["periyot"]]
        w = d[(d.index >= pd.Timestamp(A["ilk_gun"][a])) & (d.index <= karar)]
        if len(w) > 1 and (np.abs(np.log(w["Open"].to_numpy()[1:] / w["Close"].to_numpy()[:-1])) > GO_E["bosluk"]).any():
            bosluk += 1
        if _duz_pay(d, r["ilk"], r["son"]) > GO_S_E["kilitli_esik"]:
            kilit += 1
    return {"sayfa": int(len(S)), "gelecek_x3_fark": fark_kes, "puan_yeniden_max_fark": fark_puan,
            "cercevede_bosluk": bosluk, "kilitli": kilit}


def go_s_cizimler(S: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    seri = {}
    for _, r in S.iterrows():
        k = (r["pazar"], r["sembol"], r["periyot"])
        if k not in seri:
            seri[k] = go_hazirla(veri[r["pazar"]][r["sembol"]], r["periyot"])
        if str(pd.Timestamp(seri[k]["son_gun"][int(r["e"])]).date()) != r["son"]:
            raise GOHata(f"sınav: sayfa {r['sayfa']} uç tarihi tutmuyor")
    with PdfPages(GO_S_PDF) as pdf:
        fig = plt.figure(figsize=(7.5, 13.3))
        fig.text(0.5, 0.62, "SINAV", ha="center", fontsize=26, fontweight="bold")
        fig.text(0.5, 0.52, "✓ / ✗ turuncu kutu içindir;\ndinlenme bölgesiyse ✓'in yanına 2 yaz;\n"
                 "başka bir bölgeyi beğenirsen daire içine al", ha="center", fontsize=15, linespacing=1.6)
        pdf.savefig(fig)
        plt.close(fig)
        for _, r in S.iterrows():
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            fig = go_ciz(plt, A, int(r["s"]), int(r["e"]), r["periyot"], f"Sayfa {int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}",
                         f"bölge mumu (ortanca): boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}", (7.5, 13.3))
            pdf.savefig(fig)
            plt.close(fig)
    levha = []
    hucre = os.path.join(GO_S_DIR, "_hucre.png")
    W, Hh = 2000, 2500
    cw, ch = W // 4, Hh // 5
    for li in range(2):
        lv = Image.new("RGB", (W, Hh), "white")
        for j in range(20):
            r = S.iloc[li * 20 + j]
            A = seri[(r["pazar"], r["sembol"], r["periyot"])]
            fig = go_ciz(plt, A, int(r["s"]), int(r["e"]), r["periyot"], f"{int(r['sayfa'])} · {GO_ADLAR[r['periyot']]}",
                         f"boy %{100 * r['boy_med']:.1f} · gövde %{100 * r['gov_med']:.1f}", (5.0, 5.0), onay=False)
            fig.savefig(hucre, dpi=100)
            plt.close(fig)
            lv.paste(Image.open(hucre).convert("RGB").resize((cw - 6, ch - 6)), ((j % 4) * cw + 3, (j // 4) * ch + 3))
        yol = os.path.join(GO_KOK, f"goz_ogren_sinav_levha_{li + 1}.png")
        lv.save(yol)
        levha.append(os.path.relpath(yol, GO_REPO))
    return levha


def go_cmd_sinav() -> Dict[str, Any]:
    t0 = time.time()
    os.makedirs(GO_S_DIR, exist_ok=True)
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    R: Dict[str, Any] = {}
    R["test"] = go_cmd_test()
    F, R["ileri"] = go_s_egitim_seti(veri)
    if R["ileri"]["puan_yeniden_hesap_max_fark"] > 1e-9:
        raise GOHata(f"tur2 puanı yeniden hesapta tutmuyor ({R['ileri']['puan_yeniden_hesap_max_fark']})")
    F.to_csv(os.path.join(GO_S_DIR, "egitim_ozellik.csv"), index=False)
    R["egitim_kilitli"] = {f"etiket {k}": int(v) for k, v in F.groupby("etiket")["kilitli"].sum().items()}
    R["kesme"] = go_kesme_testi(veri)
    if R["kesme"]["fark"] != 0:
        raise GOHata("kesme testi farkı var")
    R["egit"] = go_s_egit(F)
    _yaz_json(os.path.join(GO_S_DIR, "sonuc_egit.json"), R)
    UZ, R["uzunluk"] = go_t2_uzunluk(F)
    haric, R["havuz"] = go_s_haric(F, {p: set(v) for p, v in veri.items()})
    del veri
    ek = {f"pl{i + 1}": os.path.join(GO_S_DIR, f"model_pl{i + 1}.pkl") for i in range(GO_E["plasebo_n"])}
    R["aday"] = go_cmd_aday({"model": os.path.join(GO_S_DIR, "model.pkl"), "dir": GO_S_DIR, "hisse_haric": haric,
                             "bolge_haric": {}, "uzunluk": UZ, "kilitli_esik": GO_S_E["kilitli_esik"], "ek_model": ek})
    U = pd.read_csv(os.path.join(GO_S_DIR, "aday_tekil.csv.gz"))
    adlar = {s_ for _, s_ in haric}
    if set(U["sembol"].astype(str)) & adlar:
        raise GOHata("sınav: aday havuzunda eğitim / tohum / tur hissesi var")
    R["havuz"]["aday_tekil_hisse"] = {p_: int(g["sembol"].nunique()) for p_, g in U.groupby("pazar")}
    w_pay = float((F["periyot"] == "1W").mean())
    S = go_s_sec(U, w_pay, "ham")
    # plasebo: etiket karıştırılmış modelin kendi tekilleştirmesi + aynı seçim; EVET kolu örtüşmesi
    Kt = pd.read_csv(os.path.join(GO_S_DIR, "aday_tum.csv.gz"))
    ev = S[S["kol"] == "evet"]
    ev_pen = set(zip(ev["pazar"], ev["sembol"], ev["periyot"], ev["s"], ev["e"]))
    ev_his = set(zip(ev["pazar"], ev["sembol"]))
    R["plasebo_secim"] = []
    for nm in ek:
        Up = _s_tekil(Kt, f"ham_{nm}")
        Sp = go_s_sec(Up, w_pay, f"ham_{nm}")
        evp = Sp[Sp["kol"] == "evet"]
        R["plasebo_secim"].append({"plasebo": nm, "evet_pencere_ortak": len(ev_pen & set(zip(evp["pazar"], evp["sembol"], evp["periyot"], evp["s"], evp["e"]))),
                                   "evet_hisse_ortak": len(ev_his & set(zip(evp["pazar"], evp["sembol"]))),
                                   "rho_gercek_ham": round(float(Kt[["ham", f"ham_{nm}"]].corr(method="spearman").iloc[0, 1]), 3),
                                   "gercek_evet_plasebo_sira": round(float(Kt[f"ham_{nm}"].rank(pct=True)[
                                       Kt.set_index(["pazar", "sembol", "periyot", "s", "e"]).index.isin(list(ev_pen))].mean()), 3)})
    del Kt
    veri = {p: go_veri_yukle(p) for p in GO_PAZAR_DOSYA}
    with open(os.path.join(GO_S_DIR, "model.pkl"), "rb") as f:
        Ms = pickle.load(f)["model"]
    R["sayfa_denetim"] = go_s_sayfa_denetim(S, veri, Ms)
    if R["sayfa_denetim"]["gelecek_x3_fark"] or R["sayfa_denetim"]["cercevede_bosluk"] or R["sayfa_denetim"]["kilitli"]:
        raise GOHata(f"sınav sayfa denetimi kaldı: {R['sayfa_denetim']}")
    levha = go_s_cizimler(S, veri)
    _yaz_json(GO_S_ANAHTAR, {"surum": GO_SURUM + " sinav", "pdf": os.path.relpath(GO_S_PDF, GO_REPO),
                             "not": "anahtar: Cemal'in işaretleri commit edilmeden kol bilgisiyle sonuç okunmaz",
                             "sayfa": {str(int(r["sayfa"])): {"sembol": r["sembol"], "pazar": r["pazar"], "periyot": r["periyot"],
                                                              "ilk": r["ilk"], "son": r["son"], "uzunluk": int(r["L"]), "kol": r["kol"],
                                                              "puan": round(float(r["puan"]), 6), "ham": round(float(r["ham"]), 4),
                                                              "kacinma_notu": "bilgi yok (Kol A'da aranmadı)" if r["pazar"] == "ABD" else None}
                                       for _, r in S.iterrows()}})
    S["ay"] = S["son"].str.slice(0, 7)
    R["sinav"] = {"sayfa": int(len(S)), "w_pay_egitim": round(w_pay, 3),
                  "kol_pazar_periyot": {f"{a} {b} {c}": int(v) for (a, b, c), v in S.groupby(["kol", "pazar", "periyot"]).size().items()},
                  "en_cok_ayni_hisse": int(S.groupby(["pazar", "sembol"]).size().max()),
                  "evet_en_cok_ay_pazar": int(S[S["kol"] == "evet"].groupby(["pazar", "ay"]).size().max()),
                  "puan_kol": {k: [round(float(g["puan"].min()), 4), round(float(g["puan"].max()), 4)] for k, g in S.groupby("kol")},
                  "ham_kol": {k: [round(float(g["ham"].min()), 3), round(float(g["ham"].max()), 3)] for k, g in S.groupby("kol")},
                  "levha": levha}
    R["sure_sn"] = round(time.time() - t0, 1)
    _yaz_json(os.path.join(GO_S_DIR, "sonuc_sinav.json"), R)
    go_s_rapor()
    return {"ileri": {k: R["ileri"][k] for k in ("auc_80", "auc_emin", "ana_model_ile_tuttu")}, "auc": R["egit"]["auc_hepsi"]}


def go_s_rapor() -> None:
    R = _oku_json(os.path.join(GO_S_DIR, "sonuc_sinav.json"))
    i, g, a, t, k, h = R["ileri"], R["egit"], R["aday"], R["sinav"], R["kesme"], R["havuz"]
    sd = R["sayfa_denetim"]
    L = [f"# GÖZ ÖĞREN — Kol A, SINAV seti raporu ({GO_SURUM} sinav)", "",
         "Yalnız sayılar. Etiket = Cemal'in ✓ / ✗ (tohum + tur 1 + tur 2); sonrası / getiri hiçbir aşamada hesaplanmadı.",
         "Kod: arastirma_cikti/goz_ogren/goz_ogren.py sinav. Ara dosyalar /tmp/goz_ogren/sinav (repoya girmez).", "",
         "## 1. Tur 2 işaretleri ve İLERİYE DÖNÜK TUTMA (tur 2 modeli; kayıtlı puan)", "",
         f"- Cemal tur 2: ✓ {i['n_isaret']['✓']}, ✗ {i['n_isaret']['✗']} (80 kör sayfa); dinlenme '2': {len(i['dinlenme'])} sayfa (hepsi ✓ olarak girdi; işareti ✓ olmayan: {len(i['dinlenme_etiket_degisen'])})", "",
         "| kol | n | ✓ |", "|---|---|---|"] + [f"| {k_} | {v['n']} | {v['✓']} |" for k_, v in i["kol_isaret"].items()]
    L += ["", "| pazar periyot | n | ✓ |", "|---|---|---|"] + [f"| {k_} | {v['n']} | {v['✓']} |" for k_, v in i["pazar_periyot_isaret"].items()]
    L += ["", "| tur 2 model puanı ile Cemal'in işareti | n | AUC | ana modelin sayısı |", "|---|---|---|---|",
          f"| bütün 80 sayfa | {i['n']} | **{i['auc_80']}** | {i['beklenen']['auc_80']} |",
          f"| yalnız 'emin' kolu (en emin 40) içinde | {i['n_emin']} | **{i['auc_emin']}** | {i['beklenen']['auc_emin']} |",
          f"| kararsız + rastgele | {i['n_diger']} | {i['auc_diger']} | - |", "",
          f"- Ana modelin sayılarıyla: **{'TUTTU' if i['ana_model_ile_tuttu'] else 'TUTMADI'}**",
          f"- Denetim: 80 sayfanın özellikleri ham fiyattan yeniden hesaplandı, tur 2 model puanı en çok {i['puan_yeniden_hesap_max_fark']:.2e} farkla tuttu.",
          f"- Tur 2 sayfalarından kilitli / tek fiyatlı mum payı > %20 olan: {i['kilitli_tur2']}", "",
          "## 2. Kesme testi", "", f"- {k['karar']} karar (veri karar gününde fiziksel kesildi); fark **{k['fark']}**",
          f"- Sınavın {sd['sayfa']} sayfası: karar mumundan sonraki bütün fiyat ve hacim 3 katına çıkarıldı; özelliği değişen sayfa **{sd['gelecek_x3_fark']}**",
          f"- Sınav sayfalarının puanı ham fiyattan yeniden hesap: en büyük fark {sd['puan_yeniden_max_fark']:.2e}", "",
          "## 3. Yeniden eğitim (tohum + tur 1 + tur 2; hisseye göre gruplanmış 5 kat CV; aynı model / ayarlar, tohum 20261217)", "",
          f"- n {g['n']} (✓ {g['n_olumlu']}), hisse {g['n_grup']}, kör {g['n_kor']}; eğitim satırlarında kilitli işaretli (atılmadı): {R['egitim_kilitli']}", "",
          "| ölçü | AUC |", "|---|---|", f"| bütün satırlar | {g['auc_hepsi']} |", f"| yalnız kör | {g['auc_kor']} |",
          f"| kör olmayan + boş | {g['auc_kor_degil']} |", f"| tur 2 + dinlenme satırları (CV içinde) | {g['auc_tur2_dinlenme_cv']} |"]
    L += [f"| tur '{t_}' satırları (n {v['n']}, ✓ {v['✓']}) | {v['auc_cv'] if v['auc_cv'] is not None else '-'} |" for t_, v in g["tur"].items()]
    L += [f"| plasebo {j} (hepsi / kör) | {p['auc_hepsi']} / {p['auc_kor']} |" for j, p in enumerate(g["plasebo"], 1)]
    L += [f"| taban: {k_} (hepsi / kör) | {v['auc_hepsi']} / {v['auc_kor']} |" for k_, v in g["taban"].items()]
    L += [f"| kaynak içi AUC (örnek ağırlıklı; iki sınıflı setler, n {g['kaynak_ici']['n_kapsanan']}) | {g['kaynak_ici']['agirlikli_auc']} |", "",
          "| pazar | periyot | n | ✓ | AUC | n kör | AUC kör |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['pazar']} | {r['periyot']} | {r['n']} | {r['olumlu']} | {r['auc']} | {r['n_kor']} | {r['auc_kor']} |" for r in g["kirilim"]]
    L += ["", "| kaynak seti | n | ✓ | AUC (set içi) |", "|---|---|---|---|"]
    L += [f"| {r['kaynak_seti']} | {r['n']} | {r['olumlu']} | {r['auc'] if r['auc'] is not None else '-'} |" for r in g["kaynak_ici"]["set"]]
    L += ["", "| en etkili 15 özellik | AUC düşüşü |", "|---|---|"] + [f"| {r['ozellik']} | {r['auc_dusus']} |" for r in g["onem15"]]
    L += ["", "| aile | toplam |", "|---|---|"] + [f"| {k_} | {v} |" for k_, v in g["onem_aile"].items()]
    sn = g["sentetik"]
    L += ["", f"Yapay seri: düz şerit {sn['duz_serit_ortanca']}, rastgele yürüyüş {sn['rastgele_yuruyus_ortanca']}; beklenti {'TUTTU' if sn['beklenti_tuttu'] else 'TUTMADI'}", "",
          "## 4. Plasebo (etiket karıştırılmış 3 model; tam veriyle eğitildi, sınav havuzunu ayrıca puanladı)", "",
          "| plasebo | CV AUC (hepsi / kör) | EVET penceresi ortak (/ 24) | EVET hissesi ortak (/ 24) | Spearman (gerçek ham, plasebo ham; bütün pencereler) | gerçek EVET'lerin plasebo puan sırası (ort.) |",
          "|---|---|---|---|---|---|"]
    L += [f"| {p['plasebo']} | {g['plasebo'][j]['auc_hepsi']} / {g['plasebo'][j]['auc_kor']} | {p['evet_pencere_ortak']} | {p['evet_hisse_ortak']} | {p['rho_gercek_ham']} | {p['gercek_evet_plasebo_sira']} |"
          for j, p in enumerate(R["plasebo_secim"])]
    L += ["", "## 5. Görülmemiş hisse havuzu", "",
          f"- Hariç tutulan ad (iki pazarda da, ada göre): toplam **{h['ad_toplam']}**; kaynak başına: {h['ad_sayisi']}", "",
          "| pazar | verideki sembol | hariç | kalan | tekil aday üreten hisse |", "|---|---|---|---|---|"]
    L += [f"| {p_} | {v['veri_sembol']} | {v['haric']} | {v['kalan']} | {h.get('aday_tekil_hisse', {}).get(p_, '-')} |" for p_, v in h["pazar"].items()]
    L += ["", "## 6. Aday üretimi (tur 2 ile aynı üretim ve süzgeçler)", "",
          "| periyot | 25 / 50 / 75 / 90. yüzdelik | seçilen uzunluk | n |", "|---|---|---|---|"]
    L += [f"| {p_} | {v['yuzdelik']} | {v['secilen']} | {v['n']} |" for p_, v in R["uzunluk"].items()]
    L += ["", f"- Puanlanan pencere {a['pencere_tum']}; tekil {a['tekil']} ({a['tekil_hisse']} hisse)", "", "| sayaç | n |", "|---|---|"]
    L += [f"| {k_} | {v} |" for k_, v in sorted(a["sayac"].items())]
    kil = sum(v for k_, v in a["sayac"].items() if "kilitli" in k_)
    bos = sum(v for k_, v in a["sayac"].items() if "boşluğu" in k_)
    L += ["", f"- Kilitli / tek fiyatlı mum süzgeciyle elenen pencere: **{kil}**; çerçevede açılış boşluğu > 0,25 ile elenen: **{bos}**", "",
          "| tekil | n |", "|---|---|"] + [f"| {k_} | {v} |" for k_, v in a["tekil_pazar_periyot"].items()]
    L += ["", "Puan dağılımı (tekil): " + ", ".join(f"{k_}: {v}" for k_, v in a["puan_dagilim_tekil"].items()), "",
          "## 7. Sınav seti", "",
          f"- {t['sayfa']} sayfa; eğitim setindeki haftalık payı {t['w_pay_egitim']}; aynı hisse en çok {t['en_cok_ayni_hisse']}; EVET kolunda ay-pazar hücresi en çok {t['evet_en_cok_ay_pazar']}", "",
          "| kol | pazar | periyot | n |", "|---|---|---|---|"]
    L += [f"| {k_.split()[0]} | {k_.split()[1]} | {k_.split()[2]} | {v} |" for k_, v in t["kol_pazar_periyot"].items()]
    L += ["", "| kol | puan aralığı | karar değeri (ham) aralığı |", "|---|---|---|"]
    L += [f"| {k_} | {v[0]} .. {v[1]} | {t['ham_kol'][k_][0]} .. {t['ham_kol'][k_][1]} |" for k_, v in t["puan_kol"].items()]
    L += ["", f"- Sayfa denetimi: çerçevede > 0,25 açılış boşluğu olan sayfa {sd['cercevede_bosluk']}; kilitli payı > %20 olan sayfa {sd['kilitli']}",
          f"- PDF {os.path.relpath(GO_S_PDF, GO_REPO)}; anahtar {os.path.relpath(GO_S_ANAHTAR, GO_REPO)}; levhalar {', '.join(t['levha'])}", "",
          "## KONTROL", ""]
    ky = os.path.join(GO_S_DIR, "kontrol.json")
    L += [f"- {x}" for x in _oku_json(ky)] if os.path.exists(ky) else ["- (yazılmadı)"]
    for bas, dosya in (("HATA", "hata.json"), ("SAPMA", "sapma.json")):
        L += ["", f"## {bas}", ""]
        y_ = os.path.join(GO_S_DIR, dosya)
        x_ = _oku_json(y_) if os.path.exists(y_) else []
        L += [f"- {x}" for x in x_] if x_ else ["- (yok)"]
    with open(GO_S_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    _LOG.info("sınav raporu yazıldı: %s", GO_S_RAPOR)


GO_KOMUT.update({"sinav": go_cmd_sinav, "sinav_rapor": go_s_rapor})

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in GO_KOMUT:
        print("kullanım: python goz_ogren.py " + " | ".join(GO_KOMUT))
        sys.exit(2)
    try:
        t0 = time.time()
        r = GO_KOMUT[sys.argv[1]]()
        _LOG.info("%s bitti (%.0f sn): %s", sys.argv[1], time.time() - t0, json.dumps(r, ensure_ascii=False, default=str)[:3000] if r else "")
    except GOHata as h:
        _LOG.error("DURDU: %s", h)
        sys.exit(1)
    except Exception:
        _LOG.exception("beklenmeyen hata")
        sys.exit(1)
