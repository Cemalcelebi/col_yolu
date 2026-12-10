# -*- coding: utf-8 -*-
"""
'+%20 HEDEFTE SAT' KURALINA STOP / ZARARI DURDURAN İŞARET (10 Aralık 2026).
İş tanımı ve ön kayıt (tek kaynak): arastirma_cikti/iz_ara/IZ_ARA7_HSTOP_IS_TANIMI_2026-12-10.md (cc7e716).
Cemal'in sözü: "... bu zararı durduran ilaki izler var stop koymak önemli".

Komutlar:
  test    : elle hesaplanmış yapay seriler (her kol türü); hepsi geçmeden egitim koşmaz.
  egitim  : AŞAMA 1. Yalnız KAPI, süren hesap 2015-01-02 .. 2019-12-31, 200 kura. 17 kol; iki seçim
            -> para_denetim/hedef_stop_secim.json. 2020 ve sonrası girişli hiçbir sayı basılmaz / yazılmaz.
            İçinde: kontrol kapısı, test, NOSTOP = islem_H20 birebir, KESME denetimi (üç R).
  sinama  : AŞAMA 2 (mühürden sonra tek kez). Git kapısı: seçim dosyası izlenmiyor ya da HEAD'den farklıysa
            'MÜHÜR YOK' (çıkış 3).
Koşu: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=... python -I para_denetim/hedef_stop.py <komut>
Genel makine: hisse başına gün gün ilerleyen TEK işlev (cikis); kol parametreyle seçilir; NOSTOP da aynı işlevden.
SINIR: veride batan şirket YOK (yalnız yaşayan hisseler); stopun faydası eksik ölçülür. Öneri DEĞİLDİR.
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

_BURADA = os.path.dirname(os.path.abspath(__file__))
_IZ_ARA = os.path.dirname(_BURADA)
_KOK = os.path.dirname(os.path.dirname(_IZ_ARA))
for _p in (_IZ_ARA, _BURADA, _KOK):
    if _p not in sys.path:
        sys.path.insert(0, _p)

IS_TANIMI = os.path.join(_IZ_ARA, "IZ_ARA7_HSTOP_IS_TANIMI_2026-12-10.md")
SECIM = os.path.join(_BURADA, "hedef_stop_secim.json")
SONUC = os.path.join(_BURADA, "hedef_stop_sonuc.json")

H = 0.20
NT = 200
YILLAR = list(range(2015, 2025))
EG_BAS, EG_SON = "2015-01-02", "2019-12-31"
KESME_R = ("2016-06-30", "2018-03-29", "2019-10-31")
KESME_KOLLAR = ("NOSTOP", "F20", "D", "Z60", "BE", "K")
KONTROL_CEKIM = 5
KONTROL_TOHUM = 20261210
KOLLAR = ["NOSTOP", "F10", "F15", "F20", "F30", "V1", "V2", "D", "B", "N60",
          "Z20", "Z40", "Z60", "Z120", "Z250", "BE", "K"]
H20_SAYI = 17966
DILIMLER = ((-np.inf, -0.20, "<=-20%"), (-0.20, -0.10, "-20..-10%"), (-0.10, 0.0, "-10..0%"),
            (0.0, 0.10, "0..+10%"), (0.10, np.inf, ">+10%"))


class HSHata(RuntimeError):
    pass


def _gecici() -> str:
    import iz_ara7_para as PA
    d = os.path.join(PA.PA_SCR, "denet_para", "hstop")
    os.makedirs(d, exist_ok=True)
    return d


# ------------------------------------------------------------------ BAĞLAM
class Baglam:
    """Makinenin okuduğu diziler (T x N). Gerçek, kesik ve yapay panelde aynı yapı."""

    def __init__(self, AO, ACf, Hf, Lf, gec, ALT, oyn60, n60, kd, tar):
        self.AO = AO; self.ACf = ACf; self.Hf = Hf; self.Lf = Lf; self.gec = gec
        self.ALT = ALT; self.oyn60 = oyn60; self.n60 = n60
        self.kd = kd            # j -> sıralı datetime64[D] dizi (ISARETLI ay sonu satırı tarihleri)
        self.tar = tar          # datetime64[D] (T,)
        self.T = AO.shape[0]
        self.son = self.T - 1


def n60_kur(ACf: np.ndarray, gec: np.ndarray) -> np.ndarray:
    """n60[d] = d-60 .. d-1 satırlarındaki GEÇERLİ barların en düşük ACf'si; en az 40 geçerli bar yoksa NaN."""
    Am = np.where(gec, ACf, np.nan)
    rm = pd.DataFrame(Am).rolling(60, min_periods=40).min().to_numpy()
    out = np.full_like(rm, np.nan)
    out[1:] = rm[:-1]
    return out


def _ilk(m: np.ndarray, a: int, b: int) -> int:
    """m[a:b] içinde ilk doğru indeks (mutlak m indeksi); yoksa -1."""
    if b <= a:
        return -1
    s = m[a:b]
    if not s.any():
        return -1
    return a + int(np.argmax(s))


def kol_cozum(kol: str):
    if kol == "NOSTOP":
        return ("YOK", None)
    if kol[0] == "F":
        return ("F", int(kol[1:]) / 100.0)
    if kol in ("V1", "V2"):
        return ("V", float(kol[1:]))
    if kol in ("D", "B", "N60"):
        return (kol, None)
    if kol[0] == "Z":
        return ("Z", int(kol[1:]))
    if kol == "BE":
        return ("BE", None)
    if kol == "K":
        return ("K", None)
    raise HSHata("bilinmeyen kol: %s" % kol)


def cikis(kol, c: Baglam, j: int, t: int, g: int, h: float = H, once_hedef: bool = False, dl=None):
    """Tek işlemin çıkışı. Döner: (u, x, r, neden, acik, sg) ; sg = dolum günü (açıkta -1).
    Gün içi dolum: u = d, x = u + 1. Açılıştan satış (kapanış tetikli / Z / K): x = xo, u = xo - 1."""
    tip, prm = kol_cozum(kol)
    son = c.son
    ao = c.AO[g:son + 1, j]; hf = c.Hf[g:son + 1, j]; lf = c.Lf[g:son + 1, j]; ge = c.gec[g:son + 1, j]
    L = len(ao)
    a0 = float(c.AO[g, j]); hd = a0 * (1.0 + h)
    with np.errstate(invalid="ignore"):
        r1 = ge & (ao >= hd)
        r1[0] = False
        tm = r1 | (ge & (hf >= hd))
    kt = _ilk(tm, 0, L)
    KT = kt if kt >= 0 else L                      # hedef yoksa sonsuz yerine L

    def hedef():
        u = g + kt
        dol = float(ao[kt]) if (kt > 0 and ao[kt] >= hd) else hd
        return (u, u + 1, dol / a0 - 1.0, "hedef", False, u)

    def acik():
        return (son, -1, np.nan, "acik", True, -1)

    def acilis_sat(kx):
        xo = g + kx
        return (xo - 1, xo, float(ao[kx]) / a0 - 1.0, "stop", False, xo)

    if tip == "YOK":
        return hedef() if kt >= 0 else acik()

    if tip in ("F", "V", "BE"):
        if tip == "F":
            sl = a0 * (1.0 - prm)
        elif tip == "V":
            sl = a0 * (1.0 - min(0.60, prm * float(c.oyn60[t, j]) * np.sqrt(20.0)))
        else:
            sl = a0
        lim = min(KT, L - 1)
        bas = 0
        if tip == "BE":
            with np.errstate(invalid="ignore"):
                k1 = _ilk(ge & (hf >= a0 * 1.10), 0, lim + 1)
            if k1 < 0:
                return hedef() if kt >= 0 else acik()
            bas = k1 + 1
        with np.errstate(invalid="ignore"):
            r2 = ge & (ao <= sl)
            r2[0] = False
            r3 = ge & (lf <= sl)
        ks = _ilk(r2 | r3, bas, lim + 1)
        if ks >= 0:
            stop_once = ks < KT
            if ks == kt:
                if r1[kt]:
                    stop_once = False                # 1: açılışta hedef
                elif r2[ks]:
                    stop_once = True                 # 2: boşluklu açılış stop
                else:
                    stop_once = not once_hedef       # 3 / 4 sırası (duyarlılık i: önce hedef)
            if stop_once:
                dol = float(ao[ks]) if r2[ks] else sl
                u = g + ks
                return (u, u + 1, dol / a0 - 1.0, "stop", False, u)
        return hedef() if kt >= 0 else acik()

    if tip in ("D", "B", "N60"):
        limc = KT - 1 if kt >= 0 else L - 1          # aynı gün önce hedef
        acf = c.ACf[g:son + 1, j]
        with np.errstate(invalid="ignore"):
            if tip == "D":
                if dl is None:
                    w = slice(max(t - 5, 0), t + 1)
                    lw = c.Lf[w, j][c.gec[w, j]]
                    dl = float(np.min(lw)) if len(lw) else np.nan
                cond = acf < dl
            elif tip == "B":
                cond = acf < c.ALT[g:son + 1, j]
            else:
                cond = acf < c.n60[g:son + 1, j]
        ks = _ilk(ge & cond, 0, limc + 1)
        if ks < 0:
            return hedef() if kt >= 0 else acik()
        kx = _ilk(ge, ks + 1, L)
        if kx < 0:
            return acik()
        return acilis_sat(kx)

    if tip in ("Z", "K"):
        if tip == "Z":
            kx = _ilk(ge, prm, L) if prm < L else -1
        else:
            kd = c.kd.get(j)
            kx = -1
            if kd is not None and len(kd):
                i = int(np.searchsorted(kd, c.tar[g], side="left"))
                if i < len(kd):
                    a = int(np.searchsorted(c.tar, kd[i], side="right"))   # tarihi satırdan BÜYÜK ilk satır
                    a = max(a, g + 1)
                    kx = _ilk(ge, a - g, L) if a - g < L else -1
        KX = kx if kx >= 0 else L
        if kt >= 0 and kt < KX:
            return hedef()
        if kx >= 0:
            return acilis_sat(kx)
        return acik()
    raise HSHata("tip")


