"""BOLLINGER_TOPARLANMA — düşmüş hissede 'sıcak soba' bekleyişi, üst banda gidiş (1), alt banda dokunuş (2), orta bandın üstüne kapanış (S):
TESPİT + SENTETİK SINAMA + KÖR ONAY SETİ (2 Aralık 2026).

İş tanımı: arastirma_cikti/bollinger_toparlanma/BT_IS_TANIMI.md (ana model). Bu iş YALNIZ TESPİT içindir: hiçbir olayın sonrası / getirisi hesaplanmaz,
okunmaz, çizilmez (olayın son barı t'den sonraki barlar yalnız 'en az 15 bar var mı' diye SAYILIR).
Tanım (bar sayısıyla; parametreler BT_AYAR'da, SABİT):
  Bollinger 20 bar, 2 sapma (nüfus sapması, ddof=0); %B = (C - alt) / (üst - alt); genişlik = (üst - alt) / orta.
  ÖN KOŞUL: SOBA'nın ilk barında C <= 0,5 x önceki 250 (günlük) / 104 (haftalık) barın en yüksek H'si.
  SOBA: art arda >= 8 bar, hiçbirinde L alt banda değmez (L > alt) ve (1) daha gelmemiştir (H < üst); barların >= %75'inde %B <= 0,40;
        SOBA son barında genişlik <= 0,70 x SOBA başından önceki 20 barın en büyük genişliği. SOBA (1)'e en yakın biten, en uzun geçerli aralıktır.
  (1) b1: SOBA bitiminden sonraki <= 10 barda H >= üst olan ilk bar (arada L alt banda değmez).
  (2) b2: b1'den sonraki <= 30 barda L <= alt olan ilk bar; b1..b2 (dahil) C, SOBA en düşük L'sinin altına inerse kalıp bozulur.
  (S) t:  b2'den sonraki <= 15 barda C > orta olan ilk bar.
Komutlar:  python BOLLINGER_TOPARLANMA.py tara       ABD günlük + haftalık olay listesi -> /root/.kasa/ham/bollinger_toparlanma/bt_olay.pkl (+ bt_tara.json)
           python BOLLINGER_TOPARLANMA.py sentetik   artı / beş eksi sentetik seri + rastgele yürüyüş sıklığı -> bt_sentetik.json (kasa)
           python BOLLINGER_TOPARLANMA.py set        24 sayfalık kör PDF + mühürlü anahtar + ana model levhaları (tohum 2921)
           python BOLLINGER_TOPARLANMA.py rapor      BT_RAPOR.md (sayım, sentetik, sıklık karşılaştırması, kontrol listesi)
           python BOLLINGER_TOPARLANMA.py sha        kod / ayar sha
Colab:  exec(open('BOLLINGER_TOPARLANMA.py').read())   (kod değiştiyse çalışma zamanını yeniden başlat)
Veri: MUM_IZI.mi_veri('ABD', GOZ_TESPIT.GT_YOL['acik']) (<= 2022-12-31). Evren bugün işlem gören hisseler (K7: hayatta kalma yanlılığı; yalnız tespit işi).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BT = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import pickle  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Callable, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_BT = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if KOK_BT not in sys.path:
    sys.path.insert(0, KOK_BT)

btlog = logging.getLogger("col.bollinger_toparlanma")
if not btlog.handlers:
    _bt_h = logging.StreamHandler(sys.stderr)
    _bt_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bollinger_toparlanma: %(message)s", "%H:%M:%S"))
    btlog.addHandler(_bt_h)
    btlog.setLevel(logging.INFO)
    btlog.propagate = False


class BTHata(RuntimeError):
    """Durdurucu hata: veri / kesik / geleceğe bakma / PDF denetimi / şema."""


BT_SURUM = "BOLLINGER_TOPARLANMA v1.0 (2026-12-02): soba -> 1 -> 2 -> S tespiti + sentetik + kör onay seti (yalnız tespit; getiri yok)"

# ================================================================ AYAR (SABİT; iş tanımındaki değerler)
BT_AYAR: Dict[str, Any] = {
    "bant": {"n": 20, "k": 2.0, "ddof": 0},
    "on_kosul": {"geri": {"gunluk": 250, "haftalik": 104}, "oran": 0.50},
    "soba": {"en_az": 8, "pb_esik": 0.40, "pb_pay": 0.75, "sikisma_oran": 0.70, "sikisma_geri": 20},
    "b1_en_cok": 10, "b2_en_cok": 30, "t_en_cok": 15,
    # DEĞİŞİKLİK 1 (Cemal, 2 Ara): dokunuş toleransı (bant genişliğinin payı) ve art arda dokunuşun tek sayılması; 'eski' yalnız sayım için
    "dokunus": {"yeni": {"ust_tol": 0.10, "alt_tol": 0.10, "birlestir": True}, "eski": {"ust_tol": 0.0, "alt_tol": 0.0, "birlestir": False}},
    "donem": {"bas": "2016-01-01", "son": "2022-12-31"},
    "sonra_en_az": 15,
    "likidite": {"gunluk": 500_000.0, "haftalik": 2_500_000.0, "geri": 20, "fiyat_en_az": 1.0},
    "set": {"tohum": 2921, "olay": {"gunluk": 10, "haftalik": 10}, "kontrol": {"gunluk": 2, "haftalik": 2}, "haric": ["DGXX", "QMLS"],
            "once_bar": 60, "boy_pt": [597.6, 1044.0], "kutu": ["✓  kalıp bu", "K  kısmen", "×  değil"]},
    "sentetik": {"tohum_bas": 1000, "seri_sayi": 40, "artı_esik": 0.80, "eksi_esik": 0.10, "rw_pencere": 120,
                 "rw_tohum_bas": 50000, "rw_sayi": 400},
}
BT_ZD = ("gunluk", "haftalik")
BT_ZD_AD = {"gunluk": "günlük mum", "haftalik": "haftalık mum"}
BT_KESIK = pd.Timestamp("2022-12-31")
BT_YOL = {"cikti": os.path.join(KOK_BT, "arastirma_cikti", "bollinger_toparlanma"), "kod": os.path.join(KOK_BT, "BOLLINGER_TOPARLANMA.py"),
          "ham": os.environ.get("BT_HAM", "/root/.kasa/ham/bollinger_toparlanma"),
          "levha": os.environ.get("BT_LEVHA", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/bt")}
BT_DOSYA = {"olay": "bt_olay.pkl", "tara": "bt_tara.json", "sentetik": "bt_sentetik.json", "pdf": "BT_ONAY.pdf", "anahtar": "BT_onay_anahtar.json",
            "rapor": "BT_RAPOR.md"}
BT_YASAK_SOZ = ["KONTROL", "OLAY", "RASTGELE"]


def bt_ayar_sha() -> str:
    return hashlib.sha256(json.dumps(BT_AYAR, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def bt_dosya_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bt_kod_sha() -> str:
    return bt_dosya_sha(BT_YOL["kod"])


def _bt_json(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _bt_json(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_bt_json(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, float):
        return None if not np.isfinite(x) else x
    if isinstance(x, (pd.Timestamp,)):
        return str(x.date())
    if isinstance(x, np.bool_):
        return bool(x)
    return x


_BT_SIZINTI = [re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), re.compile(r"(?i)(api[_-]?key|token|secret)\s*[:=]\s*\S{8,}")]


def bt_yaz(yol: str, metin: str) -> str:
    """Atomik yazma + e-posta / anahtar sızıntı taraması (K13)."""
    for r in _BT_SIZINTI:
        m = r.search(metin)
        if m and "noreply@anthropic.com" not in m.group(0):
            raise BTHata(f"sızıntı şüphesi ({os.path.basename(yol)}): {m.group(0)[:40]}")
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(yol + ".tmp", yol)
    return yol


def bt_jyaz(yol: str, J: Any) -> str:
    return bt_yaz(yol, json.dumps(_bt_json(J), ensure_ascii=False, indent=1))


# ================================================================ 1) VERİ
def bt_veri() -> Dict[str, pd.DataFrame]:
    """ABD günlük seriler (sembol -> DataFrame). Kesik ve geçerli bar denetimi (K2, K3)."""
    import MUM_IZI as MI
    import GOZ_TESPIT as GT
    V = MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]
    out: Dict[str, pd.DataFrame] = {}
    atilan = 0
    for s, d in V.items():
        if d is None or not len(d):
            continue
        if d.index.max() > BT_KESIK:
            raise BTHata(f"{s}: KESİK AŞIMI {d.index.max().date()}")
        d = d[["Open", "High", "Low", "Close", "Volume"] + (["Kur"] if "Kur" in d.columns else [])].copy()
        ok = (d.High > d.Low) & (d.Volume > 0) & np.isfinite(d[["Open", "High", "Low", "Close"]]).all(axis=1) & (d.Low > 0)
        atilan += int((~ok).sum())
        d = d[ok]
        if "Kur" not in d.columns:
            d["Kur"] = 1.0
        d["Deger"] = d.Close * d.Volume * d.Kur
        out[s] = d.sort_index()
    btlog.info("ABD veri: %d hisse (geçersiz bar atıldı: %d)", len(out), atilan)
    return out


def bt_haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """Cuma bitişli hafta: Open ilk, High en yüksek, Low en düşük, Close son, Volume / Deger toplam; boş hafta atılır."""
    g = d.resample("W-FRI")
    w = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(), "Close": g.Close.last(), "Volume": g.Volume.sum(),
                      "Deger": g.Deger.sum(), "gun": g.Close.count()})
    w = w[w.gun > 0].drop(columns="gun")
    return w


def bt_seri(d: pd.DataFrame, zd: str) -> pd.DataFrame:
    if zd == "gunluk":
        return d
    if zd == "haftalik":
        return bt_haftalik(d)
    raise BTHata(f"zaman dilimi bilinmiyor: {zd}")


# ================================================================ 2) BANT + TESPİT
def bt_bant(C: np.ndarray) -> Dict[str, np.ndarray]:
    """Nedensel Bollinger (bar i yalnız i-19..i); ilk 19 bar NaN."""
    A = BT_AYAR["bant"]; s = pd.Series(C)
    orta = s.rolling(A["n"]).mean().to_numpy(); sd = s.rolling(A["n"]).std(ddof=A["ddof"]).to_numpy()
    ust = orta + A["k"] * sd; alt = orta - A["k"] * sd
    with np.errstate(invalid="ignore", divide="ignore"):
        gen = (ust - alt) / orta
        pb = np.where(ust > alt, (C - alt) / (ust - alt), np.nan)
    return {"orta": orta, "ust": ust, "alt": alt, "gen": gen, "pb": pb}


BT_HUNI = ["aday", "on_kosul", "soba", "b1", "b2", "dip", "t"]
BT_DIP_KIP = ("korundu", "kirik")

# BT-2 (ön kayıt arastirma_cikti/bollinger_toparlanma/BT2_ON_KAYIT.md, commit 0bb29ab): YENİ AYARLAR, ayrı sözlük (BT_AYAR ve sha'sı değişmez).
# Varsayılan (s_kalici=1, buyuk_dusus=False) eski tanımın birebir aynısıdır.
BT2_AYAR: Dict[str, Any] = {
    # büyük düşüş kapısı (soba başı s'de; arastirma_cikti/bollinger_toparlanma/bt_kapi_bayrak.py bayrak() ile AYNI formül)
    "buyuk_dusus": {"gunluk": {"L": 500, "yas": 120, "yil": 250}, "haftalik": {"L": 104, "yas": 26, "yil": 52},
                    "dd_esik": -0.50, "r1y_esik": -0.30},
    "s_kalici_izin": (1, 3, 5),
    # DEĞİŞİKLİK 1 (Cemal, 2 Ara; ön kayıt commit 43c1d98): DARALMA ORANI DO = ortanca(gen[e+1 .. t]) / en büyük(gen[s-60 .. s-1]); şart DO <= 0,50.
    # Kontrol barı u: DOk = ortanca(gen[u-24 .. u]) / en büyük(gen[u-84 .. u-25]).
    "daralma_orani": {"esik": 0.50, "once": 60, "k_son": 25, "k_once": 60},
}


def bt_buyuk_dusus(H: np.ndarray, C: np.ndarray, i: int, zd: str) -> Tuple[float, float, float, bool]:
    """Büyük düşüş kapısı bar i'de (yalnız geçmiş: H[lo:i], C[i - yil]). bt_kapi_bayrak.bayrak ile aynı:
    dd2 = C[i] / max(H[max(0, i-L):i]) - 1 <= -0,50; zirve yaşı (ilk en büyük) >= yas; r1y = C[i] / C[i-yil] - 1 <= -0,30.
    Döner (dd2, zirve_yas, r1y, KAPI); hesaplanamazsa (nan, nan, nan, False)."""
    A = BT2_AYAR["buyuk_dusus"]; a = A[zd]
    lo = max(0, i - a["L"]); seg = H[lo:i]
    if len(seg) < 1 or i - a["yil"] < 0:
        return (float("nan"), float("nan"), float("nan"), False)
    j = lo + int(np.argmax(seg))
    dd2 = float(C[i] / seg.max() - 1); yas = float(i - j); r1y = float(C[i] / C[i - a["yil"]] - 1)
    return (dd2, yas, r1y, bool(dd2 <= A["dd_esik"] and yas >= a["yas"] and r1y <= A["r1y_esik"]))


def bt_daralma_orani(gen: np.ndarray, s: int, e: int, t: int) -> float:
    """Olay DO = ortanca(gen[e+1 .. t]) / en büyük(gen[s-60 .. s-1]); yalnız <= t. Hesaplanamazsa nan (şartı sağlamaz)."""
    A = BT2_AYAR["daralma_orani"]
    if s - A["once"] < 0 or t < e + 1:
        return float("nan")
    a = gen[e + 1:t + 1]; b = gen[s - A["once"]:s]
    if not (np.isfinite(a).all() and np.isfinite(b).all()) or b.max() <= 0:
        return float("nan")
    return float(np.median(a) / b.max())


def bt_daralma_orani_kontrol(gen: np.ndarray, u: int) -> float:
    """Kontrol DOk = ortanca(gen[u-24 .. u]) / en büyük(gen[u-84 .. u-25]); yalnız <= u. Hesaplanamazsa nan."""
    A = BT2_AYAR["daralma_orani"]
    lo = u - A["k_son"] - A["k_once"] + 1
    if lo < 0:
        return float("nan")
    a = gen[u - A["k_son"] + 1:u + 1]; b = gen[lo:u - A["k_son"] + 1]
    if not (np.isfinite(a).all() and np.isfinite(b).all()) or b.max() <= 0:
        return float("nan")
    return float(np.median(a) / b.max())


def bt_tespit_dizi(O: np.ndarray, H: np.ndarray, L: np.ndarray, C: np.ndarray, zd: str, kip: str = "yeni",
                   huni: Optional[Dict[str, int]] = None, huni_maske: Optional[np.ndarray] = None,
                   dip_kip: str = "korundu", s_kalici: int = 1, buyuk_dusus: bool = False,
                   daralma_orani: bool = False) -> List[Dict[str, int]]:
    """Ham olaylar (filtresiz, çakışma ayıklamasız): her b1 adayı için en çok bir olay. Bar i'nin kararı yalnız <= i'yi okur.
    BT-2 ayarları (varsayılan eski davranış): s_kalici=N -> t = b2s'den sonra başlayan, kapanışı orta bandın üstünde ART ARDA N barın
    N'incisi (t <= b2s + 15; N=1 eski S); buyuk_dusus=True -> seçilmiş soba başı s'de büyük düşüş kapısı (bt_buyuk_dusus) zorunlu.
    daralma_orani=True -> DEĞİŞİKLİK 1: DO (bt_daralma_orani) <= 0,50 zorunlu (ham listede; süzgeç ve çakışma ayıklamasından ÖNCE).
    Ayarlardan biri varsayılan değilse satıra t1 (ilk orta üstü kapanış), s_kalici, kapı değerleri ve DO eklenir.
    kip 'yeni' (DEĞİŞİKLİK 1: %B toleranslı, art arda dokunuş tek) / 'eski' (tam dokunuş; yalnız sayım). huni verilirse kapı sayaçları
    (aday = b1 adayı; huni_maske[b1] True olanlar sayılır).
    dip_kip 'korundu' (varsayılan; tanım) / 'kirik' (BT SONRASI V2, Cemal 2 Ara 'olmamasını da test et': yalnız dip kapısı TERS çevrilir,
    b1..b2s arasında en az bir kapanış soba dibinin altında olan olaylar; öteki bütün şartlar aynı; satıra dip_kirik=1 eklenir)."""
    if dip_kip not in BT_DIP_KIP:
        raise BTHata(f"dip_kip bilinmiyor: {dip_kip}")
    if s_kalici not in BT2_AYAR["s_kalici_izin"]:
        raise BTHata(f"s_kalici izinli değil: {s_kalici} (izinli {BT2_AYAR['s_kalici_izin']})")
    bt2 = s_kalici != 1 or bool(buyuk_dusus) or bool(daralma_orani)
    A = BT_AYAR; S = A["soba"]; n = len(C); D = A["dokunus"][kip]
    B = bt_bant(C); orta, ust, alt, gen, pb = B["orta"], B["ust"], B["alt"], B["gen"], B["pb"]
    gecerli = np.isfinite(alt); gw = ust - alt
    dokun = gecerli & (L <= alt)                                          # soba / soba-b1 arası: TOLERANSSIZ (banda değmeden)
    with np.errstate(invalid="ignore"):
        tepe = gecerli & (H >= ust - D["ust_tol"] * gw)                   # (1) dokunuşu (toleranslı)
        alt2 = gecerli & (L <= alt + D["alt_tol"] * gw)                   # (2) dokunuşu (toleranslı)
    icerde = gecerli & ~dokun & ~tepe
    idx = np.arange(n)
    son_kirik = np.maximum.accumulate(np.where(~icerde, idx, -1))
    R = son_kirik + 1                                                     # R[i]: i'yi içeren 'içerde' koşusunun başı
    pbok = np.concatenate([[0], np.cumsum(np.nan_to_num(pb, nan=9.0) <= S["pb_esik"])])
    gmax = pd.Series(gen).rolling(S["sikisma_geri"]).max().shift(1).to_numpy()       # gmax[s] = max gen[s-20 .. s-1]
    Lb = A["on_kosul"]["geri"][zd]
    hmax = pd.Series(H).rolling(Lb).max().shift(1).to_numpy()                         # hmax[s] = max H[s-Lb .. s-1]
    with np.errstate(invalid="ignore"):
        onk = np.isfinite(hmax) & (C <= A["on_kosul"]["oran"] * hmax)
    out: List[Dict[str, int]] = []

    def say(k: str, b1_: int) -> None:
        if huni is not None and (huni_maske is None or bool(huni_maske[b1_])):
            huni[k] = huni.get(k, 0) + 1

    def ardisik_son(m: np.ndarray, i: int) -> Optional[int]:
        """i'den başlayan art arda dokunuşun son barı; dokunuş veri sonuna dek sürerse None (bitişi bilinmiyor)."""
        if not D["birlestir"]:
            return i
        j = i
        while j + 1 < n and m[j + 1]:
            j += 1
        return None if j == n - 1 else j

    for b1 in np.flatnonzero(tepe):
        b1 = int(b1)
        if b1 < 1 or not icerde[b1 - 1]:
            continue
        say("aday", b1)
        r = int(R[b1 - 1])
        if b1 - r < S["en_az"] or not onk[r:b1 - S["en_az"] + 1].any():
            continue
        say("on_kosul", b1)
        bulundu = None
        for e in range(b1 - 1, r + S["en_az"] - 2, -1):                   # en geç biten (1'e en yakın), sonra en uzun SOBA
            ss = np.arange(r, e - S["en_az"] + 2)
            uz = e - ss + 1
            with np.errstate(invalid="ignore"):
                ok = onk[ss] & ((pbok[e + 1] - pbok[ss]) >= S["pb_pay"] * uz) & (gen[e] <= S["sikisma_oran"] * gmax[ss])
            if ok.any():
                bulundu = (int(ss[np.argmax(ok)]), e)
                break
            if huni is None and e <= b1 - A["b1_en_cok"]:                 # sayım yoksa (1) penceresinin dışına bakmaya gerek yok
                break
        if bulundu is None:
            continue
        say("soba", b1)
        s, e = bulundu
        if buyuk_dusus:                                                   # BT-2: büyük düşüş kapısı seçilmiş soba başı s'de (yalnız <= s)
            kp = bt_buyuk_dusus(H, C, s, zd)
            if not kp[3]:
                continue
            say("buyuk_dusus", b1)
        if b1 - e > A["b1_en_cok"]:
            continue
        say("b1", b1)
        b1s = ardisik_son(tepe, b1)
        if b1s is None:
            continue
        dip = float(L[s:e + 1].min()); b2 = None
        for j in range(b1s + 1, min(b1s + A["b2_en_cok"], n - 1) + 1):
            if alt2[j]:
                b2 = j
                break
        if b2 is None:
            continue
        b2s = ardisik_son(alt2, b2)
        if b2s is None:
            continue
        say("b2", b1)
        if bool((C[b1:b2s + 1] < dip).any()) != (dip_kip == "kirik"):     # dip korunmalı (kapanış; fitil serbest); 'kirik' kipinde tersi
            continue
        say("dip", b1)
        t = None
        if s_kalici == 1:
            for k in range(b2s + 1, min(b2s + A["t_en_cok"], n - 1) + 1):
                if C[k] > orta[k]:
                    t = k
                    break
        else:                                                             # BT-2 S-N: koşunun ilk barı >= b2s + 1, N'inci bar <= b2s + 15
            for k in range(b2s + s_kalici, min(b2s + A["t_en_cok"], n - 1) + 1):
                with np.errstate(invalid="ignore"):
                    if bool((C[k - s_kalici + 1:k + 1] > orta[k - s_kalici + 1:k + 1]).all()):
                        t = k
                        break
        if t is None:
            continue
        say("t", b1)
        do_ = bt_daralma_orani(gen, s, e, t) if bt2 else float("nan")
        if daralma_orani:                                                 # DEĞİŞİKLİK 1: DO <= 0,50 (nan sağlamaz)
            if not (np.isfinite(do_) and do_ <= BT2_AYAR["daralma_orani"]["esik"]):
                continue
            say("daralma", b1)
        out.append({"s": s, "e": e, "b1": b1, "b1s": int(b1s), "b2": b2, "b2s": int(b2s), "t": int(t), "dip": dip,
                    "dusus": float(C[s] / hmax[s] - 1.0), "soba_uz": int(e - s + 1), "sikisma": float(gen[e] / gmax[s]),
                    "pb_pay": float((pbok[e + 1] - pbok[s]) / (e - s + 1)), "b1_b2": int(b2 - b1), "e_b1": int(b1 - e), "b2_t": int(t - b2),
                    "b1_bar": int(b1s - b1 + 1), "b2_bar": int(b2s - b2 + 1)})
        if dip_kip == "kirik":
            out[-1]["dip_kirik"] = 1
        if bt2:
            t1 = next(k for k in range(b2s + 1, t + 1) if C[k] > orta[k])  # ilk orta üstü kapanış (<= t; yalnız geçmiş)
            kp = bt_buyuk_dusus(H, C, s, zd)
            out[-1].update({"t1": int(t1), "s_kalici": int(s_kalici), "buyuk_dusus": int(bool(buyuk_dusus)), "DO": do_,
                            "daralma_orani": int(bool(daralma_orani)),
                            "kapi_dd2": kp[0], "kapi_zirve_yas": kp[1], "kapi_r1y": kp[2]})
    return out


