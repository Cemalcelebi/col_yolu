"""kucuk_mum_yatay.py — HAFTALIK DESTEK = YATAY BANT, 1. tur BETİMLEME (6 Aralık 2026). Tek dosya, hata yakalama, log, çakışma kapısı.

İş tanımı (bağlayıcı, değişmez): arastirma_cikti/oneri/KUCUK_MUM_YATAY_IS_TANIMI_2026-12-06.md
Kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_HAFTA_KONTROL.md (IZ_KARNE.ik_kontrol_kapisi; `betim` ölçüden önce okur).
BETİMLEME: kural önerilmez, eşik aranmaz, getiri / sonrası hesaplanmaz, tarama listesi ve PDF üretilmez.

Ölçüler (iş tanımı 'Ölçüler'; pencere N = 4, 6, 8 geçerli hafta, karar haftası dahil; sonuç görülmeden sabit):
  Geçerli hafta / boy / düzeltilmiş haftalık O H L C: kucuk_mum_haftalik.km_haftalik (içe aktarılır, DEĞİŞMEZ).
  NH  = pencereden önceki 26 geçerli haftanın boy ((H - L) / C) ortancası (en az 20 hafta; v2 ile aynı).
  HGN = aynı 26 haftanın gövde (|C - O| / O) ortancası.  P = pencerenin haftalık kapanış ortancası.
  KSAY / KMED / KMAX: boy / NH <= 0,75 hafta sayısı, ortancası, en büyüğü.
  BANT = (pencere en yüksek - en düşük) / P / NH;  KBANT = (haftalık kapanış en yüksek - en düşük) / P / NH;
  NET = (son hafta kapanışı - ilk hafta açılışı) / P / NH (işaretli);  HGORT / HGMAX = pencere gövde ortancası / en büyüğü / HGN;
  VERIM = |son günlük kapanış - ilk günlük kapanış| / toplam |günlük kapanış değişimi| (pencere haftalarının geçerli günleri).
  Uygulama okumaları (yazım bu kodun): karar haftası geçerli olmalı (v2 gibi); pencere son N + 2 takvim haftası içinde olmalı
  (v2: 4 -> 6); günlük ölçüler düzeltilmiş kapanışla (Adj Close); gövde bilgisi ham açılış / kapanışla (kucuk_mum_sirala gibi).
  Mevcut kurallar: v2 = km_bolge_olcu (K4_SAY, K4_MAX, KUTU4); v3 günlük = km_g5 + km_son_kucuk (G5_MED, G5_MAX).
  Havuz yüzdeliği = aynı pazar havuzunda (kucuk_mum_sirala_v2_2026-12-05.csv havuz = True; bugünün havuzu, geçmiş tarihlerde de
  aynı küme) ölçüsü örnekten KESİN küçük olan hisselerin payı (ölçüsü olanlar içinde).

Komutlar:
  python arastirma_cikti/oneri/kucuk_mum_yatay.py test     sentetik seriler + örnek dosyası + v2 eşitliği (N = 4) -> KM_SCR/kucuk/yatay/test_yatay_<damga>.json
  python arastirma_cikti/oneri/kucuk_mum_yatay.py betim    kontrol kapısı -> örnekler, ESAB profili, uç denetimi, taban dağılımı, panel ->
                                                           rapor (arastirma_cikti/oneri/KUCUK_MUM_YATAY_BETIM_2026-12-06.md) + scratch json
  Seçenek: --cikti (rapor klasörü; varsayılan arastirma_cikti/oneri). KM_SCR ortam değişkeni scratch klasörüdür (ham fiyat yalnız orada).
"""
from __future__ import annotations

