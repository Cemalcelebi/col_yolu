# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1 — ORTAK CETVEL (T0a; iş tanımı arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 1).

Önek `ia_`. T1-T3 ölçüm ajanları ABD hisse olaylarını YALNIZ bu modülle ölçer.

Tanımlar (iş tanımından; değiştirilmez):
  AC = Adj Close; AO = Open x (Adj Close / Close); DV = Close x Volume. Geçerli bar: Volume > 0 ve High > Low.
  Karar günü t; giriş = t+1 açılışı (AO); giriş barı geçersizse olay atılır (sayılır).
  EVREN L (gün t): önceki 20 günün DV ortancası >= eşik (500 bin $; parametre) ve en az 120 geçerli bar.
  Kovalar (gün t, evren içinde kesitsel): OYN = son 60 günün günlük getiri oynaklığı (beşte bir),
  MOM = son 60 günün getirisi (üçte bir), LİK = DV20 (iki yarı).
  Eş havuzu: aynı gün, evrende, aynı OYN x MOM x LİK kovası, hipotezin olayını son 60 günde yaşamamış;
  en az 15 eş; yoksa LİK, yine yoksa MOM şartı düşer.
  r = AC[giriş günü + h - 1 kapanışı] / giriş - 1; FARK = r - eş ortalaması; SIRA = eşler içindeki yüzdelik - 0,50.
  Hücreler 2013-17, 2018-22, 2023-26. Karar istatistiği: ay kümeli bootstrap (2.000).
  Fon krizi kesiği: fiyat 2026-08-31'de biter; penceresi bu günü aşan olay ölçülmez.

