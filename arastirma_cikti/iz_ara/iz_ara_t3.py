# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1 — T3 TAKVİM VE DAVRANIŞ (iş tanımı arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md,
bölüm 3 T3).

Önek `t3_`. Ölçüm ortak cetvelle (iz_ara_cetvel.py 1.1, DEĞİŞTİRİLMEDEN; gereken yerde bu dosyada sarmalanarak) ve
ortak veriyle (IA_SCR/veri/sec_bildirim.parquet; ABD fiyat paneli; /tmp/veri/V_AVR.pkl yalnız okunur).
Uygulama ayrıntıları ölçümden önce IZ_ARA_T3_KONTROL.md'de (W1-W4, P1-a .. P4-e, S-a .. S-c) sabitlendi.

  P1 BİLANÇO HAFTASI PRİMİ   [yukarı]   E* = önceki yılın bilanço günü + 252; giriş E*-5 açılış, çıkış E*+1 kapanış.
  P2 VERGİ SATIŞI DÖNÜŞÜ     [yukarı]   15 Aralık sonrası ilk gün, YTD en düşük onda bir; çıkış Ocak sonu;
                                        KARAR = Aralık farkı - öteki 11 ayın (son 250 gün) farkı, yıl kümeli.
  P3 YENİ KOTE GENÇLİĞİ      [kaçınma]  ilk bardan 100 gün sonra, 60 gün; SPAC ayıklaması.
  P4 AYNI AY MEVSİMSELLİĞİ   [yukarı]   aynı takvim ayının geçmiş ortalaması; OYN içinde üst - alt beşte bir;
                                        ABD + Avrupa birlikte, ay kümeli.

SIRA (değişmez): kontrol kapısı -> olay -> test -> plasebo -> kos (bir kez) -> dogrula.
Komutlar:  python -I iz_ara_t3.py olay | test | plasebo | kos | dogrula
"""
from __future__ import annotations

_CK_ONCE_T3 = {k: id(v) for k, v in globals().items()}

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

t3_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
t3_REPO = os.path.abspath(os.path.join(t3_DIZIN, "..", ".."))
if t3_DIZIN not in sys.path:
    sys.path.insert(0, t3_DIZIN)
import iz_ara_cetvel as C  # noqa: E402

t3_SCR = os.path.join(C.IA_SCR, "t3")
t3_VERI = os.path.join(C.IA_SCR, "veri")
t3_AVR = "/tmp/veri/V_AVR.pkl"
t3_KONTROL = os.path.join(t3_DIZIN, "IZ_ARA_T3_KONTROL.md")
t3_SONUC = os.path.join(t3_DIZIN, "iz_ara_t3_sonuc.json")
t3_ESIK = C.IA_ESIK_L
t3_P1_ARA = 20          # P1-a: ardışık 2.02 en az 20 işlem günü
t3_P1_KAYMA = 252       # P1-b
t3_P1_GECMIS = 4        # P1-b
t3_P1_PL_UZAK = 20      # P1-e
t3_P3_GUN = 100         # P3-c
t3_P3_BASLA = pd.Timestamp("2013-07-01")
t3_H = 60
t3_TEKRAR = 200

t3_HIP: Dict[str, Dict[str, Any]] = {
    "P1": {"ad": "BİLANÇO HAFTASI PRİMİ", "yon": "yukari", "anlamli": 0.005},
    "P2": {"ad": "VERGİ SATIŞI DÖNÜŞÜ", "yon": "yukari", "anlamli": 0.05},
    "P3": {"ad": "YENİ KOTE GENÇLİĞİ", "yon": "kacinma", "anlamli": 0.05},
    "P4": {"ad": "AYNI AY MEVSİMSELLİĞİ", "yon": "yukari", "anlamli": 0.005},
}

_log = logging.getLogger("iz_ara_t3")
if not _log.handlers:
    _h3 = logging.StreamHandler(sys.stderr)
    _h3.setFormatter(logging.Formatter("%(asctime)s t3 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h3)
    _log.setLevel(logging.INFO)


class T3Hata(RuntimeError):
    """T3 ölçüm hatası."""


# ------------------------------------------------------------------ KAPI / YARDIMCI
def t3_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if t3_REPO not in sys.path:
        sys.path.insert(0, t3_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(t3_KONTROL)


def _jyaz(obj: Any, ad: str) -> str:
    os.makedirs(t3_SCR, exist_ok=True)
    yol = os.path.join(t3_SCR, ad)
    json.dump(C.ia_json_temiz(obj), open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return yol


def _jok(ad: str) -> Any:
    yol = os.path.join(t3_SCR, ad)
    if not os.path.exists(yol):
        raise T3Hata(f"{ad} yok (önceki adım koşulmadı)")
    return json.load(open(yol, encoding="utf-8"))


def _pk_yaz(obj: Any, ad: str) -> None:
    os.makedirs(t3_SCR, exist_ok=True)
    pickle.dump(obj, open(os.path.join(t3_SCR, ad), "wb"))


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(t3_SCR, ad)
    if not os.path.exists(yol):
        raise T3Hata(f"{ad} yok (önceki adım koşulmadı)")
    return pickle.load(open(yol, "rb"))


def _madde_var(items: pd.Series, madde: str) -> np.ndarray:
    """Virgülle ayrılmış madde listesinde TAM madde (alt dize değil)."""
    return np.array([madde in [m.strip() for m in x.split(",")] for x in items], dtype=bool)


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


def _hucre_ad(t: pd.Series) -> np.ndarray:
    y = pd.to_datetime(t).dt.year.to_numpy()
    return np.select([y <= 2017, y <= 2022], ["2013-17", "2018-22"], "2023-26")


# ------------------------------------------------------------------ P1 OLAY KURUCU (yalnız bildirim; fiyat okumaz)
def t3_sec_202() -> pd.DataFrame:
    yol = os.path.join(t3_VERI, "sec_bildirim.parquet")
    if not os.path.exists(yol):
        raise T3Hata(f"sec_bildirim.parquet yok: {yol}")
    S = pd.read_parquet(yol, columns=["sembol", "cik", "form", "filingDate", "kabul_ny", "items", "accession",
                                      "karar_gunu"])
    S = S[S["form"] == "8-K"].copy()
    S["items"] = S["items"].fillna("").astype(str)
    S = S[_madde_var(S["items"], "2.02")]
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    return S.reset_index(drop=True)


def t3_p1_olay_kur(S: pd.DataFrame, tarih: pd.DatetimeIndex, jmap: Dict[str, int], son: int
                   ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """S: 8-K 2.02 satırları. Dönüş: olaylar (sembol, t, giris_gunu, cikis_gunu, D, E, ...), hariç E*' listesi
    (sembol, t = E*'), bütün gerçek 2.02 günleri (bilgi; sembol, satir), sayım. Fiyat girdisi YOK."""
    takv = tarih.to_numpy("datetime64[ns]")
    T = len(takv)
    S = S[S["sembol"].isin(jmap.keys()) & S["karar_gunu"].notna()].copy()
    row = np.searchsorted(takv, S["karar_gunu"].to_numpy("datetime64[ns]"), side="left")
    ic = row < T
    say: Dict[str, Any] = {"satir_202": int(len(S)), "takvim_disi": int((~ic).sum())}
    S = S[ic].copy(); row = row[ic]
    say["takvimde_degil"] = int((takv[row] != S["karar_gunu"].to_numpy("datetime64[ns]")).sum())
    S["satir"] = row.astype(np.int64)
    S = S.sort_values(["sembol", "satir", "kabul_ny", "accession"], kind="mergesort")
    gercek = S[["sembol", "satir"]].drop_duplicates().reset_index(drop=True)
    ol_rows: List[Tuple] = []; har_rows: List[Tuple[str, int]] = []
    tut_say = 0; atilan_yakin = 0; az_gecmis = 0; kesik_asan = 0; takvim_sonu = 0
    for s, g in S.groupby("sembol", sort=True):
        g = g.drop_duplicates("satir", keep="first")
        rr = g["satir"].to_numpy(np.int64); acc = g["accession"].to_numpy(); cik = g["cik"].to_numpy()
        kept: List[int] = []; kacc: List[str] = []; kcik: List[int] = []
        for r, a, c in zip(rr, acc, cik):
            if not kept or r - kept[-1] >= t3_P1_ARA:
                kept.append(int(r)); kacc.append(str(a)); kcik.append(int(c))
            else:
                atilan_yakin += 1
        tut_say += len(kept)
        ka = np.array(kept, dtype=np.int64)
        for r, a, c in zip(kept, kacc, kcik):
            E = r + t3_P1_KAYMA
            if E > T - 1:
                takvim_sonu += 1
                continue
            har_rows.append((s, E))
            t = E - 6
            n_gecmis = int(np.searchsorted(ka, t, side="right"))
            if n_gecmis < t3_P1_GECMIS:
                az_gecmis += 1
                continue
            if E + 1 > son:
                kesik_asan += 1
                continue
            ol_rows.append((s, t, E - 5, E + 1, r, E, n_gecmis, a, c))
    say.update({"tekil_gun_202": int(len(gercek)), "yakin_atilan_202": atilan_yakin, "tutulan_202": tut_say,
                "E_takvim_sonu": takvim_sonu, "az_gecmis": az_gecmis, "kesik_asan": kesik_asan})
    O = pd.DataFrame(ol_rows, columns=["sembol", "satir_t", "satir_g", "satir_c", "satir_D", "satir_E", "n_gecmis",
                                       "accession_D", "cik"])
    O["t"] = tarih[O["satir_t"].to_numpy()]; O["giris_gunu"] = tarih[O["satir_g"].to_numpy()]
    O["cikis_gunu"] = tarih[O["satir_c"].to_numpy()]; O["D"] = tarih[O["satir_D"].to_numpy()]
    O["E"] = tarih[O["satir_E"].to_numpy()]
    O = O.sort_values(["sembol", "satir_t"], kind="mergesort").reset_index(drop=True)
    Hr = pd.DataFrame(har_rows, columns=["sembol", "satir_E"])
    Hr["t"] = tarih[Hr["satir_E"].to_numpy()]
    say["olay"] = int(len(O)); say["haric_E"] = int(len(Hr))
    return O, Hr, gercek, say


def t3_p1_gercek_bilgi(O: pd.DataFrame, gercek: pd.DataFrame) -> Dict[str, Any]:
    """P1-f (yalnız rapor): gerçek 2.02 günü E* +-3 içinde / pencere [E*-5, E*+1] içinde olan olay payı."""
    g = {s: np.sort(x["satir"].to_numpy()) for s, x in gercek.groupby("sembol")}
    pm3 = np.zeros(len(O), bool); pen = np.zeros(len(O), bool)
    for k, (s, E) in enumerate(zip(O["sembol"].to_numpy(), O["satir_E"].to_numpy())):
        a = g.get(s)
        if a is None:
            continue
        pm3[k] = bool(((a >= E - 3) & (a <= E + 3)).any())
        pen[k] = bool(((a >= E - 5) & (a <= E + 1)).any())
    return {"n": int(len(O)), "gercek_Epm3_pay": float(pm3.mean()) if len(O) else None,
            "gercek_pencerede_pay": float(pen.mean()) if len(O) else None}


# ------------------------------------------------------------------ P2 OLAY KURUCU
def t3_ilk_sonra(tarih: pd.DatetimeIndex, yil: int, ay: int, gun: int) -> int:
    """yil-ay-gun tarihinden SONRAKİ ilk işlem günü satırı (yoksa -1)."""
    k = int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(pd.Timestamp(yil, ay, gun)),
                            side="right"))
    return k if k < len(tarih) else -1


