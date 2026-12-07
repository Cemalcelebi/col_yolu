# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin3.py - KÜÇÜK MUM "ZEMİN" v3 (EK 1): KUTU YÜKSEKLİĞİ + KUTUYA SIĞAN DEVAM - 7 Aralık 2026

İş tanımları (ön kayıt, commit'li, bağlayıcı):
  arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_EK_2026-12-07.md (a9b32ed; E1 - E7)
  arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_2026-12-07.md (v2; §2 veri, §6 çizim dili, §8 yasaklar aynen)
Tanım (E2; günlükte ve haftalıkta aynı; her karar yalnız o muma kadarki veriyle):
  a = H - L; b = a / C; M250_t = t dahil son 250 geçerli mumun b ortancası (en az 60); KÜÇÜK(u; REF): a_u <= 0,50 x REF ve b_u <= M250_u.
  SW_t = t'nin haftasından ÖNCEKİ tamamlanmış son 156 haftanın haftalık (H - L) / C ortancası (en az 52; yoksa başlangıç yok).
  BAŞLANGIÇ: REF_t = önceki 20 geçerli mumun a ortancası; KÜÇÜK(t; REF_t) -> bölge; REF, LIM = 2,50 x SW_t x C_t dondurulur;
             KUTU = kutuya giren küçük mumların gövdeleri [lo; hi].
  SONRAKİ u: küçükse ve gövdesiyle kutu <= LIM -> girer; küçük ama sığmıyorsa bölge 'son'da kapanır, arama u'dan sürer.
             küçük değilse: C_u [hi - LIM; lo + LIM] dışında ya da u - son >= 20 -> kapanır, arama u'dan sürer; aksi halde beklenir.
  GEÇERLİ: n >= 10; k >= n / 2; dip savunması (ikinci yarı en düşük L >= ilk yarı en düşük L x 0,99). Tırmanış / iniş kapısı YOK.
Çalışma tanımıdır, geçerli dedektör DEĞİLDİR; getiri / isabet / bölgeden sonraki hareket ölçülmez, yazılmaz.

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çıktılar KM_SCR/zemin3/):
  python arastirma_cikti/oneri/kucuk_mum_zemin3.py test | indir | kos | pdf
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_Z3 = {k: id(v) for k, v in globals().items()}

try:
    _Z3_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _Z3_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin3.py"))
