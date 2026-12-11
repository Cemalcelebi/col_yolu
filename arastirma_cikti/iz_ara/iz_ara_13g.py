# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVİR 8 / Y4 — YENİ BÜYÜK ORTAK BİLDİRİMİ (13G)
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK19_YENI_BUYUK_ORTAK_13G_ON_KAYIT_2026-12-08.md, commit b8bb652;
ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md; uygulama ayrıntıları IZ_ARA_13G_KONTROL.md U1-U20).

Soru: bir hissede YENİ bir büyük ortak (bir (sembol, dosyalayıcı öneki) çifti için görülen ilk 13G ailesi dosyası,
ilk-bildirim formunda) göründükten sonraki 60 işlem gününde hisse, aynı gün aynı OYN x MOM60 kovasındaki 13G'siz
eşlerini geçiyor mu (O1: KÜÇÜK önek, < 50 dosya / 3 yıl); etki BÜYÜK önekten (O2) farklı mı?

Önek `g13_`. iz_ara_cetvel.py, iz_ara_ruzgar.py, iz_ara_a3t.py, iz_ara_8k.py, iz_ara_t2.py, iz_ara_kacinma.py,
iz_ara_veri.py DEĞİŞTİRİLMEDEN içe aktarılır; ortak önbellekler yalnız okunur.
SIRA (değişmez): olay (getirisiz) -> test -> plasebo (kalibrasyon + PL1 + PL2) -> kos (bir kez) -> ileri (bir kez).
Komutlar:  python -I iz_ara_13g.py olay | test | plasebo | kos | ileri
"""
from __future__ import annotations

_CK_ONCE_G13 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

g13_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
g13_REPO = os.path.abspath(os.path.join(g13_DIZIN, "..", ".."))
if g13_DIZIN not in sys.path:
    sys.path.insert(0, g13_DIZIN)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_t2 as T2          # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_a3t as A3         # noqa: E402
import iz_ara_ruzgar as RU      # noqa: E402

g13_SURUM = "iz_ara_13g 1.0 (2026-12-08; Devir 8 / Y4)"
g13_SCR = os.path.join(C.IA_SCR, "g13")
g13_KONTROL = os.path.join(g13_DIZIN, "IZ_ARA_13G_KONTROL.md")
g13_SONUC = os.path.join(g13_DIZIN, "iz_ara_13g_sonuc.json")
g13_ILERI2 = os.path.join(g13_DIZIN, "iz_ara_13g_ileri2_liste.csv")
g13_ON_KAYIT = "IZ_ARA_EK19_YENI_BUYUK_ORTAK_13G_ON_KAYIT_2026-12-08.md (b8bb652)"

g13_ILK = ("SC 13G", "SCHEDULE 13G")
g13_DEG = ("SC 13G/A", "SCHEDULE 13G/A")
g13_DV_ESIK = 200_000.0
g13_DV_B = 5_000_000.0
g13_GEC20_MIN = 15
g13_ONEK_ESIK = 50
g13_ONEK_YIL = 3
g13_TEKIL = 20
g13_H = 60
g13_H250 = 250
g13_MIN_ES = 10
g13_HARIC_W = 60
g13_PL2_UZAK = 120
g13_S7_ESIK = 20
g13_BAS, g13_SON = pd.Timestamp("2013-07-01"), pd.Timestamp("2026-05-29")
g13_HUCRE: List[Tuple[str, int, int]] = [("2013-19", 2013, 2019), ("2020-22", 2020, 2022), ("2023-26", 2023, 2026)]
g13_B = 2000
g13_SEED = 20261208
g13_PL_TEKRAR = 200
g13_KAL_TEKRAR = 100
g13_ANLAMLI_UST = 0.03       # (a) HAYIR iken üst uç < +3 puan -> TUTMADI
g13_PL1_YANLILIK = 0.50      # puan
g13_MALIYET = 0.01
g13_ILERI_T = (pd.Timestamp("2026-06-01"), pd.Timestamp("2026-09-08"))
g13_ILERI2_T = (pd.Timestamp("2026-09-09"), pd.Timestamp("2026-12-03"))
g13_ILERI_KESIK = pd.Timestamp("2026-12-04")
g13_TAKVIM_MIN = 500

_log = logging.getLogger("iz_ara_13g")
if not _log.handlers:
    _hr = logging.StreamHandler(sys.stderr)
    _hr.setFormatter(logging.Formatter("%(asctime)s g13 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hr)
    _log.setLevel(logging.INFO)


class G13Hata(RuntimeError):
    """13G ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / YARDIMCI
def g13_kapi() -> None:
    if g13_REPO not in sys.path:
        sys.path.insert(0, g13_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(g13_KONTROL)


def _scr(ad: str) -> str:
    os.makedirs(g13_SCR, exist_ok=True)
    return os.path.join(g13_SCR, ad)


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    gec = yol + ".tmp"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _jok(yol: str) -> Dict[str, Any]:
    if not os.path.exists(yol):
        raise G13Hata(f"gerekli dosya yok: {yol}")
    return json.load(open(yol, encoding="utf-8"))


def _durum(adim: str, **ek) -> None:
    y = _scr("durum.json")
    d = json.load(open(y, encoding="utf-8")) if os.path.exists(y) else {}
    d[adim] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), **ek}
    _jyaz(d, y)


def _son_satir(tarih: pd.DatetimeIndex, kesik) -> int:
    return int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)


def _hucre_ad(gun) -> np.ndarray:
    y = pd.to_datetime(pd.Series(gun)).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in g13_HUCRE:
        out[(y >= a) & (y <= b)] = ad
    return out


def _hucre_no(tarih: pd.DatetimeIndex) -> np.ndarray:
    y = pd.DatetimeIndex(tarih).year.to_numpy()
    out = np.full(len(y), -1, np.int8)
    for k, (_, a, b) in enumerate(g13_HUCRE):
        out[(y >= a) & (y <= b)] = k
    return out


# ------------------------------------------------------------------ 13G TABLOSU (U2-U5; fiyat okumaz)
def g13_sec_tablo(S: pd.DataFrame) -> pd.DataFrame:
    """13G ailesi satırları; önek, ilk-form bayrağı, NY takvim günü; (sembol, kabul_ny, accession) sırası."""
    G = S[S["form"].isin(g13_ILK + g13_DEG)].copy()
    G["onek"] = G["accession"].astype(str).str[:10]
    G["ilk_form"] = G["form"].isin(g13_ILK)
    G["kendi"] = G["onek"].astype(np.int64) == G["cik"].astype(np.int64)
    G["ny_gun"] = pd.to_datetime(G["kabul_ny"]).dt.tz_convert("America/New_York").dt.tz_localize(None) \
        .dt.normalize().astype("datetime64[ns]")
    G = G.sort_values(["sembol", "kabul_ny", "accession"], kind="mergesort").reset_index(drop=True)
    return G


def g13_basvuran(G: pd.DataFrame) -> set:
    """U3 (ii): herhangi bir takvim yılında 20'den çok asıl 13G satırı olan semboller (T2 V5 S7 okuması)."""
    A = G[G["ilk_form"] & G["karar_gunu"].notna()]
    say = A.groupby([A["sembol"], A["karar_gunu"].dt.year]).size()
    return set(say[say > g13_S7_ESIK].index.get_level_values(0))


class g13_Onek:
    """Önek -> (sıralı benzersiz accession NY günleri, accession dizisi). Yalnız sayım (U5)."""

    def __init__(self, G: pd.DataFrame):
        a = G.groupby("accession", sort=False).agg(onek=("onek", "first"), gun=("ny_gun", "min")).reset_index()
        a = a.sort_values(["onek", "gun", "accession"], kind="mergesort")
        self.d: Dict[str, Tuple[np.ndarray, np.ndarray]] = {}
        for o, g in a.groupby("onek", sort=False):
            self.d[o] = (g["gun"].to_numpy("datetime64[ns]"), g["accession"].to_numpy())
        self.acc_gun = dict(zip(a["accession"], a["gun"].to_numpy("datetime64[ns]")))

    def buyukluk(self, onek: np.ndarray, gun: np.ndarray, acc: np.ndarray, sizinti: bool = False) -> np.ndarray:
        """[gun - 3 yıl, gun) aralığındaki benzersiz accession sayısı (olayın kendi accession'ı hariç).
        sizinti=True: bütün dönem toplamı (kesme testindeki bilerek sızıntılı kopya)."""
        out = np.zeros(len(onek), np.int64)
        gun = pd.to_datetime(pd.Series(gun)).to_numpy("datetime64[ns]")
        alt = (pd.to_datetime(pd.Series(gun)) - pd.DateOffset(years=g13_ONEK_YIL)).to_numpy("datetime64[ns]")
        for k in range(len(onek)):
            g, ac = self.d.get(onek[k], (np.array([], "datetime64[ns]"), np.array([], object)))
            if sizinti:
                out[k] = len(g); continue
            lo = int(np.searchsorted(g, alt[k], side="left")); hi = int(np.searchsorted(g, gun[k], side="left"))
            n = hi - lo
            ag = self.acc_gun.get(acc[k])
            if ag is not None and alt[k] <= ag < gun[k]:
                n -= 1
            out[k] = n
        return out


