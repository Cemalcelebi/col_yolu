"""birlesik_sayim — YALNIZ SAYIM: K45 kutu çıkışı olayları (Ç124) ile sektör rüzgârı (Ç181c, D9_YENIDEN 'c') ve K47 T kaç olayda birlikte.

KASA KAPALI: bütün fiyat serileri yüklenir yüklenmez 2022-12-31'de kesilir ve kesik kopya ayrı klasöre yazılır; sonraki bütün hesaplar
yalnız o klasörden okur (KASA.kasa_kapisi + kendi assert'imiz). Olay SONRASI hiçbir getiri / hedef / sınıf hesaplanmaz: K45 / K44'ün
ölçüm fonksiyonları (fi_k45_olc, fi_k23_parmak: yon20 / yon60 üretir) ÇAĞRILMAZ; CETVEL2 paneli (R15 üretir) ÇAĞRILMAZ.

Tanım kaynakları (değiştirilmeden içe alınır / okunur):
  K45 olayları  : FON_IZI.fon_izi_k45'in girdisi ES = K44 eşleşmeleri (arastirma_cikti/fon_izi/k44_eslesme.csv; fon_izi_k44 çıktısı),
                  pencere 20, pazar ABD / AVR. Olay = (sembol, gun = bölge sonu, giris = sonraki ilk işlem günü).
  Rüzgâr        : D9_YENIDEN.d9_ruzgar_panel (COL_v1.sektor_ruzgar'ın vektörlü kopyası; D9_PARAM) + d9_sektor('ABD'); evren OC.oc_veri
                  (V_ABD + k34_yahoo evren_bas'tan, fon / ETF çıkarılmış). 'c' kolu = RÜZGÂR ∧ ¬D9 (D9_YENIDEN.d9_uzun_seri).
  K47 T         : MACD_UYUM.mu_pazar (U1) + MACD_UYUM_KASA.mk_zincir (PFc <= -0,10 ∧ MRc >= 0,30); Vd = CETVEL2.c2_veri (DS.ds_veri).
  Oynaklık eşi  : FON_IZI.fi_k45_rastgele_oynak'ın ondalık tanımı (20 gün günlük getiri std, shift 1, kesit sıra yüzdeliği, ±0,05, aynı yıl).

Komut: python arastirma_cikti/birlesik/birlesik_sayim.py [--veri /tmp/veri] [--veri2 /tmp/veri2]
Yasak dosyalar (IZ_DEFTERI, IZ_KARNE, CLAUDE.md, COL_OZET, ONERI_DEFTERI) ve mevcut modüller yazılmaz; yalnız içe alınır.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import time
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if KOK not in sys.path:
    sys.path.insert(0, KOK)

blog = logging.getLogger("col.birlesik_sayim")
if not blog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s birlesik: %(message)s", "%H:%M:%S"))
    blog.addHandler(_h)
    blog.setLevel(logging.INFO)
    blog.propagate = False

BS_ESIK: Dict[str, Any] = {
    "kesik": "2022-12-31",
    "giris_ilk": "2016-01-01",
    "pencere": 20,                    # K45 ana pencere (k45_ozet n: ABD 317, AVR 117; 2015-2026)
    "olcum_bar": 20,                  # FI_K45['bekle']: giriş + 19 bar kesik içinde olmalı (yalnız indeks sayılır)
    "donem": {"2016-2019": ["2016-01-01", "2019-12-31"], "2020-2022": ["2020-01-01", "2022-12-31"]},
    "T_once_bar": 20,                 # T olayı giriş gününden önceki 20 bar içinde (t <= gun)
    "oyn_gun": 20, "oyn_bant": 0.05,  # fi_k45_rastgele_oynak
}
BS_YOL = {"cikti": os.path.join(KOK, "arastirma_cikti", "birlesik"), "ham": "/root/.kasa/ham/birlesik",
          "eslesme": os.path.join(KOK, "arastirma_cikti", "fon_izi", "k44_eslesme.csv"),
          "k45_ozet": os.path.join(KOK, "arastirma_cikti", "fon_izi", "k45_ozet.csv")}


class BSHata(RuntimeError):
    """Durdurucu hata (kasa kesiği aşımı, eksik veri, iç tutarlılık)."""


def _sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ================================================================ 0) KASA: kes, yaz, kapı
def bs_kes(ham: Any, kesik: pd.Timestamp) -> Dict[str, pd.DataFrame]:
    """{sembol: DataFrame} -> her seri <= kesik. Boş kalan seri atılır."""
    if isinstance(ham, dict) and "veri" in ham and isinstance(ham["veri"], dict):
        ham = ham["veri"]
    out = {}
    for s, d in ham.items():
        ix = pd.DatetimeIndex(d.index)
        ix = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        x = d.copy(); x.index = ix
        x = x[x.index <= kesik]
        if len(x):
            out[str(s)] = x
    return out


def bs_assert_kesik(V: Dict[str, pd.DataFrame], kesik: pd.Timestamp, ad: str) -> pd.Timestamp:
    if not V:
        raise BSHata(f"{ad}: boş")
    t = max(d.index.max() for d in V.values())
    assert t <= kesik, f"KASA: {ad} en geç tarih {t} > {kesik}"
    return t


def bs_kesik_veri(veri: str, veri2: str, hedef: str, kesik: pd.Timestamp) -> Dict[str, Any]:
    """V_ABD / V_AVR / k34_yahoo yüklenir yüklenmez kesilir, hedef klasöre yazılır; KASA.kasa_kapisi ile denetlenir."""
    import KASA as KS
    os.makedirs(os.path.join(hedef, "veri"), exist_ok=True); os.makedirs(os.path.join(hedef, "veri2"), exist_ok=True)
    bilgi: Dict[str, Any] = {"kaynak_sha": {}, "en_gec": {}}
    isler = [(os.path.join(veri, "V_ABD.pkl"), os.path.join(hedef, "veri", "V_ABD.pkl")),
             (os.path.join(veri, "V_AVR.pkl"), os.path.join(hedef, "veri", "V_AVR.pkl")),
             (os.path.join(veri2, "k34_yahoo.pkl"), os.path.join(hedef, "veri2", "k34_yahoo.pkl"))]
    for kay, hed in isler:
        if not os.path.exists(kay):
            raise BSHata(f"veri yok: {kay}")
        bilgi["kaynak_sha"][os.path.basename(kay)] = _sha(kay)
        if not os.path.exists(hed):
            V = bs_kes(pd.read_pickle(kay), kesik)          # yüklenir yüklenmez kes
            bs_assert_kesik(V, kesik, os.path.basename(kay))
            pd.to_pickle(V, hed + ".tmp"); os.replace(hed + ".tmp", hed)
            del V
        V = pd.read_pickle(hed)
        bilgi["en_gec"][os.path.basename(hed)] = str(bs_assert_kesik(V, kesik, hed).date())
        del V
    try:
        K = KS.kasa_kapisi([h for _, h in isler], str(kesik.date()))
    except KS.KasaHata as ex:
        raise BSHata(f"KASA kapısı KAPALI: {ex}") from ex
    bilgi["kapi"] = K
    return bilgi


# ================================================================ 1) K45 OLAYLARI
def bs_k45_olay(V: Dict[str, Dict[str, pd.DataFrame]], E: Dict[str, Any] = BS_ESIK) -> Dict[str, Any]:
    """K44 eşleşmeleri (pencere 20, ABD / AVR) -> giriş >= 2016-01-01 ve giriş + 19 bar kesik içinde. Sonuç sütunu yok."""
    ES = pd.read_csv(BS_YOL["eslesme"], parse_dates=["gun", "giris"])
    ES = ES[(ES.pencere == E["pencere"]) & (ES.pazar.isin(["ABD", "AVR"]))].copy()
    tum = ES.groupby("pazar").size().to_dict()
    kes = pd.Timestamp(E["kesik"]); sat = []; dus = {"2015": 0, "kesik_sonrasi": 0, "pencere_tasar": 0, "seri_yok": 0, "giris_yok": 0}
    for r in ES.itertuples():
        if r.giris < pd.Timestamp(E["giris_ilk"]):
            dus["2015"] += 1; continue
        if r.giris > kes:
            dus["kesik_sonrasi"] += 1; continue
        d = V[r.pazar].get(r.sembol)
        if d is None:
            dus["seri_yok"] += 1; continue
        if r.giris not in d.index:
            dus["giris_yok"] += 1; continue
        i = int(d.index.get_loc(r.giris))
        if i + E["olcum_bar"] - 1 >= len(d):          # 20 barlık pencere 2022-12-30'u aşar (yalnız indeks)
            dus["pencere_tasar"] += 1; continue
        sat.append({"pazar": r.pazar, "sembol": r.sembol, "gun": r.gun, "giris": r.giris, "band": r.band})
    X = pd.DataFrame(sat)
    X["donem"] = ""
    for dn, (a, b) in E["donem"].items():
        X.loc[(X.giris >= a) & (X.giris <= b), "donem"] = dn
    if (X.donem == "").any():
        raise BSHata("dönemsiz olay")
    # iç tutarlılık: giriş = gun'den sonraki ilk birleşik takvim günü (fon_izi_k44 kuralı), kesik veride
    tut = 0
    for pz in ("ABD", "AVR"):
        gun = pd.DatetimeIndex(sorted(set().union(*[d.index for d in V[pz].values()])))
        x = X[X.pazar == pz]; j = gun.searchsorted(pd.DatetimeIndex(x.gun), side="right")
        tut += int((gun[np.minimum(j, len(gun) - 1)] == pd.DatetimeIndex(x.giris)).sum())
    return {"X": X.sort_values(["pazar", "giris", "sembol"]).reset_index(drop=True), "tum_2015_2026": tum, "dusen": dus,
            "giris_kurali_tutan": tut}


# ================================================================ 2) RÜZGÂR + D9
def bs_ruzgar(X: pd.DataFrame, kesik_klasor: str) -> Dict[str, Any]:
    import ORTAK_CETVEL as OC
    import D9_YENIDEN as D9
    Vd = OC.oc_veri("ABD", klasor=os.path.join(kesik_klasor, "veri"), veri2=os.path.join(kesik_klasor, "veri2"))
    bs_assert_kesik(Vd["V"], pd.Timestamp(BS_ESIK["kesik"]), "oc_veri ABD")
    sek = D9.d9_sektor("ABD")
    t0 = time.time(); RP = D9.d9_ruzgar_panel(Vd, sek, D9.D9_PARAM)
    blog.info("rüzgâr paneli: %d gün x %d hisse (%.0f sn)", len(RP["tarih"]), len(RP["sembol"]), time.time() - t0)
    P = D9.D9_PARAM; W = tuple(D9.D9_ESIK["bilgi"]["sure_W"])[::-1]
    out = []; d9c: Dict[str, pd.DataFrame] = {}
    for r in X[X.pazar == "ABD"].itertuples():
        s = r.sembol; row = {"idx": r.Index, "ruz": np.nan, "sepet": np.nan, "ruzgar_bayrak": "SEKTÖR BİLİNMİYOR", "neden": "", "D9": np.nan}
        if s not in RP["kol"]:
            row["neden"] = "rüzgâr evreninde yok (oc_veri: fon / ETF ya da min bar)"; out.append(row); continue
        if sek.get(s.upper()) is None:
            row["neden"] = "sektor_ABD.csv'de yok"; out.append(row); continue
        k = RP["tarih"].searchsorted(r.gun, side="right") - 1          # karar günü = bölge sonu (gun) kapanışı; giriş ertesi açılış
        if k < 0 or RP["tarih"][k] != r.gun:
            row["neden"] = "gun rüzgâr takviminde yok"; out.append(row); continue
        j = RP["kol"][s]; ruz = RP["ruz"][k, j]; sep = RP["sepet"][k, j]
        row["ruz"] = float(ruz); row["sepet"] = float(sep)
        if not np.isfinite(ruz):
            row["neden"] = "sepet < 4 üye ya da 60 bar geçmiş yok"; out.append(row); continue
        row["ruzgar_bayrak"] = "RÜZGÂR VAR" if bool(RP["ruzgar"][k, j]) else "RÜZGÂR YOK"
        if s not in d9c:
            d9c[s] = D9.d9_uzun_seri(Vd["V"][s], P, W)
        U = d9c[s]; u = U.index.searchsorted(r.gun, side="right") - 1
        row["D9"] = bool(U.D9.iloc[u]) if u >= 0 else False
        out.append(row)
    R = pd.DataFrame(out).set_index("idx")
    return {"R": R, "RP": RP, "n_sektor": len(sek), "evren": len(Vd["V"]), "not": Vd["not"]}


# ================================================================ 3) K47 T
def bs_T(X: pd.DataFrame, kesik_klasor: str, E: Dict[str, Any] = BS_ESIK) -> Dict[str, Any]:
    import CETVEL2 as C2
    import MACD_UYUM as MU
    import MACD_UYUM_KASA as MK
    sonuc = pd.Series(np.nan, index=X.index, dtype=object); say = {}
    for pz in ("ABD", "AVR"):
        t0 = time.time()
        Vd = C2.c2_veri(pz, os.path.join(kesik_klasor, "veri"))           # DS.ds_veri; panel (R15) KURULMAZ
        bs_assert_kesik(Vd["V"], pd.Timestamp(E["kesik"]), f"c2_veri {pz}")
        O, _ = MU.mu_pazar(pz, os.path.join(kesik_klasor, "veri"), Vd)
        U = O[O.hipotez == "U1"].copy()
        Zc = MK.mk_zincir(U)
        T = Zc[Zc["T"].astype(bool)][["sembol", "tarih"]].copy(); T["tarih"] = pd.to_datetime(T.tarih)
        say[pz] = {"U1": int(len(U)), "T": int(len(T)), "T_2016_22": int(((T.tarih >= "2016-01-01") & (T.tarih <= "2022-12-31")).sum())}
        blog.info("%s: U1 %d, T %d (%.0f sn)", pz, len(U), len(T), time.time() - t0)
        Tg = {s: g.tarih.sort_values().to_numpy() for s, g in T.groupby("sembol")}
        for r in X[X.pazar == pz].itertuples():
            d = Vd["V"].get(r.sembol)
            if d is None:
                sonuc[r.Index] = "VERİ YOK"; continue
            k = d.index.searchsorted(r.gun, side="right") - 1                # gun ve önceki 19 geçerli bar (20 bar), t <= gun
            if k < 0:
                sonuc[r.Index] = "VERİ YOK"; continue
            bas = d.index[max(0, k - E["T_once_bar"] + 1)]; son = d.index[k]
            t = Tg.get(r.sembol)
            sonuc[r.Index] = "T VAR" if t is not None and bool(((t >= bas.to_datetime64()) & (t <= son.to_datetime64())).any()) else "T YOK"
    return {"T": sonuc, "say": say}


# ================================================================ 4) ÖLÇÜLEBİLİRLİK: rüzgâr VAR bağlamında oynaklık eşi adayı sayısı
def bs_es_aday(X: pd.DataFrame, Vabd: Dict[str, pd.DataFrame], RP: Dict[str, Any], E: Dict[str, Any] = BS_ESIK) -> pd.Series:
    """fi_k45_rastgele_oynak ondalığı (V_ABD kesik, K45 evreni) ve rüzgâr VAR (eş giriş gününden önceki gün, D9 paneli) birlikte:
    aynı yıl, |dec - q| <= 0,05 ve rüzgâr VAR olan (hisse, gün) sayısı. Yalnız sayı; getiri yok."""
    C = pd.DataFrame({s: d.Close for s, d in Vabd.items()}).sort_index(); r = C.pct_change(fill_method=None)
    dec = r.rolling(E["oyn_gun"], min_periods=15).std().shift(1).rank(axis=1, pct=True)
    ort = [s for s in dec.columns if s in RP["kol"]]
    rz = pd.DataFrame(RP["ruzgar"][:, [RP["kol"][s] for s in ort]], index=RP["tarih"], columns=ort)
    rz_once = rz.shift(1).reindex(dec.index).fillna(False).astype(bool)   # eş giriş g -> karar günü g'den önceki takvim günü
    D = dec[ort].to_numpy(float); M = rz_once.to_numpy(bool); yil = dec.index.year.to_numpy()
    out = pd.Series(np.nan, index=X.index)
    for r in X.itertuples():
        if r.giris not in dec.index or r.sembol not in dec.columns:
            continue
        q = dec.at[r.giris, r.sembol]
        if not np.isfinite(q):
            continue
        m = yil == r.giris.year
        with np.errstate(invalid="ignore"):
            out[r.Index] = int(((np.abs(D[m] - q) <= E["oyn_bant"]) & M[m]).sum())
    return out


# ================================================================ 5) SAYIM
def bs_tablo(X: pd.DataFrame) -> Dict[str, Any]:
    T: Dict[str, Any] = {}
    for pz in ("ABD", "AVR"):
        for dn in list(BS_ESIK["donem"]) + ["2016-2022"]:
            x = X[(X.pazar == pz) & ((X.donem == dn) if dn != "2016-2022" else True)]
            ay = x.giris.dt.to_period("M").astype(str)
            row: Dict[str, Any] = {"n": int(len(x)), "hisse": int(x.sembol.nunique()), "ay": int(ay.nunique()),
                                   "en_kalabalik_ay": (ay.value_counts().index[0] if len(x) else None),
                                   "en_kalabalik_ay_n": (int(ay.value_counts().iloc[0]) if len(x) else 0),
                                   "en_kalabalik_ay_pay": (float(ay.value_counts().iloc[0] / len(x)) if len(x) else np.nan),
                                   "T_var": int((x.T_bayrak == "T VAR").sum())}
            if pz == "ABD":
                for b in ("RÜZGÂR VAR", "RÜZGÂR YOK", "SEKTÖR BİLİNMİYOR"):
                    row[b] = int((x.ruzgar_bayrak == b).sum())
                row["c_ruzgar_ve_D9_degil"] = int(((x.ruzgar_bayrak == "RÜZGÂR VAR") & (x.D9 == False)).sum())  # noqa: E712
                row["ruzgar_ve_D9"] = int(((x.ruzgar_bayrak == "RÜZGÂR VAR") & (x.D9 == True)).sum())  # noqa: E712
                row["ruzgar_ve_T"] = int(((x.ruzgar_bayrak == "RÜZGÂR VAR") & (x.T_bayrak == "T VAR")).sum())
                xv = x[x.ruzgar_bayrak == "RÜZGÂR VAR"]
                row["ruzgar_var_hisse"] = int(xv.sembol.nunique()); row["ruzgar_var_ay"] = int(xv.giris.dt.to_period("M").nunique())
                av = xv.giris.dt.to_period("M").astype(str).value_counts()
                row["ruzgar_var_en_kalabalik_ay"] = av.index[0] if len(av) else None
                row["ruzgar_var_en_kalabalik_ay_pay"] = float(av.iloc[0] / len(xv)) if len(xv) else np.nan
                e = xv.es_aday.dropna()
                row["es_aday_min"] = int(e.min()) if len(e) else None; row["es_aday_medyan"] = float(e.median()) if len(e) else None
                row["es_aday_10dan_az"] = int((e < 10).sum())
            T[f"{pz}|{dn}"] = row
    return T


def _js(o: Any) -> Any:
    if isinstance(o, dict):
        return {str(k): _js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_js(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        return None if not np.isfinite(o) else round(float(o), 4)
    if isinstance(o, (pd.Timestamp,)):
        return str(o.date())
    return o


def bs_md(J: Dict[str, Any]) -> str:
    T = J["tablo"]; s = ["# BİRLEŞİK SAYIM — K45 kutu çıkışı (Ç124) x sektör rüzgârı (Ç181c) x K47 T", "",
                         f"Koşu: {J['zaman']} · kasa kesiği {J['kesik']} (fiyatlar bu günde kesildi; kapı açık: en geç {J['kasa']['en_gec']}) · "
                         "YALNIZ SAYIM: olay sonrası hiçbir getiri / hedef / sınıf hesaplanmadı.", "",
                         "## K45 olay listesi", "",
                         f"- Kaynak: k44_eslesme.csv (fon_izi_k45 girdisi ES), pencere 20. Bütün dönem (2015-2026): {J['k45']['tum_2015_2026']} "
                         "(k45_ozet.csv: ABD 317, AVR 117 — aynı).",
                         f"- Süzülen: {J['k45']['dusen']} (2015 = giriş 2016 öncesi; pencere_tasar = 20 bar 2022-12-30'u aşan).",
                         f"- Giriş kuralı (gun'den sonraki ilk birleşik takvim günü) kesik veride {J['k45']['giris_kurali_tutan']} / {J['k45']['n']} olayda tutuyor.",
                         f"- 2016-2022 payı: ABD {J['k45']['pay']['ABD']}, AVR {J['k45']['pay']['AVR']} (Ç124 kaydı: ABD 2016-22 n 240 — 2015 dahil; AVR 92).", "",
                         "## Sayım tablosu", "",
                         "| Pazar | Dönem | K45 n | hisse | ay | en kalabalık ay (pay) | RÜZGÂR VAR | YOK | BİLİNMİYOR | c (rüzgâr ∧ ¬D9) | T VAR | rüzgâr ∧ T |",
                         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in T.items():
        pz, dn = k.split("|")
        ek = (f"{r['RÜZGÂR VAR']} | {r['RÜZGÂR YOK']} | {r['SEKTÖR BİLİNMİYOR']} | {r['c_ruzgar_ve_D9_degil']} | {r['T_var']} | {r['ruzgar_ve_T']}"
              if pz == "ABD" else f"— | — | — | — | {r['T_var']} | —")
        s.append(f"| {pz} | {dn} | {r['n']} | {r['hisse']} | {r['ay']} | {r['en_kalabalik_ay']} ({r['en_kalabalik_ay_n']}; "
                 f"%{100 * r['en_kalabalik_ay_pay']:.0f}) | {ek} |" if r['n'] else f"| {pz} | {dn} | 0 | | | | | | | | | |")
    a = T["ABD|2016-2022"]
    s += ["", "Avrupa: sektör listesi yok (D9_YENIDEN: 'AVRUPA VERİSİ YOK'), rüzgâr bayrağı hesaplanamaz.", "",
          "## Rüzgâr VAR alt kümesi (ABD 2016-2022)", "",
          f"- n {a['RÜZGÂR VAR']}, hisse {a['ruzgar_var_hisse']}, ay {a['ruzgar_var_ay']}, en kalabalık ay {a['ruzgar_var_en_kalabalik_ay']} "
          f"(pay %{100 * (a['ruzgar_var_en_kalabalik_ay_pay'] or 0):.0f}).",
          f"- SEKTÖR BİLİNMİYOR nedenleri: {J['bilinmiyor_neden']}", "",
          "## Ölçülebilirlik (oynaklık eşli rastgele, rüzgâr VAR bağlamı)", "",
          f"- fi_k45_rastgele_oynak tanımıyla (aynı yıl, 20 gün oynaklık yüzdeliği ±0,05, V_ABD) ve ek şart 'eşin karar gününde rüzgâr VAR': "
          f"olay başına aday (hisse, gün) sayısı min {a['es_aday_min']}, medyan {a['es_aday_medyan']}; 10'dan az adayı olan olay {a['es_aday_10dan_az']}.",
          "- Mevcut fi_k45_rastgele_oynak rüzgâr şartı TAŞIMAZ (bütün V_ABD'den çeker); rüzgâr bağlamlı eş için fonksiyona aday süzgeci eklemek gerekir "
          "(yeni kod; ön kayıtla).", "",
          "## K47 T", "", f"- U1 / T sayıları (kesik veri): {J['T_say']}", "",
          "## Tanım kaynakları", "", *[f"- {x}" for x in J["kaynak"]], "", "## Belirsizlikler / HATA", "", *[f"- {x}" for x in J["belirsiz"]], ""]
    return "\n".join(s)


def bs_kos(veri: str = "/tmp/veri", veri2: str = "/tmp/veri2") -> Dict[str, Any]:
    kesik = pd.Timestamp(BS_ESIK["kesik"]); os.makedirs(BS_YOL["cikti"], exist_ok=True); os.makedirs(BS_YOL["ham"], exist_ok=True)
    kk = os.path.join(BS_YOL["ham"], "veri_2022")
    kasa = bs_kesik_veri(veri, veri2, kk, kesik)
    V = {pz: bs_kes(pd.read_pickle(os.path.join(kk, "veri", f"V_{pz}.pkl")), kesik) for pz in ("ABD", "AVR")}
    for pz in V:
        bs_assert_kesik(V[pz], kesik, f"V_{pz}")
    K = bs_k45_olay(V); X = K["X"]
    R = bs_ruzgar(X, kk)
    X = X.join(R["R"][["ruz", "sepet", "ruzgar_bayrak", "neden", "D9"]])
    X.loc[X.pazar == "AVR", "ruzgar_bayrak"] = "AVRUPA SEKTÖR YOK"
    Tt = bs_T(X, kk); X["T_bayrak"] = Tt["T"]
    X["es_aday"] = np.nan
    m = (X.pazar == "ABD") & (X.ruzgar_bayrak == "RÜZGÂR VAR")
    X.loc[m, "es_aday"] = bs_es_aday(X[m], V["ABD"], R["RP"])
    yasak = [k for k in X.columns if any(w in k.lower() for w in ("ilk_", "arti", "eksi", "kosullu", "r60", "r20", "getiri", "kutu"))]
    if yasak:
        raise BSHata(f"sonuç sütunu sızdı: {yasak}")
    pk = os.path.join(BS_YOL["ham"], "k45_olay_bayrak.pkl"); X.to_pickle(pk)
    tum = K["tum_2015_2026"]
    J = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "kesik": BS_ESIK["kesik"], "esik": BS_ESIK,
         "kasa": {"en_gec": kasa["en_gec"], "kaynak_sha": kasa["kaynak_sha"]},
         "k45": {"tum_2015_2026": tum, "dusen": K["dusen"], "n": int(len(X)), "giris_kurali_tutan": K["giris_kurali_tutan"],
                 "pay": {pz: f"{int((X.pazar == pz).sum())} / {tum.get(pz)} = %{100 * (X.pazar == pz).sum() / tum.get(pz):.0f}" for pz in ("ABD", "AVR")}},
         "tablo": bs_tablo(X), "T_say": Tt["say"],
         "bilinmiyor_neden": X[X.ruzgar_bayrak == "SEKTÖR BİLİNMİYOR"].neden.value_counts().to_dict(),
         "ruzgar_evren": {"hisse": R["evren"], "sektor_listesi": R["n_sektor"], "not": R["not"]},
         "olay_dosyasi": pk,
         "kaynak": ["K45 olayları: FON_IZI.fon_izi_k45 girdisi ES = fon_izi_k44 eşleşmeleri (arastirma_cikti/fon_izi/k44_eslesme.csv), pencere 20; "
                    "K45 ölçüm fonksiyonları (fi_k45_olc / fi_k45_kutu_cikis / fi_k45_ilk_hedef) ÇAĞRILMADI",
                    "Rüzgâr: D9_YENIDEN.d9_ruzgar_panel + d9_sektor('ABD') (sektor_ABD.csv 'endustri'), D9_PARAM (RUZ_GERI 60, RUZ_ESIK 0,10, "
                    "RUZ_MIN_UYE 4, RUZ_MUTLAK 0, RUZ_BAYAT 5); evren OC.oc_veri('ABD') kesik veride (V_ABD + k34_yahoo evren_bas'tan, fon / ETF hariç); "
                    "karar günü = bölge sonu (gun) kapanışı",
                    "c kolu: RÜZGÂR ∧ ¬D9, D9 = D9_YENIDEN.d9_uzun_seri (W 250 / 190 / 125) gun'de",
                    "K47 T: MACD_UYUM.mu_pazar U1 + MACD_UYUM_KASA.mk_zincir T (PFc <= -0,10, MRc >= 0,30); Vd = CETVEL2.c2_veri (panel / R15 kurulmadı); "
                    "bayrak: T olay günü gun ve önceki 19 geçerli bar içinde",
                    "Eş adayı: FON_IZI.fi_k45_rastgele_oynak ondalık tanımı yeniden yazıldı (fonksiyon çağrılmadı; rüzgâr süzgeci eklemek için)"],
         "belirsiz": ["K2 sınırı: K44 eşleşmesi, sekiz ölçünün 2015-2026 HAVUZ yüzdeliğine göre (fon_izi_k44); havuz 2022 sonrası pencereleri de "
                      "içerir, yani 2016-22 olay listesi gelecekteki dağılımı bilerek kurulmuş. Kesik veride yeniden eşleşme yapılmadı, çünkü "
                      "fi_k44_havuz -> fi_k23_parmak her pencerede sonrası yon20 / yon60 hesaplar (kasa kuralı: sonrası hesaplanmaz). Olay listesi "
                      "Ç124'ün ölçtüğü listedir (tanım AYNEN), ama 'yalnız o güne kadarki bilgi' ile birebir yeniden kurulmuş değildir.",
                      "Sektör listesi bugünkü (D9_YENIDEN'deki K2 sınırı aynen).",
                      "Rüzgâr evreni (OC.oc_veri: V_ABD + k34) ile K45 evreni (V_ABD) farklı; K45 olayı fon / ETF ise rüzgâr evreninde yoktur -> BİLİNMİYOR.",
                      "Rüzgâr bayrağı gun (bölge sonu) kapanışında; görevdeki 'giriş günü' ifadesi giriş açılışı öncesi bilgi diye yorumlandı (giriş "
                      "kapanışı kullanılsaydı bir günlük geleceğe bakma olurdu).",
                      "AVR: K44 AVR pencere 20 band 0,125; AVR rüzgâr yok.",
                      "Rüzgâr evreni kesik veride kuruldu: OC min_bar (80) süzgeci 2022 sonu kesikli seride uygulandı; D9_YENIDEN koşusu tam seride "
                      "uyguladı (2016-22 içinde küçük evren farkı olabilir; piyasa medyanı ve sepet buna duyarlı).",
                      "SEKTÖR BİLİNMİYOR olaylarının hepsinin sektörü listede var; ruz NaN çünkü alt sektörde (endustri) hisse hariç 4'ten az taze üye "
                      "(Conglomerates, Mortgage Finance, Coking Coal ... gibi küçük sektörler)."]}
    J = _js(J)
    with open(os.path.join(BS_YOL["cikti"], "birlesik_sayim.json"), "w", encoding="utf-8") as f:
        json.dump(J, f, ensure_ascii=False, indent=1)
    with open(os.path.join(BS_YOL["cikti"], "BIRLESIK_SAYIM.md"), "w", encoding="utf-8") as f:
        f.write(bs_md(J))
    blog.info("yazıldı: %s, %s", os.path.join(BS_YOL["cikti"], "BIRLESIK_SAYIM.md"), pk)
    return J


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", default="/tmp/veri"); ap.add_argument("--veri2", default="/tmp/veri2")
    a = ap.parse_args()
    try:
        J = bs_kos(a.veri, a.veri2)
        print(json.dumps(J["tablo"], ensure_ascii=False, indent=1))
    except (BSHata, AssertionError) as ex:
        blog.error("DURDU: %s", ex); sys.exit(2)
