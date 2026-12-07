# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin4.py - KÜÇÜK MUM "ZEMİN" v4, A AŞAMASI: etiketli bölgelerde YÜZDE ve DÜŞÜŞ ölçüleri (betimleme) - 7 Aralık 2026

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_IS_TANIMI_2026-12-07.md (afc0896), §3.
Ön kayıt (kontrol listesi): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_KONTROL.md (`olc`tan önce IZ_KARNE.ik_kontrol_kapisi).
Kapı önerme, eşik arama, getiri / sonrası ölçümü YOK. Mevcut modüller (kucuk_mum_zemin3 vb.) yalnız içe aktarılır, DEĞİŞTİRİLMEZ.

Bölge kümeleri: E1 Cemal'in adlı v3 işaretleri; E2 kör set (anahtar + aday anahtarı; rastgele kol ayrı); E3 TEHOL Bollinger işaretleri
+ Cemal'in TEHOL 2024 / 2026 kutuları + BINBN; E4 ABD ölçülen nüfus (zemin_sonra_abd, G olayı; pencere ilk .. tarih); E5 ana modelin
ABD göz örneği (24; levha anahtarıyla).
Ölçüler (her bölge; yalnız son muma kadarki veri; bölgenin periyodunda, haftalıkta AYRICA aynı aralığın günlük mumlarıyla):
  P1 (H-L)/C ortancası; P2 |C-O|/O ortancası; P3 gövde <= %1 payı; P4 gövde <= %0,5 payı; P5 = P1 / önceki 250 (haftalık 104) mumun
  (H-L)/C ortancası; P6 = P1 / önceki 20 mumun; F5, F6 aynı oranlar fiyat birimiyle (H-L).
  D1 son gün itibarıyla 63 işlem günü değişim (günlük); D1b ilk gün itibarıyla önceki 63 gün; D2 son üçte bir / ilk üçte bir kapanış
  ortancası - 1; D3 ikinci yarı gövde dibi / ilk yarı gövde dibi; D3f aynı oran fitilden; D4 en düşük kapanışın yeri (0 ilk, 1 son);
  D5 son kapanış / önceki 250 (haftalık 104) mumun en yüksek kapanışı - 1; N mum sayısı; K küçük mum sayısı (v3; yoksa boş).

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çıktılar KM_SCR/zemin4/ ve repoda KUCUK_MUM_ZEMIN_V4_OLCUM_2026-12-07.md):
  python arastirma_cikti/oneri/kucuk_mum_zemin4.py test | olc
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_Z4 = {k: id(v) for k, v in globals().items()}

try:
    _Z4_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _Z4_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin4.py"))
Z4_KLASOR = os.path.dirname(_Z4_DOSYA)
Z4_KOK = os.path.dirname(os.path.dirname(Z4_KLASOR))
for _p in (Z4_KOK, Z4_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin3 as Z3          # noqa: E402  (DEĞİŞTİRİLMEZ; seri hazırlığı + v3 tarama aynen)
Z3.log_z3.disabled = True
ZM = Z3.ZM
ZM.log_zm.disabled = True

Z4_SURUM = "kucuk_mum_zemin4 A 1.0 (2026-12-07)"
Z4_ETIKET = "2026-12-07"
Z4_DIR = os.path.join(ZM.ZM_SCR, "zemin4")
os.makedirs(Z4_DIR, exist_ok=True)
Z4_ONKAYIT = os.path.join(Z4_KLASOR, "KUCUK_MUM_ZEMIN_V4_KONTROL.md")
Z4_RAPOR = os.path.join(Z4_KLASOR, f"KUCUK_MUM_ZEMIN_V4_OLCUM_{Z4_ETIKET}.md")
Z4_CSV = os.path.join(Z4_DIR, "olc_bolgeler.csv")                    # satır verisi (repoya KONMAZ)
Z4_OZET = os.path.join(Z4_DIR, "olc_ozet.json")
Z4_TEST = os.path.join(Z4_DIR, "zemin4_test.json")
Z4_GUNLUK = os.path.join(Z4_DIR, "komut_gunlugu_zemin4.json")
Z4_ORNEK = ZM.ZM_ORNEK
Z4_CEMAL_BOLGE = ZM.ZM_CEMAL_BOLGE
Z4_KOR_ANAHTAR = os.path.join(Z4_KLASOR, "kucuk_mum_zemin_kor_anahtar_2026-12-07.json")
Z4_KOR_ADAY = os.path.join(Z4_KLASOR, "kucuk_mum_zemin_kor_aday_anahtar_2026-12-07.json")
Z4_ABD_OLAY = os.path.join(Z4_KLASOR, "zemin_sonra_abd", "zemin_sonra_abd_olaylar.csv.gz")
Z4_ABD_GOZ = os.path.join(Z4_KLASOR, "zemin_sonra_abd_goz_2026-12-07.json")
Z4_ABD_LEVHA = os.path.join(Z4_KLASOR, "zemin_sonra_abd", "zemin_sonra_abd_levha_anahtar.json")
Z4_ABD_FIYAT = os.path.join(ZM.ZM_SCR, "zemin_sonra_abd", "fiyat_2013.pkl")
Z4_KOR_FIYAT = os.path.join(ZM.ZM_SCR, "zemin_kor", "fiyat_zemin_kor.pkl")
Z4_TARA_FIYAT = os.path.join(ZM.ZM_SCR, "zemin_tara", "fiyat.pkl")     # BINBN (bütün BIST, 2023-06'dan)
Z4_E: Dict[str, Any] = {"once_g": 250, "once_h": 104, "yakin": 20, "once_min": 20, "d1_n": 63, "govde1": 0.01, "govde05": 0.005,
                        "dusen": -0.20, "boot_B": 2000, "tohum": 20261207, "abd_kesim": "2026-08-31", "e4_g": 1308, "e4_h": 948,
                        "kesme_ornek": 40}
Z4_OLCULER = ["P1", "P2", "P3", "P4", "P5", "P6", "F5", "F6", "D1", "D1b", "D2", "D3", "D3f", "D4", "D5", "N", "K"]
Z4_T4_OLCULER = ["P1", "P2", "P3", "P4", "P5", "P6", "F5", "F6", "D1", "D1b", "D2", "D3", "D3f", "D4", "D5"]
Z4_YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", ".claude",
            "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json",
            "arastirma_cikti/oneri/kucuk_mum_devralma.csv"]
Z4_HATA: List[str] = []

log_z4 = logging.getLogger("kucuk_mum_zemin4")
if not log_z4.handlers:
    log_z4.setLevel(logging.INFO)
    log_z4.propagate = False
    _fmt_z4 = logging.Formatter("%(asctime)s %(levelname)s zemin4: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(Z4_DIR, "zemin4.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_z4)
        log_z4.addHandler(_h)


class Z4Hata(RuntimeError):
    def __init__(self, msg: str, kod: int = 2):
        super().__init__(msg)
        self.kod = kod


def _z4_json(yol: str, veri: Any) -> None:
    ZM._zm_json(yol, veri)


def _z4_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(Z4_GUNLUK, encoding="utf-8")) if os.path.exists(Z4_GUNLUK) else []
    except Exception:  # noqa: BLE001
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    _z4_json(Z4_GUNLUK, G)


def z4_git_yasak() -> List[str]:
    """Yasak dosyalar + mevcut kucuk_mum_*.py modülleri değişmiş mi (git status)."""
    r = subprocess.run(["git", "status", "--porcelain", "--"] + Z4_YASAK, cwd=Z4_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=Z4_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if x.startswith(" M") or x.startswith("M") or x.startswith(" D") or x.startswith("D")]
    return sorted(set(deg))


# ============================================================ 1) SERİ (kesik) + ÖLÇÜ
def z4_cuma(t: Any) -> pd.Timestamp:
    """Tarihin W-FRI haftasının Cuma'sı (haftalık mumun dizin tarihi)."""
    return pd.Timestamp(t).to_period("W-FRI").end_time.normalize()