def g13_ham_olay(G: pd.DataFrame, jmap: Dict[str, int], bas=g13_BAS, son=g13_SON, alan: str = "filingDate",
                 karar: str = "karar_gunu") -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """U3-U5: yeni ortak olayları (EVREN öncesi). alan: dönem süzgecinin sütunu (ana: filingDate; ileri: bilgi günü)."""
    say: Dict[str, Any] = {"13g_satir": int(len(G)), "13g_sembol": int(G["sembol"].nunique())}
    Gp = G[G["sembol"].isin(jmap.keys())]
    ilk = Gp.groupby(["sembol", "onek"], sort=False).cumcount().to_numpy() == 0
    F = Gp[ilk].copy()
    say["cift"] = int(len(F))
    F = F[F["ilk_form"]]
    say["cift_ilk_form"] = int(len(F))
    if alan == "bilgi":
        F = F[F[karar].notna()]
        F = F[(F[karar] >= bas) & (F[karar] <= son)]
    else:
        F = F[(F["filingDate"] >= bas) & (F["filingDate"] <= son)]
    say["donem_ici"] = int(len(F))
    say["kendi_onek_cikan"] = int(F["kendi"].sum())
    F = F[~F["kendi"]]
    bv = g13_basvuran(G)
    say["basvuran_sembol"] = int(len(bv)); say["basvuran_ornek"] = sorted(bv)[:40]
    dus = F["sembol"].isin(bv)
    say["basvuran_cikan_olay"] = int(dus.sum())
    F = F[~dus]
    say["bilgi_gunu_yok"] = int(F[karar].isna().sum())
    F = F[F[karar].notna()].copy()
    F["bilgi_gunu"] = F[karar].astype("datetime64[ns]")
    say["ham_olay"] = int(len(F))
    return F.reset_index(drop=True), say


# ------------------------------------------------------------------ ÇEKİRDEK (U6, U7, U9, U10; saf dizi işlevi)
def g13_cekirdek(ACf: np.ndarray, AO: np.ndarray, gec: np.ndarray, dv20: np.ndarray, oyn60: np.ndarray,
                 mom60: np.ndarray, r13: np.ndarray, j13: np.ndarray, son: int) -> Dict[str, Any]:
    """Evren, kova, eş havuzu (getiri okumaz; yalnız r60 penceresinin geçerliliği)."""
    T, N = ACf.shape
    t0 = time.time()
    gcs = np.cumsum(gec, axis=0, dtype=np.int32)
    g20 = gcs.copy(); g20[20:] -= gcs[:-20]
    with np.errstate(invalid="ignore"):
        EV = (dv20 >= g13_DV_ESIK) & (g20 >= g13_GEC20_MIN) & np.isfinite(oyn60) & np.isfinite(mom60) & np.isfinite(ACf)
    OYNq = C._kesit_dilim(oyn60, EV, 5)
    MOMq = C._kesit_dilim(mom60, EV, 3)
    kova = np.where(EV, OYNq.astype(np.int16) * 3 + MOMq, -1).astype(np.int8)
    d = np.arange(T)
    val = np.zeros((T, N), bool)
    okd = (d + g13_H <= son) & (d + 1 < T)
    with np.errstate(invalid="ignore"):
        val[okd] = gec[d[okd] + 1] & np.isfinite(ACf[d[okd] + g13_H]) & np.isfinite(AO[d[okd] + 1]) \
            & (AO[d[okd] + 1] > 0)
    W13 = A3.a3_pencere_matris(T, N, r13.astype(np.int64), j13.astype(np.int64), g13_HARIC_W)
    POOL = EV & ~W13 & (kova >= 0) & val
    Cn = np.zeros((T, 15), np.int32)
    for q in range(15):
        Cn[:, q] = (POOL & (kova == q)).sum(1)
    _log.info("çekirdek %.1f sn", time.time() - t0)
    return {"EV": EV, "g20": g20, "OYNq": OYNq, "MOMq": MOMq, "kova": kova, "val": val, "W13": W13, "POOL": POOL,
            "Cn": Cn, "son": son}


def g13_satir13(G: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int], karar: str = "karar_gunu"
                ) -> Tuple[np.ndarray, np.ndarray]:
    """13G ailesi dosyalarının bilgi günü satırları (takvimde olanlar)."""
    X = G[G["sembol"].isin(jmap.keys()) & G[karar].notna()]
    tak = tarih.to_numpy("datetime64[ns]")
    kg = X[karar].to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, kg, side="left")
    ok = r < len(tak)
    ok[ok] &= tak[r[ok]] == kg[ok]
    return r[ok].astype(np.int64), X["sembol"].map(jmap).to_numpy(np.int64)[ok]


def g13_olaylar(F: pd.DataFrame, M: Dict[str, Any], tarih: pd.DatetimeIndex, jmap: Dict[str, int],
                ob: np.ndarray, grup: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """grup 'O1' (önek < 50) / 'O2' (>= 50): EVREN -> tekil (20) -> ölçülebilirlik (getiri okumaz)."""
    m = (ob < g13_ONEK_ESIK) if grup == "O1" else (ob >= g13_ONEK_ESIK)
    X = F[m].copy(); X["onek_buy"] = ob[m]
    tak = tarih.to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, X["bilgi_gunu"].to_numpy("datetime64[ns]"), side="left")
    ok = (r < len(tak))
    ok[ok] &= tak[r[ok]] == X["bilgi_gunu"].to_numpy("datetime64[ns]")[ok]
    say: Dict[str, Any] = {"grup_ham": int(len(X)), "takvimde_yok": int((~ok).sum())}
    X = X[ok].copy(); X["satir"] = r[ok].astype(np.int64); X["j"] = X["sembol"].map(jmap).astype(np.int64)
    ev = M["EV"][X["satir"].to_numpy(), X["j"].to_numpy()]
    say["evren_disi"] = int((~ev).sum())
    X = X[ev].sort_values(["sembol", "satir", "kabul_ny", "accession"], kind="mergesort").reset_index(drop=True)
    say["evrende"] = int(len(X))
    X = T2.t2_tekil(X, g13_TEKIL)
    say["tekil"] = int(len(X))
    rr = X["satir"].to_numpy(); jj = X["j"].to_numpy()
    T = len(tarih)
    X["t"] = tarih[rr]
    X["giris_gunu"] = tarih[np.minimum(rr + 1, T - 1)]
    X["kova"] = M["kova"][rr, jj]
    X["es_n"] = np.where(X["kova"] >= 0, M["Cn"][rr, np.maximum(X["kova"].to_numpy(), 0)], 0)
    X["val"] = M["val"][rr, jj]
    X["hucre"] = _hucre_ad(X["giris_gunu"])
    olc = X["val"].to_numpy() & (X["kova"].to_numpy() >= 0) & (X["es_n"].to_numpy() >= g13_MIN_ES)
    say["giris_ya_da_pencere_gecersiz"] = int((~X["val"]).sum())
    say["kova_yok"] = int((X["val"] & (X["kova"] < 0)).sum())
    say["es_az"] = int((X["val"] & (X["kova"] >= 0) & (X["es_n"] < g13_MIN_ES)).sum())
    X["olculur"] = olc
    say["olculur"] = int(olc.sum())
    say["hucre"] = {h: int(((X["hucre"] == h) & olc).sum()) for h, _, _ in g13_HUCRE}
    say["sirket"] = int(X.loc[olc, "sembol"].nunique())
    return X, say


def g13_es_toplam(R: np.ndarray, M: Dict[str, Any]) -> np.ndarray:
    T = R.shape[0]
    Sm = np.zeros((T, 15))
    Rz = np.where(M["POOL"], np.nan_to_num(R), 0.0)
    for q in range(15):
        Sm[:, q] = np.where(M["kova"] == q, Rz, 0.0).sum(1)
    return Sm