def t3_ilk_veya_sonra(tarih: pd.DatetimeIndex, ts: pd.Timestamp) -> int:
    k = int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(ts), side="left"))
    return k if k < len(tarih) else -1


def t3_ay_son(tarih: pd.DatetimeIndex, yil: int, ay: int) -> int:
    """yil-ay ayının son işlem günü satırı (yoksa -1)."""
    bas = pd.Timestamp(yil, ay, 1)
    son = bas + pd.offsets.MonthEnd(0)
    tt = tarih.to_numpy("datetime64[ns]")
    k = int(np.searchsorted(tt, np.datetime64(son), side="right")) - 1
    return k if k >= 0 and tarih[k] >= bas else -1


def t3_sinyal_ytd(ACf: np.ndarray, AO: np.ndarray, gec: np.ndarray, t: int, r0: int) -> np.ndarray:
    """AC[t] / AO[r0] - 1 (r0 barı geçerli olmalı). Yalnız satır <= t okunur (r0 <= t)."""
    if r0 > t:
        raise T3Hata("r0 > t")
    with np.errstate(invalid="ignore", divide="ignore"):
        s = ACf[t] / AO[r0] - 1.0
    return np.where(gec[r0] & np.isfinite(s), s, np.nan)


def t3_sinyal_250(ACf: np.ndarray, t: int, geri: int = 250) -> np.ndarray:
    if t - geri < 0:
        return np.full(ACf.shape[1], np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        s = ACf[t] / ACf[t - geri] - 1.0
    return np.where(np.isfinite(s), s, np.nan)


def t3_onda_bir(ev_row: np.ndarray, sig: np.ndarray) -> Tuple[np.ndarray, np.ndarray, int]:
    """L evreninde sinyali tanımlı hisseler içinde en düşük onda bir (sıra / n < 0,10; eşitlikte sütun sırası).
    Dönüş: olay sütunları, hariç (olay + evrende sinyali tanımsız) sütunları, sıralanan sayı."""
    tanim = ev_row & np.isfinite(sig)
    idx = np.nonzero(tanim)[0]
    n = len(idx)
    if n == 0:
        return np.array([], np.int64), np.nonzero(ev_row)[0], 0
    o = np.argsort(sig[idx], kind="stable")
    rk = np.empty(n, np.int64); rk[o] = np.arange(n)
    olay = idx[(rk * 10) < n]                   # floor(rk*10/n) == 0
    tanimsiz = np.nonzero(ev_row & ~np.isfinite(sig))[0]
    return olay, np.union1d(olay, tanimsiz), n


def t3_p2_kur(P: Dict[str, Any], K: Dict[str, np.ndarray], yillar: List[int], olay_ay: int, olay_gun: int,
              cikis_ay_ofs: int, cikis_ay: int, plasebo_aylar: List[int], plasebo_gun: int,
              ytd_bas: Any) -> Dict[str, Any]:
    """P2 / İngiltere kolu olay ve takvim plasebosu tabloları (getiri okunmaz).
    ytd_bas(yil) -> sinyal başlangıç tarihi (yılbaşı / vergi yılı başı); çıkış = (yil + cikis_ay_ofs, cikis_ay) son günü.
    Plasebo ayları: aynı yılın verilen ayları, ayın plasebo_gun'ünden sonraki ilk gün, son 250 gün sinyali,
    pencere uzunluğu = o yılın olay penceresi."""
    tarih = P["tarih"]; son = _son_satir(P); sem = P["sem"]
    ACf, AO, gec = P["ACf"], P["AO"], P["gec"]
    olay_s, haric_s, pl_s, pl_haric_s = [], [], [], []
    say: Dict[str, Any] = {"yil": {}}
    for y in yillar:
        t = t3_ilk_sonra(tarih, y, olay_ay, olay_gun)
        c = t3_ay_son(tarih, y + cikis_ay_ofs, cikis_ay)
        r0 = t3_ilk_veya_sonra(tarih, ytd_bas(y))
        ys: Dict[str, Any] = {}
        if t < 0 or c < 0 or c > son or r0 < 0 or r0 > t:
            ys["olay"] = "pencere yok / kesik"
            say["yil"][str(y)] = ys
            continue
        uz = c - t                                # giriş t+1 .. çıkış c: uz işlem günü
        sig = t3_sinyal_ytd(ACf, AO, gec, t, r0)
        ol, har, n = t3_onda_bir(K["ev"][t], sig)
        ys.update({"t": str(tarih[t].date()), "giris": str(tarih[t + 1].date()), "cikis": str(tarih[c].date()),
                   "pencere_gun": int(uz), "ytd_bas": str(tarih[r0].date()), "siralanan": n, "olay": int(len(ol))})
        for j in ol:
            olay_s.append((sem[j], tarih[t], tarih[t + 1], tarih[c], y, olay_ay, float(sig[j])))
        for j in har:
            haric_s.append((sem[j], tarih[t]))
        plas: Dict[str, Any] = {}
        for m in plasebo_aylar:
            tm = t3_ilk_sonra(tarih, y, m, plasebo_gun)
            if tm < 0 or tm + uz > son or tm - 250 < 0:
                plas[str(m)] = None
                continue
            sg = t3_sinyal_250(ACf, tm)
            o2, h2, n2 = t3_onda_bir(K["ev"][tm], sg)
            if n2 == 0:
                plas[str(m)] = None
                continue
            plas[str(m)] = int(len(o2))
            for j in o2:
                pl_s.append((sem[j], tarih[tm], tarih[tm + 1], tarih[tm + uz], y, m, float(sg[j])))
            for j in h2:
                pl_haric_s.append((sem[j], tarih[tm]))
        ys["plasebo_ay_olay"] = plas
        say["yil"][str(y)] = ys
    cols = ["sembol", "t", "giris_gunu", "cikis_gunu", "yil", "ay", "sinyal"]
    return {"olay": pd.DataFrame(olay_s, columns=cols), "haric": pd.DataFrame(haric_s, columns=["sembol", "t"]),
            "plasebo": pd.DataFrame(pl_s, columns=cols), "plasebo_haric": pd.DataFrame(pl_haric_s,
                                                                                         columns=["sembol", "t"]),
            "sayim": say}


def _ytd_abd(y: int) -> pd.Timestamp:
    return pd.Timestamp(y, 1, 1)


def _ytd_uk(y: int) -> pd.Timestamp:
    return pd.Timestamp(y - 1, 4, 6)


# ------------------------------------------------------------------ P3 OLAY KURUCU
def t3_spac_mi(df60: pd.DataFrame) -> Tuple[bool, bool]:
    """P3-b. df60: ilk 60 satır (Open, High, Low, Close, Volume). Dönüş: (karar okuması: geçerli barların HEPSİ
    9,50-10,50 ve boy ortancası < %0,5; bilgi okuması: kapanış ORTANCASI 9,50-10,50 ve boy ortancası < %0,5)."""
    v = df60[(df60["Volume"] > 0) & (df60["High"] > df60["Low"]) & df60["Close"].notna()]
    if len(v) == 0:
        return False, False
    cl = v["Close"].to_numpy(float)
    boy = float(np.median((v["High"] - v["Low"]).to_numpy(float) / cl))
    hepsi = bool(((cl >= 9.50) & (cl <= 10.50)).all())
    ort = float(np.median(cl))
    return (hepsi and boy < 0.005), ((9.50 <= ort <= 10.50) and boy < 0.005)


def t3_p3_olay_kur(veri: Dict[str, pd.DataFrame], tarih: pd.DatetimeIndex, son: int, kes: Optional[int] = None
                   ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """P3 olayları (getiri okunmaz). kes: test için her sembolün verisi f + kes satırında kesilir."""
    takv = tarih.to_numpy("datetime64[ns]")
    sat: List[Tuple] = []
    say = {"aday": 0, "spac_atilan": 0, "spac_bilgi_ortanca_okuma": 0, "kesik_asan": 0, "takvim_disi": 0}
    for s in sorted(veri.keys()):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")]
        dolu = df.index[df["Close"].notna()]
        if len(dolu) == 0:
            continue
        ilk = pd.Timestamp(dolu[0])
        if ilk <= t3_P3_BASLA:
            continue
        f = int(np.searchsorted(takv, np.datetime64(ilk), side="left"))
        if f >= len(takv) or takv[f] != np.datetime64(ilk):
            say["takvim_disi"] += 1
            continue
        say["aday"] += 1
        d = df.reindex(tarih[f:min(f + (kes if kes is not None else 10 ** 6), len(tarih))])
        d60 = d.iloc[:60]
        sp, sp2 = t3_spac_mi(d60)
        if sp2:
            say["spac_bilgi_ortanca_okuma"] += 1
        if sp:
            say["spac_atilan"] += 1
            continue
        t = f + t3_P3_GUN
        if t + t3_H > son:
            say["kesik_asan"] += 1
            continue
        sat.append((s, tarih[t], tarih[f], f, t))
    O = pd.DataFrame(sat, columns=["sembol", "t", "ilk_gun", "satir_f", "satir_t"])
    say["olay"] = int(len(O))
    return O, say


def t3_p3_panel(P: Dict[str, Any], O: pd.DataFrame, esik: float, ofs: int = 0) -> Tuple[Dict[str, Any], Dict]:
    """P3-d sarmalama: panel kopyası (ayrı kimlik) + kopya için kova sözlüğü. Olay hücresi (sembol, satir_t + ofs)
    için yalnız 120 geçerli bar şartı aranmaz; DV20 >= esik, OYN60 / MOM60 / AC tanımlı şartları aynen; kova kodu
    o günün L evreni kesim noktalarıyla (L'deki öteki hisselerin kovası DEĞİŞMEZ)."""
    K = C.ia_kova(P, esik)
    Q = dict(P)
    Q["ad"] = f"ABD_P3_{ofs}"
    Q["_kimlik"] = f"ABD_P3_{ofs}#t3"
    ev = K["ev"].copy(); k1 = K["k1"].copy(); k2 = K["k2"].copy(); k3 = K["k3"].copy()
    eklenen = 0; zaten = 0; sartsiz = 0
    for s, t in zip(O["sembol"].to_numpy(), (O["satir_t"].to_numpy() + ofs)):
        j = P["j"][s]; i = int(t)
        if i >= len(P["tarih"]):
            continue
        if ev[i, j]:
            zaten += 1
            continue
        x_o, x_m, x_d = P["oyn60"][i, j], P["mom60"][i, j], P["dv20"][i, j]
        if not (np.isfinite(x_o) and np.isfinite(x_m) and np.isfinite(P["ACf"][i, j]) and np.isfinite(x_d)
                and x_d >= esik):
            sartsiz += 1
            continue
        L = K["ev"][i]
        cols = np.nonzero(L)[0]
        n = len(cols)
        if n == 0:
            sartsiz += 1
            continue

        def dil(X, x, k):
            v = X[i, cols]
            r = int((v < x).sum() + ((v == x) & (cols < j)).sum())
            return min(int(np.floor(r * k / n)), k - 1)
        qo, qm, ql = dil(P["oyn60"], x_o, 5), dil(P["mom60"], x_m, 3), dil(P["dv20"], x_d, 2)
        ev[i, j] = True; k1[i, j] = qo; k2[i, j] = qo * 3 + qm; k3[i, j] = qo * 6 + qm * 2 + ql
        eklenen += 1
    Kq = {"ev": ev, "k1": k1, "k2": k2, "k3": k3, "esik": np.array(esik)}
    C._IA_BELLEK[f"kova:{Q['_kimlik']}:{int(esik)}"] = Kq
    return Q, {"eklenen": eklenen, "zaten_evrende": zaten, "sart_saglamayan": sartsiz}


# ------------------------------------------------------------------ P4 SİNYAL
def t3_aylik(P: Dict[str, Any], esik: float, mod: str = "yukari") -> Dict[str, Any]:
    """Cetvel aylık paneli + P4-a sıçrama sarmalaması (ay içinde x3 artış günü olan hisse-ay NaN)."""
    A = C.ia_aylik_panel(P, esik=esik)
    tar = P["tarih"]
    s = pd.Series(np.arange(len(tar)), index=tar)
    per = tar.to_period("M")
    ilk = s.groupby(per).min(); sonu = s.groupby(per).max()
    aylar = A["getiri"].index
    a_ = np.array([int(ilk[pd.Period(d, "M")]) for d in aylar])
    b_ = np.array([int(sonu[pd.Period(d, "M")]) for d in aylar])
    G = A["getiri"].to_numpy(float).copy()
    cs = C.ia_sicrama_cs(P, mod)
    atilan = 0
    if cs is not None:
        sic = (cs[b_] - cs[a_ - 1]) > 0
        atilan = int((sic & np.isfinite(G)).sum())
        G[sic] = np.nan
    A["getiri_ham"] = A["getiri"]
    A["getiri"] = pd.DataFrame(G, index=aylar, columns=A["getiri"].columns)
    A["sicrama_atilan"] = atilan
    return A


def t3_mevsim_sinyal(G: np.ndarray, d: int, n_max: int = 5, n_min: int = 3) -> np.ndarray:
    """Ay satırı k için: satır k-d, k-d-12, ..., (n_max oluşum) getirilerinin NaN-dışı ortalaması; en az n_min.
    d = 12: aynı takvim ayı (y-1..y-5); d = 1..11: başka takvim ayının karar gününden önce tamamlanmış son oluşumları.
    Satırlar ardışık takvim aylarıdır. Yalnız k'den önceki satırlar okunur."""
    M, N = G.shape
    out = np.full((M, N), np.nan)
    for k in range(M):
        idx = [k - d - 12 * q for q in range(n_max)]
        idx = [x for x in idx if x >= 0]
        if not idx:
            continue
        X = G[idx]
        c = np.isfinite(X).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            m = np.nansum(X, 0) / c
        out[k] = np.where(c >= n_min, m, np.nan)
    return out


def t3_aylik_ardisik_mi(idx: pd.DatetimeIndex) -> bool:
    p = idx.to_period("M")
    return bool(len(p) < 2 or ((p[1:] - p[:-1]).map(lambda x: x.n) == 1).all())


def t3_kesit_ayrinti(sinyal: pd.DataFrame, getiri: pd.DataFrame, oyn: pd.DataFrame, evren: pd.DataFrame,
                     n_dilim: int = 5, min_hisse: int = 10) -> pd.DataFrame:
    """Bilgi (mutlak sayılar ve K11): cetvel ia_aylik_kesit ile aynı kural, ayrıca üst ve alt dilimin ortalama
    getirisi (OYN dilimlerinin ortalaması)."""
    ortak = sinyal.index.intersection(getiri.index)
    sut = sinyal.columns.intersection(getiri.columns)
    satir = []
    for d in ortak:
        x = sinyal.loc[d, sut].to_numpy(float); y = getiri.loc[d, sut].to_numpy(float)
        o = oyn.loc[d, sut].to_numpy(); ev = evren.loc[d, sut].to_numpy(bool)
        ok = ev & np.isfinite(x) & np.isfinite(y) & (o >= 0)
        ust, alt, fk = [], [], []
        for q in range(5):
            m = ok & (o == q)
            if m.sum() < min_hisse:
                continue
            xs, ys = x[m], y[m]
            rk = np.argsort(np.argsort(xs, kind="stable"), kind="stable")
            dl = np.floor(rk * n_dilim / len(xs)).astype(int)
            ust.append(ys[dl == n_dilim - 1].mean()); alt.append(ys[dl == 0].mean())
            fk.append(ust[-1] - alt[-1])
        if fk:
            satir.append({"tarih": d, "fark": float(np.mean(fk)), "ust": float(np.mean(ust)),
                          "alt": float(np.mean(alt))})
    return pd.DataFrame(satir)


def t3_p4_hazirla(P: Dict[str, Any], esik: float, pazar: str, mod: str = "yukari") -> Dict[str, Any]:
    """Bir pazarın aylık paneli ve d = 1..12 sinyalleri (getiri dizisi sonucu OKUNMAZ; yalnız sinyal kurulur)."""
    A = t3_aylik(P, esik, mod)
    G = A["getiri"]
    if not t3_aylik_ardisik_mi(G.index):
        raise T3Hata(f"{pazar}: aylık satırlar ardışık değil")
    Gv = G.to_numpy(float)
    S = {d: pd.DataFrame(t3_mevsim_sinyal(Gv, d), index=G.index, columns=G.columns) for d in range(1, 13)}
    return {"A": A, "S": S, "pazar": pazar}


def t3_p4_seri(H: Dict[str, Any], d: int) -> pd.DataFrame:
    A = H["A"]
    s = C.ia_aylik_kesit(H["S"][d], A["getiri"], A["oyn"], A["evren"], pazar=H["pazar"])
    return s


# ------------------------------------------------------------------ PANELLER
def t3_avr_panel(sadece_uk: bool = False) -> Dict[str, Any]:
    if not os.path.exists(t3_AVR):
        raise T3Hata(f"V_AVR yok: {t3_AVR}")
    d = pickle.load(open(t3_AVR, "rb"))
    if sadece_uk:
        d = {k: v for k, v in d.items() if k.endswith(".L")}
    P = C.ia_panel_kur(d, ad="UK" if sadece_uk else "AVR")
    return P


def t3_birim_bilgi(P: Dict[str, Any]) -> Dict[str, Any]:
    A = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.log(A[1:] / A[:-1])
    lr = np.nan_to_num(lr)
    return {"yukari_x3_gun": int((lr > np.log(3)).sum()), "asagi_3_gun": int((lr < -np.log(3)).sum()),
            "x50_iki_yon_gun": int((np.abs(lr) > np.log(50)).sum()),
            "sembol_x3": int(((np.abs(lr) > np.log(3)).sum(0) > 0).sum())}


# ------------------------------------------------------------------ KOMUT: olay (getiri okunmaz)
def t3_olay() -> Dict[str, Any]:
    t3_kapi()
    os.makedirs(t3_SCR, exist_ok=True)
    P = C.ia_panel_yukle(); son = _son_satir(P); T = len(P["tarih"])
    K = C.ia_kova(P, t3_ESIK)
    OZ: Dict[str, Any] = {}
    # P1
    S = t3_sec_202()
    O1, H1, G1, s1 = t3_p1_olay_kur(S, P["tarih"], P["j"], son)
    j1 = O1["sembol"].map(P["j"]).to_numpy(np.int64); r1 = O1["satir_t"].to_numpy(np.int64)
    ev1 = K["ev"][r1, j1]; gg1 = ev1 & P["gec"][r1 + 1, j1]
    O1 = O1.assign(hucre=_hucre_ad(O1["giris_gunu"]), evrende=ev1, giris_gecerli=gg1)
    # yılda 2.02 sayısı dağılımı (bilgi; P1-a sonrası tutulan)
    yil_say = O1.groupby([O1["sembol"], O1["E"].dt.year]).size()
    s1["hisse_yil_olay_dagilim"] = {str(k): int(v) for k, v in yil_say.value_counts().sort_index().items()}
    s1["hucre"] = {h: {"olay": int((O1["hucre"] == h).sum()),
                       "evren_giris_gecerli": int(((O1["hucre"] == h) & O1["giris_gecerli"]).sum())}
                   for h in ("2013-17", "2018-22", "2023-26")}
    s1["evren_giris_gecerli"] = int(gg1.sum()); s1["sembol"] = int(O1["sembol"].nunique())
    s1["gercek_bilgi"] = "kos adımında (yalnız rapor)"
    OZ["P1"] = s1
    # P2 (ABD) ve İngiltere kolu
    yillar = list(range(2013, 2026))
    T2 = t3_p2_kur(P, K, yillar, 12, 15, 1, 1, list(range(1, 12)), 15, _ytd_abd)
    j2 = T2["olay"]["sembol"].map(P["j"]).to_numpy(np.int64)
    r2 = np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), T2["olay"]["t"].to_numpy("datetime64[ns]"))
    gg2 = P["gec"][r2 + 1, j2]
    OZ["P2"] = {"yil": T2["sayim"]["yil"], "olay": int(len(T2["olay"])), "giris_gecerli": int(gg2.sum()),
                "plasebo_olay": int(len(T2["plasebo"])),
                "hucre": {h: int((_hucre_ad(T2["olay"]["giris_gunu"]) == h).sum())
                          for h in ("2013-17", "2018-22", "2023-26")}}
    PUK = t3_avr_panel(sadece_uk=True)
    KUK = C.ia_kova(PUK, t3_ESIK)
    TUK = t3_p2_kur(PUK, KUK, list(range(2016, 2027)), 3, 20, 0, 4, [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12], 20, _ytd_uk)
    OZ["P2_UK"] = {"yil": TUK["sayim"]["yil"], "olay": int(len(TUK["olay"])), "plasebo_olay": int(len(TUK["plasebo"])),
                   "sembol": len(PUK["sem"]), "gun": len(PUK["tarih"]), "birim": t3_birim_bilgi(PUK),
                   "evren_ortanca": int(np.median(KUK["ev"].sum(1)))}
    # P3
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    O3, s3 = t3_p3_olay_kur(veri, P["tarih"], son)
    Q3, ek3 = t3_p3_panel(P, O3, t3_ESIK)
    K3 = C.ia_kova(Q3, t3_ESIK)
    j3 = O3["sembol"].map(P["j"]).to_numpy(np.int64); r3 = O3["satir_t"].to_numpy(np.int64)
    ev3 = K3["ev"][r3, j3]; gg3 = ev3 & P["gec"][r3 + 1, j3]
    O3 = O3.assign(hucre=_hucre_ad(pd.Series(P["tarih"][r3 + 1])), evrende=ev3, giris_gecerli=gg3)
    s3.update({"uyarlama": ek3, "evren_giris_gecerli": int(gg3.sum()),
               "hucre": {h: {"olay": int((O3["hucre"] == h).sum()),
                             "evren_giris_gecerli": int(((O3["hucre"] == h) & O3["giris_gecerli"]).sum())}
                         for h in ("2013-17", "2018-22", "2023-26")},
               "ilk_gun_yil": {str(k): int(v) for k, v in O3["ilk_gun"].dt.year.value_counts().sort_index().items()}})
    # 190. gün bilgisi
    O3b = O3[["sembol", "satir_f"]].copy()
    O3b["satir_t"] = O3b["satir_f"] + 190
    O3b = O3b[O3b["satir_t"] + t3_H <= son].copy()
    O3b["t"] = P["tarih"][O3b["satir_t"].to_numpy()]
    s3["gun190_olay"] = int(len(O3b))
    OZ["P3"] = s3
    # P4
    PA = t3_avr_panel(sadece_uk=False)
    H4u = t3_p4_hazirla(P, t3_ESIK, "ABD"); H4a = t3_p4_hazirla(PA, t3_ESIK, "AVR")
    p4 = {}
    for H in (H4u, H4a):
        Sg = H["S"][12]; A = H["A"]
        tanim = (np.isfinite(Sg.to_numpy()) & A["evren"].to_numpy(bool)).sum(1)
        ay_ok = int((tanim >= 50).sum())
        p4[H["pazar"]] = {"ay": int(len(Sg)), "sinyalli_ay_(>=50_hisse)": ay_ok,
                          "ilk_sinyalli_ay": str(Sg.index[np.argmax(tanim >= 50)].date()) if ay_ok else None,
                          "evren_ortanca": int(np.median(A["evren"].to_numpy(bool).sum(1))),
                          "sinyal_evren_ortanca": int(np.median(tanim[tanim > 0])) if (tanim > 0).any() else 0,
                          "sicrama_atilan_hisse_ay": A["sicrama_atilan"]}
    p4["AVR_birim"] = t3_birim_bilgi(PA)
    OZ["P4"] = p4
    _pk_yaz({"P1": {"olay": O1, "haric": H1, "gercek": G1}, "P2": T2, "P2_UK": TUK, "P3": O3, "P3_190": O3b},
            "olay_tablolari.pkl")
    O1.to_csv(os.path.join(t3_SCR, "olay_tablo_P1.csv"), index=False)
    O3.to_csv(os.path.join(t3_SCR, "olay_tablo_P3.csv"), index=False)
    T2["olay"].to_csv(os.path.join(t3_SCR, "olay_tablo_P2.csv"), index=False)
    # K10: P1'den rastgele 3 olayın D bildirimi ham SEC önbelleğinden
    rng = np.random.default_rng(10)
    k10 = []
    for k in rng.choice(len(O1), size=3, replace=False):
        x = O1.iloc[int(k)]
        hm = _ham_bul(int(x["cik"]), str(x["accession_D"]))
        esit = None
        if hm is not None:
            kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
            ky = kab.normalize().tz_localize(None)
            takv = P["tarih"]
            kk = int(np.searchsorted(takv.to_numpy("datetime64[ns]"), np.datetime64(ky), side="left"))
            if not (kk < len(takv) and takv[kk] == ky and kab.hour < 16):
                kk = int(np.searchsorted(takv.to_numpy("datetime64[ns]"), np.datetime64(ky), side="right"))
            esit = (hm["form"] == "8-K" and "2.02" in [m.strip() for m in (hm["items"] or "").split(",")]
                    and takv[kk] == x["D"])
        k10.append({"sembol": x["sembol"], "D": str(x["D"].date()), "E": str(x["E"].date()),
                    "accession": x["accession_D"], "ham": hm, "esit": esit})
    OZ["P1_k10"] = k10
    OZ["P1_k10_esit"] = f"{sum(1 for x in k10 if x['esit'])} / {len(k10)}"
    _jyaz(OZ, "olay_ozet.json")
    return OZ


