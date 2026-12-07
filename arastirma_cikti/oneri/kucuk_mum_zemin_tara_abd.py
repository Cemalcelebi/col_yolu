# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin_tara_abd.py - KÜÇÜK MUM · ZEMİN CANLI TARAMA, ABD (çalışma; kod + göz; karar günü 2026-12-04) - 7 Aralık 2026

İş tanımı (commit'li cc8b05a, DEĞİŞMEZ): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_2026-12-07.md
Ön kayıt (kontrol listesi): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_KONTROL.md (`aday`dan önce ik_kontrol_kapisi)
BIST canlı taraması (kucuk_mum_zemin_tara.py = ZT) yalnız içe aktarılır ve işlevleri AYNEN kullanılır (zt_hisse, zt_takvim, zt_bosluk,
zt_rastgele, zt_karistir, zt_ciz, zt_levhalar, zt_yargi_oku, zt_teyit_oku, _zt_tablo_sayfa). Tanım ZEMİN v3 AYNEN. Bu dosyada yalnız ABD
farkları: evren (SEC evren_ham.csv) + fon / ETF dışlama + likidite / fiyat VERİ kapısı (kucuk_mum_haftalik.py ABD süzgeci aynen), toplu
indirme, teyitli devralma ayıklaması, levhaya giren aday sayısının SIRALAMA ile sınırlanması (eşik değil, eleme değil), kapak metni,
küçük resim sayfası düzeni. EK (KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_EK_2026-12-07.md, 0e9e1e8; Cemal'in sözü): HAFTALIK'ta en az
mum sayısı 5 (Z3_E["bolge_n"] yalnız haftalık hesap süresince, bağlam yöneticisiyle; günlükte 10 aynen); sıralama yalnız çerçeve oranı;
levha kesimi haftalık 36 / günlük 18; bilgi sütunları gövde ortancası ve doji payı; PDF'te haftalık sayfalar önce. ÇALIŞMA listesidir: aday / öneri değildir; getiri / isabet / sonrası ölçülmez, yazılmaz.

KÖRLÜK (levha): ad, tarih, gerçek fiyat yok; A no -> hisse / kol eşlemesi yalnız KM_SCR/zemin_tara_abd/aday_anahtar.json'da.

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çalışma klasörü KM_SCR/zemin_tara_abd/):
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py test
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py indir --karar 2026-12-04
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py aday --karar 2026-12-04
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara_abd.py pdf --karar 2026-12-04 --yargi <json> [--teyit <json>] [--cikti <klasör>]
EXIT: 0 tamam; 1 hata; 2 indirme başarısı < %80; 3 yargı eksik / geçersiz.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import logging
import os
import re
import subprocess
import sys
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_ZTA = {k: id(v) for k, v in globals().items()}

try:
    _ZTA_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZTA_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin_tara_abd.py"))
ZTA_KLASOR = os.path.dirname(_ZTA_DOSYA)
ZTA_KOK = os.path.dirname(os.path.dirname(ZTA_KLASOR))
for _p in (ZTA_KOK, ZTA_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin_tara as ZT      # noqa: E402  (DEĞİŞTİRİLMEZ; BIST canlı tarama işlevleri aynen)
ZT.log_zt.disabled = True                # BIST taramasının günlüğüne yazılmasın (çalışma anı ayarı; dosya değişmez)
ZK = ZT.ZK
Z3 = ZT.Z3
ZM = ZT.ZM

ZTA_SURUM = "kucuk_mum_zemin_tara_abd 1.2 (2026-12-07; EK 0e9e1e8, EK 2 bedb7d5)"
ZTA_KARAR = "2026-12-04"
ZTA_DIR = os.path.join(ZM.ZM_SCR, "zemin_tara_abd")
ZTA_LEVHA_DIR = os.path.join(ZTA_DIR, "levha")
for _d in (ZTA_DIR, ZTA_LEVHA_DIR):
    os.makedirs(_d, exist_ok=True)
_ZTA_UST = os.path.dirname(os.path.abspath(ZM.ZM_SCR))                  # <scratchpad>
ZTA_EVREN = os.path.join(_ZTA_UST, "oneri", "abd", "evren_ham.csv")      # 4 - 5 Aralık ABD taramalarının SEC evreni (yalnız okunur)
ZTA_EVREN_DISI = os.path.join(ZTA_KOK, "evren_disi_ABD.csv")
ZTA_EVREN_DISI_K55 = os.path.join(ZTA_KOK, "arastirma_cikti", "k55_dallanma", "K55_EVREN_DISI.csv")
ZTA_DEVRALMA = os.path.join(ZTA_KLASOR, "kucuk_mum_devralma.csv")
ZTA_ONKAYIT = os.path.join(ZTA_KLASOR, "KUCUK_MUM_ZEMIN_TARA_ABD_KONTROL.md")
ZTA_FIYAT = os.path.join(ZTA_DIR, "fiyat.pkl")                          # ham fiyat (repoya konmaz)
ZTA_INDIR = os.path.join(ZTA_DIR, "zemin_tara_abd_indir.json")
ZTA_ANAHTAR = os.path.join(ZTA_DIR, "aday_anahtar.json")                # A no -> kol / hisse (rapora yazılmaz)
ZTA_ADAY_OZET = os.path.join(ZTA_DIR, "aday_ozet.json")                 # yalnız sayılar
ZTA_TEST = os.path.join(ZTA_DIR, "zemin_tara_abd_test.json")
ZTA_GUNLUK = os.path.join(ZTA_DIR, "komut_gunlugu_zemin_tara_abd.json")
ZTA_BITTI = os.path.join(ZTA_DIR, "BITTI_ADAY")
# kucuk_mum_haftalik.py ABD süzgecinden AYNEN (KM_ESIK abd_likit_min / abd_fiyat_min / likit_gun; KM_ABD_PIYASA_ETF; KM_ABD_FON_EK)
ZTA_PIYASA_ETF = ["SPY", "IWM", "QQQ", "DIA"]
ZTA_FON_EK = ["AGQ", "USO", "FXE", "FXY"]
ZTA_E: Dict[str, Any] = {"tohum": 20261210, "veri_bas": "2020-01-01", "basari_min": 0.80, "karar_bar_min": 0.90,
                         "likit_min": 5e6, "fiyat_min": 2.0, "likit_gun": 20, "parti": 150, "parti_deneme": 3,
                         "levha_kes": {"haftalik": 36, "gunluk": 18}, "rast_n": 6, "b90_q": 90,
                         "bolge_n_haftalik": 5, "doji": 0.005}
ZTA_YASAK = ZT.ZT_YASAK + ["arastirma_cikti/oneri/kucuk_mum_zemin_tara.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_KONTROL.md",
                           "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_2026-12-07.md",
                           "arastirma_cikti/oneri/kucuk_mum_devralma.csv", "arastirma_cikti/oneri/kucuk_mum_haftalik.py",
                           "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_EK_2026-12-07.md"]
ZTA_ADLAR = ZT.ZT_ADLAR
ZTA_ETIKET = ZT.ZT_ETIKET
ZTA_BILGI = ZT.ZT_BILGI


def zta_cikti_yollari(karar: str, cikti: Optional[str] = None) -> Dict[str, str]:
    kl = cikti or ZTA_KLASOR
    return {"pdf": os.path.join(kl, f"KUCUK_MUM_ZEMIN_TARA_ABD_{karar}.pdf"), "csv": os.path.join(kl, f"kucuk_mum_zemin_tara_abd_{karar}.csv"),
            "md": os.path.join(kl, f"KUCUK_MUM_ZEMIN_TARA_ABD_{karar}.md")}


log_zta = logging.getLogger("kucuk_mum_zemin_tara_abd")
if not log_zta.handlers:
    log_zta.setLevel(logging.INFO)
    log_zta.propagate = False
    _fmt_zta = logging.Formatter("%(asctime)s %(levelname)s zemin_tara_abd: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(ZTA_DIR, "zemin_tara_abd.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_zta)
        log_zta.addHandler(_h)


class ZTAHata(RuntimeError):
    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def _zta_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(ZTA_GUNLUK, encoding="utf-8")) if os.path.exists(ZTA_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:600]})
    ZM._zm_json(ZTA_GUNLUK, G)


def _zta_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZTA_YASAK, cwd=ZTA_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=ZTA_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return sorted(set(deg))


_zta_d = ZT._zt_d


# ============================================================ 1) EVREN + SÜZGEÇ (3.1)
def zta_fon_listesi() -> Tuple[set, str]:
    """kucuk_mum_haftalik._km_evren_disi_abd kalıbı AYNEN: evren_disi_ABD.csv; yoksa K55_EVREN_DISI.csv 'fon_evren_disi'; + piyasa ETF + fon ek."""
    if os.path.exists(ZTA_EVREN_DISI):
        s, kay = set(pd.read_csv(ZTA_EVREN_DISI).sembol.astype(str).str.upper()), "evren_disi_ABD.csv"
    elif os.path.exists(ZTA_EVREN_DISI_K55):
        t = pd.read_csv(ZTA_EVREN_DISI_K55)
        s = set(t[t.kategori.astype(str) == "fon_evren_disi"].sembol.astype(str).str.upper())
        kay = "K55_EVREN_DISI.csv fon_evren_disi (evren_disi_ABD.csv repo kökünde yok)"
    else:
        raise ZTAHata("ABD evren dışı (fon) listesi bulunamadı")
    return s | set(ZTA_PIYASA_ETF) | set(ZTA_FON_EK), kay