def g13_satirlar(D: pd.DataFrame, M: Dict[str, Any], R: np.ndarray, Sm: np.ndarray, AO: np.ndarray) -> pd.DataFrame:
    s = D[D["olculur"]].reset_index(drop=True).copy()
    if len(s) == 0:
        for c in ("giris", "r", "es_ort", "fark", "sira", "es_medyan"):
            s[c] = []
        return s
    r = s["satir"].to_numpy(); j = s["j"].to_numpy(); q = s["kova"].to_numpy().astype(np.int64)
    s["giris"] = AO[r + 1, j]
    s["r"] = R[r, j]
    s["es_ort"] = Sm[r, q] / M["Cn"][r, q]
    s["fark"] = s["r"] - s["es_ort"]
    sira = np.full(len(s), np.nan); esmed = np.full(len(s), np.nan)
    for k in range(len(s)):
        m = M["POOL"][r[k]] & (M["kova"][r[k]] == q[k])
        x = R[r[k], m]
        sira[k] = (np.sum(x < s["r"].iat[k]) + 0.5 * np.sum(x == s["r"].iat[k])) / len(x) - 0.5
        esmed[k] = float(np.median(x))
    s["sira"] = sira; s["es_medyan"] = esmed
    return s


# ------------------------------------------------------------------ VERİ
_G13_ONB: Dict[str, Any] = {}


def g13_veri() -> Dict[str, Any]:
    if "V" in _G13_ONB:
        return _G13_ONB["V"]
    P = C.ia_panel_yukle()
    S = A3.a3_sec_oku()
    G = g13_sec_tablo(S)
    son = _son_satir(P["tarih"], C.IA_KESIK)
    r13, j13 = g13_satir13(G, P["tarih"], P["j"])
    V = {"P": P, "S": S, "G": G, "son": son, "r13": r13, "j13": j13, "OB": g13_Onek(G)}
    _G13_ONB["V"] = V
    return V


def g13_cek(V: Dict[str, Any]) -> Dict[str, Any]:
    if "M" in _G13_ONB:
        return _G13_ONB["M"]
    P = V["P"]
    M = g13_cekirdek(P["ACf"], P["AO"], P["gec"], P["dv20"], P["oyn60"], P["mom60"], V["r13"], V["j13"], V["son"])
    _G13_ONB["M"] = M
    return M


def g13_olay_kur(V, M, bas=g13_BAS, son=g13_SON, alan="filingDate", sizinti: bool = False
                 ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any], pd.DataFrame]:
    P = V["P"]
    F, say = g13_ham_olay(V["G"], P["j"], bas, son, alan)
    ob = V["OB"].buyukluk(F["onek"].to_numpy(), F["bilgi_gunu"].to_numpy("datetime64[ns]"),
                          F["accession"].to_numpy(), sizinti=sizinti)
    F = F.copy(); F["onek_buy"] = ob
    say["ham_O1"] = int((ob < g13_ONEK_ESIK).sum()); say["ham_O2"] = int((ob >= g13_ONEK_ESIK).sum())
    D = {}
    for g in ("O1", "O2"):
        D[g], say[g] = g13_olaylar(F, M, P["tarih"], P["j"], ob, g)
    return D, say, F


# ------------------------------------------------------------------ İSTATİSTİK
def _boot(f: np.ndarray, gun, seed: int = g13_SEED) -> Tuple[np.ndarray, int]:
    kid = C._kume_kimlik(pd.Series(pd.to_datetime(pd.Series(gun))).reset_index(drop=True), "ay")
    return C._boot_ort(f, kid, g13_B, seed), int(kid.max() + 1) if len(kid) else 0


def g13_ist(s: pd.DataFrame, deger: str = "fark", seed: int = g13_SEED, hucre: bool = True) -> Dict[str, Any]:
    v = s[np.isfinite(s[deger].astype(float).to_numpy())].reset_index(drop=True)
    n = len(v)
    if n == 0:
        return {"n": 0}
    f = v[deger].to_numpy(float)
    b, K = _boot(f, v["giris_gunu"], seed)
    R: Dict[str, Any] = {"n": n, "ort": float(f.mean()), "medyan": float(np.median(f)),
                         "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)),
                         "p": C._p_iki(b), "kume": K, "se": float(np.nanstd(b))}
    if deger == "fark":
        o = np.argsort(-f)
        top = o[:min(10, n)]
        R["ilk10_pay"] = float(f[top].sum() / f.sum()) if f.sum() != 0 else None
        kal = np.delete(f, top)
        R["ilk10_haric_ort"] = float(kal.mean()) if len(kal) else None
        R["ilk10_haric_isaret"] = int(np.sign(kal.mean())) if len(kal) else None
    if hucre:
        H = {}; ters = []
        for ad, _, _ in g13_HUCRE:
            m = (v["hucre"] == ad).to_numpy()
            if m.sum() == 0:
                H[ad] = {"n": 0}; continue
            bb, _ = _boot(f[m], v["giris_gunu"][m], seed + 1)
            h = {"n": int(m.sum()), "ort": float(f[m].mean()), "medyan": float(np.median(f[m])),
                 "alt": float(np.nanpercentile(bb, 2.5)), "ust": float(np.nanpercentile(bb, 97.5)),
                 "se": float(np.nanstd(bb))}
            H[ad] = h
            if h["n"] >= 30 and h["ust"] < 0:
                ters.append(ad)
        R["hucreler"] = H; R["ters_hucre"] = ters
        Hz = {k: x for k, x in H.items() if x.get("n", 0) >= 30}
        if len(Hz) >= 2:
            hi = max(Hz, key=lambda k: Hz[k]["ort"]); lo = min(Hz, key=lambda k: Hz[k]["ort"])
            z = (Hz[hi]["ort"] - Hz[lo]["ort"]) / np.sqrt(Hz[hi]["se"] ** 2 + Hz[lo]["se"] ** 2)
            R["donemsel"] = {"z": float(z), "en_yuksek": hi, "en_dusuk": lo, "donemsel": bool(z >= 1.96)}
    return R


def _kisa(i: Dict[str, Any]) -> Dict[str, Any]:
    return {k: i.get(k) for k in ("n", "ort", "medyan", "alt", "ust", "p")}


def g13_kirp(s: pd.DataFrame) -> pd.DataFrame:
    lo, hi = np.percentile(s["fark"], [1, 99])
    return s[(s["fark"] >= lo) & (s["fark"] <= hi)]


# ------------------------------------------------------------------ KONTROL HAVUZU (PL1, PL2, kalibrasyon)
def g13_kontrol_havuzu(M: Dict[str, Any], R: np.ndarray, Sm: np.ndarray, tarih: pd.DatetimeIndex
                       ) -> Dict[str, np.ndarray]:
    """Havuzdaki hisse-günlerin kendisi hariç kova eşlerine göre FARK'ı (kendisi çıkınca >= 10 eş)."""
    q = M["kova"]
    qq = np.where(q >= 0, q, 0).astype(np.int64)
    rows = np.arange(R.shape[0])[:, None]
    cn = M["Cn"][rows, qq] - 1
    Pm = M["POOL"] & (cn >= g13_MIN_ES)
    d, j = np.nonzero(Pm)
    r = R[d, j]
    es = (Sm[d, qq[d, j]] - r) / cn[d, j]
    T = R.shape[0]
    hno = _hucre_no(tarih[np.minimum(d + 1, T - 1)])
    return {"d": d.astype(np.int64), "j": j.astype(np.int64), "cf": r - es, "hno": hno,
            "bas": np.searchsorted(d, np.arange(T + 1), "left")}


def g13_13g_satirlari_tam(G: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int]) -> Dict[int, np.ndarray]:
    """PL2 uzaklığı için: her şirketin bütün 13G ailesi dosyalarının panel satırı (bilgi günü; panelden önceki 2012
    dosyaları ilk panel gününe olan iş günü sayısıyla eksi satır)."""
    X = G[G["sembol"].isin(jmap.keys())]
    tak = tarih.to_numpy("datetime64[ns]")
    gun = np.where(X["karar_gunu"].notna(), X["karar_gunu"].to_numpy("datetime64[ns]"),
                   X["filingDate"].to_numpy("datetime64[ns]"))
    r = np.searchsorted(tak, gun, side="left").astype(np.int64)
    once = gun < tak[0]
    if once.any():
        r[once] = -np.busday_count(gun[once].astype("datetime64[D]"), tak[0].astype("datetime64[D]"))
    j = X["sembol"].map(jmap).to_numpy(np.int64)
    out: Dict[int, np.ndarray] = {}
    for jj, rr in pd.Series(r).groupby(j):
        out[int(jj)] = np.sort(rr.to_numpy(np.int64))
    return out


