"""BK aile F11 — GÖRSEL HİPOTEZLER (etiketli grafik levhalarını okuyan bir okuyucunun söylediği farkların mekanik tanımı; 3 Aralık 2026).
İş tanımı: arastirma_cikti/buyuk_kazanan/BK_AILE_IS_TANIMI.md (aynen) + ana modelin F11 tanımı. Ön kayıt: BK_F11_ON_KAYIT.md.

Hipotez kaynağı: 24 etiketli grafik (12 büyük kazanan / 12 öteki; okuyucu sayımları). Bu 24 olay keşif kümesinin içindedir (11.557'nin %0,2'si).
Özellikler ana modelce tanımlandı, DEĞİŞTİRİLMEZ; hepsi ikili; pencereler hissenin GEÇERLİ barlarında (O, H, L, C, V beşi sonlu), t dahil ve
öncesi; fiyat düzeyi kullanılmaz, yalnız oranlar. Hisse başına geçerli barlar sıkıştırılır (kesik veride dizi tam dizinin önekidir: gelecek
testi aynı değeri görür). t_i satırından sonraki hiçbir satır okunmaz.

Komutlar (sıra değişmez):
  python aile/F11_gorsel.py onliste      ön liste (bir kez; değiştirilemez)
  python aile/F11_gorsel.py ozellik      ozellik(tam) + gelecek testi (3 kesik) + /root/.kasa/ham/bk/ozellik/F11.pkl
  python aile/F11_gorsel.py denetim      dolu / bayrak payları (K1 / K2, oynak taban), 3 rastgele olayda bağımsız yeniden hesap, G1 bayraklı 3 olay
  ---- (ana model f11_kos vermeden aşağıdakiler koşulmaz; getiri ilişkisi yalnız burada) ----
  python aile/F11_gorsel.py degerlendir  GEÇİŞ 1 (bk_degerlendir, bir kez) + GEÇİŞ 2 (oynak taban, degerlendirme_kosullu.jsonl) + S1-S5
  BK_DOGRULAMA=1 python aile/F11_gorsel.py bilgi   mühürlü dönem BİLGİ tablosu (mühür açıldıktan SONRA eklenen hipotez; karar değil)
  python aile/F11_gorsel.py rapor        aile/F11_sonuc.json + aile/F11_rapor.md
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; git commit. Ağ isteği yok. Colab'da kod değişirse
çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_F11 = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
from typing import Any, Dict, List, Optional  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_BKD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BKD not in sys.path:
    sys.path.insert(0, _BKD)
import bk_ortak as BK  # noqa: E402

AILE = "F11"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_F11: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

# ================================================================ AYAR (ana model tanımı; DEĞİŞMEZ)
F11_AYAR: Dict[str, Any] = {
    "G1": {"pencere": 40, "bosluk": 0.10, "hacim_kat": 5.0, "hacim_ort": 50},
    "G1b": {"pencere": 40, "bosluk": 0.05, "hacim_kat": 3.0, "hacim_ort": 50},
    "G3": {"pencere_max": 40, "pencere_min": 60, "alt": 1.10, "ust": 1.50, "kosu": 1.40},
    "G4": {"getiri_bar": 20, "getiri": 0.30, "pencere_max": 120, "yakinlik": 0.95},
    "G5": {"pencere_min": 10, "pencere_max": 40, "oran": 0.60, "sma_kisa": 50, "sma_uzun": 200},
    "G6": {"pencere": 40, "dusus": -0.15, "hacim_kat": 3.0, "hacim_ort": 50},
    "taban_oynak": 0.030,                 # GEÇİŞ 2 (BK_ON_KAYIT §14 DEĞİŞİKLİK 1; bk_birlestir BB_AYAR ile aynı)
    "bilgi": {"B": 5000, "tohum": 20261203, "kume": "giriş ayı", "dogrulama_bas": "2025-04-01"},
    "s5_kume": 3, "s5_sektor": "Biotechnology",
}
_GB = "geçerli bar = O, H, L, C, V beşi sonlu; 'son N bar' = hissenin son N geçerli barı (t dahil); g-1 = g'den önceki geçerli bar"
_KAY = "etiketli_opus.md (24 etiketli grafik; A = büyük kazanan 12, B = öteki 12; okuyucu gözle saydı; 24 olay keşif kümesinin içinde)"

ONLISTE: List[Dict[str, Any]] = [
    {"ad": "bosluk_tutunma",
     "formul": "G1: son 40 geçerli barda en az bir gün g: O_g / H_(g-1) - 1 > 0,10 VE V_g > 5 x ortalama(V, g'den önceki 50 geçerli bar) "
               "VE C_t > C_(g-1) (birden çok gün varsa en sonuncusu için); 1 / 0; t >= 89. geçerli bar (yoksa NaN). " + _GB,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 1 (en güçlü): hacimli yukarı boşluk sonrası tutunma; sayım A 4 (+1 emin değil), B 0-1. Kaynak: " + _KAY},
    {"ad": "kosu_sonrasi_bayrak",
     "formul": "G3: M = son 40 barın en yüksek kapanışı; 1,10 <= M / C_t <= 1,50 VE M >= 1,40 x (son 60 barın en düşük kapanışı); 1 / 0; "
               "t >= 59. geçerli bar (yoksa NaN). " + _GB,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 3: yükseliş sonrası geri çekilme / bayrak; sayım A 5, B 3. Kaynak: " + _KAY},
    {"ad": "dikey_kosu",
     "formul": "G4: C_t / C_(t-20) - 1 > 0,30 VE C_t >= 0,95 x (son 120 barın en yüksek kapanışı); 1 / 0; t >= 119. geçerli bar (yoksa NaN). " + _GB,
     "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 4: bar 0'a dikey koşu; sayım A 2, B 4 (ters yön); yön belirsiz -> iki. Kaynak: " + _KAY},
    {"ad": "cokus",
     "formul": "G5: (son 10 barın en düşük kapanışı) / (son 40 barın en yüksek kapanışı) < 0,60 VE C_t < SMA50_t VE C_t < SMA200_t "
               "(SMA = son 50 / 200 geçerli kapanış ortalaması); 1 / 0; t >= 199. geçerli bar (yoksa NaN). " + _GB,
     "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 5: son 40 barda çöküş; sayım A 1, B 3; yön belirsiz -> iki. Kaynak: " + _KAY},
    {"ad": "hacimli_sert_dusus",
     "formul": "G6: son 40 geçerli barda en az bir gün g: C_g / C_(g-1) - 1 < -0,15 VE V_g > 3 x ortalama(V, g'den önceki 50 geçerli bar); "
               "1 / 0; t >= 89. geçerli bar (yoksa NaN). " + _GB,
     "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 6: hacimli büyük kırmızı mum / aşağı boşluk; sayım A 0, B 2-3; yön belirsiz -> iki. Kaynak: " + _KAY},
    {"ad": "bosluk_tutunma_genis",
     "formul": "G1b: G1 ile aynı tanım, boşluk eşiği 0,05 ve hacim katı 3 (O_g / H_(g-1) - 1 > 0,05 VE V_g > 3 x ortalama); G1'in tek ön kayıtlı "
               "gevşek hali (seyreklik için); 1 / 0; t >= 89. geçerli bar (yoksa NaN). " + _GB,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "okuyucu fark 1'in gevşek hali (G1 seyrek olabilir; eşik önceden sabit, aranmadı). Kaynak: " + _KAY},
]
KISA = {"bosluk_tutunma": "G1", "kosu_sonrasi_bayrak": "G3", "dikey_kosu": "G4", "cokus": "G5", "hacimli_sert_dusus": "G6",
        "bosluk_tutunma_genis": "G1b"}
ADLAR = [o["ad"] for o in ONLISTE]


# ================================================================ ÖZELLİK
def _rmax(x: np.ndarray, w: int) -> np.ndarray:
    return pd.Series(x).rolling(w, min_periods=w).max().to_numpy()


def _rmin(x: np.ndarray, w: int) -> np.ndarray:
    return pd.Series(x).rolling(w, min_periods=w).min().to_numpy()


def _rort(x: np.ndarray, w: int) -> np.ndarray:
    return pd.Series(x).rolling(w, min_periods=w).mean().to_numpy()


def _son_olay(ev: np.ndarray) -> np.ndarray:
    """Her k için k ve öncesindeki son ev=True geçerli bar sırası (yoksa -1)."""
    idx = np.where(ev, np.arange(len(ev)), -1)
    return np.maximum.accumulate(idx) if len(idx) else idx


def _bosluk(o: np.ndarray, h: np.ndarray, c: np.ndarray, v: np.ndarray, A: Dict[str, Any]) -> np.ndarray:
    n = len(c); W, M = A["pencere"], A["hacim_ort"]
    vort = np.full(n, np.nan); vort[1:] = _rort(v, M)[:-1]          # g'den önceki 50 geçerli bar (g hariç)
    hp = np.full(n, np.nan); hp[1:] = h[:-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        ev = (o / hp - 1.0 > A["bosluk"]) & (v > A["hacim_kat"] * vort)
    ev = np.where(np.isfinite(vort) & np.isfinite(hp), ev, False)
    son = _son_olay(ev); k = np.arange(n)
    aday = (son >= 0) & (son >= k - (W - 1))
    cp = np.full(n, np.nan); cp[aday] = c[son[aday] - 1]              # C_(g-1); son >= 50 -> son - 1 >= 0
    out = np.where(aday, (c > cp).astype(float), 0.0)
    out[k < W - 1 + M] = np.nan                                       # pencerenin her g'si için 50 önceki bar: t >= 89
    return out


def _sert_dusus(c: np.ndarray, v: np.ndarray, A: Dict[str, Any]) -> np.ndarray:
    n = len(c); W, M = A["pencere"], A["hacim_ort"]
    vort = np.full(n, np.nan); vort[1:] = _rort(v, M)[:-1]
    cp = np.full(n, np.nan); cp[1:] = c[:-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        ev = (c / cp - 1.0 < A["dusus"]) & (v > A["hacim_kat"] * vort)
    ev = np.where(np.isfinite(vort) & np.isfinite(cp), ev, False)
    son = _son_olay(ev); k = np.arange(n)
    out = ((son >= 0) & (son >= k - (W - 1))).astype(float)
    out[k < W - 1 + M] = np.nan
    return out


def _seri_ozellik(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, v: np.ndarray) -> Dict[str, np.ndarray]:
    """Sıkıştırılmış (yalnız geçerli bar) dizide her k için 6 özellik; k = t'nin geçerli bar sırası."""
    n = len(c); k = np.arange(n); out: Dict[str, np.ndarray] = {}
    out["bosluk_tutunma"] = _bosluk(o, h, c, v, F11_AYAR["G1"])
    out["bosluk_tutunma_genis"] = _bosluk(o, h, c, v, F11_AYAR["G1b"])
    out["hacimli_sert_dusus"] = _sert_dusus(c, v, F11_AYAR["G6"])
    A = F11_AYAR["G3"]
    M40 = _rmax(c, A["pencere_max"]); m60 = _rmin(c, A["pencere_min"])
    with np.errstate(invalid="ignore", divide="ignore"):
        r = M40 / c
        g3 = ((r >= A["alt"]) & (r <= A["ust"]) & (M40 >= A["kosu"] * m60)).astype(float)
    g3[k < A["pencere_min"] - 1] = np.nan; out["kosu_sonrasi_bayrak"] = g3
    A = F11_AYAR["G4"]
    c20 = np.full(n, np.nan); c20[A["getiri_bar"]:] = c[:-A["getiri_bar"]] if n > A["getiri_bar"] else np.array([])
    M120 = _rmax(c, A["pencere_max"])
    with np.errstate(invalid="ignore", divide="ignore"):
        g4 = ((c / c20 - 1.0 > A["getiri"]) & (c >= A["yakinlik"] * M120)).astype(float)
    g4[k < A["pencere_max"] - 1] = np.nan; out["dikey_kosu"] = g4
    A = F11_AYAR["G5"]
    m10 = _rmin(c, A["pencere_min"]); M40b = _rmax(c, A["pencere_max"])
    s50 = _rort(c, A["sma_kisa"]); s200 = _rort(c, A["sma_uzun"])
    with np.errstate(invalid="ignore", divide="ignore"):
        g5 = ((m10 / M40b < A["oran"]) & (c < s50) & (c < s200)).astype(float)
    g5[k < A["sma_uzun"] - 1] = np.nan; out["cokus"] = g5
    return out