Z3_KLASOR = os.path.dirname(_Z3_DOSYA)
Z3_KOK = os.path.dirname(os.path.dirname(Z3_KLASOR))
for _p in (Z3_KOK, Z3_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin as ZM          # noqa: E402  (DEĞİŞTİRİLMEZ; veri, düzeltme, dışlama, çizim yardımcıları; KM_SCR=oneri_zemin ister)
ZM.log_zm.disabled = True              # 14. işin günlüğüne yazılmasın
BB, YR = ZM.BB, ZM.YR

Z3_SURUM = "kucuk_mum_zemin3 1.0 (2026-12-07)"
Z3_ETIKET = "2026-12-07"
Z3_DIR = os.path.join(ZM.ZM_SCR, "zemin3")
os.makedirs(Z3_DIR, exist_ok=True)
Z3_ONCEKI_FIYAT = ZM.ZM_YENI_FIYAT                        # 14. işin fiyat dosyası (yalnız okunur)
Z3_ONCEKI_SONUC = ZM.ZM_SONUC                             # 14. işin sonuç dosyası (yalnız okunur; v2 özeti)
Z3_ONCEKI_6 = ["KFEIN", "ASUZU", "TCELL", "ISFIN", "HEDEF", "YBTAS"]
Z3_YENI_FIYAT = os.path.join(Z3_DIR, "fiyat_zemin3.pkl")  # ham fiyat (repoya konmaz)
Z3_RAPOR = os.path.join(Z3_KLASOR, f"KUCUK_MUM_ZEMIN_V3_{Z3_ETIKET}.md")
Z3_CSV = os.path.join(Z3_KLASOR, f"kucuk_mum_zemin_v3_{Z3_ETIKET}.csv")
Z3_PDF = os.path.join(Z3_KLASOR, f"KUCUK_MUM_ZEMIN_V3_{Z3_ETIKET}.pdf")
Z3_TEST = os.path.join(Z3_DIR, "zemin3_test.json")
Z3_INDIR = os.path.join(Z3_DIR, "zemin3_indir.json")
Z3_SONUC = os.path.join(Z3_DIR, "zemin3_sonuc.json")
Z3_PDF_META = os.path.join(Z3_DIR, "zemin3_pdf_meta.json")
Z3_GUNLUK = os.path.join(Z3_DIR, "komut_gunlugu_zemin3.json")
Z3_E: Dict[str, Any] = {"ref_n": 20, "kucuk_k": 0.50, "m_n": 250, "m_min": 60, "sw_n": 156, "sw_min": 52, "lim_k": 2.50,
                        "bekle_n": 20, "bolge_n": 10, "dip_k": 0.99, "kayma": 1.00, "once_n": 60, "bb_n": 20, "bb_k": 2.0,
                        "yeni_n": 6, "yeni_max": 20, "yeni_min_mum": 750, "yeni_tohum": 20261207, "veri_bas": "2013-01-01",
                        "kesme_n": 50, "kesme_tohum": 20261207, "taban_tohum": 7,
                        "yakin_h": 60, "yakin_g": 90, "t_h": 6, "t_g": 8, "t_g_bas": "2024-01-01", "n_g": 2, "n_h": 1, "m_g": 1,
                        "n_son": "2026-08-31", "y_pay": 0.05, "levha_n": 4, "levha_dpi": 80}
Z3_YASAK = ZM.ZM_YASAK + ["arastirma_cikti/oneri/kucuk_mum_zemin.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_EK_2026-12-07.md",
                          "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_GOZ_2026-12-07.md", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_2026-12-07.md",
                          "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_2026-12-07.pdf"]
Z3_HATA: List[str] = [
    "SINIR (hata değil, açık yazılır): kesme denetimi DÜZELTİLMİŞ günlük seriyi keser; bb_duzelt / sermaye işlemi düzeltmesi sondan başa zincirlenir, yani t'den sonraki bir düzeltme t'den önceki fiyat DÜZEYİNİ değiştirir. Tanımdaki bütün ölçüler oransal (a / REF, b, LIM = 2,50 x SW x C, kutu / LIM) olduğu için karar etkilenmez; kesme denetimi bunu ayrıca sınamaz.",
    "ÖNERİ metninde 'yükseliş sonrası üst bölge' sayısı ilk yazımda csv'den okunmadan 18 yazıldı; csv'den sayıldı: 13 / 65; düzeltilip test + kos + pdf yeniden koşuldu."]
Z3_ONERI: List[str] = [
    "KAYMA NOTU HİSSENİN SKALASINA GÖRE: NET, SW x C birimiyle ölçülür; oynak hissede (LYDYE) gözle belirgin aşağı kayan günlük bölge (N6, LYDYE G5 2025-08-21 .. 2025-10-21) NET -0,48 ile not almadı. Kayma eşiği günlükte bölgenin kendi mum boyuyla da yazılabilir (yeni ön kayıt).",
    "KUTU ÜSTÜ / ALTI: kutu yüksekliği şartı yalnız küçük mum gövdelerine uygulanır; küçük olmayan üyeler kutudan taşar (sayfadaki turuncu dikdörtgen küçük mumların L / H aralığı). Ör. LYDYE N7 (73 mum) ve DERHL N5 (46 hafta) başında çöküşün son büyük mumlarını içeriyor.",
    "YER: 65 geçerli bölgenin 13'ü 'yükseliş sonrası üst bölge'; Cemal'in tanımında çöl dipte (6 Aralık 'dip bölgesindeki küçük mumları arıyoruz'), ama 5 Aralık 'yer şart değil' sözü de var; yer şartı Cemal'in işaretinden sonra.",
    "HAFTALIKTA SEYREK: 12 hissenin 7'sinde haftalık geçerli bölge yok (TEHOL'de 3)."]
Z3_ADLAR = {"gunluk": "günlük", "haftalik": "haftalık"}

log_z3 = logging.getLogger("kucuk_mum_zemin3")
if not log_z3.handlers:
    log_z3.setLevel(logging.INFO)
    log_z3.propagate = False
    _fmt_z3 = logging.Formatter("%(asctime)s %(levelname)s zemin3: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(Z3_DIR, "zemin3.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_z3)
        log_z3.addHandler(_h)


class Z3Hata(RuntimeError):
    pass


def _z3_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(Z3_GUNLUK, encoding="utf-8")) if os.path.exists(Z3_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    ZM._zm_json(Z3_GUNLUK, G)


def _z3_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + Z3_YASAK, cwd=Z3_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=Z3_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return sorted(set(deg))


_f = ZM._f
_sha = ZM._zm_sha


# ============================================================ 1) SERİLER + SW
def z3_seriler(dd: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Düzeltilmiş günlük ham çerçeveden (Open, High, Low, Close, Adj Close, Volume) geçerli günlük + haftalık (yr_gunluk / yr_haftalik
    aynen; kucuk_mum_zemin.zm_seriler) ve haftalık b."""
    V = ZM.zm_seriler(dd)
    w = V["haftalik"].copy()
    w["b"] = (w["High"] - w["Low"]) / w["Close"]
    return {"gunluk": V["gunluk"], "haftalik": w}


def z3_sw(idx: pd.DatetimeIndex, w: pd.DataFrame) -> np.ndarray:
    """SW_t: t'nin haftasından (W-FRI) ÖNCEKİ tamamlanmış son 156 haftanın b ortancası (en az 52). w: haftalık (index = hafta Cuma'sı)."""
    E = Z3_E
    cuma = idx.to_period("W-FRI").end_time.normalize()
    wi = w.index.to_numpy()
    wb = w["b"].to_numpy(float)
    out = np.full(len(idx), np.nan)
    for i, F in enumerate(cuma.to_numpy()):
        j = int(np.searchsorted(wi, F, side="left"))      # w.index < F olan haftalar
        if j >= E["sw_min"]:
            out[i] = float(np.median(wb[max(0, j - E["sw_n"]):j]))
    return out


# ============================================================ 2) ZEMİN v3 (E2; yalnız geçmiş)
def z3_gecerlilik(L: np.ndarray, s: int, e: int, k: int) -> List[str]:
    E = Z3_E
    n = e - s + 1
    ned: List[str] = []
    if n < E["bolge_n"]:
        ned.append("n < 10")
    if k < n / 2:
        ned.append("küçük < n / 2")
    y = n // 2
    if y >= 1 and float(L[s + y:e + 1].min()) < float(L[s:s + y].min()) * E["dip_k"]:
        ned.append("dip savunması")
    return ned


def z3_tara(x: pd.DataFrame, sw: np.ndarray, _sizinti: bool = False) -> Dict[str, Any]:
    """Durum makinesi (E2). x: geçerli mum serisi; sw: her mum için SW_t (yalnız önceki haftalardan). Dönüş: bölgeler + her t'deki durum
    (bölgede mi, ilk, son, n, o anki geçerlilik). _sizinti=True yalnız kesme denetiminin bilerek sızıntılı kopyası: durum, bölgenin
    SON halinden okunur."""
    E = Z3_E
    O = x["Open"].to_numpy(float)
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    C = x["Close"].to_numpy(float)
    a = H - L
    b = a / C
    n = len(C)
    REFt = ZM.zm_ref(a)
    M = ZM.zm_m250(b)
    kuc = np.zeros(n, bool)
    bolgeler: List[Dict[str, Any]] = []
    durum: List[Tuple[bool, int]] = []        # (bölgede mi, bölge sırası) -> sonradan anlık / son hal
    anlik: List[Tuple[int, int, int, bool]] = []
    cur: Optional[Dict[str, Any]] = None

    def kucuk(u: int, ref: float) -> bool:
        return bool(np.isfinite(M[u]) and np.isfinite(ref) and b[u] <= M[u] and a[u] <= E["kucuk_k"] * ref)

    def kapat(r: Dict[str, Any], acik: bool) -> None:
        ned = z3_gecerlilik(L, r["s"], r["e"], r["k"])
        r.update({"n": r["e"] - r["s"] + 1, "neden": ned, "gecerli": not ned, "acik": acik})
        bolgeler.append(r)

    def basla(t: int) -> Optional[Dict[str, Any]]:
        if t < E["ref_n"] or not np.isfinite(sw[t]) or not kucuk(t, REFt[t]):
            return None
        kuc[t] = True
        r = {"s": t, "e": t, "k": 1, "REF": float(REFt[t]), "SW": float(sw[t]), "LIM": E["lim_k"] * float(sw[t]) * float(C[t]),
             "lo": float(min(O[t], C[t])), "hi": float(max(O[t], C[t])), "ilk_gecerli": None, "sira": len(bolgeler)}
        if not z3_gecerlilik(L, t, t, 1):
            r["ilk_gecerli"] = t
        return r

    for t in range(n):
        if cur is None:
            cur = basla(t)
        else:
            if kucuk(t, cur["REF"]):
                lo2 = min(cur["lo"], float(min(O[t], C[t])))
                hi2 = max(cur["hi"], float(max(O[t], C[t])))
                if hi2 - lo2 <= cur["LIM"]:
                    kuc[t] = True
                    cur.update({"lo": lo2, "hi": hi2, "e": t, "k": cur["k"] + 1})
                    if cur["ilk_gecerli"] is None and not z3_gecerlilik(L, cur["s"], t, cur["k"]):
                        cur["ilk_gecerli"] = t
                else:
                    kapat(cur, False)
                    cur = basla(t)
            else:
                if C[t] < cur["hi"] - cur["LIM"] or C[t] > cur["lo"] + cur["LIM"] or t - cur["e"] >= E["bekle_n"]:
                    kapat(cur, False)
                    cur = basla(t)
        if cur is None:
            durum.append((False, -1))
            anlik.append((-1, -1, 0, False))
        else:
            durum.append((True, cur["sira"]))
            anlik.append((cur["s"], cur["e"], cur["e"] - cur["s"] + 1, not z3_gecerlilik(L, cur["s"], cur["e"], cur["k"])))
    if cur is not None:
        kapat(cur, True)
    if _sizinti:
        son = {r["sira"]: (r["s"], r["e"], r["n"], r["gecerli"]) for r in bolgeler}
        st = [(True,) + son[i] if ic else (False, -1, -1, 0, False) for ic, i in durum]
    else:
        st = [(ic,) + an for (ic, _), an in zip(durum, anlik)]
    for r in bolgeler:
        r["ilk"], r["son"] = x.index[r["s"]], x.index[r["e"]]
        r["kuc_idx"] = [int(i) for i in np.flatnonzero(kuc[r["s"]:r["e"] + 1]) + r["s"]]
    return {"bolge": bolgeler, "durum": st, "REF_t": REFt, "M250": M, "a": a, "b": b, "kuc": kuc, "SW": sw}


def z3_bilgi(x: pd.DataFrame, r: Dict[str, Any]) -> Dict[str, Any]:
    """Bilgi sütunları (kapı DEĞİL): YUK, NET (+ kayma notu), YER, küçük payı, Bollinger son / ilk, önceki 60 aralığı / bölge aralığı."""
    E = Z3_E
    O = x["Open"].to_numpy(float)
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    C = x["Close"].to_numpy(float)
    s, e, n = r["s"], r["e"], r["n"]
    birim = r["SW"] * C[s]
    yuk = (r["hi"] - r["lo"]) / birim
    u = max(1, n // 3)
    orta = (O + C) / 2
    net = (float(np.median(orta[e - u + 1:e + 1])) - float(np.median(orta[s:s + u]))) / birim
    kayma = "yukarı kayıyor" if net >= E["kayma"] else ("aşağı kayıyor" if net <= -E["kayma"] else "")
    o0 = max(0, s - E["once_n"])
    if s - o0 >= 1:
        lo60, hi60 = float(L[o0:s].min()), float(H[o0:s].max())
        yer_v = (C[s] - lo60) / (hi60 - lo60) if hi60 > lo60 else np.nan
    else:
        lo60 = hi60 = yer_v = np.nan
    yer = "-" if not np.isfinite(yer_v) else ("düşüş sonrası dip" if yer_v <= 1 / 3 else ("yükseliş sonrası üst bölge" if yer_v >= 2 / 3 else "orta"))
    Cs = x["Close"].astype(float)
    mo = Cs.rolling(E["bb_n"], min_periods=E["bb_n"]).mean()
    sd = Cs.rolling(E["bb_n"], min_periods=E["bb_n"]).std(ddof=0)
    bg = (2 * E["bb_k"] * sd / mo).to_numpy()
    ara = float(H[s:e + 1].max() - L[s:e + 1].min())
    return {"YUK": float(yuk), "NET": float(net), "kayma": kayma, "YER_deger": float(yer_v) if np.isfinite(yer_v) else np.nan, "YER": yer,
            "kucuk_pay": r["k"] / n, "BG_son_ilk": float(bg[e] / bg[s]) if np.isfinite(bg[s]) and bg[s] > 0 else np.nan,
            "once60_bolge": (hi60 - lo60) / ara if ara > 0 and np.isfinite(hi60) else np.nan}


def z3_hesap(dd: pd.DataFrame) -> Dict[str, Any]:
    """Düzeltilmiş ham günlükten iki periyodun taraması (SW haftalık seriden, iki periyotta aynı ölçü)."""
    V = z3_seriler(dd)
    out = {"seri": V, "tara": {}}
    for per in ("gunluk", "haftalik"):
        x = V[per]
        T = z3_tara(x, z3_sw(x.index, V["haftalik"]))
        for r in T["bolge"]:
            r.update(z3_bilgi(x, r))
        out["tara"][per] = T
    return out


def z3_kesme(dd: pd.DataFrame, per: str, tler: List[int], _sizinti: bool = False) -> Dict[str, Any]:
    """Fiziksel kesme: ham günlük, t'nin son gününde (haftalıkta haftanın Cuma'sında) kesilir, seriler + SW + tarama yeniden kurulur;
    kesik serinin son durumu = tam serinin t'deki durumu mu."""
    V = z3_seriler(dd)
    x = V[per]
    tam = z3_tara(x, z3_sw(x.index, V["haftalik"]), _sizinti)["durum"]
    fark = []
    for t in tler:
        kes = x.index[t]
        Vk = z3_seriler(dd[dd.index <= kes])
        xk = Vk[per]
        if len(xk) != t + 1 or xk.index[-1] != kes:
            raise Z3Hata(f"kesme: {per} t={t} kesik seri boyu {len(xk)}")
        k = z3_tara(xk, z3_sw(xk.index, Vk["haftalik"]), _sizinti)["durum"][-1]
        if tuple(k) != tuple(tam[t]):
            fark.append({"t": t, "kesik": list(k), "tam": list(tam[t])})
    return {"t_sayisi": len(tler), "fark": len(fark), "fark_t": [z["t"] for z in fark], "ornek": fark[:3]}


