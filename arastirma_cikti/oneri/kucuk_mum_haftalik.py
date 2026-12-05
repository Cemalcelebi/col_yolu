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
    # ---- v2 BÖLGE
    "onkayit_bolge": os.path.join(SCR_KM, "kucuk", "ONKAYIT_BOLGE.md"),
    "test_bolge": os.path.join(SCR_KM, "kucuk", "test_bolge.json"),
    "tehol": os.path.join(SCR_KM, "kucuk", "tehol_gunluk.pkl"),
    "levha": os.path.join(SCR_KM, "kucuk", "levha"),
    "R_bolge": os.path.join(SCR_KM, "kucuk", "R_bolge.pkl"),
    "meta_bolge": os.path.join(SCR_KM, "kucuk", "bolge_meta.json"),
    "teyit_bolge": os.path.join(SCR_KM, "kucuk", "bolge_teyit.json"),
    "rapor_ek_bolge": os.path.join(SCR_KM, "kucuk", "bolge_rapor_ek.md"),
    "rapor_bolge": os.path.join(CIKTI_KM, "KUCUK_MUM_BOLGE_2026-12-05.md"),
    "csv_bolge": os.path.join(CIKTI_KM, "kucuk_mum_bolge_2026-12-05.csv"),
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
    # ---- v2 BÖLGE (KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md §2-§5 + ONKAYIT_BOLGE.md B1-B19; ayrı anahtarlar, v1'e dokunmaz)
    "b_pencere": 4, "b_takvim": 6,                # pencere = son 4 geçerli hafta, son 6 takvim haftası içinde
    "b_normal_n": 26, "b_normal_min": 20,         # NORMAL_B = pencereden önceki 26 geçerli hafta boy ortancası (>= 20)
    "b_p_kucuk": 0.75, "b_say_min": 3, "b_max": 1.50, "b_kutu": 1.50,
    "b_devr_gun": 250, "b_devr_sicrama": 0.08, "b_devr_sonra_min": 5, "b_devr_once": 60, "b_devr_once_min": 20,
    "b_devr_esik": 0.35, "b_devr_yedek": 0.50,    # tek izinli yedek eşik 0,50 (§3)
    "b_devr_suphe": ["BILL", "SYNA", "QGEN", "VRNS", "MG", "SGRY", "RXO", "FULC"], "b_devr_suphe_min": 7,
    "b_devr_temiz": ["PGY", "SSRM", "KTB", "LOGI", "PRDO", "RGEN", "RKLB", "LMB", "DCTH"],
    "b_kal_tol": 0.05,
    "b_kal": [  # (örnek, pazar, hafta cuma, K4_SAY, K4_MED, K4_MAX, KUTU4, BÖLGE) iş tanımı §2 kalibrasyon tablosu
        ("RKLB", "ABD", "2026-03-13", 3, 0.66, 0.98, 1.08, True), ("RKLB", "ABD", "2026-03-20", 3, 0.67, 0.97, 1.15, True),
        ("RKLB", "ABD", "2026-03-27", 2, 0.82, 1.28, 1.59, False), ("TEHOL", "BIST", "2024-11-22", 3, 0.62, 1.11, 1.08, True),
        ("TEHOL", "BIST", "2024-12-06", 4, 0.58, 0.71, 0.85, True), ("TEHOL", "BIST", "2024-12-13", 4, 0.53, 0.72, 0.82, True),
        ("TEHOL", "BIST", "2024-12-20", 3, 0.64, 2.58, 2.88, False), ("OZYSR", "BIST", "2026-12-04", 2, 0.68, 1.48, 1.41, False)],
    "b_rapor_n": 30, "b_yakin_n": 15, "b_bitti_yakin_n": 10, "b_levha_bolge": 24, "b_levha_yakin": 6, "b_oz_n": 10,
    "b_gecmis_hafta": 26, "b_levha_hafta": 52, "b_bb_hafta": 20,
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


# ============================================================ 8) v2 — HAFTALIK KÜÇÜK MUM BÖLGESİ (4 haftalık pencere)
# İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md; okumalar: <SCR>/kucuk/ONKAYIT_BOLGE.md (B1-B19).
# TARAMA: sonrası getirisi hesaplanmaz (geçmiş sıklık dahil); hüküm yok. v1 fonksiyonları yalnız çağrılır, değiştirilmez.
KM_UYARI_B = ("ÖLÇÜLMÜŞ SİNYAL DEĞİL; ADAY LİSTESİ. Küçük mum yön söylemez. Hiçbir satır 'al' ya da öneri değildir; "
              "karar Cemal'indir.")


def km_bolge_olcu(w: pd.DataFrame, kh: pd.Period) -> Dict[str, Any]:
    """B2-B6: karar haftası kh için 4 haftalık pencere ölçüleri (w = km_haftalik çıktısı; yalnız kh ve öncesi kullanılır)."""
    E = KM_ESIK
    o: Dict[str, Any] = {"b_olcu": False, "b_neden": ""}
    if kh not in w.index or not bool(w.loc[kh, "gecerli"]):
        o["b_neden"] = "karar_gecersiz"; return o
    gv = w[w["gecerli"] & (w.index <= kh)]
    pen = gv.tail(E["b_pencere"])
    if len(pen) < E["b_pencere"] or pen.index[0] < kh - (E["b_takvim"] - 1):
        o["b_neden"] = "pencere_yok"; return o
    once = gv[gv.index < pen.index[0]].tail(E["b_normal_n"])
    if len(once) < E["b_normal_min"]:
        o["b_neden"] = "normal_yok"; return o
    nb = float(once["boy"].median())
    if not (nb > 0):
        o["b_neden"] = "normal_sifir"; return o
    p = (pen["boy"] / nb).to_numpy(dtype=float)
    kutu = float((pen["H"].max() - pen["L"].min()) / pen["C"].iloc[-1] / nb)
    say = int((p <= E["b_p_kucuk"]).sum())
    o.update(b_olcu=True, normal_b=nb, k4_say=say, k4_med=float(np.median(p)), k4_max=float(p.max()), kutu4=kutu,
             p1=float(p[0]), p2=float(p[1]), p3=float(p[2]), p4=float(p[3]),
             pencere_bas=pen.index[0].start_time.date().isoformat(), pencere_son=kh.end_time.date().isoformat(),
             pencere_takvim=int((kh - pen.index[0]).n + 1), b_boy=float(pen["boy"].iloc[-1]),
             stop_aday_b=float(pen["Lh"].min() * E["stop_carpan"]),
             net4h=float(pen["C"].iloc[-1] / pen["O"].iloc[0] - 1) if pen["O"].iloc[0] > 0 else np.nan)
    o["bolge_olcu"] = bool(say >= E["b_say_min"] and o["k4_max"] <= E["b_max"] and kutu <= E["b_kutu"])
    o["yakin_olcu"] = bool((not o["bolge_olcu"]) and o["p3"] <= E["b_p_kucuk"] and o["p4"] <= E["b_p_kucuk"]
                           and o["k4_max"] <= E["b_max"])
    o["yakin_ort"] = (o["p3"] + o["p4"]) / 2
    return o