def zta_evren() -> Tuple[List[str], Dict[str, Any]]:
    """SEC evren_ham.csv sembol sütunu (tekil, boş değil) - fon / ETF listesi."""
    if not os.path.exists(ZTA_EVREN):
        raise ZTAHata(f"ABD evreni yok: {ZTA_EVREN}")
    E = pd.read_csv(ZTA_EVREN, dtype=str, keep_default_na=False)
    if "sembol" not in E.columns:
        raise ZTAHata("evren_ham.csv: sembol sütunu yok")
    s = E["sembol"].astype(str).str.strip().str.upper()
    if (s == "").any():
        raise ZTAHata("evren_ham.csv: boş sembol")
    if s.duplicated().any():
        raise ZTAHata(f"evren_ham.csv: yinelenen sembol {int(s.duplicated().sum())}")
    fon, kay = zta_fon_listesi()
    ev = sorted(set(s))
    kalan = [x for x in ev if x not in fon]
    return kalan, {"evren": len(ev), "fon_cikan": len(ev) - len(kalan), "fon_kaynak": kay, "fon_sonrasi": len(kalan)}


def zta_devralma(karar: str) -> Dict[str, str]:
    """Teyitli devralmalar (pazar ABD; ilan_tarihi <= karar günü; boş ilan tarihi alınır - haftalık kalıp): {sembol: not}."""
    if not os.path.exists(ZTA_DEVRALMA):
        raise ZTAHata(f"teyitli devralma dosyası yok: {ZTA_DEVRALMA}")
    T = pd.read_csv(ZTA_DEVRALMA, dtype=str, keep_default_na=False)
    for c in ("sembol", "pazar", "ilan_tarihi", "not"):
        if c not in T.columns:
            raise ZTAHata(f"devralma dosyası: {c} sütunu yok")
    T = T[T["pazar"].str.strip().str.upper() == "ABD"]
    kt = pd.Timestamp(karar)
    out = {}
    for _, r in T.iterrows():
        il = r["ilan_tarihi"].strip()
        if il and pd.Timestamp(il) > kt:
            continue
        out[r["sembol"].strip().upper()] = r["not"].strip()
    return out


def zta_likidite(d: pd.DataFrame, karar: str) -> Dict[str, Any]:
    """VERİ kapısı (haftalık ABD süzgeci aynen): son 20 geçerli günün (hacim > 0, H > L) ortanca ham kapanış x hacim >= 5 M$ VE
    karar günü (karar gününe kadar son) kapanışı >= 2 $. Karar gününde kesik veri."""
    E = ZTA_E
    x = d[d.index <= pd.Timestamp(karar)]
    if not len(x):
        return {"likidite": float("nan"), "kapanis": float("nan"), "gecti": False}
    gd = x[(x["Volume"] > 0) & (x["High"] > x["Low"])]
    lik = float((gd["Close"] * gd["Volume"]).tail(E["likit_gun"]).median()) if len(gd) else float("nan")
    kap = float(x["Close"].iloc[-1])
    ok = bool(np.isfinite(lik) and lik >= E["likit_min"] and np.isfinite(kap) and kap >= E["fiyat_min"])
    return {"likidite": lik, "kapanis": kap, "gecti": ok}


# ============================================================ 2) İNDİR (3.1)
def zta_ayir(D: Optional[pd.DataFrame], tk: List[str], karar: str) -> Dict[str, pd.DataFrame]:
    """Toplu yf.download çıktısını sembol başına ayırır (çok düzeyli sütun: (sembol, alan) ya da (alan, sembol); tek düzey = tek sembol).
    Close'u olmayan satır atılır; index tz'siz, gün; karar gününden SONRAKİ bar atılır."""
    gerek = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    out: Dict[str, pd.DataFrame] = {}
    if D is None or len(D) == 0:
        return out
    kt = pd.Timestamp(karar)
    alanlar = set(gerek) | {"Dividends", "Stock Splits", "Capital Gains"}
    for t in tk:
        try:
            if isinstance(D.columns, pd.MultiIndex):
                l0 = set(map(str, D.columns.get_level_values(0)))
                if t in l0:
                    d = D[t].copy()
                elif l0 <= alanlar and t in set(map(str, D.columns.get_level_values(1))):
                    d = D.xs(t, axis=1, level=1).copy()
                else:
                    continue
            else:
                if len(tk) != 1:
                    raise ZTAHata("toplu indirme: tek düzeyli sütun ama birden çok sembol")
                d = D.copy()
        except KeyError:
            continue
        if any(c not in d.columns for c in gerek):
            continue
        d = d[gerek].astype(float).dropna(subset=["Close"])
        if not len(d):
            continue
        ix = pd.DatetimeIndex(d.index)
        d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        d.columns.name = None
        d = d[~d.index.duplicated(keep="last")].sort_index()
        d = d[d.index <= kt]
        if len(d):
            out[t] = d
    return out


