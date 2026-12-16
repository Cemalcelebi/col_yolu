# -*- coding: utf-8 -*-
"""
HYESIL EK1 + EK2 — Cemal'in kademeli alım stratejisi, ön kayıtlı ölçüm (16 Aralık 2026).

Ön kayıtlar (bağlayıcı, değişmez): HYESIL_ON_KAYIT_2026-12-16.md (veri, evren, sinyal),
HYESIL_EK1_STRATEJI_ON_KAYIT_2026-12-16.md (kural, ölçüler, kontroller, karar),
HYESIL_EK2_HEDEF_2026-12-16.md (BİRİNCİL hedef T = H0 x 1,10; İKİNCİL T = C0 x 1,10; 'EMİR GELMEZSE').

Kural (sinyal haftası O0, H0, L0, C0; günlük yol):
  G1 = sinyalden sonraki ilk işlem günü açılışı, sermayenin %25'i (P1). G1 açılışı <= M ise %100 açılışta.
  G2: M = (H0 + L0) / 2; G1'den sonra (G1 günü dahil) günlük en düşük <= M -> kalan %75, dolum min(M, açılış).
  HEDEF: günlük en yüksek >= T -> tamamı, dolum max(T, açılış). Aynı gün G2 + hedef: G2 dolar, hedef ertesi gün.
  KOL A stopsuz: 52. hafta kapanışında değerlenir (varmadı). KOL B: haftalık kapanış < L0 -> o kapanışta çık.
  Kesik: 52 haftalık pencere 31.08.2026'yı aşıyor ve çıkış olmadı -> son kapanış, 'kesik'.
Kontroller: K2P (aynı hafta, aynı S beşte biri, sinyalsiz rastgele hisse, kendi mumuyla aynı kural; 200 tekrar),
K1 (öncesi sakin olmayan büyük yeşil). Karşılaştırma kolları: TEK (%100 G1, aynı çıkış), BEKLE13 / BEKLE26.

hyesil.py içe aktarılır, DEĞİŞTİRİLMEZ. Önek `hs_`; çakışma kapısı.
Komutlar:  python hyesil_strateji.py test  |  python hyesil_strateji.py kos
"""
from __future__ import annotations

_HS_ONCE = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import logging
import argparse
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

HS_DIZIN = os.path.dirname(os.path.abspath(__file__))
if HS_DIZIN not in sys.path:
    sys.path.insert(0, HS_DIZIN)
import hyesil as hy  # noqa: E402  (önceki ölçüm; veri, haftalık mum, S, sinyal, K1, S5, bootstrap)

# ------------------------------------------------------------------ KURAL MOTORU (ön kayıttan; değişmez)


@dataclass(frozen=True)
class HSKural:
    g1_pay: float = 0.25
    hedef_kat: float = 1.10
    hedefler: Tuple[str, ...] = ("H", "C")      # H = H0 x 1,10 (BİRİNCİL, EK2); C = C0 x 1,10 (İKİNCİL, EK1)
    ufuk_hafta: int = 52
    bekle: Tuple[int, ...] = (13, 26)
    varis_ufuk: Tuple[int, ...] = (4, 13, 26, 52)
    maliyet: float = 0.002                     # alım + satım toplam (yatırılan paraya)
    plasebo: int = 200
    bootstrap: int = 2000
    tohum: int = 20261216
    kesim: str = "2026-08-31"
    limit_hafta: int = 8                        # EK3: limit 8 haftada dolmazsa işlem yok
    # (ad, seviye türü, oran): govde = C0 - oran x (C0 - O0); fitil = H0 - oran x (H0 - L0); M = (H0 + L0) / 2
    limit_kollar: Tuple[Tuple[str, str, Optional[float]], ...] = (("S20", "govde", 0.20), ("S40", "govde", 0.40),
                                                                 ("S40F", "fitil", 0.40), ("S50F", "M", None))


HS_KURAL = HSKural()
HS_TUR = {0: "hedef", 1: "stop", 2: "varmadı", 3: "kesik"}
HS_BIG = 10 ** 6

hslog = logging.getLogger("hyesil_strateji")
if not hslog.handlers:
    hslog.setLevel(logging.INFO)
    _a = logging.StreamHandler(sys.stdout)
    _a.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
    hslog.addHandler(_a)
    try:
        _b = logging.FileHandler(os.path.join(HS_DIZIN, "hyesil_strateji.log"), encoding="utf-8")
        _b.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        hslog.addHandler(_b)
    except OSError:
        pass


# ------------------------------------------------------------------ GÜNLÜK DİZİLER (hyesil.hy_hafta_kur ile aynı süzgeç)

