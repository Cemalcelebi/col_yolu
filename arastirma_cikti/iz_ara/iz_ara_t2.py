# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1 — T2 SEC BİLDİRİM OLAYLARI (iş tanımı arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md,
bölüm 3 T2).

Önek `t2_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py, değiştirilmeden) ve ortak veriyle
(IA_SCR/veri/sec_bildirim.parquet). Uygulama ayrıntıları ölçümden önce IZ_ARA_T2_KONTROL.md'de (V1-V14) sabitlendi.

Hipotezler (yön ve eşik iş tanımından; değiştirilmez). Her olay "ilk" = aynı şirkette önceki 180 takvim gününde
aynı tür yok (S1'de 365). Evren DV20 >= 200 bin $ (olay ve eşler aynı şart).
  S1 13D İLK BAŞVURU        [yukarı]   SC 13D / SCHEDULE 13D (/A hariç); 5'ten çok asıl 13D'si olan şirket çıkarılır.
  S2 GEÇ BİLDİRİM           [kaçınma]  NT 10-K / NT 10-Q.
  S3 KOTASYON UYARISI       [kaçınma]  8-K, madde 3.01.
  S4 GÜVENİLMEZ BİLANÇO     [kaçınma]  8-K, madde 4.02.
  S5 RAF ÜZERİNDEN SATIŞ    [kaçınma]  424B5; doz = son 365 gündeki 424B5 sayısı.
  S6 İHRAÇÇI İHALE TEKLİFİ  [yukarı]   SC TO-I (/A hariç).
  S7 13G İLK BAŞVURU        [bilgi]    SC 13G / SCHEDULE 13G (/A hariç); yılda 20'den çok asıl 13G'si olan şirket çıkarılır.

SIRA (değişmez): kontrol kapısı -> olay -> test -> plasebo -> kos (bir kez) -> dogrula.
Komutlar:  python -I iz_ara_t2.py olay | test | plasebo | kos | dogrula
"""
from __future__ import annotations

_CK_ONCE_T2 = {k: id(v) for k, v in globals().items()}

import os
import sys
import glob
import gzip
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

t2_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t2_REPO = os.path.abspath(os.path.join(t2_DIZIN, "..", ".."))
if t2_DIZIN not in sys.path:
    sys.path.insert(0, t2_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

t2_SCR = os.path.join(C.IA_SCR, "t2")
t2_VERI = os.path.join(C.IA_SCR, "veri")
t2_KONTROL = os.path.join(t2_DIZIN, "IZ_ARA_T2_KONTROL.md")
t2_SONUC = os.path.join(t2_DIZIN, "iz_ara_t2_sonuc.json")
t2_H = 60
t2_TEKIL = 60          # V6
t2_ANLAMLI = 0.05      # 60 günde 5 puan
t2_ESIK = C.IA_ESIK_KUCUK   # V1: bütün T2 hipotezleri DV20 >= 200 bin $

t2_HIP: Dict[str, Dict[str, Any]] = {
    "S1": {"ad": "13D İLK BAŞVURU", "yon": "yukari", "form": ("SC 13D", "SCHEDULE 13D"), "madde": None,
           "gun": 365, "doz": None, "karar": True},
    "S2": {"ad": "GEÇ BİLDİRİM", "yon": "kacinma", "form": ("NT 10-K", "NT 10-Q"), "madde": None,
           "gun": 180, "doz": None, "karar": True},
    "S3": {"ad": "KOTASYON UYARISI", "yon": "kacinma", "form": ("8-K",), "madde": "3.01",
           "gun": 180, "doz": None, "karar": True},
    "S4": {"ad": "GÜVENİLMEZ BİLANÇO", "yon": "kacinma", "form": ("8-K",), "madde": "4.02",
           "gun": 180, "doz": None, "karar": True},
    "S5": {"ad": "RAF ÜZERİNDEN SATIŞ", "yon": "kacinma", "form": ("424B5",), "madde": None,
           "gun": 180, "doz": "s365", "karar": True},
    "S6": {"ad": "İHRAÇÇI İHALE TEKLİFİ", "yon": "yukari", "form": ("SC TO-I",), "madde": None,
           "gun": 180, "doz": None, "karar": True},
    "S7": {"ad": "13G İLK BAŞVURU (bilgi)", "yon": "yukari", "form": ("SC 13G", "SCHEDULE 13G"), "madde": None,
           "gun": 180, "doz": None, "karar": False},
}
t2_S1_ESIK = 5      # örneklemde 5'ten çok asıl 13D -> başvuran
t2_S7_ESIK = 20     # bir yılda 20'den çok asıl 13G -> başvuran
t2_HUCRE = ("2013-17", "2018-22", "2023-26")

_log = logging.getLogger("iz_ara_t2")
if not _log.handlers:
    _h2 = logging.StreamHandler(sys.stderr)
    _h2.setFormatter(logging.Formatter("%(asctime)s t2 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h2)
    _log.setLevel(logging.INFO)


class T2Hata(RuntimeError):
    """T2 ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / VERİ
def t2_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t2_REPO not in sys.path:
        sys.path.insert(0, t2_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t2_KONTROL)


def t2_sec_oku() -> pd.DataFrame:
    yol = os.path.join(t2_VERI, "sec_bildirim.parquet")
    if not os.path.exists(yol):
        raise T2Hata(f"sec_bildirim.parquet yok: {yol}")
    S = pd.read_parquet(yol)
    gerek = ("sembol", "cik", "form", "filingDate", "kabul_ny", "items", "accession", "karar_gunu")
    eks = [c for c in gerek if c not in S.columns]
    if eks:
        raise T2Hata(f"sec_bildirim.parquet eksik sütun {eks}")
    S = S[list(gerek)].copy()
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["items"] = S["items"].fillna("").astype(str)
    return S


def _madde_var(items: pd.Series, madde: str) -> np.ndarray:
    """Virgülle ayrılmış madde listesinde TAM madde (alt dize değil: '13.01' '3.01' sayılmaz)."""
    return np.array([madde in [m.strip() for m in x.split(",")] for x in items], dtype=bool)


def t2_tur(S: pd.DataFrame, kod: str) -> pd.DataFrame:
    h = t2_HIP[kod]
    m = S["form"].isin(h["form"]).to_numpy(bool).copy()
    if h["madde"]:
        m &= _madde_var(S["items"], h["madde"])
    return S[m]


# ------------------------------------------------------------------ OLAY KURUCU (fiyat / getiri okumaz)
def t2_olay_kur(S: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int],
                ayikla_sabit: Optional[Dict[str, set]] = None
                ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Bildirim tablosundan yedi hipotezin olayları (ayıklama sonrası, tekilleştirme öncesi), hariç listeleri
    (o türün bütün bildirimleri; V7) ve sayımlar. Yalnız bildirimler kullanılır; fiyat girdisi YOK.
    ayikla_sabit: {kod: başvuran sembol kümesi} verilirse başvuran ayıklaması bu kümeyle yapılır (kesme testi)."""
    takv = tarih.to_numpy("datetime64[ns]")
    T = len(takv)
    S = S[S["sembol"].isin(jmap.keys())]
    olay: Dict[str, pd.DataFrame] = {}
    haric: Dict[str, pd.DataFrame] = {}
    say: Dict[str, Any] = {"satir": int(len(S))}
    for kod, h in t2_HIP.items():
        X = t2_tur(S, kod).sort_values(["sembol", "kabul_ny", "accession"], kind="mergesort").reset_index(drop=True)
        fd = X["filingDate"]
        onceki = fd.groupby(X["sembol"]).shift(1)
        ilk = (onceki.isna() | ((fd - onceki).dt.days > h["gun"])).to_numpy(bool)
        dolu = X["karar_gunu"].notna().to_numpy(bool)
        hs = X.loc[dolu, ["sembol", "karar_gunu"]].rename(columns={"karar_gunu": "t"}).reset_index(drop=True)
        haric[kod] = hs
        O = X[ilk & dolu].copy()
        ks: Dict[str, Any] = {"tur_satir": int(len(X)), "tur_satir_dolu": int(dolu.sum()),
                              "ilk": int((ilk & dolu).sum())}
        # V5 başvuran ayıklaması
        cik_set: set = set()
        if kod in ("S1", "S7"):
            A = X[dolu]
            if kod == "S1":
                sayi = A.groupby("sembol").size()
                cik_set = set(sayi[sayi > t2_S1_ESIK].index)
                alt_okuma = O.groupby("sembol").size()
                ks["alt_okuma_basvuran_sembol"] = int((alt_okuma > t2_S1_ESIK).sum())
                # bilgi: yalnız geçmişle (olay gününe kadarki asıl başvuru sayısı) ayıklansaydı
                kum = []
                for s, g in O.groupby("sembol", sort=False):
                    a = np.sort(A.loc[A["sembol"] == s, "karar_gunu"].to_numpy("datetime64[ns]"))
                    for t in g["karar_gunu"].to_numpy("datetime64[ns]"):
                        kum.append((s, t, int(np.searchsorted(a, t, side="right")) > t2_S1_ESIK))
                kd = pd.DataFrame(kum, columns=["sembol", "karar_gunu", "gecmis_ayikla"])
                tam_ayikla = kd["sembol"].isin(cik_set)
                ks["gecmisle_ayiklama_farkli_olay"] = int((tam_ayikla != kd["gecmis_ayikla"]).sum())
            else:
                yil = A["karar_gunu"].dt.year
                sayi = A.groupby([A["sembol"], yil]).size()
                cik_set = set(sayi[sayi > t2_S7_ESIK].index.get_level_values(0))
                alt_okuma = O.groupby([O["sembol"], O["karar_gunu"].dt.year]).size()
                ks["alt_okuma_basvuran_sembol"] = int(len(set(alt_okuma[alt_okuma > t2_S7_ESIK]
                                                              .index.get_level_values(0))))
            if ayikla_sabit is not None and kod in ayikla_sabit:
                cik_set = set(ayikla_sabit[kod])
            ks["basvuran_sembol"] = int(len(cik_set))
            ks["basvuran_ornek"] = sorted(cik_set)[:40]
            dus = O["sembol"].isin(cik_set)
            ks["basvuran_cikan_olay"] = int(dus.sum())
            O = O[~dus]
        ks["basvuran_kume"] = sorted(cik_set)
        # doz (S5)
        if h["doz"] == "s365":
            # olay dahil, kabul anı olayınkinden sonra olmayan ve filingDate >= olay filingDate - 365 gün olan
            # 424B5 sayısı (aynı gün daha geç kabul edilen bildirim sayılmaz: geleceğe bakma yok)
            dz = np.zeros(len(O), dtype=np.int64)
            grp = {s: (g["kabul_ny"].to_numpy(), g["filingDate"].to_numpy("datetime64[ns]"))
                   for s, g in X.groupby("sembol")}
            for k, (s, kb, f) in enumerate(zip(O["sembol"].to_numpy(), O["kabul_ny"].to_numpy(),
                                               O["filingDate"].to_numpy("datetime64[ns]"))):
                ak, af = grp[s]
                dz[k] = int(((ak <= kb) & (af >= f - np.timedelta64(365, "D"))).sum())
            O["s365"] = dz.astype(float)
        # takvim satırı
        tt = O["karar_gunu"].to_numpy("datetime64[ns]")
        row = np.searchsorted(takv, tt, side="left")
        ic = row < T
        ks["takvim_disi"] = int((~ic).sum())
        O = O[ic].copy(); row = row[ic]
        ks["takvimde_degil"] = int((takv[row] != O["karar_gunu"].to_numpy("datetime64[ns]")).sum())
        O["satir"] = row.astype(np.int64)
        O["t"] = tarih[row]
        O["kabul"] = O["kabul_ny"].astype(str)
        sut = ["sembol", "t", "satir", "cik", "form", "filingDate", "kabul", "items", "accession"]
        if h["doz"]:
            sut.append(h["doz"])
        olay[kod] = O[sut].sort_values(["sembol", "satir"], kind="mergesort").reset_index(drop=True)
        ks["olay"] = int(len(olay[kod]))
        say[kod] = ks
    # aynı accession iki panel sembolünde (başvuran + konu ya da ortak başvuru)
    cok = S.groupby("accession")["sembol"].nunique()
    cok = set(cok[cok > 1].index)
    for kod in t2_HIP:
        say[kod]["ortak_accession_olay"] = int(olay[kod]["accession"].isin(cok).sum())
    return olay, haric, say


def t2_tekil(df: pd.DataFrame, ara: int = t2_TEKIL) -> pd.DataFrame:
    """V6: aynı sembolde tutulan son olaydan `ara` işlem gününden yakın olay atılır (ilk tutulur)."""
    if len(df) == 0:
        return df.copy()
    tut = np.zeros(len(df), bool)
    son: Dict[str, int] = {}
    for k, (s, r) in enumerate(zip(df["sembol"].to_numpy(), df["satir"].to_numpy())):
        if s not in son or r - son[s] >= ara:
            tut[k] = True; son[s] = int(r)
    return df[tut].reset_index(drop=True)


def _hucre_ad(t: pd.Series) -> pd.Series:
    y = pd.to_datetime(t).dt.year
    return pd.Series(np.select([y <= 2017, y <= 2022], ["2013-17", "2018-22"], "2023-26"), index=t.index)


def _durum_yol() -> str:
    return os.path.join(t2_SCR, "olay_tablolari.pkl")


# ------------------------------------------------------------------ K10: ham SEC önbelleği, bağımsız ayrıştırma
def _ham_bul(cik: int, accession: str) -> Optional[Dict[str, Any]]:
    d = os.path.join(t2_VERI, "sec_ham")
    yollar = [os.path.join(d, f"CIK{int(cik):010d}.json.gz")] + sorted(
        glob.glob(os.path.join(d, f"CIK{int(cik):010d}-submissions-*.json.gz")))
    for y in yollar:
        if not os.path.exists(y):
            continue
        J = json.load(gzip.open(y, "rt", encoding="utf-8"))
        R = J["filings"]["recent"] if "filings" in J else J
        acc = R.get("accessionNumber", [])
        if accession in acc:
            k = acc.index(accession)
            return {"dosya": os.path.basename(y), "form": R["form"][k], "filingDate": R["filingDate"][k],
                    "acceptanceDateTime": R["acceptanceDateTime"][k], "items": R.get("items", [""] * len(acc))[k]}
    return None


# ------------------------------------------------------------------ KOMUT: olay
def t2_olay() -> Dict[str, Any]:
    t2_kapi()
    os.makedirs(t2_SCR, exist_ok=True)
    P = C.ia_panel_yukle()
    S = t2_sec_oku()
    ham, haric, say = t2_olay_kur(S, P["tarih"], P["j"])
    T = len(P["tarih"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
    K = C.ia_kova(P, t2_ESIK)
    ozet: Dict[str, Any] = {"sayim": {k: {x: v for x, v in say[k].items() if x != "basvuran_kume"} for k in t2_HIP}
                            | {"satir": say["satir"]}, "hipotez": {}}
    tablo: Dict[str, Dict[str, Any]] = {}
    for kod, h in t2_HIP.items():
        H = ham[kod]; Tk = t2_tekil(H)
        r = Tk["satir"].to_numpy(np.int64); j = Tk["sembol"].map(P["j"]).to_numpy(np.int64)
        ok_k = r + t2_H <= son
        rr = np.minimum(r, T - 2)
        ev = K["ev"][rr, j] & ok_k
        gg = ev & P["gec"][rr + 1, j]
        Tk = Tk.assign(hucre=_hucre_ad(Tk["t"]), evrende=ev, giris_gecerli=gg)
        hs = {}
        for ad in t2_HUCRE:
            m = Tk["hucre"] == ad
            hs[ad] = {"tekil": int(m.sum()), "evren_giris_gecerli": int((m & Tk["giris_gecerli"]).sum())}
        ozet["hipotez"][kod] = {"ad": h["ad"], "ilk_ayiklama_sonrasi": int(len(H)), "tekil": int(len(Tk)),
                                "kesik_asan": int((~ok_k).sum()), "evren_disi": int((ok_k & ~ev).sum()),
                                "giris_gecersiz": int((ev & ~gg).sum()), "evren_giris_gecerli": int(gg.sum()),
                                "sembol": int(Tk["sembol"].nunique()), "hucre": hs,
                                "haric_satir": int(len(haric[kod]))}
        if h["doz"]:
            ozet["hipotez"][kod]["doz_dagilim"] = {str(int(k)): int(v) for k, v in
                                                   Tk.loc[Tk["giris_gecerli"], h["doz"]].value_counts().sort_index().items()}
        tablo[kod] = {"ham": H, "tekil": Tk, "haric": haric[kod], "basvuran": say[kod]["basvuran_kume"]}
        Tk.to_csv(os.path.join(t2_SCR, f"olay_tablo_{kod}.csv"), index=False)
    pickle.dump(tablo, open(_durum_yol(), "wb"))
    # K10
    rng = np.random.default_rng(10)
    k10 = []
    for kod in t2_HIP:
        Tk = tablo[kod]["tekil"]
        for k in rng.choice(len(Tk), size=min(3, len(Tk)), replace=False):
            s = Tk.iloc[int(k)]
            hm = _ham_bul(int(s["cik"]), str(s["accession"]))
            esit = None
            if hm is not None:
                kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
                esit = (hm["form"] == s["form"] and hm["filingDate"] == str(pd.Timestamp(s["filingDate"]).date())
                        and str(kab) == str(s["kabul"]) and (hm["items"] or "") == (s["items"] or ""))
            k10.append({"kod": kod, "sembol": s["sembol"], "t": str(pd.Timestamp(s["t"]).date()),
                        "accession": s["accession"], "parquet": {"form": s["form"],
                        "filingDate": str(pd.Timestamp(s["filingDate"]).date()), "kabul": s["kabul"],
                        "items": s["items"]}, "ham": hm, "esit": esit})
    ozet["k10"] = k10
    ozet["k10_esit"] = f"{sum(1 for x in k10 if x['esit'])} / {len(k10)}"
    json.dump(C.ia_json_temiz(ozet), open(os.path.join(t2_SCR, "olay_ozet.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    return ozet


def _tablo_oku() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(_durum_yol()):
        raise T2Hata("önce `olay` komutu")
    return pickle.load(open(_durum_yol(), "rb"))


# ------------------------------------------------------------------ KOMUT: test (sentetik; gerçek olay getirisi okunmaz)
def _yapay() -> Tuple[pd.DataFrame, pd.DatetimeIndex, Dict[str, int], Dict[str, Any]]:
    tarih = pd.bdate_range("2013-01-02", "2026-08-31")
    sem = ["X", "Y", "Z", "W", "V", "U", "Q"]
    jmap = {s: k for k, s in enumerate(sem)}
    sat: List[Tuple[str, str, str, str, str]] = []   # sembol, form, gün, saat, items
    # X: 13D 2014-03-03, 13D/A 2014-06-02 (sayılmaz), 13D 2014-09-02 (183 gün < 365: ilk değil),
    #    13D 2015-10-01 (394 gün > 365: ilk)
    sat += [("X", "SC 13D", "2014-03-03", "10:00", ""), ("X", "SC 13D/A", "2014-06-02", "10:00", ""),
            ("X", "SC 13D", "2014-09-02", "10:00", ""), ("X", "SCHEDULE 13D", "2015-10-01", "17:00", "")]
    # Y: 6 asıl 13D (> 5) -> başvuran; olayları çıkarılır
    sat += [("Y", "SC 13D", f"{2014 + k}-02-03", "10:00", "") for k in range(6)]
    # Z: 8-K "2.02,3.01" (S3), "13.01" (değil), 8-K/A 3.01 (değil), 8-K "4.02" (S4)
    sat += [("Z", "8-K", "2016-05-02", "09:00", "2.02,3.01"), ("Z", "8-K", "2017-05-01", "09:00", "13.01"),
            ("Z", "8-K/A", "2018-05-01", "09:00", "3.01"), ("Z", "8-K", "2018-06-01", "09:00", "4.02,9.01")]
    # W: NT 10-K 2016-03-31, NT 10-Q 2016-07-11 (102 gün: ilk değil), NT 10-Q 2017-01-30 (203 gün: ilk)
    sat += [("W", "NT 10-K", "2016-03-31", "12:00", ""), ("W", "NT 10-Q", "2016-07-11", "12:00", ""),
            ("W", "NT 10-Q", "2017-01-30", "12:00", "")]
    # V: 424B5 2019-01-02, 2019-02-01, 2019-09-10 (221 gün: ilk; doz 3), 2019-09-10 ikinci (aynı gün: ilk değil)
    sat += [("V", "424B5", "2019-01-02", "09:00", ""), ("V", "424B5", "2019-02-01", "09:00", ""),
            ("V", "424B5", "2019-09-10", "09:00", ""), ("V", "424B5", "2019-09-10", "11:00", "")]
    # U: SC TO-I 2012-11-01 (karar günü yok; geriye bakışta), SC TO-I 2013-03-01 (120 gün: ilk değil),
    #    SC TO-I 2014-03-03 (ilk)
    sat += [("U", "SC TO-I", "2012-11-01", "10:00", ""), ("U", "SC TO-I", "2013-03-01", "10:00", ""),
            ("U", "SC TO-I", "2014-03-03", "10:00", "")]
    # Q: 2015'te 21 asıl 13G (başvuran -> S7'den çıkar); 13G 2016 W-ile birlikte değil
    sat += [("Q", "SC 13G", str((pd.Timestamp("2015-01-05") + pd.Timedelta(days=7 * k)).date()), "10:00", "")
            for k in range(21)]
    sat += [("W", "SC 13G", "2018-02-14", "10:00", "")]
    takv = tarih.to_numpy("datetime64[ns]")
    rows = []
    for k, (s, f, g, sa, it) in enumerate(sat):
        fd = pd.Timestamp(g)
        kab = pd.Timestamp(f"{g} {sa}").tz_localize("America/New_York")
        if fd < pd.Timestamp("2013-01-02"):
            kg = pd.NaT
        else:
            gun = np.datetime64(fd.normalize())
            i = int(np.searchsorted(takv, gun, side="left"))
            if not (i < len(takv) and takv[i] == gun and kab.hour < 16):
                i = int(np.searchsorted(takv, gun, side="right"))
            kg = pd.Timestamp(takv[i])
        rows.append({"sembol": s, "cik": 1000 + jmap[s], "form": f, "filingDate": fd, "kabul_ny": kab,
                     "items": it, "accession": f"000-{k:04d}", "karar_gunu": kg})
    S = pd.DataFrame(rows)
    S["filingDate"] = S["filingDate"].astype("datetime64[ns]")
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    bek = {
        "S1": [("X", "2014-03-03"), ("X", "2015-10-02")],      # 17:00 -> ertesi gün
        "S2": [("W", "2016-03-31"), ("W", "2017-01-30")],
        "S3": [("Z", "2016-05-02")],
        "S4": [("Z", "2018-06-01")],
        "S5": [("V", "2019-01-02"), ("V", "2019-09-10")],
        "S6": [("U", "2014-03-03")],
        "S7": [("W", "2018-02-14")],
        "S5_doz": [1.0, 3.0],
        "S1_basvuran": ["Y"], "S7_basvuran": ["Q"],
    }
    return S, tarih, jmap, bek


def t2_test() -> Dict[str, Any]:
    t2_kapi()
    R: Dict[str, Any] = {}
    # (a) bilinen cevap
    S, tarih, jmap, bek = _yapay()
    ol, _, say = t2_olay_kur(S, tarih, jmap)
    a_ok = True; ayr: Dict[str, Any] = {}
    for kod in t2_HIP:
        gor = [(s, str(pd.Timestamp(t).date())) for s, t in zip(ol[kod]["sembol"], ol[kod]["t"])]
        ok = gor == bek[kod]
        ayr[kod] = {"tuttu": bool(ok), "gorulen": gor, "beklenen": bek[kod]}
        a_ok &= bool(ok)
    dz = ol["S5"]["s365"].tolist()
    ayr["S5_doz"] = {"gorulen": dz, "beklenen": bek["S5_doz"], "tuttu": dz == bek["S5_doz"]}
    ayr["S1_basvuran"] = {"gorulen": say["S1"]["basvuran_kume"], "tuttu": say["S1"]["basvuran_kume"] == bek["S1_basvuran"]}
    ayr["S7_basvuran"] = {"gorulen": say["S7"]["basvuran_kume"], "tuttu": say["S7"]["basvuran_kume"] == bek["S7_basvuran"]}
    a_ok &= ayr["S5_doz"]["tuttu"] and ayr["S1_basvuran"]["tuttu"] and ayr["S7_basvuran"]["tuttu"]
    R["a_bilinen_cevap"] = {"gecti": bool(a_ok), "ayrinti": ayr}
    # (b) gelecek değişmezliği: gerçek bildirimler kesimden sonra silinir (başvuran listesi tam veriden sabit)
    P = C.ia_panel_yukle()
    Sg = t2_sec_oku()
    tam, _, sy = t2_olay_kur(Sg, P["tarih"], P["j"])
    sabit = {"S1": set(sy["S1"]["basvuran_kume"]), "S7": set(sy["S7"]["basvuran_kume"])}
    b_ok = True; bd = {}
    for kes in ("2016-06-30", "2020-03-16", "2024-11-29"):
        kt = pd.Timestamp(kes)
        kab_gun = Sg["kabul_ny"].dt.tz_localize(None).dt.normalize()
        kesik, _, _ = t2_olay_kur(Sg[kab_gun <= kt], P["tarih"], P["j"], ayikla_sabit=sabit)
        fark = {}
        for kod in t2_HIP:
            A_ = tam[kod][tam[kod]["t"] <= kt].drop(columns=["s365"], errors="ignore").reset_index(drop=True)
            B_ = kesik[kod][kesik[kod]["t"] <= kt].drop(columns=["s365"], errors="ignore").reset_index(drop=True)
            esit = (len(A_) == len(B_)) and A_.equals(B_)
            if "s365" in tam[kod].columns:
                a2 = tam[kod].loc[tam[kod]["t"] <= kt, "s365"].to_numpy()
                b2 = kesik[kod].loc[kesik[kod]["t"] <= kt, "s365"].to_numpy()
                esit = esit and np.array_equal(a2, b2)
            fark[kod] = {"tam": int(len(A_)), "kesik": int(len(B_)), "esit": bool(esit)}
            b_ok &= esit
        bd[kes] = fark
    R["b_gelecek_degismezligi"] = {"gecti": bool(b_ok), "ayrinti": bd,
                                   "not": "başvuran ayıklama listesi tam veriden sabit tutuldu (V5; SINIR)"}
    # (c) gömülü etki: OLAYSIZ rastgele olaylarda (gerçek olay getirisi okunmaz)
    tab = _tablo_oku()
    c_ok = True; cd = {}
    for kod, h in t2_HIP.items():
        n = max(int(tab[kod]["tekil"]["giris_gecerli"].sum()), 30)
        ol_r = C.ia_rastgele_olaylar(n, seed=200 + int(kod[1]), esik=t2_ESIK, h=t2_H, P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = C.ia_satirlar(ol_r, h=t2_H, esik=t2_ESIK, P=P, ek_getiri=isr * et)
            ist = C.ia_karar_istatistigi(s, yon=h["yon"])
            yakal = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                        "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yakal)}
        cd[kod] = sonuc
        if n >= 100:
            c_ok &= sonuc["etki_+0.10"]["beklenen_yonde_anlamli"]
    R["c_gomulu_etki"] = {"gecti": bool(c_ok), "ayrinti": cd,
                          "not": "n < 100 hipotezde yakalama şart değil (iş tanımı: n < 100 ÖLÇÜLEMEDİ); etki 0 satırı bilgi"}
    # (d) fiyat değişince olay / kova değişmez: olay kurucu fiyat almaz; kova yalnız t'ye kadar (cetvel kesme testi)
    S2_, _, _ = t2_olay_kur(Sg, P["tarih"], P["j"])
    d_ok = all(S2_[k].equals(tam[k]) for k in t2_HIP)
    R["d_fiyattan_bagimsiz"] = {"gecti": bool(d_ok), "not": "t2_olay_kur imzasında fiyat / hacim girdisi yok; "
                                "iki kurulum birebir aynı; kova değişmezliği cetvel kesme testinde (fark 0)"}
    R["gecti"] = bool(a_ok and b_ok and c_ok and d_ok)
    json.dump(C.ia_json_temiz(R), open(os.path.join(t2_SCR, "test.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def _satirlar(kod: str, P, tab, esik: float = t2_ESIK) -> pd.DataFrame:
    Tk = tab[kod]["tekil"]
    keep = ["sembol", "t", "form", "accession"] + ([t2_HIP[kod]["doz"]] if t2_HIP[kod]["doz"] else [])
    return C.ia_satirlar(Tk[keep], h=t2_H, esik=esik, haric=tab[kod]["haric"], P=P)


def t2_plasebo() -> Dict[str, Any]:
    t2_kapi()
    yol_test = os.path.join(t2_SCR, "test.json")
    if not os.path.exists(yol_test) or not json.load(open(yol_test, encoding="utf-8")).get("gecti"):
        raise T2Hata("önce `test` komutu geçmeli")
    P = C.ia_panel_yukle(); tab = _tablo_oku()
    R: Dict[str, Any] = {}
    gizli: Dict[str, Any] = {}
    satir_kayit: Dict[str, pd.DataFrame] = {}
    for kod, h in t2_HIP.items():
        t0 = time.time()
        s = _satirlar(kod, P, tab)
        satir_kayit[kod] = s
        haric = tab[kod]["haric"]
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=t2_ESIK, haric=haric, P=P)
        pl2 = C.ia_pl2(s, yon=h["yon"], esik=t2_ESIK, haric=haric, P=P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")},
                  "pl2": {"ort": pl2["ort"], "pl2_tekrar_ort_sd": pl2.get("pl2_tekrar_ort_sd"),
                          "pay_ayni_sirket": pl2.get("pay_ayni_sirket"),
                          "yanlilik_ayni_sirket": pl2.get("yanlilik_ayni_sirket"),
                          "olay_pl2_yok": pl2.get("olay_pl2_yok"), "uzaklik": pl2.get("uzaklik"),
                          "tekrar": pl2.get("tekrar")}}
        gizli[kod] = {k: pl2[k] for k in ("gercek_eksi_pl2", "alt", "ust", "p")}
        _log.info("%s plasebo %.1f sn: n %d PL1 pay %.3f yanlılık %.2f temiz %s; PL2 ort %.4f", kod,
                  time.time() - t0, len(s), pl1["pay"], pl1["yanlilik"], pl1["temiz"], pl2["ort"])
    pickle.dump(satir_kayit, open(os.path.join(t2_SCR, "satirlar.pkl"), "wb"))
    json.dump(C.ia_json_temiz(R), open(os.path.join(t2_SCR, "plasebo.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    json.dump(C.ia_json_temiz(gizli), open(os.path.join(t2_SCR, "pl2_gercek_gizli.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return R


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def t2_kos(zorla: bool = False) -> Dict[str, Any]:
    t2_kapi()
    isaret = os.path.join(t2_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T2Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "pl2_gercek_gizli.json", "satirlar.pkl"):
        if not os.path.exists(os.path.join(t2_SCR, f)):
            raise T2Hata(f"önce `plasebo` komutu ({f} yok)")
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = C.ia_panel_yukle(); tab = _tablo_oku()
    satir = pickle.load(open(os.path.join(t2_SCR, "satirlar.pkl"), "rb"))
    PLJ = json.load(open(os.path.join(t2_SCR, "plasebo.json"), encoding="utf-8"))
    GZ = json.load(open(os.path.join(t2_SCR, "pl2_gercek_gizli.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(t2_SCR, "olay_ozet.json"), encoding="utf-8"))
    sonuc: Dict[str, Any] = {"surum": "iz_ara_t2 1.0", "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "h": t2_H, "anlamli": t2_ANLAMLI, "esik_dv20": t2_ESIK, "hipotez": []}
    for kod, h in t2_HIP.items():
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(t2_SCR, f"olay_{kod}.csv"))
        ist = C.ia_karar_istatistigi(s, yon=h["yon"])
        pl1 = PLJ[kod]["pl1"]
        pl2 = dict(PLJ[kod]["pl2"]); pl2.update(GZ[kod])
        karar = C.ia_oneri_karar(ist, pl1, pl2, anlamli=t2_ANLAMLI, min_n=100)
        if not h["karar"]:
            karar = {"karar": "BİLGİ (karar yok)", "neden": ["iş tanımı: S7 bilgi satırı"] + [karar["karar"]]
                     + list(karar["neden"])}
        doz = C.ia_doz(s, h["doz"]) if h["doz"] else {"doz": None, "rho": None, "p": None, "n": 0,
                                                       "not": "UYGULANMAZ (iş tanımında doz yok)"}
        ol = tab[kod]["tekil"][["sembol", "t"]]
        haric = tab[kod]["haric"]
        ot = C.ia_olasilik(ol, esik=t2_ESIK, ufuk=250, haric=haric, P=P)
        sB = C.ia_satirlar(ol, h=t2_H, esik=C.IA_ESIK_B, haric=haric, P=P)
        iB = C.ia_karar_istatistigi(sB, yon=h["yon"]) if len(sB) else {"n": 0}
        alt_grup = {}
        if kod == "S5":
            for ad_, m in (("doz_1", s["s365"] == 1), ("doz_2_3", (s["s365"] >= 2) & (s["s365"] <= 3)),
                           ("doz_4p", s["s365"] >= 4)):
                if m.sum() >= 10:
                    ii = C.ia_karar_istatistigi(s[m], yon=h["yon"])
                    alt_grup[ad_] = {x: ii.get(x) for x in ("n", "fark_ort", "ci_alt", "ci_ust", "fark_medyan", "sira_ort")}
        kayit = {
            "kod": kod, "ad": h["ad"], "yon": h["yon"] if h["karar"] else "bilgi (istatistik yukari)",
            "esik_dv20": t2_ESIK, "n": ist["n"],
            "ilk_ayiklama_sonrasi": OZ["hipotez"][kod]["ilk_ayiklama_sonrasi"], "tekil_olay": OZ["hipotez"][kod]["tekil"],
            "sayim": PLJ[kod]["sayim"], "hucre_sayilari": ist.get("hucre_sayilari"),
            "fark_ort": ist.get("fark_ort"), "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"),
            "ci_ust": ist.get("ci_ust"), "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"),
            "sira_ort": ist.get("sira_ort"), "ilk10_pay": ist.get("ilk10_pay"),
            "ilk10_haric_ort": ist.get("ilk10_haric_ort"), "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"),
            "hucreler": ist.get("hucreler"), "ters_hucre": ist.get("ters_hucre"),
            "sicrama_olay": ist.get("sicrama_olay"), "sicrama_haric": ist.get("sicrama_haric"),
            "pl1": pl1, "pl2": {"ort": pl2["ort"], "gercek_eksi_pl2": pl2["gercek_eksi_pl2"], "alt": pl2["alt"],
                                "ust": pl2["ust"], "p": pl2["p"], "pay_ayni_sirket": pl2.get("pay_ayni_sirket"),
                                "yanlilik_ayni_sirket": pl2.get("yanlilik_ayni_sirket"),
                                "olay_pl2_yok": pl2.get("olay_pl2_yok")},
            "doz_rho": doz.get("rho"), "doz": doz, "mutlak": ist.get("mutlak"),
            "olasilik": ot, "alt_grup": alt_grup,
            "B_kolu": {x: iB.get(x) for x in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort")},
            "oneri_karar": karar["karar"], "oneri_neden": karar["neden"],
        }
        sonuc["hipotez"].append(kayit)
        _log.info("%s n %d fark %.4f [%.4f; %.4f] karar %s", kod, ist["n"], ist["fark_ort"], ist["ci_alt"],
                  ist["ci_ust"], karar["karar"])
    json.dump(C.ia_json_temiz(sonuc), open(t2_SONUC, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t2_dogrula() -> Dict[str, Any]:
    S = json.load(open(t2_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    tab = _tablo_oku()
    R: Dict[str, Any] = {}
    for h in S["hipotez"]:
        kod = h["kod"]
        d = pd.read_csv(os.path.join(t2_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        if len(d) == 0:
            R[kod] = {"not": "olay yok"}; continue
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in t2_HUCRE:
            m = hucre == ad
            yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean()) if m.sum() else None
            eski = (h["hucreler"] or {}).get(ad, {}).get("fark_ort")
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
        haric = tab[kod]["haric"]
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=t2_ESIK, haric=haric)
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
                if not np.isfinite(gi) or len(ac) == 0:
                    continue
                if (np.log(ac / ac.shift(1)).dropna() > np.log(3.0)).any():
                    continue
                rs.append(float(ac.iloc[-1]) / gi - 1.0)
            es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs),
                            "es_n_csv": int(x["es_n"]), "es_ort_ham": float(np.mean(rs)) if rs else None,
                            "es_ort_csv": float(x["es_ort"])})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["fark"].mean()),
                  "ortalama_json": h["fark_ort"]}
    json.dump(C.ia_json_temiz(R), open(os.path.join(t2_SCR, "dogrula.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t2(_once=_CK_ONCE_T2, _dosya="iz_ara_t2.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T2", {})
    atla = ("_CK_ONCE_T2", "_CK_KAYIT_T2", "_cakisma_kontrol_t2", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "glob", "gzip", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t2()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama T2: SEC bildirim olayları")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": t2_olay, "test": t2_test, "plasebo": t2_plasebo, "kos": t2_kos, "dogrula": t2_dogrula}[a.komut]
        R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str))
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T2Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
