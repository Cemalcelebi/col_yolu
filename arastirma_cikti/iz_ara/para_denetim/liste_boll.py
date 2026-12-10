# -*- coding: utf-8 -*-
"""
SEÇİLMİŞ LİSTE + YALNIZ BOLLINGER AL-SAT (ABD; 2021 - 2026) — 10 Aralık 2026.

İş tanımı ve ön kayıt (tek kaynak; değişmez): arastirma_cikti/iz_ara/IZ_ARA7_LISTE_BOLL_IS_TANIMI_2026-12-10.md (7f28e1a).
Cemal'in sorusu: her yıl başında 'sıkı dosya' puanıyla 20 hisselik liste yapılsa ve yalnız bu hisselerde düzeltilmiş
Bollinger al-sat kuralı uygulansa sonuç ne olurdu (özellikle 2026).

Komutlar (sıra bağlayıcı):
  test     A0.5 kural makinesi sağlaması (Ç386 ham tablo + Ç394 temiz tablo, satır satır) + sentetik birim testleri
  hazirla  A0.1 - A0.4 (getirisiz): XBRL (bilgi <= 2026-06-30), ay sonu satırları 2022-12 .. 2026-06 kurucu kodla
           (iz_ara4_oynak; işlevler değiştirilmeden), A0.2 kurucu sağlaması (2024-12, 2022-12), A0.3 kesme (2025-12-31)
  liste    6 yılın listesi + uygun / işaretli havuz + bilgi kolu listeleri (getirisiz); liste dosyası yazılır
  kos      test + hazirla + liste geçmeden çalışmaz; makine, para, karşılaştırmalar, rapor
Koşu: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=$SCR/iz_ara python -I para_denetim/liste_boll.py <komut>
Ara veri: $SCR/denet_para/liste_boll/ (repoya girmez). Öneri DEĞİLDİR. Veride batan şirket YOK.
"""
from __future__ import annotations

_CK_ONCE_LB = {k: id(v) for k, v in globals().items()}

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import gc
import json
import time
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_BURADA = os.path.dirname(os.path.abspath(__file__))
_IZ_ARA = os.path.dirname(_BURADA)
_KOK = os.path.dirname(os.path.dirname(_IZ_ARA))
for _p in (_IZ_ARA, _BURADA, _KOK):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import iz_ara7_para as PA      # noqa: E402  (değiştirilmez)
import iz_ara7_boll as B7      # noqa: E402  (değiştirilmez)
import iz_ara_cetvel as IA     # noqa: E402  (değiştirilmez)

# ------------------------------------------------------------------ YOLLAR
LB_IS_TANIMI = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_IS_TANIMI_2026-12-10.md")
LB_DIR = os.path.join(PA.PA_SCR, "denet_para", "liste_boll")
LB_SONUC = os.path.join(_BURADA, "liste_boll_sonuc.json")
LB_RAPOR = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_RAPOR.md")
LB_ISLEM_MD = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_2026_ISLEMLER.md")
LB_T4 = os.path.join(PA.PA_IA_SCR, "t4")
LB_K1 = os.path.join(LB_T4, "satir_k1.parquet")
LB_K2 = os.path.join(LB_T4, "satir_k2_tam.parquet")
LB_XBRL = os.path.join(LB_DIR, "xbrl_lb.parquet")
LB_SATIR = os.path.join(LB_DIR, "satir_lb.parquet")
LB_SATIR_KESME = os.path.join(LB_DIR, "satir_lb_kesme.parquet")
LB_TEST_JSON = os.path.join(LB_DIR, "test.json")
LB_HAZIRLA_JSON = os.path.join(LB_DIR, "hazirla.json")
LB_LISTE_JSON = os.path.join(LB_DIR, "liste.json")
LB_LISTELER = os.path.join(LB_DIR, "listeler.parquet")
LB_HAVUZ = os.path.join(LB_DIR, "havuz.parquet")
LB_BILGI_LISTE = os.path.join(LB_DIR, "listeler_bilgi.parquet")
LB_ISLEMLER = os.path.join(LB_DIR, "islemler_liste.parquet")
LB_PARA_DIZI = os.path.join(LB_DIR, "para_dizi.json")
LB_HAM_C1 = os.path.join(PA.PA_IA_SCR, "t7b", "islem_ham_C1.parquet")
LB_C1 = os.path.join(PA.PA_IA_SCR, "t7b", "islem_C1.parquet")
LB_ES_C1 = os.path.join(PA.PA_IA_SCR, "t7b", "es_C1.npz")
LB_TEMIZ = os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet")

# ------------------------------------------------------------------ SABİTLER (iş tanımı; değişmez)
LB_SURUM = "liste_boll 1.0 (2026-12-10; iş tanımı 7f28e1a)"
LB_YILLAR = list(range(2021, 2027))
LB_BLOK2 = list(range(2015, 2021))
LB_N = 20
LB_NT = 200
LB_RAST_TOHUM = 20261210
LB_BILGI_SON = pd.Timestamp("2026-06-30")       # kurulan en geç ay sonu satırı (çeyrek kolu 2026-06)
LB_KUR_BAS = pd.Timestamp("2022-12-01")
LB_KESME = pd.Timestamp("2025-12-31")
LB_PD_ALT, LB_PD_UST = 1e8, 5e9
LB_DV_ALT = 1e6
LB_GELIR_ONCE = 1e6
LB_ALANLAR = ("b_tb", "b_gb", "t_pd_alt50", "t_veri_yok", "t_finans", "q_gelir", "q_gelir_once", "q_fk", "ttm_ocf",
              "pay_t", "pay_once", "ozk", "borc", "nakit", "pd", "tepe_oran", "dv20", "sg60", "b_raf", "b_s3",
              "t_seyrelme20", "t_ozkaynak_eksi")
LB_KIRMIZI = ("b_raf", "b_s3", "t_seyrelme20", "t_ozkaynak_eksi")
LB_SATIR_SUT = ("sembol", "t", "ay", "ngec", "sic") + LB_ALANLAR

lb_log = logging.getLogger("liste_boll")
if not lb_log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s lb %(levelname)s %(message)s", "%H:%M:%S"))
    lb_log.addHandler(_h)
    lb_log.setLevel(logging.INFO)


class LBHata(RuntimeError):
    pass


def lb_dosya_log(ad: str) -> None:
    os.makedirs(LB_DIR, exist_ok=True)
    for h in list(lb_log.handlers):
        if isinstance(h, logging.FileHandler):
            lb_log.removeHandler(h)
    fh = logging.FileHandler(os.path.join(LB_DIR, f"{ad}.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s lb %(levelname)s %(message)s", "%H:%M:%S"))
    lb_log.addHandler(fh)


def lb_json_yaz(obj: Any, yol: str) -> None:
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(PA.pa_json(obj), f, ensure_ascii=False, indent=1)


def lb_json_oku(yol: str) -> Dict[str, Any]:
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ PANEL / ÇEKİRDEK
class Ortam:
    """Gerçek panel + Bollinger dizileri (makine girdileri)."""

    def __init__(self):
        P, K = PA.pa_panel()
        self.P = P
        self.ev = K["ev"]
        self.AO, self.ACf, self.gec = P["AO"], P["ACf"], P["gec"]
        self.Hf, self.Lf = B7.b7_hl_yukle(P)
        self.T, self.N = self.ACf.shape
        self.son = self.T - 1
        self.tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
        self.yil = np.array([int(str(t)[:4]) for t in self.tar])
        self.sem = np.array(list(P["sem"]))
        self.jmap = {s: i for i, s in enumerate(self.sem)}
        t0 = time.time()
        self.ALT, self.UST = B7.b7_bant(self.ACf, self.gec)
        self.alt, self.ust = B7.b7_temas(self.Hf, self.Lf, self.ALT, self.UST, self.gec, "C1")
        self.sig = B7.b7_ham_sinyal(self.ACf, self.AO, self.gec, self.ALT, self.alt, self.ev)
        self.nx = B7.b7_sonraki(self.ust)
        self.LA = son_alt_satir(self.alt)
        self.cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
        sj, st = np.nonzero(self.sig.T)
        b = np.searchsorted(sj, np.arange(self.N), side="left"); e = np.searchsorted(sj, np.arange(self.N), side="right")
        self.ts = [st[b[j]:e[j]] for j in range(self.N)]
        lb_log.info("ortam: %d gün x %d hisse; bant + sinyal %.0f sn", self.T, self.N, time.time() - t0)

    def ix(self, s: str, side: str = "left") -> int:
        return int(np.searchsorted(self.tar, np.datetime64(s), side=side))

    def yil_sinir(self, y: int) -> Tuple[int, int]:
        return self.ix(f"{y}-01-01"), self.ix(f"{y}-12-31", "right") - 1

    def son_gun(self, y: int, ay: int) -> int:
        """y yılının ay ayının son panel işlem günü (satır)."""
        bit = pd.Timestamp(year=y, month=ay, day=1) + pd.offsets.MonthEnd(0)
        return self.ix(str(bit.date()), "right") - 1


def son_alt_satir(alt: np.ndarray) -> np.ndarray:
    """LA[t, j] = t ve öncesindeki son ALT TEMAS satırı (yoksa -1)."""
    T = alt.shape[0]
    idx = np.where(alt, np.arange(T, dtype=np.int32)[:, None], np.int32(-1))
    return np.maximum.accumulate(idx, axis=0)


def makine_hisse(ts: np.ndarray, gec_j: np.ndarray, ao_j: np.ndarray, LA_j: np.ndarray, nx_j: np.ndarray, son: int,
                 rbas: int, rson: int, izin_j: Optional[np.ndarray], yeni: bool) -> List[Tuple[int, int, int, int, float, bool]]:
    """Tek hissenin işlem zinciri (t, g, x, u, r, acik). Sinyal t; giriş g = t+1 (geçerli bar); çıkış = girişten sonraki
    ilk ÜST TEMAS u'nun ertesi açılışı x = u+1; u >= son ise işlem AÇIK (x = son). Hisse başına aynı anda tek işlem.
    yeni=True: sinyali doğuran alt bant teması önceki işlemin ÜST TEMAS gününden (u) SONRA olmalı (Ç394 düzeltmesi).
    izin_j[g] False ise o gün giriş yapılmaz (liste dışı; sanal işlem / kilit oluşmaz)."""
    ts = ts[(ts + 1 >= rbas) & (ts + 1 <= rson)]
    if izin_j is not None and len(ts):
        ts = ts[izin_j[ts + 1]]
    out = []
    kilit = -1; serbest = -1
    for t in ts:
        t = int(t)
        if t < serbest:
            continue
        g = t + 1
        if not gec_j[g]:
            continue
        if yeni and int(LA_j[t - 1]) <= kilit:
            continue
        u = int(nx_j[g])
        if u >= son:
            out.append((t, g, son, -1, np.nan, True))
            break
        x = u + 1
        out.append((t, g, x, u, float(ao_j[x] / ao_j[g] - 1.0), False))
        kilit = u; serbest = x
    return out


class Makine:
    """Liste bağlı makine; (hisse, izinli yıllar / dönemler) anahtarıyla önbellekli."""

    def __init__(self, O: Ortam, suzgec: Optional[np.ndarray] = None):
        """suzgec (EK; T x N bool): verilirse yalnız suzgec[t, j] True olan sinyal günleri girişe aday olur
        (süzülen sinyal yok sayılır; kilit oluşturmaz). None = ana kurgu (değişmez)."""
        self.O = O
        self.F = suzgec
        self._bellek: Dict[Tuple, list] = {}

    def hisse(self, j: int, donemler: Tuple[Tuple[int, int], ...], rbas: int, rson: int) -> list:
        """donemler: izinli giriş satırı aralıkları [(a, b)] (dahil)."""
        a = (j, donemler, rbas, rson)
        if a not in self._bellek:
            O = self.O
            izin = np.zeros(O.T, bool)
            for x0, x1 in donemler:
                izin[x0:x1 + 1] = True
            ts = O.ts[j] if self.F is None else O.ts[j][self.F[O.ts[j], j]]
            self._bellek[a] = makine_hisse(ts, O.gec[:, j], O.AO[:, j], O.LA[:, j], O.nx[:, j], O.son, rbas, rson,
                                           izin, True)
        return self._bellek[a]

    def tablo(self, uyelik: Dict[str, List[Tuple[int, int]]], rbas: int, rson: int) -> Tuple[pd.DataFrame, Dict[str, int]]:
        """uyelik: sembol -> izinli satır aralıkları. Döner: süzülmüş işlem tablosu + atılan sayıları."""
        O = self.O
        sat = []
        for s, dl in uyelik.items():
            j = O.jmap.get(s)
            if j is None:
                continue
            for (t, g, x, u, r, ac) in self.hisse(j, tuple(sorted(dl)), rbas, rson):
                sat.append((j, t, g, x, u, r, ac))
        d = pd.DataFrame(sat, columns=["j", "t", "g", "x", "u", "r", "acik"])
        say = {"makine": int(len(d))}
        if not len(d):
            say.update(cikis_gecersiz=0, x3=0, kalan=0)
            d["sembol"] = []
            return d, say
        jj = d["j"].to_numpy(); xx = d["x"].to_numpy(); tt = d["t"].to_numpy(); ac = d["acik"].to_numpy(bool)
        cg = (~ac) & (~O.gec[xx, jj])
        x3 = (O.cs[xx, jj] - O.cs[tt, jj]) > 0
        say["cikis_gecersiz"] = int(cg.sum()); say["x3"] = int((x3 & ~cg).sum())
        d = d[~(cg | x3)].copy()
        say["kalan"] = int(len(d))
        d["sembol"] = O.sem[d["j"].to_numpy()]
        return d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True), say


def pa_veri(O: Ortam, d: pd.DataFrame) -> PA.PAVeri:
    d = d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    g = d["g"].to_numpy(np.int64); x = d["x"].to_numpy(np.int64); j = d["j"].to_numpy(np.int64)
    ac = d["acik"].to_numpy(bool)
    r = np.where(ac, 0.0, d["r"].to_numpy(float))
    yg, yd, yo, yb = PA.pa_yol_kur(g, x, j, ac, O.T, O.ACf, O.AO)
    return PA.PAVeri(g, x, j, r, ac, d["sembol"].to_numpy(), O.tar[d["t"].to_numpy()].astype("datetime64[ns]"), O.T,
                     yg, yd, yo, yb)


# ------------------------------------------------------------------ SATIRLAR / LİSTE
def satir_oku() -> pd.DataFrame:
    """Ay sonu satırları: satir_k1 (2014-07 .. 2019-12), satir_k2_tam (2020-01 .. 2025-08), satir_lb (2025-09 .. 2026-06)."""
    parca = []
    for yol, ad in ((LB_K1, "k1"), (LB_K2, "k2"), (LB_SATIR, "lb")):
        if not os.path.exists(yol):
            raise LBHata(f"satır dosyası yok: {yol}")
        d = pd.read_parquet(yol, columns=list(LB_SATIR_SUT))
        d["kaynak"] = ad
        parca.append(d)
    M = pd.concat(parca, ignore_index=True)
    M["t"] = pd.to_datetime(M["t"]).astype("datetime64[ns]")
    # öncelik: k2 2025-08'e kadar; lb 2025-09 ve sonrası; k1 2019-12'ye kadar
    M = M[((M["kaynak"] == "k1") & (M["ay"] <= 201912)) | ((M["kaynak"] == "k2") & (M["ay"] >= 202001) & (M["ay"] <= 202508))
          | ((M["kaynak"] == "lb") & (M["ay"] >= 202509))]
    if M.duplicated(["sembol", "ay"]).any():
        raise LBHata("aynı (sembol, ay) iki satır")
    return M.reset_index(drop=True)