import argparse
import glob
import json
import logging
import os
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KY = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _KY_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _KY_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_yatay.py"))
KY_KLASOR = os.path.dirname(_KY_DOSYA)
KY_KOK = os.path.dirname(os.path.dirname(KY_KLASOR))
for _p in (KY_KOK, KY_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
KY_SCR = os.environ.get("KM_SCR", "").strip()
if not KY_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok: scratch klasörünü verin (KM_SCR=<scratchpad>/oneri)")
KY_SCR = os.path.abspath(KY_SCR)
os.environ["KM_SCR"] = KY_SCR

import kucuk_mum_haftalik as KMH   # noqa: E402  (yalnız okunur; dosya DEĞİŞMEZ)

KY_ARA = os.path.join(KY_SCR, "kucuk", "yatay")
os.makedirs(KY_ARA, exist_ok=True)
KY_SURUM = "kucuk_mum_yatay 1.0 (2026-12-06)"
KY_KONTROL = os.path.join(KY_KLASOR, "KUCUK_MUM_HAFTA_KONTROL.md")
KY_ORNEK = os.path.join(KY_KLASOR, "kucuk_mum_ornekler.json")
KY_HAVUZ_CSV = os.path.join(KY_KLASOR, "kucuk_mum_sirala_v2_2026-12-05.csv")
KY_RAPOR_AD = "KUCUK_MUM_YATAY_BETIM_2026-12-06.md"

# ---------------------------------------------------------------- EŞİKLER / PARAMETRELER (iş tanımı; sonuca göre DEĞİŞMEZ)
KY_ESIK: Dict[str, Any] = {
    "N": (4, 6, 8), "nh_n": 26, "nh_min": 20, "takvim_ek": 2, "p_kucuk": 0.75,
    "govde_son": 5,
    "yuzdelik": (0.05, 0.10, 0.20, 0.50),
    "profil_bas": "2026-09-11", "profil_son": "2026-12-04", "profil_N": 6, "profil_sembol": "ESAB", "profil_pazar": "ABD",
    "uc_bas": "2026-10-05", "uc_son": "2026-11-06", "kirilim_sonra": "2026-10-12", "kirilim_n": 15, "uc_sinir": "2026-10-23",
    "taban_karar": "2026-12-04", "ref_kod": "ESAB_B1", "ref_gun": "2026-10-23",
    "havuz_say": {"BIST": 429, "ABD": 2270},       # v2 havuzu (tutmazsa durur)
    "v2_bolge_say": {"BIST": 15, "ABD": 37},       # 4 Ara v2 BÖLGE sayısı (süzgeçli; bilgi / yeniden üretim)
}
# Rapor sonu: KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL K1-K14) ve HATA listesi (koşu sırasında bulunanlar; ana model IK_HATA'ya işler)
KY_KONTROL_TABLO = [
    ("K1", "UYGULANMAZ", "betimleme; getiri, eş ya da plasebo yok; havuz yüzdeliği yalnız konum bilgisi"),
    ("K2", "EVET", "ky_kes karar sonrası barı atar ve kalırsa durur; km_veri_yukle 2026-12-04 sonrasını atar; test T4 (karar sonrası uç barlar ölçüyü değiştirmez)"),
    ("K3", "EVET", "geçerli hafta km_haftalik (>= 4 gün, hepsi V>0 ve H>L); VERIM ve gövde yalnız geçerli günlerden; test T5 (hacimsiz gün -> hafta geçersiz)"),
    ("K4", "UYGULANMAZ", "olay sayımı yok; her örnek karar günü ve her havuz hissesi bir satır"),
    ("K5", "UYGULANMAZ", "giriş / getiri hesaplanmaz"),
    ("K6", "EVET", "oranlar düzeltilmiş seriden (km_haftalik; Adj Close / Close çarpanı), gövde ve uç tablosu ham fiyat; karşılaştırma hisse içi oran"),
    ("K7", "EVET", "havuz bugünün kümesi (sirala_v2 csv havuz = True; BIST 429, ABD 2.270); geçmiş tarihli yüzdelikler hayatta kalma yanlı: raporda yazılı"),
    ("K8", "UYGULANMAZ", "bulgu / iddia yok; örnek sayısı 5 (8 karar günü), kural çıkarılmaz"),
    ("K9", "EVET", "iş tanımı ve örnek dosyası koşudan önce commit'li (95b46e3); ölçü tanımları iş tanımından; eşik arama yok; uygulama okumaları kod başında"),
    ("K10", "EVET", "ESAB uç tablosu ham günlük satırlardan; T7 / T8 v2 ve v3 bilinen cevapları; csv BÖLGE kümesi süzgeçsiz v2 kümesinin alt kümesi (iki pazar)"),
    ("K11", "EVET", "ESAB_B1 2026-10-23 ve ESAB_B2 2026-12-04 N = 6 ölçüleri km_haftalik kullanmayan bağımsız betikle (KM_SCR/kucuk/yatay/bagimsiz.py) aynı çıktı"),
    ("K12", "EVET", "rapor yalnız sayı; yorum, kural, 'al / öneri' yok"),
    ("K13", "EVET", "çakışma kapısı + e-posta sızıntı kapısı; kontrol kapısı (KUCUK_MUM_HAFTA_KONTROL.md); yasak dosyalara dokunulmadı; commit yok"),
    ("K14", "UYGULANMAZ", "öneri / boyut yok"),
]
KY_HATA = [
    "H1 (kendi, test tasarımı): ilk sentetik zikzak seride (öncesi %2 günlük yürüyüş, pencerede +-%3 zikzak) zikzak günü öncesinin normal haftalık "
    "boyuna yakın kurulmuştu; T1 'BANT < 1' kaldı (1,02-1,36). Gerçek veri ölçülmeden önce seri düzeltildi (öncesi %4, zikzak +-%2: günlük adım "
    "normal günlük boyda, bant dar); test eşiği değişmedi.",
    "H2 (önceden var, kucuk_mum_haftalik): KM_ESIK b_kal TEHOL 2024-11-22 satırı (K4_MED 0,62, K4_MAX 1,11, KUTU4 1,08) tehol_gunluk.pkl ile "
    "tutmuyor (0,57 / 1,03 / 1,00); haftalık modülün kendi kalibrasyonunda da sayi_ok = false. Bu dosyanın T7 kapısı: N = 4 ölçüleri km_bolge_olcu "
    "ile birebir + v2 kararı; tabloya yakınlık bilgi.",
    "H3 (kendi, rapor biçimi): uç tablosunda hacmin binlik ayırıcısı için yapılan değişim satırın ondalık virgüllerini noktaya çevirmişti; "
    "düzeltildi ve betim yeniden koşuldu.",
    "H4 (iş tanımı yazımı, sınır): 'ölçü <= ESAB_B1' KSAY (büyük = çok küçük mum) ve işaretli NET için yönsüz; ek olarak KSAY '>=' ve |NET| (ABSNET) "
    "satırları verildi, asıl sütun yazıldığı gibi.",
    "H5 (uygulama okuması, sınır): pencerenin son N + 2 takvim haftası içinde olması şartı v2'den (4 -> 6) genelleştirildi; iş tanımında N = 6 / 8 "
    "için yazılı değil.",
]
KY_OLCU = ["KSAY", "KMED", "KMAX", "BANT", "KBANT", "NET", "HGORT", "HGMAX", "VERIM"]
KY_KOSU: Dict[str, Any] = {"cikti": KY_KLASOR}

log_ky = logging.getLogger("kucuk_mum_yatay")
if not log_ky.handlers:
    log_ky.setLevel(logging.INFO)
    log_ky.propagate = False
    _fmt_ky = logging.Formatter("%(asctime)s %(levelname)s ky: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(KY_ARA, "kucuk_mum_yatay.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_ky)
        log_ky.addHandler(_h)


class KYHata(RuntimeError):
    pass


def _ky_yaz(yol: str, metin: str) -> None:
    """E-posta sızıntı kapısından geçirip yazar."""
    KMH.km_sizinti_kapisi(metin, os.path.basename(yol))
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


def _ky_json(yol: str, veri: Any) -> None:
    _ky_yaz(yol, json.dumps(veri, indent=1, ensure_ascii=False, default=_ky_ser))


def _ky_ser(x: Any) -> Any:
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (pd.Timestamp, pd.Period)):
        return str(x)
    return str(x)


