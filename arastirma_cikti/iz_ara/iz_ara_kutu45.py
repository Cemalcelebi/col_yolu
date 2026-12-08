# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 / K2 — KISA KUTU ÇIKIŞI (Ç124 / Ç300 adayı) YENİ CETVELLE
(ön kayıt arastirma_cikti/iz_ara/IZ_ARA_EK7_KUTU_CIKISI_YENI_CETVEL_ON_KAYIT_2026-12-08.md, commit f27a542;
cetvel yazımı IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md; ortak kurallar IZ_ARA_IS_TANIMI_2026-12-07.md).

Önek `k45_`. FON_IZI.py kütüphane olarak içe alınır ve DEĞİŞTİRİLMEZ: olay listesi FON_IZI'nin K44 / K45 fonksiyonlarıyla,
fon_izi_k44'ün olay adımları aynı sırayla çağrılarak kurulur (fon_izi_k44'ün kendisi çağrılmaz: ölçüm kısmı getiri okur).
Uygulama ayrıntıları ölçümden önce IZ_ARA_KUTU45_KONTROL.md'de (U1 - U12) sabitlendi.

AŞAMA A:  olay   -> K44 L20 olay tablosu (ABD + AVR) + Ç124 bilinen cevap kapısı (yalnız toplam pay) + hücre sayıları
          levha  -> adsız göz levhası (hücre 0 INTEM örneği + 12 rastgele olay; giriş gününde kesik; 2 PNG + anahtar)
AŞAMA B:  test   -> sentetik test (gömülü etki yakalanır; olaydan sonraki fiyat değişince kova / eş değişmez)
          plasebo-> PL1 + kalibrasyon + PL2 (gerçek olay getirisi OKUNMAZ)
          kos    -> gerçek ölçüm BİR KEZ (M2r 15 mum; bilgi: 20 mum, eski çizgi, ham getiri; olasılık; portföy; etiket)
Komut:  python -I arastirma_cikti/iz_ara/iz_ara_kutu45.py olay | levha | test | plasebo | kos
"""
from __future__ import annotations

_CK_ONCE_K45 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import heapq
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

k45_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
k45_REPO = os.path.abspath(os.path.join(k45_DIZIN, "..", ".."))
if k45_REPO not in sys.path:
    sys.path.insert(0, k45_REPO)
k45_IA_SCR = os.environ.get("IA_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/"
                                      "scratchpad/iz_ara")
k45_SCR = os.path.join(k45_IA_SCR, "kutu45")
k45_VERI = {"ABD": "/tmp/veri/V_ABD.pkl", "AVR": "/tmp/veri/V_AVR.pkl", "BIST": "/tmp/veri/V_BIST.pkl"}
k45_KONTROL = os.path.join(k45_DIZIN, "IZ_ARA_KUTU45_KONTROL.md")
k45_SONUC = os.path.join(k45_DIZIN, "iz_ara_kutu45_sonuc.json")
k45_K44_ESLESME = os.path.join(k45_REPO, "arastirma_cikti", "fon_izi", "k44_eslesme.csv")
k45_K44_PARMAK = os.path.join(k45_REPO, "arastirma_cikti", "fon_izi", "k44_parmak.csv")
k45_EK_KARAR = os.path.join(k45_DIZIN, "IZ_ARA_EK7_EK_OLAY_LISTESI_2026-12-08.md")   # ana model kararı: v1.40 listesi; kapı geçmiş sayılır


def _kapi_gecti(D: Dict[str, Any]) -> bool:
    """Bilinen cevap kapısı: kendi koşusunda geçti YA DA ana modelin ek kararı (eski liste öykünmeyle birebir; v1.40 listesi) var."""
    return bool(D.get("gecti")) or os.path.exists(k45_EK_KARAR)
k45_PAZAR = ("ABD", "AVR")
k45_L = 20
k45_KESIK = pd.Timestamp("2026-08-31")
k45_HUCRE = (("2016-22", 2016, 2022), ("2023", 2023, 2023), ("2024-26", 2024, 2026))
k45_BILINEN = {"ABD": {"n": 317, "arti8": 0.549, "rast": 0.437}, "AVR": {"n": 117, "arti8": 0.504, "rast": 0.355}}
k45_TOL_PUAN = 0.02
k45_TOL_N = 0.05
k45_TOHUM = 20261208
k45_LEVHA_N = {"ABD": 8, "AVR": 4}
k45_ONCE_BAR = 120
k45_UFUK = 15
k45_UFUK_B = 20
k45_S60 = 60
k45_LIK = 200_000.0
k45_MIN_ES = 10
k45_YAKIN = 20
k45_B = 2000
k45_TEKRAR = 200
k45_PL2_UZAK = 30
k45_ANLAMLI = 0.10

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
_log = logging.getLogger("iz_ara_kutu45")


class K45Hata(Exception):
    pass


def _F():
    import FON_IZI as F   # kütüphane olarak; FON_IZI kendi çakışma kapısını taşır
    return F


def _temiz(o: Any) -> Any:
    if isinstance(o, dict):
        return {str(k): _temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_temiz(v) for v in o]
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, float):
        return None if not np.isfinite(o) else o
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    if isinstance(o, np.ndarray):
        return [_temiz(v) for v in o.tolist()]
    return o


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    return yol


def k45_kapi() -> Dict[str, Any]:
    import IZ_KARNE
    return IZ_KARNE.ik_kontrol_kapisi(k45_KONTROL)


def _ham(pazar: str) -> Dict[str, pd.DataFrame]:
    V = pd.read_pickle(k45_VERI[pazar])
    if isinstance(V, dict) and "veri" in V and isinstance(V["veri"], dict):
        V = V["veri"]
    return V


def _hucre_adi(t: pd.Timestamp) -> str:
    if t > k45_KESIK:
        return ""
    for ad, a, b in k45_HUCRE:
        if a <= t.year <= b:
            return ad
    return ""


# ====================================================================== AŞAMA A: OLAY (U2 - U4)
def k45_hedef(VB: Dict[str, pd.DataFrame]) -> pd.Series:
    F = _F(); K = F.FI_K44
    return F.fi_k23_parmak(VB[K["sembol"]], k45_L).loc[pd.Timestamp(K["bitis"]), list(K["olcu"])].astype(float)


def k45_eslesme(V: Dict[str, pd.DataFrame], hedef: pd.Series) -> Dict[str, Any]:
    """fon_izi_k44'ün olay adımları (aynı sıra, aynı fonksiyonlar): havuz -> yüzdelik -> eşleşme -> giriş -> tekil 60."""
    F = _F(); K = F.FI_K44
    havuz = F.fi_k44_havuz(V, k45_L, K)
    hy = F.fi_k44_yuzdelik(havuz, hedef.to_frame().T, K).iloc[0]
    band = K["band"]; E = F.fi_k44_eslesme(havuz, hy, band, K)
    if len(E) < K["n_min"]:
        band = K["band_genis"]; E = F.fi_k44_eslesme(havuz, hy, band, K)
    E = E.rename(columns={"tarih": "gun"})[["sembol", "gun"]]
    ham = E.copy()
    gun = pd.DatetimeIndex(sorted(set().union(*[d.index for d in V.values()]))); j = gun.searchsorted(pd.DatetimeIndex(E.gun), side="right")
    ok = j < len(gun); E = E[ok].assign(giris=gun[j[ok]]); E = E[[g in V[s].index for s, g in zip(E.sembol, E.giris)]]
    E = E.sort_values(["giris", "sembol"]).assign(_b=True).reset_index(drop=True); E = F.fi_k27_tekil(E, "_b", V, K["ayri"])
    return {"E": E[["sembol", "gun", "giris"]].reset_index(drop=True), "ham": ham.reset_index(drop=True), "band": band,
            "havuz_n": int(len(havuz)), "hy": hy}