def z4_kesik_seri(d_raw: pd.DataFrame, kes: pd.Timestamp, tehol: bool) -> Dict[str, pd.DataFrame]:
    """K2: ham günlük veri `kes` gününde FİZİKSEL kesilir, sonra v3 ile AYNI hazırlık (Z3.z3_hazirla + Z3.z3_seriler)."""
    d = d_raw[d_raw.index <= kes].sort_index()
    d = d[~d.index.duplicated(keep="last")]
    if len(d) == 0:
        raise Z4Hata(f"kesme sonrası veri yok ({kes.date()})")
    dd, _ = Z3.z3_hazirla(d, tehol)
    V = Z3.z3_seriler(dd)
    for per in ("gunluk", "haftalik"):
        if len(V[per]) and V[per].index[-1] > kes + pd.Timedelta(days=6):
            raise Z4Hata("kesik seride kesimden sonra mum var")
    return V


def z4_pencere(x: pd.DataFrame, per: str, ilk: Any, son: Any) -> Tuple[Optional[int], Optional[int]]:
    """Bölgenin [s, e] dizinleri (v3'ün _zm_maske kuralıyla: haftalıkta hafta Cuma'sı >= ilk ve Cuma - 6 gün <= son)."""
    m = ZM._zm_maske(x.index, per, str(pd.Timestamp(ilk).date()), str(pd.Timestamp(son).date()))
    ii = np.flatnonzero(m)
    if len(ii) == 0:
        return None, None
    return int(ii[0]), int(ii[-1])


def _z4_oran(a: float, b: float) -> float:
    return float(a / b) if np.isfinite(a) and np.isfinite(b) and b > 0 else np.nan


