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

3. tur (arastirma_cikti/oneri/KUCUK_MUM_YOGUN_IS_TANIMI_2026-12-06.md) — KÜÇÜK MUM YOĞUNLUĞU, BETİMLEME (kural / eşik yok). Bölüm 5c.
  python arastirma_cikti/oneri/kucuk_mum_yatay.py kocmt                 EK İŞ A: KOCMT 1. / 2. kutu karşılaştırması (md + 3 sayfa PDF + PNG; bölüm 5d)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py yogun-ek-test         EK İŞ B sentetik testleri (UZUN70; bölüm 5e)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py yogun-ek --karar 2026-12-04 --etiket 2026-12-06   EK İŞ B betimleme (önce yogun-betim)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py cemal-kutu-test    EK-2 / EK-3 sentetik testler (sıçrama, geleceğe bakma, hızlı = tam tanım)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py cemal-kutu [--isaretli <pdf>]   EK-2 İŞ C + EK-3 C5: Cemal'in kutuları (önce yogun-betim, yogun-ek)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py yogun-test            sentetik testler (rastgele seri tabanı, yarı oynaklık, 2 dev mum, K2, kısa YIL, K3)
  python arastirma_cikti/oneri/kucuk_mum_yatay.py yogun-betim --karar 2026-12-04 --etiket 2026-12-06
                                                   kontrol kapısı (+ KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md) -> yogun-test -> havuz -> örnekler,
                                                   profil, taban, liste csv, panel (scratch), rapor KUCUK_MUM_YOGUN_BETIM_<etiket>.md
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
        kods = [x["kod"] for x in o["ornekler"] if "haftalik_destek" in str(x.get("konu", ""))]   # 6 Ara EK: KOCMT satırları başka konu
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


# ============================================================ 5c) KÜÇÜK MUM YOĞUNLUĞU (3. tur; BETİMLEME; 6 Aralık 2026)
# Bağlayıcı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_IS_TANIMI_2026-12-06.md §3-§5. Kural / eşik / getiri YOK.
# Geçerli gün: V > 0 ve H > L (ve O, H, L, C, Adj Close sonlu, > 0); karar gününden sonraki bar atılır (ky_kes).
# boy = (H - L) / C; gövde = |C - O| / O (ham; oran). YIL = son 250 geçerli gün (en az 150 + N; yoksa 'yil_kisa').
# NORM / NORMG = YIL'ın boy / gövde ortancası (tek sabit cetvel). Küçük mum = boy <= 0,75 x NORM.
# Pencere = son N geçerli gün (N = 20 / 30 / 40). KY = küçük mum payı; KYG = gövde <= %1,0 payı; KYGR = gövde <= 0,75 x NORMG payı.
# Öteki bölgeler = YIL içinde son günü pencerenin ilk gününden ÖNCE olan kayan N günlük pencereler (adım 1): ONCEKI_MAX, SIRA (KY'si
# KÜÇÜK olanların payı), EN_COK = KY >= ONCEKI_MAX (tamsayı sayımla). KIRP = en büyük 2 boy atılınca ortalama / NORM; ORT, MED, EB1, EB2;
# DIZI = en uzun art arda küçük mum dizisi. KONUM = (pencere düzeltilmiş kapanış ortancası - YIL düzeltilmiş en düşük Low) / (en yüksek
# High - en düşük Low); DUSUS = pencere kapanış ortancası / pencereden önceki 60 geçerli günün en yüksek düzeltilmiş kapanışı - 1.
# Uygulama okumaları ön kayıtta: KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md (kod ve ölçümden önce yazıldı).
YG_ESIK: Dict[str, Any] = {
    "N": (20, 30, 40), "N_ana": 30, "yil": 250, "yil_min": 150, "p_kucuk": 0.75, "govde_mutlak": 0.01, "kirp": 2, "dusus_once": 60,
    "eps": 1e-12,
    "yuzdelik": (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95),
    "ky_esik": (0.40, 0.50, 0.60, 0.70), "sira_esik": (0.90, 0.95), "konum_dip": 0.33, "v3m": 0.75,
    "profil": [("ESAB", "ABD", "2026-09-11", "2026-12-04"), ("TEHOL", "BIST", "2024-11-01", "2024-12-20")],
    "pozisyon": ["DGXX", "QMLS", "YEOTK"],
    # sentetik test (ön kayıt; sonuç görülmeden sabit)
    "t_tekrar": 200, "t_tohum": 20, "t_n": 320, "t_sigma": 0.02, "t_fitil": 0.01, "t_yari": 0.5, "t_dev": 5.0, "t_dev_gun": (20, 10),
    "t2_ky_min": 0.70, "t2_ky_tek_min": 0.50, "t3_kirp_tol": 0.05, "t3_ort_artis": 0.20,
}
YG_ARA = os.path.join(KY_SCR, "kucuk", "yogun")
os.makedirs(YG_ARA, exist_ok=True)
YG_ONKAYIT = os.path.join(YG_ARA, "ONKAYIT_YOGUN.md")
YG_SURUM = "kucuk_mum_yatay 3.0 (2026-12-06; küçük mum yoğunluğu betimleme)"
YG_OLCU = ["KY", "ONCEKI_MAX", "SIRA", "EN_COK", "KIRP", "ORT", "MED", "EB1", "EB2", "KYG", "KYGR", "DIZI", "KONUM", "DUSUS"]
YG_V = ["BANT_6", "NET_6", "G5_MED", "G5_MAX", "v4", "v3", "V3M"]
YG_KONTROL_TABLO = [
    ("K1", "UYGULANMAZ", "betimleme; getiri, eş, plasebo yok; 'öteki bölgeler' hissenin kendi geçmiş pencereleri; rastgele seri tabanı yogun-test T1"),
    ("K2", "EVET", "ky_kes karar sonrası barı atar, kalırsa durur; km_veri_yukle 2026-12-04 sonrasını atar; yogun-test T4 (karar sonrası barlar değişince ölçü aynı)"),
    ("K3", "EVET", "geçerli gün V>0, H>L, sonlu ve > 0; yogun-test T6 (hacimsiz / H=L gün eklenince sonuç o günler atılmış seriyle birebir)"),
    ("K4", "UYGULANMAZ", "olay sayımı yok; her hisse / karar günü bir satır"),
    ("K5", "UYGULANMAZ", "giriş / getiri hesaplanmaz"),
    ("K6", "EVET", "boy, gövde hisse içi ham oran; KONUM, DUSUS düzeltilmiş seri (f = Adj Close / Close); karşılaştırma hisse içi"),
    ("K7", "EVET", "havuz bugünün kümesi (kucuk_mum_haftalik evren kuralı; BIST 429, ABD 2.270); ABD verisi 2025-06'dan: 2026 başı karar günlerinde YIL < 250"),
    ("K8", "UYGULANMAZ", "bulgu / iddia yok; 5 örnek, 8 karar günü tek tek; kural çıkarılmaz"),
    ("K9", "EVET", "iş tanımı commit 9d06c93 koşudan önce; ön kayıt KM_SCR/kucuk/yogun/ONKAYIT_YOGUN.md kod ve ölçümden önce; eşik arama yok"),
    ("K10", "EVET", "havuz kümesi ve BANT_6 / NET_6 / G5 / v3 / v4 / grup panel_2026-12-04.pkl ve R_yatay_2026-12-06.pkl ile birebir (yogun-betim durur)"),
    ("K11", "EVET", "ESAB 2026-10-23, TEHOL 2024-12-13 ve havuz hisseleri kucuk_mum_yatay'ı içe aktarmayan betikle (yogun/bagimsiz_yogun.py) yeniden üretildi; rapor 'Bağımsız sağlama'"),
    ("K12", "EVET", "rapor yalnız sayı; kural, eşik önerisi, 'al / öneri' yok; düz dil bölümü yalnız 'şu sayı çıktı'"),
    ("K13", "EVET", "çakışma kapısı + e-posta sızıntı kapısı + kontrol kapısı (iki dosya); commit'li çıktı kapısı; yasak dosyalara dokunulmadı; commit yok"),
    ("K14", "UYGULANMAZ", "öneri / boyut yok"),
]
YG_HATA: List[str] = [     # koşu sırasında bulunanlar (rapora basılır; ana model IK_HATA'ya işler)
    "YG-H1 (kendi, test tasarımı): T2 ilk yazımı 'her tohumda KY_30 >= 0,70' idi; beklenen değeri (%87) hesaplarken NORM'un yarı oynaklıklı 30 günle "
    "aşağı kaydığını ve fitil payını atlamıştım (doğrusu ~%83, sd ~0,07; 20 tohumun en küçüğü 0,63). Gerçek veri ölçülmeden önce düzeltildi: "
    "ortalama >= 0,70, her tohumda >= 0,50 (rastgele tabanın önceki en çoğu <= 0,37) ve EN_COK her tohumda.",
    "YG-H2 (kendi, test tasarımı): T3 ilk yazımında dev mumlar rastgele iki güne (karar - 19 ve - 9) konuyordu; o günlerin özgün KÜÇÜK boyu da "
    "pencereden gittiği için KIRP_30 +0,056'ya kadar kaydı (tolerans 0,05). Test 'iki uzun mum' yerine 'iki küçük mum gitti + iki dev mum geldi'yi "
    "ölçüyordu. Gerçek veri ölçülmeden önce düzeltildi: pencerenin en büyük iki mumu dev muma çevrilir (KIRP farkı en çok 0,005); rastgele gün "
    "sürümü bilgi olarak test kaydında (KIRP farkı en çok 0,056).",
]


def _yg_gecerli(d: pd.DataFrame) -> pd.DataFrame:
    """Geçerli gün: V > 0, H > L, O / H / L / C / Adj Close sonlu ve > 0 (K3)."""
    x = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].astype(float)
    ok = (np.isfinite(x.to_numpy()).all(axis=1) & (x["Volume"] > 0).to_numpy() & (x["High"] > x["Low"]).to_numpy()
          & (x[["Open", "Close", "Adj Close", "Low"]] > 0).all(axis=1).to_numpy())
    return d[ok]


def _yg_dizi(k: np.ndarray) -> int:
    n = m = 0
    for v in k:
        n = n + 1 if v else 0
        m = max(m, n)
    return int(m)


def yg_pencere(g: pd.DataFrame, N: int) -> Dict[str, Any]:
    """g: karar gününe kesilmiş GEÇERLİ günler. N günlük pencere için yoğunluk ölçüleri (suffix _N)."""
    E = YG_ESIK
    o: Dict[str, Any] = {f"neden_y{N}": ""}
    if len(g) < E["yil_min"] + N:
        o[f"neden_y{N}"] = "yil_kisa"; return o
    Y = g.tail(E["yil"])
    C = Y["Close"].to_numpy(float); O = Y["Open"].to_numpy(float)
    boy = (Y["High"].to_numpy(float) - Y["Low"].to_numpy(float)) / C
    gov = np.abs(C - O) / O
    NORM = float(np.median(boy)); NORMG = float(np.median(gov))
    if not NORM > 0:
        o[f"neden_y{N}"] = "norm_sifir"; return o
    kuc = (boy <= E["p_kucuk"] * NORM + E["eps"]).astype(int)
    L_ = len(Y)
    cs = np.concatenate([[0], np.cumsum(kuc)])
    say = cs[N:] - cs[:-N]                 # say[j]: j .. j+N-1 penceresindeki küçük mum sayısı
    simdi = int(say[-1])
    onceki = say[: L_ - 2 * N + 1]         # son günü (j+N-1) <= L_-N-1, yani pencerenin ilk gününden önce
    pb = boy[-N:]
    srt = np.sort(pb)[::-1]
    pg = gov[-N:]
    f = (Y["Adj Close"] / Y["Close"]).to_numpy(float)
    ca = Y["Adj Close"].to_numpy(float)
    pc = float(np.median(ca[-N:]))
    ymin = float(np.min(Y["Low"].to_numpy(float) * f)); ymax = float(np.max(Y["High"].to_numpy(float) * f))
    once = g["Adj Close"].iloc[: len(g) - N].astype(float).tail(E["dusus_once"])
    o.update({
        f"KY_{N}": simdi / N, f"ONCEKI_MAX_{N}": float(onceki.max()) / N if len(onceki) else np.nan,
        f"SIRA_{N}": float((onceki < simdi).mean()) if len(onceki) else np.nan,
        f"EN_COK_{N}": bool(simdi >= onceki.max()) if len(onceki) else None,
        f"KIRP_{N}": float(srt[E["kirp"]:].mean() / NORM), f"ORT_{N}": float(pb.mean() / NORM), f"MED_{N}": float(np.median(pb) / NORM),
        f"EB1_{N}": float(srt[0] / NORM), f"EB2_{N}": float(srt[1] / NORM),
        f"KYG_{N}": float((pg <= E["govde_mutlak"] + E["eps"]).mean()),
        f"KYGR_{N}": float((pg <= E["p_kucuk"] * NORMG + E["eps"]).mean()),
        f"DIZI_{N}": _yg_dizi(kuc[-N:]),
        f"KONUM_{N}": float((pc - ymin) / (ymax - ymin)) if ymax > ymin else np.nan,
        f"DUSUS_{N}": float(pc / once.max() - 1) if len(once) == E["dusus_once"] and once.max() > 0 else np.nan,
        f"NORM_{N}": NORM, f"NORMG_{N}": NORMG, f"nyil_{N}": int(L_), f"nonceki_{N}": int(len(onceki)),
        f"ybas_{N}": Y.index[0].date().isoformat(), f"pbas_y{N}": Y.index[-N].date().isoformat(),
    })
    return o


def yg_hisse(d: pd.DataFrame, karar: Any, N_list: Tuple[int, ...] = None) -> Dict[str, Any]:
    """Bir hisse + karar günü: N = 20 / 30 / 40 yoğunluk ölçüleri (karar gününe kadarki geçerli günler)."""
    N_list = N_list or YG_ESIK["N"]
    k = pd.Timestamp(karar).normalize()
    dk = ky_kes(d, k)
    g = _yg_gecerli(dk)
    o: Dict[str, Any] = {"karar": k.date().isoformat(), "son_gecerli": g.index.max().date().isoformat() if len(g) else "",
                         "n_gecerli": int(len(g))}
    for N in N_list:
        o.update(yg_pencere(g, N))
    return o


def yg_satir(d: Optional[pd.DataFrame], karar: Any) -> Dict[str, Any]:
    """Yoğunluk ölçüleri + mevcut ölçüler (BANT_6, NET_6, v4; G5_MED, G5_MAX, v3; V3M = yalnız G5_MED <= 0,75)."""
    if d is None or not len(d):
        return {"karar": str(pd.Timestamp(karar).date()), "neden": "veri_yok"}
    o = yg_hisse(d, karar)
    h = ky_hisse(d, karar, (6,))
    for k_ in ("BANT_6", "NET_6", "neden_6", "G5_MED", "G5_MAX", "v3", "v3_neden", "govde5_med", "govde5_max", "neden"):
        if k_ in h:
            o[k_] = h[k_]
    o["v4"] = ky_v4_karar(h)
    o["v3"] = _ky_b3(h.get("v3"))
    try:
        gm = float(h.get("G5_MED", np.nan))
        o["V3M"] = None if np.isnan(gm) else bool(gm <= YG_ESIK["v3m"])
    except Exception:
        o["V3M"] = None
    return o


# ---------------------------------------------------------------- yogun-test (sentetik; ön kayıtlı toleranslar)
def _yg_sentetik(seed: int, n: int = None, yari_son: int = 0, sonra: int = 0) -> Tuple[pd.DataFrame, pd.Timestamp]:
    """Sabit oynaklıklı rastgele seri (günlük getiri N(0, %2), fitil %1); yari_son > 0 ise karar gününe kadarki son yari_son günde
    oynaklık ve fitil yarıya iner. sonra: karar gününden sonra eklenen gün. Döner: (seri, karar günü)."""
    E = YG_ESIK
    n = n or E["t_n"]
    rng = np.random.default_rng(seed)
    gun = pd.bdate_range(start="2025-03-03", periods=n + sonra)
    s = np.ones(n + sonra)
    if yari_son:
        s[n - yari_son:n] = E["t_yari"]
    r = rng.normal(0, E["t_sigma"], n + sonra) * s
    C = 100 * np.exp(np.cumsum(r))
    O = np.r_[C[0] * (1 - r[0]), C[:-1]]
    a = E["t_fitil"] * s
    H = np.maximum(O, C) * (1 + a)
    L = np.minimum(O, C) * (1 - a)
    d = pd.DataFrame({"Open": O, "High": H, "Low": L, "Close": C, "Adj Close": C, "Volume": 1e6}, index=gun)
    return d, gun[n - 1]