def havuz_kur(O: Ortam, M: pd.DataFrame, karar: int) -> pd.DataFrame:
    """Karar günü satırı (karar = panel satırı) için H1 .. H4 + puan. Döner: H1, H3, H4'ü tutan satırlar (+ H2 sütunu)."""
    ay = int(str(O.tar[karar])[:4]) * 100 + int(str(O.tar[karar])[5:7])
    d = M[M["ay"] == ay].copy()
    if not len(d):
        raise LBHata(f"{ay} ay sonu satırı yok")
    d["j"] = d["sembol"].map(O.jmap)
    d = d[d["j"].notna()].copy()
    d["j"] = d["j"].astype(int)
    jj = d["j"].to_numpy()
    g_t = O.gec[karar, jj]
    g20 = O.gec[max(0, karar - 19):karar + 1][:, jj].sum(axis=0)
    d["H1"] = g_t & (g20 >= 15)
    tt = d["t"].to_numpy().astype("datetime64[D]")
    if (tt[d["H1"].to_numpy()] != O.tar[karar]).any():
        raise LBHata("H1 satırında ay sonu satırı karar gününe eşit değil")
    f = lambda c: d[c].to_numpy(float)
    d["H2"] = (f("b_tb") == 0) & (f("b_gb") == 0) & (f("t_pd_alt50") == 0)
    qg, qo = f("q_gelir"), f("q_gelir_once")
    d["H3"] = (f("t_veri_yok") == 0) & np.isfinite(qg) & np.isfinite(qo) & (qo >= LB_GELIR_ONCE) & (f("t_finans") == 0)
    pdv, dv = f("pd"), f("dv20")
    d["H4"] = np.isfinite(pdv) & (pdv >= LB_PD_ALT) & (pdv <= LB_PD_UST) & np.isfinite(dv) & (dv >= LB_DV_ALT)
    with np.errstate(invalid="ignore", divide="ignore"):
        d["P1"] = (np.isfinite(qg) & np.isfinite(qo) & (qo > 0) & (qg / qo >= 1.20)).astype(int)
        d["P2"] = (f("q_fk") > 0).astype(int)
        d["P3"] = (f("ttm_ocf") > 0).astype(int)
        pt, po = f("pay_t"), f("pay_once")
        d["P4"] = (np.isfinite(pt) & np.isfinite(po) & (po > 0) & (pt / po <= 1.05)).astype(int)
        oz, bo, na = f("ozk"), f("borc"), f("nakit")
        d["P5"] = (np.isfinite(oz) & (oz > 0) & np.isfinite(bo) & np.isfinite(na) & ((bo - na) / oz < 1.0)).astype(int)
        to = f("tepe_oran")
        d["P6"] = (np.isfinite(to) & (to >= 0.30) & (to <= 0.70)).astype(int)
        d["buyume"] = qg / qo
    d["puan"] = d[["P1", "P2", "P3", "P4", "P5", "P6"]].sum(axis=1).astype(int)
    d["kirmizi"] = sum((d[c].to_numpy(float) == 1).astype(int) for c in LB_KIRMIZI)
    d["karar"] = karar
    d["karar_gunu"] = str(O.tar[karar])
    d = d[d["H1"] & d["H3"] & d["H4"]].copy()
    return sirala(d)


def sirala(d: pd.DataFrame) -> pd.DataFrame:
    """Puan büyük -> küçük; eşitlikte kırmızı bayrak az, büyüme büyük, dv20 büyük, sembol alfabetik."""
    d = d.copy()
    d["_b"] = d["buyume"].fillna(-np.inf); d["_dv"] = d["dv20"].fillna(-np.inf)
    d = d.sort_values(["puan", "kirmizi", "_b", "_dv", "sembol"], ascending=[False, True, False, False, True], kind="mergesort")
    return d.drop(columns=["_b", "_dv"]).reset_index(drop=True)


def liste_sec(havuz: pd.DataFrame, n: int, atla: int = 0) -> pd.DataFrame:
    u = havuz[havuz["H2"]].reset_index(drop=True)
    L = u.iloc[atla:atla + n].copy()
    L["sira"] = np.arange(atla + 1, atla + 1 + len(L))
    return L


# ------------------------------------------------------------------ TEST
def sentetik_test() -> Dict[str, Any]:
    """Sentetik birim testleri (elle hesaplanmış beklenti)."""
    R: Dict[str, Any] = {}
    T = 30
    gec = np.ones(T, bool)
    ao = np.linspace(10, 12.9, T)
    LA = np.full(T, -1, np.int32)
    # alt temaslar: 3, 12, 20 ; üst temaslar: 8, 16
    for a in (3, 12, 20):
        LA[a:] = a
    ust = np.zeros(T, bool); ust[[8, 16]] = True
    nx = np.full(T, T, np.int32); cur = T
    for r in range(T - 1, -1, -1):
        if ust[r]:
            cur = r
        nx[r] = cur
    son = T - 1
    ts = np.array([4, 6, 9, 10, 13, 22])
    # T1: listesiz: 4 -> g5, u8, x9 ; 9 (t>=9) LA[8]=3 <= kilit 8 -> atla ; 10 LA[9]=3 atla ; 13 LA[12]=12 > 8 -> g14 u16 x17 ;
    #     22 LA[21]=20 > 16 -> g23, u = T -> açık
    a = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, None, True)
    R["T1_listesiz_zincir"] = [(t, g, x, ac) for (t, g, x, u, r, ac) in a] == [(4, 5, 9, False), (13, 14, 17, False), (22, 23, son, True)]
    # T2: liste dışı hissede giriş yok
    izin = np.zeros(T, bool)
    R["T2_liste_disi_giris_yok"] = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, izin, True) == []
    # T3: yıl başında düz başlama: izin yalnız g >= 10 -> 4 ve 6 sinyali yok sayılır, kilit oluşmaz; 9 (LA[8]=3, kilit -1) -> g10 u16 x17
    izin = np.zeros(T, bool); izin[10:] = True
    a = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, izin, True)
    R["T3_duz_baslama"] = [(t, g, x) for (t, g, x, u, r, ac) in a][:1] == [(9, 10, 17)]
    # T4: listeden çıkan hissede açık işlem kuralla kapanır, yeni giriş olmaz: izin 0..6 -> 4 -> g5 x9 (izin bittikten sonra kapanır); başka işlem yok
    izin = np.zeros(T, bool); izin[:7] = True
    a = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, izin, True)
    R["T4_cikan_hisse"] = [(t, g, x, u) for (t, g, x, u, r, ac) in a] == [(4, 5, 9, 8)]
    # T5: kilit kuralı: yeni=False iken 9 sinyali girer (bayat), yeni=True iken girmez
    a0 = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, None, False)
    R["T5_kilit"] = (a0[1][0] == 9) and all(z[0] != 9 for z in makine_hisse(ts, gec, ao, LA, nx, son, 0, son, None, True))
    # T6: son gün açık işlem: ts 28 -> g 29 = son; üst temas yok -> açık, x = son
    a = makine_hisse(np.array([28]), gec, ao, LA, nx, son, 0, son, None, True)
    R["T6_son_gun_acik"] = a == [(28, 29, son, -1, a[0][4], True)] and a[0][5]
    # T7: giriş günü geçersiz bar -> atlanır, sonraki sinyal değerlendirilir
    g2 = gec.copy(); g2[5] = False
    a = makine_hisse(ts, g2, ao, LA, nx, son, 0, son, None, True)
    R["T7_gecersiz_giris"] = [(t, g) for (t, g, x, u, r, ac) in a][:1] == [(6, 7)]
    # T8: getiri = AO[x] / AO[g] - 1
    a = makine_hisse(ts, gec, ao, LA, nx, son, 0, son, None, True)
    R["T8_getiri"] = abs(a[0][4] - (ao[9] / ao[5] - 1.0)) < 1e-12
    # T9: giriş aralığı (rbas, rson)
    a = makine_hisse(ts, gec, ao, LA, nx, son, 12, 20, None, True)
    R["T9_aralik"] = [(t, g) for (t, g, x, u, r, ac) in a] == [(13, 14)]
    # T10: sıralama kuralı (puan, kırmızı, büyüme, dv20, sembol)
    h = pd.DataFrame({"sembol": ["B", "A", "C", "D", "E"], "puan": [3, 3, 4, 3, 3], "kirmizi": [0, 0, 1, 1, 0],
                      "buyume": [1.1, 1.1, 0.5, 2.0, 1.3], "dv20": [5, 5, 1, 9, 1]})
    R["T10_sira"] = sirala(h)["sembol"].tolist() == ["C", "E", "A", "B", "D"]
    # T11: para işlevi (PA) aynen: tek işlem +%10, maliyet %0,2 -> 1000 - 100 + 109,78 = 1009,78
    V = PA.pa_sentetik([(1, 5, 0.10)], 10)
    o = PA.pa_sim(V, np.arange(V.n), 0, 9, "V1")
    R["T11_para"] = abs(o["toplam_son"] - (1000 - 100 + 110 * 0.998)) < 1e-9
    R["gecti"] = all(v for k, v in R.items() if k.startswith("T"))
    return R


def a05_saglama(O: Ortam) -> Dict[str, Any]:
    """A0.5: makine listesiz, Ç386 ayarıyla (yeni=False; giriş 2014-01-02 .. 2026-05-29) Ç386 HAM tablosunu birebir verir;
    Ç386 süzgeçleri (çıkış açılışı geçersiz, x3, eşsiz) ve Ç394 'bayat' süzgeci uygulanınca Ç394 TEMİZ tablosu satır satır
    çıkar. Ayrıca bu işte kullanılan makine içi kural (yeni=True) ile temiz tablonun farkı bilgi olarak yazılır."""
    R: Dict[str, Any] = {}
    rbas, rson = B7.b7_satir_sinir(O.P["tarih"])
    sat = []
    for j in range(O.N):
        for (t, g, x, u, r, ac) in makine_hisse(O.ts[j], O.gec[:, j], O.AO[:, j], O.LA[:, j], O.nx[:, j], O.son, rbas, rson,
                                                None, False):
            sat.append((j, t, g, x, u, r, ac))
    m0 = pd.DataFrame(sat, columns=["j", "t", "g", "x", "u", "r", "acik"])
    ham = pd.read_parquet(LB_HAM_C1)
    k = ["j", "t", "g", "x", "acik"]
    mm = m0[k].merge(ham[k], on=k, how="outer", indicator=True)
    R["ham_makine"] = int(len(m0)); R["ham_tablo"] = int(len(ham))
    R["ham_yalniz_makine"] = int((mm["_merge"] == "left_only").sum())
    R["ham_yalniz_tablo"] = int((mm["_merge"] == "right_only").sum())
    # Ç386 süzgeçleri
    jj = m0["j"].to_numpy(); xx = m0["x"].to_numpy(); tt = m0["t"].to_numpy(); ac = m0["acik"].to_numpy(bool)
    cg = (~ac) & (~O.gec[xx, jj])
    R["cikis_gecersiz"] = int(cg.sum())
    m1 = m0[~cg].reset_index(drop=True)
    hn = ham[~ham["cikis_gecersiz"].to_numpy(bool)].reset_index(drop=True)
    es = np.load(LB_ES_C1)
    if len(es["n"]) != len(hn):
        raise LBHata("es_C1 ham tabloyla hizalı değil")
    hn = hn.assign(n_es=es["n"])
    m1 = m1.merge(hn[k + ["n_es"]], on=k, how="left")
    if m1["n_es"].isna().any():
        raise LBHata("makine satırı eş dosyasında yok")
    x3 = (O.cs[m1["x"].to_numpy(), m1["j"].to_numpy()] - O.cs[m1["t"].to_numpy(), m1["j"].to_numpy()]) > 0
    essiz = (m1["n_es"].to_numpy() == 0) & ~x3
    R["x3"] = int(x3.sum()); R["essiz"] = int(essiz.sum())
    c1 = m1[~x3 & ~essiz].sort_values(["j", "g"]).reset_index(drop=True)
    ref_c1 = pd.read_parquet(LB_C1)
    mm = c1[k].merge(ref_c1[k], on=k, how="outer", indicator=True)
    R["c1_makine"] = int(len(c1)); R["c1_tablo"] = int(len(ref_c1))
    R["c1_fark"] = int((mm["_merge"] != "both").sum())
    # Ç394 bayat süzgeci (bayat.py tanımı)
    j_ = c1["j"].to_numpy(); t_ = c1["t"].to_numpy(); x_ = c1["x"].to_numpy()
    son_alt = np.full(len(c1), -1)
    for q in range(1, 6):
        m = (son_alt < 0) & O.alt[t_ - q, j_]
        son_alt[m] = t_[m] - q
    if not (son_alt >= 0).all():
        raise LBHata("sinyali doğuran alt temas bulunamadı")
    onceki_x = np.where(np.r_[False, j_[1:] == j_[:-1]], np.r_[0, x_[:-1]], -10 ** 9)
    bayat = son_alt <= (onceki_x - 1)
    R["bayat"] = int(bayat.sum())
    temiz_m = c1[~bayat].reset_index(drop=True)
    temiz = pd.read_parquet(LB_TEMIZ)
    gy_m = O.yil[temiz_m["g"].to_numpy()]; gy_t = O.yil[temiz["g"].to_numpy()]
    a = temiz_m[(gy_m >= 2015) & (gy_m <= 2024)]
    b = temiz[(gy_t >= 2015) & (gy_t <= 2024)]
    mm = a[k + ["r"]].merge(b[k + ["r"]], on=k, how="outer", indicator=True, suffixes=("_m", "_t"))
    both = mm["_merge"] == "both"
    rr = (mm.loc[both, "r_m"].to_numpy() - mm.loc[both, "r_t"].to_numpy())
    rr = rr[np.isfinite(rr)]
    R["temiz_2015_24_makine"] = int(len(a)); R["temiz_2015_24_tablo"] = int(len(b))
    R["temiz_2015_24_yalniz_makine"] = int((mm["_merge"] == "left_only").sum())
    R["temiz_2015_24_yalniz_tablo"] = int((mm["_merge"] == "right_only").sum())
    R["temiz_2015_24_r_fark_max"] = float(np.abs(rr).max()) if len(rr) else 0.0
    mm2 = temiz_m[k].merge(temiz[k], on=k, how="outer", indicator=True)
    R["temiz_tum_fark"] = int((mm2["_merge"] != "both").sum())
    R["gecti"] = bool(R["ham_yalniz_makine"] == 0 and R["ham_yalniz_tablo"] == 0 and R["c1_fark"] == 0
                      and R["temiz_2015_24_yalniz_makine"] == 0 and R["temiz_2015_24_yalniz_tablo"] == 0
                      and R["temiz_2015_24_r_fark_max"] < 1e-9 and R["temiz_tum_fark"] == 0)
    # bilgi: makine içi kural (yeni=True; bu işte kullanılan) ile temiz tablo (Ç394, bayat sonradan ayıklanmış)
    sat = []
    for j in range(O.N):
        for (t, g, x, u, r, ac2) in makine_hisse(O.ts[j], O.gec[:, j], O.AO[:, j], O.LA[:, j], O.nx[:, j], O.son, rbas, rson,
                                                 None, True):
            sat.append((j, t, g, x, ac2))
    my = pd.DataFrame(sat, columns=k)
    jj = my["j"].to_numpy(); xx = my["x"].to_numpy(); tt = my["t"].to_numpy(); ac = my["acik"].to_numpy(bool)
    cg = (~ac) & (~O.gec[xx, jj]); x3 = (O.cs[xx, jj] - O.cs[tt, jj]) > 0
    my = my[~cg & ~x3]
    gy = O.yil[my["g"].to_numpy()]
    my = my[(gy >= 2015) & (gy <= 2024)]
    mm = my.merge(b[k], on=k, how="outer", indicator=True)
    R["bilgi_ici_kural_2015_24"] = {"makine_ici_yeni_temas": int(len(my)), "temiz_tablo": int(len(b)),
                                    "ortak": int((mm["_merge"] == "both").sum()),
                                    "yalniz_makine_ici": int((mm["_merge"] == "left_only").sum()),
                                    "yalniz_temiz": int((mm["_merge"] == "right_only").sum())}
    return R


def cmd_test() -> Dict[str, Any]:
    lb_dosya_log("test")
    R = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM}
    R["sentetik"] = sentetik_test()
    lb_log.info("sentetik: %s", R["sentetik"])
    O = Ortam()
    R["A05"] = a05_saglama(O)
    lb_log.info("A0.5: %s", R["A05"])
    R["gecti"] = bool(R["sentetik"]["gecti"] and R["A05"]["gecti"])
    lb_json_yaz(R, LB_TEST_JSON)
    return R


# ------------------------------------------------------------------ HAZIRLA (A0.1 - A0.4; getirisiz)
def karsilastir(A: pd.DataFrame, B_: pd.DataFrame, sutunlar) -> Dict[str, Any]:
    a = A.set_index(["sembol", "t"]).sort_index(); b = B_.set_index(["sembol", "t"]).sort_index()
    out = {"satir_A": int(len(a)), "satir_B": int(len(b)), "yalniz_A": int(len(a.index.difference(b.index))),
           "yalniz_B": int(len(b.index.difference(a.index)))}
    ortak = a.index.intersection(b.index)
    fark = {}
    for c in sutunlar:
        x = a.loc[ortak, c].to_numpy(float); y = b.loc[ortak, c].to_numpy(float)
        esit = (x == y) | (np.isnan(x) & np.isnan(y))
        if (~esit).any():
            fark[c] = int((~esit).sum())
    out["sutun_fark"] = fark
    out["fark_toplam"] = int(sum(fark.values()) + out["yalniz_A"] + out["yalniz_B"])
    return out


