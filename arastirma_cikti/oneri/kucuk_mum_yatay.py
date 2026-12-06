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

2. tur (EK: arastirma_cikti/oneri/KUCUK_MUM_YATAY_EK_IS_TANIMI_2026-12-06.md; çelişen yerde EK geçerli) — HAFTALIK DESTEK v4 (ADAY):
  son 6 geçerli hafta BANT_6 <= 2,00 VE |NET_6| <= 1,00; GRUP A = v4 + v3 günlük; GRUP B = v4, v3 günlük tutmuyor. Bölüm 5b.
  python arastirma_cikti/oneri/kucuk_mum_yatay.py test                  1. tur testleri + v4 testleri (8 bilinen cevap, grup, PDF dumanı)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py tara --karar 2026-12-04   kontrol kapısı -> test -> havuz (kucuk_mum_haftalik kuralı)
                                                                        -> TEYİT ÖNCESİ (scratch: R_yatay, ön csv, adaylar_teyit_oncesi.json)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py pdf --karar 2026-12-04    teyit_BIST.json + teyit_ABD.json -> csv, rapor, PDF, levhalar
  Seçenekler: --etiket (varsayılan: karar 2026-12-04 ise 2026-12-06, değilse karar günü), --cikti.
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


# ============================================================ 5b) HAFTALIK DESTEK v4 + TARAMA (EK İŞ TANIMI, 2. tur; 6 Aralık 2026)
# Bağlayıcı: arastirma_cikti/oneri/KUCUK_MUM_YATAY_EK_IS_TANIMI_2026-12-06.md (çelişen yerde ana iş tanımına üstün).
# v4 (ADAY; eşikler sabit): son 6 geçerli hafta; BANT_6 <= 2,00 VE |NET_6| <= 1,00 (ky_pencere ölçüleri, N = 6).
# GRUP A = v4 VE v3 günlük (km_son_kucuk); GRUP B = v4, v3 günlük tutmuyor (ölçülemeyen de B'dedir; not düşülür).
# Havuz: kucuk_mum_haftalik'in kendi evren / likidite / süzgeç kuralı (km_bolge_pazar havuz_b; devralma şüphe eşiği
# km_devralma_sinama ile, `bolge` koşusundaki gibi); tarihli csv'den okunmaz. Komutlar:
#   tara --karar YYYY-MM-DD [--etiket] [--cikti]  kontrol kapısı -> test (bilinen cevaplar dahil) -> havuz -> ölçü -> TEYİT ÖNCESİ
#        (scratch: R_yatay_<etiket>.pkl, kucuk_mum_yatay_teyit_oncesi_<etiket>.csv, adaylar_teyit_oncesi.json)
#   pdf  --karar YYYY-MM-DD [--etiket] [--cikti]  teyit_BIST.json + teyit_ABD.json (+ önceki teyitler) -> csv, rapor, PDF, levhalar
KY_V4: Dict[str, Any] = {
    "N": 6, "bant_max": 2.00, "net_max": 1.00, "dar_bant": 0.50,
    "pdf_A": 12, "pdf_B": 4, "yedek": 4,
    "karar_ref": "2026-12-04", "etiket_ref": "2026-12-06",
    # EK §2 bilinen cevaplar (sembol, pazar, karar, v4 beklenen); değişmez. Biri tutmazsa tarama koşmaz.
    "bilinen": [("ESAB", "ABD", "2026-10-23", True), ("ESAB", "ABD", "2026-10-16", False), ("ESAB", "ABD", "2026-12-04", False),
                ("OZYSR", "BIST", "2026-12-04", False), ("TEHOL", "BIST", "2024-12-06", True), ("TEHOL", "BIST", "2024-12-13", True),
                ("RKLB", "ABD", "2026-03-13", True), ("RKLB", "ABD", "2026-03-20", True)],
    # EK §3: ESAB 23 Eki ve RKLB GRUP B'dedir (v4 geçer, v3 günlük tutmaz); TEHOL v3'ten de geçer (A)
    "bilinen_grup": {("ESAB", "2026-10-23"): "B", ("RKLB", "2026-03-13"): "B", ("RKLB", "2026-03-20"): "B",
                     ("TEHOL", "2024-12-06"): "A", ("TEHOL", "2024-12-13"): "A"},
    "v2_bolge_ref": {"BIST": 15, "ABD": 37},          # 4 Ara v2 BÖLGE (süzgeçli) sayısı; yalnız karar_ref'te regresyon kapısı
    "dun_v3_ref": 20,                                 # 5 Ara v3 listesi ad sayısı; yalnız karar_ref'te
    "pdf_hafta": 52, "pdf_gun": 126, "pdf_sayfa": (6.0, 9.0), "pdf_font": 9, "pdf_mb": 8.0,
    "levha_gun": 120, "levha_n": 6,
}
KY_V4_ESAB = ("ESAB", "ABD")
KY_SURUM_V4 = "kucuk_mum_yatay 2.0 (2026-12-06; v4 tara / pdf)"
KY_UYARI = "Aday listesi; ölçülmüş sinyal değil; karar senin."
KY_TEYIT_SAHTE_ES = ("sahte", "devralma", "birlesme", "ihale", "spac", "listeden_cikis", "cagri", "vbts", "islem_sirasi_kapali")
KY_KOSU_V4: Dict[str, Any] = {}
KY_KONTROL_TABLO_V4 = [
    ("K1", "UYGULANMAZ", "tarama; getiri, eş ya da plasebo yok"),
    ("K2", "EVET", "km_veri_yukle --karar sonrası barı atar; ky_kes karar sonrası bar kalırsa durur; teyitli devralma yalnız ilan_tarihi <= karar; test V-T4"),
    ("K3", "EVET", "geçerli hafta km_haftalik (>= 4 gün, V>0, H>L); v3 günlük km_g5 geçerli gün; SABIT5 ks_olcu geçerli gün"),
    ("K4", "UYGULANMAZ", "olay sayımı yok; her hisse bir satır"),
    ("K5", "UYGULANMAZ", "giriş / getiri yok"),
    ("K6", "EVET", "oranlar düzeltilmiş haftalık seriden; grafik ve bant çizgileri ham fiyat (Hh / Lh); karşılaştırma hisse içi"),
    ("K7", "EVET", "evren bugünün listesi (kucuk_mum_haftalik evren kuralı); hayatta kalma sınırı raporda"),
    ("K8", "UYGULANMAZ", "bulgu / iddia yok; aday listesi"),
    ("K9", "EVET", "v4 eşikleri EK iş tanımında (commit 89cbf7b) taramadan önce sabit; KY_V4 sözlüğü; eşik oynatılmadı"),
    ("K10", "EVET", "8 bilinen cevap + grup her `test` / `tara`da; havuz kümesi 1. tur paneliyle ve v2 BÖLGE sayısıyla (karar 2026-12-04) birebir"),
    ("K11", "EVET", "havuzdaki her hissenin BANT_6 / NET_6 / v3 değeri 1. tur panelinden (bağımsız koşu) yeniden üretildi (tara meta 'panel_esit')"),
    ("K12", "EVET", "kapakta 'Aday listesi; ölçülmüş sinyal değil; karar senin.'; 'al / öneri' yok"),
    ("K13", "EVET", "çakışma kapısı + e-posta sızıntı kapısı; commit'li çıktı kapısı (git ls-files); yasak dosyalara dokunulmadı; commit yok"),
    ("K14", "UYGULANMAZ", "öneri / boyut yok"),
]
KY_HATA_V4: List[str] = [       # A1'de bulunanlar + koşu sırasında eklenenler (rapora basılır; ana model IK_HATA'ya işler)
    "A1-H1 (kendi, kod): not metinleri '; ' ile birleştiriliyor, ama dar bant ve SABIT5 notlarının içinde de '; ' vardı; PDF sayfasındaki "
    "kısa not bölünüp bozuk çıktı (duman testinde pdftotext ile görüldü). İç ayırıcı virgül yapıldı; gerçek tarama düzeltmeden sonra koşuldu.",
    "A1-H2 (kendi, gösterim): ilk duman PDF'inde kapak başlığı, sayfa 2. satırı ve günlük panel başlığı sayfa sağından taşıyordu; "
    "başlık sarıldı, not ayrı satıra alındı, panel başlıkları kısaltıldı (ölçü değişmedi).",
    "A1-H3 (önceden var, teyit dosyaları): önceki teyitlerde 'temiz' olup kaynağı açılmış sayfa olmayan adlar var (ABD CF, FDS, IMMX; "
    "'arama, açılmadı' / boş kaynak). EK §4 'önceki teyitler yeniden gönderilmez' dediği için teyide gitmedi; pdf bunları 'temiz (önceki "
    "teyit; kaynak sayfası açılmamış)' diye işaretleyip gösterir. Yeni 'temiz' tanımını karşılamıyorlar: karar ana modelin.",
    "A3-H1 (A1 kodu, EK §4 ihlali; A3'te düzeltildi): ky_pdf_sec, kaynağı açılmamış önceki 'temiz' teyitleri PDF'e alıyordu (A1-H3); "
    "EK §4 'temiz ancak açılmış kaynak sayfasıyla' der. Artık 'teyit_edilemedi' sayılır, PDF'e girmez; yerlerini sıradaki teyitli yedekler alır.",
    "A3-H2 (A1 kodu, PDF): kapak / son sayfa 44 satıra bölünüyordu; iki satırlık başlıkla ilk sayfa taştı ('metin sayfası taştı', pdf durdu). "
    "Bölme tavanı 42 yapıldı (ölçü değişmedi).",
    "A3-H3 (A1 kodu, PDF): metin sayfaları 84 karakterde sarılıyordu; büyük harf / rakam ağırlıklı satırlar (son sayfadaki gösterilmeyen "
    "ad listeleri) sayfa sağından 1-3 karakter taşıp kesiliyordu ('TRU #1' gibi). Sarma 70 karaktere indirildi (ölçü değişmedi).",
]


def _ky_b3(x: Any) -> Optional[bool]:
    """Üç değerli mantık: True / False / None (NaN, None ve başka değerler None)."""
    if x is True or (isinstance(x, np.bool_) and bool(x)):
        return True
    if x is False or (isinstance(x, np.bool_) and not bool(x)):
        return False
    return None


def ky_v4_karar(r: Any) -> Optional[bool]:
    """v4: BANT_6 <= 2,00 VE |NET_6| <= 1,00; ölçü yoksa None."""
    try:
        b, n = float(r.get("BANT_6", np.nan)), float(r.get("NET_6", np.nan))
    except Exception:
        return None
    if np.isnan(b) or np.isnan(n):
        return None
    return bool(b <= KY_V4["bant_max"] and abs(n) <= KY_V4["net_max"])


def ky_grup(v4: Any, v3: Any) -> str:
    """GRUP A = v4 ve v3 günlük; GRUP B = v4, v3 günlük tutmuyor (False ya da ölçülemedi)."""
    if _ky_b3(v4) is not True:
        return ""
    return "A" if _ky_b3(v3) is True else "B"