def k45_bilinen(V: Dict[str, pd.DataFrame], E: pd.DataFrame) -> Dict[str, Any]:
    """Ç124 bilinen cevap: fon_izi_k45 (oynak_esli=True) 'arti8' ve 10 tohum rastgele payı; YALNIZ TOPLAM."""
    F = _F(); K = F.FI_K45
    X = F.fi_k45_olc(V, E[["sembol", "giris"]], K)
    R = [F.fi_k45_olc(V, F.fi_k45_rastgele_oynak(V, E[["sembol", "giris"]], t), K) for t in range(K["tohum_n"])]
    a = float((X["ilk_8"] == "arti").mean()); ra = float(np.mean([(r_["ilk_8"] == "arti").mean() for r_ in R]))
    return {"n": int(len(X)), "arti8": a, "rast": ra, "fark": a - ra}


def _olculebilir(d: pd.DataFrame, giris: pd.Timestamp) -> bool:
    """U4: kesik seride giriş geçerli bar, sonrasında >= 20 geçerli bar (giriş dahil), öncesinde >= 61 geçerli bar."""
    v = _gecerli(d)
    if giris not in v.index:
        return False
    i = int(v.index.get_loc(giris))
    return i + k45_UFUK_B - 1 < len(v) and i >= k45_S60 + 1


def _gecerli(d: pd.DataFrame, kesik: Optional[pd.Timestamp] = k45_KESIK) -> pd.DataFrame:
    x = d[["Open", "High", "Low", "Close", "Volume"] + (["Kur"] if "Kur" in d.columns else [])].astype(float)
    if kesik is not None:
        x = x[x.index <= kesik]
    m = (x.Volume > 0) & (x.High > x.Low) & (x.Open > 0) & (x.Close > 0) & np.isfinite(x.Open) & np.isfinite(x.Close)
    return x[m.to_numpy()].sort_index()


def k45_olay() -> Dict[str, Any]:
    k45_kapi()
    os.makedirs(k45_SCR, exist_ok=True)
    F = _F()
    VB = _ham("BIST"); hedef = k45_hedef(VB)
    PI = pd.read_csv(k45_K44_PARMAK); p0 = PI[PI.pencere == k45_L][list(F.FI_K44["olcu"])].to_numpy(float)[0]
    parmak_esit = bool(np.allclose(p0, hedef.to_numpy(float), rtol=1e-9, atol=1e-12))
    E0 = pd.read_csv(k45_K44_ESLESME, parse_dates=["gun", "giris"])
    R: Dict[str, Any] = {"parmak_esit": parmak_esit, "hedef": hedef.to_dict(), "pazar": {}}
    T, H = [], []
    for pz in k45_PAZAR:
        V = _ham(pz)
        S = k45_eslesme(V, hedef); E = S["E"]
        o = E0[(E0.pazar == pz) & (E0.pencere == k45_L)]
        a = set(zip(E.sembol, pd.to_datetime(E.gun))); b = set(zip(o.sembol, o.gun))
        B = k45_bilinen(V, E)
        Bk = k45_BILINEN[pz]
        kapi = {"n_tutar": abs(B["n"] - Bk["n"]) <= k45_TOL_N * Bk["n"],
                "arti8_tutar": abs(B["arti8"] - Bk["arti8"]) <= k45_TOL_PUAN + 5e-4,
                "rast_tutar": abs(B["rast"] - Bk["rast"]) <= k45_TOL_PUAN + 5e-4}
        R["pazar"][pz] = {"band": S["band"], "havuz_n": S["havuz_n"], "ham_eslesme": int(len(S["ham"])), "olay_n": int(len(E)),
                          "c124_n": int(len(b)), "ortak": len(a & b), "fazla": len(a - b), "eksik": len(b - a),
                          "fazla_ornek": sorted(f"{s} {g.date()}" for s, g in (a - b))[:10],
                          "eksik_ornek": sorted(f"{s} {g.date()}" for s, g in (b - a))[:10],
                          "bilinen": B, "bilinen_hedef": Bk, "kapi": kapi}
        E = E.assign(pazar=pz, band=S["band"])
        E["hucre"] = [_hucre_adi(g) for g in E.giris]
        E["olculebilir"] = [bool(h) and _olculebilir(V[s], g) for s, g, h in zip(E.sembol, E.giris, E.hucre)]
        T.append(E); H.append(S["ham"].assign(pazar=pz))
        _log.info("%s: olay %d (Ç124 %d; ortak %d), bilinen arti8 %.3f rast %.3f", pz, len(E), len(b), len(a & b), B["arti8"], B["rast"])
    T = pd.concat(T, ignore_index=True)[["pazar", "sembol", "gun", "giris", "band", "hucre", "olculebilir"]]
    H = pd.concat(H, ignore_index=True)[["pazar", "sembol", "gun"]]
    T.to_csv(os.path.join(k45_SCR, "olay.csv"), index=False)
    T[["pazar", "sembol", "giris"]].to_csv(os.path.join(k45_SCR, "olay_kimlik.csv"), index=False)
    H.to_csv(os.path.join(k45_SCR, "ham_eslesme.csv"), index=False)
    say = T.assign(hucre=T.hucre.replace("", "dışı")).groupby(["pazar", "hucre"]).agg(n=("sembol", "size"), olculebilir=("olculebilir", "sum"))
    R["hucre_sayim"] = {f"{p} {h}": {"n": int(r.n), "olculebilir": int(r.olculebilir)} for (p, h), r in say.iterrows()}
    R["gecti"] = bool(parmak_esit and all(all(R["pazar"][pz]["kapi"].values()) for pz in k45_PAZAR))
    _jyaz(R, os.path.join(k45_SCR, "olay_durum.json"))
    if not R["gecti"]:
        _log.error("BİLİNEN CEVAP KAPISI TUTMADI: DUR (levha ve aşama B yok)")
    return R