def ozellik(veri: dict) -> pd.DataFrame:
    """Yalnız veri sözlüğü: veri['olaylar'] (j, t_i) ve O/H/L/C/V matrislerinin t_i satırı ve öncesi (sembol başına bütün geçerli barlar
    hesaplanır; olay t_i'deki değeri okur; k sırasındaki değer yalnız k ve öncesindeki geçerli barlardan gelir)."""
    Ol = veri["olaylar"]
    X = np.full((len(Ol), len(ADLAR)), np.nan)
    J = Ol.j.to_numpy(); TI = Ol.t_i.to_numpy()
    if len(Ol) and TI.max() >= len(veri["tarih"]):
        raise BK.BKHata("olay t_i matris boyunu aşıyor")
    sirala = np.argsort(J, kind="stable"); Js = J[sirala]
    bas = np.r_[0, np.flatnonzero(np.diff(Js)) + 1]; son = np.r_[bas[1:], len(Js)]
    for b0, b1 in zip(bas, son):
        jj = int(Js[b0]); satirlar = sirala[b0:b1]
        try:
            cols = {a: np.asarray(veri[a][:, jj], dtype=np.float64) for a in ("O", "H", "L", "C", "V")}
            gec = np.ones(len(cols["C"]), bool)
            for a in cols:
                gec &= np.isfinite(cols[a])
            if gec.sum() < 2:
                continue
            S = _seri_ozellik(*(cols[a][gec] for a in ("O", "H", "L", "C", "V")))
            sira = np.cumsum(gec) - 1                                   # matris satırı -> geçerli bar sırası
            ti = TI[satirlar]
            ok = gec[ti]                                               # t barı geçersizse NaN (K3)
            pos = sira[ti]
            for c_, ad in enumerate(ADLAR):
                X[satirlar[ok], c_] = S[ad][pos[ok]]
        except Exception as ex:  # noqa: BLE001
            log.error("sembol sütunu %s: %s: %s", jj, type(ex).__name__, ex)
            raise
    return pd.DataFrame(X, index=Ol.index, columns=ADLAR)