def yg_test() -> Dict[str, Any]:
    E = YG_ESIK
    sonuc: List[Dict[str, Any]] = []

    def kontrol(ad: str, kosul: bool, deger: Any) -> None:
        sonuc.append({"test": ad, "gecti": bool(kosul), "deger": deger})
        log_ky.info("%s %s: %s", "GEÇTİ" if kosul else "KALDI", ad, deger)

    taban: Dict[str, Any] = {}
    # T1 rastgele seri tabanı (sabit oynaklık; t_tekrar tohum): EN_COK ve SIRA >= 0,90 payı (dedektörün rastgele seride çıkma sıklığı)
    R1 = [yg_hisse(*_yg_sentetik(1000 + i)) for i in range(E["t_tekrar"])]
    for N in E["N"]:
        ky = np.array([x.get(f"KY_{N}", np.nan) for x in R1], dtype=float)
        sira = np.array([x.get(f"SIRA_{N}", np.nan) for x in R1], dtype=float)
        en = [x.get(f"EN_COK_{N}") for x in R1]
        olc = int(np.isfinite(sira).sum())
        taban[str(N)] = {"tekrar": E["t_tekrar"], "olculen": olc, "EN_COK_pay": float(np.mean([bool(v) for v in en])),
                         "EN_COK_say": int(sum(bool(v) for v in en)), "SIRA_090_pay": float(np.mean(sira >= 0.90)),
                         "SIRA_095_pay": float(np.mean(sira >= 0.95)), "SIRA_ort": float(np.nanmean(sira)),
                         "KY_ort": float(np.nanmean(ky)), "KY_med": float(np.nanmedian(ky)),
                         "ONCEKI_MAX_med": float(np.nanmedian([x.get(f"ONCEKI_MAX_{N}", np.nan) for x in R1]))}
        kontrol(f"T1 rastgele seri N={N}: {E['t_tekrar']} tekrarın hepsi ölçüldü (taban sayıları kayıtta)", olc == E["t_tekrar"], taban[str(N)])
    # T2 son 30 günde oynaklık yarıya iner: KY_30 ortalaması >= 0,70, her tohumda KY_30 >= 0,50 ve EN_COK_30 (t_tohum tohum)
    #    [düzeltme (HATA YG-H1): ilk yazım 'her tohumda KY_30 >= 0,70' beklenen değeri (%87) yanlış hesaplamıştı; doğrusu ~%83, sd ~0,07]
    # T3 aynı seriye 2 dev mum (5 x NORM): pencerenin EN BÜYÜK İKİ mumu dev muma çevrilir -> KY_30 en çok 2 / 30 düşer;
    #    |KIRP_30 farkı| <= 0,05; EN_COK_30 evet; ORT_30 >= +0,20. [düzeltme (HATA YG-H2): ilk yazımda rastgele iki gün (karar - 19, - 9)
    #    dev muma çevriliyordu; o günlerin özgün küçük boyu kırpılmış ortalamadan çıktığı için KIRP +0,05'e kadar kayıyordu (test tasarımı
    #    kusuru: değişen yalnız iki uzun mum değil, iki küçük mum da gidiyordu). Rastgele gün sürümü BİLGİ olarak kayıtta.]
    t2, t3, t3b = [], [], []
    for i in range(E["t_tohum"]):
        d, k = _yg_sentetik(2000 + i, yari_son=30)
        a = yg_hisse(d, k)
        t2.append({"KY_30": a["KY_30"], "EN_COK_30": a["EN_COK_30"], "SIRA_30": a["SIRA_30"], "ONCEKI_MAX_30": a["ONCEKI_MAX_30"]})
        NORM0 = a["NORM_30"]
        gk = d.index.get_loc(k)
        pb = ((d["High"] - d["Low"]) / d["Close"]).iloc[gk - 29:gk + 1]
        for tur_, gunler in (("buyuk", [d.index.get_loc(z) for z in pb.sort_values(ascending=False).index[:2]]),
                             ("rastgele", [gk - gg + 1 for gg in E["t_dev_gun"]])):
            dv = d.copy()
            for j in gunler:
                c = float(dv["Close"].iloc[j])
                dv.iloc[j, dv.columns.get_loc("High")] = c * (1 + E["t_dev"] * NORM0 / 2)
                dv.iloc[j, dv.columns.get_loc("Low")] = c * (1 - E["t_dev"] * NORM0 / 2)
                dv.iloc[j, dv.columns.get_loc("Open")] = c
            b = yg_hisse(dv, k)
            (t3 if tur_ == "buyuk" else t3b).append({
                "KY_once": a["KY_30"], "KY_sonra": b["KY_30"], "KIRP_once": a["KIRP_30"], "KIRP_sonra": b["KIRP_30"],
                "EN_COK_sonra": b["EN_COK_30"], "ORT_once": a["ORT_30"], "ORT_sonra": b["ORT_30"], "EB1_sonra": b["EB1_30"], "EB2_sonra": b["EB2_30"]})
    kontrol(f"T2 yarı oynaklık: KY_30 ortalaması >= {E['t2_ky_min']}, her tohumda KY_30 >= {E['t2_ky_tek_min']} ve EN_COK_30 ({E['t_tohum']} tohum)",
            float(np.mean([x["KY_30"] for x in t2])) >= E["t2_ky_min"]
            and all(x["KY_30"] >= E["t2_ky_tek_min"] and x["EN_COK_30"] is True for x in t2),
            {"KY_30_ort": float(np.mean([x["KY_30"] for x in t2])), "KY_30_min": min(x["KY_30"] for x in t2),
             "EN_COK_say": sum(bool(x["EN_COK_30"]) for x in t2),
             "SIRA_30_min": min(x["SIRA_30"] for x in t2), "ONCEKI_MAX_30_max": max(x["ONCEKI_MAX_30"] for x in t2)})
    kontrol("T3 pencerenin en büyük iki mumu dev mum (5 x NORM) olunca: KY düşüşü <= 2/30, |KIRP farkı| <= 0,05, EN_COK evet; ORT >= +0,20",
            all((x["KY_once"] - x["KY_sonra"]) <= 2 / 30 + 1e-12 and abs(x["KIRP_sonra"] - x["KIRP_once"]) <= E["t3_kirp_tol"]
                and x["EN_COK_sonra"] is True and (x["ORT_sonra"] - x["ORT_once"]) >= E["t3_ort_artis"] for x in t3),
            {"KY_dusus_max": max(x["KY_once"] - x["KY_sonra"] for x in t3),
             "KIRP_fark_max": max(abs(x["KIRP_sonra"] - x["KIRP_once"]) for x in t3),
             "EN_COK_sonra_say": sum(bool(x["EN_COK_sonra"]) for x in t3),
             "ORT_artis_min": min(x["ORT_sonra"] - x["ORT_once"] for x in t3),
             "ORT_artis_max": max(x["ORT_sonra"] - x["ORT_once"] for x in t3),
             "EB1_sonra_min": min(x["EB1_sonra"] for x in t3),
             "bilgi_rastgele_gun": {"KY_dusus_max": max(x["KY_once"] - x["KY_sonra"] for x in t3b),
                                    "KIRP_fark_max": max(abs(x["KIRP_sonra"] - x["KIRP_once"]) for x in t3b),
                                    "EN_COK_sonra_say": sum(bool(x["EN_COK_sonra"]) for x in t3b),
                                    "ORT_artis_min": min(x["ORT_sonra"] - x["ORT_once"] for x in t3b)}})
    # T4 karar sonrası barlar değişince sonuç aynı (K2)
    d, k = _yg_sentetik(3001, sonra=30)
    a = yg_hisse(d, k)
    ek = d.copy()
    m = ek.index > k
    ek.loc[m, ["High", "Close", "Adj Close"]] *= 3.0
    ek.loc[m, "Low"] *= 0.2
    ek.loc[ek.index[-5:], "Volume"] = 0
    b = yg_hisse(ek, k)
    esit = set(a) == set(b) and all((a[x] == b[x]) or (isinstance(a[x], float) and np.isnan(a[x]) and np.isnan(b[x])) for x in a)
    kontrol("T4 karar sonrası barlar değişince sonuç aynı (K2)", esit and a["son_gecerli"] == k.date().isoformat(), a["son_gecerli"])
    # T5 YIL kısa: 179 geçerli gün -> N = 30 ve 40 'yil_kisa' (ölçülemedi), N = 20 ölçülür (>= 170)
    d, k = _yg_sentetik(3002, n=E["yil_min"] + 29)
    c = yg_hisse(d, k)
    kontrol("T5 kısa YIL: N=30 / 40 'yil_kisa', KY yok; N=20 ölçülür",
            c.get("neden_y30") == "yil_kisa" and c.get("neden_y40") == "yil_kisa" and "KY_30" not in c and c.get("neden_y20") == ""
            and "KY_20" in c, {"neden_y20": c.get("neden_y20"), "neden_y30": c.get("neden_y30"), "n_gecerli": c["n_gecerli"]})
    # T6 geçersiz gün (K3): pencerede hacimsiz gün ve H = L gün -> sonuç o günler atılmış seriyle birebir
    d, k = _yg_sentetik(3003)
    bozuk = d.copy()
    i1, i2 = bozuk.index[-5], bozuk.index[-8]
    bozuk.loc[i1, "Volume"] = 0
    bozuk.loc[i2, "High"] = bozuk.loc[i2, "Low"]
    x1 = yg_hisse(bozuk, k)
    x2 = yg_hisse(d.drop(index=[i1, i2]), k)
    esit6 = set(x1) == set(x2) and all((x1[z] == x2[z]) or (isinstance(x1[z], float) and np.isnan(x1[z]) and np.isnan(x2[z])) for z in x1)
    kontrol("T6 hacimsiz / H=L gün atılır (K3)", esit6 and x1["n_gecerli"] == E["t_n"] - 2, x1["n_gecerli"])
    # T7 elle sayım: SIRA / EN_COK / KIRP / DIZI küçük bir elle kurulmuş seride
    gun = pd.bdate_range(start="2025-01-06", periods=200)
    boy_ = np.full(200, 0.04)                     # NORM = 0,04 (ortanca); küçük = boy <= 0,03
    boy_[-20:] = 0.02                             # son 20 gün küçük (N = 20 penceresi tamamen küçük)
    boy_[-7] = 0.20; boy_[-3] = 0.10              # iki dev mum (EB1 = 5, EB2 = 2,5)
    boy_[50:60] = 0.02                            # geçmişte 10 günlük küçük öbek (önceki en çok 10 / 20)
    Cc = np.full(200, 100.0)
    dd = pd.DataFrame({"Open": Cc, "High": Cc * (1 + boy_ / 2), "Low": Cc * (1 - boy_ / 2), "Close": Cc, "Adj Close": Cc, "Volume": 1.0},
                      index=gun)
    h = yg_pencere(_yg_gecerli(dd), 20)
    bek = {"KY_20": 18 / 20, "ONCEKI_MAX_20": 10 / 20, "SIRA_20": 1.0, "EN_COK_20": True, "EB1_20": 5.0, "EB2_20": 2.5,
           "KIRP_20": 0.5, "DIZI_20": 13}
    ok7 = all(abs(float(h[k_]) - float(v)) < 1e-9 for k_, v in bek.items())
    kontrol("T7 elle kurulmuş seri (KY 18/20, ONCEKI_MAX 10/20, SIRA 1, EB1 5, EB2 2,5, KIRP 0,5, DIZI 13)", ok7,
            {k_: h.get(k_) for k_ in bek})
    # T8 örnek dosyası okunur
    try:
        o = ky_ornekler()
        kods = [x["kod"] for x in o["ornekler"]]
        kontrol("T8 örnek dosyası okunur (5 haftalık destek + 2 KOCMT kaydı)", len(kods) == 7 and "KOCMT_K1" in kods and "KOCMT_K2" in kods, kods)
    except Exception as ex:
        kontrol("T8 örnek dosyası okunur", False, f"{type(ex).__name__}: {ex}")
    hepsi = all(x["gecti"] for x in sonuc)
    out = {"hepsi": hepsi, "testler": sonuc, "taban": taban, "surum": YG_SURUM, "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    yol = os.path.join(YG_ARA, f"test_yogun_{pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ')}.json")
    _ky_json(yol, out)
    log_ky.info("yogun-test %s: %d / %d geçti; %s", "GEÇTİ" if hepsi else "KALDI", sum(x["gecti"] for x in sonuc), len(sonuc), yol)
    if not hepsi:
        raise KYHata(f"yogun-test KALDI: {[x['test'] for x in sonuc if not x['gecti']]}")
    return out


# ---------------------------------------------------------------- yogun-betim
def _yg_yol(ad: str) -> str:
    et, karar, cik = KY_KOSU_V4["etiket"], KY_KOSU_V4["karar"], KY_KOSU_V4["cikti"]
    return {"csv": os.path.join(cik, f"kucuk_mum_yogun_{et}.csv"), "rapor": os.path.join(cik, f"KUCUK_MUM_YOGUN_BETIM_{et}.md"),
            "panel": os.path.join(YG_ARA, f"panel_yogun_{karar}.pkl"), "json": os.path.join(YG_ARA, f"yogun_{et}.json"),
            "bagimsiz": os.path.join(YG_ARA, "bagimsiz_yogun.json"), "R": os.path.join(KY_ARA, f"R_yatay_{et}.pkl"),
            "panel_v4": os.path.join(KY_ARA, f"panel_{karar}.pkl"), "liste_v4": os.path.join(KY_KLASOR, f"kucuk_mum_yatay_{et}.csv")}[ad]


def _yg_bul(FF: Dict[str, Dict[str, pd.DataFrame]], s: str) -> Tuple[Optional[str], Optional[pd.DataFrame]]:
    for pz in ("BIST", "ABD"):
        if s in FF.get(pz, {}):
            return pz, FF[pz][s]
    return None, None


def _yg_dogrula(P: pd.DataFrame, karar_s: str) -> Dict[str, Any]:
    """K10: havuz kümesi ve v3 / v4 değerleri 2. tur dosyalarıyla (panel_<karar>.pkl, R_yatay_<etiket>.pkl) birebir mi."""
    out: Dict[str, Any] = {}
    for ad in ("panel_v4", "R"):
        y = _yg_yol(ad)
        if not os.path.exists(y):
            out[ad] = {"dosya": y, "durum": "dosya yok; doğrulanamadı"}
            YG_HATA.append(f"doğrulama dosyası yok: {y}")
            continue
        X = pd.read_pickle(y)
        if "havuz" in X.columns:
            X = X[X["havuz"].fillna(False).astype(bool)]
        ks = set(zip(X["pazar"], X["sembol"].astype(str)))
        ps = set(zip(P["pazar"], P["sembol"].astype(str)))
        M = P.merge(X, on=["pazar", "sembol"], suffixes=("", "_x"), how="inner")
        fark: Dict[str, Any] = {"kume_esit": ks == ps, "yalniz_dosya": sorted(map(str, ks - ps))[:10], "yalniz_panel": sorted(map(str, ps - ks))[:10],
                                "n_dosya": len(ks), "n_panel": len(ps)}
        for c in ("BANT_6", "NET_6", "G5_MED", "G5_MAX"):
            if c + "_x" in M.columns:
                a, b = pd.to_numeric(M[c], errors="coerce"), pd.to_numeric(M[c + "_x"], errors="coerce")
                fark[f"{c}_max_fark"] = float((a - b).abs().max()) if (a.notna() | b.notna()).any() else 0.0
                fark[f"{c}_nan_farkli"] = int((a.isna() != b.isna()).sum())
        for c in ("v3", "v4"):
            if c + "_x" in M.columns:
                fark[f"{c}_farkli"] = int(sum(1 for u, v in zip(M[c], M[c + "_x"]) if _ky_b3(u) is not _ky_b3(v)))
        if "grup_x" in M.columns:
            gx = M["grup_x"].fillna("").astype(str)
            fark["grup_farkli"] = int((M["grup"].fillna("").astype(str) != gx).sum())
        bozuk = (not fark["kume_esit"]) or any(v > 1e-9 for k_, v in fark.items() if k_.endswith("_max_fark") and v == v) \
            or any(v for k_, v in fark.items() if k_.endswith(("_farkli", "_nan_farkli")))
        fark["durum"] = "BİREBİR" if not bozuk else "FARKLI"
        out[ad] = fark
        if bozuk:
            raise KYHata(f"yogun-betim: havuz / v3 / v4 değerleri {os.path.basename(y)} ile farklı: {fark}")
    return out


def _yg_ayrim(S: pd.DataFrame, N: int) -> List[Dict[str, Any]]:
    """Olumlu / olumsuz örnek günlerinde her ölçünün aralığı ve aralıkların çakışıp çakışmadığı (yalnız sayı)."""
    out = []
    pos, neg = S[S["tur"] == "olumlu"], S[S["tur"] == "olumsuz"]
    ad = [f"{m}_{N}" for m in YG_OLCU if m != "EN_COK"] + ["BANT_6", "NET_6", "ABSNET_6", "G5_MED", "G5_MAX"]
    for c in ad:
        a = pd.to_numeric(pos.get(c), errors="coerce").dropna(); b = pd.to_numeric(neg.get(c), errors="coerce").dropna()
        if not len(a) or not len(b):
            out.append({"olcu": c, "olumlu": None, "olumsuz": None, "cakisma": None}); continue
        cak = not (a.max() < b.min() or b.max() < a.min())
        out.append({"olcu": c, "olumlu": (float(a.min()), float(a.max()), int(len(a))), "olumsuz": (float(b.min()), float(b.max()), int(len(b))),
                    "cakisma": bool(cak)})
    return out


def _yg_t(v: Any, nd: int = 2) -> str:
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "-"
    if isinstance(v, (bool, np.bool_)):
        return "evet" if bool(v) else "hayır"
    return _f(v, nd)


def yg_betim() -> Dict[str, Any]:
    import IZ_KARNE
    for y in (KY_KONTROL, YG_ONKAYIT):
        kap = IZ_KARNE.ik_kontrol_kapisi(y)
        log_ky.info("yogun-betim: kontrol kapısı açık (%d madde): %s", kap["n"], y)
    E = YG_ESIK
    tst = yg_test()
    karar_s, et = KY_KOSU_V4["karar"], KY_KOSU_V4["etiket"]
    karar = pd.Timestamp(karar_s)
    _ky_cikti_kapisi([_yg_yol("csv"), _yg_yol("rapor")])
    KMH.km_karar_ayarla(KMH.KM_ESIK["karar_son"])
    T, FF, dur = ky_havuz_hesap()
    tehol = KMH._km_tehol()
    # --- panel (bütün havuz)
    rows: List[Dict[str, Any]] = []
    for pz in ("BIST", "ABD"):
        for s in T[pz].loc[T[pz]["havuz_b"], "sembol"]:
            try:
                r = yg_satir(FF[pz].get(s), karar)
            except Exception as ex:
                log_ky.warning("yogun %s %s: %s", pz, s, ex)
                r = {"neden": f"hata {type(ex).__name__}: {ex}"}
            r.update(pazar=pz, sembol=s, havuz=True)
            rows.append(r)
    P = pd.DataFrame(rows)
    P["ayiklama"] = ""
    for pz in ("BIST", "ABD"):
        dv = KMH.km_devralma_cikar(pz, karar)
        P.loc[(P["pazar"] == pz) & P["sembol"].isin(dv), "ayiklama"] = "teyitli devralma (kucuk_mum_devralma.csv)"
    P["grup"] = [ky_grup(a, b) for a, b in zip(P["v4"], P["v3"])]
    P["ABSNET_6"] = P["NET_6"].abs()
    dog = _yg_dogrula(P, karar_s)
    P.to_pickle(_yg_yol("panel"))
    log_ky.info("yogun panel: %d satır -> %s", len(P), _yg_yol("panel"))
    # --- örnekler
    orn = ky_ornekler()["ornekler"]
    S_rows = []
    for x in orn:
        for gun in x["karar_gunleri"]:
            d, kay = ky_seri(FF, x["pazar"], x["sembol"], gun, tehol)
            r = yg_satir(d, gun)
            r.update(kod=x["kod"], sembol=x["sembol"], pazar=x["pazar"], tur=x["tur"], kaynak=kay)
            S_rows.append(r)
    S = pd.DataFrame(S_rows)
    S["ABSNET_6"] = pd.to_numeric(S["NET_6"], errors="coerce").abs()
    # --- profil
    prof: Dict[str, List[Dict[str, Any]]] = {}
    for s, pz, b0, b1 in E["profil"]:
        L_ = []
        for cu in pd.date_range(b0, b1, freq="W-FRI"):
            d, kay = ky_seri(FF, pz, s, cu, tehol)
            r = yg_satir(d, cu)
            r.update(kaynak=kay)
            L_.append(r)
        prof[s] = L_
    # --- taban (bütün havuz) ve çaprazlar (ayıklanmamış havuz)
    N = E["N_ana"]
    tb: Dict[str, Any] = {}
    for pz in ("BIST", "ABD"):
        X = P[P["pazar"] == pz]
        Q = X[X["ayiklama"] == ""]
        yz = {}
        for c in (f"KY_{N}", f"SIRA_{N}", f"KIRP_{N}", f"KYG_{N}", f"KONUM_{N}"):
            v = pd.to_numeric(X[c], errors="coerce").dropna()
            yz[c] = {"n": int(len(v)), **{f"%{int(q * 100)}": float(v.quantile(q)) for q in E["yuzdelik"]}}
        ky_ = pd.to_numeric(X[f"KY_{N}"], errors="coerce"); si_ = pd.to_numeric(X[f"SIRA_{N}"], errors="coerce")
        say = {"havuz": int(len(X)), "olculen": int(ky_.notna().sum()), "yil_kisa": int((X[f"neden_y{N}"] == "yil_kisa").sum()),
               **{f"KY>={t:.2f}": int((ky_ >= t - 1e-12).sum()) for t in E["ky_esik"]},
               **{f"SIRA>={t:.2f}": int((si_ >= t - 1e-12).sum()) for t in E["sira_esik"]},
               "EN_COK": int(X[f"EN_COK_{N}"].eq(True).sum())}
        v4 = Q["v4"].eq(True)
        dip = pd.to_numeric(Q[f"KONUM_{N}"], errors="coerce") <= E["konum_dip"]
        cap_kos = {"v4 ve KY_30 >= 0,50": v4 & (pd.to_numeric(Q[f"KY_{N}"], errors="coerce") >= 0.5 - 1e-12),
                   "v4 ve EN_COK_30": v4 & Q[f"EN_COK_{N}"].eq(True),
                   "v4 ve SIRA_30 >= 0,90": v4 & (pd.to_numeric(Q[f"SIRA_{N}"], errors="coerce") >= 0.9 - 1e-12)}
        cap = {}
        for k_, m in cap_kos.items():
            cap[k_] = {"say": int(m.sum()), "ad": sorted(Q.loc[m, "sembol"]), "konum_dip_say": int((m & dip).sum()),
                       "konum_dip_ad": sorted(Q.loc[m & dip, "sembol"])}
        v3m = Q["V3M"].eq(True)
        tb[pz] = {"yuzdelik": yz, "say": say, "capraz": cap, "v4": int(v4.sum()), "A": int((Q["grup"] == "A").sum()),
                  "B": int((Q["grup"] == "B").sum()), "v4_V3M": int((v4 & v3m).sum()),
                  "B_den_A_ya": sorted(Q.loc[(Q["grup"] == "B") & v3m, "sembol"]),
                  "v4_dip": int((v4 & dip).sum())}
    # --- (d) bugünkü v4 listesi + dünkü 20 + ESAB + pozisyonlar
    Pi = P.set_index(["pazar", "sembol"])
    liste: Dict[Tuple[str, str], List[str]] = {}
    v4s = P[(P["v4"].eq(True)) & (P["ayiklama"] == "")]
    for _, r in v4s.iterrows():
        liste.setdefault((r["pazar"], r["sembol"]), []).append(f"v4 {r['grup']}")
    lv = _yg_yol("liste_v4")
    liste_esit: Any = "dosya yok"
    if os.path.exists(lv):
        C0 = pd.read_csv(lv)
        c0 = C0[(C0["v4"].astype(str).str.lower() == "true") & (C0["ayiklama"].fillna("").astype(str) == "")]
        cs_ = set(zip(c0["pazar"], c0["sembol"].astype(str)))
        liste_esit = cs_ == set(liste)
        if not liste_esit:
            raise KYHata(f"v4 listesi {os.path.basename(lv)} ile farklı: yalnız csv {sorted(cs_ - set(liste))[:10]}, yalnız panel {sorted(set(liste) - cs_)[:10]}")
    v3_dosya, dun = _ky_onceki_v3(karar)
    for i, (pz, s) in enumerate(dun):
        liste.setdefault((pz, s), []).append(f"dün v3 #{i + 1}")
    liste.setdefault((KY_V4_ESAB[1], KY_V4_ESAB[0]), []).append("ESAB örneği")
    for s in E["pozisyon"]:
        pz, _ = _yg_bul(FF, s)
        liste.setdefault((pz or "-", s), []).append("açık pozisyon")
    Lrows = []
    for (pz, s), kay in liste.items():
        if (pz, s) in Pi.index:
            r = Pi.loc[(pz, s)].to_dict(); r["not"] = ""
        else:
            d = FF.get(pz, {}).get(s)
            r = yg_satir(d, karar) if d is not None else {"neden": "veri_yok"}
            r["havuz"] = False; r["ayiklama"] = ""; r["grup"] = ""
            r["not"] = "havuzda yok (bilgi satırı)" if d is not None else "havuzda yok; veri yok"
            r["ABSNET_6"] = abs(r["NET_6"]) if isinstance(r.get("NET_6"), float) else np.nan
        r.update(pazar=pz, sembol=s, kaynak="; ".join(kay))
        Lrows.append(r)
    LT = pd.DataFrame(Lrows)
    if "neden_y30" in LT.columns:
        kis = LT["neden_y30"].fillna("").eq("yil_kisa")
        LT.loc[kis, "not"] = [("; ".join(x for x in (str(a) if isinstance(a, str) else "", f"YIL kısa ({int(n)} geçerli gün < 180): N = 30 ölçülemedi") if x))
                              for a, n in zip(LT.loc[kis, "not"], LT.loc[kis, "n_gecerli"])]
    sut = ["pazar", "sembol", "kaynak", "havuz", "ayiklama", "grup", "v4", "v3", "V3M", "BANT_6", "NET_6", "G5_MED", "G5_MAX"]
    for n_ in E["N"]:
        sut += [f"{m}_{n_}" for m in YG_OLCU] + [f"NORM_{n_}", f"NORMG_{n_}", f"nyil_{n_}", f"nonceki_{n_}", f"neden_y{n_}"]
    sut += ["n_gecerli", "son_gecerli", "not"]
    for c in sut:
        if c not in LT.columns:
            LT[c] = np.nan
    LT = LT[sut]
    _ky_yaz(_yg_yol("csv"), LT.to_csv(index=False))
    # --- bağımsız sağlama (yogun/bagimsiz_yogun.json; kucuk_mum_yatay'ı içe aktarmayan betik)
    bag = _yg_bagimsiz_karsilastir(S, P)
    ayr = {n_: _yg_ayrim(S, n_) for n_ in E["N"]}
    ozet = {"karar": karar_s, "etiket": et, "surum": YG_SURUM, "test": {"hepsi": tst["hepsi"], "taban": tst["taban"],
            "testler": [(x["test"], x["gecti"]) for x in tst["testler"]]},
            "dogrulama": dog, "liste_v4_esit": liste_esit, "dun_v3_dosya": v3_dosya, "taban": tb, "ayrim": {str(k_): v for k_, v in ayr.items()},
            "bagimsiz": bag, "ornek": S.to_dict(orient="records"), "profil": prof, "havuz_dur": {pz: {k_: v for k_, v in dur[pz].items()
            if not k_.endswith("_ad")} for pz in ("BIST", "ABD")}, "liste_n": int(len(LT)), "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    _ky_json(_yg_yol("json"), ozet)
    _ky_yaz(_yg_yol("rapor"), yg_rapor(S, prof, tb, tst, dog, LT, ayr, bag, liste_esit, v3_dosya))
    log_ky.info("yogun-betim bitti: %s, %s, %s", _yg_yol("rapor"), _yg_yol("csv"), _yg_yol("panel"))
    return ozet


def _yg_bagimsiz_karsilastir(S: pd.DataFrame, P: pd.DataFrame) -> Dict[str, Any]:
    y = _yg_yol("bagimsiz")
    if not os.path.exists(y):
        YG_HATA.append(f"bağımsız sağlama dosyası yok ({y}); karşılaştırma yapılmadı")
        return {"durum": "dosya yok"}
    B = json.load(open(y, encoding="utf-8"))
    out = []
    for b in B.get("satirlar", []):
        pz, s, k = b["pazar"], b["sembol"], b["karar"]
        m = S[(S["sembol"] == s) & (S["karar"] == k)]
        if not len(m):
            m = P[(P["pazar"] == pz) & (P["sembol"] == s) & (P["karar"] == k)]
        if not len(m):
            out.append({"pazar": pz, "sembol": s, "karar": k, "durum": "kodda satır yok"}); continue
        r = m.iloc[0]
        fk = {}
        for c, v in b["olcu"].items():
            a = r.get(c)
            if isinstance(v, bool) or isinstance(a, (bool, np.bool_)):
                fk[c] = 0.0 if bool(a) == bool(v) else 1.0
            else:
                fk[c] = abs(float(a) - float(v)) if (a is not None and v is not None) else np.nan
        mx = max(fk.values()) if fk else np.nan
        out.append({"pazar": pz, "sembol": s, "karar": k, "olcu_say": len(fk), "max_fark": mx, "durum": "AYNI" if mx <= 1e-9 else "FARKLI",
                    "farkli": sorted(c for c, v in fk.items() if not v <= 1e-9)})
    if any(x.get("durum") != "AYNI" for x in out):
        YG_HATA.append(f"bağımsız sağlama farkı: {[x for x in out if x.get('durum') != 'AYNI']}")
    return {"durum": "AYNI" if out and all(x.get("durum") == "AYNI" for x in out) else "FARKLI / EKSİK", "satirlar": out,
            "betik": B.get("betik", "")}


def yg_rapor(S: pd.DataFrame, prof: Dict[str, List[Dict[str, Any]]], tb: Dict[str, Any], tst: Dict[str, Any], dog: Dict[str, Any],
             LT: pd.DataFrame, ayr: Dict[int, List[Dict[str, Any]]], bag: Dict[str, Any], liste_esit: Any, v3_dosya: Optional[str]) -> str:
    E = YG_ESIK
    N = E["N_ana"]
    t30 = tst["taban"][str(N)]
    pos, neg = S[S["tur"] == "olumlu"], S[S["tur"] == "olumsuz"]
    a30 = {x["olcu"]: x for x in ayr[N]}
    ayiran = [x["olcu"] for x in ayr[N] if x["cakisma"] is False]
    ayirmayan = [x["olcu"] for x in ayr[N] if x["cakisma"] is True]

    def ar(c: str) -> str:
        x = a30.get(c)
        if not x or x["olumlu"] is None:
            return "-"
        return f"olumlu {_f(x['olumlu'][0])}-{_f(x['olumlu'][1])}, olumsuz {_f(x['olumsuz'][0])}-{_f(x['olumsuz'][1])}"
    en_pos = int(pos[f"EN_COK_{N}"].eq(True).sum()); en_neg = int(neg[f"EN_COK_{N}"].eq(True).sum())
    L = [f"# KÜÇÜK MUM YOĞUNLUĞU — 1. tur betimleme (karar {KY_KOSU_V4['karar']}; etiket {KY_KOSU_V4['etiket']})", "",
         "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_IS_TANIMI_2026-12-06.md. Kod: arastirma_cikti/oneri/kucuk_mum_yatay.py "
         "`yogun-test`, `yogun-betim` (bölüm 5c). BETİMLEME: kural, eşik önerisi, getiri / sonrası yok.", "",
         "## Düz dille (yalnız sayı)", "",
         f"1. Örnek günleri: olumlu {len(pos)} ({', '.join(f'{k_} x{v}' for k_, v in pos['kod'].value_counts(sort=False).items())}), olumsuz "
         f"{len(neg)} ({', '.join(f'{k_} x{v}' for k_, v in neg['kod'].value_counts(sort=False).items())}); pencere N = {N} geçerli gün.",
         f"2. N = {N}'da olumlu ve olumsuz aralıkları ÇAKIŞMAYAN ölçüler: {', '.join(ayiran) or 'yok'}.",
         f"3. Aralıkları çakışan ölçüler: {', '.join(ayirmayan) or 'yok'}.",
         f"4. KY_{N} {ar(f'KY_{N}')}; SIRA_{N} {ar(f'SIRA_{N}')}; EN_COK_{N} olumlu günlerin {en_pos} / {len(pos)}'inde, olumsuzların "
         f"{en_neg} / {len(neg)}'inde evet.",
         f"5. 'Bir iki uzun mum' örneklerde: olumlu günlerde EB1_{N} {_f(pos[f'EB1_{N}'].min())}-{_f(pos[f'EB1_{N}'].max())}, EB2_{N} "
         f"{_f(pos[f'EB2_{N}'].min())}-{_f(pos[f'EB2_{N}'].max())} normal mum; KIRP_{N} {ar(f'KIRP_{N}')}; ORT_{N} {ar(f'ORT_{N}')}.",
         f"6. Rastgele seri tabanı (sabit oynaklık, {t30['tekrar']} tekrar): EN_COK_{N} payı %{_f(t30['EN_COK_pay'] * 100, 1)}; "
         f"SIRA_{N} >= 0,90 payı %{_f(t30['SIRA_090_pay'] * 100, 1)}.",
         f"7. Havuz (karar {KY_KOSU_V4['karar']}): KY_{N} ortancası BIST {_f(tb['BIST']['yuzdelik'][f'KY_{N}']['%50'])}, ABD "
         f"{_f(tb['ABD']['yuzdelik'][f'KY_{N}']['%50'])}; EN_COK_{N} BIST {tb['BIST']['say']['EN_COK']} / {tb['BIST']['say']['havuz']}, ABD "
         f"{tb['ABD']['say']['EN_COK']} / {tb['ABD']['say']['havuz']}; SIRA_{N} >= 0,90 BIST {tb['BIST']['say']['SIRA>=0.90']}, ABD "
         f"{tb['ABD']['say']['SIRA>=0.90']}.",
         f"8. v4 (bant) geçen ayıklanmamış adlar BIST {tb['BIST']['v4']}, ABD {tb['ABD']['v4']}; bunlardan EN_COK_{N} BIST "
         f"{tb['BIST']['capraz']['v4 ve EN_COK_30']['say']}, ABD {tb['ABD']['capraz']['v4 ve EN_COK_30']['say']}; KY_{N} >= 0,50 BIST "
         f"{tb['BIST']['capraz']['v4 ve KY_30 >= 0,50']['say']}, ABD {tb['ABD']['capraz']['v4 ve KY_30 >= 0,50']['say']}.",
         f"9. G5_MAX şartı kalksa (V3M): v4 ile V3M BIST {tb['BIST']['v4_V3M']}, ABD {tb['ABD']['v4_V3M']}; bugünkü B grubundan A'ya geçecek "
         f"BIST {len(tb['BIST']['B_den_A_ya'])}, ABD {len(tb['ABD']['B_den_A_ya'])} ad.",
         f"10. Sınır: {len(S)} karar günü (n küçük); havuz bugünün kümesi; ABD verisi 2025-06'dan başladığı için RKLB (Mart 2026) YIL'ı "
         f"{_yg_t(S.loc[S['sembol'] == 'RKLB', f'nyil_{N}'].min(), 0)} gün (250 değil).", ""]
    # örnek tabloları
    kol = YG_OLCU
    for n_ in E["N"]:
        L += [f"## Örnekler, N = {n_}", "",
              "| Örnek | Tür | Karar | " + " | ".join(f"{m}_{n_}" for m in kol) + " | BANT_6 | NET_6 | G5_MED | G5_MAX | YIL |",
              "|" + "---|" * (len(kol) + 8)]
        for _, r in S.iterrows():
            L.append(f"| {r['kod']} | {r['tur']} | {r['karar']} | " + " | ".join(_yg_t(r.get(f'{m}_{n_}'), 0 if m == 'DIZI' else 2) for m in kol)
                     + f" | {_yg_t(r.get('BANT_6'))} | {_yg_t(r.get('NET_6'))} | {_yg_t(r.get('G5_MED'))} | {_yg_t(r.get('G5_MAX'))} | "
                     f"{_yg_t(r.get(f'nyil_{n_}'), 0)} |")
        L.append("")
        L += [f"Aralık (N = {n_}; olumlu min-max / olumsuz min-max / çakışma):", ""]
        for x in ayr[n_]:
            if x["olumlu"] is None:
                continue
            L.append(f"- {x['olcu']}: {_f(x['olumlu'][0])}-{_f(x['olumlu'][1])} / {_f(x['olumsuz'][0])}-{_f(x['olumsuz'][1])} / "
                     f"{'çakışıyor' if x['cakisma'] else 'ÇAKIŞMIYOR'}")
        L.append("")
    L += ["Not: KYG = gövde <= %1,0 payı; KYGR = gövde <= 0,75 x NORMG payı; YIL = ölçüde kullanılan geçerli gün sayısı.", ""]
    # profil
    for s, rows in prof.items():
        L += [f"## Profil: {s} (her Cuma)", "", "| Cuma | KY_30 | SIRA_30 | EN_COK_30 | KIRP_30 | EB1_30 | KONUM_30 | BANT_6 | NET_6 | v4 | veri |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            L.append(f"| {r['karar']} | {_yg_t(r.get('KY_30'))} | {_yg_t(r.get('SIRA_30'))} | {_yg_t(r.get('EN_COK_30'))} | {_yg_t(r.get('KIRP_30'))} | "
                     f"{_yg_t(r.get('EB1_30'))} | {_yg_t(r.get('KONUM_30'))} | {_yg_t(r.get('BANT_6'))} | {_yg_t(r.get('NET_6'))} | "
                     f"{_yg_t(r.get('v4'))} | {r.get('kaynak', '')} |")
        L.append("")
    # taban
    L += [f"## Taban (karar {KY_KOSU_V4['karar']}; havuz, pazar pazar; N = {N})", ""]
    for pz in ("BIST", "ABD"):
        t = tb[pz]
        L += [f"### {pz} (havuz {t['say']['havuz']}, ölçülen {t['say']['olculen']}, YIL kısa {t['say']['yil_kisa']})", "",
              "| Ölçü | n | " + " | ".join(f"%{int(q * 100)}" for q in E["yuzdelik"]) + " |", "|" + "---|" * (len(E["yuzdelik"]) + 2)]
        for c, v in t["yuzdelik"].items():
            L.append(f"| {c} | {v['n']} | " + " | ".join(_f(v[f'%{int(q * 100)}']) for q in E["yuzdelik"]) + " |")
        L += ["", "Sayılar: " + "; ".join(f"{k_.replace('.', ',')} {v}" for k_, v in t["say"].items() if k_ not in ("havuz", "olculen", "yil_kisa")), "",
              f"Çaprazlar (ayıklanmamış havuz; v4 = {t['v4']}, A {t['A']}, B {t['B']}; v4 ve KONUM_30 <= 0,33: {t['v4_dip']}):", ""]
        for k_, v in t["capraz"].items():
            L.append(f"- {k_}: {v['say']}" + (f" ({', '.join(v['ad'])})" if 0 < v["say"] <= 40 else "")
                     + f"; KONUM_30 <= 0,33 alt kümesi {v['konum_dip_say']}" + (f" ({', '.join(v['konum_dip_ad'])})" if v["konum_dip_ad"] else ""))
        L += [f"- G5_MAX şartı kalkarsa: v4 ile V3M {t['v4_V3M']}; B'den A'ya geçecek {len(t['B_den_A_ya'])}: {', '.join(t['B_den_A_ya']) or 'yok'}", ""]
    L += ["### Rastgele seri tabanı (yogun-test T1; sabit oynaklık, günlük %2, fitil %1, 320 gün)", "",
          "| N | tekrar | EN_COK payı | SIRA >= 0,90 payı | SIRA >= 0,95 payı | KY ortancası | ONCEKI_MAX ortancası |", "|---|---|---|---|---|---|---|"]
    for n_ in E["N"]:
        t = tst["taban"][str(n_)]
        L.append(f"| {n_} | {t['tekrar']} | %{_f(t['EN_COK_pay'] * 100, 1)} ({t['EN_COK_say']}) | %{_f(t['SIRA_090_pay'] * 100, 1)} | "
                 f"%{_f(t['SIRA_095_pay'] * 100, 1)} | {_f(t['KY_med'])} | {_f(t['ONCEKI_MAX_med'])} |")
    L.append("")
    # liste özeti
    LTd = LT[LT["kaynak"].str.contains("dün v3|ESAB|pozisyon")]
    L += [f"## Liste (arastirma_cikti/oneri/kucuk_mum_yogun_{KY_KOSU_V4['etiket']}.csv; {len(LT)} satır; v4 listesi 2. tur csv'siyle "
          f"{'birebir' if liste_esit is True else liste_esit})", "",
          f"Dünkü 20 ({v3_dosya}), ESAB ve açık pozisyonlar (N = 30):", "",
          "| Pazar | Hisse | Kaynak | v4 | grup | KY_30 | SIRA_30 | EN_COK_30 | KIRP_30 | EB1_30 | KYG_30 | KONUM_30 | DUSUS_30 | BANT_6 | NET_6 | G5_MED | not |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in LTd.iterrows():
        L.append(f"| {r['pazar']} | {r['sembol']} | {r['kaynak']} | {_yg_t(_ky_b3(r['v4']))} | {r['grup'] if isinstance(r['grup'], str) and r['grup'] else '-'} | "
                 + " | ".join(_yg_t(r.get(c)) for c in ("KY_30", "SIRA_30")) + f" | {_yg_t(_ky_b3(r.get('EN_COK_30')))} | "
                 + " | ".join(_yg_t(r.get(c)) for c in ("KIRP_30", "EB1_30", "KYG_30", "KONUM_30", "DUSUS_30", "BANT_6", "NET_6", "G5_MED"))
                 + f" | {r['not'] if isinstance(r['not'], str) else ''} |")
    L.append("")
    # doğrulama ve bağımsız sağlama
    L += ["## Doğrulama (K10) ve bağımsız sağlama (K11)", ""]
    for ad, v in dog.items():
        L.append(f"- {os.path.basename(_yg_yol(ad))}: {v.get('durum')}; " + ", ".join(f"{k_} {v_}" for k_, v_ in v.items()
                                                                                   if k_ not in ('durum', 'yalniz_dosya', 'yalniz_panel')))
    L.append(f"- Bağımsız sağlama ({bag.get('betik', '-')}): {bag.get('durum')}")
    for x in bag.get("satirlar", []):
        L.append(f"  - {x['pazar']} {x['sembol']} {x['karar']}: {x.get('durum')} ({x.get('olcu_say', 0)} ölçü, en büyük fark {_yg_t(x.get('max_fark'), 12)})"
                 + (f"; farklı: {', '.join(x['farkli'])}" if x.get("farkli") else ""))
    L += ["", "## Testler (yogun-test)", ""] + [f"- {'GEÇTİ' if x['gecti'] else 'KALDI'}: {x['test']}" for x in tst["testler"]]
    L += ["", "## Sınırlar", "",
          f"- {len(S)} karar günü ({len(pos)} olumlu, {len(neg)} olumsuz; KOCMT satırları 6 Aralık EK ile eklendi): aralık karşılaştırması betimlemedir; kural / eşik değildir.",
          "- Havuz bugünün kümesi (hayatta kalma); ABD fiyat verisi 2025-06-02'den: Mart 2026 karar günlerinde YIL 250 günden kısa.",
          "- TEHOL 2024 satırları kucuk/tehol_gunluk.pkl'den (BIST seti 2024-12-04'ten başlıyor).",
          "- Getiri / sonrası hesaplanmadı; 'sıçrama' tezi ölçülmedi.", "",
          "## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"] + [f"| {k} | {y} | {z} |" for k, y, z in YG_KONTROL_TABLO]
    L += ["", "## HATA", ""] + ([f"- {h}" for h in YG_HATA] or ["- (koşu sırasında yok)"]) + [""]
    return "\n".join(L)


# ============================================================ 5d) KOCMT 1. / 2. KUTU KARŞILAŞTIRMASI (EK İŞ A; BETİMLEME; 6 Aralık 2026)
# Bağlayıcı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ A. Kural / eşik / getiri YOK; yalnız sayı.
# Veri: KM_SCR/bist/fiyat.pkl (km_veri_yukle; 2026-12-04 sonrası atılır), DÜZELTİLMEMİŞ OHLC (yalnız oran). Geçerli gün: V > 0, H > L.
# Haftalık (W-FRI) mum yalnız geçerli günlerden kurulur; en az 1 geçerli günü olan hafta sayılır (uygulama okuması; bayram haftası 2 gün).
# Komut: python arastirma_cikti/oneri/kucuk_mum_yatay.py kocmt [--cikti]
KK_ESIK: Dict[str, Any] = {
    "sembol": "KOCMT", "pazar": "BIST", "grafik_son": "2026-12-04", "grafik_bas": "2025-12-01",
    "kutu": {"K1": ("2026-03-02", "2026-06-12"), "K1S": ("2026-05-04", "2026-06-12"), "K1G": ("2025-12-01", "2026-06-12"),
             "K2": ("2026-10-26", "2026-12-04")},
    "kutu_hafta": {"K1": 15, "K1S": 6, "K1G": 28, "K2": 6},   # iş tanımındaki hafta sayıları (tutmazsa durur)
    "h_kod": 26, "h_yil": 52, "g_kod": 120, "g_yil": 250, "p_kucuk": 0.75, "zipla": 1.5, "gun_sicra": 0.09,
    "doji": 0.005, "kgovde": 0.01, "once_h": 26, "hacim_once": 120, "s2_pay": 0.20, "top_n": 5,
}
KK_ETIKET = "2026-12-06"
KK_HATA: List[str] = []


def _kk_gunluk(d: pd.DataFrame) -> pd.DataFrame:
    g = d[(d["Volume"] > 0) & (d["High"] > d["Low"])][["Open", "High", "Low", "Close", "Volume"]].astype(float)
    return g


def _kk_haftalik(g: pd.DataFrame) -> pd.DataFrame:
    w = g.groupby(g.index.to_period("W-FRI")).agg(O=("Open", "first"), H=("High", "max"), L=("Low", "min"), C=("Close", "last"),
                                                  V=("Volume", "sum"), n=("Close", "size"))
    w.index = w.index.end_time.normalize()
    return w.rename(columns={"O": "Open", "H": "High", "L": "Low", "C": "Close", "V": "Volume"})


def _kk_boy(x: pd.DataFrame) -> pd.Series:
    return (x["High"] - x["Low"]) / x["Close"]


def _kk_egim(c: pd.Series, gunluk: bool) -> float:
    """Kapanışların doğrusal eğimi, ortalama kapanışın yüzdesi / hafta (günlükte gün eğimi x 5)."""
    if len(c) < 2:
        return np.nan
    b = np.polyfit(np.arange(len(c)), c.to_numpy(float), 1)[0]
    return float(b / c.mean() * 100 * (5 if gunluk else 1))


def kk_kutu_olcu(g: pd.DataFrame, w: pd.DataFrame, bas: str, son: str) -> Dict[str, Dict[str, Any]]:
    """Bir kutu için haftalık ve günlük ölçüler (EK İŞ A 1-10). g / w 2026-12-04'e kadar geçerli günlük / haftalık seri."""
    E = KK_ESIK
    b, s = pd.Timestamp(bas), pd.Timestamp(son)
    gs = pd.Timestamp(E["grafik_son"])
    out: Dict[str, Dict[str, Any]] = {}
    for per, X in (("haftalik", w), ("gunluk", g)):
        gunluk = per == "gunluk"
        hb = pd.Period(b, freq="W-FRI").end_time.normalize()   # kutunun ilk haftası (Cuma)
        hs = pd.Period(s, freq="W-FRI").end_time.normalize()
        ilk = b if gunluk else hb
        K = X[(X.index >= ilk) & (X.index <= s)]
        if not len(K):
            raise KYHata(f"kutu boş: {bas}..{son} {per}")
        once = X[X.index < K.index[0]]
        boy = _kk_boy(K)
        govde = (K["Close"] - K["Open"]).abs() / K["Open"]
        n_kod, n_yil = (E["g_kod"], E["g_yil"]) if gunluk else (E["h_kod"], E["h_yil"])
        cet_kod = float(_kk_boy(once.tail(n_kod)).median()) if len(once) >= n_kod else np.nan
        cet_yil = float(_kk_boy(X[X.index <= K.index[-1]].tail(n_yil)).median())
        cet_gr = float(_kk_boy(X[X.index <= gs].tail(n_yil)).median())
        Wg = w[w.index <= gs].tail(E["h_yil"])                                      # 4 Ara grafiğinde görünen 52 hafta
        gH, gL = float(Wg["High"].max()), float(Wg["Low"].min())
        Wy = w[w.index <= hs].tail(E["h_yil"])
        yH, yL = float(Wy["High"].max()), float(Wy["Low"].min())
        pc = float(K["Close"].median())
        srt = np.sort(boy.to_numpy())[::-1]
        bant = float((K["High"].max() - K["Low"].min()) / pc)
        net = float((K["Close"].iloc[-1] - K["Open"].iloc[0]) / pc)
        deg = np.r_[K["Close"].iloc[0] - K["Open"].iloc[0], np.diff(K["Close"].to_numpy(float))]
        verim = float(abs(K["Close"].iloc[-1] - K["Open"].iloc[0]) / np.abs(deg).sum()) if np.abs(deg).sum() > 0 else np.nan
        bm = float(boy.median())
        o: Dict[str, Any] = {
            "uzunluk_hafta": int(len(w[(w.index >= hb) & (w.index <= hs)])),
            "uzunluk_gun": int(len(g[(g.index >= b) & (g.index <= s)])), "n_bar": int(len(K)),
            "boy_ortanca_%": bm * 100, "boy_ortalama_%": float(boy.mean()) * 100, "boy_en_buyuk1_%": float(srt[0]) * 100,
            "boy_en_buyuk2_%": float(srt[1]) * 100 if len(srt) > 1 else np.nan, "govde_ortanca_%": float(govde.median()) * 100,
            "doji_payi": float((govde <= E["doji"] + 1e-12).mean()) if gunluk else np.nan,
            "kucuk_govde_payi": float((govde <= E["kgovde"] + 1e-12).mean()) if gunluk else np.nan,
            "boy_ortanca_TL": float((K["High"] - K["Low"]).median()),
            "gorunen_dogrusal": float((K["High"] - K["Low"]).median() / (gH - gL)),
            "gorunen_log": float(np.log(K["High"] / K["Low"]).median() / np.log(gH / gL)),
            "cetvel_kod_%": cet_kod * 100, "cetvel_yil_%": cet_yil * 100, "cetvel_grafik_%": cet_gr * 100,
            "boy/cetvel_kod": bm / cet_kod, "boy/cetvel_yil": bm / cet_yil, "boy/cetvel_grafik": bm / cet_gr,
        }
        for ad, c in (("kod", cet_kod), ("yil", cet_yil), ("grafik", cet_gr)):
            m = boy <= E["p_kucuk"] * c + 1e-12 if c == c else pd.Series(False, index=boy.index)
            o[f"kucuk_say_{ad}"] = int(m.sum()); o[f"kucuk_pay_{ad}"] = float(m.mean()) if c == c else np.nan
        o.update({"bant_%": bant * 100, "bant/cetvel_kod": bant / cet_kod, "bant/cetvel_yil": bant / cet_yil, "bant/cetvel_grafik": bant / cet_gr,
                  "net_%": net * 100, "net/cetvel_kod": net / cet_kod, "net/cetvel_yil": net / cet_yil, "net/cetvel_grafik": net / cet_gr,
                  "egim_%_hafta": _kk_egim(K["Close"], gunluk), "adim_verimi": verim,
                  "zipla_say_1.5xgrafik": int((boy >= E["zipla"] * cet_gr).sum()),
                  "kirpilmis_boy/cetvel_grafik": float(srt[2:].mean() / cet_gr) if len(srt) > 2 else np.nan})
        if gunluk:
            ch = g["Close"].pct_change().reindex(K.index)
            o["en_buyuk_gunluk_degisim_%"] = float(ch.abs().max() * 100)
            o["gun_sicra_9_say"] = int((ch.abs() >= E["gun_sicra"] - 1e-12).sum())
            vo = g["Volume"]
            vk = K["Volume"]
            vonce = vo[vo.index < K.index[0]].tail(E["hacim_once"])
            o["hacim_kutu/once120"] = float(vk.median() / vonce.median()) if len(vonce) else np.nan
            o["hacim_max/kutu_ortanca"] = float(vk.max() / vk.median())
        o["konum_52h"] = float((pc - yL) / (yH - yL)) if yH > yL else np.nan
        o["konum_grafik"] = float((pc - gL) / (gH - gL)) if gH > gL else np.nan
        W26 = w[w.index < hb].tail(E["once_h"])
        if len(W26):
            ip = W26["High"].idxmax()
            o["once26_tepe_dip_%"] = float(W26.loc[W26.index >= ip, "Low"].min() / W26["High"].max() - 1) * 100
            o["once26_haftalik_boy_ortanca_%"] = float(_kk_boy(W26).median() * 100)
        out[per] = o
    return out


KK_SATIR = [  # (anahtar, gösterim adı, ondalık)
    ("uzunluk_hafta", "Uzunluk: hafta", 0), ("uzunluk_gun", "Uzunluk: geçerli gün", 0),
    ("boy_ortanca_%", "Boy ortanca %", 2), ("boy_ortalama_%", "Boy ortalama %", 2), ("boy_en_buyuk1_%", "En büyük boy %", 2),
    ("boy_en_buyuk2_%", "2. büyük boy %", 2), ("govde_ortanca_%", "Gövde ortanca %", 2), ("doji_payi", "Doji payı (<= %0,5)", 2),
    ("kucuk_govde_payi", "Küçük gövde payı (<= %1)", 2),
    ("boy_ortanca_TL", "Boy ortanca TL", 3), ("gorunen_dogrusal", "Görünen yükseklik (doğrusal)", 3), ("gorunen_log", "Görünen yükseklik (log)", 3),
    ("cetvel_kod_%", "Cetvel KOD %", 2), ("cetvel_yil_%", "Cetvel YIL %", 2), ("cetvel_grafik_%", "Cetvel GRAFİK %", 2),
    ("boy/cetvel_kod", "Boy / KOD", 2), ("boy/cetvel_yil", "Boy / YIL", 2), ("boy/cetvel_grafik", "Boy / GRAFİK", 2),
    ("kucuk_say_kod", "Küçük mum sayısı (KOD)", 0), ("kucuk_pay_kod", "Küçük mum payı (KOD)", 2),
    ("kucuk_say_yil", "Küçük mum sayısı (YIL)", 0), ("kucuk_pay_yil", "Küçük mum payı (YIL)", 2),
    ("kucuk_say_grafik", "Küçük mum sayısı (GRAFİK)", 0), ("kucuk_pay_grafik", "Küçük mum payı (GRAFİK)", 2),
    ("bant_%", "Bant %", 1), ("bant/cetvel_kod", "Bant / KOD", 2), ("bant/cetvel_yil", "Bant / YIL", 2), ("bant/cetvel_grafik", "Bant / GRAFİK", 2),
    ("net_%", "Net kayma %", 1), ("net/cetvel_kod", "Net / KOD", 2), ("net/cetvel_yil", "Net / YIL", 2), ("net/cetvel_grafik", "Net / GRAFİK", 2),
    ("egim_%_hafta", "Eğim % / hafta", 2), ("adim_verimi", "Adım verimi", 2),
    ("zipla_say_1.5xgrafik", "Zıplama mumu (>= 1,5 x GRAFİK)", 0), ("kirpilmis_boy/cetvel_grafik", "Kırpılmış boy / GRAFİK", 2),
    ("en_buyuk_gunluk_degisim_%", "En büyük günlük değişim %", 1), ("gun_sicra_9_say", "|değişim| >= %9 gün", 0),
    ("konum_52h", "Konum (52 hafta, kutu sonu)", 2), ("konum_grafik", "Konum (4 Ara grafiği)", 2),
    ("once26_tepe_dip_%", "Önceki 26 hafta tepe-dip %", 1), ("once26_haftalik_boy_ortanca_%", "Öncesi haftalık boy ortanca %", 2),
    ("hacim_kutu/once120", "Hacim kutu / önceki 120 gün", 2), ("hacim_max/kutu_ortanca", "En büyük hacim / kutu ortanca", 2),
]
KK_BIRIM_OLMAYAN = ("uzunluk_hafta", "uzunluk_gun", "konum_52h", "konum_grafik")


def kk_hesap() -> Tuple[Dict[str, Dict[str, Dict[str, Any]]], pd.DataFrame, pd.DataFrame]:
    E = KK_ESIK
    with KMH._km_test_baglam():
        F, _ = KMH.km_veri_yukle(E["pazar"])
    if E["sembol"] not in F:
        raise KYHata(f"{E['sembol']} verisi yok")
    d = ky_kes(F[E["sembol"]], E["grafik_son"])
    g = _kk_gunluk(d)
    w = _kk_haftalik(g)
    R: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for k, (b, s) in E["kutu"].items():
        R[k] = kk_kutu_olcu(g, w, b, s)
        if R[k]["haftalik"]["uzunluk_hafta"] != E["kutu_hafta"][k]:
            raise KYHata(f"{k}: hafta sayısı {R[k]['haftalik']['uzunluk_hafta']} != iş tanımı {E['kutu_hafta'][k]}")
    return R, g, w


def kk_fark(R: Dict[str, Dict[str, Dict[str, Any]]]) -> List[Tuple[str, str, float, float, float]]:
    """K1 / K2 oranı (|ln oran| büyükten küçüğe); uzunluk ve konum dışı, iki değer de sıfırdan farklı ve aynı işaretli."""
    out = []
    for per in ("haftalik", "gunluk"):
        for k, ad, _ in KK_SATIR:
            if k in KK_BIRIM_OLMAYAN or k.startswith("uzunluk") or "_say" in k:   # sayılar kutu uzunluğuyla büyür: pay kullanılır
                continue
            if per == "gunluk" and k.startswith("once26"):                    # periyottan bağımsız (haftalık satırda bir kez)
                continue
            a, b = R["K1"][per].get(k), R["K2"][per].get(k)
            try:
                a, b = float(a), float(b)
            except Exception:
                continue
            if not (np.isfinite(a) and np.isfinite(b)) or a == 0 or b == 0 or np.sign(a) != np.sign(b):
                continue
            out.append((per, ad, a, b, a / b))
    return sorted(out, key=lambda x: -abs(np.log(x[4])))


def kk_sifir(R: Dict[str, Dict[str, Dict[str, Any]]]) -> List[Tuple[str, str, float, float]]:
    """K1 ya da K2'de sıfır olup ötekinde sıfır olmayan pay / ölçüler (oran tanımsız; ayrı yazılır)."""
    out = []
    for per in ("haftalik", "gunluk"):
        for k, ad, _ in KK_SATIR:
            if k in KK_BIRIM_OLMAYAN or k.startswith("uzunluk") or "_say" in k:
                continue
            try:
                a, b = float(R["K1"][per].get(k)), float(R["K2"][per].get(k))
            except Exception:
                continue
            if np.isfinite(a) and np.isfinite(b) and (a == 0) != (b == 0):
                out.append((per, ad, a, b))
    return out


def _kk_tr(v: Any, nd: int) -> str:
    try:
        v = float(v)
    except Exception:
        return "-"
    if not np.isfinite(v):
        return "-"
    return f"{v:.{nd}f}".replace(".", ",")


def kk_rapor(R: Dict[str, Dict[str, Dict[str, Any]]], fark: List[Tuple[str, str, float, float, float]]) -> str:
    E = KK_ESIK
    ks = list(E["kutu"])
    L = ["# KOCMT 1. / 2. kutu karşılaştırması (6 Aralık 2026)", "",
         "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ A. Kod: kucuk_mum_yatay.py `kocmt` (bölüm 5d). "
         "Veri: düzeltilmemiş OHLC, yalnız oran; geçerli gün hacim > 0 ve en yüksek > en düşük. BETİMLEME: kural, eşik, getiri yok.", "",
         "Kutular: " + "; ".join(f"{k} = {b} .. {s}" for k, (b, s) in E["kutu"].items()) + ". KOD cetveli = kutudan önceki 26 hafta (günlükte 120 gün); "
         "YIL = kutu sonuna kadar 52 hafta (günlükte 250 gün; kutu dahil); GRAFİK = 4 Aralık 2026'ya kadar 52 hafta (250 gün; dört kutu için aynı).", "",
         "## Düz dille (yalnız sayı)", ""]
    h1, h2 = R["K1"]["haftalik"], R["K2"]["haftalik"]
    L.append(f"- ÖLÇEK: haftalık boy ortancası K1 %{_kk_tr(h1['boy_ortanca_%'], 1)} ({_kk_tr(h1['boy_ortanca_TL'], 3)} TL), K2 "
             f"%{_kk_tr(h2['boy_ortanca_%'], 1)} ({_kk_tr(h2['boy_ortanca_TL'], 3)} TL); 4 Aralık grafiğinde doğrusal eksende görünen yükseklik "
             f"K1 {_kk_tr(h1['gorunen_dogrusal'], 3)}, K2 {_kk_tr(h2['gorunen_dogrusal'], 3)} (grafik yüksekliğinin payı); log eksende K1 "
             f"{_kk_tr(h1['gorunen_log'], 3)}, K2 {_kk_tr(h2['gorunen_log'], 3)}.")
    L.append(f"- PERSPEKTİF: K2'nin haftalık boyu KOD cetveline göre {_kk_tr(h2['boy/cetvel_kod'], 2)} (cetvel %{_kk_tr(h2['cetvel_kod_%'], 1)}), "
             f"GRAFİK cetveline göre {_kk_tr(h2['boy/cetvel_grafik'], 2)} (cetvel %{_kk_tr(h2['cetvel_grafik_%'], 1)}); K1'in boyu KOD cetveline göre "
             f"{_kk_tr(h1['boy/cetvel_kod'], 2)} (cetvel %{_kk_tr(h1['cetvel_kod_%'], 1)}), GRAFİK cetveline göre {_kk_tr(h1['boy/cetvel_grafik'], 2)}.")
    L.append(f"- UZUNLUK: K1 {h1['uzunluk_hafta']} hafta, K1G {R['K1G']['haftalik']['uzunluk_hafta']} hafta, K2 {h2['uzunluk_hafta']} hafta.")
    L += ["", f"## Farkı en çok taşıyan {E['top_n']} ölçü (K1 / K2 oranı; |ln oran| büyükten; uzunluk ve konum hariç)", "",
          "| # | Periyot | Ölçü | K1 | K2 | K1 / K2 |", "|---|---|---|---|---|---|"]
    for i, (per, ad, a, b, r) in enumerate(fark[:E["top_n"]]):
        L.append(f"| {i + 1} | {per} | {ad} | {_kk_tr(a, 3)} | {_kk_tr(b, 3)} | {_kk_tr(r, 2)} |")
    L += ["", "Sayı satırları (küçük mum sayısı, zıplama sayısı) sıralamaya girmez (kutu uzunluğuyla büyür; payları girer). Oranı tanımsız "
          "(bir kutuda sıfır) ölçüler: " + ("; ".join(f"{per} {ad}: K1 {_kk_tr(a, 2)}, K2 {_kk_tr(b, 2)}" for per, ad, a, b in kk_sifir(R)) or "yok") + "."]
    for per in ("haftalik", "gunluk"):
        L += ["", f"## Tablo: {'haftalık' if per == 'haftalik' else 'günlük'}", "", "| Ölçü | " + " | ".join(ks) + " |", "|---|" + "---|" * len(ks)]
        for k, ad, nd in KK_SATIR:
            if all(R[x][per].get(k) is None for x in ks):
                continue
            L.append(f"| {ad} | " + " | ".join(_kk_tr(R[x][per].get(k), nd) for x in ks) + " |")
    L += ["", "Not: günlük satırlarda cetvel KOD = önceki 120 geçerli gün, YIL = kutu sonuna kadar 250 gün, GRAFİK = 4 Aralık'a kadar 250 gün; "
          "eğim günlükte gün eğimi x 5 (% / hafta). Haftalık mum yalnız geçerli günlerden; 2026-05-29 haftası 2 gün (bayram).", "",
          "## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"]
    kt = dict((k, (y, z)) for k, y, z in YG_KONTROL_TABLO)
    kt["K10"] = ("EVET", "kutu hafta sayıları iş tanımıyla (15 / 6 / 28 / 6) mekanik denetlenir (kk_hesap durur); haftalık mumlar ham günlükten yeniden kuruldu")
    kt["K6"] = ("EVET", "ham OHLC, yalnız oran; KOCMT Adj Close / Close 2024-12 - 2026-12 boyunca 1,00 (bölünme / düzeltme yok, denetlendi)")
    kt["K7"] = ("UYGULANMAZ", "tek hisse, iki kutu; evren yok")
    kt["K8"] = ("UYGULANMAZ", "bir hisse, iki kutu (n = 2 kutu): betimleme; kural çıkarılmaz")
    kt["K11"] = ("EVET", "K1 ve K2 haftalık boy ortancası, bant ve küçük mum sayısı (GRAFİK) bağımsız kısa betikle (yogun/bagimsiz_kocmt.py) aynı")
    L += [f"| {k} | {y} | {z} |" for k, (y, z) in kt.items()]
    L += ["", "## HATA", ""] + ([f"- {h}" for h in KK_HATA] or ["- (koşu sırasında yok)"]) + [""]
    return "\n".join(L)


def _kk_mum(ax: Any, X: pd.DataFrame, gen: float, olcek: Optional[float] = None) -> None:
    """Basit mum çizimi (x = tarih sayısı). olcek verilirse fiyat (fiyat / olcek - 1) x 100 yüzdeye çevrilir."""
    import matplotlib.dates as mdates
    for t, r in X.iterrows():
        o, h, l, c = (r["Open"], r["High"], r["Low"], r["Close"])
        if olcek:
            o, h, l, c = [(v / olcek - 1) * 100 for v in (o, h, l, c)]
        x = mdates.date2num(t)
        renk = "#2e7d32" if c >= o else "#c62828"
        ax.plot([x, x], [l, h], color=renk, lw=0.8)
        ax.add_patch(__import__("matplotlib").patches.Rectangle((x - gen / 2, min(o, c)), gen, max(abs(c - o), 1e-9), color=renk))
    ax.xaxis_date()


def kk_pdf(R: Dict[str, Dict[str, Dict[str, Any]]], g: pd.DataFrame, w: pd.DataFrame, fark: List[Tuple[str, str, float, float, float]],
           pdf_yol: str, png_kok: str) -> List[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.backends.backend_pdf import PdfPages
    E = KK_ESIK
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42})
    W = w[(w.index >= pd.Timestamp(E["grafik_bas"])) & (w.index <= pd.Timestamp(E["grafik_son"]))]
    renk = {"K1": "#1565c0", "K2": "#ef6c00"}
    sayfalar = []
    # s1: haftalık doğrusal + log, K1 ve K2 kutuları
    f1, axs = plt.subplots(2, 1, figsize=(8.27, 11.0))
    for ax, log in zip(axs, (False, True)):
        _kk_mum(ax, W, 4.0)
        if log:
            ax.set_yscale("log")
            ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
            ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
            ax.set_yticks([v for v in (1.5, 2, 2.5, 3, 4, 5, 6, 7) if W["Low"].min() * 0.9 <= v <= W["High"].max() * 1.1])
        for k in ("K1", "K2"):
            b, s = E["kutu"][k]
            X = w[(w.index >= pd.Timestamp(b)) & (w.index <= pd.Timestamp(s))]
            x0 = mdates.date2num(pd.Timestamp(b)) - 1; x1 = mdates.date2num(pd.Timestamp(s)) + 2
            lo, hi = X["Low"].min() * 0.98, X["High"].max() * 1.02
            ax.add_patch(matplotlib.patches.Rectangle((x0, lo), x1 - x0, hi - lo, fill=False, ec=renk[k], lw=2))
            ax.text(x0, hi * 1.01, f"{k[-1]}. kutu", color=renk[k], fontsize=12, fontweight="bold", va="bottom")
        ax.set_title(f"KOCMT haftalık, {'log' if log else 'doğrusal'} eksen (Aralık 2025 - 4 Aralık 2026)", fontsize=12)
        ax.grid(alpha=0.3)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%y"))
    f1.suptitle("Sayfa 1: iki kutu aynı grafikte", fontsize=13)
    f1.tight_layout(rect=(0, 0, 1, 0.97))
    sayfalar.append(f1)
    # s2: K1S ve K2 yan yana, aynı yüzde ölçeği (kapanış ortancası +-%20)
    f2, axs = plt.subplots(2, 2, figsize=(8.27, 11.0))
    for j, k in enumerate(("K1S", "K2")):
        b, s = E["kutu"][k]
        for i, (X, gen, ad) in enumerate(((w, 4.0, "haftalık"), (g, 0.7, "günlük"))):
            ilk = pd.Timestamp(b)
            K = X[(X.index >= ilk) & (X.index <= pd.Timestamp(s))]
            pc = float(K["Close"].median())
            ax = axs[i, j]
            _kk_mum(ax, K, gen, olcek=pc)
            ax.set_ylim(-E["s2_pay"] * 100, E["s2_pay"] * 100)
            ax.axhline(0, color="grey", lw=0.6, ls="--")
            ax.set_title(f"{k} ({'1. kutunun son 6 haftası' if k == 'K1S' else '2. kutu'}), {ad}\n{b} .. {s}", fontsize=10)
            ax.set_ylabel("kapanış ortancasına göre %")
            ax.grid(alpha=0.3)
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
            ax.tick_params(axis="x", labelrotation=45, labelsize=8)
    f2.suptitle("Sayfa 2: aynı yüzde ölçeğinde (y ekseni kapanış ortancasının +-%20'si)", fontsize=12)
    f2.tight_layout(rect=(0, 0, 1, 0.97))
    sayfalar.append(f2)
    # s3: özet tablo
    f3 = plt.figure(figsize=(8.27, 11.0))
    f3.text(0.5, 0.96, "Sayfa 3: özet (yalnız sayı; kural / öneri değil)", ha="center", fontsize=14, fontweight="bold")
    sec = [("haftalik", "uzunluk_hafta", "Uzunluk (hafta)", 0), ("haftalik", "boy_ortanca_%", "Haftalık boy ortanca %", 1),
           ("gunluk", "boy_ortanca_%", "Günlük boy ortanca %", 2), ("gunluk", "govde_ortanca_%", "Günlük gövde ortanca %", 2),
           ("gunluk", "kucuk_govde_payi", "Küçük gövde payı (gün)", 2), ("haftalik", "gorunen_dogrusal", "Görünen yükseklik (doğrusal)", 3),
           ("haftalik", "boy/cetvel_kod", "Haftalık boy / KOD cetveli", 2), ("haftalik", "boy/cetvel_grafik", "Haftalık boy / GRAFİK cetveli", 2),
           ("haftalik", "cetvel_kod_%", "KOD cetveli % (öncesi)", 1), ("haftalik", "kucuk_pay_grafik", "Küçük hafta payı (GRAFİK)", 2),
           ("gunluk", "kucuk_pay_grafik", "Küçük gün payı (GRAFİK)", 2), ("haftalik", "bant_%", "Bant %", 1),
           ("haftalik", "egim_%_hafta", "Eğim % / hafta", 2), ("gunluk", "zipla_say_1.5xgrafik", "Zıplama günü (>= 1,5 x)", 0),
           ("gunluk", "gun_sicra_9_say", "|değişim| >= %9 gün", 0), ("haftalik", "konum_grafik", "Konum (4 Ara grafiği)", 2)]
    satir = [[ad] + [_kk_tr(R[k][per].get(key), nd) for k in ("K1", "K1S", "K1G", "K2")] for per, key, ad, nd in sec]
    tb = f3.add_axes((0.04, 0.30, 0.92, 0.62)); tb.axis("off")
    t = tb.table(cellText=satir, colLabels=["Ölçü", "K1", "K1S", "K1G", "K2"], loc="upper center", cellLoc="center",
                 colWidths=[0.44, 0.14, 0.14, 0.14, 0.14])
    t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 1.9)
    alt = ["En çok fark (K1 / K2): " + "; ".join(f"{ad} ({per[:3]}.) {_kk_tr(r, 2)}" for per, ad, _, _, r in fark[:3]),
           "K1 = 02.03 - 12.06.2026 (15 hf); K1S = son 6 hf; K1G = 01.12.2025 - 12.06.2026; K2 = 26.10 - 04.12.2026.",
           "KOD = kutudan önceki 26 hafta; GRAFİK = 4 Aralık'a kadar 52 hafta. Getiri ve sonrası hesaplanmadı."]
    import textwrap
    y = 0.26
    for a in alt:
        for parca in textwrap.wrap(a, 80):
            f3.text(0.05, y, parca, fontsize=10); y -= 0.025
    sayfalar.append(f3)
    pngler = []
    with PdfPages(pdf_yol) as pdf:
        for i, f in enumerate(sayfalar):
            pdf.savefig(f)
            p = f"{png_kok}_s{i + 1}.png"
            f.savefig(p, dpi=110)
            pngler.append(p)
            plt.close(f)
    return pngler


def kk_kos(cikti: Optional[str] = None) -> Dict[str, Any]:
    import IZ_KARNE
    for y in (KY_KONTROL, YG_ONKAYIT):
        IZ_KARNE.ik_kontrol_kapisi(y)
    cik = os.path.abspath(cikti) if cikti else KY_KLASOR
    os.makedirs(cik, exist_ok=True)
    md = os.path.join(cik, f"KUCUK_MUM_KOCMT_KARSILASTIRMA_{KK_ETIKET}.md")
    pdf = os.path.join(cik, f"KUCUK_MUM_KOCMT_KARSILASTIRMA_{KK_ETIKET}.pdf")
    _ky_cikti_kapisi([md, pdf])
    R, g, w = kk_hesap()
    fark = kk_fark(R)
    bag = os.path.join(YG_ARA, "bagimsiz_kocmt.json")
    if os.path.exists(bag):
        B = json.load(open(bag, encoding="utf-8"))
        for k, v in B.items():
            for key, val in v.items():
                mine = R[k]["haftalik"][key]
                if abs(float(mine) - float(val)) > 1e-9:
                    KK_HATA.append(f"bağımsız sağlama farkı {k} {key}: kod {mine}, bağımsız {val}")
        log_ky.info("kocmt bağımsız sağlama: %s", "AYNI" if not any("bağımsız" in h for h in KK_HATA) else "FARKLI")
    else:
        KK_HATA.append(f"bağımsız sağlama dosyası yok: {bag}")
    pngler = kk_pdf(R, g, w, fark, pdf, os.path.join(YG_ARA, "kocmt"))
    _ky_yaz(md, kk_rapor(R, fark))
    _ky_json(os.path.join(YG_ARA, "kocmt_olcu.json"), {"olcu": R, "fark": fark, "png": pngler, "md": md, "pdf": pdf})
    log_ky.info("kocmt bitti: %s, %s, %s", md, pdf, pngler)
    return {"R": R, "fark": fark, "png": pngler, "md": md, "pdf": pdf}


# ============================================================ 5e) UZUN KUTU + YILLIK CETVEL (EK İŞ B; BETİMLEME; 6 Aralık 2026)
# Bağlayıcı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ B. Kural / eşik / getiri YOK.
# Haftalık mum: kucuk_mum_haftalik.km_haftalik (geçerli hafta: >= 4 gün, hepsi V > 0 ve H > L; v4 ile aynı); karar haftasına kadarki geçerli
# haftalar. CY = son 52 geçerli haftanın boy ortancası (pencere dahil; en az 40 hafta, yoksa 'VERİ YETMİYOR'). Küçük hafta = boy <= 0,75 x CY.
# HKY_M / HKIRP_M / HMED_M / HBANT_M / HNET_M / HEGIM_M / HSIRA_M / HENCOK_M (M = 8, 12, 16, 20); UZUN70_H (L = 4 .. 40 hafta), UZUN70_G
# (N = 10 .. 150 gün; küçük gün = boy <= 0,75 x son 250 geçerli günün ortancası; en az 150 gün); günlük KY / KIRP / SIRA N = 60, 90 (yg_pencere);
# BANTY_6 / NETY_6 / BANTY_12 / NETY_12 = v4 ölçüleri, cetvel CY; KONUM_30, DUSUS_30 (yg_pencere).
# Komutlar: yogun-ek-test (sentetik); yogun-ek --karar 2026-12-04 --etiket 2026-12-06 (önce yogun-betim: havuz panel_yogun_<karar>.pkl'den).
YE_ESIK: Dict[str, Any] = {
    "M": (8, 12, 16, 20), "cy_n": 52, "cy_min": 40, "p": 0.75, "uzun_pay": 0.70, "uzun_h": (4, 40), "uzun_g": (10, 150), "g_cet": 250,
    "g_min": 150, "N_g": (60, 90), "bant_N": (6, 12), "yuzdelik": (0.05, 0.10, 0.25, 0.50, 0.75, 0.90), "uzun_esik": (8, 12, 16),
    "profil": ("KOCMT", "BIST", "2026-01-02", "2026-12-04"), "v4_ref": 168,
    "t_tekrar": 200, "t_gun": 560, "t_yari_hafta": 15, "t_tohum": 20, "t2_aralik": (12, 18), "t3_kisalma": 3,
}
YE_SURUM = "kucuk_mum_yatay 3.1 (2026-12-06; uzun kutu + yıllık cetvel)"
YE_HATA: List[str] = [
    "B-H1 (iş tanımı yazımı, bilgi): HBANT_12 (/ CY) ile BANTY_12 ve HNET_12 ile NETY_12 aynı tanım (12 haftalık bant ve net kayma / CY); "
    "iki sütun da yazıldı, değerler birebir aynıdır.",
]


def _ye_uzun(k: np.ndarray, lo: int, hi: int, pay: float) -> int:
    """k: en yeniden geriye küçük (1) / değil (0). İçindeki payı >= pay olan en uzun L (lo..hi); yoksa 0."""
    en = 0
    cs = np.cumsum(k)
    for L in range(lo, min(hi, len(k)) + 1):
        if cs[L - 1] / L >= pay - 1e-12:
            en = L
    return en


def ye_olcu(d: pd.DataFrame, karar: Any) -> Dict[str, Any]:
    E = YE_ESIK
    k = pd.Timestamp(karar).normalize()
    dk = ky_kes(d, k)
    o: Dict[str, Any] = {"karar": k.date().isoformat(), "neden_ek": ""}
    kh = pd.Period(k, freq="W-FRI")
    w = KMH.km_haftalik(dk) if len(dk) else pd.DataFrame()
    gv = w[w["gecerli"] & (w.index <= kh)] if len(w) else w
    o["karar_haftasi_gecerli"] = bool(len(w) and kh in w.index and bool(w.loc[kh, "gecerli"]))
    if len(gv) < E["cy_min"]:
        o["neden_ek"] = "VERİ YETMİYOR (haftalık)"
    else:
        Y = gv.tail(E["cy_n"])
        CY = float(Y["boy"].median())
        boy = Y["boy"].to_numpy(float)
        kuc = (boy <= E["p"] * CY + 1e-12).astype(int)
        L_ = len(Y)
        cs = np.concatenate([[0], np.cumsum(kuc)])
        o.update(CY=CY, n_cy=int(L_), son_hafta=Y.index[-1].end_time.date().isoformat())
        for M in E["M"]:
            if L_ < M:
                continue
            pen = Y.tail(M)
            pb = np.sort(pen["boy"].to_numpy(float))[::-1]
            P = float(pen["C"].median())
            say = cs[M:] - cs[:-M]
            simdi = int(say[-1]); onceki = say[: L_ - 2 * M + 1]
            c = pen["C"].to_numpy(float)
            o.update({f"HKY_{M}": simdi, f"HKYP_{M}": simdi / M, f"HKIRP_{M}": float(pb[2:].mean() / CY), f"HMED_{M}": float(np.median(pb) / CY),
                      f"HBANT_{M}_%": float((pen["H"].max() - pen["L"].min()) / P * 100),
                      f"HBANT_{M}": float((pen["H"].max() - pen["L"].min()) / P / CY),
                      f"HNET_{M}": float((pen["C"].iloc[-1] - pen["O"].iloc[0]) / P / CY),
                      f"HEGIM_{M}": float(np.polyfit(np.arange(M), c, 1)[0] / c.mean() * 100),
                      f"HSIRA_{M}": float((onceki < simdi).mean()) if len(onceki) else np.nan,
                      f"HENCOK_{M}": bool(simdi >= onceki.max()) if len(onceki) else None})
        o["UZUN70_H"] = _ye_uzun(kuc[::-1], E["uzun_h"][0], E["uzun_h"][1], E["uzun_pay"])
        for M in E["bant_N"]:
            pen = Y.tail(M); P = float(pen["C"].median())
            o[f"BANTY_{M}"] = float((pen["H"].max() - pen["L"].min()) / P / CY)
            o[f"NETY_{M}"] = float((pen["C"].iloc[-1] - pen["O"].iloc[0]) / P / CY)
    g = _yg_gecerli(dk)
    if len(g) < E["g_min"]:
        o["neden_ek"] = (o["neden_ek"] + "; " if o["neden_ek"] else "") + "VERİ YETMİYOR (günlük)"
    else:
        G = g.tail(E["g_cet"])
        b = ((G["High"] - G["Low"]) / G["Close"]).to_numpy(float)
        kg = (b <= E["p"] * float(np.median(b)) + 1e-12).astype(int)
        o["UZUN70_G"] = _ye_uzun(kg[::-1], E["uzun_g"][0], E["uzun_g"][1], E["uzun_pay"])
        o["n_g"] = int(len(G))
    for N in E["N_g"] + (30,):
        x = yg_pencere(g, N) if len(g) else {f"neden_y{N}": "veri_yok"}
        keep = ("KY", "KIRP", "SIRA", "EN_COK") if N != 30 else ("KONUM", "DUSUS")
        o.update({f"{m}_{N}": x.get(f"{m}_{N}") for m in keep})
        if N != 30:
            o[f"neden_y{N}"] = x.get(f"neden_y{N}", "")
    return o


def ye_satir(d: Optional[pd.DataFrame], karar: Any) -> Dict[str, Any]:
    if d is None or not len(d):
        return {"karar": str(pd.Timestamp(karar).date()), "neden_ek": "veri yok"}
    o = ye_olcu(d, karar)
    h = ky_hisse(d, karar, (6,))
    o.update(BANT_6=h.get("BANT_6"), NET_6=h.get("NET_6"), v4=ky_v4_karar(h), v3=_ky_b3(h.get("v3")), G5_MED=h.get("G5_MED"))
    return o


# ---------------------------------------------------------------- yogun-ek-test
def _ye_sentetik(seed: int, yari_hafta: int = 0, sonra: int = 0) -> Tuple[pd.DataFrame, pd.Timestamp]:
    """_yg_sentetik ile aynı süreç (günlük N(0, %2), fitil %1); yari_hafta > 0 ise karar gününe kadarki son yari_hafta x 5 günde oynaklık yarı."""
    E = YE_ESIK
    return _yg_sentetik(seed, n=E["t_gun"], yari_son=yari_hafta * 5, sonra=sonra)


def ye_test() -> Dict[str, Any]:
    E = YE_ESIK
    sonuc: List[Dict[str, Any]] = []

    def kontrol(ad: str, kosul: bool, deger: Any) -> None:
        sonuc.append({"test": ad, "gecti": bool(kosul), "deger": deger})
        log_ky.info("%s %s: %s", "GEÇTİ" if kosul else "KALDI", ad, deger)

    # E-T1 düz oynaklıklı rastgele seri: UZUN70_H >= 12 payı (taban; sayıyla)
    u = [ye_olcu(*_ye_sentetik(5000 + i)).get("UZUN70_H", np.nan) for i in range(E["t_tekrar"])]
    u = np.array(u, dtype=float)
    taban = {"tekrar": E["t_tekrar"], "olculen": int(np.isfinite(u).sum()), "UZUN70_H>=8_pay": float(np.mean(u >= 8)),
             "UZUN70_H>=12_pay": float(np.mean(u >= 12)), "UZUN70_H>=16_pay": float(np.mean(u >= 16)), "UZUN70_H_ortanca": float(np.nanmedian(u)),
             "UZUN70_H>0_pay": float(np.mean(u > 0))}
    kontrol(f"E-T1 rastgele seri: {E['t_tekrar']} tekrarın hepsi ölçüldü (UZUN70_H >= 12 payı kayıtta)", taban["olculen"] == E["t_tekrar"], taban)
    # E-T2 son 15 hafta yarı oynaklık: UZUN70_H 12-18 arası; E-T3 içine 2 dev hafta (5 x CY): UZUN70_H en çok 3 hafta kısalır
    t2, t3, t2k = [], [], []
    for i in range(E["t_tohum"]):
        d, k = _ye_sentetik(6000 + i, yari_hafta=E["t_yari_hafta"])
        a = ye_olcu(d, k)
        t2.append(a["UZUN70_H"])
        ww = KMH.km_haftalik(d[d.index <= k]); gw = ww[ww["gecerli"] & (ww.index <= pd.Period(k, freq="W-FRI"))].tail(E["t_yari_hafta"])
        t2k.append(float((gw["boy"] <= YE_ESIK["p"] * a["CY"] + 1e-12).mean()))
        dv = d.copy()
        hafta = dv.index.to_period("W-FRI")
        kh = pd.Period(k, freq="W-FRI")
        for geri in (5, 10):                                  # karar haftasından 5 ve 10 hafta önceki haftaların birer günü
            gun = dv.index[(hafta == kh - geri)][2]
            c = float(dv.loc[gun, "Close"])
            dv.loc[gun, "High"] = c * (1 + 2.5 * a["CY"]); dv.loc[gun, "Low"] = c * (1 - 2.5 * a["CY"])
        b = ye_olcu(dv, k)
        t3.append((a["UZUN70_H"], b["UZUN70_H"]))
    lo, hi = E["t2_aralik"]
    kontrol(f"E-T2 son {E['t_yari_hafta']} hafta yarı oynaklık: UZUN70_H {lo}-{hi} arası ({E['t_tohum']} tohum)",
            all(lo <= x <= hi for x in t2), {"UZUN70_H": t2, "yari_haftalarda_kucuk_pay": [round(x, 2) for x in t2k],
                                              "kucuk_pay_ortalama": float(np.mean(t2k))})
    kontrol(f"E-T3 iki dev hafta (5 x CY) eklenince UZUN70_H en çok {E['t3_kisalma']} hafta kısalır",
            all((a_ - b_) <= E["t3_kisalma"] for a_, b_ in t3), {"once_sonra": t3})
    # E-T4 karar sonrası barlar değişince hiçbir ölçü değişmez
    d, k = _ye_sentetik(7001, sonra=40)
    a = ye_olcu(d, k)
    ek = d.copy(); m = ek.index > k
    ek.loc[m, ["High", "Close", "Adj Close"]] *= 2.5; ek.loc[m, "Low"] *= 0.3
    b = ye_olcu(ek, k)
    esit = set(a) == set(b) and all((a[x] == b[x]) or (isinstance(a[x], float) and np.isnan(a[x]) and np.isnan(b[x])) for x in a)
    kontrol("E-T4 karar sonrası barlar değişince ölçü aynı (K2)", esit, sorted(x for x in a if not ((a[x] == b.get(x)) or
                                                                                         (isinstance(a[x], float) and np.isnan(a[x])))))
    # E-T5 _ye_uzun elle: [1,1,1,0,1,1,1,1,0,0,...] pay 0,7, L 4..
    kk = np.array([1, 1, 1, 0, 1, 1, 1, 1, 0, 0] + [0] * 10)
    kontrol("E-T5 UZUN70 elle (L = 10: 7 / 10 = 0,70 en uzun; beklenen 10)", _ye_uzun(kk, 4, 20, 0.70) == 10, _ye_uzun(kk, 4, 20, 0.70))
    hepsi = all(x["gecti"] for x in sonuc)
    out = {"hepsi": hepsi, "testler": sonuc, "taban": taban, "surum": YE_SURUM, "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    yol = os.path.join(YG_ARA, f"test_yogun_ek_{pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ')}.json")
    _ky_json(yol, out)
    log_ky.info("yogun-ek-test %s: %d / %d; %s", "GEÇTİ" if hepsi else "KALDI", sum(x["gecti"] for x in sonuc), len(sonuc), yol)
    return out


# ---------------------------------------------------------------- yogun-ek (betimleme)
YE_OLCU_TABAN = ["HKYP_8", "HKYP_12", "HKYP_16", "HKYP_20", "HKIRP_12", "HMED_12", "HBANT_12", "HSIRA_12", "UZUN70_H", "UZUN70_G",
                 "KY_60", "KIRP_60", "SIRA_60", "KY_90", "KIRP_90", "SIRA_90", "BANTY_6", "NETY_6", "BANTY_12", "NETY_12", "KONUM_30", "DUSUS_30"]
YE_ORNEK_SUT = ["CY", "HKY_8", "HKY_12", "HKY_16", "HKY_20", "HKIRP_12", "HMED_12", "HBANT_12_%", "HBANT_12", "HNET_12", "HEGIM_12", "HSIRA_12",
                "HENCOK_12", "UZUN70_H", "UZUN70_G", "KY_60", "KIRP_60", "SIRA_60", "KY_90", "KIRP_90", "SIRA_90", "BANTY_6", "NETY_6",
                "BANTY_12", "NETY_12", "KONUM_30", "DUSUS_30", "BANT_6", "NET_6", "v4"]


def ye_betim() -> Dict[str, Any]:
    import IZ_KARNE
    for y in (KY_KONTROL, YG_ONKAYIT):
        IZ_KARNE.ik_kontrol_kapisi(y)
    E = YE_ESIK
    tst = ye_test()
    mek = [x for x in tst["testler"] if x["test"].startswith(("E-T1", "E-T4", "E-T5"))]
    if not all(x["gecti"] for x in mek):
        raise KYHata(f"yogun-ek: mekanik testler KALDI: {[x['test'] for x in mek if not x['gecti']]}")
    tkaldi = [x["test"] for x in tst["testler"] if not x["gecti"]]
    if tkaldi:
        YE_HATA.append("UZUN70 davranış testleri KALDI (E-T2 / E-T3; iş tanımının beklentisi): " + "; ".join(tkaldi)
                       + ". UZUN70 sütunları yalnız betimleme; ölçü tanımı ve eşikler değiştirilmedi (karar ana modelin).")
    karar_s, et = KY_KOSU_V4["karar"], KY_KOSU_V4["etiket"]
    karar = pd.Timestamp(karar_s)
    yol = {"csv": os.path.join(KY_KOSU_V4["cikti"], f"kucuk_mum_yogun_ek_{et}.csv"),
           "rapor": os.path.join(KY_KOSU_V4["cikti"], f"KUCUK_MUM_YOGUN_EK_BETIM_{et}.md"),
           "panel": os.path.join(YG_ARA, f"panel_yogun_ek_{karar_s}.pkl"), "json": os.path.join(YG_ARA, f"yogun_ek_{et}.json"),
           "panel_yogun": os.path.join(YG_ARA, f"panel_yogun_{karar_s}.pkl"), "liste": os.path.join(KY_KOSU_V4["cikti"], f"kucuk_mum_yogun_{et}.csv")}
    _ky_cikti_kapisi([yol["csv"], yol["rapor"]])
    if not (os.path.exists(yol["panel_yogun"]) and os.path.exists(yol["liste"])):
        raise KYHata("önce yogun-betim koşulmalı (havuz ve liste oradan okunur)")
    PY = pd.read_pickle(yol["panel_yogun"])
    FF = ky_veri()
    tehol = KMH._km_tehol()
    rows = []
    for _, r in PY.iterrows():
        try:
            x = ye_satir(FF[r["pazar"]].get(r["sembol"]), karar)
        except Exception as ex:
            log_ky.warning("yogun-ek %s %s: %s", r["pazar"], r["sembol"], ex)
            x = {"neden_ek": f"hata {type(ex).__name__}: {ex}"}
        x.update(pazar=r["pazar"], sembol=r["sembol"], ayiklama=r["ayiklama"], grup=r["grup"], v4_yogun=_ky_b3(r["v4"]))
        rows.append(x)
    P = pd.DataFrame(rows)
    fark_v4 = int(sum(1 for a, b in zip(P["v4"], P["v4_yogun"]) if _ky_b3(a) is not _ky_b3(b)))
    if fark_v4:
        raise KYHata(f"yogun-ek: v4 değeri yogun panelinden {fark_v4} hissede farklı")
    P.to_pickle(yol["panel"])
    # (a) örnekler
    S_rows = []
    for x in ky_ornekler()["ornekler"]:
        for gun in x["karar_gunleri"]:
            d, kay = ky_seri(FF, x["pazar"], x["sembol"], gun, tehol)
            r = ye_satir(d, gun)
            r.update(kod=x["kod"], tur=x["tur"], konu=x.get("konu", ""), kaynak=kay)
            S_rows.append(r)
    S = pd.DataFrame(S_rows)
    # (b) KOCMT profili
    s0, pz0, b0, b1 = E["profil"]
    prof = []
    for cu in pd.date_range(b0, b1, freq="W-FRI"):
        r = ye_satir(FF[pz0].get(s0), cu); prof.append(r)
    # (c) taban + v4 çaprazı
    tb: Dict[str, Any] = {}
    Q = P[P["ayiklama"].fillna("") == ""]
    v4m = Q["v4"].eq(True)
    if int(v4m.sum()) != E["v4_ref"] and karar_s == KY_V4["karar_ref"]:
        raise KYHata(f"v4 ad sayısı {int(v4m.sum())} != {E['v4_ref']}")
    for pz in ("BIST", "ABD"):
        X = P[P["pazar"] == pz]; V = Q[(Q["pazar"] == pz) & v4m]
        t = {"havuz": int(len(X)), "v4": int(len(V)), "veri_yetmiyor": int(X["neden_ek"].fillna("").str.contains("YETMİYOR").sum()),
             "yuzdelik": {}, "yuzdelik_v4": {}}
        for c in YE_OLCU_TABAN:
            for ad, Z in (("yuzdelik", X), ("yuzdelik_v4", V)):
                v = pd.to_numeric(Z.get(c), errors="coerce").dropna()
                t[ad][c] = {"n": int(len(v)), **{f"p{int(q * 100)}": (float(v.quantile(q)) if len(v) else np.nan) for q in E["yuzdelik"]}}
        for e in E["uzun_esik"]:
            t[f"UZUN70_H>={e}"] = int((pd.to_numeric(X["UZUN70_H"], errors="coerce") >= e).sum())
            t[f"UZUN70_H>={e}_v4"] = int((pd.to_numeric(V["UZUN70_H"], errors="coerce") >= e).sum())
            t[f"UZUN70_H>={e}_v4_ad"] = sorted(V.loc[pd.to_numeric(V["UZUN70_H"], errors="coerce") >= e, "sembol"])
        tb[pz] = t
    # (d) csv: yogun listesiyle aynı adlar
    LT = pd.read_csv(yol["liste"])[["pazar", "sembol", "kaynak"]]
    D = []
    Pi = P.set_index(["pazar", "sembol"])
    for _, r in LT.iterrows():
        if (r["pazar"], r["sembol"]) in Pi.index:
            x = Pi.loc[(r["pazar"], r["sembol"])].to_dict()
        else:
            d = FF.get(r["pazar"], {}).get(r["sembol"])
            x = ye_satir(d, karar) if d is not None else {"neden_ek": "havuzda yok; veri yok"}
        x.update(pazar=r["pazar"], sembol=r["sembol"], kaynak=r["kaynak"])
        D.append(x)
    DT = pd.DataFrame(D)
    sut = ["pazar", "sembol", "kaynak", "ayiklama", "grup", "v4", "BANT_6", "NET_6", "G5_MED", "CY", "n_cy"]
    for M in E["M"]:
        sut += [f"HKY_{M}", f"HKYP_{M}", f"HKIRP_{M}", f"HMED_{M}", f"HBANT_{M}_%", f"HBANT_{M}", f"HNET_{M}", f"HEGIM_{M}", f"HSIRA_{M}", f"HENCOK_{M}"]
    sut += ["UZUN70_H", "UZUN70_G", "KY_60", "KIRP_60", "SIRA_60", "EN_COK_60", "KY_90", "KIRP_90", "SIRA_90", "EN_COK_90",
            "BANTY_6", "NETY_6", "BANTY_12", "NETY_12", "KONUM_30", "DUSUS_30", "neden_ek", "karar_haftasi_gecerli"]
    for c in sut:
        if c not in DT.columns:
            DT[c] = np.nan
    _ky_yaz(yol["csv"], DT[sut].to_csv(index=False))
    oz = {"karar": karar_s, "etiket": et, "surum": YE_SURUM, "test": tst, "taban": tb, "ornek": S.to_dict(orient="records"), "profil": prof,
          "liste_n": int(len(DT)), "zaman_utc": pd.Timestamp.now(tz="UTC").isoformat()}
    _ky_json(yol["json"], oz)
    _ky_yaz(yol["rapor"], ye_rapor(S, prof, tb, tst, yol))
    log_ky.info("yogun-ek bitti: %s, %s, %s", yol["rapor"], yol["csv"], yol["panel"])
    return oz


def ye_rapor(S: pd.DataFrame, prof: List[Dict[str, Any]], tb: Dict[str, Any], tst: Dict[str, Any], yol: Dict[str, str]) -> str:
    E = YE_ESIK
    t = lambda v, nd=2: _yg_t(_ky_b3(v) if isinstance(v, (bool, np.bool_)) else v, nd)
    tt = tst["taban"]
    pos, neg = S[S["tur"] == "olumlu"], S[S["tur"] == "olumsuz"]
    L = [f"# UZUN KUTU + YILLIK CETVEL — betimleme (EK İŞ B; karar {KY_KOSU_V4['karar']}; etiket {KY_KOSU_V4['etiket']})", "",
         "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK_IS_TANIMI_2026-12-06.md İŞ B. Kod: kucuk_mum_yatay.py `yogun-ek-test`, `yogun-ek` "
         "(bölüm 5e). BETİMLEME: kural, eşik önerisi, getiri yok. CY = son 52 geçerli haftanın haftalık boy ortancası (pencere dahil).", "",
         "## Düz dille (yalnız sayı)", ""]
    def ar(c: str) -> str:
        a = pd.to_numeric(pos.get(c), errors="coerce").dropna(); b = pd.to_numeric(neg.get(c), errors="coerce").dropna()
        if not len(a) or not len(b):
            return f"{c}: -"
        cak = not (a.max() < b.min() or b.max() < a.min())
        return f"{c}: olumlu {_f(a.min())}-{_f(a.max())}, olumsuz {_f(b.min())}-{_f(b.max())} ({'çakışıyor' if cak else 'ÇAKIŞMIYOR'})"
    L += [f"- Örnek günleri: olumlu {len(pos)}, olumsuz {len(neg)} (KOCMT_K1 x3, KOCMT_K2 x1 dahil).",
          "- " + "; ".join(ar(c) for c in ("HKY_12", "HKIRP_12", "UZUN70_H", "UZUN70_G", "BANTY_12")) + ".",
          "- " + "; ".join(ar(c) for c in ("KY_60", "KY_90", "SIRA_90", "BANTY_6", "NETY_6")) + ".",
          f"- Rastgele seri tabanı ({tt['tekrar']} tekrar, düz oynaklık): UZUN70_H >= 12 payı %{_f(tt['UZUN70_H>=12_pay'] * 100, 1)}; >= 8 payı "
          f"%{_f(tt['UZUN70_H>=8_pay'] * 100, 1)}; > 0 payı %{_f(tt['UZUN70_H>0_pay'] * 100, 1)}.",
          f"- Havuz (4 Ara): UZUN70_H >= 8 / 12 / 16 BIST {tb['BIST']['UZUN70_H>=8']} / {tb['BIST']['UZUN70_H>=12']} / {tb['BIST']['UZUN70_H>=16']} "
          f"(havuz {tb['BIST']['havuz']}), ABD {tb['ABD']['UZUN70_H>=8']} / {tb['ABD']['UZUN70_H>=12']} / {tb['ABD']['UZUN70_H>=16']} (havuz {tb['ABD']['havuz']}); "
          f"v4'ten geçen {tb['BIST']['v4'] + tb['ABD']['v4']} adın içinde BIST {tb['BIST']['UZUN70_H>=8_v4']} / {tb['BIST']['UZUN70_H>=12_v4']} / "
          f"{tb['BIST']['UZUN70_H>=16_v4']}, ABD {tb['ABD']['UZUN70_H>=8_v4']} / {tb['ABD']['UZUN70_H>=12_v4']} / {tb['ABD']['UZUN70_H>=16_v4']}.",
          "- Testler: " + "; ".join(f"{x['test'][:4]} {'GEÇTİ' if x['gecti'] else 'KALDI'}" for x in tst["testler"])
          + " (E-T2 / E-T3 KALDI: UZUN70 sütunları iş tanımının beklediği davranışı göstermedi; yalnız betimleme, bkz. HATA).", ""]
    L += ["## (a) Örnekler", "", "| Örnek | Tür | Karar | " + " | ".join(YE_ORNEK_SUT) + " | not |", "|" + "---|" * (len(YE_ORNEK_SUT) + 4)]
    for _, r in S.iterrows():
        L.append(f"| {r['kod']} | {r['tur']} | {r['karar']} | " + " | ".join(t(r.get(c), 0 if c.startswith(("HKY_", "UZUN")) else 2) for c in YE_ORNEK_SUT)
                 + f" | {'; '.join(x for x in (r.get('neden_ek') or '', *(f'N={n_} günlük YIL kısa' for n_ in E['N_g'] if r.get(f'neden_y{n_}') == 'yil_kisa')) if x)} |")
    L += ["", "## (b) KOCMT Cuma profili", "", "| Cuma | HKY_12 | HKIRP_12 | UZUN70_H | UZUN70_G | BANTY_12 | BANT_6 (v4) | v4 |", "|---|---|---|---|---|---|---|---|"]
    for r in prof:
        L.append(f"| {r['karar']} | {t(r.get('HKY_12'), 0)} | {t(r.get('HKIRP_12'))} | {t(r.get('UZUN70_H'), 0)} | {t(r.get('UZUN70_G'), 0)} | "
                 f"{t(r.get('BANTY_12'))} | {t(r.get('BANT_6'))} | {t(r.get('v4'))} |")
    L += ["", f"## (c) Havuz yüzdelikleri ve v4 çaprazı (karar {KY_KOSU_V4['karar']})", ""]
    for pz in ("BIST", "ABD"):
        x = tb[pz]
        L += [f"### {pz} (havuz {x['havuz']}; v4 {x['v4']}; veri yetmiyor {x['veri_yetmiyor']})", "",
              "| Ölçü | küme | n | " + " | ".join(f"p{int(q * 100)}" for q in E["yuzdelik"]) + " |", "|" + "---|" * (len(E["yuzdelik"]) + 3)]
        for c in YE_OLCU_TABAN:
            for ad, k_ in (("havuz", "yuzdelik"), ("v4", "yuzdelik_v4")):
                v = x[k_][c]
                L.append(f"| {c} | {ad} | {v['n']} | " + " | ".join(_f(v[f'p{int(q * 100)}']) for q in E["yuzdelik"]) + " |")
        L += [""] + [f"- UZUN70_H >= {e}: havuz {x[f'UZUN70_H>={e}']}, v4 içinde {x[f'UZUN70_H>={e}_v4']}"
                     + (f" ({', '.join(x[f'UZUN70_H>={e}_v4_ad'])})" if 0 < len(x[f'UZUN70_H>={e}_v4_ad']) <= 40 else "") for e in E["uzun_esik"]] + [""]
    L += ["### Rastgele seri tabanı (yogun-ek-test E-T1)", "", "- " + "; ".join(f"{k} {_f(v, 3) if isinstance(v, float) else v}" for k, v in tt.items()), "",
          "## Testler (yogun-ek-test)", ""] + [f"- {'GEÇTİ' if x['gecti'] else 'KALDI'}: {x['test']} — {json.dumps(x['deger'], ensure_ascii=False, default=_ky_ser)[:400]}"
                                              for x in tst["testler"]]
    L += ["", f"Dosyalar: {yol['csv']} (yogun listesiyle aynı adlar); panel {yol['panel']}.", "",
          "## Sınırlar", "", "- Örnek sayısı küçük; aralık karşılaştırması betimlemedir.",
          "- ABD verisi 2025-06'dan: RKLB Mart 2026 karar günlerinde haftalık 52 hafta yok (en az 40 şartı; yetmezse 'VERİ YETMİYOR').",
          "- Havuz bugünün kümesi (hayatta kalma). Getiri / sonrası hesaplanmadı.", "",
          "## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"]
    kt = dict((k, (y, z)) for k, y, z in YG_KONTROL_TABLO)
    kt["K2"] = ("EVET", "ky_kes karar sonrası barı atar; km_veri_yukle 2026-12-04 sonrasını atar; yogun-ek-test E-T4 (karar sonrası barlar değişince hiçbir ölçü değişmez)")
    kt["K3"] = ("EVET", "geçerli hafta km_haftalik (>= 4 gün, hepsi V>0, H>L); geçerli gün V>0, H>L (_yg_gecerli)")
    kt["K10"] = ("EVET", "havuz ve v4 değerleri yogun panelinden (o da 2. tur panel / R_yatay ile birebir); v4 farkı 0; v4 ad sayısı 168 mekanik denetlenir")
    kt["K11"] = ("EVET", "UZUN70 elle kurulmuş dizide (E-T5); günlük KY / KIRP N = 60 / 90 yg_pencere (bağımsız betikle sağlanan fonksiyon)")
    L += [f"| {k} | {y} | {z} |" for k, (y, z) in kt.items()]
    L += ["", "## HATA", ""] + ([f"- {h}" for h in YE_HATA] or ["- (koşu sırasında yok)"]) + [""]
    return "\n".join(L)


# ============================================================ 5f) CEMAL'İN KUTULARI (EK-2 İŞ C + EK-3 C5; BETİMLEME; 6 Aralık 2026)
# Bağlayıcı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK2_IS_TANIMI_2026-12-06.md (C1-C4) ve _EK3_ (C5). Kural önerisi / getiri YOK.
# Etiket: kucuk_mum_ornekler.json 'cemal_isaret_2026_12_06' (yalnız okunur). C1: işaretli PDF ile özgün PDF'in 150 dpi farkı (kırmızı mürekkep);
# eksen ky_sayfa'nın sabit yerleşiminden (eksen x 0,11 .. 0,96; xlim (-1, n)); raster yalnız KM_SCR'de. Uygulama okumaları (sonuç görülmeden):
# '1' dairesi = hedef panelde sağ ucu 600 px'in (150 dpi) solunda kalan, 2 px genişletmeyle ayrılan mürekkep bileşenlerinin EN ÇOK
# pikselli olanı ('2' dairesi sağda; rakam '1' / ok ayrı bileşen; levhada gözle denetlenir). DÜZELTME (ilk koşu, sonuç okunmadan önce levhada
# görüldü): 7 px genişletme ve birleşim KLSYN'de rakamı daireye kattı (uç 18 gün erken). İç aralık = [x0 + çizgi kalınlığı, x1 - çizgi
# kalınlığı]; mum merkezi iç aralıkta olanlar kutudur. Haftalık kutunun ilk / son günü = ilk / son haftanın ilk / son işlem günü.
# C4 / C5 haftalık ölçüleri km_haftalik (geçerli hafta, düzeltilmiş); C2 ölçüleri kk_kutu_olcu (EK İŞ A; ham OHLC, geçerli gün).
# Komutlar: cemal-kutu-test (sentetik); cemal-kutu [--isaretli <pdf>] (önce yogun-betim ve yogun-ek: havuz panellerinden okunur).
CK_ESIK: Dict[str, Any] = {
    "karar": "2026-12-04", "etiket": "2026-12-06", "dpi": 150, "px": (900, 1350), "ax_x": (0.11, 0.96), "panel_y": 655, "fark": 60,
    "kirmizi": (150, 120, 120), "genis": 2, "min_px": 30, "sag_px": 600, "tol": {"haftalik": 14, "gunluk": 5}, "sicrama_kat": 2.5,
    "kod_kutu": ("2026-10-26", "2026-12-04"), "son_h": 3, "son_g": 5,
    "sic_nv": 26, "sic_nv_min": 20, "sic_1": 1.0, "sic_3": 3.0, "sic_teyit": 3, "sic_tekil": 8, "sic_once": 8, "sic_sonra": 3,
    "sakin": 12, "taban_hafta": 52, "auc_uc": (0.10, 0.90),
    "isaretli": "/root/.claude/uploads/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/f43f1940-KUCUK_MUM_YATAY_GRAFIK_2026-12-06.pdf",
    "ozgun": os.path.join(KY_KLASOR, "KUCUK_MUM_YATAY_GRAFIK_2026-12-06.pdf"),
    "sayfa": {"TKFEN_K1A": 3, "TKFEN_K1B": 3, "GSDDE_K1": 4, "GEDIK_K1": 6, "AHGAZ_K1": 7, "SANEL_K1": 8, "KLSYN_K1": 10, "ESCOM_K1": 12,
              "OABI_K1": 13, "NVEC_K1": 14, "CNXC_K1": 16, "RBCAA_K1": 21, "KORDS_K1": 28, "MAN_K1": 29},
    "eski": [("ESAB_B1", "ABD", "ESAB", "2026-10-23"), ("ESAB_B2", "ABD", "ESAB", "2026-12-04"), ("OZYSR", "BIST", "OZYSR", "2026-12-04"),
             ("TEHOL", "BIST", "TEHOL", "2024-12-06"), ("TEHOL", "BIST", "TEHOL", "2024-12-13"), ("RKLB", "ABD", "RKLB", "2026-03-13"),
             ("RKLB", "ABD", "RKLB", "2026-03-20")],
}
CK_ARA = os.path.join(KY_SCR, "kucuk", "yogun", "cemal")
CK_HATA: List[str] = []
CK_HATA_KAYIT: List[str] = [   # koşudan önce / sonuç okunmadan bulunan kendi hatalarım (alt ajan)
    "C-H1 (kendi; C1 ilk sürüm): daire 7 px genişletilmiş mürekkep bileşenlerinin birleşimiydi; levhada KLSYN'de rakam '1' daireye katıldığı "
    "görüldü (ilk uç 2026-07-30; daire 2026-08-17'de başlıyor). Rapor okunmadan düzeltildi: 2 px genişletme ve en çok pikselli bileşen; levha "
    "yeniden bakıldı, 14 dairenin hepsinde yeşil çizgiler daire içinde.",
    "C-H2 (kendi; C1 ilk sürüm): sıçrama kısaltmasına iş tanımında olmayan 'son mum kutunun en büyüğü' şartı eklenmişti; çıkarıldı (iş tanımı: "
    "son mum boyu > 2,5 x kutu ortancası VE kutunun son mumu). Günlük panel kutularında kural günlük mumla uygulanır (uygulama okuması).",
    "C-H3 (kendi; C5b ilk sürüm): kutu bitişinden sonraki haftalarda eşiği geçen ama 8 haftalık tekilleştirmeyle sayılmayan baş 'eşik altı' "
    "diye yazılıyordu (MAN 2026-07-17); neden sütunu ayrıldı, kutunun kendi son haftasındaki baş ayrı sütunda.",
]
CK_DEDEKTOR: List[Tuple[str, str]] = [
    ("H1", "HKY_8 >= 6"), ("H2", "HKY_12 >= 8"), ("H3", "HKY_12 >= 9"), ("H4", "UZUN70_H >= 8"), ("H5", "UZUN70_H >= 12"), ("H6", "HKIRP_12 <= 0,75"),
    ("G1", "KY_30 >= 0,60"), ("G2", "KY_40 >= 0,60"), ("G3", "KY_60 >= 0,60"), ("G4", "UZUN70_G >= 30"), ("G5", "UZUN70_G >= 40"),
    ("G6", "KIRP_30 <= 0,75"), ("B1", "H2 ya da G2"), ("B2", "H4 ya da G4"), ("B3", "H2 ve G1"),
    ("Z1", "ORAN_ZS_12 <= 1,00"), ("Z2", "ORAN_ZS_8 <= 1,00"), ("Z3", "ORAN_ZSG_30 <= 1,00"), ("Z4", "ORAN_SAKIN_12 <= 1,10"),
    ("Z5", "Z1 ve H2"), ("Z6", "Z4 ve H2")]
CK_C4_OLCU = ["HKY_8", "HKY_12", "HKY_16", "HKIRP_12", "HMED_12", "UZUN70_H", "BANTY_12", "ABS_NETY_12", "HEGIM_12", "GORK_12", "KY_30", "KY_40",
              "KY_60", "KIRP_30", "KIRP_60", "UZUN70_G", "KONUM_30", "DUSUS_30", "BANT_6", "G5_MED"]
CK_C5_OLCU = ["ORAN_ZS_8", "ORAN_ZS_12", "ORAN_ZSG_30", "ORAN_ZSG_60", "ORAN_SAKIN_12", "ZS", "ZS2", "ZSmin", "ZSG", "n_sic_yukari", "n_sic_asagi"]


def _ck_num(x: Any) -> float:
    try:
        v = float(x)
    except Exception:
        return np.nan
    return v if np.isfinite(v) else np.nan


def ck_dedektor(o: Dict[str, Any]) -> Dict[str, bool]:
    """Önceden sabit dedektör ailesi (EK-2 C4, EK-3 C5c). NaN -> ateşlemez."""
    v = {k: _ck_num(o.get(k)) for k in ("HKY_8", "HKY_12", "UZUN70_H", "HKIRP_12", "KY_30", "KY_40", "KY_60", "UZUN70_G", "KIRP_30",
                                        "ORAN_ZS_12", "ORAN_ZS_8", "ORAN_ZSG_30", "ORAN_SAKIN_12")}
    e = 1e-12
    d = {"H1": v["HKY_8"] >= 6, "H2": v["HKY_12"] >= 8, "H3": v["HKY_12"] >= 9, "H4": v["UZUN70_H"] >= 8, "H5": v["UZUN70_H"] >= 12,
         "H6": v["HKIRP_12"] <= 0.75 + e, "G1": v["KY_30"] >= 0.60 - e, "G2": v["KY_40"] >= 0.60 - e, "G3": v["KY_60"] >= 0.60 - e,
         "G4": v["UZUN70_G"] >= 30, "G5": v["UZUN70_G"] >= 40, "G6": v["KIRP_30"] <= 0.75 + e,
         "Z1": v["ORAN_ZS_12"] <= 1.0 + e, "Z2": v["ORAN_ZS_8"] <= 1.0 + e, "Z3": v["ORAN_ZSG_30"] <= 1.0 + e, "Z4": v["ORAN_SAKIN_12"] <= 1.10 + e}
    d = {k: bool(x) for k, x in d.items()}
    d.update(B1=d["H2"] or d["G2"], B2=d["H4"] or d["G4"], B3=d["H2"] and d["G1"], Z5=d["Z1"] and d["H2"], Z6=d["Z4"] and d["H2"])
    return d


# ---------------------------------------------------------------- C5b: sıçrama başları (haftalık, geçerli haftalar)
def ck_sicramalar(d: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """d: karar gününe kadar günlük seri. Döner: (S, gv). gv = geçerli haftalar (km_haftalik); S = tekilleştirilmiş sıçrama başları:
    yon (+1 / -1), t (gv'deki sıra), hafta, teyit_hafta (t+3), NV, r1 (K_t/K_t-1 - 1), r4 (4 haftanın uç kapanışı / K_t-1 - 1), ZB (t-8..t-1 haftalık
    boy ortancası), ZBK_H (o 8 haftanın en büyük 2'si atılmış ortalaması), ZBG / ZBGV / ZBK_G (aynı haftaların geçerli günlerinin boy / gövde
    ortancası, kırpılmış ortalama boy). NV = t'den önceki 26 geçerli haftanın boy ortancası (en az 20). Tekilleştirme: bir baştan sonraki 8 hafta
    içinde (yönden bağımsız) yeni baş sayılmaz (uygulama okuması)."""
    E = CK_ESIK
    w = KMH.km_haftalik(d)
    gv = w[w["gecerli"]].copy()
    b = gv["boy"].to_numpy(float); C = gv["C"].to_numpy(float); n = len(gv)
    g = _yg_gecerli(d)
    gb = ((g["High"] - g["Low"]) / g["Close"]).to_numpy(float)
    gg = ((g["Close"] - g["Open"]).abs() / g["Open"]).to_numpy(float)
    gp = g.index.to_period("W-FRI")
    rows = []
    son_bas = -10 ** 9
    for t in range(1, n - E["sic_teyit"]):
        if t < E["sic_nv_min"]:
            continue
        nv_ = b[max(0, t - E["sic_nv"]):t]
        if len(nv_) < E["sic_nv_min"]:
            continue
        NV = float(np.median(nv_))
        r1 = C[t] / C[t - 1] - 1
        pen = C[t:t + E["sic_teyit"] + 1]
        yon = 0
        if r1 >= E["sic_1"] * NV and pen.max() / C[t - 1] - 1 >= E["sic_3"] * NV:
            yon = 1
        elif r1 <= -E["sic_1"] * NV and pen.min() / C[t - 1] - 1 <= -E["sic_3"] * NV:
            yon = -1
        if not yon:
            continue
        if t - son_bas <= E["sic_tekil"]:
            continue
        son_bas = t
        o: Dict[str, Any] = {"yon": yon, "t": t, "hafta": gv.index[t], "teyit_hafta": gv.index[t + E["sic_teyit"]], "NV": NV, "r1": float(r1),
                             "r4": float((pen.max() if yon > 0 else pen.min()) / C[t - 1] - 1)}
        if t >= E["sic_once"]:
            zb = b[t - E["sic_once"]:t]
            o["ZB"] = float(np.median(zb)); o["ZBK_H"] = float(np.sort(zb)[::-1][2:].mean())
            m = np.isin(gp, gv.index[t - E["sic_once"]:t])
            if m.sum() >= 5:
                o["ZBG"] = float(np.median(gb[m])); o["ZBGV"] = float(np.median(gg[m])); o["ZBK_G"] = float(np.sort(gb[m])[::-1][2:].mean())
        rows.append(o)
    S = pd.DataFrame(rows, columns=["yon", "t", "hafta", "teyit_hafta", "NV", "r1", "r4", "ZB", "ZBK_H", "ZBG", "ZBGV", "ZBK_G"])
    return S, gv


def ck_skala(d: pd.DataFrame, karar: Any, S: Optional[pd.DataFrame] = None, gv: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """C5c: T = karar. Yalnız teyit haftası (t+3) <= T haftası olan sıçramalar. S / gv verilmezse karar gününe kesilmiş seriden hesaplanır."""
    E = CK_ESIK
    T = pd.Timestamp(karar).normalize()
    dk = ky_kes(d, T)
    if S is None or gv is None:
        S, gv = ck_sicramalar(dk)
    kh = pd.Period(T, freq="W-FRI")
    o: Dict[str, Any] = {}
    St = S[S["teyit_hafta"] <= kh] if len(S) else S
    up = St[St["yon"] > 0] if len(St) else St
    o["n_sic_yukari"] = int(len(up)); o["n_sic_asagi"] = int((St["yon"] < 0).sum()) if len(St) else 0
    o["sic_tarih"] = ", ".join(f"{'+' if r.yon > 0 else '-'}{r.hafta.end_time.date().isoformat()}" for r in St.itertuples()) if len(St) else ""
    zb_up = up["ZB"].dropna() if len(up) else pd.Series(dtype=float)
    zb_all = St["ZB"].dropna() if len(St) else pd.Series(dtype=float)
    o["ZS"] = float(zb_up.median()) if len(zb_up) else np.nan
    o["ZS2"] = float(zb_all.median()) if len(zb_all) else np.nan
    o["ZSmin"] = float(zb_up.min()) if len(zb_up) else np.nan
    zg = up["ZBG"].dropna() if len(up) else pd.Series(dtype=float)
    o["ZSG"] = float(zg.median()) if len(zg) else np.nan
    for k in ("ZBGV", "ZBK_H", "ZBK_G"):
        z = up[k].dropna() if len(up) else pd.Series(dtype=float)
        o[f"ZS_{k}"] = float(z.median()) if len(z) else np.nan
    o["skala"] = "VAR" if o["n_sic_yukari"] and np.isfinite(o["ZS"]) else "SKALA YOK"
    gk = gv[gv.index <= kh]
    bh = gk["boy"].to_numpy(float)
    for M in (8, 12):
        o[f"ORAN_ZS_{M}"] = float(np.median(bh[-M:]) / o["ZS"]) if len(bh) >= M and o["ZS"] > 0 else np.nan
    g = _yg_gecerli(dk)
    gb = ((g["High"] - g["Low"]) / g["Close"]).to_numpy(float)
    for N in (30, 60):
        o[f"ORAN_ZSG_{N}"] = float(np.median(gb[-N:]) / o["ZSG"]) if len(gb) >= N and o["ZSG"] > 0 else np.nan
    Ls = E["sakin"]
    if len(bh) >= 2 * Ls:
        med = [np.median(bh[j - Ls + 1:j + 1]) for j in range(Ls - 1, len(bh) - Ls)]   # pencere sonu <= son 12'nin ilk haftasından önce
        o["EN_SAKIN_12"] = float(min(med)); o["ORAN_SAKIN_12"] = float(np.median(bh[-Ls:]) / min(med)) if min(med) > 0 else np.nan
    else:
        o["EN_SAKIN_12"] = np.nan; o["ORAN_SAKIN_12"] = np.nan
    return o


# ---------------------------------------------------------------- C4: karar anı ölçüleri (yavaş, tam tanım)
def ck_karar_olcu(d: Optional[pd.DataFrame], karar: Any) -> Dict[str, Any]:
    """ye_satir (EK İŞ B) + KY_30 / KY_40 / KIRP_30 (yg_pencere) + GORK_12 + C5c skala + dedektörler."""
    if d is None or not len(d):
        return {"neden_ck": "veri yok"}
    k = pd.Timestamp(karar).normalize()
    o = ye_satir(d, k)
    dk = ky_kes(d, k)
    g = _yg_gecerli(dk)
    for N in (30, 40):
        x = yg_pencere(g, N)
        o[f"KY_{N}"] = x.get(f"KY_{N}")
        if N == 30:
            o["KIRP_30"] = x.get("KIRP_30")
    o["ABS_NETY_12"] = abs(_ck_num(o.get("NETY_12")))
    w = KMH.km_haftalik(dk)
    gv = w[w["gecerli"] & (w.index <= pd.Period(k, freq="W-FRI"))].tail(YE_ESIK["cy_n"])
    if len(gv) >= YE_ESIK["cy_min"] and len(gv) >= 12:
        ar = float(gv["Hh"].max() - gv["Lh"].min())
        o["GORK_12"] = float((gv["Hh"] - gv["Lh"]).tail(12).median() / ar) if ar > 0 else np.nan
    else:
        o["GORK_12"] = np.nan
    o.update(ck_skala(d, k))
    o.update(ck_dedektor(o))
    return o


# ---------------------------------------------------------------- hızlı seri (taban: son 52 Cuma; yalnız dedektör ölçüleri)
def ck_hizli(d: pd.DataFrame, cumalar: List[pd.Timestamp]) -> pd.DataFrame:
    """Her Cuma için HKY_8, HKY_12, HKIRP_12, UZUN70_H, KY_30 / 40 / 60, KIRP_30, UZUN70_G, ORAN_ZS_8 / 12, ORAN_ZSG_30, ORAN_SAKIN_12.
    Tanımlar ye_olcu / yg_pencere / ck_skala ile aynı; 4 Aralık havuzunda yavaş yolla birebir denetlenir (K10)."""
    E, Y_ = CK_ESIK, YE_ESIK
    S, gvT = ck_sicramalar(d)
    w = KMH.km_haftalik(d)
    gv = w[w["gecerli"]]
    bw = gv["boy"].to_numpy(float); pw = gv.index
    g = _yg_gecerli(d)
    gb = ((g["High"] - g["Low"]) / g["Close"]).to_numpy(float); gi = g.index
    up = S[S["yon"] > 0] if len(S) else S
    rows = []
    for T in cumalar:
        kh = pd.Period(T, freq="W-FRI")
        o: Dict[str, Any] = {"karar": T}
        nw = int(np.searchsorted(pw, kh, side="right"))
        if nw >= Y_["cy_min"]:
            Yb = bw[max(0, nw - Y_["cy_n"]):nw]
            CY = float(np.median(Yb))
            kuc = (Yb <= Y_["p"] * CY + 1e-12).astype(int)
            for M in (8, 12):
                if len(Yb) >= M:
                    o[f"HKY_{M}"] = int(kuc[-M:].sum())
            o["HKIRP_12"] = float(np.sort(Yb[-12:])[::-1][2:].mean() / CY)
            o["UZUN70_H"] = _ye_uzun(kuc[::-1], Y_["uzun_h"][0], Y_["uzun_h"][1], Y_["uzun_pay"])
        ng = int(np.searchsorted(gi, T, side="right"))
        if ng >= Y_["g_min"]:
            G = gb[max(0, ng - Y_["g_cet"]):ng]
            NORM = float(np.median(G))
            kg = (G <= Y_["p"] * NORM + 1e-12).astype(int)
            o["UZUN70_G"] = _ye_uzun(kg[::-1], Y_["uzun_g"][0], Y_["uzun_g"][1], Y_["uzun_pay"])
            for N in (30, 40, 60):
                if ng >= YG_ESIK["yil_min"] + N:
                    Gy = gb[max(0, ng - YG_ESIK["yil"]):ng]; NR = float(np.median(Gy))
                    o[f"KY_{N}"] = float((Gy[-N:] <= YG_ESIK["p_kucuk"] * NR + YG_ESIK["eps"]).sum() / N)
                    if N == 30:
                        o["KIRP_30"] = float(np.sort(Gy[-30:])[::-1][YG_ESIK["kirp"]:].mean() / NR)
        u = up[up["teyit_hafta"] <= kh] if len(up) else up
        zs = u["ZB"].dropna() if len(u) else pd.Series(dtype=float)
        zsg = u["ZBG"].dropna() if len(u) else pd.Series(dtype=float)
        bk = bw[:nw]
        ZS = float(zs.median()) if len(zs) else np.nan
        ZSG = float(zsg.median()) if len(zsg) else np.nan
        o["skala"] = bool(len(zs))
        for M in (8, 12):
            o[f"ORAN_ZS_{M}"] = float(np.median(bk[-M:]) / ZS) if len(bk) >= M and ZS > 0 else np.nan
        o["ORAN_ZSG_30"] = float(np.median(gb[max(0, ng - 30):ng]) / ZSG) if ng >= 30 and ZSG > 0 else np.nan
        Ls = E["sakin"]
        if len(bk) >= 2 * Ls:
            mn = min(np.median(bk[j - Ls + 1:j + 1]) for j in range(Ls - 1, len(bk) - Ls))
            o["ORAN_SAKIN_12"] = float(np.median(bk[-Ls:]) / mn) if mn > 0 else np.nan
        rows.append(o)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- C1: mürekkep
def _ck_raster(pdf: str, klasor: str) -> None:
    import subprocess
    os.makedirs(klasor, exist_ok=True)
    if len([f for f in os.listdir(klasor) if f.endswith(".png")]) == 34:
        return
    r = subprocess.run(["pdftoppm", "-r", str(CK_ESIK["dpi"]), "-png", pdf, os.path.join(klasor, "p")], capture_output=True, text=True)
    n = len([f for f in os.listdir(klasor) if f.endswith(".png")])
    if n != 34:
        raise KYHata(f"raster {pdf}: {n} sayfa (34 bekleniyor); {r.stderr[-300:]}")


def _ck_maske(p: int) -> np.ndarray:
    from PIL import Image
    E = CK_ESIK
    u = np.asarray(Image.open(os.path.join(CK_ARA, "u", f"p-{p:02d}.png")).convert("RGB")).astype(int)
    o = np.asarray(Image.open(os.path.join(CK_ARA, "o", f"p-{p:02d}.png")).convert("RGB")).astype(int)
    if u.shape[:2] != (E["px"][1], E["px"][0]) or o.shape != u.shape:
        raise KYHata(f"sayfa {p}: raster boyutu {u.shape} / {o.shape}")
    kr = E["kirmizi"]
    return (np.abs(u - o).sum(2) > E["fark"]) & (u[..., 0] > kr[0]) & (u[..., 1] < kr[1]) & (u[..., 2] < kr[2])


def ck_eksen_denetim() -> Dict[str, Any]:
    """Özgün raster sayfa 3'te haftalık eksenin sol / sağ çerçevesi beklenen x pikselinde mi (± 2 px)."""
    from PIL import Image
    E = CK_ESIK
    o = np.asarray(Image.open(os.path.join(CK_ARA, "o", "p-03.png")).convert("L")).astype(float)
    sat = o[300:550]
    out = {}
    for ad, fx in (("sol", E["ax_x"][0]), ("sag", E["ax_x"][1])):
        bek = fx * E["px"][0]
        lo, hi = int(bek) - 6, int(bek) + 7
        kol = lo + int(np.argmin(sat[:, lo:hi].mean(axis=0)))
        out[ad] = {"beklenen": bek, "bulunan": kol, "fark": kol - bek}
        if abs(kol + 0.5 - bek) > 2.0:
            raise KYHata(f"eksen kalibrasyonu: {ad} çerçeve {kol} px, beklenen {bek:.1f} px")
    return out


def ck_murekkep(kod: str, panel: str, d: pd.DataFrame) -> Dict[str, Any]:
    """Bir '1' kutusunun mürekkep uçları (sayfa ky_sayfa düzeni)."""
    from scipy import ndimage as ndi
    E = CK_ESIK
    p = E["sayfa"][kod]
    m = _ck_maske(p)
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=E["genis"]))
    bil = []
    for i in range(1, n + 1):
        mm = (lab == i) & m
        ys, xs = np.nonzero(mm)
        if len(xs) < E["min_px"]:
            continue
        pn = "haftalik" if ys.mean() < E["panel_y"] else "gunluk"
        if pn != panel or xs.max() >= E["sag_px"]:
            continue
        runs = []
        for r in mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]:
            dd = np.diff(np.concatenate([[0], r.astype(int), [0]]))
            runs += list(np.flatnonzero(dd == -1) - np.flatnonzero(dd == 1))
        bil.append({"x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()), "n": int(len(xs)), "sw": float(np.median(runs))})
    if not bil:
        raise KYHata(f"{kod}: sayfa {p} {panel} panelinde mürekkep bileşeni yok")
    dai = max(bil, key=lambda b: b["n"])
    x0, x1, sw = dai["x0"], dai["x1"], dai["sw"]
    if panel == "haftalik":
        X = KMH.km_haftalik(d).tail(KY_V4["pdf_hafta"])
    else:
        X = d.tail(KY_V4["pdf_gun"])
    nX = len(X)
    W_ = E["px"][0]; a0, a1 = E["ax_x"]

    def veri_x(px: float) -> float:
        return -1 + ((px + 0.5) / W_ - a0) / (a1 - a0) * (nX + 1)
    lo, hi = veri_x(x0 + sw), veri_x(x1 - sw)
    ic = [i for i in range(nX) if lo <= i <= hi]
    if not ic:
        raise KYHata(f"{kod}: iç aralıkta mum yok ({lo:.2f} .. {hi:.2f})")
    if panel == "haftalik":
        gun = d.index
        per = gun.to_period("W-FRI")
        ilk = gun[per == X.index[ic[0]]].min(); son = gun[per == X.index[ic[-1]]].max()
    else:
        ilk, son = X.index[ic[0]], X.index[ic[-1]]
    return {"sayfa": p, "bilesen": bil, "daire": dai, "px": (x0, x1), "sw": sw, "veri_x": (round(lo, 2), round(hi, 2)), "i0": ic[0], "i1": ic[-1], "n_mum": len(ic),
            "ilk": pd.Timestamp(ilk).normalize(), "son": pd.Timestamp(son).normalize()}


def ck_levha(kutular: List[Dict[str, Any]], FF: Dict[str, Dict[str, pd.DataFrame]], yol: str) -> str:
    """Göz denetimi: her '1' kutusu için işaretli sayfanın hedef paneli + bulunan iç aralık (yeşil) ve okuma (mavi)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    K = [k for k in kutular if k.get("mur")]
    fig, axs = plt.subplots(int(np.ceil(len(K) / 2)), 2, figsize=(14, 3.2 * np.ceil(len(K) / 2)), dpi=80)
    for ax, k in zip(axs.ravel(), K):
        mu = k["mur"]
        im = np.asarray(Image.open(os.path.join(CK_ARA, "u", f"p-{mu['sayfa']:02d}.png")).convert("RGB"))
        y0, y1 = (180, 640) if k["panel"] == "haftalik" else (690, 1090)
        ax.imshow(im[y0:y1]); ax.set_axis_off()
        for xp, c in ((mu["px"][0] + mu["sw"], "lime"), (mu["px"][1] - mu["sw"], "lime")):
            ax.axvline(xp, color=c, lw=1.5)
        ax.set_title(f"{k['kod']} ({k['panel']}): mürekkep {mu['ilk'].date()} .. {mu['son'].date()} ({mu['n_mum']} mum); okuma {k['bolge_ilk']} .. {k['bolge_son']}",
                     fontsize=8)
    for ax in axs.ravel()[len(K):]:
        ax.set_axis_off()
    fig.tight_layout(); fig.savefig(yol); plt.close(fig)
    return yol


# ---------------------------------------------------------------- C1 + C2: kutu listesi ve kutu ölçüleri
def ck_kutular(FF: Dict[str, Dict[str, pd.DataFrame]], isaretli: str) -> List[Dict[str, Any]]:
    E = CK_ESIK
    o = json.load(open(KY_ORNEK, encoding="utf-8"))
    if "cemal_isaret_2026_12_06" not in o:
        raise KYHata("örnek json'da 'cemal_isaret_2026_12_06' yok")
    ci = o["cemal_isaret_2026_12_06"]
    say = (len(ci["olumlu"]), len(ci["olumsuz"]), len(ci["onay"]))
    if say != (15, 14, 5):
        raise KYHata(f"etiket sayıları {say} != (15, 14, 5)")
    _ck_raster(isaretli, os.path.join(CK_ARA, "u"))
    _ck_raster(E["ozgun"], os.path.join(CK_ARA, "o"))
    eks = ck_eksen_denetim()
    log_ky.info("C1 eksen kalibrasyonu: %s", eks)
    K: List[Dict[str, Any]] = []
    for tur, liste in (("1", ci["olumlu"]), ("2", ci["olumsuz"]), ("✓", ci["onay"])):
        for x in liste:
            d = FF[x["pazar"]].get(x["sembol"])
            if d is None:
                raise KYHata(f"{x['kod']}: fiyat yok")
            k = {"kod": x["kod"], "tur": tur, "pazar": x["pazar"], "sembol": x["sembol"], "panel": x.get("panel", "haftalik"),
                 "bolge_ilk": x["bolge_ilk"], "bolge_son": x["bolge_son"], "kesinlik": x.get("kesinlik", ""), "kaynak": "", "kisaltma": ""}
            if tur == "1" and x["kod"] in E["sayfa"]:
                mu = ck_murekkep(x["kod"], k["panel"], d)
                k["mur"] = mu
                k["ilk"], k["son"] = mu["ilk"], mu["son"]
                k["fark_ilk"] = int((mu["ilk"] - pd.Timestamp(x["bolge_ilk"])).days)
                k["fark_son"] = int((mu["son"] - pd.Timestamp(x["bolge_son"])).days)
                k["kaynak"] = "mürekkep"
                tol = E["tol"][k["panel"]]
                if max(abs(k["fark_ilk"]), abs(k["fark_son"])) > tol:
                    CK_HATA.append(f"C1 {x['kod']} ({k['panel']}): ana modelin okuması {x['bolge_ilk']} .. {x['bolge_son']}, mürekkep "
                                   f"{mu['ilk'].date()} .. {mu['son'].date()} (fark {k['fark_ilk']:+d} / {k['fark_son']:+d} gün > {tol}); ölçümde mürekkep")
            elif tur == "1":
                k["ilk"], k["son"] = pd.Timestamp(x["bolge_ilk"]), pd.Timestamp(x["bolge_son"])
                k["kaynak"] = "json (ekran görüntüsü)"
            else:
                k["ilk"], k["son"] = pd.Timestamp(E["kod_kutu"][0]), pd.Timestamp(E["kod_kutu"][1])
                k["kaynak"] = "kod kutusu"
            # sıçrama mumu kısaltması (yalnız '1'; kendi panelinde, ham OHLC geçerli gün)
            g = _kk_gunluk(ky_kes(d, E["karar"])); w = _kk_haftalik(g)
            if tur == "1":
                if k["panel"] == "haftalik":
                    ilkc = k["ilk"] + pd.offsets.Week(weekday=4) if k["ilk"].dayofweek != 4 else k["ilk"]
                    KX = w[(w.index >= ilkc) & (w.index <= w.index[w.index >= k["son"]].min())]
                else:
                    KX = g[(g.index >= k["ilk"]) & (g.index <= k["son"])]
                by = _kk_boy(KX)
                if len(by) >= 3 and by.iloc[-1] > E["sicrama_kat"] * float(by.median()):
                    yeni_son = g.index[g.index <= KX.index[-2]].max() if k["panel"] == "haftalik" else KX.index[-2]
                    k["kisaltma"] = (f"son mum {KX.index[-1].date()} boy %{_f(by.iloc[-1] * 100, 1)} > {_f(E['sicrama_kat'], 1)} x kutu ortancası "
                                     f"%{_f(by.median() * 100, 1)}: kutu bir mum kısaltıldı ({k['son'].date()} -> {pd.Timestamp(yeni_son).date()})")
                    k["son"] = pd.Timestamp(yeni_son).normalize()
            k["g"], k["w"] = g, w
            K.append(k)
    return K


def ck_kutu_olcu(k: Dict[str, Any]) -> Dict[str, Any]:
    """C2: kk_kutu_olcu (EK İŞ A, haftalık + günlük) + GORK (kutunun ortanca mum boyu TL / kutu sonuna kadar 52 haftanın H - L; yalnız geçmiş)."""
    g, w = k["g"], k["w"]
    son_h = w.index[w.index >= k["son"]].min()
    # haftalık panel kutusu: son = kutunun son haftasının Cuma'sı (Cuma tatilse hafta yine girer); günlük panel / kod kutusu: son gün
    R = kk_kutu_olcu(g, w, str(k["ilk"].date()), str((son_h if k["panel"] == "haftalik" else k["son"]).date()))
    o: Dict[str, Any] = {}
    Wy = w[w.index <= son_h].tail(KK_ESIK["h_yil"])
    ar = float(Wy["High"].max() - Wy["Low"].min())
    for per, pre in (("haftalik", "H:"), ("gunluk", "G:")):
        for kk_, v in R[per].items():
            o[pre + kk_] = v
        o[pre + "GORK"] = float(R[per]["boy_ortanca_TL"] / ar) if ar > 0 else np.nan
    for per, X, pre in (("haftalik", w, "H:"), ("gunluk", g, "G:")):
        ilkc = k["ilk"] if per == "gunluk" else (k["ilk"] + pd.offsets.Week(weekday=4) if k["ilk"].dayofweek != 4 else k["ilk"])
        KX = X[(X.index >= ilkc) & (X.index <= (k["son"] if per == "gunluk" else son_h))]
        b = np.sort(_kk_boy(KX).to_numpy(float))[::-1]
        o[pre + "kirp_ort_boy_%"] = float(b[2:].mean() * 100) if len(b) > 2 else np.nan
    return o


def ck_gecmis_mi(olcu: str) -> bool:
    """C3: ölçü yalnız kutu sonuna kadarki veriyle hesaplanabilir mi (GRAFİK cetveli, 4 Aralık ölçeği / konumu HAYIR)."""
    return not any(s in olcu for s in ("grafik", "gorunen"))


def ck_auc(a: List[float], b: List[float]) -> float:
    """Rastgele bir a değerinin rastgele bir b değerinden büyük olma payı (eşit = 0,5); NaN'lar atılır."""
    a = [x for x in a if np.isfinite(x)]; b = [x for x in b if np.isfinite(x)]
    if not a or not b:
        return np.nan
    s = sum(1.0 if x > y else 0.5 if x == y else 0.0 for x in a for y in b)
    return s / (len(a) * len(b))


# ---------------------------------------------------------------- test
def ck_test() -> Dict[str, Any]:
    """CK-T1 sıçrama gömme; CK-T2 geleceğe bakma (T sonrası değişince skala aynı); CK-T3 hızlı = yavaş (sentetik 3 Cuma);
    CK-T4 AUC; CK-T5 dedektör NaN -> ateşlemez. Hata fırlatmaz; sonuç listesi."""
    T: List[Dict[str, Any]] = []
    d, kar = _ye_sentetik(11)
    w = KMH.km_haftalik(d); gvv = w[w["gecerli"]]
    j = len(gvv) - 20
    hafta = gvv.index[j]
    m = d.index.to_period("W-FRI") >= hafta
    d2 = d.copy()
    for c in ("Open", "High", "Low", "Close", "Adj Close"):
        d2.loc[m, c] = d2.loc[m, c] * 1.6
    S, _ = ck_sicramalar(d2)
    bul = S[(S["yon"] > 0) & (S["hafta"] == hafta)]
    T.append({"test": "CK-T1 gömülü %60 yukarı sıçrama bulunur (tam o hafta)", "gecti": bool(len(bul) == 1),
              "deger": {"hafta": str(hafta), "bulunan": [str(x) for x in S["hafta"]]}})
    Tk = gvv.index[j + 10].end_time.normalize()
    a = ck_skala(d2, Tk)
    d3 = d2.copy(); m3 = d3.index > Tk
    for c in ("Open", "High", "Low", "Close", "Adj Close"):
        d3.loc[m3, c] = d3.loc[m3, c] * np.linspace(0.5, 3.0, int(m3.sum()))
    b = ck_skala(d3, Tk)
    ayni = all((np.isnan(_ck_num(a[c])) and np.isnan(_ck_num(b[c]))) or abs(_ck_num(a[c]) - _ck_num(b[c])) < 1e-12
               for c in ("ZS", "ZSG", "ORAN_ZS_12", "ORAN_ZSG_30", "ORAN_SAKIN_12"))
    T.append({"test": "CK-T2 T sonrası fiyat değişince skala ölçüleri aynı", "gecti": bool(ayni and a["n_sic_yukari"] == b["n_sic_yukari"]),
              "deger": {"a": {c: a[c] for c in ("ZS", "ORAN_ZS_12", "n_sic_yukari")}, "b": {c: b[c] for c in ("ZS", "ORAN_ZS_12", "n_sic_yukari")}}})
    cum = [x.end_time.normalize() for x in gvv.index[-3:]]
    H = ck_hizli(d2, cum)
    fark = []
    for i, Tc in enumerate(cum):
        s = ck_karar_olcu(d2, Tc)
        for c in ("HKY_8", "HKY_12", "HKIRP_12", "UZUN70_H", "KY_30", "KY_40", "KY_60", "KIRP_30", "UZUN70_G", "ORAN_ZS_8", "ORAN_ZS_12",
                  "ORAN_ZSG_30", "ORAN_SAKIN_12"):
            x, y = _ck_num(H.iloc[i].get(c)), _ck_num(s.get(c))
            if not ((np.isnan(x) and np.isnan(y)) or abs(x - y) < 1e-9):
                fark.append((str(Tc.date()), c, x, y))
    T.append({"test": "CK-T3 hızlı seri = tam tanım (3 Cuma, 13 ölçü)", "gecti": not fark, "deger": fark[:10]})
    T.append({"test": "CK-T4 AUC: [3,4] > [1,2] = 1; eşitlik 0,5", "gecti": ck_auc([3, 4], [1, 2]) == 1.0 and ck_auc([1], [1]) == 0.5, "deger": None})
    T.append({"test": "CK-T5 NaN ölçü dedektörü ateşlemez", "gecti": not any(ck_dedektor({}).values()), "deger": None})
    os.makedirs(CK_ARA, exist_ok=True)
    yol = os.path.join(CK_ARA, f"test_cemal_{pd.Timestamp.now(tz='UTC').strftime('%Y%m%dT%H%M%SZ')}.json")
    _ky_json(yol, {"testler": T})
    log_ky.info("cemal-kutu-test: %d / %d geçti; %s", sum(x["gecti"] for x in T), len(T), yol)
    return {"testler": T, "yol": yol}


# ---------------------------------------------------------------- koşu
def ck_kos(isaretli: Optional[str]) -> Dict[str, Any]:
    import IZ_KARNE
    for y in (KY_KONTROL, YG_ONKAYIT):
        IZ_KARNE.ik_kontrol_kapisi(y)
    E = CK_ESIK
    tst = ck_test()
    if not all(x["gecti"] for x in tst["testler"]):
        raise KYHata(f"cemal-kutu: testler KALDI: {[x['test'] for x in tst['testler'] if not x['gecti']]}")
    et = E["etiket"]
    yol = {"md": os.path.join(KY_KLASOR, f"KUCUK_MUM_CEMAL_KUTU_BETIM_{et}.md"), "csv": os.path.join(KY_KLASOR, f"kucuk_mum_cemal_kutu_{et}.csv"),
           "json": os.path.join(CK_ARA, f"cemal_kutu_{et}.json"), "levha": os.path.join(CK_ARA, "c1_murekkep_levha.png"),
           "taban": os.path.join(CK_ARA, "taban_52cuma.pkl"), "havuz": os.path.join(CK_ARA, f"havuz_ck_{E['karar']}.pkl")}
    _ky_cikti_kapisi([yol["md"], yol["csv"]])
    PE = os.path.join(YG_ARA, f"panel_yogun_ek_{E['karar']}.pkl"); PY = os.path.join(YG_ARA, f"panel_yogun_{E['karar']}.pkl")
    if not (os.path.exists(PE) and os.path.exists(PY)):
        raise KYHata("önce yogun-betim ve yogun-ek koşulmalı (havuz panelleri)")
    isaretli = isaretli or E["isaretli"]
    if not os.path.exists(isaretli):
        raise KYHata(f"işaretli PDF yok: {isaretli}")
    os.makedirs(CK_ARA, exist_ok=True)
    FF = ky_veri()
    karar = pd.Timestamp(E["karar"])
    # C1 + C2
    K = ck_kutular(FF, isaretli)
    eksen = ck_eksen_denetim()
    ck_levha(K, FF, yol["levha"])
    ck_c5b(K, FF)
    for k in K:
        k["olcu"] = ck_kutu_olcu(k)
    # C4 / C5c karar anı
    for k in K:
        d = FF[k["pazar"]][k["sembol"]]
        if k["tur"] == "1":
            T0 = k["son"]
            f1 = T0 - pd.offsets.Week(weekday=4) if T0.dayofweek != 4 else T0 - pd.Timedelta(days=7)   # T0'dan önceki Cuma
            kar = [T0, f1, f1 - pd.Timedelta(days=7)]
            if k["panel"] == "haftalik":
                ates = list(kar)          # kutunun son haftası (son gün) + önceki iki Cuma = son 3 hafta
            else:
                ates = list(_yg_gecerli(ky_kes(d, T0)).index[-E["son_g"]:])
            k["karar_list"] = [pd.Timestamp(x).normalize() for x in kar]
            k["ates_list"] = sorted(set(pd.Timestamp(x).normalize() for x in ates))
        else:
            k["karar_list"] = [karar]; k["ates_list"] = [karar]
        k["c4"] = [ck_karar_olcu(d, t) for t in k["karar_list"]]
        at = [ck_karar_olcu(d, t) for t in k["ates_list"]] if k["tur"] == "1" else k["c4"]
        k["ates"] = {dd: any(x[dd] for x in at) for dd, _ in CK_DEDEKTOR}
    # eski örnekler (bilgi)
    tehol = KMH._km_tehol()
    eski = []
    for ad, pz, s, kd in E["eski"]:
        d, kay = ky_seri(FF, pz, s, kd, tehol)
        x = ck_karar_olcu(d, kd) if d is not None else {"neden_ck": "veri yok"}
        x.update(ornek=ad, karar=kd, kaynak=kay)
        eski.append(x)
    # havuz (4 Aralık) + taban (son 52 Cuma)
    PEk = pd.read_pickle(PE); PYk = pd.read_pickle(PY)
    ok = PEk[PEk["ayiklama"].fillna("") == ""][["pazar", "sembol"]]
    cumalar = list(pd.date_range(end=karar, periods=E["taban_hafta"], freq="W-FRI"))
    if cumalar[-1] != karar:
        raise KYHata(f"son Cuma {cumalar[-1]} != karar {karar}")
    if os.path.exists(yol["taban"]):
        TB = pd.read_pickle(yol["taban"])
    else:
        parca = []
        for i, r in enumerate(ok.itertuples()):
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                continue
            try:
                h = ck_hizli(d, cumalar)
            except Exception as ex:
                log_ky.warning("taban %s %s: %s", r.pazar, r.sembol, ex); continue
            h["pazar"], h["sembol"] = r.pazar, r.sembol
            parca.append(h)
            if i % 500 == 0:
                log_ky.info("taban: %d / %d", i, len(ok))
        TB = pd.concat(parca, ignore_index=True)
        TB.to_pickle(yol["taban"])
    DT = TB.apply(lambda r: pd.Series(ck_dedektor(r.to_dict())), axis=1)
    TB = pd.concat([TB, DT], axis=1)
    H4 = TB[TB["karar"] == karar].copy()
    # K10: hızlı yol = havuz panelleri (4 Aralık)
    M = H4.merge(PEk[["pazar", "sembol", "HKY_8", "HKY_12", "HKIRP_12", "UZUN70_H", "UZUN70_G", "KY_60"]], on=["pazar", "sembol"], suffixes=("", "_p"))
    M = M.merge(PYk[["pazar", "sembol", "KY_30", "KY_40", "KIRP_30"]], on=["pazar", "sembol"], suffixes=("", "_y"))
    k10 = {}
    for c, cp in (("HKY_8", "HKY_8_p"), ("HKY_12", "HKY_12_p"), ("HKIRP_12", "HKIRP_12_p"), ("UZUN70_H", "UZUN70_H_p"), ("UZUN70_G", "UZUN70_G_p"),
                  ("KY_60", "KY_60_p"), ("KY_30", "KY_30_y"), ("KY_40", "KY_40_y"), ("KIRP_30", "KIRP_30_y")):
        a_ = pd.to_numeric(M[c], errors="coerce"); b_ = pd.to_numeric(M[cp], errors="coerce")
        fk = int((~(((a_ - b_).abs() < 1e-9) | (a_.isna() & b_.isna()))).sum())
        k10[c] = fk
    if any(k10.values()):
        raise KYHata(f"K10: hızlı yol havuz panelinden farklı: {k10}")
    log_ky.info("K10 hızlı yol = havuz panelleri (4 Aralık, %d hisse): %s", len(M), k10)
    # havuz yüzdelikleri için 4 Aralık tam ölçüler (GORK_12, ORAN_ZSG_60, HMED_12 vb. dahil)
    if os.path.exists(yol["havuz"]):
        HV = pd.read_pickle(yol["havuz"])
    else:
        rows = []
        for r in ok.itertuples():
            d = FF[r.pazar].get(r.sembol)
            if d is None:
                continue
            try:
                x = ck_karar_olcu(d, karar)
            except Exception as ex:
                log_ky.warning("havuz %s %s: %s", r.pazar, r.sembol, ex); continue
            x["pazar"], x["sembol"] = r.pazar, r.sembol
            rows.append(x)
        HV = pd.DataFrame(rows)
        HV.to_pickle(yol["havuz"])
    # dedektör tabanı
    taban = {}
    for pz in ("BIST", "ABD"):
        X = TB[TB["pazar"] == pz]
        for dd, _ in CK_DEDEKTOR:
            hft = X.groupby("karar")[dd].agg(["sum", "count"])
            pay = hft["sum"] / hft["count"]
            taban[(pz, dd)] = {"bugun": int(H4.loc[H4["pazar"] == pz, dd].sum()), "n": int((H4["pazar"] == pz).sum()),
                               "taban_pay": float(pay.median()), "taban_say": float(hft["sum"].median())}
    # K11: bağımsız betik (varsa) ile karşılaştırma
    bag = os.path.join(CK_ARA, "bagimsiz_cemal.json"); k11 = []
    if os.path.exists(bag):
        for x in json.load(open(bag, encoding="utf-8"))["satirlar"]:
            h = HV[(HV["pazar"] == x["pazar"]) & (HV["sembol"] == x["sembol"])]
            for c, v in x["olcu"].items():
                m_ = _ck_num(h.iloc[0][c]) if len(h) else np.nan
                ayni = (np.isnan(m_) and v is None) or (v is not None and np.isfinite(m_) and abs(m_ - float(v)) < 1e-9)
                k11.append((x["sembol"], c, m_, v, ayni))
                if not ayni:
                    CK_HATA.append(f"K11 bağımsız sağlama farkı {x['sembol']} {c}: kod {m_}, bağımsız {v}")
    else:
        CK_HATA.append(f"bağımsız sağlama dosyası yok: {bag}")
    sonuc = {"K": K, "eski": eski, "HV": HV, "taban": taban, "k10": k10, "tst": tst, "yol": yol, "eksen": eksen, "k11": k11}
    md = ck_rapor(sonuc)
    _ky_yaz(yol["md"], md)
    C = ck_csv(K)
    KMH.km_sizinti_kapisi(C.to_csv(index=False), "csv")
    C.to_csv(yol["csv"], index=False)
    _ky_json(yol["json"], {"kutular": [{kk: v for kk, v in k.items() if kk not in ("g", "w")} for k in K], "eski": eski,
                            "taban": {f"{a}|{b}": v for (a, b), v in taban.items()}, "k10": k10, "hata": CK_HATA})
    log_ky.info("cemal-kutu bitti: %s, %s", yol["md"], yol["csv"])
    return sonuc


def ck_csv(K: List[Dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for k in K:
        r = {c: k[c] for c in ("kod", "tur", "pazar", "sembol", "panel", "bolge_ilk", "bolge_son", "kaynak", "kisaltma")}
        r["ilk"], r["son"] = k["ilk"].date().isoformat(), k["son"].date().isoformat()
        r.update({f"C2 {c}": v for c, v in k["olcu"].items()})
        r.update({f"C4 {c}": k["c4"][0].get(c) for c in CK_C4_OLCU + CK_C5_OLCU})
        r.update({f"ates {dd}": k["ates"][dd] for dd, _ in CK_DEDEKTOR})
        rows.append(r)
    return pd.DataFrame(rows)


def _ck_rng(v: List[float], nd: int = 2) -> str:
    v = [x for x in v if np.isfinite(x)]
    if not v:
        return "-"
    return f"{_f(float(np.median(v)), nd)} [{_f(min(v), nd)} .. {_f(max(v), nd)}]"


def ck_rapor(s: Dict[str, Any]) -> str:
    E = CK_ESIK
    K, eski, HV, taban = s["K"], s["eski"], s["HV"], s["taban"]
    bir = [k for k in K if k["tur"] == "1"]; iki = [k for k in K if k["tur"] == "2"]; ok_ = [k for k in K if k["tur"] == "✓"]
    iki_m = [k for k in iki if k["kesinlik"] != "belirsiz"]
    L = [f"# CEMAL'İN KUTULARI: betimleme (EK-2 İŞ C + EK-3 C5; karar {E['karar']}; etiket {E['etiket']})", "",
         "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_YOGUN_EK2_IS_TANIMI_2026-12-06.md, _EK3_IS_TANIMI_2026-12-06.md. Kod: kucuk_mum_yatay.py "
         "`cemal-kutu-test`, `cemal-kutu` (bölüm 5f). BETİMLEME: kural önerisi, eşik önerisi, getiri yok; yorum yok, sayı. "
         "Etiketler kucuk_mum_ornekler.json 'cemal_isaret_2026_12_06' (15 '1', 14 '2', 5 ✓). '1' kutuları sonrası görülerek seçildi (geriye bakış).", ""]
    # C1
    L += ["## C1. Uçların mekanik denetimi (mürekkep)", "",
          f"İşaretli ve özgün PDF {E['dpi']} dpi; fark > {E['fark']} ve kırmızı (R > 150, G < 120, B < 120) = mürekkep. Eksen ky_sayfa yerleşiminden "
          f"(x 0,11 .. 0,96 sayfa genişliği; xlim (-1, n)); özgün sayfa 3'te çerçeve denetimi: sol beklenen {_f(s['eksen']['sol']['beklenen'], 1)} px, "
          f"bulunan {s['eksen']['sol']['bulunan']} px; sağ beklenen {_f(s['eksen']['sag']['beklenen'], 1)} px, bulunan {s['eksen']['sag']['bulunan']} px (± 2 px kapısı)."
          f" Göz denetimi levhası: KM_SCR/kucuk/yogun/cemal/c1_murekkep_levha.png.", "",
          "| Kod | Panel | Sayfa | Okuma (ilk, son) | Mürekkep (ilk, son) | Mum | Fark ilk / son (gün) | Kullanılan | Kısaltma |", "|---|---|---|---|---|---|---|---|---|"]
    for k in bir:
        mu = k.get("mur")
        L.append(f"| {k['kod']} | {k['panel']} | {mu['sayfa'] if mu else '-'} | {k['bolge_ilk']}, {k['bolge_son']} | "
                 + (f"{mu['ilk'].date()}, {mu['son'].date()} | {mu['n_mum']} | {k['fark_ilk']:+d} / {k['fark_son']:+d} |" if mu else "- | - | - |")
                 + f" {k['kaynak']}: {k['ilk'].date()} .. {k['son'].date()} | {k['kisaltma'] or '-'} |")
    L += [""]
    # C2 + C3
    olc = [c for c in bir[0]["olcu"].keys()]
    L += ["## C2 + C3. Kutu ölçüleri ve ayırma", "",
          f"Ölçüler EK İŞ A setiyle (kk_kutu_olcu; H: haftalık mum, G: günlük mum; ham OHLC; geçerli gün) + GORK. '2' ve ✓: {E['kod_kutu'][0]} .. {E['kod_kutu'][1]}. "
          "Hücre: ortanca [en küçük .. en büyük]. AUC(1,2) = rastgele bir '1' kutusunun değerinin rastgele bir '2' kutusundan büyük olma payı "
          "(eşitlik 0,5); 'MAN hariç' = belirsiz MAN_K2 atılmış. Geçmiş? = yalnız kutu sonuna kadarki veriyle hesaplanabilir mi (GRAFİK cetveli ve "
          "4 Aralık ölçeği HAYIR).", "",
          "| Ölçü | Geçmiş? | '1' (15) | '1' haftalık panel | '1' günlük panel | '2' (14) | ✓ (5) | AUC(1,2) | AUC(1,2) MAN hariç | AUC(✓,2) | AUC(1h,2) | AUC(1g,2) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    AU = []
    for c in olc:
        v = lambda ks: [_ck_num(k["olcu"].get(c)) for k in ks]
        bh = [k for k in bir if k["panel"] == "haftalik"]; bg = [k for k in bir if k["panel"] == "gunluk"]
        a1, a1m, a3 = ck_auc(v(bir), v(iki)), ck_auc(v(bir), v(iki_m)), ck_auc(v(ok_), v(iki))
        AU.append((c, a1, a1m, a3, ck_gecmis_mi(c)))
        L.append(f"| {c} | {'evet' if ck_gecmis_mi(c) else 'HAYIR'} | {_ck_rng(v(bir))} | {_ck_rng(v(bh))} | {_ck_rng(v(bg))} | {_ck_rng(v(iki))} | "
                 f"{_ck_rng(v(ok_))} | {_f(a1)} | {_f(a1m)} | {_f(a3)} | {_f(ck_auc(v(bh), v(iki)))} | {_f(ck_auc(v(bg), v(iki)))} |")
    lo, hi = E["auc_uc"]
    uc = [x for x in AU if np.isfinite(x[1]) and (x[1] >= hi or x[1] <= lo)]
    L += ["", f"### AUC(1,2) >= {_f(hi)} ya da <= {_f(lo)} olan ölçüler ({len(uc)})", "", "| Ölçü | AUC(1,2) | MAN hariç | AUC(✓,2) | Yalnız geçmiş veriyle? |", "|---|---|---|---|---|"]
    for c, a1, a1m, a3, gm in sorted(uc, key=lambda x: -abs(x[1] - 0.5)):
        L.append(f"| {c} | {_f(a1)} | {_f(a1m)} | {_f(a3)} | {'evet' if gm else 'HAYIR'} |")
    gec = [abs(x[1] - 0.5) for x in AU if x[4] and np.isfinite(x[1]) and not x[0].endswith(("uzunluk_hafta", "uzunluk_gun", "n_bar"))]
    gel = [abs(x[1] - 0.5) for x in AU if not x[4] and np.isfinite(x[1])]
    n_gec = sum(1 for x in uc if x[4] and not x[0].endswith(("uzunluk_hafta", "uzunluk_gun", "n_bar"))); n_gel = sum(1 for x in uc if not x[4])
    L += ["", "### Ana soru (sayı)", "",
          "- Uzunluk ölçüleri (H:/G: uzunluk_hafta, uzunluk_gun, n_bar) '2' ve ✓ kutularında sabit (6 hafta, 29 gün: kodun penceresi); tabloda var, aşağıdaki sayımın dışındadır.",
          f"- Yalnız geçmişe bakan ölçüler (uzunluk hariç): {len(gec)} ölçü; AUC uçta (>= {_f(hi)} ya da <= {_f(lo)}) {n_gec}; en büyük |AUC - 0,50| {_f(max(gec) if gec else np.nan)}.",
          f"- Geleceği gören grafik ölçüleri (GRAFİK cetveli, 4 Aralık ölçeği / konumu): {len(gel)} ölçü; AUC uçta {n_gel}; en büyük |AUC - 0,50| {_f(max(gel) if gel else np.nan)}.", ""]
    s["AU"] = AU
    # C4
    L += ["## C4. Karar anı (yalnız geçmiş veri)", "",
          "Karar günü: '1' için kutunun son günü (ayrıca ondan önceki iki Cuma: [en küçük .. en büyük]); '2' ve ✓ için 2026-12-04. Hücre: değer (aynı pazarın "
          "4 Aralık havuzundaki yüzdelik sırası; teyitli devralmalar hariç). HBANTY_12 = BANTY_12, |HNETY_12| = ABS_NETY_12 (cetvel CY).", ""]
    for baslik, ks in (("'1' kutuları", bir), ("'2' kutuları", iki), ("✓ kutuları", ok_)):
        L += [f"### {baslik}", "", "| Kod | Karar | " + " | ".join(CK_C4_OLCU) + " |", "|---|---|" + "---|" * len(CK_C4_OLCU)]
        for k in ks:
            c0 = k["c4"][0]
            hz = HV[HV["pazar"] == k["pazar"]]
            hucre = []
            for c in CK_C4_OLCU:
                x = _ck_num(c0.get(c)); pct = ky_yuzdelik(x, hz[c]) if c in hz.columns else np.nan
                nd_ = 0 if c in ("HKY_8", "HKY_12", "HKY_16", "UZUN70_H", "UZUN70_G") else 2
                t = f"{_f(x, nd_)} ({_f(pct)})" if np.isfinite(x) else "-"
                if len(k["c4"]) > 1:
                    al = [_ck_num(z.get(c)) for z in k["c4"]]
                    al = [z for z in al if np.isfinite(z)]
                    if al:
                        t += f" [{_f(min(al), nd_)} .. {_f(max(al), nd_)}]"
                hucre.append(t)
            L.append(f"| {k['kod']} | {k['karar_list'][0].date()} | " + " | ".join(hucre) + " |")
        L.append("")
    # dedektör tablosu
    L += ["### Dedektörler (önceden sabit; EK-2 C4 ve EK-3 C5c)", "",
          f"'1': kutunun son {E['son_h']} haftasındaki herhangi bir Cuma (günlük panel kutularında son {E['son_g']} geçerli gün) ateşlerse sayılır. "
          "'2' / ✓: 2026-12-04. Havuz: 2026-12-04 ateşleme sayısı / havuz (teyitli devralmalar hariç). Taban: son 52 Cuma'nın her birinde havuzun ateşleme "
          "payı; ortanca (ve ortanca ad sayısı).", "",
          "| Dedektör | Tanım | '1' / 15 | '2' / 14 | ✓ / 5 | BIST bugün | BIST taban pay (ad) | ABD bugün | ABD taban pay (ad) |", "|---|---|---|---|---|---|---|---|---|"]
    for dd, tanim in CK_DEDEKTOR:
        tb, ta = taban[("BIST", dd)], taban[("ABD", dd)]
        L.append(f"| {dd} | {tanim} | {sum(k['ates'][dd] for k in bir)} | {sum(k['ates'][dd] for k in iki)} | {sum(k['ates'][dd] for k in ok_)} | "
                 f"{tb['bugun']} / {tb['n']} (%{_f(tb['bugun'] / tb['n'] * 100, 1)}) | %{_f(tb['taban_pay'] * 100, 1)} ({_f(tb['taban_say'], 0)}) | "
                 f"{ta['bugun']} / {ta['n']} (%{_f(ta['bugun'] / ta['n'] * 100, 1)}) | %{_f(ta['taban_pay'] * 100, 1)} ({_f(ta['taban_say'], 0)}) |")
    L += ["", "Ateşleyen kutular:", ""]
    for dd, _ in CK_DEDEKTOR:
        L.append(f"- {dd}: '1' {', '.join(k['kod'] for k in bir if k['ates'][dd]) or '-'}; '2' {', '.join(k['kod'] for k in iki if k['ates'][dd]) or '-'}; "
                 f"✓ {', '.join(k['kod'] for k in ok_ if k['ates'][dd]) or '-'}")
    L += ["", "### Cemal'in eski örnekleri (bilgi; aynı dedektörler)", "", "| Örnek | Karar | Kaynak | " + " | ".join(d_ for d_, _ in CK_DEDEKTOR) + " | HKY_12 | UZUN70_H | KY_40 | ORAN_ZS_12 | ORAN_SAKIN_12 |",
          "|---|---|---|" + "---|" * (len(CK_DEDEKTOR) + 5)]
    for x in eski:
        L.append(f"| {x['ornek']} | {x['karar']} | {x['kaynak']} | " + " | ".join("X" if x.get(d_) else "." for d_, _ in CK_DEDEKTOR)
                 + " | " + " | ".join(_f(_ck_num(x.get(c)), 0 if c in ("HKY_12", "UZUN70_H") else 2) for c in ("HKY_12", "UZUN70_H", "KY_40", "ORAN_ZS_12", "ORAN_SAKIN_12")) + " |")
    L += ["", "X = ateşledi, . = ateşlemedi.", ""]
    # C5
    L += ck_rapor_c5(s, bir, iki, ok_)
    L += ["## Doğrulama", "", "- K10: hızlı yol (taban) 4 Aralık'ta havuz panelleriyle birebir; fark sayısı: " + ", ".join(f"{a} {b}" for a, b in s["k10"].items()) + ".",
          f"- K11: bağımsız betik (KM_SCR/kucuk/yogun/cemal/bagimsiz_cemal.py) {len(s['k11'])} değer, aynı {sum(x[4] for x in s['k11'])}: "
          + "; ".join(f"{a} {b} {_f(c, 4)}" for a, b, c, _, _ in s["k11"]),
          "- Testler (cemal-kutu-test): " + "; ".join(f"{'GEÇTİ' if x['gecti'] else 'KALDI'} {x['test']}" for x in s["tst"]["testler"]), "",
          "## Sınırlar", "",
          "- Fiyat geçmişi kısa: BIST 2024-12-04, ABD 2025-06-02'den; sıçrama geçmişi kısa, skala az sayıda sıçramadan gelir; ABD'de 52 haftalık "
          "cetvel ve EN_SAKIN_12 daha kısa geçmişle hesaplanır.",
          "- '1' kutuları sonrası görülerek seçildi; '2' ve ✓ kutuları kodun 6 haftalık penceresi (uzunlukları sabit; uzunluk karşılaştırması kutu tanımından gelir).",
          "- Havuz bugünün kümesi (hayatta kalma). Getiri / sonrası hesaplanmadı. 15 / 14 / 5 kutu: betimleme, bulgu değil.", "",
          "## KONTROL LİSTESİ", "", "| Kod | Yanıt | Kanıt |", "|---|---|---|"]
    kt = dict((k, (y, z)) for k, y, z in YG_KONTROL_TABLO)
    kt["K1"] = ("UYGULANMAZ", "betimleme; getiri / eş / plasebo yok; havuz yüzdeliği ve 52 Cuma tabanı yalnız 'ne kadar sık' sayısı")
    kt["K2"] = ("EVET", "C4 / C5c ölçüleri ky_kes ile karar gününe kesilmiş seriden; sıçrama yalnız teyidi (t+3) T haftasına kadar bitmişse; CK-T2 "
                       "(T sonrası fiyat değişince skala aynı); C2 GRAFİK cetveli ve 4 Aralık ölçeği 'HAYIR' diye ayrı işaretli; C5b denetimi kutu sonrasını "
                       "kullanır (yalnız denetim, ölçü değil)")
    kt["K3"] = ("EVET", "geçerli gün V>0, H>L (+ sonlu, > 0); geçerli hafta km_haftalik; C2 kk_kutu_olcu geçerli günlerden")
    kt["K6"] = ("EVET", "C2 ham OHLC oran (kk_kutu_olcu; GORK ham TL / ham 52 hafta aralığı); C4 / C5 haftalık boy düzeltilmiş (km_haftalik), günlük boy oran")
    kt["K7"] = ("EVET", "havuz bugünün kümesi (BIST 429, ABD 2270; teyitli devralmalar hariç); sınır yazılı")
    kt["K8"] = ("UYGULANMAZ", "15 / 14 / 5 kutu; betimleme, kural çıkarılmaz")
    kt["K9"] = ("EVET", "EK-2 (commit 27a3e01) ve EK-3 (commit 4c82491) koşudan önce; dedektör eşikleri iş tanımında sabit; C1 seçim kuralı mürekkep bileşen "
                       "listesine bakılarak yazıldı, ilk levhada görülen kusur yüzünden sonuçlar okunmadan düzeltildi (HATA C-H1)")
    kt["K10"] = ("EVET", "etiket sayıları 15 / 14 / 5 mekanik; eksen çerçevesi özgün rasterde ± 2 px; hızlı yol 4 Aralık havuz panelleriyle birebir (9 ölçü, fark 0)")
    kt["K11"] = ("EVET", "CK-T3 hızlı yol = tam tanım; KM_SCR/kucuk/yogun/cemal/bagimsiz_cemal.json (varsa) aşağıda")
    kt["K12"] = ("EVET", "yalnız sayı; kural / eşik önerisi, 'al / öneri' yok")
    L += [f"| {k} | {y} | {z} |" for k, (y, z) in kt.items()]
    L += ["", "## HATA", ""] + [f"- {h}" for h in CK_HATA_KAYIT + CK_HATA] + [""]
    return "\n".join(L)


def ck_rapor_c5(s: Dict[str, Any], bir: List[Dict[str, Any]], iki: List[Dict[str, Any]], ok_: List[Dict[str, Any]]) -> List[str]:
    E = CK_ESIK
    HV = s["HV"]
    L = ["## C5. Hisseye özgü skala (EK-3)", "", "### C5a. Aynı hissede iki kutu", "",
         "ORAN = '2' / '1'. Haftalık ve günlük boy ortancası, günlük gövde ortancası, en büyük 2 mumu atılmış ortalama boy (haftalık, günlük); C2 ölçüleri.", "",
         "| '1' kutusu | '2' kutusu | H boy % (1 / 2 / oran) | G boy % | G gövde % | H kırpılmış % | G kırpılmış % |", "|---|---|---|---|---|---|---|"]
    olc = [("H:boy_ortanca_%", "H boy"), ("G:boy_ortanca_%", "G boy"), ("G:govde_ortanca_%", "G gövde"), ("H:kirp_ort_boy_%", "H kırp"), ("G:kirp_ort_boy_%", "G kırp")]
    oran: Dict[str, List[float]] = {c: [] for c, _ in olc}
    for k1 in bir:
        k2 = next((k for k in iki if k["sembol"] == k1["sembol"]), None)
        if k2 is None:
            continue
        hucre = []
        for c, _ in olc:
            a, b = _ck_num(k1["olcu"].get(c)), _ck_num(k2["olcu"].get(c))
            r = b / a if a > 0 else np.nan
            oran[c].append(r)
            hucre.append(f"{_f(a)} / {_f(b)} / {_f(r)}")
        L.append(f"| {k1['kod']} | {k2['kod']} | " + " | ".join(hucre) + " |")
    L += ["", "| Ölçü | n | oran > 1,00 | > 1,25 | > 1,50 | oran ortancası |", "|---|---|---|---|---|---|"]
    for c, ad in olc:
        v = [x for x in oran[c] if np.isfinite(x)]
        L.append(f"| {ad} | {len(v)} | {sum(x > 1.0 for x in v)} | {sum(x > 1.25 for x in v)} | {sum(x > 1.5 for x in v)} | {_f(float(np.median(v)) if v else np.nan)} |")
    L += ["", "✓ kutuları, otomatik skala ile (T = 2026-12-04; ✓ kutusu / yukarı sıçrama öncesi kutuların ortancası; skala yoksa '-'):", "",
          "| ✓ | H boy / ZS | G boy / ZSG | G gövde / ZS_gövde | H kırp / ZS_kırp | G kırp / ZS_kırp | yukarı sıçrama |", "|---|---|---|---|---|---|---|"]
    for k in ok_:
        c0 = k["c4"][0]
        r = [_ck_num(k["olcu"].get("H:boy_ortanca_%")) / 100 / _ck_num(c0.get("ZS")), _ck_num(k["olcu"].get("G:boy_ortanca_%")) / 100 / _ck_num(c0.get("ZSG")),
             _ck_num(k["olcu"].get("G:govde_ortanca_%")) / 100 / _ck_num(c0.get("ZS_ZBGV")), _ck_num(k["olcu"].get("H:kirp_ort_boy_%")) / 100 / _ck_num(c0.get("ZS_ZBK_H")),
             _ck_num(k["olcu"].get("G:kirp_ort_boy_%")) / 100 / _ck_num(c0.get("ZS_ZBK_G"))]
        L.append(f"| {k['kod']} | " + " | ".join(_f(x) if np.isfinite(x) else "-" for x in r) + f" | {c0.get('n_sic_yukari')} |")
    L += ["", "Not: C2 ölçüleri ham OHLC (kk_kutu_olcu), skala haftalık boyu km_haftalik (düzeltilmiş); bölünmesiz hissede aynı.", ""]
    # C5b
    L += ["### C5b. Zıplamayı kod buluyor mu (kutu bitişinden sonraki 3 hafta)", "",
          f"Sıçrama başı (yukarı): (K_t / K_t-1 - 1) >= {_f(E['sic_1'])} x NV_t ve (t .. t+3 en yüksek kapanış / K_t-1 - 1) >= {_f(E['sic_3'])} x NV_t; "
          f"NV_t = önceki {E['sic_nv']} geçerli haftanın boy ortancası (en az {E['sic_nv_min']}); aşağı = eksi işaretlisi; tekilleştirme {E['sic_tekil']} hafta "
          "(yönden bağımsız; uygulama okuması). Geçerli haftalar; kutu sonundan sonraki 1-3. hafta.", "",
          "| Kod | Kutu sonu | Yukarı (1-3. hafta) | Aşağı (1-3. hafta) | Baş kutunun son haftasında (bilgi) | Haftalar: r1, r4 (NV katı) |", "|---|---|---|---|---|---|"]
    n_up = n_dn = 0
    for k in bir:
        r = k.get("c5b", {})
        n_up += bool(r.get("yukari")); n_dn += bool(r.get("asagi"))
        ks_ = "; ".join(x for x in ((f"yukarı {r['yukari_kutu_son']}" if r.get("yukari_kutu_son") else ""), (f"aşağı {r['asagi_kutu_son']}" if r.get("asagi_kutu_son") else "")) if x)
        L.append(f"| {k['kod']} | {k['son'].date()} | {r.get('yukari') or '-'} | {r.get('asagi') or '-'} | {ks_ or '-'} | {r.get('neden') or ''} |")
    L += ["", f"Sayım: yukarı sıçrama başı {n_up} / {len(bir)}, aşağı {n_dn} / {len(bir)}.", ""]
    # C5c
    L += ["### C5c. Skala ve oran", "", "'Skalanın altında' = oran <= 1,00. ZS = yukarı sıçramaların ZB ortancası; ZS2 = yukarı + aşağı; ZSmin = en küçük ZB; "
          "ZSG = günlük karşılığı. EN_SAKIN_12 = son 12 haftayla örtüşmeyen 12 haftalık kayan pencerelerin boy ortancalarının en küçüğü.", ""]
    for baslik, ks in (("'2' kutuları (T = 2026-12-04)", iki), ("✓ kutuları (T = 2026-12-04)", ok_), ("'1' kutuları (T = kutunun son günü)", bir)):
        L += [f"#### {baslik}", "", "| Kod | Skala | ORAN_ZS_8 | ORAN_ZS_12 | ORAN_ZSG_30 | ORAN_ZSG_60 | ORAN_SAKIN_12 | ZS | ZS2 | ZSmin | ZSG | sıçramalar (yön, hafta sonu) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k in ks:
            c0 = k["c4"][0]
            L.append(f"| {k['kod']} | {c0.get('skala')} | " + " | ".join(_f(_ck_num(c0.get(c))) for c in ("ORAN_ZS_8", "ORAN_ZS_12", "ORAN_ZSG_30", "ORAN_ZSG_60", "ORAN_SAKIN_12"))
                     + " | " + " | ".join(_f(_ck_num(c0.get(c)), 3) for c in ("ZS", "ZS2", "ZSmin", "ZSG")) + f" | {c0.get('sic_tarih') or '-'} |")
        v12 = [_ck_num(k["c4"][0].get("ORAN_ZS_12")) for k in ks]
        vs = [_ck_num(k["c4"][0].get("ORAN_SAKIN_12")) for k in ks]
        L += ["", f"Sayım: skala yok {sum(1 for k in ks if k['c4'][0].get('skala') != 'VAR')} / {len(ks)}; ORAN_ZS_12 > 1,00 {sum(1 for x in v12 if x > 1.0)}, "
                  f"<= 1,00 {sum(1 for x in v12 if x <= 1.0)}; ORAN_SAKIN_12 <= 1,10 {sum(1 for x in vs if x <= 1.10 + 1e-12)} / {sum(1 for x in vs if np.isfinite(x))}.", ""]
    L += ["#### Havuz (T = 2026-12-04; teyitli devralmalar hariç)", "", "| Pazar | n | skala var | ORAN_ZS_12 p10 / p25 / p50 / p75 / p90 | <= 1,00 | <= 0,80 | "
          "ORAN_SAKIN_12 p10 / p25 / p50 / p75 / p90 | <= 1,00 | <= 0,80 |", "|---|---|---|---|---|---|---|---|---|"]
    for pz in ("BIST", "ABD"):
        X = HV[HV["pazar"] == pz]
        q = lambda c: " / ".join(_f(float(pd.to_numeric(X[c], errors="coerce").quantile(p))) for p in (0.1, 0.25, 0.5, 0.75, 0.9))
        z12 = pd.to_numeric(X["ORAN_ZS_12"], errors="coerce"); zs = pd.to_numeric(X["ORAN_SAKIN_12"], errors="coerce")
        L.append(f"| {pz} | {len(X)} | {int((X['skala'] == 'VAR').sum())} (%{_f((X['skala'] == 'VAR').mean() * 100, 1)}) | {q('ORAN_ZS_12')} | "
                 f"{int((z12 <= 1.0).sum())} | {int((z12 <= 0.8).sum())} | {q('ORAN_SAKIN_12')} | {int((zs <= 1.0).sum())} | {int((zs <= 0.8).sum())} |")
    L += ["", "Z1-Z6 dedektörleri C4 dedektör tablosunda.", "",
          "Sınır: fiyat geçmişi 2 yıl (BIST 2024-12-04 .. 2026-12-04; ABD 2025-06-02'den); sıçrama geçmişi kısa, skala az sayıda sıçramadan gelir.", ""]
    return L


def ck_c5b(K: List[Dict[str, Any]], FF: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    """C5b denetimi: kutu bitişinden sonraki 1-3. geçerli haftada sıçrama başı var mı (tam seri; denetim, ölçü değil). Ek bilgi: kutunun kendi
    son haftasında baş; eşiği geçen ama tekilleştirmeyle sayılmayan haftalar."""
    E = CK_ESIK
    for k in K:
        if k["tur"] != "1":
            continue
        d = ky_kes(FF[k["pazar"]][k["sembol"]], E["karar"])
        S, gv = ck_sicramalar(d)
        kh = pd.Period(k["son"], freq="W-FRI")
        pos = int(np.searchsorted(gv.index, kh, side="right"))      # kutu son haftasından sonraki ilk geçerli hafta
        aday = gv.index[pos:pos + E["sic_sonra"]]
        r: Dict[str, Any] = {}
        for yon, ad in ((1, "yukari"), (-1, "asagi")):
            x = S[(S["yon"] == yon) & S["hafta"].isin(aday)] if len(S) else S
            r[ad] = ", ".join(f"{h.end_time.date()} (r1 {_f(a)} NV, r4 {_f(b)} NV)" for h, a, b in zip(x["hafta"], x["r1"] / x["NV"], x["r4"] / x["NV"])) if len(x) else ""
            x0 = S[(S["yon"] == yon) & (S["hafta"] == kh)] if len(S) else S
            r[ad + "_kutu_son"] = ", ".join(str(h.end_time.date()) for h in x0["hafta"]) if len(x0) else ""
        b_ = gv["boy"].to_numpy(float); C = gv["C"].to_numpy(float)
        ned = []
        for t in range(pos, min(pos + E["sic_sonra"], len(gv))):
            nv_ = b_[max(0, t - E["sic_nv"]):t]
            if len(nv_) < E["sic_nv_min"] or t < E["sic_nv_min"]:
                ned.append(f"{gv.index[t].end_time.date()}: veri yok (NV {len(nv_)} hafta)"); continue
            if t + E["sic_teyit"] >= len(gv):
                ned.append(f"{gv.index[t].end_time.date()}: teyit penceresi (t+3) veri sonunu aşıyor"); continue
            NV = float(np.median(nv_)); pen = C[t:t + E["sic_teyit"] + 1]
            r1 = (C[t] / C[t - 1] - 1) / NV; ru = (pen.max() / C[t - 1] - 1) / NV; rd = (pen.min() / C[t - 1] - 1) / NV
            gec = "yukarı eşiği geçiyor" if (r1 >= E["sic_1"] and ru >= E["sic_3"]) else "aşağı eşiği geçiyor" if (r1 <= -E["sic_1"] and rd <= -E["sic_3"]) else ""
            if gec:
                if len(S) and (S["t"] == t).any():
                    gec += ", sayıldı"
                else:
                    onc = S[(S["t"] < t) & (S["t"] >= t - E["sic_tekil"])]
                    gec += f", tekilleştirmeyle sayılmadı (önceki baş {onc['hafta'].iloc[-1].end_time.date()})" if len(onc) else ", sayılmadı"
            ned.append(f"{gv.index[t].end_time.date()}: r1 {_f(r1)}, r4 yukarı {_f(ru)}, r4 aşağı {_f(rd)} NV" + (f" [{gec}]" if gec else ""))
        r["neden"] = "; ".join(ned)
        k["c5b"] = r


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
    ap.add_argument("komut", choices=["test", "betim", "tara", "pdf", "yogun-test", "yogun-betim", "kocmt", "yogun-ek-test", "yogun-ek", "cemal-kutu-test", "cemal-kutu"])
    ap.add_argument("--cikti", default=None, help="rapor klasörü (varsayılan arastirma_cikti/oneri)")
    ap.add_argument("--karar", default=None, help="tara / pdf: karar günü YYYY-MM-DD (varsayılan 2026-12-04)")
    ap.add_argument("--etiket", default=None, help="tara / pdf: çıktı adı eki (varsayılan: karar 2026-12-04 ise 2026-12-06)")
    ap.add_argument("--isaretli", default=None, help="cemal-kutu: Cemal'in işaretli PDF'i (varsayılan CK_ESIK['isaretli'])")
    a = ap.parse_args()
    try:
        if a.komut in ("test", "betim", "yogun-test", "kocmt", "yogun-ek-test", "cemal-kutu-test", "cemal-kutu") and (a.karar or a.etiket):
            raise KYHata("--karar / --etiket yalnız tara ve pdf ile")
        if a.cikti and a.komut in ("test", "betim", "yogun-test"):
            KY_KOSU["cikti"] = os.path.abspath(a.cikti)
            os.makedirs(KY_KOSU["cikti"], exist_ok=True)
        if a.komut == "test":
            ky_test()
            ky_test_v4()
        elif a.komut == "betim":
            ky_betim()
        elif a.komut == "yogun-test":
            yg_test()
        elif a.komut == "kocmt":
            kk_kos(a.cikti)
        elif a.komut == "yogun-ek-test":
            _t = ye_test()
            if not all(x["gecti"] for x in _t["testler"]):
                raise KYHata(f"yogun-ek-test KALDI: {[x['test'] for x in _t['testler'] if not x['gecti']]}")
        elif a.komut == "yogun-ek":
            _ky_v4_ayarla(a.karar, a.etiket, a.cikti)
            ye_betim()
        elif a.komut == "cemal-kutu-test":
            _t = ck_test()
            if not all(x["gecti"] for x in _t["testler"]):
                raise KYHata(f"cemal-kutu-test KALDI: {[x['test'] for x in _t['testler'] if not x['gecti']]}")
        elif a.komut == "cemal-kutu":
            ck_kos(a.isaretli)
        elif a.komut == "yogun-betim":
            _ky_v4_ayarla(a.karar, a.etiket, a.cikti)
            yg_betim()
        else:
            _ky_v4_ayarla(a.karar, a.etiket, a.cikti)
            if a.komut == "tara":
                ky_tara()
            else:
                ky_pdf()
    except Exception as ex:
        log_ky.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