# ============================================================ 1) ÖLÇÜLER
def ky_kes(d: pd.DataFrame, karar: Any) -> pd.DataFrame:
    """K2: karar gününden sonraki bar atılır; kalırsa durur."""
    k = pd.Timestamp(karar).normalize()
    dk = d[d.index <= k]
    if len(dk) and dk.index.max() > k:
        raise KYHata("K2: karar sonrası bar kaldı")
    return dk


def ky_pencere(w: pd.DataFrame, d: pd.DataFrame, kh: pd.Period, N: int) -> Dict[str, Any]:
    """Bir pencere uzunluğu (N geçerli hafta) için yatay bant ölçüleri. w = km_haftalik(d); d karar gününe kesilmiş günlük veri."""
    E = KY_ESIK
    o: Dict[str, Any] = {f"neden_{N}": ""}
    if kh not in w.index or not bool(w.loc[kh, "gecerli"]):
        o[f"neden_{N}"] = "karar_haftasi_gecersiz"; return o
    gv = w[w["gecerli"] & (w.index <= kh)]
    pen = gv.tail(N)
    if len(pen) < N or pen.index[0] < kh - (N + E["takvim_ek"] - 1):
        o[f"neden_{N}"] = "pencere_yok"; return o
    once = gv[gv.index < pen.index[0]].tail(E["nh_n"])
    if len(once) < E["nh_min"]:
        o[f"neden_{N}"] = "normal_yok"; return o
    NH = float(once["boy"].median())
    HGN = float(((once["C"] - once["O"]).abs() / once["O"]).median())
    P = float(pen["C"].median())
    if not (NH > 0 and HGN > 0 and P > 0):
        o[f"neden_{N}"] = "normal_sifir"; return o
    p = (pen["boy"] / NH).to_numpy(dtype=float)
    hg = ((pen["C"] - pen["O"]).abs() / pen["O"]).to_numpy(dtype=float)
    # günlük: pencere haftalarının geçerli günleri (atlanan geçersiz hafta girmez)
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"])
    hafta = d.index.to_period("W-FRI")
    c = d.loc[gec & hafta.isin(pen.index), "Adj Close"].astype(float)
    adim = float(c.diff().abs().sum()) if len(c) > 1 else np.nan
    verim = float(abs(c.iloc[-1] - c.iloc[0]) / adim) if (len(c) > 1 and adim > 0) else np.nan
    o.update({
        f"KSAY_{N}": int((p <= E["p_kucuk"]).sum()), f"KMED_{N}": float(np.median(p)), f"KMAX_{N}": float(p.max()),
        f"BANT_{N}": float((pen["H"].max() - pen["L"].min()) / P / NH),
        f"KBANT_{N}": float((pen["C"].max() - pen["C"].min()) / P / NH),
        f"NET_{N}": float((pen["C"].iloc[-1] - pen["O"].iloc[0]) / P / NH),
        f"HGORT_{N}": float(np.median(hg) / HGN), f"HGMAX_{N}": float(hg.max() / HGN),
        f"VERIM_{N}": verim, f"NH_{N}": NH, f"HGN_{N}": HGN, f"P_{N}": P, f"ngun_{N}": int(len(c)),
        f"pbas_{N}": pen.index[0].start_time.date().isoformat(), f"pson_{N}": kh.end_time.date().isoformat(),
    })
    return o


def ky_govde5(d: pd.DataFrame) -> Dict[str, Any]:
    """Son 5 geçerli günün ham gövdesi |C - O| / O (%): ortanca ve en büyük."""
    gec = (d["Volume"] > 0) & (d["High"] > d["Low"])
    g = ((d["Close"] - d["Open"]).abs() / d["Open"] * 100)[gec].replace([np.inf, -np.inf], np.nan).dropna().tail(KY_ESIK["govde_son"])
    if len(g) < KY_ESIK["govde_son"]:
        return {"govde5_med": np.nan, "govde5_max": np.nan}
    return {"govde5_med": float(g.median()), "govde5_max": float(g.max())}


def ky_hisse(d: pd.DataFrame, karar: Any, N_list: Tuple[int, ...] = None) -> Dict[str, Any]:
    """Bir hisse + karar günü: N = 4, 6, 8 ölçüleri, v2, v3 günlük, gövde bilgisi. Yalnız karar gününe kadarki bar."""
    N_list = N_list or KY_ESIK["N"]
    k = pd.Timestamp(karar).normalize()
    dk = ky_kes(d, k)
    o: Dict[str, Any] = {"karar": k.date().isoformat(), "son_bar": dk.index.max().date().isoformat() if len(dk) else ""}
    if len(dk) < 30:
        o["neden"] = "veri_yok"; return o
    kh = pd.Period(k, freq="W-FRI")
    w = KMH.km_haftalik(dk)
    for N in N_list:
        o.update(ky_pencere(w, dk, kh, N))
    b = KMH.km_bolge_olcu(w, kh)
    o.update(v2_olcu=bool(b.get("b_olcu")), v2=bool(b.get("bolge_olcu", False)), K4_SAY=b.get("k4_say", np.nan),
             K4_MED=b.get("k4_med", np.nan), K4_MAX=b.get("k4_max", np.nan), KUTU4=b.get("kutu4", np.nan), v2_neden=b.get("b_neden", ""))
    if b.get("b_olcu"):
        ks = []
        if b["k4_say"] < KMH.KM_ESIK["b_say_min"]:
            ks.append("K4_SAY")
        if b["k4_max"] > KMH.KM_ESIK["b_max"]:
            ks.append("K4_MAX")
        if b["kutu4"] > KMH.KM_ESIK["b_kutu"]:
            ks.append("KUTU4")
        o["v2_kalan"] = ",".join(ks)
    g = KMH.km_g5(dk)
    o.update(G5_MED=g["g5_med"], G5_MAX=g["g5_max"], v3=KMH.km_son_kucuk(g["g5_med"], g["g5_max"]), v3_neden=g["g5_neden"])
    o.update(ky_govde5(dk))
    return o