# ================================================================ AŞAMALAR (AŞAMA 1: getiri ilişkisi yok)
def _ozellik_yol() -> str:
    return os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl")


def _ara_yol(ad: str) -> str:
    d = os.path.join(BK.BK_AYAR["yol"]["kok"], "f11"); os.makedirs(d, exist_ok=True)
    return os.path.join(d, ad)


def asama_onliste() -> dict:
    yol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol):
        L = BK.bk_onliste_oku(AILE); log.info("ön liste zaten var (sha %s)", L["sha"][:12]); return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def asama_ozellik() -> dict:
    L = BK.bk_onliste_oku(AILE)
    if [o["ad"] for o in L["liste"]] != ADLAR:
        raise BK.BKHata("ön liste adları koddakiyle aynı değil")
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(_ozellik_yol())
    log.info("gelecek testi: geçti %s; red %s", G["gecti"], G["red"])
    return {"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"], "deger_sha": G["deger_sha"]}


def _elle(V: dict, oid: str) -> Dict[str, float]:
    """Bağımsız yeniden hesap (döngüyle, pandas'sız): olayın geçerli bar listesi üzerinde tanımlar."""
    o = V["olaylar"].loc[oid]; j, t = int(o.j), int(o.t_i)
    B = [(float(V["O"][i, j]), float(V["H"][i, j]), float(V["L"][i, j]), float(V["C"][i, j]), float(V["V"][i, j])) for i in range(t + 1)]
    B = [b for b in B if all(math.isfinite(x) for x in b)]
    O_ = [b[0] for b in B]; H_ = [b[1] for b in B]; C_ = [b[3] for b in B]; Vv = [b[4] for b in B]; k = len(B) - 1
    r: Dict[str, float] = {}

    def bos(e, hk):
        if k < 89:
            return float("nan")
        son = None
        for g in range(k - 39, k + 1):
            ort = sum(Vv[g - 50:g]) / 50.0
            if O_[g] / H_[g - 1] - 1 > e and Vv[g] > hk * ort:
                son = g
        return 0.0 if son is None else float(C_[k] > C_[son - 1])
    r["bosluk_tutunma"] = bos(0.10, 5.0); r["bosluk_tutunma_genis"] = bos(0.05, 3.0)
    if k < 89:
        r["hacimli_sert_dusus"] = float("nan")
    else:
        r["hacimli_sert_dusus"] = float(any(C_[g] / C_[g - 1] - 1 < -0.15 and Vv[g] > 3.0 * sum(Vv[g - 50:g]) / 50.0 for g in range(k - 39, k + 1)))
    if k < 59:
        r["kosu_sonrasi_bayrak"] = float("nan")
    else:
        M = max(C_[k - 39:k + 1]); mn = min(C_[k - 59:k + 1])
        r["kosu_sonrasi_bayrak"] = float(1.10 <= M / C_[k] <= 1.50 and M >= 1.40 * mn)
    r["dikey_kosu"] = float("nan") if k < 119 else float(C_[k] / C_[k - 20] - 1 > 0.30 and C_[k] >= 0.95 * max(C_[k - 119:k + 1]))
    if k < 199:
        r["cokus"] = float("nan")
    else:
        r["cokus"] = float(min(C_[k - 9:k + 1]) / max(C_[k - 39:k + 1]) < 0.60 and C_[k] < sum(C_[k - 49:k + 1]) / 50.0
                           and C_[k] < sum(C_[k - 199:k + 1]) / 200.0)
    r["_gecerli_bar"] = float(k + 1)
    return r