def g13_pl2_cek(H: Dict[str, np.ndarray], ol_j: np.ndarray, ol_hno: np.ndarray, sat13: Dict[int, np.ndarray],
                tekrar: int = g13_PL_TEKRAR, seed: int = 32) -> Dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    o = np.lexsort((H["d"], H["hno"], H["j"]))
    hj, hh, hd, hc = H["j"][o], H["hno"][o], H["d"][o], H["cf"][o]
    key = hj * 8 + hh.astype(np.int64)
    ku, kb = np.unique(key, return_index=True)
    ke = np.append(kb[1:], len(key))
    gm = {int(k): (int(a), int(b)) for k, a, b in zip(ku, kb, ke)}
    pl = np.full(len(ol_j), np.nan); uy = np.zeros(len(ol_j), np.int64)
    for i in range(len(ol_j)):
        g = gm.get(int(ol_j[i]) * 8 + int(ol_hno[i]))
        if g is None:
            continue
        a, b = g
        dd = hd[a:b]
        s13 = sat13.get(int(ol_j[i]), np.array([], np.int64))
        if len(s13):
            k = np.searchsorted(s13, dd)
            sol = np.where(k > 0, dd - s13[np.maximum(k - 1, 0)], 10 ** 6)
            sag = np.where(k < len(s13), s13[np.minimum(k, len(s13) - 1)] - dd, 10 ** 6)
            uzak = np.minimum(np.abs(sol), np.abs(sag)) >= g13_PL2_UZAK
        else:
            uzak = np.ones(len(dd), bool)
        idx = np.nonzero(uzak)[0]
        uy[i] = len(idx)
        if len(idx) == 0:
            continue
        u = idx[rng.integers(len(idx), size=tekrar)]
        pl[i] = float(hc[a + u].mean())
    return {"pl2": pl, "uygun": uy}


# ------------------------------------------------------------------ BAĞIMSIZ ÜYELİK (kesme testi)
def _bag_fiyat(ACf, gec, DV, d: int, jj: int) -> Dict[str, Any]:
    """Fiyat verisi d satırında fiziksel kesilir; EVREN / OYN / MOM60 yazılı tanımdan bağımsız kurulur."""
    A_ = ACf[:d + 1]; g_ = gec[:d + 1]; DV_ = DV[:d + 1]
    N = A_.shape[1]
    w = DV_[max(0, d - 19):d + 1]
    n = np.isfinite(w).sum(0)
    with np.errstate(all="ignore"):
        m = np.nanmedian(np.where(np.isfinite(w), w, np.nan), axis=0)
    dv20 = np.where(n >= 15, m, np.nan)
    a = A_[max(0, d - 60):d + 1]
    with np.errstate(all="ignore"):
        lr = np.log(a[1:] / a[:-1])
        nn = np.isfinite(lr).sum(0)
        sd = np.nanstd(lr, axis=0, ddof=1)
    oyn = np.where(nn >= 40, sd, np.nan)
    with np.errstate(all="ignore"):
        mom = A_[d] / A_[d - 60] - 1.0 if d >= 60 else np.full(N, np.nan)
    g20 = g_[max(0, d - 19):d + 1].sum(0)
    with np.errstate(invalid="ignore"):
        ev = (dv20 >= 200_000.0) & (g20 >= 15) & np.isfinite(oyn) & np.isfinite(mom) & np.isfinite(A_[d])

    def dilim(x, msk, k, j):
        if not msk[j]:
            return -1
        idx = np.nonzero(msk)[0]
        v = x[idx]
        rank = int(np.sum(v < x[j]) + np.sum((v == x[j]) & (idx < j)))
        return int(min(np.floor(rank * k / len(idx)), k - 1))
    return {"ev": bool(ev[jj]), "oyn": dilim(oyn, ev, 5, jj), "mom": dilim(mom, ev, 3, jj)}


def _bag_sec(Sraw: pd.DataFrame, sembol: str, accession: str, t: pd.Timestamp) -> Dict[str, Any]:
    """SEC tablosu bilgi günü t'de kesilir (kabul NY t 16:00'dan sonra olanlar silinir); ilk-lik ve önek
    büyüklüğü bağımsız kısa kodla."""
    X = Sraw[Sraw["form"].str.contains("13G", regex=False)].copy()
    k = pd.to_datetime(X["kabul_ny"]).dt.tz_convert("America/New_York").dt.tz_localize(None)
    X = X[k < (t + pd.Timedelta(hours=16))].copy()
    X["gun"] = k[k < (t + pd.Timedelta(hours=16))].dt.normalize()
    on = accession[:10]
    Y = X[(X["sembol"] == sembol) & (X["accession"].str[:10] == on)].sort_values(["kabul_ny", "accession"])
    ilk_mi = bool(len(Y) and Y["accession"].iloc[0] == accession and Y["form"].iloc[0] in g13_ILK)
    Z = X[X["accession"].str[:10] == on].groupby("accession")["gun"].min()
    Z = Z[(Z >= t - pd.DateOffset(years=3)) & (Z < t) & (Z.index != accession)]
    return {"ilk": ilk_mi, "onek_buy": int(len(Z))}


def _kesme(V, M, D: Dict[str, pd.DataFrame], n: int = 300, seed: int = 48) -> Dict[str, Any]:
    P = V["P"]
    hep = pd.concat([D["O1"].assign(grup="O1"), D["O2"].assign(grup="O2")], ignore_index=True)
    rng = np.random.default_rng(seed)
    sec = hep.iloc[np.sort(rng.choice(len(hep), size=min(n, len(hep)), replace=False))]
    Ssub = V["S"][V["S"]["sembol"].isin(set(sec["sembol"]))]
    Sall13 = V["S"][V["S"]["form"].str.contains("13G", regex=False)]
    siz = V["OB"].buyukluk(sec["onek"].to_numpy(), sec["bilgi_gunu"].to_numpy("datetime64[ns]"),
                           sec["accession"].to_numpy(), sizinti=True)
    fark = 0; fark_siz = 0; grup_siz = 0; ayr = []
    for k, (_, x) in enumerate(sec.iterrows()):
        d, j = int(x["satir"]), int(x["j"])
        bf = _bag_fiyat(P["ACf"], P["gec"], P["DV"], d, j)
        t = pd.Timestamp(x["bilgi_gunu"])
        # önek büyüklüğü bütün panel şirketlerinin dosyalarından sayılır; ilk-lik yalnız o sembolde
        bs = _bag_sec(pd.concat([Ssub[Ssub["sembol"] == x["sembol"]],
                                 Sall13[Sall13["accession"].str[:10] == x["onek"]]]).drop_duplicates(
                                     subset=["sembol", "accession"]), x["sembol"], x["accession"], t)
        tam = {"ev": bool(M["EV"][d, j]), "oyn": int(M["OYNq"][d, j]), "mom": int(M["MOMq"][d, j]),
               "ilk": True, "onek_buy": int(x["onek_buy"])}
        bag = {**bf, **bs}
        if tam != bag:
            fark += 1
            if len(ayr) < 10:
                ayr.append({"sembol": x["sembol"], "t": str(t.date()), "tam": tam, "bagimsiz": bag})
        g_bag = "O1" if bs["onek_buy"] < g13_ONEK_ESIK else "O2"
        g_siz = "O1" if siz[k] < g13_ONEK_ESIK else "O2"
        if siz[k] != bs["onek_buy"]:
            fark_siz += 1
        grup_siz += int(g_siz != g_bag)
    return {"n": int(len(sec)), "fark": fark, "ornek": ayr, "sizintili_fark_buyukluk": fark_siz,
            "sizintili_fark_grup": grup_siz, "gecti": bool(fark == 0 and fark_siz > 0)}


