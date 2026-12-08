# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 / K1 — DİPTE HAFTALIK SIKIŞMA (ASPN TEZİ, DÜZELTİLMİŞ TANIM; EK6).

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA_EK6_DIPTE_SIKISMA_ON_KAYIT_2026-12-08.md (84195b3), ekidir:
IZ_ARA_EK5_HAFTALIK_SIKISMA_ON_KAYIT_2026-12-08.md (8f7e104) + IZ_ARA_IS_TANIMI_2026-12-07.md.
Uygulama ayrıntıları: IZ_ARA_SIKISMA2_KONTROL.md (V1-V12) + IZ_ARA_SIKISMA_KONTROL.md (U1-U22).

EK5 kodu (iz_ara_sikisma.py) DEĞİŞTİRİLMEZ; veri hazırlığı (sk_panel, sk_panel_kur), göstergeler (_sk_tek_seri),
tekilleştirme (sk_tekil, sk_onceki_yok), hücre (sk_hucre) içe aktarılarak AYNEN kullanılır.

AŞAMA A (göz kapısı; GETİRİ YOK):  python iz_ara_sikisma2.py test | olay | levha
  Aşama A komutları ileri getiri / sonrası fiyat işlevi ÇAĞIRMAZ (EK5 sk_gostergeler dahil).
AŞAMA B (yalnız ana model göz kapısından sonra ister):  python iz_ara_sikisma2.py plasebo | kos
  Aşama B kapısı: ana modelin göz kapısı yargısı (IZ_ARA_SIKISMA2_GOZ_2026-12-08.md, 557f259) commit edilmiş olmalı.

Önek `s2_`; yüklenirken bellekteki bir adı ezerse duran çakışma kapısı.
Satır / olay dosyaları IA_SCR/sikisma2/ altında (repoya girmez).
"""
from __future__ import annotations

_CK_ONCE_S2 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_S2_BURASI = os.path.dirname(os.path.abspath(__file__))
if _S2_BURASI not in sys.path:
    sys.path.insert(0, _S2_BURASI)
import iz_ara_sikisma as SK  # noqa: E402  (EK5; değiştirilmez)

# ------------------------------------------------------------------ SABİTLER (EK6; ön kayıttan)
S2_SURUM = "iz_ara_sikisma2 1.1 (2026-12-08; Devir 2 / K1; aşama A + B)"
S2_DIR = os.path.join(SK.SK_IA_SCR, "sikisma2")
S2_KONTROL = os.path.join(_S2_BURASI, "IZ_ARA_SIKISMA2_KONTROL.md")
S2_SONUC_JSON = os.path.join(_S2_BURASI, "iz_ara_sikisma2_sonuc.json")
S2_YER = 0.50            # kapanış / 104 hafta tepe <= 0,50
S2_DERIN = 0.25          # <= 0,25 derin; (0,25; 0,50] orta
S2_TEPE_N, S2_TEPE_MIN = 104, 52
S2_LEVHA_N, S2_LEVHA_TOHUM, S2_LEVHA_HAFTA = 24, 20261208, 104
S2_GOZ_KAPISI = os.path.join(_S2_BURASI, "IZ_ARA_SIKISMA2_GOZ_2026-12-08.md")   # 557f259 (V13)

s2_log = logging.getLogger("iz_ara_sikisma2")
if not s2_log.handlers:
    _h2 = logging.StreamHandler(sys.stderr)
    _h2.setFormatter(logging.Formatter("%(asctime)s s2 %(levelname)s %(message)s", "%H:%M:%S"))
    s2_log.addHandler(_h2)
    s2_log.setLevel(logging.INFO)


class S2Hata(RuntimeError):
    """Dipte sıkışma ölçümü hatası (veri / sıra / kapı)."""


def s2_kapi() -> None:
    """Kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR satırda başlamaz."""
    if SK.SK_REPO not in sys.path:
        sys.path.insert(0, SK.SK_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(S2_KONTROL)


# ------------------------------------------------------------------ GÖSTERGELER (yalnız t'ye kadar; V1-V5)
def s2_tepe(c: np.ndarray) -> np.ndarray:
    """Son 104 geçerli haftanın (t dahil) en yüksek haftalık kapanışı; en az 52 geçerli hafta (V2)."""
    out = np.full(len(c), np.nan)
    ix = np.nonzero(np.isfinite(c))[0]
    if len(ix):
        out[ix] = pd.Series(c[ix]).rolling(S2_TEPE_N, min_periods=S2_TEPE_MIN).max().to_numpy()
    return out


def s2_gostergeler(P: Dict[str, Any]) -> None:
    """P'ye yalnız geçmiş veriyle göstergeler + S2 olayı + EŞ A havuz maskesi ekler. İleri getiri YOK."""
    t0 = time.time()
    C, V = P["C"], P["V"]
    W, N = C.shape
    keys = ("mid", "up", "lo", "bw", "pay52", "s52", "kon3")
    G = {k: (np.zeros((W, N), bool) if k == "kon3" else np.full((W, N), np.nan)) for k in keys}
    tepe = np.full((W, N), np.nan)
    for j in range(N):
        o = SK._sk_tek_seri(C[:, j], V[:, j])
        for k in keys:
            G[k][:, j] = o[k]
        tepe[:, j] = s2_tepe(C[:, j])
    P.update(G)
    P["tepe"] = tepe
    with np.errstate(invalid="ignore", divide="ignore"):
        P["oran"] = C / tepe
        P["yer"] = np.isfinite(P["oran"]) & (P["oran"] <= S2_YER)
        P["sik"] = P["pay52"] <= SK.SK_PAY_ESIK
        P["S2"] = P["sik"] & P["kon3"] & P["yer"]
        P["derin"] = P["yer"] & (P["oran"] <= S2_DERIN)
    P["EV2"] = SK.sk_tekil(P["S2"])                      # ham S2 üzerinde, likiditeden bağımsız (V3)
    P["noS2_15"] = SK.sk_onceki_yok(P["EV2"])            # [t-15, t] tekil S2 olayı yok
    # oynaklık üçte biri: likit VE YER VE s52 tanımlı hisseler içinde (V5)
    s = np.where(P["lik"] & P["yer"] & np.isfinite(P["s52"]), P["s52"], np.nan)
    rk = pd.DataFrame(s).rank(axis=1, pct=True).to_numpy()
    P["Q3"] = np.where(np.isfinite(rk), np.minimum(np.ceil(rk * 3) - 1, 2), -1).astype(np.int8)
    with np.errstate(invalid="ignore"):
        P["havA"] = P["lik"] & P["yer"] & P["kon3"] & (P["pay52"] > SK.SK_PAY_ES) & P["noS2_15"]
    s2_log.info("%s göstergeler %.1f sn; ham S2 %d, tekil S2 %d", P.get("pazar"), time.time() - t0,
                int(P["S2"].sum()), int(P["EV2"].sum()))