def z4_olc(x: pd.DataFrame, s: int, e: int, per: str, g: pd.DataFrame) -> Dict[str, Any]:
    """Bir bölgenin ölçüleri. x: bölgenin periyodundaki geçerli seri (son mumda kesik); [s, e] bölge; g: aynı kesik günlük seri."""
    E = Z4_E
    if e != len(x) - 1:
        raise Z4Hata("ölçü: bölgenin son mumu kesik serinin son mumu değil (K2)")
    O = x["Open"].to_numpy(float)
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    C = x["Close"].to_numpy(float)
    rng = H - L
    yb = rng / C
    gv = np.abs(C - O) / O
    n = e - s + 1
    P1 = float(np.median(yb[s:e + 1]))
    on = E["once_g"] if per == "gunluk" else E["once_h"]
    a0 = max(0, s - on)
    once_n = s - a0
    P5 = F5 = D5 = np.nan
    if once_n >= E["once_min"]:
        P5 = _z4_oran(P1, float(np.median(yb[a0:s])))
        F5 = _z4_oran(float(np.median(rng[s:e + 1])), float(np.median(rng[a0:s])))
        D5 = _z4_oran(C[e], float(np.max(C[a0:s]))) - 1
    P6 = F6 = np.nan
    if s >= E["yakin"]:
        P6 = _z4_oran(P1, float(np.median(yb[s - E["yakin"]:s])))
        F6 = _z4_oran(float(np.median(rng[s:e + 1])), float(np.median(rng[s - E["yakin"]:s])))
    u = max(1, n // 3)
    D2 = _z4_oran(float(np.median(C[e - u + 1:e + 1])), float(np.median(C[s:s + u]))) - 1
    y = n // 2
    if y >= 1:
        gd = np.minimum(O, C)
        D3 = _z4_oran(float(gd[s + y:e + 1].min()), float(gd[s:s + y].min()))
        D3f = _z4_oran(float(L[s + y:e + 1].min()), float(L[s:s + y].min()))
    else:
        D3 = D3f = np.nan
    D4 = float(int(np.argmin(C[s:e + 1])) / (n - 1)) if n > 1 else np.nan
    # günlük seriden D1 / D1b
    gi = g.index
    gC = g["Close"].to_numpy(float)
    if per == "gunluk":
        g_son, g_ilk = x.index[e], x.index[s]
    else:
        g_son = x.index[e]
        ilkler = gi[gi > x.index[s] - pd.Timedelta(days=7)]
        g_ilk = ilkler[0] if len(ilkler) else None
    j = int(np.searchsorted(gi.to_numpy(), np.datetime64(g_son), side="right")) - 1
    D1 = _z4_oran(gC[j], gC[j - E["d1_n"]]) - 1 if j >= E["d1_n"] else np.nan
    D1b = np.nan
    if g_ilk is not None:
        i = int(gi.get_loc(g_ilk))
        D1b = _z4_oran(gC[i], gC[i - E["d1_n"]]) - 1 if i >= E["d1_n"] else np.nan
    return {"P1": P1, "P2": float(np.median(gv[s:e + 1])), "P3": float(np.mean(gv[s:e + 1] <= E["govde1"])),
            "P4": float(np.mean(gv[s:e + 1] <= E["govde05"])), "P5": P5, "P6": P6, "F5": F5, "F6": F6,
            "D1": D1, "D1b": D1b, "D2": D2, "D3": D3, "D3f": D3f, "D4": D4, "D5": D5, "N": n, "once_n": once_n,
            "bas": str(x.index[s].date()), "bit": str(x.index[e].date())}


def z4_bolge(d_raw: pd.DataFrame, tehol: bool, per: str, ilk: Any, son: Any) -> List[Dict[str, Any]]:
    """Bir bölge -> bir ya da iki ölçü satırı (haftalıkta ayrıca aynı aralığın günlük mumları: olcu_per = 'gunluk_h')."""
    son_t = pd.Timestamp(son)
    kes = z4_cuma(son_t) if per == "haftalik" else son_t
    V = z4_kesik_seri(d_raw, kes, tehol)
    x = V[per]
    s, e = z4_pencere(x, per, ilk, son)
    if s is None:
        return [{"olcu_per": per, "veri": "veri yok"}]
    if e != len(x) - 1:
        raise Z4Hata(f"bölge sonu kesik serinin sonu değil ({per} {son})")
    out = [{"olcu_per": per, "veri": "var", **z4_olc(x, s, e, per, V["gunluk"])}]
    if per == "haftalik":
        g = V["gunluk"]
        a = x.index[s] - pd.Timedelta(days=7)
        ii = np.flatnonzero((g.index > a) & (g.index <= x.index[e]))
        if len(ii) == 0:
            out.append({"olcu_per": "gunluk_h", "veri": "veri yok"})
        else:
            gg = g.iloc[:int(ii[-1]) + 1]
            out.append({"olcu_per": "gunluk_h", "veri": "var", **z4_olc(gg, int(ii[0]), int(ii[-1]), "gunluk", gg)})
    return out


# ============================================================ 2) YAPAY TEST (elle hesaplanmış beklenti)
def z4_test() -> Dict[str, Any]:
    """Sabit 300 mum (C 100, H-L 4, gövde 0) + 30 mum bölge (C 100 -> 70,  her mumda O = C x 1,01 -> gövde %0,99..; H-L 1) yapay seri.
    Beklentiler tanımdan elle yazıldı (sonuçtan değil)."""
    idx = pd.bdate_range("2000-01-03", periods=330)
    C = np.r_[np.full(300, 100.0), np.linspace(100.0, 71.0, 30)]
    O = np.r_[np.full(300, 100.0), C[300:] * 1.004]        # gövde |C-O|/O = 0,004 / 1,004 = 0,003984 (<= %0,5)
    A = np.r_[np.full(300, 4.0), np.full(30, 1.0)]
    Hh = np.maximum(O, C) + A / 2 - np.abs(O - C) / 2
    Ll = Hh - A
    d = pd.DataFrame({"Open": O, "High": Hh, "Low": Ll, "Close": C, "Adj Close": C, "Volume": 1.0}, index=idx)
    R = z4_bolge(d, False, "gunluk", idx[300], idx[329])[0]
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, v: Any) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bulunan": v})
    yb = 1.0 / C[300:]
    ekle("N = 30", R["N"] == 30, R["N"])
    ekle("P1 = ortanca(1 / C) bölgede", abs(R["P1"] - float(np.median(yb))) < 1e-12, R["P1"])
    ekle("P2 = 0,004 / 1,004", abs(R["P2"] - 0.004 / 1.004) < 1e-12, R["P2"])
    ekle("P3 = P4 = 1", R["P3"] == 1.0 and R["P4"] == 1.0, (R["P3"], R["P4"]))
    ekle("P5 = P1 / 0,04 (önceki 250 mum H-L / C = 4 / 100)", abs(R["P5"] - R["P1"] / 0.04) < 1e-12, R["P5"])
    ekle("P6 = P1 / 0,04", abs(R["P6"] - R["P1"] / 0.04) < 1e-12, R["P6"])
    ekle("F5 = F6 = 1 / 4", abs(R["F5"] - 0.25) < 1e-12 and abs(R["F6"] - 0.25) < 1e-12, (R["F5"], R["F6"]))
    ekle("D1 = 71 / C[266] - 1 = 71 / 100 - 1", abs(R["D1"] - (-0.29)) < 1e-12, R["D1"])
    ekle("D1b = 100 / 100 - 1 = 0", abs(R["D1b"]) < 1e-12, R["D1b"])
    u = 10
    ekle("D2 = ortanca(son 10) / ortanca(ilk 10) - 1", abs(R["D2"] - (np.median(C[320:330]) / np.median(C[300:310]) - 1)) < 1e-12, R["D2"])
    ekle("D3 = min(C ikinci yarı) / min(C ilk yarı)", abs(R["D3"] - C[329] / C[314]) < 1e-12, R["D3"])
    ekle("D4 = 1 (en düşük kapanış son mumda)", R["D4"] == 1.0, R["D4"])
    ekle("D5 = 71 / 100 - 1", abs(R["D5"] - (-0.29)) < 1e-12, R["D5"])
    _ = u
    # haftalık: aynı serinin haftalık bölgesi + günlük ikizi
    Rw = z4_bolge(d, False, "haftalik", idx[300], idx[329])
    ekle("haftalık iki satır (haftalik + gunluk_h) ve günlük ikizinin N'i 30'a eşit ya da kısmi hafta kadar fazla",
         len(Rw) == 2 and Rw[1]["olcu_per"] == "gunluk_h" and 30 <= Rw[1]["N"] <= 34, [(r["olcu_per"], r.get("N")) for r in Rw])
    # K2: kesme sonrası mum yok; bölgeden sonra eklenen veri ölçüyü değiştirmez
    d2 = pd.concat([d, pd.DataFrame({"Open": 50.0, "High": 200.0, "Low": 10.0, "Close": 50.0, "Adj Close": 50.0, "Volume": 1.0},
                                    index=pd.bdate_range(idx[-1] + pd.Timedelta(days=1), periods=50))])
    R2 = z4_bolge(d2, False, "gunluk", idx[300], idx[329])[0]
    ekle("K2: sonradan eklenen 50 uç mum ölçüleri değiştirmez", all((R2[k] == R[k]) or (np.isnan(R2[k]) and np.isnan(R[k]))
                                                                    for k in Z4_OLCULER if k != "K"), "aynı")
    T = {"surum": Z4_SURUM, "kod_sha": ZM._zm_sha(_Z4_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(b["gecti"] for b in bek), "beklenti": bek}
    _z4_json(Z4_TEST, T)
    for b in bek:
        log_z4.info("test %s: %s", "GEÇTİ" if b["gecti"] else "KALDI", b["ad"])
    if not T["gecti"]:
        raise Z4Hata("yapay test tutmadı (bkz. zemin4_test.json)", 3)
    return T


# ============================================================ 3) BÖLGE KÜMELERİ
def _z4_ornek() -> Dict[str, Any]:
    return json.load(open(Z4_ORNEK, encoding="utf-8"))


def _z4_bist_veri() -> Dict[str, Tuple[pd.DataFrame, bool]]:
    """BIST ham fiyatları (v3 ile aynı kaynaklar): TEHOL fiyat_uzun (bb_duzelt), v3 yeni 6 + önceki 6, kör set 60, BINBN (zemin_tara)."""
    V: Dict[str, Tuple[pd.DataFrame, bool]] = {}
    F = pd.read_pickle(ZM.ZM_FIYAT_TEHOL)
    V["TEHOL"] = (F["veri"]["TEHOL"], True)
    for yol in (Z3.Z3_YENI_FIYAT, Z3.Z3_ONCEKI_FIYAT, Z4_KOR_FIYAT):
        X = pd.read_pickle(yol)
        for s, d in X["veri"].items():
            if s not in V:
                V[s] = (d, False)
    X = pd.read_pickle(Z4_TARA_FIYAT)
    if "BINBN" in X["veri"]:
        V["BINBN"] = (X["veri"]["BINBN"], False)
    del X
    return V


def z4_kumeler() -> List[Dict[str, Any]]:
    """E1, E2, E3 bölge listesi (etiketli); E4 / E5 ayrı."""
    J = _z4_ornek()
    out: List[Dict[str, Any]] = []
    for p in J["cemal_zemin_v3_2026_12_07"]["sayfalar"]:
        et = {"✓": "OK", "✗": "RED", "KARMA": "KARMA"}.get(p["cemal"], "ISARETSIZ")
        out.append({"kume": "E1", "kimlik": p["sayfa"], "hisse": p["hisse"], "periyot": p["periyot"], "ilk": p["ilk"], "son": p["son"],
                    "etiket": et, "kol": "", "kor": False, "goz": p.get("ana_model_on_etiket", "")})
    K = J["cemal_zemin_kor_2026_12_07"]
    isaret = {str(p["sayfa"]): p["cemal"] for p in K["sayfalar"]}
    d2 = K.get("duzeltme2_2026_12_07", {}).get("yanit", {})
    for k, v in d2.items():                       # 22. ve 24. sayfa son hükmü
        if "✓" in v:
            isaret[str(k)] = "✓"
        elif "✗" in v:
            isaret[str(k)] = "✗"
    A = json.load(open(Z4_KOR_ANAHTAR, encoding="utf-8"))["sayfa"]
    B = json.load(open(Z4_KOR_ADAY, encoding="utf-8"))["aday"]
    for sayfa, a in A.items():
        b = B.get(a["ano"], {})
        if b and (b.get("hisse"), b.get("periyot"), b.get("ilk"), b.get("son")) != (a["hisse"], a["periyot"], a["ilk"], a["son"]):
            raise Z4Hata(f"kör anahtar ile aday anahtarı uyuşmuyor (sayfa {sayfa})")
        c = isaret.get(str(sayfa))
        out.append({"kume": "E2", "kimlik": f"K{int(sayfa):02d}", "hisse": a["hisse"], "periyot": a["periyot"], "ilk": a["ilk"], "son": a["son"],
                    "etiket": {"✓": "OK", "✗": "RED"}.get(c, "ISARETSIZ"), "kol": a["kol"], "kor": True, "goz": a.get("goz", ""),
                    "K_kaynak": b.get("k")})
    for o in J["cemal_bollinger_2026_12_07"]["isaretler"]:
        et = {"OLUMLU": "OK", "OLUMSUZ": "RED", "KARMA": "KARMA"}.get(o["karar"], "SILKELEME" if o["karar"].startswith("SILKELEME") else "?")
        kim = "TEHOL_2026_KUTU" if o["no"].startswith("SENIN_KUTUN_2") else o["no"]
        out.append({"kume": "E3", "kimlik": kim, "hisse": "TEHOL", "periyot": o["periyot"], "ilk": o["ilk"], "son": o["son"], "etiket": et,
                    "kol": "", "kor": False, "goz": o.get("ana_model_on_etiket", "")})
    CB = json.load(open(Z4_CEMAL_BOLGE, encoding="utf-8"))["bolgeler"]
    for b in CB:
        per = "gunluk" if b["periyot"] == "1D" else "haftalik"
        kim = "TEHOL_2024_KUTU" if b["kimlik"] == "B02" else f"{b['hisse']}_{b['kimlik']}"
        out.append({"kume": "E3", "kimlik": kim, "hisse": b["hisse"], "periyot": per, "ilk": b["ilk_mum"], "son": b["son_mum"],
                    "etiket": "OK" if b["sinif"] == "col" else "RED", "kol": "", "kor": False, "goz": ""})
    return out


def z4_e4() -> pd.DataFrame:
    D = pd.read_csv(Z4_ABD_OLAY)
    m = ((D["tur"] == "G") & D["periyot"].isin(["gunluk", "haftalik"]) & D["likit"].astype(bool) & D["ufuk_var"].astype(bool)
         & ~D["bayrak"].astype(bool) & ~D["devralma"].astype(bool) & ~D["tekil_atildi"].astype(bool) & D["sira_P1"].notna())
    X = D[m].copy()
    say = X["periyot"].value_counts().to_dict()
    if say.get("gunluk") != Z4_E["e4_g"] or say.get("haftalik") != Z4_E["e4_h"]:
        raise Z4Hata(f"E4 sayıları tutmuyor: {say} (beklenen {Z4_E['e4_g']} / {Z4_E['e4_h']}); DUR", 4)
    return X.reset_index(drop=True)


def z4_e5() -> List[Dict[str, Any]]:
    """Göz dosyası (commit 3918139) + levha anahtarı (göz etiketinden sonra açılabilir; Ç358'de açıldı)."""
    G = json.load(open(Z4_ABD_GOZ, encoding="utf-8"))["yargi"]
    L = {x["L"]: x for x in json.load(open(Z4_ABD_LEVHA, encoding="utf-8"))["levha"]}
    out = []
    for k, v in G.items():
        x = L[k]
        out.append({"kume": "E5", "kimlik": k, "hisse": x["hisse"], "periyot": x["periyot"], "ilk": x["bolge_ilk"], "son": x["olay_tarih"],
                    "etiket": v["etiket"], "kol": "", "kor": True, "goz": v["etiket"], "K_kaynak": x.get("k"), "n_kaynak": x.get("n")})
    return out


# ============================================================ 4) T5: v3 YENİDEN BULMA (E1)
def z4_v3_yeniden() -> List[Dict[str, Any]]:
    A = Z3.z3_hepsi()
    J = _z4_ornek()["cemal_zemin_v3_2026_12_07"]["sayfalar"]
    out = []
    for p in J:
        H = A.get(p["hisse"])
        if H is None:
            out.append({"sayfa": p["sayfa"], "bulundu": False, "neden": "hisse yok"})
            continue
        bul = [r for r in H["tara"][p["periyot"]]["bolge"] if r["gecerli"] and str(r["ilk"].date()) == p["ilk"] and str(r["son"].date()) == p["son"]]
        out.append({"sayfa": p["sayfa"], "hisse": p["hisse"], "periyot": p["periyot"], "bulundu": bool(bul),
                    "n": int(bul[0]["n"]) if bul else None, "k": int(bul[0]["k"]) if bul else None})
    return out


# ============================================================ 5) İSTATİSTİK
def z4_dagilim(v: np.ndarray) -> Dict[str, Any]:
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return {"n": 0}
    q = np.quantile(v, [0, 0.25, 0.5, 0.75, 1.0])
    return {"n": int(len(v)), "min": float(q[0]), "q1": float(q[1]), "med": float(q[2]), "q3": float(q[3]), "max": float(q[4])}


def z4_auc(a: np.ndarray, b: np.ndarray) -> float:
    """P(✓ > ✗) + 0,5 x P(eşit)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    if len(a) == 0 or len(b) == 0:
        return np.nan
    gt = (a[:, None] > b[None, :]).mean()
    eq = (a[:, None] == b[None, :]).mean()
    return float(gt + 0.5 * eq)


def z4_auc_ci(a: np.ndarray, b: np.ndarray, B: int, tohum: int) -> Tuple[float, float, float]:
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    b = np.asarray(b, float)
    b = b[np.isfinite(b)]
    if len(a) < 2 or len(b) < 2:
        return z4_auc(a, b), np.nan, np.nan
    rng = np.random.default_rng(tohum)
    v = np.empty(B)
    for i in range(B):
        v[i] = z4_auc(a[rng.integers(0, len(a), len(a))], b[rng.integers(0, len(b), len(b))])
    return z4_auc(a, b), float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))


def z4_sinirlar(ok: np.ndarray) -> Dict[str, Tuple[float, int]]:
    """✓ dağılımından mekanik dört tek yönlü sınır: alt_tam (>= en küçük), alt_90, ust_tam (<= en büyük), ust_90.
    %90: en az tavan(0,9 x n) ✓ geçecek şekilde sıralı değer. Dönüş: sınır, geçen ✓ sayısı."""
    v = np.sort(np.asarray(ok, float)[np.isfinite(ok)])
    n = len(v)
    if n == 0:
        return {}
    k = int(np.ceil(0.9 * n))
    alt90 = float(v[n - k])
    ust90 = float(v[k - 1])
    return {"alt_tam": (float(v[0]), n), "alt_90": (alt90, int((v >= alt90).sum())),
            "ust_tam": (float(v[-1]), n), "ust_90": (ust90, int((v <= ust90).sum()))}


def _z4_gecer(x: np.ndarray, yon: str, s: float) -> np.ndarray:
    return (x >= s) if yon.startswith("alt") else (x <= s)


# ============================================================ 6) OLC
def z4_olc_kos() -> Dict[str, Any]:
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(Z4_ONKAYIT)
    if not os.path.exists(Z4_TEST):
        raise Z4Hata("önce `test`")
    T = json.load(open(Z4_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != ZM._zm_sha(_Z4_DOSYA):
        raise Z4Hata("yapay test geçmedi ya da kod testten sonra değişti: önce `test`")
    t0 = time.time()
    yasak0 = z4_git_yasak()
    E = Z4_E
    # ---------------- BIST (E1 - E3)
    BV = _z4_bist_veri()
    kume = z4_kumeler()
    v3 = z4_v3_yeniden()
    v3k = {r["sayfa"]: r for r in v3}
    satir: List[Dict[str, Any]] = []
    for b in kume:
        if b["hisse"] not in BV:
            satir.append({**b, "olcu_per": b["periyot"], "veri": "veri yok"})
            log_z4.warning("veri yok: %s %s", b["kume"], b["kimlik"])
            continue
        d, teh = BV[b["hisse"]]
        for r in z4_bolge(d, teh, b["periyot"], b["ilk"], b["son"]):
            K = np.nan
            if r["olcu_per"] == b["periyot"]:
                if b["kume"] == "E1" and v3k.get(b["kimlik"], {}).get("k") is not None:
                    K = v3k[b["kimlik"]]["k"]
                elif b["kume"] == "E2" and b.get("K_kaynak") is not None:
                    K = b["K_kaynak"]
            satir.append({**{k: v for k, v in b.items() if k != "K_kaynak"}, **r, "K": K})
    log_z4.info("BIST etiketli bölge: %d satır (%.0f sn)", len(satir), time.time() - t0)
    # ---------------- ABD (E4, E5)
    E4 = z4_e4()
    E5 = z4_e5()
    F = pd.read_pickle(Z4_ABD_FIYAT)
    kesim = pd.Timestamp(E["abd_kesim"])
    abd: List[Dict[str, Any]] = []
    n_uyusmaz = 0
    for i, o in E4.iterrows():
        d = F["veri"].get(o["hisse"])
        base = {"kume": "E4", "kimlik": f"A{i:04d}", "hisse": o["hisse"], "periyot": o["periyot"], "ilk": o["ilk"], "son": o["tarih"],
                "etiket": "", "kol": "", "kor": True, "goz": ""}
        if d is None:
            abd.append({**base, "olcu_per": o["periyot"], "veri": "veri yok"})
            continue
        d = d[d.index <= kesim]
        for r in z4_bolge(d, False, o["periyot"], o["ilk"], o["tarih"]):
            if r["olcu_per"] == o["periyot"] and r.get("veri") == "var" and int(r["N"]) != int(o["n"]):
                n_uyusmaz += 1
            abd.append({**base, **r, "K": float(o["k"]) if r["olcu_per"] == o["periyot"] else np.nan})
        if (i + 1) % 400 == 0:
            log_z4.info("E4 %d / %d (%.0f sn)", i + 1, len(E4), time.time() - t0)
    for b in E5:
        d = F["veri"].get(b["hisse"])
        if d is None:
            abd.append({**b, "olcu_per": b["periyot"], "veri": "veri yok"})
            continue
        d = d[d.index <= kesim]
        for r in z4_bolge(d, False, b["periyot"], b["ilk"], b["son"]):
            abd.append({**{k: v for k, v in b.items() if k not in ("K_kaynak", "n_kaynak")}, **r,
                        "K": b["K_kaynak"] if r["olcu_per"] == b["periyot"] else np.nan, "n_kaynak": b["n_kaynak"]})
    # ABD sağlama: ana modelin serisi (OHLC x Adj / Close; düzeltme yok) ile P1 / P2 (yalnız T5 karşılaştırması)
    alt = z4_abd_basit(F, E4)
    del F
    S = pd.DataFrame(satir + abd)
    S.to_csv(Z4_CSV, index=False)
    log_z4.info("satır verisi: %s (%d satır, %.0f sn)", Z4_CSV, len(S), time.time() - t0)
    O = z4_ozet(S, v3, n_uyusmaz, alt)
    O["sure_sn"] = round(time.time() - t0, 1)
    O["yasak_once"] = yasak0
    O["yasak_sonra"] = z4_git_yasak()
    _z4_json(Z4_OZET, O)
    ZM._zm_yaz(Z4_RAPOR, z4_rapor(S, O))
    if O["yasak_sonra"]:
        raise Z4Hata(f"yasak dosya değişmiş: {O['yasak_sonra']}", 5)
    return O


def z4_abd_basit(F: Dict[str, Any], E4: pd.DataFrame) -> Dict[str, Any]:
    """Ana modelin T5 sayımındaki seri: Volume > 0 & High > Low & tarih <= 2026-08-31; OHLC x (Adj Close / Close);
    haftalık resample('W-FRI') (O ilk, H en yüksek, L en düşük, C son). Yalnız P1 / P2 / D1 (düşen) karşılaştırması için."""
    kesim = pd.Timestamp(Z4_E["abd_kesim"])
    out = {"gunluk": [], "haftalik": []}
    cache: Dict[str, Tuple[pd.DataFrame, pd.DataFrame]] = {}
    for _, o in E4.iterrows():
        h = o["hisse"]
        if h not in cache:
            d = F["veri"].get(h)
            if d is None:
                continue
            d = d[(d.index <= kesim)].sort_index()
            d = d[(d["Volume"] > 0) & (d["High"] > d["Low"])]
            ham_ln = np.log(d["Close"] / d["Close"].shift(1)).abs()
            f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
            g = pd.DataFrame({"Open": d["Open"] * f, "High": d["High"] * f, "Low": d["Low"] * f, "Close": d["Adj Close"]}).dropna()
            w = g.resample("W-FRI").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()
            cache = {h: (g, w, ham_ln)}
        g, w, ham_ln = cache[h]
        x = g if o["periyot"] == "gunluk" else w
        m = ZM._zm_maske(x.index, o["periyot"], o["ilk"], o["tarih"])
        if not m.any():
            continue
        xx = x[m]
        P1 = float(np.median((xx["High"] - xx["Low"]) / xx["Close"]))
        P2 = float(np.median(np.abs(xx["Close"] - xx["Open"]) / xx["Open"]))
        son = x.index[m][-1]
        gi = g.index[g.index <= son]
        j = len(gi) - 1
        D1 = float(g["Close"].iloc[j] / g["Close"].iloc[j - 63] - 1) if j >= 63 else np.nan
        bosluk = int((ham_ln[ham_ln.index <= son].iloc[-63:] > 0.25).sum())
        out[o["periyot"]].append({"hisse": h, "tarih": o["tarih"], "P1": P1, "P2": P2, "D1": D1, "N": int(m.sum()), "bosluk63": bosluk})
    R: Dict[str, Any] = {}
    for per, L in out.items():
        X = pd.DataFrame(L)
        dus = X["D1"] < Z4_E["dusen"]
        R[per] = {"n": int(len(X)), "P1_med": float(X["P1"].median()), "P1_dusen": float(X.loc[dus, "P1"].median()), "n_dusen": int(dus.sum()),
                  "P1_dusmeyen": float(X.loc[~dus & X["D1"].notna(), "P1"].median()), "n_dusmeyen": int((~dus & X["D1"].notna()).sum()),
                  "n_D1_eksik": int(X["D1"].isna().sum())}
        R[per]["satir"] = X[["hisse", "tarih", "D1", "bosluk63"]].to_dict("records")
        if per == "gunluk":
            e = X[X["hisse"] == "EMPD"]
            R["EMPD_gunluk"] = e[["tarih", "P1", "P2", "N"]].to_dict("records")
    return R


def _z4_grup(S: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """T2 grupları: ✓ = E1 OK + E2 OK (kod kolları) + E3 OK; ✗ = E1 RED + E2 RED (kod kolları) + E3 RED; rastgele kol ayrı.
    Aynı mum dizisini kaplayan çift (hisse, olcu_per, bas, bit) bir kez sayılır (önce gelen E1 tutulur)."""
    L = S[S["kume"].isin(["E1", "E2", "E3"]) & (S["veri"] == "var")].copy()
    L["cift"] = L.duplicated(subset=["hisse", "olcu_per", "bas", "bit"], keep="first")
    kod = L[(L["kume"] != "E2") | L["kol"].isin(["E", "H"])]
    return {"ok": kod[(kod["etiket"] == "OK") & ~kod["cift"]], "red": kod[(kod["etiket"] == "RED") & ~kod["cift"]],
            "R_ok": L[(L["kume"] == "E2") & (L["kol"] == "R") & (L["etiket"] == "OK")],
            "R_red": L[(L["kume"] == "E2") & (L["kol"] == "R") & (L["etiket"] == "RED")], "cift": L[L["cift"]]}


def z4_ozet(S: pd.DataFrame, v3: List[Dict[str, Any]], n_uyusmaz: int, alt: Dict[str, Any]) -> Dict[str, Any]:
    E = Z4_E
    Gr = _z4_grup(S)
    O: Dict[str, Any] = {"surum": Z4_SURUM, "kod_sha": ZM._zm_sha(_Z4_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
                         "csv_sha": ZM._zm_sha(Z4_CSV), "v3_yeniden": v3, "abd_n_uyusmaz": n_uyusmaz, "abd_basit": alt,
                         "cift": Gr["cift"][["kume", "kimlik", "olcu_per"]].to_dict("records"),
                         "veri_yok": S[S["veri"] != "var"][["kume", "kimlik", "olcu_per"]].to_dict("records")}
    # T2
    T2 = []
    for per in ("gunluk", "haftalik", "gunluk_h"):
        a = Gr["ok"][Gr["ok"]["olcu_per"] == per]
        b = Gr["red"][Gr["red"]["olcu_per"] == per]
        for m in Z4_OLCULER:
            au, lo, hi = z4_auc_ci(a[m].to_numpy(float), b[m].to_numpy(float), E["boot_B"], E["tohum"])
            T2.append({"per": per, "olcu": m, "ok": z4_dagilim(a[m].to_numpy(float)), "red": z4_dagilim(b[m].to_numpy(float)),
                       "auc": au, "auc_lo": lo, "auc_hi": hi})
    O["T2"] = T2
    O["T2_R"] = {per: {"ok": int((Gr["R_ok"]["olcu_per"] == per).sum()), "red": int((Gr["R_red"]["olcu_per"] == per).sum())}
                 for per in ("gunluk", "haftalik")}
    O["T2_R_olcu"] = [{"etiket": r["etiket"], "olcu_per": r["olcu_per"], **{m: r[m] for m in ("P1", "P2", "P5", "D1", "D2", "D3", "N")}}
                      for _, r in pd.concat([Gr["R_ok"], Gr["R_red"]]).iterrows()]
    # T3
    A4 = S[(S["kume"] == "E4") & (S["veri"] == "var")].copy()
    T3 = []
    for per in ("gunluk", "haftalik", "gunluk_h"):
        X = A4[A4["olcu_per"] == per]
        dus = X["D1"] < E["dusen"]
        for alt_ad, Y in (("hepsi", X), ("dusen", X[dus]), ("dusmeyen", X[~dus & X["D1"].notna()])):
            for m in Z4_OLCULER:
                T3.append({"per": per, "alt": alt_ad, "olcu": m, **z4_dagilim(Y[m].to_numpy(float))})
    O["T3"] = T3
    O["E4_n"] = {per: int((A4["olcu_per"] == per).sum()) for per in ("gunluk", "haftalik", "gunluk_h")}
    O["E4_dusen_n"] = {per: int(((A4["olcu_per"] == per) & (A4["D1"] < E["dusen"])).sum()) for per in ("gunluk", "haftalik", "gunluk_h")}
    O["E4_D1_eksik"] = {per: int(((A4["olcu_per"] == per) & A4["D1"].isna()).sum()) for per in ("gunluk", "haftalik", "gunluk_h")}
    # T4
    A5 = S[(S["kume"] == "E5") & (S["veri"] == "var")]
    T4 = []
    for per in ("gunluk", "haftalik"):
        ok = Gr["ok"][Gr["ok"]["olcu_per"] == per]
        red = Gr["red"][Gr["red"]["olcu_per"] == per]
        X = A4[A4["olcu_per"] == per]
        Xd = X[X["D1"] < E["dusen"]]
        G5 = A5[A5["olcu_per"] == per]
        hay = G5[G5["etiket"] == "HAYIR"]
        ek = G5[G5["etiket"].isin(["EVET", "KISMEN"])]
        for m in Z4_T4_OLCULER:
            SN = z4_sinirlar(ok[m].to_numpy(float))
            for yon, (sn, gec) in SN.items():
                def say(Y: pd.DataFrame) -> Tuple[int, int, int]:
                    v = Y[m].to_numpy(float)
                    f = np.isfinite(v)
                    return int(_z4_gecer(v[f], yon, sn).sum()), int(f.sum()), int((~f).sum())
                r_k, r_n, r_e = say(red)
                x_k, x_n, x_e = say(X)
                d_k, d_n, d_e = say(Xd)
                h_k, h_n, h_e = say(hay)
                k_k, k_n, k_e = say(ek)
                T4.append({"per": per, "olcu": m, "yon": yon, "sinir": sn, "ok_gecen": gec, "ok_n": int(np.isfinite(ok[m].to_numpy(float)).sum()),
                           "red_elenen": r_n - r_k, "red_n": r_n, "abd_kalan": x_k, "abd_n": x_n, "abd_eksik": x_e,
                           "dusen_kalan": d_k, "dusen_n": d_n, "goz_hayir_elenen": h_n - h_k, "goz_hayir_n": h_n,
                           "goz_ek_kalan": k_k, "goz_ek_n": k_n})
    O["T4"] = T4
    O["E5_n"] = {per: {e: int(((A5["olcu_per"] == per) & (A5["etiket"] == e)).sum()) for e in ("EVET", "KISMEN", "HAYIR")}
                 for per in ("gunluk", "haftalik")}
    # T5
    g = A4[A4["olcu_per"] == "gunluk"]
    h = A4[A4["olcu_per"] == "haftalik"]
    # düşen sınıfı iki seride farklı olan bölgeler (z3_hazirla boşluk düzeltmesi) ve son 63 günde ham |ln| > 0,25 günü olanlar
    fl = {}
    for per, X in (("gunluk", g), ("haftalik", h)):
        B_ = pd.DataFrame(alt[per].pop("satir"))
        M_ = X.merge(B_, left_on=["hisse", "son"], right_on=["hisse", "tarih"], how="left", suffixes=("", "_b"))
        if len(M_) != len(X) or M_["D1_b"].isna().any():
            raise Z4Hata(f"T5 eşleme: {per} bölgeleri iki seride birebir eşleşmedi")
        f_ = (M_["D1"] < E["dusen"]) != (M_["D1_b"] < E["dusen"])
        fl[per] = {"farkli": int(f_.sum()), "farkli_boslukl": int((f_ & (M_["bosluk63"] >= 1)).sum()),
                   "bosluklu_bolge": int((M_["bosluk63"] >= 1).sum())}
    O["T5_fark"] = fl
    emp = g[g["hisse"] == "EMPD"]
    O["T5"] = {"E4_gunluk": int((S[(S["kume"] == "E4")]["olcu_per"] == "gunluk").sum()),
               "E4_haftalik": int((S[(S["kume"] == "E4")]["olcu_per"] == "haftalik").sum()),
               "P1_med_gunluk": float(g["P1"].median()), "P1_med_haftalik": float(h["P1"].median()),
               "P1_gunluk_dusen": float(g.loc[g["D1"] < E["dusen"], "P1"].median()), "n_gunluk_dusen": int((g["D1"] < E["dusen"]).sum()),
               "P1_gunluk_dusmeyen": float(g.loc[(g["D1"] >= E["dusen"]), "P1"].median()), "n_gunluk_dusmeyen": int((g["D1"] >= E["dusen"]).sum()),
               "P1_haftalik_dusen": float(h.loc[h["D1"] < E["dusen"], "P1"].median()), "n_haftalik_dusen": int((h["D1"] < E["dusen"]).sum()),
               "P1_haftalik_dusmeyen": float(h.loc[(h["D1"] >= E["dusen"]), "P1"].median()),
               "n_haftalik_dusmeyen": int((h["D1"] >= E["dusen"]).sum()),
               "EMPD_gunluk": emp[["bas", "bit", "P1", "P2", "N"]].to_dict("records"),
               "v3_bulunan": int(sum(1 for r in v3 if r["bulundu"])), "v3_n": len(v3)}
    # T1
    t1_kim = ["TEHOL_2024_KUTU", "TEHOL_2026_KUTU", "BINBN_B01", "G24", "G25", "G26", "H1", "H2", "H3", "H4", "G23", "G27", "G28", "G29"]
    E3 = S[(S["kume"] == "E3")]
    T1 = []
    for k in t1_kim:
        for _, r in E3[E3["kimlik"] == k].iterrows():
            T1.append({"kimlik": k, "etiket": r["etiket"], "periyot": r["periyot"], "olcu_per": r["olcu_per"], "veri": r["veri"],
                       "bas": r.get("bas"), "bit": r.get("bit"), "once_n": r.get("once_n"), **{m: r.get(m) for m in Z4_OLCULER}})
    O["T1"] = T1
    O["say"] = {"E1": int((S["kume"] == "E1").sum()), "E2": int((S["kume"] == "E2").sum()), "E3": int((S["kume"] == "E3").sum()),
                "E4": int((S["kume"] == "E4").sum()), "E5": int((S["kume"] == "E5").sum()),
                "ok": {per: int((Gr["ok"]["olcu_per"] == per).sum()) for per in ("gunluk", "haftalik", "gunluk_h")},
                "red": {per: int((Gr["red"]["olcu_per"] == per).sum()) for per in ("gunluk", "haftalik", "gunluk_h")}}
    return O


# ============================================================ 7) RAPOR (md; kör ad / tarih ve ABD satırı YOK)
def _f(v: Any, k: int = 3) -> str:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "-" if v in (None, "") else str(v)
    if not np.isfinite(v):
        return "eksik"
    return f"{v:.{k}f}".replace(".", ",")


Z4_PER_AD = {"gunluk": "günlük", "haftalik": "haftalık", "gunluk_h": "haftalık bölgenin günlük mumları"}
Z4_ET_AD = {"OK": "✓", "RED": "✗", "KARMA": "karma", "SILKELEME": "silkeleme", "ISARETSIZ": "işaretsiz"}


def z4_rapor(S: pd.DataFrame, O: Dict[str, Any]) -> str:
    E = Z4_E
    L: List[str] = []
    a = L.append
    a(f"# KÜÇÜK MUM · ZEMİN v4 · A AŞAMASI · ÖLÇÜM (betimleme) · {Z4_ETIKET}")
    a("")
    a("İş tanımı: KUCUK_MUM_ZEMIN_V4_IS_TANIMI_2026-12-07.md (afc0896) §3. Ön kayıt: KUCUK_MUM_ZEMIN_V4_KONTROL.md. Kod: kucuk_mum_zemin4.py "
      f"(`olc`; {Z4_SURUM}; sha {O['kod_sha'][:12]}). Satır verisi scratchpad'de (olc_bolgeler.csv; repoya konmaz).")
    a("Yalnız betimleme: kapı, eşik seçimi, öneri, getiri / sonrası YOK. Kör sayfaların hisse adı / tarihi ve ABD satır verisi yazılmaz.")
    a("")
    a("Ölçü tanımları: P1 (H-L)/C ortancası; P2 |C-O|/O ortancası; P3 gövde <= %1 payı; P4 gövde <= %0,5 payı; P5 = P1 / önceki 250 "
      "(haftalık 104) mumun (H-L)/C ortancası; P6 = P1 / önceki 20 mumun; F5, F6 aynı oranlar fiyat birimiyle; D1 son gün itibarıyla 63 "
      "işlem günü değişim; D1b ilk gün itibarıyla önceki 63 gün; D2 son üçte bir / ilk üçte bir kapanış ortancası - 1; D3 ikinci yarı gövde "
      "dibi / ilk yarı gövde dibi; D3f aynı oran fitilden; D4 en düşük kapanışın yeri (0 ilk, 1 son); D5 son kapanış / önceki 250 (haftalık "
      "104) mumun en yüksek kapanışı - 1; N mum; K v3 küçük mum sayısı (yalnız v3 bölgeleri). Önceki pencere en az 20 mum değilse P5 / F5 / "
      "D5 'eksik'; 63 günlük geçmiş yoksa D1 / D1b 'eksik'. Haftalık bölgeler ayrıca aynı aralığın günlük mumlarıyla ölçüldü "
      "('haftalık bölgenin günlük mumları').")
    a("")
    a(f"Bölge sayıları: E1 {O['say']['E1']} satır, E2 {O['say']['E2']}, E3 {O['say']['E3']}, E4 {O['say']['E4']}, E5 {O['say']['E5']} "
      "(satır = bölge x ölçü periyodu). Veri yok: " + (", ".join(f"{r['kume']} {r['kimlik'] if r['kume'] != 'E2' else 'kör'} {r['olcu_per']}"
                                                          for r in O["veri_yok"]) or "yok") + ".")
    a("")
    # ---------------- T1
    a("## T1. Cemal'in tarihli örnekleri (tek tek)")
    a("")
    a("| örnek | Cemal | periyot | ölçü | ilk .. son mum | önce n | P1 | P2 | P3 | P4 | P5 | P6 | F5 | F6 | D1 | D1b | D2 | D3 | D3f | D4 | D5 | N | K |")
    a("|---|---|---|---|---|---|" + "---|" * 17)
    for r in O["T1"]:
        if r["veri"] != "var":
            a(f"| {r['kimlik']} | {Z4_ET_AD.get(r['etiket'], r['etiket'])} | {Z4_PER_AD[r['periyot']]} | {Z4_PER_AD.get(r['olcu_per'], r['olcu_per'])} | veri yok |" + " |" * 18)
            continue
        a(f"| {r['kimlik']} | {Z4_ET_AD.get(r['etiket'], r['etiket'])} | {Z4_PER_AD[r['periyot']]} | {Z4_PER_AD[r['olcu_per']]} | "
          f"{r['bas']} .. {r['bit']} | {int(r['once_n'])} | " + " | ".join(_f(r[m], 0 if m in ('N', 'K') else 3) for m in Z4_OLCULER) + " |")
    a("")
    a("Not: TEHOL_2024_KUTU (CEMAL_BOLGELER B02) ve TEHOL_2026_KUTU haftalıkta E1'in T1 ve T3 sayfalarıyla aynı mumlar; T2'de bir kez sayıldı.")
    a("")
    # ---------------- T2
    a("## T2. Cemal ✓ / ✗ grupları (E1 + E2 kod kolları + E3; rastgele pencere kolu ayrı)")
    a("")
    a(f"✓ n: günlük {O['say']['ok']['gunluk']}, haftalık {O['say']['ok']['haftalik']}, haftalık bölgenin günlük mumları {O['say']['ok']['gunluk_h']}; "
      f"✗ n: günlük {O['say']['red']['gunluk']}, haftalık {O['say']['red']['haftalik']}, haftalık bölgenin günlük mumları {O['say']['red']['gunluk_h']}. "
      "Karma, silkeleme, işaretsiz bölgeler gruplara girmez (csv'de). Sıralama payı = P(✓ değeri > ✗ değeri) + 0,5 x P(eşit); 0,5 = "
      f"ayırmıyor; %95 aralığı önyükleme ({E['boot_B']} tekrar, tohum {E['tohum']}).")
    a("")
    for per in ("gunluk", "haftalik", "gunluk_h"):
        a(f"### {Z4_PER_AD[per]}")
        a("")
        a("| ölçü | ✓ n | ✓ en küçük | ✓ Ç1 | ✓ ortanca | ✓ Ç3 | ✓ en büyük | ✗ n | ✗ en küçük | ✗ Ç1 | ✗ ortanca | ✗ Ç3 | ✗ en büyük | sıralama payı [%95] |")
        a("|---|" + "---|" * 13)
        for r in [r for r in O["T2"] if r["per"] == per]:
            k = 0 if r["olcu"] in ("N", "K") else 3
            o, x = r["ok"], r["red"]
            def d(z: Dict[str, Any]) -> str:
                if z["n"] == 0:
                    return "0 | - | - | - | - | -"
                return f"{z['n']} | " + " | ".join(_f(z[q], k) for q in ("min", "q1", "med", "q3", "max"))
            a(f"| {r['olcu']} | {d(o)} | {d(x)} | {_f(r['auc'], 2)} [{_f(r['auc_lo'], 2)}; {_f(r['auc_hi'], 2)}] |")
        a("")
    a(f"Rastgele pencere kolu (kör set; ayrı): günlük ✓ {O['T2_R']['gunluk']['ok']}, ✗ {O['T2_R']['gunluk']['red']}; haftalık ✓ "
      f"{O['T2_R']['haftalik']['ok']}, ✗ {O['T2_R']['haftalik']['red']}.")
    a("")
    a("| Cemal | ölçü periyodu | P1 | P2 | P5 | D1 | D2 | D3 | N |")
    a("|---|---|---|---|---|---|---|---|---|")
    for r in O["T2_R_olcu"]:
        a(f"| {Z4_ET_AD[r['etiket']]} | {Z4_PER_AD[r['olcu_per']]} | " + " | ".join(_f(r[m], 0 if m == 'N' else 3) for m in ("P1", "P2", "P5", "D1", "D2", "D3", "N")) + " |")
    a("")
    # ---------------- T3
    a("## T3. ABD ölçülen nüfus (E4) dağılımı")
    a("")
    a(f"Süzgeç iş tanımı §3.1 E4 (G olayı, likit, ufuk var, bayrak / devralma / tekil atılan değil, sira_P1 dolu): günlük {O['E4_n']['gunluk']}, "
      f"haftalık {O['E4_n']['haftalik']} bölge. Düşen = D1 < -%20 (son 63 işlem gününde %20'den çok düşmüş): günlük {O['E4_dusen_n']['gunluk']}, "
      f"haftalık {O['E4_dusen_n']['haftalik']}; D1 eksik (63 günlük geçmiş yok): günlük {O['E4_D1_eksik']['gunluk']}, haftalık {O['E4_D1_eksik']['haftalik']} "
      "(düşen / düşmeyen alt kümelerine girmez).")
    a("")
    for per in ("gunluk", "haftalik", "gunluk_h"):
        a(f"### {Z4_PER_AD[per]}")
        a("")
        a("| ölçü | alt küme | n | en küçük | Ç1 | ortanca | Ç3 | en büyük |")
        a("|---|---|---|---|---|---|---|---|")
        for r in [r for r in O["T3"] if r["per"] == per]:
            k = 0 if r["olcu"] in ("N", "K") else 3
            if r["n"] == 0:
                a(f"| {r['olcu']} | {r['alt']} | 0 | - | - | - | - | - |")
            else:
                a(f"| {r['olcu']} | {r['alt']} | {r['n']} | " + " | ".join(_f(r[q], k) for q in ("min", "q1", "med", "q3", "max")) + " |")
        a("")
    # ---------------- T4
    a("## T4. Tek yönlü sınır tablosu (✓ dağılımından mekanik; sınır SEÇİLMEDİ)")
    a("")
    a("Her ölçüde dört sınır: alt_tam = ✓'lerin en küçüğü (değer >= sınır kalır), alt_90 = ✓'lerin en az %90'ını geçiren en sıkı alt sınır, "
      "ust_tam = ✓'lerin en büyüğü (değer <= sınır kalır), ust_90. Sütunlar: (a) Cemal ✗ elenen / ✗ n; (b) ABD kalan / n; (c) düşen ABD "
      "kalan / n; (d) E5 göz HAYIR elenen / n ve EVET + KISMEN kalan / n. Eksik değerli bölge kalan sayılmaz (ABD eksik ayrıca).")
    a("")
    a("E5 göz örneği: " + "; ".join(f"{Z4_PER_AD[per]} EVET {O['E5_n'][per]['EVET']}, KISMEN {O['E5_n'][per]['KISMEN']}, HAYIR {O['E5_n'][per]['HAYIR']}"
                                    for per in ("gunluk", "haftalik")) + ".")
    a("")
    for per in ("gunluk", "haftalik"):
        a(f"### {Z4_PER_AD[per]}")
        a("")
        a("| ölçü | sınır | değer | ✓ geçen / n | (a) ✗ elenen / n | (b) ABD kalan / n (eksik) | (c) düşen ABD kalan / n | (d) HAYIR elenen / n | (d) EVET+KISMEN kalan / n |")
        a("|---|---|---|---|---|---|---|---|---|")
        for r in [r for r in O["T4"] if r["per"] == per]:
            a(f"| {r['olcu']} | {r['yon']} | {_f(r['sinir'], 4)} | {r['ok_gecen']} / {r['ok_n']} | {r['red_elenen']} / {r['red_n']} | "
              f"{r['abd_kalan']} / {r['abd_n']} ({r['abd_eksik']}) | {r['dusen_kalan']} / {r['dusen_n']} | {r['goz_hayir_elenen']} / {r['goz_hayir_n']} | "
              f"{r['goz_ek_kalan']} / {r['goz_ek_n']} |")
        a("")
    # ---------------- T5
    t = O["T5"]
    b = O["abd_basit"]
    a("## T5. Sağlama")
    a("")
    a("| denetim | beklenen (ana model) | z4 (z3_hazirla serisi) | ana modelin serisi (OHLC x Adj / Close, W-FRI) |")
    a("|---|---|---|---|")
    a(f"| E4 günlük / haftalık bölge | 1.308 / 948 | {t['E4_gunluk']} / {t['E4_haftalik']} | {b['gunluk']['n']} / {b['haftalik']['n']} |")
    a(f"| günlük düşen hissede P1 ortancası | %4,8 (n 234) | {_f(100 * t['P1_gunluk_dusen'], 2)}% (n {t['n_gunluk_dusen']}) | "
      f"{_f(100 * b['gunluk']['P1_dusen'], 2)}% (n {b['gunluk']['n_dusen']}) |")
    a(f"| günlük düşmeyende P1 ortancası | %2,1 (n 1.074) | {_f(100 * t['P1_gunluk_dusmeyen'], 2)}% (n {t['n_gunluk_dusmeyen']}) | "
      f"{_f(100 * b['gunluk']['P1_dusmeyen'], 2)}% (n {b['gunluk']['n_dusmeyen']}) |")
    a(f"| günlük hepsi P1 ortancası | %2,3 | {_f(100 * t['P1_med_gunluk'], 2)}% | {_f(100 * b['gunluk']['P1_med'], 2)}% |")
    a(f"| haftalık düşen P1 ortancası | %10,5 (n 201) | {_f(100 * t['P1_haftalik_dusen'], 2)}% (n {t['n_haftalik_dusen']}) | "
      f"{_f(100 * b['haftalik']['P1_dusen'], 2)}% (n {b['haftalik']['n_dusen']}) |")
    a(f"| haftalık düşmeyen P1 ortancası | %4,3 (n 747) | {_f(100 * t['P1_haftalik_dusmeyen'], 2)}% (n {t['n_haftalik_dusmeyen']}) | "
      f"{_f(100 * b['haftalik']['P1_dusmeyen'], 2)}% (n {b['haftalik']['n_dusmeyen']}) |")
    a(f"| haftalık hepsi P1 ortancası | %5,1 | {_f(100 * t['P1_med_haftalik'], 2)}% | {_f(100 * b['haftalik']['P1_med'], 2)}% |")
    for r in t["EMPD_gunluk"]:
        a(f"| EMPD günlük bölgesi ({r['bas']} .. {r['bit']}, N {r['N']}) P1 / P2 | %5,6 / %1,9 | {_f(100 * r['P1'], 2)}% / {_f(100 * r['P2'], 2)}% | "
          + "; ".join(f"{_f(100 * q['P1'], 2)}% / {_f(100 * q['P2'], 2)}%" for q in b.get("EMPD_gunluk", [])) + " |")
    a(f"| ABD: csv n sütunu ile z4 mum sayısı farklı bölge | 0 | {O['abd_n_uyusmaz']} | - |")
    for per in ("gunluk", "haftalik"):
        q = O["T5_fark"][per]
        a(f"| {Z4_PER_AD[per]}: düşen sınıfı iki seride farklı bölge (hepsinde son 63 günde ham mutlak ln > 0,25 günü var mı) | - | "
          f"{q['farkli']} (boşluk günü olan {q['farkli_boslukl']}; bütün nüfusta boşluk günlü bölge {q['bosluklu_bolge']}) | - |")
    a(f"| E1: v3 bölgeyi kendi tarihlerinde yeniden buldu | en az 6 | {t['v3_bulunan']} / {t['v3_n']} | - |")
    a("")
    a("v3 yeniden bulma (E1 sayfa: bulundu, n, k): " + "; ".join(
        f"{r['sayfa']} {'evet' if r['bulundu'] else 'HAYIR'}" + (f" n{r['n']} k{r['k']}" if r['bulundu'] else "") for r in O["v3_yeniden"]) + ".")
    a("")
    a(f"Koşu süresi: {O.get('sure_sn', '-')} sn. Yasak dosya değişikliği (koşu sonrası git status): {O.get('yasak_sonra') or 'yok'}.")
    a("")
    a("SINIRLAR: ABD evreni yaşayan hisseler; BIST evreni bugünün listesi. Cemal etiketleri az (haftalık ✓ n < 30): tablolar betimlemedir. "
      "Yahoo 'Adj Close' temettü düzeltmesi sondan zincirlidir (oranlara etkisi bölge içi temettü kadar).")
    a("")
    return "\n".join(L)


# ============================================================ 8) ÇAKIŞMA KAPISI + KOMUTLAR
def _cakisma_kontrol_z4(_once=_CK_ONCE_Z4, _dosya="kucuk_mum_zemin4.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_Z4", {})
    atla = ("_CK_ONCE_Z4", "_CK_KAYIT_Z4", "_cakisma_kontrol_z4", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "subprocess", "logging", "argparse", "traceback", "time",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "Z3", "ZM", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_z4()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN v4 A aşaması (ölçüm)")
    ap.add_argument("komut", choices=["test", "olc"])
    a_ = ap.parse_args()
    kod = 0
    try:
        if a_.komut == "test":
            T_ = z4_test()
            _z4_gunluk("test", 0, f"{sum(b['gecti'] for b in T_['beklenti'])} / {len(T_['beklenti'])}")
        else:
            O_ = z4_olc_kos()
            _z4_gunluk("olc", 0, f"satır {sum(O_['say'][k] for k in ('E1', 'E2', 'E3', 'E4', 'E5'))}, süre {O_['sure_sn']} sn")
    except Z4Hata as e:
        kod = e.kod
        log_z4.error("DUR (EXIT %d): %s", kod, e)
        _z4_gunluk(a_.komut, kod, str(e))
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_z4.error("HATA: %s\n%s", e, traceback.format_exc())
        _z4_gunluk(a_.komut, 1, str(e))
    sys.exit(kod)