Komutlar:  python iz_ara_cetvel.py hazirla | kalibre [--tekrar N] | pl1kal | bilgi
"""
from __future__ import annotations

_CK_ONCE_IA = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ SABİTLER
IA_SURUM = "iz_ara_cetvel 1.1 (2026-12-07; T0a; sıçrama düzeltmesi)"
IA_SCR = os.environ.get(
    "IA_SCR", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara")
IA_FIYAT = os.path.join(os.path.dirname(IA_SCR.rstrip("/")), "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
IA_KESIK = pd.Timestamp("2026-08-31")
IA_HUCRELER: List[Tuple[str, int, int]] = [("2013-17", 2013, 2017), ("2018-22", 2018, 2022), ("2023-26", 2023, 2026)]
IA_ESIK_L = 500_000.0
IA_ESIK_KUCUK = 200_000.0
IA_ESIK_B = 5_000_000.0
IA_MIN_GECERLI = 120
IA_DV_PENCERE = 20
IA_DV_MIN = 15          # DV20 ortancası için pencerede en az 15 dolu gün (veri boşluğu payı)
IA_PENCERE_60 = 60
IA_OYN_MIN = 40         # oynaklık için 60 günde en az 40 getiri
IA_MIN_ES = 15
IA_B = 2000
IA_SICRAMA_LN = float(np.log(3.0))   # veri kuşkusu: tek günde x3 (ya da /3)
IA_SICRAMA_MOD = "yukari"   # kalibrasyon düzeltmesi (IZ_ARA_CETVEL_RAPOR.md HATA 1): penceresinde AC'nin bir günde
#                             x3'ten fazla arttığı olay ve eş ölçülmez (düzeltilmemiş ters bölünme / kayıt hatası)
IA_HARIC_GERI = 59      # "son 60 gün" = t-59 .. t (60 işlem günü)
IA_SUTUNLAR = ["sembol", "t", "giris_gunu", "giris", "r", "es_ort", "es_n", "fark", "sira", "hucre"]
IA_RAPOR_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

_log = logging.getLogger("iz_ara_cetvel")
if not _log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s ia %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_h)
    _log.setLevel(logging.INFO)


class IAHata(RuntimeError):
    """Cetvel hatası (veri / girdi / kesik)."""


# ------------------------------------------------------------------ PANEL
_IA_BELLEK: Dict[str, Any] = {}
_IA_SAYAC = [0]


def _kimlik_ver(P: Dict[str, Any]) -> None:
    _IA_SAYAC[0] += 1
    P["_kimlik"] = f"{P.get('ad')}#{_IA_SAYAC[0]}"


def ia_panel_kur(veri: Dict[str, pd.DataFrame], ad: str = "panel", kesik: Optional[pd.Timestamp] = IA_KESIK,
                 baslangic: Optional[str] = None) -> Dict[str, Any]:
    """{sembol: DataFrame(Open, High, Low, Close, [Adj Close], Volume, [Kur])} -> matris paneli.
    'Adj Close' yoksa AC = Close (bilgi: temettü düzeltmesi yok). 'Kur' varsa DV = Close x Volume x Kur
    (Avrupa: EUR). Satırlar = sembollerin tarih birleşimi (işlem günleri)."""
    if not veri:
        raise IAHata("ia_panel_kur: boş veri")
    sem = sorted(veri.keys())
    idx = None
    for s in sem:
        ix = pd.DatetimeIndex(veri[s].index)
        idx = ix if idx is None else idx.union(ix)
    idx = pd.DatetimeIndex(idx).sort_values().unique()
    if baslangic is not None:
        idx = idx[idx >= pd.Timestamp(baslangic)]
    if kesik is not None:
        idx = idx[idx <= kesik]
    T, N = len(idx), len(sem)
    O = np.full((T, N), np.nan); H = O.copy(); L = O.copy(); C = O.copy(); A = O.copy(); V = O.copy(); K = None
    kur_var = any("Kur" in veri[s].columns for s in sem)
    if kur_var:
        K = O.copy()
    adj_yok = 0
    for j, s in enumerate(sem):
        df = veri[s]
        df = df[~df.index.duplicated(keep="last")]
        df = df.reindex(idx)
        O[:, j] = df["Open"].to_numpy(float); H[:, j] = df["High"].to_numpy(float)
        L[:, j] = df["Low"].to_numpy(float); C[:, j] = df["Close"].to_numpy(float)
        V[:, j] = df["Volume"].to_numpy(float)
        if "Adj Close" in df.columns:
            A[:, j] = df["Adj Close"].to_numpy(float)
        else:
            A[:, j] = C[:, j]; adj_yok += 1
        if kur_var:
            K[:, j] = df["Kur"].to_numpy(float) if "Kur" in df.columns else np.nan
    with np.errstate(invalid="ignore", divide="ignore"):
        gec = (V > 0) & (H > L) & np.isfinite(O) & np.isfinite(C) & np.isfinite(A) & (C > 0) & (A > 0) & (O > 0)
        AO = O * (A / C)
        DV = C * V if K is None else C * V * K
    # AC ileri doldurma (yalnız ilk dolu günden sonra; listelenmeden önce NaN kalır)
    ACf = pd.DataFrame(np.where((A > 0) & np.isfinite(A), A, np.nan)).ffill().to_numpy()
    P = {"ad": ad, "tarih": idx, "sem": sem, "j": {s: k for k, s in enumerate(sem)},
         "AO": AO, "ACf": ACf, "gec": gec, "DV": DV, "adj_yok": adj_yok}
    _turet(P)
    _kimlik_ver(P)
    return P


def _turet(P: Dict[str, Any]) -> None:
    """Yalnız t'ye kadarki veriden türetilen seriler: DV20, geçerli bar sayısı, OYN60, MOM60."""
    t0 = time.time()
    DV = P["DV"]
    DVd = pd.DataFrame(np.where(np.isfinite(DV), DV, np.nan))
    P["dv20"] = DVd.rolling(IA_DV_PENCERE, min_periods=IA_DV_MIN).median().to_numpy()
    P["ngec"] = np.cumsum(P["gec"], axis=0, dtype=np.int32)
    ACf = P["ACf"]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.full_like(ACf, np.nan)
        lr[1:] = np.log(ACf[1:] / ACf[:-1])
    P["oyn60"] = pd.DataFrame(lr).rolling(IA_PENCERE_60, min_periods=IA_OYN_MIN).std().to_numpy()
    mom = np.full_like(ACf, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        mom[IA_PENCERE_60:] = ACf[IA_PENCERE_60:] / ACf[:-IA_PENCERE_60] - 1.0
    P["mom60"] = mom
    _log.info("türetme %.1f sn (%d gün x %d sembol)", time.time() - t0, *ACf.shape)


def ia_panel_yukle(yol: Optional[str] = None, yenile: bool = False) -> Dict[str, Any]:
    """ABD panelini yükler (fiyat_2013.pkl). Matrisler IA_SCR/cetvel/panel.npz'de önbelleklenir."""
    yol = yol or IA_FIYAT
    anahtar = "panel:" + os.path.abspath(yol)
    if anahtar in _IA_BELLEK and not yenile:
        return _IA_BELLEK[anahtar]
    od = os.path.join(IA_SCR, "cetvel"); os.makedirs(od, exist_ok=True)
    onb = os.path.join(od, "panel.npz")
    meta = os.path.join(od, "panel_meta.json")
    st = os.stat(yol)
    imza = {"yol": os.path.abspath(yol), "boy": st.st_size, "mtime": int(st.st_mtime), "surum": IA_SURUM}
    if (not yenile) and os.path.exists(onb) and os.path.exists(meta):
        try:
            m = json.load(open(meta, encoding="utf-8"))
            if m.get("imza") == imza:
                z = np.load(onb, allow_pickle=False)
                P = {k: z[k] for k in z.files}
                P["tarih"] = pd.DatetimeIndex(pd.to_datetime(m["tarih"]))
                P["sem"] = list(m["sem"]); P["j"] = {s: k for k, s in enumerate(P["sem"])}
                P["ad"] = "ABD"; P["adj_yok"] = m.get("adj_yok", 0); P["_onbellekli"] = True; _kimlik_ver(P)
                _IA_BELLEK[anahtar] = P
                _log.info("panel önbellekten: %d gün x %d sembol", len(P["tarih"]), len(P["sem"]))
                return P
        except Exception as e:  # bozuk önbellek -> yeniden kur
            _log.warning("önbellek okunamadı (%s); yeniden kuruluyor", e)
    _log.info("fiyat dosyası okunuyor: %s", yol)
    d = pickle.load(open(yol, "rb"))
    if not isinstance(d, dict) or "veri" not in d:
        raise IAHata("fiyat dosyası beklenen yapıda değil ({'veri': {sembol: DataFrame}})")
    P = ia_panel_kur(d["veri"], ad="ABD"); P["_onbellekli"] = True
    kaydet = {k: P[k] for k in ("AO", "ACf", "gec", "DV", "dv20", "ngec", "oyn60", "mom60")}
    np.savez(onb, **kaydet)
    json.dump({"imza": imza, "tarih": [str(x.date()) for x in P["tarih"]], "sem": P["sem"], "adj_yok": P["adj_yok"]},
              open(meta, "w", encoding="utf-8"))
    _IA_BELLEK[anahtar] = P
    return P


# ------------------------------------------------------------------ KOVALAR
def _kesit_dilim(X: np.ndarray, maske: np.ndarray, k: int) -> np.ndarray:
    """Her satırda maskeli değerlerin k'lık dilimi (0..k-1); maske dışı -1. Yalnız aynı satırın verisi."""
    Xm = np.where(maske, X, np.inf)
    sira = np.argsort(np.argsort(Xm, axis=1, kind="stable"), axis=1, kind="stable")
    n = maske.sum(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        q = np.floor(sira * k / np.maximum(n, 1)).astype(np.int16)
    q = np.minimum(q, k - 1)
    return np.where(maske, q, -1).astype(np.int8)


def ia_kova(P: Dict[str, Any], esik: float = IA_ESIK_L) -> Dict[str, np.ndarray]:
    """Gün x sembol: evren maskesi ve OYN (5) / MOM (3) / LİK (2) kovaları; düzey kodları
    k3 = OYN*6+MOM*2+LİK (0..29), k2 = OYN*3+MOM (0..14), k1 = OYN (0..4). Önbellek IA_SCR/cetvel/kova_<esik>.npz."""
    anahtar = f"kova:{P['_kimlik']}:{int(esik)}"
    if anahtar in _IA_BELLEK:
        return _IA_BELLEK[anahtar]
    onb = None
    if P.get("ad") == "ABD" and P.get("_onbellekli"):
        onb = os.path.join(IA_SCR, "cetvel", f"kova_{int(esik)}.npz")
        if os.path.exists(onb) and os.path.getmtime(onb) >= os.path.getmtime(os.path.join(IA_SCR, "cetvel", "panel.npz")):
            z = np.load(onb)
            K = {k: z[k] for k in z.files}
            _IA_BELLEK[anahtar] = K
            return K
    t0 = time.time()
    with np.errstate(invalid="ignore"):
        ev = (P["dv20"] >= esik) & (P["ngec"] >= IA_MIN_GECERLI) & np.isfinite(P["oyn60"]) & np.isfinite(P["mom60"]) \
            & np.isfinite(P["ACf"])
    oyn = _kesit_dilim(P["oyn60"], ev, 5)
    mom = _kesit_dilim(P["mom60"], ev, 3)
    lik = _kesit_dilim(P["dv20"], ev, 2)
    k3 = np.where(ev, oyn.astype(np.int16) * 6 + mom * 2 + lik, -1).astype(np.int8)
    k2 = np.where(ev, oyn.astype(np.int16) * 3 + mom, -1).astype(np.int8)
    K = {"ev": ev, "k1": oyn, "k2": k2, "k3": k3, "esik": np.array(esik)}
    if onb:
        np.savez(onb, **K)
    _log.info("kova (eşik %.0f) %.1f sn; günlük evren ortancası %d", esik, time.time() - t0, int(np.median(ev.sum(1))))
    _IA_BELLEK[anahtar] = K
    return K


_DUZEY_K = {3: 30, 2: 15, 1: 5}


# ------------------------------------------------------------------ OLAY EŞLEME
def _satir_esle(P, olaylar: pd.DataFrame, sutun: str = "t") -> Tuple[np.ndarray, np.ndarray, Dict[str, int]]:
    """sembol -> sütun, tarih -> satır (takvimde değilse sonraki işlem günü; sayılır)."""
    say = {"sembol_yok": 0, "t_takvimde_degil_kaydirildi": 0, "t_takvim_disi": 0}
    j = olaylar["sembol"].map(P["j"])
    say["sembol_yok"] = int(j.isna().sum())
    tt = pd.to_datetime(olaylar[sutun]).to_numpy("datetime64[ns]")
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, tt, side="left")
    icerde = i < len(takv)
    tam = np.zeros(len(tt), bool)
    tam[icerde] = takv[i[icerde]] == tt[icerde]
    say["t_takvimde_degil_kaydirildi"] = int((icerde & ~tam).sum())
    say["t_takvim_disi"] = int((~icerde).sum())
    i = np.where(icerde, i, -1)
    j = j.fillna(-1).astype(int).to_numpy()
    return i.astype(np.int64), j.astype(np.int64), say


def _haric_matrisi(Pn: int, Nsym: int, cift_i: np.ndarray, h_i: np.ndarray, h_j: np.ndarray,
                   geri: int, ileri: int) -> np.ndarray:
    """Her çift (karar satırı i) için: [i-geri, i+ileri] aralığında hariç olayı olan semboller (bool P x N)."""
    E = np.zeros((Pn, Nsym), bool)
    if len(h_i) == 0:
        return E
    o = np.argsort(h_i, kind="stable"); hi = h_i[o]; hj = h_j[o]
    bas = np.searchsorted(hi, cift_i - geri, side="left")
    son = np.searchsorted(hi, cift_i + ileri, side="right")
    say = son - bas
    if say.sum() == 0:
        return E
    p_idx = np.repeat(np.arange(Pn), say)
    ofs = np.arange(say.sum()) - np.repeat(np.cumsum(say) - say, say)
    E[p_idx, hj[np.repeat(bas, say) + ofs]] = True
    return E


class _Havuz:
    """(karar satırı i, çıkış satırı e) çiftleri için eş havuzu: getiri matrisi, maske, düzey kodları, toplamlar."""

    def __init__(self, P, K, cift_i, cift_e, haric_i, haric_j, geri, ileri, sic=None):
        self.i = cift_i; self.e = cift_e
        Pn = len(cift_i)
        AO1 = P["AO"][cift_i + 1]
        with np.errstate(invalid="ignore", divide="ignore"):
            self.R = P["ACf"][cift_e] / AO1 - 1.0
        excl = _haric_matrisi(Pn, len(P["sem"]), cift_i, haric_i, haric_j, geri, ileri)
        self.ev = K["ev"][cift_i]
        self.maske = self.ev & P["gec"][cift_i + 1] & np.isfinite(self.R) & ~excl
        if sic is not None:                       # veri kuşkulu pencere eşlerden de çıkar (olayla simetrik)
            self.maske &= (sic[cift_e] - sic[cift_i]) == 0
        self.kod = {3: K["k3"][cift_i], 2: K["k2"][cift_i], 1: K["k1"][cift_i]}
        self.S, self.C = {}, {}
        m = self.maske.ravel()
        Rr = np.where(self.maske, self.R, 0.0).ravel()
        satir = np.repeat(np.arange(Pn), self.R.shape[1])
        for d, KK in _DUZEY_K.items():
            kod = self.kod[d].ravel().astype(np.int64)
            g = (satir * KK + np.where(kod >= 0, kod, 0))[m]
            self.S[d] = np.bincount(g, weights=Rr[m], minlength=Pn * KK).reshape(Pn, KK)
            self.C[d] = np.bincount(g, minlength=Pn * KK).reshape(Pn, KK).astype(np.int64)
        self._sirala_onb: Dict[int, Any] = {}

    def es(self, p, j, r, duzeyler=(3, 2, 1), min_es=IA_MIN_ES):
        """Olay (çift p, sembol j, getiri r): eş ortalaması, eş sayısı, kullanılan düzey (0 = yetersiz).
        Sembol havuzdaysa (ör. plasebo) kendisi çıkarılır."""
        kendi = self.maske[p, j]
        es_ort = np.full(len(p), np.nan); es_n = np.zeros(len(p), np.int64); duz = np.zeros(len(p), np.int8)
        kalan = np.ones(len(p), bool)
        for d in duzeyler:
            kod = self.kod[d][p, j].astype(np.int64)
            gec = kalan & (kod >= 0)
            kk = np.where(gec, kod, 0)
            n = self.C[d][p, kk] - kendi
            s = self.S[d][p, kk] - np.where(kendi, np.nan_to_num(r), 0.0)
            ok = gec & (n >= min_es)
            with np.errstate(invalid="ignore", divide="ignore"):
                es_ort[ok] = s[ok] / n[ok]
            es_n[ok] = n[ok]; duz[ok] = d; kalan &= ~ok
        return es_ort, es_n, duz, kendi

    def sira(self, p, j, r, duz, kendi):
        """Olayın eşleri içindeki yüzdelik sırası - 0,50 (eşitlikler yarım sayılır; kendisi hariç)."""
        out = np.full(len(p), np.nan)
        for d in (3, 2, 1):
            sec = np.nonzero(duz == d)[0]
            if len(sec) == 0:
                continue
            KK = _DUZEY_K[d]
            anah_q = p[sec].astype(np.int64) * KK + self.kod[d][p[sec], j[sec]].astype(np.int64)
            gerek = np.unique(anah_q)
            # havuz girdileri (yalnız gerekli anahtarlar)
            satir, sut = np.nonzero(self.maske)
            anah_h = satir.astype(np.int64) * KK + self.kod[d][satir, sut].astype(np.int64)
            sec_h = np.isin(anah_h, gerek)
            anah_h = anah_h[sec_h]; val_h = self.R[satir[sec_h], sut[sec_h]]
            vq = r[sec]
            tum = np.concatenate([val_h, vq])
            _, rk = np.unique(tum, return_inverse=True)
            M = np.int64(len(tum) + 1)
            comp_h = np.sort(anah_h * M + rk[:len(val_h)])
            cq = anah_q * M + rk[len(val_h):]
            bas = np.searchsorted(comp_h, anah_q * M, side="left")
            az = np.searchsorted(comp_h, cq, side="left") - bas
            esit = np.searchsorted(comp_h, cq, side="right") - bas - az
            k = kendi[sec].astype(np.int64)
            esit = esit - k
            n = (np.searchsorted(comp_h, anah_q * M + M - 1, side="right") - bas) - k
            with np.errstate(invalid="ignore", divide="ignore"):
                out[sec] = (az + 0.5 * esit) / n - 0.5
        return out


def ia_sicrama_cs(P: Dict[str, Any], mod: str = "iki") -> Optional[np.ndarray]:
    """Kümülatif sayaç: satır k'ye kadar AC'nin bir günde x3'ten fazla arttığı ('yukari'), /3'ten fazla düştüğü
    ('asagi') ya da ikisi ('iki') gün sayısı. mod 'yok' -> None. Veri kuşkusu: düzeltilmemiş ters bölünme / kayıt
    hatası (gerçek sıçrama da olabilir). Pencere sayımı: cs[e] - cs[i] = satır i+1 .. e arasındaki sıçrama."""
    if mod == "yok":
        return None
    if mod not in ("iki", "yukari", "asagi"):
        raise IAHata("sicrama modu 'iki' / 'yukari' / 'asagi' / 'yok'")
    a = f"sic:{mod}:{P['_kimlik']}"
    if a not in _IA_BELLEK:
        A = P["ACf"]
        with np.errstate(invalid="ignore", divide="ignore"):
            lr = np.zeros(A.shape)
            lr[1:] = np.log(A[1:] / A[:-1])
        lr = np.nan_to_num(lr)
        j = (lr > IA_SICRAMA_LN) if mod == "yukari" else (lr < -IA_SICRAMA_LN) if mod == "asagi" \
            else (np.abs(lr) > IA_SICRAMA_LN)
        _IA_BELLEK[a] = np.cumsum(j, axis=0, dtype=np.int32)
    return _IA_BELLEK[a]


def _hucre(tarih: pd.Series) -> np.ndarray:
    y = pd.to_datetime(tarih).dt.year.to_numpy()
    out = np.full(len(y), "", dtype=object)
    for ad, a, b in IA_HUCRELER:
        out[(y >= a) & (y <= b)] = ad
    out[out == ""] = "kapsam_disi"
    return out


def _cekirdek(P, K, olaylar: pd.DataFrame, i: np.ndarray, j: np.ndarray, e: np.ndarray,
              haric: Optional[pd.DataFrame], geri: int, ileri: int, kova: str, min_es: int,
              sira: bool, ek_getiri: float, kesik: pd.Timestamp, say: Dict[str, int],
              sicrama: str = "yukari") -> pd.DataFrame:
    T = len(P["tarih"])
    son_satir = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    n0 = len(i)
    tut = np.ones(n0, bool)

    def at(maske, ad):
        nonlocal tut
        say[ad] = int((tut & maske).sum()); tut &= ~maske

    at((j < 0) | (i < 0), "eslesmedi")
    at(e > son_satir, "kesik_asan")
    at((i + 1 >= T) | (e < i + 1), "pencere_hatali")
    ii = np.where(tut, i, 0); jj = np.where(tut, j, 0)
    at(~K["ev"][ii, jj], "evren_disi")
    at(~P["gec"][np.minimum(ii + 1, T - 1), jj], "giris_gecersiz")
    # hariç olaylar (varsayılan: bu olayların kendisi, atılanlar dahil)
    if haric is None:
        hi_, hj_ = i[(i >= 0) & (j >= 0)], j[(i >= 0) & (j >= 0)]
    else:
        hi_, hj_, _ = _satir_esle(P, haric)
        ok = (hi_ >= 0) & (hj_ >= 0); hi_, hj_ = hi_[ok], hj_[ok]
    idx = np.nonzero(tut)[0]
    if len(idx) == 0:
        return pd.DataFrame(columns=IA_SUTUNLAR)
    ci = i[idx]; ce = e[idx]; cj = j[idx]
    cift = np.unique(np.stack([ci, ce], 1), axis=0)
    sic = ia_sicrama_cs(P, sicrama)
    H = _Havuz(P, K, cift[:, 0], cift[:, 1], hi_, hj_, geri, ileri, sic)
    pos = np.searchsorted(cift[:, 0] * (T + 1) + cift[:, 1], ci * (T + 1) + ce)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = P["ACf"][ce, cj] / P["AO"][ci + 1, cj] - 1.0
    gecr = np.isfinite(r)
    say["r_yok"] = int((~gecr).sum())
    if sic is not None:
        sicr = gecr & ((sic[ce, cj] - sic[ci, cj]) > 0)
        say["sicrama_atilan"] = int(sicr.sum()); gecr &= ~sicr
    r = r + ek_getiri
    duzeyler = (3, 2, 1) if kova == "tam" else (1,)
    es_ort, es_n, duz, kendi = H.es(pos, cj, r, duzeyler, min_es)
    gec2 = gecr & (duz > 0)
    say["es_yetersiz"] = int((gecr & (duz == 0)).sum())
    if kova == "tam":
        say["kova_lik_dustu"] = int((gec2 & (duz == 2)).sum()); say["kova_mom_dustu"] = int((gec2 & (duz == 1)).sum())
    k = np.nonzero(gec2)[0]
    out = olaylar.iloc[idx[k]].copy().reset_index(drop=True)
    tar = P["tarih"]
    out["sembol"] = [P["sem"][x] for x in cj[k]]
    out["t"] = tar[ci[k]]
    out["giris_gunu"] = tar[ci[k] + 1]
    out["cikis_gunu"] = tar[ce[k]]
    out["giris"] = P["AO"][ci[k] + 1, cj[k]]
    out["r"] = r[k]
    out["es_ort"] = es_ort[k]
    out["es_n"] = es_n[k]
    out["fark"] = out["r"] - out["es_ort"]
    out["sira"] = H.sira(pos[k], cj[k], r[k], duz[k], kendi[k]) if sira else np.nan
    out["hucre"] = _hucre(out["giris_gunu"])
    out["kova_duzey"] = np.array(["", "OYN", "OYNxMOM", "OYNxMOMxLIK"])[duz[k]]
    out["oyn_kova"] = K["k1"][ci[k], cj[k]]
    out["ay"] = pd.to_datetime(out["giris_gunu"]).dt.strftime("%Y-%m")
    cs = ia_sicrama_cs(P, "iki")
    out["sicrama"] = (cs[ce[k], cj[k]] - cs[ci[k], cj[k]]) > 0     # bilgi: pencerede (t+1 .. çıkış) x3 ya da /3 günü
    say["olculen"] = int(len(out)); say["girdi"] = int(n0)
    out.attrs["sayim"] = say
    cols = IA_SUTUNLAR + [c for c in out.columns if c not in IA_SUTUNLAR]
    return out[cols]


def ia_satirlar(olaylar: pd.DataFrame, h: int = 60, esik: float = IA_ESIK_L, kova: str = "tam",
                haric: Optional[pd.DataFrame] = None, haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0,
                min_es: int = IA_MIN_ES, sira: bool = True, kesik: pd.Timestamp = IA_KESIK,
                P: Optional[Dict[str, Any]] = None, ek_getiri: float = 0.0,
                sicrama: Optional[str] = None) -> pd.DataFrame:
    """Olay listesinden (sütunlar: sembol, t [karar günü]) satır tablosu. Giriş = t+1 açılışı (AO),
    r = AC[t+h] / giriş - 1 (giriş günü + h - 1 kapanışı). Eşler: aynı t, evren, aynı kova, hariç olayı
    [t-haric_geri, t+haric_ileri] aralığında olmayan (varsayılan hariç = olayların kendisi, son 60 gün).
    kova: 'tam' (OYNxMOMxLIK -> OYNxMOM -> OYN düşüşü) ya da 'oyn' (yalnız OYN beşte biri).
    Atılan olay sayıları out.attrs['sayim'] içinde. ek_getiri: YALNIZ kalibrasyon (gömülü etki)."""
    P = P or ia_panel_yukle()
    K = ia_kova(P, esik)
    _girdi_denetle(olaylar, ["sembol", "t"])
    i, j, say = _satir_esle(P, olaylar, "t")
    e = np.where(i >= 0, i + int(h), -1)
    return _cekirdek(P, K, olaylar, i, j, e, haric, haric_geri, haric_ileri, kova, min_es, sira, ek_getiri,
                     kesik, say, sicrama or IA_SICRAMA_MOD)


def ia_satirlar_pencere(olaylar: pd.DataFrame, esik: float = IA_ESIK_L, kova: str = "tam",
                        haric: Optional[pd.DataFrame] = None, haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0,
                        min_es: int = IA_MIN_ES, sira: bool = True, kesik: pd.Timestamp = IA_KESIK,
                        P: Optional[Dict[str, Any]] = None, sicrama: Optional[str] = None) -> pd.DataFrame:
    """Özel pencere (P1, P2): sütunlar sembol, giris_gunu, cikis_gunu. Karar günü t = giriş gününden önceki
    işlem günü; giriş = giris_gunu açılışı (AO), çıkış = cikis_gunu kapanışı (AC). Eşler aynı giriş ve çıkış
    gününde ölçülür. giris_gunu takvimde değilse sonraki işlem günü; cikis_gunu takvimde değilse ÖNCEKİ işlem günü.
    Hariç olaylar sütunu 't' (karar günü) taşımalıdır; varsayılan hariç = bu olayların karar günleri."""
    P = P or ia_panel_yukle()
    K = ia_kova(P, esik)
    _girdi_denetle(olaylar, ["sembol", "giris_gunu", "cikis_gunu"])
    gi, j, say = _satir_esle(P, olaylar, "giris_gunu")
    takv = P["tarih"].to_numpy("datetime64[ns]")
    ct = pd.to_datetime(olaylar["cikis_gunu"]).to_numpy("datetime64[ns]")
    e = np.searchsorted(takv, ct, side="right") - 1
    i = np.where(gi >= 1, gi - 1, -1)
    ol = olaylar.copy()
    return _cekirdek(P, K, ol, i, j, e.astype(np.int64), haric, haric_geri, haric_ileri, kova, min_es, sira,
                     0.0, kesik, say, sicrama or IA_SICRAMA_MOD)


def ia_es_adaylari(sembol: str, t: Any, esik: float = IA_ESIK_L, haric: Optional[pd.DataFrame] = None,
                   haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0, P: Optional[Dict[str, Any]] = None
                   ) -> Dict[str, Any]:
    """Denetim / kesme testi için: karar günü t'de YALNIZ t'ye kadarki bilgiyle seçilen eş adayları (getiri
    filtresinden önce): olayın evren durumu, kova kodları ve üç düzeyde aday sembol listeleri."""
    P = P or ia_panel_yukle(); K = ia_kova(P, esik)
    i, j, _ = _satir_esle(P, pd.DataFrame({"sembol": [sembol], "t": [t]}), "t")
    i, j = int(i[0]), int(j[0])
    if i < 0 or j < 0:
        raise IAHata("olay eşlenemedi")
    if haric is None:
        hi, hj = np.array([i]), np.array([j])
    else:
        hi, hj, _ = _satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0); hi, hj = hi[m], hj[m]
    ex = _haric_matrisi(1, len(P["sem"]), np.array([i]), hi, hj, haric_geri, haric_ileri)[0]
    out = {"evren": bool(K["ev"][i, j]), "k3": int(K["k3"][i, j]), "k2": int(K["k2"][i, j]), "k1": int(K["k1"][i, j])}
    for d in (3, 2, 1):
        kod = K[f"k{d}"][i]
        m = K["ev"][i] & ~ex & (kod == kod[j])
        m[j] = False
        out[f"aday_k{d}"] = [P["sem"][x] for x in np.nonzero(m)[0]]
    return out