_S2_BELLEK: Dict[str, Any] = {}


def s2_yukle(pazar: str) -> Dict[str, Any]:
    """EK5 haftalık paneli (sk_panel; önbellek) + aşama A göstergeleri. sk_gostergeler ÇAĞRILMAZ."""
    if pazar not in _S2_BELLEK:
        P = SK.sk_panel(pazar)
        s2_gostergeler(P)
        _S2_BELLEK[pazar] = P
    return _S2_BELLEK[pazar]


# ------------------------------------------------------------------ EŞ A (V6; yalnız sayım)
def s2_esA(P: Dict[str, Any], w: int, j: int, maske: Optional[np.ndarray] = None) -> Tuple[np.ndarray, int]:
    """Olay (w, j) için EŞ A üyeleri ve düzey (1: aynı üçte bir; 2: komşu üçte bir; 3: + öteki derinlik; 0: yok).
    maske (W x N) verilirse havuz o maskedir (aşama B: EŞ A / EŞ B; ölçülebilir ve kirli olmayan)."""
    q = int(P["Q3"][w, j])
    if q < 0:
        return np.array([], int), 0
    d = bool(P["derin"][w, j])
    Q = P["Q3"][w].astype(int); H = (P["havA"] if maske is None else maske)[w]; D = P["derin"][w]
    for lvl, m in ((1, H & (Q == q) & (D == d)),
                   (2, H & (Q >= 0) & (np.abs(Q - q) <= 1) & (D == d)),
                   (3, H & (Q >= 0) & (np.abs(Q - q) <= 1))):
        u = np.nonzero(m)[0]
        u = u[u != j]
        if len(u) >= SK.SK_MIN_ES:
            return u, lvl
    return np.array([], int), 0


