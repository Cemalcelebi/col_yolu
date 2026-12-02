"""SR_AVR — KASA AÇILIŞI (2 Aralık 2026) hipotezi: sektör rüzgârı Avrupa'da da var mı.

Ana ön kayıt: arastirma_cikti/kasa/KASA_ACILIS_20261202_ON_KAYIT.md (commit 006761f), madde 'KASA_HIPOTEZ: SR_AVR' (AYNEN uygulanır).
Tanım: D9_YENIDEN 'yalnız sektör rüzgârı' kolu (c) = RÜZGÂR VE D9 DEĞİL; parametreler D9_YENIDEN.D9_PARAM (değişmez).
Ölçü: ORTAK_CETVEL.oc_olc (FI_OLCUT r60 eşli fark: aynı giriş günü, 60 gün momentum beşliği x 20 gün likidite üçlüsü; ay kümeli bootstrap).
TEK fark (ABD koşusuna göre): sektör kaynağı = islenmis-veri avr/evren_avr_ham.csv 'sektor' sütunu (tek düzey; ABD 'endustri').
Kod yeniden kullanımı (kopya yok): D9_AVR.d9a_durum (D9_YENIDEN.d9_durum + kısa hisse düzeltmesi), D9_AVR.d9a_gelecek_denetimi,
D9_YENIDEN.d9_satir / d9_ruzgar_panel / D9_ESIK, ORTAK_CETVEL.oc_veri / oc_panel / oc_olay_hazirla / oc_olc / oc_hucre / oc_kapi.
Sektör sözlüğü D9_YENIDEN'in kendi okuma yolundan (d9_sektor) verilir: ESIK'in DERİN KOPYASINDA E['sektor']['AVR'] = [türev csv, 'sektor']
(türev csv = evren_avr_ham.csv 'kod' -> 'sembol' adı; içerik aynı; satır klasöründe, repoya girmez). D9_YENIDEN / D9_AVR değişmez.

Komutlar:
  python arastirma_cikti/kasa_acilis/sr_avr.py say [--saglama-yeniden]
        AVR sayımı (getiri yok) + ABD sağlaması (d9_yeniden_sonuc.json 'ana.c' yeniden üretimi) + alt ön kayıt SR_AVR_ON_KAYIT.md
  python arastirma_cikti/kasa_acilis/sr_avr.py kos [--sahte] [--git-yok]
        ölçüm. Başta IZ_KARNE.ik_kontrol_kapisi + OC.oc_kapi + ön kayıt sha satırları; --sahte: sonuç sütunları (R, Op, Hi, Lo)
        hisseler arasında karıştırılmış panel, çıktı scratchpad'e, sayı basılmaz (kod yolu sınaması).
Satır verisi: /root/.kasa/ham/kasa_acilis/ (repoya girmez).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_SR = {k: id(v) for k, v in globals().items()}

import copy  # noqa: E402
import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_SR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if KOK_SR not in sys.path:
    sys.path.insert(0, KOK_SR)

import ORTAK_CETVEL as OC  # noqa: E402
import D9_YENIDEN as D9  # noqa: E402
import D9_AVR as D9A  # noqa: E402

srlog = logging.getLogger("col.sr_avr")
if not srlog.handlers:
    _sr_h = logging.StreamHandler(sys.stderr)
    _sr_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s sr_avr: %(message)s", "%H:%M:%S"))
    srlog.addHandler(_sr_h)
    srlog.setLevel(logging.INFO)
    srlog.propagate = False

SR_SURUM = "SR_AVR v1.0 (2026-12-02): kasa açılışı, sektör rüzgârı (D9_YENIDEN c kolu) Avrupa'da; ORTAK CETVEL v1.0"
SR_YOL = {"cikti": os.path.join(KOK_SR, "arastirma_cikti", "kasa_acilis"), "satir": os.environ.get("SR_SATIR", "/root/.kasa/ham/kasa_acilis"),
          "ham_sektor": os.environ.get("SR_HAM_SEKTOR", "/tmp/iv/avr/evren_avr_ham.csv"),
          "ana_onkayit": os.path.join(KOK_SR, "arastirma_cikti", "kasa", "KASA_ACILIS_20261202_ON_KAYIT.md"),
          "d9_sonuc": os.path.join(KOK_SR, "arastirma_cikti", "d9_yeniden", "d9_yeniden_sonuc.json"),
          "d9a_sonuc": os.path.join(KOK_SR, "arastirma_cikti", "d9_avr", "d9_avr_sonuc.json"),
          "veri": os.environ.get("OC_VERI", "/tmp/veri"), "kod": os.path.abspath(__file__),
          "d9_kod": os.path.join(KOK_SR, "D9_YENIDEN.py"), "d9a_kod": os.path.join(KOK_SR, "D9_AVR.py"),
          "sahte": os.environ.get("SR_SAHTE", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/ka/sahte")}
SR_DOSYA = {"onkayit": "SR_AVR_ON_KAYIT.md", "sonuc": "sr_avr.json", "rapor": "SR_AVR_RAPOR.md", "saglama": "sr_abd_saglama.json",
            "satir": "sr_avr_satir.pkl", "abd_satir": "sr_abd_saglama_satir.pkl", "sektor_csv": "sr_sektor_avr_ham.csv"}

# ================================================================ MÜHÜRLÜ AYAR (sonuç görüldükten sonra DEĞİŞMEZ)
SR_ESIK: Dict[str, Any] = {
    "surum": "1.0",
    "hipotez": "SR_AVR",
    "satir": "c",
    "satir_tanim": D9.D9_ESIK["satirlar"]["c"],
    "param": dict(D9.D9_PARAM),
    "sektor": {"dosya": "islenmis-veri avr/evren_avr_ham.csv", "kod_sutun": "kod", "sutun": "sektor",
               "not": "tek düzey (ABD 'endustri' alt sektör); STOXX600 satırları ICB süpersektör, FTSE250 satırları ICB sektör / alt sektör adları "
                      "(iki adlandırma karışık; uyumlaştırma YOK, ana ön kayıt 'sektor' sütunu der); boş etiketli hisse rüzgâr alamaz, piyasa medyanına girer"},
    "pazar": "AVR",
    "donem": ["2016-22", "2023", "2024-26"],
    "karar_donem": ["2023", "2024-26"],
    "karar": {
        "birlesik": "2023 + 2024-26 olayları tek havuz: olay ağırlıklı ortalama eşli fark; %95 GA = ay kümeli bootstrap (OC.oc_hucre ile aynı "
                    "algoritma: 2000 tekrar, tohum 27, giriş ayı kümesi)",
        "ters": "anlamlı ters hücre = n >= 30 VE hücre ay kümeli %95 üst ucu < 0; KARAR için AVR 2023 ve AVR 2024-26 (ana ön kayıt: 2016-22 bilgi)",
        "ters_bilgi": "CLAUDE.md (2 Ara) genel yazımıyla üç hücre (2016-22 dahil) ayrıca denetlenir ve yazılır; iki yazım farklı sonuç verirse "
                      "ikisi de yazılır, karar ana ön kayıttaki yazımla verilir, fark ana modele bildirilir",
        "DOGRULANDI": "birleşik fark > 0 VE birleşik alt uç > 0 VE anlamlı ters hücre yok -> 'DOĞRULANDI (ABD + Avrupa)'",
        "DOGRULANMADI": "değilse ve birleşik üst uç < +0,019 (ABD 2023-26 sonucunun alt ucu +1,9 puan) -> 'DOĞRULANMADI'",
        "OLCULEMEDI": "öteki durumlar -> 'ÖLÇÜLEMEDİ'; birleşik n < 30 -> 'ÖLÇÜLEMEDİ'",
        "ust_esik": 0.019, "n_min": 30,
    },
    "bilgi": {"z": "dönem farkı z: n >= 30 hücrelerden en yüksek ve en düşük ortalama fark; z = (f_a - f_b) / sqrt(se_a^2 + se_b^2), se = (üst - alt) / 3,92 "
                   "(hücre bootstrap GA'sından; yeniden_puan.py ile aynı)",
              "uc_hucre": "üç hücre birleşik (aynı bootstrap)",
              "analitik": "birleşik farkın analitik ay kümeli se'si (yeniden_puan.kume_se ile aynı formül) bilgi olarak",
              "paylar": {"yukari": 0.50, "asagi": -0.30, "tanim": "r60 >= +%50 ve r60 <= -%30 olay payı; eş payı = her olayın eşlerinde aynı pay, olay ortalaması"},
              "eski_kural": "ORTAK CETVEL hücre durumu (TUTAR / TUTMADI / ÖLÇÜLEMEDİ) yalnız bilgi"},
    "gelecek_denetimi_n": 30, "gelecek_tohum": 314,
    "oz_denetim_n": 5, "oz_tohum": 2027, "sahte_tohum": 99,
}

SR_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("EVET", "eşler YALNIZ ORTAK_CETVEL.oc_olc (FI_OLCUT): aynı giriş günü, aynı pazar (AVR), 60 gün momentum beşliği x 20 gün likidite (EUR, Kur) "
                   "üçlüsü, aynı giriş (açılış) / çıkış (60. gün); 200 plasebo portföy bilgi. Mekanik üstünlük: rüzgâr sektör momentumudur; hisse "
                   "momentumu eşlenir, sektör momentumu eşlenmez (ABD ile aynı sınır; bilinen etki Moskowitz-Grinblatt 1999)"),
    "K2": ("EVET", "rüzgâr t kapanışına kadarki kapanışlarla (d9_ruzgar_panel, t0 taze hisselerin geçmiş tarihleri); kos D9_AVR.d9a_gelecek_denetimi "
                   "30 rastgele olayda seriyi t'de kesip COL_v1 kopyasıyla (d9_ruzgar_ref / d9_uzun_ref) aynı değeri mekanik denetler. SINIR: sektör "
                   "listesi bugünkü (Ekim 2026 Wikipedia), karar günündeki hali değil; evren bugün işlem görenler"),
    "K3": ("EVET", "OC.oc_veri temiz bar (H>L, V>0, O/H/L/C>0); geçersiz bar sinyal günü olamaz (oc_olay_hazirla 'sinyal barı geçersiz' sayımı)"),
    "K4": ("EVET", "durum günleri cetvele verilir; oc_olay_hazirla aynı hissede 60 birleşik takvim gününde tek olay; n = bağımsız olay; medyan da yazılır"),
    "K5": ("EVET", "giriş = t'den sonraki ilk geçerli bar AÇILIŞI (oc_olay_hazirla); öz denetimde 5 olay ham seriden ayrı kodla"),
    "K6": ("EVET", "V_AVR tek kip (fi_k1_veri düzeltilmiş, yerel para); r60 oranı birimden bağımsız; likidite C*V*Kur (EUR); rüzgâr getirileri yerel "
                   "para (piyasa medyanı karışık para birimi: SINIR); bölünme şüphesi geçmiş penceresinde havuz dışı (cetvel); peni / sterlin 100 "
                   "oranı cetvelin bölünme listesinde"),
    "K7": ("EVET", "evren bugün işlem gören STOXX600 + FTSE250 (V_AVR 581; oc_veri >= 80 temiz bar: 580); batanlar yok; getiriler yukarı yanlı; ABD tarafında k34 nakdi biten eklidir (fark yazılı)"),
    "K8": ("EVET", "AVR x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek hipotez (SR_AVR), alt grup yok; sayım ön kayıtta getiri okunmadan"),
    "K9": ("EVET", "SR_ESIK sha + sr_avr.py sha + D9_YENIDEN / D9_AVR sha + cetvel üç sha + V_AVR / ham sektör / ana ön kayıt sha bu dosyada; "
                   "kos ik_kontrol_kapisi + oc_kapi + sha karşılaştırması + git işlenmiş denetimi geçmezse durur; ABD sağlaması ölçümden önce"),
    "K10": ("UYGULANMAZ", "metin / KAP ayrıştırma yok; yalnız OHLCV + sektör csv'si (kod, sektor); sektör etiketi elle denetimi: sayım tablosunda etiket listesi"),
    "K11": ("EVET", "satır verisi /root/.kasa/ham/kasa_acilis/sr_avr_satir.pkl; kos öz denetimi: 5 rastgele olayın r60'ı ham V_AVR'den ayrı kodla, "
                    "2 hücre (2023, 2024-26) satır dosyasından ayrı kodla yeniden üretilir"),
    "K12": ("EVET", "etiket yalnız ana ön kayıt kuralıyla (DOĞRULANDI / DOĞRULANMADI / ÖLÇÜLEMEDİ); geçen sonuç da İZ değil (kasa kuralı); fiyat "
                    "değişimi ile işlem kârı ayrı (komisyon yok); sayı ve yorum ayrı cümle"),
    "K13": ("EVET", "çakışma kapısı _cakisma_kontrol_sr; yasak dosyalar (defterler, IZ_KARNE, CLAUDE.md, arastirma_cikti/kasa, D9_YENIDEN, D9_AVR, "
                    "ORTAK_CETVEL) yalnız okunur (git diff); e-posta taraması ön kayıt ve raporda; yeni veri indirme yok; commit ana modelde"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil; açılış ölçümü"),
}


class SRHata(RuntimeError):
    """Durdurucu hata: ön kayıt yok / sha tutmuyor / git'e işlenmemiş / geleceğe bakma denetimi tutmadı / veri yok."""