# ============================================================ 3) YAPAY TEST (E3)
def _z3_sent(P: List[float], A: List[float]) -> pd.DataFrame:
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    idx = pd.bdate_range("2000-01-03", periods=len(P))
    return pd.DataFrame({"Open": P, "High": P + A / 2, "Low": P - A / 2, "Close": P, "Adj Close": P, "Volume": 1.0}, index=idx)


def z3_sent_kur() -> Dict[str, pd.DataFrame]:
    def ek(*parca: Tuple[List[float], List[float]]) -> pd.DataFrame:
        P, A = [100.0] * 300, [4.0] * 300
        for p, q in parca:
            P += list(p)
            A += list(q)
        return _z3_sent(P, A)
    return {"i": ek(([100.0] * 30, [1.0] * 30), ([100.0] * 30, [4.0] * 30)),
            "ii": ek(([100.0] * 100, [4.0] * 100)),
            "iii": ek(([100.0 - 0.5 * i for i in range(30)], [1.0] * 30), ([85.5] * 30, [4.0] * 30)),
            "iv": ek(([100.0 + 0.5 * i for i in range(30)], [1.0] * 30), ([114.5] * 30, [4.0] * 30)),
            "v": ek(([100.0] * 15, [1.0] * 15), ([100.0] * 5, [4.0] * 5), ([100.0] * 15, [1.0] * 15), ([100.0] * 30, [4.0] * 30)),
            "vi": ek(([85.0, 70.0, 55.0, 45.0, 40.0], [10.0] * 5), ([40.0] * 30, [1.8] * 30)),
            "vii": ek(([100.0] * 15, [1.0] * 15), ([112.0] * 15, [1.0] * 15), ([112.0] * 30, [4.0] * 30)),
            "viii": ek(([100.0] * 12, [1.0] * 12), ([115.0] * 3, [4.0] * 3), ([115.0] * 30, [4.0] * 30))}


def _z3_ozet_sent(H: Dict[str, Any]) -> Dict[str, Any]:
    B = H["tara"]["gunluk"]["bolge"]
    f = lambda r: {"ilk_1": r["s"] + 1, "son_1": r["e"] + 1, "n": r["n"], "k": r["k"], "YUK": round(r["YUK"], 6), "NET": round(r["NET"], 6),
                   "kayma": r["kayma"], "neden": r["neden"]}
    return {"gecerli": [f(r) for r in B if r["gecerli"]], "aday": [f(r) for r in B if not r["gecerli"]],
            "uye": [[r["s"] + 1, r["e"] + 1] for r in B]}