# ------------------------------------------------------------------ SENTETİK (yapay panel)
def _sentetik(etki: float, seed: int = 7) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    T, N = 900, 400
    lr = rng.normal(0, 0.02, (T, N))
    ACf = 20 * np.exp(np.cumsum(lr, 0))
    AO = ACf * np.exp(rng.normal(0, 0.003, (T, N)))
    gec = np.ones((T, N), bool)
    dv20 = np.full((T, N), 1e6)
    oyn60 = pd.DataFrame(np.vstack([np.full((1, N), np.nan), np.diff(np.log(ACf), axis=0)])).rolling(
        60, min_periods=40).std().to_numpy()
    mom60 = np.full((T, N), np.nan); mom60[60:] = ACf[60:] / ACf[:-60] - 1
    ne = 1500
    e_r = rng.integers(100, T - 70, ne); e_j = rng.integers(0, N, ne)
    M = g13_cekirdek(ACf, AO, gec, dv20, oyn60, mom60, e_r, e_j, T - 1)
    R = RU.ru_getiri(ACf, AO, g13_H, T - 1)
    tarih = pd.bdate_range("2014-01-01", periods=T)
    F = pd.DataFrame({"sembol": [f"S{j}" for j in e_j], "bilgi_gunu": tarih[e_r], "kabul_ny": e_r, "accession": "x",
                      "onek": "0000000001"})
    jm = {f"S{j}": j for j in range(N)}
    D, say = g13_olaylar(F, M, tarih, jm, np.zeros(ne, np.int64), "O1")
    olc = D[D["olculur"]]
    Rm = R.copy()
    Rm[olc["satir"].to_numpy(), olc["j"].to_numpy()] += etki
    Sm = g13_es_toplam(Rm, M)
    s = g13_satirlar(D, M, Rm, Sm, AO)
    ist = g13_ist(s, "fark", hucre=False)
    # gelecek değişmezliği: olaylardan sonra fiyatlar değişince olay / kova değişmiyor
    cut = 500
    ACf2 = ACf.copy(); ACf2[cut + 1:] *= np.exp(rng.normal(0, 0.05, (T - cut - 1, N)))
    oyn2 = pd.DataFrame(np.vstack([np.full((1, N), np.nan), np.diff(np.log(ACf2), axis=0)])).rolling(
        60, min_periods=40).std().to_numpy()
    mom2 = np.full((T, N), np.nan); mom2[60:] = ACf2[60:] / ACf2[:-60] - 1
    M2 = g13_cekirdek(ACf2, AO, gec, dv20, oyn2, mom2, e_r, e_j, T - 1)
    D2, _ = g13_olaylar(F, M2, tarih, jm, np.zeros(ne, np.int64), "O1")
    a = D[D["satir"] <= cut][["sembol", "satir", "kova"]].reset_index(drop=True)
    b = D2[D2["satir"] <= cut][["sembol", "satir", "kova"]].reset_index(drop=True)
    degismez = bool(a.equals(b) and np.array_equal(M["kova"][:cut + 1], M2["kova"][:cut + 1]))
    return {"etki": etki, "n": ist["n"], "ort": ist.get("ort"), "alt": ist.get("alt"), "ust": ist.get("ust"),
            "olay_sayim": say, "gelecek_degismez": degismez}


# ------------------------------------------------------------------ BİLİNEN CEVAP (bağımsız kısa kod)
def _bilinen(V, D: Dict[str, pd.DataFrame], n: int = 5, seed: int = 5) -> Dict[str, Any]:
    S = V["S"]
    X = S[S["form"].isin(["SC 13G", "SCHEDULE 13G", "SC 13G/A", "SCHEDULE 13G/A"])].copy()
    X["p"] = X["accession"].str[:10]
    X["gun"] = pd.to_datetime(X["kabul_ny"]).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    hep = pd.concat([D["O1"], D["O2"]], ignore_index=True)
    rng = np.random.default_rng(seed)
    sec = hep.iloc[rng.choice(len(hep), size=min(n, len(hep)), replace=False)]
    out = []; gecti = True
    for _, x in sec.iterrows():
        Y = X[(X["sembol"] == x["sembol"]) & (X["p"] == x["onek"])].sort_values(["kabul_ny", "accession"])
        ilk = Y.iloc[0]
        t = pd.Timestamp(x["bilgi_gunu"])
        Z = X[(X["p"] == x["onek"]) & (X["gun"] < t) & (X["gun"] >= t - pd.DateOffset(years=3))
              & (X["accession"] != x["accession"])]["accession"].nunique()
        es = bool(ilk["accession"] == x["accession"] and ilk["form"] in ("SC 13G", "SCHEDULE 13G")
                  and pd.Timestamp(ilk["karar_gunu"]) == t and int(Z) == int(x["onek_buy"]))
        gecti &= es
        out.append({"sembol": x["sembol"], "onek": x["onek"], "ilk_dosya": str(pd.Timestamp(ilk["filingDate"]).date()),
                    "ilk_form": ilk["form"], "bilgi_gunu": str(t.date()), "onek_buy_bagimsiz": int(Z),
                    "onek_buy_kod": int(x["onek_buy"]), "esit": es})
    return {"gecti": bool(gecti), "ornek": out}


# ------------------------------------------------------------------ KOMUT: olay (yalnız sayılar)
def g13_olay_komut() -> Dict[str, Any]:
    g13_kapi()
    V = g13_veri(); M = g13_cek(V); P = V["P"]
    D, say, F = g13_olay_kur(V, M)
    R: Dict[str, Any] = {"surum": g13_SURUM, "sayim": say}
    for g in ("O1", "O2"):
        D[g].to_pickle(_scr(f"olay_{g}.pkl"))
    kim = []
    for g in ("O1", "O2"):
        for s_, t_, a_, o_ in zip(D[g]["sembol"], D[g]["bilgi_gunu"], D[g]["accession"], D[g]["olculur"]):
            kim.append((g, s_, str(pd.Timestamp(t_).date()), a_, bool(o_)))
    pd.DataFrame(kim, columns=["grup", "sembol", "bilgi_gunu", "accession", "olculur"]).to_csv(
        _scr("olay_kimlik.csv"), index=False)
    ic = (P["tarih"] >= g13_BAS) & (P["tarih"] <= g13_SON)
    R["gun_basi"] = {"evren_ortanca": float(np.median(M["EV"][ic].sum(1))),
                     "havuz_ortanca": float(np.median(M["POOL"][ic].sum(1))),
                     "13g_pencere_ortanca": float(np.median((M["W13"] & M["EV"])[ic].sum(1)))}
    R["onek_buy_dagilim_ham"] = {"0": int((F["onek_buy"] == 0).sum()),
                                 "1-9": int(((F["onek_buy"] >= 1) & (F["onek_buy"] <= 9)).sum()),
                                 "10-49": int(((F["onek_buy"] >= 10) & (F["onek_buy"] <= 49)).sum()),
                                 "50+": int((F["onek_buy"] >= 50).sum())}
    _jyaz(R, _scr("olay_ozet.json"))
    _durum("olay", O1=say["O1"]["olculur"], O2=say["O2"]["olculur"])
    return R


def _olay_oku() -> Dict[str, pd.DataFrame]:
    out = {}
    for g in ("O1", "O2"):
        y = _scr(f"olay_{g}.pkl")
        if not os.path.exists(y):
            raise G13Hata("önce `olay` koşulmalı")
        out[g] = pd.read_pickle(y)
    return out


