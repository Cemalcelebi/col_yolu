# -*- coding: utf-8 -*-
"""
col_qwen_kesif7 — 7. tur sorularının (COL_QWEN_R7_GOREV.md §3-§5) AYNI eğitim paketinde kendi ölçümümüz (KEŞİF-7). BETİMLEME: hüküm yok,
eşik arama yok; bütün eşikler R7 §3 ve KEŞİF-6'dan sabit; okumalar COL_QWEN_R7_KESIF_ON_KAYIT.md'de (ölçümden önce).

Soru A: haftalık karşılık (5 geçerli barlık bloklar) BÖLGE kuralı; Soru B: dört söz blok ölçeğinde; Soru C: overlap'ın uzunluktan arınmış hali;
D: kitaplık 12 / göz seti 25 ayrımı; E: kitaplık tablosu + arka plan yüzdelikleri.

Saklı sınav, COL_QWEN_BOLME.json ve kasadaki başka hiçbir dosya AÇILMAZ (yol kapısı). Ağ isteği yok. Çıktıya yalnız W.... kimliği yazılır
(hisse adı, gerçek tarih, lib_key yok). KEŞİF-6 kodu (col_qwen_kesif6.py) yalnız içe aktarılır; değiştirilmez.

Komutlar:
  python col_qwen_kesif7.py test   yalnız yapay veri: blok kurma, NA koşulu, BÖLGE üç şartı, geçersiz bar atlama, GÜNLÜK ORAN, B1 / B2 / B4, eşlemeli AUC.
  python col_qwen_kesif7.py kos    ön kapı (sha'lar + IZ_KARNE.ik_kontrol_kapisi) + ölçüm; COL_QWEN_R7_KESIF_SONUC.json ve COL_QWEN_R7_KESIF_RAPOR.md.
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import io
import json
import logging
import lzma
import math
import os
import re
import subprocess
import sys
import zipfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_Q7 = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

q7log = logging.getLogger("col.col_qwen_kesif7")
if not q7log.handlers:
    _h7 = logging.StreamHandler(sys.stderr)
    _h7.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_qwen_kesif7: %(message)s", "%H:%M:%S"))
    q7log.addHandler(_h7)
    q7log.setLevel(logging.INFO)
    q7log.propagate = False


class Q7Hata(RuntimeError):
    """Durdurucu hata (kapı / veri / şema / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
Q7_DIZIN = os.path.dirname(os.path.abspath(__file__))
Q7_KOK = os.path.abspath(os.path.join(Q7_DIZIN, "..", ".."))
Q7_YOL = {
    "paket": "/root/.kasa/ham/col_qwen/COL_QWEN_R1.xlsx",
    "anahtar": "/root/.kasa/ham/col_qwen/paket_anahtar.pkl",
    "onkayit": os.path.join(Q7_DIZIN, "COL_QWEN_R7_KESIF_ON_KAYIT.md"),
    "istanimi": os.path.join(Q7_DIZIN, "COL_QWEN_R7_IS_TANIMI.md"),
    "gorev": os.path.join(Q7_DIZIN, "COL_QWEN_R7_GOREV.md"),
    "kesif6": os.path.join(Q7_DIZIN, "col_qwen_kesif6.py"),
    "sonuc": os.path.join(Q7_DIZIN, "COL_QWEN_R7_KESIF_SONUC.json"),
    "rapor": os.path.join(Q7_DIZIN, "COL_QWEN_R7_KESIF_RAPOR.md"),
}
Q7_SHA = {
    "paket": "e76e13d419ef93a4b66d507532c5305ee1b38bf7d935daf9a54246053bd64ac2",
    "anahtar": "6c44b0f1b66ecb9c381d4703a82a150d8e7dd40cfa32a9e4276ba6d708a4c450",
    "onkayit": "c8533b5a9d530a9698a0ef951b1acb755914c42240996c0acb499894251943c2",   # mühür (yazım 2026-12-05T17:27:00Z)
    "istanimi": "ebd7bfaba091d806d453e87c9690352338a073201a74730055083eecfd20bd9f",
    "gorev": "b2c4eb81580495c9a5fab4bb24c2e88e64ded07426cd5a1e0d38b48e95bccf9e",
    "kesif6": "eb178be21c45929cdbb0dca0d2fce5214aa8d923ac54335cccbf6502c997f565",
}
Q7_ONKAYIT_ZAMAN = "2026-12-05T17:27:00Z"
Q7_YASAK = ("sinav", "bolme", "gt11", "colb", "/root/.kasa/ham/bk", "/root/.kasa/ham/col_b", "kasa.py", "gizli")
Q7_P = {"blok": 5, "norm_k0": 5, "norm_k1": 30, "norm_min": 20, "kucuk": 0.75, "maxp": 1.50, "kutu": 1.50, "say": 3,
        "gun_son": 20, "gun_once": 120, "gun_min": 100, "gun_kucuk": 0.75, "a2_min": 15, "b_min_blok": 3, "t2": 20,
        "G1": 4.0, "G2": 0.40}
Q7_HATA = [
    "H1 (kendi hatam, test yazımı; koşudan önce düzeltildi): şart 3 sentetik testinde KUTU4 beklentisi B_C(blok 1) = 100 alınarak 2,0 yazılmıştı; "
    "formülde B_C(blok 1) = 106 (son bloğun kapanışı) -> 8 / 106 / 0,04 = 1,887. Ölçüm kodu değişmedi, yalnız test beklentisi düzeltildi; test ondan sonra EXIT 0.",
    "H2 (kendi hatam, iletişim; ilk koşudan sonra düzeltildi): ilk koşunun rapor özetinde etiketleyenin adı geçiyordu ve bir Türkçe ek bozuktu; "
    "rapor kodunda yalnız gösterim metni değiştirildi (ad yerine 'etiketleyen'), PLAN DIŞI / HATA bölümleri eklendi ve kos yeniden koşuldu. "
    "Sonuç json'u ilk koşuyla sayısal olarak aynı (meta zaman / kod sha dışında; scratchpad'te diff ile denetlendi). Kod sha'sı bu yüzden ilk koşudakinden farklıdır.",
    "Bilgi (hata değil): W0205 (LIB_YES) T = bölge sonunda 24 tam blok geçmişi yok -> BÖLGE NA; W0009 (LIB_YES, 5 geçerli bar) B ölçüleri NA ve A2 O1'de m = 0. "
    "Arka planda 29 pencere BÖLGE NA (geçmiş kısa).",
]
Q7_PLAN_DISI = [
    "A2: arka planda m = 1..23 için 'en az bir EVET' payı tablosu (m eşli ortalamanın bileşenleri).",
    "B ve C1: LIB_NO ortancası sütunu; C1: LIB_YES içinde uzunlukla Spearman ve bölge uzunluğu (bar) ile Spearman.",
    "C2: G1 + G2'yi GEÇMEYENLER içinde ham overlap AUC.",
]
Q7_KORUNAN = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md",
              "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json", "arastirma_cikti/col_qwen/COL_QWEN_R7_IS_TANIMI.md",
              "arastirma_cikti/col_qwen/COL_QWEN_R7_GOREV.md", "arastirma_cikti/col_qwen/col_qwen_kesif6.py",
              "arastirma_cikti/col_qwen/COL_QWEN_R6_KESIF_ON_KAYIT.md", "arastirma_cikti/col_qwen/COL_QWEN_R6_KESIF_RAPOR.md"]


def _f(x):
    if x is None:
        return None
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    try:
        x = float(x)
    except (TypeError, ValueError):
        return x
    return None if not math.isfinite(x) else round(x, 6)


def _kapi(yol: str) -> str:
    k = str(yol).lower()
    for y in Q7_YASAK:
        if y in k:
            raise Q7Hata(f"YASAK dosya açılmak istendi: {yol}")
    return yol