def s2_olay_tablosu(P: Dict[str, Any], haric_aspn: bool = True) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Ana S2 olayları (tekil, likit, ASPN değil) + hücre + derinlik + EŞ A sayısı. Getiri okunmaz."""
    W = P["C"].shape[0]
    w, j = np.nonzero(P["EV2"])
    say = {"tekil_ham": int(len(w))}
    lk = P["lik"][w, j]; say["likit_degil"] = int((~lk).sum()); w, j = w[lk], j[lk]
    say["aspn"] = 0
    if haric_aspn and "ASPN" in P["sem"]:
        a = P["sem"].index("ASPN"); m = j != a; say["aspn"] = int((~m).sum()); w, j = w[m], j[m]
    o = np.lexsort((j, w)); w, j = w[o], j[o]
    rows = []
    say.update(giris_haftasi_yok=0, hucre_disi=0, es_yok=0)
    for a, b in zip(w, j):
        if a + 1 >= W or P["gun"][a + 1, b] < 0:
            say["giris_haftasi_yok"] += 1; continue
        gg = P["cal"][int(P["gun"][a + 1, b])]                  # yalnız tarih (V4)
        h = SK.sk_hucre(P["pazar"], gg)
        if h is None:
            say["hucre_disi"] += 1; continue
        u, lvl = s2_esA(P, int(a), int(b))
        rows.append({"pazar": P["pazar"], "sembol": P["sem"][b], "t": P["grid"][a], "w": int(a), "j": int(b),
                     "giris_gunu": gg, "hucre": h, "derinlik": "derin" if P["derin"][a, b] else "orta",
                     "oran": float(P["oran"][a, b]), "bw": float(P["bw"][a, b]), "pay52": float(P["pay52"][a, b]),
                     "q3": int(P["Q3"][a, b]), "esA_duzey": int(lvl), "esA_n": int(len(u)),
                     "ufuk15_takvim": bool(a + SK.SK_H1 <= W - 1), "ufuk26_takvim": bool(a + SK.SK_H2 <= W - 1)})
        if lvl == 0:
            say["es_yok"] += 1
    df = pd.DataFrame(rows)
    say["hucre_ici"] = int(len(df)); say["esA_var"] = int((df["esA_duzey"] > 0).sum()) if len(df) else 0
    return df, say


# ------------------------------------------------------------------ TEST (ASPN + sentetik + kesme + elle)
def s2_aspn_kapi() -> Dict[str, Any]:
    """V9: ayrı indirilen düzeltilmemiş Yahoo ASPN serisinde bilinen cevaplar (EK5 okumasıyla aynı)."""
    d = pd.read_csv(SK.SK_ASPN, index_col=0, parse_dates=True)
    d = d[["Open", "High", "Low", "Close", "Volume"]].copy()
    d["Adj Close"] = d["Close"]
    grid = SK.sk_grid(pd.Timestamp("2026-12-11"))
    P = SK.sk_panel_kur({"ASPN": d}, "TEST", kesik=None, grid=grid)
    P["lik"] = np.ones_like(P["C"], bool)
    s2_gostergeler(P)
    g = P["grid"]
    w10 = int(np.nonzero(g == pd.Timestamp("2026-04-10"))[0][0])
    v = {k: (bool(P[k][w10, 0]) if P[k].dtype == bool else float(P[k][w10, 0]))
         for k in ("C", "bw", "pay52", "tepe", "oran", "kon3", "yer", "S2", "EV2")}
    onceki = bool(P["S2"][w10 - 15:w10, 0].any())
    ates = [str(g[w].date()) for w in np.nonzero(P["EV2"][:, 0])[0]]
    sart = {"kapanis 3,34": abs(v["C"] - 3.34) < 0.006, "BW 0,306": abs(v["bw"] - 0.306) < 0.0015,
            "PAY52 0,04": abs(v["pay52"] - 0.04) < 0.01, "kapanis / tepe 0,111": abs(v["oran"] - 0.111) < 0.0015,
            "S2 ilk kez (onceki 15 haftada S2 yok)": v["S2"] and v["EV2"] and not onceki}
    return {"degerler": v, "sartlar": sart, "tekil_S2_haftalari": ates, "gecti": bool(all(sart.values()))}


def _s2_gunluk(kapanis: np.ndarray, bas="2015-01-05") -> pd.DataFrame:
    return SK._sentetik_df(kapanis, bas)


def s2_sentetik() -> Dict[str, Any]:
    """V10: pozitif (dipte daralan bant + konum) yakalanır; tepe / konum yok / bant geniş yakalanmaz."""
    rng = np.random.default_rng(3)
    on = 30 * np.exp(rng.normal(0, 0.03, 60))                       # tepe düzeyi
    cok = np.exp(np.linspace(np.log(30), np.log(10), 11))[1:]        # 10 haftada sert düşüş
    dar = 10 * (1 + rng.normal(0, 1, 30) * np.linspace(0.03, 0.003, 30))
    m0, sd0 = np.mean(dar[-17:]), np.std(dar[-17:])
    ust3 = np.array([m0 + 0.3 * sd0, m0 + 0.4 * sd0, m0 + 0.5 * sd0])
    alt3 = np.array([m0 - 0.3 * sd0, m0 - 0.4 * sd0, m0 - 0.5 * sd0])
    poz = np.r_[on, cok, dar, ust3]
    kyok = np.r_[on, cok, dar, alt3]
    yuk = np.exp(np.linspace(np.log(5), np.log(10), 70)) * np.exp(rng.normal(0, 0.03, 70))
    tepe = np.r_[yuk, dar, ust3]                                      # aynı sıkışma, tepede
    gen = 10 * (1 + rng.normal(0, 1, 30) * np.linspace(0.02, 0.15, 30))   # dipte genişleyen bant
    base = np.r_[on, cok, gen]
    mm, ss = np.mean(base[-17:]), np.std(base[-17:])
    genis = np.r_[base, [mm + 0.2 * ss, mm + 0.25 * ss, mm + 0.3 * ss]]
    veri = {"POZ": _s2_gunluk(poz), "TEPE": _s2_gunluk(tepe), "KONUMYOK": _s2_gunluk(kyok), "GENIS": _s2_gunluk(genis)}
    P = SK.sk_panel_kur(veri, "TEST", kesik=pd.Timestamp("2026-08-31"))
    P["lik"] = np.ones_like(P["C"], bool)
    s2_gostergeler(P)
    det = {}
    for s in veri:
        j = P["sem"].index(s); w = int(np.nonzero(np.isfinite(P["C"][:, j]))[0][-1])
        det[s] = {"S2": bool(P["S2"][w, j]), "pay52": float(P["pay52"][w, j]), "kon3": bool(P["kon3"][w, j]),
                  "yer": bool(P["yer"][w, j]), "oran": float(P["oran"][w, j])}
    ok = (det["POZ"]["S2"] and not det["TEPE"]["S2"] and not det["KONUMYOK"]["S2"] and not det["GENIS"]["S2"]
          # negatifler doğru nedenden düşmeli (öteki iki şart tutarken)
          and (not det["TEPE"]["yer"]) and det["TEPE"]["pay52"] <= 0.10 and det["TEPE"]["kon3"]
          and (not det["KONUMYOK"]["kon3"]) and det["KONUMYOK"]["yer"] and det["KONUMYOK"]["pay52"] <= 0.10
          and det["GENIS"]["pay52"] > 0.10 and det["GENIS"]["yer"] and det["GENIS"]["kon3"])
    # tekilleştirme: 40 hafta süren S2 -> olay 5, 21, 37
    S = np.zeros((60, 1), bool); S[5:45] = True
    tek = np.nonzero(SK.sk_tekil(S)[:, 0])[0].tolist()
    return {"sentetik": det, "sentetik_gecti": bool(ok), "tekil": tek, "tekil_gecti": tek == [5, 21, 37]}


def _s2_veri_yukle() -> Dict[str, Dict[str, pd.DataFrame]]:
    return {"ABD": pickle.load(open(SK.SK_FIYAT_ABD, "rb"))["veri"], "AVR": pickle.load(open(SK.SK_FIYAT_AVR, "rb"))}


def s2_kesme(veri, n=200, seed=7) -> Dict[str, Any]:
    """V10: rastgele 200 tekil S2 olayında hissenin günlük verisi t haftasından sonra silinince her şey aynı."""
    rng = np.random.default_rng(seed)
    lst = []
    for pz in ("ABD", "AVR"):
        P = s2_yukle(pz)
        w, j = np.nonzero(P["EV2"])
        lst += [(pz, int(a), int(b)) for a, b in zip(w, j)]
    sec = rng.choice(len(lst), min(n, len(lst)), replace=False)
    fark, detay = 0, []
    for k in sec:
        pz, w, j = lst[k]
        P = _S2_BELLEK[pz]; s = P["sem"][j]; t = P["grid"][w]
        df = veri[pz][s]; df = df[df.index <= t]
        Q = SK.sk_panel_kur({s: df}, "TEST", kesik=None, grid=P["grid"])
        Q["lik"] = np.ones_like(Q["C"], bool)
        s2_gostergeler(Q)
        ayni = True
        for key in ("pay52", "bw", "s52", "mid", "up", "tepe", "oran"):
            a, b = P[key][w, j], Q[key][w, 0]
            if not ((np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-9 * max(1, abs(a))):
                ayni = False
        for key in ("S2", "EV2", "kon3", "yer", "derin"):
            if bool(P[key][w, j]) != bool(Q[key][w, 0]):
                ayni = False
        if not ayni:
            fark += 1; detay.append((pz, s, str(t.date())))
    return {"n": int(len(sec)), "fark": fark, "ornek": detay[:5], "gecti": fark == 0}


def s2_elle(veri, seed=5) -> Dict[str, Any]:
    """K10: rastgele 3 tekil S2 olayının t haftası mumu günlük ham satırlardan elle yeniden kurulur (ABD)."""
    rng = np.random.default_rng(seed)
    P = s2_yukle("ABD"); d = veri["ABD"]
    w, j = np.nonzero(P["EV2"])
    out, ok = [], True
    for k in rng.choice(len(w), 3, replace=False):
        s = P["sem"][j[k]]; t = P["grid"][w[k]]
        x = d[s]; x = x[(x.index > t - pd.Timedelta(days=7)) & (x.index <= t)]
        x = x[(x["Volume"] > 0) & (x["High"] > x["Low"])]
        f = x["Adj Close"] / x["Close"]
        c = float(x["Close"].iloc[-1] * f.iloc[-1]); o = float(x["Open"].iloc[0] * f.iloc[0])
        h = float((x["High"] * f).max()); lo = float((x["Low"] * f).min())
        pc = (P["C"][w[k], j[k]], P["O"][w[k], j[k]], P["H"][w[k], j[k]], P["L"][w[k], j[k]])
        e = all(abs(a - b) <= 1e-9 * abs(a) for a, b in zip((c, o, h, lo), pc))
        ok &= e
        out.append({"ayni": bool(e)})
    return {"ornek": out, "gecti": bool(ok)}


def s2_test() -> Dict[str, Any]:
    s2_kapi()
    os.makedirs(S2_DIR, exist_ok=True)
    R: Dict[str, Any] = {"surum": S2_SURUM}
    R["aspn"] = s2_aspn_kapi()
    R.update(s2_sentetik())
    veri = _s2_veri_yukle()
    R["kesme"] = s2_kesme(veri)
    R["elle"] = s2_elle(veri)
    del veri
    # ASPN panelde (düzeltilmiş; örneklem dışı): tekil S2 haftaları
    P = _S2_BELLEK["ABD"]
    if "ASPN" in P["sem"]:
        a = P["sem"].index("ASPN")
        R["aspn_panel_tekil_S2"] = [{"t": str(P["grid"][w].date()), "likit": bool(P["lik"][w, a]),
                                     "oran": float(P["oran"][w, a]), "pay52": float(P["pay52"][w, a])}
                                    for w in np.nonzero(P["EV2"][:, a])[0]]
    R["gecti"] = bool(R["aspn"]["gecti"] and R["sentetik_gecti"] and R["tekil_gecti"] and R["kesme"]["gecti"]
                      and R["elle"]["gecti"])
    json.dump(SK.sk_json(R), open(os.path.join(S2_DIR, "test_sonuc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(SK.sk_json(R), ensure_ascii=False, indent=1))
    return R


# ------------------------------------------------------------------ OLAY KOMUTU (getiri okunmadan)
def s2_olay_komut() -> Dict[str, Any]:
    s2_kapi()
    tj = os.path.join(S2_DIR, "test_sonuc.json")
    if not os.path.exists(tj) or not json.load(open(tj, encoding="utf-8")).get("gecti"):
        raise S2Hata("SIRA: test (ASPN kapısı dahil) geçmeden olay tablosu yok")
    parca, say = [], {}
    for pz in ("ABD", "AVR"):
        P = s2_yukle(pz)
        df, s = s2_olay_tablosu(P)
        parca.append(df); say[pz] = s
    df = pd.concat(parca, ignore_index=True)
    df.assign(t=pd.to_datetime(df["t"]).dt.strftime("%Y-%m-%d"),
              giris_gunu=pd.to_datetime(df["giris_gunu"]).dt.strftime("%Y-%m-%d")).to_csv(
        os.path.join(S2_DIR, "olay_S2_tam.csv"), index=False)
    # kimlik kopyası: bütün ana olaylar (likit, tekil, ASPN hariç), hücre / eşten bağımsız
    kim = []
    for pz in ("ABD", "AVR"):
        P = _S2_BELLEK[pz]
        w, j = np.nonzero(P["EV2"]); m = P["lik"][w, j]; w, j = w[m], j[m]
        if "ASPN" in P["sem"]:
            a = P["sem"].index("ASPN"); mm = j != a; w, j = w[mm], j[mm]
        kim.append(pd.DataFrame({"pazar": pz, "sembol": [P["sem"][x] for x in j], "t": P["grid"][w]}))
    K = pd.concat(kim, ignore_index=True)
    K["t"] = pd.to_datetime(K["t"]).dt.strftime("%Y-%m-%d")
    K = K.sort_values(["pazar", "t", "sembol"]).reset_index(drop=True)
    K.to_csv(os.path.join(S2_DIR, "olay_S2_kimlik.csv"), index=False)
    out: Dict[str, Any] = {"surum": S2_SURUM, "sayac": say, "kimlik_n": int(len(K))}
    out["pazar_hucre_derinlik"] = {f"{p} | {h} | {d}": int(n) for (p, h, d), n in
                                   df.groupby(["pazar", "hucre", "derinlik"]).size().items()}
    out["pazar_hucre"] = {f"{p} | {h}": int(n) for (p, h), n in df.groupby(["pazar", "hucre"]).size().items()}
    out["derinlik"] = df["derinlik"].value_counts().to_dict()
    e = df[df["esA_duzey"] > 0]
    out["esA"] = {"olay_hucre_ici": int(len(df)), "es_bulunamayan": int((df["esA_duzey"] == 0).sum()),
                  "duzey": {str(k): int(v) for k, v in df["esA_duzey"].value_counts().sort_index().items()},
                  "es_n_ortanca": float(e["esA_n"].median()) if len(e) else None,
                  "es_n_ceyrek": [float(e["esA_n"].quantile(.25)), float(e["esA_n"].quantile(.75))] if len(e) else None,
                  "pazar_es_bulunamayan": {pz: int(((df["pazar"] == pz) & (df["esA_duzey"] == 0)).sum()) for pz in ("ABD", "AVR")}}
    out["ufuk_takvim"] = {"H1_15hafta_izgarada": int(e["ufuk15_takvim"].sum()), "H2_26hafta_izgarada": int(e["ufuk26_takvim"].sum())}
    # K11: kimlik kopyasından bağımsız kısa sayım
    K2 = pd.read_csv(os.path.join(S2_DIR, "olay_S2_kimlik.csv"))
    out["K11_kimlik_pazar"] = K2["pazar"].value_counts().to_dict()
    out["K11_tutarli"] = bool(sum(out["K11_kimlik_pazar"].values()) ==
                              sum(say[p]["tekil_ham"] - say[p]["likit_degil"] - say[p]["aspn"] for p in say))
    json.dump(SK.sk_json(out), open(os.path.join(S2_DIR, "olay_sayim.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(SK.sk_json(out), ensure_ascii=False, indent=1))
    return out


# ------------------------------------------------------------------ LEVHA (adsız; t'de kesik; V11)
def _s2_hucre_ciz(ax, axv, P, w, j, no) -> None:
    a = max(0, w - (S2_LEVHA_HAFTA - 1))
    sl = slice(a, w + 1)                                         # t dahil; SONRASI YOK
    O, H, L, C, V = (P[k][sl, j] for k in ("O", "H", "L", "C", "V"))
    mid, up, lo = P["mid"][sl, j], P["up"][sl, j], P["lo"][sl, j]
    x = np.arange(a, w + 1) - w                                 # hafta sayacı (-103 .. 0)
    ok = np.isfinite(C) & np.isfinite(O) & np.isfinite(H) & np.isfinite(L)
    yuk = ok & (C >= O); dus = ok & (C < O)
    ax.vlines(x[ok], L[ok], H[ok], color="#444444", linewidth=0.6, zorder=2)
    for m, renk in ((yuk, "#2e8b57"), (dus, "#c0392b")):
        bot = np.minimum(O[m], C[m]); hei = np.maximum(np.abs(C[m] - O[m]), 1e-12)
        ax.bar(x[m], hei, bottom=bot, width=0.7, color=renk, edgecolor=renk, linewidth=0.4, zorder=3)
    for arr, st in ((up, "-"), (mid, "--"), (lo, "-")):
        ax.plot(x, arr, color="#9a9a9a", linewidth=0.9, linestyle=st, zorder=1)
    ymin = np.nanmin(L[ok]); ymax = np.nanmax(H[ok])
    pad = 0.03 * (ymax - ymin if ymax > ymin else max(ymax, 1e-6))
    ax.set_ylim(ymin - pad, ymax + pad)                         # doğrusal eksen, sınır mumlardan
    ax.set_xlim(x[0] - 1, 1)
    ax.set_title(f"{no}   BW={P['bw'][w, j]:.3f}  C/tepe={P['oran'][w, j]:.3f}", fontsize=10)
    ax.tick_params(labelsize=7, labelbottom=False)
    ax.grid(alpha=0.25)
    vv = np.where(np.isfinite(V), V, 0.0)
    axv.bar(x, vv, width=0.7, color="#7f8c9d")
    axv.set_xlim(x[0] - 1, 1); axv.set_yticks([])
    axv.tick_params(labelsize=7)


def s2_levha_komut() -> Dict[str, Any]:
    s2_kapi()
    sj = os.path.join(S2_DIR, "olay_sayim.json")
    if not os.path.exists(sj):
        raise S2Hata("SIRA: önce olay tablosu")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    parca = []
    for pz in ("ABD", "AVR"):
        P = s2_yukle(pz)
        df, _ = s2_olay_tablosu(P)
        parca.append(df)
    df = pd.concat(parca, ignore_index=True)
    nuf = df[df["esA_duzey"] > 0].sort_values(["pazar", "t", "sembol"]).reset_index(drop=True)
    n_abd = int(round(S2_LEVHA_N * (nuf["pazar"] == "ABD").mean())); n_avr = S2_LEVHA_N - n_abd
    rng = np.random.default_rng(S2_LEVHA_TOHUM)
    ia = nuf.index[nuf["pazar"] == "ABD"].to_numpy(); iv = nuf.index[nuf["pazar"] == "AVR"].to_numpy()
    sec = np.r_[rng.choice(ia, n_abd, replace=False), rng.choice(iv, min(n_avr, len(iv)), replace=False)]
    rng.shuffle(sec)
    anahtar, yollar = {}, []
    for p in range(0, len(sec), 6):
        fig = plt.figure(figsize=(8, 10), dpi=200)
        gs = GridSpec(6, 2, figure=fig, height_ratios=[3, 1] * 3, hspace=0.45, wspace=0.18,
                      left=0.06, right=0.98, top=0.96, bottom=0.04)
        for k, i in enumerate(sec[p:p + 6]):
            no = p + k + 1
            r = nuf.loc[i]
            P = _S2_BELLEK[r["pazar"]]
            rr, cc = divmod(k, 2)
            ax = fig.add_subplot(gs[2 * rr, cc]); axv = fig.add_subplot(gs[2 * rr + 1, cc], sharex=ax)
            _s2_hucre_ciz(ax, axv, P, int(r["w"]), int(r["j"]), no)
            anahtar[str(no)] = {"pazar": r["pazar"], "sembol": r["sembol"], "t": str(pd.Timestamp(r["t"]).date())}
        fig.text(0.5, 0.008, "x ekseni: hafta sayacı (0 = olay haftası; sonrası çizilmez)", ha="center", fontsize=8)
        yol = os.path.join(S2_DIR, f"levha_A_{p // 6 + 1:02d}.png")
        fig.savefig(yol); plt.close(fig); yollar.append(yol)
    json.dump(anahtar, open(os.path.join(S2_DIR, "levha_A_anahtar.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    out = {"nufus": int(len(nuf)), "nufus_ABD": int((nuf["pazar"] == "ABD").sum()),
           "nufus_AVR": int((nuf["pazar"] == "AVR").sum()), "levha_ABD": n_abd, "levha_AVR": int(min(n_avr, len(iv))),
           "png": yollar}
    json.dump(out, open(os.path.join(S2_DIR, "levha_ozet.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


# ------------------------------------------------------------------ AŞAMA B (göz kapısından sonra; V13-V20)
def _s2_asama_b_kapisi() -> None:
    """V13: ana modelin göz kapısı yargısı repoda commit edilmiş olmalı."""
    import subprocess
    if not os.path.exists(S2_GOZ_KAPISI):
        raise S2Hata("AŞAMA B kapalı: göz kapısı yargısı yok: " + S2_GOZ_KAPISI)
    try:
        log = subprocess.run(["git", "-C", SK.SK_REPO, "log", "--oneline", "-1", "--", S2_GOZ_KAPISI],
                             capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:  # noqa: BLE001
        raise S2Hata(f"AŞAMA B kapısı: git okunamadı: {e}")
    if not log:
        raise S2Hata("AŞAMA B kapalı: göz kapısı yargısı commit edilmemiş")
    metin = open(S2_GOZ_KAPISI, encoding="utf-8").read()
    if "KOŞAR" not in metin:
        raise S2Hata("AŞAMA B kapalı: göz kapısı yargısında 'KOŞAR' kararı yok")


_S2_BELLEK_B: Dict[str, Any] = {}


def s2_yukle_b(pazar: str) -> Dict[str, Any]:
    """V14: EK5 paneli + EK5 göstergeleri (ileri matrisler, kirli pencere, ölçülebilirlik) + aşama A göstergeleri."""
    if pazar not in _S2_BELLEK_B:
        P = SK.sk_panel(pazar)
        SK.sk_gostergeler(P)
        s2_gostergeler(P)
        with np.errstate(invalid="ignore", divide="ignore"):
            P["serit"] = (P["up"] - P["lo"]) / (P["tepe"] - P["C"])
            P["havB"] = P["lik"] & P["yer"] & (P["pay52"] > SK.SK_PAY_ES) & P["noS2_15"]
        _S2_BELLEK_B[pazar] = P
    return _S2_BELLEK_B[pazar]


def s2_ana_olaylar(P: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray]:
    """Tekil S2, likit(t), ASPN değil; hafta-sembol sıralı."""
    w, j = np.nonzero(P["EV2"])
    m = P["lik"][w, j]; w, j = w[m], j[m]
    if "ASPN" in P["sem"]:
        a = P["sem"].index("ASPN"); mm = j != a; w, j = w[mm], j[mm]
    o = np.lexsort((j, w))
    return w[o], j[o]


def s2_olc(P, ev_w, ev_j, maske: np.ndarray, H: str) -> Tuple[pd.DataFrame, List[np.ndarray], Dict[str, int]]:
    """V14: olaylar -> satırlar (EŞ A / EŞ B düzey adımlarıyla). Ölçülemeyen / kirli / eşsiz / hücre dışı atılır (sayılır)."""
    m = P["mH1"] if H == "H1" else P["mH2"]
    mask = maske & m & ~P["kirliwin"]
    say = {"girdi": int(len(ev_w)), "olculemez": 0, "kirli": 0, "es_yok": 0, "hucre_disi": 0}
    rows, uyeler = [], []
    for w, j in zip(ev_w, ev_j):
        w, j = int(w), int(j)
        if not m[w, j]:
            say["olculemez"] += 1; continue
        if P["kirliwin"][w, j]:
            say["kirli"] += 1; continue
        u, lvl = s2_esA(P, w, j, mask)
        if lvl == 0:
            say["es_yok"] += 1; continue
        gg = P["cal"][P["gun"][w + 1, j]]
        h = SK.sk_hucre(P["pazar"], gg)
        if h is None:
            say["hucre_disi"] += 1; continue
        rec = {"pazar": P["pazar"], "sembol": P["sem"][j], "t": P["grid"][w], "w": w, "j": j, "giris_gunu": gg,
               "giris": P["E"][w, j], "hucre": h, "derinlik": "derin" if P["derin"][w, j] else "orta",
               "bw": float(P["bw"][w, j]), "serit": float(P["serit"][w, j]), "oran": float(P["oran"][w, j]),
               "q": int(P["Q3"][w, j]), "duzey": lvl, "es_n": int(len(u))}
        if H == "H1":
            z = P["Z15"][w, j]; pz = P["Z15"][w, u]
            rec.update(z=z, m2r=(np.sum(pz < z) + 0.5 * np.sum(pz == z)) / len(u) - 0.5,
                       r=P["R15"][w, j], es_r=float(np.mean(P["R15"][w, u])))
        else:
            rec.update(d2x_i=P["D2X"][w, j], es_d2x=float(np.mean(P["D2X"][w, u])),
                       d05_i=P["D05"][w, j], es_d05=float(np.mean(P["D05"][w, u])),
                       r=P["R26"][w, j], es_r=float(np.mean(P["R26"][w, u])))
        rows.append(rec); uyeler.append(u)
    df = pd.DataFrame(rows)
    if len(df):
        df["fark"] = df["r"] - df["es_r"]
        if H == "H2":
            df["d2x"] = df["d2x_i"] - df["es_d2x"]; df["d05"] = df["d05_i"] - df["es_d05"]
    say["olculen"] = int(len(df))
    return df, uyeler, say


def s2_ana_ornek(H: str, es: str = "A"):
    P_by, parca, uy, say = {}, [], [], {}
    for pz in ("ABD", "AVR"):
        P = s2_yukle_b(pz); P_by[pz] = P
        w, j = s2_ana_olaylar(P)
        if es == "C":
            df, u, s = SK.sk_olc(P, w, j, SK.SKHavuz(P, SK.sk_ana_havuz(P, H)), H)
        else:
            df, u, s = s2_olc(P, w, j, P["havA"] if es == "A" else P["havB"], H)
        parca.append(df); uy += u; say[pz] = s
    df = pd.concat([d for d in parca if len(d)], ignore_index=True)
    return P_by, df, uy, say


def s2_pl2(P_by, df, H, tekrar=SK.SK_TEKRAR, seed=22) -> Dict[str, Any]:
    """V16: aynı hisse, olaysız rastgele hafta; EŞ A ile; olay başına PL2 ortalaması (gerçek değer OKUNMAZ)."""
    rng = np.random.default_rng(seed)
    n = len(df)
    F = np.full((tekrar, n), np.nan); Fh = np.full((tekrar, n), np.nan)
    for pz in df["pazar"].unique():
        P = P_by[pz]
        m = P["mH1"] if H == "H1" else P["mH2"]
        mask = P["havA"] & m & ~P["kirliwin"]
        W, N = P["C"].shape
        ec = np.vstack([np.zeros((1, N), np.int32), np.cumsum(P["EV2"], 0, dtype=np.int32)])
        w = np.arange(W)
        a = np.clip(w - (SK.SK_PL2_UZAK - 1), 0, W); b = np.clip(w + SK.SK_PL2_UZAK, 0, W)
        yakin = (ec[b] - ec[a]) > 0
        uyg = P["lik"] & P["kon3"] & P["yer"] & ~P["S2"] & m & ~P["kirliwin"] & ~yakin & (P["Q3"] >= 0)
        for i in np.nonzero((df["pazar"] == pz).to_numpy())[0]:
            j = int(df["j"].iat[i])
            cand = np.nonzero(uyg[:, j])[0]
            if len(cand) == 0:
                continue
            onb: Dict[int, Tuple[np.ndarray, int]] = {}
            for r, w2 in enumerate(cand[rng.integers(0, len(cand), tekrar)]):
                w2 = int(w2)
                if w2 not in onb:
                    onb[w2] = s2_esA(P, w2, j, mask)
                u, lvl = onb[w2]
                if lvl == 0:
                    continue
                if H == "H1":
                    z = P["Z15"][w2, j]; pzv = P["Z15"][w2, u]
                    F[r, i] = (np.sum(pzv < z) + 0.5 * np.sum(pzv == z)) / len(u) - 0.5
                    Fh[r, i] = P["R15"][w2, j] - P["R15"][w2, u].mean()
                else:
                    F[r, i] = P["D2X"][w2, j] - P["D2X"][w2, u].mean()
                    Fh[r, i] = P["R26"][w2, j] - P["R26"][w2, u].mean()
    with np.errstate(invalid="ignore"):
        pl_olay = np.nanmean(F, axis=0)
    return {"tekrar": tekrar, "pl2_ort": float(np.nanmean(F)), "pl2_ham_ort": float(np.nanmean(Fh)),
            "olay_pl2_yok": int(np.sum(~np.isfinite(pl_olay))), "_pl_olay": pl_olay}


def s2_plasebo_komut() -> None:
    """AŞAMA B 5-7: PL1 + kalibrasyon (EK5 sk_pl1 aynen) ve PL2 (EŞ A). Gerçek istatistik yazılmaz."""
    s2_kapi()
    _s2_asama_b_kapisi()
    if not os.path.exists(os.path.join(S2_DIR, "olay_sayim.json")):
        raise S2Hata("SIRA: önce olay tablosu (aşama A)")
    R: Dict[str, Any] = {"surum": S2_SURUM}
    for H in ("H1", "H2"):
        P_by, df, uy, say = s2_ana_ornek(H, "A")
        t0 = time.time()
        R[H] = {"n": int(len(df)), "n_pazar": df["pazar"].value_counts().to_dict(), "sayac": say,
                "PL1": SK.sk_pl1(P_by, df, uy, H)}
        s2_log.info("%s PL1 + kalibrasyon %.0f sn", H, time.time() - t0)
        t0 = time.time()
        pl2 = s2_pl2(P_by, df, H)
        pl = pl2.pop("_pl_olay")
        R[H]["PL2_hazir"] = pl2
        pd.DataFrame({"pazar": df["pazar"], "sembol": df["sembol"], "t": df["t"], "pl2": pl}).to_csv(
            os.path.join(S2_DIR, f"pl2_olay_{H}.csv"), index=False)
        s2_log.info("%s PL2 %.0f sn", H, time.time() - t0)
    json.dump(SK.sk_json(R), open(os.path.join(S2_DIR, "plasebo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(SK.sk_json(R), ensure_ascii=False, indent=1))


def _s2_gercek_eksi_pl2(df, H, seed=31):
    pl = pd.read_csv(os.path.join(S2_DIR, f"pl2_olay_{H}.csv"))
    if len(pl) != len(df) or not (pl["sembol"].to_numpy() == df["sembol"].to_numpy()).all():
        raise S2Hata("PL2 satırları gerçek satırlarla hizalı değil")
    deg = "m2r" if H == "H1" else "d2x"
    dd = df[deg].to_numpy(float) - pl["pl2"].to_numpy(float)
    ok = np.isfinite(dd)
    kid = pd.factorize(SK._kume(df["giris_gunu"])[ok])[0]
    b = SK._boot(dd[ok], kid, seed=seed)
    return {"gercek_eksi_pl2": float(dd[ok].mean()), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": SK._p(b), "n": int(ok.sum())}


def _s2_kisa(df, H) -> Dict[str, Any]:
    """Bilgi satırı: n, birleşik ölçü ve aralık, ham fark."""
    if len(df) == 0:
        return {"n": 0}
    deg = "m2r" if H == "H1" else "d2x"
    st = SK.sk_ist(df, deg)
    out = {"n": st["n"], "ort": st["ort"], "alt": st["alt"], "ust": st["ust"], "p": st["p"],
           "ham_olay": float(df["r"].mean()), "ham_es": float(df["es_r"].mean()), "ham_fark": float(df["fark"].mean()),
           "ABD_n": st.get("ABD", {}).get("n", 0), "AVR_n": st.get("AVR", {}).get("n", 0)}
    if H == "H2":
        d5 = SK.sk_ist(df, "d05")
        out.update(d05=d5["ort"], d05_alt=d5["alt"], d05_ust=d5["ust"], olay_2x=float(df["d2x_i"].mean()),
                   es_2x=float(df["es_d2x"].mean()), olay_05=float(df["d05_i"].mean()), es_05=float(df["es_d05"].mean()))
    return out


def _s2_doz(df, H) -> Dict[str, Any]:
    deg = "m2r" if H == "H1" else "d2x"
    out = {}
    for kol in ("bw", "serit"):
        x = df[kol].to_numpy(float); ok = np.isfinite(x)
        d = df[ok].reset_index(drop=True); x = x[ok]
        sinir = np.quantile(x, [1 / 3, 2 / 3])
        dil = np.digitize(x, sinir)
        satir = {}
        for k, ad in enumerate(("alt", "orta", "ust")):
            s = d[dil == k]
            satir[ad] = _s2_kisa(s, H) if len(s) else {"n": 0}
        rho = float(pd.Series(x).corr(d[deg].astype(float), method="spearman"))
        out[kol] = {"sinirlar": [float(v) for v in sinir], "dilimler": satir, "spearman": rho}
    return out


def s2_kos_komut() -> None:
    """AŞAMA B 8-9: gerçek ölçüm BİR KEZ (kos_bitti.json)."""
    s2_kapi()
    _s2_asama_b_kapisi()
    pj = os.path.join(S2_DIR, "plasebo.json")
    if not os.path.exists(pj):
        raise S2Hata("SIRA: plasebo gerçek ölçümden önce koşulmalı")
    bj = os.path.join(S2_DIR, "kos_bitti.json")
    if os.path.exists(bj):
        raise S2Hata("gerçek ölçüm BİR KEZ: kos_bitti.json var")
    json.dump({"basladi": time.strftime("%Y-%m-%d %H:%M:%S")}, open(bj, "w"))
    PL = json.load(open(pj, encoding="utf-8"))
    SON: Dict[str, Any] = {"surum": S2_SURUM, "on_kayit": "84195b3 (EK6) + 8f7e104 (EK5)", "goz_kapisi": "557f259"}
    dfs = {}
    for H in ("H1", "H2"):
        P_by, df, uy, say = s2_ana_ornek(H, "A")
        dfs[H] = (df, uy)
        deg = "m2r" if H == "H1" else "d2x"
        ist = SK.sk_ist(df, deg)
        gp2 = _s2_gercek_eksi_pl2(df, H)
        ham = SK._ham(df)
        port = SK.sk_portfoy(P_by, df, uy, H)
        fs = SK._f_sart(df, deg)
        R = {"sayac": say, "olcu": ist, "PL1": PL[H]["PL1"], "PL2": {**PL[H]["PL2_hazir"], **gp2}, "ham": ham,
             "portfoy": port, "f": fs, "olay_n_hucre": df.groupby("hucre").size().to_dict(),
             "es_duzey": df["duzey"].value_counts().sort_index().to_dict(), "es_n_ortanca": float(df["es_n"].median())}
        if H == "H2":
            R["D05"] = SK.sk_ist(df, "d05")
            R["mutlak"] = {"olay_2x": float(df["d2x_i"].mean()), "es_2x": float(df["es_d2x"].mean()),
                           "olay_05": float(df["d05_i"].mean()), "es_05": float(df["es_d05"].mean())}
        R["karar"] = SK.sk_karar(H, ist, PL[H]["PL1"], gp2, ham, port, fs, R.get("D05"))
        n_avr = int((df["pazar"] == "AVR").sum())
        R["avrupa"] = {"n": n_avr, "not": "AVRUPA ÖLÇÜLEMEDİ (n küçük)" if n_avr < 30 else "ölçüldü"}
        if n_avr < 30 and R["karar"]["etiket"] == "ADAY":
            R["karar"]["etiket"] = "ABD-ADAY"
        R["derinlik"] = {d: _s2_kisa(df[df["derinlik"] == d].reset_index(drop=True), H) for d in ("derin", "orta")}
        R["doz"] = _s2_doz(df, H)
        # EŞ B ve EŞ C (bilgi)
        _, dB, _, sB = s2_ana_ornek(H, "B")
        _, dC, _, sC = s2_ana_ornek(H, "C")
        R["es_B"] = {**_s2_kisa(dB, H), "sayac": sB}
        R["es_C"] = {**_s2_kisa(dC, H), "sayac": sC}
        SON[H] = R
        s2_log.info("%s bitti: %s", H, R["karar"])
    P_by = {pz: _S2_BELLEK_B[pz] for pz in ("ABD", "AVR")}
    SON["olasilik"] = SK.sk_olasilik(P_by, *dfs["H1"], *dfs["H2"])
    # satır dosyaları (olay başına; H1 ve H2 birleşik sütunlar)
    d1, d2 = dfs["H1"][0], dfs["H2"][0]
    s1 = d1[["pazar", "sembol", "t", "w", "j", "giris", "derinlik", "bw", "serit", "z", "m2r", "r", "es_r", "hucre", "duzey", "es_n"]]
    s1 = s1.rename(columns={"r": "r15", "es_r": "es_r15"})
    s2c = d2[["pazar", "w", "j", "d2x_i", "es_d2x", "d05_i", "es_d05", "r", "es_r", "d2x", "d05", "hucre", "duzey", "es_n",
              "sembol", "t", "giris", "derinlik", "bw", "serit"]].rename(
        columns={"d2x_i": "d2x_olay", "es_d2x": "d2x_es_payi", "d05_i": "d05_olay", "es_d05": "d05_es_payi",
                 "r": "r26", "es_r": "es_r26"})
    h1 = s1.merge(s2c[["pazar", "w", "j", "d2x_olay", "d2x_es_payi", "d05_olay", "d05_es_payi"]], on=["pazar", "w", "j"], how="left")
    h2 = s2c.merge(s1[["pazar", "w", "j", "z", "m2r", "r15", "es_r15"]], on=["pazar", "w", "j"], how="left")
    h1.to_csv(os.path.join(S2_DIR, "satir_H1.csv"), index=False)
    h2.to_csv(os.path.join(S2_DIR, "satir_H2.csv"), index=False)
    # ASPN kendi geçmişi (örneklem dışı; V20)
    P = P_by["ABD"]
    asp = []
    if "ASPN" in P["sem"]:
        a = P["sem"].index("ASPN")
        for w in np.nonzero(P["EV2"][:, a])[0]:
            r = {"t": str(P["grid"][w].date()), "likit": bool(P["lik"][w, a]), "oran": float(P["oran"][w, a]),
                 "bw": float(P["bw"][w, a])}
            for H in ("H1", "H2"):
                d, u, s = s2_olc(P, np.array([w]), np.array([a]), P["havA"], H)
                if len(d):
                    ks = ("z", "m2r", "r", "es_r") if H == "H1" else ("d2x_i", "es_d2x", "d05_i", "es_d05", "r", "es_r")
                    r[H] = {k: float(d[k].iat[0]) for k in ks}; r[H]["es_n"] = int(d["es_n"].iat[0])
                else:
                    r[H] = {"olculmedi": s}
            mx = P["C"][w + 1:w + 1 + SK.SK_H2, a]
            r["26h_en_yuksek_kapanis / giris"] = float(np.nanmax(mx) / P["E"][w, a]) if np.isfinite(P["E"][w, a]) and np.isfinite(mx).any() else None
            asp.append(r)
    SON["aspn"] = asp
    # K11: satır dosyasından bağımsız kısa kod (iki hücre)
    k11 = {}
    for H, col, dosya in (("H1", "m2r", "satir_H1.csv"), ("H2", "d2x", "satir_H2.csv")):
        s = pd.read_csv(os.path.join(S2_DIR, dosya))
        for h in ("ABD 2018-22", "ABD 2023-26"):
            x = s[s["hucre"] == h]
            k11[f"{H} {h}"] = {"yeniden": float(x[col].mean()), "rapor": SON[H]["olcu"]["hucreler"].get(h, {}).get("ort")}
    SON["K11"] = k11
    json.dump(SK.sk_json(SON), open(S2_SONUC_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"bitti": time.strftime("%Y-%m-%d %H:%M:%S")}, open(bj, "w"))
    print(json.dumps(SK.sk_json({k: SON[k] for k in ("H1", "H2")}), ensure_ascii=False, indent=1)[:30000])


def _cakisma_kontrol_s2(_once=_CK_ONCE_S2):
    ezilen = [k for k in _once if k.startswith("s2_") or k.startswith("S2_")]
    if ezilen:
        raise S2Hata("çakışma kapısı: bellekte zaten var olan adlar ezilecekti: " + ", ".join(sorted(ezilen)[:10]))


_cakisma_kontrol_s2()


def _ana(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kom = argv[0] if argv else ""
    if kom == "test":
        return 0 if s2_test()["gecti"] else 2
    if kom == "olay":
        s2_olay_komut(); return 0
    if kom == "levha":
        s2_levha_komut(); return 0
    if kom == "plasebo":
        s2_plasebo_komut(); return 0
    if kom == "kos":
        s2_kos_komut(); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(_ana())