# ====================================================================== AŞAMA A: LEVHA (U5 - U6)
def _bollinger(c: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    m = c.rolling(20).mean(); s = c.rolling(20).std(ddof=0)
    return m, m + 2 * s, m - 2 * s


def _hucre_ciz(ax, axv, d: pd.DataFrame, giris: pd.Timestamp, gun: pd.Timestamp, baslik: str) -> None:
    from matplotlib.patches import Rectangle
    x = d[["Open", "High", "Low", "Close", "Volume"]].astype(float).dropna(subset=["Open", "High", "Low", "Close"]).sort_index()
    x = x[x.index < giris]                                    # giriş günü ve sonrası YOK
    m, u, l = _bollinger(x.Close)
    w = x.iloc[-k45_ONCE_BAR:]; m, u, l = m.loc[w.index], u.loc[w.index], l.loc[w.index]
    n = len(w); xs = np.arange(-n, 0)
    pen = np.flatnonzero((w.index <= gun))[-k45_L:] if (w.index <= gun).any() else np.array([], int)
    if len(pen):
        for a_ in (ax, axv):
            a_.axvspan(xs[pen[0]] - 0.5, xs[pen[-1]] + 0.5, color="#ffe9a8", alpha=0.6, zorder=0)
    ax.plot(xs, u.to_numpy(), color="0.6", lw=0.9); ax.plot(xs, l.to_numpy(), color="0.6", lw=0.9)
    ax.plot(xs, m.to_numpy(), color="0.75", lw=0.8, ls="--")
    o_, h_, l_, c_ = (w[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
    for k in range(n):
        renk = "#2e9e5b" if c_[k] >= o_[k] else "#d0453a"
        ax.vlines(xs[k], l_[k], h_[k], color=renk, lw=0.8)
        alt, boy = min(o_[k], c_[k]), abs(c_[k] - o_[k])
        ax.add_patch(Rectangle((xs[k] - 0.35, alt), 0.7, max(boy, 1e-12), color=renk))
    lo, hi = np.nanmin(l_), np.nanmax(h_); pad = (hi - lo) * 0.05 if hi > lo else 1.0
    ax.set_ylim(lo - pad, hi + pad); ax.set_xlim(-n - 1, 0)
    ax.set_yticklabels([]); ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", labelbottom=False)
    ax.set_title(baslik, fontsize=15, fontweight="bold", loc="left")
    vr = ["#2e9e5b" if c_[k] >= o_[k] else "#d0453a" for k in range(n)]
    axv.bar(xs, w.Volume.to_numpy(), color=vr, width=0.7); axv.set_yticklabels([]); axv.tick_params(axis="y", length=0)
    axv.set_xlim(-n - 1, 0); axv.set_xticks([-120, -100, -80, -60, -40, -20, -1])
    for a_ in (ax, axv):
        a_.grid(alpha=0.25)


def k45_levha() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
    D = json.load(open(os.path.join(k45_SCR, "olay_durum.json"), encoding="utf-8"))
    if not _kapi_gecti(D):
        raise K45Hata("bilinen cevap kapısı geçmedi: levha üretilmez")
    T = pd.read_csv(os.path.join(k45_SCR, "olay.csv"), parse_dates=["gun", "giris"])
    P = T[T.olculebilir.astype(bool)].sort_values(["giris", "sembol"]).reset_index(drop=True)
    rng = np.random.default_rng(k45_TOHUM); sec = []
    for pz in k45_PAZAR:
        Pz = P[P.pazar == pz].reset_index(drop=True)
        ix = rng.choice(len(Pz), k45_LEVHA_N[pz], replace=False)
        sec += [Pz.iloc[i] for i in ix]
    sira = rng.permutation(len(sec)); sec = [sec[i] for i in sira]
    F = _F(); K = F.FI_K44; VB = _ham("BIST"); dI = VB[K["sembol"]].sort_index(); t0 = pd.Timestamp(K["bitis"])
    gI = dI.index[dI.index > t0][0]
    hucreler = [{"no": 0, "pazar": "BIST", "sembol": K["sembol"], "gun": t0, "giris": gI, "d": dI, "baslik": "ÖRNEK"}]
    V = {pz: _ham(pz) for pz in k45_PAZAR}
    for k, r in enumerate(sec, 1):
        hucreler.append({"no": k, "pazar": r.pazar, "sembol": r.sembol, "gun": r.gun, "giris": r.giris,
                         "d": V[r.pazar][r.sembol], "baslik": str(k)})
    yollar = []
    for p_no, (parca, sat) in enumerate(((hucreler[:7], 4), (hucreler[7:], 3)), 1):
        fig = plt.figure(figsize=(16, 22), dpi=100); gs = GridSpec(sat, 2, figure=fig, hspace=0.28, wspace=0.08,
                                                                  left=0.03, right=0.99, top=0.97, bottom=0.03)
        for k, h in enumerate(parca):
            ic = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[k // 2, k % 2], height_ratios=[4, 1], hspace=0.05)
            ax = fig.add_subplot(ic[0]); axv = fig.add_subplot(ic[1], sharex=ax)
            _hucre_ciz(ax, axv, h["d"], h["giris"], h["gun"], h["baslik"])
        yol = os.path.join(k45_SCR, f"levha_A_{p_no:02d}.png"); fig.savefig(yol, dpi=100); plt.close(fig); yollar.append(yol)
    anahtar = [{k: (str(v.date()) if isinstance(v, pd.Timestamp) else v) for k, v in h.items() if k not in ("d", "baslik")} for h in hucreler]
    _jyaz({"tohum": k45_TOHUM, "nufus": {pz: int((P.pazar == pz).sum()) for pz in k45_PAZAR}, "hucre": anahtar},
          os.path.join(k45_SCR, "levha_A_anahtar.json"))
    return {"png": yollar, "nufus": {pz: int((P.pazar == pz).sum()) for pz in k45_PAZAR}, "hucre_n": len(hucreler)}


# ====================================================================== AŞAMA B: PANEL (U7 - U8)
def k45_panel(V: Dict[str, pd.DataFrame], ham: pd.DataFrame, pz: str, kesik: Optional[pd.Timestamp] = k45_KESIK
              ) -> Tuple[pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Her (hisse, giriş günü) satırı: s60, likidite, son 20 barda ham eşleşme, ölçüler. Yalnız geçerli barlar."""
    ham_s = {s: np.sort(pd.to_datetime(g.gun).to_numpy()) for s, g in ham.groupby("sembol")} if len(ham) else {}
    parca, VG = [], {}
    sq15, sq20 = np.sqrt(k45_UFUK), np.sqrt(k45_UFUK_B)
    for s, d0 in V.items():
        d = _gecerli(d0, kesik)
        if len(d) < k45_S60 + k45_UFUK_B + 2:
            continue
        VG[s] = d
        o = d.Open.to_numpy(); c = d.Close.to_numpy(); n = len(d); tar = d.index.to_numpy()
        lr = np.r_[np.nan, np.diff(np.log(c))]
        s60 = pd.Series(lr).rolling(k45_S60, min_periods=k45_S60).std(ddof=1).shift(1).to_numpy()
        dv = c * d.Volume.to_numpy() * (d["Kur"].to_numpy() if "Kur" in d.columns else 1.0)
        dv20 = pd.Series(dv).rolling(20, min_periods=20).median().shift(1).to_numpy()
        i = np.arange(n)
        c15 = np.where(i + k45_UFUK - 1 < n, c[np.minimum(i + k45_UFUK - 1, n - 1)], np.nan)
        c20 = np.where(i + k45_UFUK_B - 1 < n, c[np.minimum(i + k45_UFUK_B - 1, n - 1)], np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            lr15 = np.log(c15 / o); lr20 = np.log(c20 / o)
        hs = ham_s.get(s, np.array([], dtype="datetime64[ns]"))
        if len(hs):
            k1 = np.searchsorted(hs, tar[np.maximum(i - k45_YAKIN, 0)], "left"); k2 = np.searchsorted(hs, tar[np.maximum(i - 1, 0)], "right")
            yakin = (k2 - k1 > 0) & (i >= 1)
        else:
            yakin = np.zeros(n, bool)
        ret20 = np.full(n, np.nan); ret20[21:] = c[20:-1] / c[:-21] - 1          # EŞ B: giriş-1 kapanışında biten son 20 günün getirisi
        parca.append(pd.DataFrame({"pz": pz, "sembol": s, "tarih": tar, "j": i, "s60": s60, "dv20": dv20, "lr15": lr15, "lr20": lr20,
                                   "ret20": ret20, "yakin": yakin, "olc": (i + k45_UFUK_B - 1 < n) & (i >= k45_S60 + 1)}))
    PS = pd.concat(parca, ignore_index=True)
    PS["tarih"] = pd.to_datetime(PS.tarih).astype("datetime64[ns]"); PS["tk"] = PS.tarih.to_numpy().astype(np.int64)
    PS["likit"] = PS.dv20 >= k45_LIK
    PS["z15"] = PS.lr15 / (PS.s60 * np.sqrt(k45_UFUK)); PS["z20"] = PS.lr20 / (PS.s60 * np.sqrt(k45_UFUK_B))
    PS["r15"] = np.expm1(PS.lr15); PS["r20"] = np.expm1(PS.lr20)
    # s60 beşte biri: sınırlar o gün o pazarın likit ve s60'ı tanımlı hisselerinden
    L = PS[PS.likit & np.isfinite(PS.s60)]
    B = L.groupby("tarih").s60.quantile([0.2, 0.4, 0.6, 0.8]).unstack()
    Bm = B.reindex(PS.tarih).to_numpy(); sv = PS.s60.to_numpy()[:, None]
    PS["q"] = np.where(np.isfinite(PS.s60.to_numpy()) & np.isfinite(Bm[:, 0]), (sv > Bm).sum(1), -1)
    # EŞ B (göz kapısı bilgi kolu): son 20 gün getirisi beşte biri, aynı evren sınırlarıyla
    L2 = PS[PS.likit & np.isfinite(PS.s60) & np.isfinite(PS.ret20)]
    B2 = L2.groupby("tarih").ret20.quantile([0.2, 0.4, 0.6, 0.8]).unstack()
    Bm2 = B2.reindex(PS.tarih).to_numpy(); rv = PS.ret20.to_numpy()[:, None]
    PS["q20"] = np.where(np.isfinite(PS.ret20.to_numpy()) & np.isfinite(Bm2[:, 0]), (rv > Bm2).sum(1), -1)
    PS["uygun"] = PS.likit & np.isfinite(PS.s60) & (PS.q >= 0) & ~PS.yakin & PS.olc & np.isfinite(PS.z15)
    PS["uygunB"] = PS.uygun & (PS.q20 >= 0)
    return PS, VG


def _gun_takvim(PS: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(np.sort(PS.tarih.unique()))


def k45_esler(PS: pd.DataFrame, E: pd.DataFrame, tur: str = "A") -> Tuple[pd.DataFrame, List[np.ndarray]]:
    """Her olay için eş satır kimlikleri (U8). tur A = aynı s60 beşte biri (karar); B = ek olarak aynı son-20-gün getiri beşte biri
    (göz kapısı bilgi kolu). E: sembol, giris. Döner: olay satırları (PS'den) + eş dizileri."""
    takvim = np.sort(PS.tk.unique())
    kov = ["tk", "q"] if tur == "A" else ["tk", "q", "q20"]
    U = PS[PS.uygun if tur == "A" else PS.uygunB]
    grp = {tuple(int(x) for x in k): v.index.to_numpy() for k, v in U.groupby(kov)}
    anahtar = {(s, int(t)): i for i, (s, t) in enumerate(zip(PS.sembol.to_numpy(), PS.tk.to_numpy()))}
    sem = PS.sembol.to_numpy(); sat, es, durum = [], [], []
    for r in E.itertuples():
        i = anahtar.get((r.sembol, int(pd.Timestamp(r.giris).value)))
        if i is None:
            sat.append(-1); es.append(np.array([], int)); durum.append("gun_yok"); continue
        row = PS.iloc[i]
        ok = bool(row.olc and np.isfinite(row.s60) and row.q >= 0 and np.isfinite(row.z15)) and (tur == "A" or row.q20 >= 0)
        if not ok:
            sat.append(i); es.append(np.array([], int)); durum.append("olculemez"); continue
        k = int(np.searchsorted(takvim, row.tk)); ek_k = (int(row.q),) if tur == "A" else (int(row.q), int(row.q20))
        m = grp.get((int(row.tk),) + ek_k, np.array([], int)); m = m[sem[m] != r.sembol]; dz = "gun"
        if len(m) < k45_MIN_ES:
            ek = [grp.get((int(takvim[kk]),) + ek_k, np.array([], int)) for kk in (k - 2, k - 1, k + 1, k + 2) if 0 <= kk < len(takvim)]
            m = np.concatenate([m] + ek) if ek else m
            m = m[sem[m] != r.sembol]; dz = "gun+-2"
        if len(m) < k45_MIN_ES:
            sat.append(i); es.append(np.array([], int)); durum.append("es_az"); continue
        sat.append(i); es.append(np.unique(m)); durum.append(dz)
    return pd.DataFrame({"sat": sat, "durum": durum}), es


def _m2r(x: float, y: np.ndarray) -> float:
    y = y[np.isfinite(y)]
    if not len(y) or not np.isfinite(x):
        return np.nan
    return (np.sum(y < x) + 0.5 * np.sum(y == x)) / len(y) - 0.5


# ====================================================================== AŞAMA B: İSTATİSTİK (U9)
def _ay(t) -> np.ndarray:
    t = pd.DatetimeIndex(pd.to_datetime(t))
    return (t.year * 12 + t.month).to_numpy()


def _boot(x: np.ndarray, ay: np.ndarray, seed: int = k45_TOHUM) -> Dict[str, Any]:
    x = np.asarray(x, float); ok = np.isfinite(x); x = x[ok]; ay = np.asarray(ay)[ok]
    if len(x) == 0:
        return {"n": 0, "ort": None, "medyan": None, "alt": None, "ust": None, "p": None}
    u, kid = np.unique(ay, return_inverse=True); K = len(u)
    W = np.random.default_rng(seed).multinomial(K, np.full(K, 1.0 / K), size=k45_B).astype(float)
    s = np.bincount(kid, weights=x, minlength=K); c = np.bincount(kid, minlength=K).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        bt = (W @ s) / (W @ c)
    bt = bt[np.isfinite(bt)]
    p = float(min(1.0, 2 * min((np.sum(bt <= 0) + 1) / (len(bt) + 1), (np.sum(bt >= 0) + 1) / (len(bt) + 1))))
    return {"n": int(len(x)), "ort": float(x.mean()), "medyan": float(np.median(x)), "alt": float(np.percentile(bt, 2.5)),
            "ust": float(np.percentile(bt, 97.5)), "p": p, "kume": int(K)}


def _alt_uc(x: np.ndarray, ay: np.ndarray, seed: int) -> float:
    b = _boot(x, ay, seed)
    return b["alt"] if b["alt"] is not None else np.nan


# ====================================================================== AŞAMA B: ZİNCİR
def k45_zincir(Vs: Dict[str, Dict[str, pd.DataFrame]], T: pd.DataFrame, H: pd.DataFrame,
               kesik: Optional[pd.Timestamp] = k45_KESIK) -> Dict[str, Any]:
    """Olay tablosu (T: pazar, sembol, gun, giris, hucre) + ham eşleşmeler (H) -> panel, eşler. Getiri OKUNMAZ."""
    out = {"PS": {}, "VG": {}, "O": [], "es": [], "esB": [], "say": {}}
    T = T[T.hucre.fillna("").astype(str) != ""].reset_index(drop=True)
    for pz in k45_PAZAR:
        Tp = T[T.pazar == pz].reset_index(drop=True)
        PS, VG = k45_panel(Vs[pz], H[H.pazar == pz], pz, kesik)
        O, es = k45_esler(PS, Tp)
        OB, esB = k45_esler(PS, Tp, "B")
        O = pd.concat([Tp.reset_index(drop=True), O, OB[["durum"]].rename(columns={"durum": "durumB"})], axis=1)
        out["PS"][pz] = PS; out["VG"][pz] = VG
        ok = O.durum.isin(["gun", "gun+-2"]).to_numpy()
        out["say"][pz] = {"olay": int(len(O)), **{k: int(v) for k, v in O.durum.value_counts().items()},
                          "likit_olmayan_olay": int(sum((not bool(PS.likit.iat[s])) for s in O.sat[ok]))}
        out["say"][pz]["esB"] = {k: int(v) for k, v in O.durumB[ok].value_counts().items()}
        out["O"].append(O[ok].reset_index(drop=True)); out["es"] += [e for e, k in zip(es, ok) if k]
        out.setdefault("esB", []); out["esB"] += [e for e, k in zip(esB, ok) if k]
    out["O"] = pd.concat(out["O"], ignore_index=True)
    out["O"]["sat"] = out["O"]["sat"].astype(np.int64)
    return out


def _deger(Z: Dict[str, Any], pz: str, ids: np.ndarray, kol: str) -> np.ndarray:
    return Z["PS"][pz][kol].to_numpy()[ids]


def k45_pl1(Z: Dict[str, Any], tekrar: int = k45_TEKRAR, seed: int = k45_TOHUM + 1, gomulu=(0.03, 0.05)) -> Dict[str, Any]:
    """PL1 (U10) + kalibrasyon: olay yerine kendi eş kümesinden rastgele eş. Gerçek olay getirisi OKUNMAZ."""
    O, es = Z["O"], Z["es"]; n = len(O); rng = np.random.default_rng(seed); ay = _ay(O.giris)
    Fm = {0.0: np.full((tekrar, n), np.nan), **{g: np.full((tekrar, n), np.nan) for g in gomulu}}
    sk = np.sqrt(k45_UFUK)
    zs = [_deger(Z, pz, e, "z15") for pz, e in zip(O.pazar, es)]
    ls = [_deger(Z, pz, e, "lr15") for pz, e in zip(O.pazar, es)]
    ss = [_deger(Z, pz, e, "s60") for pz, e in zip(O.pazar, es)]
    for t in range(tekrar):
        for k in range(n):
            z = zs[k]; m = rng.integers(len(z)); kalan = np.delete(z, m)
            Fm[0.0][t, k] = _m2r(z[m], kalan)
            for g in gomulu:
                Fm[g][t, k] = _m2r(np.log(np.exp(ls[k][m]) + g) / (ss[k][m] * sk), kalan)
    alt0 = np.array([_alt_uc(Fm[0.0][t], ay, seed + 7 + t) for t in range(tekrar)]); ort = np.nanmean(Fm[0.0], 1)
    R = {"tekrar": tekrar, "ort": float(np.mean(ort)), "alt_pay": float(np.mean(alt0 > 0)),
         "temiz": bool(abs(np.mean(ort)) <= 0.005 and np.mean(alt0 > 0) <= 0.10), "kalibrasyon": {"etkisiz_yanlis_alarm": float(np.mean(alt0 > 0))}}
    for g in gomulu:
        a = np.array([_alt_uc(Fm[g][t], ay, seed + 3000 + t) for t in range(tekrar)])
        R["kalibrasyon"][f"+{int(g * 100)}%_yakalama"] = float(np.mean(a > 0)); R["kalibrasyon"][f"+{int(g * 100)}%_ort_m2r"] = float(np.nanmean(Fm[g]))
    return R


def k45_pl2(Z: Dict[str, Any], tekrar: int = k45_TEKRAR, seed: int = k45_TOHUM + 2) -> Dict[str, Any]:
    """PL2 (U10): aynı hisse, olaysız rastgele gün; o günün kendi eş kümesi (genişletmesiz, kendisi hariç) >= 10."""
    O = Z["O"]; rng = np.random.default_rng(seed); pl2 = np.full(len(O), np.nan); gunsuz = 0
    for pz in k45_PAZAR:
        PS = Z["PS"][pz]; U = PS[PS.uygun]
        g = U.groupby(["tarih", "q"]); boy = g.z15.transform("size").to_numpy()
        rk = g.z15.rank(method="average").to_numpy()
        kendi = np.where(boy - 1 >= k45_MIN_ES, (rk - 1) / np.maximum(boy - 1, 1) - 0.5, np.nan)   # kendisi hariç sıra
        U = U.assign(kendi=kendi)
        U = U[np.isfinite(U.kendi) & (U.tarih.map(lambda t: _hucre_adi(pd.Timestamp(t))) != "")]
        olay_j = {s: np.sort(PS.j.to_numpy()[O.sat[(O.pazar == pz) & (O.sembol == s)].to_numpy()]) for s in O[O.pazar == pz].sembol.unique()}
        for k in np.flatnonzero((O.pazar == pz).to_numpy()):
            s = O.sembol.iat[k]; C = U[U.sembol == s]; oj = olay_j[s]
            if len(oj) and len(C):
                pos = np.searchsorted(oj, C.j.to_numpy()); sag = np.where(pos < len(oj), oj[np.minimum(pos, len(oj) - 1)] - C.j.to_numpy(), 10 ** 9)
                sol = np.where(pos > 0, C.j.to_numpy() - oj[np.maximum(pos - 1, 0)], 10 ** 9)
                C = C[np.minimum(np.abs(sag), np.abs(sol)) >= k45_PL2_UZAK]
            if not len(C):
                gunsuz += 1; continue
            pl2[k] = float(np.mean(C.kendi.to_numpy()[rng.integers(len(C), size=tekrar)]))
    return {"tekrar": tekrar, "pl2_olay": pl2, "gunsuz_olay": int(gunsuz), "ort": float(np.nanmean(pl2)) if np.isfinite(pl2).any() else None}


def _portfoy(giris: np.ndarray, cikis: np.ndarray, r: np.ndarray, oncelik: np.ndarray, yuva: int = 10) -> float:
    o = np.lexsort((oncelik, giris)); bos = list(range(yuva)); dolu: List[Tuple[int, int]] = []; deger = np.full(yuva, 1.0 / yuva)
    for i in o:
        while dolu and dolu[0][0] < giris[i]:
            _, y = heapq.heappop(dolu); bos.append(y)
        if not bos or not np.isfinite(r[i]):
            continue
        bos.sort(); y = bos.pop(0); deger[y] *= (1.0 + r[i]); heapq.heappush(dolu, (int(cikis[i]), y))
    return float(deger.sum() - 1.0)


def k45_olc(Z: Dict[str, Any]) -> pd.DataFrame:
    """GERÇEK ölçüm (yalnız kos içinde çağrılır). EŞ A karar; EŞ B bilgi; eski çizgi ölçüsü (önce +%8 / önce -%8; 20 gün, en yüksek /
    en düşük; FON_IZI fi_k45_ilk_hedef) olay ve aynı eşlerle."""
    F = _F(); O = Z["O"].copy(); onb: Dict[Tuple[str, int], Tuple[float, float]] = {}
    def cz(pz: str, m: int) -> Tuple[float, float]:
        if (pz, m) not in onb:
            PS = Z["PS"][pz]; s_ = F.fi_k45_ilk_hedef(Z["VG"][pz][PS.sembol.iat[m]], int(PS.j.iat[m]), 0.08, 20)[0]
            onb[(pz, m)] = (float(s_ == "arti"), float(s_ == "eksi"))
        return onb[(pz, m)]
    def ort(v) -> float:
        v = np.asarray(v, float); return float(np.nanmean(v)) if np.isfinite(v).any() else np.nan
    adlar = ("z15", "m2r", "m2r20", "r15", "es_r15", "r20", "es_r20", "es_n", "cikis", "cizgi", "cizgi_eksi", "es_cizgi", "es_cizgi_eksi",
             "m2rB", "es_r15B", "es_nB", "es_cizgiB", "es_cizgi_eksiB", "u15", "a15", "es_u15", "es_a15", "r60", "es_r60", "u60", "d60",
             "es_u60", "es_d60", "u250", "d250", "es_u250", "es_d250")
    cols: Dict[str, list] = {k: [] for k in adlar}
    for k, r in enumerate(O.itertuples()):
        pz = r.pazar; PS = Z["PS"][pz]; VG = Z["VG"][pz]; e = Z["es"][k]; eB = Z["esB"][k]; i = int(r.sat)
        z15 = PS.z15.to_numpy(); r15 = PS.r15.to_numpy(); z = z15[i]
        cols["z15"].append(z); cols["m2r"].append(_m2r(z, z15[e])); cols["m2r20"].append(_m2r(PS.z20.iat[i], PS.z20.to_numpy()[e]))
        cols["r15"].append(r15[i]); cols["es_r15"].append(ort(r15[e])); cols["es_n"].append(len(e))
        cols["r20"].append(PS.r20.iat[i]); cols["es_r20"].append(ort(PS.r20.to_numpy()[e]))
        d = VG[r.sembol]; ii = int(PS.j.iat[i]); cols["cikis"].append(d.index[ii + k45_UFUK - 1])
        c0 = cz(pz, i); cols["cizgi"].append(c0[0]); cols["cizgi_eksi"].append(c0[1])
        ce = [cz(pz, m) for m in e]; cols["es_cizgi"].append(ort([x[0] for x in ce])); cols["es_cizgi_eksi"].append(ort([x[1] for x in ce]))
        if len(eB):
            cols["m2rB"].append(_m2r(z, z15[eB])); cols["es_r15B"].append(ort(r15[eB])); cols["es_nB"].append(len(eB))
            cb = [cz(pz, m) for m in eB]; cols["es_cizgiB"].append(ort([x[0] for x in cb])); cols["es_cizgi_eksiB"].append(ort([x[1] for x in cb]))
        else:
            for ad in ("m2rB", "es_r15B", "es_cizgiB", "es_cizgi_eksiB"):
                cols[ad].append(np.nan)
            cols["es_nB"].append(0)
        ol = _olasilik(d, ii); oe = [_olasilik(VG[PS.sembol.iat[m]], int(PS.j.iat[m])) for m in e]
        for ad in ("u15", "a15", "r60", "u60", "d60", "u250", "d250"):
            cols[ad].append(ol[ad]); cols[f"es_{ad}"].append(ort([x[ad] for x in oe]))
    for k, v in cols.items():
        O[k] = v
    O["fark"] = O.r15 - O.es_r15; O["fark20"] = O.r20 - O.es_r20; O["cizgi_fark"] = O.cizgi - O.es_cizgi
    O["farkB"] = O.r15 - O.es_r15B; O["cizgi_farkB"] = O.cizgi - O.es_cizgiB
    return O


def _olasilik(d: pd.DataFrame, i: int) -> Dict[str, float]:
    """U12: kapanışlarla, giriş açılışına göre."""
    o = float(d.Open.iat[i]); c = d.Close.to_numpy(); n = len(c); R = {}
    s = c[i:i + 15] / o - 1 if i + 15 <= n else None
    if s is None:
        R["u15"] = R["a15"] = np.nan
    else:
        up = np.flatnonzero(s >= 0.10); dn = np.flatnonzero(s <= -0.10)
        R["u15"] = float(len(up) > 0 and (len(dn) == 0 or up[0] < dn[0])); R["a15"] = float(len(dn) > 0 and (len(up) == 0 or dn[0] < up[0]))
    for h, a, b in ((60, 0.20, -0.20), (250, 1.0, -0.5)):
        if i + h <= n:
            s = c[i:i + h] / o - 1; R[f"u{h}"] = float(s.max() >= a); R[f"d{h}"] = float(s.min() <= b)
            if h == 60:
                R["r60"] = float(c[i + 59] / o - 1)
        else:
            R[f"u{h}"] = R[f"d{h}"] = np.nan
            if h == 60:
                R["r60"] = np.nan
    return R


def k45_portfoy(O: pd.DataFrame, Z: Dict[str, Any], tekrar: int = k45_TEKRAR, seed: int = k45_TOHUM + 3) -> Dict[str, Any]:
    gi = pd.to_datetime(O.giris).to_numpy().astype("datetime64[D]").astype(np.int64)
    ci = pd.to_datetime(O.cikis).to_numpy().astype("datetime64[D]").astype(np.int64)
    once = np.array([(0 if p == "ABD" else 1) * 10 ** 6 + k for k, p in enumerate(O.pazar)])
    gercek = _portfoy(gi, ci, O.r15.to_numpy(float), once); rng = np.random.default_rng(seed); rast = []
    for _ in range(tekrar):
        rr = np.array([Z["PS"][p].r15.to_numpy()[e[rng.integers(len(e))]] for p, e in zip(O.pazar, Z["es"])])
        rast.append(_portfoy(gi, ci, rr, once))
    kar = [_portfoy(gi, ci, O.r15.to_numpy(float), rng.random(len(O))) for _ in range(tekrar)]
    rast = np.array(rast)
    return {"gercek": gercek, "rastgele_p90": float(np.percentile(rast, 90)), "rastgele_ort": float(rast.mean()),
            "sart": bool(gercek > np.percentile(rast, 90)), "karistirma_p5": float(np.percentile(kar, 5)), "karistirma_p95": float(np.percentile(kar, 95))}


def k45_karar(O: pd.DataFrame, pl1: Dict[str, Any], pl2: Dict[str, Any], port: Dict[str, Any], seed: int = k45_TOHUM) -> Dict[str, Any]:
    ay = _ay(O.giris); m = _boot(O.m2r.to_numpy(), ay, seed)
    R: Dict[str, Any] = {"n": int(len(O)), "m2r": m,
                         "ham": {"olay_ort": float(O.r15.mean()), "olay_medyan": float(O.r15.median()), "es_ort": float(O.es_r15.mean()),
                                 "olay_arti_pay": float((O.r15 > 0).mean()), "fark": _boot(O.fark.to_numpy(), ay, seed + 1)},
                         "bilgi": {"m2r20": _boot(O.m2r20.to_numpy(), ay, seed + 11),
                                   "ham20": {"olay_ort": float(O.r20.mean()), "olay_medyan": float(O.r20.median()), "es_ort": float(O.es_r20.mean()),
                                             "fark": _boot(O.fark20.to_numpy(), ay, seed + 12)},
                                   "eski_cizgi_once_arti8": {"olay": float(O.cizgi.mean()), "es": float(O.es_cizgi.mean()),
                                                             "fark": _boot(O.cizgi_fark.to_numpy(), ay, seed + 13)},
                                   "eski_cizgi_once_eksi8": {"olay": float(O.cizgi_eksi.mean()), "es": float(O.es_cizgi_eksi.mean()),
                                                             "fark": _boot((O.cizgi_eksi - O.es_cizgi_eksi).to_numpy(), ay, seed + 15)},
                                   "es_B": _es_b_ozet(O, ay, seed + 20),
                                   "ayni_gun_esi": _boot(O.m2r.to_numpy()[(O.durum == "gun").to_numpy()], ay[(O.durum == "gun").to_numpy()], seed + 30)
                                   | {"ham_fark": _boot(O.fark.to_numpy()[(O.durum == "gun").to_numpy()], ay[(O.durum == "gun").to_numpy()], seed + 31)}}}
    H, ters = {}, []
    for h in sorted((O.pazar + " " + O.hucre).unique()):
        mm = ((O.pazar + " " + O.hucre) == h).to_numpy(); H[h] = _boot(O.m2r.to_numpy()[mm], ay[mm], seed + 5)
        H[h]["ham_fark"] = _boot(O.fark.to_numpy()[mm], ay[mm], seed + 6)
        if H[h]["n"] >= 30 and H[h]["ust"] < 0:
            ters.append(h)
    R["hucreler"] = H; R["ters_hucre"] = ters
    R["pazar"] = {pz: {"n": int((O.pazar == pz).sum()), "m2r": _boot(O.m2r.to_numpy()[(O.pazar == pz).to_numpy()], ay[(O.pazar == pz).to_numpy()], seed + 2)}
                  for pz in k45_PAZAR}
    d = O.m2r.to_numpy() - pl2["pl2_olay"]; R["pl2"] = {"ort": pl2["ort"], "gunsuz_olay": pl2["gunsuz_olay"], "gercek_eksi_pl2": _boot(d, ay, seed + 7)}
    ayk, say_ = np.unique(ay, return_counts=True); en_ay = ayk[np.argmax(say_)]; f1 = float(np.mean(O.m2r.to_numpy()[ay != en_ay]))
    fk = O.fark.to_numpy(float); o = np.argsort(-fk); kalan = np.delete(fk, o[:10])
    R["f"] = {"en_kalabalik_ay": f"{(en_ay - 1) // 12}-{(en_ay - 1) % 12 + 1:02d}", "o_ay_n": int(say_.max()), "ay_haric_m2r": f1,
              "ilk10_haric_ham_fark": float(kalan.mean()), "ilk10_pay": float(fk[o[:10]].sum() / fk.sum()) if fk.sum() != 0 else None}
    R["portfoy"] = port
    S = {"a": bool(m["alt"] > 0), "b": bool(len(ters) == 0), "c": bool(pl1["temiz"]),
         "d": bool(R["pl2"]["gercek_eksi_pl2"]["alt"] is not None and R["pl2"]["gercek_eksi_pl2"]["alt"] > 0),
         "e": bool(R["ham"]["fark"]["alt"] > 0 and R["ham"]["olay_medyan"] > 0 and port["sart"]),
         "f": bool(np.sign(f1) == np.sign(m["ort"]) and np.sign(kalan.mean()) == np.sign(R["ham"]["fark"]["ort"]))}
    R["sartlar"] = S
    if not S["c"]:
        et = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif S["a"] and S["b"] and S["d"] and S["e"] and S["f"]:
        et = "ADAY" if R["pazar"]["AVR"]["n"] >= 100 else "ABD-ADAY"
    elif S["a"] and S["b"]:
        et = "GÖRELİ ETKİ VAR, KULLANILABİLİR DEĞİL (" + ", ".join(k for k in "def" if not S[k]) + " HAYIR)"
    elif S["a"]:
        et = "TUTMADI (bir dönemde açıkça ters)"
    elif m["ust"] < 0:
        et = "TERS"
    elif m["ust"] < k45_ANLAMLI:
        et = "TUTMADI"
    else:
        et = "ÖLÇÜLEMEDİ"
    R["etiket"] = et; R["pl1"] = pl1
    R["olasilik"] = {ad: {"olay": float(np.nanmean(O[ad])), "es": float(np.nanmean(O[f"es_{ad}"])), "n": int(np.isfinite(O[ad]).sum())}
                     for ad in ("u15", "a15", "u60", "d60", "u250", "d250")}
    R["olasilik"]["r60_fark"] = _boot((O.r60 - O.es_r60).to_numpy(), ay, seed + 14)
    return R


def _es_b_ozet(O: pd.DataFrame, ay: np.ndarray, seed: int) -> Dict[str, Any]:
    m = np.isfinite(O.m2rB.to_numpy())
    return {"n": int(m.sum()), "m2r": _boot(O.m2rB.to_numpy()[m], ay[m], seed), "ham_fark": _boot(O.farkB.to_numpy()[m], ay[m], seed + 1),
            "olay_r15_ort": float(O.r15[m].mean()), "es_r15_ort": float(O.es_r15B[m].mean()),
            "cizgi_arti8": {"olay": float(O.cizgi[m].mean()), "es": float(O.es_cizgiB[m].mean()),
                            "fark": _boot(O.cizgi_farkB.to_numpy()[m], ay[m], seed + 2)},
            "cizgi_eksi8": {"olay": float(O.cizgi_eksi[m].mean()), "es": float(O.es_cizgi_eksiB[m].mean())},
            "hucreler": {h: _boot(O.m2rB.to_numpy()[m & ((O.pazar + " " + O.hucre) == h).to_numpy()],
                                  ay[m & ((O.pazar + " " + O.hucre) == h).to_numpy()], seed + 3) for h in sorted((O.pazar + " " + O.hucre).unique())}}


k45_DIS_KESIK = pd.Timestamp("2019-12-30")   # bilgi kolu: cetvel yalnız bitişi <= bu gün olan pencerelerden (giriş <= 2019-12-31)
k45_DIS_BAS = pd.Timestamp("2020-01-01")


def k45_dis_esik_olay() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """EK7 EK bilgi kolu: benzerlik eşiği (yüzdelik cetveli) yalnız 2019 sonuna kadarki pencerelerden; eşleşmeler bütün pencerelerde
    aranır; giriş, tekil 60 (FON_IZI adımları aynen); yalnız girişi 2020-01-01 ve sonrası olaylar tutulur."""
    F = _F(); K = F.FI_K44; hedef = k45_hedef(_ham("BIST")); T, H, say = [], [], {}
    for pz in k45_PAZAR:
        V = _ham(pz); P = F.fi_k44_havuz(V, k45_L, K); C = P[P.tarih <= k45_DIS_KESIK]
        hy = F.fi_k44_yuzdelik(C, hedef.to_frame().T, K).iloc[0]; Y = F.fi_k44_yuzdelik(C, P, K)
        def esle(band):
            m = np.ones(len(P), bool)
            for k in K["olcu"]:
                m &= (Y[k].to_numpy() >= hy[k] - band) & (Y[k].to_numpy() <= hy[k] + band)
            return P[m]
        band = K["band"]; E = esle(band)
        if len(E) < K["n_min"]:
            band = K["band_genis"]; E = esle(band)
        E = E.rename(columns={"tarih": "gun"})[["sembol", "gun"]]; H.append(E.assign(pazar=pz))
        gun = pd.DatetimeIndex(sorted(set().union(*[d.index for d in V.values()]))); j = gun.searchsorted(pd.DatetimeIndex(E.gun), side="right")
        ok = j < len(gun); E = E[ok].assign(giris=gun[j[ok]]); E = E[[g in V[s].index for s, g in zip(E.sembol, E.giris)]]
        E = E.sort_values(["giris", "sembol"]).assign(_b=True).reset_index(drop=True); E = F.fi_k27_tekil(E, "_b", V, K["ayri"])
        E = E[E.giris >= k45_DIS_BAS][["sembol", "gun", "giris"]].assign(pazar=pz)
        E["hucre"] = [_hucre_adi(g) for g in E.giris]; T.append(E)
        say[pz] = {"cetvel_pencere": int(len(C)), "havuz": int(len(P)), "band": band, "olay_2020p": int(len(E))}
    return pd.concat(T, ignore_index=True), pd.concat(H, ignore_index=True), say


def _gercek_veri() -> Tuple[Dict[str, Dict[str, pd.DataFrame]], pd.DataFrame, pd.DataFrame]:
    D = json.load(open(os.path.join(k45_SCR, "olay_durum.json"), encoding="utf-8"))
    if not _kapi_gecti(D):
        raise K45Hata("bilinen cevap kapısı geçmedi: aşama B koşmaz")
    T = pd.read_csv(os.path.join(k45_SCR, "olay.csv"), parse_dates=["gun", "giris"]); T["hucre"] = T.hucre.fillna("")
    H = pd.read_csv(os.path.join(k45_SCR, "ham_eslesme.csv"), parse_dates=["gun"])
    return {pz: _ham(pz) for pz in k45_PAZAR}, T, H


def k45_plasebo() -> Dict[str, Any]:
    k45_kapi()
    Vs, T, H = _gercek_veri(); Z = k45_zincir(Vs, T, H)
    pl1 = k45_pl1(Z); pl2 = k45_pl2(Z)
    R = {"say": Z["say"], "n": int(len(Z["O"])), "pl1": pl1, "pl2_ort": pl2["ort"], "pl2_gunsuz": pl2["gunsuz_olay"]}
    _jyaz(R, os.path.join(k45_SCR, "plasebo.json")); np.save(os.path.join(k45_SCR, "pl2_olay.npy"), pl2["pl2_olay"])
    return R


def k45_kos() -> Dict[str, Any]:
    k45_kapi()
    if os.path.exists(k45_SONUC):
        raise K45Hata("gerçek ölçüm BİR KEZ: sonuç dosyası zaten var")
    P = json.load(open(os.path.join(k45_SCR, "plasebo.json"), encoding="utf-8"))
    Vs, T, H = _gercek_veri(); Z = k45_zincir(Vs, T, H)
    pl2 = {"pl2_olay": np.load(os.path.join(k45_SCR, "pl2_olay.npy")), "ort": P["pl2_ort"], "gunsuz_olay": P["pl2_gunsuz"]}
    O = k45_olc(Z); port = k45_portfoy(O, Z); R = k45_karar(O, P["pl1"], pl2, port); R["say"] = Z["say"]
    sut = ["pazar", "sembol", "giris", "hucre", "durum", "durumB", "z15", "m2r", "r15", "es_r15", "m2rB", "es_r15B", "cizgi", "cizgi_eksi",
           "es_cizgi", "es_cizgi_eksi", "es_cizgiB", "es_n", "es_nB", "m2r20", "r20", "es_r20"]
    O[sut + [c for c in O.columns if c not in sut and c != "sat"]].to_csv(os.path.join(k45_SCR, "satir.csv"), index=False)
    # bilgi kolu: dış eşik (2019 sonu cetveli), 2020+ olaylar
    Td, Hd, sd = k45_dis_esik_olay()
    Hu = pd.concat([H, Hd], ignore_index=True).drop_duplicates()
    Zd = k45_zincir(Vs, Td, Hu); Od = k45_olc(Zd); ayd = _ay(Od.giris)
    ortak = len(set(zip(Od.pazar, Od.sembol, Od.giris)) & set(zip(O.pazar, O.sembol, O.giris)))
    R["bilgi"]["dis_esik_2020p"] = {"say": sd, "zincir": Zd["say"], "n": int(len(Od)), "ana_liste_ile_ortak": int(ortak),
                                    "m2r": _boot(Od.m2r.to_numpy(), ayd, k45_TOHUM + 40), "ham_fark": _boot(Od.fark.to_numpy(), ayd, k45_TOHUM + 41),
                                    "cizgi_arti8": {"olay": float(Od.cizgi.mean()), "es": float(Od.es_cizgi.mean())},
                                    "cizgi_eksi8": {"olay": float(Od.cizgi_eksi.mean()), "es": float(Od.es_cizgi_eksi.mean())},
                                    "pazar": {pz: _boot(Od.m2r.to_numpy()[(Od.pazar == pz).to_numpy()], ayd[(Od.pazar == pz).to_numpy()], k45_TOHUM + 42)
                                              for pz in k45_PAZAR}}
    Od.drop(columns=["sat"]).to_csv(os.path.join(k45_SCR, "satir_dis_esik.csv"), index=False)
    # K11: bağımsız kısa kodla yeniden üretim (satir.csv'den birleşik M2r ortalaması ve bir hücre)
    S = pd.read_csv(os.path.join(k45_SCR, "satir.csv"))
    R["yeniden_uretim"] = {"m2r_ort": float(S.m2r.mean()), "ABD_2016-22_m2r_ort": float(S[(S.pazar == "ABD") & (S.hucre == "2016-22")].m2r.mean())}
    _jyaz(R, k45_SONUC)
    return R


# ====================================================================== AŞAMA B: SENTETİK TEST (sıra 3)
def _sentetik_panel(n_hisse: int = 60, n_gun: int = 500, seed: int = 7) -> Dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed); gun = pd.bdate_range("2017-01-02", periods=n_gun); V = {}
    for k in range(n_hisse):
        sig = 0.01 + 0.03 * (k % 5) / 4; c = 20 * np.exp(np.cumsum(rng.normal(0, sig, n_gun))); o = c * np.exp(rng.normal(0, sig / 3, n_gun))
        h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, sig / 2, n_gun))); l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, sig / 2, n_gun)))
        V[f"S{k:02d}"] = pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": 1e5 + rng.integers(0, 1e5, n_gun)}, index=gun)
    return V