def _girdi_denetle(df: pd.DataFrame, gerek: Sequence[str]) -> None:
    if not isinstance(df, pd.DataFrame):
        raise IAHata("olaylar DataFrame olmalı")
    eks = [c for c in gerek if c not in df.columns]
    if eks:
        raise IAHata(f"olaylar tablosunda eksik sütun: {eks}")


# ------------------------------------------------------------------ KARAR İSTATİSTİĞİ
def _kume_kimlik(tarih: pd.Series, kume: str) -> np.ndarray:
    d = pd.to_datetime(tarih)
    if kume == "ay":
        k = d.dt.year * 12 + d.dt.month
    elif kume == "yil":
        k = d.dt.year
    else:
        raise IAHata("kume 'ay' ya da 'yil' olmalı")
    return pd.factorize(k.to_numpy())[0]


def _boot_agirlik(K: int, B: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.multinomial(K, np.full(K, 1.0 / K), size=B).astype(np.float64)


def _boot_ort(deger: np.ndarray, kid: np.ndarray, B: int = IA_B, seed: int = 0,
              W: Optional[np.ndarray] = None) -> np.ndarray:
    K = int(kid.max()) + 1 if len(kid) else 0
    if K == 0:
        return np.full(B, np.nan)
    s = np.bincount(kid, weights=deger, minlength=K); c = np.bincount(kid, minlength=K).astype(float)
    W = _boot_agirlik(K, B, seed) if W is None else W
    with np.errstate(invalid="ignore", divide="ignore"):
        return (W @ s) / (W @ c)


def _p_iki(boot: np.ndarray) -> float:
    b = boot[np.isfinite(boot)]
    if len(b) == 0:
        return float("nan")
    return float(min(1.0, 2 * min((np.sum(b <= 0) + 1) / (len(b) + 1), (np.sum(b >= 0) + 1) / (len(b) + 1))))


def ia_karar_istatistigi(satirlar: pd.DataFrame, yon: str = "yukari", kume: str = "ay", B: int = IA_B,
                         seed: int = 20261207, deger: str = "fark", tarih: str = "giris_gunu") -> Dict[str, Any]:
    """Birleşik ortalama FARK + giriş ayı (ya da yılı) kümeli bootstrap %95 aralık ve iki yanlı p; medyan, SIRA,
    en büyük 10 olayın payı, en büyük 10 hariç işaret, hücre hücre fark + aralık + ters hücre, mutlak sayılar.
    yon: 'yukari' (beklenen > 0) ya da 'kacinma' (beklenen < 0)."""
    if yon not in ("yukari", "kacinma"):
        raise IAHata("yon 'yukari' ya da 'kacinma'")
    s = satirlar[np.isfinite(satirlar[deger].astype(float))].copy()
    n = len(s)
    R: Dict[str, Any] = {"n": n, "yon": yon, "kume": kume, "B": B}
    if n == 0:
        R.update({"fark_ort": None, "ci_alt": None, "ci_ust": None, "p": None})
        return R
    f = s[deger].to_numpy(float)
    kid = _kume_kimlik(s[tarih], kume)
    boot = _boot_ort(f, kid, B, seed)
    R.update({"fark_ort": float(f.mean()), "fark_medyan": float(np.median(f)),
              "ci_alt": float(np.nanpercentile(boot, 2.5)), "ci_ust": float(np.nanpercentile(boot, 97.5)),
              "p": _p_iki(boot), "kume_sayisi": int(kid.max() + 1)})
    if "sira" in s.columns and s["sira"].notna().any():
        R["sira_ort"] = float(s["sira"].mean())
    isaret = 1.0 if yon == "yukari" else -1.0
    o = np.argsort(-isaret * f)
    top = o[:min(10, n)]
    top_toplam = float(f[top].sum()); toplam = float(f.sum())
    R["ilk10_pay"] = float(top_toplam / toplam) if toplam != 0 else None
    kalan = np.delete(f, top)
    R["ilk10_haric_ort"] = float(kalan.mean()) if len(kalan) else None
    R["ilk10_haric_isaret"] = int(np.sign(kalan.mean())) if len(kalan) else None
    # hücreler
    hucre = s["hucre"] if "hucre" in s.columns else pd.Series(_hucre(s[tarih]), index=s.index)
    H, ters = {}, []
    for ad, _, _ in IA_HUCRELER:
        m = (hucre == ad).to_numpy()
        if m.sum() == 0:
            H[ad] = {"n": 0}; continue
        b = _boot_ort(f[m], _kume_kimlik(s[tarih][m], kume), B, seed + 1)
        h = {"n": int(m.sum()), "fark_ort": float(f[m].mean()), "ci_alt": float(np.nanpercentile(b, 2.5)),
             "ci_ust": float(np.nanpercentile(b, 97.5))}
        H[ad] = h
        if h["n"] >= 30 and ((yon == "yukari" and h["ci_ust"] < 0) or (yon == "kacinma" and h["ci_alt"] > 0)):
            ters.append(ad)
    R["hucreler"] = H; R["ters_hucre"] = ters
    R["hucre_sayilari"] = {k: v["n"] for k, v in H.items()}
    if "sicrama" in s.columns:
        m = ~s["sicrama"].astype(bool).to_numpy()
        R["sicrama_olay"] = int((~m).sum())
        if m.sum() > 0 and (~m).sum() > 0:
            b = _boot_ort(f[m], _kume_kimlik(s[tarih][m], kume), B, seed + 2)
            R["sicrama_haric"] = {"n": int(m.sum()), "fark_ort": float(f[m].mean()),
                                  "ci_alt": float(np.nanpercentile(b, 2.5)), "ci_ust": float(np.nanpercentile(b, 97.5))}
    if "r" in s.columns and "es_ort" in s.columns:
        R["mutlak"] = {"olay_r": float(s["r"].mean()), "es_r": float(s["es_ort"].mean()),
                       "olay_arti_pay": float((s["r"] > 0).mean())}
    return R


def ia_seri_istatistik(seri: pd.DataFrame, yon: str = "yukari", kume: str = "ay", B: int = IA_B,
                       seed: int = 20261207) -> Dict[str, Any]:
    """Aylık kesit / takvim dizisi için (sütunlar: tarih, fark): aynı karar istatistiği (her satır bir gözlem)."""
    s = seri.rename(columns={"tarih": "giris_gunu"}).copy()
    return ia_karar_istatistigi(s, yon=yon, kume=kume, B=B, seed=seed)


# ------------------------------------------------------------------ PLASEBO
def _pl_ozet(fark_mat: np.ndarray, kid: np.ndarray, yon: str, B: int, seed: int) -> Dict[str, Any]:
    """fark_mat: (tekrar, olay). Her tekrar için ortalama ve ay kümeli aralık; 'aralık beklenen yönde sıfırı
    kesmiyor' payı ve ortalama yanlılık (puan)."""
    Kc = int(kid.max()) + 1
    W = _boot_agirlik(Kc, B, seed)
    ok = np.isfinite(fark_mat)
    tek = fark_mat.shape[0]
    S = np.zeros((tek, Kc)); C = np.zeros((tek, Kc))
    for r in range(tek):
        m = ok[r]
        S[r] = np.bincount(kid[m], weights=fark_mat[r, m], minlength=Kc)
        C[r] = np.bincount(kid[m], minlength=Kc)
    with np.errstate(invalid="ignore", divide="ignore"):
        bm = (W @ S.T) / (W @ C.T)            # B x tekrar
        ort = S.sum(1) / C.sum(1)
    alt = np.nanpercentile(bm, 2.5, axis=0); ust = np.nanpercentile(bm, 97.5, axis=0)
    if yon == "yukari":
        anl = alt > 0
    else:
        anl = ust < 0
    return {"tekrar": tek, "pay": float(np.mean(anl)), "pay_ters_yon": float(np.mean(ust < 0) if yon == "yukari"
                                                                             else np.mean(alt > 0)),
            "yanlilik": float(np.nanmean(ort) * 100), "yanlilik_sd": float(np.nanstd(ort) * 100),
            "temiz": bool(np.mean(anl) <= 0.10 and abs(np.nanmean(ort) * 100) <= 0.5),
            "olay_basi_gecerli": float(ok.mean())}


def _hazirla_pl(satirlar, esik, haric, haric_geri, haric_ileri, P):
    P = P or ia_panel_yukle()
    K = ia_kova(P, esik)
    takv = P["tarih"].to_numpy("datetime64[ns]")
    i = np.searchsorted(takv, pd.to_datetime(satirlar["t"]).to_numpy("datetime64[ns]"))
    e = np.searchsorted(takv, pd.to_datetime(satirlar["cikis_gunu"]).to_numpy("datetime64[ns]"))
    j = satirlar["sembol"].map(P["j"]).to_numpy().astype(np.int64)
    src = satirlar if haric is None else haric
    hi, hj, _ = _satir_esle(P, src, "t")
    ok = (hi >= 0) & (hj >= 0)
    return P, K, i.astype(np.int64), e.astype(np.int64), j, hi[ok], hj[ok]


def ia_pl1(satirlar: pd.DataFrame, yon: str = "yukari", esik: float = IA_ESIK_L, kova: str = "tam",
           haric: Optional[pd.DataFrame] = None, haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0,
           tekrar: int = 200, seed: int = 11, kume: str = "ay", B: int = IA_B, min_es: int = IA_MIN_ES,
           P: Optional[Dict[str, Any]] = None, olay_farki: bool = False, sicrama: Optional[str] = None
           ) -> Dict[str, Any]:
    """PL1: her ölçülmüş olay yerine aynı (t, çıkış) çiftinde L evreninden, hariç olayı olmayan rastgele hisse;
    eşleri aynı kurala göre (kendisi çıkarılır). haric: hipotezin TÜM olayları (sütun sembol, t; varsayılan
    satirlar). Sonuç: pay (aralık beklenen yönde sıfırı kesmiyor; <= 0,10 olmalı), yanlılık (puan; |.| <= 0,5)."""
    P, K, i, e, j, hi, hj = _hazirla_pl(satirlar, esik, haric, haric_geri, haric_ileri, P)
    T = len(P["tarih"])
    cift, pos = np.unique(i * (T + 1) + e, return_inverse=True)
    ci, ce = cift // (T + 1), cift % (T + 1)
    H = _Havuz(P, K, ci, ce, hi, hj, haric_geri, haric_ileri, ia_sicrama_cs(P, sicrama or IA_SICRAMA_MOD))
    # her çiftin uygun sembolleri (düz dizi + ofset)
    pp, ss = np.nonzero(H.maske)
    cnt = np.bincount(pp, minlength=len(ci)); ofs = np.cumsum(cnt) - cnt
    rng = np.random.default_rng(seed)
    n = len(i)
    duzeyler = (3, 2, 1) if kova == "tam" else (1,)
    F = np.full((tekrar, n), np.nan)
    for r in range(tekrar):
        u = rng.random(n)
        c = cnt[pos]
        sec = ofs[pos] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
        js = ss[np.where(c > 0, sec, 0)]
        rr = H.R[pos, js]
        eo, en, du, _ = H.es(pos, js, rr, duzeyler, min_es)
        f = rr - eo
        f[(c == 0) | (du == 0)] = np.nan
        F[r] = f
    kid = _kume_kimlik(satirlar["giris_gunu"], kume)
    out = _pl_ozet(F, kid, yon, B, seed + 7)
    out["ad"] = "PL1"
    if olay_farki:
        out["F"] = F
    return out


def ia_pl2(satirlar: pd.DataFrame, yon: str = "yukari", esik: float = IA_ESIK_L, kova: str = "tam",
           haric: Optional[pd.DataFrame] = None, haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0,
           uzaklik: int = 120, tekrar: int = 200, seed: int = 22, kume: str = "ay", B: int = IA_B,
           min_es: int = IA_MIN_ES, kesik: pd.Timestamp = IA_KESIK, P: Optional[Dict[str, Any]] = None,
           sicrama: Optional[str] = None) -> Dict[str, Any]:
    """PL2: her ölçülmüş olay için AYNI şirket, o şirketin bütün hipotez olaylarından en az `uzaklik` işlem günü
    uzak rastgele karar günü (evrende, geçerli giriş barı, aynı pencere uzunluğu, kesiği aşmayan); 200 tekrar.
    Olay etkisi = gerçek - PL2: olay başına d = fark - (o olayın PL2 farklarının ortalaması); ay kümeli aralık."""
    P, K, i, e, j, hi, hj = _hazirla_pl(satirlar, esik, haric, haric_geri, haric_ileri, P)
    T, N = len(P["tarih"]), len(P["sem"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    # şirketin olaylarına uzaklık maskesi (yakın = |gün - olay| < uzaklik)
    Ev = np.zeros((T + 2 * uzaklik, N), np.int32)
    np.add.at(Ev, (hi + uzaklik, hj), 1)
    cs = np.cumsum(Ev, axis=0)
    cs = np.vstack([np.zeros((1, N), cs.dtype), cs])
    rows = np.arange(T) + uzaklik
    yakin = (cs[rows + uzaklik] - cs[rows - uzaklik + 1]) > 0   # [t-(u-1), t+(u-1)]
    del Ev, cs
    dl = e - i
    n = len(i)
    F = np.full((tekrar, n), np.nan)
    rng = np.random.default_rng(seed)
    duzeyler = (3, 2, 1) if kova == "tam" else (1,)
    for d in np.unique(dl):
        olay = np.nonzero(dl == d)[0]
        gun = np.arange(T)
        sinir = (gun + d <= son) & (gun + 1 < T)
        uyg = K["ev"] & ~yakin & sinir[:, None]
        uyg[:-1] &= P["gec"][1:]
        uyg[-1] = False
        H = _Havuz(P, K, gun[sinir], gun[sinir] + d, hi, hj, haric_geri, haric_ileri,
                   ia_sicrama_cs(P, sicrama or IA_SICRAMA_MOD))
        satir_idx = np.full(T, -1); satir_idx[gun[sinir]] = np.arange(sinir.sum())
        Rv = np.zeros((T, N), bool); Rv[gun[sinir]] = H.maske     # olaysız gün havuzda olmalı (sıçramasız dahil)
        uyg &= Rv
        del Rv
        js_, ts_ = np.nonzero(uyg.T)              # sembol sırasıyla
        cnt = np.bincount(js_, minlength=N); ofs = np.cumsum(cnt) - cnt
        jo = j[olay]; c = cnt[jo]
        for r in range(tekrar):
            u = rng.random(len(olay))
            sec = ofs[jo] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
            tt = ts_[np.where(c > 0, sec, 0)]
            p = satir_idx[tt]
            rr = H.R[p, jo]
            eo, en, du, _ = H.es(p, jo, rr, duzeyler, min_es)
            f = rr - eo
            f[(c == 0) | (du == 0)] = np.nan
            F[r, olay] = f
    kid = _kume_kimlik(satirlar["giris_gunu"], kume)
    oz = _pl_ozet(F, kid, yon, B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        say_ok = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(say_ok > 0, np.nansum(F, axis=0) / np.maximum(say_ok, 1), np.nan)   # olay başına PL2
    gercek = satirlar["fark"].to_numpy(float)
    dd = gercek - pl2_olay
    ok = np.isfinite(dd)
    b = _boot_ort(dd[ok], kid[ok], B, seed + 9) if ok.any() else np.full(B, np.nan)
    return {"ad": "PL2", "tekrar": tekrar, "uzaklik": uzaklik, "ort": float(np.nanmean(F)),
            "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))),
            "gercek_eksi_pl2": float(dd[ok].mean()) if ok.any() else None,
            "alt": float(np.nanpercentile(b, 2.5)), "ust": float(np.nanpercentile(b, 97.5)), "p": _p_iki(b),
            "olay_pl2_yok": int((~ok).sum()), "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"]}


# ------------------------------------------------------------------ DOZ
def ia_doz(satirlar: pd.DataFrame, doz: str, deger: str = "fark") -> Dict[str, Any]:
    """PL3 (bilgi): Spearman sıra korelasyonu (doz büyüdükçe FARK artıyor mu)."""
    from scipy.stats import spearmanr
    s = satirlar[[doz, deger]].dropna()
    if len(s) < 10 or s[doz].nunique() < 2:
        return {"doz": doz, "n": int(len(s)), "rho": None, "p": None}
    rho, p = spearmanr(s[doz], s[deger])
    return {"doz": doz, "n": int(len(s)), "rho": float(rho), "p": float(p)}


# ------------------------------------------------------------------ OLASILIK TABLOSU
def _ileri_ekstrem(P, ufuk: int) -> Tuple[np.ndarray, np.ndarray]:
    a = f"ileri:{ufuk}:{P['_kimlik']}"
    if a in _IA_BELLEK:
        return _IA_BELLEK[a]
    df = pd.DataFrame(P["ACf"][::-1])
    mx = df.rolling(ufuk, min_periods=ufuk).max().to_numpy()[::-1]   # mx[k] = max ACf[k .. k+ufuk-1]
    mn = df.rolling(ufuk, min_periods=ufuk).min().to_numpy()[::-1]
    _IA_BELLEK[a] = (mx, mn)
    return mx, mn


def ia_olasilik(olaylar: pd.DataFrame, esik: float = IA_ESIK_L, ufuk: int = 250,
                haric: Optional[pd.DataFrame] = None, haric_geri: int = IA_HARIC_GERI, haric_ileri: int = 0,
                kesik: pd.Timestamp = IA_KESIK, kume: str = "ay", B: int = IA_B, seed: int = 33,
                P: Optional[Dict[str, Any]] = None, sicrama: Optional[str] = None) -> Dict[str, Any]:
    """Olasılık tablosu (sütunlar sembol, t). Pencere giriş günü .. giriş+ufuk-1 (kesiği aşan olay girmez).
    'ikiye katladı' = pencerede en yüksek kapanış >= 2 x giriş; 'yarıya indi' = en düşük kapanış <= 0,5 x giriş;
    ayrıca son gün kapanışına göre. Eş payı: aynı gün, L evreni, aynı OYN beşte biri, hariç olayı olmayan.
    KAT = olay payı / eş payı; ay kümeli %95 aralık."""
    P = P or ia_panel_yukle()
    K = ia_kova(P, esik)
    i, j, say = _satir_esle(P, olaylar, "t")
    T = len(P["tarih"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(kesik), side="right") - 1)
    ok = (i >= 0) & (j >= 0) & (i + ufuk <= son)
    ii = np.where(ok, i, 0); jj = np.where(ok, j, 0)
    ok &= K["ev"][ii, jj] & P["gec"][np.minimum(ii + 1, T - 1), jj]
    sic = ia_sicrama_cs(P, sicrama or IA_SICRAMA_MOD)
    sic_atilan = 0
    if sic is not None:
        ii = np.where(ok, i, 0); jj = np.where(ok, j, 0)
        sm = ok & ((sic[np.minimum(ii + ufuk, T - 1), jj] - sic[ii, jj]) > 0)
        sic_atilan = int(sm.sum()); ok &= ~sm
    i, j = i[ok], j[ok]
    hi, hj, _ = _satir_esle(P, olaylar if haric is None else haric, "t")
    m0 = (hi >= 0) & (hj >= 0); hi, hj = hi[m0], hj[m0]
    mx, mn = _ileri_ekstrem(P, ufuk)
    gun, pos = np.unique(i, return_inverse=True)
    AO1 = P["AO"][gun + 1]
    with np.errstate(invalid="ignore"):
        Y = {"p100": mx[gun + 1] >= 2 * AO1, "p50": mn[gun + 1] <= 0.5 * AO1,
             "p100_son": P["ACf"][gun + ufuk] >= 2 * AO1, "p50_son": P["ACf"][gun + ufuk] <= 0.5 * AO1}
    excl = _haric_matrisi(len(gun), len(P["sem"]), gun, hi, hj, haric_geri, haric_ileri)
    maske = K["ev"][gun] & P["gec"][gun + 1] & np.isfinite(mx[gun + 1]) & np.isfinite(AO1) & ~excl
    if sic is not None:
        maske &= (sic[gun + ufuk] - sic[gun]) == 0
    kod = K["k1"][gun]
    satir = np.repeat(np.arange(len(gun)), maske.shape[1]).reshape(maske.shape)
    g = (satir * 5 + np.where(kod >= 0, kod, 0))[maske]
    Cn = np.bincount(g, minlength=len(gun) * 5).reshape(-1, 5)
    kk = kod[pos, j].astype(np.int64)
    kendi = maske[pos, j]
    out: Dict[str, Any] = {"ufuk": ufuk, "n": int(len(i)), "atilan_kesik_ya_da_evren": int((~ok).sum()) - sic_atilan,
                           "sicrama_atilan": sic_atilan}
    if len(i) == 0:
        return out
    kid = _kume_kimlik(pd.Series(P["tarih"][i + 1]), kume)
    W = _boot_agirlik(int(kid.max()) + 1, B, seed)
    for ad, Ym in Y.items():
        hit = Ym[pos, j].astype(float)
        Sh = np.bincount(g, weights=Ym[maske].astype(float), minlength=len(gun) * 5).reshape(-1, 5)
        n_es = Cn[pos, kk] - kendi
        with np.errstate(invalid="ignore", divide="ignore"):
            pes = (Sh[pos, kk] - np.where(kendi, hit, 0)) / n_es
        v = np.isfinite(pes) & (n_es > 0)
        Kc = int(kid.max()) + 1
        so = np.bincount(kid[v], weights=hit[v], minlength=Kc); se = np.bincount(kid[v], weights=pes[v], minlength=Kc)
        with np.errstate(invalid="ignore", divide="ignore"):
            kb = (W @ so) / (W @ se)
        po, pe = float(hit[v].mean()), float(pes[v].mean())
        out[f"{ad}_olay"] = po; out[f"{ad}_es"] = pe
        kat = po / pe if pe > 0 else None
        nm = {"p100": "kat100", "p50": "kat50", "p100_son": "kat100_son", "p50_son": "kat50_son"}[ad]
        out[nm] = kat
        out[nm + "_alt"] = float(np.nanpercentile(kb, 2.5)); out[nm + "_ust"] = float(np.nanpercentile(kb, 97.5))
    return out


# ------------------------------------------------------------------ AYLIK KESİT (P4)
def ia_aylik_panel(P: Optional[Dict[str, Any]] = None, esik: float = IA_ESIK_L,
                   kesik: pd.Timestamp = IA_KESIK) -> Dict[str, pd.DataFrame]:
    """Ay x sembol: getiri (ayın ilk günü açılışı AO -> son günü kapanışı AC; giriş barı geçersizse NaN),
    karar günü (önceki ayın son işlem günü) evren ve OYN beşte biri. Başka pazar için önce ia_panel_kur."""
    P = P or ia_panel_yukle()
    K = ia_kova(P, esik)
    tar = P["tarih"]
    ay = tar.to_period("M")
    s = pd.Series(np.arange(len(tar)), index=tar)
    ilk = s.groupby(ay).min(); sonu = s.groupby(ay).max()
    satir = []
    for k in range(1, len(ilk)):
        a, b = int(ilk.iloc[k]), int(sonu.iloc[k])
        if tar[b] > kesik:
            continue
        satir.append((ilk.index[k], a - 1, a, b))
    aylar = [x[0].to_timestamp() for x in satir]
    t_ = np.array([x[1] for x in satir]); a_ = np.array([x[2] for x in satir]); b_ = np.array([x[3] for x in satir])
    with np.errstate(invalid="ignore", divide="ignore"):
        g = P["ACf"][b_] / P["AO"][a_] - 1.0
    g = np.where(P["gec"][a_], g, np.nan)
    sem = P["sem"]
    return {"getiri": pd.DataFrame(g, index=aylar, columns=sem),
            "oyn": pd.DataFrame(K["k1"][t_], index=aylar, columns=sem),
            "evren": pd.DataFrame(K["ev"][t_], index=aylar, columns=sem),
            "karar_gunu": pd.Series(tar[t_], index=aylar)}


def ia_aylik_kesit(sinyal: pd.DataFrame, getiri: pd.DataFrame, oyn: pd.DataFrame, evren: pd.DataFrame,
                   n_dilim: int = 5, min_hisse: int = 10, pazar: str = "ABD") -> pd.DataFrame:
    """Her ay, evrende ve aynı OYN beşte biri içinde sinyalin üst beşte biri eksi alt beşte biri (o ayın getirisi);
    ayın değeri = OYN dilimlerinin ortalaması. Sinyal karar gününde bilinen değer olmalı (çağıran sorumlu).
    Dönüş: tarih, fark, n_dilim, n_hisse, pazar (ia_seri_istatistik'e verilir)."""
    ortak = sinyal.index.intersection(getiri.index)
    sut = sinyal.columns.intersection(getiri.columns)
    satir = []
    for d in ortak:
        x = sinyal.loc[d, sut].to_numpy(float); y = getiri.loc[d, sut].to_numpy(float)
        o = oyn.loc[d, sut].to_numpy(); ev = evren.loc[d, sut].to_numpy(bool)
        ok = ev & np.isfinite(x) & np.isfinite(y) & (o >= 0)
        farklar = []; nh = 0
        for q in range(5):
            m = ok & (o == q)
            if m.sum() < min_hisse:
                continue
            xs, ys = x[m], y[m]
            rk = np.argsort(np.argsort(xs, kind="stable"), kind="stable")
            dil = np.floor(rk * n_dilim / len(xs)).astype(int)
            farklar.append(ys[dil == n_dilim - 1].mean() - ys[dil == 0].mean()); nh += int(m.sum())
        if farklar:
            satir.append({"tarih": d, "fark": float(np.mean(farklar)), "n_dilim": len(farklar), "n_hisse": nh,
                          "pazar": pazar})
    return pd.DataFrame(satir)


# ------------------------------------------------------------------ YAZMA
def ia_csv_yaz(satirlar: pd.DataFrame, yol: str) -> str:
    """Olay satırları (zorunlu sütunlar önde). Yol IA_SCR altında olmalı (ham satır repoya girmez)."""
    tam = os.path.abspath(yol)
    if not tam.startswith(os.path.abspath(IA_SCR)):
        raise IAHata(f"olay satırları yalnız IA_SCR altına yazılır: {tam}")
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    cols = [c for c in IA_SUTUNLAR if c in satirlar.columns] + [c for c in satirlar.columns if c not in IA_SUTUNLAR]
    satirlar[cols].to_csv(tam, index=False)
    return tam


def ia_json_temiz(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): ia_json_temiz(v) for k, v in x.items() if k != "F"}
    if isinstance(x, (list, tuple)):
        return [ia_json_temiz(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    return x


# ------------------------------------------------------------------ KARAR ÖNERİSİ
def ia_oneri_karar(ist: Dict[str, Any], pl1: Optional[Dict[str, Any]] = None, pl2: Optional[Dict[str, Any]] = None,
                   anlamli: float = 0.05, min_n: int = 100) -> Dict[str, Any]:
    """İş tanımındaki KARAR maddesinin mekanik önerisi (karar ana modelindir). ADAY / TUTMADI / ÖLÇÜLEMEDİ / TERS;
    iş tanımında yer almayan durum (aralık anlamlı ama başka bir ADAY şartı eksik) 'BELİRSİZ' + eksik şartlar."""
    yon = ist["yon"]; n = ist.get("n", 0)
    alt, ust = ist.get("ci_alt"), ist.get("ci_ust")
    if not n or alt is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["olay yok"]}
    yukari = yon == "yukari"
    anl_beklenen = (alt > 0) if yukari else (ust < 0)
    anl_ters = (ust < 0) if yukari else (alt > 0)
    eksik = []
    if ist.get("ters_hucre"):
        eksik.append(f"ters hücre {ist['ters_hucre']}")
    if pl1 is not None and not pl1.get("temiz", False):
        eksik.append("PL1 kusurlu (CETVEL KUSURLU)")
    if pl2 is not None:
        a2, u2 = pl2.get("alt"), pl2.get("ust")
        if a2 is None or not ((a2 > 0) if yukari else (u2 < 0)):
            eksik.append("gerçek - PL2 anlamlı değil")
    isaret = 1 if yukari else -1
    if ist.get("ilk10_haric_isaret") != isaret:
        eksik.append("en büyük 10 hariç işaret değişiyor")
    so = ist.get("sira_ort")
    if so is not None and not ((so > 0) if yukari else (so < 0)):
        eksik.append("ortalama SIRA ters yönde")
    if n < min_n:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {min_n}"] + eksik}
    if pl1 is not None and not pl1.get("temiz", False):
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["CETVEL KUSURLU (PL1)"] + eksik}
    if anl_beklenen:
        return {"karar": "ADAY" if not eksik else "BELİRSİZ", "neden": eksik}
    if anl_ters:
        return {"karar": "TERS", "neden": eksik}
    uc = ust if yukari else -alt
    if uc < anlamli:
        return {"karar": "TUTMADI", "neden": [f"beklenen uç {uc:.4f} < {anlamli}"]}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"aralık geniş (beklenen uç {uc:.4f} >= {anlamli})"]}