def makine(kol, c: Baglam, sig, LA, rbas, rson, h=H, once_hedef=False) -> pd.DataFrame:
    """Hisse başına aynı anda tek işlem; yeniden giriş Ç394 (t >= serbest ve LA[t-1] > kilit); kilit = u, serbest = x."""
    T, N = sig.shape
    son = T - 1
    sj, st = np.nonzero(sig.T)
    bas = np.searchsorted(sj, np.arange(N), side="left"); bit = np.searchsorted(sj, np.arange(N), side="right")
    out = []
    for j in range(N):
        ts = st[bas[j]:bit[j]]
        ts = ts[(ts + 1 >= rbas) & (ts + 1 <= rson) & (ts + 1 <= son)]
        if not len(ts):
            continue
        kilit = -1; serbest = -1
        ge_j = c.gec[:, j]
        for t in ts:
            t = int(t)
            if t < serbest:
                continue
            g = t + 1
            if not ge_j[g]:
                continue
            if int(LA[t - 1, j]) <= kilit:
                continue
            u, x, r, nd, ac, sg = cikis(kol, c, j, t, g, h=h, once_hedef=once_hedef)
            out.append((j, t, g, x if not ac else son, u, r, ac, nd, sg))
            if ac:
                break
            kilit = u; serbest = x
    d = pd.DataFrame(out, columns=["j", "t", "g", "x", "u", "r", "acik", "neden", "sg"])
    d.loc[d["acik"], "u"] = -1
    return d


# ------------------------------------------------------------------ TEST (elle hesaplanmış beklenenler)
def _sent(bars, gecer=None, alt=None, oyn=0.01, kd=None, T=None):
    T = T or len(bars)
    B = np.array(bars + [(100.0, 101.0, 99.0, 100.0)] * (T - len(bars)), float)
    O, Hh, Ll, C = (B[:, k:k + 1].copy() for k in range(4))
    gec = np.ones((T, 1), bool) if gecer is None else np.asarray(gecer, bool).reshape(T, 1)
    ALT = np.full((T, 1), np.nan) if alt is None else np.asarray(alt, float).reshape(T, 1)
    oyn60 = np.full((T, 1), oyn)
    tar = np.datetime64("2016-01-04") + np.arange(T).astype("timedelta64[D]")
    n60 = n60_kur(C, gec)
    kdd = {} if kd is None else {0: np.array([tar[i] for i in kd], dtype="datetime64[D]")}
    return Baglam(O, C, Hh, Ll, gec, ALT, oyn60, n60, kdd, tar)


