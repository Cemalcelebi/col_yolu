"""RUZGAR_BILINMIYOR — HATA DÜZELTME YENİDEN HESABI (3 Aralık 2026): sektör rüzgârı (IZ_KARNE Ç181c; D9_YENIDEN 'c' kolu) ABD'de.

HATA: sektor_ABD.csv 'endustri' sütununda 'BILINMIYOR' yazan hisseler (yer tutucu etiket) D9_YENIDEN.d9_sektor tarafından gerçek bir
alt sektör gibi okunur; hepsi TEK bir sektör sepeti oluşturur ve bu sepetin 'rüzgârı' (c kolu olayları) ölçüme girer.
DÜZELTME (tek değişiklik): 'endustri' == 'BILINMIYOR' olan hisselerin sektör üyeliği YOK sayılır (türev csv'de boş; d9_sektor dropna
ile atar): sepet oluşturmazlar, rüzgâr değerleri NaN (rüzgâr 'bilinmiyor'), c kolu olayı üretmezler. Evrende kalırlar: piyasa ortancası
(d9_ruzgar_panel 'piy') ve eşli fark eş hücreleri (ORTAK_CETVEL.oc_esli) AYNEN. Başka hiçbir şey değişmez.

Kod yolu (kopya yok): arastirma_cikti/kasa_acilis/sr_avr.py ABD sağlama yolu (sr_veri -> sr_durum = D9_AVR.d9a_durum -> D9_YENIDEN.d9_satir 'c'
-> ORTAK_CETVEL.oc_olc) ve sr_birlesik / sr_z; sektör sözlüğü D9_YENIDEN.d9_sektor'den, ESIK'in derin kopyasında E['sektor']['ABD'] = [türev csv, 'endustri'].

Komutlar:
  python arastirma_cikti/guclu_havuz/ruzgar_bilinmiyor.py say    sayım (getiri okunmaz) + ön kayıt RUZGAR_BILINMIYOR_ON_KAYIT.md
  python arastirma_cikti/guclu_havuz/ruzgar_bilinmiyor.py kos    iki koşu: (i) OLDUĞU GİBİ (sağlama; kayıtlı hücreler birebir değilse DUR),
                                                                  (ii) DÜZELTİLMİŞ; json + rapor. Başta IZ_KARNE.ik_kontrol_kapisi + sha + git.
Satır verisi: /root/.kasa/ham/guclu/rb_satir.pkl (repoya girmez).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_RB = {k: id(v) for k, v in globals().items()}

import copy  # noqa: E402
import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_RB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (KOK_RB, os.path.join(KOK_RB, "arastirma_cikti", "kasa_acilis")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import ORTAK_CETVEL as OC  # noqa: E402
import D9_YENIDEN as D9  # noqa: E402
import D9_AVR as D9A  # noqa: E402
import sr_avr as SR  # noqa: E402

rblog = logging.getLogger("col.ruzgar_bilinmiyor")
if not rblog.handlers:
    _rb_h = logging.StreamHandler(sys.stderr)
    _rb_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s ruzgar_bilinmiyor: %(message)s", "%H:%M:%S"))
    rblog.addHandler(_rb_h)
    rblog.setLevel(logging.INFO)
    rblog.propagate = False

RB_SURUM = "RUZGAR_BILINMIYOR v1.0 (2026-12-03): Ç181c sektör rüzgârı ABD, 'BILINMIYOR' yer tutucu etiketi sektör sayılmadan yeniden hesap"
RB_YOL = {"cikti": os.path.dirname(os.path.abspath(__file__)), "satir": os.environ.get("RB_SATIR", "/root/.kasa/ham/guclu"),
          "sektor": os.path.join(KOK_RB, "sektor_ABD.csv"), "d9_sonuc": os.path.join(KOK_RB, "arastirma_cikti", "d9_yeniden", "d9_yeniden_sonuc.json"),
          "veri": os.environ.get("OC_VERI", "/tmp/veri"), "kod": os.path.abspath(__file__), "d9_kod": os.path.join(KOK_RB, "D9_YENIDEN.py"),
          "d9a_kod": os.path.join(KOK_RB, "D9_AVR.py"), "sr_kod": os.path.join(KOK_RB, "arastirma_cikti", "kasa_acilis", "sr_avr.py"),
          "oc_kod": os.path.join(KOK_RB, "ORTAK_CETVEL.py")}
RB_DOSYA = {"onkayit": "RUZGAR_BILINMIYOR_ON_KAYIT.md", "sonuc": "ruzgar_bilinmiyor.json", "rapor": "RUZGAR_BILINMIYOR_RAPOR.md",
            "satir": "rb_satir.pkl", "sektor_csv": "rb_sektor_abd_duzeltilmis.csv", "sayim": "rb_sayim.json"}

# ================================================================ MÜHÜRLÜ AYAR (sonuç görüldükten sonra DEĞİŞMEZ)
RB_ESIK: Dict[str, Any] = {
    "surum": "1.0",
    "pazar": "ABD",
    "satir": "c",
    "satir_tanim": D9.D9_ESIK["satirlar"]["c"],
    "param": dict(D9.D9_PARAM),
    "sektor": {"dosya": "sektor_ABD.csv", "sutun": "endustri", "yer_tutucu": "BILINMIYOR",
               "duzeltme": "endustri == 'BILINMIYOR' -> boş (sektör üyeliği yok); başka etiket değişmez",
               "yer_tutucu_tarama": ["", "NAN", "NONE", "NULL", "N/A", "NA", "-", "?", "UNKNOWN", "BILINMIYOR", "BİLİNMİYOR", "DIGER", "DİĞER",
                                     "OTHER", "BOS", "BOŞ"]},
    "donem": ["2016-22", "2023", "2024-26"],
    "saglama": {"kaynak": "arastirma_cikti/d9_yeniden/d9_yeniden_sonuc.json 'ana.c' ABD", "tolerans": 1e-9,
                "beklenen": {"2016-22": [7933, -0.39, -1.80, 0.81], "2023": [2001, 2.84, -0.29, 5.72], "2024-26": [5873, 3.58, 1.90, 5.45]}},
    "karar": {
        "kural": "CLAUDE.md 'KARAR KURALI DEĞİŞTİ' (2 Ara 2026): üç hücre (2016-22, 2023, 2024-26) olay satırları birleşik; olay ağırlıklı "
                 "ortalama eşli fark; ay kümeli bootstrap %95 (OC.oc_hucre algoritması: 2000 tekrar, tohum 27, giriş ayı kümesi; sr_avr.sr_birlesik)",
        "ters": "anlamlı ters hücre = n >= 30 VE hücre ay kümeli %95 üst ucu < 0",
        "ADAY": "birleşik (üç hücre) alt uç > 0 VE anlamlı ters hücre yok -> 'ADAY'; dönem farkı z >= 1,96 ise 'DÖNEMSEL ADAY'",
        "TUTMADI": "değilse ve birleşik üst uç < +0,05 (5 puan) -> 'TUTMADI'",
        "OLCULEMEDI": "öteki -> 'ÖLÇÜLEMEDİ'; birleşik n < 30 -> 'ÖLÇÜLEMEDİ'",
        "ust_esik": 0.05, "n_min": 30, "z_esik": 1.96,
    },
    "bilgi": {"z": "dönem farkı z (sr_avr.sr_z): n >= 30 hücrelerden en yüksek ve en düşük ortalama fark; z = (f_a - f_b) / sqrt(se_a^2 + se_b^2), "
                   "se = (üst - alt) / 3,92",
              "birlesik_2023_26": "2023 + 2024-26 olayları birleşik (aynı bootstrap); bilgi",
              "dusen": "(a) koşu (i) olaylarından BILINMIYOR hisselerinden gelenler: hücre başına n ve eşli fark [GA] (aynı bootstrap)",
              "ruzgar_degisen": "(b) gerçek sektörlü hisselerde rüzgâr panelinin (ruz, sepet, ruzgar bayrağı) iki koşuda hücre hücre eşitliği; "
                                "ayrıca kalan olayların (i) ve (ii) arasında r60 / eşli fark eşitliği"},
    "gelecek_denetimi_n": 30, "gelecek_tohum": 314,
}

RB_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("EVET", "eşler YALNIZ ORTAK_CETVEL.oc_olc / oc_esli: aynı giriş günü, aynı ABD 60 gün momentum beşliği x 20 gün likidite üçlüsü, hisse "
                   "hariç, olaydan bağımsız havuz; düzeltme eş havuzunu DEĞİŞTİRMEZ (BILINMIYOR hisseleri evrende kalır). Mekanik üstünlük: rüzgâr "
                   "sektör momentumudur, eşlenmez (Ç181c ile aynı sınır)"),
    "K2": ("EVET", "rüzgâr t kapanışına kadarki kapanışlar (d9_ruzgar_panel); kos D9_AVR.d9a_gelecek_denetimi 30 rastgele düzeltilmiş (c) olayında "
                   "seriyi t'de kesip COL_v1 kopyasıyla (d9_ruzgar_ref, düzeltilmiş sözlük) aynı değeri denetler. SINIR: sektör listesi bugünkü"),
    "K3": ("EVET", "OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); geçersiz bar sinyal günü olamaz (oc_olay_hazirla sayımı)"),
    "K4": ("EVET", "oc_olay_hazirla aynı hissede 60 takvim gününde tek olay; n bağımsız olay; ortanca fark da yazılır"),
    "K5": ("EVET", "giriş = t'den sonraki ilk geçerli bar AÇILIŞI (oc_olay_hazirla); r60 = 60. gün kapanışı / giriş - 1"),
    "K6": ("EVET", "V_ABD tek kip (fi_k1_veri düzeltilmiş, USD); r60 oranı birimden bağımsız; bölünme şüphesi cetvelde havuz dışı"),
    "K7": ("EVET", "OC.oc_veri ABD: V_ABD + k34_yahoo 1.472 hisse (evren_bas = ilk_giris; toplam 2.876, 7 fon çıkarıldı); oc_veri notu: "
                   "bugün işlem görenler, batan YOK -> getiriler yukarı yanlı; k34 hisselerinin çoğu sektor_ABD.csv'de yok -> zaten sektörsüz "
                   "(düzeltme bunlara dokunmaz); sektör listesi bugünkü; sınır raporda"),
    "K8": ("EVET", "ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek düzeltme, alt grup aranmaz; sayım getiri okunmadan"),
    "K9": ("EVET", "RB_ESIK sha + ruzgar_bilinmiyor.py sha + D9_YENIDEN / D9_AVR / sr_avr / ORTAK_CETVEL sha + sektor_ABD.csv / V_ABD sha bu "
                   "dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur. KÖR DEĞİL: Ç181c sonucu biliniyor (hata düzeltmesi)"),
    "K10": ("EVET", "sektor_ABD.csv etiket taraması: NaN / boş / yer tutucu adları (RB_ESIK yer_tutucu_tarama) sayılır ve ön kayıtta yazılır; "
                    "BILINMIYOR satırlarından 5'i ön kayıtta listeli (sembol, sektor, endustri)"),
    "K11": ("EVET", "satır verisi /root/.kasa/ham/guclu/rb_satir.pkl; kos öz denetimi: düzeltilmiş 2023 ve 2024-26 hücreleri (n, ortalama fark) satır "
                    "dosyasından ayrı pandas koduyla; koşu (i) kayıtlı d9_yeniden_sonuc.json hücreleriyle birebir (DUR şartı)"),
    "K12": ("EVET", "etiket yalnız CLAUDE.md yeni kuralıyla (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ) mekanik; ADAY İZ değildir (ileri test + "
                    "kasa kuralı); fiyat değişimi, işlem kârı değil; sayı ve yorum ayrı cümle"),
    "K13": ("EVET", "çakışma kapısı _cakisma_kontrol_rb; yasak dosyalar (defterler, IZ_KARNE, CLAUDE.md, sektor_ABD.csv, D9_YENIDEN, sr_avr, "
                    "guclu_havuz) yalnız okunur; e-posta taraması ön kayıt ve raporda; ağ isteği yok; commit ana modelde"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil; hata düzeltme yeniden hesabı"),
}


class RBHata(RuntimeError):
    """Durdurucu hata: ön kayıt yok / sha tutmuyor / git'e işlenmemiş / sağlama birebir değil / çıktı zaten var."""


