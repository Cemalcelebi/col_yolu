# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 — T7 TEMEL İHMAL: V1 NET NAKİT > PİYASA DEĞERİ
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA2_IS_TANIMI_2026-12-08.md bölüm 3 'T7' + IZ_ARA2_EK1_T7_ON_KAYIT_2026-12-08.md).

Önek `t7_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py 1.1, değiştirilmeden; eşik IA_ESIK_KUCUK = 200 bin $) ve T0 verisiyle
(IA_SCR/veri2/: ek_companyfacts.parquet, sec_tum.parquet, sirket.parquet, bolunme.parquet, frames.parquet).
Uygulama ayrıntıları ölçümden önce IZ_ARA2_T7_KONTROL.md'de (U1 - U17) sabitlendi.

Tanım (değişmez):
  Bildirim = companyfacts İLK 10-Q / 10-K bildirimi (filed - end <= 120 gün; /A hariç); NAKİT = CashAndCashEquivalents
  AtCarryingValue, yoksa CashCashEquivalentsRestricted...; KVY = ShortTermInvestments, yoksa MarketableSecuritiesCurrent,
  yoksa AvailableForSaleSecuritiesDebtSecuritiesCurrent, yoksa 0; BORÇ = Liabilities, yoksa LiabilitiesAndStockholders
  Equity - (StockholdersEquityIncludingNCI, yoksa StockholdersEquity); NN = NAKİT + KVY - BORÇ; değerler aynı accn'den.
  PAY = aynı accn'nin dei EntityCommonStockSharesOutstanding'i, yoksa aynı CIK'in [end - 30 gün, karar günü] arasında
  filed en son dei olgusu. PD(d) = düzeltilmemiş kapanış x PAY (Close x d'den SONRAKİ bütün bölünme oranları).
  OLAY: SIC 6000 - 6799 hariç; NAKİT >= 5 M$ ve NN > 0 bildiriminin karar gününden sonraki bildirimin karar gününe
  (en çok 130 işlem günü) kadarki günlerden NN / PD >= 1,0 olan İLK gün t; evren DV20 >= 200 bin $ ve >= 120 geçerli
  bar; şirket başına 250 geçerli barda bir olay. h = 250 (birincil, anlamlı etki 10 puan), 60 (bilgi).
  KARAR TAVANI: en fazla EMARE (ADAY yazılmaz).

SIRA (değişmez): kontrol kapısı -> olay -> test -> (kalibrasyon) -> plasebo -> kos (bir kez) -> dogrula.
Komutlar:  python -I iz_ara2_t7.py olay | test | kalibrasyon | plasebo | kos | dogrula
"""
from __future__ import annotations

_CK_ONCE_T7 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import gzip
import time
import heapq
import pickle
import hashlib
import itertools
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

t7_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t7_REPO = os.path.abspath(os.path.join(t7_DIZIN, "..", ".."))
if t7_DIZIN not in sys.path:
    sys.path.insert(0, t7_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

t7_SURUM = "iz_ara2_t7 1.0 (2026-12-08)"
t7_SCR = os.path.join(C.IA_SCR, "t7")
t7_VERI = os.path.join(C.IA_SCR, "veri2")
t7_KONTROL = os.path.join(t7_DIZIN, "IZ_ARA2_T7_KONTROL.md")
t7_SONUC = os.path.join(t7_DIZIN, "iz_ara2_t7_sonuc.json")
t7_KAL_T5 = os.path.join(t7_DIZIN, "iz_ara2_kalibrasyon250.json")
t7_KAL_T7 = os.path.join(t7_DIZIN, "iz_ara2_t7_kalibrasyon250.json")

t7_H = 250
t7_H_BILGI = 60
t7_ESIK = C.IA_ESIK_KUCUK          # 200 bin $
t7_TEKIL = 250                     # şirket başına 250 geçerli barda bir olay
t7_PENCERE = 130                   # bildirim penceresi en çok 130 işlem günü
t7_NAKIT_MIN = 5_000_000.0
t7_ORAN_MIN = 1.0
t7_GECIKME = 120                   # filed - end <= 120 takvim günü
t7_PAY_GERI = 30                   # PAY yedeği: end - 30 gün
t7_ANLAMLI = 0.10                  # 250 günde 10 puan
t7_HARIC_GERI = 249                # "son 250 gün" = t-249 .. t
t7_SIC_ALT, t7_SIC_UST = 6000, 6799
t7_PL2_UZAK = 250
t7_TEKRAR = 200
# veri hatası düzeltmeleri (U18 - U20; getiri okunmadan, olay tablosu denetiminde bulunan hatalar için)
t7_BOL_IYILESME = float(np.log(3.0))  # U18: kesik sonrası bölünme fiyata işlenmemiş sayılması için en az iyileşme
t7_BOL_ONEMLI = (0.5, 2.0)           # U18: yalnız çarpımı bu aralığın dışında olan kesik sonrası bölünmeler
t7_PAY_ONCEKI = 3                    # U19: karşılaştırılan önceki bildirim sayısı (ortanca)
t7_PAY_YUKARI = 10.0                 # U19: önceki ortancanın 10 katından büyük PAY karşılaştırma satırı olmaz
t7_PAY_DUSUS = 0.10                  # U19: PAY bir önceki bildirimin (bölünmeye göre düzeltilmiş) %10'undan azsa kuşkulu
t7_PF_KUSKU = 3.0                    # U20 (bilgi kolu B5): son 10-K public float / PD > 3 ise PD kuşkulu

t7_NAKIT_K = ["CashAndCashEquivalentsAtCarryingValue",
              "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"]
t7_KVY_K = ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"]
t7_BORC_K = "Liabilities"
t7_LSE_K = "LiabilitiesAndStockholdersEquity"
t7_SE_K = ["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity"]
t7_DEI_K = "EntityCommonStockSharesOutstanding"
t7_BILANCO_K = t7_NAKIT_K + t7_KVY_K + [t7_BORC_K, t7_LSE_K] + t7_SE_K
t7_FORMLAR = ("10-Q", "10-K")

_log = logging.getLogger("iz_ara2_t7")
if not _log.handlers:
    _h7 = logging.StreamHandler(sys.stderr)
    _h7.setFormatter(logging.Formatter("%(asctime)s t7 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h7)
    _log.setLevel(logging.INFO)


class T7Hata(RuntimeError):
    """T7 ölçüm hatası."""


def _dosya_log() -> None:
    os.makedirs(t7_SCR, exist_ok=True)
    yol = os.path.join(t7_SCR, "t7.log")
    if not any(isinstance(h, logging.FileHandler) and getattr(h, "baseFilename", "") == yol for h in _log.handlers):
        fh = logging.FileHandler(yol, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        _log.addHandler(fh)


# ------------------------------------------------------------------ KAPI / VERİ
def t7_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t7_REPO not in sys.path:
        sys.path.insert(0, t7_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t7_KONTROL)


def t7_veri_oku() -> Dict[str, Any]:
    """T0 verisi: companyfacts (10 kavram), sec_tum accession haritası, sirket, bolunme."""
    yol = {k: os.path.join(t7_VERI, f) for k, f in (("cf", "ek_companyfacts.parquet"), ("sec", "sec_tum.parquet"),
                                                   ("sirket", "sirket.parquet"), ("bolunme", "bolunme.parquet"))}
    for k, y in yol.items():
        if not os.path.exists(y):
            raise T7Hata(f"veri yok: {y}")
    cf = pd.read_parquet(yol["cf"])
    for c in ("accn", "form", "kavram"):
        cf[c] = cf[c].astype(str)
    cf["end"] = pd.to_datetime(cf["end"]).astype("datetime64[ns]")
    cf["filed"] = pd.to_datetime(cf["filed"]).astype("datetime64[ns]")
    st = pd.read_parquet(yol["sec"], columns=["accession", "cik", "kabul_utc", "karar_gunu"])
    st["accession"] = st["accession"].astype(str)
    st = st.drop_duplicates("accession")
    acc = pd.DataFrame({"accn": st["accession"].to_numpy(),
                        "kabul_ns": st["kabul_utc"].dt.tz_convert("UTC").dt.tz_localize(None)
                        .astype("datetime64[ns]").to_numpy().astype("int64"),
                        "kg_sec": pd.to_datetime(st["karar_gunu"]).astype("datetime64[ns]").to_numpy()})
    sk = pd.read_parquet(yol["sirket"])
    bl = pd.read_parquet(yol["bolunme"])
    bl["tarih"] = pd.to_datetime(bl["tarih"]).astype("datetime64[ns]")
    return {"cf": cf, "acc": acc, "sirket": sk, "bolunme": bl}


# ------------------------------------------------------------------ KARAR GÜNÜ / İLK BİLDİRİM
def t7_karar_filed(filed: np.ndarray, takvim: np.ndarray) -> np.ndarray:
    """accn sec_tum'da yoksa: filed'den SONRAKİ ilk işlem günü; filed takvim başından önce ya da sonraki gün takvim
    dışıysa NaT (U5)."""
    f = np.asarray(filed, dtype="datetime64[ns]")
    k = np.searchsorted(takvim, f, side="right")
    out = np.full(len(f), np.datetime64("NaT"), dtype="datetime64[ns]")
    ok = (k < len(takvim)) & (f >= takvim[0]) & ~np.isnat(f)
    out[ok] = takvim[k[ok]]
    return out


def t7_accn_bilgi(cf: pd.DataFrame, acc: pd.DataFrame, takvim: np.ndarray) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Her accn: kabul anahtarı (sec_tum kabul_utc ns; yoksa filed 00:00) ve karar günü (sec_tum; yoksa filed sonrası
    ilk işlem günü). cf'teki accn'lerin tekil tablosu."""
    a = cf[["accn", "filed"]].sort_values(["accn", "filed"]).drop_duplicates("accn")
    a = a.merge(acc.assign(kabul_ns=acc["kabul_ns"].astype("Int64")), on="accn", how="left")   # Int64: ns kesinliği
    yok = a["kabul_ns"].isna()
    a["sec_var"] = ~yok
    a["kkey"] = np.where(yok, a["filed"].to_numpy("datetime64[ns]").astype("int64"),
                         a["kabul_ns"].fillna(0).astype("int64"))
    kgf = t7_karar_filed(a["filed"].to_numpy("datetime64[ns]"), takvim)
    a["kg"] = np.where(yok, kgf, a["kg_sec"].to_numpy("datetime64[ns]"))
    a["kg"] = pd.to_datetime(a["kg"]).astype("datetime64[ns]")
    say = {"accn": int(len(a)), "accn_sec_yok": int(yok.sum()),
           "accn_sec_yok_2013_sonrasi": int((yok & (a["filed"] >= pd.Timestamp("2013-01-01"))).sum())}
    return a[["accn", "kkey", "kg", "sec_var"]], say


def t7_ilk_bildirim(cf: pd.DataFrame, ab: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """U2: 10-Q / 10-K (/A hariç), filed - end <= 120 gün; her (cik, kavram, end) için en küçük kabul anahtarlı
    (eşitlikte en küçük accn) bildirim. dei kavramı hariç (PAY ayrı)."""
    q = cf[cf["form"].isin(t7_FORMLAR) & cf["kavram"].isin(t7_BILANCO_K)]
    gun = (q["filed"] - q["end"]).dt.days
    say = {"bilanco_10qk_satir": int(len(q)), "gecikme_120_ustu": int((gun > t7_GECIKME).sum()),
           "end_filed_sonrasi_satir": int((gun < 0).sum())}
    q = q[gun <= t7_GECIKME]
    q = q.merge(ab[["accn", "kkey"]], on="accn", how="left")
    if q["kkey"].isna().any():
        raise T7Hata("accn bilgisi eksik (t7_accn_bilgi cf ile kurulmalı)")
    q = q.sort_values(["cik", "kavram", "end", "kkey", "accn"], kind="stable")
    F = q.drop_duplicates(["cik", "kavram", "end"], keep="first").reset_index(drop=True)
    say["ilk_bildirim_satir"] = int(len(F))
    return F[["cik", "kavram", "end", "val", "accn", "form", "filed", "kkey"]], say


# ------------------------------------------------------------------ BİLDİRİM TABLOSU
def _bilinen(c: pd.DataFrame, k: str) -> np.ndarray:
    """Aday (accn A, kkey_A) için kavram k A'nın kabulünde biliniyor mu (ilk bildirim anahtarı <= A'nınki; eşitlikte
    accn <= A)."""
    a = c[f"{k}__accn"]
    var = a.notna().to_numpy()
    kk = c[f"{k}__kkey"].astype("Int64").fillna(np.iinfo(np.int64).max).astype("int64").to_numpy()
    kA = c["kkey"].to_numpy(np.int64)
    aa = a.fillna("").astype(str).to_numpy().astype(str)
    AA = c["accn"].astype(str).to_numpy().astype(str)
    return var & ((kk < kA) | ((kk == kA) & (aa <= AA)))


def t7_bildirim_kur(F: pd.DataFrame, cf: pd.DataFrame, ab: pd.DataFrame, takvim: np.ndarray
                    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """U3 - U5: bildirim adayları (cik, accn, end) -> NAKİT, KVY, BORÇ, NN, PAY, karar günü. Geleceğe bakmaz: bir kavram
    ancak A'nın kabulünde biliniyorsa seçilir; seçilenin ilk bildirimi A değilse 'karışık accn' (atılır)."""
    say: Dict[str, Any] = {}
    cand = F[["cik", "end", "accn", "form", "filed", "kkey"]].drop_duplicates(["cik", "end", "accn"])
    say["aday"] = int(len(cand))
    for k in t7_BILANCO_K:
        Tk = F[F["kavram"] == k][["cik", "end", "accn", "kkey", "val"]].rename(
            columns={"accn": f"{k}__accn", "kkey": f"{k}__kkey", "val": f"{k}__val"})
        Tk[f"{k}__kkey"] = Tk[f"{k}__kkey"].astype("Int64")
        cand = cand.merge(Tk, on=["cik", "end"], how="left")
    c = cand.reset_index(drop=True)
    n = len(c)
    bil = {k: _bilinen(c, k) for k in t7_BILANCO_K}

    def sec(liste):
        val = np.full(n, np.nan); acc = np.full(n, None, dtype=object); kav = np.full(n, None, dtype=object)
        kalan = np.ones(n, bool)
        for k in liste:
            m = kalan & bil[k]
            val[m] = c.loc[m, f"{k}__val"].to_numpy(float); acc[m] = c.loc[m, f"{k}__accn"].to_numpy()
            kav[m] = k; kalan &= ~m
        return val, acc, kav

    nk_v, nk_a, nk_k = sec(t7_NAKIT_K)
    kv_v, kv_a, kv_k = sec(t7_KVY_K)
    se_v, se_a, se_k = sec(t7_SE_K)
    li = bil[t7_BORC_K]; ls = bil[t7_LSE_K]
    borc = np.where(li, c[f"{t7_BORC_K}__val"].to_numpy(float), np.nan)
    borc_yol = np.where(li, "Liabilities", None).astype(object)
    m_ls = ~li & ls & ~pd.isna(se_v)
    borc[m_ls] = c.loc[m_ls, f"{t7_LSE_K}__val"].to_numpy(float) - se_v[m_ls]
    borc_yol[m_ls] = np.where(se_k[m_ls] == t7_SE_K[0], "LSE-SEINCI", "LSE-SE")
    A = c["accn"].to_numpy()
    kar_nakit = ~pd.isna(nk_v) & (nk_a != A)
    kar_kvy = ~pd.isna(kv_v) & (kv_a != A)
    kar_borc = (li & (c[f"{t7_BORC_K}__accn"].to_numpy() != A)) | \
        (m_ls & ((c[f"{t7_LSE_K}__accn"].to_numpy() != A) | (se_a != A)))
    nakit_yok = pd.isna(nk_v)
    borc_yok = pd.isna(borc)
    karisik = kar_nakit | kar_kvy | kar_borc
    gecerli = ~nakit_yok & ~borc_yok & ~karisik
    say.update({"nakit_yok": int(nakit_yok.sum()), "borc_yok": int((~nakit_yok & borc_yok).sum()),
                "karisik_accn": int((~nakit_yok & ~borc_yok & karisik).sum()),
                "karisik_nakit": int((~nakit_yok & ~borc_yok & kar_nakit).sum()),
                "karisik_kvy": int((~nakit_yok & ~borc_yok & kar_kvy).sum()),
                "karisik_borc": int((~nakit_yok & ~borc_yok & kar_borc).sum()),
                "gecerli_aday": int(gecerli.sum())})
    B = pd.DataFrame({"cik": c["cik"].to_numpy(), "accn": A, "end": c["end"].to_numpy(), "form": c["form"].to_numpy(),
                      "filed": c["filed"].to_numpy(), "kkey": c["kkey"].to_numpy(),
                      "nakit": nk_v, "nakit_k": nk_k, "kvy": np.where(pd.isna(kv_v), 0.0, kv_v), "kvy_k": kv_k,
                      "borc": borc, "borc_yol": borc_yol})[gecerli]
    B["nn"] = B["nakit"] + B["kvy"] - B["borc"]
    # aynı accn birden çok geçerli end -> en geç end
    B = B.sort_values(["cik", "accn", "end"])
    say["ayni_accn_cok_end"] = int(B.duplicated(["cik", "accn"], keep="last").sum())
    B = B.drop_duplicates(["cik", "accn"], keep="last")
    # karar günü (U5)
    B = B.merge(ab[["accn", "kg", "sec_var"]], on="accn", how="left")
    say["kg_filed_yedek"] = int((~B["sec_var"].astype(bool)).sum())
    say["kg_nat"] = int(B["kg"].isna().sum())
    # PAY (U4)
    B, sp = t7_pay(B, cf, ab)
    say.update(sp)
    B = B.sort_values(["cik", "kg", "end", "kkey"], na_position="last").reset_index(drop=True)
    say["bildirim"] = int(len(B))
    return B, say


def t7_pay(B: pd.DataFrame, cf: pd.DataFrame, ab: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """U4: aynı accn'nin dei olgusu (birden çoksa en geç end); yoksa aynı CIK'in filed'i [end - 30, kg] aralığında ve
    kendi karar günü <= kg olan en son dei olgusu; yoksa / <= 0 ise atılır."""
    D = cf[cf["kavram"] == t7_DEI_K][["cik", "accn", "end", "val", "filed"]].copy()
    D = D.merge(ab[["accn", "kkey", "kg"]], on="accn", how="left")
    say = {"dei_ayni_accn_cok": int(D.duplicated(["cik", "accn"], keep=False).sum())}
    Da = D.sort_values(["cik", "accn", "end"]).drop_duplicates(["cik", "accn"], keep="last")
    B = B.merge(Da[["cik", "accn", "val", "end"]].rename(columns={"val": "pay", "end": "pay_end"}),
                on=["cik", "accn"], how="left")
    B["pay_kaynak"] = np.where(B["pay"].notna(), "ayni_accn", None)
    B["pay_accn"] = np.where(B["pay"].notna(), B["accn"], None)
    eks = np.nonzero(B["pay"].isna().to_numpy() & B["kg"].notna().to_numpy())[0]
    say["pay_ayni_accn"] = int(B["pay"].notna().sum())
    yedek, kg_engel = 0, 0
    if len(eks):
        Dg = {k: g.sort_values(["filed", "kkey", "end"]) for k, g in D.groupby("cik")}
        for r in eks:
            row = B.iloc[r]
            g = Dg.get(row["cik"])
            if g is None:
                continue
            m = (g["filed"] >= row["end"] - pd.Timedelta(days=t7_PAY_GERI)) & (g["filed"] <= row["kg"])
            m2 = m & g["kg"].notna() & (g["kg"] <= row["kg"])
            if m.sum() > m2.sum() and m2.sum() == 0:
                kg_engel += 1
            if m2.any():
                x = g[m2].iloc[-1]
                B.iat[r, B.columns.get_loc("pay")] = float(x["val"])
                B.iat[r, B.columns.get_loc("pay_end")] = x["end"]
                B.iat[r, B.columns.get_loc("pay_kaynak")] = "yedek"
                B.iat[r, B.columns.get_loc("pay_accn")] = x["accn"]
                yedek += 1
    say["pay_yedek"] = yedek
    say["pay_yedek_kg_engeli"] = kg_engel
    yok = B["pay"].isna() | ~(B["pay"] > 0)
    say["pay_yok_ya_da_sifir"] = int(yok.sum())
    say["pay_yok_kg_nat"] = int((B["pay"].isna() & B["kg"].isna()).sum())
    B = B[~yok].copy()
    B["pay_end"] = pd.to_datetime(B["pay_end"]).astype("datetime64[ns]")
    return B, say


# ------------------------------------------------------------------ DÜZELTİLMEMİŞ KAPANIŞ
def t7_carpan(tarih: pd.DatetimeIndex, bolunme: pd.DataFrame, sem: List[str]) -> np.ndarray:
    """T x N: d'den SONRAKİ bütün bölünme oranlarının çarpımı (kesik sonrası bölünmeler dahil; U6)."""
    takv = tarih.to_numpy("datetime64[ns]")
    jm = {s: k for k, s in enumerate(sem)}
    Fm = np.ones((len(takv), len(sem)))
    for r in bolunme.itertuples(index=False):
        j = jm.get(r.sembol)
        if j is None or not (r.oran > 0):
            continue
        k = int(np.searchsorted(takv, np.datetime64(r.tarih, "ns"), side="left"))   # satır < k: tarih < bölünme günü
        Fm[:k, j] *= float(r.oran)
    return Fm


def t7_kapanis(P: Dict[str, Any], bolunme: pd.DataFrame, yenile: bool = False) -> np.ndarray:
    """Düzeltilmemiş kapanış matrisi Cu = Close x çarpan (önbellek IA_SCR/t7/kapanis.npz)."""
    os.makedirs(t7_SCR, exist_ok=True)
    bh = _bolunme_ozet(bolunme)
    yol = os.path.join(t7_SCR, f"kapanis_{bh[:10]}.npz")
    st = os.stat(C.IA_FIYAT)
    imza = f"{st.st_size}_{int(st.st_mtime)}_{bh}_{len(P['tarih'])}_{len(P['sem'])}"
    if not yenile and os.path.exists(yol):
        z = np.load(yol, allow_pickle=False)
        if str(z["imza"]) == imza:
            return z["Cu"]
    _log.info("düzeltilmemiş kapanış kuruluyor (fiyat dosyası okunuyor)")
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    tarih = P["tarih"]; sem = P["sem"]
    Cl = np.full((len(tarih), len(sem)), np.nan)
    for j, s in enumerate(sem):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")].reindex(tarih)
        Cl[:, j] = df["Close"].to_numpy(float)
    del veri
    Cu = Cl * t7_carpan(tarih, bolunme, sem)
    np.savez(yol, Cu=Cu, imza=np.array(imza))
    return Cu


def _bolunme_ozet(bl: pd.DataFrame) -> str:
    x = bl[["sembol", "tarih", "oran"]].sort_values(["sembol", "tarih"]).reset_index(drop=True)
    return hashlib.sha1(pd.util.hash_pandas_object(x, index=False).to_numpy().tobytes()).hexdigest()


def t7_bolunme_cik(sirket: pd.DataFrame, bl: pd.DataFrame) -> Dict[int, Tuple[np.ndarray, np.ndarray]]:
    """CIK -> (bölünme günleri, oranlar); panel sembolü sirket.parquet'ten."""
    s2c = {s: int(c) for c, s in zip(sirket["cik"], sirket["sembol"])}
    out: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
    for s, g in bl.groupby("sembol"):
        c = s2c.get(s)
        if c is not None:
            g = g.sort_values("tarih")
            out[c] = (g["tarih"].to_numpy("datetime64[ns]"), g["oran"].to_numpy(float))
    return out


def _pay_gune(pay: float, pay_end: Any, d: Any, x: Optional[Tuple[np.ndarray, np.ndarray]]) -> float:
    """PAY'ı (pay_end günündeki adet) d günündeki adede çevirir: aradaki bölünmeler (ham bölünme tablosu; şirket
    eylemi olarak) geri alınır. Public float günü (d) ile 10-K kapağının PAY günü arasında bölünme varsa PD = Cu(d) x PAY
    yanlış birimde olurdu (PF / PD sağlamalarında; olay tanımında kullanılmaz)."""
    if x is None or pd.isna(pay_end):
        return float(pay)
    a = np.datetime64(pd.Timestamp(d), "ns"); b = np.datetime64(pd.Timestamp(pay_end), "ns")
    if b > a:
        m = (x[0] > a) & (x[0] <= b)
        return float(pay) / float(np.prod(x[1][m])) if m.any() else float(pay)
    m = (x[0] > b) & (x[0] <= a)
    return float(pay) * float(np.prod(x[1][m])) if m.any() else float(pay)


def t7_pay_sicrama(B: pd.DataFrame, bc: Dict[int, Tuple[np.ndarray, np.ndarray]]) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """U19 (veri hatası: dei yazım / birim hatası, ör. 15 pay): aynı CIK'in kabul sırasına göre önceki (en çok 3)
    bildiriminin PAY'ına göre, iki PAY tarihi arasındaki bölünmelerle düzeltilmiş oranların ortancası
    q = ortanca((PAY_i / PAY_k) / bölünme çarpanı); karşılaştırma satırlarına, kendi öncekilerinin ortancasının 10
    katından büyük (yukarı sıçrayan) satırlar girmez (yukarı yönlü yazım hatası, ör. 1e16 pay ya da art arda bin kat;
    sonraki doğru satır kuşkulu sayılmasın). q < 0,10 ise PAY kuşkulu ('pay_kuskulu'; birincil olay kurulumunda PAY yok sayılır). Yalnız geçmiş bilgi (önceki
    bildirim + aradaki bölünme) kullanılır; sonraki bildirime bakılmaz. Satırlar silinmez, sütun eklenir."""
    B = B.sort_values(["cik", "kkey", "accn"], kind="stable").reset_index(drop=True)
    cik = B["cik"].to_numpy(np.int64); pay = B["pay"].to_numpy(float)
    pe = B["pay_end"].to_numpy("datetime64[ns]")
    q = np.full(len(B), np.nan)
    kars: List[int] = []                       # karşılaştırma satırları (yukarı sıçrayanlar hariç)
    for i in range(len(B)):
        if i == 0 or cik[i] != cik[i - 1]:
            kars = []
        qs = []
        for k in kars[-t7_PAY_ONCEKI:]:
            if not (pay[k] > 0):
                continue
            f = 1.0
            x = bc.get(int(cik[i]))
            if x is not None and not (np.isnat(pe[i]) or np.isnat(pe[k])):
                lo, hi = (pe[k], pe[i]) if pe[i] >= pe[k] else (pe[i], pe[k])
                m = (x[0] > lo) & (x[0] <= hi)
                if m.any():
                    f = float(np.prod(x[1][m]))
                    if pe[i] < pe[k]:
                        f = 1.0 / f
            qs.append((pay[i] / pay[k]) / f)
        if qs:
            q[i] = float(np.median(qs))
        if not (q[i] > t7_PAY_YUKARI):         # NaN (ilk satır) dahil
            kars.append(i)
    B["pay_oran_onceki"] = q
    B["pay_kuskulu"] = np.nan_to_num(q, nan=1.0) < t7_PAY_DUSUS
    B = B.sort_values(["cik", "kg", "end", "kkey"], na_position="last").reset_index(drop=True)
    return B, {"pay_kuskulu": int(B["pay_kuskulu"].sum()),
               "pay_kuskulu_kg_var": int((B["pay_kuskulu"] & B["kg"].notna()).sum())}


def _bol_karar(rr: np.ndarray, o: np.ndarray) -> Tuple[Tuple[int, ...], float, float, bool]:
    """U18 karar çekirdeği: rr = PF / PD (varsayılan: bütün bölünmeler fiyata işlenmiş), o = kesik sonrası oranlar.
    'S kümesi fiyata işlenmemiş' varsayımında PD, S oranlarının çarpımına bölünür -> r_S = rr x prod(o[S])."""
    sc0 = float(np.median(np.abs(np.log(rr))))
    en: Tuple[Tuple[int, ...], float] = ((), sc0)
    for k in range(1, len(o) + 1):
        for S in itertools.combinations(range(len(o)), k):
            sc = float(np.median(np.abs(np.log(rr * np.prod(o[list(S)])))))
            if sc < en[1]:
                en = (S, sc)
    degis = bool(en[0] and en[1] < sc0 - t7_BOL_IYILESME and en[1] < t7_BOL_IYILESME)
    return en[0], sc0, en[1], degis


def t7_bolunme_duzelt(P: Dict[str, Any], B: pd.DataFrame, Cu0: np.ndarray, V: Dict[str, Any]
                      ) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """U18 (veri hatası: VERI_RAPOR HATA 1'in 'Yahoo Close kesik sonrası bütün bölünmelerle düzeltilmiş' varsayımı her
    sembolde tutmuyor): kesik (2026-08-31) sonrası bölünmesi olan ve çarpımı önemli (< 0,5 ya da > 2) her sembolde,
    kesik öncesi bütün 10-K'larının dei EntityPublicFloat'ı ile aynı 10-K'nın PAY'ı ve public float günündeki
    düzeltilmemiş kapanıştan PD karşılaştırılır (r = PF / PD). Varsayılan (HATA 1: hepsi fiyata işlenmiş) yerine,
    'şu kesik sonrası bölünmeler fiyata İŞLENMEMİŞ' varsayımı ancak ortanca |ln r| en az ln 3 iyileşir ve ln 3'ün altına
    inerse seçilir; o satırlar bölünme tablosundan çıkarılır. Getiri kullanılmaz; PF yoksa varsayılan kalır."""
    bl = V["bolunme"]; sk = V["sirket"]
    bc_ = t7_bolunme_cik(sk, bl)
    kes = pd.Timestamp(C.IA_KESIK)
    s2c = {s: int(c) for c, s in zip(sk["cik"], sk["sembol"])}
    takv = P["tarih"]
    rap: List[Dict[str, Any]] = []
    dus: List[Any] = []
    for s, g in bl[bl["tarih"] > kes].groupby("sembol"):
        o = g["oran"].to_numpy(float)
        top = float(np.prod(o))
        sat: Dict[str, Any] = {"sembol": s, "kesik_sonrasi": [[str(pd.Timestamp(d).date()), float(x)]
                                                             for d, x in zip(g["tarih"], o)], "carpim": top}
        cik = s2c.get(s); j = P["j"].get(s)
        if t7_BOL_ONEMLI[0] <= top <= t7_BOL_ONEMLI[1] or cik is None or j is None:
            sat["karar"] = "varsayilan (onemsiz ya da panel disi)"; rap.append(sat); continue
        try:
            js = _ham_json(cik)
        except Exception as e:
            sat["karar"] = f"varsayilan (companyfacts yok: {e})"; rap.append(sat); continue
        pf = {x["accn"]: x for x in _ham_olgu(js, "dei", "EntityPublicFloat", "USD") if x.get("form") == "10-K"}
        rr = []
        for b in B[(B["cik"] == cik) & (B["form"] == "10-K")].itertuples(index=False):
            x = pf.get(b.accn)
            if not x or not (float(x["val"]) > 0):
                continue
            d = pd.Timestamp(x["end"])
            ii = int(np.searchsorted(takv, d, side="right") - 1)
            if ii < 0 or d < takv[0] or d > kes or not (np.isfinite(Cu0[ii, j]) and Cu0[ii, j] > 0):
                continue
            rr.append(float(x["val"]) / (float(Cu0[ii, j]) * _pay_gune(b.pay, b.pay_end, d, bc_.get(cik))))
        sat["n_pf"] = len(rr)
        if not rr:
            sat["karar"] = "varsayilan (public float yok)"; rap.append(sat); continue
        rr_ = np.array(rr)
        S_, sc0, sc_en, degis = _bol_karar(rr_, o)
        en = (S_, sc_en)
        sat.update({"r_ortanca_varsayilan": float(np.median(rr_)), "skor_varsayilan": sc0,
                    "en_iyi_islenmemis": [int(i) for i in en[0]], "skor_en_iyi": en[1]})
        if degis:
            sat["karar"] = "islenmemis: tablodan cikarildi"
            sat["r_ortanca_duzeltilmis"] = float(np.median(rr_ * np.prod(o[list(en[0])])))
            dus.extend(list(g.index[list(en[0])]))
        else:
            sat["karar"] = "varsayilan"
        rap.append(sat)
    return bl.drop(index=dus).reset_index(drop=True), rap


# ------------------------------------------------------------------ OLAY KURUCU (getiri okumaz)
def t7_olay_kur(B: pd.DataFrame, sic: Dict[int, Any], cik_j: Dict[int, int], sem: List[str], Cu: np.ndarray,
                gec: np.ndarray, ev: np.ndarray, ngec: np.ndarray, tarih: pd.DatetimeIndex
                ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, int]]:
    """U7: bildirim pencereleri -> ham aday (pencerenin ilk uygun günü, tekilleştirmesiz) ve olay (250 geçerli bar
    tekilleştirmeli). Yalnız t ve öncesi: bildirim değerleri (karar günü <= d), Cu / gec / ev / ngec satır d."""
    takv = tarih.to_numpy("datetime64[ns]")
    T = len(takv)
    say = {"bildirim": int(len(B)), "kg_nat": 0, "kg_takvimde_degil": 0, "panel_disi_cik": 0, "sic_haric_bildirim": 0,
           "esik_alti_bildirim": 0, "kaynak_bildirim": 0, "pencere_bos": 0, "aday": 0, "tekil_atilan": 0, "olay": 0}
    olay, aday = [], []
    B = B[B["kg"].notna()].copy()
    say["kg_nat"] = say["bildirim"] - int(len(B))
    i_kg = np.searchsorted(takv, B["kg"].to_numpy("datetime64[ns]"), side="left")
    tam = (i_kg < T)
    tam[tam] = takv[i_kg[tam]] == B["kg"].to_numpy("datetime64[ns]")[tam]
    say["kg_takvimde_degil"] = int((~tam).sum())
    B = B[tam].copy(); B["i_kg"] = i_kg[tam]
    B = B.sort_values(["cik", "i_kg", "end", "kkey"], kind="stable")
    for cik, g in B.groupby("cik", sort=True):
        j = cik_j.get(int(cik))
        if j is None:
            say["panel_disi_cik"] += 1
            continue
        s_ = sic.get(int(cik))
        try:
            sic_haric = s_ is not None and str(s_).strip() != "" and t7_SIC_ALT <= int(str(s_).strip()) <= t7_SIC_UST
        except ValueError:
            sic_haric = False
        ik = g["i_kg"].to_numpy(np.int64)
        son_ngec = None
        for k, row in enumerate(g.itertuples(index=False)):
            if sic_haric:
                say["sic_haric_bildirim"] += 1
                continue
            if not (row.nakit >= t7_NAKIT_MIN and row.nn > 0):
                say["esik_alti_bildirim"] += 1
                continue
            say["kaynak_bildirim"] += 1
            bas = int(ik[k])
            son = min(int(ik[k + 1]) if k + 1 < len(ik) else T, bas + t7_PENCERE, T)
            if son <= bas:
                say["pencere_bos"] += 1
                continue
            w = np.arange(bas, son)
            cu = Cu[w, j]
            with np.errstate(invalid="ignore", divide="ignore"):
                pdg = cu * float(row.pay)
                oran = float(row.nn) / pdg
                q = gec[w, j] & ev[w, j] & np.isfinite(cu) & (cu > 0) & (oran >= t7_ORAN_MIN)
            if not q.any():
                continue
            ilk = int(w[np.argmax(q)])
            say["aday"] += 1
            aday.append({"cik": int(cik), "sembol": sem[j], "t": tarih[ilk], "satir": ilk, "accn": row.accn})
            adaylar = w[q]
            if son_ngec is not None:
                adaylar = adaylar[ngec[adaylar, j] - son_ngec >= t7_TEKIL]
            if len(adaylar) == 0:
                say["tekil_atilan"] += 1
                continue
            t = int(adaylar[0])
            son_ngec = int(ngec[t, j])
            pd_t = float(Cu[t, j]) * float(row.pay)
            olay.append({"sembol": sem[j], "t": tarih[t], "cik": int(cik), "satir": t, "accn": row.accn,
                         "form": row.form, "end": row.end, "kg": row.kg, "gun_no": int(t - bas),
                         "nakit": float(row.nakit), "nakit_k": row.nakit_k, "kvy": float(row.kvy), "kvy_k": row.kvy_k,
                         "borc": float(row.borc), "borc_yol": row.borc_yol, "nn": float(row.nn), "pay": float(row.pay),
                         "pay_kaynak": row.pay_kaynak, "pay_end": row.pay_end, "kapanis_ham": float(Cu[t, j]),
                         "pd": pd_t, "oran": float(row.nn) / pd_t})
    say["olay"] = len(olay)
    sut = ["sembol", "t", "cik", "satir", "accn", "form", "end", "kg", "gun_no", "nakit", "nakit_k", "kvy", "kvy_k",
           "borc", "borc_yol", "nn", "pay", "pay_kaynak", "pay_end", "kapanis_ham", "pd", "oran"]
    O = pd.DataFrame(olay, columns=sut)
    A_ = pd.DataFrame(aday, columns=["cik", "sembol", "t", "satir", "accn"])
    if len(O):
        O["t"] = pd.to_datetime(O["t"]).astype("datetime64[ns]")
        O["satir"] = O["satir"].astype(np.int64)
    return O.sort_values(["sembol", "t"]).reset_index(drop=True), A_, say


# ------------------------------------------------------------------ ORTAK KURULUM
_T7_BELLEK: Dict[str, Any] = {}


def t7_hazirla(yenile: bool = False) -> Dict[str, Any]:
    """Panel, kova (200 bin $), düzeltilmemiş kapanış, T0 verisi, ilk bildirim ve bildirim tabloları."""
    if "Z" in _T7_BELLEK and not yenile:
        return _T7_BELLEK["Z"]
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, t7_ESIK)
    V = t7_veri_oku()
    Cu0 = t7_kapanis(P, V["bolunme"])
    takv = P["tarih"].to_numpy("datetime64[ns]")
    ab, s_ab = t7_accn_bilgi(V["cf"], V["acc"], takv)
    F, s_f = t7_ilk_bildirim(V["cf"], ab)
    B_tum, s_b = t7_bildirim_kur(F, V["cf"], ab, takv)
    bc = t7_bolunme_cik(V["sirket"], V["bolunme"])
    B_tum, s_ps = t7_pay_sicrama(B_tum, bc)                       # U19
    s_b.update(s_ps)
    B = B_tum[~B_tum["pay_kuskulu"]].reset_index(drop=True)
    s_b["bildirim_birincil"] = int(len(B))
    bl_duz, bol_rap = t7_bolunme_duzelt(P, B, Cu0, V)              # U18
    V["bolunme_ham"] = V["bolunme"]
    if len(bl_duz) != len(V["bolunme"]):
        V["bolunme"] = bl_duz
        Cu = t7_kapanis(P, bl_duz)
    else:
        Cu = Cu0
    sk = V["sirket"]
    cik_j = {int(c): P["j"][s] for c, s in zip(sk["cik"], sk["sembol"]) if s in P["j"]}
    sic = {int(c): s for c, s in zip(sk["cik"], sk["sic"])}
    Z = {"P": P, "K": K, "V": V, "Cu": Cu, "Cu0": Cu0, "ab": ab, "F": F, "B": B, "B_tum": B_tum, "bc": bc,
         "bolunme_duzeltme": bol_rap, "cik_j": cik_j, "sic": sic,
         "say": {"accn": s_ab, "ilk": s_f, "bildirim": s_b}}
    _T7_BELLEK["Z"] = Z
    return Z


def _hucre_ad(t: pd.Series) -> np.ndarray:
    y = pd.to_datetime(t).dt.year.to_numpy()
    return np.select([y <= 2017, y <= 2022], ["2013-17", "2018-22"], "2023-26")


def _durum_yol() -> str:
    return os.path.join(t7_SCR, "olay_tablolari.pkl")


def _tablo_oku() -> Dict[str, Any]:
    if not os.path.exists(_durum_yol()):
        raise T7Hata("önce `olay` komutu")
    return pickle.load(open(_durum_yol(), "rb"))


def _json_yaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    tmp = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(tmp, yol)


# ------------------------------------------------------------------ SAĞLAMALAR (K10, PD, frames, panel dışı)
def _ham_json(cik: int) -> Dict[str, Any]:
    yol = os.path.join(t7_VERI, "companyfacts", f"CIK{int(cik):010d}.json.gz")
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        return json.load(f)


def _ham_olgu(js: Dict[str, Any], tax: str, kav: str, birim: str) -> List[Dict[str, Any]]:
    return ((((js.get("facts") or {}).get(tax) or {}).get(kav) or {}).get("units") or {}).get(birim) or []


def _ham_kapanis(veri: Dict[str, pd.DataFrame], bl: pd.DataFrame, s: str, d: pd.Timestamp) -> Tuple[float, float]:
    """Elle: ham fiyat dosyasından d kapanışı ve d'den sonraki bölünme oranlarının çarpımı (bağımsız yazım)."""
    df = veri[s]
    c = float(df.loc[df.index == d, "Close"].iloc[-1])
    car = 1.0
    for r in bl[bl["sembol"] == s].itertuples(index=False):
        if r.tarih > d:
            car *= float(r.oran)
    return c, car


def t7_k10(O: pd.DataFrame, Z: Dict[str, Any], veri: Dict[str, pd.DataFrame], n: int = 4, seed: int = 10
           ) -> List[Dict[str, Any]]:
    """K10: rastgele n olayı ham companyfacts JSON'undan (kavram, end, val, accn, form, filed; ilk bildirim sırası),
    sec_tum kabul saatinden ve ham fiyattan elle yeniden kurar."""
    rng = np.random.default_rng(seed)
    st = pd.read_parquet(os.path.join(t7_VERI, "sec_tum.parquet"), columns=["accession", "form", "kabul_ny", "karar_gunu"])
    st["accession"] = st["accession"].astype(str)
    st = st.drop_duplicates("accession").set_index("accession")
    out = []
    for k in rng.choice(len(O), size=min(n, len(O)), replace=False):
        o = O.iloc[int(k)]
        js = _ham_json(int(o["cik"]))
        kay = {"sembol": o["sembol"], "cik": int(o["cik"]), "t": str(o["t"].date()), "accn": o["accn"],
               "end": str(pd.Timestamp(o["end"]).date()), "kavramlar": {}}
        hesap = {}
        for kav in t7_BILANCO_K:
            L = [x for x in _ham_olgu(js, "us-gaap", kav, "USD") if x.get("end") == str(pd.Timestamp(o["end"]).date())]
            if not L:
                continue
            L10 = [x for x in L if x.get("form") in t7_FORMLAR and
                   (pd.Timestamp(x["filed"]) - pd.Timestamp(x["end"])).days <= t7_GECIKME]
            L10 = sorted(L10, key=lambda x: (pd.Timestamp(x["filed"]), x["accn"]))
            kay["kavramlar"][kav] = {"tum_bildirim": [(x["accn"], x["form"], x["filed"], x["val"]) for x in L],
                                     "ilk_10qk": (L10[0]["accn"], L10[0]["form"], L10[0]["filed"], L10[0]["val"])
                                     if L10 else None}
            if L10 and L10[0]["accn"] == o["accn"]:
                hesap[kav] = float(L10[0]["val"])
        nakit = next((hesap[k] for k in t7_NAKIT_K if k in hesap), None)
        kvy = next((hesap[k] for k in t7_KVY_K if k in hesap), 0.0)
        if t7_BORC_K in hesap:
            borc = hesap[t7_BORC_K]
        elif t7_LSE_K in hesap and any(k in hesap for k in t7_SE_K):
            borc = hesap[t7_LSE_K] - next(hesap[k] for k in t7_SE_K if k in hesap)
        else:
            borc = None
        dei = [x for x in _ham_olgu(js, "dei", t7_DEI_K, "shares") if x.get("accn") == o["accn"]]
        pay = float(sorted(dei, key=lambda x: x["end"])[-1]["val"]) if dei else None
        c, car = _ham_kapanis(veri, Z["V"]["bolunme"], o["sembol"], o["t"])
        nn = (nakit + kvy - borc) if (nakit is not None and borc is not None) else None
        pd_ = (c * car * (pay if pay else float(o["pay"])))
        kab = st.loc[o["accn"]] if o["accn"] in st.index else None
        kay.update({"elle": {"nakit": nakit, "kvy": kvy, "borc": borc, "nn": nn, "pay_ayni_accn": pay,
                             "kapanis_yahoo": c, "bolunme_carpani": car, "pd": pd_, "oran": (nn / pd_) if nn else None},
                    "tablo": {"nakit": float(o["nakit"]), "kvy": float(o["kvy"]), "borc": float(o["borc"]),
                              "nn": float(o["nn"]), "pay": float(o["pay"]), "pay_kaynak": o["pay_kaynak"],
                              "pd": float(o["pd"]), "oran": float(o["oran"]), "kg": str(pd.Timestamp(o["kg"]).date())},
                    "sec_tum": None if kab is None else {"form": kab["form"], "kabul_ny": str(kab["kabul_ny"]),
                                                         "karar_gunu": str(pd.Timestamp(kab["karar_gunu"]).date())}})
        esit = (nn is not None and abs(nn - float(o["nn"])) <= 1e-6 * max(1.0, abs(nn))
                and abs(pd_ - float(o["pd"])) <= 1e-6 * max(1.0, pd_))
        kay["esit"] = bool(esit)
        out.append(kay)
    return out


def t7_pd_saglama(Z: Dict[str, Any], veri: Dict[str, pd.DataFrame], semboller=("AAPL", "NVDA", "TSLA", "GME", "AMC",
                                                                              "EMPD")) -> List[Dict[str, Any]]:
    """PD sağlaması: şirketin son 10-K bildirimlerinden birinde modülün PD'si, elle (ham fiyat + ham JSON) PD ve 10-K
    kapağındaki dei EntityPublicFloat (halka açık kısım; tarihi o yılın 2. çeyrek sonu) karşılaştırılır."""
    P, B, Cu = Z["P"], Z["B"], Z["Cu"]
    sk = Z["V"]["sirket"]; bl = Z["V"]["bolunme"]
    takv = P["tarih"]
    out = []
    for s in semboller:
        r = sk[sk["sembol"] == s]
        if not len(r) or s not in P["j"]:
            out.append({"sembol": s, "not": "panelde yok"}); continue
        cik = int(r["cik"].iloc[0]); j = P["j"][s]
        js = _ham_json(cik)
        pf = [x for x in _ham_olgu(js, "dei", "EntityPublicFloat", "USD") if x.get("form") == "10-K"]
        bk = B[(B["cik"] == cik) & (B["form"] == "10-K") & B["kg"].notna()].sort_values("kg")
        kay = {"sembol": s, "cik": cik, "sic": str(r["sic"].iloc[0]), "satirlar": []}
        for _, b in bk.tail(3).iterrows():
            # PD karar gününde
            i = int(np.searchsorted(takv, b["kg"]))
            if i >= len(takv):
                continue
            d = takv[i]
            pd_mod = float(Cu[i, j]) * float(b["pay"])
            dei = [x for x in _ham_olgu(js, "dei", t7_DEI_K, "shares") if x.get("accn") == b["accn"]]
            pay_h = float(sorted(dei, key=lambda x: x["end"])[-1]["val"]) if dei else None
            try:
                c, car = _ham_kapanis(veri, bl, s, d)
                pd_elle = c * car * (pay_h if pay_h else float(b["pay"]))
            except Exception:
                c, car, pd_elle = None, None, None
            pfr = [x for x in pf if x.get("accn") == b["accn"]]
            pf_v = pf_d = pd_pf = None
            if pfr:
                pf_v = float(pfr[0]["val"]); pf_d = pd.Timestamp(pfr[0]["end"])
                ii = int(np.searchsorted(takv, pf_d, side="right") - 1)
                if 0 <= ii < len(takv):
                    pd_pf = float(Cu[ii, j]) * _pay_gune(b["pay"], b["pay_end"], pf_d, Z["bc"].get(int(b["cik"])))
            kay["satirlar"].append({
                "accn": b["accn"], "end": str(pd.Timestamp(b["end"]).date()), "kg": str(d.date()),
                "pay": float(b["pay"]), "pay_kaynak": b["pay_kaynak"], "pay_ham_json": pay_h,
                "kapanis_duzeltilmemis_mod": float(Cu[i, j]), "kapanis_yahoo_elle": c, "carpan_elle": car,
                "pd_modul": pd_mod, "pd_elle": pd_elle,
                "pd_esit": (pd_elle is not None and abs(pd_elle - pd_mod) <= 1e-6 * pd_mod),
                "nakit": float(b["nakit"]), "nn": float(b["nn"]), "nn_pd": float(b["nn"]) / pd_mod if pd_mod > 0 else None,
                "public_float": pf_v, "public_float_tarih": str(pf_d.date()) if pf_d is not None else None,
                "pd_public_float_gunu": pd_pf, "pf_pd_orani": (pf_v / pd_pf) if (pf_v and pd_pf) else None})
        out.append(kay)
    return out


def t7_pf_genis(Z: Dict[str, Any], n_cik: int = 400, seed: int = 7) -> Dict[str, Any]:
    """Bilgi sağlaması: rastgele n_cik panel şirketinde bütün 10-K bildirimleri için dei EntityPublicFloat / PD
    (aynı 10-K'nın PAY'ı ile, public float gününde). Oran 1'den çok büyük ya da çok küçükse fiyat / pay birimi kuşkusu."""
    P, B, Cu = Z["P"], Z["B"], Z["Cu"]
    takv = P["tarih"]
    rng = np.random.default_rng(seed)
    ciks = sorted(set(B["cik"]) & set(Z["cik_j"]))
    sec = rng.choice(ciks, size=min(n_cik, len(ciks)), replace=False)
    sat = []
    for cik in sec:
        j = Z["cik_j"][int(cik)]
        try:
            js = _ham_json(int(cik))
        except Exception:
            continue
        pf = {x["accn"]: x for x in _ham_olgu(js, "dei", "EntityPublicFloat", "USD") if x.get("form") == "10-K"}
        bk = B[(B["cik"] == cik) & (B["form"] == "10-K")]
        for b in bk.itertuples(index=False):
            x = pf.get(b.accn)
            if not x or not (float(x["val"]) > 0):
                continue
            d = pd.Timestamp(x["end"])
            ii = int(np.searchsorted(takv, d, side="right") - 1)
            if ii < 0 or d < takv[0] or not np.isfinite(Cu[ii, j]):
                continue
            pdv = float(Cu[ii, j]) * _pay_gune(b.pay, b.pay_end, d, Z["bc"].get(int(cik)))
            if pdv > 0:
                sat.append({"cik": int(cik), "sembol": P["sem"][j], "accn": b.accn, "pf": float(x["val"]), "pd": pdv,
                            "oran": float(x["val"]) / pdv})
    D = pd.DataFrame(sat)
    if not len(D):
        return {"n": 0}
    o = D["oran"]
    return {"n": int(len(D)), "sirket": int(D["cik"].nunique()), "oran_ortanca": float(o.median()),
            "oran_p05": float(o.quantile(0.05)), "oran_p95": float(o.quantile(0.95)),
            "pay_0_2_1_2": float(((o >= 0.2) & (o <= 1.2)).mean()), "pay_3_ustu": float((o > 3).mean()),
            "pay_0_1_alti": float((o < 0.1).mean()), "pay_10_ustu": float((o > 10).mean()),
            "uc_ornekler": D.loc[(o > 3) | (o < 0.05)].sort_values("oran").head(15).to_dict("records")}


def t7_frames_saglama(F: pd.DataFrame, n: int = 25, seed: int = 20) -> Dict[str, Any]:
    """frames ile en az 20 rastgele (cik, kavram, end): companyfacts ilk bildirim değeri vs frames değeri."""
    fr = pd.read_parquet(os.path.join(t7_VERI, "frames.parquet"), columns=["kavram", "donem", "cik", "accn", "end", "val"])
    fr["end"] = pd.to_datetime(fr["end"]).astype("datetime64[ns]")
    fr = fr[fr["kavram"].isin(t7_BILANCO_K)]
    M = F.merge(fr.rename(columns={"accn": "frames_accn", "val": "frames_val"}), on=["cik", "kavram", "end"],
                how="inner")
    rng = np.random.default_rng(seed)
    S = M.iloc[rng.choice(len(M), size=min(n, len(M)), replace=False)]
    esit = np.isclose(S["val"], S["frames_val"], rtol=1e-9, atol=0.5)
    ayni_accn = S["accn"].to_numpy() == S["frames_accn"].to_numpy()
    tum_esit = np.isclose(M["val"], M["frames_val"], rtol=1e-9, atol=0.5)
    return {"ornek": int(len(S)), "esit": int(esit.sum()), "esit_degil": int((~esit).sum()),
            "ayni_accn": int(ayni_accn.sum()),
            "satirlar": [{"cik": int(r.cik), "kavram": r.kavram, "end": str(pd.Timestamp(r.end).date()),
                          "ilk_accn": r.accn, "ilk_val": float(r.val), "frames_accn": r.frames_accn,
                          "frames_val": float(r.frames_val), "donem": r.donem}
                         for r in S.itertuples(index=False)],
            "tum_eslesen": int(len(M)), "tum_esit_pay": float(tum_esit.mean()),
            "tum_esit_degil": int((~tum_esit).sum())}


def t7_panel_disi(Z: Dict[str, Any]) -> Dict[str, Any]:
    """U16: frames'te (bütün filer'lar, SIC süzgeçsiz) herhangi bir dönemde NAKİT >= 5 M$ ve NN > 0 olan CIK'ler;
    panelde fiyatı olan / olmayan sayı ve pay. Panel içi CIK'lerde SIC süzgeçli sayı da (bilgi)."""
    fr = pd.read_parquet(os.path.join(t7_VERI, "frames.parquet"), columns=["kavram", "donem", "cik", "val"])
    fr = fr[fr["kavram"].isin(t7_BILANCO_K)]
    W = fr.pivot_table(index=["cik", "donem"], columns="kavram", values="val", aggfunc="first")
    for k in t7_BILANCO_K:
        if k not in W.columns:
            W[k] = np.nan
    nakit = W[t7_NAKIT_K[0]].fillna(W[t7_NAKIT_K[1]])
    kvy = W[t7_KVY_K[0]].fillna(W[t7_KVY_K[1]]).fillna(W[t7_KVY_K[2]]).fillna(0.0)
    se = W[t7_SE_K[0]].fillna(W[t7_SE_K[1]])
    borc = W[t7_BORC_K].fillna(W[t7_LSE_K] - se)
    nn = nakit + kvy - borc
    ok = (nakit >= t7_NAKIT_MIN) & (nn > 0)
    cik_ok = set(int(c) for c in W.index.get_level_values("cik")[ok.to_numpy()])
    tum = set(int(c) for c in W.index.get_level_values("cik"))
    panel = set(Z["cik_j"])
    sic = Z["sic"]

    def _fin(c):
        try:
            return t7_SIC_ALT <= int(str(sic.get(c, "")).strip()) <= t7_SIC_UST
        except ValueError:
            return False
    ic = cik_ok & panel
    dis = cik_ok - panel
    return {"frames_cik": len(tum), "sart_saglayan_cik": len(cik_ok), "panel_ici": len(ic), "panel_disi": len(dis),
            "panel_disi_pay": len(dis) / max(len(cik_ok), 1),
            "panel_ici_sic_haric_sonrasi": int(sum(1 for c in ic if not _fin(c))),
            "not": "SIC panel dışında bilinmediği için süzgeçsiz; panel dışı CIK fiyatı olmayan (batan, satın alınan, "
                   "kottan çıkan, hiç kote olmayan, yabancı / fon filer) şirketleri birlikte içerir"}


# ------------------------------------------------------------------ KOMUT: olay
def t7_olay() -> Dict[str, Any]:
    t7_kapi(); _dosya_log()
    t0 = time.time()
    Z = t7_hazirla()
    P, K, B = Z["P"], Z["K"], Z["B"]
    O, A_, say = t7_olay_kur(B, Z["sic"], Z["cik_j"], P["sem"], Z["Cu"], P["gec"], K["ev"], P["ngec"], P["tarih"])
    O = _olay_ek(O, P, Z["V"]["bolunme"])
    O = t7_pf_kontrol(O, Z)                                         # U20 (bilgi kolu B5)
    # B6 bilgi: U18 / U19 düzeltmeleri OLMADAN (ham tanım uygulaması; bilinen veri hatalarıyla)
    O_ham, _, say_ham = t7_olay_kur(Z["B_tum"], Z["sic"], Z["cik_j"], P["sem"], Z["Cu0"], P["gec"], K["ev"],
                                    P["ngec"], P["tarih"])
    O_ham = _olay_ek(O_ham, P, Z["V"]["bolunme_ham"])
    k1 = set(zip(O["sembol"], O["t"])); k0 = set(zip(O_ham["sembol"], O_ham["t"]))
    T = len(P["tarih"])
    ok_k = O["kesik_asmaz"].to_numpy(bool); gg = O["olculebilir"].to_numpy(bool)
    hs = {}
    for ad in ("2013-17", "2018-22", "2023-26"):
        m = O["hucre"] == ad
        hs[ad] = {"tekil": int(m.sum()), "olculebilir": int((m & O["olculebilir"]).sum())}
    # yıl dağılımı (olay sayısı; getiri yok)
    yil = O.loc[O["olculebilir"], "t"].dt.year.value_counts().sort_index()
    ozet: Dict[str, Any] = {
        "surum": t7_SURUM, "say": Z["say"], "olay_say": say, "hucre": hs,
        "olay_tekil": int(len(O)), "olculebilir": int(O["olculebilir"].sum()), "kesik_asan": int((~ok_k).sum()),
        "giris_gecersiz": int((ok_k & ~gg).sum()), "sembol": int(O["sembol"].nunique()),
        "yil_olculebilir": {str(k): int(v) for k, v in yil.items()},
        "oran_dagilim_olculebilir": {q: float(O.loc[O["olculebilir"], "oran"].quantile(x))
                                     for q, x in (("p10", .1), ("p50", .5), ("p90", .9), ("max", 1.0))}
        if O["olculebilir"].any() else {},
        "pay_kaynak": O["pay_kaynak"].value_counts().to_dict(), "borc_yol": O["borc_yol"].value_counts().to_dict(),
        "nakit_kavram": O["nakit_k"].value_counts().to_dict(),
        "pay_sonrasi_bolunme_olculebilir": int((O["pay_sonrasi_bolunme"] & O["olculebilir"]).sum()),
        "gun_no_ortanca": float(O["gun_no"].median()) if len(O) else None,
        "gun_no_0_pay": float((O["gun_no"] == 0).mean()) if len(O) else None,
        "veri_duzeltme": {
            "U18_bolunme_islenmemis": [r for r in Z["bolunme_duzeltme"] if str(r.get("karar", "")).startswith("islenmemis")],
            "U18_inceleme_sayisi": len(Z["bolunme_duzeltme"]),
            "U18_varsayilan_kalan": [{k: r.get(k) for k in ("sembol", "carpim", "n_pf", "r_ortanca_varsayilan",
                                                             "skor_varsayilan", "skor_en_iyi", "karar")}
                                     for r in Z["bolunme_duzeltme"]
                                     if not str(r.get("karar", "")).startswith("islenmemis")],
            "U19_pay_kuskulu_bildirim": int(Z["B_tum"]["pay_kuskulu"].sum()),
            "U19_ornek": Z["B_tum"].loc[Z["B_tum"]["pay_kuskulu"] & Z["B_tum"]["kg"].notna(),
                                        ["cik", "accn", "end", "kg", "pay", "pay_oran_onceki"]]
            .sort_values("pay_oran_onceki").head(25).astype(str).to_dict("records"),
            "B6_ham_olay_say": say_ham, "B6_ham_olay": int(len(O_ham)),
            "B6_ham_olculebilir": int(O_ham["olculebilir"].sum()),
            "yalniz_hamda": sorted([f"{a} {pd.Timestamp(b).date()}" for a, b in k0 - k1]),
            "yalniz_duzeltilmiste": sorted([f"{a} {pd.Timestamp(b).date()}" for a, b in k1 - k0]),
        },
        "U20_pf": {"pf_var": int(O["pf_pd"].notna().sum()), "pf_kusku": int(O["pf_kusku"].sum()),
                   "pf_kusku_olculebilir": int((O["pf_kusku"] & O["olculebilir"]).sum()),
                   "pf_pd_ortanca": float(O["pf_pd"].median()) if O["pf_pd"].notna().any() else None,
                   "kuskulu": O.loc[O["pf_kusku"], ["sembol", "t", "oran", "pf_pd"]].astype(str).to_dict("records")},
        "oran_ilk15": O.sort_values("oran", ascending=False).head(15)[
            ["sembol", "t", "oran", "pd", "pay", "kapanis_ham", "pf_pd", "olculebilir"]].astype(str).to_dict("records"),
    }
    os.makedirs(t7_SCR, exist_ok=True)
    pickle.dump({"O": O, "A": A_, "B": B, "O_ham": O_ham}, open(_durum_yol(), "wb"))
    O.to_csv(os.path.join(t7_SCR, "olay_tablo_V1.csv"), index=False)
    # sağlamalar
    _log.info("sağlamalar (K10, PD, frames, panel dışı)")
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    Ob = O[O["olculebilir"]]
    ozet["k10"] = t7_k10(Ob, Z, veri, n=4)
    ozet["pd_saglama"] = t7_pd_saglama(Z, veri, semboller=("AAPL", "NVDA", "TSLA", "GME", "AMC", "EMPD")
                                       + tuple(Ob.sample(min(3, len(Ob)), random_state=3)["sembol"]))
    del veri
    ozet["pf_genis"] = t7_pf_genis(Z)
    ozet["frames_saglama"] = t7_frames_saglama(Z["F"])
    ozet["panel_disi"] = t7_panel_disi(Z)
    # EMPD bildirimleri (SIC 6199 -> olay vermez; bilgi)
    e = Z["B"][Z["B"]["cik"] == next((c for c, s in zip(Z["V"]["sirket"]["cik"], Z["V"]["sirket"]["sembol"])
                                      if s == "EMPD"), -1)]
    ozet["empd_bildirim"] = [{"accn": r.accn, "end": str(pd.Timestamp(r.end).date()),
                              "kg": str(pd.Timestamp(r.kg).date()) if pd.notna(r.kg) else None,
                              "nakit": r.nakit, "kvy": r.kvy, "borc": r.borc, "nn": r.nn, "pay": r.pay,
                              "pay_kaynak": r.pay_kaynak} for r in e.itertuples(index=False)]
    ozet["sure_sn"] = round(time.time() - t0, 1)
    _json_yaz(ozet, os.path.join(t7_SCR, "olay_ozet.json"))
    _log.info("olay: tekil %d, ölçülebilir %d (%.0f sn)", len(O), int(O["olculebilir"].sum()), time.time() - t0)
    return ozet


def _olay_ek(O: pd.DataFrame, P: Dict[str, Any], bl: pd.DataFrame) -> pd.DataFrame:
    """hücre (giriş günü yılı), ölçülebilirlik (t + 250 <= kesik ve giriş barı geçerli), B2 bilgisi."""
    T = len(P["tarih"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
    r = O["satir"].to_numpy(np.int64); j = O["sembol"].map(P["j"]).to_numpy(np.int64)
    ok_k = r + t7_H <= son
    gg = ok_k & P["gec"][np.minimum(r + 1, T - 1), j]
    giris = P["tarih"][np.minimum(r + 1, T - 1)]
    O = O.assign(hucre=_hucre_ad(pd.Series(giris)), olculebilir=gg, kesik_asmaz=ok_k)
    blg = {s: g["tarih"].to_numpy("datetime64[ns]") for s, g in bl.groupby("sembol")}
    bos = np.array([], "datetime64[ns]")
    O["pay_sonrasi_bolunme"] = [bool(((blg.get(s, bos) > np.datetime64(pe, "ns")) &
                                      (blg.get(s, bos) <= np.datetime64(t, "ns"))).any())
                                for s, pe, t in zip(O["sembol"], O["pay_end"], O["t"])]
    return O


def t7_pf_kontrol(O: pd.DataFrame, Z: Dict[str, Any]) -> pd.DataFrame:
    """U20 (bilgi kolu B5; olay tanımını değiştirmez): olayın CIK'inin karar günü <= t olan EN SON 10-K'sının dei
    EntityPublicFloat'ı / (public float günündeki düzeltilmiş-olmayan kapanış x aynı 10-K'nın PAY'ı). > 3 ise PD birimi
    kuşkulu (PD fazla küçük). Yalnız t ve öncesinde bilinen 10-K kullanılır."""
    P, B, Cu = Z["P"], Z["B"], Z["Cu"]
    takv = P["tarih"]
    pfv = np.full(len(O), np.nan)
    jsn: Dict[int, Dict[str, Any]] = {}
    for i, r in enumerate(O.itertuples(index=False)):
        cik = int(r.cik); j = P["j"][r.sembol]
        if cik not in jsn:
            try:
                js = _ham_json(cik)
                jsn[cik] = {x["accn"]: x for x in _ham_olgu(js, "dei", "EntityPublicFloat", "USD")
                            if x.get("form") == "10-K"}
            except Exception:
                jsn[cik] = {}
        bk = B[(B["cik"] == cik) & (B["form"] == "10-K") & (B["kg"] <= r.t)].sort_values("kg")
        for b in bk.iloc[::-1].itertuples(index=False):
            x = jsn[cik].get(b.accn)
            if not x or not (float(x["val"]) > 0):
                continue
            d = pd.Timestamp(x["end"])
            ii = int(np.searchsorted(takv, d, side="right") - 1)
            if ii < 0 or d < takv[0] or not (np.isfinite(Cu[ii, j]) and Cu[ii, j] > 0):
                continue
            pfv[i] = float(x["val"]) / (float(Cu[ii, j]) * _pay_gune(b.pay, b.pay_end, d, Z["bc"].get(cik)))
            break
    O = O.copy()
    O["pf_pd"] = pfv
    O["pf_kusku"] = np.nan_to_num(pfv, nan=0.0) > t7_PF_KUSKU
    return O


# ------------------------------------------------------------------ KOMUT: test (sentetik + kesme + gömülü etki)
def _yapay_bildirim() -> Tuple[pd.DataFrame, pd.DataFrame, np.ndarray, Dict[str, Any]]:
    """Bilinen cevaplı yapay companyfacts + sec haritası (U2 - U5 sınaması)."""
    takv = pd.bdate_range("2013-01-02", "2020-12-31").to_numpy("datetime64[ns]")
    R = []

    def ek(cik, kav, end, val, accn, form, filed):
        R.append({"cik": cik, "kavram": kav, "end": pd.Timestamp(end), "val": float(val), "accn": accn, "form": form,
                  "filed": pd.Timestamp(filed)})
    N0, N1, STI, LI, LSE, SE, SEI, DEI = (t7_NAKIT_K[0], t7_NAKIT_K[1], t7_KVY_K[0], t7_BORC_K, t7_LSE_K, t7_SE_K[1],
                                          t7_SE_K[0], t7_DEI_K)
    # şirket 1: 10-K A1, 10-Q A2, 10-Q/A A3 (yok sayılır), geç 10-Q A4 (153 gün; yok sayılır)
    ek(1, N0, "2013-12-31", 10e6, "A1", "10-K", "2014-02-20"); ek(1, LI, "2013-12-31", 3e6, "A1", "10-K", "2014-02-20")
    ek(1, STI, "2013-12-31", 2e6, "A1", "10-K", "2014-02-20"); ek(1, DEI, "2014-02-15", 1e6, "A1", "10-K", "2014-02-20")
    ek(1, N0, "2014-03-31", 8e6, "A2", "10-Q", "2014-05-05"); ek(1, LI, "2014-03-31", 2e6, "A2", "10-Q", "2014-05-05")
    ek(1, N0, "2013-12-31", 10e6, "A2", "10-Q", "2014-05-05"); ek(1, DEI, "2014-05-01", 2e6, "A2", "10-Q", "2014-05-05")
    ek(1, N0, "2014-03-31", 9e6, "A3", "10-Q/A", "2014-05-20"); ek(1, LI, "2014-03-31", 1e6, "A3", "10-Q/A", "2014-05-20")
    ek(1, N0, "2014-06-30", 7e6, "A4", "10-Q", "2014-11-30"); ek(1, LI, "2014-06-30", 1e6, "A4", "10-Q", "2014-11-30")
    ek(1, DEI, "2014-11-25", 2e6, "A4", "10-Q", "2014-11-30")
    # şirket 2: B1 10-K Liabilities yok (LSE - SE yedeği); B2 10-Q 2014-12-31 için Liabilities'i 115 gün sonra ilk kez
    # bildirir (B1'in kabulünde bilinmez -> B1 geçerli); B2'nin 2014-12-31 adayı karışık; B2 PAY yedeği B1'in dei'si
    ek(2, N0, "2014-12-31", 5e6, "B1", "10-K", "2015-03-02"); ek(2, LSE, "2014-12-31", 20e6, "B1", "10-K", "2015-03-02")
    ek(2, SE, "2014-12-31", 15e6, "B1", "10-K", "2015-03-02"); ek(2, DEI, "2015-02-25", 4e6, "B1", "10-K", "2015-03-02")
    ek(2, LI, "2014-12-31", 5e6, "B2", "10-Q", "2015-04-24"); ek(2, N0, "2015-03-31", 6e6, "B2", "10-Q", "2015-04-24")
    ek(2, LI, "2015-03-31", 1e6, "B2", "10-Q", "2015-04-24"); ek(2, N0, "2014-12-31", 5e6, "B2", "10-Q", "2015-04-24")
    # şirket 3: PAY hiç yok -> atılır
    ek(3, N0, "2015-06-30", 9e6, "C1", "10-Q", "2015-08-10"); ek(3, LI, "2015-06-30", 1e6, "C1", "10-Q", "2015-08-10")
    # şirket 4: yalnız CCERC (nakit yedeği), SEINCI yedeği; PAY dei filed end - 30'dan önce -> yok sayılır, ikinci uygun
    ek(4, N1, "2016-03-31", 12e6, "D1", "10-Q", "2016-05-02"); ek(4, LSE, "2016-03-31", 30e6, "D1", "10-Q", "2016-05-02")
    ek(4, SEI, "2016-03-31", 25e6, "D1", "10-Q", "2016-05-02"); ek(4, SE, "2016-03-31", 24e6, "D1", "10-Q", "2016-05-02")
    ek(4, DEI, "2016-02-15", 9e6, "D0", "S-1", "2016-02-20"); ek(4, DEI, "2016-03-15", 3e6, "D9", "8-K", "2016-03-20")
    # şirket 5: C0 STI'yi önce bildirir (KVY karışık -> C5 atılır); C0'ın adayı nakitsiz
    ek(5, STI, "2016-03-31", 1e6, "E0", "10-Q", "2016-05-01"); ek(5, N0, "2016-03-31", 9e6, "E1", "10-Q", "2016-05-10")
    ek(5, LI, "2016-03-31", 1e6, "E1", "10-Q", "2016-05-10"); ek(5, STI, "2016-03-31", 1e6, "E1", "10-Q", "2016-05-10")
    ek(5, DEI, "2016-05-05", 1e6, "E1", "10-Q", "2016-05-10")
    # şirket 6: sec haritasında yok (karar = filed sonrası ilk işlem günü); 16:30 kabul (sec haritası) ayrı şirket 7
    ek(6, N0, "2017-03-31", 9e6, "F1", "10-Q", "2017-05-05"); ek(6, LI, "2017-03-31", 1e6, "F1", "10-Q", "2017-05-05")
    ek(6, DEI, "2017-05-01", 1e6, "F1", "10-Q", "2017-05-05")
    ek(7, N0, "2017-03-31", 9e6, "G1", "10-Q", "2017-05-05"); ek(7, LI, "2017-03-31", 1e6, "G1", "10-Q", "2017-05-05")
    ek(7, DEI, "2017-05-01", 1e6, "G1", "10-Q", "2017-05-05")
    cf = pd.DataFrame(R)
    cf["end"] = cf["end"].astype("datetime64[ns]"); cf["filed"] = cf["filed"].astype("datetime64[ns]")

    def kab(gun, saat):   # NY saati -> UTC ns (yaz saati gözetilmez; sınama tutarlı)
        return int(pd.Timestamp(f"{gun} {saat}").tz_localize("America/New_York").tz_convert("UTC")
                   .tz_localize(None).value)
    acc_list = [("A1", "2014-02-20", "10:00", "2014-02-20"), ("A2", "2014-05-05", "12:00", "2014-05-05"),
                ("A3", "2014-05-20", "12:00", "2014-05-20"), ("A4", "2014-11-30", "12:00", "2014-12-01"),
                ("B1", "2015-03-02", "09:00", "2015-03-02"), ("B2", "2015-04-24", "09:00", "2015-04-24"),
                ("C1", "2015-08-10", "09:00", "2015-08-10"), ("D1", "2016-05-02", "09:00", "2016-05-02"),
                ("D0", "2016-02-20", "09:00", "2016-02-22"), ("D9", "2016-03-20", "09:00", "2016-03-21"),
                ("E0", "2016-05-01", "09:00", "2016-05-02"), ("E1", "2016-05-10", "09:00", "2016-05-10"),
                ("G1", "2017-05-05", "16:30", "2017-05-08")]
    acc = pd.DataFrame({"accn": [a[0] for a in acc_list], "kabul_ns": [kab(a[1], a[2]) for a in acc_list],
                        "kg_sec": pd.to_datetime([a[3] for a in acc_list]).astype("datetime64[ns]")})
    bek = {
        "bildirim": {  # (cik, accn): (end, nakit, kvy, borc, nn, pay, pay_kaynak, kg)
            (1, "A1"): ("2013-12-31", 10e6, 2e6, 3e6, 9e6, 1e6, "ayni_accn", "2014-02-20"),
            (1, "A2"): ("2014-03-31", 8e6, 0.0, 2e6, 6e6, 2e6, "ayni_accn", "2014-05-05"),
            (2, "B1"): ("2014-12-31", 5e6, 0.0, 5e6, 0.0, 4e6, "ayni_accn", "2015-03-02"),
            (2, "B2"): ("2015-03-31", 6e6, 0.0, 1e6, 5e6, 4e6, "yedek", "2015-04-24"),
            (4, "D1"): ("2016-03-31", 12e6, 0.0, 5e6, 7e6, 3e6, "yedek", "2016-05-02"),
            (6, "F1"): ("2017-03-31", 9e6, 0.0, 1e6, 8e6, 1e6, "ayni_accn", "2017-05-08"),
            (7, "G1"): ("2017-03-31", 9e6, 0.0, 1e6, 8e6, 1e6, "ayni_accn", "2017-05-08"),
        },
    }
    return cf, acc, takv, bek


def _yapay_olay() -> Dict[str, Any]:
    """Bilinen cevaplı yapay pencere / oran / tekilleştirme (U7)."""
    tarih = pd.bdate_range("2014-01-01", periods=900)
    T, N = len(tarih), 4
    sem = ["P", "Q", "R", "S"]
    Cu = np.full((T, N), 10.0)
    gec = np.ones((T, N), bool); ev = np.ones((T, N), bool)
    ngec = np.tile(np.arange(1, T + 1, dtype=np.int32)[:, None], (1, N))
    # P (cik 1): pay 1M, NN 8M -> eşik kapanışı 8,0
    Cu[100:, 0] = 9.0
    Cu[110, 0] = 7.9                  # geçersiz bar (atlanır)
    gec[110, 0] = False
    Cu[115, 0] = 7.95                 # evren dışı (atlanır)
    ev[115, 0] = False
    Cu[120, 0] = 8.0                  # İLK olay (NN / PD = 1,0)
    Cu[200:, 0] = 7.0                 # ikinci bildirim penceresi (kg 205): tekil 250 barla atılır
    Cu[400:, 0] = 9.0
    Cu[450, 0] = 7.5                  # üçüncü bildirim (kg 430) penceresi: 450 - 120 = 330 >= 250 -> olay
    # Q (cik 2): 130 gün sınırı: kg 300, sonraki bildirim yok; 429'da uygun (gün 129) -> olay; R aynı ama 430 -> yok
    Cu[429, 1] = 1.0
    Cu[430, 2] = 1.0
    # S (cik 4): SIC 6500 -> olay yok; ayrıca nakit < 5M bildirimi
    Cu[:, 3] = 1.0
    B = pd.DataFrame([
        {"cik": 1, "accn": "a", "kg": tarih[100], "end": tarih[60], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 1, "accn": "b", "kg": tarih[205], "end": tarih[180], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 1, "accn": "c", "kg": tarih[430], "end": tarih[400], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 1, "accn": "d", "kg": tarih[455], "end": tarih[440], "nakit": 9e6, "kvy": 0.0, "borc": 9.5e6,
         "nn": -0.5e6, "pay": 1e6},
        {"cik": 2, "accn": "e", "kg": tarih[300], "end": tarih[280], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 3, "accn": "f", "kg": tarih[300], "end": tarih[280], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 4, "accn": "g", "kg": tarih[100], "end": tarih[80], "nakit": 9e6, "kvy": 0.0, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
        {"cik": 1, "accn": "h", "kg": tarih[700], "end": tarih[680], "nakit": 4e6, "kvy": 5e6, "borc": 1e6, "nn": 8e6,
         "pay": 1e6},
    ])
    for c in ("form", "nakit_k", "kvy_k", "borc_yol", "pay_kaynak"):
        B[c] = "x"
    B["pay_end"] = B["end"]; B["kkey"] = 0
    Cu[700:, 0] = 1.0                 # h bildirimi nakit < 5M: olay yok (NN / PD büyük olsa da)
    bek = [("P", 120), ("P", 450), ("Q", 429)]
    return {"B": B, "sic": {1: "3571", 2: "2834", 3: "7372", 4: "6500"}, "cik_j": {1: 0, 2: 1, 3: 2, 4: 3},
            "sem": sem, "Cu": Cu, "gec": gec, "ev": ev, "ngec": ngec, "tarih": tarih, "bek": bek}


def t7_carpan_test() -> Dict[str, Any]:
    tarih = pd.bdate_range("2020-08-26", periods=6)
    bl = pd.DataFrame({"sembol": ["X", "X", "Y"], "tarih": pd.to_datetime(["2020-08-31", "2026-09-03", "2020-08-28"]),
                       "oran": [4.0, 2.0, 0.1]})
    Fm = t7_carpan(tarih, bl, ["X", "Y", "Z"])
    bek_x = [8.0, 8.0, 8.0, 2.0, 2.0, 2.0]       # 26, 27, 28 Ağu: x4 x2; 31 Ağu ve sonrası: x2 (kesik sonrası bölünme)
    bek_y = [0.1, 0.1, 1.0, 1.0, 1.0, 1.0]
    ok = np.allclose(Fm[:, 0], bek_x) and np.allclose(Fm[:, 1], bek_y) and np.allclose(Fm[:, 2], 1.0)
    return {"gecti": bool(ok), "x": Fm[:, 0].tolist(), "y": Fm[:, 1].tolist()}


def t7_pay_sicrama_test() -> Dict[str, Any]:
    """U19 yapay: CIK 1: 100 M, 101 M, 15 (yazım hatası -> kuşkulu), 103 M (önceki 15'e göre büyük -> kuşkusuz),
    1:20 ters bölünme sonrası 5,2 M (bölünmeyle düzeltilmiş oran ~1 -> kuşkusuz), 0,4 M (gerçek 1/13 düşüş -> kuşkulu).
    CIK 2: tek satır (önceki yok -> kuşkusuz). CIK 3: 50 M, 51 M, 5e16 (yukarı yazım hatası; kuşkusuz), 52 M
    (karşılaştırma satırları c1, c2 -> ~1 -> kuşkusuz). CIK 4: 40 M, 4e10, 4e10 (art arda iki bin kat yukarı hata),
    41 M (karşılaştırma yalnız 40 M -> kuşkusuz). Sıra kabul anahtarına göre (satırlar karışık verilir)."""
    d = pd.to_datetime
    B = pd.DataFrame({
        "cik": [1, 1, 1, 1, 1, 1, 2, 3, 3, 3, 3, 4, 4, 4, 4],
        "accn": ["a3", "a1", "a2", "a4", "a5", "a6", "b1", "c1", "c2", "c3", "c4", "e1", "e2", "e3", "e4"],
        "kkey": [3, 1, 2, 4, 5, 6, 1, 1, 2, 3, 4, 1, 2, 3, 4],
        "kg": d(["2020-07-01", "2020-01-02", "2020-04-01", "2020-10-01", "2021-01-04", "2021-04-01", "2020-01-02",
                 "2020-01-02", "2020-04-01", "2020-07-01", "2020-10-01",
                 "2020-01-02", "2020-04-01", "2020-07-01", "2020-10-01"]),
        "end": d(["2020-06-30", "2019-12-31", "2020-03-31", "2020-09-30", "2020-12-31", "2021-03-31", "2019-12-31",
                  "2019-12-31", "2020-03-31", "2020-06-30", "2020-09-30",
                  "2019-12-31", "2020-03-31", "2020-06-30", "2020-09-30"]),
        "pay": [15.0, 100e6, 101e6, 103e6, 5.2e6, 0.4e6, 7.0, 50e6, 51e6, 5e16, 52e6, 40e6, 4e10, 4e10, 41e6],
        "pay_end": d(["2020-06-30", "2019-12-31", "2020-03-31", "2020-09-30", "2020-12-31", "2021-03-31",
                      "2019-12-31", "2019-12-31", "2020-03-31", "2020-06-30", "2020-09-30",
                      "2019-12-31", "2020-03-31", "2020-06-30", "2020-09-30"])})
    bc = {1: (np.array(["2020-11-15"], dtype="datetime64[ns]"), np.array([0.05]))}
    Bs, say = t7_pay_sicrama(B, bc)
    gor = dict(zip(Bs["accn"], Bs["pay_kuskulu"]))
    bek = {"a1": False, "a2": False, "a3": True, "a4": False, "a5": False, "a6": True, "b1": False,
           "c1": False, "c2": False, "c3": False, "c4": False, "e1": False, "e2": False, "e3": False, "e4": False}
    q5 = float(Bs.loc[Bs["accn"] == "a5", "pay_oran_onceki"].iloc[0])
    # a5'in öncekileri a4 (103 M), a3 (15), a2 (101 M); bölünme 2020-11-15 hepsiyle a5 arasında -> ortanca
    q5_bek = float(np.median([(5.2e6 / 103e6) / 0.05, (5.2e6 / 15.0) / 0.05, (5.2e6 / 101e6) / 0.05]))
    ok = gor == bek and abs(q5 - q5_bek) < 1e-9 and say["pay_kuskulu"] == 2
    return {"gecti": bool(ok), "gorulen": {k: bool(v) for k, v in gor.items()}, "beklenen": bek, "q_a5": q5}


def t7_bol_karar_test() -> Dict[str, Any]:
    """U18 yapay: (1) fiyata işlenmemiş 1:30 -> PF / PD ~ 30 -> değiş; (2) işlenmiş -> r ~ 0,8 -> varsayılan;
    (3) iki bölünmeden yalnız biri işlenmemiş (1:10) -> yalnız o; (4) gürültülü ama iyileşme < ln 3 -> varsayılan."""
    rng = np.random.default_rng(1)
    g = lambda m, n=6: m * np.exp(rng.normal(0, 0.2, n))
    a = _bol_karar(g(0.8 * 30), np.array([1 / 30]))
    b = _bol_karar(g(0.8), np.array([1 / 30]))
    c = _bol_karar(g(0.8 * 10), np.array([0.25, 0.1]))
    d_ = _bol_karar(g(0.8 * 2.5), np.array([0.4]))
    ok = a[3] and a[0] == (0,) and not b[3] and c[3] and c[0] == (1,) and not d_[3]
    return {"gecti": bool(ok), "durumlar": {"islenmemis": [list(a[0]), a[1], a[2], a[3]],
                                            "islenmis": [list(b[0]), b[1], b[2], b[3]],
                                            "biri_islenmemis": [list(c[0]), c[1], c[2], c[3]],
                                            "zayif": [list(d_[0]), d_[1], d_[2], d_[3]]}}


def t7_test_yapay() -> Dict[str, Any]:
    """(a) bilinen cevaplı yapay sınamalar (veri gerektirmez)."""
    R: Dict[str, Any] = {}
    cf, acc, takv, bek = _yapay_bildirim()
    ab, _ = t7_accn_bilgi(cf, acc, takv)
    F, _ = t7_ilk_bildirim(cf, ab)
    B, sb = t7_bildirim_kur(F, cf, ab, takv)
    gor = {(int(r.cik), r.accn): (str(pd.Timestamp(r.end).date()), r.nakit, r.kvy, r.borc, r.nn, r.pay, r.pay_kaynak,
                                  str(pd.Timestamp(r.kg).date()) if pd.notna(r.kg) else None)
           for r in B.itertuples(index=False)}
    ok = set(gor) == set(bek["bildirim"])
    ayr = {}
    for k, v in bek["bildirim"].items():
        g = gor.get(k)
        e = g is not None and g[0] == v[0] and all(abs(g[i] - v[i]) < 1e-6 for i in range(1, 6)) and g[6] == v[6] \
            and g[7] == v[7]
        ayr[str(k)] = {"tuttu": bool(e), "gorulen": g}
        ok &= bool(e)
    ok &= sb["karisik_accn"] >= 2          # B2@2014-12-31 (nakit B1'den) ve E1 (KVY E0'dan)
    R["a1_bildirim"] = {"gecti": bool(ok), "ayrinti": ayr, "sayim": sb, "fazla": [str(k) for k in set(gor) - set(bek["bildirim"])]}
    Y = _yapay_olay()
    O, A_, so = t7_olay_kur(Y["B"], Y["sic"], Y["cik_j"], Y["sem"], Y["Cu"], Y["gec"], Y["ev"], Y["ngec"], Y["tarih"])
    gor2 = [(s, int(r)) for s, r in zip(O["sembol"], O["satir"])]
    ok2 = sorted(gor2) == sorted(Y["bek"])
    ok2 &= so["sic_haric_bildirim"] == 1 and so["esik_alti_bildirim"] == 2 and so["tekil_atilan"] == 1
    oP = O[(O["sembol"] == "P") & (O["satir"] == 120)]
    ok2 &= len(oP) == 1 and abs(float(oP["oran"].iloc[0]) - 1.0) < 1e-12
    R["a2_olay"] = {"gecti": bool(ok2), "gorulen": gor2, "beklenen": Y["bek"], "sayim": so}
    R["a3_carpan"] = t7_carpan_test()
    R["a4_pay_sicrama"] = t7_pay_sicrama_test()
    R["a5_bolunme_karar"] = t7_bol_karar_test()
    R["gecti"] = bool(R["a1_bildirim"]["gecti"] and R["a2_olay"]["gecti"] and R["a3_carpan"]["gecti"]
                      and R["a4_pay_sicrama"]["gecti"] and R["a5_bolunme_karar"]["gecti"])
    return R


def t7_kesme(Z: Dict[str, Any], kesimler=("2016-06-30", "2020-03-16", "2024-11-29"), seed: int = 3
             ) -> Dict[str, Any]:
    """(b) KESME: kesim gününden sonra bilgisi gelen companyfacts satırları silinir, fiyat / geçerli bar / evren /
    geçerli bar sayacı kesimden sonra bozulur; kesime kadarki bildirimler ve olaylar (t, NN, PD, accn) birebir aynı."""
    P, K, V = Z["P"], Z["K"], Z["V"]
    takv = P["tarih"].to_numpy("datetime64[ns]")
    O_tam, _, _ = t7_olay_kur(Z["B"], Z["sic"], Z["cik_j"], P["sem"], Z["Cu"], P["gec"], K["ev"], P["ngec"], P["tarih"])
    rng = np.random.default_rng(seed)
    out = {}
    ok = True
    for ks in kesimler:
        kt = pd.Timestamp(ks)
        c = int(np.searchsorted(takv, np.datetime64(kt), side="right"))      # satır < c: <= kt
        kg_acc = Z["ab"].set_index("accn")["kg"]
        kgr = V["cf"]["accn"].map(kg_acc)
        bilgi_sonra = (kgr > kt) | (kgr.isna() & (V["cf"]["filed"] > kt))
        cf_k = V["cf"][~bilgi_sonra]
        ab_k, _ = t7_accn_bilgi(cf_k, V["acc"], takv)
        F_k, _ = t7_ilk_bildirim(cf_k, ab_k)
        B_k, _ = t7_bildirim_kur(F_k, cf_k, ab_k, takv)
        B_k, _ = t7_pay_sicrama(B_k, Z["bc"])
        B_k = B_k[~B_k["pay_kuskulu"]].reset_index(drop=True)
        Cu_k = Z["Cu"].copy(); Cu_k[c:] = rng.uniform(0.01, 100, size=Cu_k[c:].shape)
        g_k = P["gec"].copy(); g_k[c:] = rng.random(g_k[c:].shape) < 0.5
        e_k = K["ev"].copy(); e_k[c:] = rng.random(e_k[c:].shape) < 0.5
        n_k = P["ngec"].copy(); n_k[c:] = rng.integers(0, 5000, size=n_k[c:].shape).astype(n_k.dtype)
        O_k, _, _ = t7_olay_kur(B_k, Z["sic"], Z["cik_j"], P["sem"], Cu_k, g_k, e_k, n_k, P["tarih"])
        sut = ["sembol", "t", "accn", "nn", "pd", "pay", "oran"]
        a = O_tam[O_tam["t"] <= kt][sut].reset_index(drop=True)
        b = O_k[O_k["t"] <= kt][sut].reset_index(drop=True)
        esit = len(a) == len(b) and a.equals(b)
        Bt = Z["B"][Z["B"]["kg"] <= kt][["cik", "accn", "end", "nn", "pay", "kg"]].sort_values(["cik", "accn"]) \
            .reset_index(drop=True)
        Bk = B_k[B_k["kg"] <= kt][["cik", "accn", "end", "nn", "pay", "kg"]].sort_values(["cik", "accn"]) \
            .reset_index(drop=True)
        besit = len(Bt) == len(Bk) and Bt.equals(Bk)
        fark_olay = None
        if not esit:
            m = a.merge(b, how="outer", indicator=True)
            fark_olay = m[m["_merge"] != "both"].head(10).astype(str).to_dict("records")
        out[ks] = {"olay_tam": int(len(a)), "olay_kesik": int(len(b)), "olay_esit": bool(esit),
                   "bildirim_tam": int(len(Bt)), "bildirim_kesik": int(len(Bk)), "bildirim_esit": bool(besit),
                   "silinen_cf_satir": int(bilgi_sonra.sum()), "fark_ornek": fark_olay}
        ok &= bool(esit and besit)
        _log.info("kesme %s: olay %d / %d eşit %s; bildirim %d / %d eşit %s", ks, len(a), len(b), esit, len(Bt),
                  len(Bk), besit)
    out["gecti"] = bool(ok)
    return out


def t7_test() -> Dict[str, Any]:
    t7_kapi(); _dosya_log()
    R: Dict[str, Any] = {"a_yapay": t7_test_yapay()}
    Z = t7_hazirla()
    R["b_kesme"] = t7_kesme(Z)
    try:
        kz = C.ia_kesme_gercek(kesimler=("2020-03-16",), esik=t7_ESIK, n_olay=30)
        top = sum(sum(v["fark"].values()) + v["olay_es_aday_fark"] for v in kz.values())
        R["b2_cetvel_kesme"] = {"gecti": bool(top == 0), "ayrinti": kz}
    except Exception as e:   # cetvel kesmesi bellek / süre nedeniyle koşamazsa yazılır
        R["b2_cetvel_kesme"] = {"gecti": False, "hata": str(e)}
    # (c) gömülü etki: ölçülebilir olay sayısı kadar OLAYSIZ rastgele olay (gerçek olay getirisi okunmaz)
    tab = _tablo_oku()
    n = max(int(tab["O"]["olculebilir"].sum()), 30)
    P = Z["P"]
    ol = C.ia_rastgele_olaylar(n, seed=707, esik=t7_ESIK, h=t7_H, P=P)
    cd = {}
    for et in (0.0, 0.20):
        s = C.ia_satirlar(ol, h=t7_H, esik=t7_ESIK, haric_geri=t7_HARIC_GERI, P=P, ek_getiri=et)
        ist = C.ia_karar_istatistigi(s, yon="yukari")
        cd[f"etki_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                 "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_alt"] > 0)}
    R["c_gomulu_etki"] = {"gecti": bool(cd["etki_+0.20"]["anlamli"]), "ayrinti": cd,
                          "not": "etki 0 satırı bilgi (tek koşu yanlış alarm)"}
    R["gecti"] = bool(R["a_yapay"]["gecti"] and R["b_kesme"]["gecti"] and R["b2_cetvel_kesme"]["gecti"]
                      and R["c_gomulu_etki"]["gecti"])
    _json_yaz(R, os.path.join(t7_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KALİBRASYON 250 (T5 dosyası yoksa)
def t7_kalibrasyon_oku() -> Optional[Dict[str, Any]]:
    """T5'in iz_ara2_kalibrasyon250.json'u; yoksa T7'nin kendi sınaması; ikisi de yoksa None."""
    for yol, kaynak in ((t7_KAL_T5, "T5"), (t7_KAL_T7, "T7")):
        if os.path.exists(yol):
            try:
                d = json.load(open(yol, encoding="utf-8"))
                return {"kaynak": kaynak, "yol": os.path.relpath(yol, t7_REPO), "veri": d}
            except Exception as e:
                _log.warning("kalibrasyon dosyası okunamadı %s: %s", yol, e)
    return None


def _kal_yanlis(d: Dict[str, Any]) -> Dict[str, Optional[float]]:
    """Kalibrasyon json'undan n = 100 / 300 yukarı yönde yanlış ADAY payı (yapı esnek okunur)."""
    out: Dict[str, Optional[float]] = {}

    def ara(x, yol=()):
        if isinstance(x, dict):
            for k, v in x.items():
                ara(v, yol + (str(k),))
        elif isinstance(x, (int, float)) and yol and yol[-1] == "yanlis_aday_yukari":
            for n in ("100", "300"):
                if n in yol and n not in out:
                    out[n] = float(x)
    ara(d)
    return out


def t7_kalibrasyon(tekrar: int = t7_TEKRAR, seed: int = 7250) -> Dict[str, Any]:
    """U12 (yalnız T5 dosyası yoksa): olaysız rastgele kümeler n = 100 / 300, aylar ölçülebilir V1 olaylarının t ayı
    dağılımından (iadeli); yanlış ADAY payı ve +0,05 / +0,10 / +0,20 yakalama (h = 250, eşik 200 bin $)."""
    t7_kapi(); _dosya_log()
    Z = t7_hazirla(); P, K = Z["P"], Z["K"]
    tab = _tablo_oku()
    Ob = tab["O"][tab["O"]["olculebilir"]]
    takv = P["tarih"]
    son = int(np.searchsorted(takv.to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
    aylar = Ob["t"].dt.to_period("M").astype(str).to_numpy()
    gun_ay = pd.Series(np.arange(len(takv)), index=takv.to_period("M").astype(str))
    uygun_gun = {a: g[(g >= C.IA_MIN_GECERLI + 60) & (g + t7_H <= son)].to_numpy() for a, g in gun_ay.groupby(level=0)}
    rng = np.random.default_rng(seed)
    etkiler = (0.05, 0.10, 0.20)
    R: Dict[str, Any] = {"tekrar": tekrar, "h": t7_H, "esik": t7_ESIK, "nler": {},
                         "kaynak": "T7 (U21: T5 dosyası eşik 500 bin $ ve N1 aylarıyla; bu sınama eşik 200 bin $ ve V1 "
                                   "ölçülebilir olay aylarıyla, ek ve ihtiyatlı)"}
    for n in (100, 300):
        kay = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0, "gecerli": 0,
               "yakala": {str(e): {"aday": 0, "aralik": 0} for e in etkiler}, "n_olculen": []}
        t0 = time.time()
        for r in range(tekrar):
            sec_ay = rng.choice(aylar, size=n, replace=True)
            sat = []
            for a in sec_ay:
                g = uygun_gun.get(a)
                if g is None or len(g) == 0:
                    continue
                d = int(rng.choice(g))
                uy = np.nonzero(K["ev"][d] & P["gec"][d + 1])[0]
                if len(uy):
                    sat.append((P["sem"][int(rng.choice(uy))], takv[d]))
            ol = pd.DataFrame(sat, columns=["sembol", "t"]).drop_duplicates()
            s0 = C.ia_satirlar(ol, h=t7_H, esik=t7_ESIK, haric_geri=t7_HARIC_GERI, P=P)
            if len(s0) < 10:
                continue
            kay["gecerli"] += 1; kay["n_olculen"].append(len(s0))
            for yon in ("yukari", "kacinma"):
                ist = C.ia_karar_istatistigi(s0, yon=yon, seed=r)
                if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                    kay[f"yanlis_aday_{yon}"] += 1
                if yon == "yukari" and ist["ci_alt"] > 0:
                    kay["yanlis_aralik_yukari"] += 1
            for e in etkiler:
                s1 = C.ia_satirlar(ol, h=t7_H, esik=t7_ESIK, haric_geri=t7_HARIC_GERI, P=P, ek_getiri=e)
                ist = C.ia_karar_istatistigi(s1, yon="yukari", seed=r)
                if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                    kay["yakala"][str(e)]["aday"] += 1
                if ist["ci_alt"] > 0:
                    kay["yakala"][str(e)]["aralik"] += 1
            if (r + 1) % 50 == 0:
                _log.info("kalibrasyon n=%d: %d / %d (%.0f sn)", n, r + 1, tekrar, time.time() - t0)
        g = max(kay["gecerli"], 1)
        R["nler"][str(n)] = {"gecerli_tekrar": kay["gecerli"], "olculen_n_ortanca": float(np.median(kay["n_olculen"])),
                             "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g,
                             "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g,
                             "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
                             "yakala": {e: {"aday": v["aday"] / g, "aralik": v["aralik"] / g}
                                        for e, v in kay["yakala"].items()},
                             "sure_sn": round(time.time() - t0, 1)}
        _log.info("kalibrasyon n=%d: %s", n, R["nler"][str(n)])
    R["kusur"] = any(v["yanlis_aday_yukari"] > 0.05 for v in R["nler"].values())
    R["not"] = "yanlış ADAY = ia_oneri_karar(min_n=0) 'ADAY' (aralık + ters hücre yok + en büyük 10 hariç işaret + SIRA)"
    _json_yaz(R, t7_KAL_T7)
    return R


# ------------------------------------------------------------------ PL2 (aynı şirket, 250 geçerli bar uzak)
def t7_pl2(s: pd.DataFrame, P, K, haric: pd.DataFrame, h: int = t7_H, tekrar: int = t7_TEKRAR, seed: int = 22,
           B: int = C.IA_B) -> Dict[str, Any]:
    """U10: her ölçülmüş olay için aynı şirket, şirketin bütün V1 olaylarından en az 250 GEÇERLİ bar uzak rastgele gün
    t2 (evrende, t2+1 geçerli, t2 + h <= kesik, havuz maskesinden geçer); eşler cetvel _Havuz ile."""
    takv = P["tarih"].to_numpy("datetime64[ns]")
    T, N = len(takv), len(P["sem"])
    son = int(np.searchsorted(takv, np.datetime64(C.IA_KESIK), side="right") - 1)
    hi, hj, _ = C._satir_esle(P, haric, "t")
    m0 = (hi >= 0) & (hj >= 0); hi, hj = hi[m0], hj[m0]
    gun = np.arange(T)
    sinir = (gun + h <= son) & (gun + 1 < T)
    H = C._Havuz(P, K, gun[sinir], gun[sinir] + h, hi, hj, t7_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    satir_idx = np.full(T, -1); satir_idx[gun[sinir]] = np.arange(sinir.sum())
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]"))
    j = s["sembol"].map(P["j"]).to_numpy().astype(np.int64)
    olay_ngec: Dict[int, np.ndarray] = {}
    for a, b in zip(hi, hj):
        olay_ngec.setdefault(int(b), []).append(int(P["ngec"][a, b]))
    F = np.full((tekrar, len(s)), np.nan)
    rng = np.random.default_rng(seed)
    aday_say = np.zeros(len(s), np.int64)
    aday_list = []
    for k in range(len(s)):
        jj = int(j[k])
        rows = gun[sinir]
        p = satir_idx[rows]
        uy = K["ev"][rows, jj] & P["gec"][rows + 1, jj] & H.maske[p, jj]
        ng = P["ngec"][rows, jj].astype(np.int64)
        for v in olay_ngec.get(jj, []):
            uy &= np.abs(ng - v) >= t7_PL2_UZAK
        aday_list.append(rows[uy]); aday_say[k] = int(uy.sum())
    duz = (3, 2, 1)
    for r in range(tekrar):
        tt = np.array([int(a[rng.integers(len(a))]) if len(a) else -1 for a in aday_list], np.int64)
        ok = tt >= 0
        p = np.where(ok, satir_idx[np.maximum(tt, 0)], 0)
        rr = H.R[p, j]
        eo, en, du, _ = H.es(p, j, rr, duz, C.IA_MIN_ES)
        f = rr - eo
        f[~ok | (du == 0)] = np.nan
        F[r] = f
    kid = C._kume_kimlik(s["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, "yukari", B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        so = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(so > 0, np.nansum(F, axis=0) / np.maximum(so, 1), np.nan)
    dd = s["fark"].to_numpy(float) - pl2_olay
    okd = np.isfinite(dd)
    b = C._boot_ort(dd[okd], kid[okd], B, seed + 9) if okd.any() else np.full(B, np.nan)
    return {"ad": "PL2", "tekrar": tekrar, "uzaklik_gecerli_bar": t7_PL2_UZAK, "ort": float(np.nanmean(F)),
            "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))),
            "gercek_eksi_pl2": float(dd[okd].mean()) if okd.any() else None,
            "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b),
            "olay_pl2_yok": int((~okd).sum()), "aday_gun_ortanca": float(np.median(aday_say)),
            "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"]}


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def _olaylar_ve_haric(tab) -> Tuple[pd.DataFrame, pd.DataFrame]:
    O = tab["O"]
    sut = ["sembol", "t", "cik", "accn", "oran", "nn", "pd", "pay_kaynak", "pay_sonrasi_bolunme", "gun_no"]
    sut += [c for c in ("pf_pd", "pf_kusku") if c in O.columns]
    ol = O[sut].copy()
    return ol, O[["sembol", "t"]].copy()


def t7_plasebo() -> Dict[str, Any]:
    t7_kapi(); _dosya_log()
    yol_test = os.path.join(t7_SCR, "test.json")
    if not os.path.exists(yol_test) or not json.load(open(yol_test, encoding="utf-8")).get("gecti"):
        raise T7Hata("önce `test` komutu geçmeli")
    Z = t7_hazirla(); P, K = Z["P"], Z["K"]
    tab = _tablo_oku()
    ol, haric = _olaylar_ve_haric(tab)
    t0 = time.time()
    s = C.ia_satirlar(ol, h=t7_H, esik=t7_ESIK, haric=haric, haric_geri=t7_HARIC_GERI, P=P)
    pl1 = C.ia_pl1(s, yon="yukari", esik=t7_ESIK, haric=haric, haric_geri=t7_HARIC_GERI, P=P, tekrar=t7_TEKRAR, seed=11)
    _log.info("PL1 %.0f sn: pay %.3f yanlılık %.2f", time.time() - t0, pl1["pay"], pl1["yanlilik"])
    pl2 = t7_pl2(s, P, K, haric)
    _log.info("PL2 %.0f sn: ort %.4f", time.time() - t0, pl2["ort"])
    R = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
         "pl1": {k: pl1[k] for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                     "olay_basi_gecerli")},
         "pl2": {k: pl2[k] for k in ("ort", "pl2_tekrar_ort_sd", "pay_ayni_sirket", "yanlilik_ayni_sirket",
                                     "olay_pl2_yok", "uzaklik_gecerli_bar", "tekrar", "aday_gun_ortanca")}}
    gizli = {k: pl2[k] for k in ("gercek_eksi_pl2", "alt", "ust", "p")}
    pickle.dump({"s250": s}, open(os.path.join(t7_SCR, "satirlar.pkl"), "wb"))
    _json_yaz(R, os.path.join(t7_SCR, "plasebo.json"))
    _json_yaz(gizli, os.path.join(t7_SCR, "pl2_gercek_gizli.json"))
    return R


# ------------------------------------------------------------------ PORTFÖY
def _portfoy(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray, yuva: int = 10) -> float:
    """10 eşit yuva; giriş sırası (giriş günü, öncelik); yuva çıkışı girişten ÖNCE ise boşalır; boş yuva yoksa atla."""
    o = np.lexsort((oncelik, giris))
    bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []
    deger = np.full(yuva, 1.0 / yuva)
    for i in o:
        while dolu and dolu[0][0] < giris[i]:
            _, y = heapq.heappop(dolu); bos.append(y)
        if not bos or not np.isfinite(r[i]):
            continue
        bos.sort(); y = bos.pop(0)
        deger[y] *= (1.0 + r[i])
        heapq.heappush(dolu, (int(cikis[i]), y))
    return float(deger.sum() - 1.0)


def t7_portfoy(s: pd.DataFrame, P, K, haric: pd.DataFrame, tekrar: int = t7_TEKRAR, seed: int = 44) -> Dict[str, Any]:
    """U13: gerçek portföy, 200 rastgele aynı kova portföyü, 200 öncelik karıştırması."""
    takv = P["tarih"].to_numpy("datetime64[ns]")
    T = len(takv)
    i = np.searchsorted(takv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")).astype(np.int64)
    e = np.searchsorted(takv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]")).astype(np.int64)
    j = s["sembol"].map(P["j"]).to_numpy().astype(np.int64)
    hi, hj, _ = C._satir_esle(P, haric, "t")
    m0 = (hi >= 0) & (hj >= 0)
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    H = C._Havuz(P, K, ci, ce, hi[m0], hj[m0], t7_HARIC_GERI, 0, C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD))
    duz = s["kova_duzey"].map({"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}).to_numpy().astype(int)
    giris = i + 1; cikis = e
    once = np.argsort(np.argsort(s["sembol"].to_numpy(), kind="stable"), kind="stable")
    r = s["r"].to_numpy(float)
    gercek = _portfoy(giris, cikis, r, once)
    adaylar = []
    for k in range(len(s)):
        p = pos[k]; d = duz[k]
        kod = H.kod[d][p]
        m = H.maske[p] & (kod == kod[j[k]])
        m[j[k]] = False
        adaylar.append(np.nonzero(m)[0])
    rng = np.random.default_rng(seed)
    rast = []
    for _ in range(tekrar):
        rr = np.array([H.R[pos[k], int(a[rng.integers(len(a))])] if len(a) else np.nan for k, a in enumerate(adaylar)])
        rast.append(_portfoy(giris, cikis, rr, once))
    rng2 = np.random.default_rng(seed + 1)
    kar = [_portfoy(giris, cikis, r, rng2.random(len(s))) for _ in range(tekrar)]
    rast = np.array(rast); kar = np.array(kar)
    return {"olay": gercek, "rastgele_yuzdelik": float(np.mean(rast < gercek)),
            "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "rastgele_ortanca": float(np.median(rast)), "sart_90": bool(np.mean(rast < gercek) > 0.90),
            "karistirma_aralik": [float(np.percentile(kar, 5)), float(np.percentile(kar, 95))],
            "karistirma_ort": float(kar.mean()), "aday_yok_olay": int(sum(len(a) == 0 for a in adaylar))}


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def _ist_ozet(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay",
                                    "ilk10_haric_ort", "ilk10_haric_isaret", "hucre_sayilari", "ters_hucre")}


def t7_kos(zorla: bool = False) -> Dict[str, Any]:
    t7_kapi(); _dosya_log()
    isaret = os.path.join(t7_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T7Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "pl2_gercek_gizli.json", "satirlar.pkl"):
        if not os.path.exists(os.path.join(t7_SCR, f)):
            raise T7Hata(f"önce `plasebo` komutu ({f} yok)")
    kal = t7_kalibrasyon_oku()
    if kal is None:
        raise T7Hata("ufuk 250 kalibrasyonu yok (T5 dosyası ya da `kalibrasyon` komutu)")
    kal7 = None
    if os.path.exists(t7_KAL_T7):
        kal7 = {"kaynak": "T7", "yol": os.path.relpath(t7_KAL_T7, t7_REPO),
                "veri": json.load(open(t7_KAL_T7, encoding="utf-8"))}
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    Z = t7_hazirla(); P, K = Z["P"], Z["K"]
    tab = _tablo_oku()
    ol, haric = _olaylar_ve_haric(tab)
    s = pickle.load(open(os.path.join(t7_SCR, "satirlar.pkl"), "rb"))["s250"]
    PLJ = json.load(open(os.path.join(t7_SCR, "plasebo.json"), encoding="utf-8"))
    GZ = json.load(open(os.path.join(t7_SCR, "pl2_gercek_gizli.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(t7_SCR, "olay_ozet.json"), encoding="utf-8"))
    C.ia_csv_yaz(s, os.path.join(t7_SCR, "olay_V1.csv"))
    kimlik = os.path.join(t7_SCR, "kimlik_V1.csv")
    s[["sembol", "t"]].to_csv(kimlik, index=False)
    ist = C.ia_karar_istatistigi(s, yon="yukari")
    pl1 = PLJ["pl1"]; pl2 = dict(PLJ["pl2"]); pl2.update(GZ)
    mek = C.ia_oneri_karar(ist, pl1, pl2, anlamli=t7_ANLAMLI, min_n=100)
    kal_y = _kal_yanlis(kal["veri"])
    kal7_y = _kal_yanlis(kal7["veri"]) if kal7 else {}
    # U21: T5 dosyası (iş tanımı) VE varsa T7'nin kendi sınaması; biri > %5 ise kusurlu (ihtiyatlı)
    kal_kusur = any(v is not None and v > 0.05 for v in list(kal_y.values()) + list(kal7_y.values()))
    pl1_kusur = not bool(pl1.get("temiz", False))
    if kal_kusur:
        oneri = "ÖLÇÜLEMEDİ (CETVEL KUSURLU: kalibrasyon)"
    elif pl1_kusur:
        oneri = "ÖLÇÜLEMEDİ (CETVEL KUSURLU: PL1)"   # iş tanımı SIRA (5): gerçek sonuç yazılır, karar verilmez
    elif mek["karar"] == "ADAY":
        oneri = "EMARE"            # ön kayıtlı karar tavanı: ADAY yazılmaz
    else:
        oneri = mek["karar"]
    # BİLGİ (karar değil): PL1 şartı dışarıda bırakılsaydı mekanik karar ne olurdu
    mek_bilgi = C.ia_oneri_karar(ist, dict(pl1, temiz=True), pl2, anlamli=t7_ANLAMLI, min_n=100)
    doz = C.ia_doz(s, "oran")
    ot = C.ia_olasilik(ol[["sembol", "t"]], esik=t7_ESIK, ufuk=250, haric=haric, haric_geri=t7_HARIC_GERI, P=P)
    port = t7_portfoy(s, P, K, haric)
    mutlak = {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
              "es_r_ort": float(s["es_ort"].mean()), "es_r_ortanca": float(s["es_ort"].median()),
              "olay_arti_pay": float((s["r"] > 0).mean())}
    kullan = {"olay_ortanca_r_arti": bool(mutlak["olay_r_ortanca"] > 0),
              "olay_ortanca_gt_es_ortanca": bool(mutlak["olay_r_ortanca"] > mutlak["es_r_ortanca"]),
              "portfoy_90": bool(port["sart_90"])}
    # bilgi kolları
    s60 = C.ia_satirlar(ol, h=t7_H_BILGI, esik=t7_ESIK, haric=haric, haric_geri=t7_HARIC_GERI, P=P)
    i60 = C.ia_karar_istatistigi(s60, yon="yukari")
    m_b2 = ~s["pay_sonrasi_bolunme"].astype(bool)
    i_b2 = C.ia_karar_istatistigi(s[m_b2], yon="yukari") if m_b2.sum() >= 10 else {"n": int(m_b2.sum())}
    sB = C.ia_satirlar(ol, h=t7_H, esik=C.IA_ESIK_B, haric=haric, haric_geri=t7_HARIC_GERI, P=P)
    iB = C.ia_karar_istatistigi(sB, yon="yukari") if len(sB) >= 10 else {"n": int(len(sB))}
    m_b4 = s["pay_kaynak"] == "ayni_accn"
    i_b4 = C.ia_karar_istatistigi(s[m_b4], yon="yukari") if m_b4.sum() >= 10 else {"n": int(m_b4.sum())}
    m_b5 = ~s["pf_kusku"].astype(bool)
    i_b5 = C.ia_karar_istatistigi(s[m_b5], yon="yukari") if m_b5.sum() >= 10 else {"n": int(m_b5.sum())}
    ol_h, haric_h = _olaylar_ve_haric({"O": tab["O_ham"]})
    s_h = C.ia_satirlar(ol_h, h=t7_H, esik=t7_ESIK, haric=haric_h, haric_geri=t7_HARIC_GERI, P=P)
    i_b6 = C.ia_karar_istatistigi(s_h, yon="yukari") if len(s_h) >= 10 else {"n": int(len(s_h))}
    kayit = {
        "kod": "V1", "ad": "NET NAKİT > PİYASA DEĞERİ", "yon": "yukari", "ufuk": t7_H, "esik_dv20": t7_ESIK,
        "n": ist["n"], "olay_tekil": OZ["olay_tekil"], "olculebilir": OZ["olculebilir"],
        "sayim": PLJ["sayim"], "hucre_sayilari": ist.get("hucre_sayilari"),
        "fark_ort": ist.get("fark_ort"), "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"),
        "ci_ust": ist.get("ci_ust"), "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"),
        "sira_ort": ist.get("sira_ort"), "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
        "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
        "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
        "sicrama_haric": ist.get("sicrama_haric"),
        "pl1": pl1, "pl2": {k: pl2.get(k) for k in ("ort", "gercek_eksi_pl2", "alt", "ust", "p", "pay_ayni_sirket",
                                                    "yanlilik_ayni_sirket", "olay_pl2_yok", "aday_gun_ortanca")},
        "doz_rho": doz.get("rho"), "doz": doz, "mutlak": mutlak, "olasilik": ot,
        "portfoy": port, "kullanilabilir_sartlari": kullan,
        "kalibrasyon": {"kaynak": kal["kaynak"], "yol": kal["yol"], "yanlis_aday_yukari": kal_y,
                        "t7_kendi": ({"yol": kal7["yol"], "yanlis_aday_yukari": kal7_y,
                                      "yakala": {n: v.get("yakala") for n, v in kal7["veri"].get("nler", {}).items()}}
                                     if kal7 else None),
                        "t5_yakala": {n: v.get("yakala") for n, v in kal["veri"].get("nler", {}).items()},
                        "kusur": kal_kusur},
        "mekanik_karar": mek["karar"], "mekanik_neden": mek["neden"],
        "bilgi_pl1_disarida_mekanik_karar": {"karar": mek_bilgi["karar"], "neden": mek_bilgi["neden"],
                                             "not": "BİLGİ; karar değildir (PL1 iş tanımı şartı)"},
        "oneri_karar": oneri, "karar_tavani": "EMARE (ön kayıt; ADAY yazılmaz)",
        "bilgi": {"B1_h60": _ist_ozet(i60), "B2_pay_sonrasi_bolunme_haric": _ist_ozet(i_b2),
                  "B3_evren_5M": _ist_ozet(iB), "B4_pay_ayni_accn": _ist_ozet(i_b4),
                  "B5_pf_kuskulu_haric": _ist_ozet(i_b5), "B6_duzeltmesiz_ham": _ist_ozet(i_b6),
                  "B1_mutlak": {"olay_r_ort": float(s60["r"].mean()), "olay_r_ortanca": float(s60["r"].median()),
                                "es_r_ort": float(s60["es_ort"].mean())} if len(s60) else None},
    }
    sonuc = {"surum": t7_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
             "on_kayit": ["IZ_ARA2_IS_TANIMI_2026-12-08.md (0abdd56)", "IZ_ARA2_EK1_T7_ON_KAYIT_2026-12-08.md (cf7e9c0)"],
             "h": t7_H, "anlamli": t7_ANLAMLI, "hipotez": [kayit],
             "olay_ozet": {k: OZ.get(k) for k in ("say", "olay_say", "hucre", "olay_tekil", "olculebilir", "kesik_asan",
                                                  "giris_gecersiz", "sembol", "yil_olculebilir",
                                                  "oran_dagilim_olculebilir", "pay_kaynak", "borc_yol",
                                                  "pay_sonrasi_bolunme_olculebilir", "gun_no_ortanca", "gun_no_0_pay")},
             "veri_duzeltme": {k: v for k, v in (OZ.get("veri_duzeltme") or {}).items()
                               if k not in ("U19_ornek", "U18_varsayilan_kalan")},
             "U20_pf": {k: v for k, v in (OZ.get("U20_pf") or {}).items() if k != "kuskulu"},
             "panel_disi": OZ.get("panel_disi"), "frames_saglama": {k: v for k, v in (OZ.get("frames_saglama") or {})
                                                                    .items() if k != "satirlar"}}
    _json_yaz(sonuc, t7_SONUC)
    pickle.dump({"s250": s, "s60": s60}, open(os.path.join(t7_SCR, "satirlar_kos.pkl"), "wb"))
    _log.info("V1 n %d fark %.4f [%.4f; %.4f] mekanik %s öneri %s", ist["n"], ist["fark_ort"], ist["ci_alt"],
              ist["ci_ust"], mek["karar"], oneri)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t7_dogrula() -> Dict[str, Any]:
    S = json.load(open(t7_SONUC, encoding="utf-8"))
    h = S["hipotez"][0]
    d = pd.read_csv(os.path.join(t7_SCR, "olay_V1.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(77)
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
        if isinstance(g, pd.DataFrame):
            g = g.iloc[-1]
        if isinstance(c, pd.DataFrame):
            c = c.iloc[-1]
        giris = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
        r = float(c["Adj Close"]) / giris - 1.0
        rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r, "r_csv": float(x["r"]),
                   "esit": abs(r - float(x["r"])) < 1e-9})
    tab = _tablo_oku()
    haric = tab["O"][["sembol", "t"]]
    es_kont = []
    tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
    for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
        x = tam.iloc[int(k)]
        ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=t7_ESIK, haric=haric, haric_geri=t7_HARIC_GERI)
        rs = []
        for s in ad["aday_k3"]:
            df = veri[s]
            if x["giris_gunu"] not in df.index or x["cikis_gunu"] not in df.index:
                continue
            g = df.loc[x["giris_gunu"]]
            if isinstance(g, pd.DataFrame):
                g = g.iloc[-1]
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
        es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs), "es_n_csv": int(x["es_n"]),
                        "es_ort_ham": float(np.mean(rs)) if rs else None, "es_ort_csv": float(x["es_ort"])})
    R = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["fark"].mean()),
         "ortalama_json": h["fark_ort"], "ortanca_yeniden": float(d["fark"].median()), "ortanca_json": h["fark_medyan"]}
    _json_yaz(R, os.path.join(t7_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t7(_once=_CK_ONCE_T7, _dosya="iz_ara2_t7.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T7", {})
    atla = ("_CK_ONCE_T7", "_CK_KAYIT_T7", "_cakisma_kontrol_t7", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "gzip", "time", "heapq", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t7()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 2 T7: net nakit > piyasa değeri")
    ap.add_argument("komut", choices=["olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": t7_olay, "test": t7_test, "kalibrasyon": t7_kalibrasyon, "plasebo": t7_plasebo, "kos": t7_kos,
             "dogrula": t7_dogrula}[a.komut]
        R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T7Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