def km_devralma_b(d: pd.DataFrame, esik: float) -> Dict[str, Any]:
    """B9 (§3 v2 yazımı): son 250 getiride |r| >= %8 SON gün J; ORAN_S = std(J sonrası) / std(J öncesi 60); ŞÜPHE = ORAN_S < esik."""
    E = KM_ESIK
    r = d["Adj Close"].pct_change().iloc[1:]
    son = r.tail(E["b_devr_gun"]).dropna()
    o: Dict[str, Any] = {"suphe_b": False, "oran_s": np.nan, "devr_j": "", "devr_j_r": np.nan, "devr_not": "J yok"}
    J = son[son.abs() >= E["b_devr_sicrama"]]
    if not len(J):
        return o
    jg = J.index[-1]; ji = r.index.get_loc(jg)
    sonra = r.iloc[ji + 1:].dropna(); once = r.iloc[max(0, ji - E["b_devr_once"]):ji].dropna()
    o.update(devr_j=jg.date().isoformat(), devr_j_r=float(r.iloc[ji]))
    if len(sonra) < E["b_devr_sonra_min"]:
        o["devr_not"] = f"J çok yeni ({len(sonra)} getiri)"; return o
    if len(once) < E["b_devr_once_min"]:
        o["devr_not"] = f"J öncesi kısa ({len(once)} getiri)"; return o
    so, on = float(sonra.std(ddof=1)), float(once.std(ddof=1))
    if not on > 0:
        o["devr_not"] = "J öncesi std 0"; return o
    o["oran_s"] = so / on
    o["suphe_b"] = bool(o["oran_s"] < esik)
    o["devr_not"] = f"J {o['devr_j']} {o['devr_j_r']:+.1%}; ORAN_S {o['oran_s']:.2f}"
    return o


def _km_kes(d: pd.DataFrame, cuma: Any) -> pd.DataFrame:
    return d[d.index <= pd.Timestamp(cuma)]