def ky_yuzdelik(x: Any, s: pd.Series) -> float:
    """Havuz yüzdeliği: ölçüsü x'ten KESİN küçük olan hisselerin payı (ölçüsü olanlar içinde)."""
    v = pd.to_numeric(s, errors="coerce").dropna()
    try:
        x = float(x)
    except Exception:
        return np.nan
    if np.isnan(x) or not len(v):
        return np.nan
    return float((v < x).mean())


# ============================================================ 2) VERİ
def ky_ornekler() -> Dict[str, Any]:
    if not os.path.exists(KY_ORNEK):
        raise KYHata(f"örnek dosyası yok: {KY_ORNEK}")
    o = json.load(open(KY_ORNEK, encoding="utf-8"))
    orn = o.get("ornekler", [])
    for x in orn:
        for k in ("kod", "pazar", "sembol", "tur", "karar_gunleri", "zorunlu_karar"):
            if k not in x:
                raise KYHata(f"örnek {x.get('kod')}: '{k}' alanı yok")
        if x["zorunlu_karar"] not in x["karar_gunleri"]:
            raise KYHata(f"örnek {x['kod']}: zorunlu karar karar_gunleri içinde değil")
    return o


def ky_havuz() -> Dict[str, List[str]]:
    if not os.path.exists(KY_HAVUZ_CSV):
        raise KYHata(f"havuz csv yok: {KY_HAVUZ_CSV}")
    h = pd.read_csv(KY_HAVUZ_CSV)
    out: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        s = h.loc[(h["pazar"] == pz) & (h["havuz"].astype(str).str.lower() == "true"), "sembol"].astype(str).str.upper().tolist()
        if len(s) != KY_ESIK["havuz_say"][pz]:
            raise KYHata(f"{pz} havuz sayısı {len(s)} != {KY_ESIK['havuz_say'][pz]}")
        out[pz] = s
    return out


def ky_veri() -> Dict[str, Dict[str, pd.DataFrame]]:
    """Hazır fiyat setleri (km_veri_yukle: 2026-12-04 sonrası bar atılır)."""
    with KMH._km_test_baglam():
        return {pz: KMH.km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}


def ky_seri(FF: Dict[str, Dict[str, pd.DataFrame]], pz: str, s: str, karar: Any, tehol: Optional[pd.DataFrame]) -> Tuple[Optional[pd.DataFrame], str]:
    """Örnek serisi: pazar seti karar gününü kapsıyorsa o; TEHOL 2024 için tehol_gunluk.pkl."""
    k = pd.Timestamp(karar)
    d = FF.get(pz, {}).get(s)
    if d is not None and len(d) and d.index.min() <= k - pd.Timedelta(days=220):
        return d, f"{pz} seti"
    if s == "TEHOL" and tehol is not None:
        return tehol, "tehol_gunluk.pkl"
    return None, "veri yok"


def ky_havuz_panel(FF: Dict[str, Dict[str, pd.DataFrame]], pz: str, semboller: List[str], karar: Any) -> pd.DataFrame:
    rows = []
    for s in semboller:
        d = FF[pz].get(s)
        if d is None:
            rows.append({"sembol": s, "neden": "veri_yok"}); continue
        try:
            r = ky_hisse(d, karar)
        except Exception as ex:
            log_ky.warning("%s %s %s: %s", pz, s, karar, ex)
            r = {"neden": f"hata {type(ex).__name__}"}
        r["sembol"] = s
        rows.append(r)
    P = pd.DataFrame(rows)
    P["pazar"] = pz
    return P


# ============================================================ 3) UÇ DENETİMİ
def ky_uc(d: pd.DataFrame) -> Dict[str, Any]:
    E = KY_ESIK
    t = d[(d.index >= pd.Timestamp(E["uc_bas"])) & (d.index <= pd.Timestamp(E["uc_son"]))][["Open", "High", "Low", "Close", "Volume"]]
    c = d["Close"]
    kir = None
    for i in range(len(c)):
        g = c.index[i]
        if g <= pd.Timestamp(E["kirilim_sonra"]) or i < E["kirilim_n"]:
            continue
        if c.iloc[i] > c.iloc[i - E["kirilim_n"]:i].max():
            kir = g; break
    o: Dict[str, Any] = {"tablo": t, "kirilim": kir.date().isoformat() if kir is not None else None}
    o["yanlis"] = bool(kir is not None and kir <= pd.Timestamp(E["uc_sinir"]))
    if kir is not None:
        oncek = c[(c.index < kir) & (c.index.dayofweek == 4)]
        o["kirilim_oncesi_cuma"] = oncek.index[-1].date().isoformat() if len(oncek) else None
        o["kirilim_kapanis"] = float(c.loc[kir])
        o["kirilim_once15_max"] = float(c[c.index < kir].tail(E["kirilim_n"]).max())
    seg = c[(c.index >= pd.Timestamp("2026-10-12")) & (c.index <= pd.Timestamp("2026-10-30"))]
    o["kapanis_12_30"] = [(i.date().isoformat(), float(v)) for i, v in seg.items()]
    return o


# ============================================================ 4) TEST
def _ky_sentetik(seed: int, tur: str, n_once: int = 40, n_pen: int = 8) -> pd.DataFrame:
    """Günlük sentetik seri: önce rastgele yürüyüş (%4 günlük); sonra pencere: 'zikzak' (bant içinde her gün ~%4 gidip gelen, normal boyda günler)
    ya da 'kayan' (her gün +%0,6, küçük gürültü)."""
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range(end="2026-12-04", periods=(n_once + n_pen) * 5)
    n1 = n_once * 5
    r = np.concatenate([rng.normal(0, 0.04, n1), np.zeros(n_pen * 5)])
    C = 100 * np.exp(np.cumsum(r))
    taban = C[n1 - 1]
    for j in range(n_pen * 5):
        i = n1 + j
        if tur == "zikzak":
            C[i] = taban * (1.02 if j % 2 == 0 else 0.98)
        else:
            C[i] = taban * (1.006 ** (j + 1)) * (1 + rng.normal(0, 0.001))
    O = np.r_[C[0], C[:-1]]
    H = np.maximum(O, C) * (1 + np.abs(rng.normal(0, 0.004, len(C))) + 0.002)
    L = np.minimum(O, C) * (1 - np.abs(rng.normal(0, 0.004, len(C))) - 0.002)
    return pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Adj Close": C, "Volume": 1e6}, index=gun)


