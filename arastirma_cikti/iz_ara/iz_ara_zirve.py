# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 / K4 — YENİ 52 HAFTA ZİRVESİ KIRILIMI (ön kayıt
arastirma_cikti/iz_ara/IZ_ARA_EK9_ZIRVE_KIRILIMI_ON_KAYIT_2026-12-08.md; EK4 cetveli aynen; uygulama notları
IZ_ARA_ZIRVE_KONTROL.md Z1 - Z13).

Önek `zr_`. EK4 ölçüm kodu iz_ara_gap.py DEĞİŞTİRİLMEZ; veri hazırlığı ve ölçü işlevleri içe aktarılır.

  Z   kapanış(t) > önceki 250 kapanışın en yükseği VE t-60 .. t-1'de böyle kapanış yok      [yukarı]
  ZH  Z VE hacim(t) >= 2 x önceki 60 günün hacim ortancası                                   [yukarı]
  Karar ölçüsü M2r 15 mum, EŞ A (zirveye 0,90 - 1,00 yakın, kırmamış) ile.

SIRA: kontrol kapısı -> olay (getiri okunmaz) -> test (sentetik + kesme) -> plasebo (PL1, kalibrasyon, PL2) ->
kos (gerçek ölçüm BİR KEZ). Komutlar:  python -I iz_ara_zirve.py olay | test | plasebo | kos
"""
from __future__ import annotations

_CK_ONCE_ZR = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, Optional, Tuple

import numpy as np
import pandas as pd

zr_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if zr_DIZIN not in sys.path:
    sys.path.insert(0, zr_DIZIN)
import iz_ara_gap as G   # noqa: E402  (EK4 kodu; değiştirilmez, yalnız içe aktarılır)

zr_REPO = G.gp_REPO
zr_IA_SCR = G.gp_IA_SCR
zr_SCR = os.path.join(zr_IA_SCR, "zirve")
zr_KONTROL = os.path.join(zr_DIZIN, "IZ_ARA_ZIRVE_KONTROL.md")
zr_SONUC = os.path.join(zr_DIZIN, "iz_ara_zirve_sonuc.json")
zr_PENCERE = 250
zr_TAZE = 60
zr_MIN_BAR = 310
zr_HACIM_K = 2.0
zr_YAKIN = (0.90, 1.00)
zr_MIN_ES_A = 10
zr_MIN_ES_B = 5
zr_ANA = ("Z", "ZH")
zr_TOHUM = G.gp_TOHUM

_log = logging.getLogger("iz_ara_zirve")


class ZRHata(Exception):
    pass


def zr_kapi() -> Dict[str, Any]:
    if zr_REPO not in sys.path:
        sys.path.insert(0, zr_REPO)
    import IZ_KARNE
    return IZ_KARNE.ik_kontrol_kapisi(zr_KONTROL)


def _jyaz(obj: Any, ad: str, dizin: Optional[str] = None) -> str:
    return G._jyaz(obj, ad, dizin or zr_SCR)


# ------------------------------------------------------------------ 1) ÖZELLİKLER (Z1 - Z3, Z11)
def zr_ozellik(df: pd.DataFrame, kesik: Optional[pd.Timestamp] = G.gp_KESIK) -> pd.DataFrame:
    """EK4 gp_ozellik (aynı geçerli bar dizini) + zirve kırılımı sütunları. Geçmiş özellikleri yalnız t'ye kadarki
    barlardan (br, oran: t kapanışı dahil; hacim ortancası, zirve, derinlik: t-1'e kadar)."""
    R = G.gp_ozellik(df, kesik)
    d = df[~df.index.duplicated(keep="last")].sort_index()
    if kesik is not None:
        d = d[d.index <= kesik]
    O = d["Open"].to_numpy(float); H = d["High"].to_numpy(float); L = d["Low"].to_numpy(float)
    C = d["Close"].to_numpy(float); V = d["Volume"].to_numpy(float)
    A = d["Adj Close"].to_numpy(float) if "Adj Close" in d.columns else C.copy()
    with np.errstate(invalid="ignore", divide="ignore"):
        gec = (V > 0) & (H > L) & np.isfinite(O) & np.isfinite(C) & np.isfinite(A) & (O > 0) & (C > 0) & (A > 0)
    H, L, C, V = H[gec], L[gec], C[gec], V[gec]
    if len(C) != len(R):
        raise ZRHata("geçerli bar dizini EK4 ile eşleşmedi")
    n = len(R)
    Ca = R["Ca"].to_numpy(float)
    s = pd.Series(Ca)
    zmax = s.rolling(zr_PENCERE, min_periods=zr_PENCERE).max().shift(1).to_numpy()        # t-250 .. t-1
    with np.errstate(invalid="ignore"):
        br = np.isfinite(zmax) & (Ca > zmax)
    csb = np.concatenate([[0], np.cumsum(br.astype(np.int64))])
    ix = np.arange(n)
    lo = np.maximum(ix - zr_TAZE, 0)
    son60_br = (csb[ix] - csb[lo]) > 0                                                     # t-60 .. t-1
    Z = br & ~son60_br & (ix >= zr_MIN_BAR)
    vmed = pd.Series(V).rolling(zr_TAZE, min_periods=zr_TAZE).median().shift(1).to_numpy()
    with np.errstate(invalid="ignore"):
        ZH = Z & np.isfinite(vmed) & (V >= zr_HACIM_K * vmed)
    zmax_t = s.rolling(zr_PENCERE, min_periods=zr_PENCERE).max().to_numpy()                # t-249 .. t
    with np.errstate(invalid="ignore", divide="ignore"):
        oran = Ca / zmax_t
    csz = np.concatenate([[0], np.cumsum(Z.astype(np.int64))])
    lo2 = np.maximum(ix - zr_TAZE, 0)
    recZ = (csz[ix + 1] - csz[lo2]) > 0                                                    # t-60 .. t
    dmin = s.rolling(zr_TAZE, min_periods=zr_TAZE).min().shift(1).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        derin = dmin / zmax
    sonbr = np.maximum.accumulate(np.where(br, ix, -1))
    onceki = np.concatenate([[-1], sonbr[:-1]])
    uzun = np.where(onceki >= 0, ix - onceki, 9999)
    with np.errstate(invalid="ignore", divide="ignore"):
        ust = ((C - L) / (H - L)) >= 0.5
        vor = V / vmed
    O1 = np.full(n, np.nan); O1[:-1] = R["Oa"].to_numpy(float)[1:]
    c250 = np.full(n, np.nan)
    if n > 250:
        c250[:-250] = Ca[250:]
    ok250 = (ix + 250) < n
    with np.errstate(invalid="ignore", divide="ignore"):
        R["c250x2"] = np.where(ok250, (c250 / O1 >= 2.0).astype(float), np.nan)
        R["c250h"] = np.where(ok250, (c250 / O1 <= 0.5).astype(float), np.nan)
    R["zmax"] = zmax; R["br"] = br; R["Z"] = Z; R["ZH"] = ZH; R["vmed"] = vmed; R["vor"] = vor
    R["oran"] = oran; R["recZ"] = recZ; R["derin"] = derin; R["uzun"] = uzun.astype(np.int32); R["ust"] = ust
    return R


# ------------------------------------------------------------------ 2) TABLO
zr_TUT = ["p", "Oa", "Ca", "cp", "g", "s60", "dv", "crp", "vr", "ok16", "lr15", "gtar", "ctar", "h15", "u60", "d60",
          "r60", "u250", "d250", "c250x2", "c250h", "br", "Z", "ZH", "vor", "oran", "recZ", "derin", "uzun", "ust"]


def zr_tablo(yenile: bool = False) -> Dict[str, Any]:
    yol = os.path.join(zr_SCR, "tablo.pkl")
    if os.path.exists(yol) and not yenile:
        with open(yol, "rb") as f:
            return pickle.load(f)
    t0 = time.time()
    parcalar, hamZ, semboller, sayim = [], [], [], {}
    jg = 0
    for pz_i, pz in enumerate(G.gp_PAZAR):
        veri = G._veri_yukle(pz)
        tum = []
        for s in sorted(veri):
            df = veri[s]
            m = (df["Volume"] > 0) & (df["High"] > df["Low"]) & (df.index <= G.gp_KESIK)
            tum.append(df.index[m.to_numpy()])
        tak = pd.DatetimeIndex(np.unique(np.concatenate([x.to_numpy("datetime64[ns]") for x in tum])))
        hs = {"Z": 0, "ZH": 0}
        nsem = 0
        for s in sorted(veri):
            R = zr_ozellik(veri[s])
            nsem += 1
            r = tak.get_indexer(R.index).astype(np.int32)
            if (r < 0).any():
                raise ZRHata(f"takvim eşleşmedi: {pz} {s}")
            hs["Z"] += int(R["Z"].sum()); hs["ZH"] += int(R["ZH"].sum())
            zp = R["p"].to_numpy()[R["Z"].to_numpy()]
            if len(zp):
                hamZ.append(pd.DataFrame({"j": jg, "p": zp}))
            with np.errstate(invalid="ignore"):
                liq = (R["dv"].to_numpy() >= G.gp_ESIK_L) & (R["crp"].to_numpy() >= 1.0) & (R["s60"].to_numpy() > 0)
            if liq.any():
                X = R.loc[liq, zr_TUT].copy()
                X["r"] = r[liq] + pz_i * 100000
                X["j"] = jg; X["pz"] = pz_i
                X["tar"] = R.index[liq].to_numpy("datetime64[ns]")
                parcalar.append(X.reset_index(drop=True))
            semboller.append((pz, s))
            jg += 1
        sayim[pz] = {"sembol": nsem, "ham_olay_likiditeden_once": hs}
        _log.info("tablo %s: %d sembol, %.0f sn", pz, nsem, time.time() - t0)
        del veri
    T = pd.concat(parcalar, ignore_index=True)
    for c in ("vr", "u60", "d60", "u250", "d250", "c250x2", "c250h", "vor", "derin"):
        T[c] = T[c].astype(np.float32)
    D = {"T": T, "hamZ": pd.concat(hamZ, ignore_index=True), "sem": semboller, "sayim": sayim}
    os.makedirs(zr_SCR, exist_ok=True)
    with open(yol, "wb") as f:
        pickle.dump(D, f, protocol=4)
    _log.info("tablo hazır: %d satır, %.0f sn", len(T), time.time() - t0)
    return D


# ------------------------------------------------------------------ 3) HAVUZ (Z5 - Z6): EK4 _Havuz, b = 0, en az k eş
class _HavuzZ(G._Havuz):
    def __init__(self, r, q, skor, degerler=None, min_es: int = zr_MIN_ES_A):
        super().__init__(np.asarray(r), np.asarray(q), np.zeros(len(r), np.int64), skor, degerler)
        self.min_es = min_es

    def duzey(self, r, q, b=None, kendi: bool = False) -> Dict[str, np.ndarray]:
        r = np.asarray(r, np.int64); q = np.asarray(q, np.int64)
        G2 = r * 5 + q
        s2, e2 = self._aralik(self.v2, G2)
        qlo = np.maximum(q - 1, 0); qhi = np.minimum(q + 1, 4)
        s3, _ = self._aralik(self.v2, r * 5 + qlo)
        _, e3 = self._aralik(self.v2, r * 5 + qhi)
        ek = 1 if kendi else 0
        n2, n3 = e2 - s2 - ek, e3 - s3 - ek
        dz = np.where(n2 >= self.min_es, 2, np.where(n3 >= self.min_es, 3, 0))
        bas = np.where(dz == 2, s2, s3); son = np.where(dz == 2, e2, e3)
        return {"dz": dz, "bas": bas, "son": son, "sira": np.full(len(r), 2), "n": son - bas - ek,
                "G1": G2 * 3, "r": r, "q": q, "qlo": qlo, "qhi": qhi}


zr_PS_KOL = ["r", "j", "p", "pz", "s60", "lr15", "h15", "r60", "u60", "d60", "u250", "d250", "c250x2", "c250h", "gtar"]


def zr_zincir(D: Dict[str, Any], aile: str, esik: float = G.gp_ESIK_L, bolunme: Optional[set] = None
              ) -> Dict[str, Any]:
    """Olay listesi (getiri OKUNMAZ) ve EŞ A / EŞ B havuzları."""
    T = D["T"]
    q = G._q(D, esik)
    ev = q >= 0
    ok = T["ok16"].to_numpy() & np.isfinite(T["lr15"].to_numpy())
    recZ = T["recZ"].to_numpy()
    oran = T["oran"].to_numpy(float)
    with np.errstate(invalid="ignore"):
        yakin = (oran >= zr_YAKIN[0]) & (oran <= zr_YAKIN[1])
    a_m = ev & ok & ~recZ & ~T["br"].to_numpy() & yakin
    b_m = ev & ok & ~recZ
    PA = T.loc[a_m, zr_PS_KOL].reset_index(drop=True); PA["q"] = q[a_m]
    PB = T.loc[b_m, zr_PS_KOL].reset_index(drop=True); PB["q"] = q[b_m]
    say: Dict[str, Any] = {}
    ham = ev & T[aile].to_numpy()
    E = T[ham].copy(); E["q"] = q[ham]
    say["ham_likit"] = int(len(E))
    gt = E["gtar"].to_numpy(float)
    td = (E["tar"].to_numpy().astype("int64") // 86_400_000_000_000).astype(float)
    yil = G._gun(np.where(np.isfinite(gt), gt, td)).year.to_numpy()
    E["hucre"] = G._hucre(E["pz"].to_numpy(), yil)
    say["hucre_disi"] = int((E["hucre"] == "").sum())
    E = E[E["hucre"] != ""]
    E["tar_ns"] = E["tar"].to_numpy().astype("int64")
    bol = np.zeros(len(E), bool)
    if bolunme:
        bol |= np.array([(j, t) in bolunme for j, t in zip(E["j"].to_numpy(), E["tar_ns"].to_numpy())], bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        orn = E["Ca"].to_numpy(float) / E["cp"].to_numpy(float)
        k = np.round(orn)
        tam_bol = (E["g"].to_numpy() >= 0.40) & (k >= 2) & (k <= 100) & \
            (np.abs(orn / np.maximum(k, 1) - 1) <= 0.04) & ~(E["vr"].to_numpy(float) >= 1.0)
    say["bolunme_gunu_eylem"] = int(bol.sum())
    say["bolunme_gunu_tamsayi"] = int((tam_bol & ~bol).sum())
    say["bolunme_liste"] = [[D["sem"][int(j)][1], str(pd.Timestamp(t).date())] for j, t in
                            zip(E["j"].to_numpy()[bol | tam_bol], E["tar_ns"].to_numpy()[bol | tam_bol])]
    bol |= tam_bol
    E = E[~bol]
    okm = E["ok16"].to_numpy() & np.isfinite(E["gtar"].to_numpy())
    say["olculemez_t16"] = int((~okm).sum())
    E = E[okm]
    HA = _HavuzZ(PA["r"].to_numpy(), PA["q"].to_numpy(), None, min_es=zr_MIN_ES_A)
    Dz = HA.duzey(E["r"].to_numpy(), E["q"].to_numpy())
    E["dz"] = Dz["dz"]; E["es_n"] = Dz["n"]
    say["es_yok"] = int((Dz["dz"] == 0).sum()); say["gevsetme_q_komsu"] = int((Dz["dz"] == 3).sum())
    E = E[E["dz"] > 0].reset_index(drop=True)
    say["olculen"] = int(len(E))
    say["hucre"] = {h: int(v) for h, v in E["hucre"].value_counts().sort_index().items()}
    say["pazar"] = {pz: int((E["pz"] == i).sum()) for i, pz in enumerate(G.gp_PAZAR)}
    say["havuz_A_satir"] = int(len(PA)); say["havuz_B_satir"] = int(len(PB))
    return {"E": E, "PA": PA, "PB": PB, "say": say, "aile": aile, "esik": esik}


def _kimlik(D, E, aile) -> pd.DataFrame:
    sem = D["sem"]
    return pd.DataFrame({"olay": aile, "pazar": [sem[j][0] for j in E["j"]], "sembol": [sem[j][1] for j in E["j"]],
                         "t": pd.to_datetime(E["tar_ns"].to_numpy()).date})


# ------------------------------------------------------------------ 4) ÖLÇÜM
def _havuz_kur(P: pd.DataFrame, min_es: int) -> _HavuzZ:
    s60 = P["s60"].to_numpy(float)
    lr = P["lr15"].to_numpy(float)
    z = lr / (s60 * np.sqrt(G.gp_UFUK))
    h15 = P["h15"].to_numpy(float)
    deg = {"r15": np.expm1(lr), "u15": (h15 == 1).astype(float), "a15": (h15 == -1).astype(float),
           "r60": P["r60"].to_numpy(float), "u60": P["u60"].to_numpy(float), "d60": P["d60"].to_numpy(float),
           "u250": P["u250"].to_numpy(float), "d250": P["d250"].to_numpy(float),
           "c250x2": P["c250x2"].to_numpy(float), "c250h": P["c250h"].to_numpy(float)}
    H = _HavuzZ(P["r"].to_numpy(), P["q"].to_numpy(), z, deg, min_es=min_es)
    H.zraw = z; H.r15 = deg["r15"]; H.s60 = s60; H.lr = lr
    return H


def zr_olc(Z: Dict[str, Any]) -> pd.DataFrame:
    """GERÇEK ölçüm: EŞ A (karar) ve EŞ B (bilgi) ile z / M2r / r15 / eş ortalamaları + olasılık sütunları."""
    E = Z["E"].copy()
    s60 = E["s60"].to_numpy(float)
    lr = E["lr15"].to_numpy(float)
    z = lr / (s60 * np.sqrt(G.gp_UFUK))
    E["z"] = z; E["r15"] = np.expm1(lr)
    E["u15"] = (E["h15"] == 1).astype(float); E["a15"] = (E["h15"] == -1).astype(float)
    for kol, P, mn in (("", Z["PA"], zr_MIN_ES_A), ("B_", Z["PB"], zr_MIN_ES_B)):
        H = _havuz_kur(P, mn)
        Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy())
        lt, le = H.say(Dz, z)
        ok = Dz["dz"] > 0
        E[f"{kol}m2r"] = np.where(ok, G._m2r(lt, le, Dz["n"]), np.nan)
        E[f"{kol}es_n"] = np.where(ok, Dz["n"], 0)
        s, c = H.toplam(Dz, "r15")
        with np.errstate(invalid="ignore", divide="ignore"):
            E[f"{kol}es_r15"] = np.where(ok & (c > 0), s / np.maximum(c, 1), np.nan)
        E[f"{kol}fark"] = E["r15"] - E[f"{kol}es_r15"]
        for ad in ("u15", "a15", "r60", "u60", "d60", "u250", "d250", "c250x2", "c250h"):
            s, c = H.toplam(Dz, ad)
            with np.errstate(invalid="ignore", divide="ignore"):
                E[f"{kol}es_{ad}"] = np.where(ok & (c > 0), s / np.maximum(c, 1), np.nan)
    return E


def zr_pl1(Z: Dict[str, Any], tekrar: int = G.gp_TEKRAR, seed: int = zr_TOHUM + 1,
           gomulu: Tuple[float, ...] = (0.03, 0.05)) -> Dict[str, Any]:
    """PL1 + kalibrasyon (EK4 W8 - W9; EŞ A havuzu): gerçek olay getirisi OKUNMAZ."""
    E = Z["E"]
    H = _havuz_kur(Z["PA"], zr_MIN_ES_A)
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy())
    rng = np.random.default_rng(seed)
    n = len(E)
    F = {0.0: np.full((tekrar, n), np.nan)}
    for g in gomulu:
        F[g] = np.full((tekrar, n), np.nan)
    sk = np.sqrt(G.gp_UFUK)
    for i in range(tekrar):
        m = H.uye(Dz, rng.random(n))
        zm = H.zraw[m]
        lt, le = H.say(Dz, zm)
        F[0.0][i] = G._m2r(lt, le - 1, Dz["n"] - 1)
        for g in gomulu:
            zg = np.log(np.exp(H.lr[m]) + g) / (H.s60[m] * sk)
            lt2, le2 = H.say(Dz, zg)
            kendi_lt = (np.clip(zm, -400, 400) < np.clip(zg, -400, 400)).astype(np.int64)
            F[g][i] = G._m2r(lt2 - kendi_lt, le2 - 1, Dz["n"] - 1)
    ay = G._ay(E["gtar"].to_numpy())
    alt0 = G._tekrar_alt(F[0.0], ay, seed + 7)
    ort = np.nanmean(F[0.0], axis=1)
    R = {"tekrar": tekrar, "ort": float(np.mean(ort)), "ort_sd": float(np.std(ort)),
         "alt_pay": float(np.mean(alt0 > 0)), "temiz": bool(abs(np.mean(ort)) <= 0.005 and np.mean(alt0 > 0) <= 0.10)}
    R["kalibrasyon"] = {"etkisiz_yanlis_alarm": R["alt_pay"]}
    for g in gomulu:
        a = G._tekrar_alt(F[g], ay, seed + 8)
        R["kalibrasyon"][f"+{int(g * 100)}%_yakalama"] = float(np.mean(a > 0))
        R["kalibrasyon"][f"+{int(g * 100)}%_ort_m2r"] = float(np.nanmean(F[g]))
    return R


def zr_pl2(Z: Dict[str, Any], D: Dict[str, Any], tekrar: int = G.gp_TEKRAR, seed: int = zr_TOHUM + 2
           ) -> Dict[str, Any]:
    """PL2 (Z8): aynı hisse, olaysız ve zirveye yakın (EŞ A üyesi) rastgele gün; gerçek getiri OKUNMAZ."""
    E, PS = Z["E"], Z["PA"]
    H = _havuz_kur(PS, zr_MIN_ES_A)
    Dk = H.duzey(PS["r"].to_numpy(), PS["q"].to_numpy(), kendi=True)
    lt, le = H.say(Dk, H.zraw)
    kendi_m2r = G._m2r(lt, le - 1, Dk["n"])
    ho = D["hamZ"]
    key_o = np.sort(ho["j"].to_numpy().astype(np.int64) * 10 ** 6 + ho["p"].to_numpy())
    key_c = PS["j"].to_numpy().astype(np.int64) * 10 ** 6 + PS["p"].to_numpy()
    i = np.searchsorted(key_o, key_c)
    sag = np.where(i < len(key_o), key_o[np.minimum(i, len(key_o) - 1)] - key_c, 10 ** 9)
    sol = np.where(i > 0, key_c - key_o[np.maximum(i - 1, 0)], 10 ** 9)
    uzak = np.minimum(sag, sol) >= G.gp_PL2_UZAK
    yil = G._gun(PS["gtar"].to_numpy()).year.to_numpy()
    icerde = G._hucre(PS["pz"].to_numpy(), yil) != ""
    aday = (Dk["dz"] > 0) & uzak & icerde & np.isfinite(kendi_m2r)
    ai = np.nonzero(aday)[0]
    aj = PS["j"].to_numpy()[ai]
    o = np.argsort(aj, kind="stable"); ai, aj = ai[o], aj[o]
    ej = E["j"].to_numpy()
    bas = np.searchsorted(aj, ej, "left"); son = np.searchsorted(aj, ej, "right"); c = son - bas
    rng = np.random.default_rng(seed)
    F = np.full((tekrar, len(E)), np.nan)
    for t in range(tekrar):
        u = rng.random(len(E))
        pos = bas + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
        v = kendi_m2r[ai[np.minimum(pos, len(ai) - 1)]] if len(ai) else np.full(len(E), np.nan)
        F[t] = np.where(c > 0, v, np.nan)
    with np.errstate(invalid="ignore"):
        pl2_olay = np.nanmean(F, axis=0) if len(E) else np.array([])
    return {"tekrar": tekrar, "pl2_olay": pl2_olay, "gunsuz_olay": int((c == 0).sum()),
            "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None, "aday_gun": int(len(ai))}


def zr_portfoy(E: pd.DataFrame, Z: Dict[str, Any], tekrar: int = G.gp_TEKRAR, seed: int = zr_TOHUM + 3
               ) -> Dict[str, Any]:
    giris = E["gtar"].to_numpy().astype(np.int64); cikis = E["ctar"].to_numpy().astype(np.int64)
    once = (E["pz"].to_numpy().astype(np.int64) * 10 ** 6 + E["j"].to_numpy())
    gercek = G._portfoy(giris, cikis, E["r15"].to_numpy(float), once)
    H = _havuz_kur(Z["PA"], zr_MIN_ES_A)
    Dz = H.duzey(E["r"].to_numpy(), E["q"].to_numpy())
    rng = np.random.default_rng(seed)
    rast = []
    for _ in range(tekrar):
        m = H.uye(Dz, rng.random(len(E)))
        rast.append(G._portfoy(giris, cikis, H.r15[m], once))
    kar = [G._portfoy(giris, cikis, E["r15"].to_numpy(float), rng.random(len(E))) for _ in range(tekrar)]
    rast = np.array(rast); kar = np.array(kar)
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "gercek_rastgele_payi": float(np.mean(rast < gercek)), "sart": bool(gercek > np.percentile(rast, 90)),
            "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95)),
            "karistirma_ort": float(kar.mean())}


def _kat(x: np.ndarray, y: np.ndarray, ay: np.ndarray, seed: int) -> Dict[str, Any]:
    """KAT = ortalama(x) / ortalama(y) (olay payı / eş payı), ay kümeli bootstrap %95."""
    ok = np.isfinite(x) & np.isfinite(y)
    x, y, ay = x[ok], y[ok], ay[ok]
    if len(x) == 0 or y.sum() == 0:
        return {"n": int(len(x)), "olay": None, "es": None, "kat": None, "alt": None, "ust": None}
    kid, K = G._kid(ay)
    W = G._W(K, seed)
    sx = np.bincount(kid, weights=x, minlength=K); sy = np.bincount(kid, weights=y, minlength=K)
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = (W @ sx) / (W @ sy)
    bt = bt[np.isfinite(bt)]
    return {"n": int(len(x)), "olay": float(x.mean()), "es": float(y.mean()), "kat": float(x.mean() / y.mean()),
            "alt": float(np.percentile(bt, 2.5)), "ust": float(np.percentile(bt, 97.5))}


def zr_olasilik(E: pd.DataFrame, seed: int = zr_TOHUM) -> Dict[str, Any]:
    R = G.gp_olasilik(E, seed)             # olay / EŞ A (EK4 W13 satırları)
    ay = G._ay(E["gtar"].to_numpy())
    R["es_B"] = {"once_arti10": float(np.nanmean(E["B_es_u15"])), "once_eksi10": float(np.nanmean(E["B_es_a15"])),
                 "r15_ort": float(np.nanmean(E["B_es_r15"]))}
    m60 = np.isfinite(E["r60"].to_numpy(float))
    R["es_B"]["arti20_60"] = float(np.nanmean(E["B_es_u60"][m60])); R["es_B"]["eksi20_60"] = float(np.nanmean(E["B_es_d60"][m60]))
    R["es_B"]["r60"] = float(np.nanmean(E["B_es_r60"][m60]))
    m = np.isfinite(E["u250"].to_numpy(float))
    R["is_tanimi_250"] = {}
    for ad, ol in (("p100_pencere", "u250"), ("p50_pencere", "d250"), ("p100_250kapanis", "c250x2"),
                   ("p50_250kapanis", "c250h")):
        x = E[ol].to_numpy(float)[m]
        R["is_tanimi_250"][ad] = {"A": _kat(x, E[f"es_{ol}"].to_numpy(float)[m], ay[m], seed + 21),
                                  "B": _kat(x, E[f"B_es_{ol}"].to_numpy(float)[m], ay[m], seed + 22)}
    return R


# ------------------------------------------------------------------ 5) KOMUTLAR
def _zincirler(D, esik=G.gp_ESIK_L):
    bol = G._bolunme_gunleri(D)
    return {a: zr_zincir(D, a, esik, bol) for a in zr_ANA}


def zr_olay() -> Dict[str, Any]:
    zr_kapi()
    D = zr_tablo()
    R = {"tablo_satir": int(len(D["T"])), "sayim": D["sayim"], "aile": {}}
    kim = []
    for a, Z in _zincirler(D).items():
        R["aile"][a] = Z["say"]
        E = Z["E"]
        kol = ["pz", "j", "tar_ns", "p", "hucre", "q", "dz", "es_n", "s60", "dv", "oran", "derin", "uzun", "vor", "ust"]
        X = E[kol].copy()
        X.insert(0, "sembol", [D["sem"][j][1] for j in E["j"]]); X.insert(0, "pazar", [D["sem"][j][0] for j in E["j"]])
        X["t"] = pd.to_datetime(E["tar_ns"].to_numpy()).date
        X.to_csv(os.path.join(zr_SCR, f"olay_{a}_getirisiz.csv"), index=False)
        kim.append(_kimlik(D, E, a))
    pd.concat(kim, ignore_index=True).to_csv(os.path.join(zr_SCR, "olay_kimlik.csv"), index=False)
    _jyaz(R, "olay_sayim.json")
    return R


def _sentetik() -> Dict[str, Any]:
    rng = np.random.default_rng(7)
    n = 400
    tarih = pd.bdate_range("2019-01-01", periods=n)

    def seri(ek: Dict[int, float], hacim_t: float):
        c = 100 + rng.normal(0, 0.3, n)
        c = np.minimum(c, 104.0)
        c[100] = 110.0                                       # eski zirve (pencere t-250 = 100 .. 349 içinde)
        for k, v in ek.items():
            c[k] = v
        o = c * (1 + rng.normal(0, 0.001, n))
        h = np.maximum(o, c) + 0.2; l = np.minimum(o, c) - 0.2
        v = np.full(n, 1e6); v[350] = hacim_t
        return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": v}, index=tarih)
    durum = {"pozitif": seri({350: 112.0}, 3e6),
             "neg_30_gun_once_zirve": seri({320: 111.0, 350: 112.0}, 3e6),
             "neg_esit_kapanis": seri({350: 110.0}, 3e6),
             "neg_hacimsiz": seri({350: 112.0}, 1e6)}
    out = {}
    for ad, df in durum.items():
        R = zr_ozellik(df, kesik=None)
        out[ad] = {"Z": bool(R["Z"].iloc[350]), "ZH": bool(R["ZH"].iloc[350]), "br": bool(R["br"].iloc[350])}
    # EŞ A min 10 gevşetmesi: (r=0, q=2) 4 üye, q 1..3'te 12 üye -> düzey 3; (q=0) 0+...
    r = np.zeros(16, int); q = np.array([2] * 4 + [1] * 4 + [3] * 4 + [0] * 4)
    H = _HavuzZ(r, q, np.arange(16.0), min_es=10)
    dz_a = int(H.duzey([0], [2])["dz"][0]); dz_b = int(H.duzey([0], [4])["dz"][0])
    H5 = _HavuzZ(r, q, np.arange(16.0), min_es=4)
    dz_c = int(H5.duzey([0], [2])["dz"][0])
    gec = (out["pozitif"]["Z"] and out["pozitif"]["ZH"]
           and not out["neg_30_gun_once_zirve"]["Z"] and out["neg_30_gun_once_zirve"]["br"]
           and not out["neg_esit_kapanis"]["Z"] and not out["neg_esit_kapanis"]["br"]
           and out["neg_hacimsiz"]["Z"] and not out["neg_hacimsiz"]["ZH"]
           and dz_a == 3 and dz_b == 0 and dz_c == 2)
    return {"olay": out, "gevsetme": {"q2_min10": dz_a, "q4_min10": dz_b, "q2_min4": dz_c}, "gecti": bool(gec)}


def _kesme(adet: int = 300, seed: int = zr_TOHUM + 9) -> Dict[str, Any]:
    E = pd.read_csv(os.path.join(zr_SCR, "olay_kimlik.csv")).drop_duplicates(["pazar", "sembol", "t"])
    rng = np.random.default_rng(seed)
    sec = E.iloc[rng.choice(len(E), size=min(adet, len(E)), replace=False)]
    kol = ["Z", "ZH", "br", "oran", "zmax", "vmed", "s60", "dv", "crp", "derin", "uzun", "g", "cp"]
    fark, bak, liste = 0, 0, []
    for pz in G.gp_PAZAR:
        S = sec[sec["pazar"] == pz]
        if not len(S):
            continue
        v = G._veri_yukle(pz)
        for s, t in zip(S["sembol"], S["t"]):
            t = pd.Timestamp(t)
            tam = zr_ozellik(v[s]); kes = zr_ozellik(v[s][v[s].index <= t])
            a = tam.loc[t, kol].to_numpy(float); b = kes.loc[t, kol].to_numpy(float)
            bak += 1
            if not np.allclose(np.nan_to_num(a, nan=-9), np.nan_to_num(b, nan=-9), rtol=1e-10, atol=1e-10):
                fark += 1; liste.append([pz, s, str(t.date())])
        del v
    return {"bakilan": bak, "fark": fark, "fark_liste": liste[:20], "gecti": fark == 0}


def _elle(adet: int = 3, seed: int = zr_TOHUM + 13) -> Dict[str, Any]:
    """Z13: ham panelden ayrı kodla (düz döngü) rastgele 3 Z olayının yeniden kurulması."""
    E = pd.read_csv(os.path.join(zr_SCR, "olay_Z_getirisiz.csv"))
    rng = np.random.default_rng(seed)
    sec = E.iloc[rng.choice(len(E), size=adet, replace=False)]
    out = []
    for pz, s, t in zip(sec["pazar"], sec["sembol"], sec["t"]):
        df = G._veri_yukle(pz)[s]
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = df[(df.index <= G.gp_KESIK) & (df["Volume"] > 0) & (df["High"] > df["Low"])]
        c = (df["Adj Close"] if "Adj Close" in df.columns else df["Close"]).to_numpy(float)
        i = int(np.nonzero(df.index == pd.Timestamp(t))[0][0])
        zirve = max(c[i - 250:i])
        taze = all(not (c[k] > max(c[k - 250:k])) for k in range(i - 60, i))
        hor = float(df["Volume"].iloc[i] / np.median(df["Volume"].to_numpy(float)[i - 60:i]))
        out.append({"pazar": pz, "sembol": s, "t": t, "kapanis": round(float(c[i]), 4), "onceki_zirve": round(float(zirve), 4),
                    "kirilim": bool(c[i] > zirve), "son60_kirilim_yok": bool(taze), "bar": i, "hacim_orani": round(hor, 2),
                    "Z_teyit": bool(c[i] > zirve and taze and i >= 310)})
    return {"olaylar": out, "gecti": all(o["Z_teyit"] for o in out)}


def zr_test() -> Dict[str, Any]:
    zr_kapi()
    S = _sentetik()
    K = _kesme()
    El = _elle()
    R = {"sentetik": S, "kesme": K, "elle": El, "gecti": bool(S["gecti"] and K["gecti"] and El["gecti"])}
    _jyaz(R, "test.json")
    return R


def zr_plasebo() -> Dict[str, Any]:
    zr_kapi()
    tj = os.path.join(zr_SCR, "test.json")
    if not os.path.exists(tj) or not json.load(open(tj))["gecti"]:
        raise ZRHata("test geçmeden plasebo koşmaz")
    D = zr_tablo()
    R = {}
    for a, Z in _zincirler(D).items():
        t0 = time.time()
        p1 = zr_pl1(Z)
        p2 = zr_pl2(Z, D)
        np.save(os.path.join(zr_SCR, f"pl2_{a}.npy"), p2["pl2_olay"])
        R[a] = {"pl1": p1, "pl2": {k: v for k, v in p2.items() if k != "pl2_olay"}}
        _log.info("plasebo %s: %.0f sn", a, time.time() - t0)
    _jyaz(R, "plasebo.json")
    return R


def _spearman(x, y) -> Optional[float]:
    x = pd.Series(np.asarray(x, float)); y = pd.Series(np.asarray(y, float))
    ok = x.notna() & y.notna() & np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 30:
        return None
    return float(x[ok].rank().corr(y[ok].rank()))


def zr_kos() -> Dict[str, Any]:
    zr_kapi()
    isaret = os.path.join(zr_SCR, "kos_bitti.json")
    if os.path.exists(isaret):
        raise ZRHata("gerçek ölçüm BİR KEZ: kos zaten koştu (kos_bitti.json)")
    pj = os.path.join(zr_SCR, "plasebo.json")
    if not os.path.exists(pj):
        raise ZRHata("plasebo koşmadan kos koşmaz")
    PL = json.load(open(pj))
    _jyaz({"basladi": pd.Timestamp.now().isoformat()}, "kos_bitti.json")
    D = zr_tablo()
    sem = D["sem"]
    R: Dict[str, Any] = {"surum": "iz_ara_zirve 1.0", "aile": {}, "bilgi": {}}
    bol = G._bolunme_gunleri(D)
    for a in zr_ANA:
        Z = zr_zincir(D, a, G.gp_ESIK_L, bol)
        E = zr_olc(Z)
        out = E.copy()
        out.insert(0, "sembol", [sem[j][1] for j in E["j"]]); out.insert(0, "pazar", [sem[j][0] for j in E["j"]])
        out["t"] = pd.to_datetime(E["tar_ns"].to_numpy()).date
        out["giris_gunu"] = G._gun(E["gtar"].to_numpy()).date
        out["cikis_gunu"] = G._gun(E["ctar"].to_numpy()).date
        out[["pazar", "sembol", "t", "giris_gunu", "cikis_gunu", "hucre", "q", "dz", "es_n", "s60", "oran", "derin",
             "uzun", "vor", "ust", "z", "m2r", "r15", "es_r15", "fark", "B_m2r", "B_es_n", "B_es_r15", "h15", "r60",
             "es_r60"]].to_csv(os.path.join(zr_SCR, f"satir_{a}.csv"), index=False)
        pl1 = PL[a]["pl1"]
        pl2 = PL[a]["pl2"]; pl2["pl2_olay"] = np.load(os.path.join(zr_SCR, f"pl2_{a}.npy"))
        port = zr_portfoy(E, Z)
        K = G.gp_karar(E, pl1, pl2, port)
        K["olasilik"] = zr_olasilik(E)
        K["say"] = Z["say"]
        R["aile"][a] = K
        # bilgi kolları (Z11)
        B: Dict[str, Any] = {}
        B["es_B"] = G._ozet(E.assign(m2r=E["B_m2r"], es_r15=E["B_es_r15"], fark=E["B_fark"])[E["B_m2r"].notna()])
        kes = np.nanpercentile(E["derin"].to_numpy(float), [100 / 3, 200 / 3])
        dr = E["derin"].to_numpy(float)
        B["derinlik_kesim"] = [float(kes[0]), float(kes[1])]
        for ad, m in (("derin alt 1/3 (en derin baz)", dr <= kes[0]), ("derin orta 1/3", (dr > kes[0]) & (dr <= kes[1])),
                      ("derin üst 1/3 (en sığ baz)", dr > kes[1])):
            B[ad] = G._ozet(E[m])
        uz = E["uzun"].to_numpy()
        for ad, m in (("uzunluk 60-120", (uz >= 60) & (uz <= 120)), ("uzunluk 121-250", (uz >= 121) & (uz <= 250)),
                      ("uzunluk 250+", uz > 250)):
            B[ad] = G._ozet(E[m]) if m.sum() else {"n": 0}
        us = E["ust"].to_numpy(bool)
        B["kapanış üst yarı"] = G._ozet(E[us]); B["kapanış alt yarı"] = G._ozet(E[~us])
        B["doz_spearman"] = {"m2r~derin": _spearman(E["derin"], E["m2r"]), "m2r~uzun": _spearman(E["uzun"], E["m2r"]),
                             "m2r~hacim_orani": _spearman(E["vor"], E["m2r"])}
        Z5 = zr_zincir(D, a, G.gp_ESIK_B, bol)
        B[">= 5 M"] = {**G._ozet(zr_olc(Z5)), "say": Z5["say"]}
        R["bilgi"][a] = B
        _log.info("kos %s: n %d", a, len(E))
    R["dogrula"] = _dogrula()
    G._jyaz(R, os.path.basename(zr_SONUC), zr_DIZIN)
    _jyaz({"bitti": pd.Timestamp.now().isoformat()}, "kos_bitti.json")
    return R


def _dogrula() -> Dict[str, Any]:
    """K11: satır dosyasından bağımsız kısa kodla birleşik M2r, ham fark ve hücreler."""
    out = {}
    for a in zr_ANA:
        x = pd.read_csv(os.path.join(zr_SCR, f"satir_{a}.csv"))
        out[a] = {"n": int(len(x)), "m2r_ort": float(x["m2r"].mean()),
                  "ham_fark_ort": float((x["r15"] - x["es_r15"]).mean()),
                  "hucre": {h: float(g["m2r"].mean()) for h, g in x.groupby("hucre")}}
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_zr(_once=_CK_ONCE_ZR, _dosya="iz_ara_zirve.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZR", {})
    atla = ("_CK_ONCE_ZR", "_CK_KAYIT_ZR", "_cakisma_kontrol_zr", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations",
           "Any", "Dict", "Optional", "Tuple", "_log", "G", "_jyaz", "_kimlik", "_havuz_kur", "_sentetik", "_kesme",
           "_zincirler", "_dogrula")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zr()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama K4: yeni 52 hafta zirvesi kırılımı")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": zr_olay, "test": zr_test, "plasebo": zr_plasebo, "kos": zr_kos}[a.komut]
        R = f()
        print(json.dumps(G._temiz(R), ensure_ascii=False, indent=1, default=str)[:30000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except ZRHata as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
