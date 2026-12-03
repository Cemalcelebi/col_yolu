"""RZ3 — sektör rüzgârı ABD (Ç313 'ii'), YÖNTEM 3: eş havuzu olayla aynı evrenden (V_ABD kaynaklı, sektörü bilinen) ve rüzgârsız (3 Aralık 2026).

KUSUR (adı konmuş; K1): eş havuzu olayla aynı evrenden değil. Olaylar yalnız sektörü bilinen V_ABD hisselerinden; RZ_OYN eş havuzunda k34
(2023 sonrası ~%25) ve sektörsüz (~%32) hisseler var; rüzgârsız sektörlü plasebo eşlerini +1,0 puan (2023-26 +1,55) geçiyor, yanlış alarm %42,5
(rz_oyn.json). Bu formasyonda 3. YÖNTEMDİR.

YÖNTEM 3: olaylar / giriş / r60 / hücreler / tekilleştirme / kriz kesiği RZ_OYN ile aynı (rz_oyn.rz_hazirla). EŞ = aynı giriş günü, aynı momentum
beşliği x likidite üçlüsü x sg60 üçlüğü (RZ_OYN atamaları, bütün havuzda), olay hissesi hariç, r60'ı ölçülebilir, VE (i) V_ABD kaynaklı, (ii) sektörü
bilinen (düzeltilmiş sözlük), (iii) sinyal günü rüzgâr bayrağı olmayan (eş için bayrak giriş gününden önceki birleşik takvim günü d-1'de okunur;
olayların sinyal günü t ile d-1 farklı olan olay sayısı ayrıca yazılır). En az 3 eş.

Komutlar:
  python arastirma_cikti/buyuk_kazanan/rz3.py say      sayım (getiri yok) + RZ3_ON_KAYIT.md + rz3_sayim.json
  python arastirma_cikti/buyuk_kazanan/rz3.py sahte    sentetik getiri (oynaklık + evren bağlı) uçtan uca + karar birim testleri -> rz3_sahte.json
  python arastirma_cikti/buyuk_kazanan/rz3.py prova --klasor <repo dışı>   kos yolunun sentetik r60 ile provası
  python arastirma_cikti/buyuk_kazanan/rz3.py kos      kapı (ik_kontrol_kapisi + sha + git) -> sağlama -> kalibrasyon -> ölçüm -> rz3.json + RZ3_RAPOR.md
Satır verisi: /root/.kasa/ham/bk/rz3_satir.pkl (repoya girmez). Mühür dizini OKUNMAZ.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_R3 = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_KL_R3 = os.path.dirname(os.path.abspath(__file__))
if _KL_R3 not in sys.path:
    sys.path.insert(0, _KL_R3)
import rz_oyn as Z  # noqa: E402  (OC, SR, RB, D9 onun üzerinden)

r3log = logging.getLogger("col.rz3")
if not r3log.handlers:
    _r3_h = logging.StreamHandler(sys.stderr)
    _r3_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s rz3: %(message)s", "%H:%M:%S"))
    r3log.addHandler(_r3_h)
    r3log.setLevel(logging.INFO)
    r3log.propagate = False

R3_SURUM = "RZ3 v1.0 (2026-12-03): sektör rüzgârı ABD (Ç313 'ii'), YÖNTEM 3: eş = mom x lik x sg60 üçlüğü + V_ABD + sektörlü + rüzgârsız"
R3_YOL = {"cikti": _KL_R3, "ham": os.environ.get("RZ_HAM", "/root/.kasa/ham/bk"), "kod": os.path.abspath(__file__),
          "rz_kod": Z.RZ_YOL["kod"], "rz_sonuc": os.path.join(_KL_R3, "rz_oyn.json")}
R3_DOSYA = {"onkayit": "RZ3_ON_KAYIT.md", "sayim": "rz3_sayim.json", "sahte": "rz3_sahte.json", "sonuc": "rz3.json", "rapor": "RZ3_RAPOR.md",
            "satir": "rz3_satir.pkl"}

# ================================================================ MÜHÜRLÜ AYAR
R3_ESIK: Dict[str, Any] = {
    "surum": "1.0", "yontem_no": 3, "pazar": "ABD", "donem": ["2016-22", "2023", "2024-26"],
    "kaynak": "olaylar / giriş / r60 / hücreler / tekilleştirme / kriz kesiği: rz_oyn.rz_hazirla (Ç313 'ii' ile aynı fonksiyonlar)",
    "es": {"min_es": 3, "tanim": "aynı giriş günü, aynı momentum beşliği x likidite üçlüsü x sg60 üçlüğü (RZ_OYN rz_kova, bütün 'ok' havuzunda), "
                                 "olay hissesi hariç, r60'ı ölçülebilir, VE (i) kaynak V_ABD (k34 değil), (ii) düzeltilmiş sektör sözlüğünde sektörü "
                                 "var, (iii) rüzgâr bayrağı yok (D9.d9_ruzgar_panel, düzeltilmiş sözlük; eş için d-1 birleşik günü)"},
    "birlesik": "KARAR birleşimi yalnız üç hücrenin (2016-22, 2023, 2024-26) olaylarıyla; dönemsiz olaylar (giriş 2015-08-26..2015-12-31, hiçbir "
                "hücrede değil) dahil hali ayrı BİLGİ satırı (eski birleşik tanım kusuru: Ç313 ve RZ_OYN 'üç hücre birleşik' sayıları bunları da "
                "içeriyordu); plasebo kalibrasyonu da yalnız üç hücre",
    "dusen_esik": 0.15,
    "dusen_kural": "bir hücrede (eski eşle ölçülen olaylardan) düşen pay > %15 ise o hücre için sg60 şartı kaldırılmış eşleme (mom x lik + (i)-(iii)) "
                   "bilgi olarak raporlanır; karar yine üçlü eşlemeyle",
    "saglama": {"tolerans": 1e-9, "eski": "ruzgar_bilinmiyor.json 'ii_duzeltilmis' (n, fark, alt95, üst95, ortanca, sıra)",
                "rz_oyn": "rz_oyn.json 'yeni' hücreleri (n, fark, alt95, üst95)"},
    "karar": dict(Z.RZ_ESIK["karar"]),
    "cetvel_kusur": {"alt_pozitif_pay_esik": 0.10, "yanlilik_esik": 0.005,
                     "tanim": "plasebo (yöntem 3 eşiyle, δ=0) 'birleşik alt uç > 0' payı > %10 YA DA |plasebo birleşik fark ortalaması| > 0,5 puan "
                              "-> gerçek sonucun etiketi 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'; sayılar yine yazılır; bu koşuda başka düzeltme denenmez"},
    "kalibrasyon": {"tekrar": 200, "tohum": 2026, "gomulu": [0.02, 0.035],
                    "plasebo": "her gerçek olay (eski eşle farkı ölçülen) yerine aynı giriş günü, aynı ESKİ hücreden (H), havuzda ve r60'ı ölçülebilir, "
                               "V_ABD kaynaklı, sektörü bilinen, sinyal günü t'de rüzgâr bayrağı olmayan, olay hissesi dışı rastgele hisse; eşleri "
                               "YÖNTEM 3 kuralıyla (plasebo havuzdaysa kendisi hariç); karşılaştırma için RZ_OYN yeni eşiyle de",
                    "olcu": "RZ_OYN §5 aynen (rz_oyn.RZBoot: 2000 ay yeniden örneklemi, tohum 27; hücre + birleşik; mekanik karar)"},
    "ucdeger": {"r60_esik": 20.0},
    "pay": {"yukari": 0.50, "asagi": -1.0 / 3.0, "oynak_sg60": 0.030,
            "tanim": "olaylarda ve yöntem 3 eşlerinde (eş ağırlıklı: bütün eş satırları havuzlanır) r60 >= +0,50, r60 <= -1/3, r60 > 0 payı; hücre "
                     "başına; ayrıca sg60 >= 0,030 olaylarda"},
    "kirp": [0.01, 0.02],
}

R3_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("EVET", "konu bu: eş havuzu olayla aynı evren (V_ABD kaynaklı, sektörlü) ve rüzgârsız + RZ_OYN mom x lik x sg60 üçlüğü; aynı giriş / "
                   "çıkış geometrisi; plasebo 200 tekrar (V_ABD + sektörlü + rüzgârsız, aynı gün aynı hücre); önceden yazılı cetvel kusur eşiği "
                   "(yanlış alarm > %10 ya da |yanlılık| > 0,5 puan -> ÖLÇÜLEMEDİ); sektör momentumu eşlenmez (rüzgârın tanımı, sınır)"),
    "K2": ("EVET", "sg60 ve eş rüzgâr bayrağı d-1 itibarıyla (giriş gününden önce); rz_oyn.rz_gelecek_denetimi 30 olay + 30 eş sg60 kesme denetimi "
                   "(DUR); kaynak / sektör üyeliği statik etiket (sektör listesi bugünkü: sınır); olaylar Ç313 'ii' (d9a_gelecek_denetimi 30 olay TUTTU)"),
    "K3": ("EVET", "OC.oc_veri temiz bar; havuz OC panel 'ok' (geçerli bar şartlı); sg60 geçerli kapanışlardan"),
    "K4": ("EVET", "OC.oc_olay_hazirla 60 gün tekilleştirme (Ç313 ile aynı); ortanca ve sıra da yazılır"),
    "K5": ("EVET", "giriş t+1 açılış, r60 = 60. gün kapanışı / giriş - 1 (OC panel R); değişmedi"),
    "K6": ("EVET", "V_ABD tek kip (fi_k1_veri düzeltilmiş, USD); yöntem 3 eşleri yalnız V_ABD (k34 kaynağı çıkar); r60 > 20 eş satırları ayrıca "
                   "sayılır ve sağlamlık satırında çıkarılır"),
    "K7": ("EVET", "evren bugün işlem görenler (batan yok): getiriler yukarı yanlı; olay ve eş artık aynı kaynaktan (V_ABD); sınır raporda"),
    "K8": ("EVET", "ABD x 3 dönem; n < 30 hücre ters sayılmaz; birleşik n < 30 ÖLÇÜLEMEDİ; tek yöntem değişikliği; düşen olaylar hücre başına; "
                   "bilgi tabloları karar değil"),
    "K9": ("EVET", "R3_ESIK sha + rz3.py / rz_oyn.py / ruzgar_bilinmiyor / OC / D9 / D9A / sr_avr sha + sektor_ABD.csv / V_ABD / k34 sha bu "
                   "dosyada; kos ik_kontrol_kapisi + sha + git işlenmiş denetimi geçmezse durur; kalibrasyon gerçek sonuçtan önce; KÖR DEĞİL "
                   "(Ç313 ve RZ_OYN sonuçları biliniyor); formasyonda 3. yöntem"),
    "K10": ("UYGULANMAZ", "metin / haber ayrıştırma yok; yalnız OHLCV, sektor_ABD.csv (Ç313'te taranmış) ve veri kaynak etiketi"),
    "K11": ("EVET", "satır verisi /root/.kasa/ham/bk/rz3_satir.pkl; öz denetim 2023 ve 2024-26 (n, ort fark) ayrı pandas koduyla + 30 olayda "
                    "yöntem 3 eş ortalaması açık maskeyle; sağlama: eski eş Ç313 'ii' ve RZ_OYN yeni eş rz_oyn.json ile 1e-9 (DUR)"),
    "K12": ("EVET", "etiket yalnız mekanik (ADAY / DÖNEMSEL ADAY / TUTMADI / ÖLÇÜLEMEDİ / ÖLÇÜLEMEDİ (CETVEL KUSURLU)); ADAY İZ değildir; fiyat "
                    "değişimi, işlem kârı değil; mutlak paylar yanında"),
    "K13": ("EVET", "çakışma kapısı _cakisma_kontrol_r3; rz_oyn.py değiştirilmez (içe aktarılır); yasak dosyalar yalnız okunur; .pkl repo dışı; "
                    "e-posta taraması; ağ yok; mühür dizini okunmaz; commit ana modelde"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil; yöntem değişikliği yeniden ölçümü"),
}


class R3Hata(RuntimeError):
    """Durdurucu hata."""


def _r3_yol(ad: str, kl: Optional[str] = None) -> str:
    if kl:
        return os.path.join(kl, R3_DOSYA[ad])
    if ad == "satir":
        return os.path.join(R3_YOL["ham"], R3_DOSYA[ad])
    return os.path.join(R3_YOL["cikti"], R3_DOSYA[ad])


def _r3_jdump(x: Any, yol: str) -> None:
    metin = json.dumps(x, ensure_ascii=False, indent=1, default=Z._rz_json_cevir)
    if Z._RZ_EPOSTA.search(metin):
        raise R3Hata(f"{yol}: e-posta biçimli parça var")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


# ================================================================ 1) HAZIRLIK
def r3_hazirla() -> Dict[str, Any]:
    H_ = Z.rz_hazirla(); PN = H_["PN"]
    H_["vabd"] = np.array([H_["Vd"]["kaynak"][s] == "V_ABD" for s in PN["sembol"]])
    RZb = H_["RP"]["ruzgar"]
    RZp = np.zeros_like(RZb); RZp[1:] = RZb[:-1]                     # d satırı = d-1 günü bayrağı
    H_["RZp"] = RZp
    H_["uygun"] = H_["vabd"][None, :] & H_["sekvar"][None, :] & ~RZp  # yöntem 3 eş evreni (gün x hisse)
    SG = Z.rz_sg60(H_["Vd"], PN); H_["SG"] = SG
    H_["T3"] = Z.rz_kova(SG, PN, 3); H_["T2"] = Z.rz_kova(SG, PN, 2)
    Y = H_["Y"]; trow = H_["RP"]["tarih"].get_indexer(pd.to_datetime(Y.tarih))
    H_["t_ne_dm1"] = int((trow != Y.d.to_numpy(int) - 1).sum())
    return H_


def r3_esle(H_: Dict[str, Any], R: np.ndarray, okR: np.ndarray, sira: bool = True) -> Dict[str, Any]:
    """Eski (OC), RZ_OYN yeni ve yöntem 3 eşleri tek tabloda."""
    PN = H_["PN"]; SG = H_["SG"]; T3 = H_["T3"]; me = R3_ESIK["es"]["min_es"]
    M = Z.rz_esle(H_, R, okR, SG, T3, H_["T2"], sira=sira); X = M["X"]
    d = X.d.to_numpy(int); j = X.j.to_numpy(int)
    ok3 = okR & H_["uygun"]
    G3 = Z.rz_grup(PN, R, SG, T3, 3, ok3); G3b = Z.rz_grup(PN, R, SG, None, 1, ok3)
    e3 = Z.rz_esli(G3, R, SG, PN, d, j, me); e3b = Z.rz_esli(G3b, R, SG, PN, d, j, me)
    X["esli_3"] = e3["esli"]; X["fark_3"] = X.r60 - X.esli_3; X["n_es_3"] = e3["n_es"]; X["sg_es_3"] = e3["es_sg"]
    X["esli_3b"] = e3b["esli"]; X["fark_3b"] = X.r60 - X.esli_3b
    X.loc[X.fark_eski.isna(), ["fark_3", "fark_3b"]] = np.nan
    if sira:
        X["sira_3"] = Z.rz_sira(G3, R, d, j, e3["tamam"])
    X["olay_havuzda_3"] = G3["gec"][d, j]
    return {"X": X, "G3": G3, "Gn": M["Gn"], "ok3": ok3}


# ================================================================ 2) KALİBRASYON
def r3_kalibrasyon(H_: Dict[str, Any], X: pd.DataFrame, R: np.ndarray, okR: np.ndarray, tekrar: Optional[int] = None) -> Dict[str, Any]:
    t0 = time.time(); C = R3_ESIK["kalibrasyon"]; tekrar = tekrar or C["tekrar"]; PN = H_["PN"]; SG = H_["SG"]; me = R3_ESIK["es"]["min_es"]
    E = X[X.fark_eski.notna() & X.donem.isin(R3_ESIK["donem"])].reset_index(drop=True)   # yalnız üç hücre (dönemsiz 2015 olayları hariç)
    trow = H_["RP"]["tarih"].get_indexer(pd.to_datetime(E.tarih))
    parca, say = [], np.zeros(len(E), int)
    for i, (d, j, t) in enumerate(zip(E.d.to_numpy(int), E.j.to_numpy(int), trow)):
        m = (PN["H"][d] == PN["H"][d, j]) & PN["ok"][d] & okR[d] & H_["sekvar"] & H_["vabd"] & ~H_["RP"]["ruzgar"][t]
        m[j] = False
        w = np.where(m)[0]; parca.append(w); say[i] = len(w)
    aday = np.concatenate(parca) if parca else np.zeros(0, int); off = np.r_[0, np.cumsum(say)[:-1]]
    d = E.d.to_numpy(int); don = E.donem.to_numpy(); ay = pd.to_datetime(E.giris).dt.to_period("M").astype(str).to_numpy()
    G = {"yontem3": Z.rz_grup(PN, R, SG, H_["T3"], 3, okR & H_["uygun"]), "rz_oyn": Z.rz_grup(PN, R, SG, H_["T3"], 3, okR)}
    altk = {"uc": np.ones(len(E), bool), **{dn: don == dn for dn in R3_ESIK["donem"]}}
    boot = {k: Z.RZBoot(ay[m]) for k, m in altk.items()}
    rng = np.random.default_rng(C["tohum"]); var = say > 0
    deltalar = [0.0] + list(C["gomulu"])
    kay = {es: {dl: {"alt": 0, "aday": 0, "fark": [], "hucre": {dn: [] for dn in R3_ESIK["donem"]}} for dl in deltalar} for es in G}
    for _ in range(tekrar):
        u = rng.random(len(E))
        p = aday[np.minimum(off + (u * say).astype(int), max(len(aday) - 1, 0))] if len(aday) else np.zeros(len(E), int)
        for es, Gx in G.items():
            k = Gx["KA"][d, p]; ic = Gx["gec"][d, p]; kk = np.maximum(k, 0)
            c = Gx["C"][d, kk] - ic.astype(int); r = R[d, p]
            with np.errstate(all="ignore"):
                f = r - (Gx["S"][d, kk] - np.where(ic, r, 0.0)) / c
            f = np.where(var & (k >= 0) & (c >= me) & np.isfinite(r), f, np.nan)
            for dl in deltalar:
                g = f + dl; hc = []
                for dn in R3_ESIK["donem"]:
                    mu, lo, hi, nn = boot[dn].ci(ay[altk[dn]], g[altk[dn]])
                    hc.append({"donem": dn, "n": nn, "ort_fark": mu, "alt95": lo, "ust95": hi})
                    kay[es][dl]["hucre"][dn].append(mu)
                mu, lo, hi, nn = boot["uc"].ci(ay, g)
                z = Z.SR.sr_z([c_ for c_ in hc if c_["n"] and np.isfinite(c_["ort_fark"])])
                kr = Z.rz_karar({"n": nn, "fark": mu, "alt95": lo, "ust95": hi}, hc, z)
                K_ = kay[es][dl]; K_["alt"] += int(lo > 0); K_["aday"] += int(kr["etiket"] in ("ADAY", "DÖNEMSEL ADAY")); K_["fark"].append(mu)
    out = {"tekrar": tekrar, "olay": int(len(E)), "adaysiz_olay": int((~var).sum()), "aday_ortanca": float(np.median(say)) if len(E) else 0.0}
    for es in kay:
        out[es] = {}
        for dl, K_ in kay[es].items():
            fa = np.array(K_["fark"], float)
            out[es][f"{dl:+.3f}"] = {"alt_pozitif_pay": K_["alt"] / tekrar, "aday_pay": K_["aday"] / tekrar, "fark_ort": float(np.nanmean(fa)),
                                    "fark_sd": float(np.nanstd(fa)),
                                    "hucre_ort": {dn: float(np.nanmean(v)) for dn, v in K_["hucre"].items()}}
    CK = R3_ESIK["cetvel_kusur"]; b = out["yontem3"]["+0.000"]
    out["cetvel_kusurlu"] = bool(b["alt_pozitif_pay"] > CK["alt_pozitif_pay_esik"] or abs(b["fark_ort"]) > CK["yanlilik_esik"])
    out["sure_sn"] = round(time.time() - t0, 1)
    return out


def r3_etiket(mekanik: str, kusurlu: bool) -> str:
    return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)" if kusurlu else mekanik


# ================================================================ 3) PAYLAR
def r3_paylar(H_: Dict[str, Any], X: pd.DataFrame, R: np.ndarray, G3: Dict[str, Any], ok3: np.ndarray) -> Dict[str, Any]:
    P = R3_ESIK["pay"]; PN = H_["PN"]; SG = H_["SG"]
    with np.errstate(invalid="ignore"):
        ind = {"p50": R >= P["yukari"], "m33": R <= P["asagi"], "poz": R > 0}
    m = X.fark_3.notna().to_numpy(); d = X.d.to_numpy(int)[m]; j = X.j.to_numpy(int)[m]; x = X[m]
    ic = G3["gec"][d, j]; k = np.maximum(G3["KA"][d, j], 0); c = G3["C"][d, k] - ic.astype(int)
    es_ind = {}
    for ad, I in ind.items():
        Gi = Z.rz_grup(PN, I.astype(float), SG, H_["T3"], 3, ok3)
        es_ind[ad] = Gi["S"][d, k] - np.where(ic, I[d, j], 0)
    out = {}
    for kume, mk in (("tum", np.ones(len(x), bool)), ("oynak", (x.sg60 >= P["oynak_sg60"]).to_numpy())):
        out[kume] = []
        for dn in R3_ESIK["donem"] + ["2023+2024-26"]:
            md = mk & ((x.donem != "2016-22") if dn == "2023+2024-26" else (x.donem == dn)).to_numpy()
            r = x.r60.to_numpy()[md]
            row = {"donem": dn, "n_olay": int(md.sum()), "n_es": int(c[md].sum())}
            for ad, I in ind.items():
                row[f"olay_{ad}"] = float(np.mean({"p50": r >= P["yukari"], "m33": r <= P["asagi"], "poz": r > 0}[ad])) if md.any() else None
                row[f"es_{ad}"] = float(es_ind[ad][md].sum() / c[md].sum()) if md.any() else None
            out[kume].append(row)
    return out


# ================================================================ 4) SAYIM + ÖN KAYIT
def r3_sayim() -> Dict[str, Any]:
    t0 = time.time(); H_ = r3_hazirla(); PN = H_["PN"]; Y = H_["Y"]
    okR = PN["okR"]; Zr = np.zeros_like(H_["SG"]); me = R3_ESIK["es"]["min_es"]
    Go = Z.rz_grup(PN, Zr, H_["SG"], None, 1, okR); Gn = Z.rz_grup(PN, Zr, H_["SG"], H_["T3"], 3, okR)
    ok3 = okR & H_["uygun"]
    G3 = Z.rz_grup(PN, Zr, H_["SG"], H_["T3"], 3, ok3); G3b = Z.rz_grup(PN, Zr, H_["SG"], None, 1, ok3)
    d = Y.d.to_numpy(int); j = Y.j.to_numpy(int); olc = okR[d, j] & PN["ok"][d, j]
    ne, nn, n3, n3b = (Z.rz_es_say(g, d, j) for g in (Go, Gn, G3, G3b))
    eo = olc & (ne >= me)
    den = Z.rz_gelecek_denetimi(H_, H_["SG"], G3, olc)
    gd = np.unique(d); hv = PN["ok"][gd]
    hucre = {}
    for dn in R3_ESIK["donem"]:
        m = (Y.donem == dn).to_numpy()
        e = int((m & eo).sum()); y3 = int((m & eo & (n3 >= me)).sum())
        hucre[dn] = {"olay": int(m.sum()), "eski_es_tamam": e, "rz_oyn_tamam": int((m & eo & (nn >= me)).sum()), "yontem3_tamam": y3,
                     "dusen_3": e - y3, "dusen_pay_3": (e - y3) / max(e, 1), "sg60siz_3_tamam": int((m & eo & (n3b >= me)).sum()),
                     "es_sayisi_eski": Z._rz_dag(ne[m & eo]), "es_sayisi_rz_oyn": Z._rz_dag(nn[m & eo & (nn >= me)]),
                     "es_sayisi_3": Z._rz_dag(n3[m & eo & (n3 >= me)]),
                     "olay_havuzda_3": int((m & G3["gec"][d, j]).sum()),
                     "bilgi_gerekli": bool((e - y3) / max(e, 1) > R3_ESIK["dusen_esik"])}
    hav = {"ok_hisse_gun_olay_gunleri": int(hv.sum()), "uygun_pay": float((hv & H_["uygun"][gd]).sum() / max(hv.sum(), 1)),
           "vabd_pay": float((hv & H_["vabd"][None, :]).sum() / max(hv.sum(), 1)),
           "sektorlu_pay": float((hv & H_["sekvar"][None, :]).sum() / max(hv.sum(), 1)),
           "ruzgar_pay_d1": float((hv & H_["RZp"][gd]).sum() / max(hv.sum(), 1))}
    dz = ~Y.donem.isin(R3_ESIK["donem"]).to_numpy()
    return {"surum": R3_SURUM, "zaman_utc": Z._rz_simdi(), "olay_toplam": int(len(Y)), "hucre": hucre, "havuz": hav,
            "donemsiz_olay": int((dz & eo).sum()), "donemsiz_giris": [str(pd.Timestamp(Y.giris[dz].min()).date()), str(pd.Timestamp(Y.giris[dz].max()).date())] if dz.any() else [],
            "olay_t_ne_d1": H_["t_ne_dm1"], "olay_vabd": int(H_["vabd"][j].sum()), "olay_sektorlu": int(H_["sekvar"][j].sum()),
            "gelecek_denetimi": den, "sure_sn": round(time.time() - t0, 1), "not": "getiri okunmadı: eş sayıları okR maskesiyle"}


def r3_sha_simdi() -> Dict[str, str]:
    s = Z.rz_sha_simdi(); s.pop("esik"); s.pop("kod")
    s.update({"esik": Z.rz_sha(R3_ESIK), "kod": Z._rz_sha_dosya(R3_YOL["kod"]), "rz": Z._rz_sha_dosya(R3_YOL["rz_kod"])})
    return s


_R3_AD = {"esik": "R3_ESIK_SHA", "kod": "R3_KOD_SHA", "rz": "RZ_OYN_KOD_SHA", "rb": "RB_KOD_SHA", "oc": "OC_KOD_SHA", "d9": "D9_KOD_SHA",
          "d9a": "D9A_KOD_SHA", "sr": "SR_KOD_SHA", "sektor": "SEKTOR_ABD_SHA", "vabd": "V_ABD_SHA", "k34": "K34_YAHOO_SHA"}


def r3_kontrol_tablosu() -> str:
    import IZ_KARNE as IK
    s = ["## KONTROL LİSTESİ (IZ_KARNE.IK_KONTROL; her satır EVET / UYGULANMAZ + kanıt; HAYIR ya da boş = kos çalışmaz)", "",
         "| Kod | Madde | Yanıt | Kanıt (dosya / fonksiyon / sayı) |", "|---|---|---|---|"]
    for k in IK.IK_KONTROL:
        y, kn = R3_KONTROL.get(k["kod"], ("", ""))
        s.append(f"| {k['kod']} | {k.get('ad', '')} | {y} | {kn.replace('|', '/')} |")
    return "\n".join(s)


def r3_onkayit_metni(say: Dict[str, Any], sha: Dict[str, str]) -> str:
    E = R3_ESIK; K = E["karar"]; C = E["kalibrasyon"]; p = Z._p
    s = ["# RZ3 — ÖN KAYIT (sektör rüzgârı ABD; YÖNTEM 3: eş havuzu olayla aynı evrenden ve rüzgârsız; 3 Aralık 2026)", "", R3_SURUM, ""]
    s += [f"- {a}: `{sha[k]}`" for k, a in _R3_AD.items()]
    h = say["hucre"]; hv = say["havuz"]
    s += [f"- ZAMAN (UTC): `{Z._rz_simdi()}`", "",
          "Getiri OKUNMADAN yazıldı. KÖR DEĞİL: Ç313 ve RZ_OYN sonuçları biliniyor. Bu, sektör rüzgârı formasyonunda 3. YÖNTEMDİR (1: Ç313 mom x lik; "
          "2: RZ_OYN + sg60 üçlüğü; 3: bu). Tutan sonuç ADAY'dır, iz değil (ileri test + kasa kuralı). `kos` bu dosya ve rz3.py git'e işlenmemişse, "
          "bir sha tutmazsa ya da kontrol tablosu eksikse durur; çıktı json varsa ikinci kez çalışmaz.", "",
          "## 1. Kusur (yöntem değişikliğinin gerekçesi)", "",
          "- Eş havuzu olayla aynı evrenden değil (K1): olaylar yalnız sektörü bilinen V_ABD hisselerinden; RZ_OYN eş havuzunda k34 (2023 sonrası ~%25) "
          "ve sektörsüz (~%32) hisseler var; rüzgârsız sektörlü plasebo eşlerini +1,0 puan (2023-26 +1,55) geçiyor, yanlış alarm %42,5 (rz_oyn.json).", "",
          "## 2. Yöntem 3 (sabit)", "",
          f"- {E['kaynak']}.", f"- EŞ: {E['es']['tanim']}; en az {E['es']['min_es']} eş; eşi < 3 olan olay düşer ve sayılır.",
          f"- {E['dusen_kural']}.",
          f"- Not: olayların {say['olay_t_ne_d1']} tanesinde sinyal günü t, d-1 birleşik gününden önce (hissenin boşluğu); eş bayrağı d-1'de okunur.",
          f"- SAĞLAMA (önce, DUR şartı): eski eş {E['saglama']['eski']}; RZ_OYN yeni eş {E['saglama']['rz_oyn']}; tolerans 1e-9.",
          "- ÖLÇÜ: r60 eşli fark; ay kümeli bootstrap %95 (SR.sr_birlesik = OC.oc_hucre: 2000, tohum 27); sıra - 0,50; ortanca; birleşimler 2023 + "
          "2024-26 ve üç hücre.",
          f"- ESKİ BİRLEŞİK TANIM KUSURU: Ç313 ve RZ_OYN 'üç hücre birleşik' sayısı dönemi boş {say['donemsiz_olay']} olayı (giriş 2015-08-26..2015-12-31; "
          "hiçbir hücrede değil) da içeriyordu (n 15.193 / 15.174; yalnız üç hücre n 14.946 / 14.927). RZ3'te KARAR birleşimi yalnız üç hücrenin "
          "olaylarıyla; dönemsiz olaylar dahil hali ayrı BİLGİ satırı; eski ve RZ_OYN sayıları da iki haliyle yan yana yazılır; plasebo kalibrasyonu "
          "da yalnız üç hücre.", "",
          "## 3. KARAR (mekanik; kod verir)", "", f"- {K['kural']}.", f"- {K['ADAY']}.", f"- {K['TUTMADI']}.", f"- {K['OLCULEMEDI']}.",
          f"- CETVEL KUSURU (önceden yazılı): {E['cetvel_kusur']['tanim']}.",
          "- Karar yöntem 3 etiketidir; eski ve RZ_OYN etiketleri yanında yazılır.", "",
          "## 4. KALİBRASYON (aynı koşuda, gerçek yöntem 3 sonucundan ÖNCE; json'a yazılır)", "",
          f"- Plasebo: {C['plasebo']}.", f"- {C['tekrar']} tekrar, tohum {C['tohum']}; ölçü: {C['olcu']}; gömülü +2 ve +3,5 puan (yakalama).", "",
          "## 5. BİLGİ (karar değil)", "",
          "- Hücre tablosu eski / RZ_OYN yeni / yöntem 3 yan yana (n, fark [%95], sıra - 0,5, ortanca); 2023 + 2024-26; olayın sg60 üçlüğüne göre fark; "
          "her hücrede r60 üst %1 ve %2 çıkınca birleşik; r60 > 20 eş satırları çıkınca.",
          f"- MUTLAK PAYLAR: {E['pay']['tanim']}.", "",
          "## 6. Sınırlar", "",
          "- Evren bugün işlem görenler (batan yok; yukarı yanlı). Sektör listesi ve kaynak etiketi bugünkü. Sektör momentumu eşlenmez.",
          "- Eş evreni daralır (sektörlü V_ABD, rüzgârsız): eş sayısı düşer; düşen olaylar sayılır.", "",
          "## 7. SAYIM (getiri yok; rz3_sayim.json)", "",
          f"- Olay {say['olay_toplam']} (V_ABD kaynaklı {say['olay_vabd']}, sektörlü {say['olay_sektorlu']}). Olay günlerinde havuz (ok) hisse-günlerinin "
          f"{p(hv['vabd_pay'])}'i V_ABD, {p(hv['sektorlu_pay'])}'i sektörlü, {p(hv['ruzgar_pay_d1'])}'inde d-1 rüzgâr bayrağı; yöntem 3'e uygun pay "
          f"{p(hv['uygun_pay'])}. sg60 gelecek denetimi {say['gelecek_denetimi']['olay']} olay + {say['gelecek_denetimi']['es']} eş TUTTU.", "",
          "| Hücre | olay | eski eş tamam | RZ_OYN tamam | yöntem 3 tamam | düşen (pay) | sg60'sız (i)-(iii) tamam | eş ortanca eski / RZ_OYN / y3 | y3 p10 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for dn in E["donem"]:
        x = h[dn]
        s.append(f"| ABD {dn} | {x['olay']} | {x['eski_es_tamam']} | {x['rz_oyn_tamam']} | {x['yontem3_tamam']} | {x['dusen_3']} ({p(x['dusen_pay_3'])}) | "
                 f"{x['sg60siz_3_tamam']} | {x['es_sayisi_eski'].get('ortanca', '-')} / {x['es_sayisi_rz_oyn'].get('ortanca', '-')} / "
                 f"{x['es_sayisi_3'].get('ortanca', '-')} | {x['es_sayisi_3'].get('p10', '-')} |")
    s += ["", "%15 eşiği aşan hücre: " + (", ".join(dn for dn in E["donem"] if h[dn]["bilgi_gerekli"]) or "yok") + ".", "", r3_kontrol_tablosu(), ""]
    return "\n".join(s)


def r3_say() -> str:
    if os.path.exists(_r3_yol("sonuc")):
        raise R3Hata("sonuç json'u zaten var")
    say = r3_sayim(); metin = r3_onkayit_metni(say, r3_sha_simdi())
    if Z._RZ_EPOSTA.search(metin):
        raise R3Hata("ön kayıtta e-posta biçimli parça var")
    with open(_r3_yol("onkayit"), "w", encoding="utf-8") as f:
        f.write(metin)
    _r3_jdump(say, _r3_yol("sayim"))
    r3log.info("ön kayıt yazıldı (%.0f sn)", say["sure_sn"])
    return _r3_yol("onkayit")


# ================================================================ 5) SAHTE
def r3_sahte_R(H_: Dict[str, Any]) -> np.ndarray:
    """Sentetik r60: 4 x (sg60 - gün ortancası) - 0,03 x k34 - 0,02 x sektörsüz + 0,12 x N(0,1) (tohum 98). Gerçek r60 kullanılmaz."""
    PN = H_["PN"]; SG = H_["SG"]; rng = np.random.default_rng(98)
    with np.errstate(all="ignore"):
        med = np.nanmedian(np.where(PN["ok"], SG, np.nan), axis=1)
    sgd = np.nan_to_num(SG - med[:, None], nan=0.0)
    ev = -0.03 * (~H_["vabd"]).astype(float)[None, :] - 0.02 * (~H_["sekvar"]).astype(float)[None, :]
    return np.where(PN["okR"], 4.0 * sgd + ev + 0.12 * rng.standard_normal(SG.shape), np.nan)


def r3_birim() -> List[Dict[str, Any]]:
    out = Z.rz_karar_birim()
    for kus, mek, bek in ((True, "ADAY", "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"), (False, "DÖNEMSEL ADAY", "DÖNEMSEL ADAY"), (True, "TUTMADI", "ÖLÇÜLEMEDİ (CETVEL KUSURLU)")):
        e = r3_etiket(mek, kus); out.append({"beklenen": bek, "cikan": e, "tamam": e == bek})
    if not all(o["tamam"] for o in out):
        raise R3Hata(f"birim test tutmadı: {out}")
    CK = R3_ESIK["cetvel_kusur"]
    for a, b, bek in ((0.11, 0.0, True), (0.05, 0.006, True), (0.05, -0.006, True), (0.05, 0.004, False)):
        if bool(a > CK["alt_pozitif_pay_esik"] or abs(b) > CK["yanlilik_esik"]) != bek:
            raise R3Hata("cetvel kusur eşiği birim testi tutmadı")
    return out


def r3_sahte() -> Dict[str, Any]:
    t0 = time.time()
    if os.path.exists(_r3_yol("sonuc")):
        raise R3Hata("sonuç json'u zaten var")
    birim = r3_birim()
    H_ = r3_hazirla(); Rs = r3_sahte_R(H_); okR = H_["PN"]["okR"]
    M = r3_esle(H_, Rs, okR, sira=False); X = M["X"][M["X"].donem.isin(R3_ESIK["donem"])]
    am = r3_acik_maske(H_, X, Rs, okR, 30, 5)
    out: Dict[str, Any] = {"surum": R3_SURUM, "zaman_utc": Z._rz_simdi(), "birim": birim, "model": r3_sahte_R.__doc__, "acik_maske": am}
    for ad, dl in (("sifir", 0.0), ("gomulu_5puan", 0.05)):
        W = X.copy()
        for c in ("fark_eski", "fark_yeni", "fark_3", "r60"):
            W[c] = W[c] + dl
        out[ad] = {}
        for ad2, fk in (("eski", "fark_eski"), ("rz_oyn", "fark_yeni"), ("yontem3", "fark_3")):
            _h, _b2, B3, _z, k = Z.rz_hucre_tablo(W, fk, None)
            out[ad][ad2] = {"birlesik": B3, "karar": k["etiket"]}
    out["kalibrasyon_sahte_20"] = r3_kalibrasyon(H_, X, Rs, okR, tekrar=20)
    out["sure_sn"] = round(time.time() - t0, 1)
    _r3_jdump(out, _r3_yol("sahte"))
    r3log.info("sahte bitti: sıfır %s; gömülü %s; plasebo y3 yanlılık %.4f alarm %.2f", {k: v["karar"] for k, v in out["sifir"].items()},
               {k: v["karar"] for k, v in out["gomulu_5puan"].items()}, out["kalibrasyon_sahte_20"]["yontem3"]["+0.000"]["fark_ort"],
               out["kalibrasyon_sahte_20"]["yontem3"]["+0.000"]["alt_pozitif_pay"])
    return out


def r3_acik_maske(H_: Dict[str, Any], X: pd.DataFrame, R: np.ndarray, okR: np.ndarray, n: int, tohum: int) -> Dict[str, Any]:
    """Ayrı kod: yöntem 3 eş ortalaması açık maskeyle (aynı gün, H, T3; ok, okR; V_ABD; sektörlü; d-1 rüzgârsız; hisse hariç)."""
    PN = H_["PN"]; T3 = H_["T3"]; V = H_["Vd"]["kaynak"]; ix = np.where(X.fark_3.notna().to_numpy())[0]
    rng = np.random.default_rng(tohum); sec = rng.choice(ix, min(n, len(ix)), replace=False); mx = 0.0
    kay = np.array([V[s] == "V_ABD" for s in PN["sembol"]])
    for i in sec:
        d, j = int(X.d.iloc[i]), int(X.j.iloc[i])
        m = (PN["H"][d] == PN["H"][d, j]) & (T3[d] == T3[d, j]) & PN["ok"][d] & okR[d] & kay & H_["sekvar"] & ~H_["RP"]["ruzgar"][d - 1]
        m[j] = False
        mx = max(mx, abs(float(R[d, m].mean()) - float(X.esli_3.iloc[i])))
    if mx > 1e-12:
        raise R3Hata(f"yöntem 3 açık maske denetimi tutmadı ({mx})")
    return {"olay": int(len(sec)), "maks_fark": mx}


# ================================================================ 6) KAPI + KOŞU
def r3_kapi() -> Dict[str, Any]:
    yol = _r3_yol("onkayit")
    if not os.path.exists(yol):
        raise R3Hata("ön kayıt yok (önce `say`)")
    import IZ_KARNE as IK
    try:
        kk = IK.ik_kontrol_kapisi(yol)
    except RuntimeError as ex:
        raise R3Hata(str(ex))
    metin = open(yol, encoding="utf-8").read(); simdi = r3_sha_simdi()
    for k, a in _R3_AD.items():
        m = re.search(rf"{a}:\s*`([0-9a-f]{{64}})`", metin)
        if not m or m.group(1) != simdi[k]:
            raise R3Hata(f"{a} sha yok / tutmuyor: koşu DURDU")
    try:
        g1 = Z.OC._oc_git_islenmis(yol); g2 = Z.OC._oc_git_islenmis(R3_YOL["kod"])
    except Z.OC.OCHata as ex:
        raise R3Hata(str(ex))
    return {"kontrol": kk["gecti"], "git_onkayit": g1, "git_kod": g2}


def _r3_hucre_karsilastir(h: List[Dict[str, Any]], ref: List[Dict[str, Any]], anahtar: Tuple[str, ...]) -> bool:
    r = {x["donem"]: x for x in ref}; tol = R3_ESIK["saglama"]["tolerans"]
    return len(h) == 3 and all(int(c["n"]) == r[c["donem"]]["n"] and all(abs(c[k] - r[c["donem"]][k]) < tol for k in anahtar) for c in h)


def r3_kos(prova_kl: Optional[str] = None) -> Dict[str, Any]:
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    yol = {k: _r3_yol(k, prova_kl) for k in ("sonuc", "rapor", "satir")}
    if os.path.exists(yol["sonuc"]):
        raise R3Hata(f"çıktı zaten var: {yol['sonuc']}")
    if prova_kl:
        if os.path.abspath(prova_kl).startswith(os.path.abspath(Z.KOK_RZ)):
            raise R3Hata("prova klasörü repo içinde olamaz")
        os.makedirs(prova_kl, exist_ok=True)
        kapi = {"kontrol": "PROVA", "git_onkayit": {"commit": "PROVA-------", "commit_zamani": "-"}}
    else:
        kapi = r3_kapi()
    kos_zaman = Z._rz_simdi(); r3log.info("kapı geçti: %s", kapi["git_onkayit"])
    H_ = r3_hazirla(); PN = H_["PN"]
    if prova_kl:
        PN = dict(PN); PN["R"] = r3_sahte_R(H_); H_["PN"] = PN
    R = PN["R"]; okR = PN["okR"]
    M = r3_esle(H_, R, okR, sira=True); X = M["X"]
    # SAĞLAMA
    Xo = Z.OC.oc_esli(PN, H_["Y"])
    dif = float(np.nanmax(np.abs(Xo.fark.to_numpy(float) - X.fark_eski.to_numpy(float))))
    X3 = X[X.donem.isin(R3_ESIK["donem"])]
    ho, B2o, B3o, zo, ko = Z.rz_hucre_tablo(X3, "fark_eski", "sira_eski")
    hn, B2n, B3n, zn, kn = Z.rz_hucre_tablo(X3, "fark_yeni", "sira_yeni")
    dahil = {"eski": Z._rz_birlesik(X, "fark_eski"), "rz_oyn": Z._rz_birlesik(X, "fark_yeni"), "yontem3": Z._rz_birlesik(X, "fark_3"),
             "donemsiz_olay": int((~X.donem.isin(R3_ESIK["donem"]) & X.fark_eski.notna()).sum())}
    rb = json.load(open(Z.RZ_YOL["rb_sonuc"], encoding="utf-8"))["ii_duzeltilmis"]["hucre"]
    rz = json.load(open(R3_YOL["rz_sonuc"], encoding="utf-8"))["yeni"]["hucre"]
    hoo = [dict(c, sira=(c["sira_eksi_050"] + 0.5)) for c in ho]
    sag = {"eski_ii": _r3_hucre_karsilastir(hoo, rb, ("ort_fark", "alt95", "ust95", "medyan_fark", "sira")),
           "rz_oyn_yeni": _r3_hucre_karsilastir(hn, rz, ("ort_fark", "alt95", "ust95")), "oc_esli_maks_fark": dif}
    r3log.info("sağlama: %s", sag)
    if not prova_kl and not (sag["eski_ii"] and sag["rz_oyn_yeni"] and dif < 1e-12):
        raise R3Hata(f"sağlama tutmadı: {sag}: DUR")
    den = Z.rz_gelecek_denetimi(H_, H_["SG"], M["G3"], (okR & PN["ok"])[X.d.to_numpy(int), X.j.to_numpy(int)])
    # KALİBRASYON (önce)
    kal = r3_kalibrasyon(H_, X, R, okR)
    r3log.info("kalibrasyon: y3 alarm %.3f yanlılık %.4f kusurlu %s", kal["yontem3"]["+0.000"]["alt_pozitif_pay"],
               kal["yontem3"]["+0.000"]["fark_ort"], kal["cetvel_kusurlu"])
    # ÖLÇÜM
    h3, B23, B33, z3, k3 = Z.rz_hucre_tablo(X3, "fark_3", "sira_3")
    etiket = r3_etiket(k3["etiket"], kal["cetvel_kusurlu"])
    dusen, sgsiz = {}, {}
    for dn in R3_ESIK["donem"]:
        x = X[(X.donem == dn) & X.fark_eski.notna()]
        dusen[dn] = {"eski_n": int(len(x)), "dusen": int(x.fark_3.isna().sum()), "pay": float(x.fark_3.isna().mean()) if len(x) else None}
        if dusen[dn]["pay"] is not None and dusen[dn]["pay"] > R3_ESIK["dusen_esik"]:
            b = Z._rz_birlesik(X[X.donem == dn], "fark_3b"); sgsiz[dn] = {k: b.get(k) for k in ("n", "fark", "alt95", "ust95", "medyan")}
    uc = []
    for u in (0, 1, 2):
        x = X3[X3.uc == u]; b = Z._rz_birlesik(x, "fark_3"); uc.append({"uc": u, **{k: b.get(k) for k in ("n", "fark", "alt95", "ust95")}})
    kirp = {}
    for p in R3_ESIK["kirp"]:
        parca = [X3[(X3.donem == dn) & X3.fark_3.notna()] for dn in R3_ESIK["donem"]]
        parca = [x[x.r60 < x.r60.quantile(1 - p)] for x in parca if len(x)]
        kirp[f"{p:.2f}"] = Z._rz_birlesik(pd.concat(parca), "fark_3")
    with np.errstate(invalid="ignore"):
        ok3b = M["ok3"] & ~(R > R3_ESIK["ucdeger"]["r60_esik"])
    Gu = Z.rz_grup(PN, R, H_["SG"], H_["T3"], 3, ok3b)
    eu = Z.rz_esli(Gu, R, H_["SG"], PN, X.d.to_numpy(int), X.j.to_numpy(int), R3_ESIK["es"]["min_es"])
    Xu = X.assign(fark_u=X.r60 - eu["esli"]); Xu.loc[X.fark_eski.isna(), "fark_u"] = np.nan; Xu = Xu[Xu.donem.isin(R3_ESIK["donem"])]
    _hu, _bu2, Bu3, _zu, ku = Z.rz_hucre_tablo(Xu, "fark_u", None)
    with np.errstate(invalid="ignore"):
        buy = (R > R3_ESIK["ucdeger"]["r60_esik"]) & M["ok3"]
    nbu = int(sum(buy[d][M["G3"]["KA"][d] == M["G3"]["KA"][d, j]].sum() for d, j in zip(X.d[X.fark_3.notna()], X.j[X.fark_3.notna()])))
    pay = r3_paylar(H_, X3, R, M["G3"], M["ok3"])
    os.makedirs(os.path.dirname(yol["satir"]), exist_ok=True)
    if os.path.abspath(yol["satir"]).startswith(os.path.abspath(Z.KOK_RZ)):
        raise R3Hata("satır dosyası repo içine yazılamaz")
    X.to_pickle(yol["satir"])
    R_ = pd.read_pickle(yol["satir"]); oz = []
    for dn in ("2023", "2024-26"):
        f = (R_.loc[R_.donem == dn, "r60"] - R_.loc[R_.donem == dn, "esli_3"]).dropna(); oz.append({"donem": dn, "n": int(len(f)), "fark": float(f.mean())})
    oz_esit = all(o["n"] == c["n"] and abs(o["fark"] - c["ort_fark"]) < 1e-9 for o in oz for c in h3 if c["donem"] == o["donem"])
    am = r3_acik_maske(H_, X, R, okR, 30, 13)
    S = {"surum": R3_SURUM, "kapi": kapi, "kos_zaman_utc": kos_zaman, "esik_sha": Z.rz_sha(R3_ESIK), "saglama": sag, "gelecek_denetimi": den,
         "kalibrasyon": kal, "eski": {"hucre": ho, "b2": B2o, "b3": B3o, "z": zo, "karar": ko["etiket"]},
         "rz_oyn": {"hucre": hn, "b2": B2n, "b3": B3n, "z": zn, "karar": kn["etiket"]},
         "yontem3": {"hucre": h3, "b2": B23, "b3": B33, "z": z3, "karar_mekanik": k3, "etiket": etiket},
         "birlesik_donemsiz_dahil_bilgi": dahil, "dusen": dusen, "sg60siz": sgsiz, "uc": uc, "kirp": kirp, "ucdeger": {"es_satiri": nbu, "b3": Bu3, "karar": ku["etiket"]},
         "paylar": pay, "olay_t_ne_d1": H_["t_ne_dm1"], "oz_denetim": {"hucre": oz, "esit": bool(oz_esit), "acik_maske": am},
         "karar": etiket, "satir": yol["satir"], "sure_sn": round(time.time() - t0, 1)}
    if prova_kl:
        S["PROVA"] = "sentetik r60; gerçek sonuç DEĞİL"
    _r3_jdump(S, yol["sonuc"]); rapor = r3_rapor(S, yol["rapor"])
    r3log.info("koşu tamam: %s (%.0f sn)", etiket, time.time() - t0)
    return {"sonuc": S, "rapor": rapor}


# ================================================================ 7) RAPOR
def r3_rapor(J: Dict[str, Any], hedef: str) -> str:
    y, p = Z._y, Z._p

    def ga(b: Dict[str, Any], fk: str = "fark") -> str:
        return f"{y(b.get(fk))} [{y(b.get('alt95'))}; {y(b.get('ust95'))}]"
    K = J["kalibrasyon"]; k0 = K["yontem3"]["+0.000"]; E3 = J["yontem3"]
    s = ["# RZ3 — RAPOR (sektör rüzgârı ABD; yöntem 3: eş havuzu V_ABD + sektörlü + rüzgârsız + mom x lik x sg60)", "",
         f"Koşu {J['kos_zaman_utc']}; ön kayıt commit {J['kapi']['git_onkayit']['commit'][:12]}; süre {J['sure_sn']} sn. Formasyonda 3. yöntem.", "",
         f"## KARAR: **{J['karar']}** (mekanik: {E3['karar_mekanik']['etiket']}; eski eş {J['eski']['karar']}; RZ_OYN {J['rz_oyn']['karar']})", "",
         f"- Yöntem 3 üç hücre: n {E3['b3']['n']}, {ga(E3['b3'])} puan; 2023 + 2024-26: n {E3['b2']['n']}, {ga(E3['b2'])}. Ters hücre: "
         f"{E3['karar_mekanik']['ters_hucre'] or 'yok'}; z {('%.2f' % E3['z']['z']) if E3['z'].get('z') is not None else '-'}.",
         f"- Kalibrasyon (önce koştu; 200 plasebo): yöntem 3 'alt uç > 0' payı {p(k0['alt_pozitif_pay'])} (eşik %10), yanlılık {y(k0['fark_ort'])} puan "
         f"(eşik 0,5; sd {y(k0['fark_sd'])}); hücre başına yanlılık " + ", ".join(f"{dn} {y(v)}" for dn, v in k0["hucre_ort"].items())
         + f". Cetvel kusurlu: {'EVET' if K['cetvel_kusurlu'] else 'HAYIR'}.",
         f"- Yakalama (yöntem 3): +2 puan {p(K['yontem3']['+0.020']['alt_pozitif_pay'])}, +3,5 puan {p(K['yontem3']['+0.035']['alt_pozitif_pay'])}. "
         f"Aynı plasebo RZ_OYN eşiyle: alarm {p(K['rz_oyn']['+0.000']['alt_pozitif_pay'])}, yanlılık {y(K['rz_oyn']['+0.000']['fark_ort'])}.",
         "- ADAY İZ değildir.", "",
         "## Hücreler (r60 eşli fark, puan; [%95]; sıra-0,5 x100; ortanca)", "",
         "| Hücre | eski (Ç313) | RZ_OYN | yöntem 3 | y3 sıra-0,5 | y3 ortanca |", "|---|---|---|---|---|---|"]
    for a, b, c in zip(J["eski"]["hucre"], J["rz_oyn"]["hucre"], E3["hucre"]):
        s.append(f"| ABD {a['donem']} | n {a['n']} {ga(a, 'ort_fark')} | n {b['n']} {ga(b, 'ort_fark')} | n {c['n']} {ga(c, 'ort_fark')} | "
                 f"{y(c['sira_eksi_050'], 1)} | {y(c['medyan_fark'])} |")
    s.append(f"| 2023+24-26 | {ga(J['eski']['b2'])} | {ga(J['rz_oyn']['b2'])} | {ga(E3['b2'])} | | |")
    s.append(f"| üç hücre (karar) | n {J['eski']['b3']['n']} {ga(J['eski']['b3'])} | n {J['rz_oyn']['b3']['n']} {ga(J['rz_oyn']['b3'])} | "
             f"n {E3['b3']['n']} {ga(E3['b3'])} | | |")
    Dh = J["birlesik_donemsiz_dahil_bilgi"]
    s.append(f"| + dönemsiz {Dh['donemsiz_olay']} (bilgi; eski tanım) | n {Dh['eski']['n']} {ga(Dh['eski'])} | n {Dh['rz_oyn']['n']} {ga(Dh['rz_oyn'])} | "
             f"n {Dh['yontem3']['n']} {ga(Dh['yontem3'])} | | |")
    s += ["", "## Mutlak paylar (olay / yöntem 3 eşleri, eş ağırlıklı)", "",
          "| Küme | Hücre | n olay | r60 >= +%50 | r60 <= -%33 | r60 > 0 |", "|---|---|---|---|---|---|"]
    for kume in ("tum", "oynak"):
        for r in J["paylar"][kume]:
            s.append(f"| {'hepsi' if kume == 'tum' else 'oynak (sg60 >= 0,030)'} | {r['donem']} | {r['n_olay']} | {p(r['olay_p50'])} / {p(r['es_p50'])} | "
                     f"{p(r['olay_m33'])} / {p(r['es_m33'])} | {p(r['olay_poz'])} / {p(r['es_poz'])} |")
    s += ["", "## Bilgi", "",
          "- sg60 üçlüğüne göre (yöntem 3, üç hücre): " + "; ".join(f"{['düşük', 'orta', 'yüksek'][u['uc']]} n {u['n']} {ga(u)}" for u in J["uc"]) + ".",
          "- Üst uç çıkınca (yöntem 3, üç hücre): " + "; ".join(f"üst %{float(k) * 100:.0f} {ga(v)}" for k, v in J["kirp"].items()) + ".",
          f"- r60 > 20 eş satırı (yöntem 3 havuzlarında) {J['ucdeger']['es_satiri']}; çıkarılınca üç hücre {ga(J['ucdeger']['b3'])} ({J['ucdeger']['karar']}).",
          "- Düşen olay (eşi < 3): " + "; ".join(f"{dn} {v['dusen']} / {v['eski_n']} ({p(v['pay'])})" for dn, v in J["dusen"].items())
          + ". sg60'sız eşleme (düşen > %15): " + ("; ".join(f"{dn} n {v.get('n')} {ga(v)}" for dn, v in J["sg60siz"].items()) or "gerekmedi") + ".",
          f"- Sinyal günü t ile d-1 farklı olay: {J['olay_t_ne_d1']}.", "",
          "## Denetim", "",
          f"- Sağlama: eski eş = Ç313 'ii' {J['saglama']['eski_ii']}; RZ_OYN yeni = rz_oyn.json {J['saglama']['rz_oyn_yeni']}; OC.oc_esli maks fark "
          f"{J['saglama']['oc_esli_maks_fark']:.1e}. sg60 gelecek denetimi {J['gelecek_denetimi']['olay']} olay + {J['gelecek_denetimi']['es']} eş TUTTU.",
          "- Öz denetim (satır dosyası, ayrı kod): " + "; ".join(f"{o['donem']} n {o['n']} {y(o['fark'], 3)}" for o in J["oz_denetim"]["hucre"])
          + f"; birebir {J['oz_denetim']['esit']}; açık maske {J['oz_denetim']['acik_maske']['olay']} olay (maks {J['oz_denetim']['acik_maske']['maks_fark']:.1e}).", "",
          "## Sınırlar", "", "- Evren bugün işlem görenler (batan yok; yukarı yanlı). Sektör listesi bugünkü; sektör momentumu eşlenmez.", ""]
    metin = "\n".join(s)
    if Z._RZ_EPOSTA.search(metin):
        raise R3Hata("raporda e-posta biçimli parça var")
    with open(hedef, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ================================================================ 8) ÇAKIŞMA KAPISI
def _cakisma_kontrol_r3(_once=_CK_ONCE_R3, _dosya="rz3.py"):
    g = globals()
    atla = ("_CK_ONCE_R3", "_cakisma_kontrol_r3", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "warnings", "Z", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_r3()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=R3_SURUM)
    ap.add_argument("komut", choices=["say", "sahte", "prova", "kos"])
    ap.add_argument("--klasor", default=None)
    a = ap.parse_args()
    try:
        if a.komut == "say":
            print(r3_say())
        elif a.komut == "sahte":
            o = r3_sahte()
            print(json.dumps({k: o[k] for k in ("sifir", "gomulu_5puan", "acik_maske")}, ensure_ascii=False, default=Z._rz_json_cevir)[:3000])
            print(json.dumps(o["kalibrasyon_sahte_20"], ensure_ascii=False, default=Z._rz_json_cevir)[:2000])
        elif a.komut == "prova":
            if not a.klasor:
                raise R3Hata("--klasor gerekli")
            print(r3_kos(a.klasor)["rapor"])
        else:
            print(r3_kos()["rapor"])
    except (R3Hata, Z.RZHata, Z.RB.RBHata, Z.OC.OCHata, Z.D9.D9Hata, Z.D9A.D9AHata) as ex:
        r3log.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        r3log.exception("beklenmeyen hata: %s", ex); sys.exit(2)