def z3_test() -> Dict[str, Any]:
    S = z3_sent_kur()
    O = {k: _z3_ozet_sent(z3_hesap(v)) for k, v in S.items()}
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, bilgi: Any) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bulunan": bilgi})

    def tek(g: Dict[str, Any], s1: int, e1: int, n: int, k: int) -> bool:
        return len(g["gecerli"]) == 1 and not g["aday"] and (g["gecerli"][0]["ilk_1"], g["gecerli"][0]["son_1"], g["gecerli"][0]["n"],
                                                             g["gecerli"][0]["k"]) == (s1, e1, n, k)
    g = O["i"]
    ekle("(i) ZEMİN: tek geçerli bölge 301..330; n 30; k 30; YUK 0; NET 0",
         tek(g, 301, 330, 30, 30) and abs(g["gecerli"][0]["YUK"]) < 1e-9 and abs(g["gecerli"][0]["NET"]) < 1e-9, g)
    g = O["ii"]
    ekle("(ii) AYNI BOY: bölge 0, aday 0", not g["gecerli"] and not g["aday"], g)
    g = O["iii"]
    ekle("(iii) AŞAĞI KAYAN: geçerli 0; 1 aday 301..321 (n 21, k 21), 'dip savunması'ndan kalır",
         not g["gecerli"] and len(g["aday"]) == 1 and (g["aday"][0]["ilk_1"], g["aday"][0]["son_1"], g["aday"][0]["n"], g["aday"][0]["k"])
         == (301, 321, 21, 21) and g["aday"][0]["neden"] == ["dip savunması"], g)
    g = O["iv"]
    ekle("(iv) YUKARI KAYAN: 1 geçerli 301..321 (n 21, k 21); NET 1,75; 'yukarı kayıyor'",
         tek(g, 301, 321, 21, 21) and abs(g["gecerli"][0]["NET"] - 1.75) < 1e-9 and g["gecerli"][0]["kayma"] == "yukarı kayıyor", g)
    g = O["v"]
    ekle("(v) İKİ PARÇA: tek geçerli bölge 301..335; n 35; k 30", tek(g, 301, 335, 35, 30), g)
    g = O["vi"]
    ekle("(vi) ÇÖKÜŞ SONRASI BÜYÜK MUM: bölge 0, aday 0", not g["gecerli"] and not g["aday"], g)
    g = O["vii"]
    ekle("(vii) İKİNCİ KAT: tek geçerli 301..315 (n 15, k 15); 316 ve sonrası hiçbir bölgede değil",
         tek(g, 301, 315, 15, 15) and g["uye"] == [[301, 315]], g)
    g = O["viii"]
    ekle("(viii) KAÇIŞ: tek geçerli 301..312 (n 12, k 12)", tek(g, 301, 312, 12, 12) and g["uye"] == [[301, 312]], g)
    tler = list(range(300, 365))
    K = z3_kesme(S["v"], "gunluk", tler)
    Z = z3_kesme(S["v"], "gunluk", tler, _sizinti=True)
    ekle("(ix) KESME: (v) serisinde t = 301..365 hepsinde fark 0; sızıntılı kopyada fark > 0 (en az t = 316..320)",
         K["fark"] == 0 and Z["fark"] > 0 and all(t in Z["fark_t"] for t in range(315, 320)),
         {"durust": K, "sizinti": {**Z, "fark_t_1": [t + 1 for t in Z["fark_t"]]}})
    T = {"surum": Z3_SURUM, "kod_sha": _sha(_Z3_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(x["gecti"] for x in bek), "beklenti": bek}
    ZM._zm_json(Z3_TEST, T)
    for x in bek:
        log_z3.info("test %s: %s", "GEÇTİ" if x["gecti"] else "KALDI", x["ad"])
    if not T["gecti"]:
        raise Z3Hata("yapay test tutmadı: koşu yok, beklenti DEĞİŞTİRİLMEZ (bkz. zemin3_test.json)")
    return T


# ============================================================ 4) VERİ (E4.2; v2 §2 aynen)
def z3_indir() -> Dict[str, Any]:
    E = Z3_E
    import yfinance as yf
    D = ZM._zm_dislama()
    kalan = [s for s in D["evren"] if s not in set(D["dislanan"])]
    sira_v2 = [kalan[i] for i in np.random.default_rng(E["yeni_tohum"]).permutation(len(kalan))]   # v2 ile AYNI sıra
    if sira_v2[:6] != Z3_ONCEKI_6:
        raise Z3Hata(f"v2 sırası yeniden üretilemedi: {sira_v2[:6]}")
    sira = [s for s in sira_v2 if s not in set(Z3_ONCEKI_6)]
    veri: Dict[str, pd.DataFrame] = {}
    deneme: List[Dict[str, Any]] = []
    for s in sira[:E["yeni_max"]]:
        if len(veri) >= E["yeni_n"]:
            break
        try:
            d = yf.download(f"{s}.IS", start=E["veri_bas"], auto_adjust=False, actions=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].dropna(how="all")
            d.index = pd.to_datetime(d.index).tz_localize(None)
            gec = int(((d["Volume"] > 0) & (d["High"] > d["Low"])).sum())
            ok = gec >= E["yeni_min_mum"]
            deneme.append({"sembol": s, "satir": len(d), "gecerli": gec, "alindi": ok})
            if ok:
                veri[s] = d
        except Exception as e:  # noqa: BLE001
            deneme.append({"sembol": s, "hata": str(e)[:200], "alindi": False})
        log_z3.info("indir %s: %s", s, deneme[-1])
    pd.to_pickle({"veri": veri, "pazar": {s: "BIST" for s in veri}, "durum": deneme}, Z3_YENI_FIYAT)
    R = {"evren": len(D["evren"]), "dislanan": len(D["dislanan"]) + len(Z3_ONCEKI_6), "kaynak": D["kaynak"], "kalan": len(sira),
         "deneme": deneme, "alinan": list(veri), "fiyat_sha": _sha(Z3_YENI_FIYAT)}
    ZM._zm_json(Z3_INDIR, R)
    if len(veri) < E["yeni_n"]:
        log_z3.warning("yalnız %d hisse alındı (hedef %d)", len(veri), E["yeni_n"])
    return R


def z3_hazirla(d: pd.DataFrame, tehol: bool) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    if tehol:
        dd, duz = BB.bb_duzelt(d)
        return dd, [{"tarih": z["tarih"], "ln": z["ln"], "tur": "DÜZELTME (bb_duzelt)", "f": z["f"]} for z in duz]
    return ZM.zm_duzelt_yeni(d)


def z3_hepsi() -> Dict[str, Dict[str, Any]]:
    F = pd.read_pickle(ZM.ZM_FIYAT_TEHOL)
    girdi = [("TEHOL", "TEHOL", F["veri"]["TEHOL"])]
    if not os.path.exists(Z3_YENI_FIYAT):
        raise Z3Hata("önce `indir`")
    Y = pd.read_pickle(Z3_YENI_FIYAT)
    girdi += [("YENI", s, d) for s, d in Y["veri"].items()]
    P = pd.read_pickle(Z3_ONCEKI_FIYAT)
    girdi += [("ONCEKI", s, P["veri"][s]) for s in Z3_ONCEKI_6]
    A: Dict[str, Dict[str, Any]] = {}
    for grup, s, d in girdi:
        dd, duz = z3_hazirla(d, s == "TEHOL")
        H = z3_hesap(dd)
        H.update({"grup": grup, "duzeltme": duz, "dd": dd})
        for per, on in (("haftalik", "H"), ("gunluk", "G")):
            for i, r in enumerate([r for r in H["tara"][per]["bolge"] if r["gecerli"]], 1):
                r["no"] = f"{on}{i}"
        A[s] = H
    return A


# ============================================================ 5) KOŞU (E4)
def _z3_kars(H: Dict[str, Any]) -> List[Dict[str, Any]]:
    J = json.load(open(ZM.ZM_ORNEK, encoding="utf-8"))["cemal_bollinger_2026_12_07"]["isaretler"]
    ogeler = [{"no": o["no"], "periyot": o["periyot"], "ilk": o["ilk"], "son": o["son"], "karar": o["karar"]} for o in J]
    ogeler.append({"no": "TEHOL_B02", "periyot": "haftalik", "ilk": "2024-10-07", "son": "2024-12-13", "karar": "(Cemal'in kutusu)"})
    out = []
    for o in ogeler:
        for per in (o["periyot"], "gunluk" if o["periyot"] == "haftalik" else "haftalik"):
            x = H["seri"][per]
            T = H["tara"][per]
            m = ZM._zm_maske(x.index, per, o["ilk"], o["son"])
            if not m.any():
                out.append({**o, "bakilan": per, "oge_mum": 0, "kesisen": 0})
                continue
            i0, i1 = int(np.flatnonzero(m)[0]), int(np.flatnonzero(m)[-1])
            uye = np.zeros(len(x), bool)
            ilgili = []
            for r in T["bolge"]:
                if r["gecerli"]:
                    uye[r["s"]:r["e"] + 1] = True
                    if r["e"] >= i0 and r["s"] <= i1:
                        ilgili.append(f"{r['no']} {str(r['ilk'])[:10]}..{str(r['son'])[:10]} n{r['n']} k{r['k']}")
            sat = {**o, "bakilan": per, "oge_mum": int(m.sum()), "kesisen": int((m & uye).sum()), "bolge": ilgili}
            if not ilgili:
                ad = [r for r in T["bolge"] if not r["gecerli"] and r["e"] >= i0 and r["s"] <= i1]
                if ad:
                    sat["aday"] = [f"{str(r['ilk'])[:10]}..{str(r['son'])[:10]} n{r['n']} k{r['k']}: {', '.join(r['neden'])}" for r in ad]
                else:
                    oran = T["a"][i0:i1 + 1] / T["REF_t"][i0:i1 + 1]
                    sat["en_kucuk_a_REF"] = float(np.nanmin(oran)) if np.isfinite(oran).any() else None
            out.append(sat)
    return out


def z3_taban(dd: pd.DataFrame) -> Dict[str, Any]:
    """E4.5: TEHOL günlük b ve kapanış getirisi aynı permütasyonla (tohum 7) karıştırılır; fiyat yolu yeniden kurulur
    (C = C0 x exp(kümülatif r), H / L = C(1 +- b/2), O = önceki C); haftalık + SW bu kopyadan; geçerli bölge payı."""
    x = z3_seriler(dd)["gunluk"]
    C = x["Close"].to_numpy(float)
    b = ((x["High"] - x["Low"]) / x["Close"]).to_numpy(float)
    r = np.diff(np.log(C))
    p = np.random.default_rng(Z3_E["taban_tohum"]).permutation(len(r))
    b2 = np.concatenate([[b[0]], b[1:][p]])
    C2 = C[0] * np.exp(np.concatenate([[0.0], np.cumsum(r[p])]))
    O2 = np.concatenate([[C2[0]], C2[:-1]])
    y = pd.DataFrame({"Open": O2, "High": C2 * (1 + b2 / 2), "Low": C2 * (1 - b2 / 2), "Close": C2, "Adj Close": C2, "Volume": 1.0}, index=x.index)
    H = z3_hesap(y)
    return {"gunluk": _z3_ozet(H["tara"]["gunluk"], len(H["seri"]["gunluk"])), "haftalik": _z3_ozet(H["tara"]["haftalik"], len(H["seri"]["haftalik"]))}


def _z3_ozet(T: Dict[str, Any], n: int) -> Dict[str, Any]:
    kap = np.zeros(n, bool)
    for r in T["bolge"]:
        if r["gecerli"]:
            kap[r["s"]:r["e"] + 1] = True
    g = [r["n"] for r in T["bolge"] if r["gecerli"]]
    return {"mum": n, "bolge": len(g), "aday": sum(not r["gecerli"] for r in T["bolge"]), "kapsama": float(kap.mean()),
            "en_uzun": max(g) if g else 0}


def _z3_satir(hisse: str, grup: str, per: str, r: Dict[str, Any], x: pd.DataFrame) -> Dict[str, Any]:
    return {"hisse": hisse, "grup": grup, "periyot": per, "no": r["no"], "ilk": str(r["ilk"].date()), "son": str(r["son"].date()), "n": r["n"],
            "k": r["k"], "REF": r["REF"], "SW": r["SW"], "LIM": r["LIM"], "kutu_lo": r["lo"], "kutu_hi": r["hi"],
            "ilk_gecerli": str(x.index[r["ilk_gecerli"]].date()) if r.get("ilk_gecerli") is not None else "", "acik": r["acik"],
            "YUK": r["YUK"], "NET": r["NET"], "kayma": r["kayma"], "YER": r["YER"], "YER_deger": r["YER_deger"], "kucuk_pay": r["kucuk_pay"],
            "BG_son_ilk": r["BG_son_ilk"], "once60_bolge": r["once60_bolge"]}


def z3_kos() -> Dict[str, Any]:
    E = Z3_E
    if not os.path.exists(Z3_TEST):
        raise Z3Hata("önce `test`")
    T = json.load(open(Z3_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != _sha(_Z3_DOSYA):
        raise Z3Hata("yapay test geçmedi ya da kod testten sonra değişti: önce `test`")
    A = z3_hepsi()
    S: Dict[str, Any] = {"surum": Z3_SURUM, "kod_sha": T["kod_sha"], "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
                         "fiyat_tehol_sha": _sha(ZM.ZM_FIYAT_TEHOL), "fiyat_yeni_sha": _sha(Z3_YENI_FIYAT),
                         "fiyat_onceki_sha": _sha(Z3_ONCEKI_FIYAT), "hisse": {}, "kesme": {}}
    satir = []
    for s, H in A.items():
        S["hisse"][s] = {"grup": H["grup"], "duzeltme": H["duzeltme"], "periyot": {}}
        for per in ("gunluk", "haftalik"):
            x = H["seri"][per]
            Tz = H["tara"][per]
            S["hisse"][s]["periyot"][per] = _z3_ozet(Tz, len(x)) | {
                "ilk": str(x.index[0].date()), "son": str(x.index[-1].date()),
                "bolgeler": [_z3_satir(s, H["grup"], per, r, x) for r in Tz["bolge"] if r["gecerli"]],
                "adaylar": [{"ilk": str(r["ilk"].date()), "son": str(r["son"].date()), "n": r["n"], "k": r["k"], "neden": r["neden"]}
                            for r in Tz["bolge"] if not r["gecerli"]]}
            satir += S["hisse"][s]["periyot"][per]["bolgeler"]
    S["cemal"] = _z3_kars(A["TEHOL"])
    v2 = json.load(open(Z3_ONCEKI_SONUC, encoding="utf-8"))
    S["v2"] = {s: {per: {"bolge": v2["hisse"][s]["periyot"][per]["bolge"],
                         "en_uzun": max([b["n"] for b in v2["hisse"][s]["periyot"][per]["bolgeler"]] or [0]),
                         "kapsama": v2["hisse"][s]["periyot"][per]["kapsama"]} for per in ("gunluk", "haftalik")} for s in Z3_ONCEKI_6}
    # ISFIN v2 426 mumluk bölgenin (2023-11-06 .. 2025-07-23) v3'teki karşılığı
    xg = A["ISFIN"]["seri"]["gunluk"]
    m = ZM._zm_maske(xg.index, "gunluk", "2023-11-06", "2025-07-23")
    i0, i1 = int(np.flatnonzero(m)[0]), int(np.flatnonzero(m)[-1])
    S["isfin_426"] = {"mum": int(m.sum()),
                      "gecerli": [f"{r['no']} {r['ilk'].date()}..{r['son'].date()} n{r['n']} k{r['k']}" for r in A["ISFIN"]["tara"]["gunluk"]["bolge"]
                                  if r["gecerli"] and r["e"] >= i0 and r["s"] <= i1],
                      "aday": sum(1 for r in A["ISFIN"]["tara"]["gunluk"]["bolge"] if not r["gecerli"] and r["e"] >= i0 and r["s"] <= i1)}
    yeni = [s for s in A if A[s]["grup"] == "YENI"]
    for s in ["TEHOL"] + yeni[:1]:
        for per in ("gunluk", "haftalik"):
            x = A[s]["seri"][per]
            rng = np.random.default_rng(E["kesme_tohum"] + (1 if per == "haftalik" else 0))
            tler = sorted(int(t) for t in rng.choice(np.arange(len(x)), size=E["kesme_n"], replace=False))
            S["kesme"][f"{s} {per}"] = z3_kesme(A[s]["dd"], per, tler)
            log_z3.info("kesme %s %s: fark %d / %d", s, per, S["kesme"][f"{s} {per}"]["fark"], len(tler))
    S["taban"] = z3_taban(A["TEHOL"]["dd"])
    S["indir"] = json.load(open(Z3_INDIR, encoding="utf-8")) if os.path.exists(Z3_INDIR) else None
    S["yasak_degisen"] = _z3_git_yasak()
    pd.DataFrame(satir).to_csv(Z3_CSV, index=False)
    S["csv_sha"] = _sha(Z3_CSV)
    ZM._zm_json(Z3_SONUC, S)
    ZM._zm_yaz(Z3_RAPOR, z3_rapor(S, T))
    if any(v["fark"] for v in S["kesme"].values()):
        raise Z3Hata("kesme denetimi fark verdi")
    return S


# ============================================================ 6) PDF (E5; v2 §6 çizim dili)
def _z3_sayfa(plt: Any, x: pd.DataFrame, r: Dict[str, Any], per: str, baslik: str, alt: str, kutular: List[Dict[str, str]]) -> Any:
    from matplotlib.patches import Rectangle
    E = Z3_E
    a = max(0, r["s"] - (E["yakin_g"] if per == "gunluk" else E["yakin_h"]))
    z = r["e"] + 1
    B = ZM._zm_bb(x.iloc[:z])
    P = x.iloc[a:z]
    Q = B.iloc[a:z]
    xs = np.arange(a, z)
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.subplots_adjust(left=0.07, right=0.985, top=0.86, bottom=0.09)
    ax.fill_between(xs, Q["alt"].to_numpy(), Q["ust"].to_numpy(), color="0.85", zorder=1, linewidth=0)
    for c in ("ust", "orta", "alt"):
        ax.plot(xs, Q[c].to_numpy(), color="black", linewidth=0.7, zorder=2)
    O, Hh, L, C = (P[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    renk = np.where(C >= O, "#1a9850", "#d73027")
    n = z - a
    ax.vlines(xs, L, Hh, colors=renk, linewidth=2.0 if n <= 110 else 1.3, zorder=3)
    for xi, o, c, rk in zip(xs, O, C, renk):
        ax.add_patch(Rectangle((xi - 0.36, min(o, c)), 0.72, abs(c - o), facecolor=rk, edgecolor=rk, linewidth=1.0, zorder=4))
    ylo, yhi = float(np.nanmin(L)), float(np.nanmax(Hh))
    pay = (yhi - ylo) * E["y_pay"]
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(a - 1, z)
    ki = r["kuc_idx"]
    lo = float(x["Low"].to_numpy(float)[ki].min())
    hi = float(x["High"].to_numpy(float)[ki].max())
    ax.add_patch(Rectangle((r["s"] - 0.5, lo), r["e"] - r["s"] + 1, hi - lo, facecolor="orange", alpha=0.35, edgecolor="darkorange",
                           linewidth=1.4, zorder=5))
    ax.text((r["s"] + r["e"]) / 2, min(hi + pay * 0.3, yhi + pay), r["pdf_no"], ha="center", va="bottom", fontsize=26, fontweight="bold",
            color="#b35806", zorder=7, clip_on=False, bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=1))
    if r.get("ilk_gecerli") is not None and a <= r["ilk_gecerli"] < z:
        g = r["ilk_gecerli"]
        ax.plot([g], [max(ylo - pay * 0.6, float(L[g - a]) - pay * 0.6)], marker="^", color="black", markersize=9, zorder=8, clip_on=False)
    for k in kutular:
        ii = np.flatnonzero(ZM._zm_maske(x.index, per, k["ilk"], k["son"]))
        if len(ii) == 0:
            continue
        s_, e_ = max(int(ii[0]), a), min(int(ii[-1]), z - 1)
        if s_ > e_:
            continue
        lo_, hi_ = float(x["Low"].iloc[s_:e_ + 1].min()), float(x["High"].iloc[s_:e_ + 1].max())
        ax.add_patch(Rectangle((s_ - 0.5, lo_), e_ - s_ + 1, hi_ - lo_, fill=False, edgecolor="blue", linestyle="--", linewidth=1.4, zorder=6))
    adim = max(1, n // 8)
    tk = list(range(a, z, adim))
    ax.set_xticks(tk)
    ax.set_xticklabels([x.index[i].strftime("%Y-%m-%d") for i in tk], fontsize=12)
    ax.tick_params(axis="y", labelsize=13)
    ax.grid(axis="y", color="0.9", linewidth=0.5)
    fig.text(0.07, 0.965, baslik, fontsize=22, fontweight="bold", va="top")
    fig.text(0.07, 0.915, alt, fontsize=13, va="top", color="0.25")
    return fig


def _z3_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=(11.69, 8.27))
    sat = [("Turuncu bölge senin gözünle çöl zemini mi?", 26, "bold"),
           ("OLMAYANLARIN numarasını yaz.", 22, "bold"),
           ("", 10, "normal"),
           ("Tanım (düz dille):", 17, "bold"),
           ("1) Mum, hemen önceki 20 mumun yarısından ve hissenin kendi normalinden küçükse bölge başlar.", 14, "normal"),
           ("2) Küçük mumların gövdeleri tek bir alçak kutuya sığdıkça bölge sürer; kutu en çok iki buçuk", 14, "normal"),
           ("    normal haftalık mum yüksekliğinde.", 14, "normal"),
           ("3) Araya giren büyük mumlar, fiyat kutudan çıkmadıkça bölgeyi bozmaz.", 14, "normal"),
           ("4) En az 10 mum, en az yarısı küçük, dip savunulmuş.", 14, "normal"),
           ("5) Yukarı kayan bölge elenmedi; sayfada 'yukarı kayıyor' diye yazıyor.", 14, "normal"),
           ("", 10, "normal"),
           ("▲ = kodun bölgeyi ilk kez geçerli saydığı mum. Mavi kesik çerçeve = senin daha önce çizdiğin kutular.", 14, "normal"),
           ("Bölüm 1: TEHOL (T..). Bölüm 2: hiç bakılmamış 6 hisse (N..). Bölüm 3: önceki 6 hisse (M..).", 14, "normal"),
           ("", 10, "normal"),
           ("Çalışma örneğidir, onay seti değildir; sayfalar bölgenin son mumunda kesik.", 17, "bold")]
    y = 0.92
    for t, fs, fw in sat:
        fig.text(0.05, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.055 if t else 0.022
    return fig


def z3_levha(pdf: str) -> List[str]:
    from PIL import Image
    E = Z3_E
    kl = os.path.join(Z3_DIR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(Z3_DIR):
        if f.startswith("levha_ZEMIN3_") and f.endswith(".png"):
            os.remove(os.path.join(Z3_DIR, f))
    r = subprocess.run(["pdftoppm", "-r", str(E["levha_dpi"]), "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise Z3Hata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    Ss = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    out = []
    for i in range(0, len(Ss), E["levha_n"]):
        im = [Image.open(x) for x in Ss[i:i + E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(Z3_DIR, f"levha_ZEMIN3_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def z3_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = Z3_E
    if not os.path.exists(Z3_SONUC):
        raise Z3Hata("önce `kos`")
    S = json.load(open(Z3_SONUC, encoding="utf-8"))
    if S.get("kod_sha") != _sha(_Z3_DOSYA):
        raise Z3Hata("kod `kos`tan sonra değişti: önce `test` + `kos`")
    A = z3_hepsi()
    for s, H in A.items():
        for per in ("gunluk", "haftalik"):
            k = [(r["no"], str(r["ilk"].date()), r["n"], r["k"]) for r in H["tara"][per]["bolge"] if r["gecerli"]]
            k2 = [(r["no"], r["ilk"], r["n"], r["k"]) for r in S["hisse"][s]["periyot"][per]["bolgeler"]]
            if k != k2:
                raise Z3Hata(f"{s} {per}: PDF bölgeleri kos sonucuyla aynı değil")
    son = pd.Timestamp(E["n_son"])
    G = lambda s, per: [r for r in A[s]["tara"][per]["bolge"] if r["gecerli"]]
    plan_t = [("TEHOL", "haftalik", r) for r in G("TEHOL", "haftalik")[-E["t_h"]:]] + \
             [("TEHOL", "gunluk", r) for r in [r for r in G("TEHOL", "gunluk") if r["ilk"] >= pd.Timestamp(E["t_g_bas"])][-E["t_g"]:]]
    plan_n, plan_m = [], []
    for s in [k for k in A if A[k]["grup"] == "YENI"]:
        plan_n += [(s, "gunluk", r) for r in [r for r in G(s, "gunluk") if r["son"] <= son][-E["n_g"]:]]
        plan_n += [(s, "haftalik", r) for r in [r for r in G(s, "haftalik") if r["son"] <= son][-E["n_h"]:]]
    for s in Z3_ONCEKI_6:
        plan_m += [(s, "gunluk", r) for r in [r for r in G(s, "gunluk") if r["son"] <= son][-E["m_g"]:]]
    for on, pl in (("T", plan_t), ("N", plan_n), ("M", plan_m)):
        for i, (_, _, r) in enumerate(pl, 1):
            r["pdf_no"] = f"{on}{i}"
    sayfa = [{"no": "kapak"}]
    with PdfPages(Z3_PDF) as pdf:
        f = _z3_kapak(plt)
        pdf.savefig(f)
        plt.close(f)
        for s, per, r in plan_t + plan_n + plan_m:
            x = A[s]["seri"][per]
            bas = f"{r['pdf_no']} · {s} · {Z3_ADLAR[per]} · {r['n']} mum (küçük {r['k']})"
            notlar = [r["YER"]] + ([r["kayma"]] if r["kayma"] else [])
            alt = f"{r['ilk'].date()} .. {r['son'].date()}   ·   {' · '.join(notlar)}   (kod adı {r['no']}; sonrası çizilmedi)"
            f = _z3_sayfa(plt, x, r, per, bas, alt, ZM.ZM_CEMAL_KUTU if s == "TEHOL" else [])
            pdf.savefig(f)
            plt.close(f)
            sayfa.append({"no": r["pdf_no"], "hisse": s, "periyot": per, "ilk": str(r["ilk"].date()), "son": str(r["son"].date()),
                          "kod_no": r["no"], "n": r["n"], "k": r["k"], "YER": r["YER"], "kayma": r["kayma"]})
    tara = ZM._zm_metin_tara(Z3_PDF)
    if any(tara.values()):
        raise Z3Hata(f"PDF metin taraması: {tara}")
    lev = z3_levha(Z3_PDF)
    P = {"pdf": Z3_PDF, "pdf_sha": _sha(Z3_PDF), "sayfa": sayfa, "levha": lev, "metin_tara": tara, "mb": os.path.getsize(Z3_PDF) / 1e6}
    ZM._zm_json(Z3_PDF_META, P)
    T = json.load(open(Z3_TEST, encoding="utf-8"))
    S["yasak_degisen"] = _z3_git_yasak()
    ZM._zm_yaz(Z3_RAPOR, z3_rapor(S, T, P))
    log_z3.info("pdf: %s (%d sayfa); levha %d", Z3_PDF, len(sayfa), len(lev))
    return P


# ============================================================ 7) RAPOR
def z3_rapor(S: Dict[str, Any], T: Dict[str, Any], P: Optional[Dict[str, Any]] = None) -> str:
    L = [f"# KÜÇÜK MUM ZEMİN v3 (kutu yüksekliği + kutuya sığan devam): TEHOL + 6 YENİ + 6 ÖNCEKİ HİSSE ({Z3_ETIKET})", "",
         "İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_IS_TANIMI_EK_2026-12-07.md (a9b32ed) + v2 §2 / §6 / §8. Kod: "
         "arastirma_cikti/oneri/kucuk_mum_zemin3.py. ÇALIŞMA TANIMIDIR, geçerli dedektör DEĞİL; eşik oynatılmadı; getiri / isabet / "
         "bölgeden sonraki hareket ölçülmedi, yazılmadı.", "",
         f"sha256: kod {S['kod_sha']}; TEHOL fiyat {S['fiyat_tehol_sha']}; yeni fiyat {S['fiyat_yeni_sha']}; önceki fiyat {S['fiyat_onceki_sha']}; "
         f"csv {S.get('csv_sha', '-')}.", "", "## 1. Yapay test (E3)", ""]
    for b in T["beklenti"]:
        L.append(f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['ad']}")
        bl = b["bulunan"]
        if "durust" in bl:
            L.append(f"  - dürüst fark {bl['durust']['fark']} / {bl['durust']['t_sayisi']}; sızıntılı fark {bl['sizinti']['fark']} / "
                     f"{bl['sizinti']['t_sayisi']} (t, 1 tabanlı: {bl['sizinti']['fark_t_1'][0]}..{bl['sizinti']['fark_t_1'][-1]})")
        else:
            L.append(f"  - geçerli {bl['gecerli']}; aday {bl['aday']}")
    H = S["hisse"]["TEHOL"]
    L += ["", "## 2. TEHOL (E4.1)", ""] + [f"- veri: {str(d['tarih'])[:10]} {d['tur']} ln {_f(d['ln'], 3)} f {_f(d['f'], 6)}" for d in H["duzeltme"]]
    L += ["", "| periyot | mum | geçerli bölge | aday | kapladığı pay | en uzun |", "|---|---|---|---|---|---|"]
    for per in ("haftalik", "gunluk"):
        p = H["periyot"][per]
        L.append(f"| {per} | {p['mum']} | {p['bolge']} | {p['aday']} | {_f(p['kapsama'], 3)} | {p['en_uzun']} |")
    for per in ("haftalik", "gunluk"):
        L += ["", f"### TEHOL {per}: geçerli bölgeler", "",
              "| no | ilk | son | n | k | ilk geçerli | YUK | NET | kayma | YER | BG son/ilk | önceki 60 / bölge |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in H["periyot"][per]["bolgeler"]:
            L.append(f"| {r['no']} | {r['ilk']} | {r['son']} | {r['n']} | {r['k']} | {r['ilk_gecerli']} | {_f(r['YUK'])} | {_f(r['NET'])} | "
                     f"{r['kayma'] or '-'} | {r['YER']} | {_f(r['BG_son_ilk'])} | {_f(r['once60_bolge'], 1)} |")
        say: Dict[str, int] = {}
        for x in H["periyot"][per]["adaylar"]:
            say[x["neden"][0]] = say.get(x["neden"][0], 0) + 1
        L += ["", f"Aday (geçersiz) {len(H['periyot'][per]['adaylar'])}: ilk kaldığı şarta göre " +
              (", ".join(f"{k} {v}" for k, v in say.items()) or "yok") + "."]
    L += ["", "## 3. Cemal'in 13 işaretiyle karşılaştırma", "",
          "| öğe | karar | öğe periyodu | bakılan | kesişen / öğe mum | v3 bölgesi | yoksa |", "|---|---|---|---|---|---|---|"]
    for c in S["cemal"]:
        yok = ""
        if not c.get("bolge"):
            yok = ("aday: " + "; ".join(c["aday"])) if c.get("aday") else f"hiç başlamadı; en küçük a / REF_t {_f(c.get('en_kucuk_a_REF'))}"
        L.append(f"| {c['no']} | {c['karar']} | {c['periyot']} | {c['bakilan']} | {c['kesisen']} / {c['oge_mum']} | "
                 f"{'; '.join(c.get('bolge', [])) or '-'} | {yok} |")
    I = S.get("indir") or {}
    L += ["", "## 4. Yeni 6 hisse (E4.2)", ""]
    if I:
        L.append(f"- Evren {I['evren']}; dışlanan {I['dislanan']} (v2 kaynakları {I['kaynak']} + 14. işin 6 hissesi); v2 ile aynı sıra (tohum "
                 f"{Z3_E['yeni_tohum']}), 14. işin 6'sı atlanarak; {len(I['deneme'])} deneme; alınan: {', '.join(I['alinan'])}.")
        red = [f"{d['sembol']} ({d.get('gecerli', d.get('hata', '-'))})" for d in I["deneme"] if not d["alindi"]]
        L.append("- Alınmayan: " + (", ".join(red) or "yok") + ".")
    L += ["", "| hisse | grup | periyot | mum | geçerli bölge | aday | kapladığı pay | en uzun |", "|---|---|---|---|---|---|---|---|"]
    for s, Hs in S["hisse"].items():
        if s == "TEHOL":
            continue
        for per in ("gunluk", "haftalik"):
            p = Hs["periyot"][per]
            L.append(f"| {s} | {Hs['grup']} | {per} | {p['mum']} | {p['bolge']} | {p['aday']} | {_f(p['kapsama'], 3)} | {p['en_uzun']} |")
    L += ["", "## 5. Önceki 6 hisse: v2 / v3 yan yana (E4.3)", "", "| hisse | periyot | v2 bölge | v2 en uzun | v2 pay | v3 bölge | v3 en uzun | v3 pay |",
          "|---|---|---|---|---|---|---|---|"]
    for s in Z3_ONCEKI_6:
        for per in ("gunluk", "haftalik"):
            a, b = S["v2"][s][per], S["hisse"][s]["periyot"][per]
            L.append(f"| {s} | {per} | {a['bolge']} | {a['en_uzun']} | {_f(a['kapsama'], 3)} | {b['bolge']} | {b['en_uzun']} | {_f(b['kapsama'], 3)} |")
    z = S["isfin_426"]
    L += ["", f"ISFIN v2 G3 (2023-11-06 .. 2025-07-23, {z['mum']} mum) v3'te: geçerli " + ("; ".join(z["gecerli"]) or "yok") + f"; aday {z['aday']}.",
          "", "Veri düzeltmeleri (TEHOL dışı):"]
    n_d = 0
    for s, Hs in S["hisse"].items():
        if s == "TEHOL":
            continue
        for d in Hs["duzeltme"]:
            n_d += 1
            L.append(f"- {s} {str(d['tarih'])[:10]}: {d['tur']} (ln {_f(d['ln'], 3)}" + (f"; f {_f(d['f'], 6)})" if d.get("f") else ")"))
    if not n_d:
        L.append("- yok")
    L += ["", "## 6. Kesme denetimi (E4.4)", ""] + [f"- {k}: {v['t_sayisi']} rastgele t; fark {v['fark']}" for k, v in S["kesme"].items()]
    tb = S["taban"]
    L += ["", "## 7. Taban (E4.5; bilgi)", "",
          f"- TEHOL günlük b ve getiri sırası karıştırılmış kopya (tohum 7): günlük {tb['gunluk']['mum']} mum, geçerli {tb['gunluk']['bolge']}, aday "
          f"{tb['gunluk']['aday']}, pay {_f(tb['gunluk']['kapsama'], 3)} (gerçek {_f(H['periyot']['gunluk']['kapsama'], 3)}); haftalık (bilgi) geçerli "
          f"{tb['haftalik']['bolge']}, pay {_f(tb['haftalik']['kapsama'], 3)}.", ""]
    if P:
        L += ["## 8. PDF", "", f"{P['pdf']} ({len(P['sayfa'])} sayfa, {_f(P['mb'])} MB; sha256 {P['pdf_sha']}); metin taraması {P['metin_tara']}.", ""]
        for i, s_ in enumerate(P["sayfa"], 1):
            L.append(f"- s.{i}: " + ("kapak" if s_["no"] == "kapak" else
                     f"{s_['no']} {s_['hisse']} {s_['periyot']} {s_['ilk']} .. {s_['son']} (kod {s_['kod_no']}; n {s_['n']}, k {s_['k']}; {s_['YER']}"
                     + (f"; {s_['kayma']}" if s_["kayma"] else "") + ")"))
        L += ["", "Levhalar: " + ", ".join(P["levha"]), ""]
    L += ["## KONTROL LİSTESİ (K1 - K14)", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | Betim / çalışma tanımı; taban (E4.5) yalnız bilgi |",
          "| K2 | geleceğe bakma | EVET | REF / M250 / SW yalnız t'ye kadar (SW t'nin haftasından önceki haftalar); fiziksel kesme (ham günlük kesilip haftalık + SW yeniden kurulur) fark 0; yapay (ix) sızıntılı kopya fark verdi |",
          "| K3 | geçerli bar | EVET | hacim > 0 ve H > L (zm_seriler); hacmi 0 önceki satır = veri boşluğu |",
          "| K4 | tekilleştirme | EVET | bölgeler ayrık; kapanan bölgeden sonra arama kapatan mumdan sürer |",
          "| K5 | giriş fiyatı | UYGULANMAZ | getiri yok |",
          "| K6 | veri birimi | EVET | TEHOL bb_duzelt; öteki hisselerde mutlak ln > 0,25 günleri düzeltme / veri boşluğu ayrımıyla (v2 §2) |",
          "| K7 | hayatta kalma | EVET | evren bugünün sektor_BIST.csv listesi; çalışma örneği, sonuç genellenmez |",
          "| K8 | örneklem ve dönem | EVET | TEHOL + 12 hisse; 'bulgu' denmez; 13 işaret tek tek |",
          "| K9 | ön kayıt | EVET | EK iş tanımı a9b32ed koşudan önce commit'li; eşik oynatılmadı |",
          "| K10 | ayrıştırma | UYGULANMAZ | metin ayrıştırma yok |",
          "| K11 | yeniden üretim | EVET | PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı; v2 sırası yeniden üretildi (ilk 6 = 14. işin 6'sı) |",
          "| K12 | ifade | EVET | 'çalışma tanımı / onay seti değil'; getiri sözü yok (PDF metin taraması) |",
          "| K13 | süreç | EVET | çakışma kapısı; yasak dosyalar: " + (", ".join(S.get("yasak_degisen") or []) or "değişiklik yok") + "; e-posta yok |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | öneri işi değil |", "", "## HATA", ""]
    L += [f"- {h}" for h in Z3_HATA] or ["- Bu koşuda hata bulunmadı."]
    L += ["", "## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)", ""] + ([f"- {o}" for o in Z3_ONERI] or ["- yok"]) + [""]
    return "\n".join(L)


def _cakisma_kontrol_z3(_once=_CK_ONCE_Z3, _dosya="kucuk_mum_zemin3.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_Z3", {})
    atla = ("_CK_ONCE_Z3", "_CK_KAYIT_Z3", "_cakisma_kontrol_z3", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "ZM", "BB", "YR", "_p", "_h", "_f", "_sha")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_z3()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN v3 çalışma tanımı")
    ap.add_argument("komut", choices=["test", "indir", "kos", "pdf"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = z3_test()
            _z3_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        elif a.komut == "indir":
            R = z3_indir()
            _z3_gunluk("indir", 0, f"alınan {R['alinan']}; deneme {len(R['deneme'])}")
        elif a.komut == "kos":
            S = z3_kos()
            _z3_gunluk("kos", 0, "; ".join(f"{s}: G {v['periyot']['gunluk']['bolge']} H {v['periyot']['haftalik']['bolge']}" for s, v in S["hisse"].items()))
        else:
            P = z3_pdf()
            _z3_gunluk("pdf", 0, f"{len(P['sayfa'])} sayfa; levha {len(P['levha'])}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_z3.error("HATA: %s\n%s", e, traceback.format_exc())
        _z3_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