_RB_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _rb_simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _rb_sha_dosya(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rb_sha(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()


def _rb_yol(ad: str) -> str:
    if ad in ("satir", "sektor_csv", "sayim"):
        return os.path.join(RB_YOL["satir"], RB_DOSYA[ad])
    return os.path.join(RB_YOL["cikti"], RB_DOSYA[ad])


def _rb_norm(s: Any) -> str:
    """D9_YENIDEN.d9_sektor ile aynı sembol normu."""
    return re.sub(r"\.AM$", "", str(s).upper().strip())


# ================================================================ 1) SEKTÖR
def rb_sektor() -> Dict[str, Any]:
    """sektor_ABD.csv taraması + düzeltilmiş türev csv (yalnız 'BILINMIYOR' -> boş). Döner: sayım, BILINMIYOR sembol kümesi, türev yol."""
    yol = RB_YOL["sektor"]
    if not os.path.exists(yol):
        raise RBHata(f"sektör dosyası yok: {yol}")
    T = pd.read_csv(yol)
    sut = RB_ESIK["sektor"]["sutun"]; yt = RB_ESIK["sektor"]["yer_tutucu"]
    if {"sembol", sut} - set(T.columns):
        raise RBHata(f"sektor_ABD.csv sütunu eksik: {({'sembol', sut} - set(T.columns))}")
    e = T[sut]; es = e.astype(str).str.strip(); eu = es.str.upper()
    tarama = {"nan": int(e.isna().sum()), "bos": int((e.notna() & es.eq("")).sum())}
    for ad in RB_ESIK["sektor"]["yer_tutucu_tarama"]:
        if ad:
            tarama[ad] = int((e.notna() & eu.eq(ad)).sum())
    benzer = sorted({v for v in es[e.notna()].unique() if re.search(r"BILIN|BİLİN|UNKNOWN|^N/?A$|^NONE$|^NULL$|^-+$|^\?+$", v.upper())})
    m = e.notna() & es.eq(yt)
    B = sorted({_rb_norm(s) for s in T.loc[m, "sembol"]})
    sek_bil = {k: int(v) for k, v in T.loc[m, "sektor"].astype(str).value_counts().items()} if "sektor" in T.columns else {}
    D = T.copy(); D.loc[m, sut] = np.nan
    hedef = _rb_yol("sektor_csv"); os.makedirs(os.path.dirname(hedef), exist_ok=True); D.to_csv(hedef, index=False)
    ornek = T.loc[m].head(5)[["sembol"] + [c for c in ("sektor", sut) if c in T.columns]].to_dict("records")
    return {"satir": int(len(T)), "tarama": tarama, "benzer_etiket": benzer, "bilinmiyor_satir": int(m.sum()), "bilinmiyor_sembol": B,
            "bilinmiyor_sektor_sutunu": sek_bil, "ornek": ornek, "turev": hedef, "etiket_sayisi_once": int(e.dropna().nunique()),
            "etiket_sayisi_sonra": int(D[sut].dropna().nunique())}


def rb_E(duzelt: bool, turev: Optional[str] = None) -> Dict[str, Any]:
    """D9_YENIDEN.D9_ESIK derin kopyası; duzelt=True ise yalnız ABD sektör kaynağı türev csv (aynı sütun)."""
    E = copy.deepcopy(D9.D9_ESIK)
    if duzelt:
        if not turev or not os.path.exists(turev):
            raise RBHata("düzeltilmiş türev sektör csv'si yok")
        E["sektor"]["ABD"] = [os.path.abspath(turev), RB_ESIK["sektor"]["sutun"]]
        E["rb"] = "ABD 'endustri' == 'BILINMIYOR' sektör üyeliği yok (RUZGAR_BILINMIYOR)"
    return E


# ================================================================ 2) SAYIM (getiri yok)
def _rb_panel_karsilastir(Vd: Dict[str, Any], sek_o: Dict[str, str], sek_f: Dict[str, str], B: set) -> Dict[str, Any]:
    """(b) iki sözlükle d9_ruzgar_panel; gerçek sektörlü (BILINMIYOR olmayan) hisse kolonlarında ruz / sepet / ruzgar / piy eşitliği."""
    P = D9.D9_PARAM
    Ro = D9.d9_ruzgar_panel(Vd, sek_o, P); Rf = D9.d9_ruzgar_panel(Vd, sek_f, P)
    S = Ro["sembol"]
    ger = np.array([str(s).upper() not in B for s in S]); bil = ~ger

    def esit(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        return (np.isnan(a) & np.isnan(b)) | (np.abs(a - b) < 1e-12)
    out = {"hisse_gercek_sektorlu_veya_sektorsuz": int(ger.sum()), "hisse_bilinmiyor": int(bil.sum()),
           "piy_esit": bool(np.array_equal(np.isnan(Ro["piy"]), np.isnan(Rf["piy"])) and np.allclose(np.nan_to_num(Ro["piy"]), np.nan_to_num(Rf["piy"]), atol=1e-12, rtol=0)),
           "ruz_degisen_hucre": int((~esit(Ro["ruz"][:, ger], Rf["ruz"][:, ger])).sum()),
           "sepet_degisen_hucre": int((~esit(Ro["sepet"][:, ger], Rf["sepet"][:, ger])).sum()),
           "ruzgar_bayrak_degisen_hucre": int((Ro["ruzgar"][:, ger] != Rf["ruzgar"][:, ger]).sum()),
           "bilinmiyor_ruz_sonrasi_sonlu_hucre": int(np.isfinite(Rf["ruz"][:, bil]).sum()),
           "bilinmiyor_ruz_oncesi_sonlu_hucre": int(np.isfinite(Ro["ruz"][:, bil]).sum()),
           "bilinmiyor_ruzgar_gunu_oncesi": int(Ro["ruzgar"][:, bil].sum())}
    a = Ro["tarih"].searchsorted(pd.Timestamp(D9.D9_ESIK["olay_bas"])); b = Ro["tarih"].searchsorted(pd.Timestamp(D9.D9_ESIK["olay_son"]), side="right")
    out["bilinmiyor_ruzgar_gunu_olan_hisse_olay_araligi"] = int(Ro["ruzgar"][a:b][:, bil].any(axis=0).sum())
    out["bilinmiyor_ruz_hesaplanan_hisse_olay_araligi"] = int(np.isfinite(Ro["ruz"][a:b][:, bil]).any(axis=0).sum())
    return out


def _rb_hucre_say(X: pd.DataFrame, PN: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, int], pd.DataFrame]:
    dt = OC._oc_donem(X.tarih, OC.OC_ESIK) if len(X) else np.array([])
    Y, dus = OC.oc_olay_hazirla(X[["sembol", "tarih", "pazar"]].reset_index(drop=True), PN, OC.OC_ESIK)
    h = {}
    for d in RB_ESIK["donem"]:
        y = Y[Y.donem == d]
        h[d] = {"durum_gunu": int((dt == d).sum()), "olay": int(len(y)), "hisse": int(y.sembol.nunique()),
                "ay": int(pd.to_datetime(y.giris).dt.to_period("M").nunique()) if len(y) else 0}
    return h, dus, Y


def rb_sayim() -> Dict[str, Any]:
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    D9.d9_param_denetle()
    SK = rb_sektor(); B = set(SK["bilinmiyor_sembol"])
    Eo, Ef = rb_E(False), rb_E(True, SK["turev"])
    Vd = SR.sr_veri("ABD"); V = Vd["V"]
    sek_o, sek_f = D9.d9_sektor("ABD", Eo), D9.d9_sektor("ABD", Ef)
    bil_V = sorted(s for s in V if str(s).upper() in B)
    sek_V = sum(1 for s in V if sek_o.get(str(s).upper()) is not None)
    vc_o = pd.Series([sek_o.get(str(s).upper()) for s in V]).dropna().value_counts()
    panel = _rb_panel_karsilastir(Vd, sek_o, sek_f, B)
    rblog.info("panel karşılaştırması bitti (%.0f sn)", time.time() - t0)
    Do = SR.sr_durum(Vd, "ABD", Eo); Df = SR.sr_durum(Vd, "ABD", Ef)
    PN = OC.oc_panel(Vd)
    Xo, Xf = D9.d9_satir(Do, "c"), D9.d9_satir(Df, "c")
    ho, duso, Yo = _rb_hucre_say(Xo, PN); hf, dusf, Yf = _rb_hucre_say(Xf, PN)
    yb = Yo[Yo.sembol.str.upper().isin(B)]
    hb = {d: {"olay": int((yb.donem == d).sum()), "hisse": int(yb[yb.donem == d].sembol.nunique())} for d in RB_ESIK["donem"]}
    # gerçek sektörlü durum satırları iki koşuda aynı mı (D9 | rüzgâr günleri, ruz / ruzgar değerleri)
    k = ["sembol", "tarih", "D9", "ruzgar"]
    a = Do[~Do.sembol.str.upper().isin(B)][k + ["ruz"]].reset_index(drop=True)
    b = Df[~Df.sembol.str.upper().isin(B)][k + ["ruz"]].reset_index(drop=True)
    durum_esit = bool(len(a) == len(b) and a[k].equals(b[k]) and np.allclose(a.ruz.fillna(-9e9), b.ruz.fillna(-9e9), atol=1e-12, rtol=0))
    kal_o = Yo[~Yo.sembol.str.upper().isin(B)][["sembol", "tarih", "giris", "donem"]].reset_index(drop=True)
    kal_f = Yf[["sembol", "tarih", "giris", "donem"]].reset_index(drop=True)
    out = {"surum": RB_SURUM, "zaman_utc": _rb_simdi(), "sektor": {k2: v for k2, v in SK.items() if k2 != "bilinmiyor_sembol"},
           "bilinmiyor_sembol_n": len(B),
           "evren": {"V_ABD_hisse_oc_veri": len(V), "bilinmiyor_V_icinde": len(bil_V), "bilinmiyor_pay_evren": len(bil_V) / len(V),
                     "sektorlu_V_once": int(sek_V), "bilinmiyor_pay_sektorlu": len(bil_V) / max(sek_V, 1),
                     "bilinmiyor_V_disinda": sorted(B - {str(s).upper() for s in V}),
                     "en_buyuk_sepetler_once": {k2: int(v) for k2, v in vc_o.head(5).items()}},
           "panel": panel, "durum_gercek_sektorlu_esit": durum_esit,
           "hucre_once": ho, "hucre_sonra": hf, "hucre_dusen": hb, "dusme_once": duso, "dusme_sonra": dusf,
           "durum_satir_c_once": int(len(Xo)), "durum_satir_c_sonra": int(len(Xf)),
           "kalan_olay_ayni": bool(kal_o.equals(kal_f)), "kalan_olay_n": [int(len(kal_o)), int(len(kal_f))],
           "sure_sn": round(time.time() - t0, 1)}
    return out


# ================================================================ 3) ÖN KAYIT
_RB_DESEN = {"esik": r"RB_ESIK_SHA:\s*`([0-9a-f]{64})`", "kod": r"RB_KOD_SHA:\s*`([0-9a-f]{64})`", "d9": r"D9_KOD_SHA:\s*`([0-9a-f]{64})`",
             "d9a": r"D9A_KOD_SHA:\s*`([0-9a-f]{64})`", "sr": r"SR_KOD_SHA:\s*`([0-9a-f]{64})`", "oc": r"OC_KOD_SHA:\s*`([0-9a-f]{64})`",
             "sektor": r"SEKTOR_ABD_SHA:\s*`([0-9a-f]{64})`", "vabd": r"V_ABD_SHA:\s*`([0-9a-f]{64})`"}


def rb_sha_simdi() -> Dict[str, str]:
    return {"esik": rb_sha(RB_ESIK), "kod": _rb_sha_dosya(RB_YOL["kod"]), "d9": _rb_sha_dosya(RB_YOL["d9_kod"]), "d9a": _rb_sha_dosya(RB_YOL["d9a_kod"]),
            "sr": _rb_sha_dosya(RB_YOL["sr_kod"]), "oc": _rb_sha_dosya(RB_YOL["oc_kod"]), "sektor": _rb_sha_dosya(RB_YOL["sektor"]),
            "vabd": _rb_sha_dosya(os.path.join(RB_YOL["veri"], "V_ABD.pkl"))}


def rb_kontrol_tablosu() -> str:
    import IZ_KARNE as IK
    s = ["## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)", "",
         "| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |", "|---|---|---|---|"]
    for k in IK.IK_KONTROL:
        y, kn = RB_KONTROL.get(k["kod"], ("", ""))
        s.append(f"| {k['kod']} | {k.get('ad', '')} | {y} | {kn.replace('|', '/')} |")
    return "\n".join(s)


def _y(x: Any, n: int = 2) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    return "-" if not np.isfinite(x) else f"{100 * x:+.{n}f}".replace(".", ",")


def _p(x: Any, n: int = 1) -> str:
    try:
        return f"%{100 * float(x):.{n}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "-"


def rb_onkayit_metni(say: Dict[str, Any], sha: Dict[str, str]) -> str:
    S = say["sektor"]; Ev = say["evren"]; Pn = say["panel"]; K = RB_ESIK["karar"]
    s = ["# RUZGAR_BILINMIYOR — ÖN KAYIT (hata düzeltme yeniden hesabı, 3 Aralık 2026)", "", RB_SURUM, "",
         f"- RB_ESIK_SHA: `{sha['esik']}`", f"- RB_KOD_SHA: `{sha['kod']}`", f"- D9_KOD_SHA: `{sha['d9']}`", f"- D9A_KOD_SHA: `{sha['d9a']}`",
         f"- SR_KOD_SHA: `{sha['sr']}`", f"- OC_KOD_SHA: `{sha['oc']}`", f"- SEKTOR_ABD_SHA: `{sha['sektor']}`", f"- V_ABD_SHA: `{sha['vabd']}`",
         f"- ZAMAN (UTC): `{_rb_simdi()}`", "",
         "Bu dosya getiri OKUNMADAN yazıldı (yalnız sektör / olay / hisse / ay sayımı). KÖR DEĞİL: Ç181c sonucu (d9_yeniden_sonuc.json 'ana.c') "
         "biliniyor; bu bir HATA DÜZELTMESİdir (CLAUDE.md 2 Ara: hata kaç kez gerekirse düzeltilir). `kos` bu dosya ve kod git'e işlenmemişse, "
         "sha'lardan biri tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.", "",
         "## 1. Hata ve tek değişiklik", "",
         f"- HATA (adı konmuş): sektor_ABD.csv '{RB_ESIK['sektor']['sutun']}' sütununda '{RB_ESIK['sektor']['yer_tutucu']}' yazan "
         f"{S['bilinmiyor_satir']} satır, D9_YENIDEN.d9_sektor tarafından gerçek bir alt sektör gibi okunuyor; bu hisseler tek bir sepet oluşturuyor "
         "ve o sepetin 'rüzgârı' c kolu olayı üretiyor. Yer tutucu etiket bir sektör değildir.",
         f"- DÜZELTME: {RB_ESIK['sektor']['duzeltme']}. Bu hisseler sepet oluşturmaz; rüzgâr değerleri NaN ('bilinmiyor'); c kolu olayı üretmezler. "
         "Evrende kalırlar: piyasa ortancası (d9_ruzgar_panel 'piy', bütün taze hisseler) ve eşli fark eş havuzu (oc_esli: aynı gün, aynı hücre, "
         "hisse hariç; olaylardan bağımsız) AYNEN.",
         "- Başka hiçbir şey değişmez: D9_PARAM " + json.dumps(RB_ESIK["param"], ensure_ascii=False) + "; cetvel ORTAK_CETVEL r60 eşli fark; "
         "dönemler 2016-22 / 2023 / 2024-26; fon krizi kesiği 2026-08-31.", "",
         "## 2. İki koşu", "",
         "- (i) OLDUĞU GİBİ: sr_avr.py ABD sağlama yolu (sr_veri -> D9_AVR.d9a_durum -> d9_satir 'c' -> OC.oc_olc), sektör sözlüğü D9_ESIK aynen. "
         "Kayıtlı hücreleri (d9_yeniden_sonuc.json 'ana.c' ABD) n, ortalama fark, %95 alt / üst ile 1e-9 toleransla BİREBİR vermeli: ABD 2016-22 n 7.933 "
         "-0,39 [-1,80; +0,81]; 2023 n 2.001 +2,84 [-0,29; +5,72]; 2024-26 n 5.873 +3,58 [+1,90; +5,45]. Vermezse koşu DURUR, (ii) koşulmaz.",
         "- (ii) DÜZELTİLMİŞ: aynı yol; yalnız E['sektor']['ABD'] = [türev csv (BILINMIYOR -> boş), 'endustri'] (D9_ESIK derin kopyası).", "",
         "## 3. Çıktı", "",
         "- Hücre başına (her iki koşu): n, ortalama eşli fark, ay kümeli bootstrap %95 [alt; üst], ortanca.",
         "- Satır düzeyinde ay kümeli bootstrapla birleşikler (sr_avr.sr_birlesik = OC.oc_hucre algoritması): 2023 + 2024-26 ve üç hücre.",
         f"- Anlamlı ters hücre: {K['ters']}. Dönem farkı z: {RB_ESIK['bilgi']['z']}.",
         f"- {RB_ESIK['bilgi']['dusen']}.", f"- {RB_ESIK['bilgi']['ruzgar_degisen']}.",
         f"- Geleceğe bakma: düzeltilmiş (c) olaylarından {RB_ESIK['gelecek_denetimi_n']} rastgele (tohum {RB_ESIK['gelecek_tohum']}) D9_AVR.d9a_gelecek_denetimi.",
         "- Öz denetim: düzeltilmiş 2023 ve 2024-26 hücreleri satır dosyasından ayrı kodla (n, ortalama fark).", "",
         "## 4. KARAR ETİKETİ (mekanik; CLAUDE.md 'KARAR KURALI DEĞİŞTİ')", "",
         f"- {K['kural']}.", f"- {K['ADAY']}.", f"- {K['TUTMADI']}.", f"- {K['OLCULEMEDI']}.",
         "- Etiket iki koşu için de yazılır; karar (ii) DÜZELTİLMİŞ koşunun etiketidir. ADAY İZ değildir (ileri test + kasa kuralı).", "",
         "## 5. SAYIM (getiri yok)", "",
         f"- sektor_ABD.csv {S['satir']} satır; '{RB_ESIK['sektor']['sutun']}' NaN {S['tarama']['nan']}, boş {S['tarama']['bos']}; yer tutucu taraması: "
         + "; ".join(f"{k} {v}" for k, v in S["tarama"].items() if k not in ("nan", "bos")) + f". Yer tutucuya benzeyen etiketler: {S['benzer_etiket']}. "
         "Yalnız 'BILINMIYOR' düzeltilir ('Other ...' ile başlayan etiketler Yahoo'nun gerçek endüstri adlarıdır, yer tutucu değildir).",
         f"- BILINMIYOR: {S['bilinmiyor_satir']} satır ({say['bilinmiyor_sembol_n']} tekil sembol); bu satırların 'sektor' sütunu: {S['bilinmiyor_sektor_sutunu']}. "
         f"Etiket sayısı {S['etiket_sayisi_once']} -> {S['etiket_sayisi_sonra']}.",
         "- Örnek satırlar (elle bakış): " + "; ".join(", ".join(str(v) for v in r.values()) for r in S["ornek"]) + ".",
         f"- Evren (OC.oc_veri ABD, V_ABD + k34): {Ev['V_ABD_hisse_oc_veri']} hisse; BILINMIYOR hisselerinden evrende olan {Ev['bilinmiyor_V_icinde']} "
         f"(evrenin {_p(Ev['bilinmiyor_pay_evren'])}); düzeltme öncesi sektörlü hisse {Ev['sektorlu_V_once']}, BILINMIYOR bunların {_p(Ev['bilinmiyor_pay_sektorlu'])}. "
         f"Evrende olmayan BILINMIYOR sembolleri: {len(Ev['bilinmiyor_V_disinda'])}. Düzeltme öncesi en büyük sepetler: {Ev['en_buyuk_sepetler_once']}.",
         f"- Rüzgâr paneli (b): gerçek sektörlü / sektörsüz hisse kolonlarında ruz değişen hücre {Pn['ruz_degisen_hucre']}, sepet {Pn['sepet_degisen_hucre']}, "
         f"rüzgâr bayrağı {Pn['ruzgar_bayrak_degisen_hucre']}; piyasa ortancası aynı: {Pn['piy_esit']}. BILINMIYOR kolonlarında sonlu ruz hücresi "
         f"önce {Pn['bilinmiyor_ruz_oncesi_sonlu_hucre']}, sonra {Pn['bilinmiyor_ruz_sonrasi_sonlu_hucre']}; olay aralığında rüzgâr günü olan BILINMIYOR hissesi "
         f"{Pn['bilinmiyor_ruzgar_gunu_olan_hisse_olay_araligi']}. Gerçek sektörlü durum satırları iki koşuda aynı: {say['durum_gercek_sektorlu_esit']}.",
         "", "| Hücre | (i) durum günü | (i) olay | (i) hisse | (ii) durum günü | (ii) olay | (ii) hisse | düşen olay (BILINMIYOR) | düşen hisse |",
         "|---|---|---|---|---|---|---|---|---|"]
    for d in RB_ESIK["donem"]:
        o, f, b = say["hucre_once"][d], say["hucre_sonra"][d], say["hucre_dusen"][d]
        s.append(f"| ABD {d} | {o['durum_gunu']} | {o['olay']} | {o['hisse']} | {f['durum_gunu']} | {f['olay']} | {f['hisse']} | {b['olay']} | {b['hisse']} |")
    s += ["", f"(c) durum satırı {say['durum_satir_c_once']} -> {say['durum_satir_c_sonra']}. Kalan olaylar (BILINMIYOR dışı) iki koşuda aynı "
          f"(sembol, sinyal, giriş, dönem): {say['kalan_olay_ayni']} (n {say['kalan_olay_n']}).",
          f"Not: 'olay' sütunu cetvel hazırlığı sonrası (girişe göre) sayıdır; r60 ölçülemeyen / eşi az olaylar kos'ta düşer, bu yüzden (i) olay "
          "sayısı kayıtlı n'den büyük olabilir.", "",
          f"Cetvel düşme sayımı (i): `{json.dumps(say['dusme_once'], ensure_ascii=False)}`", "",
          f"Cetvel düşme sayımı (ii): `{json.dumps(say['dusme_sonra'], ensure_ascii=False)}`", "",
          rb_kontrol_tablosu(), ""]
    return "\n".join(s)


def rb_say() -> str:
    yol = _rb_yol("onkayit")
    if os.path.exists(yol) and _rb_git(yol, sessiz=True):
        raise RBHata(f"ön kayıt git'e işlenmiş ({yol}); üzerine yazılmaz")
    if os.path.exists(_rb_yol("sonuc")):
        raise RBHata("sonuç json'u zaten var; ön kayıt yeniden yazılmaz")
    say = rb_sayim()
    metin = rb_onkayit_metni(say, rb_sha_simdi())
    if _RB_EPOSTA.search(metin):
        raise RBHata("ön kayıtta e-posta biçimli parça var")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)
    with open(_rb_yol("sayim"), "w", encoding="utf-8") as f:
        json.dump(say, f, ensure_ascii=False, indent=1, default=str)
    rblog.info("ön kayıt yazıldı: %s (%.0f sn)", yol, say["sure_sn"])
    return yol


# ================================================================ 4) KAPI
def _rb_git(yol: str, sessiz: bool = False) -> Optional[Dict[str, str]]:
    try:
        return OC._oc_git_islenmis(yol)
    except OC.OCHata as ex:
        if sessiz:
            return None
        raise RBHata(str(ex))


def rb_kapi() -> Dict[str, Any]:
    yol = _rb_yol("onkayit")
    if not os.path.exists(yol):
        raise RBHata(f"ön kayıt yok: {yol} (önce `say`)")
    import IZ_KARNE as IK
    try:
        kk = IK.ik_kontrol_kapisi(yol)
    except RuntimeError as ex:
        raise RBHata(str(ex))
    metin = open(yol, encoding="utf-8").read(); simdi = rb_sha_simdi(); b = {}
    for ad, desen in _RB_DESEN.items():
        m = re.search(desen, metin)
        if not m:
            raise RBHata(f"ön kayıt bozuk: '{ad}' sha satırı yok")
        b[ad] = m.group(1)
        if b[ad] != simdi[ad]:
            raise RBHata(f"{ad} sha tutmuyor (ön kayıt {b[ad][:12]}…, şimdi {simdi[ad][:12]}…): koşu DURDU")
    return {"yol": yol, "kontrol": kk["gecti"], "sha": b, "git_onkayit": _rb_git(yol), "git_kod": _rb_git(RB_YOL["kod"])}


# ================================================================ 5) ÖLÇÜM YARDIMCILARI
def rb_saglama(S: Dict[str, Any]) -> Dict[str, Any]:
    J = json.load(open(RB_YOL["d9_sonuc"], encoding="utf-8"))
    ref = {h["donem"]: h for h in J["ana"]["c"]["hucre"] if h["pazar"] == "ABD"}
    tol = RB_ESIK["saglama"]["tolerans"]; tab = []
    for r in S["hucre"].to_dict("records"):
        f = ref.get(r["donem"], {})
        ok = bool(f) and int(r["n"]) == f.get("n") and all(abs(r[k] - f[k]) < tol for k in ("ort_fark", "alt95", "ust95"))
        tab.append({"donem": r["donem"], "n": int(r["n"]), "n_ref": f.get("n"), "fark": r["ort_fark"], "fark_ref": f.get("ort_fark"),
                    "alt95": r["alt95"], "alt_ref": f.get("alt95"), "ust95": r["ust95"], "ust_ref": f.get("ust95"), "birebir": ok})
    return {"tablo": tab, "hepsi_birebir": len(tab) == 3 and all(t["birebir"] for t in tab),
            "sayim_birebir": S["sayim"].get("ABD") == J["ana"]["c"]["sayim"].get("ABD")}


def rb_hucreler(S: Dict[str, Any]) -> List[Dict[str, Any]]:
    k = ("donem", "n", "ort_fark", "medyan_fark", "alt95", "ust95", "ay", "sira", "ort_r60", "ort_esli")
    return [{x: h.get(x) for x in k} for h in json.loads(S["hucre"].to_json(orient="records", force_ascii=False))]


def rb_karar(B3: Dict[str, Any], hucre: List[Dict[str, Any]], z: Dict[str, Any]) -> Dict[str, Any]:
    K = RB_ESIK["karar"]
    ters = [c["donem"] for c in hucre if (c.get("n") or 0) >= K["n_min"] and c.get("ust95") is not None and c["ust95"] < 0]
    if B3.get("n", 0) < K["n_min"]:
        e = "ÖLÇÜLEMEDİ"
    elif B3["alt95"] > 0 and not ters:
        e = "DÖNEMSEL ADAY" if (z.get("z") is not None and z["z"] >= K["z_esik"]) else "ADAY"
    elif B3["ust95"] < K["ust_esik"]:
        e = "TUTMADI"
    else:
        e = "ÖLÇÜLEMEDİ"
    return {"etiket": e, "ters_hucre": ters, "birlesik_alt": B3.get("alt95"), "birlesik_ust": B3.get("ust95"), "z": z.get("z")}


def rb_olc(Vd: Dict[str, Any], PN: Dict[str, Any], E: Dict[str, Any]) -> Tuple[Dict[str, Any], pd.DataFrame, pd.DataFrame]:
    D = SR.sr_durum(Vd, "ABD", E); X = D9.d9_satir(D, RB_ESIK["satir"])
    S = OC.oc_olc(X[["sembol", "tarih", "pazar"]].reset_index(drop=True), {"ABD": PN})
    return S, X, S["_olay_esler"]


def rb_ozet(S: Dict[str, Any], Ol: pd.DataFrame) -> Dict[str, Any]:
    h = rb_hucreler(S); z = SR.sr_z(h)
    B2 = SR.sr_birlesik(Ol[Ol.donem.isin(["2023", "2024-26"])]); B3 = SR.sr_birlesik(Ol)
    return {"hucre": h, "birlesik_2023_26": B2, "birlesik_uc": B3, "z": z, "karar": rb_karar(B3, h, z), "sayim": S["sayim"].get("ABD")}


def rb_oz_hucre(satir_yol: str) -> List[Dict[str, Any]]:
    """Satır dosyasından düzeltilmiş 2023 ve 2024-26: n ve ortalama (r60 - esli_r60), ayrı kod."""
    R = pd.read_pickle(satir_yol); R = R[R.kosu == "ii"]; out = []
    for d in ("2023", "2024-26"):
        f = (R.loc[R.donem == d, "r60"] - R.loc[R.donem == d, "esli_r60"]).dropna()
        out.append({"donem": d, "n": int(len(f)), "fark": float(f.mean()) if len(f) else None})
    return out


# ================================================================ 6) KOŞU
def rb_kos() -> Dict[str, Any]:
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    if os.path.exists(_rb_yol("sonuc")):
        raise RBHata(f"çıktı zaten var: {_rb_yol('sonuc')} (kos bir kez çalışır)")
    kapi = rb_kapi(); kos_zaman = _rb_simdi()
    rblog.info("kapı geçti (kontrol %s; ön kayıt commit %s)", kapi["kontrol"], kapi["git_onkayit"])
    D9.d9_param_denetle()
    SK = rb_sektor(); B = set(SK["bilinmiyor_sembol"])
    Vd = SR.sr_veri("ABD"); PN = OC.oc_panel(Vd)
    # (i) OLDUĞU GİBİ
    So, Xo, Olo = rb_olc(Vd, PN, rb_E(False))
    sag = rb_saglama(So)
    rblog.info("sağlama: birebir=%s sayım=%s", sag["hepsi_birebir"], sag["sayim_birebir"])
    if not sag["hepsi_birebir"]:
        raise RBHata("koşu (i) kayıtlı hücreleri birebir vermedi: DUR. " + json.dumps(sag["tablo"], ensure_ascii=False, default=str))
    # (ii) DÜZELTİLMİŞ
    Ef = rb_E(True, SK["turev"]); Sf, Xf, Olf = rb_olc(Vd, PN, Ef)
    den = D9A.d9a_gelecek_denetimi(Vd, Xf, D9.d9_sektor("ABD", Ef), RB_ESIK["gelecek_denetimi_n"], RB_ESIK["gelecek_tohum"])
    rblog.info("geleceğe bakma denetimi: %d olay TUTTU", den)
    Oo, Of = rb_ozet(So, Olo), rb_ozet(Sf, Olf)
    # (a) düşen olaylar
    Ob = Olo.dropna(subset=["fark"]); bm = Ob.sembol.str.upper().isin(B)
    dus = {"hucre": [], "toplam": SR.sr_birlesik(Ob[bm]), "hisse": int(Ob[bm].sembol.nunique())}
    for d in RB_ESIK["donem"]:
        x = Ob[bm & (Ob.donem == d)]
        dus["hucre"].append(dict(donem=d, hisse=int(x.sembol.nunique()), **SR.sr_birlesik(x)))
    # (b) kalan olaylar iki koşuda aynı mı; gerçek sektörlü durum satırlarında rüzgâr aynı mı
    k = ["sembol", "tarih", "giris", "donem"]
    a = Olo[~Olo.sembol.str.upper().isin(B)].sort_values(["sembol", "tarih"]).reset_index(drop=True)
    b = Olf.sort_values(["sembol", "tarih"]).reset_index(drop=True)
    kal = {"n_i_kalan": int(len(a)), "n_ii": int(len(b)), "anahtar_ayni": bool(len(a) == len(b) and a[k].equals(b[k]))}
    if kal["anahtar_ayni"]:
        fa, fb = a.fark.to_numpy(float), b.fark.to_numpy(float)
        kal["fark_degisen"] = int((~((np.isnan(fa) & np.isnan(fb)) | (np.abs(fa - fb) < 1e-12))).sum())
    ka = Xo[~Xo.sembol.str.upper().isin(B)][["sembol", "tarih", "ruz", "ruzgar"]].reset_index(drop=True)
    kb = Xf[["sembol", "tarih", "ruz", "ruzgar"]].reset_index(drop=True)
    kal["c_durum_gercek_sektorlu_ayni"] = bool(len(ka) == len(kb) and ka[["sembol", "tarih", "ruzgar"]].equals(kb[["sembol", "tarih", "ruzgar"]])
                                                and np.allclose(ka.ruz.to_numpy(float), kb.ruz.to_numpy(float), atol=1e-12, rtol=0))
    kal["c_durum_n"] = [int(len(Xo)), int(len(ka)), int(len(Xf))]
    # satır dosyası
    os.makedirs(RB_YOL["satir"], exist_ok=True)
    sat = pd.concat([Olo.drop(columns=["_esler"], errors="ignore").assign(kosu="i"), Olf.drop(columns=["_esler"], errors="ignore").assign(kosu="ii")],
                    ignore_index=True)
    sat["bilinmiyor"] = sat.sembol.str.upper().isin(B)
    satir_yol = _rb_yol("satir"); sat.to_pickle(satir_yol)
    oz = rb_oz_hucre(satir_yol)
    oz_esit = all(o["n"] == next(h["n"] for h in Of["hucre"] if h["donem"] == o["donem"])
                  and abs(o["fark"] - next(h["ort_fark"] for h in Of["hucre"] if h["donem"] == o["donem"])) < 1e-9 for o in oz)
    sonuc = {"surum": RB_SURUM, "kapi": kapi, "kos_zaman_utc": kos_zaman, "esik_sha": rb_sha(RB_ESIK),
             "sektor": {k2: v for k2, v in SK.items() if k2 != "bilinmiyor_sembol"}, "bilinmiyor_sembol_n": len(B),
             "saglama": sag, "i_oldugu_gibi": Oo, "ii_duzeltilmis": Of, "dusen": dus, "kalan": kal, "gelecek_denetimi": den,
             "oz_denetim": {"hucre": oz, "esit": bool(oz_esit)}, "karar": Of["karar"]["etiket"], "karar_i": Oo["karar"]["etiket"],
             "satir": satir_yol, "sure_sn": round(time.time() - t0, 1)}
    with open(_rb_yol("sonuc"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    rapor = rb_rapor(sonuc)
    rblog.info("koşu tamam: KARAR %s (i: %s) (%.0f sn)", sonuc["karar"], sonuc["karar_i"], time.time() - t0)
    return {"sonuc": sonuc, "rapor": rapor}


# ================================================================ 7) RAPOR
def rb_rapor(J: Dict[str, Any]) -> str:
    def hs(h: Dict[str, Any], kos: str) -> str:
        return (f"| {kos} | ABD {h['donem']} | {h['n']} | {_y(h['ort_fark'])} | [{_y(h['alt95'])}; {_y(h['ust95'])}] | {_y(h['medyan_fark'])} | "
                f"{h.get('ay', '-')} |")

    def bs(ad: str, B: Dict[str, Any]) -> str:
        return (f"| {ad} | {B.get('n')} | {_y(B.get('fark'))} | [{_y(B.get('alt95'))}; {_y(B.get('ust95'))}] | {_y(B.get('medyan'))} | "
                f"[{_y(B.get('alt_analitik'))}; {_y(B.get('ust_analitik'))}] |")
    Oo, Of, Sg, Du, Ka = J["i_oldugu_gibi"], J["ii_duzeltilmis"], J["saglama"], J["dusen"], J["kalan"]
    s = ["# RUZGAR_BILINMIYOR — RAPOR (Ç181c sektör rüzgârı ABD; 'BILINMIYOR' yer tutucu etiketi düzeltildi)", "",
         f"Koşu {J['kos_zaman_utc']}; ön kayıt commit {J['kapi']['git_onkayit']}; süre {J['sure_sn']} sn. Geleceğe bakma denetimi "
         f"{J['gelecek_denetimi']} olay TUTTU. Kör değil (Ç181c sonucu biliniyordu); hata düzeltmesi.", "",
         f"## KARAR (düzeltilmiş): **{J['karar']}**", "",
         f"- Üç hücre birleşik: n {Of['birlesik_uc']['n']}, {_y(Of['birlesik_uc']['fark'])} puan [{_y(Of['birlesik_uc']['alt95'])}; "
         f"{_y(Of['birlesik_uc']['ust95'])}]; anlamlı ters hücre: {Of['karar']['ters_hucre'] or 'yok'}; dönem farkı z "
         f"{('%.2f' % Of['z']['z']) if Of['z'].get('z') is not None else '-'} ({Of['z'].get('yuksek', '-')} en yüksek, {Of['z'].get('dusuk', '-')} en düşük).",
         f"- Aynı kural olduğu gibi koşuya (i): **{J['karar_i']}** (üç hücre n {Oo['birlesik_uc']['n']}, {_y(Oo['birlesik_uc']['fark'])} "
         f"[{_y(Oo['birlesik_uc']['alt95'])}; {_y(Oo['birlesik_uc']['ust95'])}]; z {('%.2f' % Oo['z']['z']) if Oo['z'].get('z') is not None else '-'}).",
         "- ADAY İZ değildir: ileri test (yeni veride aynı kural) ve kasa kuralı gerekir.", "",
         "## Sağlama (i) — kayıtlı d9_yeniden_sonuc.json 'ana.c' ABD", "",
         "| Hücre | n / kayıt | fark / kayıt | alt95 / kayıt | üst95 / kayıt | birebir |", "|---|---|---|---|---|---|"]
    for t in Sg["tablo"]:
        s.append(f"| ABD {t['donem']} | {t['n']} / {t['n_ref']} | {_y(t['fark'])} / {_y(t['fark_ref'])} | {_y(t['alt95'])} / {_y(t['alt_ref'])} | "
                 f"{_y(t['ust95'])} / {_y(t['ust_ref'])} | {'EVET' if t['birebir'] else 'HAYIR'} |")
    s += ["", f"Üç hücre birebir: **{'EVET' if Sg['hepsi_birebir'] else 'HAYIR'}**; cetvel düşme sayımı birebir: {'EVET' if Sg['sayim_birebir'] else 'HAYIR'}.", "",
          "## Hücreler (eşli fark r60, puan; ay kümeli bootstrap %95)", "",
          "| Koşu | Hücre | n | ort fark | %95 GA | ortanca | ay |", "|---|---|---|---|---|---|---|"]
    for h in Oo["hucre"]:
        s.append(hs(h, "(i) olduğu gibi"))
    for h in Of["hucre"]:
        s.append(hs(h, "(ii) düzeltilmiş"))
    s += ["", "## Birleşikler (satır düzeyinde ay kümeli bootstrap)", "",
          "| Birleşik | n | fark | %95 GA (bootstrap) | ortanca | %95 GA (analitik küme se, bilgi) |", "|---|---|---|---|---|---|",
          bs("(i) 2023 + 2024-26", Oo["birlesik_2023_26"]), bs("(i) üç hücre", Oo["birlesik_uc"]),
          bs("(ii) 2023 + 2024-26", Of["birlesik_2023_26"]), bs("(ii) üç hücre", Of["birlesik_uc"]), "",
          "## (a) Düşen olaylar (koşu (i)'de BILINMIYOR hisselerinden gelenler)", "",
          "| Hücre | olay n | hisse | fark | %95 GA | ortanca |", "|---|---|---|---|---|---|"]
    for h in Du["hucre"]:
        s.append(f"| ABD {h['donem']} | {h.get('n', 0)} | {h['hisse']} | {_y(h.get('fark'))} | [{_y(h.get('alt95'))}; {_y(h.get('ust95'))}] | {_y(h.get('medyan'))} |")
    T = Du["toplam"]
    s.append(f"| toplam | {T.get('n', 0)} | {Du['hisse']} | {_y(T.get('fark'))} | [{_y(T.get('alt95'))}; {_y(T.get('ust95'))}] | {_y(T.get('medyan'))} |")
    s += ["", "## (b) Gerçek sektörlü olaylarda rüzgâr değişti mi", "",
          f"- Koşu (i) BILINMIYOR dışı olay {Ka['n_i_kalan']}, koşu (ii) olay {Ka['n_ii']}; anahtarlar (sembol, sinyal, giriş, dönem) aynı: "
          f"{Ka['anahtar_ayni']}; eşli farkı değişen olay: {Ka.get('fark_degisen', '-')}.",
          f"- (c) durum satırları (gerçek sektörlü / sektörsüz hisseler) iki koşuda ruz ve rüzgâr bayrağı dahil aynı: {Ka['c_durum_gercek_sektorlu_ayni']} "
          f"(n (i) {Ka['c_durum_n'][0]}, bunun BILINMIYOR dışı {Ka['c_durum_n'][1]}, (ii) {Ka['c_durum_n'][2]}).", "",
          "## Öz denetim (ayrı kod, satır dosyasından)", "", "| Hücre | n | ort fark |", "|---|---|---|"]
    for o in J["oz_denetim"]["hucre"]:
        s.append(f"| (ii) ABD {o['donem']} | {o['n']} | {_y(o['fark'], 3)} |")
    S = J["sektor"]
    s += ["", f"Hücre tablosuyla birebir: {'EVET' if J['oz_denetim']['esit'] else 'HAYIR'}.", "",
          "## Sektör etiketi taraması", "",
          f"- sektor_ABD.csv {S['satir']} satır; 'endustri' NaN {S['tarama']['nan']}, boş {S['tarama']['bos']}; BILINMIYOR {S['bilinmiyor_satir']}; "
          f"öteki yer tutucu adları: {', '.join(f'{k} {v}' for k, v in S['tarama'].items() if k not in ('nan', 'bos', 'BILINMIYOR')) }. "
          f"Benzer etiket: {S['benzer_etiket']}.", "",
          "## KONTROL LİSTESİ", "", "Ön kayıttaki tablo (RUZGAR_BILINMIYOR_ON_KAYIT.md) kapıdan geçti: " + str(J["kapi"]["kontrol"]) + ".", "",
          "## HATA", "",
          "- H1 (bu işin konusu): sektor_ABD.csv 'endustri' = 'BILINMIYOR' yer tutucu etiketi D9_YENIDEN.d9_sektor tarafından gerçek alt sektör gibi "
          "okundu; BILINMIYOR hisseleri tek bir sepet oluşturdu ve Ç181c (c) kolu olayı üretti (koşu (i)'deki düşen olaylar yukarıda). Tür: veri / "
          "ayrıştırma. Aynı hata sektor_ABD.csv 'endustri' kullanan öteki ölçümlerde (D9_YENIDEN a / b kolları değil: onlar D9'a bağlı; ama rüzgâr "
          "bayrağı kullanan her iş, ör. guclu_havuz sektör rüzgârı) de olabilir; ana model denetlemeli.", "",
          "## Sınırlar", "",
          "- Sektör listesi bugünkü; evren V_ABD + k34_yahoo (bugün işlem görenler, batan yok: getiriler yukarı yanlı); sektör momentumu eşlenmez (Moskowitz-Grinblatt 1999).",
          "- Kör değil: Ç181c sonucu biliniyordu; düzeltme adı konmuş bir veri hatasıdır, eşik / tanım oynanmadı.", ""]
    metin = "\n".join(s)
    if _RB_EPOSTA.search(metin):
        raise RBHata("raporda e-posta biçimli parça var")
    with open(_rb_yol("rapor"), "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ================================================================ 8) ÇAKIŞMA KAPISI
def _cakisma_kontrol_rb(_once=_CK_ONCE_RB, _dosya="ruzgar_bilinmiyor.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    atla = ("_CK_ONCE_RB", "_cakisma_kontrol_rb", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "warnings", "copy", "_dt", "OC", "D9", "D9A", "SR",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_y", "_p", "_p_")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_rb()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=RB_SURUM)
    ap.add_argument("komut", choices=["say", "kos"])
    a = ap.parse_args()
    try:
        if a.komut == "say":
            print(rb_say())
        else:
            R_ = rb_kos()
            print(R_["rapor"].split("## Öz denetim")[0])
    except (RBHata, OC.OCHata, D9.D9Hata, D9A.D9AHata) as ex:
        rblog.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        rblog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