def ky_sirala(R: pd.DataFrame) -> pd.DataFrame:
    """Pazar pazar, A ve B ayrı: BANT_6 küçükten büyüğe (eşitlikte |NET_6|, sonra sembol). Ayıklananlar sıra almaz."""
    R = R.copy()
    R["sira"] = np.nan
    for pz in R["pazar"].dropna().unique():
        for g in ("A", "B"):
            m = (R["pazar"] == pz) & (R["grup"] == g) & (R["ayiklama"].fillna("") == "")
            H = R[m].assign(_an=lambda x: x["NET_6"].abs()).sort_values(["BANT_6", "_an", "sembol"], kind="mergesort")
            R.loc[H.index, "sira"] = np.arange(1, len(H) + 1)
    return R


def _ky_etiket(karar: str, etiket: Optional[str]) -> str:
    if etiket:
        return str(etiket)
    return KY_V4["etiket_ref"] if karar == KY_V4["karar_ref"] else karar


def _ky_v4_ayarla(karar: Optional[str], etiket: Optional[str], cikti: Optional[str]) -> Dict[str, Any]:
    """--karar / --etiket / --cikti; kucuk_mum_haftalik parametrik ayar (karar günü, evren csv'si) scratch çıktı klasörüyle."""
    import re as _re
    k = karar or KY_V4["karar_ref"]
    if not _re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(k)):
        raise KYHata(f"--karar YYYY-MM-DD olmalı: {k!r}")
    et = _ky_etiket(k, etiket)
    if not _re.fullmatch(r"[0-9A-Za-z][0-9A-Za-z._-]{0,40}", et):
        raise KYHata(f"--etiket yalnız harf / rakam / . _ - olabilir: {et!r}")
    out = os.path.abspath(cikti) if cikti else KY_KLASOR
    os.makedirs(out, exist_ok=True)
    # haftalik modülün dosya yazan yolları bu koşuda kullanılmaz; yine de scratch'e yönlenir (repo yazımı olmasın)
    KMH.km_ayarla(k, f"yatay_{et}", os.path.join(KY_ARA, "km_param"), parametrik=True)
    KY_KOSU_V4.clear()
    KY_KOSU_V4.update(karar=k, etiket=et, cikti=out, ek="" if et == KY_V4["etiket_ref"] else f"_{et}",
                      tarama_csv=dict(KMH.KM_KOSU.get("tarama_csv") or {}))
    log_ky.info("v4 ayar: karar %s, etiket %s, çıktı %s, evren csv %s", k, et, out, KY_KOSU_V4["tarama_csv"])
    return dict(KY_KOSU_V4)


def _ky_yol(ad: str) -> str:
    et, ek = KY_KOSU_V4["etiket"], KY_KOSU_V4["ek"]
    return {
        "R": os.path.join(KY_ARA, f"R_yatay_{et}.pkl"),
        "on_csv": os.path.join(KY_ARA, f"kucuk_mum_yatay_teyit_oncesi_{et}.csv"),
        "aday": os.path.join(KY_ARA, "adaylar_teyit_oncesi.json" if not ek else f"adaylar_teyit_oncesi{ek}.json"),
        "teyit_BIST": os.path.join(KY_ARA, "teyit_BIST.json" if not ek else f"teyit_BIST{ek}.json"),
        "teyit_ABD": os.path.join(KY_ARA, "teyit_ABD.json" if not ek else f"teyit_ABD{ek}.json"),
        "pdf_meta": os.path.join(KY_ARA, f"pdf_meta_{et}.json"),
        "csv": os.path.join(KY_KOSU_V4["cikti"], f"kucuk_mum_yatay_{et}.csv"),
        "rapor": os.path.join(KY_KOSU_V4["cikti"], f"KUCUK_MUM_YATAY_{et}.md"),
        "pdf": os.path.join(KY_KOSU_V4["cikti"], f"KUCUK_MUM_YATAY_GRAFIK_{et}.pdf"),
        "levha": os.path.join(KY_SCR, "kucuk", "levha"),
    }[ad]


def _ky_cikti_kapisi(yollar: List[str]) -> None:
    """Commit'li çıktının üzerine yazılmaz (git ls-files kapısı; kucuk_mum_haftalik._km_git_izli)."""
    for y in yollar:
        if os.path.exists(y) and KMH._km_git_izli(y):
            raise KYHata(f"commit'li çıktının üzerine yazılmaz: {y} (--etiket ya da --cikti ile başka ad verin)")