def a04_tanimlar() -> Dict[str, str]:
    return {
        "havuz_satiri": "Ayın son geçerli barında: o güne kadar en az 370 geçerli bar (ngec), 20 günlük işlem değeri ortancası "
                        "(dv20) >= 500.000 $ ve son 60 geçerli barın günlük log getiri std'si (sg60) >= 0,03 (iz_ara4_oynak "
                        "ov_hisse_satirlari).",
        "pay_once": "Son bilinen dolaşımdaki pay (dei EntityCommonStockSharesOutstanding) tarihinden yaklaşık 12 ay önceki "
                    "(365 gün +- 90 gün, en yakın) bilinen pay sayısı; aradaki bölünmelerle t birimine çevrilir.",
        "borc": "Toplam yükümlülük (us-gaap Liabilities; yoksa LiabilitiesAndStockholdersEquity - StockholdersEquity), "
                "varlıkla aynı bilanço tarihinde: finansal borç DEĞİL, bütün yükümlülükler.",
        "tepe_oran": "Ayın son geçerli barındaki düzeltilmiş kapanış / son 250 geçerli barın en yüksek düzeltilmiş kapanışı "
                     "(o gün dahil).",
        "dv20": "Son 20 panel gününde Close x Volume (dolar; bölünme düzeltmeli Yahoo kapanışı, temettü düzeltmesiz) "
                "ortancası, en az 15 dolu gün.",
        "nakit": "CashAndCashEquivalentsAtCarryingValue (yoksa kısıtlı nakit dahil kavram); kısa vadeli yatırım ayrı (kvy), "
                 "P5'te yalnız nakit kullanıldı.",
        "q_gelir": "Son bilinen çeyrek geliri (doğrudan ya da birikimli farktan türetilmiş; 270 günden taze); q_gelir_once: "
                   "aynı çeyreğin bir yıl önceki (+- 20 gün) değeri.",
        "pd": "Piyasa değeri = bölünme düzeltmeli pay_t x gerçek (ekran) kapanış.",
    }


def cmd_hazirla() -> Dict[str, Any]:
    import iz_ara4_oynak as ov
    lb_dosya_log("hazirla")
    os.makedirs(LB_DIR, exist_ok=True)
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM}
    P, _ = PA.pa_panel()
    takvim = P["tarih"]
    if str(takvim[-1].date()) != "2026-08-31":
        raise LBHata("panel 2026-08-31'de bitmiyor")
    # A0.1 XBRL (bilgi günü <= 2026-06-30)
    if not os.path.exists(LB_XBRL):
        X, oz = ov.ov_xbrl_kur(LB_BILGI_SON, takvim)
        X.to_parquet(LB_XBRL, index=False)
        R["xbrl"] = oz
    X = ov.ov_xbrl_oku(LB_BILGI_SON, LB_XBRL)
    if X["bilgi"].max() > LB_BILGI_SON:
        raise LBHata("XBRL bilgi günü süzgeci tutmuyor")
    S = ov.ov_sec_oku(LB_BILGI_SON)
    B = ov.ov_bolunme()
    veri = ov.ov_fiyat_oku(IA.IA_KESIK)
    H, meta = ov.ov_kur(veri, IA.IA_KESIK, LB_BILGI_SON, LB_KUR_BAS, LB_BILGI_SON, X, sonuc_son=None, ad="lb_ana", S=S, B=B)
    del veri; gc.collect()
    H["t"] = pd.to_datetime(H["t"]).astype("datetime64[ns]")
    H[list(LB_SATIR_SUT) + ["j"]].to_parquet(LB_SATIR, index=False)
    R["kurulan"] = {"satir": int(len(H)), "ay": sorted(int(a) for a in H["ay"].unique()), "havuz_bilgi": meta["bilgi"]}
    lb_log.info("kurulan satır: %d", len(H))
    # A0.2 kurucu sağlaması (2024-12, 2022-12)
    K2 = pd.read_parquet(LB_K2)
    K2["t"] = pd.to_datetime(K2["t"]).astype("datetime64[ns]")
    R["A02"] = {}
    for ay in (202412, 202212):
        R["A02"][str(ay)] = karsilastir(H[H["ay"] == ay], K2[K2["ay"] == ay], LB_ALANLAR)
    # bilgi: k2'nin bütün ortak ayları (2022-12 .. 2025-08)
    ortak = sorted(set(H["ay"].unique()) & set(K2["ay"].unique()))
    R["A02_bilgi_tum_ortak_ay"] = karsilastir(H[H["ay"].isin(ortak)], K2[K2["ay"].isin(ortak)], LB_ALANLAR)
    lb_log.info("A0.2: %s", R["A02"])
    # A0.3 kesme: fiyat, XBRL ve SEC 2025-12-31'de fiziksel kesilir
    kt = LB_KESME
    veri = ov.ov_fiyat_oku(kt)
    Xk = X[X["bilgi"] <= kt].reset_index(drop=True)
    Sk = S[S["karar_gunu"] <= kt].reset_index(drop=True)
    assert Xk["bilgi"].max() <= kt, "XBRL bilgi günü > kesik"
    assert Sk["karar_gunu"].max() <= kt, "SEC bildirim günü > kesik"
    Hk, _ = ov.ov_kur(veri, kt, kt, pd.Timestamp("2025-12-01"), kt, Xk, sonuc_son=None, ad="lb_kesme", S=Sk, B=B)
    del veri; gc.collect()
    Hk["t"] = pd.to_datetime(Hk["t"]).astype("datetime64[ns]")
    if (Hk["t"] > kt).any():
        raise LBHata("kesme satırı kesiği aşıyor")
    Hk[list(LB_SATIR_SUT)].to_parquet(LB_SATIR_KESME, index=False)
    R["A03"] = karsilastir(H[H["ay"] == 202512], Hk[Hk["ay"] == 202512], LB_ALANLAR)
    R["A03"]["xbrl_bilgi_max"] = str(Xk["bilgi"].max().date()); R["A03"]["sec_max"] = str(Sk["karar_gunu"].max().date())
    lb_log.info("A0.3: %s", R["A03"])
    R["A04"] = a04_tanimlar()
    R["gecti_A02"] = all(v["fark_toplam"] == 0 and v["satir_A"] > 0 for v in R["A02"].values())
    R["gecti_A03"] = bool(R["A03"]["fark_toplam"] == 0 and R["A03"]["satir_A"] > 0)
    R["gecti"] = bool(R["gecti_A02"] and R["gecti_A03"])
    lb_json_yaz(R, LB_HAZIRLA_JSON)
    return R


# ------------------------------------------------------------------ LİSTE (getirisiz)
def cmd_liste() -> Dict[str, Any]:
    lb_dosya_log("liste")
    for yol, ad in ((LB_TEST_JSON, "test"), (LB_HAZIRLA_JSON, "hazirla")):
        if not os.path.exists(yol) or not lb_json_oku(yol).get("gecti"):
            raise LBHata(f"önce `{ad}` geçmeli")
    O = Ortam()
    M = satir_oku()
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM, "yil": {}, "bilgi": {}}
    lst, hav, bil = [], [], []
    for y in LB_YILLAR + LB_BLOK2:
        karar = O.son_gun(y - 1, 12)
        h = havuz_kur(O, M, karar)
        h["yil"] = y
        L = liste_sec(h, LB_N)
        u = h[h["H2"]]
        R["yil"][y] = {"karar_gunu": str(O.tar[karar]), "ay_sonu_satiri": int((M["ay"] == (y - 1) * 100 + 12).sum()),
                       "uygun_havuz": int(len(u)), "isaretli_havuz": int((~h["H2"]).sum()), "liste": int(len(L)),
                       "puan_dagilim_uygun": {int(k): int(v) for k, v in u["puan"].value_counts().sort_index().items()},
                       "liste_puan": L["puan"].tolist(), "liste_ad": L["sembol"].tolist(),
                       "blok": "birincil" if y in LB_YILLAR else "blok2"}
        lst.append(L.assign(kol="N20")); hav.append(h)
        for kol, n, atla in (("N10", 10, 0), ("N40", 40, 0), ("ATLA1", 20, 1)):
            if y in LB_YILLAR:
                bil.append(liste_sec(h, n, atla).assign(kol=kol, yil=y))
    # çeyreklik liste (birincil yıllar): dönem başı = önceki çeyrek sonu satırı
    for y in LB_YILLAR:
        for q, (yy, ay) in enumerate(((y - 1, 12), (y, 3), (y, 6), (y, 9))):
            if y == 2026 and ay == 9:
                continue
            karar = O.son_gun(yy, ay)
            h = havuz_kur(O, M, karar)
            Lq = liste_sec(h, LB_N).assign(kol="CEYREK", yil=y, ceyrek=q + 1)
            bil.append(Lq)
            R["bilgi"].setdefault("CEYREK", {})[f"{y}Q{q + 1}"] = {"karar_gunu": str(O.tar[karar]), "uygun": int(h["H2"].sum()),
                                                                   "liste": int(len(Lq))}
    cols = ["yil", "sembol", "j", "puan", "P1", "P2", "P3", "P4", "P5", "P6", "sira", "kirmizi", "buyume", "dv20", "pd",
            "tepe_oran", "karar_gunu", "kol"]
    pd.concat(lst, ignore_index=True)[cols].to_parquet(LB_LISTELER, index=False)
    hv = pd.concat(hav, ignore_index=True)
    hv[["yil", "sembol", "j", "puan", "H2", "P1", "P2", "P3", "P4", "P5", "P6", "kirmizi", "buyume", "dv20", "pd",
        "tepe_oran", "karar_gunu", "b_tb", "b_gb", "t_pd_alt50"]].to_parquet(LB_HAVUZ, index=False)
    pd.concat(bil, ignore_index=True).to_parquet(LB_BILGI_LISTE, index=False)
    # DGXX (bilgi)
    d = hv[(hv["sembol"] == "DGXX") & (hv["yil"] == 2026)]
    m = M[(M["sembol"] == "DGXX") & (M["ay"] == 202512)]
    R["DGXX"] = {"ay_sonu_satiri_var": bool(len(m)), "H1_H3_H4": bool(len(d)),
                 "uygun": bool(len(d) and bool(d["H2"].iloc[0])), "puan": int(d["puan"].iloc[0]) if len(d) else None,
                 "listede": "DGXX" in R["yil"][2026]["liste_ad"]}
    if len(m):
        R["DGXX"]["satir"] = {c: (str(m[c].iloc[0]) if c == "t" else float(pd.to_numeric(m[c], errors="coerce").iloc[0]))
                              for c in LB_SATIR_SUT if c != "sembol"}
    lb_json_yaz(R, LB_LISTE_JSON)
    return R


# ------------------------------------------------------------------ KOŞU
def uyelik_yillik(listeler: Dict[int, List[str]], O: Ortam) -> Dict[str, List[Tuple[int, int]]]:
    u: Dict[str, List[Tuple[int, int]]] = {}
    for y, ads in listeler.items():
        a, b = O.yil_sinir(y)
        for s in ads:
            u.setdefault(s, []).append((a, b))
    return u


def bekle(O: Ortam, listeler: Dict[int, List[str]], yillar: List[int], gun: bool = False) -> Dict[str, Any]:
    """Eşit ağırlık; yıl başı açılış -> yıl sonu kapanış; maliyet tur başına %0,2 (kuralla aynı). Açılışta geçerli bar
    yoksa yıl içindeki ilk geçerli açılış; yoksa nakit."""
    yil = {}; yol = []
    for y in yillar:
        d0, d1 = O.yil_sinir(y)
        if y == 2026:
            d1 = O.son
        ads = listeler.get(y, [])
        jj = [O.jmap[s] for s in ads if s in O.jmap]
        if not jj:
            yil[y] = 1000.0; continue
        oran = np.ones((d1 - d0 + 1, len(jj)))
        for q, j in enumerate(jj):
            gv = np.nonzero(O.gec[d0:d1 + 1, j])[0]
            if not len(gv):
                continue
            b0 = d0 + int(gv[0])
            oran[b0 - d0:, q] = O.ACf[b0:d1 + 1, j] / O.AO[b0, j]
        v = oran.mean(axis=1)
        yil[y] = 1000.0 * float(v[-1]) * (1.0 - PA.PA_MALIYET)
        if gun:
            yol.append(v)
    out = {"yil": yil, "suren": 1000.0 * float(np.prod([yil[y] / 1000.0 for y in yillar]))}
    if gun:
        z = []; c = 1.0
        for v in yol:
            z.append(c * v); c = c * v[-1] * (1.0 - PA.PA_MALIYET)
        z = np.concatenate(z) * 1000.0
        tepe = np.maximum.accumulate(np.maximum(z, 1000.0))
        out["dd"] = float(((tepe - z) / tepe).max())
    return out


def para(O: Ortam, V: PA.PAVeri, yillar: List[int], tohumlar: List[int], bas: int, son: int) -> Dict[str, Any]:
    """Süren hesap + her yıl baştan; her tohum bir kura sırası."""
    sur, dd, dol, kap, yil = [], [], [], [], {y: [] for y in yillar}
    for k in tohumlar:
        s = PA.pa_sira_rastgele(V, k)
        o = PA.pa_sim(V, s, bas, son, "V1")
        sur.append(o["toplam_son"]); dd.append(o["dd_yuzde"]); dol.append(o["doluluk"]); kap.append(o["n_kapali"])
        for y in yillar:
            d0, d1 = O.yil_sinir(y)
            if y == 2026:
                d1 = O.son
            yil[y].append(PA.pa_sim(V, s, d0, d1, "V1")["toplam_son"])
    return {"suren": np.array(sur), "dd": np.array(dd), "doluluk": np.array(dol), "kapali": np.array(kap),
            "yil": {y: np.array(v) for y, v in yil.items()}}


def ozet(a: np.ndarray) -> Dict[str, float]:
    return {"ortanca": float(np.median(a)), "p5": float(np.percentile(a, 5)), "p95": float(np.percentile(a, 95))}


def islem_olcu(O: Ortam, d: pd.DataFrame) -> Dict[str, Any]:
    if not len(d):
        return {"n": 0}
    kp = d[~d["acik"]]
    r = kp["r"].to_numpy() * 100
    t = d["t"].to_numpy(); j = d["j"].to_numpy()
    sma = np.array([np.nanmean(O.ACf[max(0, tq - 199):tq + 1, jq]) for tq, jq in zip(t, j)])
    alt200 = O.ACf[t, j] < sma
    with np.errstate(invalid="ignore", divide="ignore"):
        d60 = O.ACf[t, j] / O.ACf[np.maximum(t - 60, 0), j] - 1.0
    return {"n": int(len(d)), "kapali": int(len(kp)), "acik": int(d["acik"].sum()),
            "karli": float((r > 0).mean() * 100) if len(r) else np.nan, "ort": float(r.mean()) if len(r) else np.nan,
            "ortanca": float(np.median(r)) if len(r) else np.nan, "kotu5": float(np.percentile(r, 5)) if len(r) else np.nan,
            "a20": float((r <= -20).mean() * 100) if len(r) else np.nan, "u20": float((r >= 20).mean() * 100) if len(r) else np.nan,
            "sure_ortanca": float(np.median(kp["x"] - kp["g"])) if len(kp) else np.nan,
            "sma200_alti": float(alt200.mean() * 100), "dusus60_20": float((d60 < -0.20).mean() * 100),
            "hisse": int(d["sembol"].nunique())}