# ------------------------------------------------------------------ KOMUT: test
def g13_test_komut() -> Dict[str, Any]:
    g13_kapi()
    D = _olay_oku()
    R: Dict[str, Any] = {"surum": g13_SURUM}
    R["sentetik_pozitif"] = _sentetik(0.03)
    R["sentetik_bos"] = _sentetik(0.0)
    sp, sb = R["sentetik_pozitif"], R["sentetik_bos"]
    R["sentetik_gecti"] = bool(sp["n"] >= 30 and sp["alt"] > 0 and abs(sp["ort"] - 0.03) < 0.01
                               and abs(sb["ort"]) < 0.01 and sp["gelecek_degismez"])
    V = g13_veri(); M = g13_cek(V)
    R["kesme"] = _kesme(V, M, D)
    R["bilinen"] = _bilinen(V, D)
    R["gecti"] = bool(R["sentetik_gecti"] and R["kesme"]["gecti"] and R["bilinen"]["gecti"])
    _jyaz(R, _scr("test.json"))
    _durum("test", gecti=R["gecti"])
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (kalibrasyon + PL1 + PL2)
def g13_plasebo_komut() -> Dict[str, Any]:
    g13_kapi()
    if not _jok(_scr("test.json")).get("gecti"):
        raise G13Hata("test geçmeden plasebo koşmaz")
    V = g13_veri(); M = g13_cek(V); P = V["P"]
    D = _olay_oku()["O1"]
    s = D[D["olculur"]].reset_index(drop=True)
    R60 = RU.ru_getiri(P["ACf"], P["AO"], g13_H, V["son"])
    Sm = g13_es_toplam(R60, M)
    H = g13_kontrol_havuzu(M, R60, Sm, P["tarih"])
    del Sm, R60
    gun = s["satir"].to_numpy(np.int64)
    kid = C._kume_kimlik(pd.Series(pd.to_datetime(s["giris_gunu"])), "ay")
    out: Dict[str, Any] = {"surum": g13_SURUM, "n_O1": int(len(s)), "havuz_boy": int(len(H["d"]))}
    # süre ölçümü (küçük örnek)
    t0 = time.time(); _ = RU._gun_cek(H, gun[:200], np.random.default_rng(1), 10); out["sure_ornek_sn"] = time.time() - t0
    # kalibrasyon
    t0 = time.time()
    rng = np.random.default_rng(33)
    kal: Dict[str, Any] = {}
    for ad, nn in (("n", len(s)), ("n_4", len(s) // 4)):
        res = {}
        for et in (0.0, 0.02, 0.03, 0.05):
            yak = []
            for _t in range(g13_KAL_TEKRAR):
                sec = np.arange(len(s)) if nn == len(s) else np.sort(rng.choice(len(s), nn, replace=False))
                f = RU._gun_cek(H, gun[sec], rng, 1)[0] + et
                ok = np.isfinite(f)
                k2 = pd.factorize(kid[sec][ok])[0]
                b = C._boot_ort(f[ok], k2, g13_B, int(rng.integers(1 << 30)))
                yak.append(np.nanpercentile(b, 2.5) > 0)
            res[f"+{int(round(et * 100))}"] = float(np.mean(yak))
        kal[ad] = {"olay": int(nn), "yakalama": res}
    kal["guc_yetersiz"] = bool(kal["n"]["yakalama"]["+3"] < 0.60)
    kal["sure_sn"] = round(time.time() - t0, 1)
    out["kalibrasyon"] = kal
    _log.info("kalibrasyon %s", kal)
    # PL1
    rng = np.random.default_rng(31)
    F = RU._gun_cek(H, gun, rng, g13_PL_TEKRAR)
    pl1 = C._pl_ozet(F, kid, "yukari", g13_B, 31)
    pl1["temiz"] = bool(pl1["pay"] <= 0.10 and abs(pl1["yanlilik"]) <= g13_PL1_YANLILIK)
    out["pl1"] = pl1
    _log.info("PL1 pay %.3f yanlılık %.3f puan", pl1["pay"], pl1["yanlilik"])
    # PL2
    sat13 = g13_13g_satirlari_tam(V["G"], P["tarih"], P["j"])
    hno = _hucre_no(pd.DatetimeIndex(pd.to_datetime(s["giris_gunu"])))
    p2 = g13_pl2_cek(H, s["j"].to_numpy(np.int64), hno, sat13)
    np.savez(_scr("pl2_olay.npz"), satir=gun, j=s["j"].to_numpy(), pl2=p2["pl2"], uygun=p2["uygun"])
    v = np.isfinite(p2["pl2"])
    out["pl2"] = {"olculen": int(v.sum()), "uygun_yok": int((~v).sum()), "pl2_ort": float(np.nanmean(p2["pl2"])),
                  "uygun_gun_ortanca": float(np.median(p2["uygun"]))}
    _jyaz(out, _scr("plasebo.json"))
    _durum("plasebo", pl1_temiz=pl1["temiz"], guc_yetersiz=kal["guc_yetersiz"])
    return out


# ------------------------------------------------------------------ PORTFÖY (g)
def g13_portfoy(s: pd.DataFrame, M, R: np.ndarray, tekrar: int = g13_PL_TEKRAR, seed: int = 4242) -> Dict[str, Any]:
    r_ = s["satir"].to_numpy(np.int64); j = s["j"].to_numpy(np.int64); q = s["kova"].to_numpy(np.int64)
    giris = r_ + 1; cikis = r_ + g13_H
    r = s["r"].to_numpy(float)
    gercek = K8._portfoy(giris, cikis, r, j)
    uye = [R[r_[k], M["POOL"][r_[k]] & (M["kova"][r_[k]] == q[k])] for k in range(len(s))]
    rng = np.random.default_rng(seed)
    rast = np.array([K8._portfoy(giris, cikis, np.array([u[rng.integers(len(u))] for u in uye]), j)
                     for _ in range(tekrar)])
    kar = np.array([K8._portfoy(giris, cikis, r, rng.random(len(s))) for _ in range(tekrar)])
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "rastgele_p5": float(np.percentile(rast, 5)), "rastgele_p95": float(np.percentile(rast, 95)),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95))}