# ------------------------------------------------------------------ KALİBRASYON
def ia_rastgele_olaylar(n: int, seed: int, esik: float = IA_ESIK_L, h: int = 60, P=None,
                        ay_sekil: float = 0.3, gun_ay: int = 3) -> pd.DataFrame:
    """Olaysız rastgele olay kümesi: aylara kümelenmiş (ay ağırlığı Gamma(ay_sekil)), her ayda en çok `gun_ay`
    gün, gün içinde L evreninden rastgele hisse (geçerli giriş barı, kesiği aşmayan pencere)."""
    P = P or ia_panel_yukle(); K = ia_kova(P, esik)
    rng = np.random.default_rng(seed)
    T = len(P["tarih"])
    son = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(IA_KESIK), side="right") - 1)
    gunler = np.arange(IA_MIN_GECERLI + 60, son - h)
    ay = P["tarih"][gunler].to_period("M")
    aylar, ay_id = np.unique(ay.astype(str), return_inverse=True)
    w = rng.gamma(ay_sekil, 1.0, len(aylar)); w /= w.sum()
    say = rng.multinomial(n, w)
    sat = []
    for a in np.nonzero(say)[0]:
        g_ay = gunler[ay_id == a]
        secg = rng.choice(g_ay, size=min(gun_ay, len(g_ay)), replace=False)
        gsec = rng.choice(secg, size=say[a], replace=True)
        for g in np.unique(gsec):
            k = int((gsec == g).sum())
            uygun = np.nonzero(K["ev"][g] & P["gec"][g + 1])[0]
            js = rng.choice(uygun, size=min(k, len(uygun)), replace=False)
            sat.extend((P["sem"][x], P["tarih"][g]) for x in js)
    return pd.DataFrame(sat, columns=["sembol", "t"])