def _ham_bul(cik: int, accession: str) -> Optional[Dict[str, Any]]:
    d = os.path.join(t3_VERI, "sec_ham")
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


# ------------------------------------------------------------------ KOMUT: test (sentetik; gerçek olay getirisi okunmaz)
def _test_p1_yapay() -> Dict[str, Any]:
    tarih = pd.bdate_range("2013-01-02", periods=1400)
    jm = {"A": 0, "B": 1}
    # A: 2.02 satırları 10, 15 (yakın: atılır), 70, 130, 190, 250, 300; B: 10, 400
    sat = [("A", r) for r in (10, 15, 70, 130, 190, 250, 300)] + [("B", r) for r in (10, 400)]
    S = pd.DataFrame({"sembol": [s for s, _ in sat], "cik": [1 if s == "A" else 2 for s, _ in sat],
                      "form": "8-K", "items": "2.02,9.01",
                      "kabul_ny": [pd.Timestamp(tarih[r]).tz_localize("America/New_York") + pd.Timedelta(hours=10)
                                   for _, r in sat],
                      "accession": [f"x-{k}" for k in range(len(sat))],
                      "karar_gunu": [tarih[r] for _, r in sat], "filingDate": [tarih[r] for _, r in sat]})
    O, Hr, G, say = t3_p1_olay_kur(S, tarih, jm, len(tarih) - 1)
    # beklenen: A tutulan 10,70,130,190,250,300; her biri için t = r+246; kept <= t sayısı:
    kept = np.array([10, 70, 130, 190, 250, 300])
    bek = [(int(r + 246), int(np.searchsorted(kept, r + 246, side="right"))) for r in kept]
    bek = [("A", t, n) for t, n in bek if n >= 4]
    gor = [(s, int(t), int(n)) for s, t, n in zip(O["sembol"], O["satir_t"], O["n_gecmis"])]
    har_bek = sorted([("A", int(r + 252)) for r in kept] + [("B", 262), ("B", 652)])
    har_gor = sorted([(s, int(e)) for s, e in zip(Hr["sembol"], Hr["satir_E"])])
    ok = (gor == bek) and (har_gor == har_bek) and say["yakin_atilan_202"] == 1
    pen_ok = all((O["satir_g"] == O["satir_E"] - 5) & (O["satir_c"] == O["satir_E"] + 1))
    return {"gecti": bool(ok and pen_ok), "gorulen": gor, "beklenen": bek, "haric_gor": har_gor, "haric_bek": har_bek}