def cmd_kos() -> Dict[str, Any]:
    lb_dosya_log("kos")
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(LB_IS_TANIMI)
    if not kap.get("gecti"):
        raise LBHata("kontrol kapısı geçmedi")
    for yol, ad in ((LB_TEST_JSON, "test"), (LB_HAZIRLA_JSON, "hazirla"), (LB_LISTE_JSON, "liste")):
        if not os.path.exists(yol):
            raise LBHata(f"önce `{ad}`")
        if ad != "liste" and not lb_json_oku(yol).get("gecti"):
            raise LBHata(f"`{ad}` geçmedi")
    if not os.path.exists(LB_LISTELER):
        raise LBHata("liste dosyası yok; önce `liste`")
    t00 = time.time()
    O = Ortam()
    Mk = Makine(O)
    LST = pd.read_parquet(LB_LISTELER); HV = pd.read_parquet(LB_HAVUZ); BL = pd.read_parquet(LB_BILGI_LISTE)
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM, "kontrol_kapisi": kap["gecti"]}
    R["test"] = lb_json_oku(LB_TEST_JSON); R["hazirla"] = lb_json_oku(LB_HAZIRLA_JSON); R["liste"] = lb_json_oku(LB_LISTE_JSON)
    tohum = [PA.PA_TOHUM_TABAN + k for k in range(LB_NT)]

    def blok(yillar, liste_ad, havuz_ad, isaret_ad, rast_havuz, etiket, rastgele=True, kur=True):
        bas = O.yil_sinir(yillar[0])[0]; son = O.son if yillar[-1] == 2026 else O.yil_sinir(yillar[-1])[1]
        rbas = bas; rson = son
        out: Dict[str, Any] = {}
        # puanlı liste + kural
        d, say = Mk.tablo(uyelik_yillik(liste_ad, O), rbas, rson)
        V = pa_veri(O, d)
        pr = para(O, V, yillar, tohum, bas, son)
        bk = bekle(O, liste_ad, yillar, gun=True)
        out["liste"] = {"atilan": say, "islem": islem_olcu(O, d), "suren": ozet(pr["suren"]), "dd": float(np.median(pr["dd"])),
                        "doluluk": float(np.mean(pr["doluluk"])), "kapali": float(np.median(pr["kapali"])),
                        "yil": {y: ozet(pr["yil"][y]) for y in yillar}, "bekle": bk}
        out["_d"] = d; out["_pr"] = pr
        if rastgele:
            rs, rb, ryil, rbyil = [], [], {y: [] for y in yillar}, {y: [] for y in yillar}
            for k in range(LB_NT):
                rng = np.random.default_rng(LB_RAST_TOHUM + k)
                rl = {}
                for y in yillar:
                    hv = rast_havuz[y]
                    n = len(liste_ad[y]) if len(liste_ad[y]) else LB_N
                    rl[y] = list(rng.choice(hv, size=min(n, len(hv)), replace=False)) if len(hv) else []
                dr, _ = Mk.tablo(uyelik_yillik(rl, O), rbas, rson)
                Vr = pa_veri(O, dr) if len(dr) else None
                s = PA.pa_sira_rastgele(Vr, PA.PA_TOHUM_TABAN + k) if Vr is not None else None
                rs.append(PA.pa_sim(Vr, s, bas, son, "V1")["toplam_son"] if Vr is not None else 1000.0)
                bb = bekle(O, rl, yillar)
                rb.append(bb["suren"])
                for y in yillar:
                    d0, d1 = O.yil_sinir(y)
                    if y == 2026:
                        d1 = O.son
                    ryil[y].append(PA.pa_sim(Vr, s, d0, d1, "V1")["toplam_son"] if Vr is not None else 1000.0)
                    rbyil[y].append(bb["yil"][y])
            rs = np.array(rs); rb = np.array(rb)
            lo = out["liste"]["suren"]["ortanca"]
            out["rastgele_kural"] = dict(ozet(rs), yuzdelik=float((rs < lo).mean() * 100), p90=float(np.percentile(rs, 90)),
                                         yil={y: ozet(np.array(v)) for y, v in ryil.items()})
            out["rastgele_bekle"] = dict(ozet(rb), yuzdelik=float((rb < bk["suren"]).mean() * 100),
                                         yil={y: ozet(np.array(v)) for y, v in rbyil.items()})
            out["_rs"] = rs; out["_ryil"] = ryil
        if kur and havuz_ad is not None:
            for ad, hl in (("havuz", havuz_ad), ("isaretli", isaret_ad)):
                dh, sh = Mk.tablo(uyelik_yillik(hl, O), rbas, rson)
                Vh = pa_veri(O, dh)
                ph = para(O, Vh, yillar, tohum, bas, son)
                out[ad] = {"atilan": sh, "islem": islem_olcu(O, dh), "suren": ozet(ph["suren"]), "dd": float(np.median(ph["dd"])),
                           "doluluk": float(np.mean(ph["doluluk"])), "yil": {y: ozet(ph["yil"][y]) for y in yillar},
                           "bekle": bekle(O, hl, yillar, gun=True), "hisse_yil": {y: len(hl[y]) for y in yillar}}
        lb_log.info("%s bitti (%.0f sn)", etiket, time.time() - t00)
        return out

    def ldict(df, yillar):
        return {y: df[df["yil"] == y].sort_values("sira")["sembol"].tolist() for y in yillar}

    L20 = ldict(LST[LST["kol"] == "N20"], LB_YILLAR)
    HU = {y: HV[(HV["yil"] == y) & HV["H2"]]["sembol"].tolist() for y in LB_YILLAR}
    HI = {y: HV[(HV["yil"] == y) & ~HV["H2"]]["sembol"].tolist() for y in LB_YILLAR}
    ana = blok(LB_YILLAR, L20, HU, HI, HU, "BIRINCIL")
    # karar
    lo = ana["liste"]["suren"]["ortanca"]; bks = ana["liste"]["bekle"]["suren"]
    A = bool(lo > ana["rastgele_kural"]["p90"])
    yil_ust = sum(int(ana["liste"]["yil"][y]["ortanca"] >= ana["liste"]["bekle"]["yil"][y]) for y in LB_YILLAR)
    Bk = bool(lo > bks and yil_ust >= 4)
    et = {(True, True): "LİSTE + BOLLINGER: ADAY", (True, False): "SEÇİM AYIRIYOR, AL-SAT BEKLEMEYİ GEÇMİYOR",
          (False, True): "AL-SAT BU LİSTEDE BEKLEMEYİ GEÇİYOR, SEÇİM RASTGELE LİSTEDEN İYİ DEĞİL (KIRILGAN; BİLGİ)",
          (False, False): "TUTMADI"}[(A, Bk)]
    R["karar"] = {"A": A, "B": Bk, "etiket": et, "liste_kural_suren": lo, "rastgele_p90": ana["rastgele_kural"]["p90"],
                  "liste_bekle_suren": bks, "kural_ge_bekle_yil": yil_ust}
    lb_log.info("KARAR: %s", R["karar"])
    # bağımsız denetim dosyaları
    d = ana["_d"].copy()
    d["giris"] = O.AO[d["g"].to_numpy(), d["j"].to_numpy()]
    d["cikis"] = np.where(d["acik"], O.ACf[O.son, d["j"].to_numpy()], O.AO[d["x"].to_numpy(), d["j"].to_numpy()])
    d["getiri"] = d["cikis"] / d["giris"] - 1.0
    d[["sembol", "j", "t", "g", "u", "x", "giris", "cikis", "getiri", "acik"]].to_parquet(LB_ISLEMLER, index=False)
    lb_json_yaz({"tohum": tohum, "suren": ana["_pr"]["suren"], "yil": ana["_pr"]["yil"],
                 "rastgele_liste_kural_suren": ana["_rs"], "rastgele_liste_kural_yil": ana["_ryil"]}, LB_PARA_DIZI)
    # BİLGİ KOLLARI
    bil: Dict[str, Any] = {}
    for kol in ("N10", "N40", "ATLA1"):
        Lk = ldict(BL[BL["kol"] == kol], LB_YILLAR)
        b = blok(LB_YILLAR, Lk, None, None, HU, kol, rastgele=(kol != "ATLA1"), kur=False)
        bil[kol] = {k: v for k, v in b.items() if not k.startswith("_")}
    # çeyreklik
    CQ = BL[BL["kol"] == "CEYREK"]
    uy: Dict[str, List[Tuple[int, int]]] = {}
    cq_bek = {}
    for y in LB_YILLAR:
        sinir = [(y, 1, 3), (y, 4, 6), (y, 7, 9), (y, 10, 12)]
        for q, (yy, a1, a2) in enumerate(sinir, start=1):
            ads = CQ[(CQ["yil"] == y) & (CQ["ceyrek"] == q)]["sembol"].tolist()
            if not ads:
                continue
            a = O.ix(f"{yy}-{a1:02d}-01"); b_ = O.son_gun(yy, a2)
            if a > O.son:
                continue
            b_ = min(b_, O.son)
            for s in ads:
                uy.setdefault(s, []).append((a, b_))
            # beklemek (çeyrek)
            jj = [O.jmap[s] for s in ads]
            r = []
            for j in jj:
                gv = np.nonzero(O.gec[a:b_ + 1, j])[0]
                r.append(O.ACf[b_, j] / O.AO[a + int(gv[0]), j] if len(gv) else 1.0)
            cq_bek[(y, q)] = float(np.mean(r)) * (1.0 - PA.PA_MALIYET)
    bas = O.yil_sinir(2021)[0]
    dq, sq = Mk.tablo(uy, bas, O.son)
    Vq = pa_veri(O, dq)
    pq_ = para(O, Vq, LB_YILLAR, tohum, bas, O.son)
    bq_yil = {y: 1000.0 * float(np.prod([v for (yy, q), v in cq_bek.items() if yy == y])) for y in LB_YILLAR}
    bil["CEYREK"] = {"atilan": sq, "islem": islem_olcu(O, dq), "suren": ozet(pq_["suren"]), "dd": float(np.median(pq_["dd"])),
                     "yil": {y: ozet(pq_["yil"][y]) for y in LB_YILLAR},
                     "bekle": {"yil": bq_yil, "suren": 1000.0 * float(np.prod([bq_yil[y] / 1000.0 for y in LB_YILLAR]))}}
    # ikinci blok 2015 - 2020
    L2 = ldict(LST[LST["kol"] == "N20"], LB_BLOK2)
    HU2 = {y: HV[(HV["yil"] == y) & HV["H2"]]["sembol"].tolist() for y in LB_BLOK2}
    HI2 = {y: HV[(HV["yil"] == y) & ~HV["H2"]]["sembol"].tolist() for y in LB_BLOK2}
    b2 = blok(LB_BLOK2, L2, HU2, HI2, HU2, "BLOK2")
    lo2 = b2["liste"]["suren"]["ortanca"]
    b2["karar_ayni_kural"] = {"A": bool(lo2 > b2["rastgele_kural"]["p90"]),
                              "B": bool(lo2 > b2["liste"]["bekle"]["suren"] and sum(int(b2["liste"]["yil"][y]["ortanca"] >= b2["liste"]["bekle"]["yil"][y]) for y in LB_BLOK2) >= 4)}
    bil["BLOK2"] = {k: v for k, v in b2.items() if not k.startswith("_")}
    R["birincil"] = {k: v for k, v in ana.items() if not k.startswith("_")}
    R["bilgi_kollari"] = bil
    # 2026 işlem dökümü + DGXX
    R["y2026"] = y2026(O, Mk, L20, ana)
    R["sure_sn"] = round(time.time() - t00, 1)
    lb_json_yaz(R, LB_SONUC)
    rapor_yaz(R)
    return R


def y2026(O: Ortam, Mk: Makine, L20: Dict[int, List[str]], ana: Dict[str, Any]) -> Dict[str, Any]:
    d0, _ = O.yil_sinir(2026)
    d = ana["_d"]
    out: Dict[str, Any] = {"hisse": []}
    LST = pd.read_parquet(LB_LISTELER)
    L = LST[(LST["kol"] == "N20") & (LST["yil"] == 2026)].sort_values("sira")
    for _, r in L.iterrows():
        j = int(r["j"]); s = r["sembol"]
        z = d[(d["j"] == j) & (d["g"] >= d0)].sort_values("g")
        isl = []
        for _, q in z.iterrows():
            g = int(q["g"]); x = int(q["x"])
            isl.append({"alis_gunu": str(O.tar[g]), "alis": float(O.AO[g, j]),
                        "satis_gunu": None if q["acik"] else str(O.tar[x]),
                        "satis": float(O.ACf[O.son, j]) if q["acik"] else float(O.AO[x, j]),
                        "yuzde": float((O.ACf[O.son, j] if q["acik"] else O.AO[x, j]) / O.AO[g, j] - 1.0) * 100, "acik": bool(q["acik"])})
        gv = np.nonzero(O.gec[d0:, j])[0]
        bk = float(O.ACf[O.son, j] / O.AO[d0 + int(gv[0]), j] - 1.0) * 100 if len(gv) else np.nan
        # süzülen (x3 / çıkış geçersiz) işlem var mı
        ham = Mk.hisse(j, ((d0, O.son),), O.yil_sinir(2021)[0], O.son)
        out["hisse"].append({"sembol": s, "puan": int(r["puan"]), "maddeler": [m for m in ("P1", "P2", "P3", "P4", "P5", "P6") if int(r[m])],
                             "islem": isl, "bekle_yuzde": bk, "makine_2026_ham": int(sum(1 for q in ham if q[1] >= d0))})
    # k = 0 kura sırasının hesabı (2026 yılı baştan)
    V = pa_veri(O, d)
    s = PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + 0)
    o = PA.pa_sim(V, s, d0, O.son, "V1", gunluk_kayit=True, tarih=O.tar)
    out["k0"] = {"son": o["toplam_son"], "kayit": [{k2: (v if not isinstance(v, float) else round(v, 2)) for k2, v in e.items()} for e in o["_kayit"]]}
    # DGXX
    jd = O.jmap.get("DGXX")
    if jd is not None:
        ham = Mk.hisse(jd, ((d0, O.son),), d0, O.son)
        out["DGXX_kural_2026_tek_basina"] = [{"alis_gunu": str(O.tar[g]), "alis": float(O.AO[g, jd]),
                                              "satis_gunu": None if ac else str(O.tar[x]),
                                              "yuzde": float(((O.ACf[O.son, jd] if ac else O.AO[x, jd]) / O.AO[g, jd] - 1.0) * 100),
                                              "acik": bool(ac),
                                              "x3": bool((O.cs[x, jd] - O.cs[t, jd]) > 0)} for (t, g, x, u, r, ac) in ham]
        gv = np.nonzero(O.gec[d0:, jd])[0]
        out["DGXX_bekle_yuzde"] = float(O.ACf[O.son, jd] / O.AO[d0 + int(gv[0]), jd] - 1.0) * 100 if len(gv) else None
    return out


# ------------------------------------------------------------------ EK: TREND SÜZGEÇLERİ (IZ_ARA7_LISTE_BOLL_EK_2026-12-10.md)
LB_EK_TANIM = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_EK_2026-12-10.md")
LB_EK_DIR = os.path.join(LB_DIR, "ek")
LB_EK_SONUC = os.path.join(_BURADA, "liste_boll_ek_sonuc.json")
LB_EK_T2 = os.path.join(LB_EK_DIR, "listeler_T2.parquet")
LB_EK_PARA = os.path.join(LB_EK_DIR, "para_dizi_ek.json")
LB_EK_SMA = 200
LB_EK_KESME_N = 300
LB_EK_KESME_TOHUM = 20261211


def ek_sma_ustu(ACf: np.ndarray, n: int = LB_EK_SMA) -> np.ndarray:
    """F1[t, j] = ACf[t, j] > son n satırın (t dahil) ortalaması; pencerede n sonlu değer yoksa False."""
    T, N = ACf.shape
    fin = np.isfinite(ACf)
    cs = np.vstack([np.zeros((1, N)), np.cumsum(np.where(fin, ACf, 0.0), axis=0)])
    cc = np.vstack([np.zeros((1, N), np.int64), np.cumsum(fin.astype(np.int64), axis=0)])
    F = np.zeros((T, N), bool)
    if T < n:
        return F
    s = cs[n:] - cs[:-n]; c = cc[n:] - cc[:-n]           # satır t = n-1 .. T-1
    with np.errstate(invalid="ignore", divide="ignore"):
        ort = s / np.maximum(c, 1)
        F[n - 1:] = (c == n) & fin[n - 1:] & (ACf[n - 1:] > ort)
    return F