def ia_kalibrasyon(nler=(100, 300, 1000), tekrar: int = 300, etkiler=(0.03, 0.05, 0.10), seed: int = 5,
                   esik: float = IA_ESIK_L, h: int = 60, B: int = IA_B, P=None) -> Dict[str, Any]:
    """Gerçek panelde, olaysız rastgele kümelerde: yanlış ADAY payı (yukarı ve kaçınma yönleri ayrı) ve gömülü
    +3 / +5 / +10 puan 60 günlük üstünlüğü yakalama payı. ADAY ölçütü: aralık + ters hücre yok + en büyük 10
    hariç işaret + SIRA (plasebo bu kalibrasyonun kendisidir; PL1 ayrı ölçülür)."""
    P = P or ia_panel_yukle(); ia_kova(P, esik)
    sonuc: Dict[str, Any] = {"tekrar": tekrar, "h": h, "esik": esik, "nler": {}}
    for n in nler:
        kay = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0,
               "yanlis_aralik_kacinma": 0, "ters_hucre_yukari": 0, "ort_n": [], "ort_fark": [],
               "yakala": {str(d): {"aday": 0, "aralik": 0} for d in etkiler}, "gecerli_tekrar": 0}
        t0 = time.time()
        for r in range(tekrar):
            ol = ia_rastgele_olaylar(n, seed * 100003 + n * 7 + r, esik, h, P)
            s0 = ia_satirlar(ol, h=h, esik=esik, P=P)
            if len(s0) < 10:
                continue
            kay["gecerli_tekrar"] += 1
            kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
            for yon in ("yukari", "kacinma"):
                ist = ia_karar_istatistigi(s0, yon=yon, B=B, seed=r)
                k = ia_oneri_karar(ist, min_n=0)
                if k["karar"] == "ADAY":
                    kay[f"yanlis_aday_{yon}"] += 1
                if (yon == "yukari" and ist["ci_alt"] > 0) or (yon == "kacinma" and ist["ci_ust"] < 0):
                    kay[f"yanlis_aralik_{yon}"] += 1
                if yon == "yukari" and ist["ters_hucre"]:
                    kay["ters_hucre_yukari"] += 1
            for d in etkiler:
                s1 = ia_satirlar(ol, h=h, esik=esik, P=P, ek_getiri=d)
                ist = ia_karar_istatistigi(s1, yon="yukari", B=B, seed=r)
                if ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                    kay["yakala"][str(d)]["aday"] += 1
                if ist["ci_alt"] > 0:
                    kay["yakala"][str(d)]["aralik"] += 1
            if (r + 1) % 50 == 0:
                _log.info("kalibrasyon n=%d: %d / %d (%.0f sn)", n, r + 1, tekrar, time.time() - t0)
        g = max(kay["gecerli_tekrar"], 1)
        oz = {"gecerli_tekrar": kay["gecerli_tekrar"], "olculen_n_ortanca": float(np.median(kay["ort_n"])),
              "fark_ort_ortalama": float(np.mean(kay["ort_fark"]) * 100),
              "yanlis_aday_yukari": kay["yanlis_aday_yukari"] / g, "yanlis_aday_kacinma": kay["yanlis_aday_kacinma"] / g,
              "yanlis_aralik_yukari": kay["yanlis_aralik_yukari"] / g,
              "yanlis_aralik_kacinma": kay["yanlis_aralik_kacinma"] / g,
              "ters_hucre_yukari": kay["ters_hucre_yukari"] / g,
              "yakala": {d: {"aday": v["aday"] / g, "aralik": v["aralik"] / g} for d, v in kay["yakala"].items()},
              "sure_sn": round(time.time() - t0, 1)}
        sonuc["nler"][str(n)] = oz
        _log.info("n=%d: %s", n, json.dumps(oz))
    return sonuc