def _test_p2_yapay() -> Dict[str, Any]:
    rng = np.random.default_rng(3)
    tarih = pd.bdate_range("2013-01-02", "2015-03-31")
    veri = {}
    for k in range(40):
        lr = rng.normal(0.0002, 0.02, len(tarih))
        c = 20 * np.exp(np.cumsum(lr))
        o = c * np.exp(rng.normal(0, 0.003, len(tarih)))
        veri[f"S{k:02d}"] = pd.DataFrame({"Open": o, "High": np.maximum(o, c) * 1.01, "Low": np.minimum(o, c) * 0.99,
                                          "Close": c, "Adj Close": c, "Volume": 1e6}, index=tarih)
    P = C.ia_panel_kur(veri, ad="yapay_p2", kesik=None)
    K = C.ia_kova(P, 1.0)
    T2 = t3_p2_kur(P, K, [2013, 2014], 12, 15, 1, 1, [3], 15, _ytd_abd)
    ol = T2["olay"]
    ok = True; ayr = {}
    for y in (2013, 2014):
        t = pd.Timestamp(y, 12, 16)
        while t not in tarih:
            t += pd.Timedelta(days=1)
        r0 = tarih[tarih >= pd.Timestamp(y, 1, 1)][0]
        ytd = {s: veri[s].loc[t, "Close"] / veri[s].loc[r0, "Open"] - 1 for s in veri}
        bek = sorted(sorted(ytd, key=lambda s: (ytd[s], s))[:4])
        gor = sorted(ol.loc[ol["yil"] == y, "sembol"].tolist())
        cik = tarih[(tarih.year == y + 1) & (tarih.month == 1)][-1]
        g_t = ol.loc[ol["yil"] == y, "t"].unique()
        g_c = ol.loc[ol["yil"] == y, "cikis_gunu"].unique()
        e = (gor == bek) and len(g_t) == 1 and g_t[0] == t and len(g_c) == 1 and g_c[0] == cik
        ayr[str(y)] = {"gor": gor, "bek": bek, "t": str(t.date()), "cikis": str(cik.date()), "tuttu": bool(e)}
        ok &= bool(e)
    # 2014 Mart plasebosu: pencere uzunluğu = 2014 Aralık penceresi
    pl = T2["plasebo"]
    u = T2["sayim"]["yil"]["2014"]["pencere_gun"]
    pm = pl[pl["yil"] == 2014]
    tm = pm["t"].iloc[0]
    u_gor = int(np.searchsorted(tarih, pm["cikis_gunu"].iloc[0]) - np.searchsorted(tarih, tm))
    e2 = (u_gor == u) and tm == tarih[tarih > pd.Timestamp(2014, 3, 15)][0] and len(pm) == 4
    ayr["plasebo_2014_3"] = {"uzunluk": u_gor, "beklenen": u, "tuttu": bool(e2)}
    ok &= bool(e2)
    # 2013 plasebosu yok (250 gün geçmiş yok)
    e3 = T2["sayim"]["yil"]["2013"]["plasebo_ay_olay"]["3"] is None
    ayr["plasebo_2013_yok"] = bool(e3); ok &= bool(e3)
    return {"gecti": bool(ok), "ayrinti": ayr}