def ek_piyasa(ACf: np.ndarray, gec: np.ndarray, ev: np.ndarray, n: int = LB_EK_SMA) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Likit evrenin eşit ağırlıklı endeksi: r[t] = ev & geçerli (t ve t-1) hisselerin kapanıştan kapanışa getiri
    ortalaması; I birikimli (I[0] = 1). İzin[t] = NOT (I[t] < son n satır ortalaması); t < n-1: izin (ortalama yok)."""
    T = ACf.shape[0]
    m = np.zeros(T)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = ACf[1:] / ACf[:-1] - 1.0
    ok = ev[1:] & gec[1:] & gec[:-1] & np.isfinite(r)
    sy = ok.sum(axis=1)
    m[1:] = np.where(sy > 0, np.where(ok, r, 0.0).sum(axis=1) / np.maximum(sy, 1), 0.0)
    I = np.cumprod(1.0 + m)
    izin = np.ones(T, bool)
    c = np.concatenate([[0.0], np.cumsum(I)])
    sma = np.full(T, np.nan)
    sma[n - 1:] = (c[n:] - c[:-n]) / n
    izin[n - 1:] = ~(I[n - 1:] < sma[n - 1:])
    return izin, I, sma


def ek_kesme(O: Ortam, F1: np.ndarray, izin3: np.ndarray, yillar: List[int] = LB_YILLAR) -> Dict[str, Any]:
    """Kesme denetimi: rastgele (hisse, gün) kararlarında veri t'de fiziksel kesilir, karar ayrı yazımla yeniden
    hesaplanır (T1: pencere ortalaması; T3: endeks nanmean ile baştan). T2 karar günleri de eklenir."""
    rng = np.random.default_rng(LB_EK_KESME_TOHUM)
    a = O.ix(f"{yillar[0] - 1}-12-01"); b = O.son if yillar[-1] == 2026 else O.yil_sinir(yillar[-1])[1]
    sj, st = np.nonzero(O.sig[a:b + 1].T)
    sec = rng.choice(len(sj), size=LB_EK_KESME_N, replace=False)
    kar = [(int(sj[i]), int(st[i]) + a) for i in sec]
    # T2 karar günleri (her yıl 20 rastgele hisse)
    for y in yillar:
        k = O.son_gun(y - 1, 12)
        jj = np.nonzero(np.isfinite(O.ACf[k]))[0]
        kar += [(int(j), k) for j in rng.choice(jj, size=20, replace=False)]
    f1 = 0; f3 = 0; tset = sorted(set(t for _, t in kar))
    t3 = {}
    for t in tset:
        A = O.ACf[:t + 1]; G = O.gec[:t + 1]; E = O.ev[:t + 1]        # veri t'de kesik
        with np.errstate(invalid="ignore", divide="ignore"):
            r = A[1:] / A[:-1] - 1.0
        r = np.where(E[1:] & G[1:] & G[:-1] & np.isfinite(r), r, np.nan)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            mm = np.nanmean(r, axis=1)                                     # hiç hisse yoksa NaN -> 0
        mm = np.nan_to_num(mm, nan=0.0)
        I = np.concatenate([[1.0], np.cumprod(1.0 + mm)])
        t3[t] = True if len(I) < LB_EK_SMA else not (I[-1] < I[-LB_EK_SMA:].mean())
    for j, t in kar:
        w = O.ACf[:t + 1, j][-LB_EK_SMA:]
        k1 = bool(t >= LB_EK_SMA - 1 and np.isfinite(w).all() and O.ACf[t, j] > w.mean())
        f1 += int(k1 != bool(F1[t, j]))
        f3 += int(t3[t] != bool(izin3[t]))
    return {"karar": len(kar), "gun": len(tset), "T1_fark": f1, "T3_fark": f3, "gecti": bool(f1 == 0 and f3 == 0)}


def ek_t2_liste(O: Ortam, F1: np.ndarray, yillar: List[int] = LB_YILLAR) -> Tuple[Dict[int, List[str]], Dict[int, List[str]], pd.DataFrame]:
    """T2: P6 yerine P6' = karar günü kapanışı 200 satır ortalamasının üstünde; öteki maddeler / sıra / N aynı."""
    M = satir_oku()
    L2, H2, par = {}, {}, []
    for y in yillar:
        karar = O.son_gun(y - 1, 12)
        h = havuz_kur(O, M, karar)
        h["P6_eski"] = h["P6"]
        h["P6"] = F1[karar, h["j"].to_numpy()].astype(int)
        h["puan"] = h[["P1", "P2", "P3", "P4", "P5", "P6"]].sum(axis=1).astype(int)
        h = sirala(h)
        L = liste_sec(h, LB_N)
        L2[y] = L["sembol"].tolist()
        H2[y] = h[h["H2"] & (h["P6"] == 1)]["sembol"].tolist()
        par.append(L.assign(yil=y)[["yil", "sembol", "j", "puan", "P1", "P2", "P3", "P4", "P5", "P6", "P6_eski", "sira",
                                    "kirmizi", "buyume", "dv20", "pd", "tepe_oran", "karar_gunu"]])
    return L2, H2, pd.concat(par, ignore_index=True)


def _ek_kos(yillar: List[int], dizin: str, sonuc: str, ana_kol: str, komut: str) -> Dict[str, Any]:
    """EK kolları; yillar dönemi. ana_kol: süzgeçsiz eşlik için ana sonuçtaki blok ('birincil' ya da 'BLOK2')."""
    lb_dosya_log(komut)
    os.makedirs(dizin, exist_ok=True)
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(LB_IS_TANIMI)
    if not kap.get("gecti"):
        raise LBHata("kontrol kapısı geçmedi")
    if not os.path.exists(LB_EK_TANIM):
        raise LBHata("EK tanım dosyası yok")
    if not os.path.exists(LB_SONUC):
        raise LBHata("önce ana `kos`")
    ANA = lb_json_oku(LB_SONUC)
    t00 = time.time()
    O = Ortam()
    LST = pd.read_parquet(LB_LISTELER); HV = pd.read_parquet(LB_HAVUZ)
    L20 = {y: LST[(LST["kol"] == "N20") & (LST["yil"] == y)].sort_values("sira")["sembol"].tolist() for y in yillar}
    HU = {y: HV[(HV["yil"] == y) & HV["H2"]]["sembol"].tolist() for y in yillar}
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM + " + EK", "kontrol_kapisi": kap["gecti"]}
    # süzgeçler
    F1 = ek_sma_ustu(O.ACf)
    izin3, I3, sma3 = ek_piyasa(O.ACf, O.gec, O.ev)
    F3 = np.repeat(izin3[:, None], O.N, axis=1)
    # MEKANİK 1: kesme denetimi
    R["kesme"] = ek_kesme(O, F1, izin3, yillar)
    lb_log.info("kesme: %s", R["kesme"])
    if not R["kesme"]["gecti"]:
        raise LBHata(f"kesme denetimi geçmedi: {R['kesme']}")
    # MEKANİK 2: T2 listesi getirisiz dosyaya
    L2, HU2, T2df = ek_t2_liste(O, F1, yillar)
    T2df.to_parquet(os.path.join(dizin, "listeler_T2.parquet"), index=False)
    R["T2_liste"] = {str(y): L2[y] for y in yillar}
    R["T2_havuz_boyu"] = {str(y): len(HU2[y]) for y in yillar}
    R["T2_ortak_ana"] = {str(y): len(set(L2[y]) & set(L20[y])) for y in yillar}
    lb_log.info("T2 listesi yazıldı (getirisiz): %s", R["T2_ortak_ana"])
    tohum = [PA.PA_TOHUM_TABAN + k for k in range(LB_NT)]
    bas = O.yil_sinir(yillar[0])[0]; son = O.son if yillar[-1] == 2026 else O.yil_sinir(yillar[-1])[1]

    def kol(Mk: Makine, liste: Dict[int, List[str]], havuz: Dict[int, List[str]], rast_havuz: Dict[int, List[str]],
            rastgele: bool = True) -> Dict[str, Any]:
        d, say = Mk.tablo(uyelik_yillik(liste, O), bas, son)
        pr = para(O, pa_veri(O, d), yillar, tohum, bas, son)
        bk = bekle(O, liste, yillar, gun=True)
        out = {"atilan": say, "islem": islem_olcu(O, d), "suren": ozet(pr["suren"]), "dd": float(np.median(pr["dd"])),
               "doluluk": float(np.mean(pr["doluluk"])), "yil": {y: ozet(pr["yil"][y]) for y in yillar}, "bekle": bk,
               "_d": d, "_pr": pr}
        dh, sh = Mk.tablo(uyelik_yillik(havuz, O), bas, son)
        ph = para(O, pa_veri(O, dh), yillar, tohum, bas, son)
        out["havuz"] = {"atilan": sh, "islem": islem_olcu(O, dh), "suren": ozet(ph["suren"]), "dd": float(np.median(ph["dd"])),
                        "doluluk": float(np.mean(ph["doluluk"])), "yil": {y: ozet(ph["yil"][y]) for y in yillar},
                        "bekle": bekle(O, havuz, yillar), "hisse_yil": {y: len(havuz[y]) for y in yillar}, "_s": ph["suren"]}
        if rastgele:
            rs = []
            for k in range(LB_NT):
                rng = np.random.default_rng(LB_RAST_TOHUM + k)
                rl = {}
                for y in yillar:
                    hv = rast_havuz[y]
                    n = len(liste[y]) if len(liste[y]) else LB_N
                    rl[y] = list(rng.choice(hv, size=min(n, len(hv)), replace=False)) if len(hv) else []
                dr, _ = Mk.tablo(uyelik_yillik(rl, O), bas, son)
                if len(dr):
                    Vr = pa_veri(O, dr)
                    rs.append(PA.pa_sim(Vr, PA.pa_sira_rastgele(Vr, PA.PA_TOHUM_TABAN + k), bas, son, "V1")["toplam_son"])
                else:
                    rs.append(1000.0)
            rs = np.array(rs)
            lo = out["suren"]["ortanca"]
            out["rastgele_kural"] = dict(ozet(rs), yuzdelik=float((rs < lo).mean() * 100), p90=float(np.percentile(rs, 90)))
            out["_rs"] = rs
        lb_log.info("kol bitti (%.0f sn)", time.time() - t00)
        return out

    M0 = Makine(O)
    taban = kol(M0, L20, HU, HU, rastgele=False)
    # MEKANİK 3: süzgeçsiz eşlik (ana sayılar birebir)
    AK = ANA["birincil"] if ana_kol == "birincil" else ANA["bilgi_kollari"][ana_kol]
    a_l = AK["liste"]["suren"]; a_h = AK["havuz"]["suren"]
    es = {"liste": [taban["suren"][k] - a_l[k] for k in ("ortanca", "p5", "p95")],
          "havuz": [taban["havuz"]["suren"][k] - a_h[k] for k in ("ortanca", "p5", "p95")],
          "liste_bekle": taban["bekle"]["suren"] - AK["liste"]["bekle"]["suren"],
          "islem_n": taban["islem"]["n"] - AK["liste"]["islem"]["n"]}
    es["gecti"] = bool(max(abs(v) for v in es["liste"] + es["havuz"] + [es["liste_bekle"], es["islem_n"]]) < 1e-6)
    R["suzgecsiz_eslik"] = es
    lb_log.info("süzgeçsiz eşlik: %s", es)
    if not es["gecti"]:
        raise LBHata(f"süzgeçsiz eşlik tutmadı: {es}")
    R["bilgi_suzgec"] = {"T1_izinli_sinyal_payi_donem": float(F1[O.sig & (np.arange(O.T)[:, None] >= bas) & (np.arange(O.T)[:, None] <= son)].mean()),
                         "T3_izinli_gun_payi_donem": float(izin3[bas:son + 1].mean()),
                         "T3_endeks_donem_bas_son": [float(I3[bas]), float(I3[son])]}
    kollar = {"T1": (Makine(O, F1), L20, HU, HU), "T2": (M0, L2, HU2, HU2), "T3": (Makine(O, F3), L20, HU, HU)}
    para_dizi = {"tohum": tohum, "taban": {"suren": taban["_pr"]["suren"], "havuz": taban["havuz"]["_s"]}}
    R["taban"] = {k: v for k, v in taban.items() if not k.startswith("_")}
    R["taban"]["havuz"] = {k: v for k, v in taban["havuz"].items() if not k.startswith("_")}
    R["kollar"] = {}
    for ad, (Mk, liste, hv, rh) in kollar.items():
        z = kol(Mk, liste, hv, rh)
        s_k = z["_pr"]["suren"]; s_t = taban["_pr"]["suren"]
        gec_pay = float((s_k > s_t).mean())
        hv_pay = float((z["havuz"]["_s"] > taban["havuz"]["_s"]).mean())
        en_kotu = min(yillar, key=lambda y: z["yil"][y]["ortanca"])
        a = gec_pay >= 0.90
        b_para = z["suren"]["ortanca"] > z["bekle"]["suren"]
        b_dd = z["dd"] < taban["dd"]
        b = bool(b_para and b_dd)
        c = hv_pay >= 0.90
        if a and b and c:
            et = "SÜZGEÇ İYİLEŞTİRİYOR (ADAY)"
        elif a and not c:
            et = "YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)"
        elif (not a) and b_dd:
            et = "DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR"
        else:
            et = "İYİLEŞTİRMİYOR"
        R["kollar"][ad] = {k: v for k, v in z.items() if not k.startswith("_")}
        R["kollar"][ad]["havuz"] = {k: v for k, v in z["havuz"].items() if not k.startswith("_")}
        R["kollar"][ad]["karar"] = {"taban_gecme_payi": gec_pay, "havuz_gecme_payi": hv_pay, "en_kotu_yil": en_kotu,
                                    "a": bool(a), "b": b, "b_para": bool(b_para), "b_dd": bool(b_dd), "c": bool(c), "etiket": et}
        para_dizi[ad] = {"suren": s_k, "yil": z["_pr"]["yil"], "havuz": z["havuz"]["_s"], "rastgele": z["_rs"]}
        d = z["_d"].copy()
        jj = d["j"].to_numpy()
        d["giris"] = O.AO[d["g"].to_numpy(), jj]
        d["cikis"] = np.where(d["acik"], O.ACf[O.son, jj], O.AO[d["x"].to_numpy(), jj])
        d["getiri"] = d["cikis"] / d["giris"] - 1.0
        d[["sembol", "j", "t", "g", "u", "x", "giris", "cikis", "getiri", "acik"]].to_parquet(
            os.path.join(dizin, f"islemler_{ad}.parquet"), index=False)
        lb_log.info("%s: %s", ad, R["kollar"][ad]["karar"])
    lb_json_yaz(para_dizi, os.path.join(dizin, "para_dizi_ek.json" if komut == "ek" else f"para_dizi_{komut}.json"))
    R["sure_sn"] = round(time.time() - t00, 1)
    R["donem"] = [yillar[0], yillar[-1]]
    lb_json_yaz(R, sonuc)
    return R


def cmd_ek() -> Dict[str, Any]:
    return _ek_kos(LB_YILLAR, LB_EK_DIR, LB_EK_SONUC, "birincil", "ek")


LB_EK2_TANIM = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_EK2_2026-12-10.md")
LB_EK2_DIR = os.path.join(LB_DIR, "ek2")
LB_EK2_SONUC = os.path.join(_BURADA, "liste_boll_ek2_sonuc.json")


def cmd_ek2() -> Dict[str, Any]:
    """EK 2: aynı kollar 2015 - 2020 (ana işin BLOK2 listeleri ve havuzları)."""
    if not os.path.exists(LB_EK2_TANIM):
        raise LBHata("EK 2 tanım dosyası yok")
    return _ek_kos(LB_BLOK2, LB_EK2_DIR, LB_EK2_SONUC, "BLOK2", "ek2")


# ------------------------------------------------------------------ EK 3: YENİDEN GİRİŞ (Y1) VE 'KOŞANI BIRAK' (Y2)
# Ön kayıt (tek kaynak; değişmez): IZ_ARA7_LISTE_BOLL_EK3_2026-12-10.md (ef4cb4c). Eski komutların çıktısı değişmez:
# makine_hisse / Makine dokunulmadı; EK 3 kendi makinesini (makine_hisse_y; mod TABAN aynı kuralı verir) kullanır.
LB_EK3_TANIM = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_EK3_2026-12-10.md")
LB_EK3_DIR = os.path.join(LB_DIR, "ek3")
LB_EK3_SONUC = os.path.join(_BURADA, "liste_boll_ek3_sonuc.json")
LB_EK3_RAPOR = os.path.join(_IZ_ARA, "IZ_ARA7_LISTE_BOLL_EK3_RAPOR.md")
LB_EK3_KURU = os.path.join(LB_EK3_DIR, "kuru.json")
LB_EK3_PENCERE = 5                   # t-5 .. t-1
LB_EK3_KESME_TOHUM = 20261213
LB_EK3_KESME_OLAY = 200              # makine olaylarından (en çok)
LB_EK3_KESME_RAST = 200              # rastgele kararlar
LB_EK3_RG_CEKIM = 50                 # Y2 'rastgele giriş, aynı çıkış' çekim sayısı
LB_EK3_RG_TOHUM = 20261214
LB_EK3_KOLLAR = ("Y1", "Y2")


