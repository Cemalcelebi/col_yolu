# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1 — T1 ŞİRKET EYLEMLERİ (iş tanımı arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 3 T1).

Önek `t1_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py, değiştirilmeden) ve ortak veriyle (IA_SCR/veri/eylem.parquet).
Uygulama ayrıntıları ölçümden önce IZ_ARA_T1_KONTROL.md'de (U1-U14) sabitlendi.

Hipotezler (yön ve eşik iş tanımından; değiştirilmez):
  E1 İLERİ BÖLÜNME  [yukarı]   bölünme oranı >= 1,5; t = geçerlilik günü; doz = oran.
  E2 TERS BÖLÜNME   [kaçınma]  oran < 1; t = geçerlilik günü; doz = son 500 işlem günündeki kaçıncı ters bölünme
                                (1 / 2+); evren DV20 >= 200 bin $.
  E3 TEMETTÜ BAŞLATMA [yukarı] en az 500 geçerli barlık geçmişte ilk temettü ya da önceki temettüden >= 500
                                işlem günü sonraki ilk temettü; t = hak düşüm günü.
  E4 TEMETTÜ KESİNTİSİ [kaçınma] son 8 çeyrekte >= 6 ödeme; önceki olağan ödemeye göre >= %25 düşük
                                (özel temettü kıyasa girmez); t = hak düşüm günü; doz = kesinti oranı.

SIRA (değişmez): kontrol kapısı -> olay -> test -> plasebo -> kos (bir kez) -> dogrula.
Komutlar:  python -I iz_ara_t1.py olay | test | plasebo | kos | dogrula
"""
from __future__ import annotations

_CK_ONCE_T1 = {k: id(v) for k, v in globals().items()}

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

t1_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t1_REPO = os.path.abspath(os.path.join(t1_DIZIN, "..", ".."))
if t1_DIZIN not in sys.path:
    sys.path.insert(0, t1_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

t1_SCR = os.path.join(C.IA_SCR, "t1")
t1_VERI = os.path.join(C.IA_SCR, "veri")
t1_KONTROL = os.path.join(t1_DIZIN, "IZ_ARA_T1_KONTROL.md")
t1_SONUC = os.path.join(t1_DIZIN, "iz_ara_t1_sonuc.json")
t1_H = 60
t1_TEKIL = 60          # U7: aynı sembolde 60 işlem günü içinde tek olay
t1_ANLAMLI = 0.05      # 60 günde 5 puan
t1_DISLA = ("ARI",)    # U1: Yahoo eylem kaydı uyumsuz

t1_HIP: Dict[str, Dict[str, Any]] = {
    "E1": {"ad": "İLERİ BÖLÜNME", "yon": "yukari", "esik": C.IA_ESIK_L, "doz": "oran"},
    "E2": {"ad": "TERS BÖLÜNME", "yon": "kacinma", "esik": C.IA_ESIK_KUCUK, "doz": "kacinci"},
    "E3": {"ad": "TEMETTÜ BAŞLATMA", "yon": "yukari", "esik": C.IA_ESIK_L, "doz": None},
    "E4": {"ad": "TEMETTÜ KESİNTİSİ", "yon": "kacinma", "esik": C.IA_ESIK_L, "doz": "kesinti"},
}

_log = logging.getLogger("iz_ara_t1")
if not _log.handlers:
    _h1 = logging.StreamHandler(sys.stderr)
    _h1.setFormatter(logging.Formatter("%(asctime)s t1 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h1)
    _log.setLevel(logging.INFO)


class T1Hata(RuntimeError):
    """T1 ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / PANEL / VERİ
def t1_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t1_REPO not in sys.path:
        sys.path.insert(0, t1_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t1_KONTROL)


def t1_panel() -> Dict[str, Any]:
    """Cetvel paneli; U1: dışlanan sembollerin geçerli barı panel KOPYASINDA kapatılır (olay ve eş olamaz).
    Kova önbelleği aynı kimlikle paylaşılır (kova değerleri değişmez; eş maskesi giriş barı geçerliliğini ister)."""
    P = C.ia_panel_yukle()
    Q = dict(P)
    Q["gec"] = P["gec"].copy()
    for s in t1_DISLA:
        if s in P["j"]:
            Q["gec"][:, P["j"][s]] = False
    return Q


def t1_eylem_oku() -> pd.DataFrame:
    yol = os.path.join(t1_VERI, "eylem.parquet")
    if not os.path.exists(yol):
        raise T1Hata(f"eylem.parquet yok: {yol}")
    E = pd.read_parquet(yol)
    eks = [c for c in ("sembol", "tarih", "temettu", "bolunme_orani") if c not in E.columns]
    if eks:
        raise T1Hata(f"eylem.parquet eksik sütun {eks}")
    E["tarih"] = pd.to_datetime(E["tarih"]).astype("datetime64[ns]")
    return E[~E["sembol"].isin(t1_DISLA)].sort_values(["sembol", "tarih"]).reset_index(drop=True)


# ------------------------------------------------------------------ OLAY KURUCU (getiri okumaz)
def t1_olay_kur(E: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int], ngec: np.ndarray
                ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Eylem tablosundan dört hipotezin HAM olayları (tekilleştirme öncesi). Yalnız t ve öncesi bilgi:
    eylem günleri, tutarlar, oranlar ve t-1'e kadar geçerli bar sayısı (ngec). Dönüş: {kod: DataFrame(sembol, t,
    satir, yahoo_tarih, doz...)}, sayım."""
    takv = tarih.to_numpy("datetime64[ns]")
    T = len(takv)
    say: Dict[str, Any] = {"eylem_satir": int(len(E)), "panelde_yok": 0, "takvim_disi": 0, "kaydirildi": 0}
    E = E[E["sembol"].isin(jmap.keys())].copy()
    say["panelde_yok"] = say["eylem_satir"] - int(len(E))
    tt = E["tarih"].to_numpy("datetime64[ns]")
    row = np.searchsorted(takv, tt, side="left")
    icerde = row < T
    say["takvim_disi"] = int((~icerde).sum())
    E = E[icerde].copy(); row = row[icerde]; tt = tt[icerde]
    say["kaydirildi"] = int((takv[row] != tt).sum())
    E["satir"] = row.astype(np.int64)
    E["t"] = tarih[row]
    E["j"] = E["sembol"].map(jmap).astype(np.int64)
    out: Dict[str, List[Dict[str, Any]]] = {k: [] for k in t1_HIP}
    # E1 / E2: bölünmeler
    B = E[E["bolunme_orani"] > 0]
    for s, g in B.groupby("sembol", sort=True):
        ters_satir: List[int] = []
        for r in g.itertuples(index=False):
            o = float(r.bolunme_orani)
            if o >= 1.5:
                out["E1"].append({"sembol": s, "t": r.t, "satir": int(r.satir), "yahoo_tarih": r.tarih, "oran": o})
            elif 0 < o < 1:
                ters_satir.append(int(r.satir))
                k = sum(1 for x in ters_satir if int(r.satir) - 499 <= x <= int(r.satir))
                out["E2"].append({"sembol": s, "t": r.t, "satir": int(r.satir), "yahoo_tarih": r.tarih, "oran": o,
                                  "kacinci_ham": k, "kacinci": 1 if k == 1 else 2})
    # E3 / E4: temettüler
    D = E[E["temettu"] > 0]
    for s, g in D.groupby("sembol", sort=True):
        sat = g["satir"].to_numpy(np.int64); tar = g["tarih"].to_numpy("datetime64[ns]")
        tut = g["temettu"].to_numpy(float); tt_ = g["t"].tolist(); j = int(g["j"].iloc[0])
        for k in range(len(g)):
            # E3
            if k == 0:
                gecmis = int(ngec[sat[k] - 1, j]) if sat[k] >= 1 else 0
                if gecmis >= 500:
                    out["E3"].append({"sembol": s, "t": tt_[k], "satir": int(sat[k]), "yahoo_tarih": tar[k],
                                      "tur": "ilk", "gecmis_bar": gecmis})
            elif sat[k] - sat[k - 1] >= 500:
                out["E3"].append({"sembol": s, "t": tt_[k], "satir": int(sat[k]), "yahoo_tarih": tar[k],
                                  "tur": "ara_sonrasi", "ara_gun": int(sat[k] - sat[k - 1])})
            # E4
            if k == 0:
                continue
            pencere = (tar[:k] >= tar[k] - np.timedelta64(730, "D"))
            if int(pencere.sum()) < 6:
                continue
            taban = None; atlanan = 0
            for q in range(k - 1, -1, -1):
                if q >= 4 and tut[q] > 2.0 * float(np.median(tut[q - 4:q])):
                    atlanan += 1
                    continue
                taban = float(tut[q]); break
            if taban is None or taban <= 0:
                continue
            if tut[k] <= 0.75 * taban:
                out["E4"].append({"sembol": s, "t": tt_[k], "satir": int(sat[k]), "yahoo_tarih": tar[k],
                                  "temettu": float(tut[k]), "taban": taban, "kesinti": 1.0 - float(tut[k]) / taban,
                                  "ozel_atlanan": atlanan, "pencere_odeme": int(pencere.sum())})
    cik: Dict[str, pd.DataFrame] = {}
    for kod, liste in out.items():
        sut = ["sembol", "t", "satir", "yahoo_tarih"] + t1_EK_SUTUN[kod]
        df = pd.DataFrame(liste, columns=sut)
        for c in t1_EK_SUTUN[kod]:
            if c != "tur":
                df[c] = pd.to_numeric(df[c]).astype(float)        # sabit tip (kesme karşılaştırması için)
        df["satir"] = df["satir"].astype(np.int64)
        cik[kod] = df.sort_values(["sembol", "satir"]).reset_index(drop=True)
    return cik, say


t1_EK_SUTUN = {"E1": ["oran"], "E2": ["oran", "kacinci_ham", "kacinci"], "E3": ["tur", "gecmis_bar", "ara_gun"],
               "E4": ["temettu", "taban", "kesinti", "ozel_atlanan", "pencere_odeme"]}


def t1_tekil(df: pd.DataFrame, ara: int = t1_TEKIL) -> pd.DataFrame:
    """U7: aynı sembolde tutulan son olaydan `ara` işlem gününden yakın olay atılır (ilk tutulur)."""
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
    return os.path.join(t1_SCR, "olay_tablolari.pkl")


# ------------------------------------------------------------------ KOMUT: olay
def t1_olay() -> Dict[str, Any]:
    t1_kapi()
    os.makedirs(t1_SCR, exist_ok=True)
    P = t1_panel()
    E = t1_eylem_oku()
    ham, say = t1_olay_kur(E, P["tarih"], P["j"], P["ngec"])
    T = len(P["tarih"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)
    ozet: Dict[str, Any] = {"sayim": say, "hipotez": {}}
    tablo: Dict[str, Dict[str, pd.DataFrame]] = {}
    for kod, h in t1_HIP.items():
        H = ham[kod]; Tk = t1_tekil(H)
        K = C.ia_kova(P, h["esik"])
        r = Tk["satir"].to_numpy(np.int64); j = Tk["sembol"].map(P["j"]).to_numpy(np.int64)
        ok_k = r + t1_H <= son
        rr = np.minimum(r, T - 2)
        ev = K["ev"][rr, j] & ok_k
        gg = ev & P["gec"][rr + 1, j]
        Tk = Tk.assign(hucre=_hucre_ad(Tk["t"]), evrende=ev, giris_gecerli=gg)
        hs = {}
        for ad in ("2013-17", "2018-22", "2023-26"):
            m = Tk["hucre"] == ad
            hs[ad] = {"tekil": int(m.sum()), "evren_giris_gecerli": int((m & Tk["giris_gecerli"]).sum())}
        ozet["hipotez"][kod] = {"ad": h["ad"], "ham": int(len(H)), "tekil": int(len(Tk)),
                                "kesik_asan": int((~ok_k).sum()), "evren_disi": int((ok_k & ~ev).sum()),
                                "giris_gecersiz": int((ev & ~gg).sum()), "evren_giris_gecerli": int(gg.sum()),
                                "sembol": int(Tk["sembol"].nunique()), "hucre": hs}
        if kod == "E2":
            ozet["hipotez"][kod]["kacinci_dagilim"] = {str(k): int(v) for k, v in Tk["kacinci"].value_counts().items()}
        if kod == "E3":
            ozet["hipotez"][kod]["tur_dagilim"] = {str(k): int(v) for k, v in Tk["tur"].value_counts().items()}
        if kod == "E4":
            ozet["hipotez"][kod]["ozel_atlanan_olay"] = int((Tk["ozel_atlanan"] > 0).sum())
        tablo[kod] = {"ham": H, "tekil": Tk}
        Tk.drop(columns=["j"], errors="ignore").to_csv(os.path.join(t1_SCR, f"olay_tablo_{kod}.csv"), index=False)
    pickle.dump(tablo, open(_durum_yol(), "wb"))
    json.dump(C.ia_json_temiz(ozet), open(os.path.join(t1_SCR, "olay_ozet.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    # K10: rastgele 3 olay (her hipotezden) ham Yahoo önbelleğiyle
    rng = np.random.default_rng(10)
    k10 = []
    for kod in t1_HIP:
        Tk = tablo[kod]["tekil"]
        for k in rng.choice(len(Tk), size=min(3, len(Tk)), replace=False):
            s = Tk.iloc[int(k)]
            yol = os.path.join(t1_VERI, "eylem_ham", f"{s['sembol']}.csv")
            hamd = pd.read_csv(yol, comment="#") if os.path.exists(yol) else pd.DataFrame()
            sat = hamd[hamd["tarih"] == str(pd.Timestamp(s["yahoo_tarih"]).date())] if len(hamd) else hamd
            k10.append({"kod": kod, "sembol": s["sembol"], "t": str(pd.Timestamp(s["t"]).date()),
                        "yahoo_tarih": str(pd.Timestamp(s["yahoo_tarih"]).date()),
                        "ham_satir": sat[["tarih", "temettu", "bolunme_orani"]].to_dict("records") if len(sat) else []})
    json.dump(C.ia_json_temiz(k10), open(os.path.join(t1_SCR, "k10.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    ozet["k10"] = k10
    return ozet


def _tablo_oku() -> Dict[str, Dict[str, pd.DataFrame]]:
    if not os.path.exists(_durum_yol()):
        raise T1Hata("önce `olay` komutu")
    return pickle.load(open(_durum_yol(), "rb"))


# ------------------------------------------------------------------ KOMUT: test (sentetik; gerçek olay getirisi okunmaz)
def _yapay() -> Tuple[pd.DataFrame, pd.DatetimeIndex, Dict[str, int], np.ndarray, Dict[str, Dict[str, Any]]]:
    tarih = pd.bdate_range("2013-01-02", periods=2600)
    sem = ["A", "B", "C", "D", "F", "G", "H"]
    jmap = {s: k for k, s in enumerate(sem)}
    ngec = np.tile(np.arange(1, 2601, dtype=np.int32)[:, None], (1, len(sem)))
    ngec[:, jmap["C"]] = np.maximum(ngec[:, jmap["C"]] - 400, 0)   # C 400 gün sonra listelenmiş
    sat: List[Tuple[str, int, float, float]] = []
    # A: bölünmeler
    sat += [("A", 10, 0, 2.0), ("A", 50, 0, 1.2), ("A", 100, 0, 0.1), ("A", 300, 0, 0.2), ("A", 900, 0, 0.5),
            ("A", 930, 0, 3.0)]
    # B: 700. günde ilk temettü (geçmiş 699 bar -> E3), 760. gün değil, 1300. gün (ara 540 -> E3)
    sat += [("B", 700, 0.5, 0), ("B", 760, 0.5, 0), ("B", 1300, 0.5, 0)]
    # C: 650. günde ilk temettü, geçmiş 249 bar -> E3 değil
    sat += [("C", 650, 0.3, 0)]
    # D: 63 günde bir 1,0 x 10, sonra 0,7 (kesinti %30 -> E4), 30 gün sonra 0,5 (tekilleştirmede atılır)
    dg = [100 + 63 * k for k in range(10)]
    sat += [("D", g, 1.0, 0) for g in dg] + [("D", dg[-1] + 63, 0.7, 0), ("D", dg[-1] + 93, 0.5, 0)]
    # F: 1,0 x 8, özel 5,0, sonra 1,0 (özel kıyasa girmez -> E4 değil), sonra 0,7 (taban 1,0 -> E4)
    fg = [100 + 63 * k for k in range(11)]
    sat += [("F", g, 1.0, 0) for g in fg[:8]] + [("F", fg[8], 5.0, 0), ("F", fg[9], 1.0, 0), ("F", fg[10], 0.7, 0)]
    # G: 8 çeyrekte yalnız 5 ödeme, sonra kesinti -> E4 değil
    gg = [100 + 63 * k for k in range(5)] + [100 + 63 * 7]
    sat += [("G", g, 1.0, 0) for g in gg[:5]] + [("G", gg[5], 0.5, 0)]
    # H: kesinti %20 -> E4 değil (eşik %25)
    hg = [100 + 63 * k for k in range(9)]
    sat += [("H", g, 1.0, 0) for g in hg[:8]] + [("H", hg[8], 0.8, 0)]
    E = pd.DataFrame([{"sembol": s, "tarih": tarih[g], "temettu": d, "bolunme_orani": b} for s, g, d, b in sat])
    beklenen = {
        "E1": {"ham": [("A", 10), ("A", 930)], "tekil": [("A", 10), ("A", 930)]},
        "E2": {"ham": [("A", 100), ("A", 300), ("A", 900)], "kacinci": [1, 2, 1]},
        "E3": {"ham": [("B", 700), ("B", 1300)]},
        "E4": {"ham": [("D", dg[-1] + 63), ("D", dg[-1] + 93), ("F", fg[10])],
               "tekil": [("D", dg[-1] + 63), ("F", fg[10])]},
    }
    return E, tarih, jmap, ngec, beklenen


def t1_test() -> Dict[str, Any]:
    t1_kapi()
    R: Dict[str, Any] = {}
    # (a) bilinen cevap
    E, tarih, jmap, ngec, bek = _yapay()
    ham, _ = t1_olay_kur(E, tarih, jmap, ngec)
    a_ok = True; ayr = {}
    for kod, b in bek.items():
        gor = [(s, int(r)) for s, r in zip(ham[kod]["sembol"], ham[kod]["satir"])]
        ok = gor == b["ham"]
        if "tekil" in b:
            tk = t1_tekil(ham[kod]); gt = [(s, int(r)) for s, r in zip(tk["sembol"], tk["satir"])]
            ok &= gt == b["tekil"]
        if "kacinci" in b:
            ok &= ham[kod]["kacinci"].tolist() == b["kacinci"]
        ayr[kod] = {"tuttu": bool(ok), "gorulen": gor}
        a_ok &= bool(ok)
    e4 = ham["E4"]
    oz = e4[e4["sembol"] == "F"]
    ayr["E4_F_taban"] = float(oz["taban"].iloc[0]) if len(oz) else None
    a_ok &= ayr["E4_F_taban"] == 1.0
    R["a_bilinen_cevap"] = {"gecti": a_ok, "ayrinti": ayr}
    # (b) gelecek değişmezliği (gerçek eylem tablosu; kesimden sonrası silinir ve geçerli bar sayısı bozulur)
    P = t1_panel()
    Eg = t1_eylem_oku()
    tam, _ = t1_olay_kur(Eg, P["tarih"], P["j"], P["ngec"])
    rng = np.random.default_rng(3)
    b_ok = True; bd = {}
    for kes in ("2016-06-30", "2020-03-16", "2024-11-29"):
        kt = pd.Timestamp(kes)
        satk = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kt), side="right"))
        ng = P["ngec"].copy()
        ng[satk:] = rng.integers(0, 5000, size=ng[satk:].shape).astype(np.int32)   # gelecek bozuldu
        kesik, _ = t1_olay_kur(Eg[Eg["tarih"] <= kt], P["tarih"], P["j"], ng)
        fark = {}
        for kod in t1_HIP:
            A_ = tam[kod][tam[kod]["t"] <= kt].drop(columns=["yahoo_tarih"]).reset_index(drop=True)
            B_ = kesik[kod][kesik[kod]["t"] <= kt].drop(columns=["yahoo_tarih"]).reset_index(drop=True)
            esit = (len(A_) == len(B_)) and A_.equals(B_)
            fark[kod] = {"tam": int(len(A_)), "kesik": int(len(B_)), "esit": bool(esit)}
            b_ok &= esit
        bd[kes] = fark
    R["b_gelecek_degismezligi"] = {"gecti": b_ok, "ayrinti": bd}
    # (c) gömülü etki: OLAYSIZ rastgele olaylarda (gerçek olay getirisi okunmaz)
    tab = _tablo_oku()
    c_ok = True; cd = {}
    for kod, h in t1_HIP.items():
        n = int(tab[kod]["tekil"]["giris_gecerli"].sum())
        n = max(n, 30)
        ol = C.ia_rastgele_olaylar(n, seed=100 + int(kod[1]), esik=h["esik"], h=t1_H, P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = C.ia_satirlar(ol, h=t1_H, esik=h["esik"], P=P, ek_getiri=isr * et)
            ist = C.ia_karar_istatistigi(s, yon=h["yon"])
            yakal = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                        "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yakal)}
        cd[kod] = sonuc
        c_ok &= sonuc["etki_+0.10"]["beklenen_yonde_anlamli"]
    R["c_gomulu_etki"] = {"gecti": c_ok, "ayrinti": cd, "not": "etki 0 satırı bilgi (yanlış alarm tek koşu)"}
    R["gecti"] = bool(a_ok and b_ok and c_ok)
    json.dump(C.ia_json_temiz(R), open(os.path.join(t1_SCR, "test.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return R


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def _satirlar(kod: str, P, tab) -> pd.DataFrame:
    h = t1_HIP[kod]
    Tk = tab[kod]["tekil"]; Hm = tab[kod]["ham"]
    ol = Tk.drop(columns=[c for c in ("hucre", "evrende", "giris_gecerli", "j", "satir") if c in Tk.columns])
    s = C.ia_satirlar(ol, h=t1_H, esik=h["esik"], haric=Hm[["sembol", "t"]], P=P)
    return s


def t1_plasebo() -> Dict[str, Any]:
    t1_kapi()
    yol_test = os.path.join(t1_SCR, "test.json")
    if not os.path.exists(yol_test) or not json.load(open(yol_test, encoding="utf-8")).get("gecti"):
        raise T1Hata("önce `test` komutu geçmeli")
    P = t1_panel(); tab = _tablo_oku()
    R: Dict[str, Any] = {}
    gizli: Dict[str, Any] = {}
    satir_kayit: Dict[str, pd.DataFrame] = {}
    for kod, h in t1_HIP.items():
        t0 = time.time()
        s = _satirlar(kod, P, tab)
        satir_kayit[kod] = s
        haric = tab[kod]["ham"][["sembol", "t"]]
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=h["esik"], haric=haric, P=P)
        pl2 = C.ia_pl2(s, yon=h["yon"], esik=h["esik"], haric=haric, P=P)
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "pl1": {k: pl1[k] for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                              "olay_basi_gecerli")},
                  "pl2": {"ort": pl2["ort"], "pl2_tekrar_ort_sd": pl2["pl2_tekrar_ort_sd"],
                          "pay_ayni_sirket": pl2["pay_ayni_sirket"], "yanlilik_ayni_sirket": pl2["yanlilik_ayni_sirket"],
                          "olay_pl2_yok": pl2["olay_pl2_yok"], "uzaklik": pl2["uzaklik"], "tekrar": pl2["tekrar"]}}
        gizli[kod] = {k: pl2[k] for k in ("gercek_eksi_pl2", "alt", "ust", "p")}
        _log.info("%s plasebo %.1f sn: PL1 pay %.3f yanlılık %.2f; PL2 ort %.4f", kod, time.time() - t0,
                  pl1["pay"], pl1["yanlilik"], pl2["ort"])
    pickle.dump(satir_kayit, open(os.path.join(t1_SCR, "satirlar.pkl"), "wb"))
    json.dump(C.ia_json_temiz(R), open(os.path.join(t1_SCR, "plasebo.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(C.ia_json_temiz(gizli), open(os.path.join(t1_SCR, "pl2_gercek_gizli.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return R


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def t1_kos(zorla: bool = False) -> Dict[str, Any]:
    t1_kapi()
    isaret = os.path.join(t1_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T1Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "pl2_gercek_gizli.json", "satirlar.pkl"):
        if not os.path.exists(os.path.join(t1_SCR, f)):
            raise T1Hata(f"önce `plasebo` komutu ({f} yok)")
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = t1_panel(); tab = _tablo_oku()
    satir = pickle.load(open(os.path.join(t1_SCR, "satirlar.pkl"), "rb"))
    PLJ = json.load(open(os.path.join(t1_SCR, "plasebo.json"), encoding="utf-8"))
    GZ = json.load(open(os.path.join(t1_SCR, "pl2_gercek_gizli.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(t1_SCR, "olay_ozet.json"), encoding="utf-8"))
    sonuc: Dict[str, Any] = {"surum": "iz_ara_t1 1.0", "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "h": t1_H, "anlamli": t1_ANLAMLI, "hipotez": []}
    for kod, h in t1_HIP.items():
        s = satir[kod]
        C.ia_csv_yaz(s, os.path.join(t1_SCR, f"olay_{kod}.csv"))
        ist = C.ia_karar_istatistigi(s, yon=h["yon"])
        pl1 = PLJ[kod]["pl1"]
        pl2 = dict(PLJ[kod]["pl2"]); pl2.update(GZ[kod])
        karar = C.ia_oneri_karar(ist, pl1, pl2, anlamli=t1_ANLAMLI, min_n=100)
        doz = C.ia_doz(s, h["doz"]) if h["doz"] else {"doz": None, "rho": None, "p": None, "n": 0,
                                                       "not": "UYGULANMAZ (iş tanımında doz yok)"}
        ol = tab[kod]["tekil"][["sembol", "t"]]
        haric = tab[kod]["ham"][["sembol", "t"]]
        ot = C.ia_olasilik(ol, esik=h["esik"], ufuk=250, haric=haric, P=P)
        # bilgi kolu B (DV20 >= 5 M$)
        sB = C.ia_satirlar(tab[kod]["tekil"][["sembol", "t"]], h=t1_H, esik=C.IA_ESIK_B, haric=haric, P=P)
        iB = C.ia_karar_istatistigi(sB, yon=h["yon"]) if len(sB) else {"n": 0}
        # bilgi: medyan / doz alt grupları
        alt_grup = {}
        if kod == "E2":
            for k in (1, 2):
                m = s["kacinci"] == k
                if m.sum() >= 10:
                    ii = C.ia_karar_istatistigi(s[m], yon=h["yon"])
                    alt_grup[f"kacinci_{k}"] = {x: ii.get(x) for x in ("n", "fark_ort", "ci_alt", "ci_ust", "fark_medyan",
                                                                       "sira_ort")}
        if kod == "E3":
            for k in ("ilk", "ara_sonrasi"):
                m = s["tur"] == k
                if m.sum() >= 10:
                    ii = C.ia_karar_istatistigi(s[m], yon=h["yon"])
                    alt_grup[f"tur_{k}"] = {x: ii.get(x) for x in ("n", "fark_ort", "ci_alt", "ci_ust", "fark_medyan",
                                                                   "sira_ort")}
        kayit = {
            "kod": kod, "ad": h["ad"], "yon": h["yon"], "esik_dv20": h["esik"], "n": ist["n"],
            "ham_olay": OZ["hipotez"][kod]["ham"], "tekil_olay": OZ["hipotez"][kod]["tekil"],
            "sayim": PLJ[kod]["sayim"], "hucre_sayilari": ist.get("hucre_sayilari"),
            "fark_ort": ist.get("fark_ort"), "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"),
            "ci_ust": ist.get("ci_ust"), "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"),
            "sira_ort": ist.get("sira_ort"), "ilk10_pay": ist.get("ilk10_pay"),
            "ilk10_haric_ort": ist.get("ilk10_haric_ort"), "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"),
            "hucreler": ist.get("hucreler"), "ters_hucre": ist.get("ters_hucre"),
            "sicrama_olay": ist.get("sicrama_olay"), "sicrama_haric": ist.get("sicrama_haric"),
            "pl1": pl1, "pl2": {"ort": pl2["ort"], "gercek_eksi_pl2": pl2["gercek_eksi_pl2"], "alt": pl2["alt"],
                                "ust": pl2["ust"], "p": pl2["p"], "pay_ayni_sirket": pl2["pay_ayni_sirket"],
                                "yanlilik_ayni_sirket": pl2["yanlilik_ayni_sirket"], "olay_pl2_yok": pl2["olay_pl2_yok"]},
            "doz_rho": doz.get("rho"), "doz": doz, "mutlak": ist.get("mutlak"),
            "olasilik": ot, "alt_grup": alt_grup,
            "B_kolu": {x: iB.get(x) for x in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort")},
            "oneri_karar": karar["karar"], "oneri_neden": karar["neden"],
        }
        sonuc["hipotez"].append(kayit)
        _log.info("%s n %d fark %.4f [%.4f; %.4f] karar %s", kod, ist["n"], ist["fark_ort"], ist["ci_alt"],
                  ist["ci_ust"], karar["karar"])
    json.dump(C.ia_json_temiz(sonuc), open(t1_SONUC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sonuc


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t1_dogrula() -> Dict[str, Any]:
    S = json.load(open(t1_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    R: Dict[str, Any] = {}
    for h in S["hipotez"]:
        kod = h["kod"]
        d = pd.read_csv(os.path.join(t1_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in ("2013-17", "2018-22", "2023-26"):
            m = hucre == ad
            yeni = float((d.loc[m, "r"] - d.loc[m, "es_ort"]).mean()) if m.sum() else None
            eski = h["hucreler"].get(ad, {}).get("fark_ort")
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
                       "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9,
                       "giris_ham": giris, "giris_csv": float(x["giris"])})
        # eş ortalaması: 2 olay, eş adayları cetvelin yalnız-t aday listesinden, getiri HAM fiyat dosyasından
        tab = _tablo_oku()
        haric = tab[kod]["ham"][["sembol", "t"]]
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=h["esik_dv20"], haric=haric)
            rs = []
            for s in ad["aday_k3"]:
                if s in t1_DISLA:
                    continue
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
                if (np.log(ac / ac.shift(1)).dropna() > np.log(3.0)).any():   # sıçrama penceresi (cetvel kuralı)
                    continue
                rs.append(float(ac.iloc[-1]) / gi - 1.0)
            es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs), "es_n_csv": int(x["es_n"]),
                            "es_ort_ham": float(np.mean(rs)) if rs else None, "es_ort_csv": float(x["es_ort"])})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["fark"].mean()),
                  "ortalama_json": h["fark_ort"]}
    json.dump(C.ia_json_temiz(R), open(os.path.join(t1_SCR, "dogrula.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t1(_once=_CK_ONCE_T1, _dosya="iz_ara_t1.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T1", {})
    atla = ("_CK_ONCE_T1", "_CK_KAYIT_T1", "_cakisma_kontrol_t1", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations", "Any", "Dict",
           "List", "Optional", "Tuple", "C", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_t1()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama T1: şirket eylemleri")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": t1_olay, "test": t1_test, "plasebo": t1_plasebo, "kos": t1_kos, "dogrula": t1_dogrula}[a.komut]
        R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str))
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T1Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