_SR_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _sr_simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _sr_sha_dosya(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sr_sha(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()


def _sr_yol(ad: str, kl: Optional[str] = None) -> str:
    if ad in ("satir", "abd_satir", "sektor_csv"):
        return os.path.join(kl or SR_YOL["satir"], SR_DOSYA[ad])
    return os.path.join(kl or SR_YOL["cikti"], SR_DOSYA[ad])


# ================================================================ 1) SEKTÖR + VERİ
def sr_sektor_csv(ham_yol: Optional[str] = None, hedef: Optional[str] = None) -> Tuple[str, pd.DataFrame]:
    """evren_avr_ham.csv -> türev csv (sembol, sektor, kaynak): yalnız sütun adı değişir (kod -> sembol); boş etiket boş kalır."""
    ham_yol = ham_yol or SR_YOL["ham_sektor"]
    if not os.path.exists(ham_yol):
        raise SRHata(f"ham sektör dosyası yok: {ham_yol} (git worktree add /tmp/iv origin/islenmis-veri)")
    H = pd.read_csv(ham_yol)
    eks = {"kod", "sektor", "kaynak"} - set(H.columns)
    if eks:
        raise SRHata(f"ham sektör sütunu eksik: {eks}")
    if H.kod.duplicated().any():
        raise SRHata("ham sektör dosyasında tekrar eden kod var")
    T = H.rename(columns={"kod": "sembol"})[["sembol", "sektor", "kaynak"]].copy()
    T["sektor"] = T.sektor.where(T.sektor.astype(str).str.strip().ne("") & T.sektor.notna())
    hedef = hedef or _sr_yol("sektor_csv")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    T.to_csv(hedef, index=False)
    return hedef, T


def sr_E(sektor_csv: str) -> Dict[str, Any]:
    """D9_YENIDEN.D9_ESIK'in DERİN KOPYASI; yalnız AVR sektör kaynağı (D9_AVR.d9a_E ile aynı yöntem; sütun 'sektor')."""
    E = copy.deepcopy(D9.D9_ESIK)
    E["sektor"]["AVR"] = [os.path.abspath(sektor_csv), SR_ESIK["sektor"]["sutun"]]
    E["avr"] = "AVR sektör listesi evren_avr_ham.csv 'sektor' (SR_AVR, kasa açılışı)"
    return E


def sr_veri(pazar: str) -> Dict[str, Any]:
    Vd = OC.oc_veri(pazar, klasor=SR_YOL["veri"])
    if not Vd["V"]:
        raise SRHata(f"{pazar} verisi boş")
    return Vd


def sr_durum(Vd: Dict[str, Any], pazar: str, E: Dict[str, Any]) -> pd.DataFrame:
    """D9_AVR.d9a_durum (D9_YENIDEN.d9_durum birebir + kısa hisse düzeltmesi) ile durum günleri."""
    return D9A.d9a_durum(Vd, pazar, E)


# ================================================================ 2) SAYIM (getiri yok)
def sr_sayim(Vd: Dict[str, Any], D: pd.DataFrame, PN: Dict[str, Any], E: Dict[str, Any], T: pd.DataFrame) -> Dict[str, Any]:
    X = D9.d9_satir(D, SR_ESIK["satir"])
    dt = OC._oc_donem(X.tarih, OC.OC_ESIK) if len(X) else np.array([])
    Y, dusme = OC.oc_olay_hazirla(X[["sembol", "tarih", "pazar"]], PN, OC.OC_ESIK)
    hucre = {}
    for d in SR_ESIK["donem"]:
        y = Y[Y.donem == d]
        hucre[d] = {"durum_gunu": int((dt == d).sum()), "olay": int(len(y)), "hisse": int(y.sembol.nunique()),
                    "ay": int(pd.to_datetime(y.giris).dt.to_period("M").nunique()) if len(y) else 0}
    sek = D9.d9_sektor("AVR", E)
    V = Vd["V"]; uye = pd.Series({s: sek.get(s.upper()) for s in V}).dropna()
    vc = uye.value_counts(); yeter = vc[vc >= SR_ESIK["param"]["RUZ_MIN_UYE"] + 1]
    RP = D9.d9_ruzgar_panel(Vd, sek, E["param"])
    a = RP["tarih"].searchsorted(pd.Timestamp(E["olay_bas"])); b = RP["tarih"].searchsorted(pd.Timestamp(E["olay_son"]), side="right")
    ruz_var = np.isfinite(RP["ruz"][a:b]).any(axis=0); rz_var = RP["ruzgar"][a:b].any(axis=0)
    kay = T.set_index("sembol").kaynak.to_dict()
    etik = {k: int(v) for k, v in vc.sort_index().items()}
    return {"hucre": hucre, "dusme": dusme, "durum_satir_c": int(len(X)),
            "sektor": {"V_hisse": len(V), "etiketli_hisse": int(len(uye)), "etiketsiz_hisse": int(len(V) - len(uye)),
                       "etiket_sayisi": int(len(vc)), "etiket_5plus": int(len(yeter)), "hisse_5plus_etikette": int(yeter.sum()),
                       "ruz_hesaplanan_hisse": int(ruz_var.sum()), "ruzgar_gunu_olan_hisse": int(rz_var.sum()),
                       "ruz_hesaplanan_sektor": int(len({sek.get(RP['sembol'][j].upper()) for j in np.where(ruz_var)[0]} - {None})),
                       "kaynak_hisse": {k: int(v) for k, v in pd.Series([kay.get(s) for s in V]).value_counts().items()},
                       "kaynak_etiket": {k: int(pd.Series([sek.get(s.upper()) for s in V if kay.get(s) == k]).dropna().nunique())
                                         for k in sorted(set(kay.values()))},
                       "ortak_etiket": int(len(set.intersection(*[set(pd.Series([sek.get(s.upper()) for s in V if kay.get(s) == k]).dropna())
                                                                  for k in sorted(set(kay.values()))]))),
                       "etiketler": etik}}


# ================================================================ 3) ÖLÇÜM YARDIMCILARI
def sr_birlesik(X: pd.DataFrame) -> Dict[str, Any]:
    """Olay havuzu (fark, giris, r60) -> olay ağırlıklı fark + ay kümeli bootstrap %95 (OC.oc_hucre algoritması) + analitik küme se."""
    x = X.dropna(subset=["fark"])
    if not len(x):
        return {"n": 0}
    h = OC.oc_hucre(x[["fark", "giris", "r60", "esli_r60", "sira"]].copy(), OC.OC_ESIK, _plasebo=[0.0])
    d = x.fark.to_numpy(float); ay = pd.to_datetime(x.giris).dt.to_period("M").astype(str).to_numpy()
    mu = float(d.mean()); t = pd.Series(d - mu).groupby(ay).sum().to_numpy(); se = float(np.sqrt((t ** 2).sum()) / len(d))
    return {"n": int(h["n"]), "fark": h["ort_fark"], "alt95": h["alt95"], "ust95": h["ust95"], "medyan": h["medyan_fark"], "ay": h["ay"],
            "se_analitik": se, "alt_analitik": mu - 1.96 * se, "ust_analitik": mu + 1.96 * se}


def sr_z(hucreler: List[Dict[str, Any]]) -> Dict[str, Any]:
    h = [c for c in hucreler if c.get("n", 0) >= SR_ESIK["karar"]["n_min"] and c.get("ort_fark") is not None]
    if len(h) < 2:
        return {"z": None, "not": "n >= 30 hücre < 2"}
    a = max(h, key=lambda c: c["ort_fark"]); b = min(h, key=lambda c: c["ort_fark"])
    se = lambda c: (c["ust95"] - c["alt95"]) / 3.92  # noqa: E731
    z = (a["ort_fark"] - b["ort_fark"]) / np.sqrt(se(a) ** 2 + se(b) ** 2)
    return {"z": float(z), "yuksek": a["donem"], "dusuk": b["donem"], "donemsel": bool(z >= 1.96)}


def sr_karar(B: Dict[str, Any], hucreler: List[Dict[str, Any]]) -> Dict[str, Any]:
    K = SR_ESIK["karar"]
    ters = lambda c: c.get("n", 0) >= K["n_min"] and c.get("ust95") is not None and c["ust95"] < 0  # noqa: E731
    ters_k = [c["donem"] for c in hucreler if c["donem"] in SR_ESIK["karar_donem"] and ters(c)]
    ters_3 = [c["donem"] for c in hucreler if ters(c)]

    def etiket(tl):
        if B.get("n", 0) < K["n_min"]:
            return "ÖLÇÜLEMEDİ"
        if B["fark"] > 0 and B["alt95"] > 0 and not tl:
            return "DOĞRULANDI (ABD + Avrupa)"
        if B["ust95"] < K["ust_esik"]:
            return "DOĞRULANMADI"
        return "ÖLÇÜLEMEDİ"
    e1, e3 = etiket(ters_k), etiket(ters_3)
    return {"karar": e1, "ters_hucre_karar": ters_k, "ters_hucre_uc": ters_3, "karar_uc_hucre_yazimi": e3, "yazim_farki": e1 != e3}


def sr_paylar(Ol: pd.DataFrame) -> pd.DataFrame:
    """Olay satırları (_esler dahil) -> olay ve eş payları (r60 >= +%50, <= -%30)."""
    u, a = SR_ESIK["bilgi"]["paylar"]["yukari"], SR_ESIK["bilgi"]["paylar"]["asagi"]
    X = Ol.dropna(subset=["fark"]).copy()
    X["p50"] = (X.r60 >= u).astype(float); X["m30"] = (X.r60 <= a).astype(float)
    X["es_p50"] = [float((np.asarray(e) >= u).mean()) if e is not None and len(e) else np.nan for e in X._esler]
    X["es_m30"] = [float((np.asarray(e) <= a).mean()) if e is not None and len(e) else np.nan for e in X._esler]
    return X


def sr_c185_ozet() -> Dict[str, Any]:
    """Ç185 (sektor_AVR.csv 'ust') AVR (c) hücreleri + 2023 + 2024-26 özet birleşimi (yeniden_puan.birlesik_ozet formülü); yalnız bilgi."""
    try:
        J = json.load(open(SR_YOL["d9a_sonuc"], encoding="utf-8"))
        h = [x for x in J["ana"]["c"]["hucre"] if x["pazar"] == "AVR"]
        k = [x for x in h if x["donem"] in SR_ESIK["karar_donem"]]
        w = np.array([x["n"] for x in k], float); f = np.array([x["ort_fark"] for x in k]); se = np.array([(x["ust95"] - x["alt95"]) / 3.92 for x in k])
        F = float((w * f).sum() / w.sum()); SE = float(np.sqrt((w ** 2 * se ** 2).sum()) / w.sum())
        return {"hucre": [{"donem": x["donem"], "n": x["n"], "ort_fark": x["ort_fark"], "alt95": x["alt95"], "ust95": x["ust95"]} for x in h],
                "birlesik": {"n": int(w.sum()), "fark": F, "alt95": F - 1.96 * SE, "ust95": F + 1.96 * SE}}
    except (OSError, KeyError, ValueError) as ex:
        srlog.warning("Ç185 sonucu okunamadı: %s", ex); return {}


def _sr_karistir(P: Dict[str, Any], tohum: int) -> Dict[str, Any]:
    """SAHTE: sonuç sütunları (R, Op, Hi, Lo) tek bir rastgele hisse permütasyonuyla karıştırılır (olay başka hissenin geleceğini alır)."""
    rng = np.random.default_rng(tohum); Q = dict(P); pi = rng.permutation(P["R"].shape[1])
    for k in ("R", "Op", "Hi", "Lo"):
        Q[k] = P[k][:, pi]
    Q["okR"] = np.isfinite(Q["R"])
    return Q


# ================================================================ 4) ABD SAĞLAMASI (bilinen sonuç)
def sr_saglama_abd() -> Dict[str, Any]:
    """Aynı kod yolu (d9a_durum -> d9_satir c -> oc_olc) ABD'de, ABD sektörü (D9_YENIDEN 'endustri'): d9_yeniden_sonuc.json 'ana.c' ABD hücreleri."""
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    E = copy.deepcopy(D9.D9_ESIK)
    Vd = sr_veri("ABD"); D = sr_durum(Vd, "ABD", E); PN = OC.oc_panel(Vd); del Vd
    X = D9.d9_satir(D, "c")
    S = OC.oc_olc(X[["sembol", "tarih", "pazar"]].reset_index(drop=True), {"ABD": PN})
    J = json.load(open(SR_YOL["d9_sonuc"], encoding="utf-8"))
    ref = {h["donem"]: h for h in J["ana"]["c"]["hucre"] if h["pazar"] == "ABD"}
    tab = []
    for r in S["hucre"].to_dict("records"):
        f = ref.get(r["donem"], {})
        tab.append({"donem": r["donem"], "n_simdi": int(r["n"]), "n_ref": f.get("n"), "fark_simdi": r["ort_fark"], "fark_ref": f.get("ort_fark"),
                    "alt_simdi": r["alt95"], "alt_ref": f.get("alt95"), "ust_simdi": r["ust95"], "ust_ref": f.get("ust95"),
                    "birebir": bool(int(r["n"]) == f.get("n") and abs(r["ort_fark"] - f.get("ort_fark", np.nan)) < 1e-9
                                    and abs(r["alt95"] - f.get("alt95", np.nan)) < 1e-9)})
    sayim_esit = S["sayim"].get("ABD") == J["ana"]["c"]["sayim"].get("ABD")
    Ol = S["_olay_esler"]; Pp = sr_paylar(Ol)
    B = sr_birlesik(Pp[Pp.donem.isin(SR_ESIK["karar_donem"])])
    B3 = sr_birlesik(Pp)
    hucre = [dict(h, **{"p50": float(Pp[Pp.donem == h["donem"]].p50.mean()), "m30": float(Pp[Pp.donem == h["donem"]].m30.mean()),
                        "es_p50": float(Pp[Pp.donem == h["donem"]].es_p50.mean()), "es_m30": float(Pp[Pp.donem == h["donem"]].es_m30.mean()),
                        "hisse": int(Pp[Pp.donem == h["donem"]].sembol.nunique())})
             for h in json.loads(S["hucre"].to_json(orient="records", force_ascii=False))]
    os.makedirs(SR_YOL["satir"], exist_ok=True)
    Ol.drop(columns=["_esler"], errors="ignore").to_pickle(_sr_yol("abd_satir"))
    out = {"surum": SR_SURUM, "zaman_utc": _sr_simdi(), "tablo": tab, "hepsi_birebir": all(t["birebir"] for t in tab) and len(tab) == 3,
           "sayim_birebir": bool(sayim_esit), "sayim_simdi": S["sayim"].get("ABD"), "hucre": hucre, "birlesik_2023_26": B, "birlesik_uc": B3,
           "z": sr_z(hucre), "ozet_ref": "yeniden_puan.py özet yaklaşımı: +3,4 [+1,9; +4,9] (2023 + 2024-26)", "sure_sn": round(time.time() - t0, 1),
           "durum_satir_c": int(len(X))}
    with open(_sr_yol("saglama"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    srlog.info("ABD sağlaması: birebir=%s sayım=%s (%.0f sn)", out["hepsi_birebir"], out["sayim_birebir"], out["sure_sn"])
    return out


# ================================================================ 5) ÖN KAYIT
_SR_DESEN = {"esik": r"SR_ESIK_SHA:\s*`([0-9a-f]{64})`", "kod": r"SR_KOD_SHA:\s*`([0-9a-f]{64})`", "d9": r"D9_KOD_SHA:\s*`([0-9a-f]{64})`",
             "d9a": r"D9A_KOD_SHA:\s*`([0-9a-f]{64})`", "vavr": r"V_AVR_SHA:\s*`([0-9a-f]{64})`", "ham": r"HAM_SEKTOR_SHA:\s*`([0-9a-f]{64})`",
             "ana": r"ANA_ONKAYIT_SHA:\s*`([0-9a-f]{64})`"}


def sr_sha_simdi() -> Dict[str, str]:
    return {"esik": sr_sha(SR_ESIK), "kod": _sr_sha_dosya(SR_YOL["kod"]), "d9": _sr_sha_dosya(SR_YOL["d9_kod"]), "d9a": _sr_sha_dosya(SR_YOL["d9a_kod"]),
            "vavr": _sr_sha_dosya(os.path.join(SR_YOL["veri"], "V_AVR.pkl")), "ham": _sr_sha_dosya(SR_YOL["ham_sektor"]),
            "ana": _sr_sha_dosya(SR_YOL["ana_onkayit"])}


def sr_ana_madde() -> str:
    """Ana ön kayıttaki SR_AVR maddesi AYNEN (başlık satırından sonraki boş satıra kadar)."""
    m = re.search(r"^KASA_HIPOTEZ: SR_AVR\n.*?(?=\n\n)", open(SR_YOL["ana_onkayit"], encoding="utf-8").read(), flags=re.M | re.S)
    if not m:
        raise SRHata("ana ön kayıtta 'KASA_HIPOTEZ: SR_AVR' maddesi yok")
    return m.group(0)


def sr_kontrol_tablosu() -> str:
    import IZ_KARNE as IK
    s = ["## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)", "",
         "| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |", "|---|---|---|---|"]
    for k in IK.IK_KONTROL:
        y, kn = SR_KONTROL.get(k["kod"], ("", ""))
        s.append(f"| {k['kod']} | {k.get('ad', '')} | {y} | {kn.replace('|', '/')} |")
    return "\n".join(s)


def _s3(x: Any) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    return "-" if not np.isfinite(x) else f"{x:.3f}".replace(".", ",")


def _y(x: Any, n: int = 1) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "-"
    return "-" if not np.isfinite(x) else f"{100 * x:+.{n}f}".replace(".", ",")


def sr_onkayit_metni(say: Dict[str, Any], sag: Dict[str, Any], sha: Dict[str, str]) -> str:
    H = say["hucre"]; Sk = say["sektor"]
    s = ["# SR_AVR — ALT ÖN KAYIT (kasa açılışı, 2 Aralık 2026)", "", SR_SURUM, "",
         f"- SR_ESIK_SHA: `{sha['esik']}`", f"- SR_KOD_SHA: `{sha['kod']}`", f"- D9_KOD_SHA: `{sha['d9']}`", f"- D9A_KOD_SHA: `{sha['d9a']}`",
         f"- V_AVR_SHA: `{sha['vavr']}`", f"- HAM_SEKTOR_SHA: `{sha['ham']}`", f"- ANA_ONKAYIT_SHA: `{sha['ana']}`", f"- ZAMAN (UTC): `{_sr_simdi()}`", "",
         "Cetvel mühür satırları (ORTAK_CETVEL; aynen):", "", OC.oc_kapi_satirlari(), "",
         "Bu dosya Avrupa getirisi OKUNMADAN yazıldı: yalnız olay / hisse / ay sayımı ve ABD'nin zaten bilinen sonucunun sağlaması. `kos` bu dosya git'e "
         "işlenmemişse, sha'lardan biri tutmazsa ya da kontrol tablosu eksikse durur. Kod yolu, sonuç sütunları karıştırılmış sahte panelle bir kez "
         "baştan sona koşuldu (sayı okunmadı; `kos --sahte`).", "",
         "## 1. Ana ön kayıttaki madde (AYNEN)", "", "```", sr_ana_madde(), "```", "",
         "## 1b. İŞ TANIMI ÇELİŞKİSİ (ölçümden önce yazıldı; ana model karar verir)", "",
         "- KÖR DEĞİL: Avrupa (c) kolu 2023 ve 2024-26 hücreleri 15 Kasım 2026'da Ç185'te (D9_AVR.py, sektor_AVR.csv 'ust' = 21 ICB süpersektör "
         "sınıfı, aynı cetvel) ölçülüp görüldü: AVR 2023 n 125 -%1,7 [alt -5,9], AVR 2024-26 n 447 +%0,9 [alt -0,9] (IZ_DEFTERI Ç185 / Ç181c). "
         "Ana ön kayıt bu soruyu kasa açılışına 2023 sonrası okunmamış veri gibi koyuyor; Avrupa için 2023-26 verisi bu soruda temiz değildir.",
         "- İKİNCİ SÜTUN: Ç185 ön kaydı (D9A_KARAR 'sabit') 'ikinci sütunla (ham sektor) ikinci koşu YOK' diye bağlanmıştı. Ana ön kayıt tam olarak "
         "ham 'sektor' sütununu istiyor; bu, sonucu görülmüş bir ölçünün ikinci sütunla yeniden koşusudur (çatallanan yol). Ana ön kayıt bu "
         "ilişkiyi yazmıyor.",
         "- Bu sürücü ana ön kayıttaki tanımı (ham 'sektor') AYNEN uygular; 'ust' ile yeni koşu yapılmaz. Ç185'in 'ust' sonucu raporda yan "
         "satırda (yeni kuralla birleşik puan, d9_avr_sonuc.json'dan) bilgi olarak verilir.", "",
         "## 2. Uygulama notları", "",
         "- Tanım: D9_YENIDEN satır (c) 'RÜZGÂR VE D9 DEĞİL' (d9_satir 'c'); durum günleri D9_AVR.d9a_durum (D9_YENIDEN.d9_durum birebir + 250 bardan "
         "kısa hissede eksik bant sütunu NaN düzeltmesi; sinyal aynı); rüzgâr D9_YENIDEN.d9_ruzgar_panel; parametreler D9_PARAM "
         f"{json.dumps(SR_ESIK['param'], ensure_ascii=False)} (COL_v1 ile aynı, d9_param_denetle).",
         "- Sektör: islenmis-veri avr/evren_avr_ham.csv 'sektor' sütunu; D9_YENIDEN'in kendi okuma yolu (d9_sektor) ESIK'in derin kopyasıyla "
         "(E['sektor']['AVR'] = [türev csv, 'sektor']; türev csv yalnız 'kod' sütununu 'sembol' adlandırır). Sektörde hisse hariç en az "
         f"RUZ_MIN_UYE = {SR_ESIK['param']['RUZ_MIN_UYE']} üye şartı aynen.",
         "- SINIR (tek düzey): ABD 'endustri' (alt sektör) kullandı; Avrupa'da tek düzey 'sektor' var. Bu sütun iki adlandırmayı karıştırır: "
         "STOXX600 satırları ICB süpersektör (ör. 'Industrial Goods and Services'), FTSE250 satırları ICB sektör / alt sektör adları (etiket sayısı "
         f"{Sk['kaynak_etiket']}; iki kaynağın ortak etiketi {Sk['ortak_etiket']}). Uyumlaştırma YAPILMADI (ana ön kayıt 'sektor' der). Sonuç: aynı işin şirketleri iki ayrı sepete "
         "düşebilir; rüzgâr sepetleri küçülür.",
         "- Ölçü: ORTAK_CETVEL.oc_olc (FI_OLCUT r60 eşli fark; eş = aynı giriş günü, aynı 60 gün momentum beşliği x 20 gün likidite üçlüsü; AVR "
         "likiditesi EUR); hücre GA ay kümeli bootstrap (2000, tohum 27).",
         f"- KARAR (ana ön kayıt): {SR_ESIK['karar']['birlesik']}. {SR_ESIK['karar']['ters']}. {SR_ESIK['karar']['DOGRULANDI']}; "
         f"{SR_ESIK['karar']['DOGRULANMADI']}; {SR_ESIK['karar']['OLCULEMEDI']}.",
         f"- Yön şartı yazımı: {SR_ESIK['karar']['ters_bilgi']}.",
         f"- Bilgi: 2016-22 hücresi; üç hücre birleşik; {SR_ESIK['bilgi']['z']}; {SR_ESIK['bilgi']['analitik']}; {SR_ESIK['bilgi']['paylar']['tanim']}; "
         f"{SR_ESIK['bilgi']['eski_kural']}.",
         "- Geleceğe bakma: kos içinde D9_AVR.d9a_gelecek_denetimi 30 rastgele (c) durum gününde (tohum 314) seri t'de kesilip COL_v1 kopyasıyla "
         "aynı D9 / ruz değeri denetlenir; tutmazsa durur.",
         "- Öz denetim (kos): 5 rastgele olayın r60'ı ham V_AVR.pkl'den ayrı kodla (tohum 2027); 2023 ve 2024-26 hücreleri satır dosyasından ayrı "
         "kodla (n, ortalama fark, analitik küme GA).",
         "- Fon krizi: fiyatlar 2026-08-31'de kesilir (OC_ESIK kriz); r60 penceresi bu günü aşan olay ölçülmez.",
         "- Geçen sonuç ADAY'dır, İZ değil (CLAUDE.md: ileri test + kasa kuralı).", "",
         "## 3. SAYIM (getiri yok; yalnız sayı)", "",
         "| Hücre | (c) durum günü (t'ye göre) | olay (cetvel sonrası, girişe göre) | hisse | ay |", "|---|---|---|---|---|"]
    for d in SR_ESIK["donem"]:
        c = H[d]
        s.append(f"| AVR {d} | {c['durum_gunu']} | {c['olay']} | {c['hisse']} | {c['ay']} |")
    s += ["", f"Cetvel düşme sayımı (AVR, (c) girdi {say['durum_satir_c']}): `{json.dumps(say['dusme'], ensure_ascii=False)}`", "",
          f"Sektör: V_AVR {Sk['V_hisse']} hisse; etiketli {Sk['etiketli_hisse']}, etiketsiz {Sk['etiketsiz_hisse']}; {Sk['etiket_sayisi']} etiket, "
          f"bunların {Sk['etiket_5plus']}'inde >= 5 hisse ({Sk['hisse_5plus_etikette']} hisse). 2016-01-01 .. 2026-08-31 arasında rüzgâr değeri "
          f"(ruz) hesaplanabilen: {Sk['ruz_hesaplanan_hisse']} hisse, {Sk['ruz_hesaplanan_sektor']} sektör; en az bir rüzgâr VAR günü olan hisse "
          f"{Sk['ruzgar_gunu_olan_hisse']}. Kaynak: hisse {Sk['kaynak_hisse']}, etiket {Sk['kaynak_etiket']}.", "",
          "Etiketler (V_AVR'deki hisse sayısı): " + "; ".join(f"{k} {v}" for k, v in Sk["etiketler"].items()), ""]
    s += ["## 4. ABD SAĞLAMASI (aynı sürücü, ABD 'endustri'; bilinen sonuç d9_yeniden_sonuc.json 'ana.c')", "",
          "| Hücre | n şimdi / kayıt | ort fark şimdi / kayıt | alt95 şimdi / kayıt | üst95 şimdi / kayıt | birebir |", "|---|---|---|---|---|---|"]
    for t in sag["tablo"]:
        s.append(f"| ABD {t['donem']} | {t['n_simdi']} / {t['n_ref']} | {_y(t['fark_simdi'], 2)} / {_y(t['fark_ref'], 2)} | {_y(t['alt_simdi'], 2)} / "
                 f"{_y(t['alt_ref'], 2)} | {_y(t['ust_simdi'], 2)} / {_y(t['ust_ref'], 2)} | {'EVET' if t['birebir'] else 'HAYIR'} |")
    B = sag["birlesik_2023_26"]
    s += ["", f"Üç hücre birebir: **{'EVET' if sag['hepsi_birebir'] else 'HAYIR'}**; düşme sayımı birebir: **{'EVET' if sag['sayim_birebir'] else 'HAYIR'}**. "
          f"ABD 2023 + 2024-26 birleşik (bu sürücünün birleşik hesabı, ay kümeli bootstrap): n {B['n']}, {_y(B['fark'])} [{_y(B['alt95'])}; {_y(B['ust95'])}] "
          f"puan (analitik küme se ile [{_y(B['alt_analitik'])}; {_y(B['ust_analitik'])}]); ana ön kayıttaki eşik +1,9 = yeniden_puan.py özet "
          "yaklaşımının alt ucu (+3,4 [+1,9; +4,9]). Eşik ana ön kayıtta yazılı haliyle (+0,019) kullanılır.", ""]
    s += [sr_kontrol_tablosu(), ""]
    return "\n".join(s)


def sr_say(saglama_yeniden: bool = False) -> str:
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    yol = _sr_yol("onkayit")
    if os.path.exists(yol) and _sr_git_islenmis(yol, sessiz=True):
        raise SRHata(f"ön kayıt git'e işlenmiş ({yol}); üzerine yazılmaz")
    D9.d9_param_denetle()
    if saglama_yeniden or not os.path.exists(_sr_yol("saglama")):
        sag = sr_saglama_abd()
    else:
        sag = json.load(open(_sr_yol("saglama"), encoding="utf-8"))
    sc, T = sr_sektor_csv()
    E = sr_E(sc); Vd = sr_veri("AVR"); D = sr_durum(Vd, "AVR", E); PN = OC.oc_panel(Vd)
    say = sr_sayim(Vd, D, PN, E, T)
    metin = sr_onkayit_metni(say, sag, sr_sha_simdi())
    if _SR_EPOSTA.search(metin):
        raise SRHata("ön kayıtta e-posta biçimli parça var")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)
    with open(os.path.join(os.path.dirname(yol), "sr_avr_sayim.json"), "w", encoding="utf-8") as f:
        json.dump(say, f, ensure_ascii=False, indent=1, default=int)
    srlog.info("ön kayıt yazıldı: %s (%.0f sn)", yol, time.time() - t0)
    return yol


# ================================================================ 6) KAPI
def _sr_git_islenmis(yol: str, sessiz: bool = False) -> Optional[Dict[str, str]]:
    try:
        return OC._oc_git_islenmis(yol)
    except OC.OCHata as ex:
        if sessiz:
            return None
        raise SRHata(str(ex))


def sr_kapi(git: bool = True) -> Dict[str, Any]:
    yol = _sr_yol("onkayit")
    if not os.path.exists(yol):
        raise SRHata(f"ön kayıt yok: {yol} (önce `say`)")
    import IZ_KARNE as IK
    try:
        kk = IK.ik_kontrol_kapisi(yol)
    except RuntimeError as ex:
        raise SRHata(str(ex))
    try:
        oc = OC.oc_kapi(yol, git=False, kontrol=False)
    except OC.OCHata as ex:
        raise SRHata(str(ex))
    metin = open(yol, encoding="utf-8").read(); simdi = sr_sha_simdi(); b = {}
    for ad, desen in _SR_DESEN.items():
        m = re.search(desen, metin)
        if not m:
            raise SRHata(f"ön kayıt bozuk: '{ad}' sha satırı yok")
        b[ad] = m.group(1)
        if b[ad] != simdi[ad]:
            raise SRHata(f"{ad} sha tutmuyor (ön kayıt {b[ad][:12]}…, şimdi {simdi[ad][:12]}…): koşu DURDU")
    out = {"yol": yol, "kontrol": kk["gecti"], "cetvel": {k: oc[k] for k in ("cetvel", "kod", "guc")}, "sha": b}
    if git:
        out["git"] = _sr_git_islenmis(yol); out["git_kod"] = _sr_git_islenmis(SR_YOL["kod"])
    else:
        out["git"] = "DENETLENMEDİ (--git-yok / sahte)"
    return out


# ================================================================ 7) ÖZ DENETİM (ayrı kod)
def sr_oz_r60(Ol: pd.DataFrame, n: int, tohum: int) -> List[Dict[str, Any]]:
    """Ham V_AVR.pkl'den ayrı kodla r60: geçerli bar süzgeci, kriz kesiği, birleşik takvim, giriş = t'den sonraki ilk geçerli bar açılışı,
    çıkış = giriş + 59 birleşik takvim günü (yoksa en çok 5 gün önceki son kapanış)."""
    ham = pd.read_pickle(os.path.join(SR_YOL["veri"], "V_AVR.pkl"))
    if isinstance(ham, dict) and "veri" in ham and isinstance(ham["veri"], dict):
        ham = ham["veri"]
    kriz = pd.Timestamp(OC.OC_ESIK["kriz"]); temiz = {}
    for s, d in ham.items():
        d = d.copy(); ix = pd.DatetimeIndex(d.index); d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
        d = d[~d.index.duplicated(keep="last")].sort_index(); d = d[d.index <= kriz]
        g = (d.High > d.Low) & (d.Volume > 0) & (d.Close > 0) & (d.Open > 0) & (d.Low > 0) & np.isfinite(d[["Open", "High", "Low", "Close", "Volume"]]).all(axis=1)
        d = d[g]
        if len(d) >= 80:
            temiz[str(s)] = d
    takvim = pd.DatetimeIndex(sorted(set().union(*[x.index for x in temiz.values()])))
    X = Ol.dropna(subset=["r60"]); rng = np.random.default_rng(tohum)
    sec = X.iloc[rng.choice(len(X), min(n, len(X)), replace=False)]; out = []
    for r in sec.itertuples():
        d = temiz[r.sembol]; t = pd.Timestamp(r.tarih)
        g = d.index[d.index > t][0]; k = takvim.get_loc(g) + 59
        e = takvim[k]; once = d.index[d.index <= e][-1]
        if takvim.get_loc(e) - takvim.get_loc(once) > 5:
            r60 = np.nan
        else:
            r60 = float(d.Close.loc[once] / d.Open.loc[g] - 1)
        out.append({"sembol": r.sembol, "tarih": str(t.date()), "giris": str(g.date()), "cikis": str(once.date()), "r60_ayri": r60,
                    "r60_satir": float(r.r60), "esit": bool(np.isfinite(r60) and abs(r60 - r.r60) < 1e-9)})
    return out


def sr_oz_hucre(satir_yol: str) -> List[Dict[str, Any]]:
    """Satır dosyasından 2023 ve 2024-26: n, ortalama (r60 - esli_r60), analitik ay kümeli GA (ayrı kod)."""
    R = pd.read_pickle(satir_yol); out = []
    for d in SR_ESIK["karar_donem"]:
        x = R[(R.donem == d)]
        f = (x.r60 - x.esli_r60).dropna(); ay = pd.to_datetime(x.loc[f.index, "giris"]).dt.strftime("%Y-%m")
        mu = f.mean(); kt = (f - mu).groupby(ay).sum(); se = np.sqrt((kt ** 2).sum()) / len(f) if len(f) else np.nan
        out.append({"donem": d, "n": int(len(f)), "fark": float(mu) if len(f) else None, "alt": float(mu - 1.96 * se) if len(f) else None,
                    "ust": float(mu + 1.96 * se) if len(f) else None})
    return out


# ================================================================ 8) KOŞU
def sr_kos(sahte: bool = False, git: bool = True) -> Dict[str, Any]:
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    kapi = sr_kapi(git=git and not sahte)
    kos_zaman = _sr_simdi()
    sc, T = sr_sektor_csv()
    E = sr_E(sc); Vd = sr_veri("AVR"); D = sr_durum(Vd, "AVR", E)
    X = D9.d9_satir(D, SR_ESIK["satir"]); sek = D9.d9_sektor("AVR", E)
    den = D9A.d9a_gelecek_denetimi(Vd, X, sek, SR_ESIK["gelecek_denetimi_n"], SR_ESIK["gelecek_tohum"])
    srlog.info("geleceğe bakma denetimi: %d olay TUTTU", den)
    PN = OC.oc_panel(Vd)
    if sahte:
        PN = _sr_karistir(PN, SR_ESIK["sahte_tohum"])
    S = OC.oc_olc(X[["sembol", "tarih", "pazar"]].reset_index(drop=True), {"AVR": PN})
    Ol = S["_olay_esler"]; Pp = sr_paylar(Ol)
    Ol2 = Ol.drop(columns=["_esler"], errors="ignore").merge(X[["sembol", "tarih", "ruz", "sepet"]], on=["sembol", "tarih"], how="left")
    Ol2 = Ol2.merge(Pp[["sembol", "tarih", "es_p50", "es_m30"]], on=["sembol", "tarih"], how="left")
    kl = SR_YOL["sahte"] if sahte else SR_YOL["satir"]; cikti = SR_YOL["sahte"] if sahte else SR_YOL["cikti"]
    os.makedirs(kl, exist_ok=True); os.makedirs(cikti, exist_ok=True)
    satir_yol = _sr_yol("satir", kl); Ol2.to_pickle(satir_yol)
    hucre = []
    for h in json.loads(S["hucre"].to_json(orient="records", force_ascii=False)):
        x = Pp[Pp.donem == h["donem"]]
        hucre.append(dict(h, hisse=int(x.sembol.nunique()), p50=float(x.p50.mean()) if len(x) else None, m30=float(x.m30.mean()) if len(x) else None,
                          es_p50=float(x.es_p50.mean()) if len(x) else None, es_m30=float(x.es_m30.mean()) if len(x) else None))
    B = sr_birlesik(Pp[Pp.donem.isin(SR_ESIK["karar_donem"])]); B3 = sr_birlesik(Pp)
    karar = sr_karar(B, hucre)
    oz_r60 = [] if sahte else sr_oz_r60(Ol, SR_ESIK["oz_denetim_n"], SR_ESIK["oz_tohum"])
    oz_h = sr_oz_hucre(satir_yol)
    oz_h_esit = all(o["n"] == next((h["n"] for h in hucre if h["donem"] == o["donem"]), -1)
                    and (o["fark"] is None or abs(o["fark"] - next(h["ort_fark"] for h in hucre if h["donem"] == o["donem"])) < 1e-9) for o in oz_h)
    sag = json.load(open(_sr_yol("saglama"), encoding="utf-8")) if os.path.exists(_sr_yol("saglama")) else {}
    sonuc = {"surum": SR_SURUM, "sahte": sahte, "kapi": kapi, "kos_zaman_utc": kos_zaman, "esik_sha": sr_sha(SR_ESIK), "gelecek_denetimi": den,
             "sayim": S["sayim"], "hucre": hucre, "birlesik_2023_26": B, "birlesik_uc": B3, "z": sr_z(hucre), "karar": karar,
             "eski_kural_etiket": S["etiket"], "oz_denetim": {"r60": oz_r60, "r60_hepsi_esit": all(o["esit"] for o in oz_r60) if oz_r60 else None,
                                                             "hucre": oz_h, "hucre_esit": oz_h_esit},
             "abd": {"hucre": sag.get("hucre"), "birlesik_2023_26": sag.get("birlesik_2023_26"), "birlesik_uc": sag.get("birlesik_uc"), "z": sag.get("z"),
                     "saglama_birebir": sag.get("hepsi_birebir")},
             "c185_ust_bilgi": sr_c185_ozet(), "satir": satir_yol, "sure_sn": round(time.time() - t0, 1)}
    with open(os.path.join(cikti, SR_DOSYA["sonuc"]), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    rapor = sr_rapor(sonuc, cikti)
    if sahte:
        srlog.info("SAHTE koşu tamam (sayı basılmadı): %s, %s", os.path.join(cikti, SR_DOSYA["sonuc"]), os.path.join(cikti, SR_DOSYA["rapor"]))
    else:
        srlog.info("koşu tamam: KARAR %s (%.0f sn)", karar["karar"], time.time() - t0)
    return {"sonuc": sonuc, "rapor": rapor}


# ================================================================ 9) RAPOR
def sr_rapor(J: Dict[str, Any], cikti: str) -> str:
    def satir(pz: str, h: Dict[str, Any]) -> str:
        return (f"| {pz} {h['donem']} | {h['n']} | {h.get('hisse', '-')} | {_y(h.get('ort_fark'))} [{_y(h.get('alt95'))}; {_y(h.get('ust95'))}] | "
                f"{_y(h.get('medyan_fark'))} | {_s3(h.get('sira'))} | {_y(h.get('p50'))} / {_y(h.get('es_p50'))} | "
                f"{_y(h.get('m30'))} / {_y(h.get('es_m30'))} | {h.get('durum', '-')} |")
    B, B3, K, Z = J["birlesik_2023_26"], J["birlesik_uc"], J["karar"], J["z"]
    s = [f"# SR_AVR — RAPOR (kasa açılışı; sektör rüzgârı Avrupa'da){' — SAHTE KOŞU (sonuç sütunları karıştırılmış; anlamsız)' if J['sahte'] else ''}", "",
         f"Koşu {J['kos_zaman_utc']}; ön kayıt git: {J['kapi'].get('git')}; süre {J['sure_sn']} sn. Geleceğe bakma denetimi {J['gelecek_denetimi']} olay TUTTU.", "",
         f"## KARAR: **{K['karar']}**", "",
         f"- 2023 + 2024-26 birleşik eşli fark (r60, puan): n {B.get('n')}, {_y(B.get('fark'))} [{_y(B.get('alt95'))}; {_y(B.get('ust95'))}] "
         f"(ay kümeli bootstrap; analitik küme se ile [{_y(B.get('alt_analitik'))}; {_y(B.get('ust_analitik'))}]).",
         f"- Anlamlı ters hücre (2023, 2024-26): {K['ters_hucre_karar'] or 'yok'}. Üç hücre yazımıyla (CLAUDE.md): ters {K['ters_hucre_uc'] or 'yok'}, "
         f"karar {K['karar_uc_hucre_yazimi']}{' (YAZIM FARKI VAR)' if K['yazim_farki'] else ' (aynı)'}.",
         f"- Eşik: DOĞRULANMADI için birleşik üst uç < +1,9 puan.", "",
         "## Hücre tablosu (AVR, c kolu: rüzgâr VAR ve uzun seri çölü değil)", "",
         "| Hücre | n | hisse | ort eşli fark [%95 GA] | ortanca fark | sıra | r60 >= +%50 olay / eş | r60 <= -%30 olay / eş | eski kural (bilgi) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        s.append(satir("AVR", h))
    s += ["", f"- Üç hücre birleşik (bilgi): n {B3.get('n')}, {_y(B3.get('fark'))} [{_y(B3.get('alt95'))}; {_y(B3.get('ust95'))}].",
          f"- Dönem farkı z (bilgi): {('%.2f' % Z['z']) if Z.get('z') is not None else '-'} ({Z.get('yuksek', '-')} en yüksek, {Z.get('dusuk', '-')} en düşük; "
          f"z >= 1,96 dönemsel: {Z.get('donemsel', '-')}).", "",
          "## ABD ile yan yana (ABD = aynı sürücünün sağlama koşusu; d9_yeniden_sonuc.json ile birebir)", "",
          "| Hücre | n | hisse | ort eşli fark [%95 GA] | ortanca fark | sıra | r60 >= +%50 olay / eş | r60 <= -%30 olay / eş | eski kural (bilgi) |",
          "|---|---|---|---|---|---|---|---|---|"]
    A = J.get("abd") or {}
    for h in (A.get("hucre") or []):
        s.append(satir("ABD", h))
    for h in J["hucre"]:
        s.append(satir("AVR", h))
    ab, ab3 = A.get("birlesik_2023_26") or {}, A.get("birlesik_uc") or {}
    s += ["", "| Birleşik | ABD n / fark [GA] | AVR n / fark [GA] |", "|---|---|---|",
          f"| 2023 + 2024-26 | {ab.get('n')} / {_y(ab.get('fark'))} [{_y(ab.get('alt95'))}; {_y(ab.get('ust95'))}] | {B.get('n')} / {_y(B.get('fark'))} "
          f"[{_y(B.get('alt95'))}; {_y(B.get('ust95'))}] |",
          f"| üç hücre | {ab3.get('n')} / {_y(ab3.get('fark'))} [{_y(ab3.get('alt95'))}; {_y(ab3.get('ust95'))}] | {B3.get('n')} / {_y(B3.get('fark'))} "
          f"[{_y(B3.get('alt95'))}; {_y(B3.get('ust95'))}] |",
          f"| dönem z | {('%.2f' % A['z']['z']) if (A.get('z') or {}).get('z') is not None else '-'} | {('%.2f' % Z['z']) if Z.get('z') is not None else '-'} |", "",
          "Ç185 (15 Kas; sektor_AVR.csv 'ust' 21 sınıf; aynı cetvel; sonucu önceden biliniyordu) bilgi: " +
          "; ".join(f"AVR {h['donem']} n {h['n']} {_y(h['ort_fark'])} [{_y(h['alt95'])}; {_y(h['ust95'])}]" for h in (J.get("c185_ust_bilgi") or {}).get("hucre", []))
          + (f"; 2023 + 2024-26 özet birleşik n {J['c185_ust_bilgi']['birlesik']['n']} {_y(J['c185_ust_bilgi']['birlesik']['fark'])} "
             f"[{_y(J['c185_ust_bilgi']['birlesik']['alt95'])}; {_y(J['c185_ust_bilgi']['birlesik']['ust95'])}]" if J.get("c185_ust_bilgi") else ""), "",
          "## Öz denetim (ayrı kod)", "", "| sembol | sinyal | giriş | çıkış | r60 ham seriden | r60 satır | eşit |", "|---|---|---|---|---|---|---|"]
    for o in J["oz_denetim"]["r60"]:
        s.append(f"| {o['sembol']} | {o['tarih']} | {o['giris']} | {o['cikis']} | {_y(o['r60_ayri'], 3)} | {_y(o['r60_satir'], 3)} | {'EVET' if o['esit'] else 'HAYIR'} |")
    s += ["", "| hücre (satır dosyasından) | n | ort fark | analitik küme GA |", "|---|---|---|---|"]
    for o in J["oz_denetim"]["hucre"]:
        s.append(f"| AVR {o['donem']} | {o['n']} | {_y(o['fark'], 2)} | [{_y(o['alt'])}; {_y(o['ust'])}] |")
    s += ["", f"Hücre yeniden üretimi n ve ortalama birebir: {'EVET' if J['oz_denetim']['hucre_esit'] else 'HAYIR'}; r60 beş olay birebir: "
          f"{J['oz_denetim']['r60_hepsi_esit']}.", "",
          "## Cetvel düşme sayımı", "", f"`{json.dumps(J['sayim'], ensure_ascii=False)}`", "",
          "## Sınırlar", "",
          "- Sektör tek düzey ve iki adlandırma karışık (STOXX600 ICB süpersektör, FTSE250 sektör / alt sektör); ABD 'endustri' alt sektördür.",
          "- Sektör listesi ve evren bugünkü (Ekim 2026); batanlar yok, getiriler yukarı yanlı; rüzgârın piyasa medyanı yerel para birimleri karışık.",
          "- Avrupa 2023-26 (c) sonucu Ç185'te (15 Kas, sektor_AVR.csv 'ust') görülmüştü: bu ölçüm kör değildir (ana ön kayıt bunu yazmıyor).",
          "- Sektör momentumu bilinen etkidir (Moskowitz-Grinblatt 1999); hisse momentumu eşlenir, sektör momentumu eşlenmez.",
          "- Geçen sonuç ADAY'dır, İZ değil (ileri test + kasa kuralı).", ""]
    metin = "\n".join(s)
    if _SR_EPOSTA.search(metin):
        raise SRHata("raporda e-posta biçimli parça var")
    with open(os.path.join(cikti, SR_DOSYA["rapor"]), "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ================================================================ 10) ÇAKIŞMA KAPISI
def _cakisma_kontrol_sr(_once=_CK_ONCE_SR, _dosya="sr_avr.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_SR", "_CK_KAYIT", "_cakisma_kontrol_sr", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "warnings", "copy", "subprocess", "_dt", "OC", "D9", "D9A",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "_y", "_s3")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_sr()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=SR_SURUM)
    ap.add_argument("komut", choices=["say", "kos"])
    ap.add_argument("--saglama-yeniden", action="store_true")
    ap.add_argument("--sahte", action="store_true")
    ap.add_argument("--git-yok", action="store_true")
    a = ap.parse_args()
    try:
        if a.komut == "say":
            print(sr_say(a.saglama_yeniden))
        else:
            R_ = sr_kos(sahte=a.sahte, git=not a.git_yok)
            if not a.sahte:
                print(R_["rapor"].split("## Öz denetim")[0])
    except (SRHata, OC.OCHata, D9.D9Hata, D9A.D9AHata) as ex:
        srlog.error("%s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        srlog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