def _test_p3_yapay() -> Dict[str, Any]:
    ix = pd.bdate_range("2014-01-02", periods=70)
    def df(close, boy):
        c = np.asarray(close, float)
        return pd.DataFrame({"Open": c, "High": c * (1 + boy / 2), "Low": c * (1 - boy / 2), "Close": c,
                             "Volume": 1000.0}, index=ix)
    a = t3_spac_mi(df(np.full(70, 10.0), 0.002).iloc[:60])
    b = t3_spac_mi(df(np.full(70, 10.0), 0.02).iloc[:60])
    cc = np.full(70, 10.0); cc[5] = 10.60
    c = t3_spac_mi(df(cc, 0.002).iloc[:60])
    d = t3_spac_mi(df(np.full(70, 20.0), 0.002).iloc[:60])
    ok = a == (True, True) and b == (False, False) and c == (False, True) and d == (False, False)
    return {"gecti": bool(ok), "spac": a, "genis_boy": b, "bir_kapanis_disarida": c, "fiyat_20": d}


def _test_p4_yapay() -> Dict[str, Any]:
    G = np.full((30, 2), np.nan)
    G[:, 0] = np.arange(30) / 100.0
    G[[5, 17], 1] = 0.1; G[29 - 12, 1] = 0.3
    S = t3_mevsim_sinyal(G, 12)
    # satır 29 (sütun 0): satırlar 17, 5 -> 2 oluşum (< 3) -> NaN; satır 29 n_max: 17,5 => NaN
    # sütun 0, satır 29 ile d=12: idx 17,5 (q=0,1), -7.. yok -> 2 -> NaN
    e1 = np.isnan(S[29, 0])
    G2 = np.full((80, 1), np.nan); G2[[3, 15, 27, 39, 51, 63], 0] = [1, 2, 3, 4, 5, 6]
    S2 = t3_mevsim_sinyal(G2, 12)
    e2 = np.isclose(S2[75, 0], np.mean([2, 3, 4, 5, 6]))          # son 5: 63, 51, 39, 27, 15
    G2[51, 0] = np.nan; G2[39, 0] = np.nan
    S3 = t3_mevsim_sinyal(G2, 12)
    e3 = np.isclose(S3[75, 0], np.mean([2, 3, 6]))                # 3 dolu
    G2[27, 0] = np.nan
    e4 = np.isnan(t3_mevsim_sinyal(G2, 12)[75, 0])               # 2 dolu
    S5 = t3_mevsim_sinyal(G2, 3)                                  # satır 75: 72, 60, 48, 36, 24
    e5 = np.isnan(S5[75, 0])
    ok = bool(e1 and e2 and e3 and e4 and e5)
    return {"gecti": ok, "e": [bool(x) for x in (e1, e2, e3, e4, e5)]}


def t3_test() -> Dict[str, Any]:
    t3_kapi()
    R: Dict[str, Any] = {}
    # S-a bilinen cevap
    a = {"P1": _test_p1_yapay(), "P2": _test_p2_yapay(), "P3": _test_p3_yapay(), "P4": _test_p4_yapay()}
    R["a_bilinen_cevap"] = {"gecti": all(v["gecti"] for v in a.values()), "ayrinti": a}
    # S-b gelecek değişmezliği
    P = C.ia_panel_yukle(); son = _son_satir(P); tarih = P["tarih"]
    S = t3_sec_202()
    O, Hr, _, _ = t3_p1_olay_kur(S, tarih, P["j"], son)
    b: Dict[str, Any] = {}
    b_ok = True
    for kes in ("2016-06-30", "2020-03-16", "2024-11-29"):
        kt = pd.Timestamp(kes)
        kab = S["kabul_ny"].dt.tz_localize(None).dt.normalize()
        O2, H2, _, _ = t3_p1_olay_kur(S[kab <= kt], tarih, P["j"], son)
        cols = ["sembol", "satir_t", "satir_E", "n_gecmis", "accession_D"]
        A_ = O.loc[O["t"] <= kt, cols].reset_index(drop=True); B_ = O2.loc[O2["t"] <= kt, cols].reset_index(drop=True)
        Dk = int(np.searchsorted(tarih.to_numpy("datetime64[ns]"), np.datetime64(kt), side="right")) - 1
        ha = Hr.loc[Hr["satir_E"] - t3_P1_KAYMA <= Dk, ["sembol", "satir_E"]].sort_values(["sembol", "satir_E"]) \
            .reset_index(drop=True)
        hb = H2.loc[H2["satir_E"] - t3_P1_KAYMA <= Dk, ["sembol", "satir_E"]].sort_values(["sembol", "satir_E"]) \
            .reset_index(drop=True)
        e = A_.equals(B_) and ha.equals(hb)
        b[f"P1_{kes}"] = {"olay_tam": len(A_), "olay_kesik": len(B_), "haric_tam": len(ha), "esit": bool(e)}
        b_ok &= bool(e)
    # P2: sinyal yalnız t'ye kadar (kesik dizilerle aynı)
    K = C.ia_kova(P, t3_ESIK)
    for y in (2015, 2021):
        t = t3_ilk_sonra(tarih, y, 12, 15); r0 = t3_ilk_veya_sonra(tarih, pd.Timestamp(y, 1, 1))
        s_tam = t3_sinyal_ytd(P["ACf"], P["AO"], P["gec"], t, r0)
        s_kes = t3_sinyal_ytd(P["ACf"][:t + 1], P["AO"][:t + 1], P["gec"][:t + 1], t, r0)
        bozuk = P["ACf"].copy(); bozuk[t + 1:] *= 3.7
        s_boz = t3_sinyal_ytd(bozuk, P["AO"], P["gec"], t, r0)
        s250 = t3_sinyal_250(P["ACf"], t); s250k = t3_sinyal_250(P["ACf"][:t + 1], t)
        o1 = t3_onda_bir(K["ev"][t], s_tam)[0]; o2 = t3_onda_bir(K["ev"][t], s_boz)[0]
        e = (np.array_equal(s_tam, s_kes, equal_nan=True) and np.array_equal(s_tam, s_boz, equal_nan=True)
             and np.array_equal(s250, s250k, equal_nan=True) and np.array_equal(o1, o2))
        b[f"P2_{y}"] = {"esit": bool(e), "olay": int(len(o1))}
        b_ok &= bool(e)
    # P3: her sembolün verisi f + 100 satırında kesilince aynı olaylar
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    O3, _ = t3_p3_olay_kur(veri, tarih, son)
    O3k, _ = t3_p3_olay_kur(veri, tarih, son, kes=t3_P3_GUN + 1)
    e3 = O3[["sembol", "satir_t"]].equals(O3k[["sembol", "satir_t"]])
    b["P3_kesik"] = {"esit": bool(e3), "olay": len(O3)}
    b_ok &= bool(e3)
    # P4: k'den sonraki satırlar bozulunca satır k sinyali aynı
    rng = np.random.default_rng(4)
    Gs = rng.normal(0, 0.1, (120, 50)); Gs[rng.random(Gs.shape) < 0.1] = np.nan
    e4 = True
    for k in (40, 77, 119):
        Gb = Gs.copy(); Gb[k:] = rng.normal(5, 1, Gb[k:].shape)
        for d in (1, 5, 12):
            e4 &= np.array_equal(t3_mevsim_sinyal(Gs, d)[k], t3_mevsim_sinyal(Gb, d)[k], equal_nan=True)
    b["P4_bozma"] = {"esit": bool(e4)}
    b_ok &= bool(e4)
    R["b_gelecek_degismezligi"] = {"gecti": bool(b_ok), "ayrinti": b}
    # S-c gömülü etki (olaysız rastgele pencereler; gerçek olay getirisi okunmaz)
    c: Dict[str, Any] = {}
    ol = C.ia_rastgele_olaylar(5000, seed=301, esik=t3_ESIK, h=8, P=P)
    ti = np.searchsorted(tarih.to_numpy("datetime64[ns]"), ol["t"].to_numpy("datetime64[ns]"))
    pen = pd.DataFrame({"sembol": ol["sembol"], "giris_gunu": tarih[ti + 1], "cikis_gunu": tarih[ti + 7]})
    s = C.ia_satirlar_pencere(pen, esik=t3_ESIK, P=P)
    for et in (0.0, 0.01):
        s2 = s.copy(); s2["r"] = s2["r"] + et; s2["fark"] = s2["r"] - s2["es_ort"]
        ist = C.ia_karar_istatistigi(s2, yon="yukari")
        c[f"P1_7gun_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                   "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_alt"] > 0)}
    c_ok = c["P1_7gun_+0.01"]["anlamli"]
    ol2 = C.ia_rastgele_olaylar(2000, seed=302, esik=t3_ESIK, h=30, P=P)
    ti = np.searchsorted(tarih.to_numpy("datetime64[ns]"), ol2["t"].to_numpy("datetime64[ns]"))
    pen = pd.DataFrame({"sembol": ol2["sembol"], "giris_gunu": tarih[ti + 1], "cikis_gunu": tarih[ti + 28]})
    s = C.ia_satirlar_pencere(pen, esik=t3_ESIK, kova="oyn", P=P)
    for et in (0.0, 0.10):
        s2 = s.copy(); s2["r"] = s2["r"] + et; s2["fark"] = s2["r"] - s2["es_ort"]
        ist = C.ia_karar_istatistigi(s2, yon="yukari", kume="yil")
        c[f"P2_28gun_yil_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                        "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_alt"] > 0)}
    c_ok &= c["P2_28gun_yil_+0.10"]["anlamli"]
    ol3 = C.ia_rastgele_olaylar(800, seed=303, esik=t3_ESIK, h=60, P=P)
    for et in (0.0, -0.10):
        s3 = C.ia_satirlar(ol3, h=60, esik=t3_ESIK, P=P, ek_getiri=et)
        ist = C.ia_karar_istatistigi(s3, yon="kacinma")
        c[f"P3_60gun_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                    "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_ust"] < 0)}
    c_ok &= c["P3_60gun_-0.10"]["anlamli"]
    # P4 sentetik panel: 600 hisse x 132 ay; her hissenin sabit takvim ayı profili (sd = etki) her yıl yinelenir
    # (HATA 1: ilk yazımda etki yalnız hisselerin yarısında, tek ayda +2 puandı; beklenen fark ~0,1 puan, testin
    # kendisi zayıftı; gerçek getiri okunmadan düzeltildi)
    rng = np.random.default_rng(5)
    M, N = 132, 600
    aylar = pd.date_range("2014-01-01", periods=M, freq="MS")
    for et in (0.0, 0.02):
        Gs = rng.normal(0.008, 0.09, (M, N))
        prof = rng.normal(0.0, et, (N, 12))
        for k in range(M):
            Gs[k] += prof[:, k % 12]
        Gd = pd.DataFrame(Gs, index=aylar)
        Sd = pd.DataFrame(t3_mevsim_sinyal(Gs, 12), index=aylar)
        oy = pd.DataFrame(rng.integers(0, 5, (M, N)), index=aylar)
        evd = pd.DataFrame(np.ones((M, N), bool), index=aylar)
        se = C.ia_aylik_kesit(Sd, Gd, oy, evd)
        ist = C.ia_seri_istatistik(se, yon="yukari")
        c[f"P4_sentetik_{et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                       "ci_ust": ist["ci_ust"], "anlamli": bool(ist["ci_alt"] > 0)}
    c_ok &= c["P4_sentetik_+0.02"]["anlamli"]
    R["c_gomulu_etki"] = {"gecti": bool(c_ok), "ayrinti": c}
    R["gecti"] = bool(R["a_bilinen_cevap"]["gecti"] and b_ok and c_ok)
    _jyaz(R, "test.json")
    return R


# ------------------------------------------------------------------ SATIR KURULUMU (plasebo ve kos ortak)
def _p1_satir(P, tab, esik=t3_ESIK) -> pd.DataFrame:
    O = tab["P1"]["olay"]
    ol = O[["sembol", "giris_gunu", "cikis_gunu", "t", "D", "E", "n_gecmis"]].rename(columns={"t": "t_olay"})
    s = C.ia_satirlar_pencere(ol, esik=esik, kova="tam", haric=tab["P1"]["haric"][["sembol", "t"]],
                              haric_geri=-1, haric_ileri=7, P=P)
    return s


def _p2_satir(P, T2) -> Tuple[pd.DataFrame, pd.DataFrame]:
    har = pd.concat([T2["haric"], T2["plasebo_haric"]], ignore_index=True).drop_duplicates()
    sd = C.ia_satirlar_pencere(T2["olay"].drop(columns=["t"]), esik=t3_ESIK, kova="oyn", haric=har,
                               haric_geri=0, haric_ileri=0, P=P)
    sp = C.ia_satirlar_pencere(T2["plasebo"].drop(columns=["t"]), esik=t3_ESIK, kova="oyn", haric=har,
                               haric_geri=0, haric_ileri=0, P=P)
    return sd, sp


def _p2_plasebo_yil(sp: pd.DataFrame) -> pd.DataFrame:
    """Ō_y ve o yılın aylık ortalama SIRA'larının ortalaması (P2-e)."""
    a = sp.groupby(["yil", "ay"]).agg(fark=("fark", "mean"), sira=("sira", "mean"), n=("fark", "size")).reset_index()
    y = a.groupby("yil").agg(O_fark=("fark", "mean"), O_sira=("sira", "mean"), ay_sayisi=("ay", "nunique"),
                             olay=("n", "sum")).reset_index()
    return y


def _p3_satir(P, tab, esik=t3_ESIK) -> Tuple[pd.DataFrame, Dict[str, Any], Any]:
    O3 = tab["P3"]
    Q, ek = t3_p3_panel(P, O3, esik)
    s = C.ia_satirlar(O3[["sembol", "t", "ilk_gun"]], h=t3_H, esik=esik, P=Q)
    return s, ek, Q


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan önce)
def t3_plasebo() -> Dict[str, Any]:
    t3_kapi()
    tj = _jok("test.json")
    if not tj.get("gecti"):
        raise T3Hata("önce `test` komutu geçmeli")
    P = C.ia_panel_yukle(); tab = _pk_oku("olay_tablolari.pkl")
    R: Dict[str, Any] = {}; gizli: Dict[str, Any] = {}; sat: Dict[str, Any] = {}
    # P1: iş tanımı PL1 = aynı hisse rastgele 7 günlük pencere (ia_pl2), bilgi: cetvel standart PL1
    t0 = time.time()
    s1 = _p1_satir(P, tab); sat["P1"] = s1
    har1 = tab["P1"]["haric"][["sembol", "t"]]
    pa = C.ia_pl2(s1, yon="yukari", esik=t3_ESIK, kova="tam", haric=har1, haric_geri=-1, haric_ileri=7,
                  uzaklik=t3_P1_PL_UZAK, tekrar=t3_TEKRAR, P=P)
    pb = C.ia_pl1(s1, yon="yukari", esik=t3_ESIK, kova="tam", haric=har1, haric_geri=-1, haric_ileri=7,
                  tekrar=t3_TEKRAR, P=P)
    pl1_temiz = bool(pa["pay_ayni_sirket"] <= 0.10 and abs(pa["yanlilik_ayni_sirket"]) <= 0.5)
    R["P1"] = {"n_satir": int(len(s1)), "sayim": s1.attrs.get("sayim", {}),
               "pl1_ayni_hisse": {"pay": pa["pay_ayni_sirket"], "yanlilik": pa["yanlilik_ayni_sirket"],
                                  "temiz": pl1_temiz, "ort": pa["ort"], "olay_pl_yok": pa["olay_pl2_yok"],
                                  "uzaklik": pa["uzaklik"], "tekrar": pa["tekrar"]},
               "pl1_standart_bilgi": {k: pb.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "temiz", "tekrar")}}
    gizli["P1"] = {k: pa[k] for k in ("gercek_eksi_pl2", "alt", "ust", "p")}
    _log.info("P1 plasebo %.0f sn: n %d", time.time() - t0, len(s1))
    # P2: cetvel PL1 (Aralık satırları, kova oyn, yıl kümeli) + takvim plasebosu (öteki 11 ay)
    t0 = time.time()
    T2 = tab["P2"]
    sd, sp = _p2_satir(P, T2); sat["P2"] = sd; sat["P2_plasebo"] = sp
    har2 = pd.concat([T2["haric"], T2["plasebo_haric"]], ignore_index=True).drop_duplicates()
    p2 = C.ia_pl1(sd, yon="yukari", esik=t3_ESIK, kova="oyn", haric=har2, haric_geri=0, haric_ileri=0,
                  tekrar=t3_TEKRAR, kume="yil", P=P)
    oy = _p2_plasebo_yil(sp)
    R["P2"] = {"n_satir_aralik": int(len(sd)), "sayim_aralik": sd.attrs.get("sayim", {}),
               "n_satir_plasebo_ay": int(len(sp)), "sayim_plasebo": sp.attrs.get("sayim", {}),
               "pl1": {k: p2.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "temiz", "tekrar")},
               "takvim_plasebosu_yil": oy.to_dict("records"),
               "takvim_plasebosu_ort_fark": float(oy["O_fark"].mean()), "takvim_plasebosu_ay_sayisi":
                   int(sp.groupby(["yil", "ay"]).ngroups)}
    _log.info("P2 plasebo %.0f sn", time.time() - t0)
    # P3: cetvel standart PL1
    t0 = time.time()
    s3, ek3, Q3 = _p3_satir(P, tab); sat["P3"] = s3
    p3 = C.ia_pl1(s3, yon="kacinma", esik=t3_ESIK, kova="tam", haric=tab["P3"][["sembol", "t"]], tekrar=t3_TEKRAR,
                  P=Q3)
    R["P3"] = {"n_satir": int(len(s3)), "sayim": s3.attrs.get("sayim", {}), "uyarlama": ek3,
               "pl1": {k: p3.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "temiz", "tekrar")}}
    _log.info("P3 plasebo %.0f sn", time.time() - t0)
    # P4: başka takvim ayı (d = 1..11) sinyali, 200 tekrar
    t0 = time.time()
    PA = t3_avr_panel(False)
    H4 = {"ABD": t3_p4_hazirla(P, t3_ESIK, "ABD"), "AVR": t3_p4_hazirla(PA, t3_ESIK, "AVR")}
    seri_d: Dict[str, Dict[int, pd.DataFrame]] = {m: {d: t3_p4_seri(H, d) for d in range(1, 12)} for m, H in H4.items()}
    _pk_yaz({"seri_d": seri_d}, "p4_plasebo_seri.pkl")
    R["P4"] = {"not": "PL1 özeti kos adımında gerçek dizinin satırlarıyla hizalanarak yazılır (plasebo dizileri "
                      "bu adımda kuruldu; gerçek d = 12 dizisi kurulmadı)",
               "pazar_ay_d_satir": {m: {str(d): int(len(seri_d[m][d])) for d in range(1, 12)} for m in seri_d}}
    _log.info("P4 plasebo dizileri %.0f sn", time.time() - t0)
    _pk_yaz(sat, "satirlar.pkl")
    _jyaz(R, "plasebo.json")
    _jyaz(gizli, "pl_gercek_gizli.json")
    return R


