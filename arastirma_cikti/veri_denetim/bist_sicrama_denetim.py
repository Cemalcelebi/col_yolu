# -*- coding: utf-8 -*-
"""BIST SICRAMA DENETİMİ v1.0 (2026-11-28) — V_BIST.pkl'de 'toplu sıçrama silme' imzası: tarama, Yahoo doğrulaması, köken, etki sayımı.

Veri denetimi; getiri ölçümü / iz araması YOK. Hiçbir veri dosyası yazılmaz (yalnız bu klasöre bist_sicrama_denetim.json).
Girdi:
  BSD_VERI  (varsayılan /tmp/veri): V_BIST.pkl, V_ABD.pkl, V_AVR.pkl (islenmis-veri dalı 'veri' paketi; FON_IZI.py vpac ile açılır)
  BSD_YAHOO (varsayılan oturum scratchpad/bist_denetim/yahoo): Yahoo v8 chart yanıtları (*.json; meta.symbol ile birleştirilir).
            Bu betik Yahoo'ya İSTEK ATMAZ; yalnız önbelleği okur (indirilen ham yanıtlar repoya konmaz).
  K3 olayları: /root/.kasa/ham/goz_tespit/k3/k3_olay.pkl (pazar, sembol, s, t: geçerli bar konumları; SIKISMA_YENIDEN.sy_veri_hazirla)
  Göz sayfaları: arastirma_cikti/goz_tespit/isaret_sonrasi_kontrol.json (BIST satırları)
Çalıştırma (repo kökünde):  python arastirma_cikti/veri_denetim/bist_sicrama_denetim.py
İmzalar:
  İMZA-1: t−1 barı düz (High == Low), t kapanış değişimi tam 0 (|C_t/C_t−1 − 1| < 1e-9), t barı düz değil ve hacmi > 0.
  İMZA-2: aynı, ama t−1 barı düz DEĞİL. (Doğal 'kapanış değişmedi' günleri çok; yalnız yerel tabanın >= 3 katı olan toplu günler listelenir.)
Not: fi_duzelt tipi kapanış oranı düzeltmesi (t'den önceki barlar x C_t / C_t−1) her zaman t'de TAM 0 kapanış değişimi bırakır;
bu yüzden imza 'silinmiş sıçrama'nın zorunlu izidir, ama doğal sıfır değişimden ayrılması için taban / Yahoo gerekir.
"""
from __future__ import annotations

import glob
import json
import logging
import os
import pickle
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