def ia_pl1_kalibrasyon(nler=(300, 1000), kume_sayisi: int = 20, tekrar: int = 200, seed: int = 9, P=None
                       ) -> Dict[str, Any]:
    """PL1'in olaysız rastgele kümelerdeki davranışı: her küme için PL1 payı ve yanlılığı."""
    P = P or ia_panel_yukle()
    out = {}
    for n in nler:
        paylar, yan, temiz, sure = [], [], [], []
        for k in range(kume_sayisi):
            ol = ia_rastgele_olaylar(n, seed * 7919 + n + k, P=P)
            s = ia_satirlar(ol, P=P, sira=False)
            t0 = time.time()
            p = ia_pl1(s, yon="yukari", tekrar=tekrar, seed=k, P=P)
            sure.append(time.time() - t0)
            paylar.append(p["pay"]); yan.append(p["yanlilik"]); temiz.append(p["temiz"])
        out[str(n)] = {"kume": kume_sayisi, "pay_ort": float(np.mean(paylar)), "pay_max": float(np.max(paylar)),
                       "yanlilik_ort": float(np.mean(yan)), "yanlilik_abs_max": float(np.max(np.abs(yan))),
                       "temiz_pay": float(np.mean(temiz)), "pl1_sure_sn_ort": float(np.mean(sure))}
        _log.info("PL1 kalibrasyon n=%d: %s", n, out[str(n)])
    return out