def cmd_test() -> dict:
    taban = [(100.0, 101.0, 99.0, 100.0)] * 6          # satır 0..5 (t = 5)
    sonuc = []

    def es(ad, alinan, beklenen):
        u, x, r, nd, ac = alinan[:5]
        bu, bx, br, bnd, bac = beklenen
        ok = (u == bu) and (x == bx) and (nd == bnd) and (ac == bac) and \
            ((np.isnan(br) and np.isnan(r)) or (not np.isnan(br) and abs(r - br) < 1e-12))
        sonuc.append((ad, ok, alinan[:5], beklenen))

    # 1 F10 boşluklu açılış: sl 90, satır 7 açılış 85 -> stop 85
    c = _sent(taban + [(100, 105, 95, 102), (85, 88, 80, 86)], T=12)
    es("F10 bosluklu acilis stop", cikis("F10", c, 0, 5, 6), (7, 8, -0.15, "stop", False))
    # 2 F10 aynı gün stop + hedef: önce stop (90)
    c = _sent(taban + [(100, 105, 95, 102), (100, 125, 88, 110)], T=12)
    es("F10 ayni gun stop+hedef -> stop", cikis("F10", c, 0, 5, 6), (7, 8, -0.10, "stop", False))
    # 3 aynı seri, duyarlılık (i): önce hedef 120
    es("F10 ayni gun, once_hedef -> hedef", cikis("F10", c, 0, 5, 6, once_hedef=True), (7, 8, 0.20, "hedef", False))
    # 4 boşluklu hedef: açılış 125 -> hedef dolumu 125
    c = _sent(taban + [(100, 105, 95, 102), (125, 130, 124, 128)], T=12)
    es("F10 bosluklu hedef", cikis("F10", c, 0, 5, 6), (7, 8, 0.25, "hedef", False))
    es("NOSTOP bosluklu hedef", cikis("NOSTOP", c, 0, 5, 6), (7, 8, 0.25, "hedef", False))
    # 5 giriş günü stop (kural 3; düşük 89 <= 90): dolum 90, u = g
    c = _sent(taban + [(100, 105, 89, 95)], T=12)
    es("F10 giris gunu stop", cikis("F10", c, 0, 5, 6), (6, 7, -0.10, "stop", False))
    # 6 giriş günü hedef: dolum tam hedef (giriş günü açılış kuralı yok)
    c = _sent(taban + [(100, 121, 99, 120)], T=12)
    es("NOSTOP giris gunu hedef", cikis("NOSTOP", c, 0, 5, 6), (6, 7, 0.20, "hedef", False))
    # 7 D: dl = satır 0..5'in en düşüğü 97 (satır 3); satır 7 kapanış 96 < 97 -> satır 8 açılış 94
    b = list(taban); b[3] = (100, 101, 97, 100)
    c = _sent(b + [(100, 102, 98, 99), (99, 100, 95, 96), (94, 95, 93, 94)], T=12)
    es("D tetik -> ertesi acilis", cikis("D", c, 0, 5, 6), (7, 8, -0.06, "stop", False))
    # 8 D: satır 8 geçersiz -> satır 9 açılış 93; u = 8
    gv = np.ones(12, bool); gv[8] = False
    c = _sent(b + [(100, 102, 98, 99), (99, 100, 95, 96), (94, 95, 93, 94), (93, 94, 92, 93)], gecer=gv, T=12)
    es("D tetik, ertesi gecersiz -> sonraki gecerli", cikis("D", c, 0, 5, 6), (8, 9, -0.07, "stop", False))
    # 9 Z20: g = 6; satır 6 .. 25 hedef yok; satır 26 (= g + 20) geçersiz; satır 27 açılış 97
    bars = taban + [(100, 101, 99, 100)] * 21 + [(97, 98, 96, 97)]
    gv = np.ones(30, bool); gv[26] = False
    c = _sent(bars, gecer=gv, T=30)
    es("Z20 satiri (g+20 gecersiz)", cikis("Z20", c, 0, 5, 6), (26, 27, -0.03, "stop", False))
    gv2 = np.ones(30, bool)
    bars2 = taban + [(100, 101, 99, 100)] * 20 + [(98, 99, 97, 98)]
    c = _sent(bars2, gecer=gv2, T=30)
    es("Z20 satiri (g+20 = 26 acilis)", cikis("Z20", c, 0, 5, 6), (25, 26, -0.02, "stop", False))
    # 10 Z20: hedef satır 15'te (önce) -> hedef
    bars3 = taban + [(100, 101, 99, 100)] * 9 + [(100, 121, 99, 110)]
    c = _sent(bars3, T=30)
    es("Z20 once hedef", cikis("Z20", c, 0, 5, 6), (15, 16, 0.20, "hedef", False))
    # 11 BE: satır 7 yüksek 111 (d1); aynı gün düşük 95 stop değil; satır 8 düşük 99 -> stop 100 (r 0)
    c = _sent(taban + [(100, 105, 99, 104), (104, 111, 95, 110), (108, 109, 99, 100)], T=12)
    es("BE ertesi gun etkin", cikis("BE", c, 0, 5, 6), (8, 9, 0.0, "stop", False))
    c = _sent(taban + [(100, 105, 99, 104), (104, 111, 95, 110), (98, 99, 97, 98)], T=12)
    es("BE bosluklu acilis 98", cikis("BE", c, 0, 5, 6), (8, 9, -0.02, "stop", False))
    # 12 K: ISARETLI satırlar tar[2] (girişten önce) ve tar[9]; satış tarihi tar[9]'dan büyük ilk geçerli: satır 10 açılış 97
    bars = taban + [(100, 101, 99, 100)] * 4 + [(97, 98, 96, 97)]
    c = _sent(bars, kd=[2, 9], T=14)
    es("K olay satiri -> sonraki acilis", cikis("K", c, 0, 5, 6), (9, 10, -0.03, "stop", False))
    c = _sent(bars, kd=[2], T=14)
    es("K girisler once satir -> stop yok (acik)", cikis("K", c, 0, 5, 6), (13, -1, np.nan, "acik", True))
    # 13 V tavanı: oyn 0.5 -> sl = 100 x (1 - 0.60) = 40; satır 7 düşük 45, satır 8 düşük 39 -> stop 40
    c = _sent(taban + [(100, 105, 99, 100), (90, 95, 45, 50), (45, 46, 39, 40)], oyn=0.5, T=12)
    es("V1 tavan 0,60", cikis("V1", c, 0, 5, 6), (8, 9, -0.60, "stop", False))
    # V2 k = 2, oyn 0.01: sl = 100 x (1 - 2 x 0.01 x kök 20) = 91,05572809; satır 7 düşük 91 -> dolum sl
    sl = 100.0 * (1.0 - 2.0 * 0.01 * 4.47213595499958)
    c = _sent(taban + [(100, 105, 99, 100), (95, 96, 91, 92)], oyn=0.01, T=12)
    es("V2 k=2", cikis("V2", c, 0, 5, 6), (7, 8, sl / 100.0 - 1.0, "stop", False))
    # 14 N60 en az 40 bar: satır 0..20 geçersiz; satır 60'ta penceresi 0..59 -> 39 geçerli (şart yok);
    #    satır 61: pencere 1..60 -> 40 geçerli, en düşük kapanış 95 (satır 60); kapanış 90 < 95 -> satır 62 açılış 89
    T = 70
    bars = [(100.0, 101.0, 99.0, 100.0)] * 60 + [(100, 101, 94, 95), (96, 97, 89, 90), (89, 90, 88, 89)]
    gv = np.ones(T, bool); gv[:21] = False
    c = _sent(bars, gecer=gv, T=T)
    es("N60 en az 40 bar", cikis("N60", c, 0, 57, 58), (61, 62, -0.11, "stop", False))
    # 15 B: ALT[8] = 99, kapanış 98 -> satır 9 açılış 96
    alt = np.full(12, np.nan); alt[8] = 99.0
    c = _sent(taban + [(100, 102, 99, 101), (101, 102, 100, 101), (100, 101, 97, 98), (96, 97, 95, 96)], alt=alt, T=12)
    es("B alt bandin altinda kapanis", cikis("B", c, 0, 5, 6), (8, 9, -0.04, "stop", False))
    # 16 NOSTOP hedef yok -> açık (x = son)
    c = _sent(taban + [(100, 105, 95, 102)], T=12)
    es("NOSTOP acik", cikis("NOSTOP", c, 0, 5, 6), (11, -1, np.nan, "acik", True))
    # 17 makine yeniden giriş: D satışı satır 8 açılışında (u 7, kilit 7, serbest 8).
    #    sinyaller t = 5 (al), t = 7 (t < serbest: atla), t = 9 (LA[8] = 6 <= 7: atla), t = 11 (LA[10] = 9 > 7: al, g 12)
    b = list(taban); b[3] = (100, 101, 97, 100)
    c = _sent(b + [(100, 102, 98, 99), (99, 100, 95, 96), (94, 95, 93, 94)], T=20)
    sig = np.zeros((20, 1), bool); sig[[5, 7, 9, 11], 0] = True
    LA = np.full((20, 1), -1, np.int32); LA[4:, 0] = 3; LA[8, 0] = 6; LA[9, 0] = 6; LA[10:, 0] = 9
    m = makine("D", c, sig, LA, 0, 19)
    ok = (len(m) == 2) and list(m["t"]) == [5, 11] and list(m["g"]) == [6, 12] and int(m["x"].iloc[0]) == 8
    sonuc.append(("makine yeniden giris (kilit / serbest)", ok, m[["t", "g", "x", "u"]].values.tolist(), "t [5, 11]"))
    # 18 n60_kur doğrudan: satır 60 NaN (39 geçerli), satır 61 = 95
    n = c_n = n60_kur(np.array([b_[3] for b_ in bars] + [100.0] * (T - len(bars)))[:, None], gv[:, None])
    ok = np.isnan(c_n[60, 0]) and abs(c_n[61, 0] - 95.0) < 1e-12 and abs(c_n[62, 0] - 90.0) < 1e-12
    sonuc.append(("n60_kur (40 bar alt siniri)", ok, [c_n[60, 0], c_n[61, 0], c_n[62, 0]], "[nan, 95, 90]"))
    del n
    gecen = sum(1 for s in sonuc if s[1])
    for ad, ok, al, be in sonuc:
        print("  %s %-45s | alinan %s | beklenen %s" % ("GECTI" if ok else "KALDI", ad, al, be))
    print("TEST: %d / %d gecti" % (gecen, len(sonuc)))
    return {"gecen": gecen, "toplam": len(sonuc), "tamam": gecen == len(sonuc)}


