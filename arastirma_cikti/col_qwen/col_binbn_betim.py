# -*- coding: utf-8 -*-
"""
col_binbn_betim — BINBN ÇÖL BÖLGESİ: dış model (Qwen) veri dosyası + ek özellik BETİMLEMESİ (G1-G18, T1-T4).
Cemal'in kendi örneği: BINBN günlük, şerit 2024-12-17 .. 2025-01-22 (ikisi dahil). Betimleme / aday taraması: karar, iz iddiası, sonrası getirisi YOK.
Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol; sınav dosyasının adı bu kaynakta geçmez). Ağ yok. Bölgeden SONRAKİ bar okunmaz / yazılmaz
(veri kaynağı bölgenin son gününde kesilir).

Komutlar:
  python col_binbn_betim.py veri <cikti_dizini>   V_BIST.pkl -> BINBN gerçek (işlem gören) fiyat: çarpan iki ekran mumundan, her barda 0,05 TL
                                                    ızgarası sınaması; <cikti_dizini>/QWEN_BOLGE_VERI.txt (kimliksiz) + QWEN_BOLGE_ANAHTAR.json.
                                                    Çıktı dizini REPO DIŞINDA olmalı (repo içine yazmaz).
  python col_binbn_betim.py ozsinama               yalnız yapay veri (G tanımları elle / bağımsız döngüyle, geleceğe bakma, çarpan ve kırılma, kimlik
                                                    tarayıcısı, hisse gruplu karıştırma, AUC, ADAY ve kopya kuralı)
  python col_binbn_betim.py kos                    ön kapı (IZ_KARNE kontrol kapısı, ön kayıt commit'li, kod / veri / paket sha) + BINBN G / T / F +
                                                    paket karşılaştırması; COL_BINBN_BETIM_SONUC.json ve COL_BINBN_BETIM_RAPOR.md (ham fiyat satırı yok)
Kod değiştiyse çalışma zamanını yeniden başlat (Colab exec önbelleği).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import logging
import math
import os
import pickle
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_BB = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1     # noqa: E402  (dizi, _gec, _kapi_yol, _sha, _git, _f, QK_*; değiştirilmez)
import col_qwen_kesif2 as K2    # noqa: E402  (sozde_uzunluk; değiştirilmez)
import col_qwen_kesif3 as K3    # noqa: E402  (hata sınıfı)
import col_qwen_kesif4 as K4    # noqa: E402  (r1_sozde_denetim; hata sınıfı)
import col_kural_a1 as A1       # noqa: E402  (pencere, ozellik F1-F17, veri_yukle, auc; değiştirilmez)

bblog = logging.getLogger("col.col_binbn_betim")
if not bblog.handlers:
    _ha = logging.StreamHandler(sys.stderr)
    _ha.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_binbn_betim: %(message)s", "%H:%M:%S"))
    bblog.addHandler(_ha)
    bblog.setLevel(logging.INFO)
    bblog.propagate = False


class BBHata(RuntimeError):
    """Durdurucu hata (kapı / veri / çarpan / kimlik / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
BB_YOL = {
    "veri": "/tmp/veri/V_BIST.pkl",
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_BINBN_BETIM_ON_KAYIT.md"),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_BINBN_BETIM_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_BINBN_BETIM_RAPOR.md"),
    "a1_kod": os.path.abspath(A1.__file__),
}
BB_SHA = {"veri": "bbd09faa33fc5d1350c72fdfd038962e8079f950b5ae6eddc19c1efa881b1f51",
          "a1_kod": "abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40"}
BB_SEMBOL = "BINBN"
BB_BOLGE = ("2024-12-17", "2025-01-22")                       # Cemal: şeridin ilk ve son mumu (ikisi dahil); veri bu günde KESİLİR
# Cemal'in ekranından iki gerçek (işlem gören) mum: O, H, L, C, V
BB_EKRAN = {"2024-12-17": (92.75, 99.35, 92.55, 94.55, 4.27e6),
            "2025-01-22": (92.95, 98.85, 92.85, 95.10, 2.98e6)}
BB_ADIM = 0.05                                                 # bölge fiyat bandının (50-100 TL) BIST fiyat adımı
BB_ADIM_DENE = (0.05, 0.01, 0.02, 0.10)
BB_IZGARA_TOL = 1e-3                                           # TL; ızgaraya uzaklık bundan büyükse bar doğrulanamaz
BB_EKRAN_TOL = {"fiyat": 0.005, "hacim": 0.01}                 # ekran mumu: fiyat 0,005 TL içinde birebir; hacim %1 içinde
# BIST pay fiyat adımı bantları (bilgi: her bar kendi bandının adımında mı)
BB_BIST_BANT = [(0.0, 20.0, 0.01), (20.0, 50.0, 0.02), (50.0, 100.0, 0.05), (100.0, 250.0, 0.10), (250.0, 500.0, 0.25),
                (500.0, 1000.0, 0.50), (1000.0, 2500.0, 1.00), (2500.0, math.inf, 2.50)]

BB_G = ["G1_taban_temas", "G2_taban_seri", "G3_kapanis_duzluk", "G4_bosluk", "G5_kapanis_yeri", "G6_acilis_yeri", "G7_ust_sivri",
        "G8_hacim_egilim", "G9_hacim_yon", "G10_yesil_pay", "G11_otokor", "G12_aralik_cv", "G13_geri_donus", "G14_dusus_hizi",
        "G15_rsi_ort", "G15_rsi_aralik", "G16_macd_sifir", "G17_tasma_asim", "G18_son_bar"]
BB_P = {"g1_kat": 1.005, "g2_kat": 1.01, "g7_kat": 1.5, "g11_min": 10, "g13_geri": 120, "g13_min": 30, "g13_kalkis": 250, "g13_kalkis_min": 10,
        "rsi_n": 14, "macd": (12, 26, 9), "perm_n": 2000, "bonf": 18, "aday_auc": 0.20, "aday_p": 0.05, "kopya_rho": 0.70,
        "tohum": K1.QK_TOHUM}
BB_ADAY = "ADAY"
# Qwen'e gidecek İNGİLİZCE İSTEK METNİ (iş tanımından AYNEN)
BB_ISTEK = """You are given the daily OHLCV bars of one instrument, as plain CSV below. Rows with in_region = 1 are a zone that an expert analyst marked by eye as a "desert": a quiet strip that forms at the bottom after a sharp fall. Rows with in_region = 0 are all the bars before the zone. Nothing after the zone is given, on purpose.

The analyst's own description of a desert has four points:
1. the floor is defended (lows stop at the same level),
2. the candles (high minus low) are clearly smaller than in other parts of the chart,
3. the Bollinger band is very narrow,
4. lower wicks are short: over the zone as a whole, lower wicks are smaller than upper wicks.

Your task: find what ELSE is true of this zone that the analyst did not say.

Step 0 (proof that you read the data; answer these first, numbers only): total number of rows; number of rows with in_region = 1; first and last bar number of the zone; the lowest low inside the zone and its bar number; the highest high inside the zone and its bar number.

Step 1: check the analyst's four points with numbers computed from the table (zone versus the bars before it).

Step 2: list every additional measurable property of the zone that the four points do not cover. For each one give: (a) an exact formula on open / high / low / close / volume, (b) its value inside the zone, (c) its value in the bars before the zone, (d) one sentence on why it could matter. Look at least at: where the open and the close sit inside each candle, gaps between one close and the next open, how many bars touch the floor and how they are spread, the upper wicks (spikes that fail), volume level and volume trend, volume on up bars versus down bars, the sequence of up and down closes, how the fall before the zone looks (speed, size, where it started), and the last bars of the zone.

Step 3: for each property say whether it can be computed on the last bar of the zone using only bars up to that bar (no look-ahead).

Rules: use ONLY the numbers in the table. Every number you report must be reproducible from the table; name the bar numbers you used. If you cannot compute something, say so; do not estimate, do not invent. Do not write a detector function. Do not guess which instrument this is and do not use outside knowledge. Answer as tables, short."""
BB_AYRAC = "--- DATA (CSV) ---"
BB_CSV_BASLIK = "bar,open,high,low,close,volume,in_region"
# kimlik tarayıcısı: Qwen dosyasında OLMAMASI gerekenler (büyük / küçük harf duyarsız)
BB_KIMLIK_DESEN = [r"binbn", r"\bbist\b", r"borsa", r"istanbul", r"cemal", r"col_yolu", r"col_tarayici", r"ula[sş][iı]m", r"ak[iı]ll[iı] [sş]ehir",
                   r"\b(19|20)\d{2}[-/.]\d{1,2}[-/.]\d{1,2}\b", r"\b\d{1,2}[-/.]\d{1,2}[-/.](19|20)\d{2}\b", r"turkey|türkiye|turkiye",
                   r"@", r"https?://"]