def ek3_orta(ACf: np.ndarray, gec: np.ndarray, w: int = B7.B7_W, parca: int = 200) -> np.ndarray:
    """ORTA (T x N): b7_bant ile aynı pencere ve aynı geçerlilik şartı (pencerenin hepsi geçerli bar; değilse NaN)."""
    from numpy.lib.stride_tricks import sliding_window_view as swv
    T, N = ACf.shape
    M = np.full((T, N), np.nan)
    if T < w:
        return M
    for c0 in range(0, N, parca):
        c1 = min(N, c0 + parca)
        V = swv(ACf[:, c0:c1], w, axis=0)
        with np.errstate(invalid="ignore"):
            m = V.mean(axis=-1)
        tam = swv(gec[:, c0:c1], w, axis=0).all(axis=-1)
        M[w - 1:, c0:c1] = np.where(tam, m, np.nan)
    return M


def ek3_diziler(ACf: np.ndarray, AO: np.ndarray, Lf: np.ndarray, ORTA: np.ndarray, ev: np.ndarray, gec: np.ndarray,
                alt: np.ndarray) -> Dict[str, np.ndarray]:
    """C1[t]: Y1 gün şartı (geçerli bar, ORTA sonlu, kapanış > ORTA, kapanış > açılış, kapanış > önceki kapanış, ev);
    W[t]: Lf <= ORTA; nxa: t'den başlayan ilk ALT TEMAS; nxo: t'den başlayan ilk 'geçerli bar ve kapanış < ORTA' günü."""
    onceki = np.vstack([np.full((1, ACf.shape[1]), np.nan), ACf[:-1]])
    with np.errstate(invalid="ignore"):
        fin = np.isfinite(ORTA)
        C1 = gec & fin & (ACf > ORTA) & (ACf > AO) & (ACf > onceki) & ev
        W = fin & (Lf <= ORTA)
        BO = gec & fin & (ACf < ORTA)
    return {"C1": C1, "W": W, "nxa": B7.b7_sonraki(alt), "nxo": B7.b7_sonraki(BO)}


def makine_hisse_y(ts: np.ndarray, c1_j: np.ndarray, w_j: np.ndarray, gec_j: np.ndarray, ao_j: np.ndarray,
                   LA_j: np.ndarray, nx_j: np.ndarray, nxa_j: np.ndarray, nxo_j: np.ndarray, son: int, rbas: int,
                   rson: int, izin_j: Optional[np.ndarray], mod: str) -> List[Tuple]:
    """EK 3 makinesi (tek hisse). Döner (t, g, x, u, r, acik, kaynak, u1). mod:
    TABAN: makine_hisse(..., yeni=True) ile aynı kural.
    Y1: + ek giriş: son kapanan işlemin çıkış sinyal günü y (üst temas) sonrasında alt temas yokken (t'de de yok),
        t > y, t-5 .. t-1 içinde y'den sonraki bir günde Lf <= ORTA, C1[t]; giriş t+1 açılış; çıkış taban.
    Y2: giriş taban; girişten sonraki ilk üst temas u1 silahlandırır; u1 ve sonrasında ilk 'kapanış < ORTA' günü k
        çıkış sinyali, satış k+1 açılış; kilit = k. Silahlanmayan / tetiklenmeyen işlem AÇIK (x = son)."""
    if mod not in ("TABAN", "Y1", "Y2"):
        raise LBHata(f"mod: {mod}")
    ts = ts[(ts + 1 >= rbas) & (ts + 1 <= rson)]
    if izin_j is not None and len(ts):
        ts = ts[izin_j[ts + 1]]
    if mod == "Y1":
        yd = np.nonzero(c1_j)[0]
        yd = yd[(yd + 1 >= rbas) & (yd + 1 <= rson) & (yd + 1 <= son)]
        if izin_j is not None and len(yd):
            yd = yd[izin_j[yd + 1]]
    else:
        yd = np.zeros(0, np.int64)
    out = []
    kilit = -1; serbest = -1; y1u = -1
    while True:
        # sıradaki taban girişi (durum yalnız girişte değişir; atlanan sinyal durum değiştirmez)
        tb = None
        for t in ts[np.searchsorted(ts, serbest, side="left"):]:
            t = int(t)
            if not gec_j[t + 1]:
                continue
            if int(LA_j[t - 1]) <= kilit:
                continue
            tb = t
            break
        ty = None
        if mod == "Y1" and y1u >= 0:
            lo = max(serbest, y1u + 1)
            na = int(nxa_j[y1u + 1]) if y1u + 1 < len(nxa_j) else len(nxa_j)
            for t in yd[np.searchsorted(yd, lo, side="left"):]:
                t = int(t)
                if t >= na or (tb is not None and t >= tb):
                    break
                if not gec_j[t + 1]:
                    continue
                if w_j[max(y1u + 1, t - LB_EK3_PENCERE):t].any():
                    ty = t
                    break
        if tb is None and ty is None:
            break
        if ty is not None and (tb is None or ty < tb):
            t, kay = ty, "Y1"
        else:
            t, kay = tb, "TABAN"
        g = t + 1
        u1 = int(nx_j[g])
        if mod == "Y2":
            if u1 >= son:
                out.append((t, g, son, -1, np.nan, True, kay, -1))
                break
            k = int(nxo_j[u1])
            if k >= son:
                out.append((t, g, son, -1, np.nan, True, kay, u1))
                break
            x = k + 1
            out.append((t, g, x, k, float(ao_j[x] / ao_j[g] - 1.0), False, kay, u1))
            kilit = k; serbest = x
        else:
            if u1 >= son:
                out.append((t, g, son, -1, np.nan, True, kay, -1))
                break
            x = u1 + 1
            out.append((t, g, x, u1, float(ao_j[x] / ao_j[g] - 1.0), False, kay, u1))
            kilit = u1; serbest = x; y1u = u1
    return out


class Makine3(Makine):
    """EK 3 makinesi; Makine ile aynı önbellek ve süzme (tablo), ek sütunlar 'kay' ve 'u1'."""

    def __init__(self, O: Ortam, D: Dict[str, np.ndarray], mod: str):
        super().__init__(O)
        self.D = D
        self.mod = mod

    def hisse(self, j: int, donemler: Tuple[Tuple[int, int], ...], rbas: int, rson: int) -> list:
        a = (j, donemler, rbas, rson)
        if a not in self._bellek:
            O = self.O; D = self.D
            izin = np.zeros(O.T, bool)
            for x0, x1 in donemler:
                izin[x0:x1 + 1] = True
            self._bellek[a] = makine_hisse_y(O.ts[j], D["C1"][:, j], D["W"][:, j], O.gec[:, j], O.AO[:, j], O.LA[:, j],
                                             O.nx[:, j], D["nxa"][:, j], D["nxo"][:, j], O.son, rbas, rson, izin, self.mod)
        return self._bellek[a]

    def tablo(self, uyelik: Dict[str, List[Tuple[int, int]]], rbas: int, rson: int) -> Tuple[pd.DataFrame, Dict[str, int]]:
        O = self.O
        sat = []
        for s, dl in uyelik.items():
            j = O.jmap.get(s)
            if j is None:
                continue
            for z in self.hisse(j, tuple(sorted(dl)), rbas, rson):
                sat.append((j,) + tuple(z))
        d = pd.DataFrame(sat, columns=["j", "t", "g", "x", "u", "r", "acik", "kay", "u1"])
        say = {"makine": int(len(d))}
        if not len(d):
            say.update(cikis_gecersiz=0, x3=0, kalan=0)
            d["sembol"] = []
            return d, say
        jj = d["j"].to_numpy(); xx = d["x"].to_numpy(); tt = d["t"].to_numpy(); ac = d["acik"].to_numpy(bool)
        cg = (~ac) & (~O.gec[xx, jj])
        x3 = (O.cs[xx, jj] - O.cs[tt, jj]) > 0
        say["cikis_gecersiz"] = int(cg.sum()); say["x3"] = int((x3 & ~cg).sum())
        d = d[~(cg | x3)].copy()
        say["kalan"] = int(len(d))
        d["sembol"] = O.sem[d["j"].to_numpy()]
        return d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True), say


def ek3_sentetik() -> Dict[str, Any]:
    """Elle hesaplanmış beklentiler (T = 40; son = 39). Varsayılan mum: açılış 10,4, kapanış 10,5, en düşük 10,3,
    ORTA 10 -> C1 yok (kapanış = önceki kapanış), W yok. Alt temas 2 ve 30; üst temas 8, 18, 25, 35; taban sinyali 4, 32.
    Y1 beklentisi: 4 -> g5, u8, x9 (TABAN); 9 C1 ama t = u+1 (pencere boş; u günü 8'deki W sayılmaz); 10 kırmızı mum
    (kapanış < açılış); 12 C1, pencere 9..11'de W[9] -> g13, u18, x19 (Y1); 21 C1, W[20] -> g22, u25, x26 (Y1);
    28 C1 ama pencere 26..27'de W yok; 31 C1 + W[30] ama 30'da alt temas (Y1 kapandı); 32 taban (LA[31] = 30 > 25)
    -> g33, u35, x36; 38 C1 + W[37] -> g39 = son, AÇIK (Y1)."""
    R: Dict[str, Any] = {}
    T = 40; son = T - 1
    AO = np.full((T, 1), 10.4); AC = np.full((T, 1), 10.5); Lf = np.full((T, 1), 10.3); OR = np.full((T, 1), 10.0)
    ev = np.ones((T, 1), bool); gec = np.ones((T, 1), bool)
    for d in (9, 12, 21, 28, 31, 38):            # C1 günleri (yeşil, kapanış > önceki, > ORTA)
        AC[d] = 10.8
    AC[10] = 10.85; AO[10] = 10.9                 # kırmızı mum: kapanış > ORTA ve > önceki (10,8) ama < açılış
    for d in (8, 9, 20, 30, 37):                  # W günleri (Lf <= ORTA)
        Lf[d] = 9.9
    alt = np.zeros((T, 1), bool); alt[[2, 30]] = True
    ust = np.zeros((T, 1), bool); ust[[8, 18, 25, 35]] = True
    D = ek3_diziler(AC, AO, Lf, OR, ev, gec, alt)
    LA = son_alt_satir(alt)[:, 0]; nx = B7.b7_sonraki(ust)[:, 0]
    ts = np.array([4, 32])
    R["C1_gunleri"] = np.nonzero(D["C1"][:, 0])[0].tolist() == [9, 12, 21, 28, 31, 38]
    R["W_gunleri"] = np.nonzero(D["W"][:, 0])[0].tolist() == [8, 9, 20, 30, 37]

    def kos(mod, izin=None, ts_=ts, nxo=None, nx_=nx):
        return makine_hisse_y(ts_, D["C1"][:, 0], D["W"][:, 0], gec[:, 0], AO[:, 0], LA, nx_, D["nxa"][:, 0],
                              D["nxo"][:, 0] if nxo is None else nxo, son, 0, son, izin, mod)
    a = kos("Y1")
    R["Y1_zincir"] = [(t, g, x, ac, k) for (t, g, x, u, r, ac, k, u1) in a] == [
        (4, 5, 9, False, "TABAN"), (12, 13, 19, False, "Y1"), (21, 22, 26, False, "Y1"), (32, 33, 36, False, "TABAN"),
        (38, 39, son, True, "Y1")]
    # izin: g = 13 yasak -> 12 sinyali yok sayılır; y1u = 8 sürer; 21 (pencere 16..20 içinde 9'dan sonraki W[20]) girer
    iz = np.ones(T, bool); iz[13] = False
    a = kos("Y1", iz)
    R["Y1_izin"] = [(t, g, x, k) for (t, g, x, u, r, ac, k, u1) in a] == [
        (4, 5, 9, "TABAN"), (21, 22, 26, "Y1"), (32, 33, 36, "TABAN"), (38, 39, son, "Y1")]
    # TABAN modu = makine_hisse (yeni=True)
    a = kos("TABAN"); b = makine_hisse(ts, gec[:, 0], AO[:, 0], LA, nx, son, 0, son, None, True)
    R["TABAN_esit"] = [(z[0], z[1], z[2], z[3], z[5]) for z in a] == [(z[0], z[1], z[2], z[3], z[5]) for z in b]
    R["TABAN_zincir"] = [(t, g, x) for (t, g, x, u, r, ac, k, u1) in a] == [(4, 5, 9), (32, 33, 36)]
    # Y2 senaryo A: silahlanma günü (8) kapanışı ORTA altında -> k = 8, x = 9; ikinci işlem 33, u1 = 35, sonrası
    # kapanış < ORTA yok -> AÇIK (silahlı, tetiklenmemiş)
    AC2 = AC.copy(); AC2[8] = 9.5
    D2 = ek3_diziler(AC2, AO, Lf, OR, ev, gec, alt)
    a = kos("Y2", nxo=D2["nxo"][:, 0])
    R["Y2_A_silah_gunu"] = [(t, g, x, u, ac, u1) for (t, g, x, u, r, ac, k, u1) in a] == [
        (4, 5, 9, 8, False, 8), (32, 33, son, -1, True, 35)]
    # Y2 senaryo B: kapanış < ORTA 6 (silahlanmadan önce; sayılmaz), 11 ve 37 -> 4: k = 11, x = 12; 32: u1 35, k 37, x 38
    AC3 = AC.copy(); AC3[[6, 11, 37]] = 9.5
    D3 = ek3_diziler(AC3, AO, Lf, OR, ev, gec, alt)
    a = kos("Y2", ts_=np.array([4, 13, 32]), nxo=D3["nxo"][:, 0])
    R["Y2_B"] = [(t, g, x, u, u1) for (t, g, x, u, r, ac, k, u1) in a] == [(4, 5, 12, 11, 8), (32, 33, 38, 37, 35)]
    R["Y2_B_getiri"] = abs(a[0][4] - (AO[12, 0] / AO[5, 0] - 1.0)) < 1e-12
    # Y2 senaryo C: hiç silahlanmayan (üst temas yalnız 8) -> 32: g33, u1 = T -> AÇIK
    ust2 = np.zeros((T, 1), bool); ust2[8] = True
    nx2 = B7.b7_sonraki(ust2)[:, 0]
    a = kos("Y2", nxo=D3["nxo"][:, 0], nx_=nx2)
    R["Y2_C_silahsiz"] = [(t, g, x, u, ac, u1) for (t, g, x, u, r, ac, k, u1) in a] == [
        (4, 5, 12, 11, False, 8), (32, 33, son, -1, True, -1)]
    # C1 bileşen şartları (tek tek bozulunca C1 düşer)
    c = {}
    for ad, fn in (("kapanis_orta_alti", lambda A, O_, E: A.__setitem__((12, 0), 9.95)),
                   ("ev_yok", lambda A, O_, E: E.__setitem__((12, 0), False)),
                   ("orta_nan", lambda A, O_, E: O_.__setitem__((12, 0), np.nan))):
        A_ = AC.copy(); O_ = OR.copy(); E_ = ev.copy(); fn(A_, O_, E_)
        c[ad] = not bool(ek3_diziler(A_, AO, Lf, O_, E_, gec, alt)["C1"][12, 0])
    R["C1_bilesenler"] = all(c.values())
    R["gecti"] = all(v for k, v in R.items())
    return R


def ek3_orta_bant_fark(O: Ortam, ORTA: np.ndarray) -> float:
    with np.errstate(invalid="ignore"):
        m = (O.ALT + O.UST) / 2.0
        f = np.abs(ORTA - m) / np.abs(m)
    ok = np.isfinite(f)
    if (np.isfinite(ORTA) != np.isfinite(m)).any():
        return float("inf")
    return float(f[ok].max())


def _ek3_bant_kesik(A: np.ndarray, G: np.ndarray, s: int, w: int = B7.B7_W) -> Tuple[float, float, float]:
    """Kesik veride s satırının (ALT, ORTA, ÜST)'ü; bağımsız yazım (döngüyle)."""
    if s < w - 1 or not G[s - w + 1:s + 1].all():
        return np.nan, np.nan, np.nan
    v = A[s - w + 1:s + 1]
    m = float(np.mean(v)); sd = float(np.sqrt(np.mean((v - m) ** 2)))
    return m - B7.B7_KAT * sd, m, m + B7.B7_KAT * sd