def _sha(yol: str) -> str:
    _kapi(yol)
    h = hashlib.sha256()
    with open(yol, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _k6():
    """KEŞİF-6 modülü (yalnız içe aktarılır; sha kos'ta denetlenir)."""
    if Q7_DIZIN not in sys.path:
        sys.path.insert(0, Q7_DIZIN)
    import col_qwen_kesif6 as K6
    return K6


# ================================================================ 1) yapı taşları (tek pencere P: KEŞİF-6 pencere() sözlüğü)
def gecerli(P, T: int) -> np.ndarray:
    """T'ye kadar (dahil) geçerli bar indisleri, artan."""
    T = min(int(T), P["n"] - 1)
    if T < 0:
        return np.zeros(0, int)
    idx = np.arange(0, T + 1)
    return idx[P["ok"][idx]]


def blok_ozet(P, ix: Sequence[int]) -> Dict[str, float]:
    ix = list(ix)
    return {"o": float(P["o"][ix[0]]), "h": float(P["h"][ix].max()), "l": float(P["l"][ix].min()), "c": float(P["c"][ix[-1]]),
            "ilk": int(ix[0]), "son": int(ix[-1])}


def bloklar(P, T: int, k_max: int = 30) -> List[Dict[str, float]]:
    """T'den (dahil) geriye 5 geçerli barlık TAM bloklar; [0] = blok 1 (en yeni). Artık (en eskide < 5 bar) atılır."""
    g = gecerli(P, T)   # T geçersiz bar ise blok 1 T'den önceki son geçerli barla biter (çağıranlar T'yi geçerli bar seçer)
    B = []
    b = Q7_P["blok"]
    for k in range(k_max):
        hi = len(g) - k * b
        lo = hi - b
        if lo < 0:
            break
        B.append(blok_ozet(P, g[lo:hi]))
    return B


def haftalik(P, T: int) -> Dict[str, Any]:
    """R7 §3 BÖLGE (eşikler sabit). NA: blok 1..4 tam değil ya da k = 5..30'da < 20 tam blok."""
    B = bloklar(P, T, Q7_P["norm_k1"])
    na = {"NA": True, "BOLGE": None, "K4_SAY": None, "K4_MED": None, "K4_MAX": None, "KUTU4": None, "NORMAL": None,
          "s1": None, "s2": None, "s3": None, "nblok": len(B)}
    if len(B) < 4:
        return na
    norm_bl = B[Q7_P["norm_k0"] - 1:Q7_P["norm_k1"]]
    if len(norm_bl) < Q7_P["norm_min"]:
        return na
    boy = [(x["h"] - x["l"]) / x["c"] for x in B]
    NORMAL = float(np.median(boy[Q7_P["norm_k0"] - 1:Q7_P["norm_k1"]]))
    if not (NORMAL > 0):
        return na
    p = [boy[k] / NORMAL for k in range(4)]
    K4_SAY = int(sum(x <= Q7_P["kucuk"] for x in p))
    K4_MED = float(np.median(p)); K4_MAX = float(max(p))
    KUTU4 = float((max(x["h"] for x in B[:4]) - min(x["l"] for x in B[:4])) / B[0]["c"] / NORMAL)
    s1 = K4_SAY >= Q7_P["say"]; s2 = K4_MAX <= Q7_P["maxp"]; s3 = KUTU4 <= Q7_P["kutu"]
    return {"NA": False, "BOLGE": bool(s1 and s2 and s3), "K4_SAY": K4_SAY, "K4_MED": K4_MED, "K4_MAX": K4_MAX, "KUTU4": KUTU4,
            "NORMAL": NORMAL, "s1": bool(s1), "s2": bool(s2), "s3": bool(s3), "nblok": len(B), "p": p}


def gunluk_oran(P, T: int) -> Optional[float]:
    """Son 20 geçerli barın (h - l) / c ortancası / önceki 120 geçerli barın ortancası (en az 100)."""
    g = gecerli(P, T)
    if len(g) < Q7_P["gun_son"] + Q7_P["gun_min"]:
        return None
    son = g[-Q7_P["gun_son"]:]
    once = g[max(0, len(g) - Q7_P["gun_son"] - Q7_P["gun_once"]):len(g) - Q7_P["gun_son"]]
    if len(once) < Q7_P["gun_min"]:
        return None
    r = lambda ix: (P["h"][ix] - P["l"][ix]) / P["c"][ix]   # noqa: E731
    d = float(np.median(r(once)))
    return float(np.median(r(son)) / d) if d > 0 else None


def son_n(P, T: int, n: int) -> Optional[np.ndarray]:
    """T'de (dahil) biten n geçerli bar; yetmezse None."""
    g = gecerli(P, T)
    return g[-n:] if len(g) >= n and n > 0 else None


def b_olcu(P, g: np.ndarray) -> Dict[str, Optional[float]]:
    """R7 §4: bölgenin TAMAMEN içindeki bloklar (g = bölgenin geçerli bar indisleri). nb = floor(n/5) < 3 -> NA (B4 dahil)."""
    out = {"B1": None, "B2": None, "B3_ovl": None, "B3_step": None, "B4": None, "nb": 0}
    n = len(g); b = Q7_P["blok"]; nb = n // b
    out["nb"] = nb
    if nb < Q7_P["b_min_blok"]:
        return out
    B = [blok_ozet(P, g[n - (k + 1) * b:n - k * b]) for k in range(nb)][::-1]   # kronolojik
    alt = sum(min(x["o"], x["c"]) - x["l"] for x in B); ust = sum(x["h"] - max(x["o"], x["c"]) for x in B)
    out["B1"] = float(alt / ust) if ust > 0 else None
    gv = [abs(x["c"] - x["o"]) / (x["h"] - x["l"]) for x in B if x["h"] > x["l"]]
    out["B2"] = float(np.median(gv)) if gv else None
    # B3: c_prev = bloktan önceki son geçerli barın kapanışı (bölge dışında olabilir)
    tr, st = [], []
    for x in B:
        once = gecerli(P, x["ilk"] - 1)
        if len(once):
            cp = float(P["c"][once[-1]])
            t = max(x["h"], cp) - min(x["l"], cp)
            tr.append(t)
            if t > 0:
                st.append(abs(x["c"] - cp) / t)
        else:
            tr.append(x["h"] - x["l"])
    rng = max(x["h"] for x in B) - min(x["l"] for x in B)
    out["B3_ovl"] = float(sum(tr) / rng) if rng > 0 else None
    out["B3_step"] = float(np.median(st)) if st else None
    yar = n // 2
    l1 = float(P["l"][g[:yar]].min()); l2 = float(P["l"][g[n - yar:]].min())
    out["B4"] = float(l2 / l1) if l1 > 0 else None
    return out


def bolge_olc(P, g: np.ndarray, K6) -> Dict[str, Any]:
    """Bir bölge / dilim (g geçerli bar indisleri, ardışık geçerli) için bütün ölçüler."""
    s, e = int(g[0]), int(g[-1]); n = len(g)
    M: Dict[str, Any] = {"n": n}
    M["ovl"] = K6.overlap(P, s, e, "O1"); M["step"] = K6.step_eff(P, s, e)
    M["hatr"] = K6.h_atr(P, s, e); M["small"] = K6.small_ref60(P, s, e, "O1")
    M["G1"] = M["hatr"] is not None and M["hatr"] <= Q7_P["G1"]
    M["G2"] = M["small"] is not None and M["small"] >= Q7_P["G2"]
    M["G12"] = bool(M["G1"] and M["G2"])
    M["ovl_n"] = M["ovl"] / n if M["ovl"] is not None else None
    M["ovl_kok"] = M["ovl"] / math.sqrt(n) if M["ovl"] is not None else None
    M.update(b_olcu(P, g))
    return M


# ================================================================ 2) istatistik
def auc(a, b) -> Optional[float]:
    a = np.asarray([x for x in a if x is not None], float); b = np.asarray([x for x in b if x is not None], float)
    if not len(a) or not len(b):
        return None
    return float(((a[:, None] > b[None, :]).sum() + 0.5 * (a[:, None] == b[None, :]).sum()) / (len(a) * len(b)))


def esli_auc(ly: Dict[str, Optional[float]], esl: Dict[str, List[Optional[float]]]) -> Dict[str, Any]:
    """Eşlemeli AUC = LIB_YES bölgeleri üzerinden a_i ortalaması; havuz ortanca (O1) ve ortancaların ortancası (O2)."""
    a, havuz, ort, nn = [], [], [], []
    for w, x in ly.items():
        if x is None:
            continue
        ref = [v for v in esl.get(w, []) if v is not None]
        if not ref:
            continue
        r = np.asarray(ref, float)
        a.append(float(((r < x).sum() + 0.5 * (r == x).sum()) / len(r)))
        havuz += ref; ort.append(float(np.median(r))); nn.append(len(r))
    return {"n_ly": len(a), "auc_esli": float(np.mean(a)) if a else None, "bg_ortanca_havuz": float(np.median(havuz)) if havuz else None,
            "bg_ortanca_O2": float(np.median(ort)) if ort else None, "bg_n_ortanca": float(np.median(nn)) if nn else None}


def _med(x) -> Optional[float]:
    x = [v for v in x if v is not None]
    return float(np.median(x)) if x else None


def _spear(x, y) -> Optional[float]:
    from scipy.stats import spearmanr
    p = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(p) < 5:
        return None
    return float(spearmanr([a for a, _ in p], [b for _, b in p]).correlation)


# ================================================================ 3) ön kapı
def on_kapi() -> Dict[str, Any]:
    sys.path.insert(0, Q7_KOK)
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    for ad in ("onkayit", "istanimi", "gorev", "kesif6", "paket", "anahtar"):
        s = _sha(Q7_YOL[ad])
        if s != Q7_SHA[ad]:
            raise Q7Hata(f"{ad} sha değişmiş: {s}")
        Z[f"{ad}_sha"] = s
    IZ_KARNE.ik_kontrol_kapisi(Q7_YOL["onkayit"])
    Z["onkayit_mtime_utc"] = _dt.datetime.fromtimestamp(os.path.getmtime(Q7_YOL["onkayit"]), _dt.timezone.utc).isoformat()
    Z["onkayit_zaman"] = Q7_ONKAYIT_ZAMAN
    Z["kod_sha"] = _sha(os.path.abspath(__file__))
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    if Z["kos_zaman"] <= Q7_ONKAYIT_ZAMAN.replace("Z", "+00:00"):
        raise Q7Hata("koşu zamanı ön kayıttan önce")
    return Z


def korunan_degismedi() -> List[str]:
    try:
        o = subprocess.run(["git", "-C", Q7_KOK, "status", "--porcelain", "--"] + Q7_KORUNAN, capture_output=True, text=True, timeout=60)
        return [x for x in o.stdout.splitlines() if x.strip()]
    except (OSError, subprocess.SubprocessError) as ex:
        return [f"git denetimi koşmadı: {ex}"]


# ================================================================ 4) bağımsız saf döngü (öz denetim; KEŞİF-6 / üstteki fonksiyonlar kullanılmaz)
def saf_bolge_ve_b2(bars: pd.DataFrame, satirlar: List[Tuple[str, int, int]]) -> Dict[str, Any]:
    """bars: ham paket tablosu. satirlar: (win_id, region_start, region_end). A1 BOLGE EVET / HAYIR / NA sayımı ve B2 ortancası."""
    evet = hayir = na = 0; b2l = []
    for w, rs, re_ in satirlar:
        d = bars[bars.win_id == w].sort_values("bar")
        rows = [(int(r.bar), float(r.o), float(r.h), float(r.l), float(r.c)) for r in d.itertuples() if int(r.ok) == 1]
        upto = [x for x in rows if x[0] <= re_]
        blk = []
        i = len(upto)
        while i - 5 >= 0 and len(blk) < 30:
            ch = upto[i - 5:i]
            blk.append((ch[0][1], max(x[2] for x in ch), min(x[3] for x in ch), ch[-1][4]))
            i -= 5
        if len(blk) >= 24:
            boys = [(bh - bl) / bc for (_, bh, bl, bc) in blk]
            nm = sorted(boys[4:30]); m = len(nm)
            normal = nm[m // 2] if m % 2 else (nm[m // 2 - 1] + nm[m // 2]) / 2
            p = [boys[k] / normal for k in range(4)]
            kutu = (max(b[1] for b in blk[:4]) - min(b[2] for b in blk[:4])) / blk[0][3] / normal
            if sum(1 for x in p if x <= 0.75) >= 3 and max(p) <= 1.5 and kutu <= 1.5:
                evet += 1
            else:
                hayir += 1
        else:
            na += 1
        reg = [x for x in rows if rs <= x[0] <= re_]
        nb = len(reg) // 5
        if nb >= 3:
            gv = []
            for k in range(nb):
                ch = reg[len(reg) - (k + 1) * 5:len(reg) - k * 5]
                o, c = ch[0][1], ch[-1][4]; hh = max(x[2] for x in ch); ll = min(x[3] for x in ch)
                if hh > ll:
                    gv.append(abs(c - o) / (hh - ll))
            gv.sort(); m = len(gv)
            if m:
                b2l.append(gv[m // 2] if m % 2 else (gv[m // 2 - 1] + gv[m // 2]) / 2)
    b2l.sort(); m = len(b2l)
    return {"A1_evet": evet, "A1_hayir": hayir, "A1_na": na,
            "B2_ortanca": (b2l[m // 2] if m % 2 else (b2l[m // 2 - 1] + b2l[m // 2]) / 2) if m else None, "B2_n": m}


# ================================================================ 5) koşu
def kos() -> Dict[str, Any]:
    Z = on_kapi()
    K6 = _k6()
    q7log.info("ön kapı geçti; paket yükleniyor (KEŞİF-6 paket_yukle)")
    D = K6.paket_yukle()
    W, PW, kay = D["W"], D["PW"], D["kay"]
    LY = [r for r in W.itertuples() if r.label == "LIB_YES"]
    LN = [r for r in W.itertuples() if r.label == "LIB_NO"]
    BG = [r for r in W.itertuples() if r.family == "BACKGROUND"]
    LIB = [r for r in W.itertuples() if r.family == "LIBRARY"]
    SZ = K6.sozde_O1(W)
    R: Dict[str, Any] = {"meta": Z, "sozde_bos": sum(v is None for v in SZ.values())}
    R["saglama"] = {"bar": int(len(D["bars"])), "pencere": int(len(W)), "kitaplik": len(LIB), "arka_plan": len(BG), "LIB_YES": len(LY),
                    "LIB_NO": len(LN), "kitaplik_12": sum(kay[r.win_id] == "K" for r in LY), "goz_25": sum(kay[r.win_id] == "E" for r in LY)}
    beklenen = {"bar": 104165, "pencere": 444, "kitaplik": 44, "arka_plan": 400, "LIB_YES": 37, "LIB_NO": 7, "kitaplik_12": 12, "goz_25": 25}
    if R["saglama"] != beklenen:
        raise Q7Hata(f"dosya sağlaması tutmuyor: {R['saglama']}")

    # --- bölge geçerli bar indisleri ve T
    G: Dict[str, np.ndarray] = {}
    for r in LIB:
        P = PW[r.win_id]; ix = np.arange(int(r.region_start), int(r.region_end) + 1)
        G[r.win_id] = ix[P["ok"][ix]]
    for r in BG:
        L = SZ[r.win_id]
        if L is None:
            continue
        P = PW[r.win_id]; n = int(r.n_bars); ix = np.arange(n - L, n)
        G[r.win_id] = ix[P["ok"][ix]]
    BGW = [r.win_id for r in BG if r.win_id in G and len(G[r.win_id])]
    LYW = [r.win_id for r in LY]; LNW = [r.win_id for r in LN]
    lab = {r.win_id: r.label for r in W.itertuples()}
    uz = {r.win_id: int(r.region_end - r.region_start + 1) for r in LIB}
    for r in BG:
        if SZ[r.win_id] is not None:
            uz[r.win_id] = int(SZ[r.win_id])

    # --- pencere başına ölçüler (T = bölge sonu / T_bg)
    H: Dict[str, Dict[str, Any]] = {}; M: Dict[str, Dict[str, Any]] = {}; GO: Dict[str, Dict[str, Any]] = {}
    for w in LYW + LNW + BGW:
        P = PW[w]; g = G[w]; T = int(g[-1])
        H[w] = haftalik(P, T)
        M[w] = bolge_olc(P, g, K6)
        T2 = int(g[Q7_P["t2"] - 1]) if len(g) >= Q7_P["t2"] else T
        GO[w] = {"son": gunluk_oran(P, T), "bas20": gunluk_oran(P, T2)}

    def say_a1(ws):
        x = [H[w] for w in ws]
        ol = [h for h in x if not h["NA"]]
        return {"n": len(ws), "olculebilen": len(ol), "NA": len(ws) - len(ol), "EVET": sum(h["BOLGE"] for h in ol),
                "s1_K4SAY_ge3": sum(h["s1"] for h in ol), "s2_K4MAX_le150": sum(h["s2"] for h in ol), "s3_KUTU4_le150": sum(h["s3"] for h in ol),
                "evet_kimlik": [w for w in ws if H[w]["BOLGE"]] if len(ws) <= 50 else None}
    A: Dict[str, Any] = {}
    A["A1"] = {"LIB_YES": say_a1(LYW), "LIB_NO": say_a1(LNW), "BACKGROUND": say_a1(BGW)}
    A["A1"]["BACKGROUND"]["evet_pay"] = _f(A["A1"]["BACKGROUND"]["EVET"] / max(A["A1"]["BACKGROUND"]["olculebilen"], 1))

    # --- A2
    def a2_lib(w, okuma="O1"):
        P = PW[w]; g = G[w]; n = len(g)
        js = []
        j = 0
        while n - Q7_P["blok"] * j >= Q7_P["a2_min"] and n - Q7_P["blok"] * j > 0:
            js.append(j); j += 1
        if okuma == "O2" and not js and n > 0:
            js = [0]
        res = []
        for j in js:
            T = int(g[n - 1 - Q7_P["blok"] * j])
            res.append((j, haftalik(P, T)))
        olc_ = [(j, h) for j, h in res if not h["NA"]]
        ev = [j for j, h in olc_ if h["BOLGE"]]
        ilk = None
        if ev:
            jmax = max(ev); r_ = n - Q7_P["blok"] * jmax
            ilk = {"bar_bastan": r_, "pay": r_ / n}
        return {"m": len(js), "olculebilir": len(olc_), "herhangi": bool(ev), "ilk": ilk}
    A2L = {okm: {w: a2_lib(w, okm) for w in LYW + LNW} for okm in ("O1", "O2")}
    bg_cache: Dict[str, List[Dict[str, Any]]] = {}
    mmax = max([A2L["O2"][w]["m"] for w in LYW + LNW] + [1])
    for w in BGW:
        P = PW[w]; v = gecerli(P, int(G[w][-1]))
        bg_cache[w] = []
        for j in range(mmax):
            k = len(v) - 1 - Q7_P["blok"] * j
            bg_cache[w].append(haftalik(P, int(v[k])) if k >= 0 else {"NA": True, "BOLGE": None})

    def bg_any(m):
        pay_ol = [w for w in BGW if not bg_cache[w][0]["NA"]]
        k = sum(any((not h["NA"]) and h["BOLGE"] for h in bg_cache[w][:m]) for w in pay_ol)
        return k, len(pay_ol)

    def a2_ozet(ws, okm):
        x = {w: A2L[okm][w] for w in ws}
        uyg = [w for w in ws if x[w]["olculebilir"] > 0]
        ilk = [x[w]["ilk"] for w in uyg if x[w]["ilk"]]
        return {"n": len(ws), "uygulanamaz_m0": sum(x[w]["m"] == 0 for w in ws), "olculebilir": len(uyg), "herhangi_EVET": sum(x[w]["herhangi"] for w in uyg),
                "m_ortanca": _med([x[w]["m"] for w in ws if x[w]["m"] > 0]), "m_dagilim": {str(k): int(v) for k, v in pd.Series([x[w]["m"] for w in ws]).value_counts().sort_index().items()},
                "ilk_EVET_bar_bastan_ortanca": _med([i["bar_bastan"] for i in ilk]), "ilk_EVET_pay_ortanca": _med([i["pay"] for i in ilk]),
                "herhangi_kimlik": [w for w in uyg if x[w]["herhangi"]]}

    def a2_bg(ws, okm):
        """LIB grubunun m dağılımıyla eşlenmiş arka plan: her w için m_w kadar T; i başına pay, ortalaması."""
        paylar = []
        for w in ws:
            m = A2L[okm][w]["m"]
            if m <= 0 or A2L[okm][w]["olculebilir"] == 0:
                continue
            k, n_ = bg_any(m)
            paylar.append(k / n_ if n_ else None)
        paylar = [p for p in paylar if p is not None]
        k1, n1 = bg_any(1)
        return {"eslenen_bolge": len(paylar), "bg_herhangi_pay_esli": _f(np.mean(paylar)) if paylar else None,
                "bg_beklenen_sayi_LIBgrubunda": _f(np.sum(paylar)) if paylar else None, "bg_payda_ilkT_olculebilir": n1, "bg_m1_pay": _f(k1 / max(n1, 1))}
    A["A2"] = {}
    for okm in ("O1", "O2"):
        A["A2"][okm] = {"LIB_YES": a2_ozet(LYW, okm), "LIB_NO": a2_ozet(LNW, okm), "BACKGROUND_LIB_YES_esli": a2_bg(LYW, okm),
                        "BACKGROUND_LIB_NO_esli": a2_bg(LNW, okm)}
    A["A2"]["bg_m_pay"] = {str(m): _f(bg_any(m)[0] / max(bg_any(m)[1], 1)) for m in range(1, mmax + 1)}

    # --- A3
    A["A3"] = {}
    for k in ("K4_MED", "K4_MAX", "KUTU4"):
        y = [H[w][k] for w in LYW]; b = [H[w][k] for w in BGW]; nn = [H[w][k] for w in LNW]
        A["A3"][k] = {"LIB_YES_ortanca": _f(_med(y)), "LIB_YES_n": sum(v is not None for v in y), "BG_ortanca": _f(_med(b)),
                      "BG_n": sum(v is not None for v in b), "AUC": _f(auc(y, b)), "LIB_NO_ortanca": _f(_med(nn))}

    # --- A4
    def capraz(ws):
        t = {"G12_EVET": 0, "G12_HAYIR": 0, "G12_NA": 0, "degil_EVET": 0, "degil_HAYIR": 0, "degil_NA": 0}
        for w in ws:
            a = "G12" if M[w]["G12"] else "degil"
            b = "NA" if H[w]["NA"] else ("EVET" if H[w]["BOLGE"] else "HAYIR")
            t[f"{a}_{b}"] += 1
        return t
    A["A4"] = {"LIB_YES": capraz(LYW), "BACKGROUND": capraz(BGW), "LIB_NO": capraz(LNW),
               "LIB_YES_G12_haftalik_HAYIR_kimlik": [w for w in LYW if M[w]["G12"] and not H[w]["NA"] and not H[w]["BOLGE"]],
               "LIB_YES_G12_haftalik_NA_kimlik": [w for w in LYW if M[w]["G12"] and H[w]["NA"]],
               "LIB_YES_G12_haftalik_EVET_kimlik": [w for w in LYW if M[w]["G12"] and H[w]["BOLGE"]]}

    # --- A5
    def a5(ws):
        o = {}
        for nk in ("son", "bas20"):
            v = [GO[w][nk] for w in ws]
            vv = [x for x in v if x is not None]
            o[nk] = {"ortanca": _f(_med(vv)), "n": len(vv), "NA": len(v) - len(vv), "kucuk": sum(x <= Q7_P["gun_kucuk"] for x in vv),
                     "kucuk_pay": _f(np.mean([x <= Q7_P["gun_kucuk"] for x in vv])) if vv else None}
        t = {}
        for w in ws:
            a = "NA" if GO[w]["son"] is None else ("kucuk" if GO[w]["son"] <= Q7_P["gun_kucuk"] else "degil")
            b = "NA" if H[w]["NA"] else ("EVET" if H[w]["BOLGE"] else "HAYIR")
            t[f"gun_{a}__bolge_{b}"] = t.get(f"gun_{a}__bolge_{b}", 0) + 1
        o["capraz_T_son"] = dict(sorted(t.items()))
        return o
    A["A5"] = {"LIB_YES": a5(LYW), "LIB_NO": a5(LNW), "BACKGROUND": a5(BGW)}
    R["A"] = A

    # --- eşleme: her LIB_YES (n geçerli bar) -> her arka plan penceresinde T_bg'de biten n geçerli bar
    ESL: Dict[int, Dict[str, Dict[str, Any]]] = {}
    for n in sorted({len(G[w]) for w in LYW}):
        ESL[n] = {}
        for b in BGW:
            g = son_n(PW[b], int(G[b][-1]), n)
            if g is not None:
                ESL[n][b] = bolge_olc(PW[b], g, K6)

    def esli(k, ws=None, filt=None, bg_filt=None):
        ws = ws or LYW
        ly = {w: M[w][k] for w in ws if (filt is None or filt(w))}
        es = {w: [m[k] for m in ESL[len(G[w])].values() if (bg_filt is None or bg_filt(m))] for w in ly}
        return ly, es

    def b_satir(k, ws=None):
        ly, es = esli(k, ws)
        e = esli_auc(ly, es)
        return {"LIB_YES_ortanca": _f(_med(ly.values())), "n": sum(v is not None for v in ly.values()),
                "BG_esli_ortanca_havuz": _f(e["bg_ortanca_havuz"]), "BG_esli_ortanca_O2": _f(e["bg_ortanca_O2"]), "AUC_esli": _f(e["auc_esli"]),
                "esli_n_ly": e["n_ly"], "BG_esli_n_ortanca": _f(e["bg_n_ortanca"]),
                "AUC_ham": _f(auc(list(ly.values()), [M[b][k] for b in BGW])), "BG_ham_ortanca": _f(_med([M[b][k] for b in BGW])),
                "LIB_NO_ortanca": _f(_med([M[w][k] for w in LNW]))}
    R["B"] = {k: b_satir(k) for k in ("B1", "B2", "B3_ovl", "B3_step", "B4")}

    # --- C
    bl = [uz[b] for b in BGW]; bn = [M[b]["n"] for b in BGW]
    C1 = {}
    for k in ("ovl", "ovl_n", "ovl_kok"):
        d = b_satir(k)
        d["spearman_bg_uzunluk_n"] = _f(_spear(bn, [M[b][k] for b in BGW]))
        d["spearman_bg_bolge_uzunlugu"] = _f(_spear(bl, [M[b][k] for b in BGW]))
        d["spearman_LIB_YES_n"] = _f(_spear([M[w]["n"] for w in LYW], [M[w][k] for w in LYW]))
        C1[k] = d
    ly_g = [w for w in LYW if M[w]["G12"]]; bg_g = [b for b in BGW if M[b]["G12"]]
    ly2, es2 = esli("ovl", filt=lambda w: M[w]["G12"], bg_filt=lambda m: m["G12"])
    e2 = esli_auc(ly2, es2)
    C2 = {"O1_ham": {"LIB_YES_n": len(ly_g), "BG_n": len(bg_g), "LIB_YES_ovl_ortanca": _f(_med([M[w]["ovl"] for w in ly_g])),
                     "BG_ovl_ortanca": _f(_med([M[b]["ovl"] for b in bg_g])), "AUC": _f(auc([M[w]["ovl"] for w in ly_g], [M[b]["ovl"] for b in bg_g])),
                     "LIB_YES_kimlik": ly_g},
          "O2_esli": {"n_ly": e2["n_ly"], "AUC_esli": _f(e2["auc_esli"]), "BG_ortanca_havuz": _f(e2["bg_ortanca_havuz"]),
                      "BG_esli_n_ortanca": _f(e2["bg_n_ortanca"])},
          "ek_G12_gecmeyen_ham": {"LIB_YES_n": sum(not M[w]["G12"] for w in LYW), "AUC": _f(auc([M[w]["ovl"] for w in LYW if not M[w]["G12"]], [M[b]["ovl"] for b in BGW if not M[b]["G12"]]))}}
    R["C"] = {"C1": C1, "C2": C2}

    # --- D
    Dd = {}
    for kk, ad in (("K", "kitaplik_12"), ("E", "goz_25")):
        ws = [w for w in LYW if kay[w] == kk]
        Dd[ad] = {"A1": say_a1(ws), "A2_O1": a2_ozet(ws, "O1"), "A2_O1_bg_esli": a2_bg(ws, "O1"), "A2_O2": a2_ozet(ws, "O2"), "A5": a5(ws), "B1": b_satir("B1", ws)}
    R["D"] = Dd

    # --- E kitaplık tablosu + arka plan yüzdelikleri
    tab = []
    for r in LIB:
        w = r.win_id; h = H.get(w) or haftalik(PW[w], int(G[w][-1]))
        m = M.get(w) or bolge_olc(PW[w], G[w], K6)
        tab.append({"win_id": w, "label": r.label, "bolge_uzunlugu": uz[w], "n_gecerli": int(len(G[w])), "overlap": _f(m["ovl"]), "step_eff": _f(m["step"]),
                    "G1_h_atr": _f(m["hatr"]), "G2_small_ref60": _f(m["small"]), "K4_SAY": h["K4_SAY"], "K4_MED": _f(h["K4_MED"]), "K4_MAX": _f(h["K4_MAX"]),
                    "KUTU4": _f(h["KUTU4"]), "BOLGE": "NA" if h["NA"] else ("EVET" if h["BOLGE"] else "HAYIR"), "B1": _f(m["B1"]), "B2": _f(m["B2"]), "B4": _f(m["B4"]),
                    "GUNLUK_ORAN": _f(GO[w]["son"]), "kaynak": {"K": "K", "E": "G", "N": "N"}.get(kay[w], "?")})
    R["E_kitaplik"] = tab
    q1, q2 = np.quantile(bl, [1 / 3, 2 / 3])
    dil = {"tumu": BGW, "kisa": [b for b in BGW if uz[b] <= q1], "orta": [b for b in BGW if q1 < uz[b] <= q2], "uzun": [b for b in BGW if uz[b] > q2]}
    olcler = ["ovl", "step", "hatr", "small", "K4_SAY", "K4_MED", "K4_MAX", "KUTU4", "B1", "B2", "B4", "GUNLUK_ORAN"]

    def deger(b, k):
        if k in ("K4_SAY", "K4_MED", "K4_MAX", "KUTU4"):
            return H[b][k]
        if k == "GUNLUK_ORAN":
            return GO[b]["son"]
        return M[b][k]
    E_bg = {"dilim_sinirlari_bolge_uzunlugu": [_f(q1), _f(q2)], "dilim": {}}
    for ad, ws in dil.items():
        E_bg["dilim"][ad] = {"n_pencere": len(ws)}
        for k in olcler:
            v = [deger(b, k) for b in ws]; v = [x for x in v if x is not None]
            E_bg["dilim"][ad][k] = {"n": len(v), **({f"p{q}": _f(np.percentile(v, q)) for q in (5, 25, 50, 75, 95)} if v else {})}
        bo = [H[b] for b in ws if not H[b]["NA"]]
        E_bg["dilim"][ad]["BOLGE_EVET_pay"] = _f(np.mean([h["BOLGE"] for h in bo])) if bo else None
    R["E_arka_plan"] = E_bg

    # --- öz denetim: saf döngü (A1 LIB_YES ve B2 LIB_YES ortancası) + >= 3 pencerede blok ölçüleri elle
    sl = [(r.win_id, int(r.region_start), int(r.region_end)) for r in LY]
    saf = saf_bolge_ve_b2(D["bars"], sl)
    R["oz_denetim"] = {"saf": saf, "ana": {"A1_evet": A["A1"]["LIB_YES"]["EVET"], "A1_na": A["A1"]["LIB_YES"]["NA"],
                                           "B2_ortanca": R["B"]["B2"]["LIB_YES_ortanca"], "B2_n": R["B"]["B2"]["n"]}}
    R["oz_denetim"]["esit"] = bool(saf["A1_evet"] == A["A1"]["LIB_YES"]["EVET"] and saf["A1_na"] == A["A1"]["LIB_YES"]["NA"]
                                   and saf["B2_n"] == R["B"]["B2"]["n"] and saf["B2_ortanca"] is not None
                                   and abs(saf["B2_ortanca"] - R["B"]["B2"]["LIB_YES_ortanca"]) < 1e-5)
    R["korunan_dosya_degisikligi"] = korunan_degismedi()
    _kimlik_tara(R)
    with open(Q7_YOL["sonuc"], "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1, default=_f)
    rapor_yaz(R)
    q7log.info("bitti; öz denetim eşit = %s", R["oz_denetim"]["esit"])
    return R


def _kimlik_tara(R: Dict[str, Any]) -> None:
    """Çıktıda gerçek tarih kalıbı olamaz (meta zamanları hariç)."""
    kopya = dict(R); kopya.pop("meta", None)
    m = re.search(r"\b(19|20)\d\d-\d\d-\d\d\b", json.dumps(kopya, default=_f))
    if m:
        raise Q7Hata(f"çıktıda tarih kalıbı: {m.group(0)}")


# ================================================================ 6) rapor
def _v(x, nd=3):
    if x is None:
        return "NA"
    if isinstance(x, bool):
        return "EVET" if x else "HAYIR"
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if isinstance(x, float):
        return f"{x:.{nd}f}".replace(".", ",")
    return str(x)


def rapor_yaz(R: Dict[str, Any]) -> None:
    A, B, C, D = R["A"], R["B"], R["C"], R["D"]
    a1y, a1n, a1b = A["A1"]["LIB_YES"], A["A1"]["LIB_NO"], A["A1"]["BACKGROUND"]
    a2 = A["A2"]["O1"]; a2y = a2["LIB_YES"]; a2b = a2["BACKGROUND_LIB_YES_esli"]
    a5y, a5b = A["A5"]["LIB_YES"], A["A5"]["BACKGROUND"]
    dk, dg = D["kitaplik_12"], D["goz_25"]
    L = ["# COL_QWEN R7 KEŞİF-7 RAPORU — haftalık ölçek (BÖLGE), dört söz blok ölçeğinde, overlap'ın temiz hali (yalnız eğitim paketi; betimleme)", "",
         f"Ön kayıt: COL_QWEN_R7_KESIF_ON_KAYIT.md sha256 `{R['meta']['onkayit_sha']}` (yazım {R['meta']['onkayit_zaman']}); koşu {R['meta']['kos_zaman']}; "
         f"kod sha256 `{R['meta']['kod_sha']}`. Hüküm yok; eşikler sabit (R7 §3, KEŞİF-6).", "",
         "## Düz dille özet", "",
         f"1. Haftalık küçük mum bölgesi kuralı, bölgenin son gününde: etiketleyenin çöl dediği 37 bölgeden ölçülebilen {a1y['olculebilen']} bölgenin {a1y['EVET']} tanesinde EVET "
         f"({a1y['NA']} çölde yeterli geçmiş yok). Rastgele grafiklerde (arka plan) {a1b['olculebilen']}'de {a1b['EVET']} ({_v(a1b['evet_pay'])}). 'Değil' denen 7'de {a1n['EVET']} / {a1n['olculebilen']}.",
         f"2. Bölgenin içinde her hafta sonunda bakılınca (en az bir kez EVET): çöllerde {a2y['herhangi_EVET']} / {a2y['olculebilir']}; arka planda aynı sayıda bakışla beklenen pay {_v(a2b['bg_herhangi_pay_esli'])} "
         f"(çöl grubunda beklenen sayı {_v(a2b['bg_beklenen_sayi_LIBgrubunda'], 1)}).",
         f"3. Etiketleyenin kendi çizdiği 12 çölde (kitaplık) bölge sonunda {dk['A1']['EVET']} / {dk['A1']['olculebilen']}, içeride herhangi bir hafta {dk['A2_O1']['herhangi_EVET']} / {dk['A2_O1']['olculebilir']}; "
         f"göz setinden onaylanan 25'te {dg['A1']['EVET']} / {dg['A1']['olculebilen']} ve {dg['A2_O1']['herhangi_EVET']} / {dg['A2_O1']['olculebilir']}.",
         f"4. Günlük küçük mum (son 20 gün mum boyu, önceki 120 günün 0,75 katı ya da altı), bölge sonunda: çöllerde {a5y['son']['kucuk']} / {a5y['son']['n']} ({_v(a5y['son']['kucuk_pay'])}), "
         f"arka planda {a5b['son']['kucuk']} / {a5b['son']['n']} ({_v(a5b['son']['kucuk_pay'])}); kitaplık 12'de {dk['A5']['son']['kucuk']} / {dk['A5']['son']['n']}, göz 25'te {dg['A5']['son']['kucuk']} / {dg['A5']['son']['n']}.",
         f"5. Günlük küçük x haftalık bölge (çöller, bölge sonu): {_capraz_metin(a5y['capraz_T_son'])}.",
         f"   Aynı tablo arka planda: {_capraz_metin(a5b['capraz_T_son'])}.",
         f"6. Dört söz haftalık bloklarla (eşlemeli AUC; 0,5 = ayırmıyor, 1'e yakın = çöllerde daha büyük, 0'a yakın = daha küçük): alt / üst fitil {_v(B['B1']['AUC_esli'])}, "
         f"gövde payı {_v(B['B2']['AUC_esli'])}, blok overlap {_v(B['B3_ovl']['AUC_esli'])}, blok adım verimi {_v(B['B3_step']['AUC_esli'])}, dip savunması (ikinci yarı dibi / ilk yarı dibi) {_v(B['B4']['AUC_esli'])}.",
         f"7. Overlap'ın uzunluktan arınmış hali: arka planda uzunlukla sıra korelasyonu ham {_v(C['C1']['ovl']['spearman_bg_uzunluk_n'])}, overlap / n {_v(C['C1']['ovl_n']['spearman_bg_uzunluk_n'])}, "
         f"overlap / kök(n) {_v(C['C1']['ovl_kok']['spearman_bg_uzunluk_n'])}; eşlemeli AUC sırasıyla {_v(C['C1']['ovl']['AUC_esli'])}, {_v(C['C1']['ovl_n']['AUC_esli'])}, {_v(C['C1']['ovl_kok']['AUC_esli'])}.",
         f"8. Günlük G1 + G2'yi geçenler içinde overlap: çöl {C['C2']['O1_ham']['LIB_YES_n']}, arka plan {C['C2']['O1_ham']['BG_n']}; AUC ham {_v(C['C2']['O1_ham']['AUC'])}, eşlemeli {_v(C['C2']['O2_esli']['AUC_esli'])} (n küçük).",
         "9. Bunlar sayıdır; kural / iz hükmü değildir. Örneklem küçük (37 / 12 / 25). Yakalama hedefi %70 (R7 §2.6): bölge sonunda ve bölge içinde herhangi bir haftada tutmuyor (yukarıdaki sayılar).", ""]
    # A1
    L += ["## A — HAFTALIK ÖLÇEK", "", "### A1. T = bölge sonu (BÖLGE ve üç şart tek başına; ölçülebilenler içinde)", "",
          "| grup | n | ölçülebilen | NA | BÖLGE EVET | K4_SAY >= 3 | K4_MAX <= 1,50 | KUTU4 <= 1,50 |", "|---|---|---|---|---|---|---|---|"]
    for g, x in A["A1"].items():
        L.append(f"| {g} | {x['n']} | {x['olculebilen']} | {x['NA']} | {x['EVET']} | {x['s1_K4SAY_ge3']} | {x['s2_K4MAX_le150']} | {x['s3_KUTU4_le150']} |")
    L += ["", f"LIB_YES EVET kimlikleri: {', '.join(a1y['evet_kimlik']) or '-'}; LIB_NO EVET: {', '.join(a1n['evet_kimlik']) or '-'}.", ""]
    L += ["### A2. Bölge içinde her blok sonunda (en az bir EVET)", "",
          "| okuma | grup | n | m = 0 (uygulanamaz) | ölçülebilir | en az bir EVET | m ortanca | ilk EVET bölge başından bar (ortanca) | ilk EVET / n (ortanca) |", "|---|---|---|---|---|---|---|---|---|"]
    for okm in ("O1", "O2"):
        for g in ("LIB_YES", "LIB_NO"):
            x = A["A2"][okm][g]
            L.append(f"| {okm} | {g} | {x['n']} | {x['uygulanamaz_m0']} | {x['olculebilir']} | {x['herhangi_EVET']} | {_v(x['m_ortanca'],1)} | {_v(x['ilk_EVET_bar_bastan_ortanca'],1)} | {_v(x['ilk_EVET_pay_ortanca'])} |")
    L += ["", "| okuma | arka plan eşlemesi | eşlenen bölge | arka plan 'en az bir EVET' payı (m eşli ortalama) | beklenen sayı (grup içinde) | payda (ilk T ölçülebilir pencere) | m = 1 payı |", "|---|---|---|---|---|---|---|"]
    for okm in ("O1", "O2"):
        for g in ("BACKGROUND_LIB_YES_esli", "BACKGROUND_LIB_NO_esli"):
            x = A["A2"][okm][g]
            L.append(f"| {okm} | {g} | {x['eslenen_bolge']} | {_v(x['bg_herhangi_pay_esli'])} | {_v(x['bg_beklenen_sayi_LIBgrubunda'],2)} | {x['bg_payda_ilkT_olculebilir']} | {_v(x['bg_m1_pay'])} |")
    L += ["", f"LIB_YES m dağılımı (O1): {a2y['m_dagilim']}; arka plan m başına pay: {A['A2']['bg_m_pay']}.", f"LIB_YES 'en az bir EVET' kimlikleri (O1): {', '.join(a2y['herhangi_kimlik']) or '-'}.", ""]
    L += ["### A3. Dört blok ölçüleri (uzunluk sabit)", "", "| ölçü | LIB_YES ortanca (n) | arka plan ortanca (n) | AUC | LIB_NO ortanca |", "|---|---|---|---|---|"]
    for k, x in A["A3"].items():
        L.append(f"| {k} | {_v(x['LIB_YES_ortanca'])} ({x['LIB_YES_n']}) | {_v(x['BG_ortanca'])} ({x['BG_n']}) | {_v(x['AUC'])} | {_v(x['LIB_NO_ortanca'])} |")
    L += ["", "### A4. Günlük (G1 ve G2 birlikte) x haftalık BÖLGE", "", "| grup | G1+G2 & EVET | G1+G2 & HAYIR | G1+G2 & NA | değil & EVET | değil & HAYIR | değil & NA |", "|---|---|---|---|---|---|---|"]
    for g in ("LIB_YES", "BACKGROUND", "LIB_NO"):
        x = A["A4"][g]
        L.append(f"| {g} | {x['G12_EVET']} | {x['G12_HAYIR']} | {x['G12_NA']} | {x['degil_EVET']} | {x['degil_HAYIR']} | {x['degil_NA']} |")
    L += ["", f"Günlükte G1 + G2 geçip haftalıkta BÖLGE HAYIR olan LIB_YES: {', '.join(A['A4']['LIB_YES_G12_haftalik_HAYIR_kimlik']) or '-'}; haftalık NA: "
          f"{', '.join(A['A4']['LIB_YES_G12_haftalik_NA_kimlik']) or '-'}; haftalık EVET: {', '.join(A['A4']['LIB_YES_G12_haftalik_EVET_kimlik']) or '-'}.", ""]
    L += ["### A5. GÜNLÜK ORAN (son 20 / önceki 120 geçerli bar; küçük <= 0,75)", "",
          "| grup | nokta | ortanca | n | NA | küçük | küçük payı |", "|---|---|---|---|---|---|---|"]
    for g in ("LIB_YES", "LIB_NO", "BACKGROUND"):
        for nk, ad in (("son", "bölge sonu"), ("bas20", "bölge başı + 20. bar")):
            x = A["A5"][g][nk]
            L.append(f"| {g} | {ad} | {_v(x['ortanca'])} | {x['n']} | {x['NA']} | {x['kucuk']} | {_v(x['kucuk_pay'])} |")
    L += ["", "GÜNLÜK KÜÇÜK x BÖLGE (T = bölge sonu):", ""]
    for g in ("LIB_YES", "BACKGROUND", "LIB_NO"):
        L.append(f"- {g}: {A['A5'][g]['capraz_T_son']}")
    L += ["", "## B — DÖRT SÖZ, BLOK ÖLÇEĞİNDE (bölge içindeki tam bloklar; < 3 blok NA)", "",
          "| ölçü | LIB_YES ortanca | n | arka plan eşlemeli ortanca (havuz) | eşlemeli ortanca (O2) | eşlemeli AUC | ham AUC (bilgi) | arka plan ham ortanca | LIB_NO ortanca |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, ad in (("B1", "B1 alt / üst fitil"), ("B2", "B2 gövde payı"), ("B3_ovl", "B3 overlap (blok)"), ("B3_step", "B3 step_eff (blok)"), ("B4", "B4 dip savunması")):
        x = B[k]
        L.append(f"| {ad} | {_v(x['LIB_YES_ortanca'])} | {x['n']} | {_v(x['BG_esli_ortanca_havuz'])} | {_v(x['BG_esli_ortanca_O2'])} | {_v(x['AUC_esli'])} | {_v(x['AUC_ham'])} | {_v(x['BG_ham_ortanca'])} | {_v(x['LIB_NO_ortanca'])} |")
    L += ["", "## C — OVERLAP'IN TEMİZ HALİ", "", "### C1", "",
          "| ölçü | LIB_YES ortanca | n | arka plan eşlemeli ortanca | eşlemeli AUC | ham AUC | arka plan Spearman (n geçerli) | arka plan Spearman (bölge uzunluğu) | LIB_YES Spearman (n) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, ad in (("ovl", "overlap (ham)"), ("ovl_n", "overlap / n"), ("ovl_kok", "overlap / kök(n)")):
        x = C["C1"][k]
        L.append(f"| {ad} | {_v(x['LIB_YES_ortanca'])} | {x['n']} | {_v(x['BG_esli_ortanca_havuz'])} | {_v(x['AUC_esli'])} | {_v(x['AUC_ham'])} | {_v(x['spearman_bg_uzunluk_n'])} | {_v(x['spearman_bg_bolge_uzunlugu'])} | {_v(x['spearman_LIB_YES_n'])} |")
    c2 = C["C2"]
    L += ["", "### C2. G1 ve G2'yi birlikte geçenler içinde overlap", "",
          f"- O1 ham: LIB_YES n {c2['O1_ham']['LIB_YES_n']} (ortanca {_v(c2['O1_ham']['LIB_YES_ovl_ortanca'])}), arka plan n {c2['O1_ham']['BG_n']} (ortanca {_v(c2['O1_ham']['BG_ovl_ortanca'])}), AUC {_v(c2['O1_ham']['AUC'])}; LIB_YES kimlikleri: {', '.join(c2['O1_ham']['LIB_YES_kimlik']) or '-'}.",
          f"- O2 eşlemeli (arka plan dilimi de kendi diliminde G1 + G2 geçer): eşlenen LIB_YES {c2['O2_esli']['n_ly']}, eşlemeli AUC {_v(c2['O2_esli']['AUC_esli'])}, arka plan havuz ortanca {_v(c2['O2_esli']['BG_ortanca_havuz'])}, eşlenen dilim sayısı ortancası {_v(c2['O2_esli']['BG_esli_n_ortanca'],1)}.",
          f"- Bilgi: G1 + G2 geçmeyenler içinde ham AUC {_v(c2['ek_G12_gecmeyen_ham']['AUC'])} (LIB_YES n {c2['ek_G12_gecmeyen_ham']['LIB_YES_n']}).", ""]
    L += ["## D — ETİKET KAYNAĞI AYRIMI (LIB_YES içinde; örneklem küçük)", "",
          "| grup | A1 EVET / ölçülebilen (NA) | A2 O1 en az bir EVET / ölçülebilir | A2 arka plan eşli pay | A5 günlük küçük (bölge sonu) | A5 günlük küçük (baş + 20) | B1 ortanca (n) | B1 eşlemeli AUC |", "|---|---|---|---|---|---|---|---|"]
    for ad, x in D.items():
        L.append(f"| {ad} | {x['A1']['EVET']} / {x['A1']['olculebilen']} ({x['A1']['NA']}) | {x['A2_O1']['herhangi_EVET']} / {x['A2_O1']['olculebilir']} | {_v(x['A2_O1_bg_esli']['bg_herhangi_pay_esli'])} | "
                 f"{x['A5']['son']['kucuk']} / {x['A5']['son']['n']} | {x['A5']['bas20']['kucuk']} / {x['A5']['bas20']['n']} | {_v(x['B1']['LIB_YES_ortanca'])} ({x['B1']['n']}) | {_v(x['B1']['AUC_esli'])} |")
    L += ["", "GÜNLÜK KÜÇÜK x BÖLGE kaynak ayrımı: " + "; ".join(f"{ad}: {x['A5']['capraz_T_son']}" for ad, x in D.items()), ""]
    L += ["## E — KİTAPLIK TABLOSU (44 satır; virgülle ayrılmış; ondalık nokta)", "",
          "```", "window_id,label,bolge_uzunlugu,n_gecerli,overlap,step_eff,G1_h_atr,G2_small_ref60,K4_SAY,K4_MED,K4_MAX,KUTU4,BOLGE,B1,B2,B4,GUNLUK_ORAN,kaynak"]
    for t in R["E_kitaplik"]:
        L.append(",".join("NA" if t[k] is None else str(t[k]) for k in ("win_id", "label", "bolge_uzunlugu", "n_gecerli", "overlap", "step_eff", "G1_h_atr", "G2_small_ref60", "K4_SAY",
                                                                     "K4_MED", "K4_MAX", "KUTU4", "BOLGE", "B1", "B2", "B4", "GUNLUK_ORAN", "kaynak")))
    L += ["```", "", f"### ARKA PLAN TABLOSU (sözde bölge; uzunluk dilim sınırları {R['E_arka_plan']['dilim_sinirlari_bolge_uzunlugu']})", "",
          "| dilim | ölçü | n | %5 | %25 | %50 | %75 | %95 |", "|---|---|---|---|---|---|---|---|"]
    for ad, d in R["E_arka_plan"]["dilim"].items():
        for k, x in d.items():
            if not isinstance(x, dict):
                continue
            L.append(f"| {ad} | {k} | {x['n']} | " + " | ".join(_v(x.get(f'p{q}')) for q in (5, 25, 50, 75, 95)) + " |")
        L.append(f"| {ad} | BÖLGE EVET payı | {d['n_pencere']} | | | {_v(d['BOLGE_EVET_pay'])} | | |")
    L += ["", "## Öz denetim", "", f"- saf döngü (A1 LIB_YES, B2 LIB_YES): {R['oz_denetim']['saf']}; ana kod: {R['oz_denetim']['ana']}; eşit = {R['oz_denetim']['esit']}",
          f"- dosya sağlaması: {R['saglama']}; sözde bölgesiz arka plan penceresi: {R['sozde_bos']}",
          f"- korunan dosya değişikliği (git status): {R['korunan_dosya_degisikligi'] or 'yok'}", "",
          "## KONTROL LİSTESİ", "", "Ön kayıttaki tablo (K1-K14; K5, K7, K14 UYGULANMAZ, gerisi EVET + kanıt) `IZ_KARNE.ik_kontrol_kapisi` ile koşudan önce denetlendi (geçti).", "",
          "", "Not (C1): eşlemeli karşılaştırmada her LIB_YES aynı n'li dilimlerle karşılaştırıldığı için overlap, overlap / n ve overlap / kök(n) aynı sırayı verir; "
          "üç eşlemeli AUC'nin eşit çıkması tanım gereğidir. Uzunluktan arınmışlığı ham AUC ve arka plan Spearman sütunları gösterir.", "",
          "## PLAN DIŞI (ön kayıtta yazılı değildi; bilgi)", ""] + [f"- {x}" for x in Q7_PLAN_DISI] + ["", "## HATA", ""] + [f"- {x}" for x in Q7_HATA] + [""]
    with open(Q7_YOL["rapor"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def _capraz_metin(t: Dict[str, int]) -> str:
    ad = {"gun_kucuk__bolge_EVET": "ikisi de", "gun_kucuk__bolge_HAYIR": "yalnız günlük", "gun_degil__bolge_EVET": "yalnız haftalık", "gun_degil__bolge_HAYIR": "hiçbiri"}
    parca = [f"{v} {t.get(k, 0)}" for k, v in ad.items()]
    na = sum(x for k, x in t.items() if "NA" in k)
    return ", ".join(parca) + (f", ölçülemeyen {na}" if na else "")


# ================================================================ 7) öz sınama (yalnız yapay veri)
def test() -> Dict[str, Any]:
    S: Dict[str, Any] = {}
    K6 = _k6()

    def iddia(ad, kosul):
        S[ad] = bool(kosul)
        if not kosul:
            raise Q7Hata(f"öz sınama tutmadı: {ad}")

    def seri(boylar_blok, ok=None, c=100.0):
        """Her blok 5 bar; bloğun boyu verilen oran x c (h = c + b/2, l = c - b/2; o = c)."""
        o, h, l, cc = [], [], [], []
        for b in boylar_blok:
            for _ in range(5):
                o.append(c); h.append(c + b * c / 2); l.append(c - b * c / 2); cc.append(c)
        n = len(cc)
        okv = [True] * n if ok is None else ok
        return K6.pencere(o, h, l, cc, [1] * n, okv)
    # blok kurma ve elle B_O / B_H / B_L / B_C
    P = K6.pencere([1, 2, 3, 4, 5, 6, 7], [10, 11, 12, 13, 14, 15, 16], [0, 1, 2, 3, 4, 5, 6], [2, 3, 4, 5, 6, 7, 8], [1] * 7, [True] * 7)
    B = bloklar(P, 6)
    iddia("blok kurma: 7 bar -> 1 tam blok (bar 2..6), artık 2 bar atılır", len(B) == 1 and B[0]["ilk"] == 2 and B[0]["son"] == 6)
    iddia("blok değerleri elle: O=3 H=16 L=2 C=8", B[0]["o"] == 3 and B[0]["h"] == 16 and B[0]["l"] == 2 and B[0]["c"] == 8)
    # geçersiz bar atlama
    P2 = K6.pencere([1, 2, 3, 4, 5, 6, 7], [10, 11, 99, 13, 14, 15, 16], [0, 1, -9, 3, 4, 5, 6], [2, 3, 4, 5, 6, 7, 8], [1] * 7, [True, True, False, True, True, True, True])
    B2_ = bloklar(P2, 6)
    iddia("geçersiz bar atlanır: blok = son 5 geçerli bar 1,3,4,5,6", len(B2_) == 1 and B2_[0]["ilk"] == 1 and B2_[0]["h"] == 16 and B2_[0]["l"] == 1)
    # NA koşulu: 23 tam blok NA, 24 ölçülür
    iddia("23 tam blok -> NORMAL NA", haftalik(seri([0.02] * 23), 23 * 5 - 1)["NA"] is True)
    iddia("24 tam blok -> ölçülür", haftalik(seri([0.02] * 24), 24 * 5 - 1)["NA"] is False)
    # BÖLGE üç şartı elle: normal 0,04; son 4 blok 0,02 -> p = 0,5; kutu: bloklar aynı merkezde -> KUTU4 = 0,02/0,04 = 0,5
    eski = [0.04] * 26
    h = haftalik(seri(eski + [0.02] * 4), 30 * 5 - 1)
    iddia("BÖLGE EVET elle (K4_SAY 4, K4_MAX 0,5, KUTU4 0,5)", h["BOLGE"] and h["K4_SAY"] == 4 and abs(h["K4_MAX"] - 0.5) < 1e-9 and abs(h["KUTU4"] - 0.5) < 1e-9)
    h = haftalik(seri(eski + [0.04, 0.04, 0.02, 0.02]), 149)
    iddia("şart 1 bozuk: K4_SAY 2 -> HAYIR", h["BOLGE"] is False and h["K4_SAY"] == 2 and h["s2"] and h["s3"])
    h = haftalik(seri(eski + [0.07, 0.02, 0.02, 0.02]), 149)
    iddia("şart 2 bozuk: K4_MAX 1,75 -> HAYIR", h["BOLGE"] is False and h["s1"] and not h["s2"])
    # şart 3: dört blok küçük ama merkezleri kayıyor (kutu büyük)
    o, hh, ll, cc = [], [], [], []
    for b in eski:
        for _ in range(5):
            o.append(100.0); hh.append(102.0); ll.append(98.0); cc.append(100.0)
    for mrk in (100.0, 102.0, 104.0, 106.0):
        for _ in range(5):
            o.append(mrk); hh.append(mrk + 1.0); ll.append(mrk - 1.0); cc.append(mrk)
    P3 = K6.pencere(o, hh, ll, cc, [1] * len(cc), [True] * len(cc))
    h = haftalik(P3, len(cc) - 1)
    iddia("şart 3 bozuk: KUTU4 elle (107-99)/106/0,04 = 1,887 -> HAYIR", h["BOLGE"] is False and h["s1"] and h["s2"] and abs(h["KUTU4"] - 8 / 106 / 0.04) < 1e-9)
    # GÜNLÜK ORAN: önce 120 bar boy 0,04, son 20 bar 0,02 -> 0,5; 119 önceki -> NA değil (>= 100); 99 -> NA
    Pg = seri([0.04] * 24 + [0.02] * 4)
    iddia("GÜNLÜK ORAN elle 0,5", abs(gunluk_oran(Pg, 139) - 0.5) < 1e-9)
    Pg2 = seri([0.04] * 23 + [0.02] * 4)
    iddia("GÜNLÜK ORAN önceki 115 bar (>= 100) ölçülür", gunluk_oran(Pg2, 134) is not None)
    Pg3 = seri([0.04] * 19 + [0.02] * 4)
    iddia("GÜNLÜK ORAN önceki 95 bar -> NA", gunluk_oran(Pg3, 114) is None)
    # B1 / B2 / B4 elle: 15 bar, 3 blok; her blok o = 10, c = 11, h = 13, l = 9 -> alt 1, üst 2 -> B1 = 0,5; gövde 1/4
    o = [10, 10.5, 10.5, 10.5, 10.5] * 3; h = [13, 12, 12, 12, 12] * 3; l = [9, 10, 10, 10, 10] * 3; c = [10.5, 10.5, 10.5, 10.5, 11] * 3
    l[12] = 9.5   # ikinci yarı dibi (son 7 bar: 8..14) 9 -> min(9 (bar 10), 9.5) ; ilk yarı (0..6) 9
    Pb = K6.pencere(o, h, l, c, [1] * 15, [True] * 15)
    bo = b_olcu(Pb, np.arange(15))
    iddia("B1 elle 0,5 ve B2 elle 0,25", abs(bo["B1"] - 0.5) < 1e-9 and abs(bo["B2"] - 0.25) < 1e-9)
    iddia("B4 elle 9 / 9 = 1", abs(bo["B4"] - 1.0) < 1e-9)
    iddia("< 3 blok NA", b_olcu(Pb, np.arange(14))["B1"] is None)
    # eşlemeli AUC elle: ly a = 3 vs [1, 3] -> 0,75 ; b = 0 vs [1] -> 0 ; ortalama 0,375
    e = esli_auc({"a": 3.0, "b": 0.0}, {"a": [1.0, 3.0], "b": [1.0]})
    iddia("eşlemeli AUC elle 0,375; havuz ortanca 1", abs(e["auc_esli"] - 0.375) < 1e-12 and abs(e["bg_ortanca_havuz"] - 1.0) < 1e-12)
    # saf döngü = ana kod (yapay pencere)
    Ps = seri(eski + [0.02, 0.03, 0.02, 0.02])
    bars = pd.DataFrame({"win_id": "X", "bar": np.arange(Ps["n"]), "o": Ps["o"], "h": Ps["h"], "l": Ps["l"], "c": Ps["c"], "v": 1, "in_region": 0, "ok": 1})
    s = saf_bolge_ve_b2(bars, [("X", Ps["n"] - 20, Ps["n"] - 1)])
    hh_ = haftalik(Ps, Ps["n"] - 1)
    iddia("saf döngü BÖLGE = ana kod (yapay)", s["A1_evet"] == int(bool(hh_["BOLGE"])) and s["A1_na"] == 0)
    try:
        _kapi("/root/.kasa/ham/col_qwen/sinav_bars.pkl"); iddia("yol kapısı sınavı reddeder", False)
    except Q7Hata:
        iddia("yol kapısı sınavı reddeder", True)
    return S


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_q7(_once=_CK_ONCE_Q7, _dosya="col_qwen_kesif7.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_q7()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("test", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "test":
            S = test()
            print(json.dumps(S, ensure_ascii=False, indent=1))
            print(f"ÖZ SINAMA GEÇTİ ({sum(S.values())} / {len(S)} iddia)")
        else:
            kos()
        return 0
    except (Q7Hata, RuntimeError) as ex:
        q7log.error("%s", ex)
        return 1
    except Exception as ex:   # noqa: BLE001  (beklenmeyen hata: logla, sıfırdan farklı çık)
        q7log.exception("beklenmeyen hata: %s", ex)
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