def _g1_ayrinti(V: dict, oid: str, e: float = 0.10, hk: float = 5.0) -> Dict[str, Any]:
    o = V["olaylar"].loc[oid]; j, t = int(o.j), int(o.t_i)
    idx = [i for i in range(t + 1) if all(math.isfinite(float(V[a][i, j])) for a in ("O", "H", "L", "C", "V"))]
    C_ = [float(V["C"][i, j]) for i in idx]; O_ = [float(V["O"][i, j]) for i in idx]; H_ = [float(V["H"][i, j]) for i in idx]
    Vv = [float(V["V"][i, j]) for i in idx]; k = len(idx) - 1; son = None
    for g in range(k - 39, k + 1):
        if O_[g] / H_[g - 1] - 1 > e and Vv[g] > hk * sum(Vv[g - 50:g]) / 50.0:
            son = g
    if son is None:
        return {"olay": oid, "bosluk_gunu": None}
    return {"olay": oid, "t": str(pd.Timestamp(o.tarih).date()), "bosluk_gunu": str(pd.Timestamp(V["tarih"][idx[son]]).date()),
            "bar_once": k - son, "O_g/H_g-1 - 1": round(O_[son] / H_[son - 1] - 1, 4),
            "V_g / ort50": round(Vv[son] / (sum(Vv[son - 50:son]) / 50.0), 2), "C_t / C_g-1": round(C_[k] / C_[son - 1], 4)}