def ky_test() -> Dict[str, Any]:
    sonuc: List[Dict[str, Any]] = []

    def kontrol(ad: str, kosul: bool, deger: Any) -> None:
        sonuc.append({"test": ad, "gecti": bool(kosul), "deger": deger})
        log_ky.info("%s %s: %s", "GEÇTİ" if kosul else "KALDI", ad, deger)

    karar = pd.Timestamp("2026-12-04")
    # T1 yatay zikzak bant: BANT küçük (< 1), VERIM küçük (< 0,2)
    z = ky_hisse(_ky_sentetik(1, "zikzak"), karar)
    for N in KY_ESIK["N"]:
        kontrol(f"T1 zikzak N={N}: BANT < 1 ve VERIM < 0,2", z.get(f"BANT_{N}", 9) < 1 and z.get(f"VERIM_{N}", 9) < 0.2,
                {"BANT": z.get(f"BANT_{N}"), "VERIM": z.get(f"VERIM_{N}")})
    # T2 azar azar kayan: VERIM > 0,8, NET > 1 (pencere boyunca kayma birden çok normal hafta mumu)
    k = ky_hisse(_ky_sentetik(2, "kayan"), karar)
    for N in KY_ESIK["N"]:
        kontrol(f"T2 kayan N={N}: VERIM > 0,8 ve NET > 1", k.get(f"VERIM_{N}", 0) > 0.8 and k.get(f"NET_{N}", 0) > 1,
                {"VERIM": k.get(f"VERIM_{N}"), "NET": k.get(f"NET_{N}"), "KMED": k.get(f"KMED_{N}")})
    # T3 ayırma: kayan serinin VERIM / NET'i zikzaktan büyük (her N)
    kontrol("T3 kayan > zikzak (VERIM, NET; her N)",
            all(k[f"VERIM_{N}"] > z[f"VERIM_{N}"] and k[f"NET_{N}"] > z[f"NET_{N}"] for N in KY_ESIK["N"]), "")
    # T4 karar sonrası bar atılıyor: karardan sonra uç barlar eklense de ölçü aynı
    d = _ky_sentetik(3, "zikzak")
    k2 = pd.Timestamp("2026-11-20")
    a = ky_hisse(d, k2)
    ek = d.copy()
    ek.loc[ek.index > k2, ["High", "Close", "Adj Close"]] *= 3.0
    b = ky_hisse(ek, k2)
    esit = all((a.get(f"{m}_{N}") == b.get(f"{m}_{N}")) or (pd.isna(a.get(f"{m}_{N}")) and pd.isna(b.get(f"{m}_{N}")))
               for m in KY_OLCU for N in KY_ESIK["N"])
    kontrol("T4 karar sonrası bar ölçüyü değiştirmez", esit and a["son_bar"] == "2026-11-20", a["son_bar"])
    # T5 geçersiz bar: penceredeki bir gün hacimsiz -> o hafta geçersiz, pencere bir hafta geri kayar
    d5 = _ky_sentetik(4, "zikzak")
    d5.loc[d5.index[-3], "Volume"] = 0
    c = ky_hisse(d5, karar)
    kontrol("T5 karar haftasında hacimsiz gün -> karar haftası geçersiz (ölçü yok)", c.get("neden_6") == "karar_haftasi_gecersiz", c.get("neden_6"))
    # T6 örnek dosyası okunur (5 örnek, zorunlu alanlar)
    try:
        o = ky_ornekler()
        kods = [x["kod"] for x in o["ornekler"]]
        kontrol("T6 örnek dosyası okunur", len(kods) == 5 and "ESAB_B1" in kods and "ESAB_B2" in kods, kods)
    except Exception as ex:
        kontrol("T6 örnek dosyası okunur", False, f"{type(ex).__name__}: {ex}")
    # T7 N = 4 ölçüleri v2 ile aynı (KSAY / KMED / KMAX = K4_SAY / K4_MED / K4_MAX) ve v2 kalibrasyon tablosu (KM_ESIK b_kal)
    try:
        FF = ky_veri()
        tehol = KMH._km_tehol()
        for s, pz, gun, say, med, mx, kutu, bolge in KMH.KM_ESIK["b_kal"]:
            dd, _ = ky_seri(FF, pz, s, gun, tehol)
            r = ky_hisse(dd, gun)
            # kapı: N = 4 ölçüleri km_bolge_olcu ile birebir + v2 kararı KM_ESIK b_kal ile aynı. Sayıların b_kal tablosuna
            # yakınlığı (+-0,05) BİLGİdir: TEHOL 2024-11-22 kucuk_mum_haftalik'in kendi kalibrasyonunda da 'sayi_ok' false (önceden var).
            ok = (r.get("KSAY_4") == r.get("K4_SAY") and abs(r.get("KMED_4", 9) - r.get("K4_MED", 0)) < 1e-12
                  and abs(r.get("KMAX_4", 9) - r.get("K4_MAX", 0)) < 1e-12 and r["v2"] == bolge)
            bilgi = bool(r.get("K4_SAY") == say and abs(r["K4_MAX"] - mx) <= 0.05 and abs(r["KUTU4"] - kutu) <= 0.05)
            kontrol(f"T7 {s} {gun} N=4 = v2 (birebir) ve v2 kararı", ok,
                    {**{k_: r.get(k_) for k_ in ("KSAY_4", "K4_SAY", "KMED_4", "K4_MED", "KMAX_4", "K4_MAX", "KUTU4", "v2")},
                     "b_kal_sayi_yakin_bilgi": bilgi})
        for s, pz, gun, g5m, g5x, _, kucuk, _ in KMH.KM_ESIK["s_kal"]:
            dd, _ = ky_seri(FF, pz, s, gun, tehol)
            r = ky_hisse(dd, gun)
            kontrol(f"T8 {s} {gun} v3 tablosu", abs(round(r["G5_MED"], 2) - g5m) <= 0.0051 and abs(round(r["G5_MAX"], 2) - g5x) <= 0.0051
                    and r["v3"] == kucuk, {"G5_MED": r["G5_MED"], "G5_MAX": r["G5_MAX"], "v3": r["v3"]})
    except Exception as ex:
        kontrol("T7 / T8 gerçek veri", False, f"{type(ex).__name__}: {ex}")
    hepsi = all(x["gecti"] for x in sonuc)
    out = {"hepsi": hepsi, "testler": sonuc, "surum": KY_SURUM, "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    damga = pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%SZ")
    yol = os.path.join(KY_ARA, f"test_yatay_{damga}.json")
    _ky_json(yol, out)
    log_ky.info("test %s: %d / %d geçti; %s", "GEÇTİ" if hepsi else "KALDI", sum(x["gecti"] for x in sonuc), len(sonuc), yol)
    if not hepsi:
        raise KYHata("test KALDI")
    return out