# ------------------------------------------------------------------ GERÇEK VERİ
def veri_kur():
    import iz_ara7_boll as B7
    import iz_ara7_para as PA
    import temel_genis as TG
    import hedef20 as H20
    t0 = time.time()
    P, K = PA.pa_panel()
    Hf, Lf = B7.b7_hl_yukle(P)
    tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
    sem = np.array(list(P["sem"])); jmap = {s: i for i, s in enumerate(sem)}
    M = pd.concat([pd.read_parquet(os.path.join(TG.T4, f))[TG.SUT] for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
    M["t"] = pd.to_datetime(M["t"]).astype("datetime64[ns]")
    M = M.sort_values(["t", "sembol"]).drop_duplicates(["sembol", "t"]).reset_index(drop=True)
    G = TG.gruplar(M)
    isa = M[G["ISARETLI"].to_numpy(bool)]
    kd_tum = {}
    for s, z in isa.groupby("sembol"):
        if s in jmap:
            kd_tum[jmap[s]] = np.sort(z["t"].to_numpy().astype("datetime64[D]"))
    V = dict(P=P, K=K, Hf=Hf, Lf=Lf, tar=tar, sem=sem, jmap=jmap, M=M, kd_tum=kd_tum, B7=B7, PA=PA, TG=TG, H20=H20)
    print("veri: panel %d gun x %d sembol | ISARETLI ay sonu satiri olan hisse %d | %.0f sn" % (len(tar), len(sem), len(kd_tum), time.time() - t0))
    return V


def baglam_kur(V, R=None):
    """R verilirse diziler R satırında FİZİKSEL kesilir; bant, sinyal, n60 kesik veriden yeniden hesaplanır."""
    B7, H20 = V["B7"], V["H20"]
    P, K = V["P"], V["K"]
    s = slice(None) if R is None else slice(0, R)
    AO = np.ascontiguousarray(P["AO"][s]); ACf = np.ascontiguousarray(P["ACf"][s]); gec = np.ascontiguousarray(P["gec"][s])
    Hf = np.ascontiguousarray(V["Hf"][s]); Lf = np.ascontiguousarray(V["Lf"][s])
    ev = np.ascontiguousarray(K["ev"][s]); oyn60 = np.ascontiguousarray(P["oyn60"][s]); tar = V["tar"][s]
    ALT, UST = B7.b7_bant(ACf, gec)
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, "C1")
    sig = B7.b7_ham_sinyal(ACf, AO, gec, ALT, alt, ev)
    LA = H20.son_alt_satir(alt)
    n60 = n60_kur(ACf, gec)
    if R is None:
        kd = V["kd_tum"]
    else:
        kd = {j: a[a <= tar[-1]] for j, a in V["kd_tum"].items()}
    c = Baglam(AO, ACf, Hf, Lf, gec, ALT, oyn60, n60, kd, tar)
    rbas, rson = B7.b7_satir_sinir(V["P"]["tarih"])
    return c, sig, LA, ev, rbas, rson


def x3_maske(V, d: pd.DataFrame, e_ust=None) -> np.ndarray:
    """x3: t .. e penceresinde sıçrama günü; e = açıkta son, gün içi dolumda u, açılıştan satışta x.
    e_ust verilirse e = min(e, e_ust) (eğitimde geleceğe bakmamak için)."""
    import iz_ara_cetvel as IA
    cs = IA.ia_sicrama_cs(V["P"], IA.IA_SICRAMA_MOD)
    son = len(V["tar"]) - 1
    ac = d["acik"].to_numpy(bool)
    acilis = (d["neden"].to_numpy() == "stop") & (d["sg"].to_numpy() == d["x"].to_numpy())
    e = np.where(ac, son, np.where(acilis, d["x"].to_numpy(), d["u"].to_numpy())).astype(np.int64)
    if e_ust is not None:
        e = np.minimum(e, e_ust)
    return (cs[e, d["j"].to_numpy()] - cs[d["t"].to_numpy(), d["j"].to_numpy()]) > 0


def etiketle(V, d: pd.DataFrame) -> pd.DataFrame:
    """hedef20.py main içindeki etiketle ile aynı mantık (sinyal gününden en çok 35 gün önceki ay sonu satırı)."""
    TG = V["TG"]; M = V["M"]; tar = V["tar"]; sem = V["sem"]
    GR = ["KAPI", "KALITE", "TEMEL", "ISARETLI"]
    d = d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    d["sembol"] = sem[d["j"].to_numpy()]
    d["sinyal_gunu"] = pd.to_datetime(tar[d["t"].to_numpy()].astype(str))
    d["sg_"] = d["sinyal_gunu"].astype("datetime64[ns]")
    d["sira0"] = np.arange(len(d))
    b = pd.merge_asof(d[["sira0", "sembol", "sg_"]].sort_values("sg_"), M.rename(columns={"t": "t_ay"}).assign(t=lambda x: x["t_ay"]).sort_values("t_ay"),
                      left_on="sg_", right_on="t_ay", by="sembol", direction="backward", tolerance=pd.Timedelta(days=35))
    b = b.sort_values("sira0").reset_index(drop=True)
    assert (b["sira0"].to_numpy() == d["sira0"].to_numpy()).all()
    assert (b["t"].isna() | (b["t"] <= b["sg_"])).all()
    G = TG.gruplar(b)
    for g in GR:
        d[g] = G[g].to_numpy()
    d["TUM"] = True
    d["giris"] = pd.to_datetime(tar[d["g"].to_numpy()].astype(str))
    d["gyil"] = d["giris"].dt.year
    return d.drop(columns=["sg_", "sira0"])


def uye_kur(V) -> dict:
    """hedef20.py main içindeki üyelik matrisi (rastgele giriş kontrolü için)."""
    TG = V["TG"]; M = V["M"]; tar = V["tar"]; jmap = V["jmap"]
    T, N = V["P"]["ACf"].shape
    Mg = pd.concat([M, TG.gruplar(M)], axis=1)
    GR = ["KAPI", "KALITE", "TEMEL", "ISARETLI"]
    uye = {g: np.zeros((T, N), bool) for g in GR}
    mt = Mg["t"].to_numpy().astype("datetime64[D]")
    i0s = np.searchsorted(tar, mt, side="left"); i1s = np.searchsorted(tar, mt + np.timedelta64(36, "D"), side="left")
    mj = np.array([jmap.get(s, -1) for s in Mg["sembol"]])
    fl = {g: Mg[g].to_numpy(bool) for g in GR}
    for k in range(len(Mg)):
        if mj[k] < 0:
            continue
        for g in GR:
            uye[g][i0s[k]:i1s[k], mj[k]] = fl[g][k]
    uye["TUM"] = V["K"]["ev"]
    return uye


def ix(tar, s, side="left"):
    return int(np.searchsorted(tar, np.datetime64(s), side=side))


def para_V(V, z: pd.DataFrame):
    PA = V["PA"]; P = V["P"]
    z = z.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    T = len(V["tar"])
    g = z["g"].to_numpy(np.int64); x = z["x"].to_numpy(np.int64); j = z["j"].to_numpy(np.int64); ac = z["acik"].to_numpy(bool)
    r = np.where(ac, 0.0, z["r"].to_numpy(float))
    return PA.PAVeri(g, x, j, r, ac, z["sembol"].to_numpy(), z["sinyal_gunu"].to_numpy("datetime64[ns]"), T,
                     *PA.pa_yol_kur(g, x, j, ac, T, P["ACf"], P["AO"]))


def para_sim(V, PV, b0: int, b1: int, nt: int = NT, denetim: bool = False):
    PA = V["PA"]
    S = [PA.pa_sira_rastgele(PV, PA.PA_TOHUM_TABAN + k) for k in range(nt)]
    return [PA.pa_sim(PV, s, b0, b1, "V1", denetim=denetim) for s in S]


def _dag(a):
    a = np.asarray(a, float)
    return dict(ortanca=float(np.median(a)), p5=float(np.percentile(a, 5)), p95=float(np.percentile(a, 95)))


# ------------------------------------------------------------------ MEKANİK DENETİMLER
def denet_h20(d_nostop: pd.DataFrame, V) -> dict:
    import iz_ara7_para as PA
    ref = pd.read_parquet(os.path.join(PA.PA_SCR, "denet_para", "h20", "islem_H20.parquet"))
    x3 = x3_maske(V, d_nostop)
    m = d_nostop[~x3].reset_index(drop=True)
    a = m.sort_values(["j", "g"]).reset_index(drop=True); b = ref.sort_values(["j", "g"]).reset_index(drop=True)
    ok_n = len(a) == len(b) == H20_SAYI
    ok = ok_n
    rfark = np.nan
    if len(a) == len(b):
        for k in ("j", "t", "g", "x", "acik"):
            ok = ok and bool((a[k].to_numpy() == b[k].to_numpy()).all())
        ua = np.where(a["acik"], -1, a["u"]); ub = np.where(b["acik"], -1, b["u"])
        ok = ok and bool((ua == ub).all())
        ra = a["r"].to_numpy(float); rb = b["r"].to_numpy(float)
        both = np.isnan(ra) & np.isnan(rb)
        rfark = float(np.nanmax(np.abs(np.where(both, 0.0, ra - rb))))
        ok = ok and (rfark < 1e-12) and bool((np.isnan(ra) == np.isnan(rb)).all())
    print("MEKANIK 1: NOSTOP (genel makine) %d islem, x3 atilan %d, kalan %d | islem_H20 %d | j,t,g,x,u,acik birebir + r farki %.2e -> %s" % (
        len(d_nostop), int(x3.sum()), len(m), len(ref), rfark, "GECTI" if ok else "KALDI"))
    return {"gecti": bool(ok), "n": int(len(m)), "ref": int(len(ref)), "x3": int(x3.sum()), "r_fark": rfark}


def denet_kesme(V, tam: dict) -> dict:
    out = {}
    hepsi = True
    for Rs in KESME_R:
        R = ix(V["tar"], Rs, "right")        # satır R (tarih > Rs olan ilk satır) ve sonrası kesilir
        c, sig, LA, ev, rbas, rson = baglam_kur(V, R)
        for kol in KESME_KOLLAR:
            dk = makine(kol, c, sig, LA, rbas, rson)
            dt = tam[kol]
            sut = ["j", "t", "g", "x", "u", "r", "neden"]
            a = dk[(~dk["acik"]) & (dk["x"] < R - 1)][sut].sort_values(["j", "g"]).reset_index(drop=True)
            b = dt[(~dt["acik"]) & (dt["x"] < R - 1)][sut].sort_values(["j", "g"]).reset_index(drop=True)
            fark = abs(len(a) - len(b))
            if len(a) == len(b):
                for k in sut:
                    if k == "r":
                        fark += int((np.abs(a[k].to_numpy() - b[k].to_numpy()) > 1e-12).sum())
                    else:
                        fark += int((a[k].to_numpy() != b[k].to_numpy()).sum())
            out["%s|%s" % (Rs, kol)] = {"n_kesik": int(len(a)), "n_tam": int(len(b)), "fark": int(fark)}
            hepsi = hepsi and fark == 0
            print("   KESME R=%s (satir %d) %-6s : cikisi < R-1 olan kesik %d / tam %d | fark %d" % (Rs, R, kol, len(a), len(b), fark))
    print("MEKANIK 3: KESME farki toplam %d -> %s" % (sum(v["fark"] for v in out.values()), "GECTI" if hepsi else "KALDI"))
    return {"gecti": bool(hepsi), "hucre": out}


def kapi():
    import IZ_KARNE
    s = IZ_KARNE.ik_kontrol_kapisi(IS_TANIMI)
    print("kontrol kapisi: gecti (%d madde)" % s["n"])


# ------------------------------------------------------------------ EĞİTİM
def cmd_egitim() -> int:
    kapi()
    t = cmd_test()
    if not t["tamam"]:
        print("DURDU: test gecmedi"); return 2
    t0 = time.time()
    V = veri_kur()
    tar = V["tar"]
    c, sig, LA, ev, rbas, rson = baglam_kur(V)
    tam = {}
    for kol in KOLLAR:
        tam[kol] = makine(kol, c, sig, LA, rbas, rson)
    print("makine 17 kol: %.0f sn" % (time.time() - t0))
    m1 = denet_h20(tam["NOSTOP"], V)
    if not m1["gecti"]:
        print("DURDU: NOSTOP islem_H20'yi uretmiyor"); return 2
    m3 = denet_kesme(V, tam)
    if not m3["gecti"]:
        print("DURDU: KESME farki"); return 2
    b0 = ix(tar, EG_BAS); E = ix(tar, EG_SON, "right") - 1
    print("egitim penceresi: satir %d (%s) .. %d (%s)" % (b0, tar[b0], E, tar[E]))
    tablo = {}
    gk = _gecici()
    sim_kol = {}
    for kol in KOLLAR:
        d = tam[kol]
        d = d[d["g"] <= E].reset_index(drop=True)                 # 2020 ve sonrası girişler eğitime girmez
        x3 = x3_maske(V, d, e_ust=E)                              # pencere eğitim sonunda kesilir (geleceğe bakma yok)
        d = etiketle(V, d[~x3].reset_index(drop=True))
        # eğitim sonunda: dolum günü E'den sonra olan işlem 'açık' sayılır; getirisi kullanılmaz / basılmaz
        kap = (~d["acik"]) & (d["sg"] <= E)
        d_eg = d.copy()
        d_eg["acik"] = ~kap
        d_eg["r"] = np.where(kap, d_eg["r"], np.nan)
        d_eg.loc[~kap, "x"] = len(tar) - 1
        d_eg.loc[~kap, "neden"] = "acik"
        d_eg[["j", "t", "g", "x", "u", "r", "acik", "neden", "sg", "sembol", "KAPI", "gyil"]].to_parquet(os.path.join(gk, "egitim_%s.parquet" % kol))
        z = d_eg[d_eg["KAPI"]]
        PV = para_V(V, z)
        a = para_sim(V, PV, b0, E)
        tt = np.array([o["toplam_son"] for o in a]); dd = np.array([o["dd_yuzde"] for o in a])
        sim_kol[kol] = (tt, dd)
        zi = z[(z["gyil"] >= 2015) & (z["gyil"] <= 2019)]
        kp = zi[~zi["acik"]]
        n = len(zi)
        tablo[kol] = dict(
            son_para=_dag(tt), dd_ortanca=float(np.median(dd)), n=int(n),
            stop_pay=float((zi["neden"] == "stop").mean()) if n else np.nan,
            hedef_pay=float((zi["neden"] == "hedef").mean()) if n else np.nan,
            acik_pay=float(zi["acik"].mean()) if n else np.nan,
            r_ort=float(kp["r"].mean()) if len(kp) else np.nan, r_ortanca=float(kp["r"].median()) if len(kp) else np.nan,
            r_stop_ortanca=float(kp[kp["neden"] == "stop"]["r"].median()) if (kp["neden"] == "stop").any() else np.nan,
            x3_atilan=int(x3.sum()), kapi_islem_para=int(len(z)))
    ns = sim_kol["NOSTOP"][0]
    for kol in KOLLAR:
        tablo[kol]["nostop_gecme"] = float((sim_kol[kol][0] > ns).mean())
    # seçimler
    sp = max(KOLLAR, key=lambda k: (tablo[k]["son_para"]["ortanca"], -KOLLAR.index(k)))
    nos = tablo["NOSTOP"]["son_para"]["ortanca"]
    stoplar = [k for k in KOLLAR if k != "NOSTOP"]
    uygun = [k for k in stoplar if tablo[k]["son_para"]["ortanca"] >= nos]
    havuz = uygun if uygun else stoplar
    sk = min(havuz, key=lambda k: (tablo[k]["dd_ortanca"], KOLLAR.index(k)))
    print("\nEGITIM TABLOSU (KAPI; suren hesap 2015-01-02 .. 2019-12-31; %d kura; islem duzeyi giris 2015-19, kapanan = 2019 sonuna kadar dolan)" % NT)
    print("%-7s | son para ortanca [5; 95]     | en derin dusus | NOSTOP'u gecme | n     | stop %% | hedef %% | acik %% | r ort / ortanca (kapanan) | stop r ortanca | x3" % "kol")
    for kol in KOLLAR:
        o = tablo[kol]
        print("%-7s | %6.0f [%6.0f; %6.0f]    | %5.1f%%         | %5.1f%%          | %5d | %5.1f | %5.1f   | %5.1f  | %+6.2f%% / %+6.2f%%        | %+6.2f%%        | %d" % (
            kol, o["son_para"]["ortanca"], o["son_para"]["p5"], o["son_para"]["p95"], 100 * o["dd_ortanca"], 100 * o["nostop_gecme"],
            o["n"], 100 * o["stop_pay"], 100 * o["hedef_pay"], 100 * o["acik_pay"], 100 * o["r_ort"], 100 * o["r_ortanca"],
            100 * o["r_stop_ortanca"] if np.isfinite(o["r_stop_ortanca"]) else float("nan"), o["x3_atilan"]))
    print("\nSEC_PARA = %s | SEC_KORUMA = %s (%s)" % (sp, sk, "son parasi NOSTOP'tan dusuk olmayan stop kollari icinde" if uygun else "hicbir stop kolu NOSTOP'u gecmedi; en derin dususu en kucuk stop kolu"))
    out = {"surum": "hedef_stop 1.0 (2026-12-10; is tanimi cc7e716)", "is_tanimi": os.path.relpath(IS_TANIMI, _KOK),
           "SEC_PARA": sp, "SEC_KORUMA": sk, "SEC_KORUMA_kural": "uygun" if uygun else "yedek (hicbiri NOSTOP'u gecmedi)",
           "egitim": {"pencere": [EG_BAS, EG_SON], "grup": "KAPI", "hesap": "suren", "kura": NT, "kollar": tablo},
           "mekanik": {"test": t, "nostop_h20": m1, "kesme": {"gecti": m3["gecti"], "toplam_fark": int(sum(v["fark"] for v in m3["hucre"].values()))}},
           "not": ["x3 temizliginde pencere egitim sonunda (2019-12-31) kesildi (SAPMA: gelecege bakmamak icin)",
                   "islem duzeyi yil = giris gunu (g) yili; dolum gunu 2019-12-31'den sonra olan islem 'egitim sonunda acik'",
                   "veride batan sirket yok"]}
    with open(SECIM, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    print("yazildi:", SECIM, "| toplam %.0f sn" % (time.time() - t0))
    return 0


# ------------------------------------------------------------------ SINAMA (AŞAMA 2)
def muhur_kapisi() -> bool:
    rel = os.path.relpath(SECIM, _KOK)
    r1 = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=_KOK, capture_output=True)
    if r1.returncode != 0 or not os.path.exists(SECIM):
        return False
    r2 = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=_KOK, capture_output=True)
    return r2.returncode == 0