# ------------------------------------------------------------------ P4 PL1 özeti (seri hizalama)
def _p4_pl1(gercek: pd.DataFrame, seri_d: Dict[str, Dict[int, pd.DataFrame]], tekrar: int = t3_TEKRAR,
            seed: int = 44) -> Dict[str, Any]:
    """Gerçek dizinin her pazar-ay satırı için rastgele d (1..11) seçilir, o d'nin aynı pazar-ay farkı plasebo
    gözlemidir. F (tekrar x satır) -> cetvel _pl_ozet (ay kümeli)."""
    rng = np.random.default_rng(seed)
    n = len(gercek)
    lut = {}
    for m, dd in seri_d.items():
        for d, s in dd.items():
            for t, f in zip(pd.to_datetime(s["tarih"]).dt.strftime("%Y-%m"), s["fark"]):
                lut[(m, d, t)] = f
    F = np.full((tekrar, n), np.nan)
    pz = gercek["pazar"].to_numpy(); tt = pd.to_datetime(gercek["tarih"]).dt.strftime("%Y-%m").to_numpy()
    for r in range(tekrar):
        dsec = rng.integers(1, 12, n)
        for k in range(n):
            F[r, k] = lut.get((pz[k], int(dsec[k]), tt[k]), np.nan)
    kid = C._kume_kimlik(gercek["tarih"], "ay")
    oz = C._pl_ozet(F, kid, "yukari", C.IA_B, 51)
    plo = np.nanmean(F, axis=0)
    dd = gercek["fark"].to_numpy(float) - plo
    ok = np.isfinite(dd)
    gd = pd.DataFrame({"tarih": gercek["tarih"].to_numpy()[ok], "fark": dd[ok]})
    ist = C.ia_seri_istatistik(gd, yon="yukari")
    oz.update({"gercek_eksi_pl1": ist["fark_ort"], "alt": ist["ci_alt"], "ust": ist["ci_ust"], "p": ist["p"],
               "ort": float(np.nanmean(F)), "satir_pl_yok": int((~ok).sum())})
    return oz


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def _ozet_ist(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "kume_sayisi",
                                    "ilk10_pay", "ilk10_haric_ort", "ilk10_haric_isaret", "hucreler", "ters_hucre",
                                    "hucre_sayilari", "mutlak", "sicrama_olay", "sicrama_haric")}


def _kayit(kod: str, ist: Dict[str, Any], pl1: Dict[str, Any], karar: Dict[str, Any], olas: Dict[str, Any],
           pl2: Any, doz: Any, **ek) -> Dict[str, Any]:
    h = t3_HIP[kod]
    d = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "anlamli": h["anlamli"], "n": ist.get("n"),
         "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
         "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
         "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
         "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
         "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
         "ters_hucre": ist.get("ters_hucre"), "pl1": pl1, "pl2": pl2, "doz_rho": doz,
         "mutlak": ist.get("mutlak"), "olasilik": olas, "oneri_karar": karar["karar"], "oneri_neden": karar["neden"]}
    d.update(ek)
    return d