def km_bolge_kalibrasyon(FA: Dict[str, pd.DataFrame], FB: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """§2 kalibrasyon: 8 satır; K4_SAY birebir, K4_MAX / KUTU4 +-0,05; BÖLGE kararı ayrıca."""
    E = KM_ESIK
    teh = None
    if os.path.exists(KM_YOL["tehol"]):
        teh = pd.read_pickle(KM_YOL["tehol"])
        if isinstance(teh.columns, pd.MultiIndex):
            teh.columns = teh.columns.get_level_values(0)
        teh.index = pd.to_datetime(teh.index).tz_localize(None) if getattr(pd.to_datetime(teh.index), "tz", None) else pd.to_datetime(teh.index)
        teh = teh.dropna(subset=["Open", "High", "Low", "Close", "Adj Close", "Volume"])
    out: Dict[str, Any] = {"satir": [], "sayi_tuttu": True, "karar_tuttu": True}
    for ad, pz, cuma, say_b, med_b, max_b, kutu_b, bol_b in E["b_kal"]:
        if ad == "TEHOL" and pd.Timestamp(cuma) < pd.Timestamp("2025-06-01"):
            d, kay = teh, "yfinance TEHOL.IS (tehol_gunluk.pkl)"
        else:
            d, kay = (FA if pz == "ABD" else FB).get(ad), "hazır set"
        if d is None:
            raise KMHata(f"kalibrasyon verisi yok: {ad} {cuma}")
        m = km_bolge_olcu(km_haftalik(_km_kes(d, cuma)), pd.Period(cuma, freq="W-FRI"))
        if not m["b_olcu"]:
            raise KMHata(f"kalibrasyon ölçülemedi: {ad} {cuma} ({m['b_neden']})")
        ok_say = m["k4_say"] == say_b
        ok_sayi = ok_say and abs(m["k4_max"] - max_b) <= E["b_kal_tol"] and abs(m["kutu4"] - kutu_b) <= E["b_kal_tol"]
        ok_karar = m["bolge_olcu"] == bol_b
        out["satir"].append({"ornek": ad, "cuma": cuma, "kaynak": kay, "k4_say": m["k4_say"], "k4_med": m["k4_med"], "k4_max": m["k4_max"],
                             "kutu4": m["kutu4"], "bolge": m["bolge_olcu"], "bek": [say_b, med_b, max_b, kutu_b, bol_b],
                             "p": [m["p1"], m["p2"], m["p3"], m["p4"]], "normal_b": m["normal_b"], "pencere_bas": m["pencere_bas"],
                             "sayi_ok": bool(ok_sayi), "karar_ok": bool(ok_karar)})
        out["sayi_tuttu"] &= bool(ok_sayi); out["karar_tuttu"] &= bool(ok_karar)
        log_km.info("KAL %s %s: SAY %d (bek %d) MED %.2f (%.2f) MAX %.2f (%.2f) KUTU4 %.2f (%.2f) BÖLGE %s (%s) -> sayı %s karar %s",
                    ad, cuma, m["k4_say"], say_b, m["k4_med"], med_b, m["k4_max"], max_b, m["kutu4"], kutu_b, m["bolge_olcu"], bol_b,
                    "TUTTU" if ok_sayi else "TUTMADI", "TUTTU" if ok_karar else "TUTMADI")
    return out


def km_devralma_sinama(FA: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """§3 bilinen örnek sınaması: 0,35; tutmazsa tek yedek 0,50; o da tutmazsa 0,35 + SAPMA."""
    E = KM_ESIK
    out: Dict[str, Any] = {"deneme": []}
    for esik in (E["b_devr_esik"], E["b_devr_yedek"]):
        sat = {s: km_devralma_b(FA[s], esik) for s in E["b_devr_suphe"] + E["b_devr_temiz"] if s in FA}
        eksik = [s for s in E["b_devr_suphe"] + E["b_devr_temiz"] if s not in FA]
        n_s = sum(sat[s]["suphe_b"] for s in E["b_devr_suphe"] if s in sat)
        yanlis = [s for s in E["b_devr_temiz"] if s in sat and sat[s]["suphe_b"]]
        ok = (n_s >= E["b_devr_suphe_min"]) and not yanlis and not eksik
        out["deneme"].append({"esik": esik, "suphe_yakalanan": n_s, "temiz_yanlis": yanlis, "eksik": eksik, "tuttu": bool(ok),
                              "satir": {s: {k: v for k, v in x.items()} for s, x in sat.items()}})
        log_km.info("DEVRALMA sınaması eşik %.2f: şüpheli %d/%d yakalandı, temizde yanlış %s -> %s", esik, n_s,
                    len(E["b_devr_suphe"]), yanlis or "yok", "TUTTU" if ok else "TUTMADI")
        if ok:
            out.update(esik=esik, tuttu=True, sapma=""); return out
    out.update(esik=E["b_devr_esik"], tuttu=False,
               sapma="SAPMA: 0,35 ve 0,50 bilinen örnek sınamasını tutmadı; kural yazıldığı gibi 0,35 ile koşuldu")
    return out


def km_bolge_test() -> Dict[str, Any]:
    """v2 testleri: sentetik + §2 kalibrasyon + §3 bilinen örnek. Sonuç test_bolge.json; v1 test_sonuc.json'a dokunmaz."""
    E = KM_ESIK
    s: Dict[str, Any] = {}
    # S1 gömülü 4 haftalık küçük mum bölgesi -> BÖLGE; S2 penceredeki tek büyük mum -> BÖLGE değil
    d = _km_sentetik(seed=11)
    son20 = d.index[-20:]; c0 = float(d["Close"].iloc[-21])
    yol = c0 * (1 + np.random.default_rng(3).normal(0, 0.001, 20))
    d.loc[son20, ["Open", "Close", "Adj Close"]] = np.c_[yol, yol, yol]
    d.loc[son20, "High"] = yol * 1.004; d.loc[son20, "Low"] = yol * 0.996
    m1 = km_bolge_olcu(km_haftalik(d), E["karar_hafta"])
    s["S1_gomulu_bolge"] = bool(m1["b_olcu"] and m1["bolge_olcu"] and m1["k4_say"] == 4)
    d2 = d.copy(); g = d2.index[-8]
    d2.loc[g, "High"] = d2.loc[g, "Close"] * 1.15
    m2 = km_bolge_olcu(km_haftalik(d2), E["karar_hafta"])
    s["S2_buyuk_mum_bolge_degil"] = bool(m2["b_olcu"] and not m2["bolge_olcu"])
    # S3 penceredeki kilitli günlü hafta atlanır (pencere 5 takvim haftasına yayılır), 3 geçersiz hafta -> pencere_yok
    d3 = d.copy(); g = d3.index[-7]; d3.loc[g, "High"] = d3.loc[g, "Low"] = d3.loc[g, "Close"]
    m3 = km_bolge_olcu(km_haftalik(d3), E["karar_hafta"])
    d4 = d.copy()
    for k in (-7, -12, -17):
        g = d4.index[k]; d4.loc[g, "Volume"] = 0
    m4 = km_bolge_olcu(km_haftalik(d4), E["karar_hafta"])
    s["S3_gecersiz_hafta_atlanir"] = bool(m3["b_olcu"] and m3["pencere_takvim"] == 5 and m4["b_neden"] == "pencere_yok")
    # S4 devralma v2: sıçrama + yapışık fiyat şüpheli; sıçrama + normal oynaklık değil
    d5 = _km_sentetik(seed=5); i = len(d5) - 30
    yap = d5["Close"].iloc[i - 1] * 1.10 * (1 + np.random.default_rng(9).normal(0, 0.0008, 30))
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d5.iloc[i:, d5.columns.get_loc(k)] = yap
    d6 = _km_sentetik(seed=6); i = len(d6) - 30
    for k in ("Open", "High", "Low", "Close", "Adj Close"):
        d6.iloc[i:, d6.columns.get_loc(k)] *= 1.10
    s["S4_devralma_v2"] = bool(km_devralma_b(d5, E["b_devr_esik"])["suphe_b"] and not km_devralma_b(d6, E["b_devr_esik"])["suphe_b"])
    FA, _ = km_veri_yukle("ABD"); FB, _ = km_veri_yukle("BIST")
    kal = km_bolge_kalibrasyon(FA, FB)
    dv = km_devralma_sinama(FA)
    s["S5_kalibrasyon_sayi"] = kal["sayi_tuttu"]
    s["S6_kalibrasyon_karar"] = kal["karar_tuttu"]
    s["S7_devralma_bilinen"] = dv["tuttu"]
    for k, v in s.items():
        log_km.info("test v2 %s: %s", k, "GEÇTİ" if v else "KALDI")
    # 'bolge' koşma izni: sentetikler + kalibrasyonda BÖLGE kararı 8/8 (sayılar tutmasa da HATA'ya yazılarak) ; devralma eşiği seçilmiş
    s["bolge_izin"] = bool(all(s[k] for k in ("S1_gomulu_bolge", "S2_buyuk_mum_bolge_degil", "S3_gecersiz_hafta_atlanir",
                                               "S4_devralma_v2", "S6_kalibrasyon_karar")))
    s["devr_esik"] = dv["esik"]; s["devr_sapma"] = dv["sapma"]
    s["kalibrasyon"] = kal; s["devralma"] = dv
    s["iş_tanımı_sha256"] = _km_sha(os.path.join(CIKTI_KM, "KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md"))
    s["zaman_utc"] = pd.Timestamp.now(tz="UTC").isoformat()
    json.dump(s, open(KM_YOL["test_bolge"], "w"), indent=1, default=str)
    if not s["bolge_izin"]:
        raise KMHata(f"test v2 KALDI; bolge koşmaz: {[k for k, v in s.items() if v is False]}")
    log_km.info("test v2: bolge izni VAR (devralma eşiği %.2f)", s["devr_esik"])
    return s


def _km_sha(yol: str) -> str:
    import hashlib
    return hashlib.sha256(open(yol, "rb").read()).hexdigest()


def km_bolge_hisse(s: str, d: pd.DataFrame, esik: float, haftalar: List[pd.Period]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Bir hisse: karar haftası v2 ölçüleri + süzgeç; geçmiş sıklık için her karar haftasında (yalnız o cumaya kadar bar) ölçü."""
    E = KM_ESIK
    w = km_haftalik(d)
    o = {"sembol": s}
    o.update(km_bolge_olcu(w, E["karar_hafta"]))
    o.update(km_devralma_b(d, esik))
    gec: List[Dict[str, Any]] = []
    for kh in haftalar:
        cuma = kh.end_time.normalize()
        ds = d[d.index <= cuma]
        if not len(ds):
            gec.append({"sembol": s, "hafta": str(kh), "olcu": False, "neden": "veri_yok"}); continue
        m = km_bolge_olcu(w[w.index <= kh], kh)
        x = {"sembol": s, "hafta": str(kh), "olcu": m["b_olcu"], "neden": m["b_neden"], "bolge": m.get("bolge_olcu", False)}
        # likidite bütün veri olan hisselerde (BIST alt %20 eşiği v1 gibi evrenin tamamından; düzeltme: ilk koşuda yalnız ölçülebilirlerden)
        gd = ds[(ds["Volume"] > 0) & (ds["High"] > ds["Low"])]
        x["likidite"] = float((gd["Close"] * gd["Volume"]).tail(E["likit_gun"]).median()) if len(gd) else np.nan
        x["kapanis"] = float(ds["Close"].iloc[-1])
        if m["b_olcu"]:
            x["dar"] = bool(m["b_boy"] < E["asiri_dar"])
            x["suphe"] = bool(km_devralma_b(ds, esik)["suphe_b"]) if m["bolge_olcu"] else False
        gec.append(x)
    return o, gec


def km_bolge_pazar(pazar: str, esik: float) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame, Dict[str, pd.DataFrame]]:
    """v1 km_pazar (yalnız bellekte; şart ve bağlam sütunları) + v2 ölçüleri + süzgeç + listeler + geçmiş sıklık satırları."""
    E = KM_ESIK
    T, dur = km_pazar(pazar)
    F, _ = km_veri_yukle(pazar)
    kh = E["karar_hafta"]
    haftalar = [kh - i for i in range(E["b_gecmis_hafta"] - 1, -1, -1)]
    rows, G = [], []
    for s in T["sembol"]:
        if s not in F:
            continue
        try:
            o, g = km_bolge_hisse(s, F[s], esik, haftalar)
            rows.append(o); G.extend(g)
        except Exception as ex:
            log_km.warning("%s %s v2 ölçülemedi: %s", pazar, s, ex)
            rows.append({"sembol": s, "b_olcu": False, "b_neden": f"hata {type(ex).__name__}: {ex}"})
    V = pd.DataFrame(rows)
    T = T.merge(V, on="sembol", how="left")
    T["b_olcu"] = T["b_olcu"].fillna(False).astype(bool)
    T["b_neden"] = np.where(T["sembol"].isin(list(F)), T["b_neden"].fillna(""), "veri_yok")
    for c in ("bolge_olcu", "yakin_olcu", "suphe_b"):
        T[c] = T[c].fillna(False).astype(bool)
    # ŞART (B7): v2 ölçülebilir (karar haftası geçerli dahil) + v1 likidite / Uzak / fon şartları
    T["sart_b"] = T["b_olcu"] & T["s_likit"].fillna(False).astype(bool) & T["s_uzak_haric"].astype(bool) & T["s_fon_haric"].astype(bool)
    T["suz_devralma_b"] = T["sart_b"] & T["suphe_b"]
    T["suz_asiri_dar_b"] = T["sart_b"] & (T["b_boy"] < E["asiri_dar"])
    T["havuz_b"] = T["sart_b"] & ~T["suz_devralma_b"] & ~T["suz_asiri_dar_b"]
    T["bolge"] = T["havuz_b"] & T["bolge_olcu"]
    T["yakin"] = T["havuz_b"] & T["yakin_olcu"]
    T["bolge_suzulen"] = T["sart_b"] & T["bolge_olcu"] & ~T["havuz_b"]
    Bh = T[T["bolge"]].assign(_l=lambda x: -x["likidite"]).sort_values(["k4_med", "kutu4", "_l"], kind="mergesort")
    T["bolge_sira"] = pd.Series(np.arange(1, len(Bh) + 1), index=Bh.index).reindex(T.index)
    Yh = T[T["yakin"]].assign(_l=lambda x: -x["likidite"]).sort_values(["yakin_ort", "k4_med", "_l"], kind="mergesort")
    T["yakin_sira"] = pd.Series(np.arange(1, len(Yh) + 1), index=Yh.index).reindex(T.index)
    T["stop_uzak_b"] = T["stop_aday_b"] / T["kapanis"] - 1
    # GEÇMİŞ SIKLIK (B15): aynı şart ve süzgeç, her hafta o güne kadarki veriyle
    G = pd.DataFrame(G)
    evren = set(T["sembol"])
    uzak = set(KM_UZAK) if pazar == "BIST" else set()
    fon = set()
    if pazar == "ABD":
        fon, _k = _km_evren_disi_abd(); fon |= set(KM_ABD_PIYASA_ETF) | set(KM_ABD_FON_EK)
    sik = []
    for hf, g in G.groupby("hafta", sort=True):
        go = g[g["olcu"]].copy()
        if pazar == "BIST":
            esik_l = g["likidite"].quantile(E["bist_likit_alt_yuzde"]) if g["likidite"].notna().any() else np.nan
            likit = go["likidite"] >= esik_l
        else:
            likit = (go["likidite"] >= E["abd_likit_min"]) & (go["kapanis"] >= E["abd_fiyat_min"])
        sart = likit & ~go["sembol"].isin(uzak) & ~go["sembol"].isin(fon)
        b = sart & go["bolge"].astype(bool) & ~go["dar"].astype(bool) & ~go["suphe"].astype(bool)
        sik.append({"pazar": pazar, "hafta": hf, "olculen": int(len(go)), "sart": int(sart.sum()), "bolge": int(b.sum()),
                    "veri_yok": int(len(evren) - len(go)), "karar_gecersiz": int((g["neden"] == "karar_gecersiz").sum()),
                    "normal_yok": int((g["neden"] == "normal_yok").sum()), "pencere_yok": int((g["neden"] == "pencere_yok").sum())})
    S = pd.DataFrame(sik)
    log_km.info("%s v2: şart %d, devralma %d, aşırı dar %d, havuz %d, BÖLGE %d, YAKIN %d", pazar, int(T.sart_b.sum()),
                int(T.suz_devralma_b.sum()), int(T.suz_asiri_dar_b.sum()), int(T.havuz_b.sum()), int(T.bolge.sum()), int(T.yakin.sum()))
    return T, dur, S, F


def km_bolge_levha(R: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]]) -> List[str]:
    """§5: BÖLGE (pazar başına en çok 24) + YAKIN ilk 6; haftalık mum 1 yıl, BB20, MA50, hacim, pencere gölgeli; 2x3 levha."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    E = KM_ESIK
    os.makedirs(KM_YOL["levha"], exist_ok=True)
    yollar: List[str] = []
    for pz in ("BIST", "ABD"):
        for tur, kol, n in (("BOLGE", "bolge_sira", E["b_levha_bolge"]), ("YAKIN", "yakin_sira", E["b_levha_yakin"])):
            A = R[(R.pazar == pz) & R[kol].notna()].sort_values(kol).head(n)
            for li in range(0, len(A), 6):
                parca = A.iloc[li:li + 6]
                fig = plt.figure(figsize=(14, 15), dpi=100)
                gs = GridSpec(9, 2, figure=fig, hspace=0.55, wspace=0.18, height_ratios=[2.2, 0.8, 0.35] * 3)
                for j, (_, r) in enumerate(parca.iterrows()):
                    rr, cc = divmod(j, 2)
                    ax = fig.add_subplot(gs[rr * 3, cc]); axv = fig.add_subplot(gs[rr * 3 + 1, cc], sharex=ax)
                    try:
                        w = km_haftalik(FF[pz][r.sembol])
                        bb_m = w["Ch"].rolling(E["b_bb_hafta"]).mean(); bb_s = w["Ch"].rolling(E["b_bb_hafta"]).std(ddof=0)
                        ma50 = w["Ch"].rolling(E["ma_hafta"]).mean()
                        W = w.tail(E["b_levha_hafta"]); x = np.arange(len(W))
                        yes = (W["Ch"] >= W["Oh"]).to_numpy()
                        renk = np.where(yes, "#1a9850", "#d73027")
                        ax.vlines(x, W["Lh"], W["Hh"], color=renk, linewidth=1)
                        ax.bar(x, np.maximum((W["Ch"] - W["Oh"]).abs(), 1e-9), bottom=np.minimum(W["Ch"], W["Oh"]), color=renk, width=0.7)
                        ax.plot(x, (bb_m + 2 * bb_s).reindex(W.index), color="#7570b3", lw=0.9)
                        ax.plot(x, (bb_m - 2 * bb_s).reindex(W.index), color="#7570b3", lw=0.9)
                        ax.plot(x, bb_m.reindex(W.index), color="#7570b3", lw=0.6, ls="--")
                        ax.plot(x, ma50.reindex(W.index), color="#e6ab02", lw=1.3)
                        pb = pd.Period(r.pencere_bas, freq="W-FRI")
                        icinde = [k for k, p in enumerate(W.index) if pb <= p <= E["karar_hafta"]]
                        if icinde:
                            for a in (ax, axv):
                                a.axvspan(icinde[0] - 0.5, icinde[-1] + 0.5, color="grey", alpha=0.22)
                        axv.bar(x, W["V"], color=renk, width=0.7)
                        axv.set_yticks([])
                        tk = list(range(0, len(W), 8))
                        axv.set_xticks(tk); axv.set_xticklabels([W.index[k].end_time.strftime("%y-%m") for k in tk], fontsize=8)
                        plt.setp(ax.get_xticklabels(), visible=False)
                        ax.tick_params(labelsize=8)
                        sira = int(r[kol])
                        ax.set_title(f"{pz} {tur} #{sira}  {r.sembol}   K4_SAY {int(r.k4_say)}  K4_MED {r.k4_med:.2f}  KUTU4 {r.kutu4:.2f}",
                                     fontsize=10.5)
                    except Exception as ex:
                        ax.set_title(f"{r.sembol}: çizilemedi ({type(ex).__name__})", fontsize=9)
                        log_km.warning("levha %s %s: %s", pz, r.sembol, ex)
                fig.suptitle(f"Haftalık küçük mum bölgesi v2 — {pz} {tur} (karar haftası 30 Kas – 4 Ara 2026; gri = 4 haftalık pencere; "
                             "mor = BB20 hafta, sarı = 50 hafta ort.)", fontsize=11)
                yol = os.path.join(KM_YOL["levha"], f"levha_{pz}_{tur}_{li // 6 + 1:02d}.png")
                fig.savefig(yol, dpi=100); plt.close(fig)
                yollar.append(yol)
    log_km.info("levha: %d dosya", len(yollar))
    return yollar


def km_bolge_kos() -> None:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KM_YOL["onkayit_bolge"])
    log_km.info("kontrol kapısı (v2) açık (%d madde)", kap["n"])
    if not os.path.exists(KM_YOL["test_bolge"]):
        raise KMHata("önce `test` (v2 kalibrasyon + bilinen örnek) geçmeli; bolge koşulmadı")
    tb = json.load(open(KM_YOL["test_bolge"]))
    if not tb.get("bolge_izin"):
        raise KMHata("test v2 izni yok (kalibrasyon BÖLGE kararı ya da sentetik test kaldı); bolge koşulmadı")
    esik = float(tb["devr_esik"])
    parca, dur, sik, FF = [], {}, [], {}
    for pz in ("BIST", "ABD"):
        T, d, S, F = km_bolge_pazar(pz, esik)
        parca.append(T); dur[pz] = d; sik.append(S); FF[pz] = F
    R = pd.concat(parca, ignore_index=True)
    S = pd.concat(sik, ignore_index=True)
    on = ["sembol", "pazar", "bolge", "yakin", "bolge_sira", "yakin_sira", "stop_aday_b", "stop_uzak_b", "k4_say", "k4_med", "k4_max",
          "kutu4", "p1", "p2", "p3", "p4", "yakin_ort", "normal_b", "b_boy", "net4h", "pencere_bas", "pencere_son", "pencere_takvim",
          "kapanis", "hedef10", "raf", "zirve52_uzak", "konum26", "getiri8h", "c_ma50", "ma50_egim8", "likidite",
          "dun_puan", "dun_bayrak_n", "dun_bayraklar", "sektor", "sektor_ust_ort50", "bilanco_tepki", "geri_alim_60g", "tasfiye_pay",
          "tasfiye_bayrak", "pd_usd", "sart_b", "havuz_b", "suz_devralma_b", "suz_asiri_dar_b", "bolge_suzulen", "suphe_b", "oran_s",
          "devr_j", "devr_j_r", "devr_not", "b_olcu", "b_neden", "bolge_olcu", "yakin_olcu", "s_likit", "s_uzak_haric", "s_fon_haric",
          "karar_gecerli", "son_bar", "n_bar", "devralma_teyit"]
    R = R[[c for c in on if c in R.columns]]
    _km_yaz(KM_YOL["csv_bolge"], R.to_csv(index=False))
    R.to_pickle(KM_YOL["R_bolge"])
    yollar = km_bolge_levha(R, FF)
    meta = {"dur": dur, "sik": S.to_dict("records"), "levha": yollar, "devr_esik": esik, "test": tb, "surum": KM_SURUM + " + bolge v2",
            "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    json.dump(meta, open(KM_YOL["meta_bolge"], "w"), default=str, indent=1)
    km_bolge_rapor()
    log_km.info("bolge: csv %s (%d satır)", KM_YOL["csv_bolge"], len(R))


def _km_bolge_tablo(D: pd.DataFrame, kol: str) -> List[str]:
    L = ["| # | Sembol | K4_SAY | K4_MED | K4_MAX | KUTU4 | p1 / p2 / p3 / p4 | Boy % | Kapanış | Stop adayı | Stop uzak % | Hedef +10 | RAF | "
         "52h zirveden % | Konum26 | 8h getiri % | 4h net % | Dünkü puan / bayrak | Sektör | Sepet > ort50 | Bilanço tepki | Geri alım 60g | Tasfiye pay |",
         "|" + "---|" * 23]
    for _, r in D.iterrows():
        raf = "-" if r.raf is None or (isinstance(r.raf, float) and np.isnan(r.raf)) else ("RAF" if bool(r.raf) else "")
        not_ = " [TASFİYE>%1]" if bool(r.get("tasfiye_bayrak", False)) else ""
        if isinstance(r.get("devralma_teyit"), str) and r.get("devralma_teyit"):
            not_ += " [DEVRALMA-TEYİT]"
        L.append(f"| {int(r[kol])} | {r.sembol}{not_} | {int(r.k4_say)} | {_x(r.k4_med)} | {_x(r.k4_max)} | {_x(r.kutu4)} | "
                 f"{_x(r.p1)} / {_x(r.p2)} / {_x(r.p3)} / {_x(r.p4)} | {_x(100 * r.b_boy, 1)} | {_fiyat(r.kapanis)} | {_fiyat(r.stop_aday_b)} | "
                 f"{_p(r.stop_uzak_b)} | {_fiyat(r.hedef10)} | {raf} | {_p(r.zirve52_uzak, 0)} | {_x(r.konum26)} | {_p(r.getiri8h, 1)} | "
                 f"{_p(r.net4h, 1)} | {_baglam(r)} | {r.sektor} | {r.sektor_ust_ort50} | {_x(r.bilanco_tepki) if not isinstance(r.bilanco_tepki, str) else r.bilanco_tepki} | "
                 f"{r.geri_alim_60g} | {_x(r.tasfiye_pay, 3) if not isinstance(r.tasfiye_pay, str) else r.tasfiye_pay} |")
    return L


def km_bolge_rapor() -> None:
    """Rapor gövdesi (R_bolge.pkl + bolge_meta.json + bolge_teyit.json) + elle yazılan ek (öz denetim, KONTROL LİSTESİ, HATA)."""
    E = KM_ESIK
    R = pd.read_pickle(KM_YOL["R_bolge"]); meta = json.load(open(KM_YOL["meta_bolge"]))
    tey = json.load(open(KM_YOL["teyit_bolge"])) if os.path.exists(KM_YOL["teyit_bolge"]) else {}
    tb = meta["test"]; S = pd.DataFrame(meta["sik"])
    # gösterim: süzgeçten kaçan ama web'de teyit edilen devralmalar da tabloda işaretlenir (sıralama değişmez)
    R["devralma_teyit"] = [t if isinstance(t, str) and t else
                           (tey.get(s, "") if (not sz and str(tey.get(s, "")).startswith("TEYİT")) else "")
                           for s, t, sz in zip(R.sembol, R.get("devralma_teyit", pd.Series([""] * len(R))), R.suz_devralma_b)]
    L = ["# HAFTALIK KÜÇÜK MUM BÖLGESİ (v2, 4 haftalık pencere) — BIST + ABD, karar haftası 30 Kasım – 4 Aralık 2026", "",
         f"**{KM_UYARI_B}**", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_haftalik.py `bolge` ({meta['surum']}). İş tanımı: KUCUK_MUM_BOLGE_IS_TANIMI_2026-12-05.md "
         f"(sha256 {tb.get('iş_tanımı_sha256', '')[:12]}…, değişmedi). Bilgi tarihi <= 4 Aralık 2026. Oranlar düzeltilmiş seriden, "
         "gösterilen fiyatlar ham. Sonrası getirisi hesaplanmadı.", "",
         "Tanım: PENCERE = karar haftası dahil son 4 geçerli hafta (son 6 takvim haftası içinde); NORMAL_B = pencereden önceki 26 geçerli "
         "haftanın boy ortancası; p = hafta boyu / NORMAL_B; K4_SAY = p <= 0,75 hafta sayısı; KUTU4 = 4 haftalık kutu yüksekliği / kapanış / "
         "NORMAL_B; BÖLGE = K4_SAY >= 3 VE K4_MAX <= 1,50 VE KUTU4 <= 1,50; YAKIN = BÖLGE değil VE son 2 haftada p <= 0,75 VE K4_MAX <= 1,50.", "",
         "## ÖZET", "",
         "| Pazar | Evren | v2 ölçülebilir | Şartı geçen | Devralma şüphesi | Aşırı dar | Havuz | BÖLGE | YAKIN | Süzgece takılan BÖLGE | "
         "K4_MED ortanca | %10 | %90 | K4_SAY = 4 | K4_SAY = 3 |", "|" + "---|" * 15]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]; H = T[T.havuz_b]
        q = H.k4_med.quantile([0.5, 0.1, 0.9])
        L.append(f"| {pz} | {len(T)} | {int(T.b_olcu.sum())} | {int(T.sart_b.sum())} | {int(T.suz_devralma_b.sum())} | "
                 f"{int(T.suz_asiri_dar_b.sum())} | {len(H)} | {int(T.bolge.sum())} | {int(T.yakin.sum())} | {int(T.bolge_suzulen.sum())} | "
                 f"{_x(q[0.5])} | {_x(q[0.1])} | {_x(q[0.9])} | {int((H.k4_say == 4).sum())} | {int((H.k4_say == 3).sum())} |")
    L += ["", "K4_MED dağılımı havuzda (şart + süzgeç temiz). Taranmama nedenleri VERİ NOTU'nda.", ""]
    # KALİBRASYON
    L += ["## KALİBRASYON SONUCU (iş tanımı §2; koşudan önce `test`)", "",
          "| Örnek | Hafta sonu | Pencere başı | K4_SAY (bek.) | K4_MED (bek.) | K4_MAX (bek.) | KUTU4 (bek.) | p1-p4 | BÖLGE (bek.) | Sayı | Karar |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in tb["kalibrasyon"]["satir"]:
        b = x["bek"]
        L.append(f"| {x['ornek']} | {x['cuma']} | {x['pencere_bas']} | {x['k4_say']} ({b[0]}) | {_x(x['k4_med'])} ({_x(b[1])}) | "
                 f"{_x(x['k4_max'])} ({_x(b[2])}) | {_x(x['kutu4'])} ({_x(b[3])}) | {' / '.join(_x(v) for v in x['p'])} | "
                 f"{'EVET' if x['bolge'] else 'HAYIR'} ({'EVET' if b[4] else 'HAYIR'}) | {'TUTTU' if x['sayi_ok'] else 'TUTMADI'} | "
                 f"{'TUTTU' if x['karar_ok'] else 'TUTMADI'} |")
    L += ["", f"Sayılar (K4_SAY birebir, K4_MAX / KUTU4 ± 0,05): {'8 / 8 TUTTU' if tb['kalibrasyon']['sayi_tuttu'] else 'TUTMADI (HATA başlığına bak)'}; "
          f"BÖLGE kararı: {'8 / 8 TUTTU' if tb['kalibrasyon']['karar_tuttu'] else 'TUTMADI'}.", ""]
    dv = tb["devralma"]
    L += ["### Devralma süzgeci bilinen örnek sınaması (§3)", "", "| Eşik | Şüpheli listesinde yakalanan (>= 7 / 8) | Temiz listede yanlış şüphe | Sonuç |",
          "|---|---|---|---|"]
    for dn in dv["deneme"]:
        L.append(f"| {_x(dn['esik'])} | {dn['suphe_yakalanan']} / 8 | {', '.join(dn['temiz_yanlis']) or 'yok'} | {'TUTTU' if dn['tuttu'] else 'TUTMADI'} |")
    L += ["", f"Kullanılan eşik: ORAN_S < {_x(meta['devr_esik'])}. {dv.get('sapma', '')}", "",
          "| Sembol | Liste | J günü | J getiri | ORAN_S | Şüphe |", "|---|---|---|---|---|---|"]
    son = dv["deneme"][-1] if not dv["tuttu"] else [d for d in dv["deneme"] if d["tuttu"]][0]
    for s_, x in son["satir"].items():
        L.append(f"| {s_} | {'şüpheli' if s_ in E['b_devr_suphe'] else 'temiz'} | {x['devr_j'] or '-'} | {_p(x['devr_j_r'])} | "
                 f"{_x(x['oran_s'])} | {'ŞÜPHE' if x['suphe_b'] else '-'} |")
    L.append("")
    for pz in ("BIST", "ABD"):
        A = R[(R.pazar == pz) & R.bolge_sira.notna()].sort_values("bolge_sira")
        L += [f"## BÖLGE LİSTESİ {pz} — {len(A)} hisse (K4_MED küçükten; raporda ilk {E['b_rapor_n']}, csv'de hepsi)", ""]
        L += (_km_bolge_tablo(A.head(E["b_rapor_n"]), "bolge_sira") if len(A) else ["(BÖLGE yok)"]) + [""]
    L += ["## YAKIN (bilgi; bölge oluşuyor olabilir)", ""]
    for pz in ("BIST", "ABD"):
        Y = R[(R.pazar == pz) & R.yakin_sira.notna()].sort_values("yakin_sira")
        L += [f"### YAKIN {pz} — {len(Y)} hisse; ilk {E['b_yakin_n']} (son 2 haftanın ortalama p'si küçükten)", ""]
        L += (_km_bolge_tablo(Y.head(E["b_yakin_n"]), "yakin_sira") if len(Y) else ["(YAKIN yok)"]) + [""]
    L += ["Sütunlar: p1..p4 = pencere haftalarının boy / NORMAL_B (p4 = karar haftası); Boy = karar haftası (H - L) / C; Stop adayı = "
          "pencerenin en düşük Low'u x 0,98 (ham); Hedef +10 = kapanış x 1,10; RAF = kapanış > 50 haftalık ortalama VE ortalama 8 hafta "
          "öncekinden yüksek ('-' = 58 hafta geçmiş yok); Konum26 = 26 haftalık dip-tepe aralığında yer; 4h net = karar haftası kapanışı / "
          "pencerenin ilk açılışı - 1; Dünkü puan / bayrak, sepet, bilanço, geri alım, tasfiye: dünkü TARAMA v2 csv'lerinden ('yok' = orada yok).", ""]
    L += ["## SÜZGECE TAKILANLAR", ""]
    for pz in ("BIST", "ABD"):
        T = R[R.pazar == pz]
        dvr = T[T.suz_devralma_b]; ad = T[T.suz_asiri_dar_b & ~T.suz_devralma_b]
        L.append(f"- {pz}: devralma şüphesi {len(dvr)} (" + (", ".join(f"{r.sembol} {_x(r.oran_s)}" for _, r in dvr.sort_values('oran_s').iterrows()) or "yok")
                 + f"); aşırı dar {len(ad)} (" + (", ".join(f"{r.sembol} {_x(100 * r.b_boy, 2)} %" for _, r in ad.iterrows()) or "yok") + ").")
    Bs = R[R.bolge_suzulen].sort_values(["pazar", "k4_med"])
    L += ["", "BÖLGE şartını sağlayıp süzgece takılanlar (web teyidi: şirket duyurusu / SEC 8-K):", "",
          "| Pazar | Sembol | Süzgeç | K4_SAY | K4_MED | KUTU4 | Devralma notu | Teyit |", "|---|---|---|---|---|---|---|---|"]
    for _, r in Bs.iterrows():
        sz = "devralma" if r.suz_devralma_b else "aşırı dar"
        L.append(f"| {r.pazar} | {r.sembol} | {sz} | {int(r.k4_say)} | {_x(r.k4_med)} | {_x(r.kutu4)} | {r.devr_not} | "
                 f"{tey.get(r.sembol, 'aranmadı') if r.suz_devralma_b else '-'} |")
    if not len(Bs):
        L.append("| - | (yok) | | | | | | |")
    L += ["", "## GEÇMİŞ SIKLIK (bilgi; getiri yok) — son 26 karar haftasında BÖLGE = EVET hisse adedi (aynı şart ve süzgeç, o güne kadarki veri)", ""]
    for pz in ("BIST", "ABD"):
        P = S[S.pazar == pz].sort_values("hafta")
        if not len(P):
            continue
        bu = int(P.iloc[-1].bolge)
        yer = int((P.bolge > bu).sum()) + 1
        L.append(f"- {pz}: ortanca {P.bolge.median():.1f}, en az {P.bolge.min()}, en çok {P.bolge.max()}; bu hafta {bu} (26 hafta içinde "
                 f"{yer}. en yüksek; eşitlerle birlikte {int((P.bolge >= bu).sum())} hafta >= bu hafta).")
    L += ["", "| Hafta (cuma) | BIST ölçülen | BIST şart | BIST BÖLGE | BIST veri yok | ABD ölçülen | ABD şart | ABD BÖLGE | ABD veri yok |",
          "|---|---|---|---|---|---|---|---|---|"]
    for hf in sorted(S.hafta.unique()):
        a = S[(S.hafta == hf) & (S.pazar == "BIST")]; b = S[(S.hafta == hf) & (S.pazar == "ABD")]
        f = lambda X, k: str(int(X.iloc[0][k])) if len(X) else "-"
        L.append(f"| {str(hf)[-10:]} | {f(a, 'olculen')} | {f(a, 'sart')} | {f(a, 'bolge')} | {f(a, 'veri_yok')} | "
                 f"{f(b, 'olculen')} | {f(b, 'sart')} | {f(b, 'bolge')} | {f(b, 'veri_yok')} |")
    L += ["", "Geçmiş sıklık bugünkü evrenle sayıldı (o haftaki evren değil; hayatta kalma). 'veri yok' = o hafta v2 ölçüsü kurulamayan "
          "(karar haftası geçersiz, pencere ya da NORMAL_B için geçmiş yok).", ""]
    L += ["## VERİ NOTU", ""]
    for pz in ("BIST", "ABD"):
        d = meta["dur"][pz]; T = R[R.pazar == pz]
        nd = T.b_neden.fillna("").value_counts().to_dict()
        L.append(f"- {pz}: dosya {os.path.relpath(d['dosya'], SCR_KM)} (scratchpad); sembol {d['sembol']}; evren: {d['evren_kaynak']}; "
                 f"4 Aralık sonrası atılan bar {d['gelecek_bar_atilan']}; NaN satır atılan {d['nan_satir_atilan']}; v2 ölçülemeyen nedenleri: "
                 + ", ".join(f"{k} {v}" for k, v in nd.items() if k) + ".")
    L.append(f"- BIST likidite eşiği (alt %20, v1 ile aynı hesap): {meta['dur']['BIST'].get('likit_esik_tl', float('nan')) / 1e6:.1f} M TL. "
             f"ABD fon listesi: {meta['dur']['ABD'].get('fon_kaynak')} + {KM_ABD_PIYASA_ETF} + {KM_ABD_FON_EK}.")
    L.append("- ABD hazır fiyat seti 2 Haziran 2025'te başlıyor: karar haftası için pencere + 26 geçerli hafta yetiyor; yeni halka arzlar "
             "'normal_yok'. TEHOL kalibrasyon verisi yfinance TEHOL.IS (2023-06 .. 2025-01), hazır sette 2024 yok.")
    L.append("- İleri test kaydı (§6): csv'de bolge, yakin, bolge_sira, stop_aday_b; taban = sart_b (ana model IK_ILERI'ye yazar).")
    L.append("- Levhalar scratchpad oneri/kucuk/levha/ (" + str(len(meta.get("levha", []))) + " dosya).")
    g = "\n".join(L) + "\n"
    ek = open(KM_YOL["rapor_ek_bolge"], encoding="utf-8").read() if os.path.exists(KM_YOL["rapor_ek_bolge"]) else \
        "\n## KONTROL LİSTESİ\n\n(ek bölüm henüz yazılmadı)\n\n## HATA\n\n(ek bölüm henüz yazılmadı)\n"
    _km_yaz(KM_YOL["rapor_bolge"], g + "\n" + ek)
    log_km.info("rapor (v2) %s", KM_YOL["rapor_bolge"])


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
    ap.add_argument("komut", choices=["test", "kos", "rapor", "bolge", "bolge_rapor"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            km_test()
            km_bolge_test()          # v2 (ayrı dosya test_bolge.json; v1 test_sonuc.json'a dokunmaz)
        elif a.komut == "kos":
            km_kos()
        elif a.komut == "bolge":
            km_bolge_kos()
        elif a.komut == "bolge_rapor":
            km_bolge_rapor()
        else:
            km_rapor_birlestir()
    except Exception as ex:
        log_km.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