def ia_kesme_gercek(kesimler=("2016-06-30", "2020-03-16", "2024-11-29"), esik: float = IA_ESIK_L,
                    n_olay: int = 30, seed: int = 4) -> Dict[str, Any]:
    """Gerçek panelde KESME testi: veri kesim gününde fiziksel kesilip panel yeniden kurulur; kesim gününe kadarki
    evren / kova / DV20 / OYN / MOM ve kesim günündeki rastgele olayların eş adayları tam panelle birebir aynı mı."""
    P = ia_panel_yukle(); K = ia_kova(P, esik)
    d = pickle.load(open(IA_FIYAT, "rb"))["veri"]
    rng = np.random.default_rng(seed)
    out = {}
    for ks in kesimler:
        kt = pd.Timestamp(ks)
        c = int(np.searchsorted(P["tarih"], kt, side="right") - 1)
        kt = P["tarih"][c]
        kesik_veri = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        Pk = ia_panel_kur(kesik_veri, ad="kesme", kesik=kt)
        Kk = ia_kova(Pk, esik)
        jmap = np.array([P["j"][s] for s in Pk["sem"]])
        fark = {}
        for ad in ("ev", "k1", "k2", "k3"):
            fark[ad] = int((K[ad][: c + 1][:, jmap] != Kk[ad]).sum())
        for ad in ("dv20", "oyn60", "mom60"):
            a, b = P[ad][: c + 1][:, jmap], Pk[ad]
            fark[ad] = int((~np.isclose(a, b, equal_nan=True, rtol=1e-12, atol=0)).sum())
        uygun = np.nonzero(Kk["ev"][c])[0]
        ss = [Pk["sem"][x] for x in rng.choice(uygun, size=min(n_olay, len(uygun)), replace=False)]
        olay_fark = sum(int(ia_es_adaylari(s, kt, esik, P=P) != ia_es_adaylari(s, kt, esik, P=Pk)) for s in ss)
        out[str(kt.date())] = {"satir": c + 1, "sembol": len(Pk["sem"]), "hucre_karar": int((c + 1) * len(Pk["sem"])),
                               "fark": fark, "olay": len(ss), "olay_es_aday_fark": olay_fark}
        _log.info("kesme %s: %s", kt.date(), out[str(kt.date())])
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ia(_once=_CK_ONCE_IA, _dosya="iz_ara_cetvel.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_IA", {})
    atla = ("_CK_ONCE_IA", "_CK_KAYIT_IA", "_cakisma_kontrol_ia", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "time", "pickle", "logging", "argparse", "annotations", "Any", "Dict",
           "List", "Optional", "Sequence", "Tuple", "_h", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ia()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama ortak cetveli (T0a)")
    ap.add_argument("komut", choices=["hazirla", "kalibre", "pl1kal", "bilgi", "kesme"])
    ap.add_argument("--tekrar", type=int, default=300)
    ap.add_argument("--nler", default="100,300,1000")
    a = ap.parse_args(argv)
    od = os.path.join(IA_SCR, "cetvel"); os.makedirs(od, exist_ok=True)
    try:
        P = ia_panel_yukle()
        if a.komut == "hazirla":
            for e in (IA_ESIK_KUCUK, IA_ESIK_L, IA_ESIK_B):
                ia_kova(P, e)
            return 0
        if a.komut == "bilgi":
            for e in (IA_ESIK_KUCUK, IA_ESIK_L, IA_ESIK_B):
                K = ia_kova(P, e)
                print(e, "günlük evren ortancası", int(np.median(K["ev"].sum(1))))
            return 0
        if a.komut == "kalibre":
            nl = tuple(int(x) for x in a.nler.split(","))
            R = ia_kalibrasyon(nler=nl, tekrar=a.tekrar, P=P)
            R["surum"] = IA_SURUM
            yol = os.path.join(od, f"kalibrasyon_{'_'.join(map(str, nl))}.json")
            json.dump(ia_json_temiz(R), open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(json.dumps(ia_json_temiz(R), ensure_ascii=False, indent=1))
            return 0
        if a.komut == "kesme":
            R = ia_kesme_gercek()
            json.dump(ia_json_temiz(R), open(os.path.join(od, "kesme.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            print(json.dumps(R, ensure_ascii=False, indent=1))
            top = sum(sum(v["fark"].values()) + v["olay_es_aday_fark"] for v in R.values())
            return 0 if top == 0 else 4
        if a.komut == "pl1kal":
            R = ia_pl1_kalibrasyon(P=P)
            json.dump(ia_json_temiz(R), open(os.path.join(od, "pl1_kalibrasyon.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            print(json.dumps(R, ensure_ascii=False, indent=1))
            return 0
    except IAHata as e:
        _log.error("%s", e)
        return 2
    return 1


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