BSD_SURUM = "bist_sicrama_denetim v1.0 (2026-11-28)"
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
VERI = os.environ.get("BSD_VERI", "/tmp/veri")
YAHOO = os.environ.get("BSD_YAHOO", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/bist_denetim/yahoo")
K3_OLAY = os.environ.get("BSD_K3", "/root/.kasa/ham/goz_tespit/k3/k3_olay.pkl")
ISARET = os.path.join(KOK, "arastirma_cikti", "goz_tespit", "isaret_sonrasi_kontrol.json")
CIKTI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bist_sicrama_denetim.json")
TOHUM = 20261128
ESIK_TOPLU = 20                 # en az bu kadar hissede görülen gün
ESIK_FAZLA = 3.0                # İMZA-2: yerel tabanın kaç katı
SIFIR = 1e-9
SABIT_2023 = ["ETYAT", "THYAO", "GARAN", "ASELS", "BIMAS", "EREGL", "KCHOL"]
PENCERE_60 = ("2022-11-10", "2023-02-07")   # 60 iş günlük pencerede 15.02.2023'ü kapsayan giriş aralığı (yaklaşık)
PENCERE_15 = ("2023-01-17", "2023-02-07")   # 15 mumluk pencere (yaklaşık)

log = logging.getLogger("bsd")
if not log.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bsd: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
log.setLevel(logging.INFO)
log.propagate = False


class BSDHata(RuntimeError):
    pass


# ---------------------------------------------------------------- veri
def bsd_yukle(pazar: str) -> Dict[str, pd.DataFrame]:
    yol = os.path.join(VERI, f"V_{pazar}.pkl")
    if not os.path.exists(yol):
        raise BSDHata(f"veri yok: {yol} (git worktree add /tmp/iv origin/islenmis-veri; python FON_IZI.py vpac /tmp/iv/veri /tmp/veri)")
    V = pd.read_pickle(yol)
    if isinstance(V, dict) and "veri" in V and isinstance(V["veri"], dict):
        V = V["veri"]
    out = {}
    for s, d in V.items():
        try:
            d = d[["Open", "High", "Low", "Close", "Volume"]].astype(float)
            d = d[~d.index.duplicated(keep="last")].sort_index()
            if len(d) >= 3:
                out[str(s)] = d
        except Exception as ex:
            log.warning("%s %s atlandı: %s", pazar, s, ex)
    log.info("%s: %d hisse (%s)", pazar, len(out), yol)
    return out


def bsd_imza(V: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Satır tablosu (her hisse-gün: t ve önceki bar) + gün özeti."""
    parca = []
    for s, d in V.items():
        O, H, L, C, Vo = (d[c].values for c in ("Open", "High", "Low", "Close", "Volume"))
        ix = d.index[1:]
        with np.errstate(divide="ignore", invalid="ignore"):
            deg = C[1:] / C[:-1] - 1
            iki = np.r_[np.nan, C[2:] / C[:-2] - 1]
            bos = O[1:] / C[:-1] - 1
        pf = H[:-1] == L[:-1]
        tok = (H[1:] > L[1:]) & (Vo[1:] > 0)
        bayat = np.r_[False, np.abs(C[1:-1] / C[:-2] - 1) < SIFIR]      # t−1 kapanışı t−2 ile aynı
        parca.append(pd.DataFrame({"sembol": s, "tarih": ix, "deg": deg, "iki": iki, "bosluk": bos, "duz1": pf, "tok": tok,
                                   "v1": Vo[:-1], "bayat1": bayat, "sifir": np.abs(deg) < SIFIR}))
    R = pd.concat(parca, ignore_index=True)
    R["imza1"] = R.sifir & R.duz1 & R.tok
    R["imza2"] = R.sifir & ~R.duz1 & R.tok
    g = R.groupby("tarih")
    G = pd.DataFrame({"N": g.size(), "N_duz1": g.duz1.sum(), "imza1": g.imza1.sum(), "imza2": g.imza2.sum(),
                      "N_tok_duzdegil": g.apply(lambda x: int((x.tok & ~x.duz1).sum()), include_groups=False)})
    G["pay2"] = G.imza2 / G.N_tok_duzdegil.clip(lower=1)
    G["taban2"] = G.pay2.rolling(41, center=True, min_periods=10).median()          # ±20 işlem günü yerel taban
    G["fazla2"] = G.pay2 / G.taban2.where(G.taban2 > 0)
    return R, G


def bsd_A(R: pd.DataFrame, G: pd.DataFrame) -> Dict[str, Any]:
    """A tabloları: İMZA-1 toplu günler + iç kanıt; İMZA-2 fazlalık günleri; Mart 2020 çevresi; dağınık 'boşluklu sıfır' sayımı."""
    A1 = []
    for t in G.index[G.imza1 >= ESIK_TOPLU]:
        x = R[R.tarih == t]
        etk = x[x.imza1]
        dig = x[x.duz1 & x.tok & ~x.sifir]                              # t−1 düz, değişim var (etkilenmemiş eşler)
        pay = len(etk) / max(int(x.duz1.sum()), 1)
        taban = float(G.loc[t, "taban2"]) if np.isfinite(G.loc[t, "taban2"]) else np.nan
        A1.append({"tarih": str(t.date()), "hisse": int(len(etk)), "veri_olan": int(G.loc[t, "N"]), "t1_duz_olan": int(x.duz1.sum()),
                   "t1_duz_payi": round(float(x.duz1.mean()), 3), "t1_hacim0_payi_etk": round(float((etk.v1 == 0).mean()), 3),
                   "etk_payi_t1duz": round(pay, 3), "yerel_sifir_taban": None if not np.isfinite(taban) else round(taban, 3),
                   "fazlalik_kat": None if not (np.isfinite(taban) and taban > 0) else round(pay / taban, 2),
                   "etk_t1_bayat_payi": round(float(etk.bayat1.mean()), 3),
                   "etk_iki_gun_med": round(float(etk.iki.median()), 4), "esler_iki_gun_med": None if dig.empty else round(float(dig.iki.median()), 4),
                   "esler_n": int(len(dig)), "esler_deg_min": None if dig.empty else round(float(dig.deg.min()), 4),
                   "esler_deg_max": None if dig.empty else round(float(dig.deg.max()), 4),
                   "etk_bosluk_mutlak_med": round(float(etk.bosluk.abs().median()), 4),
                   "esler_bosluk_mutlak_med": None if dig.empty else round(float(dig.bosluk.abs().median()), 4)})
    A1 = sorted(A1, key=lambda r: -r["hisse"])
    G2 = G[(G.imza2 >= ESIK_TOPLU) & (G.fazla2 >= ESIK_FAZLA)]
    A2 = []
    for t, r in G2.iterrows():
        e = R[(R.tarih == t) & R.imza2]
        bm = float(e.bosluk.median()); b5 = float((e.bosluk.abs() > 0.05).mean())
        A2.append({"tarih": str(t.date()), "hisse": int(r.imza2), "veri_olan": int(r.N), "pay": round(float(r.pay2), 3),
                   "yerel_taban": round(float(r.taban2), 3), "fazlalik_kat": round(float(r.fazla2), 2),
                   "bosluk_med": round(bm, 4), "bosluk_5_payi": round(b5, 3),
                   "ic_hukum": ("İÇ: silme olası (açılış boşluğu büyük, kapanış önceki kapanışa TAM eşit)" if abs(bm) > 0.03 or b5 >= 0.4
                                else "İÇ: doğal sıfır değişim olası (açılış önceki kapanışa yakın)")})
    G2b = G.sort_values("imza2", ascending=False).head(10)
    A2_ust = [{"tarih": str(t.date()), "hisse": int(r.imza2), "veri_olan": int(r.N), "pay": round(float(r.pay2), 3),
               "yerel_taban": None if not np.isfinite(r.taban2) else round(float(r.taban2), 3)} for t, r in G2b.iterrows()]
    M = G.loc["2020-03-02":"2020-03-20", ["N", "N_duz1", "imza1", "imza2", "pay2", "taban2"]]
    mart = [{"tarih": str(t.date()), **{k: (round(float(v), 3) if isinstance(v, float) else int(v)) for k, v in r.items()}} for t, r in M.iterrows()]
    # dağınık silme adayı: sıfır kapanış değişimi + açılış boşluğu > %5 (doğal sıfır günde açılış önceki kapanışa yakındır)
    R2 = R[R.sifir & R.tok & (R.bosluk.abs() > 0.05)]
    yil = R2.groupby(R2.tarih.dt.year).size()
    yil_hep = R[R.tok].groupby(R[R.tok].tarih.dt.year).size()
    dag = [{"yil": int(y), "sifir_ve_bosluk5": int(yil.get(y, 0)), "gecerli_bar": int(yil_hep[y]),
            "imza1_icinde": int(R2[(R2.tarih.dt.year == y) & R2.duz1].shape[0])} for y in yil_hep.index]
    # eşik üstü günlük kapanış değişimi sayısı (ardışık barlar): fi_duzelt'in hangi kuralla çalıştığının Yahoo'suz kanıtı
    D = R[np.isfinite(R.deg)]
    dil = [("2015-01-01", "2020-03-12", 0.21, 9.0), ("2015-01-01", "2020-03-12", -9.0, -0.21), ("2015-01-01", "2020-03-12", 0.105, 0.21),
           ("2020-03-13", "2021-02-28", 0.21, 9.0), ("2020-03-13", "2021-02-28", 0.105, 0.21), ("2020-03-13", "2021-02-28", -0.21, -0.105),
           ("2021-03-01", "2026-12-31", 0.105, 0.30), ("2021-03-01", "2026-12-31", 0.30, 9.0), ("2021-03-01", "2026-12-31", -9.0, -0.105)]
    esik = [{"bas": a, "bit": z, "alt": lo, "ust": hi,
             "gun": int(((D.tarih >= a) & (D.tarih <= z) & (D.deg > lo) & (D.deg <= hi)).sum())} for a, z, lo, hi in dil]
    return {"A1_imza1_toplu": A1, "A2_imza2_fazlalik": A2, "A2_imza2_en_cok_10": A2_ust, "A3_mart2020": mart, "A4_sifir_bosluk_yil": dag,
            "A5_esik_ustu_hareket": esik}


# ---------------------------------------------------------------- Yahoo önbelleği
def bsd_yahoo_oku(klasor: str) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for f in sorted(glob.glob(os.path.join(klasor, "*.json"))):
        try:
            with open(f, encoding="utf-8") as fh:
                j = json.load(fh)
            r = j["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            ix = pd.to_datetime(r["timestamp"], unit="s").normalize()
            d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close", "volume")}, index=ix).astype(float)
            s = r["meta"]["symbol"].replace(".IS", "")
            ev = r.get("events", {}) or {}
            spl = [pd.to_datetime(int(v["date"]), unit="s").normalize() for v in (ev.get("splits") or {}).values()]
            dvd = [pd.to_datetime(int(v["date"]), unit="s").normalize() for v in (ev.get("dividends") or {}).values()]
            if s in out:
                e = out[s]
                d = pd.concat([e["d"], d]); d = d[~d.index.duplicated(keep="last")].sort_index()
                spl = sorted(set(e["split"]) | set(spl)); dvd = sorted(set(e["temettu"]) | set(dvd))
            out[s] = {"d": d.dropna(subset=["close"]), "split": spl, "temettu": dvd}
        except Exception as ex:
            log.warning("Yahoo önbellek dosyası okunamadı %s: %s", f, ex)
    log.info("Yahoo önbelleği: %d sembol (%s)", len(out), klasor)
    return out


def bsd_siniflandir(s: str, t: pd.Timestamp, d: pd.DataFrame, Y: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Tek hisse-gün: V_BIST / Yahoo kapanış oranının t'deki değişimi. Sınıf 1-4 (4: Yahoo yok ya da pencere eksik)."""
    i = d.index.get_loc(t)
    r: Dict[str, Any] = {"sembol": s, "tarih": str(t.date()), "v_deg": round(float(d.Close.iloc[i] / d.Close.iloc[i - 1] - 1), 6),
                         "v_bosluk": round(float(d.Open.iloc[i] / d.Close.iloc[i - 1] - 1), 4),
                         "v_iki_gun": None if i < 2 else round(float(d.Close.iloc[i] / d.Close.iloc[i - 2] - 1), 4)}
    y = Y.get(s)
    if y is None:
        return {**r, "sinif": 4, "neden": "Yahoo önbelleğinde yok"}
    yd = y["d"]
    once = d.index[max(0, i - 5):i]; sonra = d.index[i:i + 4]
    ro = (d.Close.reindex(once) / yd.close.reindex(once)).dropna(); rs = (d.Close.reindex(sonra) / yd.close.reindex(sonra)).dropna()
    if len(ro) < 2 or len(rs) < 2 or t not in yd.index:
        return {**r, "sinif": 4, "neden": "Yahoo penceresi eksik"}
    oo, ss = float(ro.median()), float(rs.median())
    yi = yd.index.get_loc(t)
    ydeg = float(yd.close.iloc[yi] / yd.close.iloc[yi - 1] - 1)
    yduz = bool(yd.high.iloc[yi - 1] == yd.low.iloc[yi - 1])
    yak = lambda L: [str(x.date()) for x in L if abs((x - t).days) <= 4]
    spl, dvd = yak(y["split"]), yak(y["temettu"])
    oran_deg = ss / oo - 1
    r.update({"oran_once": round(oo, 4), "oran_sonra": round(ss, 4), "oran_degisim": round(oran_deg, 4), "carpan": round(oo / ss, 4),
              "yahoo_deg": round(ydeg, 4), "yahoo_t1_duz": yduz, "yahoo_split": spl, "yahoo_temettu": dvd,
              "oran_sapma_once": round(float(ro.max() / ro.min() - 1), 5), "oran_sapma_sonra": round(float(rs.max() / rs.min() - 1), 5)})
    if abs(oran_deg) > 0.005:
        if spl:
            return {**r, "sinif": 2, "neden": "oran t'de değişiyor; Yahoo'da bölünme kaydı ±4 gün"}
        return {**r, "sinif": 1, "neden": "oran t'de değişiyor; Yahoo'da bölünme yok (gerçek hareket silinmiş)"}
    if abs(ydeg) < 0.0005:
        return {**r, "sinif": 3, "neden": "oran sabit; Yahoo'da da t değişimi 0 (bayat / düz bar, silme yok)"}
    return {**r, "sinif": 4, "neden": "oran sabit ama Yahoo t değişimi 0 değil (çelişkili)"}


def bsd_B(V: Dict[str, pd.DataFrame], R: pd.DataFrame, A1: List[Dict[str, Any]], Y: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    rng = np.random.default_rng(TOHUM)
    satir, gun = [], []
    for a in A1:
        t = pd.Timestamp(a["tarih"])
        x = R[R.tarih == t]
        etk = sorted(x[x.imza1].sembol.tolist()); dig = sorted(x[x.duz1 & x.tok & ~x.sifir].sembol.tolist())
        sec = list(rng.choice(etk, size=min(20, len(etk)), replace=False))
        if a["tarih"] == "2023-02-15":
            sec = sorted(set(sec) | {s for s in SABIT_2023 if s in etk})
        sec_d = list(rng.choice(dig, size=min(5, len(dig)), replace=False)) if dig else []
        if a["tarih"] == "2023-02-15":
            sec_d = sorted(set(sec_d) | {s for s in SABIT_2023 if s in dig})
        S = []
        for s, grp in [(s, "etkilenen") for s in sec] + [(s, "etkilenmeyen") for s in sec_d]:
            try:
                k = bsd_siniflandir(s, t, V[s], Y); k["grup"] = grp; S.append(k)
            except Exception as ex:
                log.warning("B %s %s: %s", s, t.date(), ex)
        satir += S
        e = [k for k in S if k["grup"] == "etkilenen"]
        yv = [k for k in e if k["sinif"] != 4]
        c1 = [k["carpan"] for k in e if k["sinif"] == 1]
        gun.append({"tarih": a["tarih"], "secilen_etk": len(e), "secilen_etkilenmeyen": len(S) - len(e), "yahoo_dogrulanan_etk": len(yv),
                    **{f"sinif{c}": sum(k["sinif"] == c for k in e) for c in (1, 2, 3, 4)},
                    "pay_yahoo_icinde": {str(c): round(sum(k["sinif"] == c for k in yv) / len(yv), 3) for c in (1, 2, 3)} if yv else None,
                    "carpan_med": None if not c1 else round(float(np.median(c1)), 4), "carpan_min": None if not c1 else round(min(c1), 4),
                    "carpan_max": None if not c1 else round(max(c1), 4),
                    "etkilenmeyen_yahoo": [{"sembol": k["sembol"], "sinif": k["sinif"], "oran_degisim": k.get("oran_degisim")}
                                           for k in S if k["grup"] == "etkilenmeyen" and k["sinif"] != 4]})
    return {"B_satir": satir, "B_gun": gun}


def _limit(t: pd.Timestamp) -> float:
    return 0.105 if t >= pd.Timestamp("2020-03-13") else 0.21          # FIAyar.limit_yeni / limit_eski (FON_IZI.py satır 99-101)


def bsd_ic_hukum(a: Dict[str, Any]) -> str:
    """Yahoo olmayan günler için gün düzeyi İÇ KANIT (kesin değil; Yahoo doğrulaması yerine geçmez).
    Kesik dağılım: etkilenmeyen eşlerin bütün değişimleri o günün düzeltme eşiğinin içinde ve sıfır payı tabanın >= 3 katı ise,
    eşiği aşan her hissenin sıçraması silinmiş demektir (fi_duzelt v1.6 öncesi kuralı)."""
    fz, eiki, siki = a.get("fazlalik_kat"), a.get("etk_iki_gun_med"), a.get("esler_iki_gun_med")
    lim = _limit(pd.Timestamp(a["tarih"]))
    kesik = (a.get("esler_n", 0) >= 20 and a.get("esler_deg_min") is not None
             and max(abs(a["esler_deg_min"]), abs(a["esler_deg_max"])) <= lim + 0.001)
    if fz is not None and fz >= 3 and kesik:
        return (f"İÇ: silme kuvvetle olası (sıfır payı yerel tabanın {fz} katı; etkilenmeyen eşlerin değişimi eşik ±{lim:.3f} içinde "
                f"kesik; eşler iki günde {siki}, etkilenenler {eiki})")
    if a.get("t1_duz_payi", 0) >= 0.95 and (fz is None or fz < 2):
        return "İÇ: tatil / bayat bar; sıfır payı tabana yakın, silme kanıtı yok (sınıf 3 olası)"
    return "İÇ: belirsiz"


# ---------------------------------------------------------------- C köken: fi_duzelt bugünkü hali vs v1.6 öncesi öykünmesi
def bsd_C(V: Dict[str, pd.DataFrame], Y: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    try:
        sys.path.insert(0, KOK)
        import FON_IZI as F  # yalnız okuma: fi_duzelt'i bellekte çağırır, dosya yazmaz
    except Exception as ex:
        return {"hata": f"FON_IZI içe aktarılamadı: {ex}"}
    A = F.FIAyar()

    def eski(d: pd.DataFrame) -> pd.DataFrame:
        """v1.6 öncesi öykünme: fi_duzelt'in 161. satırı + 166-182 (yukarı < %30 muafiyeti ve piyasa günü YOK)."""
        d = d[["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
        oran = d.Close / d.Close.shift()
        lim = np.where(d.index >= pd.Timestamp(A.limit_tarih), A.limit_yeni, A.limit_eski)
        kir = (oran - 1).abs() > lim
        gecis = (d.index >= pd.Timestamp(A.limit_tarih)) & (d.index < pd.Timestamp(A.limit_gecis_bit)) & ((oran - 1).abs() <= A.limit_eski)
        kir = kir & ~gecis                                   # KAP bedelsiz kaydı yok varsayımı
        carp = oran.where(kir, 1.0)[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
        for c in ("Open", "High", "Low", "Close"):
            d[c] = d[c] * carp
        return d

    for s in SABIT_2023:
        if s not in Y or s not in V:
            continue
        y = Y[s]["d"].rename(columns=str.capitalize)
        y = y[(y.High >= y.Low) & (y.Close > 0)]
        bugun, n_bugun = F.fi_duzelt(y, A, None, None)
        bugun_p, _ = F.fi_duzelt(y, A, None, {"yukari": {pd.Timestamp("2023-02-15")}, "asagi": set()})
        e = eski(y)
        t0, t1 = pd.Timestamp("2023-02-07"), pd.Timestamp("2023-02-15")
        rv = V[s].Close
        out[s] = {"yahoo_07_15": round(float(y.Close[t1] / y.Close[t0] - 1), 4),
                  "fi_duzelt_bugun_07_15": round(float(bugun.Close[t1] / bugun.Close[t0] - 1), 4), "fi_duzelt_bugun_sicrama_sayisi": n_bugun,
                  "fi_duzelt_bugun_piyasa_07_15": round(float(bugun_p.Close[t1] / bugun_p.Close[t0] - 1), 4),
                  "v16_oncesi_ovunme_07_15": round(float(e.Close[t1] / e.Close[t0] - 1), 4),
                  "V_BIST_07_15": round(float(rv[t1] / rv[t0] - 1), 4),
                  "V_BIST_ile_ovunme_carpan_farki": round(float((rv[t0] / y.Close[t0]) / (e.Close[t0] / y.Close[t0]) - 1), 6)}
    return out


# ---------------------------------------------------------------- D etki sayımı
def _konum(V: Dict[str, pd.DataFrame]) -> Dict[str, pd.DatetimeIndex]:
    """sy_veri_hazirla geçerli barları (H>L, V>0, C>0, O>0, kriz 31.08.2026 kesiği) -> tarih dizini."""
    out = {}
    for s, d in V.items():
        d = d[d.index <= pd.Timestamp("2026-08-31")]
        ok = (d.High > d.Low) & (d.Volume > 0) & (d.Close > 0) & (d.Open > 0)
        out[s] = d.index[ok.values]
    return out


def bsd_D(V: Dict[str, pd.DataFrame], R: pd.DataFrame, etk: Dict[str, set], gunler: Dict[str, List[str]]) -> Dict[str, Any]:
    """etk: etiket -> {(sembol, tarih)} etkilenen hisse-günler; gunler: etiket -> tarih listesi (yalnız tarih kapsama sayımı için)."""
    IX = _konum(V)
    out: Dict[str, Any] = {}
    # (i) göz sayfaları
    try:
        with open(ISARET, encoding="utf-8") as f:
            S = pd.DataFrame(json.load(f)["satirlar"])
        S = S[S.pazar == "BIST"]
        lst = []
        for r in S.itertuples():
            ix = IX.get(r.sembol)
            if ix is None:
                lst.append({"set": r.set, "sayfa": int(r.sayfa), "sembol": r.sembol, "durum": "veride yok"}); continue
            b = ix.searchsorted(pd.Timestamp(r.bolge_bas)); e = ix.searchsorted(pd.Timestamp(r.mum15_tarih))
            bas = ix[max(0, b - 120)]
            for k, E in etk.items():
                for (s, t) in E:
                    if s != r.sembol or not (bas < t <= pd.Timestamp(r.mum15_tarih)):
                        continue
                    kisim = ("uzak görünüm" if t < pd.Timestamp(r.bolge_bas) else
                             "bölge" if t <= pd.Timestamp(r.bolge_son) else "sonraki 15 mum")
                    lst.append({"set": r.set, "sayfa": int(r.sayfa), "sembol": r.sembol, "gun": str(t.date()), "etiket": k, "kisim": kisim,
                                "bolge_bas": r.bolge_bas, "mum15": r.mum15_tarih})
        tar = [{"etiket": k, "tarih_kapsayan_sayfa": int(sum(any((IX.get(r.sembol, pd.DatetimeIndex([])).size and
                 IX[r.sembol][max(0, IX[r.sembol].searchsorted(pd.Timestamp(r.bolge_bas)) - 120)] < pd.Timestamp(t) <= pd.Timestamp(r.mum15_tarih))
                 for t in v) for r in S.itertuples()))} for k, v in gunler.items() if v]
        out["D1_goz_sayfalari"] = {"bist_sayfa": int(len(S)), "etkilenen": lst, "yalniz_tarih_kapsama": tar}
    except Exception as ex:
        out["D1_goz_sayfalari"] = {"hata": str(ex)}
    # (ii) K3 olayları
    try:
        O = pd.read_pickle(K3_OLAY); O = O[O.pazar == "BIST"]
        res = {}
        for k, E in etk.items():
            pos = {}
            for (s, t) in E:
                ix = IX.get(s)
                if ix is not None and t in ix:
                    pos.setdefault(s, []).append(int(ix.get_loc(t)))
            a1 = a2 = 0; ornek = []
            for r in O.itertuples():
                p = pos.get(r.sembol, [])
                if any(r.s < q <= r.t + 15 for q in p):
                    a1 += 1; ornek.append(f"{r.sembol} {pd.Timestamp(r.tarih).date()}")
                if any(r.s - 120 < q <= r.t + 15 for q in p):
                    a2 += 1
            res[k] = {"olay": int(len(O)), "s_t15": a1, "s_t15_pay": round(a1 / max(len(O), 1), 4), "s120_t15": a2,
                      "s120_t15_pay": round(a2 / max(len(O), 1), 4), "ornek": ornek[:20]}
        out["D2_k3_olay"] = res
    except Exception as ex:
        out["D2_k3_olay"] = {"hata": str(ex)}
    return out


def bsd_D3_okuyanlar() -> Dict[str, Any]:
    mod = []
    for f in sorted(glob.glob(os.path.join(KOK, "*.py"))):
        try:
            txt = open(f, encoding="utf-8").read()
        except Exception:
            continue
        if "V_BIST" not in txt and "fi_k1_veri" not in txt:
            continue
        fn, cur = set(), None
        for ln in txt.splitlines():
            m = re.match(r"\s*def (\w+)", ln)
            if m:
                cur = m.group(1)
            if ("V_BIST" in ln or "fi_k1_veri(" in ln or "sy_veri_yukle(\"BIST\"" in ln) and cur:
                fn.add(cur)
        mod.append({"dosya": os.path.basename(f), "fonksiyon": sorted(fn)[:12], "fonksiyon_sayisi": len(fn)})
    # IZ_DEFTERI (yalnız okuma): BIST 2023 hücresi raporlayan satırlar
    kay = {}
    try:
        for ln in open(os.path.join(KOK, "IZ_DEFTERI.md"), encoding="utf-8"):
            if not re.search(r"BIST[ |\-]*2023|BIST\|d?2023", ln):
                continue
            m = re.match(r"\|\s*(Ç\d+)\s*\|", ln)
            if m:
                kay.setdefault(m.group(1), set()).update(re.findall(r"\bK\d{1,2}(?:-[A-Z])?\b", ln[:400]))
    except Exception as ex:
        log.warning("IZ_DEFTERI okunamadı: %s", ex)
    kay_l = [{"c": c, "k": sorted(v)} for c, v in sorted(kay.items(), key=lambda kv: int(kv[0][1:]))]
    # yerelde bulunan BIST olay dosyalarında 2023 pencere sayımı (kaba)
    dos = []
    for f in sorted(glob.glob(os.path.join(KOK, "arastirma_cikti", "**", "*.csv"), recursive=True)):
        try:
            if os.path.getsize(f) > 50e6:
                continue
            h = pd.read_csv(f, nrows=0).columns
            tc = next((c for c in ("giris_tarih", "giris", "tarih", "D", "gun", "olay_tarih", "sinyal_tarih") if c in h), None)
            if tc is None or not ({"pazar"} & set(h) or "BIST" in os.path.basename(f).upper()):
                continue
            X = pd.read_csv(f, usecols=[c for c in (tc, "pazar") if c in h])
            if "pazar" in X:
                X = X[X.pazar.astype(str).str.upper() == "BIST"]
            tt = pd.to_datetime(X[tc], errors="coerce").dropna()
            if tt.empty:
                continue
            n60 = int(tt.between(*PENCERE_60).sum()); n15 = int(tt.between(*PENCERE_15).sum()); n23 = int((tt.dt.year == 2023).sum())
            if n23:
                dos.append({"dosya": os.path.relpath(f, KOK), "tarih_sutunu": tc, "bist_satir": int(len(tt)), "y2023": n23,
                            "pencere60": n60, "pencere15": n15})
        except Exception:
            continue
    return {"D3_moduller": mod, "D3_defter_bist2023": kay_l, "D3_olay_dosyalari": dos}


def bsd_D4(pazarlar=("ABD", "AVR")) -> Dict[str, Any]:
    out = {}
    for p in pazarlar:
        try:
            V = bsd_yukle(p)
            R, G = bsd_imza(V)
            top = G.sort_values("imza1", ascending=False).head(5)
            out[p] = {"imza1_toplam": int(R.imza1.sum()), "gun_ge20": int((G.imza1 >= ESIK_TOPLU).sum()),
                      "en_cok_5": [{"tarih": str(t.date()), "hisse": int(r.imza1), "veri_olan": int(r.N), "t1_duz_olan": int(r.N_duz1)}
                                   for t, r in top.iterrows()]}
            del V, R, G
        except Exception as ex:
            out[p] = {"hata": str(ex)}
    return out


# ---------------------------------------------------------------- ana
def main() -> Dict[str, Any]:
    V = bsd_yukle("BIST")
    R, G = bsd_imza(V)
    A = bsd_A(R, G)
    log.info("A: İMZA-1 toplam %d, >=%d hisseli gün %d; İMZA-2 fazlalık günü %d", int(R.imza1.sum()), ESIK_TOPLU,
             len(A["A1_imza1_toplu"]), len(A["A2_imza2_fazlalik"]))
    for a in A["A1_imza1_toplu"]:
        a["ic_hukum"] = bsd_ic_hukum(a)
    Y = bsd_yahoo_oku(YAHOO)
    B = bsd_B(V, R, A["A1_imza1_toplu"], Y)
    C = bsd_C(V, Y)
    kesin = [g["tarih"] for g in B["B_gun"] if g["sinif1"] > 0 and g["yahoo_dogrulanan_etk"] and g["sinif1"] == g["yahoo_dogrulanan_etk"]]
    olasi = [a["tarih"] for a in A["A1_imza1_toplu"] if a["ic_hukum"].startswith("İÇ: silme kuvvetle") and a["tarih"] not in kesin]
    olasi2 = [a["tarih"] for a in A["A2_imza2_fazlalik"] if a["ic_hukum"].startswith("İÇ: silme olası")]
    gunler = {"kesin1": kesin, "olasi1": olasi, "olasi1_imza2": olasi2}
    etk = {"kesin1": set(R[R.imza1 & R.tarih.isin(pd.to_datetime(kesin))][["sembol", "tarih"]].itertuples(index=False, name=None)),
           "olasi1": set(R[R.imza1 & R.tarih.isin(pd.to_datetime(olasi))][["sembol", "tarih"]].itertuples(index=False, name=None)),
           "olasi1_imza2": set(R[R.imza2 & R.tarih.isin(pd.to_datetime(olasi2))][["sembol", "tarih"]].itertuples(index=False, name=None))}
    toplu = pd.to_datetime(kesin + olasi + olasi2)
    dag = R[R.sifir & R.tok & (R.bosluk.abs() > 0.05) & ~R.tarih.isin(toplu)]
    etk["dagnik_aday"] = set(dag[["sembol", "tarih"]].itertuples(index=False, name=None))
    D = bsd_D(V, R, etk, gunler)
    D["etkilenen_hisse_gun"] = {k: len(v) for k, v in etk.items()}
    D.update(bsd_D3_okuyanlar())
    # 15.02.2023 etkilenen / etkilenmeyen ayrımı (eşli fark değerlendirmesi için)
    x = R[R.tarih == pd.Timestamp("2023-02-15")]
    dig = x[x.duz1 & x.tok & ~x.sifir]
    D["D3_2023_02_15"] = {"etkilenen": int(x.imza1.sum()), "etkilenmeyen_t1duz": int(len(dig)),
                          "etkilenmeyen_deg_ceyrek": [round(float(q), 4) for q in dig.deg.quantile([0, .25, .5, .75, 1])],
                          "veri_olan": int(len(x))}
    del V, R, G
    D["D4_abd_avr"] = bsd_D4()
    out = {"surum": BSD_SURUM, "olusturma": str(pd.Timestamp.now()), "tohum": TOHUM,
           "yahoo_onbellek_sembol": sorted(Y), "kesin1_gunler": kesin, "olasi1_gunler": olasi, "olasi1_imza2_gunler": olasi2, "A": A, "B": B, "C": C, "D": D}
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    log.info("yazıldı: %s", CIKTI)
    return out


if __name__ == "__main__":
    try:
        main()
    except BSDHata as ex:
        log.error("%s", ex); sys.exit(2)
    except Exception:
        log.exception("beklenmeyen hata"); sys.exit(1)