# ------------------------------------------------------------------ BİLGİ YARDIMCILARI
def _ilk_deger(ACf, AO, son: int, esik: float = 0.20, h: int = g13_H) -> np.ndarray:
    """1 = önce +%20, -1 = önce -%20, 0 = hiçbiri (60 kapanış), NaN = pencere yok."""
    T, N = ACf.shape
    up = np.full((T, N), 999, np.int16); dn = np.full((T, N), 999, np.int16)
    d = np.arange(T)
    ok = (d + h <= son) & (d + 1 < T)
    gir = np.full((T, N), np.nan); gir[ok] = AO[d[ok] + 1]
    for k in range(1, h + 1):
        yol = np.full((T, N), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            yol[ok] = ACf[d[ok] + k] / gir[ok] - 1.0
            mu = (yol >= esik) & (up == 999); md = (yol <= -esik) & (dn == 999)
        up[mu] = k; dn[md] = k
    out = np.where(up < dn, 1.0, np.where(dn < up, -1.0, 0.0))
    out[~ok] = np.nan
    return out


def _es_ort_mat(X: np.ndarray, s: pd.DataFrame, M, fn=np.nanmean) -> np.ndarray:
    r_ = s["satir"].to_numpy(np.int64); q = s["kova"].to_numpy(np.int64)
    out = np.full(len(s), np.nan)
    for k in range(len(s)):
        m = M["POOL"][r_[k]] & (M["kova"][r_[k]] == q[k])
        x = X[r_[k], m]
        x = x[np.isfinite(x)]
        if len(x):
            out[k] = float(fn(x))
    return out


def _mutlak(s: pd.DataFrame, M, FH, IK, YA) -> Dict[str, Any]:
    r_ = s["satir"].to_numpy(np.int64); j = s["j"].to_numpy(np.int64)
    o: Dict[str, Any] = {"n": int(len(s))}
    o["r60"] = {"olay_ort": float(s["r"].mean()), "olay_ortanca": float(s["r"].median()),
                "olay_arti_pay": float((s["r"] > 0).mean()), "es_ort": float(s["es_ort"].mean()),
                "es_ortanca_olay_basi_ortancasi": float(s["es_medyan"].median())}
    fh = FH[r_, j]
    efh_u = _es_ort_mat(np.where(np.isnan(FH), np.nan, (FH == 1).astype(float)), s, M)
    efh_d = _es_ort_mat(np.where(np.isnan(FH), np.nan, (FH == -1).astype(float)), s, M)
    o["once_arti20"] = {"olay": float(np.nanmean(fh == 1)), "es": float(np.nanmean(efh_u))}
    o["once_eksi20"] = {"olay": float(np.nanmean(fh == -1)), "es": float(np.nanmean(efh_d))}
    ik = IK[r_, j]; ya = YA[r_, j]
    v = np.isfinite(ik)
    o["p250"] = {"n": int(v.sum()), "ikiye_olay": float(np.nanmean(ik[v])) if v.any() else None,
                 "ikiye_es": float(np.nanmean(_es_ort_mat(IK, s[v], M))) if v.any() else None,
                 "yariya_olay": float(np.nanmean(ya[v])) if v.any() else None,
                 "yariya_es": float(np.nanmean(_es_ort_mat(YA, s[v], M))) if v.any() else None}
    return o


def g13_etiket(sr: Dict[str, bool], n: int, a_ust: float, guc_yetersiz: bool,
               donemsel: Optional[Dict[str, Any]]) -> str:
    if not sr["c"]:
        e = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif not sr["a"]:
        e = "TUTMADI (İZ DEĞİL)" if (a_ust < g13_ANLAMLI_UST and not guc_yetersiz and n >= 100) else "ÖLÇÜLEMEDİ"
    elif not sr["b"]:
        e = "TUTMADI (anlamlı ters hücre)"
    elif not sr["d"]:
        e = "ŞİRKET TÜRÜ ETKİSİ (İZ DEĞİL)"
    elif not sr["e"]:
        e = "ETKİ VAR, KIRILGAN (EMARE)"
    elif not sr["f"]:
        e = "ETKİ VAR ama küçük dosyalayıcıya özgü değil (EMARE; O1 + O2 birlikte okunur)"
    elif not sr["g"]:
        e = "ETKİ VAR, KULLANILABİLİR DEĞİL (EMARE)"
    else:
        e = "ABD-ADAY"
    if donemsel and donemsel.get("donemsel"):
        e += f" + DÖNEMSEL (en yüksek {donemsel['en_yuksek']}, en düşük {donemsel['en_dusuk']})"
    return e


# ------------------------------------------------------------------ KOMUT: kos (bir kez)
def g13_kos_komut() -> Dict[str, Any]:
    g13_kapi()
    if not _jok(_scr("test.json")).get("gecti"):
        raise G13Hata("test geçmeden kos koşmaz")
    PL = _jok(_scr("plasebo.json"))
    for k in ("kalibrasyon", "pl1", "pl2"):
        if k not in PL:
            raise G13Hata(f"plasebo json'unda {k} yok")
    isa = _scr("kos_yapildi.txt")
    if os.path.exists(isa):
        raise G13Hata("kos bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    V = g13_veri(); M = g13_cek(V); P = V["P"]
    D = _olay_oku()
    R60 = RU.ru_getiri(P["ACf"], P["AO"], g13_H, V["son"])
    Sm = g13_es_toplam(R60, M)
    J: Dict[str, Any] = {"surum": g13_SURUM, "on_kayit": g13_ON_KAYIT, "kalibrasyon": PL["kalibrasyon"],
                         "pl1": PL["pl1"], "olay_ozet": _jok(_scr("olay_ozet.json"))}
    SR: Dict[str, pd.DataFrame] = {}
    cols = ["sembol", "t", "giris_gunu", "giris", "r", "es_ort", "es_n", "fark", "sira", "hucre", "onek", "onek_buy",
            "accession", "kova", "es_medyan", "satir", "j"]
    for g in ("O1", "O2"):
        s = g13_satirlar(D[g], M, R60, Sm, P["AO"])
        SR[g] = s
        C.ia_csv_yaz(s[cols], _scr(f"satir_{g}.csv"))
        J[g] = {"fark": g13_ist(s, "fark"), "sira": g13_ist(s, "sira", hucre=False)}
        J[g]["kirpilmis"] = _kisa(g13_ist(g13_kirp(s), "fark", hucre=False))
        J[g]["sirket"] = int(s["sembol"].nunique())
        _log.info("%s n %d fark %.4f [%.4f; %.4f]", g, J[g]["fark"]["n"], J[g]["fark"]["ort"],
                  J[g]["fark"]["alt"], J[g]["fark"]["ust"])
    s1, s2 = SR["O1"], SR["O2"]
    z = np.load(_scr("pl2_olay.npz"))
    if not (np.array_equal(z["satir"], s1["satir"].to_numpy()) and np.array_equal(z["j"], s1["j"].to_numpy())):
        raise G13Hata("PL2 olay listesi kos olay listesiyle aynı değil")
    s1["pl2"] = z["pl2"]
    s1["fark_eksi_pl2"] = s1["fark"] - s1["pl2"]
    d_ist = g13_ist(s1, "fark_eksi_pl2", hucre=False)
    J["pl2"] = {**PL["pl2"], "gercek_eksi_pl2": _kisa(d_ist)}
    J["O1_eksi_O2"] = RU.ru_fark_iki(s1, s2)
    F1 = J["O1"]["fark"]
    pf = g13_portfoy(s1, M, R60)
    es_med = float(s1["es_medyan"].median())
    g_ok = bool(s1["r"].median() > 0 and s1["r"].median() > es_med and (F1["alt"] - g13_MALIYET) > 0 and pf["sart"])
    sr = {"a": bool(F1["alt"] > 0), "b": len(F1["ters_hucre"]) == 0, "c": bool(PL["pl1"]["temiz"]),
          "d": bool(d_ist.get("alt", -1) > 0),
          "e": bool(J["O1"]["sira"]["alt"] > 0 and J["O1"]["kirpilmis"]["alt"] > 0
                    and (F1.get("ilk10_haric_ort") or -1) > 0),
          "f": bool(J["O1_eksi_O2"].get("alt", -1) > 0), "g": g_ok}
    J["kullanilabilirlik"] = {"r60_ortanca": float(s1["r"].median()), "es_ortanca": es_med,
                              "fark_alt_eksi_maliyet": float(F1["alt"] - g13_MALIYET), "portfoy": pf}
    J["sartlar"] = sr
    J["etiket"] = g13_etiket(sr, F1["n"], F1["ust"], PL["kalibrasyon"]["guc_yetersiz"], F1.get("donemsel"))
    _log.info("ŞARTLAR %s -> %s", sr, J["etiket"])
    # ---------------- bilgi kolları
    FH = _ilk_deger(P["ACf"], P["AO"], V["son"])
    mx, mn = C._ileri_ekstrem(P, g13_H250)
    T, N = R60.shape
    IK = np.full((T, N), np.nan); YA = np.full((T, N), np.nan)
    d = np.arange(T); ok = (d + g13_H250 <= V["son"]) & (d + 1 < T)
    with np.errstate(invalid="ignore", divide="ignore"):
        g = P["AO"][d[ok] + 1]
        IK[ok] = np.where(np.isfinite(mx[d[ok] + 1]) & np.isfinite(g), (mx[d[ok] + 1] >= 2 * g).astype(float), np.nan)
        YA[ok] = np.where(np.isfinite(mn[d[ok] + 1]) & np.isfinite(g), (mn[d[ok] + 1] <= 0.5 * g).astype(float), np.nan)
    del mx, mn
    B: Dict[str, Any] = {"mutlak": {"O1": _mutlak(s1, M, FH, IK, YA), "O2": _mutlak(s2, M, FH, IK, YA)}}
    del FH, IK, YA

    def kol(x: pd.DataFrame) -> Dict[str, Any]:
        k = _kisa(g13_ist(x, "fark", hucre=False)) if len(x) else {"n": 0}
        if len(x):
            k["sira_ort"] = float(x["sira"].mean())
        return k
    bg = pd.to_datetime(s1["t"])
    yigin = ((bg.dt.month == 1) | ((bg.dt.month == 2) & (bg.dt.day <= 20))).to_numpy()
    B["taze"] = {"yigin_disi": kol(s1[~yigin]), "yigin_ici": kol(s1[yigin])}
    r_ = s1["satir"].to_numpy(); j_ = s1["j"].to_numpy()
    dv = P["dv20"][r_, j_]
    B["islem_degeri"] = {"dv20<5M": kol(s1[dv < g13_DV_B]), "dv20>=5M": kol(s1[dv >= g13_DV_B])}
    tepe = pd.DataFrame(P["ACf"]).rolling(250, min_periods=120).max().to_numpy()
    with np.errstate(invalid="ignore"):
        dus = P["ACf"][r_, j_] <= 0.60 * tepe[r_, j_]
    del tepe
    B["dusmus"] = {"dusmus": kol(s1[dus]), "dusmemis": kol(s1[~dus])}
    mq = M["MOMq"][r_, j_]
    B["onceki60_ucte"] = {f"q{k}": kol(s1[mq == k]) for k in range(3)}
    ob = s1["onek_buy"].to_numpy()
    B["doz"] = {"0": kol(s1[ob == 0]), "1-9": kol(s1[(ob >= 1) & (ob <= 9)]), "10-49": kol(s1[(ob >= 10) & (ob <= 49)])}
    rho = pd.Series(ob).rank().corr(s1["fark"].rank())
    B["doz"]["spearman_onek_buy_fark"] = float(rho)
    y = pd.to_datetime(s1["giris_gunu"]).dt.year
    B["yil"] = {int(k): {"n": int(len(gg)), "fark_ort": float(gg["fark"].mean()), "isaret": int(np.sign(gg["fark"].mean()))}
                for k, gg in s1.groupby(y)}
    y2 = pd.to_datetime(s2["giris_gunu"]).dt.year
    B["yil_O2"] = {int(k): {"n": int(len(gg)), "fark_ort": float(gg["fark"].mean())} for k, gg in s2.groupby(y2)}
    # durum işaretleri
    import iz_ara_kacinma as KC
    E = KC.kc_eylem_oku(disla=())
    IS = A3.a3_isaret_olaylari(P, E, V["S"])
    TM = A3.a3_temiz(P, IS)
    B["durum"] = {}
    for ad in ("TB", "GB", "PS"):
        f = TM[ad][r_, j_]
        B["durum"][ad] = {"olan": kol(s1[f]), "olmayan": kol(s1[~f])}
    del TM, IS
    # KÜME
    B["kume"] = _kume_kolu(V, M, R60, Sm)
    J["bilgi"] = B
    J["k11"] = g13_k11(SR, P)
    _jyaz(J, g13_SONUC)
    _durum("kos", etiket=J["etiket"])
    return J


def _kume_kolu(V, M, R60, Sm) -> Dict[str, Any]:
    """U17 KÜME: EVREN'deki ham KÜÇÜK önek olaylarında, aynı hissede önceki 90 takvim günü içinde başka bir KÜÇÜK
    önekten yeni ortak varsa ikincinin bilgi günü olay (20 satır tekil)."""
    P = V["P"]
    F, _ = g13_ham_olay(V["G"], P["j"])
    ob = V["OB"].buyukluk(F["onek"].to_numpy(), F["bilgi_gunu"].to_numpy("datetime64[ns]"), F["accession"].to_numpy())
    X = F[ob < g13_ONEK_ESIK].copy(); X["onek_buy"] = ob[ob < g13_ONEK_ESIK]
    X = X.sort_values(["sembol", "bilgi_gunu", "kabul_ny"], kind="mergesort").reset_index(drop=True)
    tut = np.zeros(len(X), bool)
    for s, g in X.groupby("sembol", sort=False):
        gun = g["bilgi_gunu"].to_numpy("datetime64[ns]"); on = g["onek"].to_numpy(); ix = g.index.to_numpy()
        for k in range(len(g)):
            onc = (gun < gun[k]) & (gun >= gun[k] - np.timedelta64(90, "D")) & (on != on[k])
            if onc.any():
                tut[ix[k]] = True
    K = X[tut]
    D, say = g13_olaylar(K, M, P["tarih"], P["j"], K["onek_buy"].to_numpy(), "O1")
    s = g13_satirlar(D, M, R60, Sm, P["AO"])
    o = {"sayim": say}
    if len(s):
        o["fark"] = _kisa(g13_ist(s, "fark", hucre=False)); o["sira_ort"] = float(s["sira"].mean())
    return o


def g13_k11(SR: Dict[str, pd.DataFrame], P) -> Dict[str, Any]:
    """Satır dosyasından bağımsız hücre ortalamaları + ham fiyattan 5 olayın r60'ı."""
    out: Dict[str, Any] = {}
    x = pd.read_csv(_scr("satir_O1.csv"), parse_dates=["giris_gunu"])
    y = x["giris_gunu"].dt.year
    hb = {"2013-19": (y <= 2019), "2020-22": (y >= 2020) & (y <= 2022), "2023-26": (y >= 2023)}
    out["hucre_ort"] = {k: float((x["r"] - x["es_ort"])[m].mean()) for k, m in hb.items()}
    out["hucre_ort_kod"] = {k: float(SR["O1"].loc[(SR["O1"]["hucre"] == k).to_numpy(), "fark"].mean()) for k in hb}
    out["hucre_esit"] = all(abs(out["hucre_ort"][k] - out["hucre_ort_kod"][k]) < 1e-9 for k in hb)
    d = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(11)
    orn = []
    for k in rng.choice(len(x), 5, replace=False):
        s = x.iloc[int(k)]
        df = d[s["sembol"]]
        df = df[~df.index.duplicated(keep="last")]
        gi = pd.Timestamp(s["giris_gunu"])
        cik = P["tarih"][int(s["satir"]) + g13_H]
        o = df.loc[gi]
        giris = float(o["Open"] * o["Adj Close"] / o["Close"])
        son = df[df.index <= cik]["Adj Close"].iloc[-1]
        r = float(son / giris - 1)
        orn.append({"sembol": s["sembol"], "giris_gunu": str(gi.date()), "r_ham": r, "r_satir": float(s["r"]),
                    "esit": bool(abs(r - s["r"]) < 1e-9)})
    out["r60_ham"] = orn
    out["gecti"] = bool(out["hucre_esit"] and all(o["esit"] for o in orn))
    return out


# ------------------------------------------------------------------ KOMUT: ileri (bir kez; en son)
def g13_ileri_komut() -> Dict[str, Any]:
    g13_kapi()
    if not os.path.exists(g13_SONUC) or not os.path.exists(_scr("kos_yapildi.txt")):
        raise G13Hata("ileri test ancak `kos` json'u yazıldıktan sonra")
    J0 = _jok(g13_SONUC)
    if "k11" not in J0:
        raise G13Hata("kos json'u tamamlanmamış")
    isa = _scr("ileri_yapildi.txt")
    if os.path.exists(isa):
        raise G13Hata("ileri test bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    import iz_ara_veri as IV
    birl, yeni, rap = A3.a3_ileri_veri()
    P = C.ia_panel_kur(birl, ad="ABD_ILERI_G13", kesik=g13_ILERI_KESIK)
    del birl, yeni
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= g13_TAKVIM_MIN])
    S = A3.a3_sec_oku()
    G = g13_sec_tablo(S)
    eski = G["karar_gunu"].copy()
    G["karar_il"] = IV.iv_karar_gunu(G["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    m = eski.notna() & (eski <= C.IA_KESIK)
    kg_fark = int((G.loc[m, "karar_il"] != eski[m]).sum())
    son = _son_satir(P["tarih"], g13_ILERI_KESIK)
    r13, j13 = g13_satir13(G, P["tarih"], P["j"], karar="karar_il")
    M = g13_cekirdek(P["ACf"], P["AO"], P["gec"], P["dv20"], P["oyn60"], P["mom60"], r13, j13, son)
    R60 = RU.ru_getiri(P["ACf"], P["AO"], g13_H, son)
    Sm = g13_es_toplam(R60, M)
    OB = g13_Onek(G)
    out: Dict[str, Any] = {"surum": g13_SURUM, "panel_son_gun": str(P["tarih"].max().date()), "birlestirme": rap,
                           "karar_gunu_eski_ile_fark": kg_fark,
                           "bilgi_gunu": [str(g13_ILERI_T[0].date()), str(g13_ILERI_T[1].date())],
                           "not": "2026-08-31 sonrası (kriz sonrası) ABD verisi kullanıldı."}

    def kur(bas, bit):
        F, say = g13_ham_olay(G, P["j"], bas, bit, alan="bilgi", karar="karar_il")
        ob = OB.buyukluk(F["onek"].to_numpy(), F["bilgi_gunu"].to_numpy("datetime64[ns]"), F["accession"].to_numpy())
        DD = {}
        for g in ("O1", "O2"):
            DD[g], say[g] = g13_olaylar(F, M, P["tarih"], P["j"], ob, g)
        return DD, say
    DD, say = kur(*g13_ILERI_T)
    out["sayim"] = say
    for g in ("O1", "O2"):
        s = g13_satirlar(DD[g], M, R60, Sm, P["AO"])
        s.to_csv(_scr(f"ileri_satir_{g}.csv"), index=False)
        z = {"n": int(len(s))}
        if len(s):
            z["fark"] = _kisa(g13_ist(s, "fark", hucre=False)); z["sira"] = _kisa(g13_ist(s, "sira", hucre=False))
            z["mutlak"] = {"olay_r_ort": float(s["r"].mean()), "olay_r_ortanca": float(s["r"].median()),
                           "es_r_ort": float(s["es_ort"].mean()), "olay_arti_pay": float((s["r"] > 0).mean())}
        out[g] = z
    f1 = out["O1"].get("fark", {}).get("ort"); sr1 = out["O1"].get("sira", {}).get("ort")
    if out["O1"]["n"] < 30:
        out["okuma"] = "ÖLÇÜLEMEDİ (n az)"
    else:
        out["okuma"] = "YÖN TUTTU" if (f1 > 0 and sr1 > 0) else "YÖN TUTMADI"
    # İleri test 2 listesi (getiri yok)
    DD2, say2 = kur(*g13_ILERI2_T)
    lst = pd.concat([DD2["O1"].assign(grup="O1"), DD2["O2"].assign(grup="O2")], ignore_index=True)
    lst = lst[["sembol", "bilgi_gunu", "grup", "accession"]].copy()
    lst["bilgi_gunu"] = pd.to_datetime(lst["bilgi_gunu"]).dt.date.astype(str)
    lst = lst.sort_values(["bilgi_gunu", "sembol", "grup"]).reset_index(drop=True)
    lst.to_csv(g13_ILERI2, index=False)
    out["ileri2"] = {"bilgi_gunu": [str(g13_ILERI2_T[0].date()), str(g13_ILERI2_T[1].date())],
                     "O1": int((lst["grup"] == "O1").sum()), "O2": int((lst["grup"] == "O2").sum()),
                     "sayim": {g: {k: v for k, v in say2[g].items() if k in ("grup_ham", "evren_disi", "tekil")}
                               for g in ("O1", "O2")},
                     "dosya": os.path.basename(g13_ILERI2)}
    _jyaz(out, _scr("ileri.json"))
    J = _jok(g13_SONUC); J["ileri_test"] = out; _jyaz(J, g13_SONUC)
    _durum("ileri", okuma=out["okuma"])
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_g13(_once=_CK_ONCE_G13, _dosya="iz_ara_13g.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_G13", {})
    atla = ("_CK_ONCE_G13", "_CK_KAYIT_G13", "_cakisma_kontrol_g13", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "T2", "K8", "A3", "RU", "_log", "_scr", "_jyaz",
           "_jok", "_durum", "_kesme", "_kisa", "_boot", "_bilinen", "_sentetik", "_son_satir", "_hucre_ad",
           "_hucre_no", "_ilk_deger", "_es_ort_mat", "_olay_oku", "_hr")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_g13()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 8 / Y4: yeni büyük ortak bildirimi (13G)")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "ileri"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": g13_olay_komut, "test": g13_test_komut, "plasebo": g13_plasebo_komut, "kos": g13_kos_komut,
             "ileri": g13_ileri_komut}[a.komut]
        R = f()
        if a.komut in ("olay", "test", "plasebo"):
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        else:
            print(f"{a.komut} bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (G13Hata, C.IAHata, K8.K8Hata, A3.A3Hata, T2.T2Hata, RU.RUHata) as e:
        _log.error("%s", e)
        try:
            _durum("hata", mesaj=str(e))
        except Exception:
            pass
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