def ek3_y1_karar_kesik(O: Ortam, j: int, t: int, y: int) -> bool:
    """Y1 gün kararı (t; son çıkış sinyali y) veri t'de fiziksel kesilerek, bağımsız yazımla."""
    A = O.ACf[:t + 1, j].copy(); G = O.gec[:t + 1, j].copy(); L = O.Lf[:t + 1, j].copy()
    AO_ = O.AO[:t + 1, j].copy(); E = O.ev[:t + 1, j].copy()
    if not (t > y):
        return False
    for s in range(y + 1, t + 1):                      # (y, t] içinde alt temas olmamalı
        lo, _, hi = _ek3_bant_kesik(A, G, s)
        if G[s] and np.isfinite(lo) and np.isfinite(hi) and L[s] <= lo:
            return False
    pen = False
    for s in range(max(y + 1, t - LB_EK3_PENCERE), t):
        _, m, _ = _ek3_bant_kesik(A, G, s)
        if np.isfinite(m) and np.isfinite(L[s]) and L[s] <= m:
            pen = True
    if not pen:
        return False
    _, m, _ = _ek3_bant_kesik(A, G, t)
    if not (G[t] and np.isfinite(m) and E[t]):
        return False
    return bool(A[t] > m and A[t] > AO_[t] and t >= 1 and np.isfinite(A[t - 1]) and A[t] > A[t - 1])


def ek3_y1_karar_tam(O: Ortam, D: Dict[str, np.ndarray], j: int, t: int, y: int) -> bool:
    if not (t > y):
        return False
    if int(D["nxa"][y + 1, j]) <= t:
        return False
    return bool(D["W"][max(y + 1, t - LB_EK3_PENCERE):t, j].any() and D["C1"][t, j])


def ek3_y2_karar_kesik(O: Ortam, j: int, u1: int, k: int) -> bool:
    """Y2 çıkış kararı: k, u1 ve sonrasında 'geçerli bar ve kapanış < ORTA' olan ilk gün mü (veri k'da kesik)."""
    A = O.ACf[:k + 1, j].copy(); G = O.gec[:k + 1, j].copy()
    for s in range(u1, k + 1):
        _, m, _ = _ek3_bant_kesik(A, G, s)
        if G[s] and np.isfinite(m) and A[s] < m:
            return s == k
    return False


def ek3_kesme(O: Ortam, D: Dict[str, np.ndarray], olay_y1: List[Tuple[int, int, int]], olay_y2: List[Tuple[int, int, int]],
              a: int, b: int) -> Dict[str, Any]:
    """Kesme denetimi: makine olaylarından (en çok LB_EK3_KESME_OLAY) + rastgele kararlar; tam diziyle karar ile kesik
    veriden bağımsız karar karşılaştırılır."""
    rng = np.random.default_rng(LB_EK3_KESME_TOHUM)
    k1 = [olay_y1[i] for i in rng.choice(len(olay_y1), size=min(LB_EK3_KESME_OLAY, len(olay_y1)), replace=False)] if olay_y1 else []
    k2 = [olay_y2[i] for i in rng.choice(len(olay_y2), size=min(LB_EK3_KESME_OLAY, len(olay_y2)), replace=False)] if olay_y2 else []
    sj = np.nonzero(O.ev[a:b + 1].any(axis=0))[0]
    for _ in range(LB_EK3_KESME_RAST):
        j = int(rng.choice(sj)); t = int(rng.integers(a + 30, b + 1)); y = t - int(rng.integers(1, 11))
        k1.append((j, t, y))
        u1 = int(rng.integers(a + 30, b - 20)); k = u1 + int(rng.integers(0, 16))
        k2.append((j, u1, k))
    f1 = sum(int(ek3_y1_karar_tam(O, D, j, t, y) != ek3_y1_karar_kesik(O, j, t, y)) for j, t, y in k1)
    f2 = sum(int((int(D["nxo"][u1, j]) == k) != ek3_y2_karar_kesik(O, j, u1, k)) for j, u1, k in k2)
    p1 = sum(int(ek3_y1_karar_tam(O, D, j, t, y)) for j, t, y in k1)
    p2 = sum(int(int(D["nxo"][u1, j]) == k) for j, u1, k in k2)
    return {"Y1_karar": len(k1), "Y1_olay": min(LB_EK3_KESME_OLAY, len(olay_y1)), "Y1_evet": p1, "Y1_fark": f1,
            "Y2_karar": len(k2), "Y2_olay": min(LB_EK3_KESME_OLAY, len(olay_y2)), "Y2_evet": p2, "Y2_fark": f2,
            "gecti": bool(f1 == 0 and f2 == 0 and len(k1) >= 300 and len(k2) >= 300)}


def ek3_taban_esit(O: Ortam, D: Dict[str, np.ndarray]) -> Dict[str, Any]:
    """Bütün hisselerde (listesiz; 2015-01 .. son) makine_hisse_y(TABAN) = makine_hisse(yeni=True)."""
    rbas = O.yil_sinir(2015)[0]; rson = O.son
    fark = 0; n = 0
    for j in range(O.N):
        a = makine_hisse_y(O.ts[j], None, None, O.gec[:, j], O.AO[:, j], O.LA[:, j], O.nx[:, j], None, None, O.son,
                           rbas, rson, None, "TABAN")
        b = makine_hisse(O.ts[j], O.gec[:, j], O.AO[:, j], O.LA[:, j], O.nx[:, j], O.son, rbas, rson, None, True)
        n += len(b)
        fark += int([z[:4] + (z[5],) for z in a] != [z[:4] + (z[5],) for z in b])
    return {"hisse_fark": fark, "islem": n, "gecti": fark == 0}


def _ek3_donem(O: Ortam, yillar: List[int]) -> Tuple[int, int]:
    return O.yil_sinir(yillar[0])[0], (O.son if yillar[-1] == 2026 else O.yil_sinir(yillar[-1])[1])


def _ek3_olaylar(O: Ortam, Mk: Makine3, uyelik: Dict[str, List[Tuple[int, int]]], bas: int, son: int, mod: str) -> list:
    """Kesme için makine olayları: Y1 -> (j, t, y) Y1 kaynaklı girişler (y = önceki işlemin çıkış sinyal günü);
    Y2 -> (j, u1, k) kapanan işlemler."""
    out = []
    for s, dl in uyelik.items():
        j = O.jmap.get(s)
        if j is None:
            continue
        z = Mk.hisse(j, tuple(sorted(dl)), bas, son)
        for i, q in enumerate(z):
            if mod == "Y1" and q[6] == "Y1" and i > 0:
                out.append((j, q[0], z[i - 1][3]))
            if mod == "Y2" and not q[5]:
                out.append((j, q[7], q[3]))
    return out


def ek3_kuru(O: Optional[Ortam] = None) -> Tuple[Dict[str, Any], Ortam, Dict[str, np.ndarray]]:
    """Mekanik denetimler (getirisiz; para yalnız taban eşliği için): sentetik, ORTA = bant ortası, TABAN modu =
    makine_hisse (bütün hisseler), taban sayıları (D1, D2) birebir, kesme denetimi, CORT sağlaması (yalnız tarih)."""
    R: Dict[str, Any] = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "surum": LB_SURUM + " + EK3"}
    R["sentetik"] = ek3_sentetik()
    lb_log.info("EK3 sentetik: %s", R["sentetik"])
    if not R["sentetik"]["gecti"]:
        raise LBHata(f"EK3 sentetik geçmedi: {R['sentetik']}")
    O = O or Ortam()
    ORTA = ek3_orta(O.ACf, O.gec)
    R["orta_bant_ortasi_goreli_fark_max"] = ek3_orta_bant_fark(O, ORTA)
    if not R["orta_bant_ortasi_goreli_fark_max"] < 1e-9:
        raise LBHata("ORTA bant ortasıyla tutmuyor")
    D = ek3_diziler(O.ACf, O.AO, O.Lf, ORTA, O.ev, O.gec, O.alt)
    D["ORTA"] = ORTA
    R["taban_mod_esit"] = ek3_taban_esit(O, D)
    lb_log.info("TABAN modu = makine_hisse: %s", R["taban_mod_esit"])
    if not R["taban_mod_esit"]["gecti"]:
        raise LBHata("TABAN modu makine_hisse ile aynı değil")
    ANA = lb_json_oku(LB_SONUC)
    LST = pd.read_parquet(LB_LISTELER); HV = pd.read_parquet(LB_HAVUZ)
    tohum = [PA.PA_TOHUM_TABAN + k for k in range(LB_NT)]
    es = {}; olay = {"Y1": [], "Y2": []}
    for dad, yillar, ak in (("D1", LB_YILLAR, ANA["birincil"]), ("D2", LB_BLOK2, ANA["bilgi_kollari"]["BLOK2"])):
        bas, son = _ek3_donem(O, yillar)
        L = {y: LST[(LST["kol"] == "N20") & (LST["yil"] == y)].sort_values("sira")["sembol"].tolist() for y in yillar}
        H = {y: HV[(HV["yil"] == y) & HV["H2"]]["sembol"].tolist() for y in yillar}
        M0 = Makine3(O, D, "TABAN")
        e = {}
        for nad, lst, ref in (("liste", L, ak["liste"]), ("havuz", H, ak["havuz"])):
            d, _ = M0.tablo(uyelik_yillik(lst, O), bas, son)
            pr = para(O, pa_veri(O, d), yillar, tohum, bas, son)
            oz = ozet(pr["suren"])
            e[nad] = {"ortanca": oz["ortanca"], "p5": oz["p5"], "p95": oz["p95"],
                      "fark_max": max(abs(oz[k] - ref["suren"][k]) for k in ("ortanca", "p5", "p95")),
                      "islem_n_fark": int(len(d)) - int(ref["islem"]["n"])}
        e["gecti"] = bool(all(e[k]["fark_max"] < 1e-6 and e[k]["islem_n_fark"] == 0 for k in ("liste", "havuz")))
        es[dad] = e
        for mod in LB_EK3_KOLLAR:
            Mk = Makine3(O, D, mod)
            for lst in (L, H):
                olay[mod] += _ek3_olaylar(O, Mk, uyelik_yillik(lst, O), bas, son, mod)
    R["taban_esligi"] = es
    lb_log.info("taban eşliği: %s", es)
    if not all(v["gecti"] for v in es.values()):
        raise LBHata(f"taban eşliği tutmadı: {es}")
    olay = {k: sorted(set(v)) for k, v in olay.items()}
    a = O.yil_sinir(2015)[0]; b = O.son
    R["kesme"] = ek3_kesme(O, D, olay["Y1"], olay["Y2"], a, b)
    lb_log.info("kesme: %s", R["kesme"])
    if not R["kesme"]["gecti"]:
        raise LBHata(f"EK3 kesme denetimi geçmedi: {R['kesme']}")
    # CORT sağlaması (yalnız tarih; liste kolu 2021 - 2026)
    R["cort"] = ek3_cort(O, D, getiri=False)
    lb_log.info("CORT: %s", R["cort"])
    R["gecti"] = True
    return R, O, D


def ek3_cort(O: Ortam, D: Dict[str, np.ndarray], getiri: bool) -> Dict[str, Any]:
    """CORT 2026: liste kolundaki işlemleri (taban, Y1, Y2). getiri=False: yalnız tarihler (sağlama)."""
    j = O.jmap.get("CORT")
    if j is None:
        return {"yok": True}
    LST = pd.read_parquet(LB_LISTELER)
    L = {y: LST[(LST["kol"] == "N20") & (LST["yil"] == y)].sort_values("sira")["sembol"].tolist() for y in LB_YILLAR}
    uy = uyelik_yillik(L, O).get("CORT", [])
    bas, son = _ek3_donem(O, LB_YILLAR)
    d0 = O.yil_sinir(2026)[0]
    out: Dict[str, Any] = {"liste_yillari": [y for y in LB_YILLAR if "CORT" in L[y]]}
    for mod in ("TABAN", "Y1", "Y2"):
        z = Makine3(O, D, mod).hisse(j, tuple(sorted(uy)), bas, son)
        isl = []
        for (t, g, x, u, r, ac, kay, u1) in z:
            if g < d0:
                continue
            e = {"sinyal": str(O.tar[t]), "alis_gunu": str(O.tar[g]), "kaynak": kay,
                 "cikis_sinyali": None if ac else str(O.tar[u]), "silah": None if u1 < 0 or mod != "Y2" else str(O.tar[u1]),
                 "satis_gunu": None if ac else str(O.tar[x]), "acik": bool(ac),
                 "x3": bool((O.cs[x, j] - O.cs[t, j]) > 0) if not ac else False}
            if getiri:
                e["alis"] = float(O.AO[g, j]); e["satis"] = float(O.ACf[O.son, j] if ac else O.AO[x, j])
                e["yuzde"] = (e["satis"] / e["alis"] - 1.0) * 100
            isl.append(e)
        out[mod] = isl
    y1 = [e for e in out["Y1"] if e["kaynak"] == "Y1"]
    out["Y1_ilk_ek_sinyal"] = y1[0]["sinyal"] if y1 else None
    y2 = [e for e in out["Y2"] if e["alis_gunu"] == "2026-01-07"]
    out["Y2_7Ocak_cikis_sinyali"] = y2[0]["cikis_sinyali"] if y2 else None
    out["Y1_beklenen_tutuyor"] = out["Y1_ilk_ek_sinyal"] == "2026-07-14"
    out["Y2_beklenen_tutuyor"] = out["Y2_7Ocak_cikis_sinyali"] == "2026-07-13"
    if getiri:
        gv = np.nonzero(O.gec[d0:, j])[0]
        out["bekle_yuzde"] = float(O.ACf[O.son, j] / O.AO[d0 + int(gv[0]), j] - 1.0) * 100 if len(gv) else None
        out["kapanis_31Agu"] = float(O.ACf[O.son, j])
    return out


def ek3_islem(O: Ortam, d: pd.DataFrame) -> Dict[str, Any]:
    """İşlem düzeyi: islem_olcu + '+%50 ve üstü' payı (kapanan işlemler)."""
    z = islem_olcu(O, d)
    if len(d):
        kp = d[~d["acik"]]
        r = kp["r"].to_numpy() * 100
        z["u50"] = float((r >= 50).mean() * 100) if len(r) else np.nan
    return z


def ek3_rastgele_giris(O: Ortam, D: Dict[str, np.ndarray], d: pd.DataFrame, havuz: Dict[int, List[str]]) -> Dict[str, Any]:
    """Y2 'rastgele giriş, aynı çıkış' (bilgi): her Y2 işleminin giriş gününde aynı yılın uygun havuzundan (o gün geçerli
    barı olan) rastgele hisse; Y2 çıkışı; LB_EK3_RG_CEKIM çekim; açık kalan ve x3 / çıkışı geçersiz olan sayılmaz."""
    rng = np.random.default_rng(LB_EK3_RG_TOHUM)
    hj = {y: np.array([O.jmap[s] for s in v if s in O.jmap], np.int64) for y, v in havuz.items()}
    r_all = []; n_acik = 0; n_at = 0
    gg = d["g"].to_numpy(); tt = d["t"].to_numpy()
    for _ in range(LB_EK3_RG_CEKIM):
        for g, t in zip(gg, tt):
            y = int(O.yil[g])
            c = hj.get(y)
            if c is None or not len(c):
                continue
            c = c[O.gec[g, c]]
            if not len(c):
                continue
            j = int(rng.choice(c))
            u1 = int(O.nx[g, j])
            if u1 >= O.son:
                n_acik += 1; continue
            k = int(D["nxo"][u1, j])
            if k >= O.son:
                n_acik += 1; continue
            x = k + 1
            if (not O.gec[x, j]) or (O.cs[x, j] - O.cs[t, j]) > 0:
                n_at += 1; continue
            r_all.append(O.AO[x, j] / O.AO[g, j] - 1.0)
    r = np.array(r_all) * 100
    kp = d[~d["acik"]]["r"].to_numpy() * 100
    f = lambda a: {"n": int(len(a)), "karli": float((a > 0).mean() * 100), "ort": float(a.mean()),
                   "ortanca": float(np.median(a)), "kotu5": float(np.percentile(a, 5))} if len(a) else {"n": 0}
    return {"Y2_islem": f(kp), "rastgele_giris": f(r), "cekim": LB_EK3_RG_CEKIM, "rastgele_acik": n_acik,
            "rastgele_atilan_x3_cikis": n_at}


def cmd_ek3kuru() -> Dict[str, Any]:
    lb_dosya_log("ek3kuru")
    os.makedirs(LB_EK3_DIR, exist_ok=True)
    if not os.path.exists(LB_EK3_TANIM):
        raise LBHata("EK 3 tanım dosyası yok")
    R, _, _ = ek3_kuru()
    lb_json_yaz(R, LB_EK3_KURU)
    return R