def _zta_yf(tk: List[str], karar: str) -> Dict[str, pd.DataFrame]:
    import yfinance as yf
    bit = (pd.Timestamp(karar) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    D = None
    for deneme in range(ZTA_E["parti_deneme"]):
        try:
            D = yf.download(tk, start=ZTA_E["veri_bas"], end=bit, interval="1d", auto_adjust=False, actions=False, group_by="ticker",
                            threads=True, progress=False)
            break
        except Exception as e:  # noqa: BLE001
            log_zta.warning("indir parti (%d sembol) deneme %d: %s", len(tk), deneme + 1, str(e)[:150])
            time.sleep(5 * (deneme + 1))
    return zta_ayir(D, tk, karar)


def zta_indir(karar: str) -> Dict[str, Any]:
    """Evren (SEC evren_ham.csv - fon / ETF) -> Yahoo günlük 2020-01-01'den, karar günü dahil (sonrası atılır); toplu parçalar, her parçada
    eksik kalan semboller bir kez tek tek yeniden denenir. Başarı < %80 -> EXIT 2. Likidite / fiyat kapısı indirmeden sonra hesaplanır."""
    E = ZTA_E
    t0 = time.time()
    ev, EV = zta_evren()
    kt = pd.Timestamp(karar)
    veri: Dict[str, pd.DataFrame] = {}
    tekrar_n, tekrar_ok = 0, 0
    P = E["parti"]
    for i in range(0, len(ev), P):
        parca = ev[i:i + P]
        V = _zta_yf(parca, karar)
        eksik = [t for t in parca if t not in V]
        tekrar_n += len(eksik)
        for t in eksik:
            V1 = _zta_yf([t], karar)
            if t in V1:
                V[t] = V1[t]
                tekrar_ok += 1
        veri.update(V)
        log_zta.info("indir: parça %d / %d, başarılı %d (tek tek yeniden %d, kurtarılan %d)", i // P + 1, (len(ev) + P - 1) // P,
                     len(veri), len(eksik), tekrar_ok)
    durum = []
    for s in ev:
        d = veri.get(s)
        ok = d is not None and len(d) > 0
        L = zta_likidite(d, karar) if ok else {"likidite": None, "kapanis": None, "gecti": False}
        durum.append({"sembol": s, "basari": bool(ok), "satir": int(len(d)) if ok else 0, "karar_bar": bool(ok and d.index[-1] == kt),
                      "likidite": L["likidite"], "kapanis": L["kapanis"], "suzgec": bool(L["gecti"])})
    bas_n = sum(x["basari"] for x in durum)
    kb_n = sum(x["karar_bar"] for x in durum)
    sz_n = sum(x["suzgec"] for x in durum)
    lik_n = sum(1 for x in durum if x["basari"] and x["likidite"] is not None and np.isfinite(x["likidite"]) and x["likidite"] >= E["likit_min"])
    gec = ZTA_FIYAT + ".yaziliyor"
    pd.to_pickle({"veri": veri, "durum": durum, "karar": karar, "evren": EV}, gec)
    os.replace(gec, ZTA_FIYAT)
    bas = bas_n / max(1, len(ev))
    kb = kb_n / max(1, bas_n)
    R = {"surum": ZTA_SURUM, "karar": karar, **EV, "deneme": len(ev), "basarili": int(bas_n), "basari_payi": bas, "tek_tek_yeniden": tekrar_n,
         "tek_tek_kurtarilan": tekrar_ok, "karar_bar": int(kb_n), "karar_bar_payi": kb, "eksik_veri_uyarisi": bool(kb < E["karar_bar_min"]),
         "likidite_gecen": int(lik_n), "suzgec_sonrasi": int(sz_n), "fiyat_sha": ZM._zm_sha(ZTA_FIYAT), "sure_sn": round(time.time() - t0, 1)}
    ZM._zm_json(ZTA_INDIR, R)
    log_zta.info("indir: evren %d, fon sonrası %d, başarılı %d (%.3f), karar günü barı %d (%.3f), likidite >= 5 M$ %d, süzgeç sonrası %d",
                 EV["evren"], len(ev), bas_n, bas, kb_n, kb, lik_n, sz_n)
    if bas < E["basari_min"]:
        raise ZTAHata(f"indirme başarısı {bas:.2f} < {E['basari_min']}", 2)
    return R


# ============================================================ 3) SIRALAMA (3.2; eşik değil, eleme değil)
def zta_b90(x: pd.DataFrame, s: int, e: int, per: str) -> float:
    """B1 çerçeve oranı (denetim/kor_bilgi_0712.py aynen): ortanca(bölge H - L) / %90(bölgeden önceki W mum H - L); W = 60 / 90."""
    W = ZT.ZT_E["cerceve"][per]
    rng = x["High"].to_numpy(float) - x["Low"].to_numpy(float)
    a0 = max(0, s - W)
    if s <= a0:
        return float("nan")
    p = float(np.percentile(rng[a0:s], ZTA_E["b90_q"]))
    return float(np.median(rng[s:e + 1]) / p) if p > 0 else float("nan")


def _zta_sira(v: np.ndarray) -> np.ndarray:
    """Küçükten büyüğe ortalama sıra (1 tabanlı; eşitlikte ortalama). NaN en sona (+inf)."""
    v = np.where(np.isfinite(v), v, np.inf)
    o = np.argsort(v, kind="mergesort")
    r = np.empty(len(v), float)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2.0 + 1.0
        i = j + 1
    return r


def zta_sirala(adaylar: List[Dict[str, Any]], kes: Dict[str, int]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Periyot içinde: puan = çerçeve oranının küçükten sırası (EK md. 2: uzunluk sırası ÇIKARILDI; eşitlikte ortalama sıra); bağ kırıcı
    sembol adı. En iyi kes[per] levhaya; kalanlar 'bakılmadı (sıra dışı)'. Her adaya sira_puan / sira (1 tabanlı) yazılır."""
    lev, dis = [], []
    for per in ("haftalik", "gunluk"):
        L = [dict(b) for b in adaylar if b["periyot"] == per]
        if not L:
            continue
        ra = _zta_sira(np.array([b["b90"] for b in L], float))
        for b, x in zip(L, ra):
            b["sira_puan"] = float(x)
        L.sort(key=lambda b: (b["sira_puan"], b["hisse"]))
        for i, b in enumerate(L, 1):
            b["sira"] = i
        lev += L[:kes[per]]
        dis += [dict(b, notlar=list(b["notlar"]) + ["bakılmadı (sıra dışı)"]) for b in L[kes[per]:]]
    return lev, dis


# ============================================================ 4) ADAY (3.2)
@contextlib.contextmanager
def zta_bolge_n(n: int):
    """EK md. 1: Z3_E["bolge_n"] yalnız bu blok süresince n; çıkışta (hata olsa da) eski değere döner. kucuk_mum_zemin3.py DEĞİŞMEZ."""
    eski = Z3.Z3_E["bolge_n"]
    Z3.Z3_E["bolge_n"] = int(n)
    try:
        yield
    finally:
        Z3.Z3_E["bolge_n"] = eski


def zta_hisse(d_ham: pd.DataFrame, karar: str, takvim20: pd.DatetimeIndex) -> Dict[str, Any]:
    """ZT.zt_hisse AYNEN iki kez: (1) olduğu gibi (günlük sonucu; en az 10 mum), (2) bolge_n = 5 bağlamında (yalnız HAFTALIK sonucu alınır).
    Seri, işlem, boşluk ve bölge hesabı zt_hisse'nin kendisidir; yalnız haftalık 'en az mum' şartı değişir."""
    out = ZT.zt_hisse(d_ham, karar, takvim20)
    with zta_bolge_n(ZTA_E["bolge_n_haftalik"]):
        h5 = ZT.zt_hisse(d_ham, karar, takvim20)
    out["per"]["haftalik"] = h5["per"]["haftalik"]
    return out


def zta_govde(x: pd.DataFrame, s: int, e: int) -> Dict[str, float]:
    """EK md. 4 bilgi sütunu (kapı değil): bölgedeki mumların gövde ortancası (|kapanış - açılış| / açılış, %) ve doji payı (gövde <= %0,5)."""
    O = x["Open"].to_numpy(float)[s:e + 1]
    C = x["Close"].to_numpy(float)[s:e + 1]
    g = np.abs(C - O) / O
    return {"govde_ort_yuzde": float(np.median(g) * 100.0), "doji_pay": float(np.mean(g <= ZTA_E["doji"]))}


def zta_tara(veri: Dict[str, pd.DataFrame], karar: str) -> Dict[str, Any]:
    takvim = ZT.zt_takvim(veri, karar)
    takvim20 = takvim[-ZT.ZT_E["islem_n"]:]
    if len(takvim20) < ZT.ZT_E["islem_n"] or takvim20[-1] != pd.Timestamp(karar):
        log_zta.warning("takvim: son gün %s, gün sayısı %d", _zta_d(takvim20[-1]) if len(takvim20) else "-", len(takvim20))
    H: Dict[str, Dict[str, Any]] = {}
    hata: Dict[str, str] = {}
    for i, s in enumerate(sorted(veri), 1):
        try:
            H[s] = zta_hisse(veri[s], karar, takvim20)
        except Exception as e:  # noqa: BLE001
            hata[s] = str(e)[:200]
            log_zta.warning("hazırlık / tarama hatası (%d. sembol): %s", i, str(e)[:120])
        if i % 250 == 0:
            log_zta.info("tarama: %d / %d", i, len(veri))
    return {"H": H, "hata": hata, "takvim20": [_zta_d(t) for t in takvim20]}


def zta_siniflandir(ham: List[Dict[str, Any]], devr: Dict[str, str]) -> Dict[str, List[Dict[str, Any]]]:
    """ham (son bölge açık ve geçerli) -> V1 -> V2 -> V3 (BOŞLUK ayrı) -> teyitli devralma ayrı. Devralma adı aday OLMAZ."""
    v1 = [b for b in ham if b["V1"]]
    v2 = [b for b in v1 if b["V2"]]
    bosluk = [b for b in v2 if b["bosluk"]]
    v3 = [b for b in v2 if not b["bosluk"]]
    dv = [dict(b, notlar=list(b["notlar"]) + ["devralma"], devralma_not=devr[b["hisse"]]) for b in v3 if b["hisse"] in devr]
    temiz = [b for b in v3 if b["hisse"] not in devr]
    return {"v1": v1, "v2": v2, "bosluk": bosluk, "v3": v3, "devralma": dv, "temiz": temiz}


def zta_aday(karar: str) -> Dict[str, Any]:
    E = ZTA_E
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ZTA_ONKAYIT)
    if not os.path.exists(ZTA_TEST):
        raise ZTAHata("önce `test` (EXIT 0)")
    T = json.load(open(ZTA_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != ZM._zm_sha(_ZTA_DOSYA):
        raise ZTAHata("önce `test` (EXIT 0; kod testten sonra değişmemeli)")
    if not os.path.exists(ZTA_FIYAT):
        raise ZTAHata("önce `indir`")
    F = pd.read_pickle(ZTA_FIYAT)
    if F.get("karar") != karar:
        raise ZTAHata(f"fiyat dosyası karar günü {F.get('karar')} != {karar}")
    I = json.load(open(ZTA_INDIR, encoding="utf-8"))
    if I.get("fiyat_sha") != ZM._zm_sha(ZTA_FIYAT):
        raise ZTAHata("fiyat dosyası indirme kaydından sonra değişmiş")
    if any(d.index.max() > pd.Timestamp(karar) for d in F["veri"].values()):
        raise ZTAHata("K2: karar gününden sonraki bar kaldı")
    sz = sorted(x["sembol"] for x in F["durum"] if x["suzgec"])
    veri = {s: F["veri"][s] for s in sz}
    devr = zta_devralma(karar)
    R = zta_tara(veri, karar)
    H = R["H"]
    ham: List[Dict[str, Any]] = []
    for s in sorted(H):
        for per in ("haftalik", "gunluk"):
            b = H[s]["per"][per]["aday"]
            if b is not None:
                ham.append(dict(b, hisse=s))
    K = zta_siniflandir(ham, devr)
    if Z3.Z3_E["bolge_n"] != 10:
        raise ZTAHata(f"bolge_n tarama sonrası {Z3.Z3_E['bolge_n']} (10 olmalı)")
    for L_ in (K["temiz"], K["devralma"], K["bosluk"]):
        for b in L_:
            xx = H[b["hisse"]]["per"][b["periyot"]]["x"]
            b["b90"] = zta_b90(xx, b["s"], b["e"], b["periyot"])
            b.update(zta_govde(xx, b["s"], b["e"]))
    lev, dis = zta_sirala(K["temiz"], E["levha_kes"])
    adayli = {b["hisse"] for b in ham}
    havuz = {(s, per): {"x": H[s]["per"][per]["x"], "bolge": H[s]["per"][per]["bolge"], "islem": H[s]["islem"], "xg": H[s]["xg"]}
             for s in H if s not in adayli and s not in devr for per in ("haftalik", "gunluk")}
    rast = ZT.zt_rastgele(lev, havuz, E["tohum"], E["rast_n"]) if lev else []
    sayfa = ZT.zt_karistir([dict(b, kol="KOD") for b in lev] + [dict(b, kol="RASTGELE") for b in rast], E["tohum"])
    semboller = set(F["veri"]) | set(zta_evren()[0])
    seri = {(b["hisse"], b["periyot"]): (H[b["hisse"]]["per"][b["periyot"]]["x"] if b["hisse"] in H else havuz[(b["hisse"], b["periyot"])]["x"])
            for b in sayfa}
    levha = ZT.zt_levhalar(sayfa, seri, semboller, ZTA_LEVHA_DIR)
    alan = ("kol", "hisse", "periyot", "ilk", "son", "son_mum", "n", "k", "s", "e", "son_idx", "lo", "hi", "son_kucukten_beri",
            "karar_kapanis_yer", "bilgi", "bosluk", "notlar", "durum", "b90", "sira_puan", "sira", "govde_ort_yuzde", "doji_pay")
    alan2 = tuple(k for k in alan if k != "kol") + ("devralma_not",)
    anahtar = {b["ano"]: {k: b.get(k) for k in alan} for b in sayfa}
    ZM._zm_json(ZTA_ANAHTAR, {"surum": ZTA_SURUM, "karar": karar, "kod_sha": ZM._zm_sha(_ZTA_DOSYA), "fiyat_sha": ZM._zm_sha(ZTA_FIYAT),
                              "eksik_veri_uyarisi": I["eksik_veri_uyarisi"], "aday": anahtar,
                              "sira_disi": [{k: b.get(k) for k in alan2} for b in dis],
                              "bosluk": [{k: b.get(k) for k in alan2} for b in K["bosluk"]],
                              "devralma": [{k: b.get(k) for k in alan2} for b in K["devralma"]],
                              "elenen_v1_v2": [{k: b.get(k) for k in ("hisse", "periyot", "ilk", "son", "n", "k", "durum")} for b in ham if b not in K["v2"]],
                              "hazirlik_hatasi": R["hata"], "takvim20": R["takvim20"]})
    ps = lambda L, p: sum(1 for b in L if b["periyot"] == p)
    iki = lambda L: {"haftalik": ps(L, "haftalik"), "gunluk": ps(L, "gunluk")}
    oz = {"surum": ZTA_SURUM, "karar": karar, "bolge_n": {"haftalik": ZTA_E["bolge_n_haftalik"], "gunluk": Z3.Z3_E["bolge_n"]},
          "levha_kes": ZTA_E["levha_kes"], "evren": I["evren"], "fon_cikan": I["fon_cikan"], "fon_sonrasi": I["fon_sonrasi"],
          "indirilen": I["basarili"], "basari_payi": I["basari_payi"], "karar_bar": I["karar_bar"], "karar_bar_payi": I["karar_bar_payi"],
          "eksik_veri_uyarisi": I["eksik_veri_uyarisi"], "likidite_gecen": I["likidite_gecen"], "suzgec_sonrasi": len(sz),
          "taranan": len(H), "hazirlik_hatasi": len(R["hata"]), "ham_aday": iki(ham), "V1_kalan": iki(K["v1"]), "V2_kalan": iki(K["v2"]),
          "islem_az": len(K["v1"]) - len(K["v2"]), "V3_bosluk": iki(K["bosluk"]), "V3_kalan": iki(K["v3"]),
          "devralma": iki(K["devralma"]), "devralma_sonrasi": iki(K["temiz"]), "levhada": iki(lev), "sira_disi": iki(dis),
          "rastgele": len(rast), "sayfa": len(sayfa), "levha": len(levha), "yasak_degisen": _zta_git_yasak()}
    ZM._zm_json(ZTA_ADAY_OZET, oz)
    ZM._zm_yaz(ZTA_BITTI, f"EXIT 0 | evren {oz['evren']} | suzgec_sonrasi {len(sz)} | indirilen {oz['indirilen']} | "
                          f"aday_h {oz['V2_kalan']['haftalik']} | aday_g {oz['V2_kalan']['gunluk']} | bosluk {len(K['bosluk'])} | "
                          f"devralma {len(K['devralma'])} | levhada {len(lev)} | sira_disi {len(dis)} | rastgele {len(rast)} | levha {len(levha)}\n")
    return oz


# ============================================================ 5) PDF (3.3)
def _zta_kapak(plt: Any, say: Dict[str, int], karar: str, uyari: bool, tam: Tuple[str, ...] = ("EVET",)) -> Any:
    fig = plt.figure(figsize=ZT.ZT_E["sayfa_in"])
    tr = pd.Timestamp(karar)
    ay = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"][tr.month - 1]
    sat = [("Turuncu bölge senin gözünle çöl zemini mi?", 24, "bold"), ("Her sayfaya ✓ ya da ✗ koy.", 20, "bold"),
           ("İşaret turuncu kutu içindir; başka bir bölgeyi beğenirsen daire içine al.", 13, "normal"), ("", 8, "normal"),
           (f"ABD hisseleri. Karar günü: {tr.day} {ay} {tr.year}. Bölgeler SÜRÜYOR.", 13, "normal"),
           ("Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün.", 13, "normal"),
           ("ÇALIŞMA listesidir: bu yöntem BIST kör setinde sınırda geçti (16 sayfada 14) ve ABD'de ilk kez deneniyor.", 13, "bold"),
           ("Aday ya da öneri değildir; sonrası ölçülmedi; karar senin.", 13, "bold"),
           ("ABD'de haftalık bölgeler önde; haftalıkta 5 mumluk dar kutu da kabul edildi (senin sözün).", 13, "normal"),
           (zta_tam_metin(tam).split(" Sonda küçük resimler:")[0], 13, "normal"),
           (("Sonda küçük resimler:" + zta_tam_metin(tam).split(" Sonda küçük resimler:")[1]) if " Sonda küçük resimler:" in zta_tam_metin(tam) else "", 13, "normal"),
           ("Son tabloda: kodun bulup bakmadığım bölgeler de var.", 13, "normal"), ("", 8, "normal"),
           (f"Kodun bulduğu bölge: {say['kod_tum']}. Benim baktığım: {say['aday']} (haftalık {say['haftalik']}, günlük {say['gunluk']}); "
            f"bakmadığım (sıra dışı): {say['sira_disi']}.", 13, "normal"),
           (f"Benim gözüm: evet {say['EVET']}, kısmen {say['KISMEN']}, hayır {say['HAYIR']}.", 13, "normal"),
           (f"Veri sorunlu (fiyat boşluğu) {say['bosluk']}, devralma {say['devralma']}, ayıklanan {say['ayik']}: yalnız son tabloda.", 13, "normal")]
    if uyari:
        sat.append(("EKSİK VERİ UYARISI: karar günü barı hisselerin %90'ından azında var.", 13, "bold"))
    y = 0.94
    for t, fs, fw in sat:
        fig.text(0.05, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.057 if t else 0.02
    return fig


ZTA_ETIKET_AD = {"EVET": "'evet'", "KISMEN": "'kısmen'", "HAYIR": "'hayır'"}


def zta_tam_coz(tam: Optional[str]) -> Tuple[str, ...]:
    """EK 2 md. 1: `--tam` virgüllü etiket listesi; varsayılan EVET (eski davranış). Bilinmeyen / boş etiket durur."""
    L = tuple(dict.fromkeys(t.strip().upper() for t in (tam or "EVET").split(",") if t.strip()))
    if not L or any(t not in ZTA_ETIKET for t in L):
        raise ZTAHata(f"--tam geçersiz: {tam!r} (geçerli: {', '.join(ZTA_ETIKET)})")
    return tuple(e for e in ZTA_ETIKET if e in L)


def zta_tam_metin(tam: Tuple[str, ...]) -> str:
    """EK 2 md. 3: kapak / md cümlesi --tam değerine göre."""
    ad = lambda L: " ya da ".join(ZTA_ETIKET_AD[e] for e in L)
    ote = [e for e in ZTA_ETIKET if e not in tam]
    m = f"Tam sayfalar: kodun bulup benim gözümle {ad(tam)} dediklerim"
    m += " (hangisi olduğu sayfada yazmaz)." if len(tam) > 1 else "."
    if ote:
        m += f" Sonda küçük resimler: {ad(ote)} dediklerim."
    if tuple(tam) == ("EVET",):   # eski davranışın metni aynen
        m = "Tam sayfalar: kodun bulup benim gözümle 'evet' dediklerim. Sonda küçük resimler: 'kısmen' / 'hayır' dediklerim."
    return m


def zta_tam_sec(kod: List[Dict[str, Any]], tam: Tuple[str, ...]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """EK 2 md. 2 ve 4: tam sayfa = etiketi `tam` içinde ve teyitli devralma DEĞİL; küçük resim = öteki etiketler (devralma değil).
    Sıra: haftalık önce; içinde çerçeve oranı sırası (mevcut `sira`), eşitlikte ad."""
    sirala = lambda L: sorted(L, key=lambda b: (0 if b["periyot"] == "haftalik" else 1, b.get("sira") if b.get("sira") is not None else 10 ** 9,
                                                b["hisse"]))
    t = sirala([b for b in kod if b["etiket"] in tam and not b["ayik"]])
    o = sirala([b for b in kod if b["etiket"] in ZTA_ETIKET and b["etiket"] not in tam and not b["ayik"]])
    return t, o


def zta_izgara(n: int) -> Tuple[int, int]:
    """Küçük resim sayfası ızgarası (satır, sütun): sayfayı doldursun (yatay A4). 1 -> 1x1, 2 -> 1x2, 3-4 -> 2x2, 5-6 -> 2x3."""
    if n <= 1:
        return 1, 1
    if n == 2:
        return 1, 2
    if n <= 4:
        return 2, 2
    return 2, 3


def _zta_kucuk_sayfa(plt: Any, resimler: List[str], baslik: str) -> Any:
    from PIL import Image
    fig = plt.figure(figsize=ZT.ZT_E["sayfa_in"])
    fig.text(0.02, 0.985, baslik, fontsize=12, fontweight="bold", va="top")
    r, c = zta_izgara(len(resimler))
    ust, alt, sol, sag = 0.95, 0.005, 0.005, 0.995
    hw, hh = (sag - sol) / c, (ust - alt) / r
    for j, yol in enumerate(resimler):
        i, k = divmod(j, c)
        ax = fig.add_axes([sol + k * hw, ust - (i + 1) * hh, hw, hh])
        ax.imshow(np.asarray(Image.open(yol).convert("RGB")))
        ax.axis("off")
    return fig


def zta_pdf(karar: str, yargi_yol: str, teyit_yol: Optional[str] = None, cikti: Optional[str] = None,
            tam: Optional[str] = None) -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = ZT.ZT_E
    TAM = zta_tam_coz(tam)
    if not os.path.exists(ZTA_ANAHTAR):
        raise ZTAHata("önce `aday`")
    A = json.load(open(ZTA_ANAHTAR, encoding="utf-8"))
    if A["karar"] != karar:
        raise ZTAHata(f"anahtar karar günü {A['karar']} != {karar}")
    an = A["aday"]
    try:
        Y = ZT.zt_yargi_oku(an, yargi_yol)
        TY = ZT.zt_teyit_oku(teyit_yol)
    except ZT.ZTHata as e:
        raise ZTAHata(str(e), e.kod) from e
    if cikti:
        os.makedirs(cikti, exist_ok=True)
    Yol = zta_cikti_yollari(karar, cikti)
    F = pd.read_pickle(ZTA_FIYAT)
    if ZM._zm_sha(ZTA_FIYAT) != A["fiyat_sha"]:
        raise ZTAHata("fiyat dosyası anahtardan sonra değişmiş")
    I = json.load(open(ZTA_INDIR, encoding="utf-8"))
    kod = {a: dict(v, ano=a, etiket=Y[a]) for a, v in an.items() if v["kol"] == "KOD"}
    dis = [dict(v, ano="-", etiket="-") for v in A["sira_disi"]]
    bos = [dict(v, ano="-", etiket="-") for v in A["bosluk"]]
    dvr = [dict(v, ano="-", etiket="-") for v in A["devralma"]]
    tum = list(kod.values()) + dis + bos + dvr
    for b in tum:
        t = TY.get(b["hisse"])
        b["teyit"] = t
        b["ayik"] = bool(t and t["durum"] == "devralma")
    seri: Dict[Tuple[str, str], pd.DataFrame] = {}

    def seri_al(b: Dict[str, Any]) -> pd.DataFrame:
        key = (b["hisse"], b["periyot"])
        if key not in seri:
            kt = pd.Timestamp(karar)
            d = F["veri"][b["hisse"]]
            dd, _ = Z3.z3_hazirla(d[d.index <= kt], False)
            seri[key] = Z3.z3_seriler(dd)[b["periyot"]]
        x = seri[key]
        if _zta_d(x.index[b["s"]]) != b["ilk"] or _zta_d(x.index[b["e"]]) != b["son"] or b["son_idx"] != len(x) - 1:
            raise ZTAHata(f"{b['ano']}: seri anahtarla uyuşmuyor")
        return x
    sirala = lambda L: sorted(L, key=lambda b: (0 if b["periyot"] == "haftalik" else 1, b["hisse"]))   # EK md. 5: haftalık önce
    evet, oteki = zta_tam_sec(list(kod.values()), TAM)   # EK 2: `evet` = tam sayfa olanlar (etiket sayfada yazmaz)
    say = {"aday": len(kod), "haftalik": sum(b["periyot"] == "haftalik" for b in kod.values()),
           "gunluk": sum(b["periyot"] == "gunluk" for b in kod.values()), "sira_disi": len(dis), "bosluk": len(bos), "devralma": len(dvr),
           "ayik": sum(b["ayik"] for b in tum), "kod_tum": len(kod) + len(dis) + len(bos) + len(dvr),
           **{e: sum(b["etiket"] == e for b in kod.values()) for e in ZTA_ETIKET}}

    def baslik(b: Dict[str, Any]) -> str:
        return f"{b['hisse']} · {ZTA_ADLAR[b['periyot']]} · {b['n']} mum ({b['k']} küçük) · {b['ilk']} .. {b['son']}"
    hucre_dir = os.path.join(ZTA_DIR, "_pdf_hucre")
    os.makedirs(hucre_dir, exist_ok=True)
    for f in os.listdir(hucre_dir):
        os.remove(os.path.join(hucre_dir, f))
    with PdfPages(Yol["pdf"], metadata={"Title": f"Küçük mum zemin taraması ABD {karar}", "Author": "", "Creator": "", "Producer": ""}) as pdf:
        f = _zta_kapak(plt, say, karar, bool(I.get("eksik_veri_uyarisi")), TAM)
        pdf.savefig(f)
        plt.close(f)
        for b in evet:
            x = seri_al(b)
            fig = ZT.zt_ciz(plt, x, b, baslik(b), E["sayfa_in"], gercek=True, onay_kutusu=True)
            fig.text(0.08, 0.905, f"Karar günü {b['son_mum']}; son küçük mumdan sonra {b['son_kucukten_beri']} mum (kutunun sağında).",
                     fontsize=11, va="top", color="0.25")
            t = b["teyit"]
            if t and t["durum"] != "temiz":
                fig.text(0.08, 0.015, f"Not ({t['durum']}): {t.get('not', '')}"[:160], fontsize=10, va="bottom", color="#b35806")
            pdf.savefig(fig)
            plt.close(fig)
        for i in range(0, len(oteki), E["levha_n"]):
            yollar = []
            for j, b in enumerate(oteki[i:i + E["levha_n"]]):
                fig = ZT.zt_ciz(plt, seri_al(b), b, f"{b['hisse']} · {ZTA_ADLAR[b['periyot']]} · {b['n']} mum · {b['etiket']}", E["hucre_in"],
                                gercek=True)
                y = os.path.join(hucre_dir, f"h{j}.png")
                fig.savefig(y, dpi=E["hucre_dpi"])
                plt.close(fig)
                yollar.append(y)
            fig = _zta_kucuk_sayfa(plt, yollar, "Öteki adaylar: kodun bulup benim " +
                                   " ya da ".join(ZTA_ETIKET_AD[e] for e in ZTA_ETIKET if e not in TAM) + " dediklerim")
            pdf.savefig(fig)
            plt.close(fig)
        bas = f"{'hisse':<10}{'periyot':<10}{'ilk':<12}{'son':<12}{'mum':>5}{'küçük':>7}  {'etiket':<8}veri notu"
        sat = []
        for b in sirala(tum):
            t = b["teyit"]
            notlar = [n for n in b["notlar"] if n != "BOŞLUK"] + (["BOŞLUK"] if b["bosluk"] else [])
            if b["ayik"]:
                notlar.append("devralma (teyitli)")
            elif t and t["durum"] != "temiz":
                notlar.append(f"{t['durum']}: {t.get('not', '')}"[:60])
            sat.append(f"{b['hisse']:<10}{ZTA_ADLAR[b['periyot']]:<10}{b['ilk']:<12}{b['son']:<12}{b['n']:>5}{b['k']:>7}  {b['etiket']:<8}"
                       f"{'; '.join(notlar)}")
        for i in range(0, max(1, len(sat)), E["tablo_satir"]):
            fig = ZT._zt_tablo_sayfa(plt, "Bütün bölgeler (kodun bulduğu)", [bas] + sat[i:i + E["tablo_satir"]])
            pdf.savefig(fig)
            plt.close(fig)
    for f in os.listdir(hucre_dir):
        os.remove(os.path.join(hucre_dir, f))
    os.rmdir(hucre_dir)
    metin = subprocess.run(["pdftotext", Yol["pdf"], "-"], capture_output=True, text=True, timeout=120).stdout
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+|getiri|isabet", metin, re.I):
        raise ZTAHata("PDF metin taraması: e-posta / getiri / isabet sözü")
    rows = []
    for b in sirala(tum):
        t = b["teyit"] or {}
        rows.append({"hisse": b["hisse"], "pazar": "ABD", "periyot": b["periyot"], "ilk": b["ilk"], "son": b["son"], "karar": karar,
                     "n": b["n"], "k": b["k"], "kutu_lo": b["lo"], "kutu_hi": b["hi"], "etiket": b["etiket"], "son_kucukten_beri": b["son_kucukten_beri"],
                     "karar_kapanis_yer": b["karar_kapanis_yer"], "cerceve_orani": b.get("b90"), "sira_puan": b.get("sira_puan"), "sira": b.get("sira"),
                     "govde_ort_yuzde": b.get("govde_ort_yuzde"), "doji_pay": b.get("doji_pay"),
                     **{k: (b["bilgi"] or {}).get(k) for k in ZTA_BILGI},
                     "bosluk": "; ".join(f"{d} {v:+.3f}" for d, v in b["bosluk"]), "notlar": "; ".join(b["notlar"]),
                     "devralma_not": b.get("devralma_not") or "", "teyit": t.get("durum", ""), "teyit_not": t.get("not", ""), "ayiklandi": b["ayik"]})
    pd.DataFrame(rows).to_csv(Yol["csv"], index=False)
    oz = json.load(open(ZTA_ADAY_OZET, encoding="utf-8"))
    ad = lambda per: ", ".join(b["hisse"] for b in evet if b["periyot"] == per) or "-"
    md = [f"# KÜÇÜK MUM · ZEMİN CANLI TARAMA, ABD ({karar}) - ÇALIŞMA", "",
          "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_ABD_IS_TANIMI_2026-12-07.md. Tanım ZEMİN v3 aynen; gösterilen = "
          f"'ZEMİN v3 adayı VE ana modelin {'/'.join(TAM)}'i' (tam sayfa; etiket sayfada yazmaz). " + "ÇALIŞMA listesidir: bu yöntem BIST kör setinde sınırda geçti (16 sayfada 14) ve ABD'de ilk kez "
          "deneniyor. Aday ya da öneri değildir; sonrası ölçülmedi; karar senin.", "",
          "ABD'de haftalık bölgeler önde; haftalıkta 5 mumluk dar kutu da kabul edildi (Cemal'in sözü; iş tanımı eki 0e9e1e8). Sıralama yalnız "
          "çerçeve oranı; levhaya haftalık en iyi 36, günlük en iyi 18.", "",
          f"- Evren {oz['evren']} (fon / ETF çıkan {oz['fon_cikan']}), indirilen {oz['indirilen']} ({oz['basari_payi']:.1%}), karar günü barı olan "
          f"{oz['karar_bar']} ({oz['karar_bar_payi']:.1%})" + (" - EKSİK VERİ UYARISI" if oz["eksik_veri_uyarisi"] else "")
          + f"; likidite / fiyat süzgecinden kalan {oz['suzgec_sonrasi']}.",
          f"- Ham bölge (son bölge açık ve geçerli): haftalık {oz['ham_aday']['haftalik']}, günlük {oz['ham_aday']['gunluk']}; V1 sonrası "
          f"{oz['V1_kalan']['haftalik']} / {oz['V1_kalan']['gunluk']}; V2 sonrası {oz['V2_kalan']['haftalik']} / {oz['V2_kalan']['gunluk']} "
          f"(İŞLEM AZ {oz['islem_az']}); V3 BOŞLUK {oz['V3_bosluk']['haftalik']} / {oz['V3_bosluk']['gunluk']}; teyitli devralma "
          f"{oz['devralma']['haftalik']} / {oz['devralma']['gunluk']}.",
          f"- Göze giden (sıralamada ilk 36 haftalık / 18 günlük) {say['aday']}: EVET {say['EVET']}, KISMEN {say['KISMEN']}, HAYIR {say['HAYIR']}; "
          f"bakılmadı (sıra dışı) {say['sira_disi']}; ayıklanan (teyit: devralma) {say['ayik']}.",
          "- " + zta_tam_metin(TAM),
          f"- Tam sayfa (ABD, haftalık; {'/'.join(TAM)}): {ad('haftalik')}", f"- Tam sayfa (ABD, günlük; {'/'.join(TAM)}): {ad('gunluk')}", "",
          "## Sınırlar", "- Yalnız ABD; evren 4 - 5 Aralık SEC evreni (bugün işlem gören şirketler).",
          "- Bölge SÜRERKEN görüldü; yöntem BIST kör setinde sınırda geçti (16 sayfada 14); ABD'de hiç sınanmadı.",
          "- Göze giden sayfalar bir SIRALAMAYLA sınırlandı (yalnız çerçeve oranı; eşik değil); sıra dışı kalanlara bakılmadı.",
          "- Haftalıkta en az 5 mum (ZEMİN v3'te 10); günlükte 10 aynen.",
          "- Tespitin yarısı ana modelin gözüdür, yeniden üretilebilir kod değildir.", "- Sonrası ölçülmedi.",
          "- ABD'de büyük açılış boşlukları çoğunlukla gerçek haberdir (bilanço vb.); BOŞLUK kapısı yine aynen uygulandı.",
          "- Adj Close indirme günündeki düzeltmeyi taşır (karar gününden sonraki temettü / bölünme fiyat düzeyini değiştirebilir; ölçüler oransal).", ""]
    ZM._zm_yaz(Yol["md"], "\n".join(md))
    return {"say": say, "tam": list(TAM), "evet_sayfa": len(evet), "tam_sayfa": len(evet), "oteki": len(oteki), "cikti": Yol}


# ============================================================ 6) TEST (3.4)
def zta_test() -> Dict[str, Any]:
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, bilgi: Any = None) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bilgi": bilgi})
        log_zta.info("test %s: %s", "GEÇTİ" if ok else "KALDI", ad)
    # (0) ZT test (içinde Z3 testi); çıktılar bu işin klasörüne (BIST klasöründeki kanıt dosyaları değişmez)
    eski = (ZT.ZT_TEST, ZT.ZT_DIR)
    ZT.ZT_TEST = os.path.join(ZTA_DIR, "zt_test_kopya.json")
    ZT.ZT_DIR = ZTA_DIR
    try:
        TT = ZT.zt_test()
        ekle(f"ZT test ({len(TT['beklenti'])} beklenti; içinde Z3 testi) EXIT 0", TT["gecti"])
    except Exception as e:  # noqa: BLE001
        ekle("ZT test EXIT 0", False, str(e)[:300])
    finally:
        ZT.ZT_TEST, ZT.ZT_DIR = eski
    # (a) sıralama (EK md. 2: yalnız çerçeve oranı): elle hesaplanmış beklenti
    #   haftalık 4 aday: b90 AAA 0,10; BBB 0,20; CCC 0,20; DDD 0,40 -> sıra 1; 2,5; 2,5; 4 (uzunluk etkisiz: CCC n 40, BBB n 20)
    #   eşitlikte sembol adı: BBB, CCC -> kes 2: levha AAA, BBB; sıra dışı CCC, DDD
    #   günlük: ZZZ 0,05 (1); AAB ve EEE 0,30 (2,5; ad sırası AAB, EEE)
    mk = lambda h, p, b, n: {"hisse": h, "periyot": p, "b90": b, "n": n, "notlar": []}
    L = [mk("BBB", "haftalik", 0.20, 20), mk("AAA", "haftalik", 0.10, 5), mk("DDD", "haftalik", 0.40, 90), mk("CCC", "haftalik", 0.20, 40),
         mk("EEE", "gunluk", 0.30, 25), mk("AAB", "gunluk", 0.30, 10), mk("ZZZ", "gunluk", 0.05, 60)]
    lev, dis = zta_sirala(L, {"haftalik": 2, "gunluk": 18})
    pu = {b["hisse"]: b["sira_puan"] for b in lev + dis}
    ok_a = ([b["hisse"] for b in lev] == ["AAA", "BBB", "ZZZ", "AAB", "EEE"] and [b["hisse"] for b in dis] == ["CCC", "DDD"]
            and pu == {"AAA": 1.0, "BBB": 2.5, "CCC": 2.5, "DDD": 4.0, "ZZZ": 1.0, "AAB": 2.5, "EEE": 2.5}
            and all("bakılmadı (sıra dışı)" in b["notlar"] for b in dis) and not any(b["notlar"] for b in lev)
            and [b["sira"] for b in lev] == [1, 2, 1, 2, 3])
    lev0, dis0 = zta_sirala([mk(f"H{i:02d}", "haftalik", 0.01 * (i + 1), 5) for i in range(40)]
                            + [mk(f"G{i:02d}", "gunluk", 0.01 * (i + 1), 10) for i in range(20)], ZTA_E["levha_kes"])
    ok_a2 = (ZTA_E["levha_kes"] == {"haftalik": 36, "gunluk": 18} and ZTA_E["rast_n"] == 6
             and sum(b["periyot"] == "haftalik" for b in lev0) == 36 and sum(b["periyot"] == "gunluk" for b in lev0) == 18
             and [b["hisse"] for b in dis0] == ["H36", "H37", "H38", "H39", "G18", "G19"])
    nan_l, nan_d = zta_sirala([mk("NAN", "gunluk", float("nan"), 50), mk("OKK", "gunluk", 0.9, 50)], {"haftalik": 36, "gunluk": 1})
    ekle("(a) sıralama yalnız çerçeve oranı (uzunluk etkisiz): puanlar 1 / 2,5 / 2,5 / 4; eşitlikte sembol adı; kesim haftalık 36, günlük 18, "
         "rastgele 6; 40 + 20 adayda 36 + 18 levha, 4 + 2 sıra dışı; NaN oran en sona",
         ok_a and ok_a2 and [b["hisse"] for b in nan_l] == ["OKK"], {"lev": [b["hisse"] for b in lev], "puan": pu})
    # (a2) çerçeve oranı elle: günlük, çerçeve 90 mum boy 4 (H - L), bölge 30 mum boy 1 -> 1 / 4 = 0,25; boyların 90. yüzdeliği:
    #      çerçevede 89 mum boy 4 + 1 mum boy 40 -> np.percentile 90 = 4 (sıralı 90 değerin %90'ı 81. ve 82. arası, ikisi de 4)
    S = ZT.zt_sent_kur()
    d = ZT._zt_sent(*S["i"])
    Hs = ZT.zt_hisse(d, _zta_d(d.index[-1]), d.index[-20:])
    b = Hs["per"]["gunluk"]["aday"]
    x = Hs["per"]["gunluk"]["x"]
    b90 = zta_b90(x, b["s"], b["e"], "gunluk")
    P, A_ = S["i"]
    A2 = list(A_)
    A2[250] = 40.0
    d2 = ZT._zt_sent(P, A2)
    H2 = ZT.zt_hisse(d2, _zta_d(d2.index[-1]), d2.index[-20:])
    b2 = H2["per"]["gunluk"]["aday"]
    b90_2 = zta_b90(H2["per"]["gunluk"]["x"], b2["s"], b2["e"], "gunluk") if b2 else None
    A3 = list(A_)
    A3[209] = 400.0                         # çerçevenin bir mum DIŞINDA: oran değişmez
    d3 = ZT._zt_sent(P, A3)
    H3 = ZT.zt_hisse(d3, _zta_d(d3.index[-1]), d3.index[-20:])
    b3 = H3["per"]["gunluk"]["aday"]
    b90_3 = zta_b90(H3["per"]["gunluk"]["x"], b3["s"], b3["e"], "gunluk") if b3 else None
    ekle("(a2) çerçeve oranı: bölge boy 1 / çerçeve boy 4 = 0,25; çerçevede tek büyük mum 90. yüzdeliği değiştirmez; çerçeve dışı mum etkisiz",
         abs(b90 - 0.25) < 1e-9 and b90_2 is not None and abs(b90_2 - 0.25) < 1e-9 and b90_3 is not None and abs(b90_3 - 0.25) < 1e-9,
         {"b90": b90, "b90_2": b90_2, "b90_3": b90_3})
    # (b) likidite / fiyat kapısı (sınır dahil): 20 geçerli günde kapanış 10 $, hacim 500.000 -> işlem değeri 5.000.000 (>= 5 M: geçer);
    #     hacim 499.999 -> 4.999.990 (kalır); son kapanış 2,00 geçer, 1,99 kalır; hacimsiz / H = L günler ortancaya girmez
    def lik_d(close: float, vol: float, son_close: Optional[float] = None, bozuk: int = 0) -> pd.DataFrame:
        idx = pd.bdate_range("2026-11-02", periods=25)
        C = np.full(25, close)
        if son_close is not None:
            C[-1] = son_close
        V = np.full(25, vol)
        Hh, Ll = C * 1.01, C * 0.99
        for j in range(bozuk):
            V[-1 - 2 * j] = 0.0
        return pd.DataFrame({"Open": C, "High": Hh, "Low": Ll, "Close": C, "Adj Close": C, "Volume": V}, index=idx)
    k_b = "2026-12-04"
    r1 = zta_likidite(lik_d(10.0, 500000.0), k_b)
    r2 = zta_likidite(lik_d(10.0, 499999.0), k_b)
    r3 = zta_likidite(lik_d(10.0, 1e6, son_close=2.00), k_b)
    r4 = zta_likidite(lik_d(10.0, 1e6, son_close=1.99), k_b)
    dz = lik_d(10.0, 500000.0)
    dz.loc[dz.index[-5:], "Volume"] = 1e3            # son 5 gün çok az hacim: ortanca (20 günün) yine 5 M
    r5 = zta_likidite(dz, k_b)
    dz2 = lik_d(10.0, 500000.0)
    dz2.loc[dz2.index[-11:], "Volume"] = 1e3          # son 11 gün az hacim: 20 günün 11'i 10.000 -> ortanca 10.000, kalır
    r6 = zta_likidite(dz2, k_b)
    dz3 = lik_d(10.0, 500000.0)
    dz3.loc[dz3.index[-3:], ["Volume"]] = 0.0         # hacimsiz günler atlanır; kalan 20 geçerli gün 5 M
    r7 = zta_likidite(dz3, k_b)
    dfut = pd.concat([lik_d(10.0, 500000.0), pd.DataFrame({"Open": [1.0], "High": [1.1], "Low": [0.9], "Close": [1.0], "Adj Close": [1.0],
                                                           "Volume": [1.0]}, index=[pd.Timestamp("2026-12-07")])])
    r8 = zta_likidite(dfut, "2026-11-27")
    ekle("(b) likidite / fiyat kapısı: 5.000.000 geçer, 4.999.990 kalır; kapanış 2,00 geçer, 1,99 kalır; ortanca 20 geçerli gün; hacimsiz gün atlanır; "
         "karar sonrası bar etkisiz", r1["gecti"] and not r2["gecti"] and r3["gecti"] and not r4["gecti"] and r5["gecti"] and not r6["gecti"]
         and r7["gecti"] and abs(r7["likidite"] - 5e6) < 1e-6 and r8["gecti"] and r8["kapanis"] == 10.0,
         {k: v for k, v in zip("12345678", (r1, r2, r3, r4, r5, r6, r7, r8))})
    # (c) devralma listesindeki ad aday olmaz (son tabloda 'devralma'); ilan tarihi karar gününden sonra olan ayıklanmaz
    bo = {"periyot": "gunluk", "V1": True, "V2": True, "bosluk": [], "notlar": [], "n": 30}
    ham = [dict(bo, hisse="DVR"), dict(bo, hisse="TMZ"), dict(bo, hisse="BOS", bosluk=[("2026-01-02", 0.3)], notlar=["BOŞLUK"]),
           dict(bo, hisse="DVB", bosluk=[("2026-01-02", 0.3)], notlar=["BOŞLUK"]), dict(bo, hisse="IAZ", V2=False)]
    K = zta_siniflandir(ham, {"DVR": "x", "DVB": "y"})
    T = pd.read_csv(ZTA_DEVRALMA, dtype=str, keep_default_na=False)
    T = T[T.pazar.str.upper() == "ABD"]
    gercek = zta_devralma(k_b)
    erken = zta_devralma("2026-07-01")
    son_il = {r.sembol.upper() for r in T.itertuples() if r.ilan_tarihi and pd.Timestamp(r.ilan_tarihi) > pd.Timestamp("2026-07-01")}
    bek_c = {r.sembol.upper() for r in T.itertuples() if not r.ilan_tarihi or pd.Timestamp(r.ilan_tarihi) <= pd.Timestamp(k_b)}
    ok_c = ([b["hisse"] for b in K["temiz"]] == ["TMZ"] and [b["hisse"] for b in K["devralma"]] == ["DVR"]
            and "devralma" in K["devralma"][0]["notlar"] and [b["hisse"] for b in K["bosluk"]] == ["BOS", "DVB"]
            and len(K["v1"]) == 5 and len(K["v2"]) == 4 and set(gercek) == bek_c and len(bek_c) > 0
            and not (son_il & set(erken)) and len(son_il) > 0)
    ekle("(c) teyitli devralma aday olmaz (ayrı listede 'devralma' notuyla); BOŞLUK önce ayrılır; ilan tarihi karar gününden sonra olan alınmaz",
         ok_c, {"temiz": [b["hisse"] for b in K["temiz"]], "devralma_abd": len(gercek), "erken_alinmayan": len(son_il)})
    # (d) karar gününden sonraki barlar değişince aday, likidite kapısı ve çerçeve oranı DEĞİŞMEZ (ayir + hisse + b90 zinciri)
    def zincir(dfr: pd.DataFrame, karar: str) -> Tuple[Any, ...]:
        D = pd.concat({"SNT": dfr}, axis=1)
        dd = zta_ayir(D, ["SNT"], karar)["SNT"]
        tk = dd.index[-20:]
        Hq = ZT.zt_hisse(dd, karar, tk)
        bq = Hq["per"]["gunluk"]["aday"]
        lq = zta_likidite(dd, karar)
        return (None if bq is None else (bq["s"], bq["e"], bq["n"], bq["k"], bq["durum"], bq["lo"], bq["hi"],
                                          round(zta_b90(Hq["per"]["gunluk"]["x"], bq["s"], bq["e"], "gunluk"), 12)), lq["gecti"], lq["likidite"])
    d0 = ZT._zt_sent(*S["i"])
    d0["Volume"] = 1e6
    kar0 = _zta_d(d0.index[-1])
    z0 = zincir(d0, kar0)
    gel = []
    for Pg, Ag in ((P + [130.0] * 25, A_ + [9.0] * 25), (P + [60.0, 140.0] * 12, A_ + [1.0, 20.0] * 12)):
        dg = ZT._zt_sent(Pg, Ag, V=[1e6] * len(Pg))
        gel.append(zincir(dg, kar0))
    ekle("(d) karar gününden sonraki barlar (iki farklı gelecek) değişince aday, likidite kapısı ve çerçeve oranı aynı",
         z0[0] is not None and all(g == z0 for g in gel), {"z0": z0, "gelecek": gel})
    # (e) toplu indirme çıktısı sembol başına doğru ayrılır: (sembol, alan) ve (alan, sembol) yönelimi; tamamen boş sembol atılır;
    #     tek sembol tek düzeyli; karar sonrası bar atılır; tz'li index tz'siz güne çevrilir
    idx = pd.date_range("2026-12-01", periods=5, freq="B", tz="America/New_York")
    alan = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]

    def tablo(k: float) -> pd.DataFrame:
        return pd.DataFrame({a: np.arange(5, dtype=float) + k + j * 0.1 for j, a in enumerate(alan)}, index=idx)
    TA, TB = tablo(10.0), tablo(20.0)
    TC = tablo(30.0) * np.nan
    D1 = pd.concat({"AAA": TA, "BBB": TB, "CCC": TC}, axis=1)
    D2 = D1.swaplevel(0, 1, axis=1).sort_index(axis=1)
    o1 = zta_ayir(D1, ["AAA", "BBB", "CCC", "YOK"], "2026-12-04")
    o2 = zta_ayir(D2, ["AAA", "BBB", "CCC"], "2026-12-04")
    o3 = zta_ayir(TA, ["AAA"], "2026-12-04")
    try:
        zta_ayir(TA, ["AAA", "BBB"], "2026-12-04")
        tek_hata = False
    except ZTAHata:
        tek_hata = True
    ok_e = (set(o1) == {"AAA", "BBB"} and set(o2) == {"AAA", "BBB"} and set(o3) == {"AAA"}
            and float(o1["AAA"]["Close"].iloc[0]) == 10.3 and float(o1["BBB"]["Close"].iloc[0]) == 20.3
            and float(o2["BBB"]["Volume"].iloc[-1]) == 20.5 + 3 and float(o1["AAA"]["Adj Close"].iloc[2]) == 12.4
            and len(o1["AAA"]) == 4 and o1["AAA"].index[-1] == pd.Timestamp("2026-12-04") and o1["AAA"].index.tz is None
            and list(o1["AAA"].columns) == alan and o2["AAA"].equals(o1["AAA"]) and o3["AAA"].equals(o1["AAA"]) and tek_hata)
    ekle("(e) toplu indirme: (sembol, alan) ve (alan, sembol) çok düzeyli sütun sembol başına doğru ayrılır; boş / olmayan sembol atılır; "
         "tek sembol; karar sonrası bar atılır; tz'siz gün", ok_e, {"o1": sorted(o1), "o2": sorted(o2)})
    # (h) EK md. 1: haftalıkta en az 5 mum, günlükte 10; Z3_E["bolge_n"] çıkışta 10
    #   seri A: 1500 iş günü (300 tam hafta; boy 4, kapanış 100) + 25 gün boy 1 = son 5 HAFTA küçük (haftalık boy 1) ve 25 GÜN küçük
    #     -> haftalık aday ilk 0 tabanlı 300, n 5, k 5; günlük aday n 25
    #   seri B: 1500 + 5 gün boy 1 -> günlükte 5 küçük mum: zta_hisse günlük aday YOK (10 aynen); aynı seri bolge_n 5 bağlamında n 5 aday
    #     (engelleyenin yalnız mum sayısı olduğu); haftalıkta son hafta tek mum (n 1) -> aday yok
    pA = ZT._zt_sent([100.0] * 1525, [4.0] * 1500 + [1.0] * 25, V=[1e6] * 1525)
    pB = ZT._zt_sent([100.0] * 1505, [4.0] * 1500 + [1.0] * 5, V=[1e6] * 1505)
    once_n = Z3.Z3_E["bolge_n"]
    HA = zta_hisse(pA, _zta_d(pA.index[-1]), pA.index[-20:])
    HB = zta_hisse(pB, _zta_d(pB.index[-1]), pB.index[-20:])
    with zta_bolge_n(5):
        HB5 = ZT.zt_hisse(pB, _zta_d(pB.index[-1]), pB.index[-20:])
    try:
        with zta_bolge_n(5):
            raise ValueError("bilerek")
    except ValueError:
        pass
    ha, ga = HA["per"]["haftalik"]["aday"], HA["per"]["gunluk"]["aday"]
    gb, hb, gb5 = HB["per"]["gunluk"]["aday"], HB["per"]["haftalik"]["aday"], HB5["per"]["gunluk"]["aday"]
    ozt = lambda b: None if b is None else (b["s"], b["n"], b["k"], b["durum"])
    ok_h5 = (once_n == 10 and Z3.Z3_E["bolge_n"] == 10 and ha is not None and (ha["s"], ha["n"], ha["k"]) == (300, 5, 5)
             and ga is not None and (ga["n"], ga["k"]) == (25, 25) and gb is None and hb is None and gb5 is not None and (gb5["n"], gb5["k"]) == (5, 5))
    ekle("(h) haftalıkta 5 mumluk gömülü zemin aday (ilk 301. hafta, n 5, k 5); günlükte 5 mumluk zemin aday değil (bolge_n 5 bağlamında olurdu); "
         "çıkışta ve hatada Z3_E['bolge_n'] == 10", ok_h5, {"ha": ozt(ha), "ga": ozt(ga), "gb": ozt(gb), "hb": ozt(hb), "gb5": ozt(gb5),
                                                          "bolge_n": Z3.Z3_E["bolge_n"]})
    # (i) gövde bilgi sütunu elle: açılış 100, kapanış 100 / 100,4 / 101 / 99 -> gövde % 0; 0,4; 1; 1 -> ortanca 0,7; doji payı 2 / 4
    xg = pd.DataFrame({"Open": [100.0] * 4, "Close": [100.0, 100.4, 101.0, 99.0]})
    gv = zta_govde(xg, 0, 3)
    ekle("(i) gövde ortancası %0,7, doji payı 0,5 (elle)", abs(gv["govde_ort_yuzde"] - 0.7) < 1e-9 and gv["doji_pay"] == 0.5, gv)
    # (j) EK 2: --tam seçimi. Uydurma yargı: 4 EVET, 5 KISMEN, 3 HAYIR; 1 EVET + 1 KISMEN teyitli devralma.
    #     EVET,KISMEN -> tam = (4-1) + (5-1) = 7, küçük resim 3; varsayılan -> tam 3 (eski sayı), küçük resim 4 + 3 = 7.
    uy = []
    for i, (et, per) in enumerate([("EVET", "gunluk"), ("EVET", "haftalik"), ("EVET", "haftalik"), ("EVET", "gunluk"),
                                   ("KISMEN", "gunluk"), ("KISMEN", "haftalik"), ("KISMEN", "gunluk"), ("KISMEN", "haftalik"), ("KISMEN", "gunluk"),
                                   ("HAYIR", "haftalik"), ("HAYIR", "gunluk"), ("HAYIR", "gunluk")]):
        uy.append({"hisse": f"T{i:02d}", "periyot": per, "etiket": et, "sira": 12 - i, "ayik": i in (0, 4)})
    t2, o2 = zta_tam_sec(uy, zta_tam_coz("EVET,KISMEN"))
    t1, o1 = zta_tam_sec(uy, zta_tam_coz(None))
    sira_ok = all((0 if a["periyot"] == "haftalik" else 1, a["sira"]) <= (0 if b["periyot"] == "haftalik" else 1, b["sira"])
                  for a, b in zip(t2, t2[1:]))
    try:
        zta_tam_coz("EVET,BELKI")
        kotu = False
    except ZTAHata:
        kotu = True
    m2 = zta_tam_metin(zta_tam_coz("kismen, evet"))
    ekle("(j) --tam EVET,KISMEN: tam = EVET + KISMEN - teyitli devralma (7); varsayılan eski sayı (3); sıra haftalık önce, içinde çerçeve sırası; "
         "devralma hiçbir yerde; geçersiz etiket durur; metin",
         len(t2) == 7 and len(o2) == 3 and len(t1) == 3 and len(o1) == 7 and sira_ok and t2[0]["periyot"] == "haftalik"
         and not any(b["ayik"] for b in t2 + o2 + t1 + o1) and kotu
         and m2 == "Tam sayfalar: kodun bulup benim gözümle 'evet' ya da 'kısmen' dediklerim (hangisi olduğu sayfada yazmaz). "
                   "Sonda küçük resimler: 'hayır' dediklerim."
         and zta_tam_metin(("EVET",)).startswith("Tam sayfalar: kodun bulup benim gözümle 'evet' dediklerim. Sonda"),
         {"tam2": len(t2), "kucuk2": len(o2), "tam1": len(t1), "kucuk1": len(o1), "sira": [b["hisse"] for b in t2]})
    # (f) küçük resim ızgarası sayfayı doldurur; evren / fon listesi okunur ve tekil
    ok_f = [zta_izgara(n) for n in range(1, 7)] == [(1, 1), (1, 2), (2, 2), (2, 2), (2, 3), (2, 3)]
    try:
        ev, EV = zta_evren()
        fon, _k = zta_fon_listesi()
        ok_g = len(ev) == len(set(ev)) == EV["fon_sonrasi"] and not (set(ev) & fon) and EV["evren"] >= EV["fon_sonrasi"] > 1000
        bilgi_g = EV
    except Exception as e:  # noqa: BLE001
        ok_g, bilgi_g = False, str(e)[:200]
    ekle("(f) küçük resim ızgarası 1x1 / 1x2 / 2x2 / 2x3; evren tekil, fon / ETF çıkarılmış", ok_f and ok_g, bilgi_g)
    # (g) levha düzen denetimi ABD evren sembolleriyle: başlık sözcükleri ('mum', 'günlük', 'haftalık') evrende sembol değil
    try:
        semb = set(zta_evren()[0])
        cak = sorted(w for w in ("MUM", "GÜNLÜK", "HAFTALIK", "GUNLUK") if w in semb)
        ok_h = not cak
    except Exception as e:  # noqa: BLE001
        ok_h, cak = False, str(e)[:200]
    ekle("(g) levha başlık sözcükleri ABD evreninde sembol değil (düzen denetimi yanlış alarm vermez)", ok_h, cak)
    R = {"surum": ZTA_SURUM, "kod_sha": ZM._zm_sha(_ZTA_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(b["gecti"] for b in bek), "beklenti": bek}
    ZM._zm_json(ZTA_TEST, R)
    if not R["gecti"]:
        raise ZTAHata("test tutmadı (bkz. zemin_tara_abd_test.json)")
    return R


def _cakisma_kontrol_zta(_once=_CK_ONCE_ZTA, _dosya="kucuk_mum_zemin_tara_abd.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZTA", {})
    atla = ("_CK_ONCE_ZTA", "_CK_KAYIT_ZTA", "_cakisma_kontrol_zta", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "subprocess", "logging", "argparse", "traceback", "time",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "Z3", "ZM", "ZK", "ZT", "_p", "_h", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zta()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN canlı tarama, ABD (çalışma; kod + göz)")
    ap.add_argument("komut", choices=["test", "indir", "aday", "pdf"])
    ap.add_argument("--karar", default=ZTA_KARAR)
    ap.add_argument("--yargi", default=None)
    ap.add_argument("--teyit", default=None)
    ap.add_argument("--cikti", default=None)
    ap.add_argument("--tam", default="EVET", help="tam sayfa olacak etiketler, virgüllü (EK 2); varsayılan EVET")
    a = ap.parse_args()
    kod = 0
    try:
        pd.Timestamp(a.karar)
        if a.komut == "test":
            T = zta_test()
            _zta_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}")
        elif a.komut == "indir":
            R = zta_indir(a.karar)
            _zta_gunluk("indir", 0, f"evren {R['evren']}, başarılı {R['basarili']}, karar barı {R['karar_bar']}, süzgeç {R['suzgec_sonrasi']}")
        elif a.komut == "aday":
            O = zta_aday(a.karar)
            _zta_gunluk("aday", 0, f"sayfa {O['sayfa']} levha {O['levha']} rastgele {O['rastgele']} sira_disi {O['sira_disi']}")
        else:
            P = zta_pdf(a.karar, a.yargi, a.teyit, a.cikti, a.tam)
            _zta_gunluk("pdf", 0, f"evet {P['evet_sayfa']} öteki {P['oteki']} çıktı {P['cikti']['pdf']}")
    except ZTAHata as e:
        kod = e.kod
        log_zta.error("DUR (EXIT %d): %s", kod, e)
        _zta_gunluk(a.komut, kod, str(e))
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zta.error("HATA: %s\n%s", e, traceback.format_exc())
        _zta_gunluk(a.komut, 1, str(e))
    if a.komut == "aday" and kod != 0:
        try:
            ZM._zm_yaz(ZTA_BITTI, f"EXIT {kod} | evren - | suzgec_sonrasi - | indirilen - | aday_h - | aday_g - | bosluk - | devralma - | "
                                  "levhada - | sira_disi - | rastgele - | levha -\n")
        except Exception:  # noqa: BLE001
            pass
    sys.exit(kod)