def _ky_test_son() -> Optional[Dict[str, Any]]:
    f = sorted(glob.glob(os.path.join(KY_ARA, "test_yatay_*.json")))
    return json.load(open(f[-1], encoding="utf-8")) if f else None


# ============================================================ 5) BETİM
def _f(v: Any, nd: int = 2) -> str:
    try:
        v = float(v)
    except Exception:
        return "-" if v is None else str(v)
    if np.isnan(v):
        return "-"
    return f"{v:.{nd}f}".replace(".", ",")


def _fp(v: Any, pct: Any) -> str:
    s = _f(v, 0 if isinstance(v, (int, np.integer)) else 2)
    try:
        if not np.isnan(float(pct)):
            s += f" ({float(pct) * 100:.0f})"
    except Exception:
        pass
    return s


def _gk(x: Any) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "-"
    return "geçti" if bool(x) else "kaldı"


def ky_betim() -> Dict[str, Any]:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KY_KONTROL)
    log_ky.info("kontrol kapısı açık (%d madde): %s", kap["n"], KY_KONTROL)
    ts = _ky_test_son()
    if not (ts and ts.get("hepsi")):
        raise KYHata("önce `test` geçmeli; betim koşulmadı")
    rapor_yol = os.path.join(KY_KOSU["cikti"], KY_RAPOR_AD)
    if os.path.exists(rapor_yol) and KMH._km_git_izli(rapor_yol):
        raise KYHata(f"commit'li raporun üzerine yazılmaz: {rapor_yol}")
    E = KY_ESIK
    orn = ky_ornekler()["ornekler"]
    havuz = ky_havuz()
    FF = ky_veri()
    tehol = KMH._km_tehol()

    # --- örnekler + havuz yüzdeliği
    paneller: Dict[Tuple[str, str], pd.DataFrame] = {}
    satir: List[Dict[str, Any]] = []
    for x in orn:
        for gun in x["karar_gunleri"]:
            d, kaynak = ky_seri(FF, x["pazar"], x["sembol"], gun, tehol)
            if d is None:
                satir.append({"kod": x["kod"], "karar": gun, "neden": kaynak}); continue
            r = ky_hisse(d, gun)
            r.update(kod=x["kod"], sembol=x["sembol"], pazar=x["pazar"], tur=x["tur"], kaynak=kaynak)
            if kaynak.endswith("seti"):
                key = (x["pazar"], gun)
                if key not in paneller:
                    log_ky.info("havuz paneli %s %s (%d hisse)", *key, len(havuz[x["pazar"]]))
                    paneller[key] = ky_havuz_panel(FF, x["pazar"], havuz[x["pazar"]], gun)
                P = paneller[key]
                for m in KY_OLCU:
                    for N in E["N"]:
                        c = f"{m}_{N}"
                        if c in P.columns:
                            r[f"pct_{c}"] = ky_yuzdelik(r.get(c), P[c])
                r["havuz_n"] = int(P.get("KMED_6", pd.Series(dtype=float)).notna().sum())
            satir.append(r)
    S = pd.DataFrame(satir)
    # taban paneli (2026-12-04) iki pazar
    tk = E["taban_karar"]
    for pz in ("BIST", "ABD"):
        if (pz, tk) not in paneller:
            log_ky.info("havuz paneli %s %s", pz, tk)
            paneller[(pz, tk)] = ky_havuz_panel(FF, pz, havuz[pz], tk)
    PT = pd.concat([paneller[("BIST", tk)], paneller[("ABD", tk)]], ignore_index=True)
    PT.to_pickle(os.path.join(KY_ARA, "panel_2026-12-04.pkl"))

    # --- ESAB profili
    d_es = FF[E["profil_pazar"]][E["profil_sembol"]]
    cumalar = [g for g in d_es.index if pd.Timestamp(E["profil_bas"]) <= g <= pd.Timestamp(E["profil_son"]) and g.dayofweek == 4]
    prof = [ky_hisse(d_es, g, (E["profil_N"],)) for g in cumalar]

    # --- uç denetimi
    uc = ky_uc(d_es)
    if uc["yanlis"] and uc.get("kirilim_oncesi_cuma"):
        uc["oncesi_olcu"] = ky_hisse(d_es, uc["kirilim_oncesi_cuma"])

    # --- taban dağılımı
    ref = S[(S["kod"] == E["ref_kod"]) & (S["karar"] == E["ref_gun"])].iloc[0]
    taban: List[Dict[str, Any]] = []
    for pz in ("BIST", "ABD"):
        P = paneller[(pz, tk)]
        v3 = P["v3"].map(lambda z: z is True)
        for m in KY_OLCU + ["ABSNET"]:
            for N in E["N"]:
                if m == "ABSNET":
                    s, rv = P[f"NET_{N}"].abs(), abs(float(ref[f"NET_{N}"]))
                else:
                    s, rv = P[f"{m}_{N}"], float(ref[f"{m}_{N}"])
                s = pd.to_numeric(s, errors="coerce")
                q = s.dropna().quantile(list(E["yuzdelik"])).tolist() if s.notna().any() else [np.nan] * 4
                le = s <= rv
                t = {"pazar": pz, "olcu": m, "N": N, "n": int(s.notna().sum()), "ref": rv,
                     **{f"q{int(p * 100)}": q[i] for i, p in enumerate(E["yuzdelik"])},
                     "le_ref": int(le.sum()), "le_ref_v3": int((le & v3).sum())}
                if m == "KSAY":
                    ge = s >= rv
                    t.update(ge_ref=int(ge.sum()), ge_ref_v3=int((ge & v3).sum()))
                taban.append(t)
    TB = pd.DataFrame(taban)
    say = {pz: {"havuz": len(havuz[pz]), "olculen_6": int(paneller[(pz, tk)]["KMED_6"].notna().sum()),
                "v2": int(paneller[(pz, tk)]["v2"].sum()), "v3": int(paneller[(pz, tk)]["v3"].map(lambda z: z is True).sum()),
                "v2_ve_v3": int((paneller[(pz, tk)]["v2"] & paneller[(pz, tk)]["v3"].map(lambda z: z is True)).sum())} for pz in ("BIST", "ABD")}
    # yeniden üretim: v2 süzgeçli BÖLGE (csv 'bolge') kümesi, süzgeçsiz v2 kümesinin alt kümesi olmalı
    hcsv = pd.read_csv(KY_HAVUZ_CSV)
    for pz in ("BIST", "ABD"):
        b = set(hcsv.loc[(hcsv["pazar"] == pz) & (hcsv["havuz"].astype(str).str.lower() == "true") & (hcsv["bolge"].astype(str).str.lower() == "true"), "sembol"])
        P = paneller[(pz, tk)]
        biz = set(P.loc[P["v2"], "sembol"])
        say[pz]["csv_bolge"] = len(b)
        say[pz]["csv_bolge_alt_kume"] = bool(b <= biz)
        say[pz]["csv_bolge_eksik"] = sorted(b - biz)
        if len(b) != E["v2_bolge_say"][pz]:
            raise KYHata(f"{pz} csv BÖLGE sayısı {len(b)} != {E['v2_bolge_say'][pz]}")

    # --- scratch json
    _ky_json(os.path.join(KY_ARA, "ornekler_yatay.json"), S.to_dict(orient="records"))
    _ky_json(os.path.join(KY_ARA, "profil_esab.json"), prof)
    _ky_json(os.path.join(KY_ARA, "taban_2026-12-04.json"), {"say": say, "taban": TB.to_dict(orient="records")})
    _ky_json(os.path.join(KY_ARA, "uc_esab.json"), {k: v for k, v in uc.items() if k != "tablo"})

    metin = ky_rapor(S, prof, uc, TB, say)
    _ky_yaz(rapor_yol, metin)
    log_ky.info("rapor yazıldı: %s", rapor_yol)
    return {"S": S, "prof": prof, "uc": uc, "TB": TB, "say": say}