BB_KIMLIK_DESEN_BUYUK = [r"\bTL\b", r"\bTRY\b"]               # para birimi: büyük harf duyarlı (İngilizce 'try' sözcüğüyle karışmasın)


def _f(x):
    return K1._f(x)


# ================================================================ 1) VERİ: çarpan, ızgara, gerçek fiyat
def bist_adim(p: float) -> float:
    for a, b, s in BB_BIST_BANT:
        if a <= p < b:
            return s
    return math.nan


def izgara_uzaklik(x: np.ndarray, adim: float) -> np.ndarray:
    """Her fiyatın en yakın 'adim' katına uzaklığı (TL)."""
    x = np.asarray(x, float)
    return np.abs(x - np.round(x / adim) * adim)


def carpan_kestir(df: pd.DataFrame, ekran: Dict[str, Tuple[float, ...]]) -> Dict[str, Any]:
    """Çarpan = dosya fiyatı / ekran fiyatı; iki ekran mumunun 8 fiyatının ORTANCASI. Hacim çarpanı ekran hacmi / dosya hacmi (bilgi)."""
    oran, hv = [], []
    for t, (o, h, l, c, v) in ekran.items():
        if pd.Timestamp(t) not in df.index:
            raise BBHata(f"ekran mumu veride yok: {t}")
        r = df.loc[pd.Timestamp(t)]
        oran += [r.Open / o, r.High / h, r.Low / l, r.Close / c]
        hv.append(v / r.Volume)
    oran = np.asarray(oran, float)
    f = float(np.median(oran))
    return {"carpan": f, "oran_min": float(oran.min()), "oran_max": float(oran.max()), "oran_yayilim_bagil": float((oran.max() - oran.min()) / f),
            "hacim_carpan_ekran": [float(x) for x in hv]}


def izgara_sinama(df: pd.DataFrame, f: float) -> Dict[str, Any]:
    """Her barda gerçek = dosya / f; her adım için en büyük uzaklık ve ızgara dışı fiyat sayısı; 0,05'te ızgara dışı barlar (kırılma adayları) ve
    parça başına yerel çarpan (ardışık ızgara dışı dizileri). Bilgi: her fiyat kendi BIST bant adımında mı."""
    P = df[["Open", "High", "Low", "Close"]].to_numpy(float) / f
    out: Dict[str, Any] = {"adim": {}}
    for a in BB_ADIM_DENE:
        d = izgara_uzaklik(P, a)
        out["adim"][f"{a:.2f}"] = {"en_buyuk_sapma": float(d.max()), "izgara_disi_fiyat": int((d > BB_IZGARA_TOL).sum()),
                                   "izgara_disi_bar": int((d > BB_IZGARA_TOL).any(1).sum())}
    d05 = izgara_uzaklik(P, BB_ADIM)
    kotu = np.flatnonzero((d05 > BB_IZGARA_TOL).any(1))
    out["kotu_bar_gun"] = [str(df.index[i].date()) for i in kotu]
    # kırılma: ızgara dışı barların ardışık dizileri (parça); her parçada ızgaraya en iyi oturan yerel çarpan (bilgi; düzeltme el ile onaylanmadan yapılmaz)
    parcalar = []
    if len(kotu):
        bas = kotu[0]; onc = kotu[0]
        for i in list(kotu[1:]) + [None]:
            if i is None or i != onc + 1:
                parcalar.append((str(df.index[bas].date()), str(df.index[onc].date()), int(onc - bas + 1)))
                if i is not None:
                    bas = i
            if i is not None:
                onc = i
    out["kirilma_parcalari"] = parcalar
    bd = np.array([[bist_adim(x) for x in satir] for satir in P])
    bant_d = np.abs(P - np.round(P / bd) * bd)
    out["bant_adimi_disi_fiyat"] = int((bant_d > BB_IZGARA_TOL).sum())
    out["bant_adimi_disi_ornek"] = [(str(df.index[i].date()), _f(float(P[i, j])), float(bd[i, j])) for i, j in zip(*np.nonzero(bant_d > BB_IZGARA_TOL))][:5]
    out["fiyat_aralik"] = (float(P.min()), float(P.max()))
    return out


def gercek_fiyat(df: pd.DataFrame, f: float, adim: float = BB_ADIM) -> pd.DataFrame:
    """Gerçek fiyat = dosya / f, 'adim' ızgarasına yuvarlanır (2 hane); hacim = dosya hacmi x f, tam sayı."""
    G = pd.DataFrame(index=df.index)
    for k in ("Open", "High", "Low", "Close"):
        G[k] = np.round(np.round(df[k].to_numpy(float) / f / adim) * adim, 2)
    G["Volume"] = np.round(df["Volume"].to_numpy(float) * f).astype(np.int64)
    return G


def ekran_esit(G: pd.DataFrame, ekran: Dict[str, Tuple[float, ...]]) -> Dict[str, Any]:
    out = {}
    for t, (o, h, l, c, v) in ekran.items():
        r = G.loc[pd.Timestamp(t)]
        fd = max(abs(r.Open - o), abs(r.High - h), abs(r.Low - l), abs(r.Close - c))
        hb = abs(r.Volume / v - 1)
        out[t] = {"fiyat_en_buyuk_fark": float(fd), "hacim_bagil_fark": float(hb),
                  "tuttu": bool(fd <= BB_EKRAN_TOL["fiyat"] and hb <= BB_EKRAN_TOL["hacim"])}
    return out


def binbn_hazirla(veri_yolu: str = BB_YOL["veri"], sha_denetle: bool = True) -> Dict[str, Any]:
    """V_BIST.pkl -> BINBN, ilk bardan bölge son gününe kadar (SONRASI okunmaz: dilim bölge son gününde kesilir). Çarpan + ızgara + ekran mumu
    sınaması; doğrulanamayan bar varsa DURUR. Döner: gerçek fiyat çerçevesi (tarih indeksli), bölge sıraları, doğrulama sözlüğü."""
    if sha_denetle:
        s = K1._sha(veri_yolu)
        if s != BB_SHA["veri"]:
            raise BBHata(f"veri sha tutmuyor: {s}")
    with open(K1._kapi_yol(veri_yolu), "rb") as fh:
        V = pickle.load(fh)
    if BB_SEMBOL not in V:
        raise BBHata(f"{BB_SEMBOL} veride yok")
    ham = V[BB_SEMBOL]
    del V
    ham = ham[["Open", "High", "Low", "Close", "Volume"]].copy()
    if not (ham.index.is_unique and ham.index.is_monotonic_increasing):
        raise BBHata("tarih indeksi tekil / artan değil")
    df = ham.loc[:pd.Timestamp(BB_BOLGE[1])].copy()             # SONRASI burada atılır
    del ham
    if df.index[-1] != pd.Timestamp(BB_BOLGE[1]):
        raise BBHata(f"bölge son günü verinin son barı değil: {df.index[-1]}")
    if not np.all(np.isfinite(df.to_numpy(float))):
        raise BBHata("sonlu olmayan değer")
    C = carpan_kestir(df, BB_EKRAN)
    Z = izgara_sinama(df, C["carpan"])
    D: Dict[str, Any] = {"carpan": C, "izgara": Z}
    if Z["kotu_bar_gun"]:
        raise BBHata(f"çarpan sabit değil / doğrulanamayan bar: {len(Z['kotu_bar_gun'])} bar, parçalar {Z['kirilma_parcalari']} (DUR, raporla)")
    G = gercek_fiyat(df, C["carpan"])
    E = ekran_esit(G, BB_EKRAN)
    D["ekran"] = E
    if not all(x["tuttu"] for x in E.values()):
        raise BBHata(f"ekran mumları birebir tutmadı: {E}")
    gec = (G.High > G.Low) & (G.Volume > 0)
    D["gecersiz_bar"] = int((~gec).sum())
    s = int(np.flatnonzero(G.index == pd.Timestamp(BB_BOLGE[0]))[0]) if pd.Timestamp(BB_BOLGE[0]) in G.index else None
    if s is None:
        raise BBHata("bölge ilk günü veride yok")
    D["n"] = len(G); D["s"] = s; D["e"] = len(G) - 1; D["bolge_n"] = len(G) - s
    D["ilk_gun"] = str(G.index[0].date())
    hv = (G.Volume.to_numpy(float) / (df.Volume.to_numpy(float) * C["carpan"])) - 1
    D["hacim_yuvarlama_bagil_en_buyuk"] = float(np.max(np.abs(hv)))
    return {"G": G, "s": s, "e": len(G) - 1, "dogrulama": D}