def t3_kos(zorla: bool = False) -> Dict[str, Any]:
    t3_kapi()
    isaret = os.path.join(t3_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise T3Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    PLJ = _jok("plasebo.json"); GZ = _jok("pl_gercek_gizli.json")
    sat = _pk_oku("satirlar.pkl"); tab = _pk_oku("olay_tablolari.pkl"); p4pl = _pk_oku("p4_plasebo_seri.pkl")
    open(isaret, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    P = C.ia_panel_yukle()
    OZ = _jok("olay_ozet.json")
    sonuc: Dict[str, Any] = {"surum": "iz_ara_t3 1.0", "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "esik_dv20": t3_ESIK, "hipotez": [], "bilgi": {}}
    # ---------------- P1
    s1 = sat["P1"]; C.ia_csv_yaz(s1, os.path.join(t3_SCR, "olay_P1.csv"))
    ist = C.ia_karar_istatistigi(s1, yon="yukari")
    pl = PLJ["P1"]["pl1_ayni_hisse"]
    karar = C.ia_oneri_karar(ist, {"temiz": pl["temiz"]}, None, anlamli=0.005, min_n=100)
    olas = C.ia_olasilik(s1[["sembol", "t"]], esik=t3_ESIK, ufuk=250, haric=tab["P1"]["haric"][["sembol", "t"]],
                         haric_geri=-1, haric_ileri=7, P=P)
    sB = _p1_satir(P, tab, esik=C.IA_ESIK_B); iB = C.ia_karar_istatistigi(sB, yon="yukari")
    gb = t3_p1_gercek_bilgi(tab["P1"]["olay"], tab["P1"]["gercek"])
    _o1 = tab["P1"]["olay"].assign(_g=lambda x: pd.to_datetime(x["giris_gunu"]).dt.strftime("%Y-%m-%d"))
    _k1 = set(zip(s1["sembol"], pd.to_datetime(s1["giris_gunu"]).dt.strftime("%Y-%m-%d")))
    gb_olc = t3_p1_gercek_bilgi(_o1[[(a, b) in _k1 for a, b in zip(_o1["sembol"], _o1["_g"])]], tab["P1"]["gercek"])
    sonuc["hipotez"].append(_kayit(
        "P1", ist, {"pay": pl["pay"], "yanlilik": pl["yanlilik"], "temiz": pl["temiz"], "tur": "aynı hisse rastgele "
                    "7 günlük pencere (iş tanımı)", "gercek_eksi_pl1": GZ["P1"]["gercek_eksi_pl2"],
                    "alt": GZ["P1"]["alt"], "ust": GZ["P1"]["ust"], "p": GZ["P1"]["p"], "ort": pl["ort"],
                    "standart_pl1_bilgi": PLJ["P1"]["pl1_standart_bilgi"]},
        karar, olas, {"not": "UYGULANMAZ (iş tanımı PL2'yi yalnız T1 ve T2 için ister)"}, None,
        sayim=PLJ["P1"]["sayim"], olay_tablo=OZ["P1"], gercek_bilanco_bilgi={"tum_olay": gb, "olculen": gb_olc},
        B_kolu={k: iB.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort")}))
    _log.info("P1 n %d fark %.5f [%.5f; %.5f] %s", ist["n"], ist["fark_ort"], ist["ci_alt"], ist["ci_ust"],
              karar["karar"])
    # ---------------- P2
    sd = sat["P2"]; sp = sat["P2_plasebo"]
    oy = pd.DataFrame(PLJ["P2"]["takvim_plasebosu_yil"])
    m = sd.merge(oy[["yil", "O_fark", "O_sira"]], on="yil", how="left")
    m["fark_aralik"] = m["fark"]; m["sira_aralik"] = m["sira"]
    km = m[m["O_fark"].notna()].copy()
    km["fark"] = km["fark_aralik"] - km["O_fark"]; km["sira"] = km["sira_aralik"] - km["O_sira"]
    C.ia_csv_yaz(m, os.path.join(t3_SCR, "olay_P2.csv"))
    C.ia_csv_yaz(sp, os.path.join(t3_SCR, "olay_P2_plasebo_aylar.csv"))
    ist2 = C.ia_karar_istatistigi(km, yon="yukari", kume="yil")
    ist2["mutlak"] = {"olay_r": float(km["r"].mean()), "es_r": float(km["es_ort"].mean()),
                      "olay_arti_pay": float((km["r"] > 0).mean())}
    iA = C.ia_karar_istatistigi(sd, yon="yukari", kume="yil")
    # yıl düzeyi (eşit ağırlık) bilgi
    yd = sd.groupby("yil")["fark"].mean().rename("aralik").to_frame().join(oy.set_index("yil")["O_fark"])
    yd = yd.dropna(); yd["fark"] = yd["aralik"] - yd["O_fark"]
    yser = pd.DataFrame({"tarih": pd.to_datetime([f"{y}-12-31" for y in yd.index]), "fark": yd["fark"].to_numpy()})
    iY = C.ia_seri_istatistik(yser, yon="yukari", kume="yil")
    pl2_ = PLJ["P2"]["pl1"]
    karar2 = C.ia_oneri_karar(ist2, {"temiz": pl2_["temiz"]}, None, anlamli=0.05, min_n=100)
    har2 = pd.concat([tab["P2"]["haric"], tab["P2"]["plasebo_haric"]], ignore_index=True).drop_duplicates()
    olas2 = C.ia_olasilik(sd[["sembol", "t"]], esik=t3_ESIK, ufuk=250, haric=har2, haric_geri=0, haric_ileri=0, P=P)
    # İngiltere bilgi kolu
    PUK = t3_avr_panel(True)
    TUK = tab["P2_UK"]
    harU = pd.concat([TUK["haric"], TUK["plasebo_haric"]], ignore_index=True).drop_duplicates()
    sdu = C.ia_satirlar_pencere(TUK["olay"].drop(columns=["t"]), esik=t3_ESIK, kova="oyn", haric=harU,
                                haric_geri=0, haric_ileri=0, P=PUK)
    spu = C.ia_satirlar_pencere(TUK["plasebo"].drop(columns=["t"]), esik=t3_ESIK, kova="oyn", haric=harU,
                                haric_geri=0, haric_ileri=0, P=PUK)
    uk: Dict[str, Any] = {"n_mart": int(len(sdu)), "n_plasebo": int(len(spu)), "sayim": sdu.attrs.get("sayim")}
    if len(sdu):
        oyu = _p2_plasebo_yil(spu)
        mu = sdu.merge(oyu[["yil", "O_fark", "O_sira"]], on="yil", how="left")
        mu = mu[mu["O_fark"].notna()].copy(); mu["fark"] = mu["fark"] - mu["O_fark"]
        uk["mart_yalniz"] = _ozet_ist(C.ia_karar_istatistigi(sdu, yon="yukari", kume="yil"))
        uk["mart_eksi_plasebo"] = _ozet_ist(C.ia_karar_istatistigi(mu, yon="yukari", kume="yil")) if len(mu) else None
        uk["plasebo_yil"] = oyu.to_dict("records")
        C.ia_csv_yaz(sdu, os.path.join(t3_SCR, "olay_P2_UK.csv"))
    sonuc["hipotez"].append(_kayit(
        "P2", ist2, {"pay": pl2_["pay"], "yanlilik": pl2_["yanlilik"], "temiz": pl2_["temiz"],
                     "tur": "cetvel PL1 (Aralık olayları yerine aynı gün rastgele olaysız hisse; yıl kümeli)"},
        karar2, olas2, {"not": "UYGULANMAZ (T3)"}, None,
        karar_tanimi="Aralık olay farkı - aynı yılın öteki 11 ayının (son 250 gün en düşük onda bir) ortalama farkı; "
                     "yıl kümeli", sayim=PLJ["P2"]["sayim_aralik"], olay_tablo=OZ["P2"],
        takvim_plasebosu={"yil": PLJ["P2"]["takvim_plasebosu_yil"], "ort_fark": PLJ["P2"]["takvim_plasebosu_ort_fark"],
                          "ay_sayisi": PLJ["P2"]["takvim_plasebosu_ay_sayisi"]},
        aralik_yalniz=_ozet_ist(iA), yil_esit_agirlik=_ozet_ist(iY), ingiltere_bilgi=uk))
    _log.info("P2 n %d fark %.4f [%.4f; %.4f] %s", ist2["n"], ist2["fark_ort"], ist2["ci_alt"], ist2["ci_ust"],
              karar2["karar"])
    # ---------------- P3
    s3 = sat["P3"]; C.ia_csv_yaz(s3, os.path.join(t3_SCR, "olay_P3.csv"))
    ist3 = C.ia_karar_istatistigi(s3, yon="kacinma")
    pl3 = PLJ["P3"]["pl1"]
    karar3 = C.ia_oneri_karar(ist3, pl3, None, anlamli=0.05, min_n=100)
    Q3, _ = t3_p3_panel(P, tab["P3"], t3_ESIK)
    olas3 = C.ia_olasilik(tab["P3"][["sembol", "t"]], esik=t3_ESIK, ufuk=250, P=Q3)
    QB, _ = t3_p3_panel(P, tab["P3"], C.IA_ESIK_B)
    sB3 = C.ia_satirlar(tab["P3"][["sembol", "t"]], h=t3_H, esik=C.IA_ESIK_B, P=QB)
    iB3 = C.ia_karar_istatistigi(sB3, yon="kacinma") if len(sB3) else {"n": 0}
    s190 = C.ia_satirlar(tab["P3_190"][["sembol", "t"]], h=t3_H, esik=t3_ESIK, P=P)
    i190 = C.ia_karar_istatistigi(s190, yon="kacinma")
    C.ia_csv_yaz(s190, os.path.join(t3_SCR, "olay_P3_gun190.csv"))
    o5 = _p3_olasilik_5(P, tab["P3"])
    sonuc["hipotez"].append(_kayit(
        "P3", ist3, pl3, karar3, olas3, {"not": "UYGULANMAZ (T3)"}, None, sayim=PLJ["P3"]["sayim"],
        olay_tablo=OZ["P3"], uyarlama="P3-d: olay hissesi için 120 bar şartı aranmadı (iş tanımı çelişkisi)",
        B_kolu={k: iB3.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort")},
        gun190_bilgi=_ozet_ist(i190), gun20_bilgi="UYGULANAMADI (OYN60 en az 40 getiri ister; kova kurulamaz)",
        olasilik_5gun_bilgi=o5))
    _log.info("P3 n %d fark %.4f [%.4f; %.4f] %s", ist3["n"], ist3["fark_ort"], ist3["ci_alt"], ist3["ci_ust"],
              karar3["karar"])
    # ---------------- P4
    PA = t3_avr_panel(False)
    H4 = {"ABD": t3_p4_hazirla(P, t3_ESIK, "ABD"), "AVR": t3_p4_hazirla(PA, t3_ESIK, "AVR")}
    seriler = {m: t3_p4_seri(H, 12) for m, H in H4.items()}
    G4 = pd.concat([seriler["ABD"], seriler["AVR"]], ignore_index=True)
    C.ia_csv_yaz(G4, os.path.join(t3_SCR, "olay_P4.csv"))
    ist4 = C.ia_seri_istatistik(G4, yon="yukari", kume="ay")
    det = {m: t3_kesit_ayrinti(H["S"][12], H["A"]["getiri"], H["A"]["oyn"], H["A"]["evren"]) for m, H in H4.items()}
    D4 = pd.concat(det.values(), ignore_index=True)
    k11_p4 = bool(np.allclose(np.sort(D4["fark"].to_numpy()), np.sort(G4["fark"].to_numpy())))
    ist4["mutlak"] = {"olay_r": float(D4["ust"].mean()), "es_r": float(D4["alt"].mean()),
                      "olay_arti_pay": float((G4["fark"] > 0).mean()),
                      "not": "olay_r = üst beşte bir aylık ortalama getiri, es_r = alt beşte bir; arti_pay = farkı > 0 "
                             "olan pazar-ay payı"}
    pazar = {m: _ozet_ist(C.ia_seri_istatistik(s, yon="yukari", kume="ay")) for m, s in seriler.items()}
    pl4 = _p4_pl1(G4, p4pl["seri_d"])
    karar4 = C.ia_oneri_karar(ist4, pl4, None, anlamli=0.005, min_n=100)
    # bilgi: iki yönlü sıçrama kuralı
    H4i = {"ABD": t3_p4_hazirla(P, t3_ESIK, "ABD", mod="iki"), "AVR": t3_p4_hazirla(PA, t3_ESIK, "AVR", mod="iki")}
    G4i = pd.concat([t3_p4_seri(H, 12) for H in H4i.values()], ignore_index=True)
    ist4i = C.ia_seri_istatistik(G4i, yon="yukari", kume="ay")
    sonuc["hipotez"].append(_kayit(
        "P4", ist4, {k: pl4.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "temiz", "tekrar", "gercek_eksi_pl1",
                                            "alt", "ust", "p", "ort", "satir_pl_yok")} |
        {"tur": "başka takvim ayının geçmiş ortalaması (iş tanımı)"},
        karar4, {"n": 0, "not": "UYGULANMAZ (uzun-kısa aylık kesit; olay-eş yapısı yok)"},
        {"not": "UYGULANMAZ (T3)"}, None, pazar_hucre=pazar, k11_ayrinti_esit=k11_p4,
        sicrama_iki_yon_bilgi=_ozet_ist(ist4i),
        sicrama_atilan={m: H["A"]["sicrama_atilan"] for m, H in H4.items()}))
    _log.info("P4 n %d fark %.5f [%.5f; %.5f] %s", ist4["n"], ist4["fark_ort"], ist4["ci_alt"], ist4["ci_ust"],
              karar4["karar"])
    json.dump(C.ia_json_temiz(sonuc), open(t3_SONUC, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    return sonuc


def _p3_olasilik_5(P: Dict[str, Any], O3: pd.DataFrame) -> Dict[str, Any]:
    """P3-f bilgi: ilk 250 gün, 5. günden giriş (t = f + 4; giriş f + 5). OYN tanımsız: eş = o gün L evreninin
    tamamı (OYN eşlemesiz). Sıçrama kuralı cetvel gibi (pencerede x3 artış günü olan olay / eş atılır)."""
    K = C.ia_kova(P, t3_ESIK)
    mx, mn = C._ileri_ekstrem(P, 250)
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    son = _son_satir(P); T = len(P["tarih"])
    ho = []; lo = []; he = []; le = []; n = 0; atl = 0
    for s, f in zip(O3["sembol"].to_numpy(), O3["satir_f"].to_numpy()):
        j = P["j"][s]; t = int(f) + 4
        if t + 250 > son or not P["gec"][t + 1, j]:
            atl += 1
            continue
        g = P["AO"][t + 1, j]
        if not np.isfinite(g) or not np.isfinite(mx[t + 1, j]) or (sic[t + 250, j] - sic[t, j]) > 0:
            atl += 1
            continue
        n += 1
        ho.append(mx[t + 1, j] >= 2 * g); lo.append(mn[t + 1, j] <= 0.5 * g)
        m = K["ev"][t] & P["gec"][t + 1] & np.isfinite(mx[t + 1]) & ((sic[t + 250] - sic[t]) == 0)
        AO1 = P["AO"][t + 1]
        with np.errstate(invalid="ignore"):
            he.append(float(np.mean(mx[t + 1, m] >= 2 * AO1[m]))); le.append(float(np.mean(mn[t + 1, m] <= 0.5 * AO1[m])))
    if n == 0:
        return {"n": 0}
    return {"n": n, "atilan": atl, "p100_olay": float(np.mean(ho)), "p100_es_eslemesiz": float(np.mean(he)),
            "p50_olay": float(np.mean(lo)), "p50_es_eslemesiz": float(np.mean(le)),
            "not": "eş OYN eşlemesiz (o gün L evreni); aralık yok; bilgi"}


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def t3_dogrula() -> Dict[str, Any]:
    S = json.load(open(t3_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    veri = pickle.load(open(C.IA_FIYAT, "rb"))["veri"]
    R: Dict[str, Any] = {}
    hip = {h["kod"]: h for h in S["hipotez"]}
    for kod, dosya, deger in (("P1", "olay_P1.csv", "fark"), ("P3", "olay_P3.csv", "fark")):
        d = pd.read_csv(os.path.join(t3_SCR, dosya), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hc = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hh = {}
        for ad in ("2013-17", "2018-22", "2023-26"):
            mm = hc == ad
            yeni = float((d.loc[mm, "r"] - d.loc[mm, "es_ort"]).mean()) if mm.sum() else None
            eski = (hip[kod]["hucreler"] or {}).get(ad, {}).get("fark_ort")
            hh[ad] = {"n": int(mm.sum()), "yeniden": yeni, "json": eski,
                      "esit": (yeni is None and eski is None) or (yeni is not None and eski is not None
                                                                   and abs(yeni - eski) < 1e-9)}
        rr = []
        for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / gi - 1.0
            rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r,
                       "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
        R[kod] = {"hucre": hh, "r": rr, "ortalama_yeniden": float(d["fark"].mean()), "ortalama_json": hip[kod]["fark_ort"]}
    # P2: Aralık - plasebo yeniden (olay_P2.csv + plasebo aylar csv)
    d2 = pd.read_csv(os.path.join(t3_SCR, "olay_P2.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
    pa = pd.read_csv(os.path.join(t3_SCR, "olay_P2_plasebo_aylar.csv"))
    oy = pa.groupby(["yil", "ay"])["fark"].mean().groupby("yil").mean()
    d2 = d2[d2["yil"].isin(oy.index)]
    yeni = float((d2["fark_aralik"] - d2["yil"].map(oy)).mean())
    rr = []
    for k in rng.choice(len(d2), size=5, replace=False):
        x = d2.iloc[int(k)]
        df = veri[x["sembol"]]
        g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
        gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
        r = float(c["Adj Close"]) / gi - 1.0
        rr.append({"sembol": x["sembol"], "r_ham": r, "r_csv": float(x["r"]), "esit": abs(r - float(x["r"])) < 1e-9})
    R["P2"] = {"karar_ort_yeniden": yeni, "json": hip["P2"]["fark_ort"], "esit": abs(yeni - hip["P2"]["fark_ort"]) < 1e-9,
               "r": rr}
    # P4: ABD'de rastgele 2 ayın kesiti bağımsız (pandas) yeniden: ham fiyattan aylık getiri, geçmiş aynı ay ortalaması
    d4 = pd.read_csv(os.path.join(t3_SCR, "olay_P4.csv"), parse_dates=["tarih"])
    P = C.ia_panel_yukle(); K = C.ia_kova(P, t3_ESIK)
    tar = P["tarih"]
    abd = d4[d4["pazar"] == "ABD"]
    kont = []
    for k in rng.choice(len(abd), size=2, replace=False):
        ay = abd.iloc[int(k)]["tarih"]
        per = tar.to_period("M")
        def ay_getiri(p):
            ix = np.nonzero(per == p)[0]
            a, b = ix[0], ix[-1]
            with np.errstate(invalid="ignore", divide="ignore"):
                g = P["ACf"][b] / P["AO"][a] - 1
            g = np.where(P["gec"][a], g, np.nan)
            cs = C.ia_sicrama_cs(P, "yukari")
            g = np.where((cs[b] - cs[a - 1]) > 0, np.nan, g)
            return g, a
        p0 = pd.Period(ay, "M")
        g0, a0 = ay_getiri(p0)
        gec_ = [ay_getiri(p0 - 12 * q)[0] for q in range(1, 6) if (p0 - 12 * q) > per[0]]
        X = np.vstack(gec_)
        c = np.isfinite(X).sum(0)
        sig = np.where(c >= 3, np.nansum(X, 0) / np.maximum(c, 1), np.nan)
        ev = K["ev"][a0 - 1]; oy_ = K["k1"][a0 - 1]
        fk = []
        for q in range(5):
            mm = ev & (oy_ == q) & np.isfinite(sig) & np.isfinite(g0)
            if mm.sum() < 10:
                continue
            xs = sig[mm]; ys = g0[mm]
            rk = np.argsort(np.argsort(xs, kind="stable"), kind="stable")
            dl = np.floor(rk * 5 / len(xs)).astype(int)
            fk.append(ys[dl == 4].mean() - ys[dl == 0].mean())
        yeni = float(np.mean(fk))
        kont.append({"ay": str(ay.date()), "yeniden": yeni, "csv": float(abd.iloc[int(k)]["fark"]),
                     "esit": abs(yeni - float(abd.iloc[int(k)]["fark"])) < 1e-9})
    R["P4"] = {"ay_kesit": kont, "ortalama_yeniden": float(d4["fark"].mean()), "json": hip["P4"]["fark_ort"]}
    _jyaz(R, "dogrula.json")
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_t3(_once=_CK_ONCE_T3, _dosya="iz_ara_t3.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_T3", {})
    atla = ("_CK_ONCE_T3", "_CK_KAYIT_T3", "_cakisma_kontrol_t3", "In", "Out", "_", "_i", "_ii", "_iii",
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


_cakisma_kontrol_t3()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama T3: takvim ve davranış")
    ap.add_argument("komut", choices=["olay", "test", "plasebo", "kos", "dogrula"])
    a = ap.parse_args(argv)
    try:
        f = {"olay": t3_olay, "test": t3_test, "plasebo": t3_plasebo, "kos": t3_kos, "dogrula": t3_dogrula}[a.komut]
        R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:20000])
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (T3Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