def ky_rapor(S: pd.DataFrame, prof: List[Dict[str, Any]], uc: Dict[str, Any], TB: pd.DataFrame, say: Dict[str, Any]) -> str:
    E = KY_ESIK
    L: List[str] = [f"# KÜÇÜK MUM — HAFTALIK DESTEK = YATAY BANT, 1. tur BETİMLEME (karar günleri örnek dosyasından; üretim {pd.Timestamp.now(tz='UTC').strftime('%Y-%m-%d %H:%M')} UTC)", "",
                    "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YATAY_IS_TANIMI_2026-12-06.md. Kod: arastirma_cikti/oneri/kucuk_mum_yatay.py `betim`.",
                    "Yalnız betimleme: getiri / sonrası hesaplanmadı; kural ve eşik önerisi yok. Ölçü tanımları kodun başındadır.",
                    "Havuz: kucuk_mum_sirala_v2_2026-12-05.csv havuz = True (BIST 429, ABD 2.270); bugünün havuzu, geçmiş tarihlerde de aynı küme "
                    "(hayatta kalma ve evren sınırı). Parantez içi sayı: havuz yüzdeliği (ölçüsü KESİN küçük hisselerin yüzdesi). "
                    "TEHOL 2024 karar günleri için BIST seti (2024-12-04 başlangıç) yetmez: tehol_gunluk.pkl, yalnız ham değer.", ""]
    # 1) uç denetimi
    L += ["## 1. Uç denetimi (ESAB günlük, ham fiyat)", ""]
    L.append(f"Kırılım günü (kapanış > önceki 15 işlem gününün en yüksek kapanışı; 2026-10-12 sonrası ilk gün): **{uc['kirilim']}** "
             f"(kapanış {_f(uc.get('kirilim_kapanis'))}, önceki 15 gün en yüksek {_f(uc.get('kirilim_once15_max'))}).")
    if uc["yanlis"]:
        L.append(f"**UÇ OKUMASI YANLIŞ**: kırılım {uc['kirilim']} <= 2026-10-23. Kırılımdan önceki son Cuma: {uc.get('kirilim_oncesi_cuma')} (ölçüleri §2'de ek satır).")
    else:
        L.append("Kırılım 2026-10-23'ten sonra: 1. dairenin ucu (bölge_son 2026-10-27, zorunlu karar 2026-10-23) veriyle çelişmiyor.")
    L += ["", "2026-10-12 .. 2026-10-30 kapanışlar: " + "; ".join(f"{g[5:]} {_f(v)}" for g, v in uc["kapanis_12_30"]), "",
          "| Gün | Açılış | En yüksek | En düşük | Kapanış | Hacim |", "|---|---|---|---|---|---|"]
    for g, r in uc["tablo"].iterrows():
        hacim = f"{int(r['Volume']):,}".replace(",", ".")   # yalnız hacmin binlik ayırıcısı (ondalık virgüllere dokunmaz)
        L.append(f"| {g.date()} | {_f(r['Open'])} | {_f(r['High'])} | {_f(r['Low'])} | {_f(r['Close'])} | {hacim} |")
    # 2) örnek tablosu
    L += ["", "## 2. Örnekler: mevcut kurallar", "",
          "| Örnek | Tür | Karar | v2 | K4_SAY | K4_MAX | KUTU4 | v3 günlük | G5_MED | G5_MAX | Gövde5 ort. % | Gövde5 max % | Veri |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ek = []
    if uc.get("oncesi_olcu"):
        x = dict(uc["oncesi_olcu"]); x.update(kod="ESAB_B1 (kırılım öncesi Cuma)", tur="olumlu", kaynak="ABD seti")
        ek.append(x)
    SS = pd.concat([S, pd.DataFrame(ek)], ignore_index=True) if ek else S
    for _, r in SS.iterrows():
        v2 = _gk(r.get("v2")) + (f" ({r.get('v2_kalan')})" if isinstance(r.get("v2_kalan"), str) and r.get("v2_kalan") else "")
        L.append(f"| {r['kod']} | {r.get('tur', '')} | {r['karar']} | {v2} | {_f(r.get('K4_SAY'), 0)} | {_f(r.get('K4_MAX'))} | {_f(r.get('KUTU4'))} | "
                 f"{_gk(r.get('v3'))} | {_f(r.get('G5_MED'))} | {_f(r.get('G5_MAX'))} | {_f(r.get('govde5_med'))} | {_f(r.get('govde5_max'))} | {r.get('kaynak', '')} |")
    for N in E["N"]:
        L += ["", f"### N = {N} geçerli hafta", "", "| Örnek | Karar | " + " | ".join(KY_OLCU) + " | NH % | pencere |",
              "|---|---|" + "---|" * (len(KY_OLCU) + 2)]
        for _, r in SS.iterrows():
            hucre = []
            for m in KY_OLCU:
                v = r.get(f"{m}_{N}")
                if m == "KSAY" and pd.notna(v):
                    v = int(v)
                hucre.append(_fp(v, r.get(f"pct_{m}_{N}", np.nan)))
            L.append(f"| {r['kod']} | {r['karar']} | " + " | ".join(hucre) + f" | {_f(r.get(f'NH_{N}', np.nan) * 100 if pd.notna(r.get(f'NH_{N}', np.nan)) else np.nan, 1)} | "
                     f"{r.get(f'pbas_{N}', '')} .. {r.get(f'pson_{N}', '')} {r.get(f'neden_{N}', '') or ''} |")
    # 3) ESAB profili
    N = E["profil_N"]
    L += ["", f"## 3. ESAB Cuma profili (N = {N})", "", "| Cuma | BANT | KBANT | NET | HGORT | VERIM | KMED | v2 | v3 günlük |", "|---|---|---|---|---|---|---|---|---|"]
    for r in prof:
        L.append(f"| {r['karar']} | {_f(r.get(f'BANT_{N}'))} | {_f(r.get(f'KBANT_{N}'))} | {_f(r.get(f'NET_{N}'))} | {_f(r.get(f'HGORT_{N}'))} | "
                 f"{_f(r.get(f'VERIM_{N}'))} | {_f(r.get(f'KMED_{N}'))} | {_gk(r.get('v2'))} | {_gk(r.get('v3'))} |")
    # 4) taban
    L += ["", "## 4. Taban dağılımı (karar 2026-12-04, havuz)", ""]
    for pz in ("BIST", "ABD"):
        s = say[pz]
        L.append(f"- {pz}: havuz {s['havuz']}, N = 6 ölçülen {s['olculen_6']}; v2 (süzgeçsiz ölçü) geçen {s['v2']}; v3 günlük geçen {s['v3']}; "
                 f"ikisi birden {s['v2_ve_v3']}. Yeniden üretim: csv BÖLGE (süzgeçli) {s['csv_bolge']}, süzgeçsiz v2 kümesinin alt kümesi: "
                 f"{'evet' if s['csv_bolge_alt_kume'] else 'HAYIR ' + str(s['csv_bolge_eksik'])}.")
    L += ["", f"'<= ESAB' = ölçüsü ESAB_B1 {E['ref_gun']} değerine eşit ya da küçük hisse sayısı; '+v3' = bunlardan v3 günlük şartını da geçen. "
          "KSAY için ek '>= ESAB'. ABSNET = |NET| (ek satır).", ""]
    for pz in ("BIST", "ABD"):
        L += [f"### {pz}", "", "| Ölçü | N | n | %5 | %10 | %20 | %50 | ESAB_B1 | <= ESAB | +v3 |", "|---|---|---|---|---|---|---|---|---|---|"]
        for _, t in TB[TB["pazar"] == pz].iterrows():
            ekx = f" (>= {int(t['ge_ref'])}; +v3 {int(t['ge_ref_v3'])})" if t["olcu"] == "KSAY" and pd.notna(t.get("ge_ref")) else ""
            L.append(f"| {t['olcu']} | {t['N']} | {t['n']} | {_f(t['q5'])} | {_f(t['q10'])} | {_f(t['q20'])} | {_f(t['q50'])} | {_f(t['ref'])} | "
                     f"{int(t['le_ref'])}{ekx} | {int(t['le_ref_v3'])} |")
        L.append("")
    L += ["## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"] + [f"| {k} | {y} | {z} |" for k, y, z in KY_KONTROL_TABLO]
    L += ["", "## HATA", ""] + [f"- {h}" for h in KY_HATA] + [""]
    return "\n".join(L)


# ============================================================ 6) ÇAKIŞMA KAPISI + ANA
def _cakisma_kontrol_ky(_once=_CK_ONCE_KY, _dosya="kucuk_mum_yatay.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_KY", "_CK_KAYIT", "_cakisma_kontrol_ky", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "glob", "logging", "argparse", "traceback", "annotations", "Any", "Dict", "List", "Optional",
           "Tuple", "KMH", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ky()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KY_SURUM)
    ap.add_argument("komut", choices=["test", "betim"])
    ap.add_argument("--cikti", default=None, help="rapor klasörü (varsayılan arastirma_cikti/oneri)")
    a = ap.parse_args()
    try:
        if a.cikti:
            KY_KOSU["cikti"] = os.path.abspath(a.cikti)
            os.makedirs(KY_KOSU["cikti"], exist_ok=True)
        if a.komut == "test":
            ky_test()
        else:
            ky_betim()
    except Exception as ex:
        log_ky.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