def hs_gunluk(d: pd.DataFrame, W: Dict, kesim: pd.Timestamp) -> Dict[str, np.ndarray]:
    d = d[(d.index <= kesim) & (d["Volume"] > 0)]
    d = d.dropna(subset=["Open", "High", "Low", "Close"])
    d = d[(d.High >= d.Low) & (d.Close > 0) & (d.Open > 0)]
    if len(d) != len(W["Hd"]):
        raise RuntimeError("günlük süzgeç hy_hafta_kur ile uyuşmuyor")
    wk = ((d.index - hy._HY_EPOCH).days // 7).to_numpy()
    gi = wk - wk.min()
    wl = np.r_[gi[1:] != gi[:-1], True]
    cuma0 = pd.Timestamp(W["cuma"][0])
    son_cuma = cuma0 + pd.Timedelta(days=7 * int(gi[-1]))
    if son_cuma > kesim:        # son hafta kesikte bitmemiş: haftalık kapanışı yok
        wl[-1] = False
    return {"Od": d["Open"].to_numpy(np.float64), "Hd": d["High"].to_numpy(np.float64),
            "Ld": d["Low"].to_numpy(np.float64), "Cd": d["Close"].to_numpy(np.float64),
            "gi": gi, "wl": wl, "gun": d.index.to_numpy(), "cuma0": cuma0}


def _ilk(m: np.ndarray) -> np.ndarray:
    return np.where(m.any(1), m.argmax(1), HS_BIG)


# ------------------------------------------------------------------ KURAL (tek hisse, vektörlü)

def hs_kural_hisse(D: Dict[str, np.ndarray], O0, H0, L0, C0, I: np.ndarray, kesim: pd.Timestamp,
                   K: HSKural = HS_KURAL) -> Dict[str, np.ndarray]:
    """I = sinyal (karar) haftası dizinleri; O0..C0 o haftaların mumu. Her satır için iki hedef x iki kol + TEK + BEKLE."""
    gi, Od, Hd, Ld, Cd, wl = D["gi"], D["Od"], D["Hd"], D["Ld"], D["Cd"], D["wl"]
    n = len(I); N = len(gi)
    out: Dict[str, np.ndarray] = {}
    s = np.searchsorted(gi, I, side="right")                 # G1 günü
    e = np.searchsorted(gi, I + K.ufuk_hafta, side="right") - 1
    var = s <= np.minimum(e, N - 1)
    s_ = np.minimum(s, N - 1)
    cuma_h = lambda h: (D["cuma0"] + pd.to_timedelta((I + h) * 7, unit="D")).to_numpy()
    kesik52 = cuma_h(K.ufuk_hafta) > np.datetime64(kesim)
    Lm = int(np.max(np.where(var, e - s + 1, 1))) if n else 1
    ar = np.arange(Lm)
    idx = s_[:, None] + ar[None, :]
    ok = (idx <= e[:, None]) & var[:, None]
    idx = np.minimum(idx, N - 1)
    OD, HD, LD, CD, WL = Od[idx], Hd[idx], Ld[idx], Cd[idx], wl[idx] & ok
    P1 = Od[s_]
    M = (H0 + L0) / 2.0
    full = P1 <= M
    kg = np.where(full, HS_BIG, _ilk((LD <= M[:, None]) & ok))      # G2 gün sırası (dolu değilse BIG)
    F2 = np.where(kg < HS_BIG, np.minimum(M, OD[np.arange(n), np.minimum(kg, Lm - 1)]), np.nan)
    ks = _ilk(WL & (CD < L0[:, None]))                               # KOL B stop günü (haftalık kapanış)
    son = np.where(var, e - s_, 0)                                   # pencere son günü (sıra)
    out.update({"P1": P1, "M": M, "tam_G1": full, "kesik52": kesik52, "var": var})
    gun = D["gun"]
    for t in K.hedefler:
        T = (H0 if t == "H" else C0) * K.hedef_kat
        hit = (HD >= T[:, None]) & ok
        kt0 = _ilk(hit)
        hit2 = hit.copy()
        r_ = np.flatnonzero(kg < HS_BIG)
        hit2[r_, kg[r_]] = False                                     # aynı gün G2 + hedef: hedef ertesi gün
        kt = _ilk(hit2)
        for kol in ("A", "B"):
            for tek in (False, True):
                ktt = kt0 if tek else kt
                if kol == "A":
                    cik = np.minimum(ktt, son); tur = np.where(ktt <= son, 0, np.where(kesik52, 3, 2))
                else:
                    ilkc = np.minimum(ktt, ks)
                    cik = np.minimum(ilkc, son)
                    tur = np.where(ktt <= son, np.where(ktt <= ks, 0, 1), np.where(ks <= son, 1, np.where(kesik52, 3, 2)))
                    tur = np.where((ks <= son) & (ks < ktt), 1, tur)
                cg = s_ + cik
                X = np.where(tur == 0, np.maximum(T, Od[np.minimum(s_ + np.minimum(ktt, Lm - 1), N - 1)]),
                             Cd[np.minimum(cg, N - 1)])
                pre = f"{t}_{kol}_TEK" if tek else f"{t}_{kol}"
                if tek:
                    gt = X / P1 - 1.0
                    out[f"{pre}_tur"] = np.where(var, tur, -1)
                    out[f"{pre}_getiri"] = np.where(var, gt, np.nan)
                    continue
                g2 = (~full) & (kg <= cik)
                pay = np.where(full, 1.0, np.where(g2, 1.0, K.g1_pay))
                rt = np.where(full, X / P1 - 1.0,
                              K.g1_pay * (X / P1 - 1.0) + np.where(g2, (1 - K.g1_pay) * (X / F2 - 1.0), 0.0))
                # yolda en derin kâğıt zararı (yatırılan paraya göre), G1 günü .. çıkış günü
                kk = ar[None, :]
                icinde = ok & (kk <= cik[:, None])
                g2var = (~full)[:, None] & (kk >= kg[:, None])
                hisse = np.where(full[:, None], 1.0 / P1[:, None],
                                 K.g1_pay / P1[:, None] + np.where(g2var, (1 - K.g1_pay) / F2[:, None], 0.0))
                maliyet = np.where(full[:, None], 1.0, np.where(g2var, 1.0, K.g1_pay))
                with np.errstate(invalid="ignore"):
                    dd = np.where(icinde, hisse * LD / maliyet - 1.0, np.inf).min(1)
                out[f"{pre}_tur"] = np.where(var, tur, -1)
                out[f"{pre}_cikis_gun"] = np.where(var, gun[np.minimum(cg, N - 1)], np.datetime64("NaT", "ns"))
                out[f"{pre}_hafta"] = np.where(var, gi[np.minimum(cg, N - 1)] - I, -1)
                out[f"{pre}_g2"] = g2 & var
                out[f"{pre}_g2_gun"] = np.where(g2 & var, gun[np.minimum(s_ + np.minimum(kg, Lm - 1), N - 1)], np.datetime64("NaT", "ns"))
                out[f"{pre}_yatirilan_pay"] = pay
                out[f"{pre}_getiri_toplam"] = np.where(var, rt, np.nan)
                out[f"{pre}_getiri_yatirilan"] = np.where(var, rt / pay, np.nan)
                out[f"{pre}_dd"] = np.where(var, dd, np.nan)
        # EK3 BİLGİ kolları: tamamı limit seviyede (S20, S40, S50F); 8 haftada dolmazsa işlem yok (tur 4)
        e8 = np.searchsorted(gi, I + K.limit_hafta, side="right") - 1
        icinde8 = ok & (ar[None, :] <= (e8 - s_)[:, None])
        for arm, tur_sev, frac in K.limit_kollar:
            Lv = M if tur_sev == "M" else (C0 - frac * (C0 - O0) if tur_sev == "govde" else H0 - frac * (H0 - L0))
            kf = _ilk((LD <= Lv[:, None]) & icinde8)
            dol = (kf < HS_BIG) & var
            kfc = np.minimum(kf, Lm - 1)
            Fp = np.minimum(Lv, OD[np.arange(n), kfc])
            ktf = _ilk(hit & (ar[None, :] > kf[:, None]))
            ksf = _ilk(WL & (CD < L0[:, None]) & (ar[None, :] >= kf[:, None]))
            for kol in ("A", "B"):
                if kol == "A":
                    cik = np.minimum(ktf, son); tur = np.where(ktf <= son, 0, np.where(kesik52, 3, 2))
                else:
                    cik = np.minimum(np.minimum(ktf, ksf), son)
                    tur = np.where((ktf <= son) & (ktf <= ksf), 0, np.where(ksf <= son, 1, np.where(kesik52, 3, 2)))
                X = np.where(tur == 0, np.maximum(T, Od[np.minimum(s_ + np.minimum(ktf, Lm - 1), N - 1)]),
                             Cd[np.minimum(s_ + cik, N - 1)])
                pre = f"{t}_{kol}_{arm}"
                out[f"{pre}_dolan"] = dol
                out[f"{pre}_tur"] = np.where(dol, tur, np.where(var, 4, -1))
                out[f"{pre}_getiri"] = np.where(dol, X / Fp - 1.0, np.where(var, 0.0, np.nan))
                out[f"{pre}_cikis_gun"] = np.where(dol, gun[np.minimum(s_ + cik, N - 1)], np.datetime64("NaT", "ns"))
    for h in K.bekle:
        eh = np.searchsorted(gi, I + h, side="right") - 1
        okh = var & (eh >= s_)
        out[f"BEKLE{h}"] = np.where(okh, Cd[np.minimum(eh, N - 1)] / P1 - 1.0, np.nan)
        out[f"BEKLE{h}_kesik"] = cuma_h(h) > np.datetime64(kesim)
    for h in K.varis_ufuk:
        out[f"pencere{h}_tam"] = cuma_h(h) <= np.datetime64(kesim)
    return out


# ------------------------------------------------------------------ PAZAR

def hs_pazar(pazar: str, Kh=hy.HY_KURAL, K: HSKural = HS_KURAL, V=None) -> Tuple[pd.DataFrame, pd.DataFrame, Dict]:
    if V is None:
        V = hy.hy_veri_yukle(pazar)
    P, say = hy.hy_panel(V, pazar, Kh)
    kes = pd.Timestamp(Kh.kesim)
    parca = []
    t0 = time.time()
    for j, (s, Ps) in enumerate(P.groupby("sembol", sort=False)):
        W = hy.hy_hafta_kur(V[s], pazar, Kh)
        D = hs_gunluk(V[s], W, kes)
        cuma = pd.to_datetime(W["cuma"])
        I = cuma.get_indexer(pd.to_datetime(Ps["hafta"].values))
        if (I < 0).any():
            raise RuntimeError(f"{s}: hafta eşlemesi bozuk")
        R = hs_kural_hisse(D, W["O"][I], W["H"][I], W["L"][I], W["C"][I], I, kes, K)
        R = pd.DataFrame(R, index=Ps.index)
        R["O0"] = W["O"][I]; R["L0"] = W["L"][I]
        parca.append(R)
        if j % 300 == 0:
            hslog.info("%s kural: %d hisse (%.0f sn)", pazar, j, time.time() - t0)
    R = pd.concat(parca).loc[P.index]
    P = pd.concat([P, R], axis=1)
    if not P["var"].all():
        hslog.warning("%s: %d satırda G1 günü yok", pazar, int((~P["var"]).sum()))
    return P, say


# ------------------------------------------------------------------ K2P ÖRNEKLEME

def hs_k2p_sec(P: pd.DataFrame, ev: np.ndarray, B: int, rng: np.random.Generator) -> np.ndarray:
    """ev = olay satır konumları; dönüş (n_olay, B) eş satır konumları: aynı hafta, aynı S5, sinyalsiz uygun satır."""
    ns = np.flatnonzero(~P["SIN"].to_numpy(bool))
    hucre_all = P["hafta"].values.astype("datetime64[ns]").astype(np.int64) * 10 + P["S5"].to_numpy(np.int64)
    hc = hucre_all[ns]
    sira = np.argsort(hc, kind="stable"); ns = ns[sira]; hc = hc[sira]
    anah, bas, say = np.unique(hc, return_index=True, return_counts=True)
    eh = hucre_all[ev]
    pos = np.clip(np.searchsorted(anah, eh), 0, len(anah) - 1)
    if not (anah[pos] == eh).all():
        raise RuntimeError("K2P: eşi olmayan olay var")
    r = np.floor(rng.random((len(ev), B)) * say[pos][:, None]).astype(np.int64)
    return ns[bas[pos][:, None] + r]


# ------------------------------------------------------------------ ÖZET İSTATİSTİK

def hs_istat(P: pd.DataFrame, satir: np.ndarray, t: str, kol: str, K: HSKural = HS_KURAL) -> Dict[str, float]:
    pre = f"{t}_{kol}"
    g = lambda c: P[c].to_numpy()[satir]
    tur = g(f"{pre}_tur"); hf = g(f"{pre}_hafta")
    gt = g(f"{pre}_getiri_toplam").astype(float); gy = g(f"{pre}_getiri_yatirilan").astype(float)
    pay = g(f"{pre}_yatirilan_pay").astype(float); dd = g(f"{pre}_dd").astype(float)
    n = len(satir)
    o = {"n": n, "hedef_pay": np.mean(tur == 0), "G2_pay": np.mean(g(f"{pre}_g2")), "tam_G1_pay": np.mean(g("tam_G1")),
         "stop_pay": np.mean(tur == 1), "varmadi_pay": np.mean(tur == 2), "kesik_say": int(np.sum(tur == 3)),
         "kesik_pay": np.mean(tur == 3)}
    for h in K.varis_ufuk:
        tam = g(f"pencere{h}_tam").astype(bool)
        varan = (tur == 0) & (hf <= h)
        den = tam | varan
        o[f"varis_{h}h"] = float(varan[den].mean()) if den.any() else np.nan
        o[f"varis_{h}h_n"] = int(den.sum())
    o["varis_hafta_ortanca"] = float(np.median(hf[tur == 0])) if (tur == 0).any() else np.nan
    vm = tur == 2
    o["varmadi_getiri_yat_ortanca"] = float(np.median(gy[vm])) if vm.any() else np.nan
    o["varmadi_getiri_top_ortanca"] = float(np.median(gt[vm])) if vm.any() else np.nan
    o["varmadi_getiri_yat_q05"] = float(np.quantile(gy[vm], 0.05)) if vm.any() else np.nan
    o["varmadi_dd_ortanca"] = float(np.median(dd[vm])) if vm.any() else np.nan
    st = tur == 1
    o["stop_getiri_yat_ortanca"] = float(np.median(gy[st])) if st.any() else np.nan
    o["stop_getiri_yat_ortalama"] = float(np.mean(gy[st])) if st.any() else np.nan
    o["stop_getiri_top_ortanca"] = float(np.median(gt[st])) if st.any() else np.nan
    o["stop_getiri_top_ortalama"] = float(np.mean(gt[st])) if st.any() else np.nan
    for ad, x in (("top", gt), ("yat", gy)):
        o[f"{ad}_ortalama"] = float(np.mean(x)); o[f"{ad}_ortanca"] = float(np.median(x))
        o[f"{ad}_q05"] = float(np.quantile(x, 0.05)); o[f"{ad}_q01"] = float(np.quantile(x, 0.01))
        o[f"{ad}_le_m20"] = float(np.mean(x <= -0.20))
    o["top_ortalama_maliyetli"] = float(np.mean(gt - K.maliyet * pay))
    o["yat_ortalama_maliyetli"] = float(np.mean(gy - K.maliyet))
    kes = tur == 3
    o["top_ortalama_kesik_haric"] = float(np.mean(gt[~kes])) if (~kes).any() else np.nan
    o["dd_ortanca"] = float(np.median(dd)); o["dd_le_m30"] = float(np.mean(dd <= -0.30))
    # TEK ve BEKLE (aynı satırlar)
    tg = g(f"{pre}_TEK_getiri").astype(float); ttur = g(f"{pre}_TEK_tur")
    o.update({"TEK_ortalama": float(np.mean(tg)), "TEK_ortanca": float(np.median(tg)), "TEK_q05": float(np.quantile(tg, 0.05)),
              "TEK_le_m20": float(np.mean(tg <= -0.2)), "TEK_hedef_pay": float(np.mean(ttur == 0)),
              "TEK_ortalama_maliyetli": float(np.mean(tg - K.maliyet))})
    for h in K.bekle:
        b = g(f"BEKLE{h}").astype(float); bk = g(f"BEKLE{h}_kesik").astype(bool)
        bb = b[np.isfinite(b)]
        o.update({f"BEKLE{h}_ortalama": float(np.mean(bb)), f"BEKLE{h}_ortanca": float(np.median(bb)),
                  f"BEKLE{h}_q05": float(np.quantile(bb, 0.05)), f"BEKLE{h}_le_m20": float(np.mean(bb <= -0.2)),
                  f"BEKLE{h}_kesik_say": int(bk.sum()), f"BEKLE{h}_ortalama_maliyetli": float(np.mean(bb - K.maliyet))})
    return {k: (float(v) if not isinstance(v, int) else v) for k, v in o.items()}


def hs_fark(P: pd.DataFrame, ev: np.ndarray, Q: np.ndarray, t: str, kol: str, donemler, K: HSKural,
            rng: np.random.Generator, col: str = "getiri_toplam") -> List[Dict]:
    c = f"{t}_{kol}_{col}"
    v = P[c].to_numpy(float)
    x = v[ev]; yq = v[Q]; y = yq.mean(1)
    hafta = P["hafta"].to_numpy()[ev]; ay = P["ay"].to_numpy()[ev]
    r = []
    for dn, b, s in donemler:
        m = (hafta >= np.datetime64(b)) & (hafta <= np.datetime64(s))
        f, lo, hi, nn = hy.hy_fark_ci(x[m], y[m], ay[m], K.bootstrap, rng)
        r.append({"hedef": t, "kol": kol, "olcu": col, "donem": dn, "n": nn, "SIN_ortalama": float(np.mean(x[m])),
                  "K2P_ortalama": float(np.mean(y[m])), "fark": f, "alt": lo, "ust": hi,
                  "SIN_ortanca": float(np.median(x[m])), "K2P_ortanca": float(np.median(yq[m].ravel())),
                  "ortanca_fark": float(np.median(x[m]) - np.median(yq[m].ravel()))})
    return r


HS_SECENEK = ("S0", "S20", "S40", "S40F", "S50F", "KADEMELI")


def hs_sec_kol(P: pd.DataFrame, t: str, kol: str, arm: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(dolan, tur, toplam sermaye getirisi) — dolmayan işlem 0 getiri (nakit)."""
    pre = f"{t}_{kol}"
    if arm == "S0":
        g = P[f"{pre}_TEK_getiri"].to_numpy(float); return np.ones(len(P), bool), P[f"{pre}_TEK_tur"].to_numpy(), g
    if arm == "KADEMELI":
        return np.ones(len(P), bool), P[f"{pre}_tur"].to_numpy(), P[f"{pre}_getiri_toplam"].to_numpy(float)
    return P[f"{pre}_{arm}_dolan"].to_numpy(bool), P[f"{pre}_{arm}_tur"].to_numpy(), P[f"{pre}_{arm}_getiri"].to_numpy(float)


def hs_secenek(P: pd.DataFrame, ev: np.ndarray, Q: np.ndarray, donemler, K: HSKural, rng: np.random.Generator, pazar: str) -> List[Dict]:
    hafta = P["hafta"].to_numpy()[ev]; ay = P["ay"].to_numpy()[ev]
    out = []
    for t in K.hedefler:
        for kol in ("A", "B"):
            for arm in HS_SECENEK:
                dol, tur, g = hs_sec_kol(P, t, kol, arm)
                for dn, b, s in donemler:
                    m = (hafta >= np.datetime64(b)) & (hafta <= np.datetime64(s))
                    r = {"pazar": pazar, "hedef": t, "kol": kol, "giris": arm, "donem": dn}
                    for grup, sat in (("SİNYAL", ev[m]), ("K2P", Q[m].ravel())):
                        d_, tu, gg = dol[sat], tur[sat], g[sat]
                        r.update({f"{grup}_n": len(sat), f"{grup}_dolan": float(d_.mean()),
                                  f"{grup}_hedef": float(np.mean(tu == 0)), f"{grup}_varmadi": float(np.mean(tu == 2)),
                                  f"{grup}_stop": float(np.mean(tu == 1)), f"{grup}_kesik": float(np.mean(tu == 3)),
                                  f"{grup}_ortalama": float(np.mean(gg)), f"{grup}_ortanca": float(np.median(gg)),
                                  f"{grup}_q05": float(np.quantile(gg, 0.05))})
                    x = g[ev[m]]; y = g[Q[m]].mean(1)
                    f, lo, hi, nn = hy.hy_fark_ci(x, y, ay[m], K.bootstrap, rng)
                    r.update({"fark": f, "alt": lo, "ust": hi, "ortanca_fark": float(np.median(x) - np.median(g[Q[m]].ravel()))})
                    out.append(r)
    return out


def hs_etiket(F: pd.DataFrame, t: str, kol: str) -> Tuple[str, Dict]:
    g = lambda dn: F[(F.hedef == t) & (F.kol == kol) & (F.olcu == "getiri_toplam") & (F.donem == dn)].iloc[0]
    a, a1, a2 = g("tumu"), g("2014-19"), g("2020-26")
    det = {"fark_alt>0": bool(a.alt > 0), "ortanca_fark>=0": bool(a.ortanca_fark >= 0),
           "alt_donem_isaret_ayni": bool(np.sign(a1.fark) == np.sign(a2.fark)),
           "SIN_ortalama>0": bool(a.SIN_ortalama > 0), "fark_ust<0": bool(a.ust < 0),
           "aralik_0_iceriyor": bool(a.alt <= 0 <= a.ust)}
    if (not det["SIN_ortalama>0"]) or det["fark_ust<0"]:
        et = "TUTMADI"
    elif det["fark_alt>0"] and det["ortanca_fark>=0"] and det["alt_donem_isaret_ayni"]:
        et = "KURAL + SİNYAL ÜSTÜN"
    elif det["aralik_0_iceriyor"]:
        et = "KURAL İŞLİYOR, SİNYAL KATMIYOR"
    else:
        et = "ÜÇ ETİKETİN HİÇBİRİ (ön kayıt koşulları karşılanmadı; bkz. koşullar)"
    return et, det


# ------------------------------------------------------------------ TEST

def _yol(hafta0: Tuple[float, float, float, float], gunler: List[Tuple[float, float, float, float]], once: int = 30):
    """Sentetik günlük veri: 'once' sakin hafta (5 gün, fiyat 100), sinyal haftası (5 gün; O0, H0, L0, C0), ardından günler."""
    rows = []
    for _ in range(once * 5):
        rows.append((100.0, 100.5, 99.5, 100.0))
    O0, H0, L0, C0 = hafta0
    rows += [(O0, O0 + 1, L0, O0 + 1), (O0 + 1, H0, O0 + 1, O0 + 2), (O0 + 2, O0 + 3, O0 + 1, O0 + 3),
             (O0 + 3, O0 + 4, O0 + 2, O0 + 4), (O0 + 4, H0 - 1, O0 + 3, C0)]
    rows += gunler
    idx = pd.bdate_range("2020-01-06", periods=len(rows))
    d = pd.DataFrame(rows, columns=["Open", "High", "Low", "Close"], index=idx)
    d["Volume"] = 1e6
    return d, once


def hs_tek_yol(d: pd.DataFrame, i: int, kes="2100-01-01") -> Dict[str, float]:
    kes = pd.Timestamp(kes)
    W = hy.hy_hafta_kur(d, "SYN", hy.HY_KURAL, kesim=kes)
    D = hs_gunluk(d, W, kes)
    I = np.array([i])
    R = hs_kural_hisse(D, W["O"][I], W["H"][I], W["L"][I], W["C"][I], I, kes)
    return {k: (v[0] if hasattr(v, "__len__") else v) for k, v in R.items()}


def hs_test() -> bool:
    ok = True
    sonuc = {}
    # sinyal haftası: O0=100, H0=120, L0=100, C0=118  -> M = 110; T_H = 132; T_C = 129.8
    h0 = (100.0, 120.0, 100.0, 118.0)
    sabit = [(118, 119, 116, 118)] * 4

    def bak(ad, gun, bekle: Dict[str, float], kes="2100-01-01"):
        nonlocal ok
        d, i = _yol(h0, gun)
        R = hs_tek_yol(d, i, kes)
        hata = []
        for k, v in bekle.items():
            r = R[k]
            if isinstance(v, float):
                if not (np.isfinite(r) and abs(r - v) < 1e-9):
                    hata.append((k, r, v))
            elif r != v:
                hata.append((k, r, v))
        sonuc[ad] = {"gecti": not hata, "hata": [tuple(map(str, h)) for h in hata]}
        if hata:
            ok = False; hslog.error("TEST %s KALDI: %s", ad, hata)
        else:
            hslog.info("TEST %s geçti", ad)
    # 1) yalnız G1 + hedef (H): G1 açılış 118 (25%), 3. gün yüksek 133 -> dolum 132
    bak("yalniz_G1_hedef", [(118, 119, 115, 118), (118, 125, 117, 124), (124, 133, 123, 130)] + sabit,
        {"H_A_tur": 0, "H_A_g2": False, "H_A_getiri_yatirilan": 132 / 118 - 1, "H_A_getiri_toplam": 0.25 * (132 / 118 - 1),
         "H_A_TEK_getiri": 132 / 118 - 1, "C_A_tur": 0, "C_A_getiri_yatirilan": 129.8 / 118 - 1})
    # 2) G1 + G2 + hedef: 2. gün düşük 108 (açılış 112) -> G2 110; sonra 133
    gt = 0.25 * (132 / 118 - 1) + 0.75 * (132 / 110 - 1)
    bak("G1_G2_hedef", [(118, 119, 115, 116), (112, 113, 108, 111), (111, 125, 110, 124), (124, 133, 123, 130)] + sabit,
        {"H_A_tur": 0, "H_A_g2": True, "H_A_getiri_toplam": gt, "H_A_getiri_yatirilan": gt,
         "H_A_dd": min(0.25 / 118 * 115 / 0.25, (0.25 / 118 + 0.75 / 110) * 108) - 1,
         "H_A_S20_dolan": True, "H_A_S20_getiri": 132 / 112 - 1, "H_A_S50F_getiri": 132 / 110 - 1, "H_A_S40_getiri": 132 / 110.8 - 1, "H_A_S40F_getiri": 132 / 112 - 1})
    # 2b) G2 boşluklu açılış: açılış 105 <= M -> dolum 105
    gt = 0.25 * (132 / 118 - 1) + 0.75 * (132 / 105 - 1)
    bak("G2_bosluk", [(118, 119, 115, 116), (105, 107, 104, 106), (106, 133, 105, 130)] + sabit,
        {"H_A_g2": True, "H_A_getiri_toplam": gt})
    # 3) G1 günü açılış <= M: 108 -> %100 açılışta
    bak("G1_acilis_M_alti", [(108, 112, 107, 111), (111, 133, 110, 130)] + sabit,
        {"tam_G1": True, "H_A_g2": False, "H_A_getiri_toplam": 132 / 108 - 1, "H_A_getiri_yatirilan": 132 / 108 - 1,
         "H_A_yatirilan_pay": 1.0})
    # 4) boşluklu hedef: açılış 140 >= T -> dolum 140
    bak("bosluklu_hedef", [(118, 119, 116, 118), (140, 141, 139, 140)] + sabit,
        {"H_A_tur": 0, "H_A_getiri_toplam": 0.25 * (140 / 118 - 1)})
    # 5) KOL B stop: haftalık kapanış < L0 (100) -> o kapanışta; KOL A 52. hafta kapanışında
    yol = [(118, 119, 112, 113), (113, 114, 109, 110), (110, 111, 104, 105), (105, 106, 98, 99), (99, 100, 97, 98)]  # hafta1 kapanış 98
    yol += [(98, 99, 97, 98)] * (5 * 60)
    gt_b = 0.25 * (98 / 118 - 1) + 0.75 * (98 / 110 - 1)
    bak("KOL_B_stop", yol, {"H_B_tur": 1, "H_B_g2": True, "H_B_getiri_toplam": gt_b, "H_B_hafta": 1,
                            "H_A_tur": 2, "H_A_hafta": 52, "H_A_getiri_toplam": gt_b, "H_B_TEK_tur": 1,
                            "H_B_TEK_getiri": 98 / 118 - 1})
    # 6) 52 hafta varmadı (stopsuz): fiyat 115'te yatay (M üstü, L0 üstü)
    yol = [(118, 119, 115, 116)] + [(116, 117, 115, 116)] * (5 * 60)
    bak("varmadi_52", yol, {"H_A_tur": 2, "H_A_hafta": 52, "H_A_g2": False, "H_A_getiri_yatirilan": 116 / 118 - 1,
                            "H_B_tur": 2, "BEKLE13": 116 / 118 - 1, "H_A_S40_dolan": False, "H_A_S40_tur": 4,
                            "H_A_S40_getiri": 0.0, "H_A_S20_dolan": False})
    # 6b) kesik: aynı yol, veri 20. haftada kesik
    d, i = _yol(h0, yol)
    kes = d.index[(i + 21) * 5 - 1]
    bak("kesik", yol, {"H_A_tur": 3, "H_A_getiri_yatirilan": 116 / 118 - 1}, kes=str(kes.date()))
    # 7) aynı gün G2 + hedef: gün 2 düşük 109 ve yüksek 133 -> G2 dolar, hedef ertesi gün (yüksek 133, açılış 125)
    gt = 0.25 * (132 / 118 - 1) + 0.75 * (132 / 110 - 1)
    bak("ayni_gun_G2_hedef", [(118, 119, 116, 117), (117, 133, 109, 125), (125, 133, 124, 130)] + sabit,
        {"H_A_tur": 0, "H_A_g2": True, "H_A_hafta": 1, "H_A_getiri_toplam": gt, "H_A_TEK_getiri": 132 / 118 - 1})
    # (b) kesme testi
    sonuc["kesme"] = hs_kesme_testi(100)
    if sonuc["kesme"]["fark"] != 0:
        ok = False
    # (c) rastgele yürüyüş: SİNYAL - K2P ~0
    sonuc["rastgele"] = hs_rastgele_test()
    with open(os.path.join(HS_DIZIN, "hyesil_strateji_test.json"), "w", encoding="utf-8") as f:
        json.dump({"gecti": ok, "sonuc": sonuc}, f, ensure_ascii=False, indent=1, default=str)
    hslog.info("TEST %s", "GEÇTİ" if ok else "KALDI")
    return ok


def hs_kesme_testi(n: int) -> Dict:
    """100 olay: veri çıkış gününden (iki hedef x iki kol + TEK'in en geç çıkışı) sonra kesilince sonuç aynı mı."""
    rng = np.random.default_rng(HS_KURAL.tohum + 2)
    V = hy.hy_veri_yukle("ABD")
    E = pd.read_csv(os.path.join(HS_DIZIN, "hyesil_olay_ABD.csv"), usecols=["sembol", "hafta"])
    sec = E.iloc[rng.permutation(len(E))[:n]]
    kes = pd.Timestamp(HS_KURAL.kesim)
    anah = []
    for t in HS_KURAL.hedefler:
        for kol in ("A", "B"):
            anah += [f"{t}_{kol}_{x}" for x in ("tur", "getiri_toplam", "getiri_yatirilan", "dd", "hafta", "g2")]
            anah += [f"{t}_{kol}_TEK_tur", f"{t}_{kol}_TEK_getiri"]
            anah += [f"{t}_{kol}_{arm}_{x}" for arm, _, _ in HS_KURAL.limit_kollar for x in ("tur", "getiri")]
    fark = 0; detay = []
    for _, r in sec.iterrows():
        d = V[r.sembol]
        W = hy.hy_hafta_kur(d, "ABD"); D = hs_gunluk(d, W, kes)
        I = np.array([pd.to_datetime(W["cuma"]).get_loc(pd.Timestamp(r.hafta))])
        R = hs_kural_hisse(D, W["O"][I], W["H"][I], W["L"][I], W["C"][I], I, kes)
        cik = max(pd.Timestamp(R[f"{t}_{k}_cikis_gun"][0]) for t in HS_KURAL.hedefler for k in ("A", "B"))
        # limit kolları (dolanlar) kendi çıkış günleriyle; dolmayanlar için 8 haftalık limit penceresinin sonu
        for t in HS_KURAL.hedefler:
            for k in ("A", "B"):
                for a, _, _ in HS_KURAL.limit_kollar:
                    cg = R[f"{t}_{k}_{a}_cikis_gun"][0]
                    if not pd.isna(cg):
                        cik = max(cik, pd.Timestamp(cg))
                    else:
                        e8 = np.searchsorted(D["gi"], I[0] + HS_KURAL.limit_hafta, side="right") - 1
                        cik = max(cik, pd.Timestamp(D["gun"][min(e8, len(D["gi"]) - 1)]))
        # TEK çıkışı da kapsansın
        dk = d[d.index <= cik]
        Wk = hy.hy_hafta_kur(dk, "ABD"); Dk = hs_gunluk(dk, Wk, kes)
        Ik = np.array([pd.to_datetime(Wk["cuma"]).get_loc(pd.Timestamp(r.hafta))])
        Rk = hs_kural_hisse(Dk, Wk["O"][Ik], Wk["H"][Ik], Wk["L"][Ik], Wk["C"][Ik], Ik, kes)
        for k in anah:
            a, b = R[k][0], Rk[k][0]
            if k.endswith("tur") and a == 3:     # kesik zaten son veride; aynı kalmalı
                pass
            esit = (a == b) or (isinstance(a, float) and np.isnan(a) and np.isnan(b))
            if not esit:
                fark += 1; detay.append((r.sembol, str(r.hafta), k, str(a), str(b)))
    hslog.info("KESME TESTİ: %d olay, fark %d", len(sec), fark)
    return {"olay": len(sec), "fark": fark, "detay": detay[:20],
            "not": "TEK çıkışı hedef/stop ile aynı ya da daha erken; kesim en geç strateji çıkışında"}


def hs_rastgele_test() -> Dict:
    Kh = hy.HYKural(kesim="2100-01-01")
    rng = np.random.default_rng(HS_KURAL.tohum)
    V = hy.hy_sentetik(300, 2600, rng)
    K = HSKural(kesim="2100-01-01", plasebo=50, bootstrap=500)
    P, _ = hs_pazar("SYN", Kh, K, V=V)
    P = P.reset_index(drop=True)
    # yalnız 52 haftalık penceresi dolu olaylar (sentetik seri sonu kesik sayılmasın)
    P = P[P["var"] & P["pencere52_tam"]].reset_index(drop=True) if "pencere52_tam" in P else P
    son_gun = max(d.index.max() for d in V.values())
    P = P[P["hafta"] <= son_gun - pd.Timedelta(days=7 * 53)].reset_index(drop=True)
    ev = np.flatnonzero(P["SIN"].to_numpy(bool))
    Q = hs_k2p_sec(P, ev, K.plasebo, rng)
    out = {}
    for t in K.hedefler:
        for kol in ("A", "B"):
            F = hs_fark(P, ev, Q, t, kol, (("tumu", "1900-01-01", "2100-01-01"),), K, rng)[0]
            out[f"{t}_{kol}"] = {k: F[k] for k in ("n", "SIN_ortalama", "K2P_ortalama", "fark", "alt", "ust", "ortanca_fark")}
            hslog.info("RASTGELE %s_%s: n %d fark %.4f [%.4f; %.4f]", t, kol, F["n"], F["fark"], F["alt"], F["ust"])
    return out


# ------------------------------------------------------------------ KOŞU

def hs_kos() -> None:
    K = HS_KURAL; Kh = hy.HY_KURAL
    tj = os.path.join(HS_DIZIN, "hyesil_strateji_test.json")
    test = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else None
    if test is None or not test.get("gecti"):
        raise RuntimeError("önce 'test' geçmeli")
    rng = np.random.default_rng(K.tohum)
    t0 = time.time()
    OZ, FK, SC, sayim, etiket, dogrulama = [], [], [], {}, {}, {}
    for pazar in ["ABD", "BIST"]:
        P, say = hs_pazar(pazar, Kh, K)
        P = P.reset_index(drop=True)
        # (1) olay doğrulaması: önceki ölçümün olay listesiyle aynı mı
        eski = pd.read_csv(os.path.join(HS_DIZIN, f"hyesil_olay_{pazar}.csv"), usecols=["sembol", "hafta"])
        eski_k = set(zip(eski.sembol, pd.to_datetime(eski.hafta)))
        ev = np.flatnonzero(P["SIN"].to_numpy(bool))
        yeni_k = set(zip(P.sembol.to_numpy()[ev], pd.to_datetime(P.hafta.to_numpy()[ev])))
        dogrulama[pazar] = {"eski": len(eski_k), "yeni": len(yeni_k), "ortak": len(eski_k & yeni_k),
                            "yalniz_eski": len(eski_k - yeni_k), "yalniz_yeni": len(yeni_k - eski_k)}
        hslog.info("%s olay doğrulaması: %s", pazar, dogrulama[pazar])
        if eski_k != yeni_k:
            raise RuntimeError(f"{pazar}: olay listesi önceki ölçümle aynı değil: {dogrulama[pazar]} — DUR")
        if not P["var"].iloc[ev].all():
            raise RuntimeError(f"{pazar}: G1 günü olmayan olay var — DUR")
        k1 = np.flatnonzero(P["K1"].to_numpy(bool))
        Q = hs_k2p_sec(P, ev, K.plasebo, rng)
        hafta = P["hafta"].to_numpy()
        for dn, b, s in Kh.donemler:
            me = (hafta[ev] >= np.datetime64(b)) & (hafta[ev] <= np.datetime64(s))
            mk = (hafta[k1] >= np.datetime64(b)) & (hafta[k1] <= np.datetime64(s))
            for t in K.hedefler:
                for kol in ("A", "B"):
                    for grup, satir in (("SİNYAL", ev[me]), ("K2P", Q[me].ravel()), ("K1", k1[mk])):
                        r = hs_istat(P, satir, t, kol, K)
                        r.update({"pazar": pazar, "donem": dn, "hedef": t, "kol": kol, "grup": grup})
                        OZ.append(r)
        for t in K.hedefler:
            for kol in ("A", "B"):
                for col in ("getiri_toplam", "getiri_yatirilan"):
                    for r in hs_fark(P, ev, Q, t, kol, Kh.donemler, K, rng, col):
                        r["pazar"] = pazar; FK.append(r)
        # maliyetli toplam fark (bilgi)
        for t in K.hedefler:
            for kol in ("A", "B"):
                c = f"{t}_{kol}_getiri_toplam"; pc = f"{t}_{kol}_yatirilan_pay"
                P[f"{t}_{kol}_getiri_toplam_maliyetli"] = P[c] - K.maliyet * P[pc]
                for r in hs_fark(P, ev, Q, t, kol, Kh.donemler, K, rng, "getiri_toplam_maliyetli"):
                    r["pazar"] = pazar; FK.append(r)
        SC.extend(hs_secenek(P, ev, Q, Kh.donemler, K, rng, pazar))
        Fp = pd.DataFrame([r for r in FK if r["pazar"] == pazar])
        etiket[pazar] = {f"{t}_{kol}": hs_etiket(Fp, t, kol) for t in K.hedefler for kol in ("A", "B")}
        # işlem dosyası (olay başına) + K2P olay başına ortalama
        kol = ["sembol", "hafta", "S", "S5", "ay", "O0", "H0", "L0", "C0", "P1", "M", "tam_G1", "kesik52"]
        Eo = P.iloc[ev][kol].copy()
        Eo.insert(Eo.columns.get_loc("C0") + 1, "T_H", Eo["H0"] * K.hedef_kat)
        Eo.insert(Eo.columns.get_loc("T_H") + 1, "T_C", Eo["C0"] * K.hedef_kat)
        for t in K.hedefler:
            for kk in ("A", "B"):
                pre = f"{t}_{kk}"
                Eo[f"{pre}_g2"] = P[f"{pre}_g2"].to_numpy()[ev]
                Eo[f"{pre}_g2_gun"] = pd.to_datetime(P[f"{pre}_g2_gun"].to_numpy()[ev]).date
                Eo[f"{pre}_cikis"] = [HS_TUR.get(int(x), "") for x in P[f"{pre}_tur"].to_numpy()[ev]]
                Eo[f"{pre}_cikis_gun"] = pd.to_datetime(P[f"{pre}_cikis_gun"].to_numpy()[ev]).date
                for c in ("hafta", "getiri_toplam", "getiri_yatirilan", "dd"):
                    Eo[f"{pre}_{c if c != 'hafta' else 'hafta_sayisi'}"] = P[f"{pre}_{c}"].to_numpy()[ev]
                Eo[f"{pre}_TEK_getiri"] = P[f"{pre}_TEK_getiri"].to_numpy()[ev]
                Eo[f"{pre}_K2P_getiri_toplam_ort"] = P[f"{pre}_getiri_toplam"].to_numpy(float)[Q].mean(1)
                for arm, _, _ in K.limit_kollar:
                    Eo[f"{pre}_{arm}_dolan"] = P[f"{pre}_{arm}_dolan"].to_numpy()[ev]
                    Eo[f"{pre}_{arm}_cikis"] = [{4: "dolmadı"}.get(int(x), HS_TUR.get(int(x), "")) for x in P[f"{pre}_{arm}_tur"].to_numpy()[ev]]
                    Eo[f"{pre}_{arm}_getiri"] = P[f"{pre}_{arm}_getiri"].to_numpy()[ev]
        for h in K.bekle:
            Eo[f"BEKLE{h}_getiri"] = P[f"BEKLE{h}"].to_numpy()[ev]
            Eo[f"BEKLE{h}_kesik"] = P[f"BEKLE{h}_kesik"].to_numpy()[ev]
        Eo["hafta"] = pd.to_datetime(Eo["hafta"]).dt.date
        Eo.to_csv(os.path.join(HS_DIZIN, f"hyesil_strateji_islem_{pazar}.csv"), index=False, float_format="%.6g")
        say["olay"] = len(ev); say["K1"] = len(k1)
        sayim[pazar] = say
        del P, Q
    Z = pd.DataFrame(OZ); F = pd.DataFrame(FK); SCd = pd.DataFrame(SC)
    Z.to_csv(os.path.join(HS_DIZIN, "hyesil_strateji_ozet.csv"), index=False, float_format="%.6g")
    SCd.to_csv(os.path.join(HS_DIZIN, "hyesil_strateji_secenek.csv"), index=False, float_format="%.6g")
    F.to_csv(os.path.join(HS_DIZIN, "hyesil_strateji_fark.csv"), index=False, float_format="%.6g")
    with open(os.path.join(HS_DIZIN, "hyesil_strateji_kos.json"), "w", encoding="utf-8") as f:
        json.dump({"dogrulama": dogrulama, "sayim": sayim, "etiket": etiket, "sure_sn": time.time() - t0,
                   "kural": asdict(K)}, f, ensure_ascii=False, indent=1, default=str)
    hs_rapor(Z, F, dogrulama, etiket, test, SCd)
    hslog.info("KOŞU BİTTİ (%.0f sn)", time.time() - t0)


# ------------------------------------------------------------------ RAPOR

def _y(x, d=1):
    return "" if x is None or not np.isfinite(x) else f"{100 * x:.{d}f}"


def _s(x, d=1):
    return "" if x is None or not np.isfinite(x) else f"{x:.{d}f}"


HS_HAD = {"H": "BİRİNCİL hedef T = H0 x 1,10", "C": "İKİNCİL hedef T = C0 x 1,10"}


def hs_secenek_tablo(SC: pd.DataFrame, pazar: str) -> List[str]:
    T = ["| hedef | kol | giriş | dönem | SİN dolan % | K2P dolan % | SİN hedef % | K2P hedef % | SİN varmayan % | SİN stop % | "
         "SİN ort | SİN ortanca | SİN en kötü %5 | K2P ort | K2P ortanca | K2P en kötü %5 | fark | %95 alt | %95 üst | ortanca farkı | not |",
         "|---" * 21 + "|"]
    z = SC[SC.pazar == pazar]
    for t in ("H", "C"):
        for kol in ("A", "B"):
            for arm in HS_SECENEK:
                zz = z[(z.hedef == t) & (z.kol == kol) & (z.giris == arm)].set_index("donem")
                a1, a2, a = zz.loc["2014-19"], zz.loc["2020-26"], zz.loc["tumu"]
                ayni = np.sign(a1.fark) == np.sign(a2.fark) == np.sign(a.fark)
                notu = "aynı yön, aralık 0 dışı (aday kol, BİLGİ)" if (ayni and a.alt > 0 and a1.fark > 0) else (
                    "alt dönemler aynı yön" if ayni else "alt dönemler ters yön")
                for dn in ("2014-19", "2020-26", "tumu"):
                    r = zz.loc[dn]
                    T.append(f"| {t} | {kol} | {arm} | {dn} | {_y(r['SİNYAL_dolan'])} | {_y(r['K2P_dolan'])} | {_y(r['SİNYAL_hedef'])} | {_y(r['K2P_hedef'])} | "
                             f"{_y(r['SİNYAL_varmadi'])} | {_y(r['SİNYAL_stop'])} | {_y(r['SİNYAL_ortalama'], 2)} | {_y(r['SİNYAL_ortanca'], 2)} | {_y(r['SİNYAL_q05'])} | "
                             f"{_y(r['K2P_ortalama'], 2)} | {_y(r['K2P_ortanca'], 2)} | {_y(r['K2P_q05'])} | {_y(r.fark, 2)} | {_y(r.alt, 2)} | {_y(r.ust, 2)} | "
                             f"{_y(r.ortanca_fark, 2)} | {notu if dn == 'tumu' else ''} |")
    return T


def hs_rapor(Z: pd.DataFrame, F: pd.DataFrame, dog: Dict, etiket: Dict, test: Dict, SC: Optional[pd.DataFrame] = None) -> None:
    L = ["# HYESIL EK1 + EK2 — KADEMELİ ALIM STRATEJİSİ: ÖLÇÜM RAPORU\n",
         "Ön kayıtlar: HYESIL_ON_KAYIT_2026-12-16.md, HYESIL_EK1_STRATEJI_ON_KAYIT_2026-12-16.md, HYESIL_EK2_HEDEF_2026-12-16.md "
         "(değiştirilmedi). Kod: hyesil_strateji.py (hyesil.py içe aktarıldı, değiştirilmedi). Yalnız sayılar.\n",
         "Getiriler yüzde. 'toplam' = toplam sermaye tabanı (alınmayan %75 nakitte 0); 'yatırılan' = yatırılan para tabanı. "
         "Maliyetsiz; maliyetli (%0,2) ayrı satır. Yalnız bugün yaşayan hisseler.\n"]
    L.append("## (1) Olay sayısı doğrulaması\n")
    L.append("| pazar | önceki liste | bu koşu | ortak | yalnız önceki | yalnız bu koşu |\n|---|---|---|---|---|---|")
    for p, d in dog.items():
        L.append(f"| {p} | {d['eski']} | {d['yeni']} | {d['ortak']} | {d['yalniz_eski']} | {d['yalniz_yeni']} |")
    L.append("")
    L.append("## (2) Test sonuçları\n")
    s = test["sonuc"]
    for k, v in s.items():
        if isinstance(v, dict) and "gecti" in v:
            L.append(f"- elle kurulmuş yol '{k}': {'GEÇTİ' if v['gecti'] else 'KALDI ' + str(v['hata'])}")
    L.append(f"- kesme testi (ABD gerçek veri): {s['kesme']['olay']} olay, veri en geç çıkış gününden sonra kesildi; fark {s['kesme']['fark']}")
    for k, v in s["rastgele"].items():
        L.append(f"- rastgele yürüyüş {k} (toplam sermaye, yüzde puan): SİNYAL − K2P {_y(v['fark'], 2)} [{_y(v['alt'], 2)}; {_y(v['ust'], 2)}] "
                 f"(n {v['n']}; SİNYAL {_y(v['SIN_ortalama'], 2)}, K2P {_y(v['K2P_ortalama'], 2)}; ortanca farkı {_y(v['ortanca_fark'], 2)})")
    L.append(f"- TEST: {'GEÇTİ' if test['gecti'] else 'KALDI'}\n")

    def ana(pazar, dn, t):
        z = Z[(Z.pazar == pazar) & (Z.donem == dn) & (Z.hedef == t)]
        g = lambda kol, gr: z[(z.kol == kol) & (z.grup == gr)].iloc[0]
        kolon = [(kol, gr) for kol in ("A", "B") for gr in ("SİNYAL", "K2P", "K1")]
        T = ["| ölçü | " + " | ".join(f"{kol} {gr}" for kol, gr in kolon) + " |", "|---" * (len(kolon) + 1) + "|"]
        sat = [("olay / satır sayısı", "n", "n"), ("hedefe varan %", "hedef_pay", "y"),
               ("4 haftada varan %", "varis_4h", "y"), ("13 haftada varan %", "varis_13h", "y"),
               ("26 haftada varan %", "varis_26h", "y"), ("52 haftada varan %", "varis_52h", "y"),
               ("52 hafta payının paydası", "varis_52h_n", "n"),
               ("varış süresi ortanca (hafta)", "varis_hafta_ortanca", "s"), ("G1 açılışı <= M (%100 G1) %", "tam_G1_pay", "y"),
               ("G2 dolan %", "G2_pay", "y"), ("stoplanan %", "stop_pay", "y"), ("varmayan %", "varmadi_pay", "y"),
               ("varmayanların ortanca son getirisi (yatırılan)", "varmadi_getiri_yat_ortanca", "y"),
               ("varmayanların ortanca son getirisi (toplam)", "varmadi_getiri_top_ortanca", "y"),
               ("kesik sayısı", "kesik_say", "n"),
               ("TOPLAM ortalama", "top_ortalama", "y2"), ("TOPLAM ortanca", "top_ortanca", "y2"),
               ("TOPLAM en kötü %5", "top_q05", "y"), ("TOPLAM en kötü %1", "top_q01", "y"), ("TOPLAM <= -%20 payı %", "top_le_m20", "y"),
               ("TOPLAM ortalama, maliyetli", "top_ortalama_maliyetli", "y2"), ("TOPLAM ortalama, kesik hariç", "top_ortalama_kesik_haric", "y2"),
               ("YATIRILAN ortalama", "yat_ortalama", "y2"), ("YATIRILAN ortanca", "yat_ortanca", "y2"),
               ("YATIRILAN en kötü %5", "yat_q05", "y"), ("YATIRILAN en kötü %1", "yat_q01", "y"),
               ("YATIRILAN <= -%20 payı %", "yat_le_m20", "y"), ("YATIRILAN ortalama, maliyetli", "yat_ortalama_maliyetli", "y2"),
               ("yolda -%30 gören %", "dd_le_m30", "y"), ("en derin kâğıt zararı ortanca", "dd_ortanca", "y")]
        for ad, k, f in sat:
            v = [g(kol, gr)[k] for kol, gr in kolon]
            fmt = {"n": lambda x: f"{int(x)}", "y": lambda x: _y(x), "y2": lambda x: _y(x, 2), "s": lambda x: _s(x)}[f]
            T.append(f"| {ad} | " + " | ".join(fmt(x) if np.isfinite(x) else "" for x in v) + " |")
        return T

    def karsi(pazar, dn, t):
        z = Z[(Z.pazar == pazar) & (Z.donem == dn) & (Z.hedef == t)]
        T = ["| grup | kol | strateji ort (toplam) | strateji ort (yatırılan) | TEK ort | TEK ortanca | TEK en kötü %5 | TEK <= -%20 % | TEK hedefe varan % | TEK ort maliyetli | "
             "BEKLE13 ort | BEKLE13 ortanca | BEKLE13 en kötü %5 | BEKLE13 <= -%20 % | BEKLE26 ort | BEKLE26 ortanca | BEKLE26 en kötü %5 | BEKLE26 <= -%20 % | BEKLE13 / 26 kesik |",
             "|---" * 19 + "|"]
        for gr in ("SİNYAL", "K2P", "K1"):
            for kol in ("A", "B"):
                r = z[(z.kol == kol) & (z.grup == gr)].iloc[0]
                T.append(f"| {gr} | {kol} | {_y(r.top_ortalama, 2)} | {_y(r.yat_ortalama, 2)} | {_y(r.TEK_ortalama, 2)} | {_y(r.TEK_ortanca, 2)} | {_y(r.TEK_q05)} | {_y(r.TEK_le_m20)} | "
                         f"{_y(r.TEK_hedef_pay)} | {_y(r.TEK_ortalama_maliyetli, 2)} | {_y(r.BEKLE13_ortalama, 2)} | {_y(r.BEKLE13_ortanca, 2)} | {_y(r.BEKLE13_q05)} | "
                         f"{_y(r.BEKLE13_le_m20)} | {_y(r.BEKLE26_ortalama, 2)} | {_y(r.BEKLE26_ortanca, 2)} | {_y(r.BEKLE26_q05)} | {_y(r.BEKLE26_le_m20)} | "
                         f"{int(r.BEKLE13_kesik_say)} / {int(r.BEKLE26_kesik_say)} |")
        return T

    def fark(pazar, t, olcu):
        f = F[(F.pazar == pazar) & (F.hedef == t) & (F.olcu == olcu)]
        T = ["| kol | dönem | n | SİNYAL ort | K2P ort | fark | %95 alt | %95 üst | SİNYAL ortanca | K2P ortanca | ortanca farkı |", "|---" * 11 + "|"]
        for kol in ("A", "B"):
            for dn in ("2014-19", "2020-26", "tumu"):
                r = f[(f.kol == kol) & (f.donem == dn)].iloc[0]
                T.append(f"| {kol} | {dn} | {int(r.n)} | {_y(r.SIN_ortalama, 2)} | {_y(r.K2P_ortalama, 2)} | {_y(r.fark, 2)} | {_y(r.alt, 2)} | {_y(r.ust, 2)} | "
                         f"{_y(r.SIN_ortanca, 2)} | {_y(r.K2P_ortanca, 2)} | {_y(r.ortanca_fark, 2)} |")
        return T

    L.append("## (3) ABD ana tablo (tümü), KOL A ve KOL B; SİNYAL / K2P (200 tekrar, havuzlanmış) / K1\n")
    for t in ("H", "C"):
        L.append(f"### {HS_HAD[t]}\n"); L += ana("ABD", "tumu", t); L.append("")
    for dn in ("2014-19", "2020-26"):
        L.append(f"### ABD {dn}, {HS_HAD['H']}\n"); L += ana("ABD", dn, "H"); L.append("")
    L.append("## (4) TEK ve BEKLE kolları (aynı satırlar; ABD tümü; yüzde)\n")
    for t in ("H", "C"):
        L.append(f"### {HS_HAD[t]}\n"); L += karsi("ABD", "tumu", t); L.append("")
    L.append("## (5) Birincil fark: SİNYAL − K2P, toplam sermaye ortalama getirisi (yüzde puan); ay kümeli bootstrap %95 (2.000)\n")
    L.append("K2P olay başına 200 çekilişin ortalaması; ortanca farkı = SİNYAL ortancası − K2P havuzlanmış çekilişlerin ortancası.\n")
    for t in ("H", "C"):
        L.append(f"### ABD, {HS_HAD[t]}, toplam sermaye\n"); L += fark("ABD", t, "getiri_toplam"); L.append("")
        L.append(f"### ABD, {HS_HAD[t]}, yatırılan para (bilgi)\n"); L += fark("ABD", t, "getiri_yatirilan"); L.append("")
        L.append(f"### ABD, {HS_HAD[t]}, toplam sermaye, maliyetli (bilgi)\n"); L += fark("ABD", t, "getiri_toplam_maliyetli"); L.append("")
    L.append("## (6) Karar kuralının mekanik etiketi (ABD; etiket BİRİNCİL hedefle)\n")
    for t in ("H", "C"):
        for kol in ("A", "B"):
            et, det = etiket["ABD"][f"{t}_{kol}"]
            ek = " (BİRİNCİL — KARAR)" if t == "H" else " (İKİNCİL — bilgi)"
            L.append(f"- {HS_HAD[t]}, KOL {kol}{ek}: **{et}** — " + "; ".join(f"{k} = {'EVET' if v else 'HAYIR'}" for k, v in det.items()))
    L.append("")
    L.append("## EMİR GELMEZSE (EK2; ABD tümü)\n")
    L.append("| hedef | grup | KOL A varmayan % | KOL A varmayan son getiri ortanca (yatırılan) | KOL A varmayan son getiri en kötü %5 (yatırılan) | "
             "KOL A varmayan son getiri ortanca (toplam) | KOL A varmayanlarda en derin kâğıt zararı ortanca | KOL A kesik | KOL B stoplanan % | "
             "KOL B stop zararı ortanca (yatırılan) | KOL B stop zararı ortalama (yatırılan) | KOL B stop zararı ortanca (toplam) | KOL B stop zararı ortalama (toplam) |")
    L.append("|---" * 13 + "|")
    for t in ("H", "C"):
        for gr in ("SİNYAL", "K2P", "K1"):
            z = Z[(Z.pazar == "ABD") & (Z.donem == "tumu") & (Z.hedef == t) & (Z.grup == gr)]
            a = z[z.kol == "A"].iloc[0]; b = z[z.kol == "B"].iloc[0]
            L.append(f"| {t} | {gr} | {_y(a.varmadi_pay)} | {_y(a.varmadi_getiri_yat_ortanca)} | {_y(a.varmadi_getiri_yat_q05)} | {_y(a.varmadi_getiri_top_ortanca)} | "
                     f"{_y(a.varmadi_dd_ortanca)} | {int(a.kesik_say)} | {_y(b.stop_pay)} | {_y(b.stop_getiri_yat_ortanca)} | {_y(b.stop_getiri_yat_ortalama)} | "
                     f"{_y(b.stop_getiri_top_ortanca)} | {_y(b.stop_getiri_top_ortalama)} |")
    L.append("")
    L.append("## (7) BIST bilgi tablosu (tümü)\n")
    for t in ("H", "C"):
        L.append(f"### BIST, {HS_HAD[t]}\n"); L += ana("BIST", "tumu", t); L.append("")
        L.append(f"### BIST TEK / BEKLE, {HS_HAD[t]}\n"); L += karsi("BIST", "tumu", t); L.append("")
        L.append(f"### BIST fark, {HS_HAD[t]}, toplam sermaye\n"); L += fark("BIST", t, "getiri_toplam"); L.append("")
    for t in ("H", "C"):
        for kol in ("A", "B"):
            et, det = etiket["BIST"][f"{t}_{kol}"]
            L.append(f"- BIST (bilgi) {HS_HAD[t]}, KOL {kol}: {et}")
    L.append("")
    if SC is not None and len(SC):
        L.append("## GİRİŞ SEÇENEKLERİ (BİLGİ; EK3)\n")
        L.append("ÇOKLU SINAMA UYARISI: 6 giriş x 2 hedef x 2 stop = 24 hücre (pazar başına). Hiçbir hücre seçilip sonuç diye sunulmaz; "
                 "karar kolu EK1 + EK2'deki KADEMELİ kural, BİRİNCİL hedeftir. 'aday kol' notu mekaniktir (tümü aralığı 0'ın üstünde ve iki alt dönem "
                 "aynı yönde artı) ve yeni veride ileri test olmadan kural değildir. Sıra sabittir (S0, S20, S40, S40F, S50F, KADEMELİ); en iyi hücre öne çıkarılmadı.\n")
        L.append("Getiri = toplam sermaye (dolmayan limit işlemi 0, nakit). S0 = tamamı G1 açılışı (EK1 TEK). S20 / S40 = tamamı C0 − 0,20 / 0,40 x (C0 − O0) "
                 "limitinde; S40F = tamamı H0 − 0,40 x (H0 − L0) limitinde (fitil dahil); S50F = tamamı M'de; S20 / S40 / S40F / S50F 8 haftada dolmazsa işlem yok. Yüzde; fark yüzde puan; ay kümeli bootstrap %95 (2.000).\n")
        for pazar in ("ABD", "BIST"):
            L.append(f"### {pazar}{' (bilgi)' if pazar == 'BIST' else ''}\n"); L += hs_secenek_tablo(SC, pazar); L.append("")
    ek = os.path.join(HS_DIZIN, "HYESIL_STRATEJI_RAPOR_EK.md")
    if os.path.exists(ek):
        L.append(open(ek, encoding="utf-8").read())
    with open(os.path.join(HS_DIZIN, "HYESIL_STRATEJI_RAPOR.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI

def _hs_cakisma_kapisi() -> None:
    sonra = {k: id(v) for k, v in globals().items()}
    ez = [k for k in _HS_ONCE if k in sonra and _HS_ONCE[k] != sonra[k] and not k.startswith("__") and k != "_HS_ONCE"]
    if ez:
        raise RuntimeError(f"ÇAKIŞMA KAPISI: hyesil_strateji.py bellekteki adları ezdi: {ez[:10]}")


_hs_cakisma_kapisi()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["test", "kos"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            sys.exit(0 if hs_test() else 1)
        hs_kos()
    except Exception:
        hslog.exception("HATA")
        sys.exit(2)