# ================================================================ 2) QWEN dosyası (kimliksiz)
def qwen_csv(G: pd.DataFrame, s: int) -> str:
    satir = [BB_CSV_BASLIK]
    for i, r in enumerate(G.itertuples(index=False)):
        satir.append(f"{i + 1},{r.Open:.2f},{r.High:.2f},{r.Low:.2f},{r.Close:.2f},{int(r.Volume)},{1 if i >= s else 0}")
    return "\n".join(satir)


def qwen_metin(G: pd.DataFrame, s: int) -> str:
    return BB_ISTEK + "\n\n" + BB_AYRAC + "\n" + qwen_csv(G, s) + "\n"


def kimlik_tara(metin: str) -> List[str]:
    """Kimlik / tarih / pazar / kullanıcı izleri (boş liste = temiz)."""
    return [d for d in BB_KIMLIK_DESEN if re.search(d, metin, flags=re.I)] + [d for d in BB_KIMLIK_DESEN_BUYUK if re.search(d, metin)]


def qwen_anahtar(G: pd.DataFrame, s: int) -> Dict[str, Any]:
    o, h, l, c = (G[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    n = len(G); z = np.arange(s, n); p = np.arange(0, s)
    lz = float(l[z].min()); hz = float(h[z].max())
    R = h - l; alt = np.minimum(o, c) - l; ust = h - np.maximum(o, c)
    return {"satir": n, "bolge_satir": int(len(z)), "bolge_ilk_bar": s + 1, "bolge_son_bar": n,
            "bolge_dibi": round(lz, 2), "bolge_dibi_bar": [int(i + 1) for i in z[l[z] == lz]],
            "bolge_tavani": round(hz, 2), "bolge_tavani_bar": [int(i + 1) for i in z[h[z] == hz]],
            "bolge_ortanca_HL": round(float(np.median(R[z])), 4), "onceki_ortanca_HL": round(float(np.median(R[p])), 4) if len(p) else None,
            "bolge_alt_fitil_ort": round(float(np.mean(alt[z])), 4), "bolge_ust_fitil_ort": round(float(np.mean(ust[z])), 4)}


def csv_oku(metin: str) -> pd.DataFrame:
    """Qwen dosyasından CSV bölümünü geri okur (denetim)."""
    k = metin.index(BB_AYRAC) + len(BB_AYRAC)
    from io import StringIO
    return pd.read_csv(StringIO(metin[k:].strip()))


def veri_komut(cikti_dizini: str) -> Dict[str, Any]:
    cd = os.path.abspath(cikti_dizini)
    if cd == K1.KOK or cd.startswith(K1.KOK + os.sep):
        raise BBHata(f"Qwen dosyası repo içine yazılmaz: {cd}")
    H = binbn_hazirla()
    G, s = H["G"], H["s"]
    metin = qwen_metin(G, s)
    iz = kimlik_tara(metin)
    if iz:
        raise BBHata(f"Qwen dosyasında kimlik izi: {iz}")
    geri = csv_oku(metin)
    if list(geri.columns) != BB_CSV_BASLIK.split(",") or len(geri) != len(G) or int(geri.in_region.sum()) != len(G) - s \
            or not (geri.bar.to_numpy() == np.arange(1, len(G) + 1)).all() or int(geri.in_region.iloc[-1]) != 1:
        raise BBHata("Qwen CSV geri okumada tutarsız")
    if not np.allclose(geri[["open", "high", "low", "close"]].to_numpy(float), G[["Open", "High", "Low", "Close"]].to_numpy(float), atol=1e-9):
        raise BBHata("Qwen CSV fiyatları gerçek fiyat çerçevesiyle aynı değil")
    A = qwen_anahtar(G, s)
    A["veri_dogrulama"] = H["dogrulama"]
    A["qwen_dosya_sha256"] = hashlib.sha256(metin.encode("utf-8")).hexdigest()
    os.makedirs(cd, exist_ok=True)
    yv = os.path.join(cd, "QWEN_BOLGE_VERI.txt"); ya = os.path.join(cd, "QWEN_BOLGE_ANAHTAR.json")
    with open(yv, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(metin)
    with open(ya, "w", encoding="utf-8") as fh:
        json.dump(A, fh, ensure_ascii=False, indent=1, default=_f)
    bblog.info("yazıldı: %s (%d satır, bölge %d), %s", yv, len(G), len(G) - s, ya)
    return {"veri": yv, "anahtar": ya, "A": A}


# ================================================================ 3) G1-G18 (tanımlar SABİT; ön kayıtla aynı)
def rsi_wilder(c: np.ndarray, n: int = 14) -> np.ndarray:
    """Wilder RSI (geçerli kapanış dizisi üzerinde; nedensel). İlk değer n+1. kapanışta (ilk n değişimin basit ortalaması), sonra Wilder yumuşatması.
    Ortalama kayıp 0 ise 100 (ikisi de 0 ise 50)."""
    c = np.asarray(c, float); out = np.full(len(c), np.nan)
    if len(c) < n + 1:
        return out
    d = np.diff(c); up = np.maximum(d, 0.0); dn = np.maximum(-d, 0.0)
    au = float(np.mean(up[:n])); ad = float(np.mean(dn[:n]))

    def val(a, b):
        if b == 0:
            return 50.0 if a == 0 else 100.0
        return 100.0 - 100.0 / (1.0 + a / b)
    out[n] = val(au, ad)
    for t in range(n + 1, len(c)):
        au = (au * (n - 1) + up[t - 1]) / n; ad = (ad * (n - 1) + dn[t - 1]) / n
        out[t] = val(au, ad)
    return out


def _ema(x: np.ndarray, n: int) -> np.ndarray:
    a = 2.0 / (n + 1); out = np.empty(len(x))
    for t in range(len(x)):
        out[t] = x[t] if t == 0 else a * x[t] + (1 - a) * out[t - 1]
    return out


def macd_hist(c: np.ndarray, p: Tuple[int, int, int] = (12, 26, 9)) -> np.ndarray:
    """MACD(12, 26, 9) histogramı: EMA ilk kapanışla tohumlanır (adjust=False); nedensel."""
    c = np.asarray(c, float)
    m = _ema(c, p[0]) - _ema(c, p[1])
    return m - _ema(m, p[2])


def _en_uzun(b: np.ndarray) -> int:
    en = cur = 0
    for x in b:
        cur = cur + 1 if x else 0
        en = max(en, cur)
    return en


def g_ozellik(P: Dict[str, Any], s: int, e: int) -> Dict[str, float]:
    """G1-G18 (BB_G sırası, G15 iki değer). Yalnız <= e barları okunur. P: A1.pencere / K1.dizi sözlüğü (ok = geçerli bar). Tanımsız = NaN."""
    X = {k: math.nan for k in BB_G}
    if s < 0 or e >= P["n"] or e < s:
        return X
    g = K1._gec(P, s, e); m = len(g)
    if m == 0:
        return X
    o, h, l, c, v = P["o"], P["h"], P["l"], P["c"], P["v"]
    once = K1._gec(P, 0, s - 1) if s > 0 else np.zeros(0, int)
    R = h[g] - l[g]; taban = float(np.min(l[g])); med = float(np.median(c[g])); mR = float(np.median(R))
    X["G1_taban_temas"] = float(np.mean(l[g] <= taban * BB_P["g1_kat"]))
    X["G2_taban_seri"] = _en_uzun(l[g] <= taban * BB_P["g2_kat"]) / m
    X["G3_kapanis_duzluk"] = float(np.std(c[g])) / med if med > 0 else math.nan
    on = P["onceki"][g]; ix = on >= 0
    if ix.any():
        cp = c[on[ix]]
        X["G4_bosluk"] = float(np.median(np.abs(o[g][ix] - cp) / cp))
    pz = R > 0
    if pz.any():
        X["G5_kapanis_yeri"] = float(np.mean((c[g][pz] - l[g][pz]) / R[pz]))
        X["G6_acilis_yeri"] = float(np.mean((o[g][pz] - l[g][pz]) / R[pz]))
    X["G7_ust_sivri"] = float(np.mean((h[g] - np.maximum(o[g], c[g])) >= BB_P["g7_kat"] * mR))
    y = m // 2
    if y >= 1:
        v1 = float(np.median(v[g[:y]])); v2 = float(np.median(v[g[-y:]]))
        X["G8_hacim_egilim"] = v2 / v1 if v1 > 0 else math.nan
    up = c[g] > o[g]; dn = c[g] < o[g]
    if up.any() and dn.any():
        X["G9_hacim_yon"] = float(np.mean(v[g][up])) / float(np.mean(v[g][dn]))
    X["G10_yesil_pay"] = float(np.mean(up))
    if m >= BB_P["g11_min"]:
        r = np.diff(np.log(c[g]))
        rc = r - r.mean(); den = float(np.sum(rc ** 2))
        X["G11_otokor"] = float(np.sum(rc[1:] * rc[:-1]) / den) if den > 0 else math.nan
    rc_ = R / c[g]; mu = float(np.mean(rc_))
    X["G12_aralik_cv"] = float(np.std(rc_)) / mu if mu > 0 else math.nan
    gp = once[-BB_P["g13_geri"]:]
    if len(gp) >= BB_P["g13_min"]:
        tepe = float(np.max(h[gp])); tb = int(gp[np.flatnonzero(h[gp] == tepe)[-1]])        # eşitlikte bölgeye en yakın tepe barı
        kal = K1._gec(P, 0, tb - 1)[-BB_P["g13_kalkis"]:]
        if len(kal) >= BB_P["g13_kalkis_min"]:
            kalkis = float(np.min(l[kal]))
            if tepe > kalkis:
                X["G13_geri_donus"] = (tepe - taban) / (tepe - kalkis)
        d = len(K1._gec(P, tb + 1, int(g[0])))                                                 # tepe barından bölgenin ilk geçerli barına geçerli bar adımı
        if d >= 1 and tepe > 0 and taban > 0:
            X["G14_dusus_hizi"] = math.log(tepe / taban) / d
    gall = K1._gec(P, 0, e)                                                                    # RSI / MACD: pencerenin başından e'ye geçerli kapanışlar
    pos = np.searchsorted(gall, g)
    rs = rsi_wilder(c[gall], BB_P["rsi_n"])[pos]; rs = rs[np.isfinite(rs)]
    if len(rs):
        X["G15_rsi_ort"] = float(np.mean(rs)); X["G15_rsi_aralik"] = float(np.max(rs) - np.min(rs))
    hi = macd_hist(c[gall], BB_P["macd"])[pos]
    X["G16_macd_sifir"] = float(np.mean(np.abs(hi))) / med if med > 0 else math.nan
    X["G17_tasma_asim"] = (float(np.max(h[g])) - med) / (med - taban) if med > taban else math.nan
    ls = int(g[-1])
    X["G18_son_bar"] = (c[ls] - o[ls]) / mR if mR > 0 else math.nan
    return X


def t_ozellik(G: pd.DataFrame, s: int, adim: float = BB_ADIM) -> Dict[str, Any]:
    """T1-T4 (yalnız BINBN, gerçek fiyat ızgarasında). Fiyatlar ızgarada olduğu için adım sayıları tam sayıya yuvarlanır."""
    o, h, l = (G[k].to_numpy(float) for k in ("Open", "High", "Low"))
    gec = (G.High > G.Low).to_numpy() & (G.Volume > 0).to_numpy()
    z = np.arange(s, len(G)); z = z[gec[z]]
    lz = l[z]; taban = float(lz.min()); k = np.round((lz - taban) / adim).astype(int)
    T = {"T1_ortanca_R_adim": float(np.median(h[z] - l[z])) / adim,
         "T2_taban_esit": int(np.sum(k == 0)), "T2_1_adim_ici": int(np.sum(k <= 1)), "T2_2_adim_ici": int(np.sum(k <= 2)), "T2_3_adim_ici": int(np.sum(k <= 3)),
         "T3_farkli_L": int(len(np.unique(np.round(lz / adim).astype(int)))),
         "T4_taban_ilk_acilis": taban / float(o[0]), "T4_taban_ilk5_dip": taban / float(np.min(l[:5]))}
    return T


# ================================================================ 4) paket karşılaştırması (betimleme)
def yuzdelik(x: float, ref: np.ndarray) -> Optional[float]:
    """x'in ref dağılımındaki yüzdelik sırası: (küçük sayısı + 0,5 x eşit sayısı) / n x 100 (ref'in tanımsızları atılır)."""
    ref = np.asarray(ref, float); ref = ref[np.isfinite(ref)]
    if not len(ref) or not np.isfinite(x):
        return None
    return float(100.0 * (np.sum(ref < x) + 0.5 * np.sum(ref == x)) / len(ref))


def _rank(x: np.ndarray) -> np.ndarray:
    return pd.Series(x).rank().to_numpy(float)


def perm_etiket(hisse: List[Any], y: np.ndarray, n: int, tohum: int) -> np.ndarray:
    """Hisse gruplu etiket karıştırma (n x N bool). Aynı madde sayısındaki hisseler arasında etiket VEKTÖRLERİ karıştırılır, hisse içinde
    sıra karıştırılır. Korunur: her hissenin madde sayısı ve her madde sayısı sınıfındaki etiket vektörleri çoklu kümesi (hisse içi kümelenme)."""
    y = np.asarray(y, bool); r = np.random.default_rng(tohum)
    gr: Dict[Any, List[int]] = {}
    for i, hh in enumerate(hisse):
        gr.setdefault(hh, []).append(i)
    sinif: Dict[int, List[Any]] = {}
    for hh in sorted(gr, key=lambda q: str(q)):
        sinif.setdefault(len(gr[hh]), []).append(hh)
    out = np.zeros((n, len(y)), bool)
    for t in range(n):
        for k, hs in sinif.items():
            vek = [y[gr[hh]] for hh in hs]
            pi = r.permutation(len(hs))
            for j, hh in enumerate(hs):
                out[t, gr[hh]] = r.permutation(vek[pi[j]])
    return out


def auc_perm(x: np.ndarray, y: np.ndarray, Y: np.ndarray) -> Tuple[float, float, int]:
    """AUC (y = 1 yüksek x ile mi; tanımsızlar atılır) ve iki yönlü karıştırma p'si: p = (1 + #{|AUC* - 0,5| >= |AUC - 0,5|}) / (1 + n).
    Döner (AUC, p, tanımsız sayısı)."""
    x = np.asarray(x, float); y = np.asarray(y, bool); fin = np.isfinite(x)
    nt = int((~fin).sum())
    if fin.sum() < 2:
        return math.nan, math.nan, nt
    r = _rank(x[fin])

    def a_(yy):
        npz = yy.sum(-1); nng = yy.shape[-1] - npz
        s = yy.astype(float) @ r if yy.ndim > 1 else float(r[yy].sum())
        with np.errstate(invalid="ignore", divide="ignore"):
            return (s - npz * (npz + 1) / 2) / (npz * nng)
    a0 = float(a_(y[fin]))
    if not math.isfinite(a0):
        return math.nan, math.nan, nt
    ap = a_(Y[:, fin])
    ap = ap[np.isfinite(ap)]
    p = (1 + int(np.sum(np.abs(ap - 0.5) >= abs(a0 - 0.5) - 1e-12))) / (1 + len(ap))
    return a0, float(p), nt


def aday_mi(a: float, p: float, m_kit: Optional[float], m_kal: Optional[float], m_rnd: Optional[float]) -> bool:
    """ADAY (önceden sabit): |AUC - 0,5| >= 0,20 VE p x 18 < 0,05 VE kitaplık ve kalibre ortancaları rastgele ortancasının AYNI yanında (eşit = yan yok)."""
    if not all(x is not None and math.isfinite(x) for x in (a, p, m_kit, m_kal, m_rnd)):
        return False
    yan = (m_kit > m_rnd and m_kal > m_rnd) or (m_kit < m_rnd and m_kal < m_rnd)
    return bool(abs(a - 0.5) >= BB_P["aday_auc"] and p * BB_P["bonf"] < BB_P["aday_p"] and yan)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, float); b = np.asarray(b, float); k = np.isfinite(a) & np.isfinite(b)
    if k.sum() < 3:
        return math.nan
    ra, rb = _rank(a[k]), _rank(b[k])
    if np.std(ra) == 0 or np.std(rb) == 0:
        return math.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def _med(x) -> Optional[float]:
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(np.median(x)) if len(x) else None


def karsilastir(GM: np.ndarray, FM: np.ndarray, tur: List[str], kaynak: List[Optional[str]], hisse: List[Any], n_perm: int, tohum: int) -> Dict[str, Any]:
    """GM: madde x G (BB_G sırası); FM: madde x F (A1.A1_OZ). tur: LIB_YES / LIB_NO / BG; kaynak: kitaplik / kalibre / None.
    AUC ve karıştırma yalnız çöl 37 (LIB_YES) + rastgele 400 (BG) üzerinde; ortancalar dört grupta; kopya: G ile F'nin Spearman'ı (bütün maddeler)."""
    tur = np.asarray(tur); kay = np.asarray([k if k else "" for k in kaynak])
    gi = {"kitaplik_12": (tur == "LIB_YES") & (kay == "kitaplik"), "kalibre_25": (tur == "LIB_YES") & (kay == "kalibre"),
          "degil_7": tur == "LIB_NO", "rastgele_400": tur == "BG", "col_37": tur == "LIB_YES"}
    ab = (tur == "LIB_YES") | (tur == "BG"); ix = np.flatnonzero(ab)
    y = (tur[ix] == "LIB_YES")
    Y = perm_etiket([hisse[i] for i in ix], y, n_perm, tohum)
    out: Dict[str, Any] = {"n": {g: int(m.sum()) for g, m in gi.items()}, "G": {}}
    for j, ad in enumerate(BB_G):
        x = GM[:, j]
        a, p, nt = auc_perm(x[ix], y, Y)
        md = {g: _med(x[m]) for g, m in gi.items()}
        rho = {fa: spearman(x, FM[:, k]) for k, fa in enumerate(A1.A1_OZ)}
        enb = max(((fa, r) for fa, r in rho.items() if math.isfinite(r)), key=lambda q: abs(q[1]), default=(None, math.nan))
        out["G"][ad] = {"ortanca": md, "auc": a, "yon": (None if not math.isfinite(a) else ("cölde yüksek" if a > 0.5 else "cölde düşük" if a < 0.5 else "yok")),
                        "p": p, "p_x18": (p * BB_P["bonf"] if math.isfinite(p) else math.nan),
                        "tanimsiz": {g: int(np.sum(~np.isfinite(x[m]))) for g, m in gi.items()},
                        "aday": aday_mi(a, p, md["kitaplik_12"], md["kalibre_25"], md["rastgele_400"]),
                        "rho": rho, "en_yakin_F": enb[0], "en_yakin_rho": enb[1], "kopya": bool(math.isfinite(enb[1]) and abs(enb[1]) >= BB_P["kopya_rho"])}
    return out


# ================================================================ 5) ÖZ SINAMA (yalnız yapay veri)
def _el_ornek() -> Dict[str, Any]:
    """Elle hesaplanabilir 40 bar: 0..29 öncesi (kalkış dibi 19 barlar 0..9; tepe barı 20'de h 40), 30..39 bölge (10 bar; dip 10,0)."""
    n = 40
    o = np.full(n, 30.0); h = np.full(n, 31.0); l = np.full(n, 29.0); c = np.full(n, 30.5); v = np.full(n, 100.0)
    l[0:10] = 19.0; h[0:10] = 21.0; o[0:10] = 20.0; c[0:10] = 20.0            # kalkış bölgesi: dip 19
    h[20] = 40.0                                                            # tepe (bölgeden önceki son 120 barın en yükseği), bar 20
    # bölge 30..39: dip 10; kapanışlar ve açılışlar
    zo = [10.2, 10.4, 10.2, 10.4, 10.2, 10.4, 10.2, 10.4, 10.2, 10.4]
    zc = [10.4, 10.2, 10.4, 10.2, 10.4, 10.2, 10.4, 10.2, 10.4, 10.8]
    zl = [10.0, 10.04, 10.2, 10.0, 10.08, 10.0, 10.3, 10.0, 10.0, 10.09]
    zh = [10.6, 10.6, 10.6, 12.0, 10.6, 10.6, 10.6, 10.6, 10.6, 11.0]
    zv = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
    o[30:] = zo; c[30:] = zc; l[30:] = zl; h[30:] = zh; v[30:] = zv
    return A1.pencere(o, h, l, c, v)


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        bblog.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise BBHata(f"öz sınama KALDI: {ad} (ham {ham})")

    # (1) G tanımları elle hesaplanmış örnekte
    P = _el_ornek(); s, e = 30, 39; X = g_ozellik(P, s, e)
    zo = np.array([10.2, 10.4] * 5); zc = np.array([10.4, 10.2] * 4 + [10.4, 10.8]); zl = np.array([10.0, 10.04, 10.2, 10.0, 10.08, 10.0, 10.3, 10.0, 10.0, 10.09])
    zh = np.array([10.6, 10.6, 10.6, 12.0, 10.6, 10.6, 10.6, 10.6, 10.6, 11.0]); zv = np.arange(100, 1001, 100, dtype=float)
    R = zh - zl; med = float(np.median(zc)); mR = float(np.median(R))
    cp = np.r_[30.5, zc[:-1]]
    r = np.diff(np.log(zc)); rc = r - r.mean()
    bek = {"G1_taban_temas": 6 / 10,                                     # taban 10,0; L <= 10,05: 10,0 10,04 10,0 10,0 10,0 10,0 -> 6
           "G2_taban_seri": 3 / 10,                                      # L <= 10,1: T T F T T T F T T T -> en uzun 3
           "G3_kapanis_duzluk": float(np.std(zc)) / med,
           "G4_bosluk": float(np.median(np.abs(zo - cp) / cp)),
           "G5_kapanis_yeri": float(np.mean((zc - zl) / R)), "G6_acilis_yeri": float(np.mean((zo - zl) / R)),
           "G7_ust_sivri": float(np.mean((zh - np.maximum(zo, zc)) >= 1.5 * mR)),
           "G8_hacim_egilim": 800.0 / 300.0, "G9_hacim_yon": float(np.mean(zv[zc > zo]) / np.mean(zv[zc < zo])), "G10_yesil_pay": 6 / 10,
           "G11_otokor": float(np.sum(rc[1:] * rc[:-1]) / np.sum(rc ** 2)),
           "G12_aralik_cv": float(np.std(R / zc) / np.mean(R / zc)),
           "G13_geri_donus": (40.0 - 10.0) / (40.0 - 19.0), "G14_dusus_hizi": math.log(40.0 / 10.0) / 10,
           "G17_tasma_asim": (12.0 - med) / (med - 10.0), "G18_son_bar": (10.8 - 10.4) / mR}
    fark = {k: (_f(X[k]), _f(b)) for k, b in bek.items() if not abs(X[k] - b) < 1e-12}
    iddia("G1-G14, G17, G18 elle hesaplanan değerlerle aynı (küçük örnek)", {"fark": fark}, not fark)
    # G7: tek sivri bar (bar 33; üst fitil 12 - 10,4 = 1,6 >= 1,5 x ortanca R 0,6) -> 1 / 10
    iddia("G7 elle: tek sivri bar -> 0,1", {"G7": _f(X["G7_ust_sivri"])}, abs(X["G7_ust_sivri"] - 0.1) < 1e-12)
    # (2) RSI / MACD bağımsız döngüyle (gürültülü örnek) + G15 / G16
    rg = np.random.default_rng(5); n = 160
    c = 50 * np.exp(np.cumsum(rg.normal(0, 0.02, n))); o = c * np.exp(rg.normal(0, 0.01, n))
    h = np.maximum(o, c) * (1 + np.abs(rg.normal(0, 0.01, n))); l = np.minimum(o, c) * (1 - np.abs(rg.normal(0, 0.01, n)))
    Pg = A1.pencere(o, h, l, c, np.ones(n)); s2, e2 = 120, 159; Xg = g_ozellik(Pg, s2, e2)
    # bağımsız RSI: pandas ewm(alpha = 1/14) Wilder eşdeğeri ilk 14 basit ortalamayla tohumlanır -> elle döngü
    d = np.diff(c); au = d[:14].clip(0).mean(); ad = (-d[:14]).clip(0).mean(); rsi = {14: 100 - 100 / (1 + au / ad)}
    for t in range(15, n):
        au = (13 * au + max(d[t - 1], 0)) / 14; ad = (13 * ad + max(-d[t - 1], 0)) / 14; rsi[t] = 100 - 100 / (1 + au / ad)
    rz = np.array([rsi[t] for t in range(s2, e2 + 1)])
    s_ = pd.Series(c); m_ = s_.ewm(span=12, adjust=False).mean() - s_.ewm(span=26, adjust=False).mean(); hi = (m_ - m_.ewm(span=9, adjust=False).mean()).to_numpy()
    bek2 = {"G15_rsi_ort": rz.mean(), "G15_rsi_aralik": rz.max() - rz.min(), "G16_macd_sifir": np.mean(np.abs(hi[s2:e2 + 1])) / np.median(c[s2:e2 + 1])}
    iddia("G15 (Wilder RSI14) ve G16 (MACD 12-26-9) bağımsız hesapla aynı", {k: (_f(Xg[k]), _f(v)) for k, v in bek2.items()},
          all(abs(Xg[k] - v) < 1e-9 for k, v in bek2.items()))
    # G13 / G14 bağımsız (gürültülü örnek): tepe = 0..119'un son 120'si (hepsi), kalkış = tepe barından önceki en düşük L
    tb = int(np.flatnonzero(h[:120] == h[:120].max())[-1]); tz = h[:120].max(); lz_ = l[120:160].min()
    b13 = (tz - lz_) / (tz - l[:tb].min()) if tb >= 10 else math.nan; b14 = math.log(tz / lz_) / (120 - tb)
    iddia("G13 / G14 bağımsız hesapla aynı (tepe barı ve geçerli bar adımı)", {"G13": (_f(Xg["G13_geri_donus"]), _f(b13)), "G14": (_f(Xg["G14_dusus_hizi"]), _f(b14)), "tepe_bar": tb},
          (math.isnan(b13) and math.isnan(Xg["G13_geri_donus"])) or abs(Xg["G13_geri_donus"] - b13) < 1e-12 and abs(Xg["G14_dusus_hizi"] - b14) < 1e-12)
    # tanımsızlar
    Pk = A1.pencere(o[:40], h[:40], l[:40], c[:40], np.ones(40))
    Xk = g_ozellik(Pk, 20, 39)                                          # öncesi 20 < 30 -> G13 / G14 tanımsız
    Xs = g_ozellik(Pk, 20, 28)                                          # m = 9 < 10 -> G11 tanımsız
    iddia("tanımsız: öncesi < 30 geçerli bar -> G13, G14; m < 10 -> G11; yalnız yeşil -> G9", {"G13": _f(Xk["G13_geri_donus"]), "G14": _f(Xk["G14_dusus_hizi"]), "G11": _f(Xs["G11_otokor"])},
          math.isnan(Xk["G13_geri_donus"]) and math.isnan(Xk["G14_dusus_hizi"]) and math.isnan(Xs["G11_otokor"]) and np.isfinite(Xk["G11_otokor"]))
    Py = A1.pencere(np.full(30, 10.0), np.full(30, 11.0), np.full(30, 9.0), np.full(30, 10.5), np.ones(30))
    iddia("tanımsız: kırmızı mum yoksa G9 NaN; G10 = 1", {"G9": _f(g_ozellik(Py, 10, 29)["G9_hacim_yon"]), "G10": g_ozellik(Py, 10, 29)["G10_yesil_pay"]},
          math.isnan(g_ozellik(Py, 10, 29)["G9_hacim_yon"]) and g_ozellik(Py, 10, 29)["G10_yesil_pay"] == 1.0)
    # geçersiz bar (v = 0) bölge sayısına girmez
    v0 = np.ones(n); v0[130] = 0.0; Pv = A1.pencere(o, h, l, c, v0); Xv = g_ozellik(Pv, s2, e2)
    iddia("geçersiz bar (hacim 0) Z'ye girmez: G10 paydası 39", {"G10": _f(Xv["G10_yesil_pay"])},
          abs(Xv["G10_yesil_pay"] - float(np.sum((c[s2:e2 + 1] > o[s2:e2 + 1]) & (np.arange(s2, e2 + 1) != 130))) / 39) < 1e-12)
    # (3) geleceğe bakma: e sonrası barlar değişince G aynı
    o2, h2, l2, c2 = o.copy(), h.copy(), l.copy(), c.copy()
    o2[150:] = 500; h2[150:] = 900; l2[150:] = 1; c2[150:] = 700
    Xa = g_ozellik(Pg, 100, 149); Xb = g_ozellik(A1.pencere(o2, h2, l2, c2, np.ones(n)), 100, 149)
    iddia("geleceğe bakma: e sonrası barlar değişince bütün G aynı", {"esit": all((math.isnan(Xa[k]) and math.isnan(Xb[k])) or Xa[k] == Xb[k] for k in BB_G)},
          all((math.isnan(Xa[k]) and math.isnan(Xb[k])) or Xa[k] == Xb[k] for k in BB_G))
    # (4) çarpan / ızgara / kırılma (yapay gerçek fiyat 0,05 ızgarasında)
    rr = np.random.default_rng(9); N = 60
    gc = np.round((95 + np.cumsum(rr.normal(0, 1, N))) / 0.05) * 0.05
    go = np.round((gc + rr.normal(0, 0.5, N)) / 0.05) * 0.05; gh = np.maximum(go, gc) + 0.05 * rr.integers(1, 20, N); gl = np.minimum(go, gc) - 0.05 * rr.integers(1, 20, N)
    gv = rr.integers(100_000, 5_000_000, N).astype(float)
    ix = pd.bdate_range("2030-01-01", periods=N)
    fy = 1.2067226
    dfy = pd.DataFrame({"Open": go * fy, "High": gh * fy, "Low": gl * fy, "Close": gc * fy, "Volume": gv / fy}, index=ix)
    ek = {str(ix[10].date()): (go[10], gh[10], gl[10], gc[10], gv[10]), str(ix[50].date()): (go[50], gh[50], gl[50], gc[50], gv[50])}
    Ck = carpan_kestir(dfy, ek); Zk = izgara_sinama(dfy, Ck["carpan"]); Gk = gercek_fiyat(dfy, Ck["carpan"])
    iddia("çarpan iki ekran mumundan geri bulunur; bütün barlar 0,05 ızgarasında; gerçek fiyat ve hacim birebir",
          {"carpan": Ck["carpan"], "sapma": Zk["adim"]["0.05"]["en_buyuk_sapma"], "kotu": len(Zk["kotu_bar_gun"])},
          abs(Ck["carpan"] - fy) < 1e-9 and not Zk["kotu_bar_gun"] and np.allclose(Gk.Close.to_numpy(), gc) and np.allclose(Gk.Low.to_numpy(), gl)
          and np.array_equal(Gk.Volume.to_numpy(), np.round(gv).astype(np.int64)) and all(x["tuttu"] for x in ekran_esit(Gk, ek).values()))
    dfk = dfy.copy(); dfk.iloc[30:40, :4] = dfk.iloc[30:40, :4].to_numpy() * 1.013        # 30..39 başka çarpan (kırılma)
    Zb = izgara_sinama(dfk, Ck["carpan"])
    iddia("kırılma: farklı çarpanlı 10 bar ızgara dışı bulunur ve tek parça olarak raporlanır",
          {"kotu": len(Zb["kotu_bar_gun"]), "parca": Zb["kirilma_parcalari"]},
          len(Zb["kotu_bar_gun"]) >= 9 and all(str(ix[30].date()) <= x <= str(ix[39].date()) for x in Zb["kotu_bar_gun"]) and len(Zb["kirilma_parcalari"]) <= 2)
    # (5) Qwen metni: kimliksiz, sıra, bölge, sonrası yok
    Gq = Gk.iloc[:50]; sq = 30; mt = qwen_metin(Gq, sq); geri = csv_oku(mt)
    iddia("Qwen metni: istek metni aynen başta, ayraç, CSV bar 1..n, in_region yalnız son 20, kimlik izi yok, tarih yok",
          {"iz": kimlik_tara(mt), "n": len(geri), "bolge": int(geri.in_region.sum())},
          mt.startswith(BB_ISTEK) and BB_AYRAC in mt and not kimlik_tara(mt) and len(geri) == 50 and int(geri.in_region.sum()) == 20
          and (geri.bar.to_numpy() == np.arange(1, 51)).all() and geri.in_region.iloc[:30].sum() == 0)
    iddia("kimlik tarayıcısı: sembol, tarih (iki biçim), pazar ve e-posta izlerini yakalar",
          {k: bool(kimlik_tara(k)) for k in ("BINBN", "2024-12-17", "17.12.2024", "Borsa Istanbul", "a@b.c", "BIST", "94,55 TL", "bar,open", "try it")},
          all(kimlik_tara(k) for k in ("BINBN", "2024-12-17", "17.12.2024", "Borsa Istanbul", "a@b.c", "BIST", "94,55 TL")) and not kimlik_tara("bar,open") and not kimlik_tara("try it"))
    A = qwen_anahtar(Gq, sq)
    iddia("anahtar: dip / tavan ve bar numaraları 1 tabanlı", {"dip_bar": A["bolge_dibi_bar"], "tavan_bar": A["bolge_tavani_bar"]},
          A["bolge_ilk_bar"] == 31 and A["bolge_son_bar"] == 50 and all(Gq.Low.iloc[b - 1] == A["bolge_dibi"] for b in A["bolge_dibi_bar"])
          and abs(A["bolge_dibi"] - Gq.Low.iloc[30:].min()) < 1e-9 and abs(A["bolge_tavani"] - Gq.High.iloc[30:].max()) < 1e-9)
    # (6) T özellikleri elle
    Gt = pd.DataFrame({"Open": [100.0, 99.0, 98.0, 97.0, 96.0, 50.0, 50.1, 50.2, 50.05, 50.15],
                       "High": [101.0, 100.0, 99.0, 98.0, 97.0, 50.5, 50.5, 50.5, 50.5, 50.6],
                       "Low": [99.0, 98.0, 97.0, 96.0, 95.0, 50.0, 50.05, 50.15, 50.0, 50.1],
                       "Close": [99.0, 98.0, 97.0, 96.0, 95.0, 50.1, 50.2, 50.05, 50.15, 50.4], "Volume": [1] * 10})
    T = t_ozellik(Gt, 5)
    bt = {"T1_ortanca_R_adim": 0.5 / 0.05, "T2_taban_esit": 2, "T2_1_adim_ici": 3, "T2_2_adim_ici": 4, "T2_3_adim_ici": 5, "T3_farkli_L": 4,
          "T4_taban_ilk_acilis": 0.5, "T4_taban_ilk5_dip": 50.0 / 95.0}
    iddia("T1-T4 elle hesaplanan değerlerle aynı", {k: (T[k], v) for k, v in bt.items() if abs(T[k] - v) > 1e-9}, all(abs(T[k] - v) < 1e-9 for k, v in bt.items()))
    # (7) karıştırma, AUC, ADAY, kopya
    hs = [f"H{i}" for i in range(300)] + [f"H{i}" for i in range(40)] + [f"C{i // 2}" for i in range(30)]
    yy = np.r_[np.zeros(300, bool), np.zeros(40, bool), np.ones(30, bool)]
    Yp = perm_etiket(hs, yy, 200, 1)
    gr: Dict[str, List[int]] = {}
    for i, hh in enumerate(hs):
        gr.setdefault(hh, []).append(i)
    boy = lambda Yv: sorted((len(ix_), int(Yv[ix_].sum())) for ix_ in gr.values())
    iddia("karıştırma: her tekrarda (madde sayısı, çöl sayısı) çoklu kümesi korunur; etiketler gerçekten yer değiştirir",
          {"ayni_dagilim": all(boy(Yp[t]) == boy(yy) for t in range(0, 200, 37)), "degisen_pay": float(np.mean(Yp != yy))},
          all(boy(Yp[t]) == boy(yy) for t in range(200)) and np.mean(Yp != yy) > 0.01)
    xs = np.r_[rg.normal(0, 1, 340), rg.normal(1.5, 1, 30)]
    a1_, p1_, _ = auc_perm(xs, yy, perm_etiket(hs, yy, 500, 2))
    a_ref = A1.auc(xs[yy], xs[~yy])
    xn = rg.normal(0, 1, 370); pn = [auc_perm(rg.normal(0, 1, 370), yy, perm_etiket(hs, yy, 200, 10 + t))[1] for t in range(30)]
    iddia("AUC A1.auc ile aynı; güçlü fark p küçük (<= 0,01); boş özellikte p dağılımı küçük değil (ortanca > 0,2)",
          {"auc": (_f(a1_), _f(a_ref)), "p": p1_, "p_bos_ortanca": _f(np.median(pn))}, abs(a1_ - a_ref) < 1e-12 and p1_ <= 0.01 and np.median(pn) > 0.2)
    xm = xs.copy(); xm[:5] = np.nan
    a_m, _, nt = auc_perm(xm, yy, Yp)
    iddia("tanımsızlar AUC'den atılır ve sayılır", {"tanimsiz": nt, "auc": _f(a_m)}, nt == 5 and abs(a_m - A1.auc(xm[yy & np.isfinite(xm)], xm[~yy & np.isfinite(xm)])) < 1e-12)
    ad = {"tam": aday_mi(0.75, 0.001, 2.0, 3.0, 1.0), "auc_kisa": aday_mi(0.69, 0.001, 2.0, 3.0, 1.0), "p_buyuk": aday_mi(0.8, 0.003, 2.0, 3.0, 1.0),
          "yan_ayri": aday_mi(0.8, 0.001, 0.5, 3.0, 1.0), "esit": aday_mi(0.2, 0.001, 1.0, 0.5, 1.0), "dusuk_yon": aday_mi(0.25, 0.001, 0.2, 0.5, 1.0)}
    iddia("ADAY kuralı: |AUC-0,5| >= 0,20 VE p x 18 < 0,05 VE kitaplık / kalibre ortancaları rastgelenin aynı yanında", ad,
          ad == {"tam": True, "auc_kisa": False, "p_buyuk": False, "yan_ayri": False, "esit": False, "dusuk_yon": True})
    xa = rg.normal(0, 1, 200)
    iddia("kopya: Spearman (monoton dönüşüm 1; bağımsız ~0)", {"mon": _f(spearman(xa, np.exp(xa))), "bag": _f(spearman(xa, rg.normal(0, 1, 200)))},
          abs(spearman(xa, np.exp(xa)) - 1) < 1e-12 and abs(spearman(xa, rg.normal(0, 1, 200))) < 0.3)
    iddia("yüzdelik: eşitler yarım sayılır", {"y": yuzdelik(2.0, np.array([1.0, 2.0, 3.0, np.nan]))}, abs(yuzdelik(2.0, np.array([1.0, 2.0, 3.0, np.nan])) - 50.0) < 1e-12)
    # karşılaştırma uçtan uca (yapay paket)
    GMy = np.c_[xs[:, None] * np.ones((1, len(BB_G)))]; FMy = rg.normal(0, 1, (370, len(A1.A1_OZ))); FMy[:, 0] = xs * 2 + 1
    tury = ["BG"] * 340 + ["LIB_YES"] * 30; kayy = [None] * 340 + ["kitaplik"] * 12 + ["kalibre"] * 18
    Ky = karsilastir(GMy, FMy, tury, kayy, hs, 2000, 3)                 # 2000: en küçük p = 1 / 2001, p x 18 < 0,05 olabilir
    g0 = Ky["G"][BB_G[0]]
    iddia("karşılaştırma uçtan uca: güçlü yapay özellik ADAY ve F1'in kopyası; grup sayıları doğru",
          {"aday": g0["aday"], "p": g0["p"], "auc": _f(g0["auc"]), "kopya": (g0["en_yakin_F"], _f(g0["en_yakin_rho"])), "n": Ky["n"]},
          g0["aday"] and g0["kopya"] and g0["en_yakin_F"] == A1.A1_OZ[0] and Ky["n"]["kitaplik_12"] == 12 and Ky["n"]["rastgele_400"] == 340)
    # (8) kaynak denetimi
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        kay = fh.read()
    yasak = [x for x in ("sinav" + "_bars", "sinav" + "_", "import " + "socket", "import " + "requests", "url" + "lib.request") if x in kay]
    iddia("kaynakta sınav dosyası / sınav bölümü adı ve ağ modülü yok", yasak, not yasak)
    return S


# ================================================================ 6) ÖN KAPI
def on_kapi() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    Z["paket_sha"] = K1._sha(K1.QK_YOL["paket"])
    if Z["paket_sha"] != K1.QK_PAKET_SHA:
        raise BBHata(f"paket sha tutmuyor: {Z['paket_sha']}")
    for ad, bek in BB_SHA.items():
        s = K1._sha(BB_YOL[ad])
        if s != bek:
            raise BBHata(f"{ad} sha tutmuyor: {s}")
    for ad, bek in A1.A1_KOD_SHA.items():
        s = K1._sha(A1.A1_YOL[ad])
        if s != bek:
            raise BBHata(f"{ad} sha tutmuyor: {s}")
    IZ_KARNE.ik_kontrol_kapisi(BB_YOL["onkayit"])
    rel = os.path.relpath(BB_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise BBHata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise BBHata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    with open(BB_YOL["onkayit"], encoding="utf-8") as fh:
        m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", fh.read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise BBHata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 7) ÖLÇÜM (AŞAMA 2)
def _gv(X: Dict[str, float]) -> np.ndarray:
    return np.array([X[k] for k in BB_G], float)


def kos() -> Dict[str, Any]:
    Z = on_kapi()
    bblog.info("ön kapı açık: ön kayıt %s, kod %s", Z["onkayit_commit"][:10], Z["kod_sha"][:12])
    # --- BINBN (gerçek fiyat; sonrası yok)
    H = binbn_hazirla()
    G, s, e = H["G"], H["s"], H["e"]
    Pb = A1.pencere(G.Open, G.High, G.Low, G.Close, G.Volume)
    gb = g_ozellik(Pb, s, e); go_ = g_ozellik(Pb, 0, s - 1)
    tb = t_ozellik(G, s)
    fb = A1.ozellik(Pb, s, e)
    # --- paket maddeleri (A1 ile aynı: LIB_YES 37, LIB_NO 7, sözde-bölge BG)
    D = A1.veri_yukle(); W, PW, HS = D["W"], D["PW"], D["hisse"]
    SL = K2.sozde_uzunluk(W)
    M: List[Dict[str, Any]] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        if r.family == "LIBRARY":
            M.append({"tur": "LIB_YES" if r.label == "LIB_YES" else "LIB_NO", "kaynak": getattr(r, "kaynak", None), "hisse": HS[r.win_id],
                      "w": r.win_id, "s": int(r.region_start), "e": int(r.region_end)})
        elif SL[r.win_id] is not None:
            M.append({"tur": "BG", "kaynak": None, "hisse": HS[r.win_id], "w": r.win_id, "s": N - SL[r.win_id], "e": N - 1})
    K4.r1_sozde_denetim([{"win_id": x["w"], "kume": "BG", "rs": x["s"], "re": x["e"]} for x in M if x["tur"] == "BG"])
    say = {t: sum(1 for x in M if x["tur"] == t) for t in ("LIB_YES", "LIB_NO", "BG")}
    if say["LIB_YES"] != 37 or say["LIB_NO"] != 7:
        raise BBHata(f"paket madde sayıları beklenmeyen: {say}")
    GM = np.vstack([_gv(g_ozellik(PW[x["w"]], x["s"], x["e"])) for x in M])
    FM = np.vstack([A1.ozellik(PW[x["w"]], x["s"], x["e"]) for x in M])
    bblog.info("paket: %s madde; G ve F matrisleri hazır", say)
    KR = karsilastir(GM, FM, [x["tur"] for x in M], [x["kaynak"] for x in M], [x["hisse"] for x in M], BB_P["perm_n"], BB_P["tohum"])
    tur = np.array([x["tur"] for x in M])
    yz = {}
    for j, ad in enumerate(BB_G):
        yz[ad] = {"col_37": yuzdelik(gb[ad], GM[tur == "LIB_YES", j]), "rastgele_400": yuzdelik(gb[ad], GM[tur == "BG", j])}
    for j, ad in enumerate(A1.A1_OZ):
        yz[ad] = {"col_37": yuzdelik(fb[j], FM[tur == "LIB_YES", j]), "rastgele_400": yuzdelik(fb[j], FM[tur == "BG", j])}
    R: Dict[str, Any] = {"meta": Z, "parametre": BB_P, "tanim_G": BB_G,
                         "binbn": {"n_bar": H["dogrulama"]["n"], "bolge_n": H["dogrulama"]["bolge_n"], "carpan": H["dogrulama"]["carpan"]["carpan"],
                                   "G_bolge": {k: _f(v) for k, v in gb.items()}, "G_once": {k: _f(v) for k, v in go_.items()},
                                   "T": {k: _f(v) for k, v in tb.items()}, "F": {ad: _f(fb[j]) for j, ad in enumerate(A1.A1_OZ)}, "yuzdelik": yz},
                         "paket": KR, "aday": [ad for ad in BB_G if KR["G"][ad]["aday"]]}
    with open(BB_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1, default=lambda v: v.tolist() if isinstance(v, np.ndarray) else _f(v))
    os.replace(BB_YOL["sonuc"] + ".gecici", BB_YOL["sonuc"])
    rapor_yaz(R)
    bblog.info("yazıldı: %s, %s; ADAY: %s", BB_YOL["sonuc"], BB_YOL["rapor"], R["aday"])
    return R


def _s(x, d=3) -> str:
    return "tanımsız" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{d}f}"


def rapor_yaz(R: Dict[str, Any]) -> None:
    Z = R["meta"]; B = R["binbn"]; KR = R["paket"]
    L = ["# BINBN ÇÖL BÖLGESİ — EK ÖZELLİK BETİMLEMESİ (G1-G18, T1-T4) — yalnız sayı", "",
         f"Paket sha {Z['paket_sha'][:12]} · kod sha {Z['kod_sha'][:12]} · ön kayıt commit {Z['onkayit_commit'][:10]} ({Z['onkayit_commit_zaman']}) · koşu {Z['kos_zaman']}", "",
         "Betimleme / aday taraması: karar, iz iddiası, sonrası getirisi yok. BINBN n = 1 örnektir; kural çıkarılmaz. ADAY = bir sonraki kural aramasına (ARAMA-2) "
         "önerilen özellik. Paket karşılaştırmasındaki 37 çölün 25'i tartışmalı kalibre setidir (Cemal, 4 Aralık).", "",
         f"## BINBN (gerçek fiyat; {B['n_bar']} bar, bölge {B['bolge_n']} bar; çarpan {B['carpan']:.7f})", "",
         "| özellik | bölge | öncesi (aynı tanım) | yüzdelik: çöl 37 | yüzdelik: rastgele 400 |", "|---|---|---|---|---|"]
    for ad in BB_G:
        y = B["yuzdelik"][ad]
        L.append(f"| {ad} | {_s(B['G_bolge'][ad])} | {_s(B['G_once'][ad])} | {_s(y['col_37'], 0)} | {_s(y['rastgele_400'], 0)} |")
    L += ["", "| T (yalnız BINBN) | değer |", "|---|---|"] + [f"| {k} | {_s(v)} |" for k, v in B["T"].items()]
    L += ["", "| F (col_kural_a1 tanımı) | BINBN | yüzdelik: çöl 37 | yüzdelik: rastgele 400 |", "|---|---|---|---|"]
    for ad in A1.A1_OZ:
        y = B["yuzdelik"][ad]
        L.append(f"| {ad} | {_s(B['F'][ad])} | {_s(y['col_37'], 0)} | {_s(y['rastgele_400'], 0)} |")
    L += ["", f"## Paket karşılaştırması (n: {KR['n']}; AUC çöl 37 / rastgele 400; hisse gruplu karıştırma {R['parametre']['perm_n']}; p x {R['parametre']['bonf']})", "",
          "| özellik | kitaplık 12 | kalibre 25 | 'değil' 7 | rastgele 400 | AUC | yön | p | p x 18 | tanımsız (çöl / rastgele) | en yakın F (rho) | kopya | ADAY |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ad in BB_G:
        g = KR["G"][ad]; md = g["ortanca"]; tn = g["tanimsiz"]
        L.append(f"| {ad} | {_s(md['kitaplik_12'])} | {_s(md['kalibre_25'])} | {_s(md['degil_7'])} | {_s(md['rastgele_400'])} | {_s(g['auc'])} | {g['yon']} | "
                 f"{_s(g['p'], 4)} | {_s(g['p_x18'], 3)} | {tn['col_37']} / {tn['rastgele_400']} | {g['en_yakin_F']} ({_s(g['en_yakin_rho'], 2)}) | "
                 f"{'evet' if g['kopya'] else 'hayır'} | {'ADAY' if g['aday'] else '-'} |")
    L += ["", f"ADAY: {', '.join(R['aday']) if R['aday'] else 'yok'}"]
    with open(BB_YOL["rapor"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_bb(_once=_CK_ONCE_BB, _dosya="col_binbn_betim.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bb()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("veri", "ozsinama", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "veri":
            cd = argv[1] if len(argv) > 1 else os.environ.get("COL_BINBN_CIKTI")
            if not cd:
                raise BBHata("çıktı dizini verilmedi (python col_binbn_betim.py veri <dizin>)")
            V = veri_komut(cd)
            print(json.dumps(V["A"], ensure_ascii=False, indent=1, default=_f))
        elif argv[0] == "ozsinama":
            S = ozsinama()
            print(json.dumps(S, ensure_ascii=False, indent=1, default=_f))
            print(f"ÖZ SINAMA GEÇTİ ({sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia)")
        else:
            kos()
        return 0
    except (BBHata, A1.A1Hata, K4.Q4Hata, K3.Q3Hata, K1.QKHata, K2.Q2Hata) as ex:
        bblog.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