def k45_test() -> Dict[str, Any]:
    V = _sentetik_panel(); gun = next(iter(V.values())).index; rng = np.random.default_rng(11)
    E = pd.DataFrame({"pazar": "ABD", "sembol": [f"S{k:02d}" for k in rng.integers(0, 60, 80)], "giris": gun[rng.integers(100, 400, 80)]})
    E = E.drop_duplicates(["sembol", "giris"]).reset_index(drop=True); E["gun"] = [gun[gun.get_loc(g) - 1] for g in E.giris]; E["hucre"] = "2016-22"
    H = E[["pazar", "sembol", "gun"]]
    Vs = {"ABD": V, "AVR": {}}
    R: Dict[str, Any] = {}
    # (1) etkisiz: ortalama M2r ~ 0
    Z = k45_zincir({"ABD": V, "AVR": _sentetik_panel(5, 500, 9)}, E, H, kesik=None)
    O = Z["O"]; m0 = np.nanmean([_m2r(Z["PS"]["ABD"].z15.iat[s], Z["PS"]["ABD"].z15.to_numpy()[e]) for s, e in zip(O.sat, Z["es"])])
    # (2) gömülü etki: olay hisselerinin giriş + 14 kapanışını x1,08 (sonraki barlar da) -> M2r artmalı
    V2 = {k: v.copy() for k, v in V.items()}
    for r in E.itertuples():
        d = V2[r.sembol]; i = d.index.get_loc(r.giris); d.iloc[i + 14:, d.columns.get_indexer(["Open", "High", "Low", "Close"])] *= 1.08
    Z2 = k45_zincir({"ABD": V2, "AVR": _sentetik_panel(5, 500, 9)}, E, H, kesik=None)
    m1 = np.nanmean([_m2r(Z2["PS"]["ABD"].z15.iat[s], Z2["PS"]["ABD"].z15.to_numpy()[e]) for s, e in zip(Z2["O"].sat, Z2["es"])])
    # (3) kesme: bir olayın giriş gününden (eş genişletmesi için g + 2'den) SONRAKİ bütün fiyatlar (bütün hisselerde, hisse başına sabit çarpanla) değişince o olayın
    #     kovası (q), s60, likiditesi, 'yakın eşleşme' bayrağı ve eş kümesi DEĞİŞMEZ (20 olay)
    PS0 = Z["PS"]["ABD"]; fark = 0; kontrol = 0; ix = np.random.default_rng(12).choice(len(O), min(20, len(O)), replace=False)
    for k in ix:
        g = pd.Timestamp(PS0.tarih.iat[int(O.sat.iat[k])]); V3 = {}
        g = gun[min(gun.get_loc(g) + 2, len(gun) - 1)]   # eş genişletmesi (U8) g + 2 gününe kadar giriş alabilir: kesme g + 2'den sonra
        for s, d in V.items():
            d3 = d.copy(); m = (d3.index > g); f = float(np.random.default_rng(int(s[1:])).uniform(0.5, 1.5))
            d3.loc[m, ["Open", "High", "Low", "Close"]] *= f; V3[s] = d3
        Z3 = k45_zincir({"ABD": V3, "AVR": _sentetik_panel(5, 500, 9)}, O.iloc[[k]][["pazar", "sembol", "gun", "giris", "hucre"]], H, kesik=None)
        if not len(Z3["O"]):
            fark += 1; continue
        a, b = int(O.sat.iat[k]), int(Z3["O"].sat.iat[0]); P3 = Z3["PS"]["ABD"]
        for kol in ("q", "q20", "ret20", "s60", "dv20", "yakin"):
            x0, x3 = PS0[kol].iat[a], P3[kol].iat[b]
            fark += int(not (x0 == x3 or (pd.isna(x0) and pd.isna(x3)) or (isinstance(x0, float) and abs(x0 - x3) < 1e-12)))
        fark += len(set(PS0.sembol.to_numpy()[Z["es"][k]]) ^ set(P3.sembol.to_numpy()[Z3["es"][0]]))
        fark += len(set(PS0.sembol.to_numpy()[Z["esB"][k]]) ^ set(P3.sembol.to_numpy()[Z3["esB"][0]])); kontrol += 1
    mB0 = np.nanmean([_m2r(Z["PS"]["ABD"].z15.iat[s_], Z["PS"]["ABD"].z15.to_numpy()[e]) for s_, e in zip(O.sat, Z["esB"]) if len(e)])
    mB1 = np.nanmean([_m2r(Z2["PS"]["ABD"].z15.iat[s_], Z2["PS"]["ABD"].z15.to_numpy()[e]) for s_, e in zip(Z2["O"].sat, Z2["esB"]) if len(e)])
    R = {"etkisiz_m2rB": float(mB0), "gomulu_m2rB": float(mB1), "esB_bulunan": int(sum(len(e) > 0 for e in Z["esB"])),
         "etkisiz_m2r": float(m0), "gomulu_m2r": float(m1), "kesme_olay": int(kontrol), "kesme_fark": int(fark), "n": int(len(O)),
         "gecti": bool(abs(m0) < 0.06 and m1 > m0 + 0.10 and fark == 0 and abs(mB0) < 0.08 and mB1 > mB0 + 0.10)}
    return R


# ====================================================================== ÇAKIŞMA KAPISI ve ANA
def _cakisma_kontrol_k45(_once=_CK_ONCE_K45, _dosya="iz_ara_kutu45.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_K45", {})
    atla = ("_CK_ONCE_K45", "_CK_KAYIT_K45", "_cakisma_kontrol_k45", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "heapq", "logging", "argparse", "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_k45()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 2 / K2: kısa kutu çıkışı yeni cetvelle")
    ap.add_argument("komut", choices=["olay", "levha", "test", "plasebo", "kos"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": k45_olay, "levha": k45_levha, "test": k45_test, "plasebo": k45_plasebo, "kos": k45_kos}[a.komut]
        R = f()
        print(json.dumps(_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut in ("olay", "test") and not R.get("gecti"):
            return 3
        return 0
    except K45Hata as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
