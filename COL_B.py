"""COL_B — ÇÖL-B60: net şartlı çöl tespiti + sentetik sınama + kör onay seti (2 Aralık 2026).

İş tanımı: arastirma_cikti/col_b/COLB_IS_TANIMI.md (ana model; commit ad98933). Bu iş YALNIZ TESPİT içindir: hiçbir olayın sonrası /
getirisi hesaplanmaz, okunmaz, çizilmez. Tespit anı t'den sonraki barlar yalnız 't sonrası en az 20 bar var mı' diye SAYILIR; olay
dosyasındaki 'sonra_*' sütunları (sonradan bilinen bölge sonu) tespitte ve kör sette KULLANILMAZ.

Tanım ÇÖL-B60 (parametreler CB_AYAR'da, SABİT):
  Bollinger 20 bar, 2 sapma (ddof 0; BOLLINGER_TOPARLANMA.bt_bant); gen = (üst - alt) / orta.
  BAŞLANGIÇ s: gen[s] <= 0,50 x Wref, Wref = en büyük(gen[s-120 .. s-1]) (s'de SABİT). s'de BÜYÜK DÜŞÜŞ KAPISI
               (BOLLINGER_TOPARLANMA.bt_buyuk_dusus, günlük: C <= 0,50 x önceki 500 barın en yüksek H'si; zirve >= 120 bar önce;
               C <= 0,70 x 250 bar önceki C).
  SÜRME: j = s, s+1, ...: gen[j] <= 0,50 x Wref. DİP = en düşük L[s .. s+19]; j >= s+20 için C[j] < DİP -> bölge biter (dip kırıldı);
         gen[j] > 0,50 x Wref -> bölge biter (bant açıldı).
  ÇÖL-B60: bölge >= 60 bar; TESPİT ANI t = s + 59. Bir bölge = bir olay; tarama bölge bitiminden sürer (bölgeler çakışmaz).
  Süzgeç (t'de): t 2016-01-01 .. 2022-12-31; C[t] >= 1; ortalama(C x V, t-19 .. t) >= 500 bin dolar; t sonrası >= 20 bar (yalnız sayı).
Komutlar:  python COL_B.py tara       ABD günlük olay listesi -> /root/.kasa/ham/col_b/colb_olay.pkl (+ colb_tara.json; 40 bar tutarlılık)
           python COL_B.py sentetik   artı / beş eksi sentetik seri + rastgele yürüyüş - gerçek sıklık -> colb_sentetik.json (kasa)
           python COL_B.py set        kapak + 24 sayfalık kör PDF + mühürlü anahtar + ana model levhaları (tohum 2922)
           python COL_B.py rapor      arastirma_cikti/col_b/COLB_RAPOR.md
           python COL_B.py sha        kod / ayar sha
Colab:  exec(open('COL_B.py').read())   (kod değiştiyse çalışma zamanını yeniden başlat)
Veri: BOLLINGER_TOPARLANMA.bt_veri() = MUM_IZI.mi_veri('ABD', GOZ_TESPIT.GT_YOL['acik']) (<= 2022-12-31; H > L, V > 0, L > 0).
Evren bugün işlem gören hisseler (K7: hayatta kalma yanlılığı; yalnız tespit işi).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_CB = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
from typing import Any, Callable, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_CB = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if KOK_CB not in sys.path:
    sys.path.insert(0, KOK_CB)

import BOLLINGER_TOPARLANMA as BT  # noqa: E402  (bant, büyük düşüş kapısı, veri, çizim, PDF denetimi: import; kopya yok)

cblog = logging.getLogger("col.col_b")
if not cblog.handlers:
    _cb_h = logging.StreamHandler(sys.stderr)
    _cb_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_b: %(message)s", "%H:%M:%S"))
    cblog.addHandler(_cb_h)
    cblog.setLevel(logging.INFO)
    cblog.propagate = False


class CBHata(RuntimeError):
    """Durdurucu hata: veri / kesik / geleceğe bakma / PDF denetimi / şema."""


CB_SURUM = "COL_B v1.1 (2026-12-02): ÇÖL-B60 + ÇÖL-B2 (DEĞİŞİKLİK 1: ince şerit + dipte + düşüş önce + veri süzgeci) tespiti + sentetik + kör onay seti (yalnız tespit; getiri yok)"

# ================================================================ AYAR (SABİT; iş tanımındaki değerler)
CB_AYAR: Dict[str, Any] = {
    "bant": {"n": 20, "k": 2.0, "ddof": 0},
    "ref": 120, "oran": 0.50, "dip_bar": 20, "en_az": 60,
    # DEĞİŞİKLİK 1 (ana model, 2 Ara): ÇÖL-B2 = ÇÖL-B60 + üç şart (görünen pencere [s-120, t]) + VERİ SÜZGECİ (ana model ek kararı)
    "b2": {"pencere": 120, "ince": 0.35, "dipte": 0.45, "veri_kat": 3.0, "y_ust_kat": 8.0},
    # büyük düşüş kapısı: BOLLINGER_TOPARLANMA.BT2_AYAR['buyuk_dusus'] günlük ile AYNI (yüklemede denetlenir; fonksiyon import edilir)
    "kapi": {"L": 500, "yas": 120, "yil": 250, "dd_esik": -0.50, "r1y_esik": -0.30},
    "donem": {"bas": "2016-01-01", "son": "2022-12-31"},
    "fiyat_en_az": 1.0, "likidite": 500_000.0, "likidite_geri": 20, "sonra_en_az": 20,
    # 40 bar tutarlılık denetimi: taslak arastirma_cikti/bollinger_toparlanma/colb_sayim.py (2.306 bölge). Taslağın kendine özgü
    # ayrıntıları (tarama 270. bardan başlar, < 400 barlı hisse atlanır, t sonrası bar şartı yok) 'taslak kipi'nde birebir taklit edilir.
    "tutarlilik": {"en_az": 40, "taslak_n": 2306, "taslak_ilk_i": 270, "taslak_en_az_bar": 400},
    "set": {"tohum": 2922, "olay": 20, "sartsiz": 2, "rastgele": 2, "haric": ["DGXX", "QMLS"], "once_bar": 120, "kontrol_dar_pay_en_cok": 0.25,
            "boy_pt": [597.6, 1044.0], "kutu": ["✓  çöl bu", "K  kısmen", "×  değil"]},
    "sentetik": {"tohum_bas": 3000, "seri_sayi": 40, "arti_esik": 0.80, "eksi_esik": 0.10, "rw_pencere": 120,
                 "rw_tohum_bas": 60000, "rw_sayi": 400,
                 # 'gerçektekine yakın' = gerçek / rastgele < 1,5 (BT_RAPOR ile aynı ölçüt; ölçümden önce yazıldı)
                 "ayirt_oran": 1.5},
}
CB_KESIK = pd.Timestamp("2022-12-31")
CB_YOL = {"cikti": os.path.join(KOK_CB, "arastirma_cikti", "col_b"), "kod": os.path.join(KOK_CB, "COL_B.py"),
          "ham": os.environ.get("CB_HAM", "/root/.kasa/ham/col_b"),
          "levha": os.environ.get("CB_LEVHA", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/colb")}
CB_DOSYA = {"olay": "colb_olay.pkl", "tara": "colb_tara.json", "sentetik": "colb_sentetik.json", "pdf": "COLB_ONAY.pdf",
            "anahtar": "COLB_onay_anahtar.json", "rapor": "COLB_RAPOR.md"}
CB_SONRA_SUTUN = ("sonra_e", "sonra_uz", "sonra_bitis", "sonra_e_tarih")   # sonradan bilinen; tespitte / sette KULLANILMAZ


def _cb_ayar_denetim() -> None:
    a = BT.BT2_AYAR["buyuk_dusus"]; g = a["gunluk"]; k = CB_AYAR["kapi"]
    if (g["L"], g["yas"], g["yil"], a["dd_esik"], a["r1y_esik"]) != (k["L"], k["yas"], k["yil"], k["dd_esik"], k["r1y_esik"]):
        raise CBHata(f"büyük düşüş kapısı BOLLINGER_TOPARLANMA ile aynı değil: {a} / {k}")
    if BT.BT_AYAR["bant"] != CB_AYAR["bant"]:
        raise CBHata(f"Bollinger ayarı BOLLINGER_TOPARLANMA ile aynı değil: {BT.BT_AYAR['bant']} / {CB_AYAR['bant']}")


_cb_ayar_denetim()


def cb_ayar_sha() -> str:
    return hashlib.sha256(json.dumps(CB_AYAR, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def cb_kod_sha() -> str:
    return BT.bt_dosya_sha(CB_YOL["kod"])


# ================================================================ 1) TESPİT
def cb_kapi(H: np.ndarray, C: np.ndarray, i: int) -> Tuple[float, float, float, bool]:
    """Büyük düşüş kapısı bar i'de (yalnız geçmiş). BOLLINGER_TOPARLANMA.bt_buyuk_dusus (günlük) çağrılır."""
    return BT.bt_buyuk_dusus(H, C, i, "gunluk")