def cmd_sinama() -> int:
    if not muhur_kapisi():
        print("MÜHÜR YOK: %s git'te kayitli degil ya da calisma kopyasi HEAD'den farkli; sinama kosmaz" % SECIM)
        return 3
    kapi()
    t = cmd_test()
    if not t["tamam"]:
        print("DURDU: test gecmedi"); return 2
    sec = json.load(open(SECIM, encoding="utf-8"))
    SP, SK = sec["SEC_PARA"], sec["SEC_KORUMA"]
    secilen = list(dict.fromkeys([SP, SK]))
    t0 = time.time()
    V = veri_kur()
    tar = V["tar"]; P = V["P"]; son = len(tar) - 1
    AO, ACf, Hf, gec = P["AO"], P["ACf"], V["Hf"], P["gec"]
    c, sig, LA, ev, rbas, rson = baglam_kur(V)
    tam = {kol: makine(kol, c, sig, LA, rbas, rson) for kol in KOLLAR}
    m1 = denet_h20(tam["NOSTOP"], V)
    if not m1["gecti"]:
        print("DURDU: NOSTOP islem_H20'yi uretmiyor"); return 2
    gk = _gecici()
    eski_tg = json.load(open(os.path.join(_BURADA, "temel_genis_sonuc.json"), encoding="utf-8"))
    eski_h20 = json.load(open(os.path.join(_BURADA, "hedef20_sonuc.json"), encoding="utf-8"))

    def bekle_dolar(grup, ys):
        b = eski_tg["bekle"][grup]
        return 1000.0 * float(np.prod([(b[str(y)] if grup == "TUM" else b[str(y)]["dolar"]) / 1000.0 for y in ys]))

    def bekle_yil(grup, y):
        b = eski_tg["bekle"][grup][str(y)]
        return float(b if grup == "TUM" else b["dolar"])

    D = {}
    x3say = {}
    for kol in KOLLAR:
        d = tam[kol]
        x3 = x3_maske(V, d)
        x3say[kol] = int(x3.sum())
        d = etiketle(V, d[~x3].reset_index(drop=True))
        d.to_parquet(os.path.join(gk, "sinama_%s.parquet" % kol))
        D[kol] = d
    # NOSTOP'un hedefe varış günü (aynı giriş) -> stop doğru mu kesti
    u0 = {}
    for kol in KOLLAR:
        d = D[kol]
        st = d["neden"].to_numpy() == "stop"
        uu = np.full(len(d), -2, np.int64)
        for k in np.flatnonzero(st):
            j = int(d["j"].iat[k]); g = int(d["g"].iat[k])
            u_, _ = V["H20"].hedef_cikis(Hf[:, j], gec[:, j], AO[:, j], g, H)
            uu[k] = u_
        u0[kol] = uu

    PEN = {"2021-24": ("2021-01-04", "2024-12-31"), "2015-24": ("2015-01-02", "2024-12-31")}

    def suren(d, grup, kn):
        b0 = ix(tar, PEN[kn][0]); b1 = ix(tar, PEN[kn][1], "right") - 1
        z = d[d[grup]]
        PV = para_V(V, z)
        a = para_sim(V, PV, b0, b1, denetim=True)
        tt = np.array([o["toplam_son"] for o in a])
        nac = []; nes = []
        for o in a:
            s_ = o["_sec"]
            am = PV.acik[s_] | (PV.x[s_] > b1)
            sa = s_[am]
            nac.append(len(sa)); nes.append(int(((b1 - PV.g[sa]) > 250).sum()))
        return tt, dict(**_dag(tt), dd=float(np.median([o["dd_yuzde"] for o in a])), acik_n=float(np.median(nac)), eski_n=float(np.median(nes)))

    def yilbas(d, grup):
        z = d[d[grup]]
        PV = para_V(V, z)
        y = {}
        for yy in YILLAR:
            b0 = ix(tar, "%d-01-01" % yy); b1 = ix(tar, "%d-12-31" % yy, "right") - 1
            a = para_sim(V, PV, b0, b1)
            y[yy] = _dag([o["toplam_son"] for o in a])
        return y

    def islem_duzey(kol, d, grup, y0, y1):
        m = d[grup].to_numpy(bool) & (d["gyil"].to_numpy() >= y0) & (d["gyil"].to_numpy() <= y1)
        z = d[m]; uu = u0[kol][m]
        kp = z[~z["acik"]]
        st = (z["neden"] == "stop").to_numpy()
        sg = z["sg"].to_numpy()
        yan = st & (uu >= 0) & (uu <= sg + 250)
        gec_ = st & (uu > sg + 250)
        dog = st & (uu < 0)
        ns = int(st.sum())
        ac_ = z["acik"].to_numpy(bool)
        rd = np.where(ac_, ACf[son, z["j"].to_numpy()] / AO[z["g"].to_numpy(), z["j"].to_numpy()] - 1.0, z["r"].to_numpy(float))
        return dict(r_ort_dahil=float(np.mean(rd)) if len(z) else np.nan, r_ortanca_dahil=float(np.median(rd)) if len(z) else np.nan,
                    r_alt20_dahil=float((rd <= -0.20).mean()) if len(z) else np.nan,
n=int(len(z)), stop_pay=float(st.mean()) if len(z) else np.nan, acik_pay=float(z["acik"].mean()) if len(z) else np.nan,
                    yanlis=float(yan.sum() / ns) if ns else np.nan, gec=float(gec_.sum() / ns) if ns else np.nan, dogru=float(dog.sum() / ns) if ns else np.nan,
                    r_ort=float(kp["r"].mean()) if len(kp) else np.nan, r_ortanca=float(kp["r"].median()) if len(kp) else np.nan,
                    r_alt20=float((kp["r"] <= -0.20).mean()) if len(kp) else np.nan)

    out = {"secim": {"SEC_PARA": SP, "SEC_KORUMA": SK}, "x3": x3say, "kollar": {}, "secilen": {}, "kontrol": {}, "duyarlilik": {}, "erken": {}, "karar": {}}
    sim = {}
    print("\nBUTUN KOLLAR (KAPI; bilgi; yalniz secilen iki kol hukum tasir)")
    for kol in KOLLAR:
        o = {"x3": x3say[kol]}
        for kn in PEN:
            tt, s_ = suren(D[kol], "KAPI", kn)
            sim[(kol, kn)] = tt
            o["suren_" + kn] = s_
        for kn, (y0, y1) in (("2021-24", (2021, 2024)), ("2015-24", (2015, 2024))):
            o["islem_" + kn] = islem_duzey(kol, D[kol], "KAPI", y0, y1)
        out["kollar"][kol] = o
    bekK = {"2021-24": bekle_dolar("KAPI", YILLAR[6:]), "2015-24": bekle_dolar("KAPI", YILLAR)}
    ustK = {kn: eski_tg["para"].get("KAPI KURA", {}).get("surekli", {}).get(kn, {}).get("ortanca") for kn in PEN}
    out["kapi_karsi"] = {"bekle": bekK, "ust_bant": ustK}
    print("KAPI: AYNI GRUBU BEKLEMEK 21-24 %.0f $ / 15-24 %.0f $ | UST BANTTA SAT 21-24 %s / 15-24 %s" % (bekK["2021-24"], bekK["2015-24"], ustK["2021-24"], ustK["2015-24"]))
    for kol in KOLLAR:
        o = out["kollar"][kol]
        for kn in PEN:
            o["suren_" + kn]["nostop_gecme"] = float((sim[(kol, kn)] > sim[("NOSTOP", kn)]).mean())
            o["suren_" + kn]["bekle_gecme"] = float((sim[(kol, kn)] > bekK[kn]).mean())
        s1 = o["suren_2021-24"]; s2 = o["suren_2015-24"]; i1 = o["islem_2021-24"]; i2 = o["islem_2015-24"]
        print("%-7s | 21-24 %5.0f [%5.0f; %5.0f] dd %4.1f%% nostopu gec %5.1f%% bekle gec %5.1f%% acik %3.0f eski %3.0f | 15-24 %5.0f [%5.0f; %5.0f] dd %4.1f%% nostopu gec %5.1f%% bekle gec %5.1f%% acik %3.0f eski %3.0f" % (
            kol, s1["ortanca"], s1["p5"], s1["p95"], 100 * s1["dd"], 100 * s1["nostop_gecme"], 100 * s1["bekle_gecme"], s1["acik_n"], s1["eski_n"],
            s2["ortanca"], s2["p5"], s2["p95"], 100 * s2["dd"], 100 * s2["nostop_gecme"], 100 * s2["bekle_gecme"], s2["acik_n"], s2["eski_n"]))
        for kn, i_ in (("21-24", i1), ("15-24", i2)):
            print("        islem %s n %5d | stop %4.1f%% (yanlis %4.1f / gec %4.1f / dogru %4.1f) | r ort %+5.1f%% ortanca %+5.1f%% | <=-20%% %4.1f%% | acik %4.1f%%" % (
                kn, i_["n"], 100 * i_["stop_pay"], 100 * np.nan_to_num(i_["yanlis"]), 100 * np.nan_to_num(i_["gec"]), 100 * np.nan_to_num(i_["dogru"]),
                100 * i_["r_ort"], 100 * i_["r_ortanca"], 100 * i_["r_alt20"], 100 * i_["acik_pay"]))
            print("              acik dahil (panel sonu kapanisi): r ort %+5.1f%% ortanca %+5.1f%% | <=-20%% %4.1f%%" % (
                100 * i_["r_ort_dahil"], 100 * i_["r_ortanca_dahil"], 100 * i_["r_alt20_dahil"]))
    # seçilen iki kol: beş grup, her yıl baştan, yan yana
    GR5 = ["TUM", "KAPI", "KALITE", "TEMEL", "ISARETLI"]
    out["kura_dizi"] = {"%s|%s" % (kol, kn): [float(v) for v in sim[(kol, kn)]] for kol in dict.fromkeys(secilen + ["NOSTOP"]) for kn in PEN}
    for kol in list(dict.fromkeys(secilen + ["NOSTOP"])):
        out["secilen"][kol] = {}
        for grup in GR5:
            gg = {}
            for kn in PEN:
                tt, s_ = suren(D[kol], grup, kn)
                ys = YILLAR if kn == "2015-24" else YILLAR[6:]
                ust = eski_tg["para"].get(grup + " KURA", {}).get("surekli", {}).get(kn, {})
                s_.update(bekle=bekle_dolar(grup, ys), ust_bant=ust.get("ortanca"), bekle_gecme=float((tt > bekle_dolar(grup, ys)).mean()))
                gg["suren_" + kn] = s_
            yb = yilbas(D[kol], grup)
            ustY = eski_tg["para"].get(grup + " KURA", {}).get("yil", {})
            gg["yil"] = {str(y): dict(**yb[y], bekle=bekle_yil(grup, y), ust_bant=(ustY.get(str(y), {}) or {}).get("ortanca")) for y in YILLAR}
            out["secilen"][kol][grup] = gg
            s1 = gg["suren_2021-24"]; s2 = gg["suren_2015-24"]
            print("\n== %s %s: SUREN 21-24 %.0f [%.0f; %.0f] dd %.1f%% | bekle %.0f | ust bant %s || 15-24 %.0f [%.0f; %.0f] dd %.1f%% | bekle %.0f | ust bant %s" % (
                kol, grup, s1["ortanca"], s1["p5"], s1["p95"], 100 * s1["dd"], s1["bekle"], s1["ust_bant"],
                s2["ortanca"], s2["p5"], s2["p95"], 100 * s2["dd"], s2["bekle"], s2["ust_bant"]))
            print("   her yil bastan: " + " ".join("%d:%.0f(bek %.0f)" % (y, gg["yil"][str(y)]["ortanca"], gg["yil"][str(y)]["bekle"]) for y in YILLAR))
    print("\nHER YIL BASTAN (KAPI; yil sonu ortanca $): yil | " + " | ".join(dict.fromkeys(secilen + ["NOSTOP"])) + " | bekle | ust bant")
    for y in YILLAR:
        gk_ = out["secilen"]
        print("   %d | " % y + " | ".join("%.0f" % gk_[k]["KAPI"]["yil"][str(y)]["ortanca"] for k in dict.fromkeys(secilen + ["NOSTOP"])) +
              " | %.0f | %s" % (gk_["NOSTOP"]["KAPI"]["yil"][str(y)]["bekle"], gk_["NOSTOP"]["KAPI"]["yil"][str(y)]["ust_bant"]))
    # NOSTOP sağlaması (hedef20 ile)
    h20k = eski_h20["para"].get("H20 KAPI", {})
    print("\nsaglama: NOSTOP KAPI suren 21-24 %.0f (hedef20 %.0f) | 2022 her yil bastan %.0f (hedef20 %.0f)" % (
        out["secilen"]["NOSTOP"]["KAPI"]["suren_2021-24"]["ortanca"], h20k.get("surekli", {}).get("2021-24", {}).get("ortanca", np.nan),
        out["secilen"]["NOSTOP"]["KAPI"]["yil"]["2022"]["ortanca"], h20k.get("yil", {}).get("2022", {}).get("ortanca", np.nan)))
    # RASTGELE GİRİŞ, AYNI ÇIKIŞ (KAPI; 5 çekim)
    uye = uye_kur(V)
    for kol in list(dict.fromkeys(secilen + ["NOSTOP"])):
        rng = np.random.default_rng(KONTROL_TOHUM)
        d = D[kol]
        z = d[d["KAPI"] & (d["gyil"] >= 2015) & (d["gyil"] <= 2024)]
        cache = {}
        sat = []
        for _ in range(KONTROL_CEKIM):
            for tt_ in z["t"].to_numpy():
                tt_ = int(tt_)
                if tt_ not in cache:
                    cache[tt_] = np.flatnonzero(uye["KAPI"][tt_] & ev[tt_] & gec[tt_ + 1] & ~sig[tt_] & np.isfinite(AO[tt_ + 1]))
                a = cache[tt_]
                if not len(a):
                    continue
                j = int(a[rng.integers(len(a))])
                u, x, r, nd, ac, sg = cikis(kol, c, j, tt_, tt_ + 1)
                sat.append((r, nd, ac))
        k = pd.DataFrame(sat, columns=["r", "neden", "acik"])
        kp = k[~k["acik"]]
        o = dict(n=int(len(k)), r_ort=float(kp["r"].mean()), r_ortanca=float(kp["r"].median()), stop_pay=float((k["neden"] == "stop").mean()),
                 acik_pay=float(k["acik"].mean()), r_alt20=float((kp["r"] <= -0.20).mean()))
        gi = islem_duzey(kol, d, "KAPI", 2015, 2024)
        out["kontrol"][kol] = {"rastgele": o, "kural": gi}
        print("\nRASTGELE GIRIS, AYNI CIKIS %s (KAPI 2015-24): n %d | r ort %+.1f%% ortanca %+.1f%% | stop %.1f%% | acik %.1f%% | <=-20%% %.1f%% || kural: r ort %+.1f%% ortanca %+.1f%% stop %.1f%%" % (
            kol, o["n"], 100 * o["r_ort"], 100 * o["r_ortanca"], 100 * o["stop_pay"], 100 * o["acik_pay"], 100 * o["r_alt20"],
            100 * gi["r_ort"], 100 * gi["r_ortanca"], 100 * gi["stop_pay"]))
    # DUYARLILIK
    for kol in secilen:
        for ad in ("once_hedef", "tam_hedef"):
            if ad == "once_hedef":
                dd_ = makine(kol, c, sig, LA, rbas, rson, once_hedef=True)
                dd_ = etiketle(V, dd_[~x3_maske(V, dd_)].reset_index(drop=True))
            else:
                dd_ = D[kol].copy()
                dd_["r"] = np.where(dd_["neden"] == "hedef", H, dd_["r"])
            o = {}
            for kn in PEN:
                tt, s_ = suren(dd_, "KAPI", kn)
                o[kn] = s_
            out["duyarlilik"]["%s|%s" % (kol, ad)] = o
            print("DUYARLILIK %s %s: 21-24 %.0f [%.0f; %.0f] dd %.1f%% | 15-24 %.0f [%.0f; %.0f] dd %.1f%%" % (
                kol, ad, o["2021-24"]["ortanca"], o["2021-24"]["p5"], o["2021-24"]["p95"], 100 * o["2021-24"]["dd"],
                o["2015-24"]["ortanca"], o["2015-24"]["p5"], o["2015-24"]["p95"], 100 * o["2015-24"]["dd"]))
    # ERKEN UYARI (NOSTOP; KAPI ve TUM; giriş 2015-24)
    dn = D["NOSTOP"]
    for grup in ("KAPI", "TUM"):
        z = dn[dn[grup] & (dn["gyil"] >= 2015) & (dn["gyil"] <= 2024)]
        g = z["g"].to_numpy(); j = z["j"].to_numpy(); ac = z["acik"].to_numpy(bool)
        u = np.where(ac, 10 ** 9, z["u"].to_numpy())
        for L_ in (10, 20):
            m = (g + L_ <= son) & (u > g + L_)
            kag = np.full(len(z), np.nan)
            kag[m] = ACf[g[m] + L_, j[m]] / AO[g[m], j[m]] - 1.0
            satir = []
            for lo, hi, ad in DILIMLER:
                mm = m & (kag > lo) & (kag <= hi) if np.isfinite(lo) else m & (kag <= hi)
                if not np.isfinite(hi):
                    mm = m & (kag > lo)
                uf = mm & (g + L_ + 250 <= son)
                varan = float(((u[uf] <= g[uf] + L_ + 250)).mean()) if uf.any() else np.nan
                hic = float(ac[mm].mean()) if mm.any() else np.nan
                satir.append(dict(dilim=ad, n=int(mm.sum()), varan250=varan, n_ufuk=int(uf.sum()), hic=hic))
            out["erken"]["%s|%d" % (grup, L_)] = satir
            print("ERKEN UYARI %s +%d satir: " % (grup, L_) + " | ".join("%s n %d 250'de varan %.0f%% hic %.0f%%" % (s["dilim"], s["n"], 100 * np.nan_to_num(s["varan250"]), 100 * np.nan_to_num(s["hic"])) for s in satir))
    # KARAR (yalnız iki seçilen kol; KAPI; süren 2021-24)
    ns_dd = out["kollar"]["NOSTOP"]["suren_2021-24"]["dd"]
    ns_22 = out["secilen"]["NOSTOP"]["KAPI"]["yil"]["2022"]["ortanca"]
    bek = bekle_dolar("KAPI", YILLAR[6:])
    for kol in secilen:
        if kol == "NOSTOP":
            out["karar"][kol] = "EĞİTİMDE HİÇBİR STOP STOPSUZU GEÇMEDİ"
            print("KARAR %s: %s" % (kol, out["karar"][kol])); continue
        a_ = float((sim[(kol, "2021-24")] > sim[("NOSTOP", "2021-24")]).mean()) >= 0.90
        b_ = float((sim[(kol, "2021-24")] > bek).mean()) >= 0.90
        c_ = (out["kollar"][kol]["suren_2021-24"]["dd"] < ns_dd) and (out["secilen"][kol]["KAPI"]["yil"]["2022"]["ortanca"] > ns_22)
        if a_ and b_:
            et = "ADAY (ileri test gerekir)"
        elif a_ and c_:
            et = "STOP İYİLEŞTİRİYOR VE KORUYOR; BEKLEMEYİ GEÇMİYOR (kullanılabilir değil)"
        elif a_:
            et = "STOP PARAYI ARTIRIYOR, KORUMUYOR; BEKLEMEYİ GEÇMİYOR"
        elif c_:
            et = "DÜŞÜŞÜ AZALTIYOR, PARAYI ARTIRMIYOR"
        else:
            et = "STOP İYİLEŞTİRMİYOR"
        out["karar"][kol] = dict(a=bool(a_), b=bool(b_), c=bool(c_), etiket=et, bekle=bek, nostop_dd=ns_dd, nostop_2022=ns_22)
        print("KARAR %s: a %s b %s c %s -> %s" % (kol, "E" if a_ else "H", "E" if b_ else "H", "E" if c_ else "H", et))
    out["mekanik"] = {"test": t, "nostop_h20": m1}
    with open(SONUC, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    print("yazildi:", SONUC, "| %.0f sn" % (time.time() - t0))
    return 0


def _ana(argv) -> int:
    if len(argv) < 2 or argv[1] not in ("test", "egitim", "sinama"):
        print("kullanim: hedef_stop.py test | egitim | sinama"); return 1
    if argv[1] == "test":
        return 0 if cmd_test()["tamam"] else 2
    if argv[1] == "egitim":
        return cmd_egitim()
    return cmd_sinama()


if __name__ == "__main__":
    sys.exit(_ana(sys.argv))