def cmd_ek3() -> Dict[str, Any]:
    lb_dosya_log("ek3")
    os.makedirs(LB_EK3_DIR, exist_ok=True)
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(LB_IS_TANIMI)
    if not kap.get("gecti"):
        raise LBHata("kontrol kapısı geçmedi")
    if not os.path.exists(LB_EK3_TANIM):
        raise LBHata("EK 3 tanım dosyası yok")
    if not (os.path.exists(LB_EK3_KURU) and lb_json_oku(LB_EK3_KURU).get("gecti")):
        raise LBHata("önce `ek3kuru` (mekanik denetimler) geçmeli")
    t00 = time.time()
    R, O, D = ek3_kuru()                       # mekanik denetimler yeniden (geçmezse durur)
    R["kontrol_kapisi"] = kap["gecti"]
    LST = pd.read_parquet(LB_LISTELER); HV = pd.read_parquet(LB_HAVUZ)
    tohum = [PA.PA_TOHUM_TABAN + k for k in range(LB_NT)]
    para_dizi: Dict[str, Any] = {"tohum": tohum}
    R["donemler"] = {}
    for dad, yillar in (("D1", LB_YILLAR), ("D2", LB_BLOK2)):
        bas, son = _ek3_donem(O, yillar)
        L = {y: LST[(LST["kol"] == "N20") & (LST["yil"] == y)].sort_values("sira")["sembol"].tolist() for y in yillar}
        H = {y: HV[(HV["yil"] == y) & HV["H2"]]["sembol"].tolist() for y in yillar}
        I = {y: HV[(HV["yil"] == y) & ~HV["H2"]]["sembol"].tolist() for y in yillar}
        bek = {"liste": bekle(O, L, yillar, gun=True), "havuz": bekle(O, H, yillar, gun=True),
               "isaretli": bekle(O, I, yillar, gun=True)}
        Rd: Dict[str, Any] = {"bekle": bek, "hisse_yil": {"havuz": {y: len(H[y]) for y in yillar},
                                                            "isaretli": {y: len(I[y]) for y in yillar}}}
        S: Dict[str, Dict[str, np.ndarray]] = {}
        for mod in ("TABAN",) + LB_EK3_KOLLAR:
            Mk = Makine3(O, D, mod)
            Rm: Dict[str, Any] = {}
            S[mod] = {}
            for nad, lst in (("liste", L), ("havuz", H), ("isaretli", I)):
                d, say = Mk.tablo(uyelik_yillik(lst, O), bas, son)
                pr = para(O, pa_veri(O, d), yillar, tohum, bas, son)
                en_kotu = min(yillar, key=lambda y: float(np.median(pr["yil"][y])))
                z = {"atilan": say, "islem": ek3_islem(O, d), "suren": ozet(pr["suren"]), "dd": float(np.median(pr["dd"])),
                     "doluluk": float(np.mean(pr["doluluk"])), "yil": {y: ozet(pr["yil"][y]) for y in yillar},
                     "en_kotu_yil": [en_kotu, float(np.median(pr["yil"][en_kotu]))]}
                if mod == "Y1":
                    z["y1_islem"] = ek3_islem(O, d[d["kay"] == "Y1"]) if len(d) else {"n": 0}
                    z["y1_pay"] = float((d["kay"] == "Y1").mean() * 100) if len(d) else 0.0
                if mod == "Y2":
                    z["silahsiz_acik"] = int((d["acik"] & (d["u1"] < 0)).sum()) if len(d) else 0
                    z["silahli_acik"] = int((d["acik"] & (d["u1"] >= 0)).sum()) if len(d) else 0
                    if nad == "havuz":
                        z["rastgele_giris_ayni_cikis"] = ek3_rastgele_giris(O, D, d, H)
                Rm[nad] = z
                S[mod][nad] = pr["suren"]
                para_dizi[f"{mod}_{dad}_{nad}"] = {"suren": pr["suren"], "yil": pr["yil"]}
                dd_ = d.copy()
                if len(dd_):
                    jj = dd_["j"].to_numpy()
                    dd_["giris"] = O.AO[dd_["g"].to_numpy(), jj]
                    dd_["cikis"] = np.where(dd_["acik"], O.ACf[O.son, jj], O.AO[dd_["x"].to_numpy(), jj])
                    dd_["getiri"] = dd_["cikis"] / dd_["giris"] - 1.0
                    dd_[["sembol", "j", "t", "g", "u1", "u", "x", "kay", "giris", "cikis", "getiri", "acik"]].to_parquet(
                        os.path.join(LB_EK3_DIR, f"islemler_{mod}_{dad}_{nad}.parquet"), index=False)
                lb_log.info("%s %s %s bitti (%.0f sn)", dad, mod, nad, time.time() - t00)
            Rd[mod] = Rm
        # karar bileşenleri (dönem)
        for mod in LB_EK3_KOLLAR:
            a = float((S[mod]["liste"] > S["TABAN"]["liste"]).mean())
            c = float((S[mod]["havuz"] > S["TABAN"]["havuz"]).mean())
            ho = Rd[mod]["havuz"]["suren"]["ortanca"]
            lo = Rd[mod]["liste"]["suren"]["ortanca"]
            yil_ust = sum(int(Rd[mod]["liste"]["yil"][y]["ortanca"] >= bek["liste"]["yil"][y]) for y in yillar)
            Rd[mod]["bilesen"] = {"a_pay": a, "a": bool(a >= 0.90), "c_pay": c, "c": bool(c >= 0.90),
                                  "h": bool(ho > bek["havuz"]["suren"]), "h_kol": ho, "h_bekle": bek["havuz"]["suren"],
                                  "b": bool(lo > bek["liste"]["suren"] and yil_ust >= 4), "b_kol": lo,
                                  "b_bekle": bek["liste"]["suren"], "b_yil_ust": yil_ust}
        R["donemler"][dad] = Rd
    # ETİKET (ön kayıt; sırayla)
    R["karar"] = {}
    for mod in LB_EK3_KOLLAR:
        B = {dad: R["donemler"][dad][mod]["bilesen"] for dad in ("D1", "D2")}
        ac2 = [B[d]["a"] and B[d]["c"] for d in ("D1", "D2")]
        if all(ac2):
            et = "İYİLEŞTİRİYOR (ADAY)" + (" + BEKLEMEYİ GEÇİYOR" if all(B[d]["h"] for d in ("D1", "D2"))
                                            else " + BEKLEMEYİ GEÇMİYOR (KULLANILABİLİR DEĞİL)")
        elif sum(ac2) == 1:
            et = "DÖNEMSEL (KIRILGAN; BİLGİ)"
        elif any(B[d]["a"] and not B[d]["c"] for d in ("D1", "D2")):
            et = "YALNIZ BU LİSTEDE (KIRILGAN; BİLGİ)"
        else:
            et = "İYİLEŞTİRMİYOR"
        dd = {dad: {"kol": R["donemler"][dad][mod]["liste"]["dd"], "taban": R["donemler"][dad]["TABAN"]["liste"]["dd"],
                    "kol_havuz": R["donemler"][dad][mod]["havuz"]["dd"], "taban_havuz": R["donemler"][dad]["TABAN"]["havuz"]["dd"]}
              for dad in ("D1", "D2")}
        not_ = any((v["kol"] - v["taban"]) > 0.05 for v in dd.values())
        R["karar"][mod] = {"bilesen": B, "etiket": et + (" — DÜŞÜŞÜ ARTIRIYOR" if not_ else ""), "dusus": dd,
                           "dusus_artiyor": bool(not_)}
        lb_log.info("KARAR %s: %s", mod, R["karar"][mod]["etiket"])
    R["cort"] = ek3_cort(O, D, getiri=True)
    lb_json_yaz(para_dizi, os.path.join(LB_EK3_DIR, "para_dizi_ek3.json"))
    R["sure_sn"] = round(time.time() - t00, 1)
    lb_json_yaz(R, LB_EK3_SONUC)
    return R


# ------------------------------------------------------------------ RAPOR (sayı tabloları; yorum ana metinde)
def _f(x, n=0):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:,.{n}f}".replace(",", " ")


def rapor_yaz(R: Dict[str, Any]) -> None:
    """Sayı tabloları RAPOR_TABLOLAR bölümüne yazılır (rapor metni bu tabloların altına ana metinle tamamlanır)."""
    b = R["birincil"]; Y = LB_YILLAR
    s = []
    s.append("<!-- OTOMATIK TABLOLAR (liste_boll.py kos) -->")
    s.append("### Karar tablosu (birincil: puanlı liste N = 20, yıllık, 2021 - 2026-08-31 süren hesap)")
    k = R["karar"]
    s.append(f"- A (seçim): kural ortancası {_f(k['liste_kural_suren'])} $ > rastgele listelerin %90'ı {_f(k['rastgele_p90'])} $ ? **{'EVET' if k['A'] else 'HAYIR'}**")
    s.append(f"- B (al-sat): kural {_f(k['liste_kural_suren'])} $ > listeyi beklemek {_f(k['liste_bekle_suren'])} $ ve 6 yılın en az 4'ünde kural >= beklemek (tutan yıl {k['kural_ge_bekle_yil']}) ? **{'EVET' if k['B'] else 'HAYIR'}**")
    s.append(f"- ETİKET: **{k['etiket']}**")
    s.append("")
    s.append("| hesap | puanlı liste + kural (ortanca [5; 95]) | listeyi beklemek | rastgele liste + kural ortanca [5; 95] (puanlının yüzdeliği) | rastgele listeyi beklemek ortanca [5; 95] (puanlının yüzdeliği) | uygun havuz + kural | uygun havuzu beklemek | işaretli + kural | işaretliyi beklemek |")
    s.append("|---|---|---|---|---|---|---|---|---|")
    rk, rb = b["rastgele_kural"], b["rastgele_bekle"]
    s.append(f"| SÜREN 2021 - 2026-08 | {_f(b['liste']['suren']['ortanca'])} [{_f(b['liste']['suren']['p5'])}; {_f(b['liste']['suren']['p95'])}] | {_f(b['liste']['bekle']['suren'])} | {_f(rk['ortanca'])} [{_f(rk['p5'])}; {_f(rk['p95'])}] (%{_f(rk['yuzdelik'])}) | {_f(rb['ortanca'])} [{_f(rb['p5'])}; {_f(rb['p95'])}] (%{_f(rb['yuzdelik'])}) | {_f(b['havuz']['suren']['ortanca'])} | {_f(b['havuz']['bekle']['suren'])} | {_f(b['isaretli']['suren']['ortanca'])} | {_f(b['isaretli']['bekle']['suren'])} |")
    for y in Y:
        s.append(f"| {y}{' (31 Ağu)' if y == 2026 else ''} baştan | {_f(b['liste']['yil'][y]['ortanca'])} [{_f(b['liste']['yil'][y]['p5'])}; {_f(b['liste']['yil'][y]['p95'])}] | {_f(b['liste']['bekle']['yil'][y])} | {_f(rk['yil'][y]['ortanca'])} [{_f(rk['yil'][y]['p5'])}; {_f(rk['yil'][y]['p95'])}] | {_f(rb['yil'][y]['ortanca'])} | {_f(b['havuz']['yil'][y]['ortanca'])} | {_f(b['havuz']['bekle']['yil'][y])} | {_f(b['isaretli']['yil'][y]['ortanca'])} | {_f(b['isaretli']['bekle']['yil'][y])} |")
    s.append("")
    s.append(f"- En derin düşüş (süren): kural ortancası %{_f(b['liste']['dd'] * 100)}; listeyi beklemek %{_f(b['liste']['bekle']['dd'] * 100)}; uygun havuz + kural %{_f(b['havuz']['dd'] * 100)}; uygun havuzu beklemek %{_f(b['havuz']['bekle']['dd'] * 100)}.")
    s.append(f"- Parada kalma (puanlı liste, süren): yuvaların ortalama doluluğu %{_f(b['liste']['doluluk'] * 100)}; kapanan işlem ortancası {_f(b['liste']['kapali'])}.")
    s.append(f"- Havuz boyu (hisse / yıl): uygun {b['havuz']['hisse_yil']}; işaretli {b['isaretli']['hisse_yil']}.")
    s.append("")
    s.append("### İşlem düzeyi (makinenin bütün işlemleri; girişler 2021-01 .. 2026-08; veride batan şirket yok)")
    s.append("| grup | işlem | kapanan | açık | hisse | kârlı % | ort % | ortanca % | en kötü %5 | <= -%20 % | >= +%20 % | ortanca gün | girişte 200 gün ort. altında % | girişte 60 günde -%20'den çok düşmüş % | x3 atılan | çıkışı geçersiz |")
    s.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ad, z in (("puanlı liste", b["liste"]), ("uygun havuz", b["havuz"]), ("işaretli havuz", b["isaretli"])):
        i = z["islem"]; a = z["atilan"]
        s.append(f"| {ad} | {i['n']} | {i['kapali']} | {i['acik']} | {i['hisse']} | {_f(i['karli'], 1)} | {_f(i['ort'], 2)} | {_f(i['ortanca'], 2)} | {_f(i['kotu5'], 1)} | {_f(i['a20'], 1)} | {_f(i['u20'], 1)} | {_f(i['sure_ortanca'])} | {_f(i['sma200_alti'], 1)} | {_f(i['dusus60_20'], 1)} | {a['x3']} | {a['cikis_gecersiz']} |")
    s.append("")
    s.append("### Bilgi kolları (karar değil; her biri tek şeyi değiştirir)")
    s.append("| kol | kural süren ortanca [5; 95] | beklemek süren | rastgele (aynı boy) kural ortanca / puanlının yüzdeliği | en derin düşüş | yıl yıl kural / beklemek |")
    s.append("|---|---|---|---|---|---|")
    for kol, z in R["bilgi_kollari"].items():
        L = z["liste"] if "liste" in z else z
        yy = sorted(L["yil"].keys())
        ry = (f"{_f(z['rastgele_kural']['ortanca'])} / %{_f(z['rastgele_kural']['yuzdelik'])}") if "rastgele_kural" in z else "-"
        yt = " · ".join(f"{y}: {_f(L['yil'][y]['ortanca'])} / {_f(L['bekle']['yil'][y])}" for y in yy)
        s.append(f"| {kol} | {_f(L['suren']['ortanca'])} [{_f(L['suren']['p5'])}; {_f(L['suren']['p95'])}] | {_f(L['bekle']['suren'])} | {ry} | %{_f(L['dd'] * 100)} | {yt} |")
    with open(os.path.join(LB_DIR, "rapor_tablolar.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_lb(_once=_CK_ONCE_LB, _dosya="liste_boll.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_LB", {})
    atla = ("_CK_ONCE_LB", "_CK_KAYIT_LB", "_cakisma_kontrol_lb", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gc", "np", "pd", "json", "time", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "_v", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_lb()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Seçilmiş liste + yalnız Bollinger al-sat")
    ap.add_argument("komut", choices=["test", "hazirla", "liste", "kos", "ek", "ek2", "ek3kuru", "ek3"])
    a = ap.parse_args(argv)
    os.makedirs(LB_DIR, exist_ok=True)
    try:
        f = {"test": cmd_test, "hazirla": cmd_hazirla, "liste": cmd_liste, "kos": cmd_kos, "ek": cmd_ek, "ek2": cmd_ek2, "ek3kuru": cmd_ek3kuru,
             "ek3": cmd_ek3}[a.komut]
        R = f()
    except Exception:
        lb_log.exception("komut başarısız: %s", a.komut)
        return 1
    if a.komut == "kos":
        print(json.dumps(PA.pa_json(R["karar"]), ensure_ascii=False))
    elif a.komut in ("ek", "ek2"):
        print(json.dumps(PA.pa_json({"kesme": R["kesme"], "suzgecsiz_eslik": R["suzgecsiz_eslik"],
                                     "karar": {k: v["karar"] for k, v in R["kollar"].items()}}), ensure_ascii=False))
    elif a.komut == "ek3kuru":
        print(json.dumps(PA.pa_json({k: R[k] for k in ("sentetik", "orta_bant_ortasi_goreli_fark_max", "taban_mod_esit",
                                                       "taban_esligi", "kesme", "cort", "gecti")}), ensure_ascii=False))
    elif a.komut == "ek3":
        print(json.dumps(PA.pa_json({"kesme": R["kesme"], "karar": {k: v["etiket"] for k, v in R["karar"].items()}}),
                         ensure_ascii=False))
    else:
        print(json.dumps(PA.pa_json({k: v for k, v in R.items() if k not in ("bilgi",)}), ensure_ascii=False)[:8000])
    return 0


if __name__ == "__main__":
    sys.exit(_ana())