# ---------------------------------------------------------------- test (bilinen cevaplar + sentetik + PDF dumanı)
def ky_test_v4() -> Dict[str, Any]:
    sonuc: List[Dict[str, Any]] = []

    def kontrol(ad: str, kosul: bool, deger: Any) -> None:
        sonuc.append({"test": ad, "gecti": bool(kosul), "deger": deger})
        log_ky.info("%s %s: %s", "GEÇTİ" if kosul else "KALDI", ad, deger)

    # V-T1 eşik sınırları (eşit geçer, üstü kalır, ölçü yoksa None)
    kontrol("V-T1 eşik sınırı", ky_v4_karar({"BANT_6": 2.0, "NET_6": -1.0}) is True and ky_v4_karar({"BANT_6": 2.0001, "NET_6": 0}) is False
            and ky_v4_karar({"BANT_6": 1.0, "NET_6": 1.0001}) is False and ky_v4_karar({"BANT_6": np.nan, "NET_6": 0}) is None, "")
    # V-T2 grup
    kontrol("V-T2 grup", ky_grup(True, True) == "A" and ky_grup(True, False) == "B" and ky_grup(True, None) == "B"
            and ky_grup(False, True) == "" and ky_grup(None, True) == "", "")
    # V-T3 sentetik: yatay zikzak bant geçer, azar azar kayan kalır
    karar = pd.Timestamp("2026-12-04")
    z, k = ky_hisse(_ky_sentetik(1, "zikzak"), karar, (6,)), ky_hisse(_ky_sentetik(2, "kayan"), karar, (6,))
    kontrol("V-T3 zikzak bant v4 geçer, kayan seri v4 kalır", ky_v4_karar(z) is True and ky_v4_karar(k) is False,
            {"zikzak": (z.get("BANT_6"), z.get("NET_6")), "kayan": (k.get("BANT_6"), k.get("NET_6"))})
    # V-T4 karar sonrası bar v4'ü değiştirmez
    d = _ky_sentetik(3, "kayan")
    k2 = pd.Timestamp("2026-11-13")
    ek = d.copy(); ek.loc[ek.index > k2, ["High", "Low", "Close", "Adj Close", "Open"]] *= 0.5
    a, b = ky_hisse(d, k2, (6,)), ky_hisse(ek, k2, (6,))
    kontrol("V-T4 karar sonrası bar v4 ölçüsünü değiştirmez", a.get("BANT_6") == b.get("BANT_6") and a.get("NET_6") == b.get("NET_6")
            and a["son_bar"] == "2026-11-13", (a.get("BANT_6"), b.get("BANT_6")))
    # V-T5 sıralama: pazar pazar, A / B ayrı, BANT_6 küçükten; ayıklanan sıra almaz
    T = pd.DataFrame({"sembol": ["X1", "X2", "X3", "X4", "Y1"], "pazar": ["ABD"] * 4 + ["BIST"], "grup": ["A", "A", "B", "A", "A"],
                      "BANT_6": [1.5, 0.9, 0.5, 0.7, 1.9], "NET_6": [0.1, 0.2, 0.3, 0.0, 0.0], "ayiklama": ["", "", "", "devralma", ""]})
    S = ky_sirala(T).set_index("sembol")["sira"]
    kontrol("V-T5 sıra", S["X2"] == 1 and S["X1"] == 2 and S["X3"] == 1 and pd.isna(S["X4"]) and S["Y1"] == 1, S.to_dict())
    # V-T6 teyit okuma: biçimler ve durum eş anlamlıları
    t = _ky_teyit_norm({"AAA": {"durum": "temiz", "kaynak": "https://x.y/z"}, "BBB": {"durum": "devralma", "kaynak": "https://q"},
                        "CCC": {"durum": "temiz", "kaynak": "arama (WebSearch, acilmadi)"}})
    t2 = _ky_teyit_norm({"pazar": "BIST", "sonuc": [{"sembol": "ddd", "durum": "teyit_edilemedi", "kaynak": ""}]})
    kontrol("V-T6 teyit biçimi", t["AAA"]["durum"] == "temiz" and t["AAA"]["acik"] and t["BBB"]["durum"] == "sahte"
            and t["CCC"]["durum"] == "temiz" and not t["CCC"]["acik"] and t2["DDD"]["durum"] == "teyit_edilemedi",
            {s: (v["durum"], v["acik"]) for s, v in {**t, **t2}.items()})
    # V-T7 bilinen cevaplar (EK §2) ve grup (EK §3): gerçek veri
    bil: List[Dict[str, Any]] = []
    try:
        FF = ky_veri()
        tehol = KMH._km_tehol()
        for s, pz, gun, bek in KY_V4["bilinen"]:
            dd, kay = ky_seri(FF, pz, s, gun, tehol)
            if dd is None:
                kontrol(f"V-T7 {s} {gun} v4 = {bek}", False, f"veri yok ({kay})"); continue
            r = ky_hisse(dd, gun, (6,))
            v4 = ky_v4_karar(r)
            g = ky_grup(v4, r.get("v3"))
            gb = KY_V4["bilinen_grup"].get((s, gun))
            x = {"BANT_6": r.get("BANT_6"), "NET_6": r.get("NET_6"), "v4": v4, "v3": r.get("v3"), "G5_MED": r.get("G5_MED"),
                 "grup": g, "grup_beklenen": gb, "veri": kay}
            bil.append({"sembol": s, "pazar": pz, "karar": gun, "beklenen": bek, **x})
            kontrol(f"V-T7 {s} {gun} v4 = {'GEÇER' if bek else 'KALIR'}" + (f", grup {gb}" if gb else ""),
                    v4 is bek and (gb is None or g == gb), x)
    except Exception as ex:
        kontrol("V-T7 bilinen cevaplar (gerçek veri)", False, f"{type(ex).__name__}: {ex}")
    # V-T8 PDF dumanı (sentetik; scratch/duman): sayfa sayısı, Türkçe metin, soru, e-posta yok
    try:
        dm = ky_pdf_duman()
        kontrol("V-T8 PDF dumanı", dm["ok"], dm)
    except Exception as ex:
        kontrol("V-T8 PDF dumanı", False, f"{type(ex).__name__}: {ex}\n{traceback.format_exc()[-600:]}")
    hepsi = all(x["gecti"] for x in sonuc)
    out = {"hepsi": hepsi, "testler": sonuc, "bilinen": bil, "surum": KY_SURUM_V4, "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    yol = os.path.join(KY_ARA, f"test_v4_{pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ')}.json")
    _ky_json(yol, out)
    log_ky.info("test v4 %s: %d / %d geçti; %s", "GEÇTİ" if hepsi else "KALDI", sum(x["gecti"] for x in sonuc), len(sonuc), yol)
    if not hepsi:
        kalan = [x["test"] for x in sonuc if not x["gecti"]]
        raise KYHata(f"test v4 KALDI: {kalan} (tarama koşmaz; eşik oynatılmaz)")
    return out


# ---------------------------------------------------------------- havuz (kucuk_mum_haftalik kuralı) ve ölçü
def ky_havuz_hesap() -> Tuple[Dict[str, pd.DataFrame], Dict[str, Dict[str, pd.DataFrame]], Dict[str, Any]]:
    """kucuk_mum_haftalik'in kendi evren / likidite / süzgeç kuralı: km_bolge_pazar(pz, esik) -> havuz_b (bolge = v2 BÖLGE).
    esik = km_devralma_sinama (bilinen örnek sınaması; sabit karar gününde), `bolge` koşusundaki gibi."""
    with KMH._km_test_baglam():
        FA, _ = KMH.km_veri_yukle("ABD")
        sin = KMH.km_devralma_sinama(FA)
        del FA
    esik = float(sin["esik"])
    if not sin.get("tuttu"):
        KY_HATA_V4.append(f"devralma şüphe eşiği bilinen örnek sınamasını tutmadı; kural yazıldığı gibi {esik} ({sin.get('sapma')})")
    T: Dict[str, pd.DataFrame] = {}
    FF: Dict[str, Dict[str, pd.DataFrame]] = {}
    dur: Dict[str, Any] = {"devr_esik": esik, "devr_tuttu": bool(sin.get("tuttu"))}
    for pz in ("BIST", "ABD"):
        t, d, _S, F = KMH.km_bolge_pazar(pz, esik)
        T[pz], FF[pz] = t, F
        dur[pz] = {"evren_kaynak": d.get("evren_kaynak"), "evren": int(len(t)), "sart_b": int(t["sart_b"].sum()),
                   "suz_devralma_b": int(t["suz_devralma_b"].sum()), "suz_asiri_dar_b": int(t["suz_asiri_dar_b"].sum()),
                   "havuz_b": int(t["havuz_b"].sum()), "bolge": int(t["bolge"].sum()),
                   "suz_devralma_b_ad": sorted(t.loc[t["suz_devralma_b"], "sembol"]),
                   "suz_asiri_dar_b_ad": sorted(t.loc[t["suz_asiri_dar_b"], "sembol"])}
        log_ky.info("havuz %s: evren %d, şart %d, devralma şüphe %d, aşırı dar %d, havuz %d, v2 BÖLGE %d", pz, dur[pz]["evren"],
                    dur[pz]["sart_b"], dur[pz]["suz_devralma_b"], dur[pz]["suz_asiri_dar_b"], dur[pz]["havuz_b"], dur[pz]["bolge"])
    return T, FF, dur


def _ky_onceki_v3(karar: pd.Timestamp) -> Tuple[Optional[str], List[Tuple[str, str]]]:
    """Karar haftasının v3 listesi (kucuk_mum_bolge_gunluk_son_<YYYY-MM-DD>.csv; etiket tarihi <= karar + 1 olan en son dosya)."""
    import re as _re
    desen = _re.compile(r"kucuk_mum_bolge_gunluk_son_(\d{4}-\d{2}-\d{2})\.csv$")
    aday = []
    for f in os.listdir(KY_KLASOR):
        m = desen.match(f)
        if m and pd.Timestamp(m.group(1)) <= karar + pd.Timedelta(days=1):
            aday.append((pd.Timestamp(m.group(1)), f))
    if not aday:
        return None, []
    t, f = max(aday)
    G = pd.read_csv(os.path.join(KY_KLASOR, f))
    G = G[G["v3_liste"].astype(str).str.lower() == "true"]
    if "bolge_sira" in G.columns:
        G = G.assign(_pz=G["pazar"].map({"BIST": 0, "ABD": 1})).sort_values(["_pz", "bolge_sira"])
    return f, [(str(p), str(s).upper()) for p, s in zip(G["pazar"], G["sembol"])]


def _ky_teyit_norm(X: Any) -> Dict[str, Dict[str, Any]]:
    """Teyit kaydı biçimleri -> {SEMBOL: {durum (temiz / sahte / teyit_edilemedi), kaynak, acik, ilan_tarihi, not}}.
    Biçimler: {"SEMBOL": {...}} ya da {"pazar", "sonuc": [{"sembol", ...}]}. 'acik' = kaynak bir sayfa adresi ve 'açılmadı' notu yok."""
    out: Dict[str, Dict[str, Any]] = {}
    if isinstance(X, dict) and isinstance(X.get("sonuc"), list):
        X = {str(k.get("sembol", "")).strip().upper(): k for k in X["sonuc"] if isinstance(k, dict)}
    if not isinstance(X, dict):
        raise KYHata("teyit biçimi geçersiz (sözlük değil)")
    for s, v in X.items():
        if str(s).startswith("_") or not str(s).strip():
            continue
        if not isinstance(v, dict):
            raise KYHata(f"teyit: {s} kaydı sözlük değil")
        d0 = str(v.get("durum", "")).strip().lower()
        durum = "temiz" if d0 == "temiz" else ("sahte" if d0 in KY_TEYIT_SAHTE_ES else
                                               ("teyit_edilemedi" if d0 in ("teyit_edilemedi", "") else None))
        if durum is None:
            raise KYHata(f"teyit: {s} durumu geçersiz: {d0!r}")
        kay = str(v.get("kaynak", "") or "").strip()
        acik = bool(kay.lower().startswith("http")) and ("acilmadi" not in kay.lower()) and ("açılmadı" not in kay.lower())
        out[str(s).strip().upper()] = {"durum": durum, "durum_ham": d0, "kaynak": kay, "acik": acik,
                                       "ilan_tarihi": str(v.get("ilan_tarihi", "") or ""), "not": str(v.get("not", "") or "")}
    return out


def ky_teyit_onceki() -> Dict[str, Dict[str, Dict[str, Any]]]:
    """Önceki teyitler (EK §4): KM_SCR/kucuk/sirala/teyit.json ({pazar: {...}}), teyit2_BIST.json, teyit2_ABD.json. Sonraki yazılan geçerli."""
    kl = os.path.join(KY_SCR, "kucuk", "sirala")
    out: Dict[str, Dict[str, Dict[str, Any]]] = {"BIST": {}, "ABD": {}}
    y1 = os.path.join(kl, "teyit.json")
    if os.path.exists(y1):
        T = json.load(open(y1, encoding="utf-8"))
        for pz in ("BIST", "ABD"):
            for s, v in _ky_teyit_norm(T.get(pz) or {}).items():
                out[pz][s] = {**v, "dosya": "sirala/teyit.json"}
    else:
        log_ky.warning("önceki teyit dosyası yok: %s", y1)
    for pz in ("BIST", "ABD"):
        y2 = os.path.join(kl, f"teyit2_{pz}.json")
        if not os.path.exists(y2):
            log_ky.warning("önceki teyit dosyası yok: %s", y2); continue
        X = json.load(open(y2, encoding="utf-8"))
        if isinstance(X, dict) and isinstance(X.get(pz), dict):
            X = X[pz]
        if isinstance(X, dict) and X.get("pazar") and str(X["pazar"]).upper() != pz:
            raise KYHata(f"önceki teyit {y2}: pazar alanı {X['pazar']!r} != {pz}")
        for s, v in _ky_teyit_norm(X).items():
            out[pz][s] = {**v, "dosya": f"sirala/teyit2_{pz}.json"}
    return out


KY_CSV_SUTUN = ["pazar", "sembol", "grup", "sira", "v4", "v3", "BANT_6", "NET_6", "KBANT_6", "VERIM_6", "KMED_6", "KSAY_6", "KMAX_6",
                "HGORT_6", "HGMAX_6", "NH_6", "P_6", "pbas_6", "pson_6", "G5_MED", "G5_MAX", "v3_neden", "govde5_med", "govde5_max",
                "v2", "v2_bolge", "K4_SAY", "K4_MAX", "KUTU4", "v2_kalan", "BANT_4", "NET_4", "BANT_8", "NET_8",
                "sabit5", "sabit5_oran", "adim_kaba", "dar_bant", "ayiklama", "notlar", "dun_v3", "dun_v3_sira", "teyit_gerek", "teyit_onceki",
                "teyit_durumu", "teyit_kaynak", "pdf", "kapanis", "likidite", "son_bar", "neden_6"]


def ky_tara() -> Dict[str, Any]:
    """EK §4: kontrol kapısı -> test (bilinen cevaplar) -> havuz -> v4 / v3 ölçü -> ayıklama -> sıra -> teyit listesi (TEYİT ÖNCESİ)."""
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KY_KONTROL)
    log_ky.info("tara: kontrol kapısı açık (%d madde): %s", kap["n"], KY_KONTROL)
    karar_s = KY_KOSU_V4["karar"]
    karar = pd.Timestamp(karar_s)
    ref = karar_s == KY_V4["karar_ref"]
    km_karar = KMH.KM_ESIK["karar_son"]
    ky_test()                       # 1. tur testleri (sabit karar gününde)
    tv4 = ky_test_v4()              # bilinen cevaplar; biri tutmazsa burada durur
    KMH.km_karar_ayarla(km_karar)   # test bağlamı sonrası koşunun karar günü (güvence)
    T, FF, dur = ky_havuz_hesap()
    # veri karar gününe ulaşıyor mu (haftalik `hafta` kapısıyla aynı pay)
    for pz in ("BIST", "ABD"):
        pay = float(np.mean([bool(d.index.max() == karar) for d in FF[pz].values()])) if FF[pz] else 0.0
        dur[pz]["karar_gunu_son_bar_payi"] = pay
        if pay < KMH.KM_INDIR["karar_pay_min"]:
            raise KYHata(f"{pz} verisi karar gününe ulaşmıyor (son barı {karar_s} olan sembol payı {pay:.1%})")
    # havuz kümesi 1. tur paneliyle aynı mı (karar_ref)
    panel_yol = os.path.join(KY_ARA, f"panel_{karar_s}.pkl")
    PN = pd.read_pickle(panel_yol) if os.path.exists(panel_yol) else None
    rows: List[Dict[str, Any]] = []
    for pz in ("BIST", "ABD"):
        t = T[pz]
        H = t[t["havuz_b"]]
        if ref:
            if dur[pz]["bolge"] != KY_V4["v2_bolge_ref"][pz]:
                raise KYHata(f"{pz} v2 BÖLGE {dur[pz]['bolge']} != {KY_V4['v2_bolge_ref'][pz]} (karar {karar_s} regresyonu)")
            if dur[pz]["havuz_b"] != KY_ESIK["havuz_say"][pz]:
                raise KYHata(f"{pz} havuz {dur[pz]['havuz_b']} != {KY_ESIK['havuz_say'][pz]} (karar {karar_s} regresyonu)")
        if PN is not None:
            ps = set(PN.loc[PN["pazar"] == pz, "sembol"].astype(str))
            hs = set(H["sembol"].astype(str))
            dur[pz]["panel_ayni_kume"] = bool(ps == hs)
            dur[pz]["panel_fark"] = {"yalniz_panel": sorted(ps - hs), "yalniz_havuz": sorted(hs - ps)}
            if ps != hs:
                raise KYHata(f"{pz} havuz kümesi 1. tur panelinden farklı: {dur[pz]['panel_fark']}")
        bolge = set(t.loc[t["bolge"], "sembol"])
        lik = dict(zip(t["sembol"], t["likidite"]))
        kap_ = dict(zip(t["sembol"], t["kapanis"]))
        for s in H["sembol"]:
            d = FF[pz].get(s)
            try:
                r = ky_hisse(d, karar, (4, 6, 8)) if d is not None else {"neden": "veri_yok"}
            except Exception as ex:
                log_ky.warning("tara %s %s: %s", pz, s, ex)
                r = {"neden": f"hata {type(ex).__name__}: {ex}"}
            r.update(pazar=pz, sembol=s, v2_bolge=bool(s in bolge), likidite=lik.get(s), kapanis=kap_.get(s), havuz=True)
            rows.append(r)
    R = pd.DataFrame(rows)
    R["v4"] = [ky_v4_karar(r) for _, r in R.iterrows()]
    R["v3"] = pd.Series([_ky_b3(z) for z in R["v3"]], index=R.index, dtype=object)
    R["v4"] = pd.Series([_ky_b3(z) for z in R["v4"]], index=R.index, dtype=object)
    R["grup"] = [ky_grup(a, b) for a, b in zip(R["v4"], R["v3"])]
    # panel eşitliği (K11): BANT_6, NET_6, v3 aynı mı
    if PN is not None:
        M = R.merge(PN[["pazar", "sembol", "BANT_6", "NET_6", "v3"]], on=["pazar", "sembol"], suffixes=("", "_pn"), how="left")
        fb = (M["BANT_6"] - M["BANT_6_pn"]).abs().max(); fn = (M["NET_6"] - M["NET_6_pn"]).abs().max()
        v3f = int(sum(1 for a, b in zip(M["v3"], M["v3_pn"]) if _ky_b3(a) is not _ky_b3(b)))
        dur["panel_esit"] = {"BANT_6_max_fark": float(fb) if pd.notna(fb) else None, "NET_6_max_fark": float(fn) if pd.notna(fn) else None,
                             "v3_farkli": v3f}
        if (pd.notna(fb) and fb > 1e-9) or (pd.notna(fn) and fn > 1e-9) or v3f:
            raise KYHata(f"havuz ölçüleri 1. tur panelinden farklı: {dur['panel_esit']}")
    # ESAB (bilgi satırı) ve 5 Aralık v3 listesi (havuz dışında kalırsa yine ölçülür)
    v3_dosya, dun = _ky_onceki_v3(karar)
    if ref and len(dun) != KY_V4["dun_v3_ref"]:
        raise KYHata(f"5 Aralık v3 listesi {len(dun)} ad (beklenen {KY_V4['dun_v3_ref']}): {v3_dosya}")
    ekler = [(KY_V4_ESAB[1], KY_V4_ESAB[0])] + dun
    for pz, s in ekler:
        if ((R["pazar"] == pz) & (R["sembol"] == s)).any():
            continue
        d = FF[pz].get(s)
        r = ky_hisse(d, karar, (4, 6, 8)) if d is not None else {"neden": "veri_yok"}
        v4 = ky_v4_karar(r)
        v3 = _ky_b3(r.get("v3"))
        r.update(pazar=pz, sembol=s, v2_bolge=False, havuz=False, v4=v4, v3=v3, grup="", notlar="havuz dışı (bilgi satırı)")
        R = pd.concat([R, pd.DataFrame([r])], ignore_index=True)
    R["havuz"] = R["havuz"].fillna(False).astype(bool)
    R["v2_bolge"] = R["v2_bolge"].fillna(False).astype(bool)
    R["v3"] = pd.Series([_ky_b3(z) for z in R["v3"]], index=R.index, dtype=object)
    R["v4"] = pd.Series([_ky_b3(z) for z in R["v4"]], index=R.index, dtype=object)
    dun_sira = {(p, s): i + 1 for i, (p, s) in enumerate(dun)}
    R["dun_v3"] = [(p, s) in dun_sira for p, s in zip(R["pazar"], R["sembol"])]
    R["dun_v3_sira"] = [dun_sira.get((p, s), np.nan) for p, s in zip(R["pazar"], R["sembol"])]
    # ayıklama: teyitli devralmalar (ilan <= karar); SABIT5 ve olağan dışı dar bant işaretleri (ks_olcu, kucuk_mum_sirala)
    import kucuk_mum_sirala as KS
    R["ayiklama"] = ""
    if "notlar" not in R.columns:
        R["notlar"] = ""
    R["notlar"] = R["notlar"].fillna("")
    devr: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        devr[pz] = KMH.km_devralma_cikar(pz, karar)
        m = (R["pazar"] == pz) & R["sembol"].isin(devr[pz]) & R["havuz"]
        R.loc[m, "ayiklama"] = "teyitli devralma (kucuk_mum_devralma.csv)"
    R["sabit5"] = False; R["sabit5_oran"] = np.nan; R["adim_kaba"] = False
    ilgi = R["v4"].eq(True) | R["dun_v3"] | ((R["pazar"] == KY_V4_ESAB[1]) & (R["sembol"] == KY_V4_ESAB[0]))
    for i in R.index[ilgi]:
        d = FF[R.at[i, "pazar"]].get(R.at[i, "sembol"])
        if d is None:
            continue
        o = KS.ks_olcu(d, karar)
        R.at[i, "sabit5"] = bool(o.get("sabit5", False)); R.at[i, "sabit5_oran"] = o.get("sabit5_oran", np.nan)
        R.at[i, "adim_kaba"] = bool(o.get("adim_kaba", False))
    R["dar_bant"] = R["BANT_6"] < KY_V4["dar_bant"]

    def _not(r: pd.Series) -> str:
        n = [x for x in str(r["notlar"]).split("; ") if x]
        if r["dar_bant"]:
            n.append("olağan dışı dar bant (BANT_6 < 0,50, PDF'e yalnız teyit 'temiz' ise)")
        if r["sabit5"]:
            n.append("SABIT5 (son 5 gün kapanış bandı < %0,5, teyide gider)")
        if r["grup"] == "B" and _ky_b3(r["v3"]) is None:
            n.append("v3 günlük ölçülemedi")
        if r["adim_kaba"]:
            n.append("fiyat adımı kaba")
        return "; ".join(n)
    R["notlar"] = [_not(r) for _, r in R.iterrows()]
    R = ky_sirala(R)
    # teyit listesi (EK §4): A ilk 12 + B ilk 4 + yedek sıradaki 4'er; SABIT5 (A / B) da teyide gider; önceki teyitler hariç
    onceki = ky_teyit_onceki()
    E = KY_V4
    R["teyit_gerek"] = False
    R["teyit_onceki"] = ""
    teyit: Dict[str, List[str]] = {}
    for pz in ("BIST", "ABD"):
        m0 = (R["pazar"] == pz) & (R["ayiklama"] == "")
        A_ = (m0 & (R["grup"] == "A") & (R["sira"] <= E["pdf_A"] + E["yedek"]))
        B_ = (m0 & (R["grup"] == "B") & (R["sira"] <= E["pdf_B"] + E["yedek"]))
        S_ = m0 & R["grup"].isin(["A", "B"]) & R["sabit5"]
        hedef = R[A_ | B_ | S_].assign(_g=lambda x: x["grup"].map({"A": 0, "B": 1})).sort_values(["_g", "sira"])
        R.loc[hedef.index, "teyit_gerek"] = True
        for i in hedef.index:
            s = R.at[i, "sembol"]
            if s in onceki[pz]:
                v = onceki[pz][s]
                R.at[i, "teyit_onceki"] = f"{v['durum']} ({v['dosya']}{'' if v['acik'] else '; kaynak sayfası açılmamış'})"
        teyit[pz] = [s for s in hedef["sembol"] if s not in onceki[pz]]
    R["teyit_durumu"] = np.where(R["teyit_gerek"], np.where(R["teyit_onceki"] != "", "önceki teyit", "teyit bekliyor"), "")
    # sayılar
    say: Dict[str, Any] = {}
    for pz in ("BIST", "ABD"):
        P = R[(R["pazar"] == pz) & R["havuz"]]
        ok = P["ayiklama"] == ""
        say[pz] = {"havuz": int(len(P)), "olculen_6": int(P["BANT_6"].notna().sum()), "v4": int(P["v4"].eq(True).sum()),
                   "v4_ayiklanan": int((P["v4"].eq(True) & ~ok).sum()), "A": int((ok & (P["grup"] == "A")).sum()),
                   "B": int((ok & (P["grup"] == "B")).sum()), "B_v3_olculemedi": int((ok & (P["grup"] == "B") & P["v3"].isna()).sum()),
                   "v3": int(P["v3"].eq(True).sum()), "dar_bant_v4": int((ok & P["grup"].isin(["A", "B"]) & P["dar_bant"]).sum()),
                   "sabit5_v4": int((ok & P["grup"].isin(["A", "B"]) & P["sabit5"]).sum()),
                   "v2_bolge": int(P["v2_bolge"].sum()), "v2_bolge_v4": int((P["v2_bolge"] & P["v4"].eq(True)).sum()),
                   "v2_bolge_v4_ad": sorted(P.loc[P["v2_bolge"] & P["v4"].eq(True), "sembol"]),
                   "v2_bolge_v4_degil_ad": sorted(P.loc[P["v2_bolge"] & ~P["v4"].eq(True), "sembol"]),
                   "ayiklanan_devralma": sorted(P.loc[~ok & P["v4"].eq(True), "sembol"]),
                   "devralma_csv_havuzda": sorted(P.loc[~ok, "sembol"]),
                   "teyit_yeni": len(teyit[pz]), "teyit_hedef": int((R["pazar"].eq(pz) & R["teyit_gerek"]).sum())}
    # dünkü 20 ve ESAB satırları
    D20 = R[R["dun_v3"]].sort_values("dun_v3_sira")
    dun_tab = [{"sira": int(r["dun_v3_sira"]), "pazar": r["pazar"], "sembol": r["sembol"], "v4": _ky_b3(r["v4"]), "grup": r["grup"],
                "BANT_6": r.get("BANT_6"), "NET_6": r.get("NET_6"), "v3": _ky_b3(r["v3"]), "G5_MED": r.get("G5_MED"), "ayiklama": r["ayiklama"],
                "neden": ("" if _ky_b3(r["v4"]) is True else _ky_v4_neden(r))} for _, r in D20.iterrows()]
    es = R[(R["pazar"] == KY_V4_ESAB[1]) & (R["sembol"] == KY_V4_ESAB[0])]
    esab = {k: (es.iloc[0].get(k) if len(es) else None) for k in ("havuz", "v4", "v3", "grup", "BANT_6", "NET_6", "KBANT_6", "VERIM_6",
                                                               "G5_MED", "G5_MAX", "v2", "K4_SAY", "K4_MAX", "KUTU4", "pbas_6", "pson_6")}
    for k in ("havuz", "v4", "v3", "v2"):
        esab[k] = _ky_b3(esab[k])
    esab["neden"] = _ky_v4_neden(es.iloc[0]) if len(es) else "veri yok"
    # dosyalar
    _ky_cikti_kapisi([_ky_yol("R"), _ky_yol("on_csv"), _ky_yol("aday")])
    R.to_pickle(_ky_yol("R"))
    sec = R["v4"].eq(True) | R["dun_v3"] | ((R["pazar"] == KY_V4_ESAB[1]) & (R["sembol"] == KY_V4_ESAB[0]))
    C = _ky_csv_tablo(R[sec])
    _ky_yaz(_ky_yol("on_csv"), C.to_csv(index=False))
    kay = lambda r: {"sira": int(r["sira"]) if pd.notna(r["sira"]) else None, "sembol": r["sembol"], "BANT_6": r["BANT_6"],
                     "NET_6": r["NET_6"], "G5_MED": r.get("G5_MED"), "G5_MAX": r.get("G5_MAX"), "v3": r["v3"],
                     "v2_bolge": bool(r["v2_bolge"]), "notlar": r["notlar"], "teyit_gerek": bool(r["teyit_gerek"]),
                     "teyit_onceki": r["teyit_onceki"]}
    aday = {"pazar": {}, "teyit": teyit, "karar": karar_s, "etiket": KY_KOSU_V4["etiket"], "surum": KY_SURUM_V4,
            "kural": f"v4: son {E['N']} geçerli hafta BANT_6 <= {E['bant_max']} ve |NET_6| <= {E['net_max']}; A = v4 + v3 günlük; B = v4, v3 değil",
            "say": say, "dur": dur, "dun_v3_dosya": v3_dosya, "dun_v3": dun_tab, "esab": esab,
            "test_v4": {"bilinen": tv4["bilinen"], "n": len(tv4["testler"])},
            "teyit_onceki_acilmamis": {pz: sorted(s for s in R.loc[R["pazar"].eq(pz) & R["teyit_onceki"].str.contains("açılmamış"), "sembol"])
                                       for pz in ("BIST", "ABD")},
            "teyit_bicimi": '{"SEMBOL": {"durum": "temiz" | "sahte" | "teyit_edilemedi", "kaynak": "açılmış sayfanın adresi", '
                            '"ilan_tarihi": "YYYY-AA-GG ya da boş", "not": "kısa"}}',
            "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    for pz in ("BIST", "ABD"):
        ok = (R["pazar"] == pz) & (R["ayiklama"] == "")
        aday["pazar"][pz] = {g: [kay(r) for _, r in R[ok & (R["grup"] == g)].sort_values("sira").iterrows()] for g in ("A", "B")}
    _ky_json(_ky_yol("aday"), aday)
    log_ky.info("tara bitti: %s; teyide BIST %d, ABD %d; %s", {pz: (say[pz]["v4"], say[pz]["A"], say[pz]["B"]) for pz in say},
                len(teyit["BIST"]), len(teyit["ABD"]), _ky_yol("aday"))
    return aday


def _ky_v4_neden(r: Any) -> str:
    """v4'ten kalma nedeni (bant / net kayma / ölçü yok)."""
    b, n = r.get("BANT_6", np.nan), r.get("NET_6", np.nan)
    try:
        b, n = float(b), float(n)
    except Exception:
        return "ölçü yok"
    if np.isnan(b) or np.isnan(n):
        return f"ölçü yok ({r.get('neden_6') or r.get('neden') or ''})".replace(" ()", "")
    x = []
    if b > KY_V4["bant_max"]:
        x.append(f"bant {_f(b)} > 2")
    if abs(n) > KY_V4["net_max"]:
        x.append(f"net kayma {_f(n)}")
    return "; ".join(x)


def _ky_csv_tablo(R: pd.DataFrame) -> pd.DataFrame:
    C = R.copy()
    for c in KY_CSV_SUTUN:
        if c not in C.columns:
            C[c] = np.nan if c not in ("teyit_durumu", "teyit_kaynak", "pdf", "ayiklama", "notlar") else ""
    C = C[KY_CSV_SUTUN].copy()
    C["_pz"] = C["pazar"].map({"BIST": 0, "ABD": 1}); C["_g"] = C["grup"].map({"A": 0, "B": 1}).fillna(2)
    C = C.sort_values(["_pz", "_g", "sira", "dun_v3_sira", "sembol"], kind="mergesort").drop(columns=["_pz", "_g"])
    return C


# ---------------------------------------------------------------- pdf (teyitten sonra)
def ky_teyit_yeni() -> Dict[str, Dict[str, Dict[str, Any]]]:
    """A2'nin teyit_BIST.json / teyit_ABD.json dosyaları (yoksa durur). 'temiz' ancak açılmış kaynak sayfasıyla (yoksa teyit_edilemedi)."""
    out: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for pz in ("BIST", "ABD"):
        y = _ky_yol(f"teyit_{pz}")
        if not os.path.exists(y):
            raise KYHata(f"teyit dosyası yok (web teyidi yazar; aday yoksa {{}}): {y}")
        X = json.load(open(y, encoding="utf-8"))
        KMH.km_sizinti_kapisi(json.dumps(X, ensure_ascii=False), os.path.basename(y))
        T = _ky_teyit_norm(X.get(pz) if isinstance(X, dict) and isinstance(X.get(pz), dict) else X)
        for s, v in T.items():
            if v["durum"] == "temiz" and not v["acik"]:
                KY_HATA_V4.append(f"teyit {pz} {s}: 'temiz' yazılmış ama kaynak açılmış sayfa adresi değil ({v['kaynak']!r}); teyit_edilemedi sayıldı")
                v["durum"] = "teyit_edilemedi"
            v["dosya"] = os.path.basename(y)
        out[pz] = T
    return out


def ky_pdf_sec(R: pd.DataFrame, yeni: Dict[str, Dict[str, Dict[str, Any]]], onceki: Dict[str, Dict[str, Dict[str, Any]]]) -> pd.DataFrame:
    """Teyit durumları -> PDF seçimi: pazar başına GRUP A'dan sırayla ilk 12 'temiz', GRUP B'den ilk 4 'temiz'.
    Teyide gitmesi gerekip kaydı olmayan ad varsa durur. 'sahte' -> ayıklanır (kucuk_mum_devralma.csv'ye ana model işler)."""
    R = R.copy()
    R["teyit_durumu"] = R["teyit_durumu"].astype(str); R["teyit_kaynak"] = ""
    R["pdf"] = False; R["pdf_sira"] = np.nan; R["gosterilmeme"] = ""
    eksik = []
    for i in R.index[R["teyit_gerek"]]:
        pz, s = R.at[i, "pazar"], R.at[i, "sembol"]
        v = yeni.get(pz, {}).get(s) or onceki.get(pz, {}).get(s)
        if v is None:
            eksik.append(f"{pz}:{s}"); continue
        # EK §4: 'temiz' ancak açılmış kaynak sayfasıyla; önceki teyitte kaynak açılmamışsa 'teyit_edilemedi' sayılır (PDF'e girmez)
        if v["durum"] == "temiz" and not v.get("acik", True):
            R.at[i, "teyit_durumu"] = "teyit_edilemedi (önceki 'temiz' teyit; kaynak sayfası açılmamış)"
            KY_HATA_V4.append(f"önceki teyit {pz} {s} ({v.get('dosya', '')}): 'temiz' ama kaynak açılmış sayfa değil; teyit_edilemedi sayıldı, PDF'e girmedi")
        else:
            R.at[i, "teyit_durumu"] = v["durum"] + ("" if v.get("acik", True) else " (önceki teyit; kaynak sayfası açılmamış)")
        R.at[i, "teyit_kaynak"] = f"{v.get('kaynak', '')} [{v.get('dosya', '')}]"
        if v["durum"] == "sahte":
            R.at[i, "ayiklama"] = f"teyitli sahte küçük mum (web teyidi: {v.get('not', '')[:80]})"
    if eksik:
        raise KYHata(f"teyit kaydı eksik ({len(eksik)} ad): {eksik[:20]} (PDF üretilmez)")
    no = 0
    for pz in ("BIST", "ABD"):
        for g, n in (("A", KY_V4["pdf_A"]), ("B", KY_V4["pdf_B"])):
            m = (R["pazar"] == pz) & (R["grup"] == g) & R["sira"].notna()
            H = R[m].sort_values("sira")
            k = 0
            for i in H.index:
                td = str(R.at[i, "teyit_durumu"])
                if R.at[i, "ayiklama"]:
                    R.at[i, "gosterilmeme"] = "ayıklandı (sahte)"; continue
                if k >= n:
                    R.at[i, "gosterilmeme"] = "sıra dışı (sayfa tavanı)"; continue
                if not td.startswith("temiz"):
                    R.at[i, "gosterilmeme"] = "teyit yok" if td in ("", "nan") else f"teyit: {td}"; continue
                k += 1; no += 1
                R.at[i, "pdf"] = True; R.at[i, "pdf_sira"] = no
    return R


def _ky_tr(v: Any, nd: int = 2, isaret: bool = False) -> str:
    try:
        v = float(v)
    except Exception:
        return "-"
    if np.isnan(v):
        return "-"
    s = f"{abs(v):.{nd}f}".replace(".", ",")
    return (("+" if v >= 0 else "−") + s) if isaret else (("−" if v < 0 else "") + s)


def _ky_pencere_ham(d: pd.DataFrame, r: Any) -> Tuple[pd.Period, pd.Period, float, float]:
    """Son 6 geçerli haftanın ilk / son haftası ve ham bant üstü / altı (Hh max / Lh min; grafik ham fiyatla)."""
    w = KMH.km_haftalik(d)
    pb = pd.Period(str(r["pbas_6"]), freq="W-FRI"); ps = pd.Period(str(r["pson_6"]), freq="W-FRI")
    pen = w[w["gecerli"] & (w.index >= pb) & (w.index <= ps)]
    return pb, ps, float(pen["Hh"].max()), float(pen["Lh"].min())


def ky_sayfa(r: Any, d: pd.DataFrame, sayfa: int, toplam: int, plt: Any) -> Any:
    """EK §6 hisse sayfası: üstte haftalık 1 yıl (son 6 hafta gri), altta günlük 6 ay + hacim (bant üstü / altı kesik çizgi,
    son 5 geçerli gün koyu gri); başlık; altta ✓ / ✗ ve 'Fiyat yatay bantta mı?'."""
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter
    E = KY_V4
    fs = E["pdf_font"]
    fig = plt.figure(figsize=E["pdf_sayfa"])
    g = str(r["grup"])
    fig.text(0.06, 0.962, f"{r['pazar']}  {g} #{int(r['sira'])}", fontsize=12, va="center")
    fig.text(0.30, 0.962, str(r["sembol"]), fontsize=20, fontweight="bold", va="center")
    fig.text(0.95, 0.962, f"Kapanış {_ky_tr(d['Close'].iloc[-1], 2)}", fontsize=12, ha="right", va="center")
    gk = {True: "küçük", False: "değil"}.get(_ky_b3(r["v3"]), "ölçülemedi")
    fig.text(0.06, 0.925, f"Bant {_ky_tr(r['BANT_6'])} normal mum, net kayma {_ky_tr(r['NET_6'], isaret=True)}, "
                          f"günlük son 5 gün {_ky_tr(r.get('G5_MED'))} ({gk})", fontsize=10)
    alt = "İzleme: günlük mumlar henüz küçülmedi." if g == "B" else "Liste: haftalık bant + günlük son 5 gün küçük."
    notlar = [x for x in str(r.get("notlar", "") or "").split("; ") if x and not x.startswith("havuz dışı")]
    kisa = {"olağan": "olağan dışı dar bant", "SABIT5": "son 5 gün fiyat neredeyse sabit", "fiyat adımı": "fiyat adımı kaba",
            "v3 günlük": "günlük ölçülemedi"}
    nk = [next((v for k, v in kisa.items() if x.startswith(k)), x) for x in notlar]
    fig.text(0.06, 0.902, alt, fontsize=10, fontweight="bold" if g == "B" else "normal")
    if nk:
        fig.text(0.06, 0.880, "Not: " + ", ".join(nk) + ".", fontsize=9.5, color="#b2182b")
    pb, ps, ust, alt_ = _ky_pencere_ham(d, r)
    # haftalık
    ax = fig.add_axes([0.11, 0.555, 0.85, 0.285])
    w = KMH.km_haftalik(d)
    W = w.tail(E["pdf_hafta"]); x = np.arange(len(W))
    KMH._km_mum(ax, x, W["Oh"], W["Hh"], W["Lh"], W["Ch"])
    ic = [k for k, p in enumerate(W.index) if pb <= p <= ps]
    if ic:
        ax.axvspan(ic[0] - 0.5, ic[-1] + 0.5, color="grey", alpha=0.25, lw=0)
        for yv in (ust, alt_):
            ax.hlines(yv, ic[0] - 0.5, ic[-1] + 0.5, colors="#2c7bb6", linestyles=(0, (4, 2)), lw=1.1)
    ax.set_xlim(-1, len(W))
    tk, et = KMH._km_ay_tik([p.end_time for p in W.index], 2, True)
    ax.set_xticks(tk); ax.set_xticklabels(et); ax.tick_params(labelsize=fs); ax.grid(alpha=0.15)
    ax.set_title("Haftalık · 52 hafta · gri = ölçülen 6 hafta · mavi = bant üstü / altı", fontsize=fs, loc="left", pad=3)
    # günlük
    axd = fig.add_axes([0.11, 0.205, 0.85, 0.27])
    axv = fig.add_axes([0.11, 0.125, 0.85, 0.07], sharex=axd)
    D = d.tail(E["pdf_gun"]); xd = np.arange(len(D))
    renk = KMH._km_mum(axd, xd, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.7)
    gp = np.flatnonzero(((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy())
    if len(gp) >= 5:
        for a in (axd, axv):
            a.axvspan(gp[-5] - 0.5, len(D) - 0.5, color="#4d4d4d", alpha=0.40, lw=0)
    bas = np.flatnonzero(np.asarray(D.index >= pb.start_time))
    x0 = (bas[0] - 0.5) if len(bas) else -0.5
    for yv in (ust, alt_):
        axd.hlines(yv, x0, len(D) - 0.5, colors="#2c7bb6", linestyles=(0, (4, 2)), lw=1.1)
    axv.bar(xd, D["Volume"].to_numpy(dtype=float), color=renk, width=0.65, linewidth=0)
    axv.set_yticks([]); axd.set_xlim(-1, len(D))
    virgul = FuncFormatter(lambda v, _q: f"{v:g}".replace(".", ","))
    ax.yaxis.set_major_formatter(virgul); axd.yaxis.set_major_formatter(virgul)
    tk, et = KMH._km_ay_tik(list(D.index), 1, False)
    axv.set_xticks(tk); axv.set_xticklabels(et)
    plt.setp(axd.get_xticklabels(), visible=False)
    for a in (axd, axv):
        a.tick_params(labelsize=fs)
    axd.grid(alpha=0.15)
    axd.set_title("Günlük · 126 gün · mavi = 6 haftalık bant · koyu gri = son 5 gün · hacim", fontsize=fs, loc="left", pad=3)
    fig.text(0.06, 0.080, "Fiyat yatay bantta mı?", fontsize=11, fontweight="bold", va="center")
    for x0_, et_ in ((0.06, "✓ evet"), (0.50, "✗ hayır")):
        fig.add_artist(Rectangle((x0_, 0.028), 0.045, 0.030, transform=fig.transFigure, fill=False, lw=1.4, edgecolor="black"))
        fig.text(x0_ + 0.06, 0.043, et_, fontsize=11, va="center")
    fig.text(0.95, 0.043, f"s. {sayfa} / {toplam}", fontsize=fs, ha="right", va="center")
    return fig


def _ky_metin_sayfa(baslik: str, satirlar: List[Tuple[str, bool]], sayfa: int, toplam: int, plt: Any, gen: int = 70) -> Any:   # 84 büyük harf / rakam satırlarında sayfa sağından taşıyordu (A3-H3)
    import textwrap
    fs = KY_V4["pdf_font"]
    fig = plt.figure(figsize=KY_V4["pdf_sayfa"])
    y = 0.965
    for parca in textwrap.wrap(baslik, 48) if baslik else []:
        fig.text(0.06, y, parca, fontsize=12.5, fontweight="bold", va="top"); y -= 0.030
    y -= 0.006 if baslik else 0
    for t, kalin in satirlar:
        for parca in textwrap.wrap(t, gen) or [""]:
            fig.text(0.06, y, parca, fontsize=fs, fontweight="bold" if kalin else "normal", va="top")
            y -= 0.0195
    if y < 0.05:
        raise KYHata(f"metin sayfası taştı: {baslik}")
    fig.text(0.95, 0.03, f"s. {sayfa} / {toplam}", fontsize=fs, ha="right")
    return fig


def _ky_satir_say(satirlar: List[Tuple[str, bool]], gen: int = 70) -> int:
    import textwrap
    return sum(max(1, len(textwrap.wrap(t, gen))) for t, _ in satirlar)


def _ky_bol(satirlar: List[Tuple[str, bool]], tavan: int = 44) -> List[List[Tuple[str, bool]]]:
    """Metin satırlarını sayfalara böler (sarılmış satır sayısıyla)."""
    out: List[List[Tuple[str, bool]]] = [[]]
    n = 0
    for s in satirlar:
        k = _ky_satir_say([s])
        if n + k > tavan and out[-1]:
            out.append([]); n = 0
        out[-1].append(s); n += k
    return out


def ky_kapak_satir(R: pd.DataFrame, say: Dict[str, Any], esab: Dict[str, Any], esab_ref: Optional[Dict[str, Any]], karar: str) -> List[Tuple[str, bool]]:
    E = KY_V4
    S: List[Tuple[str, bool]] = [(KY_UYARI, True), ("", False), ("KURAL (haftalık destek v4, aday)", True),
                                 (f"Son {E['N']} haftada fiyatın bütünü en çok iki normal haftalık mumluk bir bantta kalmış "
                                  f"(bant <= {_ky_tr(E['bant_max'])} normal mum) ve 6 haftanın başından sonuna net kayma en çok bir "
                                  f"normal mum (|kayma| <= {_ky_tr(E['net_max'])}). Normal mum = o 6 haftadan önceki 26 haftanın "
                                  "haftalık mum boyu ortancası. Günlük mumların büyük ve zikzak olması engel değil.", False),
                                 ("GRUP A (liste): bant + günlük son 5 günün mumu küçük (önceki 120 günün en çok 0,75 katı; hiçbir gün "
                                  "1,5 katını geçmiyor). GRUP B (izleme): bant var, günlük mumlar henüz küçülmedi. B'nin listeye girip "
                                  "girmeyeceği senin kararın.", False), ("", False), ("NASIL BAKILIR", True),
                                 ("Üstte haftalık grafik (1 yıl; gri = ölçülen 6 hafta), altta günlük grafik (6 ay) ve hacim. Mavi kesikli "
                                  "çizgiler 6 haftalık bandın üstü ve altı; koyu gri = son 5 gün. Her sayfanın altındaki ✓ / ✗ kutusuna "
                                  "işaret koy: fiyat yatay bantta mı?", False), ("", False), ("SAYILAR", True)]
    for pz in ("BIST", "ABD"):
        s = say[pz]
        n_pdf_a = int(((R["pazar"] == pz) & R["pdf"] & (R["grup"] == "A")).sum())
        n_pdf_b = int(((R["pazar"] == pz) & R["pdf"] & (R["grup"] == "B")).sum())
        S.append((f"{pz}: taranan {s['havuz']} hisse; bantta (v4) {s['v4'] - s['v4_ayiklanan']}: GRUP A {s['A']}, GRUP B {s['B']}. "
                  f"Bu PDF'te A {n_pdf_a}, B {n_pdf_b} sayfa (yalnız web teyidi temiz olanlar; gerisi son sayfada).", False))
    if esab_ref:
        S.append((f"ÖRNEK: ESAB 23 Eki 2026 (1. daire) bant {_ky_tr(esab_ref.get('BANT_6'))}, kayma {_ky_tr(esab_ref.get('NET_6'), isaret=True)}: "
                  f"geçer (B); {karar[8:10].lstrip('0')} Ara'da azar azar yukarı (bant {_ky_tr(esab.get('BANT_6'))}, kayma "
                  f"{_ky_tr(esab.get('NET_6'), isaret=True)}): geçmez.", False))
    return S


def ky_pdf_yaz(R: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]], say: Dict[str, Any], esab: Dict[str, Any],
               esab_ref: Optional[Dict[str, Any]], dun: List[Dict[str, Any]], karar: str, yol: str) -> Dict[str, Any]:
    """Kapak + GRUP A sayfaları + GRUP B sayfaları + son sayfa(lar) tablo. Sayfa sayısı ve boyut denetlenir."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    P = R[R["pdf"]].copy()
    P["_pz"] = P["pazar"].map({"BIST": 0, "ABD": 1}); P["_g"] = P["grup"].map({"A": 0, "B": 1})
    P = P.sort_values(["_g", "_pz", "sira"])           # önce bütün A (BIST, ABD), sonra B
    kapak = ky_kapak_satir(R, say, esab, esab_ref, karar)
    ic = [(f"{'GRUP A' if r['grup'] == 'A' else 'GRUP B (izleme)'} · {r['pazar']} #{int(r['sira'])} {r['sembol']}", False) for _, r in P.iterrows()]
    kapak_sayfalar = _ky_bol(kapak + [("", False), ("İÇİNDEKİLER", True)] + ic, 42)   # 44 satır 2 satırlık başlıkla taşıyordu
    son: List[Tuple[str, bool]] = [("Gösterilmeyen bant adları (sıra; neden)", True)]
    for pz in ("BIST", "ABD"):
        for g in ("A", "B"):
            H = R[(R["pazar"] == pz) & (R["grup"] == g) & ~R["pdf"] & (R["v4"] == True)].sort_values("sira")  # noqa: E712
            if not len(H):
                son.append((f"{pz} {g}: yok", False)); continue
            parca = [f"{r['sembol']}" + (f" #{int(r['sira'])}" if pd.notna(r["sira"]) else "") +
                     (f" ({r['gosterilmeme'] or r['ayiklama']})" if (r["gosterilmeme"] and r["gosterilmeme"] != "sıra dışı (sayfa tavanı)") or r["ayiklama"] else "")
                     for _, r in H.iterrows()]
            son.append((f"{pz} {g} ({len(H)}): " + ", ".join(parca), False))
    son += [("", False), ("Dünkü (5 Ara) v3 listesindeki 20 adın v4 sonucu", True)]
    for x in dun:
        son.append((f"{x['pazar']} {x['sembol']}: {'GEÇTİ (' + x['grup'] + ')' if x['v4'] is True else 'kaldı'}; bant {_ky_tr(x['BANT_6'])}, "
                    f"kayma {_ky_tr(x['NET_6'], isaret=True)}" + (f"; {x['neden']}" if x['neden'] else "") +
                    (f"; {x['ayiklama']}" if x.get("ayiklama") else ""), False))
    son_sayfalar = _ky_bol(son, 42)
    toplam = len(kapak_sayfalar) + len(P) + len(son_sayfalar)
    no = 0
    meta: List[Dict[str, Any]] = []
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            yol, metadata={"Title": f"Küçük mum: haftalık yatay bant (v4) — {KMH._km_hafta_metin(False)}", "Author": "", "Subject": KY_UYARI}) as pdf:
        for i, sat in enumerate(kapak_sayfalar):
            no += 1
            fig = _ky_metin_sayfa(f"Küçük mum: haftalık yatay bant (v4) — {KMH._km_hafta_metin(False)}" if i == 0 else "İçindekiler (devam)",
                                  sat, no, toplam, plt)
            KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
            pdf.savefig(fig); plt.close(fig)
        for _, r in P.iterrows():
            no += 1
            d = FF[r["pazar"]].get(r["sembol"])
            if d is None:
                raise KYHata(f"PDF: fiyat verisi yok {r['pazar']} {r['sembol']}")
            fig = ky_sayfa(r, d, no, toplam, plt)
            KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), r["sembol"])
            pdf.savefig(fig); plt.close(fig)
            meta.append({"sayfa": no, "grup": r["grup"], "pazar": r["pazar"], "sira": int(r["sira"]), "sembol": r["sembol"]})
        for i, sat in enumerate(son_sayfalar):
            no += 1
            fig = _ky_metin_sayfa("Gösterilmeyenler ve dünkü liste" if i == 0 else "(devam)", sat, no, toplam, plt)
            pdf.savefig(fig); plt.close(fig)
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise KYHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(yol) / 1e6
    if mb > KY_V4["pdf_mb"]:
        raise KYHata(f"PDF {mb:.2f} MB > {KY_V4['pdf_mb']} MB")
    return {"pdf": yol, "sayfa": n_sayfa, "mb": round(mb, 3), "sayfalar": meta, "kapak_sayfa": len(kapak_sayfalar), "son_sayfa": len(son_sayfalar)}


def ky_levha(R: pd.DataFrame, FF: Dict[str, Dict[str, pd.DataFrame]], klasor: str, ek: str = "") -> List[str]:
    """Ana modelin gözü için: 2 x 3 levha; yalnız PDF'teki adlar, PDF sırasıyla; günlük son 120 gün; son 6 hafta açık gri + bant çizgileri;
    son 5 gün koyu gri; başlıkta grup, pazar, sıra, hisse, BANT_6, NET_6, G5_MED."""
    import re as _re
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = KY_V4
    os.makedirs(klasor, exist_ok=True)
    for f in os.listdir(klasor):
        if _re.match(r"levha_YATAY_\d{2}" + _re.escape(ek) + r"\.png$", f):
            os.remove(os.path.join(klasor, f))
    P = R[R["pdf"]].sort_values("pdf_sira")
    yollar: List[str] = []
    with matplotlib.rc_context({"font.family": "DejaVu Sans"}):
        for li in range(0, len(P), E["levha_n"]):
            parca = P.iloc[li:li + E["levha_n"]]
            fig, axs = plt.subplots(3, 2, figsize=(14, 15), dpi=100)
            for j, ax in enumerate(axs.ravel()):
                if j >= len(parca):
                    ax.axis("off"); continue
                r = parca.iloc[j]
                try:
                    d = FF[r["pazar"]][r["sembol"]]
                    D = d.tail(E["levha_gun"]); x = np.arange(len(D))
                    KMH._km_mum(ax, x, D["Open"], D["High"], D["Low"], D["Close"], gen=0.65, lw=0.8)
                    pb, ps, ust, alt_ = _ky_pencere_ham(d, r)
                    bas = np.flatnonzero(np.asarray(D.index >= pb.start_time))
                    x0 = (bas[0] - 0.5) if len(bas) else -0.5
                    ax.axvspan(x0, len(D) - 0.5, color="grey", alpha=0.15, lw=0)
                    for yv in (ust, alt_):
                        ax.hlines(yv, x0, len(D) - 0.5, colors="#2c7bb6", linestyles=(0, (4, 2)), lw=1.1)
                    gp = np.flatnonzero(((D["Volume"] > 0) & (D["High"] > D["Low"])).to_numpy())
                    if len(gp) >= 5:
                        ax.axvspan(gp[-5] - 0.5, len(D) - 0.5, color="#4d4d4d", alpha=0.35, lw=0)
                    tk, et = KMH._km_ay_tik(list(D.index), 1, False)
                    ax.set_xticks(tk); ax.set_xticklabels(et); ax.set_xlim(-1, len(D)); ax.tick_params(labelsize=9); ax.grid(alpha=0.15)
                    ax.set_title(f"{r['grup']} · {r['pazar']} #{int(r['sira'])}  {r['sembol']}   BANT_6 {_ky_tr(r['BANT_6'])}  "
                                 f"NET_6 {_ky_tr(r['NET_6'], isaret=True)}  G5_MED {_ky_tr(r.get('G5_MED'))}", fontsize=11)
                except Exception as ex:
                    ax.set_title(f"{r['sembol']}: çizilemedi ({type(ex).__name__})", fontsize=9)
                    log_ky.warning("levha %s %s: %s", r["pazar"], r["sembol"], ex)
            fig.suptitle("Küçük mum v4 (yatay bant) — günlük son 120 gün (açık gri = son 6 hafta, mavi = bant, koyu gri = son 5 gün)", fontsize=12)
            fig.tight_layout(rect=(0, 0, 1, 0.97))
            yol = os.path.join(klasor, f"levha_YATAY_{li // E['levha_n'] + 1:02d}{ek}.png")
            fig.savefig(yol, dpi=100); plt.close(fig)
            yollar.append(yol)
    return yollar


def ky_pdf_duman() -> Dict[str, Any]:
    """Sentetik PDF duman testi (scratch/duman): 2 aday (A zikzak bant, B), dünkü liste 1 ad; sayfa sayısı, metin, levha."""
    import shutil
    import subprocess
    kl = os.path.join(KY_ARA, "duman")
    os.makedirs(kl, exist_ok=True)
    karar = pd.Timestamp("2026-12-04")
    FF: Dict[str, Dict[str, pd.DataFrame]] = {"BIST": {}, "ABD": {}}
    rows = []
    for s, pz, sd, tur in (("ZIKZ", "BIST", 11, "zikzak"), ("KAYN", "ABD", 12, "kayan"), ("ZAKB", "ABD", 13, "zikzak")):
        d = _ky_sentetik(sd, tur)
        FF[pz][s] = d
        r = ky_hisse(d, karar, (4, 6, 8))
        r.update(pazar=pz, sembol=s, havuz=True, v2_bolge=False)
        rows.append(r)
    R = pd.DataFrame(rows)
    R["v4"] = [ky_v4_karar(r) for _, r in R.iterrows()]
    R["v3"] = pd.Series([True, None, False], dtype=object)
    R["grup"] = [ky_grup(a, b) for a, b in zip(R["v4"], R["v3"])]
    R["ayiklama"] = ""; R["notlar"] = ["olağan dışı dar bant (BANT_6 < 0,50, PDF'e yalnız teyit 'temiz' ise)", "", "SABIT5 (x)"]
    R["dun_v3"] = [False, True, False]; R["dun_v3_sira"] = [np.nan, 1, np.nan]
    R["teyit_gerek"] = R["grup"].isin(["A", "B"]); R["teyit_onceki"] = ""; R["teyit_durumu"] = ""
    R = ky_sirala(R)
    yeni = {"BIST": {"ZIKZ": {"durum": "temiz", "kaynak": "https://ornek.invalid/a", "acik": True, "dosya": "duman"}},
            "ABD": {"ZAKB": {"durum": "temiz", "kaynak": "https://ornek.invalid/b", "acik": True, "dosya": "duman"}}}
    R = ky_pdf_sec(R, yeni, {"BIST": {}, "ABD": {}})
    say = {pz: {"havuz": 2, "v4": int(((R.pazar == pz) & R.v4.eq(True)).sum()), "v4_ayiklanan": 0,
                "A": int(((R.pazar == pz) & (R.grup == "A")).sum()), "B": int(((R.pazar == pz) & (R.grup == "B")).sum())} for pz in ("BIST", "ABD")}
    dun = [{"pazar": "ABD", "sembol": "KAYN", "v4": R.loc[R.sembol == "KAYN", "v4"].iloc[0], "grup": "", "BANT_6": 3.0, "NET_6": 2.2,
            "neden": "bant 3,00 > 2; net kayma 2,20", "ayiklama": ""}]
    yol = os.path.join(kl, "duman.pdf")
    m = ky_pdf_yaz(R, FF, say, {"BANT_6": 3.03, "NET_6": 2.2}, {"BANT_6": 1.57, "NET_6": -0.2}, dun, "2026-12-04", yol)
    lev = ky_levha(R, FF, kl, "_duman")
    metin = ""
    if shutil.which("pdftotext"):
        metin = subprocess.run(["pdftotext", "-layout", yol, "-"], capture_output=True, text=True, timeout=60).stdout
    bek = 1 + 2 + 1
    ok = (m["sayfa"] == bek and ("Fiyat yatay bantta mı?" in metin) and ("ölçülmüş sinyal değil" in metin) and ("ZIKZ" in metin)
          and ("izleme" in metin.lower()) and ("ğ" in metin and "ş" in metin and "ı" in metin) and "@" not in metin and len(lev) == 1
          and bool(R.loc[R.sembol == "ZIKZ", "pdf"].iloc[0]) and bool(R.loc[R.sembol == "ZAKB", "pdf"].iloc[0])
          and not bool(R.loc[R.sembol == "KAYN", "pdf"].iloc[0]))
    return {"ok": bool(ok), "sayfa": m["sayfa"], "beklenen": bek, "metin_var": bool(metin), "levha": lev,
            "grup": dict(zip(R.sembol, R.grup)), "pdf": yol}


def ky_pdf() -> Dict[str, Any]:
    """EK §6: tara çıktısı + teyit -> csv, rapor, PDF, levhalar (commit'li çıktı kapısı; teyit dosyası yoksa durur)."""
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KY_KONTROL)
    log_ky.info("pdf: kontrol kapısı açık (%d madde)", kap["n"])
    _ky_cikti_kapisi([_ky_yol("csv"), _ky_yol("rapor"), _ky_yol("pdf")])
    for k in ("R", "aday"):
        if not os.path.exists(_ky_yol(k)):
            raise KYHata(f"önce `tara --karar {KY_KOSU_V4['karar']}`: {_ky_yol(k)} yok")
    aday = json.load(open(_ky_yol("aday"), encoding="utf-8"))
    if aday.get("karar") != KY_KOSU_V4["karar"]:
        raise KYHata(f"tara çıktısı başka karar gününün: {aday.get('karar')} != {KY_KOSU_V4['karar']}")
    R = pd.read_pickle(_ky_yol("R"))
    yeni = ky_teyit_yeni()
    onceki = ky_teyit_onceki()
    R = ky_pdf_sec(R, yeni, onceki)
    FF = {pz: KMH.km_veri_yukle(pz)[0] for pz in ("BIST", "ABD")}
    es_ref = next((x for x in aday.get("test_v4", {}).get("bilinen", []) if x["sembol"] == "ESAB" and x["karar"] == "2026-10-23"), None)
    say = aday["say"]
    for pz in ("BIST", "ABD"):    # teyitte 'sahte' çıkanlar A / B sayısından düşer
        sh = R[(R["pazar"] == pz) & R["grup"].isin(["A", "B"]) & R["ayiklama"].str.startswith("teyitli sahte")]
        say[pz]["sahte"] = sorted(sh["sembol"])
        say[pz]["A"] -= int((sh["grup"] == "A").sum()); say[pz]["B"] -= int((sh["grup"] == "B").sum())
        say[pz]["v4_ayiklanan"] += len(sh)
    m = ky_pdf_yaz(R, FF, say, aday["esab"], es_ref, aday["dun_v3"], KY_KOSU_V4["karar"], _ky_yol("pdf"))
    lev = ky_levha(R, FF, _ky_yol("levha"), KY_KOSU_V4["ek"])
    sec = R["v4"].eq(True) | R["dun_v3"] | ((R["pazar"] == KY_V4_ESAB[1]) & (R["sembol"] == KY_V4_ESAB[0]))
    C = _ky_csv_tablo(R[sec])
    _ky_yaz(_ky_yol("csv"), C.to_csv(index=False))
    metin = ky_rapor_v4(R, aday, say, m, lev)
    _ky_yaz(_ky_yol("rapor"), metin)
    meta = {"pdf": m, "levha": lev, "csv": _ky_yol("csv"), "rapor": _ky_yol("rapor"), "say": say,
            "teyit": {pz: {d: sorted(s for s, v in yeni[pz].items() if v["durum"] == d) for d in ("temiz", "sahte", "teyit_edilemedi")}
                      for pz in ("BIST", "ABD")}, "hata": KY_HATA_V4, "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    _ky_json(_ky_yol("pdf_meta"), meta)
    log_ky.info("pdf bitti: %s (%d sayfa, %.2f MB); levha %d; csv %s", m["pdf"], m["sayfa"], m["mb"], len(lev), _ky_yol("csv"))
    return meta


def ky_rapor_v4(R: pd.DataFrame, aday: Dict[str, Any], say: Dict[str, Any], m: Dict[str, Any], lev: List[str]) -> str:
    es = aday["esab"]
    dun = aday["dun_v3"]
    kalan = [x for x in dun if x["v4"] is True]
    L = [f"# KÜÇÜK MUM — HAFTALIK DESTEK v4 (YATAY BANT; ADAY) TARAMASI, karar {aday['karar']} (etiket {aday['etiket']})", "",
         "İş tanımı: KUCUK_MUM_YATAY_EK_IS_TANIMI_2026-12-06.md (ana: KUCUK_MUM_YATAY_IS_TANIMI_2026-12-06.md). Kod: kucuk_mum_yatay.py `tara` + `pdf`.", ""]
    L += [f"- Bantta (v4: son 6 haftada bant <= 2 normal mum, |net kayma| <= 1): BIST {say['BIST']['A'] + say['BIST']['B']}, "
          f"ABD {say['ABD']['A'] + say['ABD']['B']} hisse (taranan BIST {say['BIST']['havuz']}, ABD {say['ABD']['havuz']}).",
          f"- GRUP A (bant + günlük son 5 gün küçük): BIST {say['BIST']['A']}, ABD {say['ABD']['A']}. GRUP B (bant var, günlük henüz küçülmedi): "
          f"BIST {say['BIST']['B']}, ABD {say['ABD']['B']}.",
          f"- Dünkü v3 listesindeki {len(dun)} addan {len(kalan)}'i v4'ten geçiyor: {', '.join(x['sembol'] for x in kalan) or 'yok'}.",
          f"- ESAB bugün listede yok: 6 haftalık bant {_ky_tr(es.get('BANT_6'))} normal mum, net kayma {_ky_tr(es.get('NET_6'), isaret=True)} "
          f"({es.get('neden')}); fiyat azar azar yukarı kaydı.",
          f"- PDF: {m['sayfa']} sayfa; yalnız web teyidi 'temiz' adlar (pazar başına A en çok 12, B en çok 4).",
          "- Sınırlar: aday listesi, ölçülmüş sinyal değil; getiri / yön ölçülmedi; evren bugünün listesi; v4 eşikleri sabit (EK §2), "
          "B'nin listeye girmesi Cemal'in kararı.", ""]
    L += ["## Sayılar", "", "| Pazar | Havuz | 6 hafta ölçülen | v4 | ayıklanan | A | B | v3 günlük (havuz) | v2 BÖLGE | v2 BÖLGE ∩ v4 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        s = say[pz]
        L.append(f"| {pz} | {s['havuz']} | {s['olculen_6']} | {s['v4']} | {s['v4_ayiklanan']} | {s['A']} | {s['B']} | {s['v3']} | "
                 f"{s['v2_bolge']} | {s['v2_bolge_v4']} |")
    L += ["", "v2 BÖLGE ∩ v4 adları: " + "; ".join(f"{pz}: {', '.join(say[pz]['v2_bolge_v4_ad']) or 'yok'}" for pz in ("BIST", "ABD")), ""]
    for g in ("A", "B"):
        L += [f"## GRUP {g}" + (" (izleme: günlük mumlar henüz küçülmedi)" if g == "B" else " (liste)"), "",
              "| Pazar | Sıra | Hisse | BANT_6 | NET_6 | VERIM_6 | G5_MED | G5_MAX | Gövde5 % | v2 BÖLGE | Teyit | PDF | Not |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for pz in ("BIST", "ABD"):
            for _, r in R[(R["pazar"] == pz) & (R["grup"] == g) & R["sira"].notna()].sort_values("sira").iterrows():
                L.append(f"| {pz} | {int(r['sira'])} | {r['sembol']} | {_ky_tr(r['BANT_6'])} | {_ky_tr(r['NET_6'], isaret=True)} | "
                         f"{_ky_tr(r.get('VERIM_6'))} | {_ky_tr(r.get('G5_MED'))} | {_ky_tr(r.get('G5_MAX'))} | {_ky_tr(r.get('govde5_med'))} | "
                         f"{'evet' if r['v2_bolge'] else '-'} | {r['teyit_durumu'] or '-'} | {'evet' if r['pdf'] else (r['gosterilmeme'] or '-')} | {r['notlar'] or ''} |")
        L.append("")
    L += ["## Dünkü (5 Ara) v3 listesi: v4 sonucu", "", "| # | Pazar | Hisse | v4 | Grup | BANT_6 | NET_6 | G5_MED | Neden |", "|---|---|---|---|---|---|---|---|---|"]
    for x in dun:
        L.append(f"| {x['sira']} | {x['pazar']} | {x['sembol']} | {'geçti' if x['v4'] is True else 'kaldı'} | {x['grup'] or '-'} | "
                 f"{_ky_tr(x['BANT_6'])} | {_ky_tr(x['NET_6'], isaret=True)} | {_ky_tr(x.get('G5_MED'))} | {x['neden'] or ''} |")
    L += ["", "## ESAB (4 Ara satırı)", "", "| BANT_6 | NET_6 | KBANT_6 | VERIM_6 | v4 | v3 günlük | G5_MED | v2 | pencere |", "|---|---|---|---|---|---|---|---|---|",
          f"| {_ky_tr(es.get('BANT_6'))} | {_ky_tr(es.get('NET_6'), isaret=True)} | {_ky_tr(es.get('KBANT_6'))} | {_ky_tr(es.get('VERIM_6'))} | "
          f"{'geçti' if es.get('v4') is True else 'kaldı'} | {'geçti' if es.get('v3') is True else 'kaldı'} | {_ky_tr(es.get('G5_MED'))} | "
          f"{'geçti' if es.get('v2') is True else 'kaldı'} | {es.get('pbas_6')} .. {es.get('pson_6')} |", ""]
    L += ["## Ayıklananlar", ""]
    d = aday["dur"]
    for pz in ("BIST", "ABD"):
        L.append(f"- {pz}: havuz süzgeci (kucuk_mum_haftalik): devralma şüphesi {d[pz]['suz_devralma_b']}, aşırı dar {d[pz]['suz_asiri_dar_b']}; "
                 f"teyitli devralma (csv) v4'te: {', '.join(say[pz]['ayiklanan_devralma']) or 'yok'}; web teyidinde sahte: "
                 f"{', '.join(say[pz].get('sahte', [])) or 'yok'}.")
    L += ["", "## Bilinen cevaplar (EK §2; kodun testi)", "", "| Hisse | Karar | Beklenen | BANT_6 | NET_6 | v4 | grup |", "|---|---|---|---|---|---|---|"]
    for x in aday.get("test_v4", {}).get("bilinen", []):
        L.append(f"| {x['sembol']} | {x['karar']} | {'GEÇER' if x['beklenen'] else 'KALIR'} | {_ky_tr(x['BANT_6'])} | {_ky_tr(x['NET_6'], isaret=True)} | "
                 f"{'geçti' if x['v4'] else 'kaldı'} | {x['grup'] or '-'} |")
    L += ["", f"Levhalar: {len(lev)} dosya ({os.path.dirname(lev[0]) if lev else '-'}).", "",
          "## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"] + [f"| {k} | {y} | {z} |" for k, y, z in KY_KONTROL_TABLO_V4]
    L += ["", "## HATA", ""] + ([f"- {h}" for h in KY_HATA_V4] or ["- (koşu sırasında yok)"]) + [""]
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
    ap.add_argument("komut", choices=["test", "betim", "tara", "pdf"])
    ap.add_argument("--cikti", default=None, help="rapor klasörü (varsayılan arastirma_cikti/oneri)")
    ap.add_argument("--karar", default=None, help="tara / pdf: karar günü YYYY-MM-DD (varsayılan 2026-12-04)")
    ap.add_argument("--etiket", default=None, help="tara / pdf: çıktı adı eki (varsayılan: karar 2026-12-04 ise 2026-12-06)")
    a = ap.parse_args()
    try:
        if a.komut in ("test", "betim") and (a.karar or a.etiket):
            raise KYHata("--karar / --etiket yalnız tara ve pdf ile")
        if a.cikti and a.komut in ("test", "betim"):
            KY_KOSU["cikti"] = os.path.abspath(a.cikti)
            os.makedirs(KY_KOSU["cikti"], exist_ok=True)
        if a.komut == "test":
            ky_test()
            ky_test_v4()
        elif a.komut == "betim":
            ky_betim()
        else:
            _ky_v4_ayarla(a.karar, a.etiket, a.cikti)
            if a.komut == "tara":
                ky_tara()
            else:
                ky_pdf()
    except Exception as ex:
        log_ky.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
