"""kucuk_mum_haftalik.py — HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD), 5 Aralık 2026. Tek dosya, hata yakalama, log.

İş tanımı (bağlayıcı, değişmez): arastirma_cikti/oneri/KUCUK_MUM_IS_TANIMI_2026-12-05.md
Uygulama okumaları + KONTROL LİSTESİ: <SCR>/ONKAYIT_KUCUK.md (koşudan önce yazıldı; kos öncesi IZ_KARNE.ik_kontrol_kapisi).
ÖLÇÜLMÜŞ SİNYAL DEĞİL: bu bir ADAY LİSTESİDİR; getiri ölçmez, hüküm vermez; alım-satım kararı Cemal'indir.

Komutlar:
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py test    sentetik sınamalar + RKLB bilinen cevap (tutmazsa kos koşulmaz)
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py kos     kontrol kapısı -> haftalık mumlar -> şart / süzgeç -> listeler -> csv + rapor
                                                             (+ öz denetim: Yahoo interval=1wk karşılaştırması, ilk 5 / pazar)
  python arastirma_cikti/oneri/kucuk_mum_haftalik.py rapor   rapor gövdesi + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA) birleşir
Ham fiyat yalnız scratchpad'de (KM_SCR) durur; repoya yalnız bu kod, rapor ve csv girer.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KM = {k: id(v) for k, v in globals().items()}

KOK_KM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if KOK_KM not in sys.path:
    sys.path.insert(0, KOK_KM)
CIKTI_KM = os.path.join(KOK_KM, "arastirma_cikti", "oneri")
SCR_KM = os.environ.get("KM_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri")
KM_YOL = {
    "bist_fiyat": os.path.join(SCR_KM, "bist", "fiyat.pkl"),
    "abd_fiyat": os.path.join(SCR_KM, "abd", "fiyat", "fiyat.pkl"),
    "kucuk": os.path.join(SCR_KM, "kucuk"),
    "onkayit": os.path.join(SCR_KM, "kucuk", "ONKAYIT_KUCUK.md"),
    "rapor_ek": os.path.join(SCR_KM, "kucuk", "rapor_ek.md"),
    "rapor_govde": os.path.join(SCR_KM, "kucuk", "rapor_govde.md"),
    "oz": os.path.join(SCR_KM, "kucuk", "oz_denetim.json"),
    "log": os.path.join(SCR_KM, "kucuk", "kucuk_mum.log"),
    "dun_bist": os.path.join(CIKTI_KM, "bist_tarama_2026-12-05.csv"),
    "dun_abd": os.path.join(CIKTI_KM, "abd_tarama_2026-12-05.csv"),
    "sektor_bist": os.path.join(KOK_KM, "sektor_BIST.csv"),
    "sektor_abd": os.path.join(KOK_KM, "sektor_ABD.csv"),
    "evren_disi": os.path.join(KOK_KM, "evren_disi_ABD.csv"),
    "evren_disi_k55": os.path.join(KOK_KM, "arastirma_cikti", "k55_dallanma", "K55_EVREN_DISI.csv"),
    "rapor": os.path.join(CIKTI_KM, "KUCUK_MUM_HAFTALIK_2026-12-05.md"),
    "csv": os.path.join(CIKTI_KM, "kucuk_mum_haftalik_2026-12-05.csv"),
}
KM_SURUM = "kucuk_mum_haftalik 1.0 (2026-12-05)"

# ---- EŞİKLER (tek sözlük; iş tanımı §2-§5 + ön kayıt O1-O14; sonuca göre değişmez)
KM_ESIK: Dict[str, Any] = {
    "karar_son": pd.Timestamp("2026-12-04"),      # bilgi tarihi tavanı (bu günden sonraki bar atılır)
    "karar_hafta": pd.Period("2026-12-04", freq="W-FRI"),   # 30 Kas - 4 Ara 2026
    "hafta_min_gun": 4,                           # geçerli hafta: en az 4 geçerli gün, kilitli / hacimsiz gün yok
    "normal_n": 26, "normal_min": 20,             # NORMAL = önceki 26 geçerli hafta ortancası; < 20 ise taranmaz
    "ardisik_esik": 0.70,
    "oran3_n": 3,
    "likit_gun": 20,
    "bist_likit_alt_yuzde": 0.20,                 # BIST: evrenin alt %20'si dışarıda
    "abd_likit_min": 5e6, "abd_fiyat_min": 2.0,
    "devr_gun": 120, "devr_sicrama": 0.15, "devr_once": 60, "devr_oran": 1 / 3, "devr_sonra_min": 3, "devr_once_min": 20,
    "asiri_dar": 0.01,
    "ma_hafta": 50, "egim_hafta": 8, "zirve_hafta": 52, "konum_hafta": 26, "getiri_hafta": 8,
    "bb_gun": 20, "bb_sigma": 2.0, "bb_yuzdelik_gun": 250,
    "stop_hafta": 4, "stop_carpan": 0.98, "hedef": 0.10,
    "sicrama40": 0.40, "sicrama40_gun": 150,
    "tasfiye_bayrak": 0.01,
    "liste_a_n": 30, "liste_b_n": 20, "liste_b_ardisik": 3, "ileri_n": 20,
    "pd_yok_usd": 5e9,
    "rklb": [  # (hafta pazartesi, beklenen boy, beklenen oran) iş tanımı §3; tolerans ön kayıt O12
        ("2026-03-09", 0.086, 0.5), ("2026-08-31", 0.055, 0.3), ("2026-03-23", 0.24, 1.3)],
    "rklb_tol_boy": 0.015, "rklb_tol_oran": 0.15,
    "yahoo_tol": 0.005,                           # öz denetim: haftalık OHLC göreli fark tavanı
}
KM_UZAK = ["TEHOL", "PEKGY", "ODINE", "ANELE", "MANAS", "IEYHO", "GUNDG", "DSTKF", "OZATD", "TRHOL", "SKYLP", "HEDEF"]
KM_ABD_PIYASA_ETF = ["SPY", "IWM", "QQQ", "DIA"]   # hazır sette piyasa vekili olarak bulunabilecek ETF'ler (fon -> evren dışı)
# SAPMA (koşudan sonra, rapor HATA H2): hazır ABD setinde SEC'e dosya veren emtia / döviz fonları bulundu; evren dışı listesinde
# yoklar ama iş tanımı §3 'fon / ETF hariç' der. Aynı şartın uygulanması olarak eklendi (ad SEC evren_ham.csv'den okundu).
KM_ABD_FON_EK = ["AGQ", "USO", "FXE", "FXY"]
# BİLGİ (koşudan sonra, öz denetim; sıralamayı DEĞİŞTİRMEZ): Liste A ABD ilk sıralarda web'de teyit edilen bekleyen devralma /
# birleşme anlaşmaları (5 Aralık 2026 aramaları; kaynaklar raporda). Tanımdaki devralma süzgeci (tek gün >= %15 + sonra
# oynaklık < 1/3) bunları kaçırdı: sıçrama < %15 (SYNA %14,1, QGEN %10,5, VRNS %10,4, BILL %12,6) ya da sonrasında ikinci sıçrama
# (SGRY karşı teklif, MG go-shop) var.
KM_DEVRALMA_TEYIT = {
    "BILL": "TPG + Corpay, 63,25 $ nakit (19 Kas 2026)",
    "SYNA": "onsemi, 123 $ nakit (değişik anlaşma 1 Eki 2026)",
    "QGEN": "EQT, 46,50 EUR nakit teklif (Tem 2026)",
    "VRNS": "Proofpoint, 49,75 $ nakit (15 Eki 2026)",
    "MG": "H.I.G. Capital, 20,35 $ nakit (18 Eyl 2026; ortaklar onayladı)",
    "SGRY": "HealthSpan, 25 $ nakit (+ gecikme ücreti; Eki-Kas 2026)",
    "RXO": "C.H. Robinson, 30,25 $ nakit + hisse (4 Eki 2026)",
    "FULC": "Slate Medicines ile ters birleşme + nakit temettü (17 Ağu 2026)",
}
KM_UYARI = ("ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez (RKLB'de 14 küçük mumlu haftanın 6'sı sonra artı, 8'i eksi). "
            "Hiçbir satır 'al' ya da öneri değildir; karar Cemal'indir.")
_EPOSTA_KM = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

os.makedirs(KM_YOL["kucuk"], exist_ok=True)
log_km = logging.getLogger("kucuk_mum")
if not log_km.handlers:
    log_km.setLevel(logging.INFO)
    _fmt = logging.Formatter("%(asctime)s %(levelname)s km: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(KM_YOL["log"], encoding="utf-8")):
        _h.setFormatter(_fmt)
        log_km.addHandler(_h)


class KMHata(RuntimeError):
    pass


def km_sizinti_kapisi(metin: str, ad: str) -> None:
    """E-posta sızıntı kapısı: yazılacak metinde e-posta biçimi varsa durur."""
    m = _EPOSTA_KM.search(metin or "")
    if m:
        raise KMHata(f"e-posta sızıntı kapısı: {ad} içinde e-posta biçimi var ({m.start()}. karakter); yazılmadı")


def _km_yaz(yol: str, metin: str) -> None:
    km_sizinti_kapisi(metin, os.path.basename(yol))
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


# ============================================================ 1) VERİ
def km_veri_yukle(pazar: str) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Hazır günlük fiyat setini okur; 4 Aralık 2026 sonrası barı mekanik atar (K2); NaN OHLCV satırını atar (O1)."""
    yol = KM_YOL["bist_fiyat" if pazar == "BIST" else "abd_fiyat"]
    if not os.path.exists(yol):
        raise KMHata(f"fiyat dosyası yok: {yol}")
    try:
        o = pd.read_pickle(yol)
    except Exception as ex:
        raise KMHata(f"fiyat dosyası okunamadı ({yol}): {ex}") from ex
    ham = o["veri"] if (isinstance(o, dict) and "veri" in o) else o
    if not isinstance(ham, dict) or not ham:
        raise KMHata(f"beklenmeyen fiyat yapısı: {type(ham)}")
    gerek = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    out: Dict[str, pd.DataFrame] = {}
    dur = {"dosya": yol, "sembol": len(ham), "gelecek_bar_atilan": 0, "nan_satir_atilan": 0, "bos": [], "kolon_eksik": []}
    for s, d in ham.items():
        try:
            if d is None or len(d) == 0:
                dur["bos"].append(s); continue
            if isinstance(d.columns, pd.MultiIndex):
                d = d.copy(); d.columns = d.columns.get_level_values(0)
            if any(c not in d.columns for c in gerek):
                dur["kolon_eksik"].append(s); continue
            d = d[gerek + [c for c in ("Dividends", "Stock Splits") if c in d.columns]].copy()
            idx = pd.to_datetime(d.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_localize(None)
            d.index = idx.normalize()
            d = d[~d.index.duplicated(keep="last")].sort_index()
            gel = d.index > KM_ESIK["karar_son"]
            dur["gelecek_bar_atilan"] += int(gel.sum())
            d = d[~gel]
            nn = d[gerek].isna().any(axis=1)
            dur["nan_satir_atilan"] += int(nn.sum())
            d = d[~nn]
            if len(d):
                out[str(s).upper()] = d
        except Exception as ex:
            log_km.warning("%s %s okunamadı: %s", pazar, s, ex)
            dur["bos"].append(s)
    if any(d.index.max() > KM_ESIK["karar_son"] for d in out.values()):
        raise KMHata("K2: karar gününden sonraki bar kaldı")
    log_km.info("%s veri: %d sembol okundu (%d kullanılır); gelecek bar atılan %d, NaN satır atılan %d",
                pazar, len(ham), len(out), dur["gelecek_bar_atilan"], dur["nan_satir_atilan"])
    return out, dur


# ============================================================ 2) HAFTALIK MUM VE ORANLAR
def km_haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """Günlük -> haftalık (W-FRI). Düzeltilmiş (O,H,L,C) ve ham (Oh,Hh,Lh,Ch); geçerli hafta (O2); boy = (H-L)/C düzeltilmiş."""
    f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    g = pd.DataFrame({
        "O": d["Open"] * f, "H": d["High"] * f, "L": d["Low"] * f, "C": d["Adj Close"],
        "Oh": d["Open"], "Hh": d["High"], "Lh": d["Low"], "Ch": d["Close"], "V": d["Volume"],
        "gec": ((d["Volume"] > 0) & (d["High"] > d["Low"])).astype(int), "bir": 1}, index=d.index)
    w = g.groupby(d.index.to_period("W-FRI")).agg(
        O=("O", "first"), H=("H", "max"), L=("L", "min"), C=("C", "last"),
        Oh=("Oh", "first"), Hh=("Hh", "max"), Lh=("Lh", "min"), Ch=("Ch", "last"), V=("V", "sum"),
        n_gun=("bir", "sum"), n_gec=("gec", "sum"))
    w["gecerli"] = (w["n_gun"] == w["n_gec"]) & (w["n_gec"] >= KM_ESIK["hafta_min_gun"])
    w["boy"] = (w["H"] - w["L"]) / w["C"]
    v = w.loc[w["gecerli"], "boy"]
    normal = v.shift(1).rolling(KM_ESIK["normal_n"], min_periods=KM_ESIK["normal_min"]).median()
    w["normal"] = normal.reindex(w.index)
    w["oran"] = w["boy"] / w["normal"]
    w.loc[~w["gecerli"], "oran"] = np.nan
    return w


def km_ardisik(w: pd.DataFrame) -> int:
    """Karar haftasından geriye ORAN <= 0,70 ardışık geçerli hafta sayısı (geçersiz hafta atlanır, O4)."""
    n = 0
    for x in w.loc[w["gecerli"], "oran"].iloc[::-1]:
        if pd.notna(x) and x <= KM_ESIK["ardisik_esik"]:
            n += 1
        else:
            break
    return n


def km_devralma(d: pd.DataFrame) -> Tuple[bool, Optional[str]]:
    """O7: son 120 günde |getiri| >= %15 gün + sonrası oynaklık < önceki 60 günün 1/3'ü -> şüpheli."""
    r = d["Adj Close"].pct_change()
    n = len(r)
    bas = max(1, n - KM_ESIK["devr_gun"])
    for i in range(bas, n):
        ri = r.iloc[i]
        if pd.isna(ri) or abs(ri) < KM_ESIK["devr_sicrama"]:
            continue
        sonra = r.iloc[i + 1:].dropna()
        once = r.iloc[max(1, i - KM_ESIK["devr_once"]):i].dropna()
        if len(sonra) < KM_ESIK["devr_sonra_min"] or len(once) < KM_ESIK["devr_once_min"]:
            continue
        so, on = sonra.std(ddof=1), once.std(ddof=1)
        if on > 0 and so < on * KM_ESIK["devr_oran"]:
            return True, f"{r.index[i].date()} {ri:+.1%}; sonra std {so:.4f} < önce {on:.4f}/3"
    return False, None


def km_olcu(s: str, d: pd.DataFrame) -> Dict[str, Any]:
    """Bir hissenin bütün ölçüleri (iş tanımı §2, §5)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"sembol": s, "son_bar": d.index.max().date().isoformat(), "n_bar": len(d)}
    w = km_haftalik(d)
    kh = E["karar_hafta"]
    o["karar_var"] = bool(kh in w.index)
    o["karar_gecerli"] = bool(o["karar_var"] and w.loc[kh, "gecerli"])
    gv = w[w["gecerli"]]
    o["n_gecerli_hafta"] = int(len(gv[gv.index < kh]))
    o["taranan"] = bool(o["n_gecerli_hafta"] >= E["normal_min"])
    # likidite (O6) ve kapanış
    gd = d[(d["Volume"] > 0) & (d["High"] > d["Low"])]
    o["likidite"] = float((gd["Close"] * gd["Volume"]).tail(E["likit_gun"]).median()) if len(gd) else np.nan
    o["kapanis"] = float(d["Close"].iloc[-1])
    # sıçrama bayrağı (O14)
    rr = d["Close"].pct_change().tail(E["sicrama40_gun"])
    o["sicrama40"] = bool((rr.abs() >= E["sicrama40"]).any())
    o["devralma"], o["devralma_not"] = km_devralma(d)
    # bilgi (sıralamaya girmez): son 20 günün getiri oynaklığı / önceki 120 günün; son 120 günün en büyük tek gün sıçraması
    ra = d["Adj Close"].pct_change()
    s20, s120 = ra.tail(20).std(), ra.iloc[-140:-20].std()
    o["std20_oran"] = float(s20 / s120) if s120 and s120 > 0 else np.nan
    t120 = ra.tail(120).dropna()
    if len(t120):
        im = t120.abs().idxmax()
        o["max_sicrama120"] = float(t120[im]); o["max_sicrama120_gun"] = im.date().isoformat()
    if o["karar_var"]:
        k = w.loc[kh]
        o.update(boy=float(k["boy"]), normal=float(k["normal"]) if pd.notna(k["normal"]) else np.nan,
                 hafta_O=float(k["Oh"]), hafta_H=float(k["Hh"]), hafta_L=float(k["Lh"]), hafta_C=float(k["Ch"]),
                 hafta_gun=int(k["n_gun"]), hafta_gecerli_gun=int(k["n_gec"]))
        rng = k["H"] - k["L"]
        o["govde"] = float(abs(k["C"] - k["O"]) / k["C"])
        o["alt_fitil"] = float((min(k["O"], k["C"]) - k["L"]) / rng) if rng > 0 else np.nan
        o["ust_fitil"] = float((k["H"] - max(k["O"], k["C"])) / rng) if rng > 0 else np.nan
    if o["karar_gecerli"] and o["taranan"]:
        nk = w.loc[kh, "normal"]
        o["oran1"] = float(w.loc[kh, "oran"])
        o["oran3"] = float(gv["boy"].tail(E["oran3_n"]).mean() / nk)
        o["ardisik"] = km_ardisik(w)
        son4 = gv.tail(E["stop_hafta"])
        o["stop_aday"] = float(son4["Lh"].min() * E["stop_carpan"])
        o["stop_uzak"] = o["stop_aday"] / o["kapanis"] - 1
        o["hedef10"] = o["kapanis"] * (1 + E["hedef"])
    # konum (O8, O9)
    C = w["C"]
    ma = C.rolling(E["ma_hafta"]).mean()
    if len(C) >= E["ma_hafta"] + E["egim_hafta"] and pd.notna(ma.iloc[-1 - E["egim_hafta"]]):
        o["c_ma50"] = float(C.iloc[-1] / ma.iloc[-1])
        o["ma50_egim8"] = float(ma.iloc[-1] / ma.iloc[-1 - E["egim_hafta"]] - 1)
        o["raf"] = bool(C.iloc[-1] > ma.iloc[-1] and ma.iloc[-1] > ma.iloc[-1 - E["egim_hafta"]])
    else:
        o["c_ma50"] = o["ma50_egim8"] = np.nan
        o["raf"] = None
    z = w["H"].tail(E["zirve_hafta"]).max()
    o["zirve52_uzak"] = float(C.iloc[-1] / z - 1) if z > 0 else np.nan
    h26, l26 = w["H"].tail(E["konum_hafta"]).max(), w["L"].tail(E["konum_hafta"]).min()
    o["konum26"] = float((C.iloc[-1] - l26) / (h26 - l26)) if h26 > l26 else np.nan
    o["getiri8h"] = float(C.iloc[-1] / C.iloc[-1 - E["getiri_hafta"]] - 1) if len(C) > E["getiri_hafta"] else np.nan
    # Bollinger (O10)
    c = d["Adj Close"]
    m, sd = c.rolling(E["bb_gun"]).mean(), c.rolling(E["bb_gun"]).std(ddof=0)
    bw = (2 * E["bb_sigma"] * sd / m).dropna()
    if len(bw):
        son = bw.tail(E["bb_yuzdelik_gun"])
        o["bb_genislik"] = float(bw.iloc[-1])
        o["bb_yuzdelik"] = float((son <= bw.iloc[-1]).mean())
    return o


# ============================================================ 3) PAZAR TARAMASI
def _km_evren_disi_abd() -> Tuple[set, str]:
    if os.path.exists(KM_YOL["evren_disi"]):
        return set(pd.read_csv(KM_YOL["evren_disi"]).sembol.astype(str).str.upper()), "evren_disi_ABD.csv"
    if os.path.exists(KM_YOL["evren_disi_k55"]):
        t = pd.read_csv(KM_YOL["evren_disi_k55"])
        return (set(t[t.kategori.astype(str) == "fon_evren_disi"].sembol.astype(str).str.upper()),
                "K55_EVREN_DISI.csv fon_evren_disi (evren_disi_ABD.csv repo kökünde yok)")
    raise KMHata("ABD evren dışı (fon) listesi bulunamadı")


def _km_baglam_bist(T: pd.DataFrame) -> pd.DataFrame:
    D = pd.read_csv(KM_YOL["dun_bist"]).set_index("hisse")
    bcols = [c for c in D.columns if c.startswith("b_")]
    S = pd.read_csv(KM_YOL["sektor_bist"]).set_index("sembol") if os.path.exists(KM_YOL["sektor_bist"]) else pd.DataFrame()
    rows = []
    for s in T.index:
        r: Dict[str, Any] = {}
        if s in D.index:
            x = D.loc[s]
            r["dun_puan"] = x.get("PUAN"); r["dun_bayrak_n"] = x.get("bayrak_n")
            r["dun_bayraklar"] = ",".join(c[2:] for c in bcols if str(x.get(c)) == "True") or "-"
            r["sektor_ust_ort50"] = x.get("e3_sepet_ust_ort50"); r["bilanco_tepki"] = x.get("tepki")
            r["geri_alim_60g"] = x.get("e6_geri_alim"); r["tasfiye_pay"] = x.get("tasfiye_pay")
        else:
            r.update(dun_puan="yok", dun_bayrak_n="yok", dun_bayraklar="yok", sektor_ust_ort50="yok", bilanco_tepki="yok",
                     geri_alim_60g="yok", tasfiye_pay="yok")
        r["sektor"] = S.loc[s, "sektor"] if (len(S) and s in S.index) else "yok"
        rows.append(r)
    return pd.DataFrame(rows, index=T.index)


def _km_baglam_abd(T: pd.DataFrame) -> pd.DataFrame:
    D = pd.read_csv(KM_YOL["dun_abd"]).set_index("sembol")
    bcols = [c for c in D.columns if c.startswith("b_")]
    S = pd.DataFrame()
    if os.path.exists(KM_YOL["sektor_abd"]):
        S = pd.read_csv(KM_YOL["sektor_abd"])
        S["sembol"] = S.sembol.astype(str).str.replace(r"\.AM$", "", regex=True).str.upper()
        S = S.drop_duplicates("sembol").set_index("sembol")
    rows = []
    for s in T.index:
        r: Dict[str, Any] = {}
        x = D.loc[s] if s in D.index else None
        pd_usd = x.get("pd_usd") if x is not None else np.nan
        if x is not None and not (pd.notna(pd_usd) and pd_usd > KM_ESIK["pd_yok_usd"]):
            r["dun_puan"] = x.get("puan"); r["dun_bayrak_n"] = x.get("bayrak_n")
            r["dun_bayraklar"] = ",".join(c[2:] for c in bcols if str(x.get(c)) == "True") or "-"
            r["sektor_ust_ort50"] = x.get("sepet_ust_sma50") if pd.notna(x.get("sepet_ust_sma50")) else "yok"
            r["bilanco_tepki"] = x.get("tepki")
        else:
            r.update(dun_puan="yok", dun_bayrak_n="yok", dun_bayraklar="yok", sektor_ust_ort50="yok", bilanco_tepki="yok")
        r["pd_usd"] = pd_usd
        r["geri_alim_60g"] = "yok"; r["tasfiye_pay"] = "yok"
        if len(S) and s in S.index:
            r["sektor"] = S.loc[s, "sektor"]
        elif x is not None and isinstance(x.get("sektor"), str):
            r["sektor"] = x.get("sektor")
        else:
            r["sektor"] = "yok"
        rows.append(r)
    return pd.DataFrame(rows, index=T.index)


def km_pazar(pazar: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    E = KM_ESIK
    F, dur = km_veri_yukle(pazar)
    if pazar == "BIST":
        evren = list(pd.read_csv(KM_YOL["dun_bist"]).hisse.astype(str).str.upper())
        dur["evren_kaynak"] = "dünkü BIST taraması (bist_tarama_2026-12-05.csv)"
        dur["veride_yok"] = sorted(set(evren) - set(F))
        dur["evren_disi_veri"] = sorted(set(F) - set(evren))
    else:
        evren = sorted(F)
        dur["evren_kaynak"] = "hazır ABD fiyat seti (SEC'te geliri olan şirketler)"
        dur["veride_yok"] = []
    rows = []
    for s in evren:
        if s not in F:
            rows.append({"sembol": s, "taranan": False, "karar_gecerli": False, "hata": "veri yok"}); continue
        try:
            rows.append(km_olcu(s, F[s]))
        except Exception as ex:
            log_km.warning("%s %s ölçülemedi: %s", pazar, s, ex)
            rows.append({"sembol": s, "taranan": False, "karar_gecerli": False, "hata": f"{type(ex).__name__}: {ex}"})
    T = pd.DataFrame(rows).set_index("sembol")
    if not T.index.is_unique:
        raise KMHata(f"{pazar}: sembol tekil değil")
    T.insert(0, "pazar", pazar)
    for c in ("oran1", "oran3", "ardisik", "devralma", "raf", "likidite", "kapanis", "boy"):
        if c not in T.columns:
            T[c] = np.nan
    T["devralma"] = T["devralma"].fillna(False).astype(bool)
    # ŞART (§3)
    T["s_karar_gecerli"] = T["karar_gecerli"].fillna(False).astype(bool) & T["taranan"].fillna(False).astype(bool) & T["oran1"].notna()
    if pazar == "BIST":
        esik = T["likidite"].quantile(E["bist_likit_alt_yuzde"])
        dur["likit_esik_tl"] = float(esik)
        T["s_likit"] = T["likidite"] >= esik
        T["s_uzak_haric"] = ~T.index.isin(KM_UZAK)
        T["s_fon_haric"] = True
        B = _km_baglam_bist(T)
    else:
        fon, fkay = _km_evren_disi_abd()
        fon |= set(KM_ABD_PIYASA_ETF) | set(KM_ABD_FON_EK)
        dur["fon_kaynak"] = fkay; dur["fon_cikan"] = sorted(set(T.index) & fon)
        T["s_likit"] = (T["likidite"] >= E["abd_likit_min"]) & (T["kapanis"] >= E["abd_fiyat_min"])
        T["s_uzak_haric"] = True
        T["s_fon_haric"] = ~T.index.isin(list(fon))
        B = _km_baglam_abd(T)
    T = T.join(B)
    T["devralma_teyit"] = [KM_DEVRALMA_TEYIT.get(x, "") if pazar == "ABD" else "" for x in T.index]
    T["sart"] = T["s_karar_gecerli"] & T["s_likit"].fillna(False) & T["s_uzak_haric"] & T["s_fon_haric"]
    T["tasfiye_bayrak"] = pd.to_numeric(T.get("tasfiye_pay"), errors="coerce").fillna(0) > E["tasfiye_bayrak"] if pazar == "BIST" else False
    # SÜZGEÇ (§3)
    T["suz_devralma"] = T["sart"] & T["devralma"]
    T["suz_asiri_dar"] = T["sart"] & (T["boy"] < E["asiri_dar"])
    T["havuz"] = T["sart"] & ~T["suz_devralma"] & ~T["suz_asiri_dar"]
    # SIRALAMA (§4)
    H = T[T["havuz"]].copy()
    H["_l"] = -H["likidite"]
    H = H.sort_values(["oran1", "oran3", "_l"], kind="mergesort")
    T["liste_a_sira"] = pd.Series(np.arange(1, len(H) + 1), index=H.index).reindex(T.index)
    Ht = H.sort_values(["oran1", "oran3", "_l"], ascending=[False, False, True], kind="mergesort").head(E["ileri_n"])
    T["ters_uc_sira"] = pd.Series(np.arange(1, len(Ht) + 1), index=Ht.index).reindex(T.index)
    Bh = H[H["ardisik"] >= E["liste_b_ardisik"]].sort_values(["oran3", "oran1", "_l"], kind="mergesort")
    T["liste_b_sira"] = pd.Series(np.arange(1, len(Bh) + 1), index=Bh.index).reindex(T.index)
    T["ileri_kayit"] = np.where(T["liste_a_sira"] <= E["ileri_n"], "A_ilk20",
                                np.where(T["ters_uc_sira"].notna(), "ters_uc", np.where(T["sart"], "taban", "")))
    log_km.info("%s: evren %d, taranan %d, şart %d, devralma %d, aşırı dar %d, havuz %d, liste B adayı %d",
                pazar, len(T), int(T["taranan"].fillna(False).sum()), int(T["sart"].sum()), int(T["suz_devralma"].sum()),
                int(T["suz_asiri_dar"].sum()), int(T["havuz"].sum()), len(Bh))
    return T.reset_index(), dur


# ============================================================ 4) ÖZ DENETİM (Yahoo 1wk)
def km_yahoo_hafta(R: pd.DataFrame, n: int = 5) -> List[Dict[str, Any]]:
    """LİSTE A ilk n (her pazar): haftalık ham O/H/L/C, Yahoo interval=1wk ile karşılaştırılır."""
    out: List[Dict[str, Any]] = []
    try:
        import yfinance as yf
    except Exception as ex:
        return [{"hata": f"yfinance yok: {ex}"}]
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.liste_a_sira.notna()].sort_values("liste_a_sira").head(n)
        for _, r in A.iterrows():
            tk = r.sembol + (".IS" if pz == "BIST" else "")
            o: Dict[str, Any] = {"pazar": pz, "sembol": r.sembol, "biz": [r.hafta_O, r.hafta_H, r.hafta_L, r.hafta_C]}
            try:
                y = yf.download(tk, start="2026-11-30", end="2026-12-05", interval="1wk", auto_adjust=False,
                                progress=False, threads=False)
                if isinstance(y.columns, pd.MultiIndex):
                    y.columns = y.columns.get_level_values(0)
                y = y.dropna(subset=["Close"])
                y = y[(y.index >= "2026-11-30") & (y.index <= "2026-12-04")]
                if len(y) == 0:
                    o["durum"] = "Yahoo boş"; out.append(o); continue
                yy = [float(y["Open"].iloc[0]), float(y["High"].iloc[0]), float(y["Low"].iloc[0]), float(y["Close"].iloc[0])]
                o["yahoo"] = yy
                fark = [abs(a / b - 1) if b else np.nan for a, b in zip(o["biz"], yy)]
                o["max_fark"] = float(np.nanmax(fark))
                o["durum"] = "AYNI" if o["max_fark"] <= KM_ESIK["yahoo_tol"] else "FARKLI"
                yb = (yy[1] - yy[2]) / yy[3]
                o["boy_yahoo"] = yb; o["boy_biz_ham"] = (o["biz"][1] - o["biz"][2]) / o["biz"][3]
            except Exception as ex:
                o["durum"] = f"erişilemedi: {type(ex).__name__}: {ex}"
            out.append(o)
    return out


# ============================================================ 5) RAPOR
def _p(v: Any, nd: int = 1) -> str:
    try:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "-"
        return f"{100 * float(v):+.{nd}f}" if nd >= 0 else str(v)
    except Exception:
        return str(v)


def _x(v: Any, nd: int = 2) -> str:
    try:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return "-"
        return f"{float(v):.{nd}f}"
    except Exception:
        return str(v)


def _fiyat(v: Any) -> str:
    try:
        v = float(v)
        return f"{v:.2f}" if v >= 1 else f"{v:.4f}"
    except Exception:
        return "-"


def _baglam(r: pd.Series) -> str:
    if str(r.get("dun_puan")) == "yok":
        return "yok"
    b = r.get("dun_bayraklar")
    return f"{_x(r.get('dun_puan'), 0)} / {_x(r.get('dun_bayrak_n'), 0)} ({b})"


def _tablo(D: pd.DataFrame, sira_kol: str) -> List[str]:
    L = ["| # | Sembol | ORAN1 | ORAN3 | Ardışık | Boy % | Gövde % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | "
         "52h zirveden % | Konum26 | 8h getiri % | BB yüzdelik | Likidite (M) | Dünkü puan / bayrak | Sektör |",
         "|" + "---|" * 19]
    for _, r in D.iterrows():
        raf = "-" if r.raf is None or (isinstance(r.raf, float) and np.isnan(r.raf)) else ("RAF" if bool(r.raf) else "")
        tas = " [TASFİYE>%1]" if bool(r.get("tasfiye_bayrak", False)) else ""
        if isinstance(r.get("devralma_teyit"), str) and r.get("devralma_teyit"):
            tas += " [DEVRALMA-TEYİT]"
        L.append(f"| {int(r[sira_kol])} | {r.sembol}{tas} | {_x(r.oran1)} | {_x(r.oran3)} | {int(r.ardisik)} | {_x(100 * r.boy, 1)} | "
                 f"{_x(100 * r.govde, 1)} | {_fiyat(r.kapanis)} | {_fiyat(r.stop_aday)} | {_p(r.stop_uzak)} | {_fiyat(r.hedef10)} | {raf} | "
                 f"{_p(r.zirve52_uzak, 0)} | {_x(r.konum26)} | {_p(r.getiri8h, 1)} | {_x(r.bb_yuzdelik)} | {_x(r.likidite / 1e6, 1)} | "
                 f"{_baglam(r)} | {r.sektor} |")
    return L


def km_rapor(R: pd.DataFrame, dur: Dict[str, Dict[str, Any]], yh: List[Dict[str, Any]], rk: Dict[str, Any]) -> str:
    E = KM_ESIK
    L = [f"# HAFTALIK EN KÜÇÜK MUM TARAMASI (BIST + ABD) — karar haftası 30 Kasım – 4 Aralık 2026", "",
         f"**{KM_UYARI}**", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py ({KM_SURUM}). İş tanımı: KUCUK_MUM_IS_TANIMI_2026-12-05.md (değişmedi). "
         "Bilgi tarihi <= 4 Aralık 2026. Oranlar düzeltilmiş seriden, gösterilen fiyatlar ham.", "",
         "## ÖZET", ""]
    L.append("| Pazar | Evren | Taranan (>= 20 geçerli hafta) | Karar haftası geçerli | Şartı geçen | Devralma şüphesi | Aşırı dar | "
             "Liste A havuzu | ORAN1 ortanca | %10 dilim | %90 dilim | ORAN1 <= 0,5 | ORAN1 <= 0,7 | Ardışık >= 3 |")
    L.append("|" + "---|" * 14)
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]; H = T[T.havuz]
        q = H.oran1.quantile([0.5, 0.1, 0.9])
        L.append(f"| {pz} | {len(T)} | {int(T.taranan.fillna(False).sum())} | {int(T.s_karar_gecerli.sum())} | {int(T.sart.sum())} | "
                 f"{int(T.suz_devralma.sum())} | {int(T.suz_asiri_dar.sum())} | {len(H)} | {_x(q[0.5])} | {_x(q[0.1])} | {_x(q[0.9])} | "
                 f"{int((H.oran1 <= 0.5).sum())} | {int((H.oran1 <= 0.7).sum())} | {int((H.ardisik >= 3).sum())} |")
    L += ["", "Şart: BIST karar haftası geçerli + 20 gün medyan işlem değeri evrenin alt %20'si dışında "
          f"(eşik {dur['BIST'].get('likit_esik_tl', np.nan) / 1e6:.1f} M TL) + Uzak listesi hariç; ABD karar haftası geçerli + 20 gün "
          "medyan işlem değeri >= 5 M$ + kapanış >= 2 $ + fon hariç. ORAN dağılımı Liste A havuzunda (şart + süzgeç temiz).", ""]
    L += ["### RKLB bilinen cevap sınaması (koşudan önce `test`)", "",
          "| Hafta | Beklenen boy / oran | Bulunan boy / oran | Sonuç |", "|---|---|---|---|"]
    for x in rk.get("satir", []):
        L.append(f"| {x['hafta']} | {_x(100 * x['boy_bek'], 1)} % / {_x(x['oran_bek'])} | {_x(100 * x['boy'], 1)} % / {_x(x['oran'])} | "
                 f"{'TUTTU' if x['ok'] else 'TUTMADI'} |")
    L.append("")
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.liste_a_sira.notna()].sort_values("liste_a_sira").head(E["liste_a_n"])
        L += [f"## LİSTE A {pz} — ORAN1 en küçük {E['liste_a_n']}", ""] + _tablo(A, "liste_a_sira") + [""]
    for pz in ("BIST", "ABD"):
        B = R[(R.pazar == pz) & R.liste_b_sira.notna()].sort_values("liste_b_sira").head(E["liste_b_n"])
        L += [f"## LİSTE B {pz} — ARDIŞIK >= 3, ORAN3 en küçük {E['liste_b_n']} (bilgi; RKLB dairesine en yakın görüntü)", ""]
        L += (_tablo(B, "liste_b_sira") if len(B) else ["(ardışık >= 3 olan hisse yok)"]) + [""]
    L += ["Sütunlar: ORAN1 = karar haftası boyu / önceki 26 geçerli haftanın boy ortancası; ORAN3 = son 3 geçerli hafta boy ortalaması / "
          "aynı normal; Boy = (H - L) / C; Stop adayı = son 4 geçerli haftanın en düşük Low'u x 0,98 (ham); RAF = kapanış > 50 haftalık "
          "ortalama VE ortalama 8 hafta öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer "
          "(0 dip, 1 tepe); BB yüzdelik = günlük 20/2 Bollinger genişliğinin son 250 gündeki sırası (küçük = dar); Likidite = 20 gün "
          "medyan işlem değeri (BIST M TL, ABD M$); Dünkü puan / bayrak = dünkü TARAMA v2 profil puanı (0-8) / kırmızı bayrak sayısı "
          "(adlar); 'yok' = dünkü taramada yok (ABD'de 5 mlr $ üstü ya da dünkü süzgeç dışı).", ""]
    L += ["## SÜZGECE TAKILANLAR", ""]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        dv = T[T.suz_devralma].sort_values("oran1"); ad = T[T.suz_asiri_dar & ~T.suz_devralma].sort_values("oran1")
        L.append(f"- {pz} devralma şüphesi: {len(dv)}; ilk 15: " +
                 (", ".join(f"{r.sembol} (oran1 {_x(r.oran1)}; {r.devralma_not})" for _, r in dv.head(15).iterrows()) or "yok") + ".")
        L.append(f"- {pz} aşırı dar (boy < %1, devralma dışı): {len(ad)}; ilk 15: " +
                 (", ".join(f"{r.sembol} (boy {_x(100 * r.boy, 2)} %)" for _, r in ad.head(15).iterrows()) or "yok") + ".")
    L += ["", "## ÖZ DENETİM — Yahoo interval=1wk karşılaştırması (Liste A ilk 5, her pazar)", "",
          "| Pazar | Sembol | Bizim O / H / L / C | Yahoo O / H / L / C | En büyük fark | Sonuç |", "|---|---|---|---|---|---|"]
    for o in yh:
        if "sembol" not in o:
            L.append(f"| - | - | - | - | - | {o.get('hata')} |"); continue
        L.append(f"| {o['pazar']} | {o['sembol']} | {' / '.join(_fiyat(v) for v in o['biz'])} | "
                 f"{' / '.join(_fiyat(v) for v in o.get('yahoo', [])) or '-'} | {_p(o.get('max_fark'), 2)} | {o.get('durum')} |")
    L += ["", "## VERİ NOTU", ""]
    for pz in ("BIST", "ABD"):
        d = dur[pz]
        L.append(f"- {pz}: dosya {os.path.relpath(d['dosya'], SCR_KM)} (scratchpad); sembol {d['sembol']}; evren kaynağı: {d['evren_kaynak']}; "
                 f"4 Aralık sonrası atılan bar {d['gelecek_bar_atilan']}; NaN satır atılan {d['nan_satir_atilan']}; "
                 f"veride olmayan evren sembolü {len(d.get('veride_yok', []))} ({', '.join(d.get('veride_yok', [])[:10])}).")
    da = dur["ABD"]
    L.append(f"- ABD fon / ETF listesi: {da.get('fon_kaynak')} + piyasa vekili ETF'ler {KM_ABD_PIYASA_ETF}; veride bulunup çıkarılan: "
             f"{', '.join(da.get('fon_cikan', [])) or 'yok'}. Hazır set SEC'te geliri olan şirketlerden kurulduğu için fonlar zaten büyük "
             "ölçüde dışarıdadır.")
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        L.append(f"- {pz}: < 20 geçerli hafta yüzünden taranmayan {int((~T.taranan.fillna(False).astype(bool)).sum())}; karar haftası "
                 f"geçersiz (eksik gün / kilitli / hacimsiz gün) {int((T.taranan.fillna(False).astype(bool) & ~T.karar_gecerli.fillna(False).astype(bool)).sum())}; "
                 f"son 150 günde tek gün |getiri| >= %40 (bilgi, sicrama40) {int(T.sicrama40.fillna(False).astype(bool).sum())}.")
    L.append("- Hayatta kalma: evren bugünün listesi; tarama olduğu için sonuç ölçülmez, yanlılık yorumu yapılmaz.")
    L.append("- İleri test kaydı (§6) csv'de: ileri_kayit = A_ilk20 / ters_uc / taban; giriş 7 Aralık açılışı, stop = stop_aday, hedef +%10, "
             "40 işlem günü (ana model IK_ILERI'ye yazar).")
    return "\n".join(L) + "\n"


# ============================================================ 6) TEST
def _km_sentetik(n_hafta: int = 80, seed: int = 0, ara: float = 0.04) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range(end="2026-12-04", periods=n_hafta * 5)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(gun))))
    h = c * (1 + rng.uniform(0.3, 1.0, len(gun)) * ara / 2)
    l = c * (1 - rng.uniform(0.3, 1.0, len(gun)) * ara / 2)
    o = l + (h - l) * rng.uniform(0.2, 0.8, len(gun))
    return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Adj Close": c,
                         "Volume": rng.integers(1e5, 1e6, len(gun)).astype(float)}, index=gun)


def km_rklb() -> Dict[str, Any]:
    F, _ = km_veri_yukle("ABD") if "RKLB" not in _RKLB_ONBELLEK else (_RKLB_ONBELLEK, None)
    d = F.get("RKLB")
    if d is None:
        try:
            import yfinance as yf
            d = yf.download("RKLB", start="2024-06-01", end="2026-12-05", auto_adjust=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d.to_pickle(os.path.join(KM_YOL["kucuk"], "rklb_gunluk.pkl"))
        except Exception as ex:
            raise KMHata(f"RKLB verisi yok ve indirilemedi: {ex}") from ex
    w = km_haftalik(d)
    out = {"satir": [], "gecti": True}
    for pzt, boy_b, oran_b in KM_ESIK["rklb"]:
        p = pd.Period(pzt, freq="W-FRI")
        b, o = float(w.loc[p, "boy"]), float(w.loc[p, "oran"])
        ok = abs(b - boy_b) <= KM_ESIK["rklb_tol_boy"] and abs(o - oran_b) <= KM_ESIK["rklb_tol_oran"]
        out["satir"].append({"hafta": pzt, "boy": b, "oran": o, "boy_bek": boy_b, "oran_bek": oran_b, "ok": bool(ok),
                             "gecerli": bool(w.loc[p, "gecerli"])})
        out["gecti"] &= bool(ok)
    return out


_RKLB_ONBELLEK: Dict[str, pd.DataFrame] = {}


def km_test() -> Dict[str, Any]:
    sonuc: Dict[str, Any] = {}
    # T1 gömülü küçük mum: son 3 hafta aralığı 1/5'e iner -> oran1 < 0,5 ve ardışık >= 3
    d = _km_sentetik()
    son15 = d.index[-15:]
    c = d.loc[son15, "Close"]
    d.loc[son15, "High"] = c * 1.002; d.loc[son15, "Low"] = c * 0.998; d.loc[son15, "Open"] = c
    o = km_olcu("SENT", d)
    sonuc["T1_gomulu_kucuk"] = bool(o["oran1"] < 0.5 and o["ardisik"] >= 3)
    o0 = km_olcu("SENT0", _km_sentetik(seed=1))
    sonuc["T1b_normal_seri_orta"] = bool(0.6 < o0["oran1"] < 1.6 and o0["ardisik"] <= 2)
    # T2 kilitli günlü hafta (H = L) ve 3 günlük hafta geçersiz
    d2 = _km_sentetik(seed=2)
    g = d2.index[-3]; d2.loc[g, "High"] = d2.loc[g, "Low"] = d2.loc[g, "Close"]
    w2 = km_haftalik(d2)
    sonuc["T2_kilitli_gecersiz"] = bool(not w2.iloc[-1]["gecerli"])
    d3 = _km_sentetik(seed=3)
    d3 = d3.drop(d3.index[-2:])           # son hafta 3 gün
    w3 = km_haftalik(d3)
    sonuc["T2b_3gun_gecersiz"] = bool(not w3.iloc[-1]["gecerli"])
    d4 = _km_sentetik(seed=4); g = d4.index[-2]; d4.loc[g, "Volume"] = 0
    sonuc["T2c_hacimsiz_gecersiz"] = bool(not km_haftalik(d4).iloc[-1]["gecerli"])
    # T3 devralma: -40. günde +%30 sıçrama, sonra fiyat yapışık; karşı örnek: sıçrama + normal oynaklık
    d5 = _km_sentetik(seed=5, ara=0.04)
    i = len(d5) - 40
    base = d5["Close"].iloc[i - 1] * 1.30
    yap = base * (1 + np.random.default_rng(9).normal(0, 0.0005, 40))
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d5.iloc[i:, d5.columns.get_loc(k)] = yap * {"Open": 1.0, "High": 1.001, "Low": 0.999, "Close": 1.0, "Adj Close": 1.0}[k]
    sonuc["T3_devralma_suzulur"] = bool(km_devralma(d5)[0])
    d6 = _km_sentetik(seed=6)
    i = len(d6) - 40
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d6.iloc[i:, d6.columns.get_loc(k)] *= 1.30
    sonuc["T3b_sicrama_normal_oynaklik_suzulmez"] = bool(not km_devralma(d6)[0])
    # T4 aşırı dar: son hafta fiyat sabit (+-%0,2) -> boy < %1 (süzgeç ölçüsü); T1 serisi (fiyat haftada yürüyor) >= %1 kalmalı
    d7 = _km_sentetik(seed=7)
    s5 = d7.index[-5:]; c0 = float(d7["Close"].iloc[-6])
    d7.loc[s5, ["Open", "Close", "Adj Close"]] = c0; d7.loc[s5, "High"] = c0 * 1.002; d7.loc[s5, "Low"] = c0 * 0.998
    o7 = km_olcu("SENT7", d7)
    sonuc["T4_asiri_dar_olcu"] = bool(o7["boy"] < KM_ESIK["asiri_dar"] and o["boy"] >= KM_ESIK["asiri_dar"])
    # T5 e-posta sızıntı kapısı
    try:
        km_sizinti_kapisi("x ornek" + "@" + "alan.com y", "test"); sonuc["T5_eposta_kapisi"] = False
    except KMHata:
        sonuc["T5_eposta_kapisi"] = True
    # T6 RKLB bilinen cevap
    rk = km_rklb()
    sonuc["T6_rklb"] = rk["gecti"]
    for x in rk["satir"]:
        log_km.info("RKLB %s: boy %.3f (bek %.3f) oran %.2f (bek %.2f) geçerli=%s -> %s", x["hafta"], x["boy"], x["boy_bek"],
                    x["oran"], x["oran_bek"], x["gecerli"], "TUTTU" if x["ok"] else "TUTMADI")
    json.dump(rk, open(os.path.join(KM_YOL["kucuk"], "rklb_sinama.json"), "w"), indent=1)
    for k, v in sonuc.items():
        log_km.info("test %s: %s", k, "GEÇTİ" if v else "KALDI")
    sonuc["hepsi"] = all(v for k, v in sonuc.items())
    json.dump(sonuc, open(os.path.join(KM_YOL["kucuk"], "test_sonuc.json"), "w"), indent=1)
    if not sonuc["hepsi"]:
        raise KMHata(f"test KALDI: {[k for k, v in sonuc.items() if not v]}")
    log_km.info("bütün testler geçti")
    return sonuc


# ============================================================ 7) KOŞU
def km_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit"])     # KONTROL LİSTESİ eksik / HAYIR ise başlamaz
    log_km.info("kontrol kapısı açık (%d madde)", kap["n"])
    tj = os.path.join(KM_YOL["kucuk"], "test_sonuc.json")
    if not (os.path.exists(tj) and json.load(open(tj)).get("hepsi")):
        raise KMHata("önce `test` geçmeli (RKLB bilinen cevap dahil); kos koşulmadı")
    rk = json.load(open(os.path.join(KM_YOL["kucuk"], "rklb_sinama.json")))
    parca, dur = [], {}
    for pz in ("BIST", "ABD"):
        T, d = km_pazar(pz)
        parca.append(T); dur[pz] = d
    R = pd.concat(parca, ignore_index=True)
    sira = ["sembol", "pazar", "oran1", "oran3", "ardisik", "boy", "stop_aday", "kapanis", "raf", "liste_a_sira", "ters_uc_sira", "sart",
            "liste_b_sira", "ileri_kayit", "havuz", "suz_devralma", "suz_asiri_dar", "devralma_not", "stop_uzak", "hedef10", "normal",
            "govde", "alt_fitil", "ust_fitil", "hafta_O", "hafta_H", "hafta_L", "hafta_C", "hafta_gun", "hafta_gecerli_gun",
            "zirve52_uzak", "konum26", "c_ma50", "ma50_egim8", "bb_genislik", "bb_yuzdelik", "getiri8h", "likidite",
            "dun_puan", "dun_bayrak_n", "dun_bayraklar", "sektor_ust_ort50", "bilanco_tepki", "geri_alim_60g", "tasfiye_pay",
            "tasfiye_bayrak", "pd_usd", "sektor", "taranan", "karar_var", "karar_gecerli", "n_gecerli_hafta", "s_karar_gecerli",
            "s_likit", "s_uzak_haric", "s_fon_haric", "sicrama40", "devralma", "devralma_teyit", "std20_oran", "max_sicrama120", "max_sicrama120_gun", "son_bar", "n_bar", "hata"]
    R = R[[c for c in sira if c in R.columns] + [c for c in R.columns if c not in sira]]
    yh = km_yahoo_hafta(R)
    json.dump({"yahoo": yh, "dur": dur}, open(KM_YOL["oz"], "w"), default=str, indent=1)
    metin = R.to_csv(index=False)
    _km_yaz(KM_YOL["csv"], metin)
    R.to_pickle(os.path.join(KM_YOL["kucuk"], "R.pkl"))
    _km_yaz(KM_YOL["rapor_govde"], km_rapor(R, dur, yh, rk))
    km_rapor_birlestir()
    log_km.info("csv %s (%d satır)", KM_YOL["csv"], len(R))


def km_rapor_birlestir() -> None:
    g = open(KM_YOL["rapor_govde"], encoding="utf-8").read()
    ek = open(KM_YOL["rapor_ek"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek"]) else \
        "\n## KONTROL LİSTESİ\n\n(ek bölüm henüz yazılmadı)\n\n## HATA\n\n(ek bölüm henüz yazılmadı)\n"
    _km_yaz(KM_YOL["rapor"], g + "\n" + ek)
    log_km.info("rapor %s", KM_YOL["rapor"])


def _cakisma_kontrol_km(_once=_CK_ONCE_KM, _dosya="kucuk_mum_haftalik.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_KM", "_CK_KAYIT", "_cakisma_kontrol_km", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "re", "argparse", "traceback", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_km()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KM_SURUM)
    ap.add_argument("komut", choices=["test", "kos", "rapor"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            km_test()
        elif a.komut == "kos":
            km_kos()
        else:
            km_rapor_birlestir()
    except Exception as ex:
        log_km.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
