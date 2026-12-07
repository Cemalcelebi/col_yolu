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
Z4_SURUM_B = "kucuk_mum_zemin4 B 1.0 (2026-12-07)"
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


# ============================================================ 8) B AŞAMASI: ZEMİN v4 (EK B1 - B2; eşikler ön kayıtlı, DEĞİŞMEZ)
Z4_V4: Dict[str, Any] = {"g1": {"gunluk": 0.05, "haftalik": 0.10}, "g3_g": 15, "bist_h": 10, "sizinti_k": 5,
                         "kesme_hisse": 20, "kesme_karar": 50, "tohum": 20261207, "pdf_tohum": 20261208,
                         "kol": {"A": (30, 30), "B": (10, 10), "C": (6, 6)}, "pdf_kol": {"A": (8, 8), "B": (2, 2), "C": (2, 2)},
                         "cerceve": {"gunluk": 90, "haftalik": 60}, "bosluk": 0.25, "levha_hucre": 12, "dusen": -0.20, "d63": 63,
                         "is_n": 4, "olay_bas": "2016-01-01", "c_deneme": 20000, "likit_min": 5e6, "likit_gun": 20}
Z4_PERLER_B = ("gunluk", "haftalik")
Z4_ADLAR = ["EMPD", "DRK", "FLGT", "HUMA", "ALGN"]
Z4_V4TEST = os.path.join(Z4_DIR, "v4test.json")
Z4_NUFUS_CSV = os.path.join(Z4_DIR, "nufus_v4.csv")                # satır verisi (repoya KONMAZ)
Z4_NUFUS_PKL = os.path.join(Z4_DIR, "nufus_v4_durum.pkl")          # hisse x periyot: v3 açık mum bitleri + ham boşluk günleri (C kolu için)
Z4_NUFUS_OZET = os.path.join(Z4_DIR, "nufus_v4_ozet.json")
Z4_NUFUS_MD = os.path.join(Z4_KLASOR, f"KUCUK_MUM_ZEMIN_V4_NUFUS_{Z4_ETIKET}.md")
Z4_LEVHA_DIR = os.path.join(Z4_DIR, "levha")
Z4_LEVHA_ANAHTAR = os.path.join(Z4_DIR, "kor_v4_levha_anahtar.json")
Z4_PDF_ANAHTAR = os.path.join(Z4_DIR, "kor_v4_pdf_anahtar.json")
Z4_KOR_PDF = os.path.join(Z4_DIR, f"KUCUK_MUM_ZEMIN_V4_KOR_{Z4_ETIKET}.pdf")
Z4_KOR_OZET = os.path.join(Z4_DIR, "kor_v4_ozet.json")             # anahtarsız özet (sayılar)
Z4_KAPAK = ("Bu 24 sayfada turuncu kutu bir bölgeyi gösteriyor. Hisse adı, tarih ve sonrası yok; grafik bölgenin son mumunda bitiyor. "
            "Her sayfada: ✓ = bu kutu senin aradığın küçük mum bölgesi (çöl zemini); ✗ = değil. ✓ / ✗ turuncu kutu içindir; başka bir "
            "bölgeyi beğenirsen daire içine al. Başlıkta bölge mumlarının yüzde boyu ve gövdesi yazıyor (grafik doğrusal eksenli olduğu için "
            "düşmüş fiyatta mum göze küçük görünür). Sayfaların bir kısmı kontrol sayfasıdır.")
_Z4_ZS_MOD: Dict[str, Any] = {}
_Z4_B_VERI: Dict[str, pd.DataFrame] = {}


def _z4_zs() -> Any:
    """Ç358 modülü (kucuk_mum_zemin_sonra_abd.py; DEĞİŞTİRİLMEZ, yalnız içe aktarılır)."""
    if "ZS" not in _Z4_ZS_MOD:
        import kucuk_mum_zemin_sonra_abd as _zs   # noqa: E402
        _zs.log_zs.disabled = True
        _Z4_ZS_MOD["ZS"] = _zs
    return _Z4_ZS_MOD["ZS"]


def _z4_b_kapi() -> None:
    """B komutları: kontrol kapısı (KONTROL dosyasındaki B satırları) + yasak dosyalar + Ç358 modülü değişmemiş."""
    import IZ_KARNE  # noqa: E402
    IZ_KARNE.ik_kontrol_kapisi(Z4_ONKAYIT)
    kendi = ("arastirma_cikti/oneri/kucuk_mum_zemin4.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V4_KONTROL.md")
    deg = [x for x in z4_git_yasak() if not x.strip().endswith(kendi)]
    if deg:
        raise Z4Hata(f"yasak / mevcut dosya değişmiş: {deg}", 5)


