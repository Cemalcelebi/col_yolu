# -*- coding: utf-8 -*-
"""
kucuk_mum_bollinger.py - KÜÇÜLMÜŞ MUM + SIKIŞMIŞ BOLLINGER: EN BASİT YAZIM, TEK HİSSE (TEHOL) ÇALIŞMA ÖRNEĞİ - 7 Aralık 2026

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_2026-12-07.md (f547cc0)
Tanım (ders kitabı; haftalıkta ve günlükte AYNI; yalnız geçmiş):
  Bollinger(20, 2): orta = son 20 geçerli kapanış ortalaması; üst / alt = orta ± 2 std (ddof 0); BG = (üst - alt) / orta.
  SIKIŞIK: BG_t'nin t dahil son 250 geçerli mumun BG değerleri içindeki yüzdelik sırası (BG <= BG_t payı) <= 0,25 (en az 60 BG).
  KÜÇÜK : b_t = (H - L) / C <= t dahil son 250 geçerli mumun b ortancası (en az 60).
  BÖLGE : art arda SIKIŞIK mumlar (araya en çok 2 sıkışık olmayan mum; uçlar sıkışık); n >= 10; küçük payı >= 0,50; bütün çizilir.
Çalışma örneğidir, onay seti değildir: getiri / isabet / bölgeden sonraki hareket ölçülmez, yazılmaz.

Komutlar (KM_SCR=<scratchpad>/oneri_boll zorunlu; çıktılar KM_SCR/boll/; fiyat <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_bollinger.py test   yapay (i) beklentili, (ii) yalnız rapor; kesme + sızıntılı kopya (tutmazsa EXIT 1)
  python arastirma_cikti/oneri/kucuk_mum_bollinger.py kos    TEHOL haftalık + günlük; kesme denetimi (§4.3); csv + rapor (test geçmeden / kod değişmişse koşmaz)
  python arastirma_cikti/oneri/kucuk_mum_bollinger.py pdf    PDF (kapak -> yakın planlar -> bütün geçmiş; doğrusal eksen) + levhalar (4 sayfa / PNG)
  python arastirma_cikti/oneri/kucuk_mum_bollinger.py tara   EK 1 E5: düzeltilmemiş sermaye işlemi taraması (yalnız sayım) -> KM_SCR/boll/VERI_TARAMA.md
EK 1 (KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_EK_2026-12-07.md, 503f30a): BIST'te |ln(C_t / C_t-1)| > 0,25 günü düzeltilmemiş sermaye
işlemidir; t'den önceki O / H / L / C / Adj Close, f = Open_t / Close_t-1 ile çarpılır (bb_duzelt; fiyat_uzun.pkl DEĞİŞMEZ). Tanım (§3) aynı.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_BB = {k: id(v) for k, v in globals().items()}

try:
    _BB_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _BB_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_bollinger.py"))
BB_KLASOR = os.path.dirname(_BB_DOSYA)
BB_KOK = os.path.dirname(os.path.dirname(BB_KLASOR))
for _p in (BB_KOK, BB_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
BB_SCR = os.environ.get("KM_SCR", "").strip()
if not BB_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_boll)")
BB_SCR = os.path.abspath(BB_SCR)
if os.path.basename(os.path.normpath(BB_SCR)) != "oneri_boll":
    raise RuntimeError("KM_SCR oneri_boll olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = BB_SCR
_BB_UST = os.path.dirname(BB_SCR)

import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur; yr_gunluk, yr_haftalik)

BB_FIYAT = os.path.join(_BB_UST, "oneri", "yuruyen", "fiyat_uzun.pkl")    # yalnız okunur (anahtar.json AÇILMAZ)
BB_SURUM = "kucuk_mum_bollinger 1.1 (2026-12-07, EK 1)"
BB_ETIKET = "2026-12-07"
BB_SEMBOL = "TEHOL"
BB_DIR = os.path.join(BB_SCR, "boll")
os.makedirs(BB_DIR, exist_ok=True)
BB_RAPOR = os.path.join(BB_KLASOR, f"KUCUK_MUM_BOLLINGER_TEHOL_{BB_ETIKET}.md")
BB_CSV = os.path.join(BB_KLASOR, f"kucuk_mum_bollinger_tehol_{BB_ETIKET}.csv")
BB_PDF = os.path.join(BB_KLASOR, f"KUCUK_MUM_BOLLINGER_TEHOL_{BB_ETIKET}.pdf")
BB_TEST = os.path.join(BB_DIR, "boll_test.json")
BB_SONUC = os.path.join(BB_DIR, "boll_sonuc.json")
BB_PDF_META = os.path.join(BB_DIR, "boll_pdf_meta.json")
BB_GUNLUK = os.path.join(BB_DIR, "komut_gunlugu_boll.json")
BB_BITTI = os.path.join(BB_DIR, "BITTI_BOLL.md")
BB_BITTI2 = os.path.join(BB_DIR, "BITTI_BOLL2.md")
BB_YAHOO = os.path.join(BB_DIR, "yahoo_capraz.json")          # EK 1 E2 çapraz denetim: tek deneme sonucu (yalnız bilgi)
BB_TARAMA = os.path.join(BB_DIR, "VERI_TARAMA.md")            # EK 1 E5 (repoya konmaz; ad içerebilir)
BB_TARAMA_JSON = os.path.join(BB_DIR, "veri_tarama.json")
BB_ORNEK = os.path.join(BB_KLASOR, "kucuk_mum_ornekler.json")  # yalnız okunur (kör set 1 işaretleri)
BB_KOR1 = os.path.join(_BB_UST, "oneri_kor", "kor")            # kör set 1 (anahtarı Cemal'in işaretlerinden sonra açılmıştı)
BB_KOR_DOSYA = [("kör set 1", os.path.join(_BB_UST, "oneri_kor", "kor", "fiyat_kor.pkl")),
                ("kör set 2", os.path.join(_BB_UST, "oneri_kor2", "kor2", "fiyat_kor2.pkl")),
                ("kör set 3", os.path.join(_BB_UST, "oneri_kor3", "kor3", "fiyat_kor3.pkl"))]
# Gösterim notu (ana modelin mesajla verdiği; ön kayıtta yok; tanım / ölçüm değişmez): Cemal 6 Aralık'ta TEHOL'de kodun bu haftalarda
# gördüğü iki haftalık kutuya ✗ demişti.
BB_GOSTERIM_X = ["2019-07-12", "2022-01-14"]
BB_E: Dict[str, Any] = {"bb_n": 20, "bb_k": 2.0, "pencere": 250, "en_az": 60, "sikisik_q": 0.25, "ara_max": 2, "bolge_n": 10,
                        "kucuk_pay": 0.50, "sent_tohum": 7, "kesme_tohum": 20261207, "kesme_sent_n": 25, "kesme_tehol_n": 50,
                        "sizinti_ek": 20, "h_sayfa": 180, "g_sayfa": 260, "g_bas": "2024-01-01", "levha_n": 4, "levha_dpi": 80,
                        "duz_esik": 0.25, "abd_esik": 0.69, "yakin_h": 60, "yakin_g": 90, "y_pay": 0.05, "kor_goster": 104, "kor_once": 104}
# Cemal'in tarihli TEHOL kutuları (ön kayıt §2; kucuk_mum_ornekler.json yalnız okunur, burada sabit)
BB_CEMAL: List[Dict[str, str]] = [{"kod": "TEHOL_B02", "ilk": "2024-10-07", "son": "2024-12-13"},
                                  {"kod": "TEHOL_CEMAL_2026", "ilk": "2026-01-30", "son": "2026-04-03"}]
BB_YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", ".claude",
            "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json",
            "arastirma_cikti/oneri/kucuk_mum_yuruyen.py", "arastirma_cikti/oneri/kucuk_mum_yatay.py",
            "arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_2026-12-07.md"]
BB_HATA: List[str] = [
    "(veri; bulan: alt ajan, PDF levhasına bakarken) TEHOL fiyat dosyasında 2025-10-13'te DÜZELTİLMEMİŞ bölünme var: Adj Close 50,95 -> "
    "26,31 (ln -0,66; yüzde 10 taban sınırlı pazarda tek günde yaklaşık -%48; açılış 25,75238 gibi kesirli fiyatlar). Grafikte sahte düşüş "
    "olarak görünür; Bollinger(20) bandı sonraki 20 mum (günlükte yaklaşık 1 ay, haftalıkta yaklaşık 20 hafta, 2026 Şubat sonuna kadar) "
    "bu sıçramayla şişer. ETKİ: Cemal'in TEHOL_CEMAL_2026 kutusunun (2026-01-30 .. 04-03) HAFTALIK sonucu (kutuda sıkışık 0 / 10) bu "
    "hatayla bozuk; günlük sonucu (2026 Şubat ortasından sonrası) ve TEHOL_B02 (2024) etkilenmez. İlk koşuda (1.0) veri sabitti; DÜZELTİLDİ: EK 1 (503f30a) "
    "E2 kuralıyla (bb_duzelt; f = Open_t / Close_t-1); fiyat_uzun.pkl değişmedi. 2026-09 sonrasındaki taban serisi gerçektir "
    "(fon krizi; ardışık taban kilitli mumlar H = L olduğu için geçerli mum sayılmadı).",
    "(yanlış yorum; alt ajan; bulan: EK 1 E3 öncesi / sonrası tablosu) 1.0 raporundaki 'TEHOL_CEMAL_2026 haftalık sonucu bu hatayla bozuk' "
    "etki tahmini YANLIŞTI: düzeltmeden sonra da kutuda sıkışık 0 / 10 (önce 0 / 10); haftalık BG kutu boyunca 1,12 - 1,51 (bant fiyatın "
    "%112 - %151'i; 2025 Eylül - Kasım gerçek yükseliş ve Aralık - Ocak düşüşü 20 haftalık bandın içinde). Bölünme bandı yalnız biraz "
    "değiştirdi (yüzdelik 0,72 - 0,86 -> 0,71 - 0,84). DERS: etki, ölçülmeden 'bozuk' diye yazılmaz.",
    "(kural sınırı; bulan: alt ajan, E5 taraması) E2 kuralı (ardışık satırlarda |ln| > 0,25) sermaye işlemi dışındaki veri boşluklarını da "
    "yakalar: tarama dosyalarındaki 75 BIST gününün 32'si 2020-03-12; o gün önceki satır (2020-03-11) hacmi 0 ve kapanışı bir önceki günün "
    "aynısı (eksik işlem günü), sıçrama iki günlük gerçek düşüştür (Mart 2020). Bu günlere E2 düzeltmesi uygulanırsa yanlış ölçekleme olur. "
    "TEHOL'de yalnız 2025-10-13 bulundu (gerçek sermaye işlemi); bu koşuyu etkilemez. Kural DEĞİŞTİRİLMEDİ (ön kayıt); başka hisseye "
    "uygulanmadan önce 'önceki satır hacmi 0 / kapanış değişmemiş' ayrımı ana modelin kararı.",
    "(sayısal; bulan: alt ajan, öncesi / sonrası karşılaştırması) Sabit f çarpımı oranları değiştirmemeli, ama kayan nokta yuvarlaması "
    "eşit sayılan iki BG değerini ayırdı: günlükte 2014-05-30'da yüzdelik 0,252 -> 0,248, SIKIŞIK bayrağı döndü ve G2 2014-05-09 .. 05-27 "
    "(n 12) yerine 2014-05-09 .. 06-05 (n 19) oldu. Bütün seride değişen tek bayrak bu (haftalıkta 0). Eşitlik (<=) karşılaştırmaları "
    "kayan nokta yuvarlamasına duyarlıdır (ÖNERİ).",
]
BB_ONERI: List[str] = [
    "Yüzdelik sıra hissenin KENDİ son 250 mumuna göredir: sabit oynaklıkta da mumların yaklaşık dörtte biri SIKIŞIK çıkar (yapay (ii)); "
    "'sıkışık' mutlak değil görelidir. Uzun sakin dönemde (bütün pencere dar) sıra yeniden yayılır ve bölge kendiliğinden biter; "
    "uzun bir yatay bant tek bölge olarak çizilmeyebilir.",
    "Bollinger(20) 20 mumluk geçmiş kapanış taşır: bölge sakinliğin başlamasından birkaç mum SONRA başlar ve sakinlik bitince birkaç mum "
    "daha sürer (yapay (i)'de başlangıç ve bitiş gecikmesi). Bant düşüşün dibinde açılır kalırsa (büyük düşüş 20 mumun içindeyse) dipteki "
    "küçük mumlar sıkışık sayılmaz.",
    "KÜÇÜK ölçüsü (ortanca) b = (H - L) / C ile yüzdeliktir; Cemal'in gözü doğrusal grafikte komşu mumlara göre görüyor (6 Aralık): "
    "bu yazım komşu kıyası yapmaz. Bölgenin 'kenarından bariz ayrılması' (6 Aralık gece sözü) tanımda yok.",
    "Yüzdelik / ortanca karşılaştırmaları (<=) kayan nokta eşitliğine duyarlı: oranlar karşılaştırmadan önce sabit hassasiyete yuvarlanabilir "
    "(ör. 12 anlamlı basamak); ayrı ön kayıt ister.",
    "Günlük grafikte taban / tavan kilitli günler (H = L) geçerli mum sayılmadığı için çizilmez; x ekseni mum sırası olduğundan bu günler "
    "fiyat boşluğu gibi görünür (2025 Nisan, Aralık 2025 - Ocak 2026).",
    "Haftalık ve günlük ayrı ayrı bölge verir; 'haftalıkta desteklensin' (6 Aralık) ikisinin kesişimi olarak ayrı ön kayıtla sınanabilir.",
]

log_bb = logging.getLogger("kucuk_mum_bollinger")
if not log_bb.handlers:
    log_bb.setLevel(logging.INFO)
    log_bb.propagate = False
    _fmt_bb = logging.Formatter("%(asctime)s %(levelname)s boll: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(BB_DIR, "boll.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_bb)
        log_bb.addHandler(_h)


class BBHata(RuntimeError):
    pass


def _bb_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _bb_ser(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _bb_ser(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_bb_ser(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    return x


def _bb_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(_bb_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _bb_yaz(yol: str, metin: str) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _bb_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(BB_GUNLUK, encoding="utf-8")) if os.path.exists(BB_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    _bb_json(BB_GUNLUK, G)


def _bb_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + BB_YASAK, cwd=BB_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=BB_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return deg


def _f(v: Any, k: int = 2) -> str:
    try:
        if v is None or not np.isfinite(float(v)):
            return "-"
    except (TypeError, ValueError):
        return str(v)
    return f"{float(v):.{k}f}".replace(".", ",")


# ============================================================ 1) TANIM (ön kayıt §3; yalnız geçmiş)
def bb_bayrak(x: pd.DataFrame, _sizinti_ek: int = 0) -> pd.DataFrame:
    """Geçerli mum serisi (Open, High, Low, Close) -> orta, üst, alt, BG, BG yüzdelik sırası, b, b ortancası, SIKIŞIK, KÜÇÜK.
    Yüzdelik sıra = t dahil son 250 mumun (tanımlı) BG değerlerinden BG_t'ye eşit ya da küçük olanların payı (en az 60 BG).
    _sizinti_ek > 0 yalnız kesme denetiminin bilerek sızıntılı kopyası içindir (pencere t + ek'e kadar)."""
    E = BB_E
    C = x["Close"].to_numpy(float)
    H = x["High"].to_numpy(float)
    L = x["Low"].to_numpy(float)
    n = len(C)
    cs = pd.Series(C)
    orta = cs.rolling(E["bb_n"], min_periods=E["bb_n"]).mean().to_numpy()
    sd = cs.rolling(E["bb_n"], min_periods=E["bb_n"]).std(ddof=0).to_numpy()
    ust, alt = orta + E["bb_k"] * sd, orta - E["bb_k"] * sd
    bg = (ust - alt) / orta
    b = (H - L) / C
    yz = np.full(n, np.nan)
    bmed = np.full(n, np.nan)
    W = E["pencere"]
    for t in range(n):
        s, e = max(0, t - W + 1), min(n, t + 1 + _sizinti_ek)
        v = bg[s:e]
        v = v[np.isfinite(v)]
        if np.isfinite(bg[t]) and len(v) >= E["en_az"]:
            yz[t] = float(np.mean(v <= bg[t]))
        w = b[s:e]
        w = w[np.isfinite(w)]
        if len(w) >= E["en_az"]:
            bmed[t] = float(np.median(w))
    sik = np.where(np.isfinite(yz), yz <= E["sikisik_q"], False)
    kuc = np.where(np.isfinite(bmed), b <= bmed, False)
    return pd.DataFrame({"Open": x["Open"].to_numpy(float), "High": H, "Low": L, "Close": C, "orta": orta, "ust": ust, "alt": alt,
                         "BG": bg, "BG_yz": yz, "b": b, "b_med": bmed, "SIKISIK": sik.astype(bool), "KUCUK": kuc.astype(bool)},
                        index=x.index)


def bb_bolge(B: pd.DataFrame) -> List[Dict[str, Any]]:
    """Ön kayıt §3 BÖLGE: sıkışık mumları en çok 2 sıkışık olmayan boşlukla birleştir; uçlar sıkışık; n >= 10; küçük payı >= 0,50."""
    E = BB_E
    idx = np.flatnonzero(B["SIKISIK"].to_numpy(bool))
    out: List[Dict[str, Any]] = []
    if len(idx) == 0:
        return out
    gruplar: List[Tuple[int, int]] = []
    bas = son = int(idx[0])
    for i in idx[1:]:
        i = int(i)
        if i - son - 1 <= E["ara_max"]:
            son = i
        else:
            gruplar.append((bas, son))
            bas = son = i
    gruplar.append((bas, son))
    K = B["KUCUK"].to_numpy(bool)
    yz = B["BG_yz"].to_numpy(float)
    for s, e in gruplar:
        n = e - s + 1
        pay = float(K[s:e + 1].mean())
        if n >= E["bolge_n"] and pay >= E["kucuk_pay"]:
            out.append({"s": s, "e": e, "ilk": B.index[s], "son": B.index[e], "n": n, "kucuk_pay": pay,
                        "kucuk_n": int(K[s:e + 1].sum()), "sikisik_n": int(B["SIKISIK"].iloc[s:e + 1].sum()),
                        "min_yz": float(np.nanmin(yz[s:e + 1])),
                        "L_min": float(B["Low"].iloc[s:e + 1].min()), "H_max": float(B["High"].iloc[s:e + 1].max())})
    return out


def bb_kesme(x: pd.DataFrame, tler: List[int], _sizinti_ek: int = 0) -> Dict[str, Any]:
    """Seri t'de FİZİKSEL kesilir (x.iloc[:t + 1]); kesik serinin bütün bayrakları tam serininkiyle ([0 .. t]) aynı mı."""
    tam = bb_bayrak(x, _sizinti_ek=0)
    fark_t = 0
    fark_bayrak = 0
    for t in tler:
        k = bb_bayrak(x.iloc[:t + 1], _sizinti_ek=_sizinti_ek)
        a = tam.iloc[:t + 1]
        d = int((k["SIKISIK"].to_numpy() != a["SIKISIK"].to_numpy()).sum() + (k["KUCUK"].to_numpy() != a["KUCUK"].to_numpy()).sum())
        fark_bayrak += d
        fark_t += int(d > 0)
    return {"t_sayisi": len(tler), "fark_t": fark_t, "fark_bayrak": fark_bayrak}


def _bb_kesme_sizinti(x: pd.DataFrame, tler: List[int]) -> Dict[str, Any]:
    """Bilerek sızıntılı kopya: tam seride yüzdelik / ortanca penceresi t + 20'ye kadar; kesik (dürüst) seriyle karşılaştırılır."""
    siz = bb_bayrak(x, _sizinti_ek=BB_E["sizinti_ek"])
    fark_t = fark_bayrak = 0
    for t in tler:
        k = bb_bayrak(x.iloc[:t + 1], _sizinti_ek=0)
        a = siz.iloc[:t + 1]
        d = int((k["SIKISIK"].to_numpy() != a["SIKISIK"].to_numpy()).sum() + (k["KUCUK"].to_numpy() != a["KUCUK"].to_numpy()).sum())
        fark_bayrak += d
        fark_t += int(d > 0)
    return {"t_sayisi": len(tler), "fark_t": fark_t, "fark_bayrak": fark_bayrak}


# ============================================================ 1b) EK 1 E2: DÜZELTİLMEMİŞ SERMAYE İŞLEMİ
def bb_sicrama(d: pd.DataFrame, esik: float) -> List[Dict[str, Any]]:
    """Kapanıştan kapanışa |ln(C_t / C_t-1)| > esik olan günler (ardışık satırlar; Close sonlu ve > 0). Yalnız tespit."""
    c = d["Close"].astype(float)
    c = c[np.isfinite(c) & (c > 0)]
    r = np.log(c / c.shift(1))
    out = []
    for t, v in r[r.abs() > esik].items():
        i = int(c.index.get_loc(t))
        out.append({"tarih": t, "ln": float(v), "onceki_tarih": c.index[i - 1], "C_onceki": float(c.iloc[i - 1]), "C": float(c.iloc[i])})
    return out


def bb_duzelt(d: pd.DataFrame, esik: Optional[float] = None) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """EK 1 E2 (sabit): her |ln| > 0,25 gününden ÖNCEKİ bütün satırların Open / High / Low / Close / Adj Close'u f = Open_t / Close_t-1 ile
    çarpılır; birden çok gün sondan başa zincirlenir (önceki satırlar her f ile çarpılır). Hacim değişmez. Girdi kopyalanır (pkl değişmez)."""
    esik = BB_E["duz_esik"] if esik is None else esik
    x = d.sort_index().copy()
    gun = bb_sicrama(x, esik)
    kol = [k for k in ("Open", "High", "Low", "Close", "Adj Close") if k in x.columns]
    kayit = []
    for g in sorted(gun, key=lambda z: z["tarih"], reverse=True):
        t = g["tarih"]
        o_t = float(x.at[t, "Open"])
        c_o = float(x.at[g["onceki_tarih"], "Close"])          # zincir: sonraki düzeltmelerle ölçeklenmiş önceki kapanış
        if not (np.isfinite(o_t) and o_t > 0 and np.isfinite(c_o) and c_o > 0):
            raise BBHata(f"düzeltme: {t.date()} açılış / önceki kapanış geçersiz")
        f = o_t / c_o
        m = x.index < t
        x.loc[m, kol] = x.loc[m, kol] * f
        kayit.append({"tarih": t, "ln": g["ln"], "f": f, "onceki_kapanis": c_o, "acilis": o_t, "satir": int(m.sum())})
        log_bb.info("düzeltme: %s ln %.4f f = %.6f (%d önceki satır)", t.date(), g["ln"], f, int(m.sum()))
    return x, sorted(kayit, key=lambda z: z["tarih"])


# ============================================================ 2) YAPAY TEST (§4.1)
def _bb_sent(oyn: List[Tuple[int, float]], tohum: int) -> pd.DataFrame:
    """Geometrik rastgele yürüyüş (default_rng(tohum)); b_t = o mumun oynaklığı; H = C(1 + b/2), L = C(1 - b/2), O = önceki C."""
    rng = np.random.default_rng(tohum)
    s = np.concatenate([np.full(n, v) for n, v in oyn])
    r = rng.normal(0.0, s)
    C = 100.0 * np.exp(np.cumsum(r))
    O = np.concatenate([[C[0]], C[:-1]])
    idx = pd.bdate_range("2000-01-03", periods=len(C))
    return pd.DataFrame({"Open": O, "High": C * (1 + s / 2), "Low": C * (1 - s / 2), "Close": C, "Volume": 1.0}, index=idx)


def bb_test() -> Dict[str, Any]:
    E = BB_E
    # (i) 300 x %3, 40 x %0,5, 60 x %3 ; sakin blok indeks 300 .. 339
    x1 = _bb_sent([(300, 0.03), (40, 0.005), (60, 0.03)], E["sent_tohum"])
    B1 = bb_bayrak(x1)
    R1 = bb_bolge(B1)
    s0 = 300
    uygun = [r for r in R1 if s0 <= r["s"] <= s0 + 19 and s0 + 29 <= r["e"] <= s0 + 40 + 11 and r["n"] >= 10 and r["kucuk_pay"] >= 0.50]
    yakin = [r for r in R1 if r["e"] >= s0 - 30 and r["s"] <= s0 + 60]
    bek = [{"ad": "(i) sakin blokta tam BÖLGE: baş sakin 1.-20. mum, son sakin 30. mum .. bloktan sonraki 12. mum, n >= 10, küçük payı >= 0,50",
            "gecti": bool(uygun),
            "bolgeler": [{"bas_sakin_mum": r["s"] - s0 + 1, "son_sakin_mum": r["e"] - s0 + 1, "n": r["n"], "kucuk_pay": r["kucuk_pay"],
                          "min_yz": r["min_yz"]} for r in yakin]}]
    # (ii) 400 x %3: beklenti yok, yalnız rapor
    x2 = _bb_sent([(400, 0.03)], E["sent_tohum"])
    B2 = bb_bayrak(x2)
    R2 = bb_bolge(B2)
    tanimli = np.isfinite(B2["BG_yz"].to_numpy())
    ii = {"sikisik_pay_tanimli": float(B2["SIKISIK"].to_numpy()[tanimli].mean()), "tanimli_mum": int(tanimli.sum()),
          "bolge_sayisi": len(R2), "bolge": [{"s": r["s"], "e": r["e"], "n": r["n"], "kucuk_pay": r["kucuk_pay"]} for r in R2],
          "not": "beklenti YOK; tanım kendi geçmişine göre olduğu için sabit oynaklıkta da mumların yaklaşık dörtte biri sıkışık çıkar "
                 "(dedektörün bilinen sınırı)"}
    # kesme: (i) serisinde 25 rastgele t
    rng = np.random.default_rng(E["kesme_tohum"])
    tler = sorted(int(t) for t in rng.choice(np.arange(E["en_az"] + E["bb_n"], len(x1)), size=E["kesme_sent_n"], replace=False))
    K = bb_kesme(x1, tler)
    S = _bb_kesme_sizinti(x1, tler)
    bek.append({"ad": "kesme: 25 t'de kesik seri bayrakları = tam seri", "gecti": K["fark_bayrak"] == 0, **K})
    bek.append({"ad": "sızıntılı kopya (pencere t + 20) fark verir", "gecti": S["fark_bayrak"] > 0, **S})
    # (iii) EK 1 E2: (i) serisinde 200. mumdan önceki O / H / L / C x 2
    x3 = x1.copy()
    x3.iloc[:200, [x3.columns.get_loc(k) for k in ("Open", "High", "Low", "Close")]] *= 2.0
    d3, k3 = bb_duzelt(x3)
    d1, k1 = bb_duzelt(x1)
    gor = float(np.nanmax(np.abs(d3[["Open", "High", "Low", "Close"]].to_numpy() / x1[["Open", "High", "Low", "Close"]].to_numpy() - 1)))
    R3 = bb_bolge(bb_bayrak(d3))
    ayni = [(r["s"], r["e"], r["n"], r["kucuk_n"]) for r in R3] == [(r["s"], r["e"], r["n"], r["kucuk_n"]) for r in R1]
    iii = {"gun": [str(k["tarih"].date()) for k in k3], "gun_indeks": [int(x3.index.get_loc(k["tarih"])) for k in k3],
           "f": [k["f"] for k in k3], "goreli_fark": gor, "bolge_ayni": ayni, "i_serisinde_gun": len(k1)}
    bek.append({"ad": "(iii) x2 serisinde tek gün (200. mum), f = 0,5 (± 1e-9), düzeltilmiş seri = (i) (göreli < 1e-9), bölge (i) ile aynı",
                "gecti": bool(len(k3) == 1 and iii["gun_indeks"] == [200] and abs(k3[0]["f"] - 0.5) <= 1e-9 and gor < 1e-9 and ayni), **iii})
    bek.append({"ad": "(iii) işlev (i) serisinin kendisinde gün bulmaz", "gecti": len(k1) == 0, "gun": len(k1)})
    T = {"surum": BB_SURUM, "kod_sha": _bb_sha(_BB_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(b["gecti"] for b in bek), "beklenti": bek, "ii": ii, "kesme_t": tler}
    _bb_json(BB_TEST, T)
    for b in bek:
        log_bb.info("test %s: %s", "GEÇTİ" if b["gecti"] else "KALDI", b["ad"])
    log_bb.info("test (ii): sıkışık payı %.3f, bölge %d", ii["sikisik_pay_tanimli"], ii["bolge_sayisi"])
    if not T["gecti"]:
        raise BBHata("yapay test tutmadı: koşu yok, beklenti DEĞİŞTİRİLMEZ (bkz. boll_test.json)")
    return T


# ============================================================ 3) KOŞU (§4.2, §4.3)
def bb_veri(duzelt: bool = True) -> Dict[str, Any]:
    if not os.path.exists(BB_FIYAT):
        raise BBHata(f"fiyat dosyası yok: {BB_FIYAT}")
    F = pd.read_pickle(BB_FIYAT)
    if BB_SEMBOL not in F.get("veri", {}):
        raise BBHata(f"{BB_SEMBOL} fiyat dosyasında yok")
    d = F["veri"][BB_SEMBOL]
    duz: List[Dict[str, Any]] = []
    if duzelt:
        if F.get("pazar", {}).get(BB_SEMBOL) != "BIST":
            raise BBHata(f"{BB_SEMBOL} BIST değil: EK 1 kuralı yalnız BIST")
        d, duz = bb_duzelt(d)
    g = YR.yr_gunluk(d)                              # geçerli mum: hacim > 0 ve H > L (düzeltilmiş O/H/L, C = Adj Close)
    w = YR.yr_haftalik(d)
    w = w[(w["Volume"] > 0) & (w["High"] > w["Low"])].copy()
    g = g[(g["Volume"] > 0) & (g["High"] > g["Low"])].copy()
    return {"haftalik": w[["Open", "High", "Low", "Close", "Volume"]], "gunluk": g[["Open", "High", "Low", "Close", "Volume"]], "duzeltme": duz}


def _bb_kutu_maske(idx: pd.DatetimeIndex, per: str, ilk: str, son: str) -> np.ndarray:
    """Kutunun mumları: günlükte tarih [ilk, son]; haftalıkta haftası (Cuma - 6 gün .. Cuma) [ilk, son] ile kesişen hafta."""
    a, z = pd.Timestamp(ilk), pd.Timestamp(son)
    if per == "gunluk":
        return np.asarray((idx >= a) & (idx <= z))
    return np.asarray((idx >= a) & ((idx - pd.Timedelta(days=6)) <= z))


def _bb_ozet(V: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Periyot başına bayrak + bölge + özet + Cemal'in iki kutusuyla kesişim (tanım §3 aynen)."""
    per_o: Dict[str, Any] = {}
    cem: List[Dict[str, Any]] = []
    satir: List[Dict[str, Any]] = []
    for per, on in (("haftalik", "H"), ("gunluk", "G")):
        B = bb_bayrak(V[per])
        R = bb_bolge(B)
        tanimli = np.isfinite(B["BG_yz"].to_numpy())
        kap = np.zeros(len(B), bool)
        for i, r in enumerate(R, 1):
            r["no"] = f"{on}{i}"
            kap[r["s"]:r["e"] + 1] = True
            satir.append({"periyot": per, "no": r["no"], "ilk_mum": str(r["ilk"].date()), "son_mum": str(r["son"].date()), "n": r["n"],
                          "kucuk_n": r["kucuk_n"], "kucuk_pay": round(r["kucuk_pay"], 4), "sikisik_n": r["sikisik_n"],
                          "en_dusuk_BG_yuzdelik": round(r["min_yz"], 4), "L_min": r["L_min"], "H_max": r["H_max"]})
        per_o[per] = {"mum": len(B), "ilk": str(B.index[0].date()), "son": str(B.index[-1].date()), "tanimli": int(tanimli.sum()),
                      "sikisik_pay": float(B["SIKISIK"].to_numpy()[tanimli].mean()),
                      "kucuk_pay": float(B["KUCUK"].to_numpy()[np.isfinite(B["b_med"].to_numpy())].mean()),
                      "bolge_sayisi": len(R), "bolge_kapsama": float(kap[tanimli].mean()),
                      "bolge": [{k: v for k, v in r.items() if k not in ("s", "e")} | {"s": r["s"], "e": r["e"]} for r in R]}
        for c in BB_CEMAL:
            m = _bb_kutu_maske(B.index, per, c["ilk"], c["son"])
            ilgili = sorted({r["no"] for r in R if m[r["s"]:r["e"] + 1].any()}, key=lambda z: int(z[1:]))
            cem.append({"kod": c["kod"], "periyot": per, "kutu_mum": int(m.sum()), "kesisen_mum": int((m & kap).sum()), "bolgeler": ilgili,
                        "kutu_sikisik": int(B["SIKISIK"].to_numpy()[m].sum()), "kutu_kucuk": int(B["KUCUK"].to_numpy()[m].sum())})
    return per_o, cem, satir


def bb_kos() -> Dict[str, Any]:
    E = BB_E
    if not os.path.exists(BB_TEST):
        raise BBHata("önce `test`")
    T = json.load(open(BB_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != _bb_sha(_BB_DOSYA):
        raise BBHata("yapay test geçmedi ya da kod testten sonra değişti: önce `test`")
    V0 = bb_veri(duzelt=False)                      # DÜZELTME ÖNCESİ (yalnız karşılaştırma tablosu)
    p0, c0, _ = _bb_ozet(V0)
    V = bb_veri(duzelt=True)                        # çıktılar düzeltilmiş veriden (EK 1 E3)
    per_o, cem, satir = _bb_ozet(V)
    S: Dict[str, Any] = {"surum": BB_SURUM, "kod_sha": T["kod_sha"], "fiyat_sha": _bb_sha(BB_FIYAT), "periyot": per_o, "kesme": {},
                         "cemal": cem, "duzeltme": V["duzeltme"], "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
                         "once": {"periyot": {k: {kk: v[kk] for kk in ("sikisik_pay", "bolge_sayisi", "bolge_kapsama")} for k, v in p0.items()},
                                  "cemal": c0, "bolge": {k: [(b["no"], b["ilk"], b["son"], b["n"]) for b in v["bolge"]] for k, v in p0.items()}}}
    try:
        S["yahoo"] = json.load(open(BB_YAHOO, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        S["yahoo"] = {"alindi": False, "not": f"alınamadı ({e})"}
    for per in ("haftalik", "gunluk"):
        x = V[per]
        # §4.3 kesme denetimi: 50 rastgele t (düzeltilmiş seri)
        rng = np.random.default_rng(E["kesme_tohum"] + (1 if per == "gunluk" else 0))
        tler = sorted(int(t) for t in rng.choice(np.arange(E["bb_n"], len(x)), size=E["kesme_tehol_n"], replace=False))
        S["kesme"][per] = bb_kesme(x, tler) | {"tler": tler}
        log_bb.info("kos %s: %d mum, sıkışık %.3f (önce %.3f), bölge %d (önce %d), kapsama %.3f, kesme fark %d", per, per_o[per]["mum"],
                    per_o[per]["sikisik_pay"], p0[per]["sikisik_pay"], per_o[per]["bolge_sayisi"], p0[per]["bolge_sayisi"],
                    per_o[per]["bolge_kapsama"], S["kesme"][per]["fark_bayrak"])
    S["yasak_degisen"] = _bb_git_yasak()
    pd.DataFrame(satir).to_csv(BB_CSV, index=False)
    S["csv_sha"] = _bb_sha(BB_CSV)
    _bb_json(BB_SONUC, S)
    _bb_yaz(BB_RAPOR, bb_rapor(S, T))
    if any(S["kesme"][p]["fark_bayrak"] for p in S["kesme"]):
        raise BBHata("kesme denetimi fark verdi")
    return S


# ============================================================ 4) PDF (§4.4 + EK 1 E4)
def _bb_sayfa(plt: Any, B: pd.DataFrame, R: List[Dict[str, Any]], per: str, a: int, z: int, baslik: str,
              alt_baslik: str = "", kirmizi: str = "", yakin: bool = False) -> Any:
    """Tek panel, yatay sayfa, doğrusal eksen; y sınırı sayfadaki MUMLARIN en düşük L / en yüksek H'sinden ± %5 (Bollinger kırpılır).
    Turuncu: sayfaya giren bölgeler (bütün mumları); mavi kesik: Cemal'in iki tarihli kutusu. [a, z) dışındaki mum çizilmez."""
    from matplotlib.patches import Rectangle
    E = BB_E
    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    fig.subplots_adjust(left=0.07, right=0.985, top=0.86 if (alt_baslik or kirmizi) else 0.90, bottom=0.09)
    P = B.iloc[a:z]
    xs = np.arange(a, z)
    ax.fill_between(xs, P["alt"].to_numpy(), P["ust"].to_numpy(), color="0.85", zorder=1, linewidth=0)
    for col in ("ust", "orta", "alt"):
        ax.plot(xs, P[col].to_numpy(), color="black", linewidth=0.7, zorder=2)
    O, H, L, C = (P[c].to_numpy() for c in ("Open", "High", "Low", "Close"))
    renk = np.where(C >= O, "#1a9850", "#d73027")
    n = z - a
    fitil = 2.0 if n <= 110 else (1.3 if n <= 200 else 1.0)
    gen = 0.72
    ax.vlines(xs, L, H, colors=renk, linewidth=fitil, zorder=3)
    for xi, o, c, rk in zip(xs, O, C, renk):
        lo, hi = min(o, c), max(o, c)
        ax.add_patch(Rectangle((xi - gen / 2, lo), gen, max(hi - lo, 0.0), facecolor=rk, edgecolor=rk, linewidth=1.0, zorder=4))
    ylo, yhi = float(np.nanmin(L)), float(np.nanmax(H))
    pay = (yhi - ylo) * E["y_pay"]
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(a - 1, z)
    for r in R:
        s_, e_ = max(r["s"], a), min(r["e"], z - 1)
        if s_ > e_:
            continue
        lo = float(B["Low"].iloc[s_:e_ + 1].min())
        hi = float(B["High"].iloc[s_:e_ + 1].max())
        ax.add_patch(Rectangle((s_ - 0.5, lo), e_ - s_ + 1, hi - lo, facecolor="orange", alpha=0.35, edgecolor="darkorange", linewidth=1.4, zorder=5))
        ax.text((s_ + e_) / 2, min(hi, yhi + pay) , r["no"], ha="center", va="bottom", fontsize=26 if yakin else 22, fontweight="bold",
                color="#b35806", zorder=7, clip_on=False, bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=1))
    for c in BB_CEMAL:
        ii = np.flatnonzero(_bb_kutu_maske(B.index, per, c["ilk"], c["son"]))
        if len(ii) == 0:
            continue
        s_, e_ = max(int(ii[0]), a), min(int(ii[-1]), z - 1)
        if s_ > e_:
            continue
        lo = float(B["Low"].iloc[s_:e_ + 1].min())
        hi = float(B["High"].iloc[s_:e_ + 1].max())
        ax.add_patch(Rectangle((s_ - 0.5, lo), e_ - s_ + 1, hi - lo, fill=False, edgecolor="blue", linestyle="--", linewidth=1.8, zorder=6))
    adim = max(1, n // 8)
    tk = list(range(a, z, adim))
    ax.set_xticks(tk)
    fmt = "%Y-%m" if (per == "haftalik" and not yakin) else "%Y-%m-%d"
    ax.set_xticklabels([B.index[i].strftime(fmt) for i in tk], fontsize=12)
    ax.tick_params(axis="y", labelsize=13)
    ax.grid(axis="y", color="0.9", linewidth=0.5)
    fig.text(0.07, 0.965, baslik, fontsize=22 if yakin else 17, fontweight="bold" if yakin else "normal", va="top")
    y = 0.915
    if alt_baslik:
        fig.text(0.07, y, alt_baslik, fontsize=13, va="top", color="0.25")
        y -= 0.03
    if kirmizi:
        fig.text(0.07, y, kirmizi, fontsize=13, va="top", color="red")
    return fig


def _bb_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=(11.69, 8.27))
    sat = [("Turuncu bölgelerden hangileri senin aradığın", 26, "bold"),
           ("'küçülmüş mum + sıkışmış Bollinger' bölgesi?", 26, "bold"),
           ("Doğru olanların numarasını yaz (H1, H2 ... haftalık; G1, G2 ... günlük).", 18, "normal"),
           ("", 10, "normal"),
           ("Tanım (en basit, ders kitabı; haftalıkta ve günlükte aynı):", 17, "bold"),
           ("1) Bollinger(20, 2) bant genişliği, hissenin son 250 mumunun en dar dörtte birinde (sıkışık mum).", 15, "normal"),
           ("2) Mum boyu (en yüksek - en düşük), son 250 mumun ortancasından küçük ya da eşit (küçük mum).", 15, "normal"),
           ("3) Art arda en az 10 sıkışık mum (araya en çok 2 başka mum), mumların en az yarısı küçük: bölge bütün çizilir.", 15, "normal"),
           ("", 10, "normal"),
           ("Önce her bölgenin yakın planı (bölgenin bittiği güne kadar), sonra bütün geçmiş", 15, "bold"),
           ("(kodun işaretlemediği yerleri görmen için).", 15, "bold"),
           ("", 10, "normal"),
           ("Grafik: fiyat ekseni doğrusal; gri dolgu = Bollinger bandı; turuncu = kodun bölgesi;", 15, "normal"),
           ("mavi kesik çerçeve = senin daha önce çizdiğin iki kutu (karşılaştırma için).", 15, "normal"),
           ("", 10, "normal"),
           ("Çalışma örneğidir, onay seti değildir; sonrası görünür.", 17, "bold")]
    y = 0.92
    for t, fs, fw in sat:
        fig.text(0.06, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.058 if t else 0.025
    return fig


def _bb_metin_tara(pdf: str) -> Dict[str, Any]:
    r = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True, timeout=120)
    m = r.stdout
    return {"eposta": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", m)), "kullanici": bool(re.search(r"cemal|/home/|/tmp/|claude", m, re.I)),
            "getiri": bool(re.search(r"getiri|isabet|kazan", m, re.I))}


def bb_levha(pdf: str) -> List[str]:
    from PIL import Image
    E = BB_E
    kl = os.path.join(BB_DIR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(BB_DIR):
        if f.startswith("levha_BOLL_") and f.endswith(".png"):
            os.remove(os.path.join(BB_DIR, f))
    r = subprocess.run(["pdftoppm", "-r", str(E["levha_dpi"]), "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise BBHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    Ss = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    out = []
    for i in range(0, len(Ss), E["levha_n"]):
        im = [Image.open(x) for x in Ss[i:i + E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(BB_DIR, f"levha_BOLL_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def _bb_gosterim_x(r: Dict[str, Any], per: str) -> bool:
    """Gösterim notu (ana modelin mesajla verdiği): haftalık bölge, Cemal'in 6 Aralık'ta ✗ dediği kod kutusu haftalarından birini içeriyor mu."""
    if per != "haftalik":
        return False
    a, z = pd.Timestamp(r["ilk"]), pd.Timestamp(r["son"])
    return any(a <= pd.Timestamp(h) <= z for h in BB_GOSTERIM_X)


def bb_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = BB_E
    if not os.path.exists(BB_SONUC):
        raise BBHata("önce `kos`")
    S = json.load(open(BB_SONUC, encoding="utf-8"))
    if S.get("kod_sha") != _bb_sha(_BB_DOSYA):
        raise BBHata("kod `kos`tan sonra değişti: önce `test` + `kos`")
    V = bb_veri(duzelt=True)
    BR: Dict[str, Tuple[pd.DataFrame, List[Dict[str, Any]]]] = {}
    for per, on in (("haftalik", "H"), ("gunluk", "G")):
        B = bb_bayrak(V[per])
        R = bb_bolge(B)
        for i, r in enumerate(R, 1):
            r["no"] = f"{on}{i}"
        if [(r["no"], str(r["ilk"].date()), r["n"]) for r in R] != [(b["no"], str(b["ilk"])[:10], b["n"]) for b in S["periyot"][per]["bolge"]]:
            raise BBHata(f"{per}: PDF bölgeleri kos sonucuyla aynı değil")
        BR[per] = (B, R)
    sayfa: List[Dict[str, Any]] = []
    adlar = {"haftalik": "haftalık", "gunluk": "günlük"}

    def kaydet(pdf: Any, f: Any, kayit: Dict[str, Any]) -> None:
        pdf.savefig(f)
        plt.close(f)
        sayfa.append(kayit)

    with PdfPages(BB_PDF) as pdf:
        kaydet(pdf, _bb_kapak(plt), {"tur": "kapak"})
        # 2) YAKIN PLAN: haftalık bölgeler
        B, R = BR["haftalik"]
        for r in R:
            a, z = max(0, r["s"] - E["yakin_h"]), r["e"] + 1
            kir = "bu dönemdeki kod kutusuna 6 Aralık'ta ✗ demiştin" if _bb_gosterim_x(r, "haftalik") else ""
            f = _bb_sayfa(plt, B, R, "haftalik", a, z, f"{r['no']} · haftalık · {r['n']} mum",
                          f"bölge {r['ilk'].date()} .. {r['son'].date()}  (sayfa {B.index[a].date()} .. {B.index[z - 1].date()}; sonrası çizilmedi)",
                          kir, yakin=True)
            kaydet(pdf, f, {"tur": "yakin", "periyot": "haftalik", "no": r["no"], "ilk": str(B.index[a].date()), "son": str(B.index[z - 1].date()),
                            "gosterim_x": bool(kir)})
        # Cemal'in iki tarihli kutusu, HAFTALIK
        for k, c in enumerate(BB_CEMAL, 1):
            ii = np.flatnonzero(_bb_kutu_maske(B.index, "haftalik", c["ilk"], c["son"]))
            a, z = max(0, int(ii[0]) - E["yakin_h"]), int(ii[-1]) + 1
            ilgili = [r["no"] for r in R if r["e"] >= ii[0] and r["s"] <= ii[-1]]
            alt = (f"kutu {c['ilk']} .. {c['son']}  (sayfa {B.index[a].date()} .. {B.index[z - 1].date()}; sonrası çizilmedi)")
            kir = "" if ilgili else "senin kutun: kod burada haftalıkta bölge bulmadı"
            f = _bb_sayfa(plt, B, R, "haftalik", a, z, f"Senin kutun {k} · haftalık · {len(ii)} mum" + (f" · kod: {', '.join(ilgili)}" if ilgili else ""),
                          alt, kir, yakin=True)
            kaydet(pdf, f, {"tur": "kutu", "periyot": "haftalik", "kod": c["kod"], "ilk": str(B.index[a].date()), "son": str(B.index[z - 1].date()),
                            "bolgeler": ilgili})
        # günlük bölgeler (ilk mumu 2024-01-01 ve sonrası)
        B, R = BR["gunluk"]
        for r in R:
            if r["ilk"] < pd.Timestamp(E["g_bas"]):
                continue
            a, z = max(0, r["s"] - E["yakin_g"]), r["e"] + 1
            f = _bb_sayfa(plt, B, R, "gunluk", a, z, f"{r['no']} · günlük · {r['n']} mum",
                          f"bölge {r['ilk'].date()} .. {r['son'].date()}  (sayfa {B.index[a].date()} .. {B.index[z - 1].date()}; sonrası çizilmedi)",
                          yakin=True)
            kaydet(pdf, f, {"tur": "yakin", "periyot": "gunluk", "no": r["no"], "ilk": str(B.index[a].date()), "son": str(B.index[z - 1].date())})
        # 3) BÜTÜN GEÇMİŞ
        for per, uzun in (("haftalik", E["h_sayfa"]), ("gunluk", E["g_sayfa"])):
            B, R = BR[per]
            bas = 0 if per == "haftalik" else int(np.searchsorted(B.index, pd.Timestamp(E["g_bas"])))
            n = len(B) - bas
            k = int(np.ceil(n / uzun))
            parca = int(np.ceil(n / k))
            for j in range(k):
                a, z = bas + j * parca, min(len(B), bas + (j + 1) * parca)
                bt = f"Bütün geçmiş · TEHOL {adlar[per]}  {B.index[a].date()} .. {B.index[z - 1].date()}   ({j + 1} / {k})"
                f = _bb_sayfa(plt, B, R, per, a, z, bt)
                kaydet(pdf, f, {"tur": "genel", "periyot": per, "ilk": str(B.index[a].date()), "son": str(B.index[z - 1].date()), "mum": z - a,
                                "bolgeler": [r["no"] for r in R if r["e"] >= a and r["s"] < z]})
    tara = _bb_metin_tara(BB_PDF)
    if tara["eposta"] or tara["kullanici"] or tara["getiri"]:
        raise BBHata(f"PDF metin taraması: {tara}")
    lev = bb_levha(BB_PDF)
    P = {"pdf": BB_PDF, "pdf_sha": _bb_sha(BB_PDF), "sayfa": sayfa, "levha": lev, "metin_tara": tara,
         "mb": os.path.getsize(BB_PDF) / 1e6}
    _bb_json(BB_PDF_META, P)
    T = json.load(open(BB_TEST, encoding="utf-8"))
    S["yasak_degisen"] = _bb_git_yasak()
    tr = json.load(open(BB_TARAMA_JSON, encoding="utf-8")) if os.path.exists(BB_TARAMA_JSON) else None
    _bb_yaz(BB_RAPOR, bb_rapor(S, T, P, tr))
    log_bb.info("pdf: %s (%d sayfa); levha %d", BB_PDF, len(sayfa), len(lev))
    return P


# ============================================================ 4b) EK 1 E5: VERİ TARAMASI (yalnız sayım)
def bb_tara() -> Dict[str, Any]:
    """Aynı |ln| > 0,25 kuralıyla (yalnız BIST) fiyat dosyalarında düzeltilmemiş sermaye işlemi sayımı; ABD için |ln| > 0,69 (bilgi).
    Kör set 1: 32 sayfanın gösterilen penceresinde (son 104 hafta) ya da yalnız önceki 104 haftada (şerit inceliği) böyle gün var mı.
    Set 2 / 3 / seçki anahtarları AÇILMAZ. VERI_TARAMA.md ad içerebilir (repoya konmaz); rapora yalnız adsız özet gider."""
    E = BB_E
    dosyalar = [("fiyat_uzun (yürüyen)", BB_FIYAT)] + BB_KOR_DOSYA
    ozet: List[Dict[str, Any]] = []
    ayrinti: List[str] = []
    gun_kor1: Dict[str, List[pd.Timestamp]] = {}
    for ad, yol in dosyalar:
        if not os.path.exists(yol):
            ozet.append({"dosya": ad, "yok": True})
            continue
        X = pd.read_pickle(yol)
        pz = X.get("pazar", {})
        b_n = b_h = b_g = a_n = a_h = a_g = 0
        for sem, d in X["veri"].items():
            if d is None or not len(d):
                continue
            if pz.get(sem) == "BIST":
                b_n += 1
                g = bb_sicrama(d, E["duz_esik"])
                if g:
                    b_h += 1; b_g += len(g)
                    ayrinti.append(f"- {ad} · {sem}: " + ", ".join(f"{z['tarih'].date()} (ln {z['ln']:+.2f})" for z in g))
                if ad == "kör set 1":
                    gun_kor1[sem] = [z["tarih"] for z in g]
            elif pz.get(sem) == "ABD":
                a_n += 1
                g = bb_sicrama(d, E["abd_esik"])
                if g:
                    a_h += 1; a_g += len(g)
        ozet.append({"dosya": ad, "bist_hisse": b_n, "bist_gunlu_hisse": b_h, "bist_gun": b_g, "abd_hisse": a_n, "abd_069_hisse": a_h, "abd_069_gun": a_g,
                     "sha": _bb_sha(yol)})
        log_bb.info("tara %s: BIST %d hisse, %d hissede %d gün; ABD %d hisse, |ln|>0,69 %d hissede %d gün", ad, b_n, b_h, b_g, a_n, a_h, a_g)
    # kör set 1 sayfaları (anahtar Cemal'in işaretlerinden sonra açılmıştı; yalnız okunur)
    A = json.load(open(os.path.join(BB_KOR1, "anahtar_kor.json"), encoding="utf-8"))["sayfalar"]
    J = json.load(open(BB_ORNEK, encoding="utf-8"))["cemal_kor_set_2026_12_06"]["isaretler"]
    cem = {int(o["sayfa"]): o["karar"] for o in J}
    X1 = pd.read_pickle(BB_KOR_DOSYA[0][1])
    kor1: List[Dict[str, Any]] = []
    for p in sorted(A, key=lambda z: z["sayfa"]):
        sem = p["sembol"]
        gunler = gun_kor1.get(sem, [])
        if p.get("pazar") != "BIST" or not gunler:
            continue
        T_ = pd.Timestamp(p["T"])
        w = YR.yr_haftalik(X1["veri"][sem][X1["veri"][sem].index <= T_])
        if w.index[-1] != T_ or len(w) != p["t"] + 1:
            raise BBHata(f"kör set 1 sayfa {p['sayfa']}: haftalık seri anahtarla uyuşmuyor")
        t, s_ = p["t"], p["s"]
        gos_bas = w.index[max(0, t - E["kor_goster"] + 1)] - pd.Timedelta(days=6)
        once_bas = w.index[max(0, s_ - E["kor_once"])] - pd.Timedelta(days=6)
        for g in gunler:
            if g > T_:
                continue
            if g >= gos_bas:
                yer = "gösterilen pencerede"
            elif g >= once_bas:
                yer = "yalnız önceki 104 haftada"
            else:
                continue
            kor1.append({"sayfa": p["sayfa"], "kol": p["kol"], "cemal": cem.get(p["sayfa"], "-"), "yer": yer})
    R_ = {"ozet": ozet, "kor1": kor1, "seçki": "seçki setinin ayrı fiyat dosyası yok: sayfaları kör set 2 ve 3 fiyat dosyalarından (kucuk_mum_kor_secki SK_KAYNAK)"}
    _bb_json(BB_TARAMA_JSON, R_)
    L = ["# VERİ TARAMASI (EK 1 E5; repoya konmaz; ad içerir)", "",
         f"Kural: BIST hissesinde kapanıştan kapanışa |ln| > {E['duz_esik']}; ABD yalnız bilgi |ln| > {E['abd_esik']} (gerçek hareket olabilir; hüküm yok).",
         "Seçki seti: " + R_["seçki"] + ". Set 2, set 3 ve seçki anahtarları AÇILMADI.", "",
         "| dosya | BIST hisse | günü olan BIST hisse | gün | ABD hisse | ABD >0,69 hisse | ABD gün |", "|---|---|---|---|---|---|---|"]
    for o in ozet:
        L.append(f"| {o['dosya']} | yok |" if o.get("yok") else
                 f"| {o['dosya']} | {o['bist_hisse']} | {o['bist_gunlu_hisse']} | {o['bist_gun']} | {o['abd_hisse']} | {o['abd_069_hisse']} | {o['abd_069_gun']} |")
    L += ["", "## BIST günleri (ad ve tarih; yalnız bu dosyada)", ""] + (ayrinti or ["- yok"])
    L += ["", "## Kör set 1 sayfaları (adsız)", "", "| sayfa | kol | Cemal | günün yeri |", "|---|---|---|---|"]
    L += [f"| {k['sayfa']} | {k['kol']} | {k['cemal']} | {k['yer']} |" for k in kor1] or ["| - | - | - | yok |"]
    _bb_yaz(BB_TARAMA, "\n".join(L) + "\n")
    return R_


# ============================================================ 5) RAPOR
def _bb_sayfa_ozet(s_: Dict[str, Any]) -> str:
    if s_["tur"] == "kapak":
        return "kapak"
    if s_["tur"] == "yakin":
        return f"yakın plan {s_['no']} ({s_['periyot']}; {s_['ilk']} .. {s_['son']})" + (" + kırmızı not" if s_.get("gosterim_x") else "")
    if s_["tur"] == "kutu":
        return f"senin kutun {s_['kod']} haftalık ({s_['ilk']} .. {s_['son']}; kod: {', '.join(s_['bolgeler']) or 'bölge yok'})"
    return f"bütün geçmiş {s_['periyot']} {s_['ilk']} .. {s_['son']} ({s_['mum']} mum: {', '.join(s_['bolgeler']) or 'bölge yok'})"



def bb_rapor(S: Dict[str, Any], T: Dict[str, Any], P: Optional[Dict[str, Any]] = None, tr: Optional[Dict[str, Any]] = None) -> str:
    L = [f"# KÜÇÜLMÜŞ MUM + SIKIŞMIŞ BOLLINGER: TEHOL ÇALIŞMA ÖRNEĞİ ({BB_ETIKET})", "",
         "İş tanımı (ön kayıt): arastirma_cikti/oneri/KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_2026-12-07.md (f547cc0). Kod: "
         "arastirma_cikti/oneri/kucuk_mum_bollinger.py. Çalışma örneğidir, onay seti DEĞİLDİR (ad ve sonrası görünür); getiri / isabet / "
         "bölgeden sonraki hareket ölçülmedi, yazılmadı. Tanım sabit (§3); sonuç görüldükten sonra eşik oynatılmadı.", "",
         "EK 1 (ön kayıt: KUCUK_MUM_BOLLINGER_ORNEK_IS_TANIMI_EK_2026-12-07.md, 503f30a): düzeltilmemiş sermaye işlemi düzeltmesi (E2), "
         "yeniden koşu (E3), yakın plan sayfaları (E4), veri taraması (E5). Bütün sayılar DÜZELTİLMİŞ veriden; öncesi yalnız §0 tablosunda.", "",
         f"Kod sha256 {S['kod_sha']}; fiyat dosyası sha256 {S['fiyat_sha']}; csv sha256 {S.get('csv_sha', '-')}.", "",
         "Veri: TEHOL günlük = kucuk_mum_yuruyen.yr_gunluk (geçerli mum hacim > 0 ve H > L; O / H / L Adj Close / Close ile düzeltilmiş, "
         "C = Adj Close); haftalık = yr_haftalik (aynı günlükten; index hafta Cuma'sı). Yüzdelik sıra = son 250 mumun tanımlı BG'lerinden "
         "BG_t'ye eşit ya da küçük olanların payı.", "",
         "## 0. Veri düzeltmesi (EK 1 E2) ve öncesi / sonrası (E3)", ""]
    for d in S.get("duzeltme", []):
        L.append(f"- {str(d['tarih'])[:10]}: ln {_f(d['ln'], 4)}; f = Open_t / Close_t-1 = {_f(d['acilis'], 5)} / {_f(d['onceki_kapanis'], 5)} = "
                 f"{_f(d['f'], 6)}; önceki {d['satir']} satırın O / H / L / C / Adj Close'u f ile çarpıldı (fiyat_uzun.pkl değişmedi).")
    if not S.get("duzeltme"):
        L.append("- düzeltme yok")
    y = S.get("yahoo", {})
    if y.get("alindi"):
        sp = ", ".join(f"{z['tarih']} oran {z['oran']}" for z in y.get("splits", [])) or "yok"
        L.append(f"- Yahoo çapraz denetimi (tek deneme, yalnız bilgi): splits kaydı {sp}; 2025-10-13 civarında kayıt YOK (f ile karşılaştırılacak "
                 "oran yok). 2024-08-28 (7:1) fiyat dosyasında zaten düzeltilmiş (o gün |ln| > 0,25 sıçrama yok).")
    else:
        L.append(f"- Yahoo çapraz denetimi: alınamadı ({y.get('not', '')}).")
    O = S.get("once", {})
    if O:
        L += ["", "| periyot | sıkışık payı önce | sonra | bölge önce | sonra | kapsama önce | sonra |", "|---|---|---|---|---|---|---|"]
        for per, p_ in S["periyot"].items():
            o = O["periyot"][per]
            L.append(f"| {per} | {_f(o['sikisik_pay'], 3)} | {_f(p_['sikisik_pay'], 3)} | {o['bolge_sayisi']} | {p_['bolge_sayisi']} | "
                     f"{_f(o['bolge_kapsama'], 3)} | {_f(p_['bolge_kapsama'], 3)} |")
        L += ["", "| kutu | periyot | kesişen / kutu önce | bölge önce | kesişen / kutu sonra | bölge sonra | kutuda sıkışık önce / sonra |",
              "|---|---|---|---|---|---|---|"]
        for c0, c1 in zip(O["cemal"], S["cemal"]):
            L.append(f"| {c1['kod']} | {c1['periyot']} | {c0['kesisen_mum']} / {c0['kutu_mum']} | {', '.join(c0['bolgeler']) or '-'} | "
                     f"{c1['kesisen_mum']} / {c1['kutu_mum']} | {', '.join(c1['bolgeler']) or '-'} | {c0['kutu_sikisik']} / {c1['kutu_sikisik']} |")
        for per in ("haftalik", "gunluk"):
            once = [tuple(b) for b in O["bolge"][per]]
            sonra = [(b["no"], str(b["ilk"])[:10], str(b["son"])[:10], b["n"]) for b in S["periyot"][per]["bolge"]]
            o_set = {(a, b, c) for _, a, b, c in [(z[0], str(z[1])[:10], str(z[2])[:10], z[3]) for z in once]}
            s_set = {(a, b, c) for _, a, b, c in sonra}
            L.append(f"- {per}: değişmeyen bölge {len(o_set & s_set)}; yalnız önce {sorted(o_set - s_set)}; yalnız sonra {sorted(s_set - o_set)}.")
    L += ["", "## 1. Yapay test (§4.1; EK 1 (iii))", ""]
    for b in T["beklenti"]:
        L.append(f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['ad']}"
                 + (f" (t {b['t_sayisi']}, farklı t {b['fark_t']}, farklı bayrak {b['fark_bayrak']})" if "t_sayisi" in b else ""))
        if "f" in b:
            L.append(f"  - bulunan gün indeksi {b['gun_indeks']}, f {b['f']}, göreli fark {b['goreli_fark']:.2e}, bölge (i) ile aynı: {b['bolge_ayni']}")
        for r in b.get("bolgeler", []):
            L.append(f"  - bölge: baş sakin bloğun {r['bas_sakin_mum']}. mumu, son {r['son_sakin_mum']}. mumu (41+ = bloktan sonra), n {r['n']}, "
                     f"küçük payı {_f(r['kucuk_pay'])}, en düşük BG yüzdeliği {_f(r['min_yz'], 3)}")
    ii = T["ii"]
    L += [f"- (ii) 400 mum sabit %3 (beklenti YOK, yalnız rapor): sıkışık mum payı {_f(ii['sikisik_pay_tanimli'], 3)} "
          f"({ii['tanimli_mum']} tanımlı mum), bölge sayısı {ii['bolge_sayisi']}"
          + (" (" + "; ".join(f"mum {r['s']}-{r['e']} n {r['n']} küçük {_f(r['kucuk_pay'])}" for r in ii["bolge"]) + ")" if ii["bolge"] else "") + ".",
          "  BİLİNEN SINIR: tanım hissenin kendi geçmişine göre olduğu için sabit oynaklıkta da mumların yaklaşık dörtte biri SIKIŞIK çıkar; "
          "bölge şartları (10 mum, küçük payı) bunun bir kısmını eler ama hepsini değil.", "",
          "## 2. Özet (§4.2)", "", "| periyot | mum | ilk | son | sıkışık payı | küçük payı | bölge | bölgelerin kapladığı mum payı |", "|---|---|---|---|---|---|---|---|"]
    for per, p in S["periyot"].items():
        L.append(f"| {per} | {p['mum']} | {p['ilk']} | {p['son']} | {_f(p['sikisik_pay'], 3)} | {_f(p['kucuk_pay'], 3)} | {p['bolge_sayisi']} | "
                 f"{_f(p['bolge_kapsama'], 3)} |")
    L += ["", "Paylar tanımlı mumlar içindedir (BG yüzdeliği için en az 60 BG: BG ilk 19 mumda yok, yüzdelik ilk 78 mumda tanımsız).", "",
          "## 3. Bölge listesi", "", "| periyot | no | ilk mum | son mum | n | küçük mum | küçük payı | en düşük BG yüzdeliği |", "|---|---|---|---|---|---|---|---|"]
    for per, p in S["periyot"].items():
        for r in p["bolge"]:
            L.append(f"| {per} | {r['no']} | {str(r['ilk'])[:10]} | {str(r['son'])[:10]} | {r['n']} | {r['kucuk_n']} | {_f(r['kucuk_pay'])} | "
                     f"{_f(r['min_yz'], 3)} |")
    L += ["", "## 4. Cemal'in iki tarihli kutusuyla kesişim", "",
          "| kutu | periyot | kutu mum | kesişen mum | kesişen bölge | kutuda sıkışık | kutuda küçük |", "|---|---|---|---|---|---|---|"]
    for c in S["cemal"]:
        L.append(f"| {c['kod']} | {c['periyot']} | {c['kutu_mum']} | {c['kesisen_mum']} | {', '.join(c['bolgeler']) or '-'} | "
                 f"{c['kutu_sikisik']} | {c['kutu_kucuk']} |")
    L += ["", "## 5. Kesme denetimi (§4.3)", ""]
    for per, k in S["kesme"].items():
        L.append(f"- {per}: {k['t_sayisi']} rastgele t; seri t'de fiziksel kesildi; farklı t {k['fark_t']}, farklı bayrak {k['fark_bayrak']} "
                 f"(kesik serinin [0 .. t] bütün SIKIŞIK / KÜÇÜK bayrakları tam seriyle karşılaştırıldı).")
    L += [f"- Yapay seride sızıntılı kopya (pencere t + 20) {T['beklenti'][2]['fark_bayrak']} bayrak farkı verdi: denetim sızıntıyı görür.", ""]
    if tr:
        L += ["## 5b. Veri taraması (EK 1 E5; adsız özet; ayrıntı yalnız KM_SCR/boll/VERI_TARAMA.md)", "",
              "| dosya | BIST hisse | mutlak ln > 0,25 günü olan BIST hisse | gün | ABD hisse | ABD mutlak ln > 0,69 hisse (bilgi) | gün |", "|---|---|---|---|---|---|---|"]
        for o in tr["ozet"]:
            L.append(f"| {o['dosya']} | yok |" if o.get("yok") else
                     f"| {o['dosya']} | {o['bist_hisse']} | {o['bist_gunlu_hisse']} | {o['bist_gun']} | {o['abd_hisse']} | {o['abd_069_hisse']} | {o['abd_069_gun']} |")
        L += ["", f"- Seçki: {tr['seçki']}. Set 2 / 3 / seçki anahtarları açılmadı.",
              "- Kör set 1 (32 sayfa): " + ("; ".join(f"s.{k['sayfa']} kol {k['kol']} Cemal {k['cemal']} ({k['yer']})" for k in tr["kor1"])
                                          if tr["kor1"] else "hiçbir sayfanın gösterilen penceresinde ya da önceki 104 haftasında böyle gün yok") + ".", ""]
    if P:
        L += ["## 6. PDF", "", f"{P['pdf']} ({len(P['sayfa'])} sayfa, {_f(P['mb'])} MB; sha256 {P['pdf_sha']}). Metin taraması: e-posta "
              f"{P['metin_tara']['eposta']}, kullanıcı adı / yol {P['metin_tara']['kullanici']}, getiri sözü {P['metin_tara']['getiri']}.", ""]
        for i, s_ in enumerate(P["sayfa"], 1):
            L.append(f"- s.{i}: {_bb_sayfa_ozet(s_)}")
        L += ["", "GÖSTERİM NOTU (ana modelin mesajla verdiği gösterim notu; ön kayıtta yok; tanım / ölçüm değişmez): Cemal 6 Aralık'ta TEHOL'de "
              f"kodun haftalık iki kutusuna ✗ demişti (kodun gördüğü haftalar {', '.join(BB_GOSTERIM_X)}); bu haftalardan birini içeren haftalık "
              "bölgenin yakın plan sayfasına küçük kırmızı yazı kondu: "
              + (", ".join(s_["no"] for s_ in P["sayfa"] if s_.get("gosterim_x")) or "hiçbir haftalık bölge bu haftaları içermiyor") + "."]
        L += ["", "Levhalar (4 sayfa / PNG): " + ", ".join(P["levha"]), ""]
    L += ["## KONTROL LİSTESİ (K1 - K14)", "",
          "- K1 kontrol grubu: UYGULANMAZ (betim / çalışma örneği; karşılaştırma ölçümü yok).",
          "- K2 geleceğe bakma: EVET; bayraklar t dahil geçmiş pencereden; kesme denetimi fark 0 (§5), sızıntılı kopya fark verdi.",
          "- K3 geçerli bar: EVET; hacim > 0 ve H > L (yr_gunluk + haftalıkta yeniden süzme).",
          "- K4 tekilleştirme: EVET; bölgeler ayrık (birleştirme kuralı tek geçişte).",
          "- K5 giriş fiyatı: UYGULANMAZ (getiri yok).",
          "- K6 veri birimi: EVET; b ve BG oran (birimsiz); düzeltilmiş fiyat yalnız oran için, grafikte düzeltilmiş fiyat (bölünme sıçraması yok).",
          "- K7 hayatta kalma: UYGULANMAZ (tek hisse çalışma örneği).",
          "- K8 örneklem / dönem: EVET; TEHOL tek hisse, sonuç genellenmez.",
          "- K9 ön kayıt: EVET; iş tanımı f547cc0 koşudan önce commit'li; tanım değiştirilmedi.",
          "- K10 ayrıştırma: UYGULANMAZ.",
          "- K11 yeniden üretim: EVET; PDF bölgeleri kos sonucuyla yeniden hesaplanıp karşılaştırıldı (aynı değilse PDF durur).",
          "- K12 ifade: EVET; 'çalışma örneğidir, onay seti değildir'; getiri / isabet sözü yok.",
          "- K13 süreç: EVET; test -> kos -> kesme -> pdf; yasak dosyalar değişmedi"
          + f" (git: {S.get('yasak_degisen') or 'değişiklik yok'}).",
          "- K14 boyut: UYGULANMAZ.", "", "## HATA", ""]
    L += [f"- {h}" for h in BB_HATA] if BB_HATA else ["- Bu koşuda hata bulunmadı."]
    L += ["", "## ÖNERİ (tanım değiştirilmedi; yeni ön kayıt ister)", ""] + [f"- {o}" for o in BB_ONERI] + [""]
    return "\n".join(L)


def _cakisma_kontrol_bb(_once=_CK_ONCE_BB, _dosya="kucuk_mum_bollinger.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_BB", {})
    atla = ("_CK_ONCE_BB", "_CK_KAYIT_BB", "_cakisma_kontrol_bb", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "YR", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_bb()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: Bollinger sıkışması + küçülmüş mum, TEHOL çalışma örneği")
    ap.add_argument("komut", choices=["test", "kos", "pdf", "tara"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = bb_test()
            _bb_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti; (ii) sıkışık "
                                  f"{T['ii']['sikisik_pay_tanimli']:.3f}, bölge {T['ii']['bolge_sayisi']}")
        elif a.komut == "kos":
            S = bb_kos()
            _bb_gunluk("kos", 0, "; ".join(f"{p} bölge {S['periyot'][p]['bolge_sayisi']} kesme fark {S['kesme'][p]['fark_bayrak']}" for p in S["periyot"]))
        elif a.komut == "tara":
            TR = bb_tara()
            _bb_gunluk("tara", 0, "; ".join(f"{o['dosya']}: BIST {o.get('bist_gunlu_hisse')} hisse {o.get('bist_gun')} gün" for o in TR["ozet"])
                       + f"; kör 1 sayfa {len(TR['kor1'])}")
        else:
            P = bb_pdf()
            _bb_gunluk("pdf", 0, f"{len(P['sayfa'])} sayfa; levha {len(P['levha'])}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_bb.error("HATA: %s\n%s", e, traceback.format_exc())
        _bb_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
