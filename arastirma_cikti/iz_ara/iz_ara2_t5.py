# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 — T5 İHMAL / ZORUNLU SATIŞ (iş tanımı arastirma_cikti/iz_ara/IZ_ARA2_IS_TANIMI_2026-12-08.md,
bölüm 3 T5; ön kayıt commit 0abdd56). Uygulama ayrıntıları ölçümden ÖNCE IZ_ARA2_T5_KONTROL.md'de (U1 - U16).

Önek `t5_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py 1.1; DEĞİŞTİRİLMEZ, içe aktarılır) ve T0 verisiyle (IA_SCR/veri2).

Hipotezler (yön, eşik, ufuk iş tanımından; değiştirilmez):
  N1 SPIN-OFF [yukarı; ufuk 250]: ilk '10-12B' filingDate F0, panelde ilk geçerli bar B0; F0 <= B0 <= F0 + 400 gün,
     B0 >= 2013-03-01; SIC 6770, [F0 - 400, B0] içinde 424B4 ve SPAC benzeri (ilk 60 gün kapanış 9,50 - 10,50 $ ve
     günlük boy ortancası < %0,5) hariç; t = B0'dan itibaren 125. geçerli bar. PL2: aynı şirket, t2 >= t + 250
     geçerli bar. Doz (bilgi): ilk 20 günün DV ortancası (beklenen rho < 0). Bilgi kolu N1b: t = 5. geçerli bar,
     eş = aynı gün L evreninde aynı SIC ilk iki hane + aynı LİK yarısı; h = 60 ve 250; karar yok.
  N2 S&P 500'DEN ÇIKARMA [yukarı; ufuk 60]: Wikipedia 'neden' metin süzgeci; sembol eşleme (panel / tickers /
     formerNames); t = Wikipedia tarihinden önceki son işlem günü. PL2: aynı şirket, olaydan en az 120 geçerli bar
     uzak. Doz (bilgi): son 250 gün getirisi (beklenen rho < 0).
  KALİBRASYON 250: olaysız rastgele kümeler (n 100 / 300; aylara N1 olayları gibi kümelenmiş; 200 tekrar):
     yanlış ADAY payı ve gömülü +5 / +10 / +20 puan yakalama.

SIRA (değişmez): kontrol kapısı -> olay -> test -> kalibrasyon -> plasebo -> kos (BİR KEZ) -> dogrula.
Komutlar:  python -I iz_ara2_t5.py olay | test | kalibrasyon | plasebo | kos | dogrula
Ortam: IA_SCR (ortak cetvel; fiyat yolu buradan türer). Ham satırlar yalnız IA_SCR/t5 altına yazılır.
Colab notu: kod değişirse çalışma zamanını yeniden başlatın (exec önbelleği).
"""
from __future__ import annotations

_CK_ONCE_T5 = {k: id(v) for k, v in globals().items()}

import os
import re
import sys
import glob
import gzip
import html as _t5_html
import json
import time
import heapq
import pickle
import logging
import argparse
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

t5_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t5_REPO = os.path.abspath(os.path.join(t5_DIZIN, "..", ".."))
if t5_DIZIN not in sys.path:
    sys.path.insert(0, t5_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
t5_SURUM = "iz_ara2_t5 1.0 (2026-12-08; Devir 2 T5)"
t5_SCR = os.path.join(C.IA_SCR, "t5")
t5_VERI2 = os.path.join(C.IA_SCR, "veri2")
t5_KONTROL = os.path.join(t5_DIZIN, "IZ_ARA2_T5_KONTROL.md")
t5_SONUC = os.path.join(t5_DIZIN, "iz_ara2_t5_sonuc.json")
t5_KAL = os.path.join(t5_DIZIN, "iz_ara2_kalibrasyon250.json")
t5_ESIK = C.IA_ESIK_L                      # L evreni DV20 >= 500 bin $
t5_HARIC_GERI = 249                        # "son 250 günde" (t-249 .. t)
t5_N1_FORM = "10-12B"
t5_N1_IHRAC = "424B4"
t5_N1_GUN = 400                            # F0 <= B0 <= F0 + 400 takvim günü; 424B4 penceresi F0 - 400
t5_N1_B0_MIN = pd.Timestamp("2013-03-01")
t5_N1_BAR = 125                            # t = B0'dan itibaren 125. geçerli bar
t5_N1B_BAR = 5                             # N1b: t = 5. geçerli bar
t5_N1_SIC_HARIC = "6770"
t5_SPAC_BAR = 60
t5_SPAC_ALT, t5_SPAC_UST, t5_SPAC_BOY = 9.50, 10.50, 0.005
t5_N1_DOZ_BAR = 20
t5_N1B_MIN_ES = 15
t5_N2_TEKIL = 60                           # K4: aynı sembolde 60 işlem günü içinde tek olay
t5_N2_ICERIR = re.compile(r"market cap|capitali[sz]ation|MidCap|SmallCap|S&P 400|S&P 600|moved|rebalanc|"
                          r"no longer representative|criteria", re.I)
t5_N2_ICERMEZ = re.compile(r"acqui|merg|bought|spin|spun|split|bankrupt|takeover|purchase|buyout|private|delist", re.I)
t5_TEKRAR = 200
t5_MIN_N = 100
t5_KAL_NLER = (100, 300)
t5_KAL_ETKI = (0.05, 0.10, 0.20)
t5_KAL_ESIK_YANLIS = 0.05
t5_HIP: Dict[str, Dict[str, Any]] = {
    "N1": {"ad": "SPIN-OFF", "yon": "yukari", "h": 250, "bilgi_h": (60,), "anlamli": 0.10, "pl2_mod": "sonra",
           "pl2_uzak": 250, "doz": "dv_ilk20"},
    "N2": {"ad": "S&P 500'DEN ÇIKARMA", "yon": "yukari", "h": 60, "bilgi_h": (20, 250), "anlamli": 0.05,
           "pl2_mod": "iki", "pl2_uzak": 120, "doz": "r250_once"},
}
t5_DUZEY = {"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}

_log = logging.getLogger("iz_ara2_t5")
if not _log.handlers:
    _h5 = logging.StreamHandler(sys.stderr)
    _h5.setFormatter(logging.Formatter("%(asctime)s t5 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h5)
    _log.setLevel(logging.INFO)


class T5Hata(RuntimeError):
    """T5 ölçüm hatası (veri / sıra / girdi)."""


_t5_BELLEK: Dict[str, Any] = {}


def _t5_dosya_log() -> None:
    os.makedirs(t5_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(t5_SCR, "t5.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s t5 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _t5_json_yaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gecici = yol + ".tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gecici, yol)
    return yol


# ------------------------------------------------------------------ KAPI / VERİ
def t5_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t5_REPO not in sys.path:
        sys.path.insert(0, t5_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t5_KONTROL)
    _t5_dosya_log()


def _t5_yol(ad: str) -> str:
    yol = os.path.join(t5_VERI2, ad)
    if not os.path.exists(yol):
        raise T5Hata(f"T0 verisi yok: {yol}")
    return yol


def t5_sec_oku() -> pd.DataFrame:
    """sec_tum.parquet'ten yalnız N1'in formları ('10-12B', '424B4'): sembol, cik, form, filingDate."""
    S = pd.read_parquet(_t5_yol("sec_tum.parquet"), columns=["sembol", "cik", "form", "filingDate"])
    S = S[S["form"].isin([t5_N1_FORM, t5_N1_IHRAC])].copy()
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    return S.reset_index(drop=True)


def t5_sirket_oku() -> pd.DataFrame:
    return pd.read_parquet(_t5_yol("sirket.parquet"))


def t5_wiki_oku() -> pd.DataFrame:
    W = pd.read_csv(_t5_yol("sp500_degisim.csv"), dtype=str)
    W["tarih"] = pd.to_datetime(W["tarih"]).astype("datetime64[ns]")
    return W


def t5_bolunme_oku() -> pd.DataFrame:
    B = pd.read_parquet(_t5_yol("bolunme.parquet"))
    B["tarih"] = pd.to_datetime(B["tarih"]).astype("datetime64[ns]")
    return B


def t5_fiyat_ham() -> Dict[str, pd.DataFrame]:
    """fiyat_2013.pkl 'veri' sözlüğü (Yahoo; Close / Open / High / Low bölünme düzeltmeli)."""
    if "ham" not in _t5_BELLEK:
        _log.info("ham fiyat dosyası okunuyor: %s", C.IA_FIYAT)
        d = pickle.load(open(C.IA_FIYAT, "rb"))
        if not isinstance(d, dict) or "veri" not in d:
            raise T5Hata("fiyat dosyası beklenen yapıda değil")
        _t5_BELLEK["ham"] = d["veri"]
    return _t5_BELLEK["ham"]


def t5_carpan(bol: pd.DataFrame, sembol: str, tarih: pd.DatetimeIndex) -> np.ndarray:
    """Düzeltmeyi geri alma çarpanı: her gün d için d'den SONRAKİ (tarih > d) bütün bölünme oranlarının çarpımı
    (oran = yeni pay / eski pay; kesik sonrası bölünmeler dahil, veri raporu HATA 1)."""
    b = bol[bol["sembol"] == sembol].sort_values("tarih")
    if len(b) == 0:
        return np.ones(len(tarih))
    bt = b["tarih"].to_numpy("datetime64[ns]")
    o = b["oran"].to_numpy(float)
    suf = np.ones(len(o) + 1)
    for k in range(len(o) - 1, -1, -1):
        suf[k] = suf[k + 1] * o[k]
    idx = np.searchsorted(bt, pd.DatetimeIndex(tarih).to_numpy("datetime64[ns]"), side="right")
    return suf[idx]


def t5_ham_seri(semboller, tarih: pd.DatetimeIndex, bol: pd.DataFrame,
                veri: Optional[Dict[str, pd.DataFrame]] = None) -> Dict[str, Dict[str, np.ndarray]]:
    """Panel takvimine hizalı düzeltilmemiş kapanış (Close x sonraki bölünme çarpımı) ve günlük boy (H - L) / C."""
    V = veri if veri is not None else t5_fiyat_ham()
    out: Dict[str, Dict[str, np.ndarray]] = {}
    for s in semboller:
        if s not in V:
            continue
        df = V[s]
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        c = df["Close"].to_numpy(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            boy = (df["High"].to_numpy(float) - df["Low"].to_numpy(float)) / c
        out[s] = {"kapanis_ham": c * t5_carpan(bol, s, tarih), "boy": boy}
    return out


# ------------------------------------------------------------------ N1 OLAY KURUCU (getiri okumaz)
def t5_n1_kur(S: pd.DataFrame, sic: Dict[str, str], tarih: pd.DatetimeIndex, sem: List[str], gec: np.ndarray,
              ham: Dict[str, Dict[str, np.ndarray]]) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """N1 (U2). Girdi: SEC satırları (sembol, form, filingDate), SIC sözlüğü, panel takvimi, sembol listesi, geçerli
    bar matrisi (T x N), düzeltilmemiş kapanış / boy serileri (yalnız aday semboller). Yalnız B0'dan t'ye kadarki
    bilgi kullanılır. Dönüş: olaylar, durum tablosu (her 10-12B sembolü ve nedeni), sayım."""
    jmap = {s: k for k, s in enumerate(sem)}
    f10 = S[S["form"] == t5_N1_FORM].groupby("sembol")["filingDate"].min()
    i424 = {s: g["filingDate"].to_numpy("datetime64[ns]") for s, g in S[S["form"] == t5_N1_IHRAC].groupby("sembol")}
    gun = pd.Timedelta(days=t5_N1_GUN)
    durum: List[Dict[str, Any]] = []
    olay: List[Dict[str, Any]] = []
    for s in sorted(f10.index):
        F0 = pd.Timestamp(f10[s])
        k: Dict[str, Any] = {"sembol": s, "F0": F0, "B0": pd.NaT, "durum": ""}
        if s not in jmap:
            k["durum"] = "panelde_yok"; durum.append(k); continue
        j = jmap[s]
        idx = np.flatnonzero(gec[:, j])
        if len(idx) == 0:
            k["durum"] = "gecerli_bar_yok"; durum.append(k); continue
        b0 = int(idx[0]); B0 = pd.Timestamp(tarih[b0])
        k.update({"B0": B0, "gun_F0_B0": int((B0 - F0).days), "gecerli_bar": int(len(idx))})
        if B0 < F0:
            k["durum"] = "b0_f0_once"
        elif B0 > F0 + gun:
            k["durum"] = "400_gun_asan"
        elif B0 < t5_N1_B0_MIN:
            k["durum"] = "b0_2013_03_once"
        elif str(sic.get(s, "")).strip() == t5_N1_SIC_HARIC:
            k["durum"] = "sic_6770"
        else:
            d4 = i424.get(s, np.array([], dtype="datetime64[ns]"))
            ic = (d4 >= np.datetime64(F0 - gun)) & (d4 <= np.datetime64(B0))
            if ic.any():
                k["durum"] = "ihrac_424b4"; k["ihrac_424b4_sayi"] = int(ic.sum())
            elif len(idx) < t5_SPAC_BAR:
                k["durum"] = "t_yok"
            elif s not in ham:
                k["durum"] = "ham_fiyat_yok"
            else:
                r60 = idx[:t5_SPAC_BAR]
                kh = ham[s]["kapanis_ham"][r60]; by = ham[s]["boy"][r60]
                k.update({"spac_kapanis_min": float(np.nanmin(kh)), "spac_kapanis_max": float(np.nanmax(kh)),
                          "spac_boy_ortanca": float(np.nanmedian(by))})
                spac = bool(np.all((kh >= t5_SPAC_ALT) & (kh <= t5_SPAC_UST)) and np.nanmedian(by) < t5_SPAC_BOY)
                if spac:
                    k["durum"] = "spac_benzeri"
                elif len(idx) < t5_N1_BAR:
                    k["durum"] = "t_yok"
                else:
                    k["durum"] = "olay"
                    ts = int(idx[t5_N1_BAR - 1]); t5s = int(idx[t5_N1B_BAR - 1])
                    olay.append({"sembol": s, "t": pd.Timestamp(tarih[ts]), "t_satir": ts, "F0": F0, "B0": B0,
                                 "b0_satir": b0, "t5": pd.Timestamp(tarih[t5s]), "t5_satir": t5s,
                                 "gun_F0_B0": int((B0 - F0).days), "sic": str(sic.get(s, ""))})
        durum.append(k)
    sut = ["sembol", "t", "t_satir", "F0", "B0", "b0_satir", "t5", "t5_satir", "gun_F0_B0", "sic"]
    O = pd.DataFrame(olay, columns=sut)
    O["t_satir"] = O["t_satir"].astype(np.int64)
    D = pd.DataFrame(durum)
    say = {"sembol_10_12B": int(len(f10)), "durum": {str(a): int(b) for a, b in D["durum"].value_counts().items()}
           if len(D) else {}, "olay": int(len(O))}
    return O.sort_values(["t_satir", "sembol"]).reset_index(drop=True), D, say


# ------------------------------------------------------------------ N2 OLAY KURUCU (getiri okumaz)
def _t5_ad_norm(x: str) -> str:
    x = (x or "").upper().replace("&", " AND ")
    x = re.sub(r"\(.*?\)", " ", x)
    x = re.sub(r"[^A-Z0-9 ]", " ", x)
    tok = [t for t in x.split() if t not in {"THE", "INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "PLC", "LLC",
                                              "LP", "NV", "SA", "AG", "DE", "NEW", "HOLDINGS", "HOLDING", "GROUP"}]
    return " ".join(tok)


def t5_n2_kur(W: pd.DataFrame, sirket: pd.DataFrame, tarih: pd.DatetimeIndex, sem: List[str]
              ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """N2 (U3). Dönüş: eşlenen olaylar (tekilleştirme ÖNCESİ), bütün 'cikan' satırlarının durum tablosu, sayım.
    Ad ile eşleme YAPILMAZ (iş tanımında yok); eşlenemeyen satır için ad benzerliği yalnız 'ad_bilgi' sütununda."""
    jmap = {s: k for k, s in enumerate(sem)}
    X = W[W["cikan"].notna()].copy()
    X["cikan"] = X["cikan"].astype(str).str.strip()
    X = X[X["cikan"] != ""].copy()
    X["neden"] = X["neden"].fillna("").astype(str)
    X["icerir"] = X["neden"].map(lambda m: bool(t5_N2_ICERIR.search(m)))
    X["icermez"] = X["neden"].map(lambda m: bool(t5_N2_ICERMEZ.search(m)))
    X["secildi"] = X["icerir"] & ~X["icermez"]
    tick: Dict[str, set] = {}
    eski: Dict[str, set] = {}
    adlar: Dict[str, set] = {}
    for r in sirket.itertuples(index=False):
        if r.sembol not in jmap:
            continue
        for tk in json.loads(r.tickers or "[]"):
            tick.setdefault(str(tk), set()).add(r.sembol)
        for e in json.loads(r.formerNames or "[]"):
            nm = str(e.get("name", "")) if isinstance(e, dict) else str(e)
            eski.setdefault(nm, set()).add(r.sembol)
            adlar.setdefault(_t5_ad_norm(nm), set()).add(r.sembol)
        adlar.setdefault(_t5_ad_norm(str(r.ad)), set()).add(r.sembol)
    takv = pd.DatetimeIndex(tarih).to_numpy("datetime64[ns]")
    satir, olay = [], []
    for r in X.itertuples(index=False):
        k = {"wiki_tarih": pd.Timestamp(r.tarih), "cikan": r.cikan, "cikan_ad": r.cikan_ad, "neden": r.neden,
             "icerir": bool(r.icerir), "icermez": bool(r.icermez), "secildi": bool(r.secildi), "sembol": None,
             "katman": "", "durum": "", "ad_bilgi": ""}
        if not r.secildi:
            k["durum"] = "metin_suzgeci"; satir.append(k); continue
        c = r.cikan
        if c in jmap:
            k["sembol"], k["katman"] = c, "panel"
        elif c in tick:
            if len(tick[c]) == 1:
                k["sembol"], k["katman"] = next(iter(tick[c])), "tickers"
            else:
                k["katman"] = "tickers_coklu"
        elif c in eski:
            if len(eski[c]) == 1:
                k["sembol"], k["katman"] = next(iter(eski[c])), "formerNames"
            else:
                k["katman"] = "formerNames_coklu"
        if k["sembol"] is None:
            k["durum"] = "bulunamadi"
            aday = sorted(adlar.get(_t5_ad_norm(str(r.cikan_ad)), set()))
            k["ad_bilgi"] = ",".join(aday)
            satir.append(k); continue
        row = int(np.searchsorted(takv, np.datetime64(pd.Timestamp(r.tarih)), side="left")) - 1
        if row < 0:
            k["durum"] = "takvim_oncesi"; satir.append(k); continue
        k["durum"] = "olay"
        satir.append(k)
        olay.append({"sembol": k["sembol"], "t": pd.Timestamp(tarih[row]), "t_satir": row, "wiki_tarih": k["wiki_tarih"],
                     "cikan": c, "cikan_ad": r.cikan_ad, "neden": r.neden, "katman": k["katman"]})
    O = pd.DataFrame(olay, columns=["sembol", "t", "t_satir", "wiki_tarih", "cikan", "cikan_ad", "neden", "katman"])
    O["t_satir"] = O["t_satir"].astype(np.int64)
    D = pd.DataFrame(satir)
    say = {"cikan_dolu": int(len(X)), "icerir": int(X["icerir"].sum()), "icerir_ve_icermez": int((X["icerir"] & X["icermez"]).sum()),
           "secildi": int(X["secildi"].sum()),
           "durum": {str(a): int(b) for a, b in D["durum"].value_counts().items()} if len(D) else {},
           "katman": {str(a): int(b) for a, b in D.loc[D["durum"] == "olay", "katman"].value_counts().items()}
           if len(D) else {}, "olay_ham": int(len(O))}
    return O.sort_values(["t_satir", "sembol"]).reset_index(drop=True), D, say


def t5_tekil(df: pd.DataFrame, ara: int) -> pd.DataFrame:
    """K4: aynı sembolde tutulan son olaydan `ara` işlem gününden yakın olay atılır (ilk tutulur)."""
    if len(df) == 0:
        return df.copy()
    d = df.sort_values(["sembol", "t_satir"], kind="stable").reset_index(drop=True)
    tut = np.zeros(len(d), bool); son: Dict[str, int] = {}
    for k, (s, r) in enumerate(zip(d["sembol"].to_numpy(), d["t_satir"].to_numpy())):
        if s not in son or int(r) - son[s] >= ara:
            tut[k] = True; son[s] = int(r)
    return d[tut].sort_values(["t_satir", "sembol"]).reset_index(drop=True)


# ------------------------------------------------------------------ YARDIMCILAR
def _t5_son_satir(P: Dict[str, Any]) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


def _t5_hucre_ad(gun: pd.Series) -> np.ndarray:
    y = pd.to_datetime(gun).dt.year.to_numpy()
    return np.select([y <= 2017, y <= 2022, y <= 2026], ["2013-17", "2018-22", "2023-26"], "kapsam_disi")


def t5_olculebilir(ol: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray], h: int) -> pd.DataFrame:
    """Getiri OKUMADAN: t'de L evreni, t+1 geçerli bar, t + h <= kesik; hücre (giriş yılı)."""
    T = len(P["tarih"]); son = _t5_son_satir(P)
    r = ol["t_satir"].to_numpy(np.int64); j = ol["sembol"].map(P["j"]).to_numpy(np.int64)
    ok_k = r + h <= son
    rr = np.minimum(r, T - 2)
    ev = K["ev"][rr, j] & ok_k
    gg = ev & P["gec"][rr + 1, j]
    d = ol.copy()
    d["kesik_icinde"] = ok_k; d["evrende"] = ev; d["giris_gecerli"] = gg
    d["hucre"] = _t5_hucre_ad(pd.Series(P["tarih"][rr + 1]))
    return d


def _t5_hucre_say(d: pd.DataFrame) -> Dict[str, Any]:
    out = {"toplam": int(len(d)), "kesik_asan": int((~d["kesik_icinde"]).sum()),
           "evren_disi": int((d["kesik_icinde"] & ~d["evrende"]).sum()),
           "giris_gecersiz": int((d["evrende"] & ~d["giris_gecerli"]).sum()),
           "olculebilir": int(d["giris_gecerli"].sum()), "hucre": {}}
    for ad in ("2013-17", "2018-22", "2023-26"):
        m = d["hucre"] == ad
        out["hucre"][ad] = {"olay": int(m.sum()), "olculebilir": int((m & d["giris_gecerli"]).sum())}
    return out


def _t5_durum_yol() -> str:
    return os.path.join(t5_SCR, "olay_tablolari.pkl")


def _t5_tablo_oku() -> Dict[str, Any]:
    if not os.path.exists(_t5_durum_yol()):
        raise T5Hata("önce `olay` komutu")
    return pickle.load(open(_t5_durum_yol(), "rb"))


# ------------------------------------------------------------------ K10 HAM KAYNAK
def _t5_sec_ham(cik: int) -> pd.DataFrame:
    """sec_ham: ana submissions JSON'u + bütün ek dosyalar -> (form, filingDate, accession)."""
    d = os.path.join(t5_VERI2, "sec_ham")
    ana = os.path.join(d, f"CIK{int(cik):010d}.json.gz")
    if not os.path.exists(ana):
        raise T5Hata(f"ham SEC dosyası yok: {ana}")
    J = json.load(gzip.open(ana, "rt", encoding="utf-8"))
    parca = [J["filings"]["recent"]]
    for f in sorted(glob.glob(os.path.join(d, f"CIK{int(cik):010d}-submissions-*.json.gz"))):
        parca.append(json.load(gzip.open(f, "rt", encoding="utf-8")))
    sat = []
    for p in parca:
        for fm, fd, ac in zip(p["form"], p["filingDate"], p["accessionNumber"]):
            sat.append((fm, fd, ac))
    return pd.DataFrame(sat, columns=["form", "filingDate", "accession"])


def _t5_wiki_satirlar(metin: str) -> List[Tuple[Optional[str], List[str]]]:
    """Ham Wikipedia sayfasındaki tablo satırları: (satırın tarihi [rowspan için son görülen tarih], hücre metinleri)."""
    out = []
    son = None
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", metin, flags=re.S):
        hucre = [_t5_html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)]
        if hucre and re.fullmatch(r"[A-Z][a-z]+ \d{1,2}, \d{4}", hucre[0]):
            son = hucre[0]
        out.append((son, hucre))
    return out


def t5_k10(tab: Dict[str, Any], P: Dict[str, Any], sirket: pd.DataFrame, seed: int = 10) -> Dict[str, Any]:
    """U14: her hipotezden rastgele 3 olay + bilinen örnekler ham kaynaktan yeniden okunur."""
    rng = np.random.default_rng(seed)
    cikmap = dict(zip(sirket["sembol"], sirket["cik"]))
    V = t5_fiyat_ham()
    R: Dict[str, Any] = {"N1": [], "N2": []}
    O1 = tab["N1"]["olay"]
    sec = list(rng.choice(len(O1), size=min(3, len(O1)), replace=False))
    for s in ("GEV", "SOLV", "VLTO"):
        m = np.flatnonzero(O1["sembol"].to_numpy() == s)
        if len(m) and int(m[0]) not in sec:
            sec.append(int(m[0]))
    for k in sec:
        x = O1.iloc[int(k)]
        H = _t5_sec_ham(cikmap[x["sembol"]])
        f10 = H[H["form"] == t5_N1_FORM]["filingDate"].min()
        F0 = pd.Timestamp(f10)
        i4 = pd.to_datetime(H[H["form"] == t5_N1_IHRAC]["filingDate"])
        i4_ic = int(((i4 >= F0 - pd.Timedelta(days=t5_N1_GUN)) & (i4 <= x["B0"])).sum())
        df = V[x["sembol"]]
        gecerli = df[(df["Volume"] > 0) & (df["High"] > df["Low"])]
        ilk = gecerli.index.min()
        t_ham = gecerli.index[t5_N1_BAR - 1] if len(gecerli) >= t5_N1_BAR else None
        R["N1"].append({"sembol": x["sembol"], "F0_ham": str(F0.date()), "F0_tablo": str(pd.Timestamp(x["F0"]).date()),
                        "B0_ham": str(pd.Timestamp(ilk).date()), "B0_tablo": str(pd.Timestamp(x["B0"]).date()),
                        "t_ham": str(pd.Timestamp(t_ham).date()) if t_ham is not None else None,
                        "t_tablo": str(pd.Timestamp(x["t"]).date()), "ihrac_424b4_pencerede_ham": i4_ic,
                        "form_10_12B_sayi_ham": int((H["form"] == t5_N1_FORM).sum()),
                        "tuttu": bool(str(F0.date()) == str(pd.Timestamp(x["F0"]).date())
                                      and pd.Timestamp(ilk) == pd.Timestamp(x["B0"])
                                      and t_ham is not None and pd.Timestamp(t_ham) == pd.Timestamp(x["t"])
                                      and i4_ic == 0)})
    metin = open(_t5_yol("wiki_sp500.html"), encoding="utf-8").read()
    satir = _t5_wiki_satirlar(metin)
    O2 = tab["N2"]["olay"]
    for k in rng.choice(len(O2), size=min(4, len(O2)), replace=False):
        x = O2.iloc[int(k)]
        tarih_ham = pd.Timestamp(x["wiki_tarih"]).strftime("%B %-d, %Y")
        bul = [h for (tr, h) in satir if tr == tarih_ham and x["cikan"] in h]
        R["N2"].append({"cikan": x["cikan"], "sembol": x["sembol"], "wiki_tarih": tarih_ham,
                        "t": str(pd.Timestamp(x["t"]).date()), "ham_satir": bul[0] if bul else None,
                        "neden_tablo": x["neden"],
                        "tuttu": bool(bul and any(x["neden"].split("[")[0].strip()[:20] in c for c in bul[0]))})
    return R


# ------------------------------------------------------------------ KOMUT: olay
def t5_olay() -> Dict[str, Any]:
    t5_kapi()
    os.makedirs(t5_SCR, exist_ok=True)
    P = C.ia_panel_yukle(); K = C.ia_kova(P, t5_ESIK)
    S = t5_sec_oku(); sirket = t5_sirket_oku(); W = t5_wiki_oku(); bol = t5_bolunme_oku()
    sic = dict(zip(sirket["sembol"], sirket["sic"].astype(str)))
    aday = sorted(set(S.loc[S["form"] == t5_N1_FORM, "sembol"]) & set(P["sem"]))
    ham = t5_ham_seri(aday, P["tarih"], bol)
    O1, D1, say1 = t5_n1_kur(S, sic, P["tarih"], P["sem"], P["gec"], ham)
    # N1 doz (U10; bilgi): ilk 20 geçerli barın DV ortancası
    doz = []
    for r in O1.itertuples(index=False):
        j = P["j"][r.sembol]
        idx = np.flatnonzero(P["gec"][:, j])[:t5_N1_DOZ_BAR]
        doz.append(float(np.nanmedian(P["DV"][idx, j])))
    O1["dv_ilk20"] = doz
    O2h, D2, say2 = t5_n2_kur(W, sirket, P["tarih"], P["sem"])
    O2 = t5_tekil(O2h, t5_N2_TEKIL)
    say2["olay_tekil"] = int(len(O2))
    # N2 doz (U10; bilgi): son 250 gün getirisi (AC_t / AC_(t-250) - 1); t'ye kadarki bilgi
    tr = O2["t_satir"].to_numpy(np.int64); jj = O2["sembol"].map(P["j"]).to_numpy(np.int64)
    with np.errstate(invalid="ignore", divide="ignore"):
        O2["r250_once"] = np.where(tr >= 250, P["ACf"][tr, jj] / P["ACf"][np.maximum(tr - 250, 0), jj] - 1.0, np.nan)
    tab = {"N1": {"olay": O1, "haric": O1[["sembol", "t"]].copy(), "durum": D1},
           "N2": {"olay": O2, "haric": O2h[["sembol", "t"]].copy(), "durum": D2, "olay_ham": O2h}}
    ozet: Dict[str, Any] = {"surum": t5_SURUM, "cetvel": C.IA_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "N1": {"sayim": say1}, "N2": {"sayim": say2}}
    for kod in ("N1", "N2"):
        h = t5_HIP[kod]["h"]
        d = t5_olculebilir(tab[kod]["olay"], P, K, h)
        tab[kod]["olculebilir"] = d
        ozet[kod]["hucre_birincil"] = _t5_hucre_say(d)
        for hb in t5_HIP[kod]["bilgi_h"]:
            ozet[kod][f"hucre_h{hb}"] = _t5_hucre_say(t5_olculebilir(tab[kod]["olay"], P, K, hb))
    # N1b sayımı (t = 5. bar; L evreni şartı yok; kesik)
    son = _t5_son_satir(P)
    t5s = O1["t5_satir"].to_numpy(np.int64)
    ozet["N1"]["N1b"] = {f"h{hb}_kesik_icinde": int((t5s + hb <= son).sum()) for hb in (60, 250)}
    # kalibrasyon ay ağırlığı: ölçülebilir N1 olaylarının t ayları (getiri okunmaz)
    m1 = tab["N1"]["olculebilir"]
    ay = pd.to_datetime(m1.loc[m1["giris_gecerli"], "t"]).dt.strftime("%Y-%m").value_counts().sort_index()
    ozet["N1"]["ay_agirlik"] = {str(k): int(v) for k, v in ay.items()}
    # N2: eşlenemeyen satırlar (2013 ve sonrası) ve ad benzerliği bilgisi
    D2s = D2[(D2["durum"] == "bulunamadi") & (D2["wiki_tarih"] >= pd.Timestamp("2013-01-01"))]
    ozet["N2"]["bulunamadi_2013_sonrasi"] = D2s[["wiki_tarih", "cikan", "cikan_ad", "ad_bilgi"]].assign(
        wiki_tarih=lambda x: x["wiki_tarih"].dt.strftime("%Y-%m-%d")).to_dict("records")
    ozet["N2"]["secildi_2013_sonrasi"] = int(((D2["secildi"]) & (D2["wiki_tarih"] >= pd.Timestamp("2013-01-01"))).sum())
    ozet["N2"]["tekilde_atilan"] = O2h.merge(O2[["sembol", "t"]], how="left", on=["sembol", "t"], indicator=True) \
        .query("_merge == 'left_only'")[["sembol", "t", "cikan"]].assign(t=lambda x: x["t"].dt.strftime("%Y-%m-%d")) \
        .to_dict("records")
    pickle.dump(tab, open(_t5_durum_yol(), "wb"))
    for kod in ("N1", "N2"):
        tab[kod]["olculebilir"].to_csv(os.path.join(t5_SCR, f"olay_tanim_{kod}.csv"), index=False)
        tab[kod]["durum"].to_csv(os.path.join(t5_SCR, f"durum_{kod}.csv"), index=False)
        tab[kod]["olay"][["sembol", "t"]].to_csv(os.path.join(t5_SCR, f"kimlik_{kod}_tanim.csv"), index=False)
    ozet["k10"] = t5_k10(tab, P, sirket)
    _t5_json_yaz(ozet, os.path.join(t5_SCR, "olay_ozet.json"))
    _log.info("N1 olay %d (ölçülebilir %d); N2 olay ham %d tekil %d (ölçülebilir %d)", len(O1),
              ozet["N1"]["hucre_birincil"]["olculebilir"], len(O2h), len(O2), ozet["N2"]["hucre_birincil"]["olculebilir"])
    return ozet


# ------------------------------------------------------------------ RASTGELE (OLAYSIZ) KÜMELER — N1 ay kümelenmesi
def t5_rastgele_kume(n: int, seed: int, ay_agirlik: Dict[str, int], h: int, P: Dict[str, Any],
                     K: Dict[str, np.ndarray], min_satir: int = 130) -> pd.DataFrame:
    """U12: ay = N1 olaylarının t aylarından (sayıyla orantılı, iadeli); gün = o ayın uygun günlerinden rastgele
    (gün + h <= kesik); hisse = o gün L evreninde, t+1 geçerli bar, rastgele (aynı (hisse, gün) iki kez seçilmez)."""
    rng = np.random.default_rng(seed)
    T = len(P["tarih"]); son = _t5_son_satir(P)
    anah = ("ay_gun", h, P["_kimlik"])
    if anah not in _t5_BELLEK:
        ayl = P["tarih"].strftime("%Y-%m").to_numpy()
        satir = np.arange(T)
        uyg = (satir >= min_satir) & (satir + h <= son) & (satir + 1 < T)
        _t5_BELLEK[anah] = {a: satir[uyg & (ayl == a)] for a in np.unique(ayl)}
    gunler = _t5_BELLEK[anah]
    aylar = [a for a in sorted(ay_agirlik) if len(gunler.get(a, [])) > 0]
    if not aylar:
        raise T5Hata("ay ağırlığında uygun gün yok")
    w = np.array([ay_agirlik[a] for a in aylar], float); w /= w.sum()
    secilen: set = set(); sat = []
    deneme = 0
    while len(sat) < n and deneme < n * 20:
        deneme += 1
        a = aylar[int(rng.choice(len(aylar), p=w))]
        g = int(rng.choice(gunler[a]))
        uygun = np.flatnonzero(K["ev"][g] & P["gec"][g + 1])
        if len(uygun) == 0:
            continue
        jx = int(rng.choice(uygun))
        if (jx, g) in secilen:
            continue
        secilen.add((jx, g)); sat.append((P["sem"][jx], P["tarih"][g]))
    return pd.DataFrame(sat, columns=["sembol", "t"])


# ------------------------------------------------------------------ PL2 (aynı şirket; uzaklık GEÇERLİ BAR ile; U7)
def t5_pl2_yakin(ngec: np.ndarray, hi: np.ndarray, hj: np.ndarray, mod: str, uzak: int) -> np.ndarray:
    """PL2 günü olamayacak (şirketin olayına yakın) satırlar, T x N. mod 'sonra': ngec[d] - ngec[t] < uzak (t'den
    önceki bütün günler dahil); mod 'iki': |ngec[d] - ngec[t]| < uzak."""
    if mod not in ("sonra", "iki"):
        raise T5Hata("PL2 modu 'sonra' ya da 'iki'")
    Y = np.zeros(ngec.shape, bool)
    for tm, jm in zip(np.asarray(hi, np.int64), np.asarray(hj, np.int64)):
        col = ngec[:, jm]
        g0 = int(col[tm])
        b = int(np.searchsorted(col, g0 + uzak, side="left"))
        a = 0 if mod == "sonra" else int(np.searchsorted(col, g0 - uzak, side="right"))
        Y[a:b, jm] = True
    return Y


def t5_pl2(satirlar: pd.DataFrame, yon: str, haric: pd.DataFrame, mod: str, uzak: int, esik: float = t5_ESIK,
           haric_geri: int = t5_HARIC_GERI, tekrar: int = t5_TEKRAR, seed: int = 22, P: Optional[Dict[str, Any]] = None,
           B: int = C.IA_B, kesik: pd.Timestamp = C.IA_KESIK) -> Dict[str, Any]:
    """PL2: her ölçülmüş olay için AYNI şirketin rastgele olaysız günü (uzaklık geçerli barla, U7), aynı pencere
    uzunluğu; eşler aynı cetvel kuralıyla (cetvel `_Havuz`). Olay etkisi = gerçek FARK - o olayın PL2 FARK
    ortalaması; ay kümeli aralık. Çekirdek cetvelin `ia_pl2`'siyle aynı; yalnız uzaklık maskesi farklı."""
    P, K, i, e, j, hi, hj = C._hazirla_pl(satirlar, esik, haric, haric_geri, 0, P)
    T, N = len(P["tarih"]), len(P["sem"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    yakin = t5_pl2_yakin(P["ngec"], hi, hj, mod, uzak)
    dl = e - i
    n = len(i)
    F = np.full((tekrar, n), np.nan)
    rng = np.random.default_rng(seed)
    gun_say = np.zeros(n, np.int64)
    for d in np.unique(dl):
        olay = np.nonzero(dl == d)[0]
        gun = np.arange(T)
        sinir = (gun + d <= son) & (gun + 1 < T)
        uyg = K["ev"] & ~yakin & sinir[:, None]
        uyg[:-1] &= P["gec"][1:]
        uyg[-1] = False
        H = C._Havuz(P, K, gun[sinir], gun[sinir] + d, hi, hj, haric_geri, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
        satir_idx = np.full(T, -1); satir_idx[gun[sinir]] = np.arange(sinir.sum())
        Rv = np.zeros((T, N), bool); Rv[gun[sinir]] = H.maske
        uyg &= Rv
        del Rv
        js_, ts_ = np.nonzero(uyg.T)
        cnt = np.bincount(js_, minlength=N); ofs = np.cumsum(cnt) - cnt
        jo = j[olay]; c = cnt[jo]
        gun_say[olay] = c
        for r in range(tekrar):
            u = rng.random(len(olay))
            sec = ofs[jo] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
            tt = ts_[np.where(c > 0, sec, 0)] if len(ts_) else np.zeros(len(olay), np.int64)
            p = satir_idx[tt]
            rr = H.R[p, jo]
            eo, en, du, _ = H.es(p, jo, rr, (3, 2, 1), C.IA_MIN_ES)
            f = rr - eo
            f[(c == 0) | (du == 0)] = np.nan
            F[r, olay] = f
        del H, uyg
    kid = C._kume_kimlik(satirlar["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, yon, B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        say_ok = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(say_ok > 0, np.nansum(F, axis=0) / np.maximum(say_ok, 1), np.nan)
    gercek = satirlar["fark"].to_numpy(float)
    dd = gercek - pl2_olay
    ok = np.isfinite(dd)
    b = C._boot_ort(dd[ok], kid[ok], B, seed + 9) if ok.any() else np.full(B, np.nan)
    return {"ad": "PL2", "mod": mod, "uzaklik_gecerli_bar": uzak, "tekrar": tekrar,
            "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None,
            "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))) if np.isfinite(F).any() else None,
            "gercek_eksi_pl2": float(dd[ok].mean()) if ok.any() else None,
            "alt": float(np.nanpercentile(b, 2.5)) if ok.any() else None,
            "ust": float(np.nanpercentile(b, 97.5)) if ok.any() else None,
            "p": C._p_iki(b) if ok.any() else None,
            "olay_pl2_yok": int((~ok).sum()), "olay_pl2_var": int(ok.sum()),
            "aday_gun_ortanca": float(np.median(gun_say)) if n else None,
            "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"]}


# ------------------------------------------------------------------ PORTFÖY (U9)
def t5_portfoy_deger(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray, yuva: int = 10
                     ) -> Tuple[float, int]:
    """10 eşit yuva; giriş satırı sırasıyla (eşitlikte öncelik); çıkış satırı < yeni giriş satırı ise yuva boşalır.
    Dönüş: (toplam getiri, giren olay sayısı)."""
    o = np.lexsort((oncelik, giris))
    bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []
    deger = np.full(yuva, 1.0 / yuva)
    giren = 0
    for k in o:
        while dolu and dolu[0][0] < giris[k]:
            _, y = heapq.heappop(dolu); bos.append(y)
        if not bos or not np.isfinite(r[k]):
            continue
        bos.sort(); y = bos.pop(0)
        deger[y] *= (1.0 + r[k]); giren += 1
        heapq.heappush(dolu, (int(cikis[k]), y))
    return float(deger.sum() - 1.0), giren


def t5_portfoy(s: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], K: Dict[str, np.ndarray],
               tekrar: int = t5_TEKRAR, seed: int = 44, yuva: int = 10) -> Dict[str, Any]:
    """Gerçek olay portföyü vs. her olay yerine aynı (t, çıkış) çiftinde aynı kova düzeyi ve kodundan rastgele
    hisse alınan 200 portföy; ayrıca aynı gündeki olayların önceliği 200 kez karıştırılır."""
    T = len(P["tarih"]); takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m0 = (hi >= 0) & (hj >= 0); hi, hj = hi[m0], hj[m0]
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    H = C._Havuz(P, K, ci, ce, hi, hj, t5_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    duz = s["kova_duzey"].map(t5_DUZEY).to_numpy()
    aday = []
    for k in range(len(s)):
        d = int(duz[k]); p = int(pos[k])
        kod = H.kod[d][p, j[k]]
        m = H.maske[p] & (H.kod[d][p] == kod)
        m[j[k]] = False
        aday.append(np.flatnonzero(m))
    r = s["r"].to_numpy(float)
    onc = np.argsort(np.argsort(s["sembol"].to_numpy().astype(str), kind="stable"), kind="stable")
    gercek, giren = t5_portfoy_deger(i + 1, e, r, onc, yuva)
    rng = np.random.default_rng(seed)
    rast = np.empty(tekrar)
    for q in range(tekrar):
        rr = np.array([H.R[pos[k], a[int(rng.integers(len(a)))]] if len(a) else np.nan for k, a in enumerate(aday)])
        rast[q] = t5_portfoy_deger(i + 1, e, rr, onc, yuva)[0]
    rng2 = np.random.default_rng(seed + 1)
    kar = np.array([t5_portfoy_deger(i + 1, e, r, rng2.random(len(r)), yuva)[0] for _ in range(tekrar)])
    return {"olay": gercek, "giren_olay": giren, "n": int(len(s)), "yuva": yuva, "tekrar": tekrar,
            "rastgele_ort": float(rast.mean()), "rastgele_p50": float(np.median(rast)),
            "rastgele_p90": float(np.percentile(rast, 90)),
            "rastgele_yuzdelik": float(np.mean(rast < gercek)), "sart_p90": bool(np.mean(rast < gercek) > 0.90),
            "karistirma_aralik": [float(np.percentile(kar, 5)), float(np.percentile(kar, 95))],
            "karistirma_ort": float(kar.mean()), "aday_min": int(min(len(a) for a in aday)) if aday else 0}


# ------------------------------------------------------------------ N1b BİLGİ KOLU (U11)
def t5_n1b(O1: pd.DataFrame, sic: Dict[str, str], P: Dict[str, Any], K: Dict[str, np.ndarray], haric: pd.DataFrame,
           h: int) -> pd.DataFrame:
    """t = 5. geçerli bar; eş = aynı t'de L evreni, aynı SIC ilk iki hane (>= 15; yoksa ilk hane; yoksa SIC şartı
    düşer) ve aynı LİK yarısı (ayrılan şirketin ilk 5 geçerli barının DV ortancası, o günün evren DV20 sırasıyla)."""
    T = len(P["tarih"]); son = _t5_son_satir(P)
    sem = P["sem"]
    s2 = np.array([str(sic.get(x, ""))[:2] for x in sem]); s1 = np.array([str(sic.get(x, ""))[:1] for x in sem])
    sic_cs = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m0 = (hi >= 0) & (hj >= 0); hi, hj = hi[m0], hj[m0]
    sat = []
    say = {"girdi": int(len(O1)), "kesik_asan": 0, "giris_gecersiz": 0, "r_yok": 0, "sicrama": 0, "es_yetersiz": 0}
    for x in O1.itertuples(index=False):
        i = int(x.t5_satir); j = P["j"][x.sembol]
        if i + h > son:
            say["kesik_asan"] += 1; continue
        if not P["gec"][i + 1, j]:
            say["giris_gecersiz"] += 1; continue
        with np.errstate(invalid="ignore", divide="ignore"):
            Rall = P["ACf"][i + h] / P["AO"][i + 1] - 1.0
        r = float(Rall[j])
        if not np.isfinite(r):
            say["r_yok"] += 1; continue
        if sic_cs[i + h, j] - sic_cs[i, j] > 0:
            say["sicrama"] += 1; continue
        idx5 = np.flatnonzero(P["gec"][: i + 1, j])[:t5_N1B_BAR]
        dv5 = float(np.nanmedian(P["DV"][idx5, j]))
        ev = K["ev"][i]
        n_ev = int(ev.sum())
        kucuk = int((ev & (P["dv20"][i] < dv5)).sum())
        lik_o = 1 if kucuk >= n_ev / 2.0 else 0
        lik_e = np.where(K["k3"][i] >= 0, K["k3"][i] % 2, -1)
        ex = C._haric_matrisi(1, len(sem), np.array([i]), hi, hj, t5_HARIC_GERI, 0)[0]
        base = ev & P["gec"][i + 1] & np.isfinite(Rall) & ~ex & ((sic_cs[i + h] - sic_cs[i]) == 0) & (lik_e == lik_o)
        base[j] = False
        duz = "SIC2"
        m = base & (s2 == s2[j]) & (s2[j] != "")
        if m.sum() < t5_N1B_MIN_ES:
            m = base & (s1 == s1[j]) & (s1[j] != ""); duz = "SIC1"
        if m.sum() < t5_N1B_MIN_ES:
            m = base; duz = "HEPSI"
        if m.sum() < t5_N1B_MIN_ES:
            say["es_yetersiz"] += 1; continue
        Re = Rall[m]
        es_ort = float(Re.mean())
        sira = (float((Re < r).sum()) + 0.5 * float((Re == r).sum())) / len(Re) - 0.5
        sat.append({"sembol": x.sembol, "t": P["tarih"][i], "giris_gunu": P["tarih"][i + 1],
                    "cikis_gunu": P["tarih"][i + h], "giris": float(P["AO"][i + 1, j]), "r": r, "es_ort": es_ort,
                    "es_n": int(m.sum()), "fark": r - es_ort, "sira": sira, "es_duzey": duz, "lik_yari": lik_o,
                    "dv_ilk5": dv5, "sic": str(sic.get(x.sembol, ""))})
    D = pd.DataFrame(sat)
    if len(D):
        D["hucre"] = _t5_hucre_ad(D["giris_gunu"])
    D.attrs["sayim"] = say
    return D


# ------------------------------------------------------------------ SENTETİK TESTLER (bilinen cevap)
def t5_yapay_n1() -> Dict[str, Any]:
    """U13 (a) N1: bilinen cevaplı yapay veri."""
    tarih = pd.bdate_range("2012-01-02", periods=900)
    sem = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N"]
    jm = {s: k for k, s in enumerate(sem)}
    gec = np.zeros((len(tarih), len(sem)), bool)

    def bas(s, gun):
        r = int(np.searchsorted(tarih, pd.Timestamp(gun)))
        gec[r:, jm[s]] = True
        return r
    S = []

    def f(s, form, gun):
        S.append({"sembol": s, "form": form, "filingDate": pd.Timestamp(gun)})
    ra = bas("A", "2013-05-01"); gec[ra + 10, jm["A"]] = False; gec[ra + 50, jm["A"]] = False
    f("A", "10-12B", "2013-04-01"); f("A", "10-12B", "2013-04-20"); f("A", "10-12B/A", "2013-03-01")
    bas("B", "2013-05-01"); f("B", "10-12B/A", "2013-04-01")
    bas("C", "2014-03-03"); f("C", "10-12B", "2013-01-02")
    bas("D", "2013-05-01"); f("D", "10-12B", "2013-06-03")
    bas("E", "2013-05-01"); f("E", "10-12B", "2013-04-01")
    bas("F", "2013-05-01"); f("F", "10-12B", "2013-04-01"); f("F", "424B4", "2013-04-20")
    bas("G", "2013-05-01"); f("G", "10-12B", "2013-04-01"); f("G", "424B4", "2012-02-01")
    bas("H", "2013-05-01"); f("H", "10-12B", "2013-04-01")
    bas("I", "2013-05-01"); f("I", "10-12B", "2013-04-01")
    bas("J", "2012-07-02"); f("J", "10-12B", "2012-06-01")
    bas("K", "2015-02-02"); f("K", "10-12B", "2015-01-02")
    rl = bas("L", "2014-05-06"); f("L", "10-12B", "2013-04-01")
    rm = bas("M", "2013-03-01"); f("M", "10-12B", "2013-02-01")
    bas("N", "2013-05-01"); f("N", "10-12B", "2013-04-01")
    sic = {s: "3711" for s in sem}; sic["E"] = "6770"
    T = len(tarih)
    ham = {s: {"kapanis_ham": np.full(T, 50.0), "boy": np.full(T, 0.03)} for s in sem}
    ham["H"] = {"kapanis_ham": np.full(T, 10.02), "boy": np.full(T, 0.002)}
    ham["I"] = {"kapanis_ham": np.full(T, 10.02), "boy": np.full(T, 0.02)}
    # N: Yahoo kapanışı 5,0 (sonraki 2:1 bölünmeyle düzeltilmiş); düzeltilmemiş 10,0 -> SPAC benzeri
    bol = pd.DataFrame({"sembol": ["N", "X", "X"], "tarih": pd.to_datetime(["2015-01-05", "2013-01-07", "2014-01-06"]),
                        "oran": [2.0, 2.0, 0.5]})
    ham["N"] = {"kapanis_ham": np.full(T, 5.0) * t5_carpan(bol, "N", tarih), "boy": np.full(T, 0.002)}
    cx = t5_carpan(bol, "X", pd.to_datetime(["2013-01-04", "2013-01-07", "2013-06-03", "2014-01-06", "2014-02-03"]))
    carpan_ok = bool(np.allclose(cx, [1.0, 0.5, 0.5, 1.0, 1.0]))
    O, D, say = t5_n1_kur(pd.DataFrame(S), sic, tarih, sem, gec, ham)
    bek_olay = {"A": ra + 126, "G": None, "I": None, "L": rl + 124, "M": rm + 124}
    gor = dict(zip(O["sembol"], O["t_satir"]))
    olay_ok = set(gor) == set(bek_olay) and all(v is None or gor[k] == v for k, v in bek_olay.items())
    bek_durum = {"C": "400_gun_asan", "D": "b0_f0_once", "E": "sic_6770", "F": "ihrac_424b4", "H": "spac_benzeri",
                 "J": "b0_2013_03_once", "K": "t_yok", "N": "spac_benzeri"}
    dd = dict(zip(D["sembol"], D["durum"]))
    durum_ok = all(dd.get(k) == v for k, v in bek_durum.items()) and "B" not in dd
    f0_ok = bool(O.set_index("sembol").loc["A", "F0"] == pd.Timestamp("2013-04-01"))
    t5_ok = bool(O.set_index("sembol").loc["A", "t5_satir"] == ra + 4)
    return {"gecti": bool(olay_ok and durum_ok and f0_ok and t5_ok and carpan_ok), "olay": {k: int(v) for k, v in gor.items()},
            "durum": dd, "carpan": cx.tolist(), "carpan_ok": carpan_ok, "f0_ok": f0_ok, "t5_ok": t5_ok}


def t5_yapay_n2() -> Dict[str, Any]:
    """U13 (a) N2: metin süzgeci, üç eşleme katmanı, önceki işlem günü, tekilleştirme."""
    tarih = pd.bdate_range("2013-01-02", periods=400)
    sem = ["AAA", "BBB", "CCC", "DDD", "EEE"]
    sirket = pd.DataFrame({"sembol": sem, "ad": ["Aaa Inc", "Bbb Corp", "Ccc Co", "Ddd Ltd", "Eee Plc"],
                           "tickers": ['["AAA"]', '["BBB","BBX"]', '["CCC"]', '["DDD","ZZZ"]', '["EEE","ZZZ"]'],
                           "formerNames": ['[]', '[]', '[{"name": "OLDC", "from": "", "to": ""}]', '[]',
                                           '[{"name": "Qqq Old Company Inc", "from": "", "to": ""}]']})
    W = pd.DataFrame([
        ("2013-08-05", "AAA", "Aaa", "Market capitalization change.[5]"),
        ("2013-08-10", "BBX", "Bbb", "Moved to S&P MidCap 400."),
        ("2013-09-02", "OLDC", "Ccc", "S&P SmallCap 600 change"),
        ("2013-09-03", "ZZZ", "Zzz", "MARKET CAP"),
        ("2013-09-04", "QQQQ", "Qqq Old Company", "market cap"),
        ("2013-09-05", "AAA", "Aaa", "Acquired by X."),
        ("2013-09-06", "AAA", "Aaa", "Market cap change; merged with Y"),
        ("2013-08-20", "AAA", "Aaa", "Index rebalancing"),
        ("2012-12-20", "DDD", "Ddd", "No longer meets criteria"),
        ("2013-10-01", None, None, "added only"),
        ("2013-10-02", "BBB", "Bbb", "Spun off to S&P MidCap 400"),
    ], columns=["tarih", "cikan", "cikan_ad", "neden"])
    W["tarih"] = pd.to_datetime(W["tarih"])
    O, D, say = t5_n2_kur(W, sirket, tarih, sem)
    gor = [(a, str(b.date()), k) for a, b, k in zip(O["sembol"], O["t"], O["katman"])]
    bek = [("AAA", "2013-08-02", "panel"), ("BBB", "2013-08-09", "tickers"), ("AAA", "2013-08-19", "panel"),
           ("CCC", "2013-08-30", "formerNames")]
    Tk = t5_tekil(O, t5_N2_TEKIL)
    gt = [(a, str(b.date())) for a, b in zip(Tk["sembol"], Tk["t"])]
    bek_t = [("AAA", "2013-08-02"), ("BBB", "2013-08-09"), ("CCC", "2013-08-30")]
    dd = {(str(pd.Timestamp(a).date()), c): d for a, c, d in zip(D["wiki_tarih"], D["cikan"], D["durum"])}
    durum_ok = (dd.get(("2013-09-03", "ZZZ")) == "bulunamadi" and dd.get(("2013-09-04", "QQQQ")) == "bulunamadi"
                and dd.get(("2013-09-05", "AAA")) == "metin_suzgeci" and dd.get(("2013-09-06", "AAA")) == "metin_suzgeci"
                and dd.get(("2012-12-20", "DDD")) == "takvim_oncesi" and dd.get(("2013-10-02", "BBB")) == "metin_suzgeci"
                and len(D) == 10)
    ad_bilgi = D.set_index("cikan").loc["QQQQ", "ad_bilgi"]
    return {"gecti": bool(gor == bek and gt == bek_t and durum_ok and ad_bilgi == "EEE"), "olay": gor, "tekil": gt,
            "durum": {f"{a}|{b}": v for (a, b), v in dd.items()}, "ad_bilgi_QQQQ": ad_bilgi, "sayim": say}


def t5_yapay_portfoy() -> Dict[str, Any]:
    g = np.array([0, 1, 5, 11]); c = np.array([10, 11, 15, 20]); r = np.array([0.1, 0.2, 0.5, -0.1])
    v, n = t5_portfoy_deger(g, c, r, np.arange(4), yuva=2)
    bek = 0.5 * 1.1 * 0.9 + 0.5 * 1.2 - 1.0
    v2, n2 = t5_portfoy_deger(np.array([0, 0]), np.array([5, 5]), np.array([0.1, 0.3]), np.array([1, 0]), yuva=1)
    return {"gecti": bool(abs(v - bek) < 1e-12 and n == 3 and abs(v2 - 0.3) < 1e-12 and n2 == 1),
            "deger": v, "beklenen": bek, "giren": n, "oncelik_deger": v2}


def t5_yapay_pl2() -> Dict[str, Any]:
    gec = np.ones((40, 2), bool); gec[:5, 0] = False; gec[20, 0] = False
    ng = np.cumsum(gec, axis=0, dtype=np.int32)
    # sembol 0, olay t = satır 10 (ngec 6); uzak 5
    Ys = t5_pl2_yakin(ng, np.array([10]), np.array([0]), "sonra", 5)
    Yi = t5_pl2_yakin(ng, np.array([10]), np.array([0]), "iki", 5)
    # 'sonra': yasak = ngec < 11 -> satır 0..15 (satır 15 ngec 11 -> serbest)
    ok_s = bool(Ys[:15, 0].all() and not Ys[15:, 0].any() and not Ys[:, 1].any())
    # 'iki': yasak = 1 < ngec < 11 -> satır 6 .. 14 (satır 5 ngec 1 serbest; satır 15 ngec 11 serbest)
    ok_i = bool(Yi[6:15, 0].all() and not Yi[:6, 0].any() and not Yi[15:, 0].any())
    return {"gecti": ok_s and ok_i, "sonra": np.flatnonzero(Ys[:, 0]).tolist(), "iki": np.flatnonzero(Yi[:, 0]).tolist()}


# ------------------------------------------------------------------ KOMUT: test
def t5_test() -> Dict[str, Any]:
    t5_kapi()
    R: Dict[str, Any] = {"a_n1": t5_yapay_n1(), "a_n2": t5_yapay_n2(), "a_portfoy": t5_yapay_portfoy(),
                         "a_pl2": t5_yapay_pl2()}
    a_ok = all(R[k]["gecti"] for k in ("a_n1", "a_n2", "a_portfoy", "a_pl2"))
    # (b) KESME: kesimden sonrası bozulunca kesime kadarki olaylar aynı
    tab = _t5_tablo_oku()
    P = C.ia_panel_yukle(); K = C.ia_kova(P, t5_ESIK)
    S = t5_sec_oku(); sirket = t5_sirket_oku(); W = t5_wiki_oku(); bol = t5_bolunme_oku()
    sic = dict(zip(sirket["sembol"], sirket["sic"].astype(str)))
    aday = sorted(set(S.loc[S["form"] == t5_N1_FORM, "sembol"]) & set(P["sem"]))
    ham = t5_ham_seri(aday, P["tarih"], bol)
    O1, _, _ = t5_n1_kur(S, sic, P["tarih"], P["sem"], P["gec"], ham)
    tam_eq = O1[["sembol", "t", "F0", "B0"]].equals(tab["N1"]["olay"][["sembol", "t", "F0", "B0"]])
    rng = np.random.default_rng(3)
    takv = P["tarih"]
    b_det = {}; b_ok = bool(tam_eq)
    for kes in ("2016-06-30", "2020-03-16", "2024-11-29"):
        kt = pd.Timestamp(kes)
        sk = int(np.searchsorted(takv, kt, side="right"))
        g2 = P["gec"].copy(); g2[sk:] = rng.random(g2[sk:].shape) < 0.5
        ham2 = {s: {"kapanis_ham": np.where(np.arange(len(takv)) >= sk, rng.uniform(9.6, 10.4, len(takv)), v["kapanis_ham"]),
                    "boy": np.where(np.arange(len(takv)) >= sk, 0.001, v["boy"])} for s, v in ham.items()}
        O1k, _, _ = t5_n1_kur(S[S["filingDate"] <= kt], sic, takv, P["sem"], g2, ham2)
        A1 = O1[O1["t"] <= kt][["sembol", "t", "F0", "B0", "t5"]].reset_index(drop=True)
        B1 = O1k[O1k["t"] <= kt][["sembol", "t", "F0", "B0", "t5"]].reset_index(drop=True)
        O2t, _, _ = t5_n2_kur(W, sirket, takv, P["sem"]); O2t = t5_tekil(O2t, t5_N2_TEKIL)
        O2k, _, _ = t5_n2_kur(W[W["tarih"] <= kt], sirket, takv, P["sem"]); O2k = t5_tekil(O2k, t5_N2_TEKIL)
        A2 = O2t[O2t["wiki_tarih"] <= kt][["sembol", "t"]].reset_index(drop=True)
        B2 = O2k[["sembol", "t"]].reset_index(drop=True)
        e1 = bool(A1.equals(B1)); e2 = bool(A2.equals(B2))
        b_det[kes] = {"N1_tam": int(len(A1)), "N1_kesik": int(len(B1)), "N1_esit": e1,
                      "N2_tam": int(len(A2)), "N2_kesik": int(len(B2)), "N2_esit": e2}
        b_ok &= e1 and e2
    # cetvel kesme testi (kova / DV20 / OYN / MOM ve eş adayları) üç olay gününde
    t1 = tab["N1"]["olay"]["t"]; t2 = tab["N2"]["olay"]["t"]
    kes_gun = (str(pd.Timestamp(t1.iloc[len(t1) // 3]).date()), str(pd.Timestamp(t1.iloc[2 * len(t1) // 3]).date()),
               str(pd.Timestamp(t2.iloc[len(t2) // 2]).date()))
    KG = C.ia_kesme_gercek(kesimler=kes_gun, esik=t5_ESIK, n_olay=30, seed=5)
    kg_top = int(sum(sum(v["fark"].values()) + v["olay_es_aday_fark"] for v in KG.values()))
    R["b_kesme"] = {"gecti": bool(b_ok and kg_top == 0), "olay": b_det, "tam_yeniden_esit": bool(tam_eq),
                    "cetvel_kesme": KG, "cetvel_kesme_fark_toplam": kg_top}
    # (c) GÖMÜLÜ ETKİ: olaysız rastgele kümeler (U12 ay kümelenmesi); gerçek olay getirisi okunmaz
    oz = json.load(open(os.path.join(t5_SCR, "olay_ozet.json"), encoding="utf-8"))
    ay = oz["N1"]["ay_agirlik"]
    c_det = {}; c_ok = True
    for kod, et in (("N1", 0.20), ("N2", 0.10)):
        h = t5_HIP[kod]["h"]
        n = max(int(oz[kod]["hucre_birincil"]["olculebilir"]), 30)
        ol = t5_rastgele_kume(n, 500 + h, ay, h, P, K)
        sonuc = {}
        for ek in (0.0, et):
            s = C.ia_satirlar(ol, h=h, esik=t5_ESIK, P=P, haric_geri=t5_HARIC_GERI, ek_getiri=ek)
            ist = C.ia_karar_istatistigi(s, yon="yukari")
            sonuc[f"etki_{ek:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                        "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_alt"] > 0)}
        c_det[kod] = sonuc
        c_ok &= sonuc[f"etki_{et:+.2f}"]["anlamli"]
    R["c_gomulu_etki"] = {"gecti": bool(c_ok), "ayrinti": c_det, "not": "etki 0 satırı bilgi (tek koşu)"}
    R["gecti"] = bool(a_ok and R["b_kesme"]["gecti"] and c_ok)
    _t5_json_yaz(R, os.path.join(t5_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kalibrasyon (ufuk 250)
def t5_kalibrasyon(nler=t5_KAL_NLER, tekrar: int = t5_TEKRAR, etkiler=t5_KAL_ETKI, seed: int = 250, h: int = 250,
                   B: int = C.IA_B) -> Dict[str, Any]:
    t5_kapi()
    yol_test = os.path.join(t5_SCR, "test.json")
    if not os.path.exists(yol_test) or not json.load(open(yol_test, encoding="utf-8")).get("gecti"):
        raise T5Hata("önce `test` komutu geçmeli")
    P = C.ia_panel_yukle(); K = C.ia_kova(P, t5_ESIK)
    oz = json.load(open(os.path.join(t5_SCR, "olay_ozet.json"), encoding="utf-8"))
    ay = oz["N1"]["ay_agirlik"]
    sonuc: Dict[str, Any] = {"surum": t5_SURUM, "cetvel": C.IA_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                             "h": h, "esik": t5_ESIK, "haric_geri": t5_HARIC_GERI, "tekrar": tekrar,
                             "ay_kumelenmesi": "N1 ölçülebilir olaylarının t ayları (U12)", "ay_sayisi": len(ay),
                             "ay_agirlik": ay, "nler": {}}
    for n in nler:
        kay = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0,
               "yanlis_aralik_kacinma": 0, "ters_hucre_yukari": 0, "ort_n": [], "ort_fark": [], "ay_kume": [],
               "yakala": {str(d): {"aday": 0, "aralik": 0} for d in etkiler}, "gecerli_tekrar": 0}
        t0 = time.time()
        for r in range(tekrar):
            ol = t5_rastgele_kume(n, seed * 100003 + n * 7 + r, ay, h, P, K)
            s0 = C.ia_satirlar(ol, h=h, esik=t5_ESIK, P=P, haric_geri=t5_HARIC_GERI)
            if len(s0) < 10:
                continue
            kay["gecerli_tekrar"] += 1
            kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
            kay["ay_kume"].append(int(s0["ay"].nunique()))
            for yon in ("yukari", "kacinma"):
                ist = C.ia_karar_istatistigi(s0, yon=yon, B=B, seed=r)
                if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                    kay[f"yanlis_aday_{yon}"] += 1
                if (yon == "yukari" and ist["ci_alt"] > 0) or (yon == "kacinma" and ist["ci_ust"] < 0):
                    kay[f"yanlis_aralik_{yon}"] += 1
                if yon == "yukari" and ist["ters_hucre"]:
                    kay["ters_hucre_yukari"] += 1
            for d in etkiler:
                s1 = C.ia_satirlar(ol, h=h, esik=t5_ESIK, P=P, haric_geri=t5_HARIC_GERI, ek_getiri=d)
                ist = C.ia_karar_istatistigi(s1, yon="yukari", B=B, seed=r)
                if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                    kay["yakala"][str(d)]["aday"] += 1
                if ist["ci_alt"] > 0:
                    kay["yakala"][str(d)]["aralik"] += 1
            if (r + 1) % 25 == 0:
                _log.info("kalibrasyon 250 n=%d: %d / %d (%.0f sn); yanlış ADAY yukarı %d", n, r + 1, tekrar,
                          time.time() - t0, kay["yanlis_aday_yukari"])
        g = max(kay["gecerli_tekrar"], 1)
        sonuc["nler"][str(n)] = {
            "gecerli_tekrar": kay["gecerli_tekrar"], "olculen_n_ortanca": float(np.median(kay["ort_n"])),
            "ay_kume_ortanca": float(np.median(kay["ay_kume"])),
            "fark_ort_ortalama_puan": float(np.mean(kay["ort_fark"]) * 100),
            "fark_ort_sd_puan": float(np.std(kay["ort_fark"]) * 100),
            "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g, "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g,
            "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
            "yanlis_aralik_kacinma": kay["yanlis_aralik_kacinma"] / g,
            "ters_hucre_yukari": kay["ters_hucre_yukari"] / g,
            "yakala": {d: {"aday": v["aday"] / g, "aralik": v["aralik"] / g} for d, v in kay["yakala"].items()},
            "sure_sn": round(time.time() - t0, 1)}
        _log.info("kalibrasyon 250 n=%d: %s", n, json.dumps(sonuc["nler"][str(n)]))
    yanlis = {n: v["yanlis_aday_yukari"] for n, v in sonuc["nler"].items()}
    sonuc["kusurlu"] = bool(any(v > t5_KAL_ESIK_YANLIS for v in yanlis.values()))
    sonuc["kural"] = ("yukarı yönde yanlış ADAY payı n = 100 ya da 300'den birinde > 0,05 ise ufuk 250 kararı "
                      "ÖLÇÜLEMEDİ (CETVEL KUSURLU) (U12)")
    _t5_json_yaz(sonuc, t5_KAL)
    return sonuc


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan ÖNCE)
def _t5_satirlar(kod: str, tab: Dict[str, Any], P: Dict[str, Any], h: Optional[int] = None,
                 esik: float = t5_ESIK) -> pd.DataFrame:
    hh = h or t5_HIP[kod]["h"]
    ol = tab[kod]["olay"].drop(columns=["t_satir", "b0_satir", "t5_satir"], errors="ignore")
    return C.ia_satirlar(ol, h=hh, esik=esik, haric=tab[kod]["haric"], haric_geri=t5_HARIC_GERI, P=P)


def t5_plasebo() -> Dict[str, Any]:
    t5_kapi()
    for f in ("test.json",):
        yol = os.path.join(t5_SCR, f)
        if not os.path.exists(yol) or not json.load(open(yol, encoding="utf-8")).get("gecti"):
            raise T5Hata("önce `test` komutu geçmeli")
    if not os.path.exists(t5_KAL):
        raise T5Hata("önce `kalibrasyon` komutu (iş tanımı sırası)")
    P = C.ia_panel_yukle(); C.ia_kova(P, t5_ESIK); tab = _t5_tablo_oku()
    R: Dict[str, Any] = {}; gizli: Dict[str, Any] = {}; satir_kayit: Dict[str, pd.DataFrame] = {}
    for kod, hp in t5_HIP.items():
        t0 = time.time()
        s = _t5_satirlar(kod, tab, P)
        satir_kayit[kod] = s
        haric = tab[kod]["haric"]
        pl1 = C.ia_pl1(s, yon=hp["yon"], esik=t5_ESIK, haric=haric, haric_geri=t5_HARIC_GERI, P=P, tekrar=t5_TEKRAR,
                       seed=11)
        pl2 = t5_pl2(s, hp["yon"], haric, hp["pl2_mod"], hp["pl2_uzak"], P=P, tekrar=t5_TEKRAR, seed=22)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "pl1": {k: pl1[k] for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                              "olay_basi_gecerli")},
                  "pl2": {k: pl2[k] for k in ("mod", "uzaklik_gecerli_bar", "tekrar", "ort", "pl2_tekrar_ort_sd",
                                              "olay_pl2_yok", "olay_pl2_var", "aday_gun_ortanca", "pay_ayni_sirket",
                                              "yanlilik_ayni_sirket")}}
        gizli[kod] = {k: pl2[k] for k in ("gercek_eksi_pl2", "alt", "ust", "p")}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.2f temiz %s; PL2 ort %s, PL2'siz olay %d",
                  kod, time.time() - t0, len(s), pl1["pay"], pl1["yanlilik"], pl1["temiz"], pl2["ort"],
                  pl2["olay_pl2_yok"])
    pickle.dump(satir_kayit, open(os.path.join(t5_SCR, "satirlar.pkl"), "wb"))
    _t5_json_yaz(R, os.path.join(t5_SCR, "plasebo.json"))
    _t5_json_yaz(gizli, os.path.join(t5_SCR, "pl2_gercek_gizli.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def _t5_mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {}
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_ortanca": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_ortanca": float(s["es_n"].median())}


def _t5_ist_kisa(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay",
                                    "ilk10_haric_ort", "ilk10_haric_isaret", "hucreler", "ters_hucre", "hucre_sayilari")}


def t5_kos(zorla: bool = False) -> Dict[str, Any]:
    t5_kapi()
    isaret = os.path.join(t5_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T5Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "pl2_gercek_gizli.json", "satirlar.pkl"):
        if not os.path.exists(os.path.join(t5_SCR, f)):
            raise T5Hata(f"önce `plasebo` komutu ({f} yok)")
    if not os.path.exists(t5_KAL):
        raise T5Hata("kalibrasyon dosyası yok")
    with open(isaret, "a") as f_is:
        f_is.write(time.strftime("%Y-%m-%d %H:%M:%S") + (" yeniden (zorla: hata düzeltmesi; sonuç okunmadan çöken koşu)"
                                                        if zorla else "") + "\n")
    P = C.ia_panel_yukle(); K = C.ia_kova(P, t5_ESIK); tab = _t5_tablo_oku()
    satir = pickle.load(open(os.path.join(t5_SCR, "satirlar.pkl"), "rb"))
    PLJ = json.load(open(os.path.join(t5_SCR, "plasebo.json"), encoding="utf-8"))
    GZ = json.load(open(os.path.join(t5_SCR, "pl2_gercek_gizli.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(t5_SCR, "olay_ozet.json"), encoding="utf-8"))
    KAL = json.load(open(t5_KAL, encoding="utf-8"))
    sirket = t5_sirket_oku(); sic = dict(zip(sirket["sembol"], sirket["sic"].astype(str)))
    sonuc: Dict[str, Any] = {"surum": t5_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "on_kayit": "IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56)", "esik_dv20": t5_ESIK,
                             "haric_geri": t5_HARIC_GERI,
                             "kalibrasyon250": {"kusurlu": KAL.get("kusurlu"),
                                                "yanlis_aday_yukari": {n: v["yanlis_aday_yukari"] for n, v in KAL["nler"].items()},
                                                "yakala_aday": {n: {d: x["aday"] for d, x in v["yakala"].items()}
                                                                for n, v in KAL["nler"].items()}},
                             "hipotez": []}
    for kod, hp in t5_HIP.items():
        t0 = time.time()
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(t5_SCR, f"olay_{kod}.csv"))
        s[["sembol", "t"]].to_csv(os.path.join(t5_SCR, f"kimlik_{kod}.csv"), index=False)
        ist = C.ia_karar_istatistigi(s, yon=hp["yon"])
        pl1 = PLJ[kod]["pl1"]
        pl2 = dict(PLJ[kod]["pl2"]); pl2.update(GZ[kod])
        karar = C.ia_oneri_karar(ist, pl1, pl2, anlamli=hp["anlamli"], min_n=t5_MIN_N)
        if hp["h"] == 250 and KAL.get("kusurlu"):
            karar = {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["kalibrasyon 250 yanlış ADAY > %5"] + karar["neden"]}
        # doz (bilgi)
        dz = tab[kod]["olay"][["sembol", "t", hp["doz"]]]
        # satır tablosu doz sütununu olay tablosundan zaten taşır (ia_satirlar ek sütunları geçirir); yoksa eklenir
        sd = s if hp["doz"] in s.columns else s.merge(dz, on=["sembol", "t"], how="left")
        doz = C.ia_doz(sd, hp["doz"])
        # olasılık tablosu (250)
        ol = tab[kod]["olay"][["sembol", "t"]]
        ot = C.ia_olasilik(ol, esik=t5_ESIK, ufuk=250, haric=tab[kod]["haric"], haric_geri=t5_HARIC_GERI, P=P)
        # portföy
        port = t5_portfoy(s, tab[kod]["haric"], P, K)
        mut = _t5_mutlak(s)
        kul = None
        if karar["karar"] == "ADAY":
            kul = bool(mut["olay_r_ortanca"] > 0 and mut["olay_r_ortanca"] > mut["es_r_ortanca"] and port["sart_p90"])
            karar = {"karar": "ADAY (KULLANILABİLİR)" if kul else "OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL",
                     "neden": karar["neden"]}
        # bilgi ufukları ve B kolu
        bilgi = {}
        for hb in hp["bilgi_h"]:
            sb = _t5_satirlar(kod, tab, P, h=hb)
            ib = C.ia_karar_istatistigi(sb, yon=hp["yon"])
            bilgi[f"h{hb}"] = dict(_t5_ist_kisa(ib), mutlak=_t5_mutlak(sb), sayim=sb.attrs.get("sayim"))
            C.ia_csv_yaz(sb, os.path.join(t5_SCR, f"olay_{kod}_h{hb}.csv"))
        sB = _t5_satirlar(kod, tab, P, esik=C.IA_ESIK_B)
        iB = C.ia_karar_istatistigi(sB, yon=hp["yon"]) if len(sB) else {"n": 0}
        kayit = {
            "kod": kod, "ad": hp["ad"], "yon": hp["yon"], "ufuk": hp["h"], "anlamli": hp["anlamli"], "n": ist["n"],
            "olay_sayim": OZ[kod]["sayim"], "olculebilir": OZ[kod]["hucre_birincil"], "satir_sayim": PLJ[kod]["sayim"],
            "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
            "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
            "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
            "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
            "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
            "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
            "pl1": pl1, "pl2": pl2, "doz_rho": doz.get("rho"), "doz": doz, "mutlak": mut, "olasilik": ot,
            "portfoy": port, "kullanilabilir": kul, "bilgi_ufuk": bilgi,
            "B_kolu": {x: iB.get(x) for x in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort")},
            "oneri_karar": karar["karar"], "oneri_neden": karar["neden"],
        }
        if kod == "N1":
            n1b = {}
            for hb in (60, 250):
                D = t5_n1b(tab["N1"]["olay"], sic, P, K, tab["N1"]["haric"], hb)
                if len(D):
                    C.ia_csv_yaz(D, os.path.join(t5_SCR, f"olay_N1b_h{hb}.csv"))
                    ib = C.ia_karar_istatistigi(D, yon="yukari")
                    n1b[f"h{hb}"] = dict(_t5_ist_kisa(ib), mutlak=_t5_mutlak(D), sayim=D.attrs.get("sayim"),
                                         es_duzey={str(a): int(b) for a, b in D["es_duzey"].value_counts().items()})
                else:
                    n1b[f"h{hb}"] = {"n": 0, "sayim": D.attrs.get("sayim")}
            kayit["N1b_bilgi"] = n1b
        sonuc["hipotez"].append(kayit)
        _log.info("%s n %d fark %.4f [%.4f; %.4f] karar %s (%.0f sn)", kod, ist["n"], ist["fark_ort"], ist["ci_alt"],
                  ist["ci_ust"], karar["karar"], time.time() - t0)
    _t5_json_yaz(sonuc, t5_SONUC)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t5_dogrula() -> Dict[str, Any]:
    S = json.load(open(t5_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    veri = t5_fiyat_ham()
    tab = _t5_tablo_oku()
    R: Dict[str, Any] = {}
    for h in S["hipotez"]:
        kod = h["kod"]
        d = pd.read_csv(os.path.join(t5_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in ("2013-17", "2018-22", "2023-26"):
            m = hucre == ad
            yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean()) if m.sum() else None
            eski = (h["hucreler"].get(ad) or {}).get("fark_ort")
            hc[ad] = {"n": int(m.sum()), "yeniden": yeni, "json": eski,
                      "esit": (yeni is None and eski is None) or (yeni is not None and eski is not None
                                                                   and abs(yeni - eski) < 1e-9)}
        rr = []
        for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            giris = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / giris - 1.0
            rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r,
                       "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=t5_ESIK, haric=tab[kod]["haric"], haric_geri=t5_HARIC_GERI)
            rs = []
            for s in ad["aday_k3"]:
                df = veri[s]
                if x["giris_gunu"] not in df.index:
                    continue
                g = df.loc[x["giris_gunu"]]
                if not (float(g["Volume"]) > 0 and float(g["High"]) > float(g["Low"])):
                    continue
                gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
                ac = df["Adj Close"][(df.index >= x["t"]) & (df.index <= x["cikis_gunu"])].dropna()
                ac = ac[ac > 0]
                if not np.isfinite(gi) or len(ac) == 0 or ac.index[-1] != x["cikis_gunu"]:
                    continue
                if (np.log(ac / ac.shift(1)).dropna() > np.log(3.0)).any():
                    continue
                rs.append(float(ac.iloc[-1]) / gi - 1.0)
            es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs), "es_n_csv": int(x["es_n"]),
                            "es_ort_ham": float(np.mean(rs)) if rs else None, "es_ort_csv": float(x["es_ort"])})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float((d["r"] - d["es_ort"]).mean()),
                  "ortalama_json": h["fark_ort"], "medyan_yeniden": float((d["r"] - d["es_ort"]).median()),
                  "medyan_json": h["fark_medyan"]}
    _t5_json_yaz(R, os.path.join(t5_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t5(_once=_CK_ONCE_T5, _dosya="iz_ara2_t5.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T5", {})
    atla = ("_CK_ONCE_T5", "_CK_KAYIT_T5", "_cakisma_kontrol_t5", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "re", "sys", "glob", "gzip", "np", "pd", "json", "time", "heapq", "pickle", "logging", "argparse",
           "annotations", "Any", "Callable", "Dict", "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t5()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 2 T5: spin-off, S&P 500'den çıkarma, kalibrasyon 250")
    ap.add_argument("komut", choices=["olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    ap.add_argument("--tekrar", type=int, default=t5_TEKRAR)
    ap.add_argument("--zorla", action="store_true",
                    help="kos: yalnız sonuç okunmadan çöken koşunun kod hatası düzeltilince (HATA'ya yazılır)")
    a = ap.parse_args(argv)
    try:
        if a.komut == "kalibrasyon":
            R = t5_kalibrasyon(tekrar=a.tekrar)
        else:
            f = {"olay": t5_olay, "test": t5_test, "plasebo": t5_plasebo, "kos": t5_kos, "dogrula": t5_dogrula}[a.komut]
            R = f(zorla=True) if (a.komut == "kos" and a.zorla) else f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str))
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T5Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