def asama_denetim(tohum: int = 1111) -> dict:
    """Sonuca bakmaz: dolu ve bayrak payları; 3 rastgele olayda bağımsız yeniden hesap; G1 bayraklı 3 olayın boşluk günü."""
    V = BK.bk_veri_yukle(); F = pd.read_pickle(_ozellik_yol()); Ol = V["olaylar"]
    Or = Ol[Ol.tur == "ruzgar"]; oyn = Or.sg60 >= F11_AYAR["taban_oynak"]
    tab = {}
    for ad in ADLAR:
        x = F[ad]; row = {}
        for h in ("K1", "K2"):
            xs = x.reindex(Or.index[Or.hucre == h])
            row[f"dolu_{h}"] = float(xs.notna().mean()); row[f"bayrak_{h}"] = float((xs == 1).sum() / max(xs.notna().sum(), 1))
            row[f"n_bayrak_{h}"] = int((xs == 1).sum())
        xo = x.reindex(Or.index[oyn.to_numpy()])
        row["bayrak_oynak"] = float((xo == 1).sum() / max(xo.notna().sum(), 1)); row["n_bayrak_oynak"] = int((xo == 1).sum())
        xk = x.reindex(Ol.index[Ol.tur == "kontrol"])
        row["bayrak_kontrol"] = float((xk == 1).sum() / max(xk.notna().sum(), 1)); row["dolu_kontrol"] = float(xk.notna().mean())
        row["degerler"] = sorted(map(float, pd.unique(x.dropna())))
        tab[ad] = row
    rng = np.random.default_rng(tohum)
    secilen = list(rng.choice(Or.index[F.reindex(Or.index).notna().all(axis=1)], 3, replace=False))
    elle = []
    for oid in secilen:
        e = _elle(V, oid); f = {ad: float(F.at[oid, ad]) for ad in ADLAR}
        es = all((math.isnan(e[a]) and math.isnan(f[a])) or e[a] == f[a] for a in ADLAR)
        elle.append({"olay": oid, "elle": e, "kod": f, "esit": bool(es)})
    g1b = list(F.index[(F.bosluk_tutunma == 1).to_numpy() & F.index.isin(Or.index)])
    g1_sec = list(rng.choice(g1b, min(3, len(g1b)), replace=False)) if g1b else []
    g1 = []
    for oid in g1_sec:
        d = _g1_ayrinti(V, oid); e = _elle(V, oid); d["elle_G1"] = e["bosluk_tutunma"]; g1.append(d)
    out = {"tablo": tab, "elle": elle, "g1_bayrakli": g1, "taban_oynak_n": int(oyn.sum()), "n_ruzgar": int(len(Or))}
    with open(_ara_yol("denetim.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    if not all(x["esit"] for x in elle):
        raise BK.BKHata(f"bağımsız yeniden hesap EŞİT DEĞİL: {elle}")
    return out


# ================================================================ AŞAMA 2 (yalnız ana model f11_kos verdikten sonra)
def _test_id(ad: str, y: str) -> str:
    return f"{AILE}.{ad}.{y}"


def _ayna(o: Dict[str, Any], y: str) -> bool:
    return o["tur"] == "ikili" and o["yon"] == "iki" and y == "dusuk"   # bk_birlestir _test_tablosu kuralı


def _kume_top(Or: pd.DataFrame) -> List[tuple]:
    kk = Or.assign(ay=BK._bk_ay(Or.tarih)).groupby(["endustri", "ay"]).BK.sum().sort_values(ascending=False)
    return [(str(e), str(a)) for (e, a) in kk.index[:F11_AYAR["s5_kume"]]]


def _bayrak(x: pd.Series, y: str) -> pd.Series:
    return (x == 1) if y == "yuksek" else (x == 0)


def asama_degerlendir() -> dict:
    if os.environ.get("BK_DOGRULAMA") == "1":
        raise BK.BKHata("BK_DOGRULAMA=1 ortamında keşif değerlendirmesi koşmaz")
    import bk_birlestir as BB
    if abs(BB.BB_AYAR["taban_oynak"] - F11_AYAR["taban_oynak"]) > 1e-12:
        raise BK.BKHata("oynak taban bk_birlestir ile aynı değil")
    gk = os.path.join(BK.BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl")
    if os.path.exists(gk) and any(json.loads(s).get("aile") == AILE for s in open(gk, encoding="utf-8") if s.strip()):
        raise BK.BKHata("F11 zaten değerlendirilmiş (günlükte var): tekrar koşu yok")
    L = BK.bk_onliste_oku(AILE); OL = {o["ad"]: o for o in L["liste"]}
    V = BK.bk_veri_yukle(); Ol = V["olaylar"]; F = pd.read_pickle(_ozellik_yol())
    Or = Ol[Ol.tur == "ruzgar"]; k1 = Or.hucre == "K1"
    taban = (Ol.sg60 >= F11_AYAR["taban_oynak"]).fillna(False).to_numpy(); Ot = Ol[taban]; Or2 = Ot[Ot.tur == "ruzgar"]
    kume_top = _kume_top(Or)
    satir: List[Dict[str, Any]] = []
    # GEÇİŞ 1
    for ad in ADLAR:
        R = BK.bk_degerlendir(AILE, ad, F[ad], veri=V)
        for t in R["testler"]:
            b = t["ruzgar"]["birlesik"]
            satir.append({"gecis": 1, "test_id": _test_id(ad, t["yon"]), "ad": ad, "kisa": KISA[ad], "yon": t["yon"], "ayna": _ayna(OL[ad], t["yon"]),
                          "ozet": BK._bk_ozet(t), "UC": b["UC"], "DIS": b["DIS"], "KAT95": b.get("KAT95"), "NET95": b.get("NET95"),
                          "K1_dolu": float(F[ad].reindex(Or.index[k1]).notna().mean())})
    # GEÇİŞ 2 (taban sg60 >= 0,030; bk_tablo saf fonksiyonu, aynı tohum; günlük degerlendirme_kosullu.jsonl'a eklenir)
    with open(BB.BB_GUNLUK_K, "a", encoding="utf-8") as f:
        for ad in ADLAR:
            o = OL[ad]; x = F[ad]
            for y in (["yuksek", "dusuk"] if o["yon"] == "iki" else [o["yon"]]):
                T = BK.bk_tablo(x, Ot, y, o["tur"], None)
                r = BK._bk_ozet(T)
                sat = {"zaman_utc": BK._bk_simdi(), "aile": AILE, "ad": ad, "yon": y, "sinif": None, "tur": o["tur"], "duzey": o["duzey"],
                       "taban": f"sg60 >= {BB.BB_AYAR['taban_oynak']}", "deger_sha": BK.bk_deger_sha(x), "ayar_sha": BK.bk_sha(BK.BK_AYAR),
                       "sonuc": r, "K1_tablo": {k: T["ruzgar"]["K1"][k] for k in ("UC", "DIS")}, "K2_tablo": {k: T["ruzgar"]["K2"][k] for k in ("UC", "DIS")},
                       "birlesik_tablo": {k: T["ruzgar"]["birlesik"][k] for k in ("UC", "DIS", "KAT95", "NET95", "se_lnKAT", "se_NET")}}
                f.write(json.dumps(sat, ensure_ascii=False, default=str) + "\n")
                b = T["ruzgar"]["birlesik"]
                satir.append({"gecis": 2, "test_id": _test_id(ad, y), "ad": ad, "kisa": KISA[ad], "yon": y, "ayna": _ayna(o, y), "ozet": r,
                              "UC": b["UC"], "DIS": b["DIS"], "KAT95": b.get("KAT95"), "NET95": b.get("NET95"),
                              "K1_dolu": float(x.reindex(Or2.index[Or2.hucre == "K1"]).notna().mean())})
    # S1 (BH; önceki testler + F11; aynalar hariç) ve S2-S5
    R0 = pd.read_pickle(os.path.join(BB.BB_KOK, "gecis.pkl"))
    for g, Gk, Otab in ((1, "G1", Or), (2, "G2", Or2)):
        onc = R0[Gk]; onc = onc[~onc.ayna & ~onc.aile.eq(AILE)]
        bu = [s for s in satir if s["gecis"] == g]
        say = [s for s in bu if not s["ayna"]]
        p = list(onc.p_KAT.astype(float)) + [s["ozet"]["p_KAT"] for s in say]
        q = BK.bk_bh(p)[len(onc):]
        for s, qq in zip(say, q):
            s["q_KAT"] = None if not np.isfinite(qq) else float(qq)
        for s in bu:
            oz = s["ozet"]; s["BH_m"] = int(np.isfinite(np.asarray([np.nan if v is None else v for v in p], float)).sum())
            s["S1"] = bool((not s["ayna"]) and oz["KAT"] is not None and oz["KAT"] > 1 and s.get("q_KAT") is not None
                           and s["q_KAT"] <= BK.BK_AYAR["kapi"]["S1_q"])
            s["S2"] = bool(oz["S"]["S2"]); s["S4"] = bool(oz["S"]["S4"])
            s["yalniz_K2"] = bool(s["K1_dolu"] < BB.BB_AYAR["yalniz_k2_esik"])
            if s["yalniz_K2"]:
                s["K2_yarilar"] = BB.bb_k2_yarilar(F[s["ad"]], Otab, s["yon"], "ikili", None); s["S3"] = bool(s["K2_yarilar"]["S3_K2"])
            else:
                s["S3"] = bool(oz["S"]["S3"])
            b = _bayrak(F[s["ad"]].reindex(Otab.index), s["yon"])
            s["S5_ayrinti"] = BB._s5(Otab, b, kume_top, F11_AYAR["s5_sektor"]); s["S5"] = bool(s["S5_ayrinti"]["S5"])
            s["S1_S5"] = bool(s["S1"] and s["S2"] and s["S3"] and s["S4"] and s["S5"] and not s["ayna"])
            s["etiket"] = "KEŞİF ADAYI (ileri test bekler)" if s["S1_S5"] else ("keşifte ayırmıyor (ayna; BH ve havuz dışı)" if s["ayna"]
                                                                               else "keşifte ayırmıyor")
    out = {"aile": AILE, "onliste_sha": L["sha"], "kume_top": kume_top, "taban_n": {"ruzgar": int(len(Or2)), "kontrol": int((Ot.tur == "kontrol").sum())},
           "satir": satir}
    with open(_ara_yol("degerlendir.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    log.info("değerlendirme: %d satır; KEŞİF ADAYI %d", len(satir), sum(s["S1_S5"] for s in satir))
    return out


def _boot_kat_net(bk: np.ndarray, by: np.ndarray, u: np.ndarray, ay: np.ndarray, B: int, tohum: int) -> Dict[str, Any]:
    ays, inv = np.unique(ay, return_inverse=True); M = len(ays)
    f = lambda w: np.bincount(inv, weights=w, minlength=M).astype(float)  # noqa: E731
    n1, b1, y1 = f(u * 1.0), f(u * bk), f(u * by); n0, b0, y0 = f(~u * 1.0), f(~u * bk), f(~u * by)
    rng = np.random.default_rng(tohum); I = rng.integers(0, M, size=(B, M)); W = np.zeros((B, M))
    np.add.at(W, (np.repeat(np.arange(B), M), I.ravel()), 1.0)
    kat, net = BK._bk_kat_net(W, None, n1, b1, y1, n0, b0, y0)
    lk = np.log(kat[np.isfinite(kat) & (kat > 0)]); nt = net[np.isfinite(net)]
    return {"KAT95": [float(np.exp(np.quantile(lk, 0.025))), float(np.exp(np.quantile(lk, 0.975)))] if len(lk) > 10 else [None, None],
            "NET95": [float(np.quantile(nt, 0.025)), float(np.quantile(nt, 0.975))] if len(nt) > 10 else [None, None],
            "boot_gecerli_KAT": int(len(lk)), "ay": int(M)}


def asama_bilgi() -> dict:
    """BİLGİ (karar değil): 'mühür açıldıktan SONRA eklenen hipotez'. Mühürlü dönem (giriş >= 2025-04-01) rüzgâr olayları, bayrak = 1 için.
    Keşif günlüğüne YAZILMAZ."""
    VM = BK.bk_muhur_ac()
    Ol = VM["olaylar"]
    F = ozellik(VM)
    A = F11_AYAR["bilgi"]
    Od = Ol[(Ol.tur == "ruzgar") & (Ol.giris >= pd.Timestamp(A["dogrulama_bas"])) & Ol.r60.notna()]
    out: Dict[str, Any] = {"etiket": "mühür açıldıktan SONRA eklenen hipotez (BİLGİ; karar değil)", "muhur_kapi": VM.get("muhur_kapi"),
                           "n_dogrulama_ruzgar": int(len(Od)), "satir": []}
    for taban, msk in (("tum", np.ones(len(Od), bool)), ("oynak", (Od.sg60 >= F11_AYAR["taban_oynak"]).fillna(False).to_numpy())):
        X = Od[msk]
        for ad in ADLAR:
            x = F[ad].reindex(X.index); d = x.notna().to_numpy(); Xd = X[d]; u = (x[d] == 1).to_numpy()
            bk = Xd.BK.to_numpy(float); by = Xd.BKy.to_numpy(float); ay = pd.DatetimeIndex(Xd.giris).to_period("M").astype(str).to_numpy()
            r = {"taban": taban, "ad": ad, "kisa": KISA[ad], "n_dolu": int(d.sum()), "n_bayrak": int(u.sum())}
            if u.sum() and (~u).sum():
                p1, p0 = bk[u].mean(), bk[~u].mean(); y1, y0 = by[u].mean(), by[~u].mean()
                r.update({"P_BK_ic": float(p1), "P_BK_dis": float(p0), "P_BKy_ic": float(y1), "P_BKy_dis": float(y0),
                          "KAT": float(p1 / p0) if p0 > 0 else None, "NET": float((p1 - y1) - (p0 - y0)),
                          **_boot_kat_net(bk, by, u, ay, A["B"], A["tohum"])})
            out["satir"].append(r)
    with open(_ara_yol("bilgi.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    return out


# ================================================================ RAPOR
def _f(x: Any, d: int = 2, yuzde: bool = False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{x * 100:.{d}f}".replace(".", ",") if yuzde else f"{x:.{d}f}".replace(".", ",")


def asama_rapor() -> dict:
    D = json.load(open(_ara_yol("degerlendir.json"), encoding="utf-8"))
    De = json.load(open(_ara_yol("denetim.json"), encoding="utf-8"))
    Bi = json.load(open(_ara_yol("bilgi.json"), encoding="utf-8")) if os.path.exists(_ara_yol("bilgi.json")) else None
    sonuc = {"aile": AILE, "onliste_sha": D["onliste_sha"], "kume_top": D["kume_top"], "taban_n": D["taban_n"], "denetim": De["tablo"],
             "ozellik": {}, "bilgi_muhur": Bi}
    for s in D["satir"]:
        sonuc["ozellik"].setdefault(s["ad"], []).append({k: s[k] for k in ("gecis", "yon", "ayna", "S1", "S2", "S3", "S4", "S5", "S1_S5", "etiket")}
                                                        | {"q_KAT": s.get("q_KAT"), "BH_m": s["BH_m"], **s["ozet"], "UC": s["UC"], "DIS": s["DIS"],
                                                           "S5_ayrinti": s["S5_ayrinti"]})
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    L = [f"# BK aile {AILE} — görsel hipotezler (keşif; 6 özellik, 9 test; iki geçiş)", "",
         "Kaynak: 24 etiketli grafik (okuyucu sayımları; bu 24 olay keşif kümesinin içinde, %0,2). Ön kayıt: BK_F11_ON_KAYIT.md. "
         "Keşif tablosu sonuç değildir.", "",
         "## Bayrak payları (rüzgâr olayları; dolu olaylar içinde)", "",
         "| özellik | dolu K1 / K2 % | bayrak K1 % (n) | bayrak K2 % (n) | bayrak oynak taban % (n) | bayrak kontrol % |", "|---|---|---|---|---|---|"]
    for ad in ADLAR:
        t = De["tablo"][ad]
        L.append(f"| {KISA[ad]} {ad} | {_f(t['dolu_K1'], 1, 1)} / {_f(t['dolu_K2'], 1, 1)} | {_f(t['bayrak_K1'], 2, 1)} ({t['n_bayrak_K1']}) | "
                 f"{_f(t['bayrak_K2'], 2, 1)} ({t['n_bayrak_K2']}) | {_f(t['bayrak_oynak'], 2, 1)} ({t['n_bayrak_oynak']}) | {_f(t['bayrak_kontrol'], 2, 1)} |")
    for g, bas in ((1, "GEÇİŞ 1 (koşulsuz)"), (2, f"GEÇİŞ 2 (oynak taban sg60 >= 0,030; rüzgâr {D['taban_n']['ruzgar']})")):
        bu = [s for s in D["satir"] if s["gecis"] == g]
        L += ["", f"## {bas}; BH m = {bu[0]['BH_m']} (aynalar hariç)", "",
              "| test | UÇ n | P(BK) UÇ / dışı % | KAT | p | q | P(BKy) UÇ / dışı % | NET puan | p_NET | K1 KAT / NET | K2 KAT / NET | kontrol KAT / NET | S1-S5 | etiket |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for s in bu:
            o = s["ozet"]; k = o["kontrol"] or {}
            sx = "".join("+" if s[c] else "-" for c in ("S1", "S2", "S3", "S4", "S5"))
            L.append(f"| {s['kisa']}.{s['yon']}{' (ayna)' if s['ayna'] else ''} | {s['UC']['n']} | {_f(s['UC']['P_BK'], 1, 1)} / {_f(s['DIS']['P_BK'], 1, 1)} | "
                     f"{_f(o['KAT'])} | {_f(o['p_KAT'], 3)} | {_f(s.get('q_KAT'), 3)} | {_f(s['UC']['P_BKy'], 1, 1)} / {_f(s['DIS']['P_BKy'], 1, 1)} | "
                     f"{_f(o['NET'], 2, 1)} | {_f(o['p_NET'], 3)} | {_f(o['K1']['KAT'])} / {_f(o['K1']['NET'], 2, 1)} | {_f(o['K2']['KAT'])} / "
                     f"{_f(o['K2']['NET'], 2, 1)} | {_f(k.get('KAT'))} / {_f(k.get('NET'), 2, 1)} | {sx} | {s['etiket']} |")
    L += ["", "Mutlak paylar: 'P(BK) UÇ' = bayraklı olayların 60. günde +%50 ve üstü payı; 'P(BKy) UÇ' = -%33 ve altı payı; 'dışı' = bayraksız "
          "(yön 'dusuk' satırında UÇ = bayraksız). S1-S5 sırası: S1 S2 S3 S4 S5 (+ geçti, - geçmedi)."]
    if Bi:
        L += ["", "## BİLGİ — mühürlü dönem (giriş >= 2025-04-01; mühür açıldıktan SONRA eklenen hipotez; karar değil)", "",
              f"Doğrulama rüzgâr olayı {Bi['n_dogrulama_ruzgar']}; ay kümeli bootstrap 5.000 (giriş ayı), tohum 20261203; bayrak = 1.", "",
              "| taban | özellik | n bayrak / dolu | P(BK) içi / dışı % | P(BKy) içi / dışı % | KAT [%95] | NET puan [%95] |", "|---|---|---|---|---|---|---|"]
        for r in Bi["satir"]:
            L.append(f"| {r['taban']} | {r['kisa']} | {r['n_bayrak']} / {r['n_dolu']} | {_f(r.get('P_BK_ic'), 1, 1)} / {_f(r.get('P_BK_dis'), 1, 1)} | "
                     f"{_f(r.get('P_BKy_ic'), 1, 1)} / {_f(r.get('P_BKy_dis'), 1, 1)} | {_f(r.get('KAT'))} [{_f((r.get('KAT95') or [None])[0])}; "
                     f"{_f((r.get('KAT95') or [None, None])[1])}] | {_f(r.get('NET'), 2, 1)} [{_f((r.get('NET95') or [None])[0], 2, 1)}; "
                     f"{_f((r.get('NET95') or [None, None])[1], 2, 1)}] |")
    L += ["", "## KONTROL LİSTESİ ve HATA", "", "Ayrıntı BK_F11_ON_KAYIT.md (K1-K14) ve teslim raporu (HATA)."]
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_rapor.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return {"satir_sayisi": len(L)}


def _cakisma_kontrol_f11(_once=_CK_ONCE_F11, _dosya="F11_gorsel.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    simdi = globals()
    ezilen = [k for k, i in _once.items() if k in simdi and id(simdi[k]) != i and not k.startswith("__")]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı — mevcut adlar ezildi: {ezilen}")


_cakisma_kontrol_f11()

if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        f = {"onliste": asama_onliste, "ozellik": asama_ozellik, "denetim": asama_denetim, "degerlendir": asama_degerlendir,
             "bilgi": asama_bilgi, "rapor": asama_rapor}[kom]
    except KeyError:
        print(__doc__); sys.exit(2)
    try:
        print(json.dumps(f(), ensure_ascii=False, indent=1, default=str)[:6000])
    except Exception:
        log.exception("%s başarısız", kom)
        sys.exit(1)