def z4_v4_g(H: np.ndarray, L: np.ndarray, C: np.ndarray, s: int, t: int, per: str, en_az_h: int,
            _sizinti: bool = False) -> Dict[str, Any]:
    """EK B1: bölgenin ilk mumu s'den t'ye kadarki mumlarla G1 / G2 / G3. per: 'gunluk' / 'haftalik' (seri).
    G1: ortanca((H-L)/C) < 0,05 (günlük) / 0,10 (haftalık). G2: KAYMA = ortanca(C son üçte bir) / ortanca(C ilk üçte bir) - 1
    >= -ortanca((H-L)/C); üçte bir = floor(N / 3), en az 1. G3: günlükte N >= 15; haftalıkta N >= en_az_h (v3'ün alt sınırı).
    _sizinti=True YALNIZ kesme testinin bilerek sızıntılı kopyası: son üçte bir t + 5 muma kadar uzar (geleceğe bakar)."""
    N = t - s + 1
    if N < 1 or t >= len(C):
        raise Z4Hata(f"v4: geçersiz pencere s={s} t={t}")
    yb = (H[s:t + 1] - L[s:t + 1]) / C[s:t + 1]
    p = float(np.median(yb))
    u = max(1, N // 3)
    son = min(t + Z4_V4["sizinti_k"], len(C) - 1) if _sizinti else t
    kay = float(np.median(C[son - u + 1:son + 1]) / np.median(C[s:s + u]) - 1)
    g1 = bool(p < Z4_V4["g1"][per])
    g2 = bool(kay >= -p)
    g3 = bool(N >= (Z4_V4["g3_g"] if per == "gunluk" else en_az_h))
    return {"N": int(N), "boy": p, "kayma": kay, "G1": g1, "G2": g2, "G3": g3, "v4": bool(g1 and g2 and g3)}


def _z4_govde(O: np.ndarray, C: np.ndarray, s: int, t: int) -> float:
    return float(np.median(np.abs(C[s:t + 1] - O[s:t + 1]) / O[s:t + 1]))


# ------------------------------------------------------------ 8a) ABD: Ç358 yolu (segmentli gerçek zaman) + v4 dizisi
def z4_abd_durum(d_raw: pd.DataFrame, perler: Tuple[str, ...] = Z4_PERLER_B) -> Dict[str, Any]:
    """ZS.zs_hisse'nin bölge / G olayı yolunun AYNISI (zs_seriler, zs_parcalar, zs_tara, zs_kapanis, zs_olaylar_cikar, 2016 süzgeci,
    zs_tekil); ek olarak her mumda gerçek zaman v3 durumu (açık mı, bölge başı s, geçerli mi) segmentlerden toplanır."""
    ZS = _z4_zs()
    S = ZS.zs_seriler(d_raw)
    V, R = S["V"], S["R"]
    PR = ZS.zs_parcalar(S)
    olay_bas = pd.Timestamp(ZS.ZS_E["olay_bas"])
    out: Dict[str, Any] = {"S": S, "per": {}}
    for ad in perler:
        pseri, bn = ZS.ZS_PERLER[ad]
        x, xr = V[pseri], R[pseri]
        if len(x) < 30:
            out["per"][ad] = None
            continue
        n = len(x)
        ac = np.zeros(n, bool)
        sx = np.full(n, -1, np.int64)
        ex = np.full(n, -1, np.int64)
        gc = np.zeros(n, bool)
        ol: List[Dict[str, Any]] = []
        T_son = None
        for bas, son, Sj in PR:
            xj = Sj["V"][pseri]
            if len(xj) == 0:
                continue
            Tj = ZS.zs_tara(xj, Sj["V"]["haftalik"], bn, _sizinti=False)
            ZS.zs_kapanis(xj, Tj)
            ixj = xj.index
            mseg = np.ones(len(xj), bool)
            if bas is not None:
                mseg &= ixj >= bas
            if son is not None:
                mseg &= ixj < son
            st = Tj["durum"]
            a_ = np.array([bool(q[0]) for q in st], bool)
            s_ = np.array([int(q[1]) for q in st], np.int64)
            g_ = np.array([bool(q[4]) for q in st], bool)
            e_ = np.array([int(q[2]) for q in st], np.int64)
            m = len(xj)
            ex[:m][mseg] = e_[mseg]
            ac[:m][mseg] = a_[mseg]
            sx[:m][mseg] = s_[mseg]
            gc[:m][mseg] = g_[mseg]
            for o in ZS.zs_olaylar_cikar(xj, xr.iloc[:m], Tj, ad, Sj["V"]["gunluk"], False):
                if mseg[o["t"]]:
                    ol.append(o)
            if son is None:
                T_son = Tj
        tam = {r["s"]: r for r in T_son["bolge"]} if T_son is not None else {}
        for o in ol:
            if o["tur"] == "G":
                r = tam.get(o["s"])
                o["e_son"] = int(r["e"]) if r is not None else None
                o["n_son"] = int(r["n"]) if r is not None else None
        ol = [o for o in ol if o["tarih"] >= olay_bas]
        ol = ZS.zs_tekil(ol)
        out["per"][ad] = {"x": x, "ac": ac, "sx": sx, "ex": ex, "gc": gc, "olay": [o for o in ol if o["tur"] == "G"], "bn": bn, "pseri": pseri}
    return out


def _z4_bosluk_gunleri(d: pd.DataFrame) -> np.ndarray:
    """Ham (boşluk düzeltmesiz) kapanıştan kapanışa |ln| > 0,25 günleri."""
    c = d["Close"].astype(float)
    c = c[c > 0]
    lr = np.abs(np.log(c / c.shift(1)))
    return c.index[(lr > Z4_V4["bosluk"]).to_numpy()].to_numpy()


def _z4_cerceve(x: pd.DataFrame, s: int, e: int, pseri: str, bos: np.ndarray) -> Tuple[bool, bool, int]:
    """Çerçeve (bölgeden önce 90 gün / 60 hafta) dolu mu; çerçeve + bölge içinde ham |ln| > 0,25 günü var mı."""
    W = Z4_V4["cerceve"][pseri]
    a0 = s - W
    if a0 < 0:
        return False, False, max(0, a0)
    fb = x.index[a0] if pseri == "gunluk" else x.index[a0] - pd.Timedelta(days=7)
    fe = x.index[e]
    var = bool(np.any((bos > np.datetime64(fb)) & (bos <= np.datetime64(fe))))
    return True, var, a0


def z4_abd_bolgeler(sym: str, d_raw: pd.DataFrame) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Bir ABD hissesi: her v3 G olayı (bölge) için olgun an, v4 (olgunda) ve v4 ilk görüş; C kolu için açık mum bitleri."""
    D = z4_abd_durum(d_raw)
    S = D["S"]
    gR = S["R"]["gunluk"]
    gRC = gR["Close"].to_numpy(float)
    gRi = gR.index.to_numpy()
    bos = _z4_bosluk_gunleri(S["d"])
    rows: List[Dict[str, Any]] = []
    bit: Dict[str, Any] = {"bos": bos}
    for ad in Z4_PERLER_B:
        P = D["per"].get(ad)
        if P is None:
            continue
        x, ac, sx, gc, bn, pseri = P["x"], P["ac"], P["sx"], P["gc"], P["bn"], P["pseri"]
        O, H, L, C = (x[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
        bit[ad] = {"n": len(x), "ac": np.packbits(ac), "son": x.index[-1]}
        for o in P["olay"]:
            s, t0 = int(o["s"]), int(o["t"])
            # OLGUN an (gerçek zaman): bölgenin açık kaldığı son mumdaki 'son küçük mum' dizini (durum q[2]); tam seri bölgesi yalnız denetim
            #   zincir: aynı s ile açık ve 'son küçük mum' geri gitmiyor (segment sınırında farklı segmentin aynı s'li başka bölgesi zinciri kesmez:
            #   ör. PALI günlük 2019-06-21: düzeltme gününden sonraki segmentte s aynı, son küçük mum 943 -> 930)
            tl = t0
            kesildi = False
            while tl + 1 < len(ac) and ac[tl + 1] and sx[tl + 1] == s:
                if P["ex"][tl + 1] < P["ex"][tl]:
                    kesildi = True
                    break
                tl += 1
            e = int(P["ex"][tl])
            e_tam = o.get("e_son")
            row = {"hisse": sym, "periyot": ad, "ilk": str(x.index[s].date()), "tarih": str(pd.Timestamp(o["tarih"]).date()),
                   "s": s, "t_v3": t0, "tekil_atildi": bool(o.get("tekil_atildi", False)), "e_tam": e_tam,
                   "e_tam_ayni": bool(e_tam is not None and int(e_tam) == e), "zincir_kesildi": kesildi}
            if not (ac[t0] and sx[t0] == s) or e < t0 or e > tl:
                row.update({"e": None, "olgun": "", "hata": "gerçek zaman bölge sonu bulunamadı"})
                rows.append(row)
                continue
            v4_ilk = None
            for t in range(t0, e + 1):
                if ac[t] and sx[t] == s and gc[t]:
                    if z4_v4_g(H, L, C, s, t, pseri, bn)["v4"]:
                        v4_ilk = t
                        break
            v3e = bool(ac[e] and sx[e] == s and gc[e])
            G = z4_v4_g(H, L, C, s, e, pseri, bn)
            j = int(np.searchsorted(gRi, np.datetime64(x.index[e]), side="right")) - 1
            d63 = float(gRC[j] / gRC[j - Z4_V4["d63"]] - 1) if j >= Z4_V4["d63"] else np.nan
            dolu, bvar, _ = _z4_cerceve(x, s, e, pseri, bos)
            row.update({"e": int(e), "olgun": str(x.index[e].date()), "N": G["N"], "v3_gecerli_olgun": v3e,
                        "G1": G["G1"], "G2": G["G2"], "G3": G["G3"], "v4_olgun": bool(v3e and G["v4"]), "boy": G["boy"], "kayma": G["kayma"],
                        "govde": _z4_govde(O, C, s, e), "d63": d63, "v4_ilk": str(x.index[v4_ilk].date()) if v4_ilk is not None else "",
                        "v4_ilk_t": v4_ilk, "cerceve_dolu": dolu, "cerceve_bosluk": bvar, "hata": ""})
            rows.append(row)
    return rows, bit


def _z4_nufus_is(sym: str) -> Tuple[str, Optional[List[Dict[str, Any]]], Optional[Dict[str, Any]], Optional[str]]:
    try:
        r, b = z4_abd_bolgeler(sym, _Z4_B_VERI[sym])
        return sym, r, b, None
    except Exception as e:  # noqa: BLE001
        return sym, None, None, f"{type(e).__name__}: {e}"


def _z4_abd_fiyat() -> Dict[str, pd.DataFrame]:
    if not os.path.exists(Z4_ABD_FIYAT):
        raise Z4Hata(f"ABD fiyat dosyası yok: {Z4_ABD_FIYAT}", 3)
    return pd.read_pickle(Z4_ABD_FIYAT)["veri"]


# ------------------------------------------------------------ 8b) v4test
def _z4_sent(bloklar: List[Tuple[int, float, float]], bas: str = "2010-01-04") -> pd.DataFrame:
    """Yapay günlük seri: bloklar (mum sayısı, kapanış, yüzde boy); O = C (gövde 0), H = C x (1 + b/2), L = C x (1 - b/2)."""
    C, B = [], []
    for n, c, b in bloklar:
        C += [c] * n
        B += [b] * n
    C = np.array(C, float)
    B = np.array(B, float)
    idx = pd.bdate_range(bas, periods=len(C))
    return pd.DataFrame({"Open": C, "High": C * (1 + B / 2), "Low": C * (1 - B / 2), "Close": C, "Adj Close": C, "Volume": 1e6}, index=idx)


def z4_v4test_a() -> List[Dict[str, Any]]:
    """Sentetik; beklentiler tanımdan ELLE (sonuçtan değil). Kapı fonksiyonu z4_v4_g doğrudan + (3) / (4)'te v3 tespit zinciri."""
    out: List[Dict[str, Any]] = []

    def ekle(ad: str, gecti: bool, deger: Any, beklenti: str) -> None:
        out.append({"ad": ad, "gecti": bool(gecti), "deger": deger, "beklenti": beklenti})

    def g(df: pd.DataFrame, s: int, t: int, per: str, en_az_h: int = 5) -> Dict[str, Any]:
        return z4_v4_g(df["High"].to_numpy(float), df["Low"].to_numpy(float), df["Close"].to_numpy(float), s, t, per, en_az_h)

    # (1) yüzde boy %6 sabit, kapanış 100 -> 50 (40 mum, doğrusal): ortanca boy 0,06 >= 0,05 -> G1 YOK; v4 YOK
    C1 = np.linspace(100, 50, 40)
    d1 = pd.DataFrame({"Open": C1, "High": C1 * 1.03, "Low": C1 * 0.97, "Close": C1, "Volume": 1e6}, index=pd.bdate_range("2010-01-04", periods=40))
    R1 = g(d1, 0, 39, "gunluk")
    ekle("(1) %6 boy, fiyat yarıya: G1 YOK, v4 YOK", (not R1["G1"]) and (not R1["v4"]) and abs(R1["boy"] - 0.06) < 1e-12, R1,
         "boy 0,06 (H-L = 0,06 x C); 0,06 < 0,05 yanlış")
    # (2) %1 boy, 30 mum: 100 (10), 97 (10), 94,09 (10): üçte bir 10; KAYMA = 94,09 / 100 - 1 = -0,0591 < -0,01 -> G2 YOK; G1 VAR
    d2 = _z4_sent([(10, 100.0, 0.01), (10, 97.0, 0.01), (10, 94.09, 0.01)])
    R2 = g(d2, 0, 29, "gunluk")
    ekle("(2) %1 boy, üçte birde %3 aşağı basamak: G2 YOK, G1 VAR, v4 YOK",
         R2["G1"] and (not R2["G2"]) and (not R2["v4"]) and abs(R2["kayma"] - (94.09 / 100 - 1)) < 1e-12, R2, "KAYMA -0,0591 < -0,01")
    # (2b) üçte bir sınırı (sınır mumu dahil): N = 31 -> üçte bir 10; ilk üçte bir mum 0..9, son üçte bir mum 21..30 (mum 20 DIŞARIDA).
    #      mum 0..9 = 100; 10..20 = 90 (dışarıda kalır); 21..30 = 99,5 -> KAYMA -0,005 >= -0,01 -> G2 VAR
    d2b = _z4_sent([(10, 100.0, 0.01), (11, 90.0, 0.01), (10, 99.5, 0.01)])
    R2b = g(d2b, 0, 30, "gunluk")
    ekle("(2b) N 31, son üçte bir mum 21..30 (mum 20 = 90 dışarıda): G2 VAR", R2b["G2"] and abs(R2b["kayma"] - (-0.005)) < 1e-12, R2b,
         "KAYMA = 99,5 / 100 - 1 = -0,005")
    # (2c) aynı seri, t = 31. mum dahil edilince (N 32, üçte bir 10, son üçte bir 22..31): mum 31 = 90 -> son üçte bir ortancası 99,5
    #      (10 mumun 9'u 99,5, biri 90; ortanca 99,5) -> G2 VAR; mum 22..31'in 2'si 90 olsa da ortanca 99,5
    d2c = _z4_sent([(10, 100.0, 0.01), (11, 90.0, 0.01), (10, 99.5, 0.01), (1, 90.0, 0.01)])
    R2c = g(d2c, 0, 31, "gunluk")
    ekle("(2c) sınır mumu t dahil: son üçte bir mum 22..31, ortanca 99,5: G2 VAR", R2c["G2"] and abs(R2c["kayma"] - (-0.005)) < 1e-12, R2c,
         "mum 31 (= t) hesaba girer; ortanca 99,5")
    # (2d) son üçte birin 6 mumu 90 olursa (mum 26..31): ortanca 90 -> KAYMA -0,10 < -0,01 -> G2 YOK (t mumu dahil kanıtı)
    d2d = _z4_sent([(10, 100.0, 0.01), (11, 90.0, 0.01), (5, 99.5, 0.01), (6, 90.0, 0.01)])
    R2d = g(d2d, 0, 31, "gunluk")
    ekle("(2d) son üçte birin 6 / 10 mumu 90: G2 YOK", (not R2d["G2"]) and abs(R2d["kayma"] - (-0.10)) < 1e-12, R2d, "KAYMA -0,10")
    # (3) öncesi 300 mum %4 boy, sonra düz 30 mum %1,5 boy, C 100: boy 0,015 < 0,05; KAYMA 0 >= -0,015; N 30 >= 15 -> v4 VAR
    d3 = _z4_sent([(300, 100.0, 0.04), (30, 100.0, 0.015)])
    R3 = g(d3, 300, 329, "gunluk")
    ekle("(3) düz 30 mum %1,5 (öncesi %4): v4 VAR (günlük)", R3["v4"] and abs(R3["boy"] - 0.015) < 1e-12 and R3["kayma"] == 0, R3,
         "G1 0,015 < 0,05; G2 0 >= -0,015; G3 30 >= 15")
    R3h = g(d3, 300, 329, "haftalik", 5)
    ekle("(3h) aynı mumlar haftalık eşikle: v4 VAR", R3h["v4"], R3h, "0,015 < 0,10; N 30 >= 5")
    # (4) aynı düz bölgenin 12 mumluk hali: günlükte G3 YOK (12 < 15), haftalıkta (alt sınır 5) VAR
    d4 = _z4_sent([(300, 100.0, 0.04), (12, 100.0, 0.015)])
    R4 = g(d4, 300, 311, "gunluk")
    R4h = g(d4, 300, 311, "haftalik", 5)
    ekle("(4) 12 mum: günlükte G3 YOK -> v4 YOK", (not R4["G3"]) and (not R4["v4"]) and R4["G1"] and R4["G2"], R4, "12 < 15")
    ekle("(4h) 12 mum haftalık (alt sınır 5): v4 VAR", R4h["v4"], R4h, "12 >= 5")
    # (4s) G3 sınırı: N 15 VAR, N 14 YOK (günlük); haftalık alt sınır 5: N 5 VAR, N 4 YOK
    d5 = _z4_sent([(300, 100.0, 0.04), (15, 100.0, 0.015)])
    ekle("(4s) günlük N 15: G3 VAR; N 14: G3 YOK", g(d5, 300, 314, "gunluk")["G3"] and not g(d5, 301, 314, "gunluk")["G3"],
         [g(d5, 300, 314, "gunluk")["N"], g(d5, 301, 314, "gunluk")["N"]], "15 >= 15; 14 < 15")
    ekle("(4s-h) haftalık N 5: G3 VAR; N 4: G3 YOK", g(d5, 310, 314, "haftalik", 5)["G3"] and not g(d5, 311, 314, "haftalik", 5)["G3"],
         [5, 4], "5 >= 5; 4 < 5")
    # G1 sınırı: boy tam 0,05 -> YOK (< şartı); 0,049 -> VAR
    d6 = _z4_sent([(20, 100.0, 0.05)])
    d6["High"], d6["Low"] = 102.5, 97.5            # tam 5 / 100 (C x 1,025 kayan noktada 0,05'in altına düşer)
    d6b = _z4_sent([(20, 100.0, 0.049)])
    ekle("(G1 sınırı) boy 0,05: YOK; 0,049: VAR", (not g(d6, 0, 19, "gunluk")["G1"]) and g(d6b, 0, 19, "gunluk")["G1"],
         [g(d6, 0, 19, "gunluk")["boy"], g(d6b, 0, 19, "gunluk")["boy"]], "0,05 < 0,05 yanlış; 0,049 < 0,05")
    # sızıntılı kopya ayrıştırıyor mu: (2b) serisinde t = 22 (N 23, üçte bir 7): gerçek son üçte bir mum 16..22 (5 mum 90, 2 mum 99,5;
    #      ortanca 90 -> -0,10); sızıntılı kopya t + 5 = 27'ye kadar okur: mum 21..27 hepsi 99,5 -> -0,005
    H2, L2, C2 = d2b["High"].to_numpy(float), d2b["Low"].to_numpy(float), d2b["Close"].to_numpy(float)
    a_ = z4_v4_g(H2, L2, C2, 0, 22, "gunluk", 5)
    b_ = z4_v4_g(H2, L2, C2, 0, 22, "gunluk", 5, _sizinti=True)
    ekle("(sızıntı) t 22: gerçek KAYMA son üçte bir 16..22, sızıntılı 21..27", abs(a_["kayma"] - (90 / 100 - 1)) < 1e-12
         and abs(b_["kayma"] - (99.5 / 100 - 1)) < 1e-12, [a_["kayma"], b_["kayma"]], "gerçek: 9 mumun ortancası 90 -> -0,10; sızıntılı 99,5 -> -0,005")
    # (3z) v3 tespit zinciri: (3) serisinde v3 düz bölgeyi bulur ve son mumda açık + geçerli; v4 VAR. (1)'in boyu öncesiyle aynı: v3 bölge yok.
    ZS = _z4_zs()
    for ad_, df_, bek in (("(3z) v3 zinciri: düz bölge açık + geçerli, v4 VAR", d3, True),):
        V = Z3.z3_seriler(df_)
        x = V["gunluk"]
        T = ZS.zs_tara(x, V["haftalik"], 10)
        q = T["durum"][-1]
        ok = bool(q[0] and q[4])
        v4 = ok and z4_v4_g(x["High"].to_numpy(float), x["Low"].to_numpy(float), x["Close"].to_numpy(float), int(q[1]), len(x) - 1, "gunluk", 10)["v4"]
        ekle(ad_, v4 == bek, {"v3_acik_gecerli": ok, "s": int(q[1]), "v4": bool(v4)}, "v3 düz bölgeyi s = 300'de başlatır")
    return out


def _z4_ornekler_b() -> List[Dict[str, Any]]:
    """EK B2 b: Cemal'in tarihli örnekleri. Kaynak (anahtar dosyası açılmaz): CEMAL_BOLGELER.json B02 (TEHOL 2024 kutusu) ve B01 (BINBN);
    kucuk_mum_ornekler.json cemal_bollinger SENIN_KUTUN_2 (TEHOL 2026 kutusu); cemal_zemin_v3 T4 (G24'ü içeren v3 bölgesi) ve T6 (G25 + G26)."""
    J = _z4_ornek()
    CB = {b["kimlik"]: b for b in json.load(open(Z4_CEMAL_BOLGE, encoding="utf-8"))["bolgeler"]}
    BO = [o for o in J["cemal_bollinger_2026_12_07"]["isaretler"] if o["no"].startswith("SENIN_KUTUN_2")]
    V3 = {p["sayfa"]: p for p in J["cemal_zemin_v3_2026_12_07"]["sayfalar"]}
    if "B01" not in CB or "B02" not in CB or len(BO) != 1 or "T4" not in V3 or "T6" not in V3:
        raise Z4Hata("Cemal'in tarihli örnekleri kaynaklarda bulunamadı", 4)
    if CB["B02"]["hisse"] != "TEHOL" or CB["B01"]["hisse"] != "BINBN" or CB["B01"]["periyot"] != "1D":
        raise Z4Hata("CEMAL_BOLGELER beklenen satırlar değil", 4)
    out = []
    kutular = (("TEHOL 2024 kutusu", "TEHOL", CB["B02"]["ilk_mum"], CB["B02"]["son_mum"]), ("TEHOL 2026 kutusu", "TEHOL", BO[0]["ilk"], BO[0]["son"]))
    for ad, h, i, s in kutular:
        for per in ("haftalik", "gunluk"):
            out.append({"ad": f"{ad} {'haftalık' if per == 'haftalik' else 'günlük'}", "hisse": h, "periyot": per, "ilk": i, "son": s, "v3": False})
    out.append({"ad": "BINBN günlük", "hisse": "BINBN", "periyot": "gunluk", "ilk": CB["B01"]["ilk_mum"], "son": CB["B01"]["son_mum"], "v3": False})
    for kim, ad in (("T4", "TEHOL v3 bölgesi (G24'ü içeren)"), ("T6", "TEHOL v3 bölgesi (G25 + G26'yı içeren)")):
        p = V3[kim]
        if p["hisse"] != "TEHOL" or p["periyot"] != "gunluk":
            raise Z4Hata(f"beklenmeyen v3 sayfası: {kim}", 4)
        out.append({"ad": ad, "hisse": "TEHOL", "periyot": "gunluk", "ilk": p["ilk"], "son": p["son"], "v3": True})
    return out


def z4_v4test_b() -> List[Dict[str, Any]]:
    """Her örnek: veri son mumda fiziksel kesik (z4_kesik_seri; v3 ile aynı hazırlık), G1 / G2 (+ v3 bölgelerinde G3 ve v3 açık / geçerli)."""
    BV = _z4_bist_veri()
    out = []
    for o in _z4_ornekler_b():
        d_raw, tehol = BV[o["hisse"]]
        son_t = pd.Timestamp(o["son"])
        kes = z4_cuma(son_t) if o["periyot"] == "haftalik" else son_t
        V = z4_kesik_seri(d_raw, kes, tehol)
        x = V[o["periyot"]]
        s, e = z4_pencere(x, o["periyot"], o["ilk"], o["son"])
        if s is None or e != len(x) - 1:
            raise Z4Hata(f"örnek penceresi kesik serinin sonu değil: {o['ad']}", 4)
        H, L, C, O = (x[k].to_numpy(float) for k in ("High", "Low", "Close", "Open"))
        G = z4_v4_g(H, L, C, s, e, o["periyot"], Z4_V4["bist_h"])
        v3 = None
        if o["v3"]:
            T = Z3.z3_tara(x, Z3.z3_sw(x.index, V["haftalik"]))
            q = T["durum"][-1]
            v3 = {"acik": bool(q[0]), "s_ayni": bool(q[0] and int(q[1]) == s), "gecerli": bool(q[4])}
        gec = G["G1"] and G["G2"] and (G["G3"] if o["v3"] else True) and (v3 is None or (v3["acik"] and v3["s_ayni"] and v3["gecerli"]))
        out.append({"ad": o["ad"], "periyot": o["periyot"], "ilk": str(x.index[s].date()), "son": str(x.index[e].date()), "N": G["N"],
                    "boy": G["boy"], "kayma": G["kayma"], "esik_g2": -G["boy"], "G1": G["G1"], "G2": G["G2"], "G3": G["G3"],
                    "G3_sart": bool(o["v3"]), "govde": _z4_govde(O, C, s, e), "v3": v3, "gecti": bool(gec)})
    return out


def z4_v4_kesik_karar(d_raw: pd.DataFrame, tarih: pd.Timestamp, ad: str) -> Dict[str, Any]:
    """Veri `tarih`te FİZİKSEL kesilir; Ç358 hazırlığı (zs_seriler) + v3 tarama; son mumda v3 açık / geçerli ise v4 (G1 / G2 / G3)."""
    ZS = _z4_zs()
    S = ZS.zs_seriler(d_raw[d_raw.index <= tarih])
    pseri, bn = ZS.ZS_PERLER[ad]
    x = S["V"][pseri]
    T = ZS.zs_tara(x, S["V"]["haftalik"], bn)
    q = T["durum"][-1]
    t = len(x) - 1
    if not (q[0] and q[4]):
        return {"tarih": x.index[t], "t": t, "v3": False, "s": -1, "v4": False}
    G = z4_v4_g(x["High"].to_numpy(float), x["Low"].to_numpy(float), x["Close"].to_numpy(float), int(q[1]), t, pseri, bn)
    return {"tarih": x.index[t], "t": t, "v3": True, "s": int(q[1]), "v4": bool(G["v4"])}


def _z4_kesme_is(arg: Tuple[str, List[Tuple[str, int]]]) -> Dict[str, Any]:
    sym, noktalar = arg
    try:
        d_raw = _Z4_B_VERI[sym]
        D = z4_abd_durum(d_raw)
        fark = fark_s = 0
        n = 0
        v3n = v4n = 0
        for ad, t in noktalar:
            P = D["per"][ad]
            x = P["x"]
            H, L, C = (x[k].to_numpy(float) for k in ("High", "Low", "Close"))
            v3 = bool(P["ac"][t] and P["gc"][t])
            s = int(P["sx"][t]) if v3 else -1
            v4 = v4s = False
            if v3:
                v4 = z4_v4_g(H, L, C, s, t, P["pseri"], P["bn"])["v4"]
                v4s = z4_v4_g(H, L, C, s, t, P["pseri"], P["bn"], _sizinti=True)["v4"]
            K = z4_v4_kesik_karar(d_raw, x.index[t], ad)
            if K["t"] != t or K["tarih"] != x.index[t]:
                raise Z4Hata(f"kesik seride mum dizini farklı ({sym} {ad} {t})")
            n += 1
            v3n += int(v3)
            v4n += int(v4)
            fark += int((K["v3"], K["s"], K["v4"]) != (v3, s, v4))
            fark_s += int((K["v3"], K["s"], K["v4"]) != (v3, s, v4s))
        return {"sym": sym, "n": n, "fark": fark, "fark_sizinti": fark_s, "v3": v3n, "v4": v4n, "hata": None}
    except Exception as e:  # noqa: BLE001
        return {"sym": sym, "n": 0, "fark": 0, "fark_sizinti": 0, "v3": 0, "v4": 0, "hata": f"{type(e).__name__}: {e}"}


def z4_v4test_c() -> Dict[str, Any]:
    """Kesme testi: rastgele 20 ABD hissesi (tohum 20261207) x 50 karar anı (her periyotta 25; her periyotun yarısı (13) v3 açık / geçerli
    mumlardan, kalanı 2016 sonrası bütün mumlardan; yerine koymadan)."""
    import multiprocessing as mp
    ZS = _z4_zs()
    VERI = _z4_abd_fiyat()
    rng = np.random.default_rng(Z4_V4["tohum"])
    semboller = sorted(VERI)
    sec: List[Tuple[str, List[Tuple[str, int]]]] = []
    bas = pd.Timestamp(Z4_V4["olay_bas"])
    deneme = 0
    while len(sec) < Z4_V4["kesme_hisse"]:
        deneme += 1
        if deneme > 2000:
            raise Z4Hata("kesme testi: yeterli hisse seçilemedi", 4)
        sym = semboller[int(rng.integers(len(semboller)))]
        if sym in {a for a, _ in sec}:
            continue
        D = z4_abd_durum(VERI[sym])
        nok: List[Tuple[str, int]] = []
        ok = True
        for ad in Z4_PERLER_B:
            P = D["per"].get(ad)
            if P is None:
                ok = False
                break
            ix = np.flatnonzero(P["x"].index >= bas)
            if len(ix) < 25:
                ok = False
                break
            v3i = ix[(P["ac"][ix]) & (P["gc"][ix])]
            k1 = min(13, len(v3i))
            a1 = rng.choice(v3i, k1, replace=False) if k1 else np.array([], int)
            kalan = np.setdiff1d(ix, a1)
            a2 = rng.choice(kalan, 25 - k1, replace=False)
            nok += [(ad, int(t)) for t in sorted(np.concatenate([a1, a2]).tolist())]
        if ok:
            sec.append((sym, nok))
    _Z4_B_VERI.clear()
    _Z4_B_VERI.update({s: VERI[s] for s, _ in sec})
    ctx = mp.get_context("fork")
    with ctx.Pool(Z4_V4["is_n"]) as pool:
        R = pool.map(_z4_kesme_is, sec)
    hata = [r for r in R if r["hata"]]
    if hata:
        raise Z4Hata(f"kesme testi hata: {hata[:3]}", 4)
    _ = ZS
    return {"hisse": len(R), "karar": sum(r["n"] for r in R), "v3_acik_gecerli": sum(r["v3"] for r in R), "v4": sum(r["v4"] for r in R),
            "fark": sum(r["fark"] for r in R), "fark_sizinti": sum(r["fark_sizinti"] for r in R)}


def z4_v4test() -> Dict[str, Any]:
    t0 = time.time()
    _z4_b_kapi()
    A = z4_v4test_a()
    log_z4.info("v4test a: %d / %d", sum(x["gecti"] for x in A), len(A))
    B = z4_v4test_b()
    log_z4.info("v4test b: %d / %d", sum(x["gecti"] for x in B), len(B))
    R: Dict[str, Any] = {"surum": Z4_SURUM_B, "a": A, "b": B, "c": None, "gecti": False}
    if not all(x["gecti"] for x in A):
        _z4_json(Z4_V4TEST, R)
        raise Z4Hata("v4test a (sentetik) geçmedi", 6)
    if not all(x["gecti"] for x in B):
        R["dur"] = "Cemal'in tarihli örneklerinden biri G1 / G2 (/ G3) kapısından kaldı: DUR (kusur kapıdadır); nufus koşmaz"
        _z4_json(Z4_V4TEST, R)
        raise Z4Hata(R["dur"], 7)
    C = z4_v4test_c()
    R["c"] = C
    log_z4.info("v4test c: %s", C)
    R["gecti"] = bool(C["fark"] == 0 and C["fark_sizinti"] > 0)
    R["sure_sn"] = round(time.time() - t0, 1)
    R["sha"] = subprocess.run(["git", "hash-object", _Z4_DOSYA], capture_output=True, text=True).stdout.strip()
    _z4_json(Z4_V4TEST, R)
    if not R["gecti"]:
        raise Z4Hata(f"v4test c (kesme) geçmedi: fark {C['fark']}, sızıntılı fark {C['fark_sizinti']}", 8)
    return R


def _z4_v4test_kapi() -> None:
    if not os.path.exists(Z4_V4TEST):
        raise Z4Hata("önce `v4test` (EXIT 0)", 3)
    R = json.load(open(Z4_V4TEST, encoding="utf-8"))
    sha = subprocess.run(["git", "hash-object", _Z4_DOSYA], capture_output=True, text=True).stdout.strip()
    if not R.get("gecti") or R.get("sha") != sha:
        raise Z4Hata("v4test geçmemiş ya da kod v4test'ten sonra değişmiş: önce `v4test`", 3)


# ------------------------------------------------------------ 8c) nufus
def z4_nufus() -> Dict[str, Any]:
    import multiprocessing as mp
    t0 = time.time()
    _z4_b_kapi()
    _z4_v4test_kapi()
    VERI = _z4_abd_fiyat()
    semboller = sorted(VERI)
    _Z4_B_VERI.clear()
    _Z4_B_VERI.update(VERI)
    rows: List[Dict[str, Any]] = []
    bitler: Dict[str, Any] = {}
    hata: Dict[str, str] = {}
    ctx = mp.get_context("fork")
    with ctx.Pool(Z4_V4["is_n"]) as pool:
        for i, (sym, r, b, h) in enumerate(pool.imap_unordered(_z4_nufus_is, semboller, chunksize=4)):
            if h:
                hata[sym] = h
            else:
                rows += r
                bitler[sym] = b
            if (i + 1) % 250 == 0:
                log_z4.info("nufus: %d / %d (%.0f sn)", i + 1, len(semboller), time.time() - t0)
    if hata:
        raise Z4Hata(f"nufus: {len(hata)} hissede hata, ör. {list(hata.items())[:3]}", 4)
    N = pd.DataFrame(rows)
    pd.to_pickle({"N": N, "bit": bitler}, os.path.join(Z4_DIR, "nufus_v4_ham.pkl"))   # karşılaştırma öncesi ham çıktı (yeniden koşu maliyeti)
    # Ç358 olay csv'siyle karşılaştırma (csv yalnız tekil-atılmamış olayları taşır: zs_rapor C[~tekil_atildi]); günlük / haftalık; ilk + tarih
    D = pd.read_csv(Z4_ABD_OLAY)
    G = D[(D["tur"] == "G") & D["periyot"].isin(list(Z4_PERLER_B))].copy()
    Nt = N[~N["tekil_atildi"].astype(bool)]
    k_csv = set(zip(G["hisse"], G["periyot"], G["ilk"], G["tarih"]))
    k_yeni = set(zip(Nt["hisse"], Nt["periyot"], Nt["ilk"], Nt["tarih"]))
    fark = len(k_csv ^ k_yeni)
    if fark or len(G) != len(Nt):
        raise Z4Hata(f"v3 bölgeleri Ç358 olay csv'siyle tutmuyor: fark {fark} (csv {len(G)}, yeni {len(Nt)}); DUR", 4)
    # ek: Ç358'in ham olay dosyası (tekil atılanlar dahil; scratchpad) varsa onunla da
    fark_ham = None
    yol_ham = os.path.join(ZM.ZM_SCR, "zemin_sonra_abd", "olay.pkl")
    if os.path.exists(yol_ham):
        X = pd.read_pickle(yol_ham)["olay"]
        X = X[(X["tur"] == "G") & X["periyot"].isin(list(Z4_PERLER_B))]
        k_ham = set(zip(X["hisse"], X["periyot"], [str(pd.Timestamp(v).date()) for v in X["ilk"]], [str(pd.Timestamp(v).date()) for v in X["tarih"]],
                        X["tekil_atildi"].astype(bool)))
        fark_ham = len(k_ham ^ set(zip(N["hisse"], N["periyot"], N["ilk"], N["tarih"], N["tekil_atildi"].astype(bool))))
        if fark_ham:
            raise Z4Hata(f"v3 bölgeleri Ç358 ham olay dosyasıyla tutmuyor: fark {fark_ham}; DUR", 4)
    bay = G.set_index(["hisse", "periyot", "ilk", "tarih"])[["likit", "bayrak", "devralma", "ufuk_var", "sira_P1"]]
    N = N.join(bay, on=["hisse", "periyot", "ilk", "tarih"])
    for c in ("likit", "bayrak", "devralma", "ufuk_var"):
        N[c] = N[c].fillna(False).astype(bool)
    N["suz"] = N["likit"] & ~N["bayrak"] & ~N["devralma"] & ~N["tekil_atildi"].astype(bool)
    N["e4"] = N["suz"] & N["ufuk_var"] & N["sira_P1"].notna()
    if (N["hata"].astype(str) != "").any():
        raise Z4Hata(f"tam seride bölgesi bulunmayan G olayı: {int((N['hata'].astype(str) != '').sum())}", 4)
    N.to_csv(Z4_NUFUS_CSV, index=False)
    pd.to_pickle(bitler, Z4_NUFUS_PKL)
    O = z4_nufus_ozet(N)
    O.update({"karsilastirma": {"csv_G": len(G), "yeni_G": int(len(Nt)), "yeni_G_tekil_dahil": int(len(N)), "fark": fark, "fark_ham": fark_ham,
                                "tam_seri_sonu_farkli": int((~N["e_tam_ayni"].astype(bool)).sum()),
                                "tam_seride_bolge_yok": int(N["e_tam"].isna().sum()), "zincir_kesildi": int(N["zincir_kesildi"].astype(bool).sum())},
              "sure_sn": round(time.time() - t0, 1)})
    _z4_json(Z4_NUFUS_OZET, O)
    open(Z4_NUFUS_MD, "w", encoding="utf-8").write(z4_nufus_md(O))
    return O


def _z4_med(v: pd.Series) -> Optional[float]:
    v = pd.to_numeric(v, errors="coerce").dropna()
    return float(v.median()) if len(v) else None


def z4_nufus_ozet(N: pd.DataFrame) -> Dict[str, Any]:
    O: Dict[str, Any] = {"tablo": {}, "kapi": {}, "dusen": {}, "boy": {}, "adlar": [], "e4": {}}
    for grup, M in (("suz", N[N["suz"]]), ("e4", N[N["e4"]])):
        for per in Z4_PERLER_B:
            X = M[M["periyot"] == per]
            v3g = X["v3_gecerli_olgun"].astype(bool)
            v4 = X["v4_olgun"].astype(bool)
            ilk = X["v4_ilk"].fillna("").astype(str) != ""
            satir = {"v3_bolge": int(len(X)), "v3_gecerli_olgun": int(v3g.sum()), "v4_olgun": int(v4.sum()), "v4_ilk_goren": int(ilk.sum()),
                     "v4_ilk_goren_olgunda_degil": int((ilk & ~v4).sum())}
            if grup == "e4":
                O["e4"][per] = satir
                continue
            O["tablo"][per] = satir
            Y = X[v3g]
            g1, g2, g3 = ~Y["G1"].astype(bool), ~Y["G2"].astype(bool), ~Y["G3"].astype(bool)
            O["kapi"][per] = {"taban": int(len(Y)), "G1_kalan": int(g1.sum()), "G2_kalan": int(g2.sum()), "G3_kalan": int(g3.sum()),
                              "yalniz_G1": int((g1 & ~g2 & ~g3).sum()), "yalniz_G2": int((~g1 & g2 & ~g3).sum()), "yalniz_G3": int((~g1 & ~g2 & g3).sum()),
                              "birden_fazla": int(((g1.astype(int) + g2.astype(int) + g3.astype(int)) >= 2).sum()),
                              "v4_elenen": int((~Y["v4_olgun"].astype(bool)).sum())}
            dus = pd.to_numeric(Y["d63"], errors="coerce") <= Z4_V4["dusen"]
            dvar = pd.to_numeric(Y["d63"], errors="coerce").notna()
            O["dusen"][per] = {k: {"n": int(m.sum()), "v4": int((m & Y["v4_olgun"].astype(bool)).sum()),
                                   "G1_kalan": int((m & ~Y["G1"].astype(bool)).sum()), "G2_kalan": int((m & ~Y["G2"].astype(bool)).sum())}
                               for k, m in (("dusen", dus & dvar), ("dusmeyen", ~dus & dvar), ("d63_yok", ~dvar))}
            K, E_ = Y[Y["v4_olgun"].astype(bool)], Y[~Y["v4_olgun"].astype(bool)]
            O["boy"][per] = {"kalan_n": int(len(K)), "kalan_boy": _z4_med(K["boy"]), "kalan_govde": _z4_med(K["govde"]),
                             "elenen_n": int(len(E_)), "elenen_boy": _z4_med(E_["boy"]), "elenen_govde": _z4_med(E_["govde"])}
    A = N[N["hisse"].isin(Z4_ADLAR)].sort_values(["hisse", "periyot", "ilk"])
    for _, r in A.iterrows():
        O["adlar"].append({"hisse": r["hisse"], "periyot": r["periyot"], "ilk": r["ilk"], "olgun": r["olgun"], "suz": bool(r["suz"]),
                           "N": int(r["N"]), "boy": float(r["boy"]), "govde": float(r["govde"]), "kayma": float(r["kayma"]),
                           "d63": None if pd.isna(r["d63"]) else float(r["d63"]), "v3_gecerli_olgun": bool(r["v3_gecerli_olgun"]),
                           "G1": bool(r["G1"]), "G2": bool(r["G2"]), "G3": bool(r["G3"]), "v4_olgun": bool(r["v4_olgun"]),
                           "v4_ilk": str(r["v4_ilk"]) if isinstance(r["v4_ilk"], str) else ""})
    return O


def _z4_y(v: Any, k: int = 1) -> str:
    """Yüzde, virgüllü."""
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "-"
    return f"{100 * v:.{k}f}".replace(".", ",")


def _z4_yp(v: Any, k: int = 1) -> str:
    """'%x,x' / '-%x,x'."""
    s = _z4_y(v, k)
    return s if s == "-" else (f"-%{s[1:]}" if s.startswith("-") else f"%{s}")


def z4_nufus_md(O: Dict[str, Any]) -> str:
    L: List[str] = []
    a = L.append
    PA = {"gunluk": "günlük", "haftalik": "haftalık"}
    a(f"# KÜÇÜK MUM · ZEMİN v4 · ABD NÜFUSU (B aşaması `nufus`) · {Z4_ETIKET}")
    a("")
    a("Kaynak: Ç358 evreni ve dönemi (fiyat_2013.pkl; 3.749 hisse; olaylar 2016 - 2026-08-31). v3 bölgeleri Ç358 yoluyla yeniden üretildi; "
      f"olay csv'sindeki G satırlarıyla (tekil atılmamış; hisse, periyot, ilk, tarih) fark {O['karsilastirma']['fark']} (csv {O['karsilastirma']['csv_G']}, "
      f"yeniden {O['karsilastirma']['yeni_G']}); tekil atılanlar dahil Ç358 ham olay dosyasıyla fark {O['karsilastirma']['fark_ham']} "
      f"({O['karsilastirma']['yeni_G_tekil_dahil']} olay). Süzgeç: likit, bayrak / devralma / tekil dışı. v4 tanımı EK B1 (G1 / G2 / G3). "
      "OLGUN an = bölgenin son mumu (gerçek zaman: bölgenin açık kaldığı son mumdaki son küçük mum). Getiri / sonrası ölçülmedi.")
    a("")
    a("## 1. Periyot x bölge sayısı")
    a("")
    a("| periyot | v3 bölge | olgun anda v3-geçerli | olgun anda v4-geçerli | v4 ilk görüşü olan | v4 gördü, olgunda değil |")
    a("|---|---|---|---|---|---|")
    for per in Z4_PERLER_B:
        t = O["tablo"][per]
        a(f"| {PA[per]} | {t['v3_bolge']} | {t['v3_gecerli_olgun']} | {t['v4_olgun']} | {t['v4_ilk_goren']} | {t['v4_ilk_goren_olgunda_degil']} |")
    a("")
    a("Ç358'in ölçülen alt nüfusu (ayrıca ufuk var + sıra ölçüsü var; 1.308 / 948):")
    a("")
    a("| periyot | v3 bölge | olgun anda v3-geçerli | olgun anda v4-geçerli | v4 ilk görüşü olan |")
    a("|---|---|---|---|---|")
    for per in Z4_PERLER_B:
        t = O["e4"][per]
        a(f"| {PA[per]} | {t['v3_bolge']} | {t['v3_gecerli_olgun']} | {t['v4_olgun']} | {t['v4_ilk_goren']} |")
    a("")
    a("## 2. Kapı başına kalan (olgun anda v3-geçerli bölgeler içinde)")
    a("")
    a("| periyot | taban | G1'den kalan | G2'den kalan | G3'ten kalan | yalnız G1 | yalnız G2 | yalnız G3 | 2+ kapı | v4'ün elediği |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for per in Z4_PERLER_B:
        k = O["kapi"][per]
        a(f"| {PA[per]} | {k['taban']} | {k['G1_kalan']} | {k['G2_kalan']} | {k['G3_kalan']} | {k['yalniz_G1']} | {k['yalniz_G2']} | "
          f"{k['yalniz_G3']} | {k['birden_fazla']} | {k['v4_elenen']} |")
    a("")
    a("## 3. Düşen (olgun mumdan önceki 63 günlük mumda ham kapanış değişimi <= -%20) / düşmeyen")
    a("")
    a("| periyot | grup | bölge (v3-geçerli) | v4-geçerli | G1'den kalan | G2'den kalan |")
    a("|---|---|---|---|---|---|")
    for per in Z4_PERLER_B:
        for k, ad in (("dusen", "düşen"), ("dusmeyen", "düşmeyen"), ("d63_yok", "63 gün yok")):
            x = O["dusen"][per][k]
            a(f"| {PA[per]} | {ad} | {x['n']} | {x['v4']} | {x['G1_kalan']} | {x['G2_kalan']} |")
    a("")
    a("## 4. Yüzde boy / gövde ortancası (olgun anda; v3-geçerli bölgeler)")
    a("")
    a("| periyot | v4 kalan n | boy | gövde | v4 elenen n | boy | gövde |")
    a("|---|---|---|---|---|---|---|")
    for per in Z4_PERLER_B:
        b = O["boy"][per]
        a(f"| {PA[per]} | {b['kalan_n']} | {_z4_yp(b['kalan_boy'])} | {_z4_yp(b['kalan_govde'])} | {b['elenen_n']} | {_z4_yp(b['elenen_boy'])} | "
          f"{_z4_yp(b['elenen_govde'])} |")
    a("")
    a("## 5. EMPD, DRK, FLGT, HUMA, ALGN bölgeleri (bütün G olayları; süzgeç sütunu ayrı)")
    a("")
    a("| hisse | periyot | ilk | olgun | süzgeçte | N | boy | gövde | KAYMA | 63 gün | v3-geçerli | G1 | G2 | G3 | v4 olgunda | v4 ilk görüş |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    ev = {True: "evet", False: "hayır"}
    for r in O["adlar"]:
        a(f"| {r['hisse']} | {PA[r['periyot']]} | {r['ilk']} | {r['olgun']} | {ev[r['suz']]} | {r['N']} | {_z4_yp(r['boy'])} | {_z4_yp(r['govde'])} | "
          f"{_z4_yp(r['kayma'])} | {_z4_yp(r['d63'])} | {ev[r['v3_gecerli_olgun']]} | {'geçti' if r['G1'] else 'kaldı'} | "
          f"{'geçti' if r['G2'] else 'kaldı'} | {'geçti' if r['G3'] else 'kaldı'} | {ev[r['v4_olgun']]} | {r['v4_ilk'] or '-'} |")
    a("")
    a("## 6. Sınırlar")
    a("")
    a("- Evren yaşayan hisseler (batan şirket yok). 63 gün değişimi ham (boşluk düzeltmesiz) günlük kapanıştan; v4 ölçüleri tespit serisinden (oransal).")
    a("- 'v4 ilk görüş' = v3 bölgesi açık ve geçerliyken, ilk mumdan t'ye kadarki mumlarla v4'ün ilk tuttuğu mum (v3 ilk görüşünden olgun ana kadar).")
    a("")
    return "\n".join(L)


# ------------------------------------------------------------ 8d) kor (levha + kör PDF)
def _z4_tr(v: float, k: int = 1) -> str:
    return f"{100 * v:.{k}f}".replace(".", ",")


def _z4_baslik(no: str, pseri: str, boy: float, govde: float, N: int) -> str:
    return f"{no} · {'günlük' if pseri == 'gunluk' else 'haftalık'} · bölge mumu boyu %{_z4_tr(boy)}; gövde %{_z4_tr(govde)}; {N} mum"


def _z4_liq(d: pd.DataFrame, tarih: pd.Timestamp) -> float:
    gv = d[(d["Volume"] > 0) & (d["High"] > d["Low"]) & (d.index <= tarih)].tail(Z4_V4["likit_gun"])
    if len(gv) < Z4_V4["likit_gun"]:
        return np.nan
    return float((gv["Close"] * gv["Volume"]).median())


def z4_hucre_hazirla(d_raw: pd.DataFrame, pseri: str, son_tarih: pd.Timestamp, ilk_tarih: pd.Timestamp, kol: str, bn: int) -> Dict[str, Any]:
    """Veri bölgenin son mumunda FİZİKSEL kesilir (Ç358 hazırlığı); çizilen seri = ölçülen seri. A / B: v3 kesik seride yeniden taranır,
    son mumda açık + geçerli ve aynı başlangıç olmalı; kutu = v3'ün küçük mumlarının gövdeleri. C: kutu = penceredeki bütün gövdeler."""
    ZS = _z4_zs()
    S = ZS.zs_seriler(d_raw[d_raw.index <= son_tarih])
    x = S["V"][pseri]
    e = len(x) - 1
    if x.index[e] != son_tarih:
        raise Z4Hata(f"kesik seri son mumu bölge sonu değil ({son_tarih.date()})")
    s = int(np.flatnonzero(x.index == ilk_tarih)[0]) if (x.index == ilk_tarih).any() else -1
    if s < 0:
        raise Z4Hata("kesik seride bölge ilk mumu yok")
    O, H, L, C = (x[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    v3 = None
    if kol in ("A", "B"):
        T = ZS.zs_tara(x, S["V"]["haftalik"], bn)
        q = T["durum"][-1]
        if not (q[0] and q[4] and int(q[1]) == s):
            raise Z4Hata(f"kesik seride v3 bölgesi son mumda açık / geçerli değil ({kol})")
        r = [r for r in T["bolge"] if r["s"] == s][0]
        ki = [i for i in r["kuc_idx"] if i <= e]
        lo = float(min(min(O[i], C[i]) for i in ki))
        hi = float(max(max(O[i], C[i]) for i in ki))
        v3 = True
    else:
        lo = float(np.minimum(O[s:e + 1], C[s:e + 1]).min())
        hi = float(np.maximum(O[s:e + 1], C[s:e + 1]).max())
    G = z4_v4_g(H, L, C, s, e, pseri, bn)
    W = Z4_V4["cerceve"][pseri]
    a0 = s - W
    if a0 < 0:
        raise Z4Hata("çerçeve dolu değil")
    return {"x": x.iloc[:e + 1], "a0": a0, "s": s, "e": e, "lo": lo, "hi": hi, "boy": G["boy"], "govde": _z4_govde(O, C, s, e), "N": G["N"],
            "G": G, "v3": v3, "pseri": pseri}


def z4_ciz(ax: Any, h: Dict[str, Any], baslik: str, fs: float = 11) -> None:
    """Doğrusal eksen; gri Bollinger(20, 2) (bütün kesik seriden; çerçeveye kırpılır); mumlar; turuncu kutu; tarih / ad yok."""
    from matplotlib.patches import Rectangle
    x, a0, s, e = h["x"], h["a0"], h["s"], h["e"]
    Cs = x["Close"].astype(float)
    orta = Cs.rolling(20, min_periods=20).mean().to_numpy()[a0:e + 1]
    sd = Cs.rolling(20, min_periods=20).std(ddof=0).to_numpy()[a0:e + 1]
    X = x.iloc[a0:e + 1]
    O, H, L, C = (X[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    i = np.arange(len(X))
    ax.fill_between(i, orta - 2 * sd, orta + 2 * sd, color="0.88", lw=0, zorder=0)
    ax.plot(i, orta + 2 * sd, color="0.6", lw=0.7, zorder=1)
    ax.plot(i, orta - 2 * sd, color="0.6", lw=0.7, zorder=1)
    ax.plot(i, orta, color="0.6", lw=0.6, ls="--", zorder=1)
    yuk = C >= O
    renk = np.where(yuk, "#1b9e77", "#d62728")
    ax.vlines(i, L, H, colors=renk, lw=0.8, zorder=2)
    alt = np.minimum(O, C)
    boy = np.maximum(np.abs(C - O), (H.max() - L.min()) * 0.002)
    ax.bar(i, boy, bottom=alt, width=0.7, color=renk, edgecolor=renk, lw=0.3, zorder=3)
    ax.add_patch(Rectangle((s - a0 - 0.5, h["lo"]), e - s + 1, max(h["hi"] - h["lo"], (H.max() - L.min()) * 0.002),
                           fill=True, facecolor="#ff8c00", alpha=0.12, edgecolor="none", zorder=4))
    ax.add_patch(Rectangle((s - a0 - 0.5, h["lo"]), e - s + 1, max(h["hi"] - h["lo"], (H.max() - L.min()) * 0.002),
                           fill=False, edgecolor="#ff8c00", lw=2.0, zorder=5))
    lo_, hi_ = float(L.min()), float(H.max())
    pad = (hi_ - lo_) * 0.05 if hi_ > lo_ else hi_ * 0.05
    ax.set_ylim(lo_ - pad, hi_ + pad)
    ax.set_xlim(-1, len(X))
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=fs * 0.8)
    ax.set_title(baslik, fontsize=fs)
    ax.grid(axis="y", color="0.92", lw=0.5)


def z4_kor() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    t0 = time.time()
    _z4_b_kapi()
    _z4_v4test_kapi()
    if not (os.path.exists(Z4_NUFUS_CSV) and os.path.exists(Z4_NUFUS_PKL)):
        raise Z4Hata("önce `nufus`", 3)
    ZS = _z4_zs()
    VERI = _z4_abd_fiyat()
    N = pd.read_csv(Z4_NUFUS_CSV)
    BIT = pd.read_pickle(Z4_NUFUS_PKL)
    P = N[N["suz"].astype(bool)].copy()
    uygun = P["cerceve_dolu"].astype(bool) & ~P["cerceve_bosluk"].astype(bool)
    cikan = {per: {"bosluk": int((P["periyot"].eq(per) & P["cerceve_dolu"].astype(bool) & P["cerceve_bosluk"].astype(bool)).sum()),
                   "cerceve_eksik": int((P["periyot"].eq(per) & ~P["cerceve_dolu"].astype(bool)).sum())} for per in Z4_PERLER_B}
    P = P[uygun].sort_values(["periyot", "hisse", "ilk"]).reset_index(drop=True)
    rng = np.random.default_rng(Z4_V4["tohum"])
    sec: List[Dict[str, Any]] = []
    havuz = {}
    for kol in ("A", "B"):
        for j, per in enumerate(Z4_PERLER_B):
            if kol == "A":
                M = P[(P["periyot"] == per) & P["v4_olgun"].astype(bool)]
            else:
                M = P[(P["periyot"] == per) & P["v3_gecerli_olgun"].astype(bool) & ~P["v4_olgun"].astype(bool)]
            k = Z4_V4["kol"][kol][j]
            havuz[f"{kol}_{per}"] = int(len(M))
            if len(M) < k:
                raise Z4Hata(f"{kol} kolu {per}: havuz {len(M)} < {k}", 4)
            ii = rng.choice(len(M), k, replace=False)
            for i in ii:
                r = M.iloc[int(i)]
                sec.append({"kol": kol, "hisse": r["hisse"], "periyot": per, "ilk": r["ilk"], "son": r["olgun"], "N_nufus": int(r["N"]),
                            "v4_nufus": bool(r["v4_olgun"])})
    # C kolu: aynı evren, bölge olmayan pencere; uzunluk A'nın N dağılımından; 2016 - kesim; likit; çerçeve dolu ve boşluksuz
    semboller = sorted(BIT)
    bas = pd.Timestamp(Z4_V4["olay_bas"])
    c_red = {"kisa": 0, "bolge": 0, "likit": 0, "cerceve": 0}
    for j, per in enumerate(Z4_PERLER_B):
        AN = np.array([x["N_nufus"] for x in sec if x["kol"] == "A" and x["periyot"] == per], int)
        k = Z4_V4["kol"]["C"][j]
        pseri, bn = ZS.ZS_PERLER[per]
        alinan = 0
        deneme = 0
        while alinan < k:
            deneme += 1
            if deneme > Z4_V4["c_deneme"]:
                raise Z4Hata(f"C kolu {per}: pencere bulunamadı", 4)
            sym = semboller[int(rng.integers(len(semboller)))]
            Nw = int(AN[int(rng.integers(len(AN)))])
            b = BIT[sym].get(per)
            if b is None:
                c_red["kisa"] += 1
                continue
            S = ZS.zs_seriler(VERI[sym])
            x = S["V"][pseri]
            if len(x) != b["n"]:
                raise Z4Hata("C kolu: seri uzunluğu nüfus koşusundan farklı")
            ac = np.unpackbits(b["ac"])[:b["n"]].astype(bool)
            W = Z4_V4["cerceve"][pseri]
            ix = np.flatnonzero((x.index >= bas) & (np.arange(len(x)) - Nw + 1 - W >= 0))
            if len(ix) == 0:
                c_red["kisa"] += 1
                continue
            t = int(ix[int(rng.integers(len(ix)))])
            s = t - Nw + 1
            if ac[s:t + 1].any():
                c_red["bolge"] += 1
                continue
            if not (_z4_liq(S["d"], x.index[t]) >= Z4_V4["likit_min"]):
                c_red["likit"] += 1
                continue
            dolu, bvar, _ = _z4_cerceve(x, s, t, pseri, BIT[sym]["bos"])
            if not dolu or bvar:
                c_red["cerceve"] += 1
                continue
            if any(z["kol"] == "C" and z["hisse"] == sym and z["periyot"] == per for z in sec):
                continue
            sec.append({"kol": "C", "hisse": sym, "periyot": per, "ilk": str(x.index[s].date()), "son": str(x.index[t].date()), "N_nufus": Nw,
                        "v4_nufus": None})
            alinan += 1
    sira = rng.permutation(len(sec))
    sec = [sec[i] for i in sira]
    hucre: List[Dict[str, Any]] = []
    uyusmaz = 0
    for i, z in enumerate(sec):
        pseri, bn = ZS.ZS_PERLER[z["periyot"]]
        h = z4_hucre_hazirla(VERI[z["hisse"]], pseri, pd.Timestamp(z["son"]), pd.Timestamp(z["ilk"]), z["kol"], bn)
        if z["kol"] in ("A", "B") and (h["G"]["v4"] != z["v4_nufus"] or h["N"] != z["N_nufus"]):
            uyusmaz += 1
        if z["kol"] == "C" and h["N"] != z["N_nufus"]:
            uyusmaz += 1
        z["L"] = f"L{i + 1:03d}"
        z["olcu"] = {"N": h["N"], "boy": h["boy"], "govde": h["govde"], "kayma": h["G"]["kayma"], "G1": h["G"]["G1"], "G2": h["G"]["G2"],
                     "G3": h["G"]["G3"], "v4": h["G"]["v4"], "kutu_lo": h["lo"], "kutu_hi": h["hi"]}
        hucre.append((z, h))
    if uyusmaz:
        raise Z4Hata(f"kesik seride yeniden hesaplanan v4 / N nüfus satırıyla {uyusmaz} hücrede tutmuyor", 4)
    # levhalar
    os.makedirs(Z4_LEVHA_DIR, exist_ok=True)
    for f in os.listdir(Z4_LEVHA_DIR):
        if f.startswith("levha_") and f.endswith(".png"):
            os.remove(os.path.join(Z4_LEVHA_DIR, f))
    hn = Z4_V4["levha_hucre"]
    levhalar = []
    for li in range(0, len(hucre), hn):
        fig, axs = plt.subplots(4, 3, figsize=(24, 30), dpi=100)
        for k, ax in enumerate(axs.flat):
            if li + k >= len(hucre):
                ax.axis("off")
                continue
            z, h = hucre[li + k]
            z4_ciz(ax, h, _z4_baslik(z["L"], h["pseri"], h["boy"], h["govde"], h["N"]), fs=13)
        fig.tight_layout(pad=1.5)
        yol = os.path.join(Z4_LEVHA_DIR, f"levha_{li // hn + 1:02d}.png")
        fig.savefig(yol, dpi=100)
        plt.close(fig)
        levhalar.append(yol)
    _z4_json(Z4_LEVHA_ANAHTAR, {"surum": Z4_SURUM_B, "uyari": "ana model göz etiketini commit etmeden AÇMAZ",
                                "levha": [{k: v for k, v in z.items()} for z, _ in hucre]})
    # kör PDF: levha sırasına göre A ilk 8 + 8, B 2 + 2, C 2 + 2; ayrı tohumla karışık
    secp = []
    for kol in ("A", "B", "C"):
        for j, per in enumerate(Z4_PERLER_B):
            k = Z4_V4["pdf_kol"][kol][j]
            secp += [(z, h) for z, h in hucre if z["kol"] == kol and z["periyot"] == per][:k]
    if len(secp) != 24:
        raise Z4Hata(f"PDF sayfa sayısı {len(secp)} != 24", 4)
    rp = np.random.default_rng(Z4_V4["pdf_tohum"]).permutation(len(secp))
    secp = [secp[i] for i in rp]
    with PdfPages(Z4_KOR_PDF) as pdf:
        fig = plt.figure(figsize=(11.69, 8.27))
        import textwrap
        fig.text(0.07, 0.88, "Küçük mum bölgeleri", fontsize=22, weight="bold", va="top")
        fig.text(0.07, 0.78, "\n".join(textwrap.wrap(Z4_KAPAK, 95)), fontsize=13, va="top", linespacing=1.6)
        pdf.savefig(fig)
        plt.close(fig)
        for p, (z, h) in enumerate(secp, 1):
            fig = plt.figure(figsize=(11.69, 8.27))
            ax = fig.add_axes([0.07, 0.17, 0.90, 0.75])
            z4_ciz(ax, h, _z4_baslik(str(p), h["pseri"], h["boy"], h["govde"], h["N"]), fs=14)
            from matplotlib.patches import Rectangle
            for xk, et in ((0.30, "✓"), (0.60, "✗")):
                fig.add_artist(Rectangle((xk, 0.04), 0.05, 0.07, transform=fig.transFigure, fill=False, lw=1.5, edgecolor="black"))
                fig.text(xk + 0.065, 0.075, et, fontsize=26, va="center")
            pdf.savefig(fig)
            plt.close(fig)
    _z4_json(Z4_PDF_ANAHTAR, {"surum": Z4_SURUM_B, "uyari": "AÇILMAZ", "sayfa": {str(p): z["L"] for p, (z, _) in enumerate(secp, 1)}})
    tarama = z4_pdf_tara(Z4_KOR_PDF, sorted({z["hisse"] for z, _ in hucre}))
    if tarama["bulgu"]:
        raise Z4Hata(f"PDF metninde kimlik izi: {tarama['bulgu'][:5]}", 4)
    O = {"surum": Z4_SURUM_B, "havuz": havuz, "cikan": cikan, "c_red": c_red, "hucre": len(hucre),
         "kol_say": {k: int(sum(z["kol"] == k for z, _ in hucre)) for k in ("A", "B", "C")},
         "levha": levhalar, "pdf": Z4_KOR_PDF, "pdf_sayfa": len(secp) + 1, "pdf_tarama": tarama, "sure_sn": round(time.time() - t0, 1)}
    _z4_json(Z4_KOR_OZET, O)
    return O


def z4_pdf_tara(yol: str, hisseler: List[str]) -> Dict[str, Any]:
    """pdftotext ile metin; hisse adı (2+ harf, sözcük sınırı), tarih kalıbı, e-posta, L numarası aranır. Tek harfli kodlar ayrı sayılır."""
    import re
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", yol, "-"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise Z4Hata(f"pdftotext çalışmadı: {r.stderr[:200]}", 4)
    m = r.stdout
    bulgu = []
    for h in hisseler:
        if len(h) >= 2 and re.search(rf"(?<![A-Za-z0-9]){re.escape(h)}(?![A-Za-z0-9])", m):
            bulgu.append(f"hisse:{h}")
    if re.search(r"\b(19|20)\d{2}[-./]\d{1,2}", m) or re.search(r"\b\d{1,2}[./]\d{1,2}[./](19|20)\d{2}\b", m):
        bulgu.append("tarih")
    if "@" in m:
        bulgu.append("e-posta")
    if re.search(r"\bL\d{3}\b", m):
        bulgu.append("L numarası")
    tek = [h for h in hisseler if len(h) == 1]
    return {"karakter": len(m), "bulgu": bulgu, "tek_harf_kod": len(tek), "sayfa_no_var": all(f"{i} ·" in m for i in (1, 24))}


# ============================================================ 9) ÇAKIŞMA KAPISI + KOMUTLAR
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
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN v4 A aşaması (ölçüm) + B aşaması (v4test / nufus / kor)")
    ap.add_argument("komut", choices=["test", "olc", "v4test", "nufus", "kor"])
    a_ = ap.parse_args()
    kod = 0
    try:
        if a_.komut == "test":
            T_ = z4_test()
            _z4_gunluk("test", 0, f"{sum(b['gecti'] for b in T_['beklenti'])} / {len(T_['beklenti'])}")
        elif a_.komut == "v4test":
            R_ = z4_v4test()
            _z4_gunluk("v4test", 0, f"a {sum(x['gecti'] for x in R_['a'])} / {len(R_['a'])}; b {sum(x['gecti'] for x in R_['b'])} / "
                       f"{len(R_['b'])}; c fark {R_['c']['fark']}, sızıntılı {R_['c']['fark_sizinti']}")
        elif a_.komut == "nufus":
            O_ = z4_nufus()
            _z4_gunluk("nufus", 0, f"fark {O_['karsilastirma']['fark']}, süre {O_['sure_sn']} sn")
        elif a_.komut == "kor":
            O_ = z4_kor()
            _z4_gunluk("kor", 0, f"hücre {O_['hucre']}, PDF {O_['pdf_sayfa']} sayfa, süre {O_['sure_sn']} sn")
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