def bt_cakisma_ayikla(olay: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """t sırasıyla; [s, t] öncekiyle kesişen atılır (önce gelen tutulur)."""
    tut: List[Dict[str, Any]] = []; son_t = -1
    for o in sorted(olay, key=lambda o: (o["t"], o["s"])):
        if o["s"] > son_t:
            tut.append(o); son_t = o["t"]
    return tut


def bt_tespit(d: pd.DataFrame, zd: str, filtre: bool = True, kip: str = "yeni", huni: Optional[Dict[str, int]] = None,
              huni_maske: Optional[np.ndarray] = None, dip_kip: str = "korundu", s_kalici: int = 1,
              buyuk_dusus: bool = False, daralma_orani: bool = False) -> List[Dict[str, Any]]:
    """Bir seride olaylar. filtre=True: dönem, t sonrası >= 15 bar (yalnız SAYI), likidite, fiyat; sonra çakışma ayıklaması.
    dip_kip='kirik': dip kapısından geçemeyen, öteki bütün şartları sağlayan olaylar (AYRI liste; varsayılan davranış değişmez).
    BT-2: s_kalici (S'de art arda N kapanış), buyuk_dusus (soba başında büyük düşüş kapısı); kapı ham listede, süzgeçten ÖNCE (BT2 U1)."""
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    ham = bt_tespit_dizi(O, H, L, C, zd, kip=kip, huni=huni, huni_maske=huni_maske, dip_kip=dip_kip, s_kalici=s_kalici, buyuk_dusus=buyuk_dusus,
                         daralma_orani=daralma_orani)
    if not filtre:
        return bt_cakisma_ayikla(ham)
    A = BT_AYAR; Lq = A["likidite"]; n = len(d); tar = d.index
    deg = pd.Series(d["Deger"].to_numpy(float)).rolling(Lq["geri"]).mean().to_numpy()
    bas, son = pd.Timestamp(A["donem"]["bas"]), pd.Timestamp(A["donem"]["son"])
    kal = []
    for o in ham:
        t = o["t"]
        if not (bas <= tar[t] <= son):
            continue
        if n - 1 - t < A["sonra_en_az"]:                                  # yalnız indeks sayısı (fiyat okunmaz)
            continue
        if not (np.isfinite(deg[t]) and deg[t] >= Lq[zd] and C[t] >= Lq["fiyat_en_az"]):
            continue
        o = dict(o, deger20=float(deg[t]))
        kal.append(o)
    if huni is not None:
        huni["likidite"] = huni.get("likidite", 0) + len(kal)
    tut = bt_cakisma_ayikla(kal)
    if huni is not None:
        huni["cakismasiz"] = huni.get("cakismasiz", 0) + len(tut)
    return tut


# ================================================================ 3) TARAMA
def bt_tara(V: Optional[Dict[str, pd.DataFrame]] = None, ham: Optional[str] = None) -> Dict[str, Any]:
    t0 = time.time(); V = V or bt_veri(); ham = ham or BT_YOL["ham"]
    satir: List[Dict[str, Any]] = []; ist: Dict[str, Dict[str, int]] = {z: {"bar": 0, "onk_bar": 0, "ham_olay": 0, "ham_olay_donem": 0, "hisse": 0, "hata": 0,
                                                                          "eski_olay": 0, "eski_hisse": 0} for z in BT_ZD}
    huni: Dict[str, Dict[str, int]] = {z: {} for z in BT_ZD}
    bas, son = pd.Timestamp(BT_AYAR["donem"]["bas"]), pd.Timestamp(BT_AYAR["donem"]["son"])
    for i, (sem, d0) in enumerate(sorted(V.items())):
        for zd in BT_ZD:
            try:
                d = bt_seri(d0, zd)
                if len(d) < BT_AYAR["on_kosul"]["geri"][zd] + 40:
                    continue
                ist[zd]["hisse"] += 1
                tar = d.index; don = (tar >= bas) & (tar <= son)
                C = d.Close.to_numpy(float); H = d.High.to_numpy(float)
                hmax = pd.Series(H).rolling(BT_AYAR["on_kosul"]["geri"][zd]).max().shift(1).to_numpy()
                with np.errstate(invalid="ignore"):
                    onk = np.isfinite(hmax) & (C <= BT_AYAR["on_kosul"]["oran"] * hmax)
                ist[zd]["bar"] += int(don.sum()); ist[zd]["onk_bar"] += int((don & onk).sum())
                hamo = bt_tespit(d, zd, filtre=False)
                ist[zd]["ham_olay"] += len(hamo); ist[zd]["ham_olay_donem"] += sum(bool(bas <= tar[o["t"]] <= son) for o in hamo)
                eo = bt_tespit(d, zd, filtre=True, kip="eski")
                ist[zd]["eski_olay"] += len(eo); ist[zd]["eski_hisse"] += int(bool(eo))
                for o in bt_tespit(d, zd, filtre=True, huni=huni[zd], huni_maske=don):
                    r = {"zd": zd, "sembol": sem, **o}
                    for k in ("s", "e", "b1", "b2", "t"):
                        r[f"{k}_tarih"] = tar[o[k]]
                    satir.append(r)
            except Exception as ex:                                       # tek hisse hatası taramayı durdurmaz; sayılır ve loglanır
                ist[zd]["hata"] += 1
                btlog.warning("%s %s: %s", sem, zd, ex)
        if (i + 1) % 1000 == 0:
            btlog.info("tara: %d / %d hisse (%.0f sn)", i + 1, len(V), time.time() - t0)
    X = pd.DataFrame(satir)
    if not len(X):
        raise BTHata("tara: hiç olay yok")
    if (X.t_tarih > BT_KESIK).any():
        raise BTHata("tara: KESİK AŞIMI")
    X["yil"] = X.t_tarih.dt.year
    os.makedirs(ham, exist_ok=True)
    with open(os.path.join(ham, BT_DOSYA["olay"] + ".tmp"), "wb") as f:
        pickle.dump(X, f)
    os.replace(os.path.join(ham, BT_DOSYA["olay"] + ".tmp"), os.path.join(ham, BT_DOSYA["olay"]))
    say = bt_sayim(X)
    J = {"surum": BT_SURUM, "kod_sha": bt_kod_sha(), "ayar_sha": bt_ayar_sha(), "ist": ist, "sayim": say, "huni": huni, "olay_sha": bt_dosya_sha(os.path.join(ham, BT_DOSYA["olay"])),
         "sure_sn": round(time.time() - t0, 1)}
    bt_jyaz(os.path.join(ham, BT_DOSYA["tara"]), J)
    btlog.info("tara bitti: %s", {z: say[z]["olay"] for z in BT_ZD})
    return J


def bt_sayim(X: pd.DataFrame) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for zd in BT_ZD:
        g = X[X.zd == zd]
        out[zd] = {"olay": int(len(g)), "hisse": int(g.sembol.nunique()),
                   "yil": {int(y): {"olay": int(len(h)), "hisse": int(h.sembol.nunique())} for y, h in g.groupby("yil")},
                   "medyan": {k: float(g[k].median()) for k in ("dusus", "soba_uz", "sikisma", "b1_b2", "e_b1", "b2_t")} if len(g) else {}}
    return out


def bt_olay_oku(ham: Optional[str] = None) -> pd.DataFrame:
    yol = os.path.join(ham or BT_YOL["ham"], BT_DOSYA["olay"])
    if not os.path.exists(yol):
        raise BTHata(f"olay dosyası yok: {yol} (önce 'tara')")
    with open(yol, "rb") as f:
        return pickle.load(f)


# ================================================================ 4) SENTETİK
def _bt_bar(rng: np.random.Generator, c_onceki: float, c: float, oyn: float) -> Tuple[float, float, float, float]:
    """Kapanıştan mum: açılış önceki kapanışa yakın, fitiller oynaklıkla orantılı."""
    o = c_onceki * (1 + rng.normal(0, oyn * 0.3))
    h = max(o, c) * (1 + abs(rng.normal(0, oyn * 0.5)))
    l_ = min(o, c) * (1 - abs(rng.normal(0, oyn * 0.5)))
    return o, h, l_, c


class _BTSeri:
    """Nedensel üretici: her bar eklenirken o ana kadarki bant okunabilir (dokunuşu / üst bandı gömmek için)."""

    def __init__(self, rng: np.random.Generator):
        self.rng = rng; self.O: List[float] = []; self.H: List[float] = []; self.L: List[float] = []; self.C: List[float] = []

    def ekle(self, c: float, oyn: float, h: Optional[float] = None, l_: Optional[float] = None) -> None:
        cp = self.C[-1] if self.C else c
        o, hh, ll, c = _bt_bar(self.rng, cp, c, oyn)
        if h is not None:
            hh = max(hh, h, o, c)
        if l_ is not None:
            ll = min(ll, l_, o, c)
        self.O.append(o); self.H.append(hh); self.L.append(ll); self.C.append(c)

    def bant_simdi(self, c_aday: float) -> Tuple[float, float, float]:
        """c_aday bu barın kapanışı olsaydı bant (orta, üst, alt)."""
        w = np.array(self.C[-(BT_AYAR["bant"]["n"] - 1):] + [c_aday])
        m = w.mean(); sd = w.std(ddof=BT_AYAR["bant"]["ddof"])
        return m, m + 2 * sd, m - 2 * sd

    def df(self) -> pd.DataFrame:
        n = len(self.C); ix = pd.bdate_range("2010-01-04", periods=n)
        d = pd.DataFrame({"Open": self.O, "High": self.H, "Low": self.L, "Close": self.C, "Volume": 1e7}, index=ix)
        d["Deger"] = d.Close * d.Volume
        return d


def bt_sentetik_seri(tur: str, tohum: int, zd: str) -> Tuple[pd.DataFrame, Tuple[int, int]]:
    """tur: ARTI (tam dokunuş), ARTI_yakin (banda tam değmeyen dokunuş: %B 0,90-0,99 / 0,01-0,10), ARTI_cok (2-3 bar art arda dokunuş),
    EKSI_a (soba yok), EKSI_b (2 yok), EKSI_c (2'de dip kırık), EKSI_d (sıkışma yok).
    Döner: seri + kalıp penceresi (bas, son) indeksi (yakalama bu pencerede t ile sayılır). Bant nedensel okunur (üretici yalnız geçmişi görür)."""
    rng = np.random.default_rng(tohum); G = _BTSeri(rng); TL = BT_AYAR["dokunus"]["yeni"]
    on = BT_AYAR["on_kosul"]["geri"][zd] + 20
    dok = "yakin" if tur == "ARTI_yakin" else ("cok" if tur == "ARTI_cok" else "tam")
    c = 100.0
    # ön dönem: düşüş (100 -> ~45); EKSI_d'de sakin ve düzenli (sıkışma olmasın diye aynı eğim ve oynaklık soba boyunca sürer)
    # EKSI_d: eğilimin baskın olduğu düzgün iniş (gürültü çok küçük): bant genişliği sabit kalır, fiyat alt bandın hemen üstünde, fitiller kısa
    sakin = tur == "EKSI_d"
    oyn_on = 0.0005 if sakin else 0.025
    egim = np.log(0.30 if sakin else 0.45) / on
    for i in range(on):
        c *= np.exp(egim + rng.normal(0, oyn_on)); G.ekle(c, oyn_on)
    if not sakin:                                                         # sert düşüş bacağı (bant genişler)
        for i in range(12):
            c *= np.exp(np.log(0.65) / 12 + rng.normal(0, 0.02)); G.ekle(c, 0.02)
    bas = len(G.C)
    ns = int(rng.integers(10, 17)); soba_c = c
    for i in range(ns):                                                   # SOBA: dar mumlar, alt bandın biraz üstünde
        if sakin:
            c *= np.exp(egim + rng.normal(0, oyn_on)); G.ekle(c, oyn_on)
        else:
            c = soba_c * np.exp(rng.normal(0, 0.006))
            if tur == "EKSI_a" and i % 3 == 1:                            # soba yok: alt banda değen fitil (bant bu barın kapanışıyla)
                m, u, a = G.bant_simdi(c); G.ekle(c, 0.006, l_=a * 0.997)
            else:
                G.ekle(c, 0.006)
    dip = min(G.L[bas:])
    # (1) üst banda gidiş: 5 bar yükseliş; ilk 4 barda dokunuş yok (kapanış / fitil eşiğin altında), 5. bar dokunur
    for i in range(5):
        c *= np.exp(0.035 + rng.normal(0, 0.006)); m, u, a = G.bant_simdi(c); esik = u - TL["ust_tol"] * (u - a)
        if i < 4:
            c = min(c, esik * 0.985); G.ekle(c, 0.006); G.H[-1] = min(G.H[-1], max(esik * 0.995, G.O[-1], G.C[-1]))
            continue
        if dok == "yakin":
            c = min(c, esik * 0.99); m, u, a = G.bant_simdi(c)
            G.ekle(c, 0.006); G.H[-1] = max(G.O[-1], G.C[-1], a + rng.uniform(0.90, 0.99) * (u - a))
        else:
            G.ekle(c, 0.006, h=u * 1.003)
    if dok == "cok":
        for i in range(int(rng.integers(1, 3))):                          # 2-3 bar art arda üst dokunuş
            c *= np.exp(0.01 + rng.normal(0, 0.003)); m, u, a = G.bant_simdi(c); G.ekle(c, 0.006, h=u * 1.003)
    if tur == "EKSI_b":                                                    # (2) yok: alt banda dönmeden sakin yükseliş (Low'a göre %B hep > 0,12)
        for i in range(45):
            c *= np.exp(0.006 + rng.normal(0, 0.004)); m, u, a = G.bant_simdi(c); taban = a + 0.12 * (u - a)
            if c < taban * 1.01:
                c = taban * 1.01; m, u, a = G.bant_simdi(c); taban = a + 0.12 * (u - a)
            G.ekle(c, 0.004); G.L[-1] = max(G.L[-1], taban * 1.0005); G.O[-1] = max(G.O[-1], G.L[-1]); G.H[-1] = max(G.H[-1], G.O[-1], G.C[-1])
        son = len(G.C)
        for i in range(20):
            c *= np.exp(rng.normal(0, 0.01)); G.ekle(c, 0.01)
        return G.df(), (bas, son)
    if tur == "EKSI_c":                                                    # (2)'de dip kırık: 6 bar dokunuşsuz iniş, sonra soba dibinin altına kapanış
        adim = np.log(dip * 1.03 / c) / 6
        for i in range(6):
            c *= np.exp(adim + rng.normal(0, 0.003)); m, u, a = G.bant_simdi(c); taban = a + 0.12 * (u - a)
            c = max(c, taban * 1.01); G.ekle(c, 0.004); G.L[-1] = max(G.L[-1], taban * 1.0005); G.O[-1] = max(G.O[-1], G.L[-1])
            G.H[-1] = max(G.H[-1], G.O[-1], G.C[-1])
        c = dip * 0.92; m, u, a = G.bant_simdi(c); G.ekle(c, 0.006, l_=a * 0.995)
    else:
        # (2) geri çekilme: 12 bar (kapanış soba dibinin üstünde), sonra alt bant dokunuşu (tam / yakın / 2-3 bar)
        hedef = max(dip, soba_c * 0.99) * 1.04
        adim = np.log(hedef / c) / 12
        for i in range(12):
            c *= np.exp(adim + rng.normal(0, 0.004)); G.ekle(c, 0.006)
            G.L[-1] = max(G.L[-1], min(G.O[-1], G.C[-1]) * 0.996, dip * 1.001); G.L[-1] = min(G.L[-1], G.O[-1], G.C[-1])
        nd = int(rng.integers(2, 4)) if dok == "cok" else 1
        for i in range(nd):
            m, u, a = G.bant_simdi(c)
            if dok == "yakin":
                G.ekle(c, 0.004); G.L[-1] = min(G.O[-1], G.C[-1], a + rng.uniform(0.01, 0.10) * (u - a))
            else:
                G.ekle(c, 0.004, l_=a * 0.995)
    # (S) orta bandın üstüne: 10 bar yükseliş
    for i in range(10):
        c *= np.exp(0.02 + rng.normal(0, 0.005)); G.ekle(c, 0.008)
    son = len(G.C)
    for i in range(20):
        c *= np.exp(rng.normal(0, 0.01)); G.ekle(c, 0.01)
    return G.df(), (bas, son)


def bt_rw_seri(tohum: int, zd: str, oyn: float) -> Tuple[pd.DataFrame, Tuple[int, int]]:
    """EKSI_e: önce düşüş (ön koşul sağlansın), sonra sürüklenmesiz rastgele yürüyüş penceresi (gerçek hisse oynaklığıyla)."""
    rng = np.random.default_rng(tohum); G = _BTSeri(rng); c = 100.0
    on = BT_AYAR["on_kosul"]["geri"][zd] + 20
    for i in range(on):
        c *= np.exp(np.log(0.40) / on + rng.normal(0, oyn)); G.ekle(c, oyn)
    bas = len(G.C)
    for i in range(BT_AYAR["sentetik"]["rw_pencere"]):
        c *= np.exp(rng.normal(0, oyn)); G.ekle(c, oyn)
    son = len(G.C)
    for i in range(20):
        c *= np.exp(rng.normal(0, oyn)); G.ekle(c, oyn)
    return G.df(), (bas, son)


def bt_yakaladi(d: pd.DataFrame, zd: str, pencere: Tuple[int, int]) -> int:
    """Penceredeki (t, pencere içinde) olay sayısı (filtresiz tespit)."""
    return sum(pencere[0] <= o["t"] < pencere[1] for o in bt_tespit(d, zd, filtre=False))


def bt_oynaklik_dagilim(V: Dict[str, pd.DataFrame]) -> Dict[str, np.ndarray]:
    """Gerçek ABD oynaklığı: ön koşulu sağlayan (düşmüş) barlarda hisse başına log getiri sapması (günlük / haftalık)."""
    out: Dict[str, List[float]] = {z: [] for z in BT_ZD}
    for sem, d0 in V.items():
        for zd in BT_ZD:
            d = bt_seri(d0, zd)
            if len(d) < BT_AYAR["on_kosul"]["geri"][zd] + 40:
                continue
            C = d.Close.to_numpy(float); H = d.High.to_numpy(float)
            hmax = pd.Series(H).rolling(BT_AYAR["on_kosul"]["geri"][zd]).max().shift(1).to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                onk = np.isfinite(hmax) & (C <= 0.5 * hmax)
                r = np.diff(np.log(C))
            m = onk[1:]
            if m.sum() >= 40:
                out[zd].append(float(np.std(r[m])))
    return {z: np.array(v) for z, v in out.items()}


BT_SENT_TUR = ("ARTI", "ARTI_yakin", "ARTI_cok", "EKSI_a", "EKSI_b", "EKSI_c", "EKSI_d")


def bt_sentetik(V: Optional[Dict[str, pd.DataFrame]] = None, tara: Optional[Dict[str, Any]] = None, rw_sayi: Optional[int] = None) -> Dict[str, Any]:
    """Artı + dört eksi tür (her biri seri_sayi tohum) + rastgele yürüyüş (gerçek oynaklık); sıklık karşılaştırması tara sonucuyla."""
    A = BT_AYAR["sentetik"]; J: Dict[str, Any] = {"ayar": A, "tur": {}, "rw": {}}
    for zd in BT_ZD:
        for tur in BT_SENT_TUR:
            k = []
            for i in range(A["seri_sayi"]):
                d, p = bt_sentetik_seri(tur, A["tohum_bas"] + i, zd)
                k.append(bt_yakaladi(d, zd, p) > 0)
            J["tur"][f"{zd}|{tur}"] = {"n": len(k), "bulundu": int(sum(k)), "pay": float(np.mean(k))}
    if V is not None:
        OD = bt_oynaklik_dagilim(V)
        rng = np.random.default_rng(A["rw_tohum_bas"])
        for zd in BT_ZD:
            n = rw_sayi or A["rw_sayi"]; oy = rng.choice(OD[zd], n, replace=True); bulundu = 0; olay = 0; onk_bar = 0
            for i in range(n):
                d, p = bt_rw_seri(A["rw_tohum_bas"] + 1 + i, zd, float(oy[i]))
                o = [x for x in bt_tespit(d, zd, filtre=False) if p[0] <= x["t"] < p[1]]
                bulundu += bool(o); olay += len(o)
                C = d.Close.to_numpy(float); H = d.High.to_numpy(float)
                hmax = pd.Series(H).rolling(BT_AYAR["on_kosul"]["geri"][zd]).max().shift(1).to_numpy()
                onk_bar += int((C[p[0]:p[1]] <= 0.5 * hmax[p[0]:p[1]]).sum())
            J["rw"][zd] = {"n": n, "oyn_medyan": float(np.median(OD[zd])), "oyn_hisse": int(len(OD[zd])), "seri_pay": bulundu / n,
                           "olay": olay, "bar": n * A["rw_pencere"], "onk_bar": onk_bar,
                           "olay_bar": olay / (n * A["rw_pencere"]), "olay_onk_bar": olay / max(onk_bar, 1)}
    if tara is not None:
        J["gercek"] = {zd: {"olay_filtreli": tara["sayim"][zd]["olay"], "ham_olay_donem": tara["ist"][zd]["ham_olay_donem"],
                            "bar": tara["ist"][zd]["bar"], "onk_bar": tara["ist"][zd]["onk_bar"],
                            "olay_bar_filtreli": tara["sayim"][zd]["olay"] / max(tara["ist"][zd]["bar"], 1),
                            "ham_olay_onk_bar": tara["ist"][zd]["ham_olay_donem"] / max(tara["ist"][zd]["onk_bar"], 1)} for zd in BT_ZD}
    return J


def bt_sentetik_kos(ham: Optional[str] = None) -> Dict[str, Any]:
    ham = ham or BT_YOL["ham"]; V = bt_veri()
    yt = os.path.join(ham, BT_DOSYA["tara"])
    T = json.load(open(yt, encoding="utf-8")) if os.path.exists(yt) else None
    J = bt_sentetik(V, T)
    J.update({"kod_sha": bt_kod_sha(), "ayar_sha": bt_ayar_sha()})
    bt_jyaz(os.path.join(ham, BT_DOSYA["sentetik"]), J)
    return J


# ================================================================ 5) ÇİZİM
BT_RENK = {"yukari": "#26a69a", "asagi": "#ef5350", "bant": "#7e57c2", "soba": "#ffcc80", "isaret": "#d84315", "hacim": "#90a4ae"}


def bt_ciz(ax, axv, d: pd.DataFrame, t: int, w0: int, isaret: Dict[str, int], buyuk: bool = True) -> Dict[str, Any]:
    """d YALNIZ t'ye kadar (len(d) == t + 1, assert). Pencere [w0, t]; y ekseni son kapanışa göre yüzde; tarih / fiyat yazılmaz."""
    from matplotlib.patches import Rectangle
    if len(d) != t + 1:
        raise BTHata(f"geleceğe bakma kapısı: çizime {len(d)} bar geldi, t + 1 = {t + 1}")
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    B = bt_bant(C); ref = C[t]
    f = lambda x: (np.asarray(x, float) / ref - 1.0) * 100.0  # noqa: E731
    sl = slice(w0, t + 1); n = t + 1 - w0; x = np.arange(n)
    o, h, l_, c = f(O[sl]), f(H[sl]), f(L[sl]), f(C[sl])
    gen = 0.6
    for i in range(n):
        yuk = c[i] >= o[i]; rk = BT_RENK["yukari"] if yuk else BT_RENK["asagi"]
        ax.vlines(x[i], l_[i], h[i], color=rk, linewidth=1.0 if buyuk else 0.6, zorder=3)
        ax.add_patch(Rectangle((x[i] - gen / 2, min(o[i], c[i])), gen, max(abs(c[i] - o[i]), 1e-6), facecolor=rk, edgecolor=rk, zorder=4))
    ax.plot(x, f(B["ust"][sl]), color=BT_RENK["bant"], linewidth=1.4 if buyuk else 0.8)
    ax.plot(x, f(B["alt"][sl]), color=BT_RENK["bant"], linewidth=1.4 if buyuk else 0.8)
    ax.plot(x, f(B["orta"][sl]), color=BT_RENK["bant"], linewidth=1.1 if buyuk else 0.7, linestyle="--")
    lo, hi = float(np.min(l_)), float(np.max(h)); pay = (hi - lo) * 0.10 + 1.0
    ax.set_ylim(lo - pay, hi + pay); ax.set_xlim(-1, n + 0.5)
    fs = 22 if buyuk else 11
    s_, e_ = isaret["s"] - w0, isaret["e"] - w0
    ax.axvspan(s_ - 0.5, e_ + 0.5, color=BT_RENK["soba"], alpha=0.45, zorder=1)
    ax.text((s_ + e_) / 2, hi + pay * 0.55, "soba", ha="center", va="center", fontsize=fs * 0.8, color=BT_RENK["isaret"], weight="bold")
    for ad, k, yer in (("1", "b1", "ust"), ("2", "b2", "alt"), ("S", "t", "ust")):
        i = isaret[k] - w0
        y = h[i] + pay * 0.35 if yer == "ust" else l_[i] - pay * 0.35
        ax.text(i, y, ad, ha="center", va="bottom" if yer == "ust" else "top", fontsize=fs, color=BT_RENK["isaret"], weight="bold", zorder=6)
    ax.set_xticks([]); ax.yaxis.tick_right()
    ax.yaxis.set_major_formatter(__import__("matplotlib.ticker", fromlist=["FuncFormatter"]).FuncFormatter(lambda v, _: f"{v:+.0f}%"))
    ax.tick_params(axis="y", labelsize=12 if buyuk else 7)
    ax.grid(axis="y", alpha=0.25)
    if axv is not None:
        v = d["Volume"].to_numpy(float)[sl]
        axv.bar(x, v, width=0.7, color=[BT_RENK["yukari"] if c[i] >= o[i] else BT_RENK["asagi"] for i in range(n)], alpha=0.7)
        axv.set_xlim(-1, n + 0.5); axv.set_xticks([]); axv.set_yticks([])
        axv.text(0.01, 0.92, "hacim", transform=axv.transAxes, fontsize=11, va="top", color="#555")
    return {"bar": int(n), "son_index": int(t), "ilk_index": int(w0)}


def bt_sayfa(fig, d: pd.DataFrame, r: Dict[str, Any]) -> Dict[str, Any]:
    from matplotlib.patches import Rectangle
    t = int(r["t"]); dg = d.iloc[:t + 1]
    fig.text(0.05, 0.972, f"Sayfa {r['sayfa']}  —  {BT_ZD_AD[r['zd']]}", fontsize=20, weight="bold", va="top")
    fig.text(0.05, 0.935, "Mor çizgiler: Bollinger üst / alt bant, kesik: orta bant (20).   Turuncu zemin: soba.\n"
             "1: üst banda gidiş   2: alt banda dokunuş   S: orta bandın üstüne kapanış (son mum).\n"
             "Sağ eksen: son kapanışa göre yüzde. Sonrası gösterilmiyor.", fontsize=11, va="top", linespacing=1.5)
    ax = fig.add_axes([0.04, 0.33, 0.84, 0.52]); axv = fig.add_axes([0.04, 0.20, 0.84, 0.11])
    o = bt_ciz(ax, axv, dg, t, int(r["w0"]), r)
    axk = fig.add_axes([0.04, 0.03, 0.92, 0.12]); axk.axis("off")
    kutu = BT_AYAR["set"]["kutu"]; nk = len(kutu); bosluk = 0.035; gen = (1.0 - (nk - 1) * bosluk) / nk
    for i_, txt in enumerate(kutu):
        xx = i_ * (gen + bosluk)
        axk.add_patch(Rectangle((xx, 0.05), gen, 0.9, fill=False, linewidth=3, transform=axk.transAxes))
        axk.text(xx + gen / 2, 0.5, txt, ha="center", va="center", fontsize=21, transform=axk.transAxes)
    return o


BT_KAPAK = ("Cemal'in anlattığı kalıp (2 Aralık, aylık grafikte işaretlediğin):\n"
            "  (soba) Sürekli düşen hisse, Bollinger alt bandının birazcık üstünde,\n"
            "         banda değmeden (bant sıcak soba gibi) bekler; bant sıkışır.\n"
            "  (1)  Sıkışmayla fiyat üst banda gider.\n"
            "  (2)  Sonra alt banda dokunur.\n"
            "  (S)  Sonra üst bant ile orta arasında git-gel ile yükselir;\n"
            "       burada S, dokunuştan sonra orta bandın üstüne ilk kapanış.\n\n"
            "Her sayfada kodun bulduğu soba, 1, 2 ve S işaretli.\n"
            "Günlük ve haftalık mumlar karışık; hisse adı, tarih ve fiyat yok.\n"
            "Sağ eksen son kapanışa göre yüzde.\n\n"
            "SORU: Bu, senin anlattığın kalıp mı?\n"
            "Arada kalıp olmayan birkaç sayfa da var (işaretleri aynı biçimde).\n"
            "Sonrası gösterilmiyor.\n\n"
            "Her sayfada tek kutu işaretle:\n"
            "  ✓  kalıp bu      K  kısmen      ×  değil")


def bt_pdf(yol: str, sayfalar: List[Dict[str, Any]], seri: Callable[[str, str], pd.DataFrame]) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    boy = tuple(v / 72.0 for v in BT_AYAR["set"]["boy_pt"])
    try:
        with PdfPages(yol, metadata={"Title": "BT onay", "Author": None, "Creator": None, "Producer": None, "CreationDate": None, "ModDate": None}) as pdf:
            fig = plt.figure(figsize=boy)
            fig.text(0.06, 0.955, "BOLLINGER TOPARLANMA — ONAY SETİ", fontsize=18, weight="bold")
            fig.text(0.06, 0.91, BT_KAPAK, fontsize=13.5, va="top", linespacing=1.55)
            pdf.savefig(fig); plt.close(fig)
            for r in sorted(sayfalar, key=lambda r: r["sayfa"]):
                fig = plt.figure(figsize=boy); bt_sayfa(fig, seri(r["sembol"], r["zd"]), r); pdf.savefig(fig); plt.close(fig)
    except Exception:
        if os.path.exists(yol):
            os.remove(yol)
        raise
    return bt_dosya_sha(yol)


def bt_levha(klasor: str, sayfalar: List[Dict[str, Any]], seri: Callable[[str, str], pd.DataFrame]) -> List[str]:
    """Ana model için 2 levha (12'şer sayfa, 4 sütun): yalnız sayfa numarası ve zaman dilimi; tür yazmaz."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(klasor, exist_ok=True); out = []
    ss = sorted(sayfalar, key=lambda r: r["sayfa"])
    for k in range(2):
        fig, axs = plt.subplots(3, 4, figsize=(24, 17))
        for ax, r in zip(axs.ravel(), ss[k * 12:(k + 1) * 12]):
            d = seri(r["sembol"], r["zd"]).iloc[:int(r["t"]) + 1]
            bt_ciz(ax, None, d, int(r["t"]), int(r["w0"]), r, buyuk=False)
            ax.set_title(f"Sayfa {r['sayfa']} ({BT_ZD_AD[r['zd']]})", fontsize=13)
        fig.tight_layout()
        y = os.path.join(klasor, f"LEVHA_{k + 1}.png"); fig.savefig(y, dpi=70); plt.close(fig); out.append(y)
    return out


# ================================================================ 6) KÖR SET
def bt_sablon_sozcuk() -> set:
    """Sayfa / kapak sabit metnindeki sözcükler: bu adlı hisse seçilmez (PDF ad denetimi ayırt edemez)."""
    m = BT_KAPAK + " " + " ".join(BT_AYAR["set"]["kutu"]) + " Sayfa günlük mum haftalık mum hacim soba S 1 2 Mor çizgiler Bollinger üst alt bant kesik orta " \
        "Turuncu zemin üst banda gidiş alt banda dokunuş orta bandın üstüne kapanış son mum Sağ eksen son kapanışa göre yüzde Sonrası gösterilmiyor"
    return {w.upper() for w in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+", m)}


def bt_onk_lik(d: pd.DataFrame, zd: str, s: int, t: int) -> bool:
    """Ön koşul (s'de) + likidite ve fiyat (t'de)."""
    A = BT_AYAR; Lb = A["on_kosul"]["geri"][zd]
    if s < Lb or t >= len(d):
        return False
    H = d.High.to_numpy(float); C = d.Close.to_numpy(float)
    if not C[s] <= A["on_kosul"]["oran"] * H[s - Lb:s].max():
        return False
    deg = d["Deger"].to_numpy(float)[max(0, t - A["likidite"]["geri"] + 1):t + 1]
    return bool(len(deg) == A["likidite"]["geri"] and deg.mean() >= A["likidite"][zd] and C[t] >= A["likidite"]["fiyat_en_az"])


def bt_sec(X: pd.DataFrame, V: Dict[str, pd.DataFrame], tohum: Optional[int] = None) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Olay sayfaları (hisse başına en çok 1, DGXX / QMLS ve şablon sözcüğü adlar hariç) + kontrol sayfaları (aynı geometri, kalıp yok)."""
    S = BT_AYAR["set"]; rng = np.random.default_rng(S["tohum"] if tohum is None else tohum)
    yasak = set(S["haric"]) | bt_sablon_sozcuk(); kul: set = set(); sec: List[Dict[str, Any]] = []
    bas, son = pd.Timestamp(BT_AYAR["donem"]["bas"]), pd.Timestamp(BT_AYAR["donem"]["son"])
    for zd in BT_ZD:
        g = X[(X.zd == zd) & ~X.sembol.str.upper().isin(yasak)].reset_index(drop=True)
        k = 0
        for i in rng.permutation(len(g)):
            r = g.iloc[int(i)]
            if r.sembol in kul:
                continue
            kul.add(r.sembol); k += 1
            sec.append({"tur": "OLAY", "zd": zd, "sembol": r.sembol, **{c: int(r[c]) for c in ("s", "e", "b1", "b2", "t")},
                        "w0": int(r.s) - S["once_bar"]})
            if k >= S["olay"][zd]:
                break
        if k < S["olay"][zd]:
            raise BTHata(f"set: {zd} olay yetersiz ({k})")
    semler = sorted(s for s in V if s.upper() not in yasak)
    for zd in BT_ZD:
        g = X[X.zd == zd].reset_index(drop=True); k = 0; deneme = 0
        while k < S["kontrol"][zd]:
            deneme += 1
            if deneme > 20000:
                raise BTHata(f"set: {zd} kontrol bulunamadı")
            sem = semler[int(rng.integers(len(semler)))]
            if sem in kul:
                continue
            d = bt_seri(V[sem], zd); tar = d.index
            uygun = np.flatnonzero((tar >= bas) & (tar <= son))
            uygun = uygun[uygun <= len(d) - 1 - BT_AYAR["sonra_en_az"]]
            if not len(uygun):
                continue
            t = int(uygun[int(rng.integers(len(uygun)))])
            ge = g.iloc[int(rng.integers(len(g)))]                       # geometri: gerçek bir olayın aralıkları
            s = t - int(ge.t - ge.s); e = s + int(ge.e - ge.s); b1 = s + int(ge.b1 - ge.s); b2 = s + int(ge.b2 - ge.s)
            w0 = s - S["once_bar"]
            if w0 < 0 or not bt_onk_lik(d, zd, s, t):
                continue
            ham = bt_tespit(d.iloc[:t + 1], zd, filtre=False)               # yalnız t'ye kadar; kalıp penceresinde olay olmamalı
            if any(o["t"] >= w0 and o["s"] <= t for o in ham):
                continue
            kul.add(sem); k += 1
            sec.append({"tur": "KONTROL", "zd": zd, "sembol": sem, "s": s, "e": e, "b1": b1, "b2": b2, "t": t, "w0": w0,
                        "geometri_kaynak": {"sembol": ge.sembol, "t_tarih": str(pd.Timestamp(ge.t_tarih).date())}})
    sira = rng.permutation(len(sec))
    for k, i in enumerate(sira):
        sec[int(i)]["sayfa"] = k + 1
    sec.sort(key=lambda r: r["sayfa"])
    return sec, {"tur": {t_: sum(r["tur"] == t_ for r in sec) for t_ in ("OLAY", "KONTROL")}, "toplam": len(sec)}


def bt_pdf_metin(yol: str, sayfa: Optional[int] = None) -> str:
    arg = ["pdftotext", "-layout"] + (["-f", str(sayfa), "-l", str(sayfa)] if sayfa else []) + [yol, "-"]
    r = subprocess.run(arg, capture_output=True, text=True)
    if r.returncode != 0:
        raise BTHata(f"pdftotext: {r.stderr[:200]}")
    return r.stdout


def bt_pdf_denetim(yol: str, semboller: List[str], beklenen_sayfa: int = 25) -> Dict[str, Any]:
    """Sayfa sayısı; her sayfada sembol adı, tarih, KONTROL / OLAY / rastgele yok (DUR)."""
    r = subprocess.run(["pdfinfo", yol], capture_output=True, text=True)
    m = re.search(r"Pages:\s+(\d+)", r.stdout)
    ns = int(m.group(1)) if m else -1
    if ns != beklenen_sayfa:
        raise BTHata(f"PDF sayfa sayısı {ns} != {beklenen_sayfa}")
    bul = []
    for p in range(1, ns + 1):
        t = bt_pdf_metin(yol, p); ust = t.upper()
        for sem in set(semboller):
            if re.search(r"(?<![A-Z0-9])" + re.escape(sem.upper()) + r"(?![A-Z0-9])", ust):
                bul.append(f"s{p}:hisse:{sem}")
        for y in BT_YASAK_SOZ:
            if re.search(r"(?<![A-ZÇĞİÖŞÜ0-9])" + y + r"(?![A-ZÇĞİÖŞÜ0-9])", ust.replace("İ", "I")):
                bul.append(f"s{p}:soz:{y}")
        if re.search(r"\b(19|20)\d{2}[-./]\d{1,2}", t) or re.search(r"\b\d{1,2}[./]\d{1,2}[./](19|20)?\d{2}\b", t) or re.search(r"\b20[12]\d\b", t):
            bul.append(f"s{p}:tarih")
    if bul:
        raise BTHata(f"PDF metninde yasak bilgi: {bul[:10]}")
    return {"sayfa": ns, "temiz": True}


def bt_set(cikti: Optional[str] = None, ham: Optional[str] = None, levha: Optional[str] = None) -> Dict[str, Any]:
    cikti = cikti or BT_YOL["cikti"]; X = bt_olay_oku(ham); V = bt_veri()
    sec, say = bt_sec(X, V)
    onbellek: Dict[Tuple[str, str], pd.DataFrame] = {}

    def seri(sem: str, zd: str) -> pd.DataFrame:
        if (sem, zd) not in onbellek:
            onbellek[(sem, zd)] = bt_seri(V[sem], zd)
        return onbellek[(sem, zd)]

    for r in sec:                                                          # olay sayfaları: tespit yeniden üretilir (t'ye kadar kesik seriyle)
        d = seri(r["sembol"], r["zd"])
        if r["tur"] == "OLAY":
            o = [x for x in bt_tespit(d.iloc[:r["t"] + 1], r["zd"], filtre=False) if x["t"] == r["t"]]
            if not o or any(o[0][k] != r[k] for k in ("s", "e", "b1", "b2")):
                raise BTHata(f"set: olay t'ye kadar kesik seride yeniden üretilmedi ({r['sembol']} {r['zd']})")
        for k in ("w0", "s", "e", "b1", "b2", "t"):
            r[f"{k}_tarih"] = str(d.index[r[k]].date())
    yol = os.path.join(cikti, BT_DOSYA["pdf"]); os.makedirs(cikti, exist_ok=True)
    sha = bt_pdf(yol, sec, seri)
    den = bt_pdf_denetim(yol, [r["sembol"] for r in sec] + list(BT_AYAR["set"]["haric"]), 1 + len(sec))
    lev = bt_levha(levha or BT_YOL["levha"], sec, seri)
    K = {"surum": BT_SURUM, "uyari": "MÜHÜRLÜ: Cemal'in işaretleri gelmeden açılmaz.", "tohum": BT_AYAR["set"]["tohum"], "kod_sha": bt_kod_sha(),
         "ayar_sha": bt_ayar_sha(), "pdf": BT_DOSYA["pdf"], "pdf_sha256": sha, "sayim": say,
         "sayfa": {str(r["sayfa"]): {k: v for k, v in r.items() if k != "sayfa"} for r in sec}}
    bt_jyaz(os.path.join(cikti, BT_DOSYA["anahtar"]), K)
    return {"pdf_sha256": sha, "denetim": den, "levha": lev, "sayfa": len(sec), "anahtar_sha256": bt_dosya_sha(os.path.join(cikti, BT_DOSYA["anahtar"]))}


# ================================================================ 7) RAPOR
BT_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("UYGULANMAZ", "getiri / eş karşılaştırması yok (yalnız tespit); dedektörün ayırt etmesi sentetik eksi türleri ve rastgele yürüyüş sıklığıyla sınandı"),
    "K2": ("EVET", "bant nedensel (rolling, bar i yalnız <= i); olay kararı t'ye kadar; set sayfası d.iloc[:t+1] (assert); test: t sonrası barlar değişince tespit ve sayfa pikselleri aynı; olay sayfaları t'ye kadar kesik seride yeniden üretildi"),
    "K3": ("EVET", "H > L, Volume > 0, L > 0 olmayan bar atıldı (bt_veri); haftalık boş hafta atıldı"),
    "K4": ("EVET", "hisse başına [soba başı, t] çakışmaz (önce gelen); set: hisse başına en çok 1 sayfa"),
    "K5": ("UYGULANMAZ", "giriş / getiri yok"),
    "K6": ("EVET", "ABD tek kip (MUM_IZI açık kopya, USD, Kur=1); likidite Close x Volume x Kur; haftalık değer günlük değer toplamı"),
    "K7": ("EVET", "evren bugün işlem gören ABD hisseleri: batanlar yok; yalnız tespit işi, sonuç yönü yorumlanmaz (raporda yazılı)"),
    "K8": ("EVET", "sentetik her tür >= 30 seri (40); kör set 24 sayfa; olay sayısı yıl yıl"),
    "K9": ("EVET", "iş tanımı (eşikler) koddan ve taramadan önce commit; BT_AYAR sabit, sha raporda"),
    "K10": ("UYGULANMAZ", "metin ayrıştırma yok"),
    "K11": ("EVET", "olay sayfaları kesik seriyle yeniden üretildi (bt_set); sayım tablosu olay dosyasından yeniden üretim testte"),
    "K12": ("EVET", "'kalıp' hükmü yok; 'dedektörün bulduğu bölgeler' (Cemal onayı bekliyor)"),
    "K13": ("EVET", "çakışma kapısı (_cakisma_kontrol_bt); yasak dosyalara dokunulmadı; yalnız kendi dosyaları adıyla commit; bt_yaz sızıntı taraması; kod değişirse çalışma zamanını yeniden başlat"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil"),
}


BT_RAPOR_NOT = """## 5. Uygularken yorumlar / belirsizlikler
1. Bollinger sapması nüfus sapması (ddof = 0); bant nedensel (bar i yalnız i-19..i).
2. SOBA seçimi: (1)'e en yakın biten (en geç e; b1-10..b1-1), sonra en uzun (en erken s) geçerli aralık. Soba barlarında Low > alt bant (toleranssız) ve (1) henüz gelmemiş (High'a göre %B < 0,90).
3. Ön koşul tam 250 / 104 barlık geçmiş ister: veri 2015 başında başladığı için günlük olaylar 2016'dan, haftalık olaylar 2017'den başlar.
4. Dip şartı (iş tanımı lafzı) yalnız b1..b2s kapanışlarına bakar; b2s ile S arasında kapanış dibin altına inse de olay sayılır.
5. Art arda dokunuş verinin son barına kadar sürüyorsa bitişi bilinmez: olay yok.
6. Likidite: t dahil son 20 barın ortalama Close x Volume değeri; haftalıkta haftanın günlük değerlerinin toplamı.
7. Çakışma ayıklaması filtrelerden (dönem, likidite, fiyat, t sonrası 15 bar) SONRA: likiditesiz bir olay sonrakini engellemez.
8. Kontrol sayfaları: iş tanımı 'pencerenin ortasına yakın rastgele üç bar' diyor; ama olay sayfalarında S hep son mum olduğundan ortadaki bir S kontrolü ele verirdi. Uygulanan: rastgele seçilen gerçek bir olayın aralıkları (soba uzunluğu, soba sonu -> 1, 1 -> 2, 2 -> S) rastgele bir t'ye kondu, S son mumda; t'de ön koşul ve likidite sağlanmış; t'ye kadar kesik seride pencereyle kesişen ham olay yok.
9. Kör sette DGXX, QMLS ve sayfa / kapak metnindeki bir sözcükle aynı adlı semboller (ör. 'S', 'K') seçilmez (PDF ad denetimi bunları ayırt edemez).
10. Rastgele yürüyüş: önce yaklaşık %60 düşüş (ön koşul sağlansın), sonra 120 barlık sürüklenmesiz yürüyüş penceresi; oynaklık gerçek ABD düşmüş hisselerinin dağılımından. Sıklık 'ön koşullu bar başına olay' ile karşılaştırılır; tablonun son iki sütunu (filtreli gerçek / bütün barlar) bilgi içindir, karşılaştırılabilir değildir.
11. Huni kapıları b1 tarihine göre dönem içi sayılır; likidite kapısından sonrası t tarihine göre.

## 6. Ana model gözü için bilgi (hüküm değil)
- Soba tanımında 'yatay bekleme' ya da 'dipte olma' şartı yok: alt yarıda banda değmeden inen bir düşüş bacağı da soba sayılabiliyor; ön koşul yalnız 250 / 104 bar zirvesine göre olduğundan yerel bir rallinin tepesinden başlayan aralık da geçebiliyor (levhada en az bir örnek var). Sayım: soba dibi, sobadan önceki 60 barın en düşük Low'unun 1,3 katından yüksek olan olay payı günlük %11,8, haftalık %30,2.
- Gerçek / rastgele sıklık oranı günlükte 1,05, haftalıkta 0,63: tanım, gerçek hisselere özgü bir davranıştan çok Bollinger bandının mekanik davranışını (sıkışma -> bant kenarına gidiş -> geri dönüş) yakalıyor; rastgele yürüyüşte de aynı sıklıkta çıkıyor.

## 7. HATA
- H1 (kendi hatam, düzeltildi): sentetik 'eksi a' üreticisinde dokunuş bandı bar eklendikten sonra hesaplandı (kapanış pencereye iki kez girdi), fitil banda değmedi; eksi a 32 / 40 'kabul' çıktı. Hata üreticideydi, dedektörde değil; bant bar eklenmeden önce hesaplanacak biçimde düzeltildi -> 0 / 40.
- H2 (kendi hatam, düzeltildi): 'eksi d' ilk üreticisi (gürültülü sakin iniş) 'sıkışma yok'u garanti etmiyordu: gürültü genişliği 0,31-0,68 oranına düşürdü, bulunan 8 / 40 olay gerçek sıkışmaydı. Üretici, eğilimi baskın ve gürültüsü çok küçük düzgün inişe çevrildi (genişlik oranı >= 0,85 ve dokunuş yok; testte denetleniyor) -> 0 / 40. Dedektör eşikleri değişmedi.
- H3 (kendi hatam, düzeltildi): kapakta hisse adı (Cemal'in örneği) yazıyordu; PDF denetimi yakaladı, set durdu; kapak 'aylık grafikte işaretlediğin' diye değişti.
- H4 (iş tanımı kurgusu): kontrol sayfasında 'ortaya yakın rastgele üç bar' kuralı, olay sayfalarında S'nin hep son mum olmasıyla çelişiyor (kontrol ele verirdi). Uygulanan çözüm madde 5.8'de.
- H5 (iş tanımı kurgusu): soba tanımında yataylık / dip konumu şartı yok (madde 6); Cemal'in 'çöl dipte, tepede sıkışma dağıtımdır' tanımıyla çelişen bölgeler geçebilir. Tanım sabit olduğu için değiştirilmedi.
- H6 (iş tanımı kurgusu): eksi e eşiği (kabul <= %10) seri / pencere uzunluğuna bağlı, iş tanımı pencere vermiyor; 120 bar seçildi. Karar pencereden bağımsız okunmalı: bar başına sıklık oranı ~1 (madde 3).
- H7 (iş tanımı kurgusu): dip şartı b2s'de bitiyor; S'den önce dip kırılabilir (lafız uygulandı, madde 5.4).
"""


def bt_rapor(cikti: Optional[str] = None, ham: Optional[str] = None, ek: str = BT_RAPOR_NOT) -> str:
    cikti = cikti or BT_YOL["cikti"]; ham = ham or BT_YOL["ham"]
    T = json.load(open(os.path.join(ham, BT_DOSYA["tara"]), encoding="utf-8"))
    SJ = json.load(open(os.path.join(ham, BT_DOSYA["sentetik"]), encoding="utf-8"))
    yuz = lambda x: f"%{100 * x:.1f}".replace(".", ",")  # noqa: E731
    L_ = ["# BOLLINGER TOPARLANMA — TESPİT RAPORU (2 Aralık 2026)", "",
          "DEDEKTÖRÜN BULDUĞU BÖLGELER (Cemal'in görsel onayı bekliyor; kalıp hükmü değil; getiri / sonrası hesaplanmadı).", "",
          "TANIM DEĞİŞİKLİĞİ 1 (Cemal, 2 Ara; iş sürerken): (1) dokunuşu High'a göre %B >= 0,90, (2) dokunuşu Low'a göre %B <= 0,10; art arda dokunan barlar "
          "tek dokunuş (b1..b1s, b2..b2s); (2) araması b1s'den, (3) araması b2s'den sayılır. Soba barlarında Low > alt bant (toleranssız) değişmedi. "
          "Bütün sayımlar, sentetik ve kör set yeni tanımla; eski tanım yalnız sayı olarak (1b).", "",
          f"Kod sha: {T['kod_sha'][:12]} (tarama) / ayar sha: {T['ayar_sha'][:12]}; olay dosyası sha: {T['olay_sha'][:12]}", "",
          "## 1. Olay sayıları (ABD, t 2016-01-01 .. 2022-12-31; filtreli: likidite, fiyat >= 1, t sonrası >= 15 bar, çakışmasız)", ""]
    for zd in BT_ZD:
        s = T["sayim"][zd]
        L_ += [f"**{BT_ZD_AD[zd]}**: {s['olay']} olay, {s['hisse']} hisse (taranan hisse {T['ist'][zd]['hisse']}; filtresiz ham olay, dönem içi {T['ist'][zd]['ham_olay_donem']})", "",
               "| yıl | olay | hisse |", "|---|---|---|"]
        L_ += [f"| {y} | {v['olay']} | {v['hisse']} |" for y, v in s["yil"].items()]
        L_ += ["", "Medyan ölçüler: " + ", ".join(f"{k} {v:.2f}" for k, v in s["medyan"].items()), ""]
    H_ = T.get("huni", {})
    if H_:
        ad_h = [("aday", "aday (1)-dokunuşu, önceki bar dokunuşsuz; b1 dönem içi"), ("on_kosul", "ön koşul (>= 8 barlık dokunuşsuz koşu + %50 düşüş)"),
                ("soba", "soba (%B payı + sıkışma)"), ("b1", "(1) soba bitiminden <= 10 barda"), ("b2", "(2) b1s'den <= 30 barda alt dokunuş"),
                ("dip", "dip korundu (b1..b2s kapanış >= soba dibi)"), ("t", "(3) b2s'den <= 15 barda orta üstü kapanış"),
                ("likidite", "likidite + fiyat >= 1 + t dönem içi + t sonrası >= 15 bar"), ("cakismasiz", "çakışmasız (son olay sayısı)")]
        L_ += ["## 1b. Huni (TANIM DEĞİŞİKLİĞİ 1 ile; her kapıdan sonra kalan aday)", "", "| kapı | günlük | haftalık |", "|---|---|---|"]
        L_ += [f"| {a} | {H_['gunluk'].get(k, 0)} | {H_['haftalik'].get(k, 0)} |" for k, a in ad_h]
        L_ += ["", "Eski tanımla (tam dokunuş: High >= üst, Low <= alt; art arda dokunuş birleştirilmez) olay sayısı (yalnız sayı): "
               + "; ".join(f"{BT_ZD_AD[z]} {T['ist'][z]['eski_olay']} olay / {T['ist'][z]['eski_hisse']} hisse" for z in BT_ZD), ""]
    L_ += ["## 2. Sentetik sınama (eşikler önceden: artı yakalama >= %80; eksi kabul <= %10; her tür 40 seri)", "", "| zaman dilimi | tür | bulundu / n | pay | şart | sonuç |",
           "|---|---|---|---|---|---|"]
    ad = {"ARTI": "artı (kalıp gömülü, tam dokunuş)", "ARTI_yakin": "artı: yakın dokunuş (%B 0,90-0,99 / 0,01-0,10)", "ARTI_cok": "artı: 2-3 bar art arda dokunuş", "EKSI_a": "eksi a: soba yok (alt banda dokunuyor)", "EKSI_b": "eksi b: (2) yok", "EKSI_c": "eksi c: (2)'de dip kırık",
          "EKSI_d": "eksi d: sıkışma yok"}
    for k, v in SJ["tur"].items():
        zd, tur = k.split("|"); art = tur.startswith("ARTI")
        ok = v["pay"] >= SJ["ayar"]["artı_esik"] if art else v["pay"] <= SJ["ayar"]["eksi_esik"]
        L_.append(f"| {BT_ZD_AD[zd]} | {ad[tur]} | {v['bulundu']} / {v['n']} | {yuz(v['pay'])} | {'>= %80' if art else '<= %10'} | {'GEÇTİ' if ok else 'KALDI'} |")
    for zd, v in SJ.get("rw", {}).items():
        ok = v["seri_pay"] <= SJ["ayar"]["eksi_esik"]
        L_.append(f"| {BT_ZD_AD[zd]} | eksi e: rastgele yürüyüş ({SJ['ayar']['rw_pencere']} bar pencere, gerçek oynaklık) | {round(v['seri_pay'] * v['n'])} / {v['n']} | "
                  f"{yuz(v['seri_pay'])} | <= %10 | {'GEÇTİ' if ok else 'KALDI'} |")
    L_ += ["", "## 3. Rastgele yürüyüş sıklığı - gerçek sıklık (bar başına olay)", "",
           "| zaman dilimi | gerçek: filtresiz olay / ön koşullu bar | rastgele: olay / ön koşullu bar | oran (gerçek / rastgele) | gerçek: filtreli olay / bar | rastgele: olay / bar |",
           "|---|---|---|---|---|---|"]
    yorum: List[str] = []
    for zd in BT_ZD:
        g = SJ.get("gercek", {}).get(zd); r = SJ.get("rw", {}).get(zd)
        if not g or not r:
            continue
        oran = g["ham_olay_onk_bar"] / r["olay_onk_bar"] if r["olay_onk_bar"] else float("inf")
        L_.append(f"| {BT_ZD_AD[zd]} | {g['ham_olay_onk_bar'] * 1000:.2f} / 1000 ({g['ham_olay_donem']} / {g['onk_bar']}) | {r['olay_onk_bar'] * 1000:.2f} / 1000 ({r['olay']} / {r['onk_bar']}) | "
                  f"{oran:.2f} | {g['olay_bar_filtreli'] * 1000:.2f} / 1000 | {r['olay_bar'] * 1000:.2f} / 1000 |")
        yorum.append(f"{BT_ZD_AD[zd]}: gerçek / rastgele = {oran:.2f}" + (" -> DEDEKTÖR AYIRT ETMİYOR (rastgele yürüyüşte gerçektekine yakın ya da daha sık)" if oran < 1.5 else ""))
    L_ += [""] + [f"- {y}" for y in yorum]
    L_ += ["", f"Rastgele yürüyüş oynaklığı: ön koşullu (düşmüş) barlarda hisse başına log getiri sapmasının dağılımından çekildi (medyan günlük "
           f"{SJ['rw']['gunluk']['oyn_medyan']:.4f}, haftalık {SJ['rw']['haftalik']['oyn_medyan']:.4f})." if SJ.get("rw") else "", ""]
    L_ += ["## 4. KONTROL LİSTESİ", "", "| madde | durum | kanıt |", "|---|---|---|"]
    L_ += [f"| {k} | {v[0]} | {v[1]} |" for k, v in BT_KONTROL.items()]
    L_ += ["", ek]
    metin = "\n".join(L_) + "\n"
    bt_yaz(os.path.join(cikti, BT_DOSYA["rapor"]), metin)
    return metin


def bt_sha_simdi() -> Dict[str, str]:
    return {"BT_KOD_SHA": bt_kod_sha(), "BT_AYAR_SHA": bt_ayar_sha()}


def _cakisma_kontrol_bt(_once=_CK_ONCE_BT, _dosya="BOLLINGER_TOPARLANMA.py"):
    g = globals(); ezilen = []
    for k, v in _once.items():
        if k.startswith("__") or k in ("_CK_ONCE_BT",):
            continue
        if k in g and id(g[k]) != v and not k.startswith("_"):
            ezilen.append(k)
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bt()


def _bt_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="BOLLINGER_TOPARLANMA")
    ap.add_argument("komut", choices=["tara", "sentetik", "set", "rapor", "sha"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "tara":
            J = bt_tara(); print(json.dumps(_bt_json({"ist": J["ist"], "sayim": J["sayim"]}), ensure_ascii=False, indent=1))
        elif a.komut == "sentetik":
            J = bt_sentetik_kos(); print(json.dumps(_bt_json({k: J[k] for k in ("tur", "rw", "gercek") if k in J}), ensure_ascii=False, indent=1))
        elif a.komut == "set":
            print(json.dumps(_bt_json(bt_set()), ensure_ascii=False, indent=1))
        elif a.komut == "rapor":
            print(bt_rapor())
        elif a.komut == "sha":
            print(json.dumps(bt_sha_simdi(), indent=1))
    except BTHata as ex:
        btlog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_bt_ana())