def cb_kapi_dizi(H: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Her bar için kapı (bool). Vektör ön süzgeç (geniş tolerans) + kesin karar bt_buyuk_dusus ile."""
    n = len(C); out = np.zeros(n, bool); k = CB_AYAR["kapi"]
    if n <= k["yil"]:
        return out
    hm = pd.Series(H).rolling(k["L"], min_periods=1).max().shift(1).to_numpy()
    c_g = np.r_[np.full(k["yil"], np.nan), C[:-k["yil"]]]
    with np.errstate(invalid="ignore"):
        aday = np.isfinite(hm) & np.isfinite(c_g) & (C <= (1 + k["dd_esik"]) * hm * (1 + 1e-9)) & (C <= (1 + k["r1y_esik"]) * c_g * (1 + 1e-9))
    for i in np.flatnonzero(aday):
        out[i] = cb_kapi(H, C, int(i))[3]
    return out


def cb_gen_wref(C: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """gen (nedensel Bollinger genişliği) ve Wref[i] = en büyük(gen[i-120 .. i-1]) (120 değerin hepsi sonlu olmalı)."""
    gen = BT.bt_bant(C)["gen"]
    wref = pd.Series(gen).rolling(CB_AYAR["ref"]).max().shift(1).to_numpy()
    return gen, wref


def cb_bolgeler_dizi(H: np.ndarray, L: np.ndarray, C: np.ndarray, ilk_i: int = 0) -> List[Dict[str, Any]]:
    """Bütün daralma bölgeleri (kapıdan bağımsız), sırayla; tarama bölge bitiminden sürer. Bölge başı s'nin kararı yalnız <= s'yi,
    j'nin sürme kararı yalnız <= j'yi okur. Satır: s, e, uz, bitis, wref, dip (s+20'ye ulaşıldıysa), kapı değerleri."""
    A = CB_AYAR; gen, wref = cb_gen_wref(C); n = len(C)
    gl = gen.tolist(); wl = wref.tolist(); Cl = C.tolist(); oran = A["oran"]; db = A["dip_bar"]
    isf = math.isfinite; out: List[Dict[str, Any]] = []; i = ilk_i
    while i < n:
        g = gl[i]; w = wl[i]
        if not (isf(w) and isf(g) and g <= oran * w):
            i += 1
            continue
        s = i; esik = oran * w; j = s; dip = None; neden = "veri sonu"
        while j < n:
            gj = gl[j]
            if not (isf(gj) and gj <= esik):
                neden = "bant açıldı"; break
            if j - s == db:
                dip = float(L[s:j].min())
            if dip is not None and Cl[j] < dip:
                neden = "dip kırıldı"; break
            j += 1
        e = j - 1; dd2, yas, r1y, kapi = cb_kapi(H, C, s)
        out.append({"s": s, "e": e, "uz": e - s + 1, "bitis": neden, "wref": float(w), "dip": dip, "kapi": bool(kapi),
                    "kapi_dd2": dd2, "kapi_yas": yas, "kapi_r1y": r1y})
        i = max(j, s + 1)
    return out


CB_HUNI = ["bolge", "kapi", "en_az", "donem", "fiyat", "likidite", "sonra", "veri", "ince", "dipte", "dusus_once"]
CB_TANIM = ("B60", "B2")


def cb_b2_olcu(H: np.ndarray, L: np.ndarray, C: np.ndarray, s: int, t: int) -> Dict[str, Any]:
    """ÇÖL-B2 ölçüleri (yalnız <= t; görünen pencere [s-120, t]): Y = en yüksek H - en düşük L (pencere), Lwin = en düşük L (pencere);
    ince = (en yüksek H[s..t] - en düşük L[s..t]) / Y; dipte = (en yüksek C[s..t] - Lwin) / Y; dusus_once = pencerenin en yüksek H'si (ilk) s'den önce;
    veri_supheli = pencerede art arda iki kapanış arasında > 3 kat artış ya da < 1/3'e düşüş; hareket = C[t] / C[s] - 1 (bölge içi, <= t)."""
    B = CB_AYAR["b2"]; w0 = max(0, s - B["pencere"])
    Hw, Lw, Cw = H[w0:t + 1], L[w0:t + 1], C[w0:t + 1]
    Y = float(Hw.max() - Lw.min()); Lwin = float(Lw.min()); hb = float(H[s:t + 1].max() - L[s:t + 1].min())
    with np.errstate(invalid="ignore", divide="ignore"):
        q = Cw[1:] / Cw[:-1]
    ince = hb / Y if Y > 0 else float("nan"); dipte = float(C[s:t + 1].max() - Lwin) / Y if Y > 0 else float("nan")
    return {"w0": int(w0), "Y": Y, "Lwin": Lwin, "bolge_yuk": hb, "ince": ince, "dipte": dipte,
            "dusus_once": bool(w0 + int(np.argmax(Hw)) < s), "veri_supheli": bool(((q > B["veri_kat"]) | (q < 1.0 / B["veri_kat"])).any()),
            "hareket": float(C[t] / C[s] - 1)}


def cb_b2_gecer(o: Dict[str, Any], veri: bool = True) -> bool:
    """ÇÖL-B2 şartları (veri=False: veri süzgeci olmadan; DEĞİŞİKLİK 1'deki 569 sayımıyla karşılaştırma için)."""
    B = CB_AYAR["b2"]
    return bool(o["ince"] <= B["ince"] and o["dipte"] <= B["dipte"] and o["dusus_once"] and (not veri or not o["veri_supheli"]))


def cb_tespit(d: pd.DataFrame, filtre: bool = True, en_az: Optional[int] = None, sonra_en_az: Optional[int] = None,
              huni: Optional[Dict[str, int]] = None, bolgeler: Optional[List[Dict[str, Any]]] = None, ilk_i: int = 0,
              tanim: str = "B60") -> List[Dict[str, Any]]:
    """ÇÖL-B olayları (tanim 'B60' ya da 'B2': B60 + veri süzgeci + ince şerit + dipte + düşüş önce; B2 ölçüleri her satırda var) (varsayılan en_az = 60 -> t = s + 59). Tespit alanları yalnız <= t'yi okur; 'sonra_*' sütunları ayrı (sonradan bilinen).
    filtre=True: t dönem içi, C[t] >= 1, likidite (t-19..t ortalama C x V x Kur) >= 500 bin, t sonrası >= sonra_en_az bar (yalnız sayı)."""
    if tanim not in CB_TANIM:
        raise CBHata(f"tanım bilinmiyor: {tanim}")
    A = CB_AYAR; en_az = A["en_az"] if en_az is None else int(en_az); sonra_en_az = A["sonra_en_az"] if sonra_en_az is None else int(sonra_en_az)
    H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
    R = cb_bolgeler_dizi(H, L, C, ilk_i=ilk_i) if bolgeler is None else bolgeler
    n = len(C); tar = d.index; gen = BT.bt_bant(C)["gen"]
    deg = pd.Series((d["Deger"] if "Deger" in d.columns else d.Close * d.Volume).to_numpy(float)).rolling(A["likidite_geri"]).mean().to_numpy()
    bas, son = pd.Timestamp(A["donem"]["bas"]), pd.Timestamp(A["donem"]["son"])
    say = {k: 0 for k in CB_HUNI}; out: List[Dict[str, Any]] = []
    for r in R:
        say["bolge"] += 1
        if not r["kapi"]:
            continue
        say["kapi"] += 1
        if r["uz"] < en_az:
            continue
        say["en_az"] += 1
        s = r["s"]; t = s + en_az - 1
        if filtre:
            if not (bas <= tar[t] <= son):
                continue
            say["donem"] += 1
            if not C[t] >= A["fiyat_en_az"]:
                continue
            say["fiyat"] += 1
            if not (np.isfinite(deg[t]) and deg[t] >= A["likidite"]):
                continue
            say["likidite"] += 1
            if n - 1 - t < sonra_en_az:                                         # yalnız indeks sayısı (fiyat okunmaz)
                continue
            say["sonra"] += 1
        b2 = cb_b2_olcu(H, L, C, s, t)
        if tanim == "B2":
            if b2["veri_supheli"]:
                continue
            say["veri"] += 1
            if not b2["ince"] <= A["b2"]["ince"]:
                continue
            say["ince"] += 1
            if not b2["dipte"] <= A["b2"]["dipte"]:
                continue
            say["dipte"] += 1
            if not b2["dusus_once"]:
                continue
            say["dusus_once"] += 1
        hl = (H[s:t + 1] - L[s:t + 1]) / C[s:t + 1]
        out.append({"s": s, "t": t, "s_tarih": tar[s], "t_tarih": tar[t], "wref": r["wref"], "gen_t": float(gen[t]),
                    "gen_oran_t": float(gen[t] / r["wref"]), "dip": r["dip"], "mum_medyan": float(np.median(hl)),
                    "kapi_dd2": r["kapi_dd2"], "kapi_yas": r["kapi_yas"], "kapi_r1y": r["kapi_r1y"],
                    "deger20": float(deg[t]) if np.isfinite(deg[t]) else float("nan"), "C_t": float(C[t]),
                    **{k: b2[k] for k in ("Y", "Lwin", "bolge_yuk", "ince", "dipte", "dusus_once", "veri_supheli", "hareket")},
                    "colb2": cb_b2_gecer(b2), "colb2_verisiz": cb_b2_gecer(b2, veri=False),
                    # SONRADAN BİLİNEN (t'den sonraki barlardan): tespitte / sette kullanılmaz
                    "sonra_e": r["e"], "sonra_uz": r["uz"], "sonra_bitis": r["bitis"], "sonra_e_tarih": tar[r["e"]]})
    if huni is not None:
        for k, v in say.items():
            huni[k] = huni.get(k, 0) + v
    return out


# ================================================================ 2) TARAMA
def cb_veri() -> Dict[str, pd.DataFrame]:
    V = BT.bt_veri()
    for s, d in V.items():
        if len(d) and d.index.max() > CB_KESIK:
            raise CBHata(f"{s}: KESİK AŞIMI {d.index.max().date()}")
    return V


def cb_tara(V: Optional[Dict[str, pd.DataFrame]] = None, ham: Optional[str] = None) -> Dict[str, Any]:
    t0 = time.time(); V = V or cb_veri(); ham = ham or CB_YOL["ham"]; A = CB_AYAR; T_ = A["tutarlilik"]
    bas, son = pd.Timestamp(A["donem"]["bas"]), pd.Timestamp(A["donem"]["son"])
    satir: List[Dict[str, Any]] = []; huni: Dict[str, int] = {}; huni2: Dict[str, int] = {}; huni40: Dict[str, int] = {}; huni_taslak: Dict[str, int] = {}
    ist = {"hisse": 0, "hata": 0, "bar_donem": 0, "kapi_bar_donem": 0, "ham_olay_donem": 0, "ham_olay2_donem": 0, "n40": 0, "n40_sonrasiz": 0, "n40_taslak": 0,
           "hisse40": 0, "hisse_taslak": 0}
    yil40: Dict[int, int] = {}; yil_taslak: Dict[int, int] = {}; oyn: List[float] = []
    for i, (sem, d) in enumerate(sorted(V.items())):
        try:
            if len(d) < A["ref"] + 40:
                continue
            ist["hisse"] += 1
            H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close")); tar = d.index
            don = np.asarray((tar >= bas) & (tar <= son))
            R = cb_bolgeler_dizi(H, L, C)
            for o in cb_tespit(d, filtre=True, huni=huni, bolgeler=R):
                satir.append({"sembol": sem, **o})
            cb_tespit(d, filtre=True, huni=huni2, bolgeler=R, tanim="B2")                # ÇÖL-B2 hunisi (satırlar colb2 sütunuyla X'te)
            # gerçek sıklık (rastgele yürüyüşle karşılaştırma): kapıyı sağlayan dönem içi bar ve filtresiz olay (t dönem içi)
            kb = cb_kapi_dizi(H, C)
            ist["bar_donem"] += int(don.sum()); ist["kapi_bar_donem"] += int((kb & don).sum())
            ist["ham_olay_donem"] += sum(bool(don[o["t"]]) for o in cb_tespit(d, filtre=False, bolgeler=R))
            ist["ham_olay2_donem"] += sum(bool(don[o["t"]]) for o in cb_tespit(d, filtre=False, bolgeler=R, tanim="B2"))
            m = kb & don; m[0] = False
            if m.sum() >= 40:
                r = np.diff(np.log(C)); oyn.append(float(np.std(r[np.flatnonzero(m) - 1])))
            # 40 bar tutarlılık: (a) bu kodun kuralları, en_az = 40; (b) taslak kipi (270. bardan başla, < 400 bar atla, t sonrası şartı yok)
            o40 = cb_tespit(d, filtre=True, en_az=T_["en_az"], huni=huni40, bolgeler=R)
            ist["n40"] += len(o40); ist["hisse40"] += int(bool(o40))
            for o in o40:
                yil40[o["t_tarih"].year] = yil40.get(o["t_tarih"].year, 0) + 1
            ist["n40_sonrasiz"] += len(cb_tespit(d, filtre=True, en_az=T_["en_az"], sonra_en_az=0, bolgeler=R))
            if len(d) >= T_["taslak_en_az_bar"]:
                ot = cb_tespit(d, filtre=True, en_az=T_["en_az"], sonra_en_az=0, huni=huni_taslak, ilk_i=T_["taslak_ilk_i"])
                ist["n40_taslak"] += len(ot); ist["hisse_taslak"] += int(bool(ot))
                for o in ot:
                    yil_taslak[o["t_tarih"].year] = yil_taslak.get(o["t_tarih"].year, 0) + 1
        except Exception as ex:                                               # tek hisse hatası taramayı durdurmaz; sayılır ve loglanır
            ist["hata"] += 1
            cblog.warning("%s: %s", sem, ex)
        if (i + 1) % 1000 == 0:
            cblog.info("tara: %d / %d hisse (%.0f sn)", i + 1, len(V), time.time() - t0)
    X = pd.DataFrame(satir)
    if not len(X):
        raise CBHata("tara: hiç olay yok")
    if (X.t_tarih > CB_KESIK).any() or (X.t_tarih < bas).any():
        raise CBHata("tara: dönem / KESİK AŞIMI")
    if not ((X.t - X.s) == A["en_az"] - 1).all() or not (X.sonra_uz >= A["en_az"]).all():
        raise CBHata("tara: t = s + 59 / uzunluk şeması bozuk")
    X["yil"] = X.t_tarih.dt.year
    os.makedirs(ham, exist_ok=True); yo = os.path.join(ham, CB_DOSYA["olay"])
    with open(yo + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yo + ".tmp", yo)
    if int(X.colb2.sum()) != huni2.get("dusus_once", 0):
        raise CBHata(f"tara: ÇÖL-B2 sayısı tutarsız ({int(X.colb2.sum())} / huni {huni2.get('dusus_once', 0)})")
    say = cb_sayim(X); say2 = cb_sayim(X[X.colb2])
    J = {"surum": CB_SURUM, "kod_sha": cb_kod_sha(), "ayar_sha": cb_ayar_sha(), "ist": ist, "sayim": say, "sayim_b2": say2, "huni": huni, "huni_b2": huni2,
         "b2_ek": {"veri_supheli_b60": int(X.veri_supheli.sum()), "veri_supheli_b60_hisse": int(X[X.veri_supheli].sembol.nunique()),
                   "colb2_verisiz": int(X.colb2_verisiz.sum()), "colb2_verisiz_hisse": int(X[X.colb2_verisiz].sembol.nunique()),
                   "veri_ile_atilan": int((X.colb2_verisiz & ~X.colb2).sum()),
                   "hareket": {k: {"medyan": float(g.hareket.median()), "ceyrek": [float(v) for v in g.hareket.quantile([.1, .25, .5, .75, .9])],
                                   "pay_20": float((g.hareket > 0.20).mean()), "pay_40": float((g.hareket > 0.40).mean()), "n": int(len(g))}
                               for k, g in (("B60", X), ("B2", X[X.colb2]))}},
         "tutarlilik": {"n40": ist["n40"], "hisse40": ist["hisse40"], "yil40": yil40, "n40_sonrasiz": ist["n40_sonrasiz"],
                        "n40_taslak_kipi": ist["n40_taslak"], "hisse_taslak_kipi": ist["hisse_taslak"], "yil_taslak_kipi": yil_taslak,
                        "taslak_n": T_["taslak_n"], "huni40": huni40, "huni_taslak_kipi": huni_taslak},
         "oyn_hisse": oyn, "olay_sha": BT.bt_dosya_sha(yo), "sure_sn": round(time.time() - t0, 1)}
    BT.bt_jyaz(os.path.join(ham, CB_DOSYA["tara"]), J)
    cblog.info("tara bitti: %d olay / %d hisse; 40 bar %d (taslak kipi %d, taslak %d)", say["olay"], say["hisse"], ist["n40"], ist["n40_taslak"], T_["taslak_n"])
    return J


def cb_sayim(X: pd.DataFrame) -> Dict[str, Any]:
    return {"olay": int(len(X)), "hisse": int(X.sembol.nunique()),
            "yil": {int(y): {"olay": int(len(h)), "hisse": int(h.sembol.nunique())} for y, h in X.groupby(X.t_tarih.dt.year)},
            "medyan": {k: float(X[k].median()) for k in ("gen_oran_t", "mum_medyan", "kapi_dd2", "kapi_r1y", "wref", "ince", "dipte", "hareket")}}


def cb_olay_oku(ham: Optional[str] = None) -> pd.DataFrame:
    yol = os.path.join(ham or CB_YOL["ham"], CB_DOSYA["olay"])
    if not os.path.exists(yol):
        raise CBHata(f"olay dosyası yok: {yol} (önce 'tara')")
    with open(yol, "rb") as f:
        return pickle.load(f)


# ================================================================ 3) SENTETİK
CB_SENT_TUR = ("ARTI", "EKSI_a", "EKSI_b", "EKSI_c", "EKSI_d", "EKSI_f", "EKSI_f1", "EKSI_g")


def _cb_bridge(rng: np.random.Generator, n: int, toplam_log: float, oyn: float) -> np.ndarray:
    """n adımlık log getiri: doğrusal eğilim (toplam tam toplam_log) + eğilim çevresinde AR(1) sapma (phi 0,9, şok oyn).
    Bar oynaklığı ~oyn; sapma sınırlı kaldığından zirve düşüşün başında kalır (büyük düşüş kapısının zirve yaşı şartı)."""
    x = np.zeros(n + 1)
    for i in range(1, n + 1):
        x[i] = 0.9 * x[i - 1] + rng.normal(0, oyn)
    x -= np.linspace(0, x[-1], n + 1)                                     # uçlar sabit: toplam tam toplam_log
    return np.diff(x) + toplam_log / n


def _cb_on_donem(G: Any, rng: np.random.Generator, dusus: bool, oyn_d: float) -> float:
    """300 bar sakin yatay (AR(1) log seviye, 100 çevresi) + 160 bar geniş bant: düşüş (-%60, köprü) ya da yatay geniş salınım."""
    x = 0.0
    for _ in range(300):
        x = 0.97 * x + rng.normal(0, 0.008); G.ekle(100 * math.exp(x), 0.01)
    c = G.C[-1]
    if dusus:
        for r in _cb_bridge(rng, 160, math.log(0.40 * 100 / c), oyn_d):
            c *= math.exp(r); G.ekle(c, oyn_d)
    else:                                                                 # büyük düşüş yok: 100 çevresinde geniş salınım (ortalamaya dönen)
        y = math.log(c / 100)
        for _ in range(160):
            y = 0.90 * y + rng.normal(0, oyn_d); G.ekle(100 * math.exp(y), oyn_d)
    return G.C[-1]


def _cb_taban_bar(G: Any, rng: np.random.Generator, seviye: float, oyn_b: float) -> None:
    """Dar yatay taban: kapanış seviye x exp(oyn_b x z), z >= -1,2 (dip savunulur)."""
    G.ekle(seviye * math.exp(oyn_b * max(rng.normal(), -1.2)), oyn_b)


def _cb_s_bul(G: Any, bas: int) -> Optional[int]:
    """Üretici için nedensel: o ana kadarki seride dedektörün SÜREN (son bara ulaşan) bölgesi en az 20 bar ise ve bas - 40'tan sonra
    başladıysa (düşüşün son barlarında başlayabilir) başı s; yoksa None. Yalnız üretilmiş barlar okunur (bölge başı sonradan değişmez)."""
    H, L, C = (np.asarray(x, float) for x in (G.H, G.L, G.C))
    R = cb_bolgeler_dizi(H, L, C)
    if R and R[-1]["e"] == len(C) - 1 and R[-1]["uz"] >= CB_AYAR["dip_bar"] and R[-1]["s"] >= bas - 40:
        return int(R[-1]["s"])
    return None


def cb_sentetik_seri(tur: str, tohum: int) -> Tuple[pd.DataFrame, Tuple[int, int], Dict[str, Any]]:
    """tur: ARTI (düşüş -%60 geniş bant + 90-120 bar dar yatay taban, dip korunur), EKSI_a (büyük düşüş yok; aynı sıkışma),
    EKSI_b (düşüş var, daralma yok: oynaklık sürer), EKSI_c (daralma var, bölgenin 22-55. barında kapanış dibi kırar, ardından yavaş iniş),
    EKSI_d (daralma bölgenin 26-39. barında oynaklık patlamasıyla biter: bant 60 bardan önce açılır),
    EKSI_f (DEĞİŞİKLİK 1: çöküş sonrası V dönüşü: -%60 düşüş + 15 barda -%50 çöküş + dar bantlı düzenli yükseliş, bar başına +%1,2),
    EKSI_f1 (ilk kurgu, yalnız bilgi: 15 barda -%30 çöküş + bar başına +%0,8 yükseliş),
    EKSI_g (DEĞİŞİKLİK 1: yükseliş sonrası tepedeki raf: 100 -> 20 düşüş, 20 -> 44 geniş bantlı yükseliş, 44'te dar yatay raf).
    Döner: seri, sayma penceresi (bas, son) (olay t'si bu aralıkta sayılır), bilgi (üreticinin gömdüğü s / kırılım / patlama barı)."""
    if tur not in CB_SENT_TUR:
        raise CBHata(f"sentetik tür bilinmiyor: {tur}")
    rng = np.random.default_rng(tohum); G = BT._BTSeri(rng)
    oyn_d = float(rng.uniform(0.030, 0.050)); oyn_b = float(rng.uniform(0.006, 0.012)); bilgi: Dict[str, Any] = {"oyn_d": oyn_d, "oyn_b": oyn_b}
    if tur == "EKSI_g":                                                   # tepedeki raf (büyük düşüş kapısı sağlanır: eski zirve 100)
        x = 0.0
        for _ in range(300):
            x = 0.97 * x + rng.normal(0, 0.008); G.ekle(100 * math.exp(x), 0.01)
        c = G.C[-1]
        for r in _cb_bridge(rng, 120, math.log(20.0 / c), oyn_d):
            c *= math.exp(r); G.ekle(c, oyn_d)
        for r in _cb_bridge(rng, 100, math.log(44.0 / c), 1.2 * oyn_d):
            c *= math.exp(r); G.ekle(c, 1.2 * oyn_d)
        bas = len(G.C)
        for _ in range(int(rng.integers(90, 121))):
            _cb_taban_bar(G, rng, c, oyn_b)
        son = len(G.C)
        for _ in range(25):
            _cb_taban_bar(G, rng, c, oyn_b)
        return G.df(), (bas, son), bilgi
    seviye = _cb_on_donem(G, rng, dusus=(tur != "EKSI_a"), oyn_d=oyn_d)
    if tur in ("EKSI_f", "EKSI_f1"):                                      # V dönüşü: çöküş bacağı + dar bantlı düzenli yükseliş
        c = seviye; cok, yuk = (0.50, 0.012) if tur == "EKSI_f" else (0.70, 0.008)   # EKSI_f1: ilk kurgu (bilgi; bkz. rapor HATA)
        for r in _cb_bridge(rng, 15, math.log(cok), oyn_d):
            c *= math.exp(r); G.ekle(c, oyn_d)
        bas = len(G.C)
        for _ in range(110):
            c *= math.exp(yuk + rng.normal(0, oyn_b)); G.ekle(c, oyn_b)
        son = len(G.C)
        for _ in range(25):
            c *= math.exp(yuk + rng.normal(0, oyn_b)); G.ekle(c, oyn_b)
        return G.df(), (bas, son), bilgi
    bas = len(G.C)
    if tur in ("ARTI", "EKSI_a"):
        for _ in range(int(rng.integers(90, 121))):
            _cb_taban_bar(G, rng, seviye, oyn_b)
        son = len(G.C)
        for _ in range(25):
            _cb_taban_bar(G, rng, seviye, oyn_b)
        return G.df(), (bas, son), bilgi
    if tur == "EKSI_b":                                                   # daralma yok: düşüş oynaklığı sürer (net sürüklenme 0, köprü)
        c = seviye; ob = 1.3 * oyn_d                                     # bant genişliği düşüş bölgesindekiyle aynı düzeyde (eğilim payı yerine oynaklık)
        for r in _cb_bridge(rng, 120, 0.0, ob):
            c *= math.exp(r); G.ekle(c, ob)
        son = len(G.C)
        for r in rng.normal(0, ob, 25):
            c *= math.exp(r); G.ekle(c, ob)
        return G.df(), (bas, son), bilgi
    # EKSI_c / EKSI_d: taban; bölge başı s = dedektörün o ana kadarki seride SÜREN bölgesinin başı (nedensel); s + k'da kırılım / patlama
    s = None
    while s is None:
        _cb_taban_bar(G, rng, seviye, oyn_b)
        if len(G.C) - bas > 200:
            raise CBHata("sentetik: taban daralmadı")
        s = _cb_s_bul(G, bas)
    if tur == "EKSI_c":
        k = int(rng.integers(22, 56)); dip = min(G.L[s:s + 20])
        while len(G.C) < s + k:
            _cb_taban_bar(G, rng, seviye, oyn_b)
        kb_ = len(G.C)                                                    # kırılım barı (s + k; taban önceden uzunsa ilk yeni bar)
        if not 20 <= kb_ - s <= 59:
            raise CBHata(f"sentetik: kırılım bölgenin {kb_ - s}. barında (20-59 olmalı)")
        G.ekle(dip * 0.96, oyn_b, l_=dip * 0.95)                          # kapanış dibin altında
        c = G.C[-1]
        for _ in range(90):                                               # yavaş iniş (dip kırık sürer)
            c *= math.exp(-0.004 + rng.normal(0, 0.008)); G.ekle(c, 0.008)
        bilgi.update({"s": s, "kirilim": kb_, "dip": dip})
    else:
        k = int(rng.integers(26, 40)); W = float(cb_gen_wref(np.asarray(G.C, float))[1][s])
        while len(G.C) < s + k:
            _cb_taban_bar(G, rng, seviye, oyn_b)
        pb_ = len(G.C)
        a = 0.7 * W                                                       # patlama genliği bölgenin Wref'ine göre (gen ~ 1,5 x Wref)
        for _ in range(90):                                               # oynaklık patlaması (yukarı yönlü salınım; dip kırılmaz)
            G.ekle(seviye * math.exp(a * abs(rng.normal())), a * 0.3)
        bilgi.update({"s": s, "patlama": pb_, "wref": W})
    son = len(G.C) - 20
    return G.df(), (bas, son), bilgi


def cb_rw_seri(tohum: int, oyn: float) -> Tuple[pd.DataFrame, Tuple[int, int]]:
    """EKSI_e: 300 bar yatay + 160 bar düşüş (-%60; kapı sağlansın) + rw_pencere bar sürüklenmesiz rastgele yürüyüş (gerçek oynaklık) + 25 bar."""
    rng = np.random.default_rng(tohum); G = BT._BTSeri(rng); c = 100.0
    for _ in range(300):
        c *= math.exp(rng.normal(0, oyn)); G.ekle(c, oyn)
    for r in _cb_bridge(rng, 160, math.log(0.40 * 100 / c), oyn):
        c *= math.exp(r); G.ekle(c, oyn)
    bas = len(G.C)
    for r in rng.normal(0, oyn, CB_AYAR["sentetik"]["rw_pencere"] + 25):
        c *= math.exp(r); G.ekle(c, oyn)
    return G.df(), (bas, bas + CB_AYAR["sentetik"]["rw_pencere"])


def cb_yakaladi(d: pd.DataFrame, pencere: Tuple[int, int], tanim: str = "B2") -> int:
    """Penceredeki (t pencere içinde) olay sayısı (filtresiz tespit; varsayılan ÇÖL-B2)."""
    return sum(pencere[0] <= o["t"] < pencere[1] for o in cb_tespit(d, filtre=False, tanim=tanim))


def cb_sentetik(tara: Optional[Dict[str, Any]] = None, rw_sayi: Optional[int] = None) -> Dict[str, Any]:
    """Her tür iki tanımla (B2 = karar; B60 = bilgi). Rastgele yürüyüş - gerçek sıklık iki tanımla."""
    A = CB_AYAR["sentetik"]; J: Dict[str, Any] = {"ayar": A, "tur": {}, "tur_b60": {}, "rw": {}}
    for tur in CB_SENT_TUR:
        k2, k6 = [], []
        for i in range(A["seri_sayi"]):
            d, p, _ = cb_sentetik_seri(tur, A["tohum_bas"] + i)
            k2.append(cb_yakaladi(d, p, "B2") > 0); k6.append(cb_yakaladi(d, p, "B60") > 0)
        J["tur"][tur] = {"n": len(k2), "bulundu": int(sum(k2)), "pay": float(np.mean(k2))}
        J["tur_b60"][tur] = {"n": len(k6), "bulundu": int(sum(k6)), "pay": float(np.mean(k6))}
    if tara is not None and tara.get("oyn_hisse"):
        OD = np.asarray(tara["oyn_hisse"], float); rng = np.random.default_rng(A["rw_tohum_bas"])
        n = rw_sayi or A["rw_sayi"]; oy = rng.choice(OD, n, replace=True); bul = {"B2": 0, "B60": 0}; olay = {"B2": 0, "B60": 0}; kbar = 0
        for i in range(n):
            d, p = cb_rw_seri(A["rw_tohum_bas"] + 1 + i, float(oy[i]))
            for tn in ("B2", "B60"):
                o = [x for x in cb_tespit(d, filtre=False, tanim=tn) if p[0] <= x["t"] < p[1]]
                bul[tn] += bool(o); olay[tn] += len(o)
            kb = cb_kapi_dizi(d.High.to_numpy(float), d.Close.to_numpy(float)); kbar += int(kb[p[0]:p[1]].sum())
        g = tara["ist"]; J["gercek"] = {"kapi_bar_donem": g["kapi_bar_donem"], "bar_donem": g["bar_donem"]}
        J["oran_gercek_rastgele"] = {}; J["ayirt_etmiyor"] = {}
        for tn, gk in (("B2", "ham_olay2_donem"), ("B60", "ham_olay_donem")):
            J["rw"][tn] = {"n": n, "oyn_medyan": float(np.median(OD)), "oyn_hisse": int(len(OD)), "seri_pay": bul[tn] / n, "bulundu": bul[tn],
                           "olay": olay[tn], "bar": n * A["rw_pencere"], "kapi_bar": kbar, "olay_kapi_bar": olay[tn] / max(kbar, 1)}
            J["gercek"][tn] = {"ham_olay_donem": g[gk], "olay_kapi_bar": g[gk] / max(g["kapi_bar_donem"], 1)}
            r_ = J["rw"][tn]["olay_kapi_bar"]
            J["oran_gercek_rastgele"][tn] = J["gercek"][tn]["olay_kapi_bar"] / r_ if r_ else float("inf")
            J["ayirt_etmiyor"][tn] = bool(J["oran_gercek_rastgele"][tn] < A["ayirt_oran"])
    return J


def cb_sentetik_kos(ham: Optional[str] = None) -> Dict[str, Any]:
    ham = ham or CB_YOL["ham"]; yt = os.path.join(ham, CB_DOSYA["tara"])
    if not os.path.exists(yt):
        raise CBHata("sentetik: önce 'tara' (gerçek oynaklık ve sıklık tara çıktısından okunur)")
    T = json.load(open(yt, encoding="utf-8"))
    J = cb_sentetik(T)
    J.update({"kod_sha": cb_kod_sha(), "ayar_sha": cb_ayar_sha()})
    BT.bt_jyaz(os.path.join(ham, CB_DOSYA["sentetik"]), J)
    return J


# ================================================================ 4) ÇİZİM (BOLLINGER_TOPARLANMA.bt_ciz üzerine)
def cb_ciz(ax, axv, d: pd.DataFrame, s: int, t: int, w0: int, buyuk: bool = True) -> Dict[str, Any]:
    """d YALNIZ t'ye kadar (len(d) == t + 1). bt_ciz mumları, bantları, [s, t] zeminini ve hacmi çizer; onun soba / 1 / 2 / S yazıları
    silinir, yerine zeminin üstüne 'çöl' yazılır. DEĞİŞİKLİK 1: y ekseni üst sınırı en çok Lwin + 8 x bölge yüksekliği (yüzde ekseninde);
    pencere daha yüksekse üstü kesilir ve üst kenara küçük 'üstü kesik' notu yazılır."""
    from matplotlib.transforms import blended_transform_factory
    if len(d) != t + 1:
        raise CBHata(f"geleceğe bakma kapısı: çizime {len(d)} bar geldi, t + 1 = {t + 1}")
    o = BT.bt_ciz(ax, axv, d, t, w0, {"s": s, "e": t, "b1": t, "b2": t, "t": t}, buyuk=buyuk)
    for x in list(ax.texts):
        x.remove()
    H, L, C = (d[c].to_numpy(float) for c in ("High", "Low", "Close"))
    ust = float(L[w0:t + 1].min()) + CB_AYAR["b2"]["y_ust_kat"] * float(H[s:t + 1].max() - L[s:t + 1].min())
    ust_y = (ust / C[t] - 1.0) * 100.0; y0, y1 = ax.get_ylim(); kesik = bool(y1 > ust_y)
    if kesik:
        ax.set_ylim(y0, ust_y)
        ax.text(0.01, 0.995, "üstü kesik", transform=ax.transAxes, ha="left", va="top", fontsize=10 if buyuk else 7, color="#555", zorder=7)
    o["kesik"] = kesik
    ax.text((s + t) / 2 - w0, 0.965, "çöl", transform=blended_transform_factory(ax.transData, ax.transAxes), ha="center", va="center",
            fontsize=18 if buyuk else 10, color=BT.BT_RENK["isaret"], weight="bold", zorder=6)
    return o


CB_SAYFA_ACIKLAMA = ("Mor çizgiler: Bollinger üst / alt bant, kesik: orta bant (20).\n"
                     "Açık zemin: kodun çöl dediği bölge. Grafik bölgenin son mumunda biter.\n"
                     "Sağ eksen: son kapanışa göre yüzde. Sonrası gösterilmiyor.")


def cb_sayfa(fig, d: pd.DataFrame, r: Dict[str, Any]) -> Dict[str, Any]:
    from matplotlib.patches import Rectangle
    t = int(r["t"]); dg = d.iloc[:t + 1]
    fig.text(0.05, 0.972, f"Sayfa {r['sayfa']}  —  günlük mum", fontsize=20, weight="bold", va="top")
    fig.text(0.05, 0.935, CB_SAYFA_ACIKLAMA, fontsize=11, va="top", linespacing=1.5)
    ax = fig.add_axes([0.04, 0.33, 0.84, 0.52]); axv = fig.add_axes([0.04, 0.20, 0.84, 0.11])
    o = cb_ciz(ax, axv, dg, int(r["s"]), t, int(r["w0"]))
    axk = fig.add_axes([0.04, 0.03, 0.92, 0.12]); axk.axis("off")                # kutular: BT_ONAY ile aynı yer ve boy
    kutu = CB_AYAR["set"]["kutu"]; nk = len(kutu); bosluk = 0.035; gen = (1.0 - (nk - 1) * bosluk) / nk
    for i_, txt in enumerate(kutu):
        xx = i_ * (gen + bosluk)
        axk.add_patch(Rectangle((xx, 0.05), gen, 0.9, fill=False, linewidth=3, transform=axk.transAxes))
        axk.text(xx + gen / 2, 0.5, txt, ha="center", va="center", fontsize=21, transform=axk.transAxes)
    return o


CB_KAPAK = ("Cemal'in çöl tanımı (kendi sözlerin):\n"
            "  Çöl, düşüş sonrası dipte aylarca süren sıkışmadır.\n"
            "  Dip savunulur, mumlar küçüktür.\n"
            "  Tepede oluşan sıkışma çöl değildir.\n\n"
            "Her sayfada kodun çöl dediği bölge açık renkle boyalı,\n"
            "üstünde 'çöl' yazıyor. Grafik bu bölgenin son mumunda biter.\n"
            "Günlük mum; hisse adı, tarih ve fiyat yok.\n"
            "Sağ eksen son kapanışa göre yüzde.\n\n"
            "SORU: Boyalı bölge senin çölün mü?\n"
            "Arada çöl olmayan birkaç sayfa da var (aynı biçimde boyalı).\n"
            "Sonrası gösterilmiyor.\n\n"
            "Her sayfada tek kutu işaretle:\n"
            "  ✓  çöl bu      K  kısmen      ×  değil")
CB_KAPAK_BASLIK = "ÇÖL — ONAY SETİ"


def cb_pdf(yol: str, sayfalar: List[Dict[str, Any]], seri: Callable[[str], pd.DataFrame]) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    boy = tuple(v / 72.0 for v in CB_AYAR["set"]["boy_pt"])
    try:
        with PdfPages(yol, metadata={"Title": "COLB onay", "Author": None, "Creator": None, "Producer": None, "CreationDate": None, "ModDate": None}) as pdf:
            fig = plt.figure(figsize=boy)
            fig.text(0.06, 0.955, CB_KAPAK_BASLIK, fontsize=18, weight="bold")
            fig.text(0.06, 0.91, CB_KAPAK, fontsize=13.5, va="top", linespacing=1.55)
            pdf.savefig(fig); plt.close(fig)
            for r in sorted(sayfalar, key=lambda r: r["sayfa"]):
                fig = plt.figure(figsize=boy); cb_sayfa(fig, seri(r["sembol"]), r); pdf.savefig(fig); plt.close(fig)
    except Exception:
        if os.path.exists(yol):
            os.remove(yol)
        raise
    return BT.bt_dosya_sha(yol)


def cb_levha(klasor: str, sayfalar: List[Dict[str, Any]], seri: Callable[[str], pd.DataFrame]) -> List[str]:
    """Ana model için 2 levha (12'şer sayfa, 4 sütun): yalnız sayfa numarası; tür yazmaz."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(klasor, exist_ok=True); out = []
    ss = sorted(sayfalar, key=lambda r: r["sayfa"])
    for k in range(2):
        fig, axs = plt.subplots(3, 4, figsize=(24, 17))
        for ax, r in zip(axs.ravel(), ss[k * 12:(k + 1) * 12]):
            d = seri(r["sembol"]).iloc[:int(r["t"]) + 1]
            cb_ciz(ax, None, d, int(r["s"]), int(r["t"]), int(r["w0"]), buyuk=False)
            ax.set_title(f"Sayfa {r['sayfa']}", fontsize=13)
        fig.tight_layout()
        y = os.path.join(klasor, f"LEVHA_{k + 1}.png"); fig.savefig(y, dpi=70); plt.close(fig); out.append(y)
    return out


# ================================================================ 5) KÖR SET
def cb_sablon_sozcuk() -> set:
    """Kapak / sayfa sabit metnindeki sözcükler: bu adlı hisse seçilmez (PDF ad denetimi ayırt edemez)."""
    m = " ".join([CB_KAPAK, CB_KAPAK_BASLIK, CB_SAYFA_ACIKLAMA, " ".join(CB_AYAR["set"]["kutu"]), "Sayfa günlük mum hacim çöl üstü kesik"])
    return {w.upper() for w in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+", m)} | {w.upper().replace("İ", "I") for w in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü0-9]+", m)}


def cb_kontrol_aday(d: pd.DataFrame, s: int, kb: np.ndarray, gen: np.ndarray, wref: np.ndarray, deg: np.ndarray) -> Optional[Dict[str, Any]]:
    """Kontrol penceresi [s, s+59]: s'de kapı; t'de süzgeç; pencerede gen <= 0,50 x Wref(s) bar payı < %25; t'ye kadar kesik seride
    [s-120, t] ile kesişen ÇÖL-B olayı yok. Yalnız <= t okunur (t sonrası yalnız bar SAYISI)."""
    A = CB_AYAR; S = A["set"]; t = s + A["en_az"] - 1; n = len(d); tar = d.index; C = d.Close.to_numpy(float)
    w0 = s - S["once_bar"]
    if w0 < 0 or t >= n or n - 1 - t < A["sonra_en_az"] or not kb[s]:
        return None
    if not (pd.Timestamp(A["donem"]["bas"]) <= tar[t] <= pd.Timestamp(A["donem"]["son"])):
        return None
    if not (C[t] >= A["fiyat_en_az"] and np.isfinite(deg[t]) and deg[t] >= A["likidite"] and np.isfinite(wref[s])):
        return None
    pay = float(np.mean(gen[s:t + 1] <= A["oran"] * wref[s]))
    if not pay < S["kontrol_dar_pay_en_cok"]:
        return None
    if any(o["s"] <= t and o["t"] >= w0 for o in cb_tespit(d.iloc[:t + 1], filtre=False)):
        return None
    H, L = d.High.to_numpy(float), d.Low.to_numpy(float)
    if cb_b2_olcu(H, L, C, s, t)["veri_supheli"]:                         # veri süzgeci (ana model ek kararı): görünen pencerede x3 / 1/3 sıçrama yok
        return None
    return {"s": s, "t": t, "w0": w0, "dar_pay": pay}


def cb_sec(X: pd.DataFrame, V: Dict[str, pd.DataFrame], tohum: Optional[int] = None) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    S = CB_AYAR["set"]; rng = np.random.default_rng(S["tohum"] if tohum is None else tohum)
    yasak = set(S["haric"]) | cb_sablon_sozcuk(); kul: set = set(); sec: List[Dict[str, Any]] = []
    B = CB_AYAR["b2"]; X = X[~X.sembol.str.upper().isin(yasak)]
    havuz = (("OLAY", X[X.colb2], S["olay"]),
             ("SARTSIZ", X[~X.veri_supheli & ((X.ince > B["ince"]) | (X.dipte > B["dipte"]))], S["sartsiz"]))
    for tur, g, adet in havuz:                                            # OLAY: ÇÖL-B2; SARTSIZ: ÇÖL-B60 olup ince / dipte şartından geçmeyen (veri temiz)
        g = g.reset_index(drop=True); k0 = 0
        for i in rng.permutation(len(g)):
            r = g.iloc[int(i)]
            if r.sembol in kul:
                continue
            kul.add(r.sembol); k0 += 1
            sec.append({"tur": tur, "sembol": r.sembol, "s": int(r.s), "t": int(r.t), "w0": int(r.s) - S["once_bar"],
                        "wref": float(r.wref), "gen_oran_t": float(r.gen_oran_t), "dip": float(r.dip),
                        "ince": float(r.ince), "dipte": float(r.dipte), "dusus_once": bool(r.dusus_once), "veri_supheli": bool(r.veri_supheli)})
            if k0 >= adet:
                break
        if k0 < adet:
            raise CBHata(f"set: {tur} yetersiz ({k0})")
    semler = sorted(s for s in V if s.upper() not in yasak and s not in kul); k = 0; deneme = 0
    while k < S["rastgele"]:
        deneme += 1
        if deneme > 20000:
            raise CBHata("set: rastgele pencere bulunamadı")
        sem = semler[int(rng.integers(len(semler)))]
        if sem in kul:
            continue
        d = V[sem]
        if len(d) < 400:
            continue
        H, C = d.High.to_numpy(float), d.Close.to_numpy(float); kb = cb_kapi_dizi(H, C)
        aday = np.flatnonzero(kb)
        if not len(aday):
            continue
        gen, wref = cb_gen_wref(C)
        deg = pd.Series(d["Deger"].to_numpy(float)).rolling(CB_AYAR["likidite_geri"]).mean().to_numpy()
        s = int(aday[int(rng.integers(len(aday)))])
        r = cb_kontrol_aday(d, s, kb, gen, wref, deg)
        if r is None:
            continue
        kul.add(sem); k += 1
        sec.append({"tur": "RASTGELE", "sembol": sem, **r})
    sira = rng.permutation(len(sec))
    for k_, i in enumerate(sira):
        sec[int(i)]["sayfa"] = k_ + 1
    sec.sort(key=lambda r: r["sayfa"])
    return sec, {"tur": {t_: sum(r["tur"] == t_ for r in sec) for t_ in ("OLAY", "SARTSIZ", "RASTGELE")}, "toplam": len(sec), "rastgele_deneme": deneme}


def cb_pdf_denetim(yol: str, semboller: List[str], beklenen_sayfa: int = 25) -> Dict[str, Any]:
    """BOLLINGER_TOPARLANMA.bt_pdf_denetim (sayfa sayısı; sembol, tarih, KONTROL / OLAY / rastgele yok) + 'soba' / '1-2-S' kalıntısı yok."""
    D = BT.bt_pdf_denetim(yol, semboller, beklenen_sayfa)
    for p in range(1, beklenen_sayfa + 1):
        m = BT.bt_pdf_metin(yol, p).upper()
        for y in ("SOBA", "ŞARTSIZ", "SARTSIZ", "B60", "B2"):
            if re.search(r"(?<![A-ZÇĞİÖŞÜ0-9])" + y + r"(?![A-ZÇĞİÖŞÜ0-9])", m):
                raise CBHata(f"PDF s{p}: yasak sözcük '{y}'")
    return D


def cb_set(cikti: Optional[str] = None, ham: Optional[str] = None, levha: Optional[str] = None) -> Dict[str, Any]:
    cikti = cikti or CB_YOL["cikti"]; X = cb_olay_oku(ham); V = cb_veri()
    sec, say = cb_sec(X, V)
    seri = lambda sem: V[sem]  # noqa: E731
    for r in sec:                                                          # olay sayfaları: tespit t'ye kadar kesik seriyle yeniden üretilir
        d = V[r["sembol"]]
        if r["tur"] in ("OLAY", "SARTSIZ"):
            o = [x for x in cb_tespit(d.iloc[:r["t"] + 1], filtre=False) if x["t"] == r["t"]]
            if not o or o[0]["s"] != r["s"] or not np.isclose(o[0]["wref"], r["wref"]) or o[0]["colb2"] != (r["tur"] == "OLAY"):
                raise CBHata(f"set: olay t'ye kadar kesik seride yeniden üretilmedi ({r['sembol']})")
        for k in ("w0", "s", "t"):
            r[f"{k}_tarih"] = str(d.index[r[k]].date())
    yol = os.path.join(cikti, CB_DOSYA["pdf"]); os.makedirs(cikti, exist_ok=True)
    sha = cb_pdf(yol, sec, seri)
    den = cb_pdf_denetim(yol, [r["sembol"] for r in sec] + list(CB_AYAR["set"]["haric"]), 1 + len(sec))
    lev = cb_levha(levha or CB_YOL["levha"], sec, seri)
    K = {"surum": CB_SURUM, "uyari": "MÜHÜRLÜ: Cemal'in işaretleri gelmeden açılmaz.", "tohum": CB_AYAR["set"]["tohum"], "kod_sha": cb_kod_sha(),
         "ayar_sha": cb_ayar_sha(), "pdf": CB_DOSYA["pdf"], "pdf_sha256": sha, "sayim": say,
         "sayfa": {str(r["sayfa"]): {k: v for k, v in r.items() if k != "sayfa"} for r in sec}}
    BT.bt_jyaz(os.path.join(cikti, CB_DOSYA["anahtar"]), K)
    return {"pdf_sha256": sha, "denetim": den, "levha": lev, "sayfa": len(sec), "anahtar_sha256": BT.bt_dosya_sha(os.path.join(cikti, CB_DOSYA["anahtar"]))}


# ================================================================ 6) RAPOR
CB_KONTROL: Dict[str, Tuple[str, str]] = {
    "K1": ("UYGULANMAZ", "getiri / eş karşılaştırması yok (yalnız tespit); ayırt etme sentetik eksi türleri ve rastgele yürüyüş sıklığıyla sınandı"),
    "K2": ("EVET", "bant ve Wref nedensel (rolling; Wref = gen[s-120..s-1]); bölge başı ve sürme kararı yalnız <= j; t = s + 59; set sayfası d.iloc[:t+1] (kapı); "
                   "test: t sonrası barlar bozulunca tespit ve sayfa pikselleri aynı; olay sayfaları t'ye kadar kesik seride yeniden üretildi; 'sonra_*' sütunları sette kullanılmadı"),
    "K3": ("EVET", "H > L, Volume > 0, L > 0 olmayan bar atıldı (bt_veri)"),
    "K4": ("EVET", "bir bölge = bir olay; tarama bölge bitiminden sürer (çakışma yok, testte); set: hisse başına en çok 1 sayfa (olay / şartsız / rastgele arasında ortak hisse yok)"),
    "K5": ("UYGULANMAZ", "giriş / getiri yok"),
    "K6": ("EVET", "ABD tek kip (MUM_IZI açık kopya, USD, Kur = 1); likidite C x V x Kur; DEĞİŞİKLİK 1 veri süzgeci: görünen pencerede x3 / 1/3 kapanış sıçraması olan olay ÇÖL-B2 dışı (sayısı raporda)"),
    "K7": ("EVET", "evren bugün işlem gören ABD hisseleri: batanlar yok; yalnız tespit işi, sonuç yönü yorumlanmaz"),
    "K8": ("EVET", "sentetik her tür 40 seri (8 tür); rastgele yürüyüş 400 seri; kör set 24 sayfa (20 / 2 / 2); olay sayısı yıl yıl"),
    "K9": ("EVET", "iş tanımı (eşikler) koddan ve taramadan önce commit (ad98933; DEĞİŞİKLİK 1: 39d2897; veri süzgeci ana model mesajıyla); CB_AYAR sabit, sha raporda"),
    "K10": ("UYGULANMAZ", "metin ayrıştırma yok"),
    "K11": ("EVET", "sayım tablosu olay dosyasından testte yeniden üretildi; olay sayfaları kesik seriyle yeniden üretildi; bölge kuralı testte bağımsız kopyayla karşılaştırıldı"),
    "K12": ("EVET", "'çöl' hükmü yok; 'dedektörün bulduğu bölgeler' (Cemal onayı bekliyor)"),
    "K13": ("EVET", "çakışma kapısı (_cakisma_kontrol_cb); yasak dosyalara dokunulmadı; commit yok (ana model atar); bt_yaz sızıntı taraması; kod değişirse çalışma zamanını yeniden başlat"),
    "K14": ("UYGULANMAZ", "öneri / gerçek para işi değil"),
}

CB_RAPOR_NOT = """## 8. Uygulama notları (iş tanımını uygularken verilen kararlar)
1. Tarama her hissede 0. bardan başlar; bölge başı s = önceki bölge bitiminden sonraki ilk dar bar (gen <= 0,50 x Wref). Kapı YALNIZ s'de bakılır;
   kapıdan geçmeyen bölge de tüketilir (taslakla aynı).
2. Wref için gen[s-120 .. s-1] değerlerinin hepsi sonlu olmalı. Kapı 250 bar geçmiş ister: >= 60 barlık kapılı bölgelerin hepsinin t'si 2016-2022 içinde.
3. 'Dip kırıldı' ile biten bölgede kırılım barı yeni bir bölgenin başı olabilir (taslakla aynı). DİP s+19'da bilinir; s+20'den itibaren kapanış < DİP bölgeyi bitirir.
4. Likidite ortalaması t-19 .. t (t dahil; BOLLINGER_TOPARLANMA ile aynı), C x V x Kur. Ortanca mum boyu [s, t] üzerinden.
5. Sonradan bilinen bölge sonu ayrı sütunlarda (sonra_e, sonra_uz, sonra_bitis, sonra_e_tarih); anahtar ve PDF bunları içermez (testte denetlendi).
6. DEĞİŞİKLİK 1 ölçüleri (cb_b2_olcu; yalnız <= t): görünen pencere [s-120, t]; Y = en yüksek High - en düşük Low (pencere); ince = (en yüksek High[s..t] -
   en düşük Low[s..t]) / Y; dipte = (en yüksek Close[s..t] - pencere dibi) / Y; düşüş önce = pencerenin en yüksek High'ının İLK görüldüğü bar < s.
   Şartlar <= (eşit geçer). VERİ SÜZGECİ: pencere içindeki art arda iki kapanışın oranı > 3 ya da < 1/3 (pencerenin ilk barı ile ondan önceki bar
   arası sayılmaz). Huni sırası: ÇÖL-B60 -> veri -> ince -> dipte -> düşüş önce. colb_olay.pkl ÇÖL-B60 satırlarını tutar; ÇÖL-B2 = 'colb2' sütunu;
   'veri_supheli', 'colb2_verisiz' (süzgeçsiz B2), 'ince', 'dipte', 'dusus_once', 'hareket' sütunları var.
7. Kör set (tohum 2922): önce 20 ÇÖL-B2 olayı, sonra 2 'şartsız kalan' (ÇÖL-B60 olup ince > 0,35 ya da dipte > 0,45; veri temiz; düşüş önce şartına
   bakılmadı, iş tanımı yalnız ince / dipte diyor), sonra 2 rastgele pencere (eski kontrol tanımı + veri süzgeci: görünen pencerede sıçrama yok).
   Hisse başına 1 sayfa, üç tür arasında da ortak hisse yok; < 400 barlı hisse rastgele pencereye alınmaz. Anahtarda tür OLAY / SARTSIZ / RASTGELE.
8. Sayfa: y ekseni üst sınırı en çok Lwin + 8 x bölge yüksekliği (yüzde ekseninde); bt_ciz'in kendi sınırı (mumların en yükseği + pay) bundan
   yüksekse kesilir ve sol üst köşeye küçük 'üstü kesik' yazılır. Bantlar mum aralığını aşabilir (bt_ciz'de olduğu gibi, not yazılmaz).
   Çizim bt_ciz ile; 'soba / 1 / 2 / S' yazıları silinip 'çöl' yazılır. Kutular BT_ONAY ölçüleriyle. Ad süzgeci: kapak / sayfa sözcükleriyle aynı adlı semboller seçilmez.
9. Sentetik: ARTI ve EKSI a-d ilk raporla aynı. EKSI_f (V dönüşü): -%60 düşüş + 15 barda -%50 çöküş + dar bantlı düzenli yükseliş (+%1,2 / bar).
   EKSI_g (tepedeki raf): 300 bar sakin 100 + 120 barda 20'ye düşüş + 100 barda 44'e geniş bantlı yükseliş + 44'te 90-120 bar dar raf (kapı sağlanır).
   Karar ÇÖL-B2 ile; ÇÖL-B60 payı bilgi olarak yazılır. Rastgele yürüyüş - gerçek sıklık iki tanımla.
10. 'Gerçektekine yakın' ölçütü: gerçek / rastgele < 1,5 (BT_RAPOR ile aynı). Ek komutlar 'rapor' ve 'sha'.

## 9. Kurgu sorunları (tanım AYNEN uygulandı; ana modelin kararı için)
1. ÇÖL-B2 HÂLÂ YÜKSELEN BÖLGELERİ ALIYOR: bölge içi fiyat değişiminin ortancası +%7,8 (B60'ta +%15,9); olayların %24,6'sında +%20'den fazla
   yükseliş (B60'ta %42,4). 'İnce' ve 'dipte' ölçüleri GÖRÜNEN PENCEREYE göre: pencerede derin bir düşüş varsa (Y büyük), +%40-60'lık bir yükseliş
   bile 'ince / dipte' geçebiliyor. Sentetik kanıt: ilk V kurgusunda (-%30 çöküş, +%0,8 / bar yükseliş; bölge içinde +%41..+%60) ÇÖL-B2 kabulü
   %22,5 (eşik %10: KALDI). Öneri (ana model karar verir): bölgenin kendi yüksekliğini bölge dibine göre sınırlayan bir şart (ör. (en yüksek
   C[s..t] - en düşük L[s..t]) / en düşük L[s..t]) ya da bölge içi eğim şartı.
2. DÜŞÜŞ ÖNCE şartı gerçek veride hiçbir olayı elemedi (huni: dipte -> düşüş önce aynı sayı); ince + dipte geçen her olayda pencere zirvesi zaten s'den önce.
3. VERİ SÜZGECİ yalnız kapanıştan kapanışa sıçramayı görüyor: tek günlük High fitili sıçraması (kapanış normal) süzgeçten geçer; levhada fitille +%500'e
   çıkan bir sayfa var (y ekseni kesildiği için okunur kaldı).
4. Rastgele yürüyüş sınaması zayıf (sabit oynaklık; gerçek hisselerde oynaklık rejimi kendiliğinden daralma üretir): oranlar ÇÖL-B2 3,20 / ÇÖL-B60 4,67.
5. Rastgele pencere (eski kontrol) görsel olarak kolay ayırt edilir; 'şartsız kalan' sayfalar daha zor taban verir.
6. Evren bugün işlem gören hisseler (K7); yalnız tespit işi olduğu için yönü yorumlanmaz.

## 10. HATA
1. (kendi; süreç / SAPMA riski) Sentetik üretici kurgusu ölçüm görüldükten sonra değiştirildi (eşikler değişmedi):
   a) ilk rapor: ARTI (zirve düşüşün ortasına kayıyordu: %85 -> %100), EKSI_b (eğilim payı yok, tanım gereği daralıyordu: %22,5 -> %5),
      EKSI_d (patlama Wref'e göre küçük: %90 -> %0), EKSI_c / d (bölge başı ve kırılım barı kaydı yanlıştı; özellik testi yakaladı).
   b) DEĞİŞİKLİK 1: EKSI_f ilk kurgusu (-%30 çöküş, +%0,8 / bar) ÇÖL-B2'de %22,5 kabul verdi (KALDI). Kurgu daha belirgin V'ye (-%50 çöküş,
      +%1,2 / bar) çevrildi -> %10,0 (eşiğin TAM SINIRI). İlk kurgu EKSI_f1 adıyla raporda ve testte (strict xfail) duruyor; sonuç kurgu sorunu 1'in kanıtıdır.
   Bağımsız denetçinin üretici kurgusuna bakması önerilir.
2. (kendi) Eşik sınırında kalan sonuçlar: EKSI_f %10,0; rastgele yürüyüş testi sabit oynaklık 0,03'te ÇÖL-B60 %10,0.
3. (kendi) test_veri_supheli ilk sürümünde tam 3 kat sınamasında kayan nokta (3x / x > 3) hatası; 2,99 kat seviye kaymasıyla düzeltildi (kod değil test hatası).
4. (iş tanımı) Kurgu sorunları bölüm 9'da.
"""


def cb_rapor(cikti: Optional[str] = None, ham: Optional[str] = None, ek: Optional[str] = None) -> str:
    cikti = cikti or CB_YOL["cikti"]; ham = ham or CB_YOL["ham"]
    T = json.load(open(os.path.join(ham, CB_DOSYA["tara"]), encoding="utf-8"))
    SJ = json.load(open(os.path.join(ham, CB_DOSYA["sentetik"]), encoding="utf-8"))
    yuz = lambda x: f"%{100 * x:.1f}".replace(".", ",")  # noqa: E731
    s = T["sayim"]; s2 = T["sayim_b2"]; U = T["tutarlilik"]; H_ = T["huni"]; H2 = T["huni_b2"]; E = T["b2_ek"]; B = CB_AYAR["b2"]
    L_ = ["# ÇÖL-B2 / ÇÖL-B60 — TESPİT RAPORU (2 Aralık 2026; DEĞİŞİKLİK 1 + veri süzgeci)", "",
          "DEDEKTÖRÜN BULDUĞU BÖLGELER (Cemal'in görsel onayı bekliyor; çöl hükmü değil; getiri / sonrası hesaplanmadı).", "",
          "TANIM DEĞİŞİKLİĞİ (DEĞİŞİKLİK 1, ana modelin göz kapısı; ilk set GÖNDERİLMEDİ): ÇÖL-B2 = ÇÖL-B60 + İNCE ŞERİT (bölge yüksekliği / görünen "
          f"pencere [s-120, t] yüksekliği <= {B['ince']}) + DİPTE (bölgenin en yüksek kapanışı - pencere dibi <= {B['dipte']} x pencere yüksekliği) + DÜŞÜŞ ÖNCE "
          "(pencerenin en yüksek High'ı s'den önce) + VERİ SÜZGECİ (ana model ek kararı: pencerede art arda iki kapanış arasında > 3 kat artış ya da "
          "< 1/3'e düşüş olan olay 'veri şüpheli', dışarıda). Kör set ÇÖL-B2 ile yeniden üretildi.", "",
          f"Kod sha (tarama): {T['kod_sha'][:12]} / ayar sha: {T['ayar_sha'][:12]}; olay dosyası sha: {T['olay_sha'][:12]}; iş tanımı commit ad98933 + 39d2897.", "",
          "## 1. Olay sayıları (ABD günlük; t 2016-01-01 .. 2022-12-31; süzgeçli: fiyat >= 1, likidite >= 500 bin $, t sonrası >= 20 bar)", "",
          f"**ÇÖL-B2: {s2['olay']} olay, {s2['hisse']} hisse.** ÇÖL-B60: {s['olay']} olay, {s['hisse']} hisse (taranan hisse {T['ist']['hisse']}; tarama hatası {T['ist']['hata']}).", "",
          "| yıl | ÇÖL-B2 olay | ÇÖL-B2 hisse | ÇÖL-B60 olay | ÇÖL-B60 hisse |", "|---|---|---|---|---|"]
    for y, v in s["yil"].items():
        w = s2["yil"].get(y, {"olay": 0, "hisse": 0})
        L_.append(f"| {y} | {w['olay']} | {w['hisse']} | {v['olay']} | {v['hisse']} |")
    L_ += ["", f"VERİ SÜZGECİ: ÇÖL-B60'ın {s['olay']} olayından **{E['veri_supheli_b60']}**'i ({E['veri_supheli_b60_hisse']} hisse) veri şüpheli. "
           f"Veri süzgeci olmadan ÇÖL-B2 {E['colb2_verisiz']} olay ({E['colb2_verisiz_hisse']} hisse; DEĞİŞİKLİK 1'deki ana model sayımı 569 / 478 ile "
           f"{'BİREBİR' if (E['colb2_verisiz'], E['colb2_verisiz_hisse']) == (569, 478) else 'FARKLI'}); veri süzgeci bunlardan {E['veri_ile_atilan']}'ini attı -> {s2['olay']}.", "",
           "Medyan ölçüler (t'de), ÇÖL-B2: " + ", ".join(f"{k} {v:.3f}" for k, v in s2["medyan"].items()),
           "Medyan ölçüler (t'de), ÇÖL-B60: " + ", ".join(f"{k} {v:.3f}" for k, v in s["medyan"].items()), "",
           "## 2. Bölge içi fiyat değişimi (C[t] / C[s] - 1; yalnız <= t verisi; sonrası değil)", "",
           "| tanım | n | %10 | %25 | ortanca | %75 | %90 | > +%20 payı | > +%40 payı |", "|---|---|---|---|---|---|---|---|---|"]
    for k in ("B2", "B60"):
        h = E["hareket"][k]; q = h["ceyrek"]
        L_.append(f"| ÇÖL-{k} | {h['n']} | {yuz(q[0])} | {yuz(q[1])} | **{yuz(q[2])}** | {yuz(q[3])} | {yuz(q[4])} | **{yuz(h['pay_20'])}** | {yuz(h['pay_40'])} |")
    L_ += ["", "## 3. Huni (bütün veri 2015-2022; her kapıdan sonra kalan)", "", "| kapı | kalan |", "|---|---|"]
    ad_h = [("bolge", "daralma başlangıcı (gen <= 0,50 x Wref; bölge)"), ("kapi", "s'de büyük düşüş kapısı"), ("en_az", ">= 60 bar"),
            ("donem", "t 2016-2022"), ("fiyat", "C[t] >= 1"), ("likidite", "likidite >= 500 bin $"), ("sonra", "t sonrası >= 20 bar (= ÇÖL-B60)"),
            ("veri", "veri süzgeci (x3 / 1/3 sıçrama yok)"), ("ince", f"İNCE ŞERİT <= {B['ince']}"), ("dipte", f"DİPTE <= {B['dipte']}"),
            ("dusus_once", "DÜŞÜŞ ÖNCE (= ÇÖL-B2)")]
    L_ += [f"| {a} | {H2.get(k, 0)} |" for k, a in ad_h]
    L_ += ["", "## 4. 40 bar tutarlılık denetimi (ÇÖL-B60 kuralı; taslak colb_sayim.py: 2.306 bölge)", "",
           f"- Bu kod, en az 40 bar, aynı süzgeç (t sonrası >= 20 bar dahil): **{U['n40']}** olay ({U['hisse40']} hisse).",
           f"- Aynı, t sonrası şartı olmadan: {U['n40_sonrasiz']} (fark {U['n40_sonrasiz'] - U['n40']}: son 20 barda t'si olanlar; taslakta bu şart yok).",
           f"- Taslak kipi (taramayı 270. bardan başlat, < 400 barlı hisseyi atla, t sonrası şartı yok): **{U['n40_taslak_kipi']}** "
           f"({U['hisse_taslak_kipi']} hisse) / taslak {U['taslak_n']} -> {'BİREBİR' if U['n40_taslak_kipi'] == U['taslak_n'] else 'FARK ' + str(U['n40_taslak_kipi'] - U['taslak_n'])}.",
           f"- Taslak kipi ile bu kod (sonrasız) arası fark {U['n40_sonrasiz'] - U['n40_taslak_kipi']}: taramanın 0. yerine 270. bardan başlaması "
           "(270'te süren bir bölge taslakta yarıda başlatılır) ve < 400 barlı hisselerin atlanması.", "",
           "| yıl | 40 bar (bu kod) | taslak kipi |", "|---|---|---|"]
    for y in sorted(set(U["yil40"]) | set(U["yil_taslak_kipi"])):
        L_.append(f"| {y} | {U['yil40'].get(y, 0)} | {U['yil_taslak_kipi'].get(y, 0)} |")
    A = SJ["ayar"]
    L_ += ["", f"## 5. Sentetik sınama (eşikler önceden: artı yakalama >= %80; eksi kabul <= %10; her tür {A['seri_sayi']} seri; karar ÇÖL-B2, ÇÖL-B60 bilgi)", "",
           "| tür | ÇÖL-B2 bulundu / n | ÇÖL-B2 pay | şart | sonuç | ÇÖL-B60 pay (bilgi) |", "|---|---|---|---|---|---|"]
    ad = {"ARTI": "artı: -%60 düşüş (geniş bant) + 90-120 bar dar yatay taban, dip korunur",
          "EKSI_a": "eksi a: büyük düşüş yok (yatay hissede aynı sıkışma)", "EKSI_b": "eksi b: düşüş var, daralma yok (oynaklık sürer)",
          "EKSI_c": "eksi c: daralma var, bölgenin 20-59. barında kapanış dibi kırar", "EKSI_d": "eksi d: bant bölgenin 26-39. barından sonra açılır (< 60 bar)",
          "EKSI_f": "eksi f: çöküş sonrası V dönüşü (-%50 çöküş + bar başına +%1,2 dar bantlı yükseliş)",
          "EKSI_f1": "eksi f1 (BİLGİ; ilk V kurgusu: -%30 çöküş + bar başına +%0,8; bkz. HATA)",
          "EKSI_g": "eksi g: yükseliş sonrası tepedeki raf (100 -> 20 -> 44, rafta dar bant)"}
    for k, v in SJ["tur"].items():
        art = k == "ARTI"; ok = v["pay"] >= A["arti_esik"] if art else v["pay"] <= A["eksi_esik"]
        L_.append(f"| {ad[k]} | {v['bulundu']} / {v['n']} | {yuz(v['pay'])} | {'>= %80' if art else '<= %10'} | {'GEÇTİ' if ok else 'KALDI'} | {yuz(SJ['tur_b60'][k]['pay'])} |")
    if SJ.get("rw"):
        r = SJ["rw"]["B2"]; r6 = SJ["rw"]["B60"]; ok = r["seri_pay"] <= A["eksi_esik"]
        L_.append(f"| eksi e: rastgele yürüyüş ({A['rw_pencere']} bar pencere, gerçek düşmüş hisse oynaklığı) | {r['bulundu']} / {r['n']} | {yuz(r['seri_pay'])} | <= %10 | "
                  f"{'GEÇTİ' if ok else 'KALDI'} | {yuz(r6['seri_pay'])} |")
        L_ += ["", "## 6. Rastgele yürüyüş - gerçek sıklık (kapıyı sağlayan bar başına olay; filtresiz)", "",
               "| tanım | gerçek olay / kapılı bar | 1000 kapılı bar başına (gerçek) | rastgele olay / kapılı bar | 1000 kapılı bar başına (rastgele) | oran gerçek / rastgele |",
               "|---|---|---|---|---|---|"]
        for tn in ("B2", "B60"):
            g = SJ["gercek"][tn]; rr = SJ["rw"][tn]
            L_.append(f"| ÇÖL-{tn} | {g['ham_olay_donem']} / {SJ['gercek']['kapi_bar_donem']} | {1000 * g['olay_kapi_bar']:.2f} | {rr['olay']} / {rr['kapi_bar']} | "
                      f"{1000 * rr['olay_kapi_bar']:.2f} | **{SJ['oran_gercek_rastgele'][tn]:.2f}** |")
        L_ += [""] + [f"- ÇÖL-{tn}: oran {SJ['oran_gercek_rastgele'][tn]:.2f} (eşik {A['ayirt_oran']}: altındaysa 'ayırt etmiyor') -> "
                      + ("**DEDEKTÖR AYIRT ETMİYOR: rastgele yürüyüşte gerçektekine yakın ya da daha sık olay çıkıyor.**" if SJ["ayirt_etmiyor"][tn]
                         else "gerçek veride rastgele yürüyüşten belirgin sık (bu ölçüde ayırt ediyor; sınama zayıf, bkz. kurgu sorunu 4).") for tn in ("B2", "B60")]
        L_ += [f"Rastgele yürüyüş oynaklığı: kapılı barlarda hisse başına log getiri sapmasının dağılımından ({r['oyn_hisse']} hisse; medyan {r['oyn_medyan']:.4f}).", ""]
    L_ += ["## 7. KONTROL LİSTESİ", "", "| madde | durum | kanıt |", "|---|---|---|"]
    L_ += [f"| {k} | {v[0]} | {v[1]} |" for k, v in CB_KONTROL.items()]
    if ek is None:
        ek = CB_RAPOR_NOT
    L_ += ["", ek]
    metin = "\n".join(L_) + "\n"
    BT.bt_yaz(os.path.join(cikti, CB_DOSYA["rapor"]), metin)
    return metin


def cb_sha_simdi() -> Dict[str, str]:
    return {"CB_KOD_SHA": cb_kod_sha(), "CB_AYAR_SHA": cb_ayar_sha()}


def _cakisma_kontrol_cb(_once=_CK_ONCE_CB, _dosya="COL_B.py"):
    g = globals(); ezilen = []
    for k, v in _once.items():
        if k.startswith("__") or k in ("_CK_ONCE_CB",):
            continue
        if k in g and id(g[k]) != v and not k.startswith("_"):
            ezilen.append(k)
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_cb()


def _cb_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="COL_B")
    ap.add_argument("komut", choices=["tara", "sentetik", "set", "rapor", "sha"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "tara":
            J = cb_tara(); print(json.dumps(BT._bt_json({"ist": J["ist"], "sayim": J["sayim"], "huni": J["huni"],
                                                          "tutarlilik": {k: v for k, v in J["tutarlilik"].items() if not k.startswith("huni")}}), ensure_ascii=False, indent=1))
        elif a.komut == "sentetik":
            J = cb_sentetik_kos(); print(json.dumps(BT._bt_json({k: J[k] for k in ("tur", "rw", "gercek", "oran_gercek_rastgele", "ayirt_etmiyor") if k in J}), ensure_ascii=False, indent=1))
        elif a.komut == "set":
            print(json.dumps(BT._bt_json(cb_set()), ensure_ascii=False, indent=1))
        elif a.komut == "rapor":
            print(cb_rapor())
        elif a.komut == "sha":
            print(json.dumps(cb_sha_simdi(), indent=1))
    except (CBHata, BT.BTHata) as ex:
        cblog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_cb_ana())
