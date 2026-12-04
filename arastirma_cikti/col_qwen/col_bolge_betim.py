# -*- coding: utf-8 -*-
"""
col_bolge_betim — CEMAL'İN TARİHLİ BÖLGELERİ için GENEL BÖLGE BETİMLEYİCİ (B01 BINBN 1D, B02 TEHOL 1W, ...).
Bölgeler arastirma_cikti/col_qwen/CEMAL_BOLGELER.json'dan OKUNUR (dosyaya yazılmaz). Özellikler: G1-G18 (col_binbn_betim tanımları), F1-F17
(col_kural_a1 tanımları); tanımlar DEĞİŞMEZ, 'bar' = o görünümün mumu. Betimleme: karar, iz iddiası, sonrası getirisi YOK.
Saklı sınav AÇILMAZ (yol kapısı col_qwen_kesif._kapi_yol). Ağ yok. Seri bölgenin son gününde KESİLİR (sonrası okunmaz / ölçülmez / yazılmaz).

Komutlar:
  python col_bolge_betim.py veri <kimlik> <klasör>   o bölgenin kendi periyodunda kimliksiz Qwen dosyası (QWEN_<kimlik>_VERI.txt) + anahtar
                                                       (QWEN_<kimlik>_ANAHTAR.json); klasör REPO DIŞINDA olmalı. Ölçüm değil.
  python col_bolge_betim.py ozsinama                  yalnız yapay veri (haftalık toplama, çarpan / ayrışma reddi, düzeltme izi, görünüm kuralları,
                                                       ortak özellik kuralı, elle özet, sonrası okunmuyor, Qwen metni)
  python col_bolge_betim.py kos                       ön kapı + bütün bölgeler (doğrulanamayan ölçülmez) + paket tabanı; COL_BOLGE_BETIM_SONUC.json,
                                                       COL_BOLGE_BETIM_RAPOR.md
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
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

_CK_ONCE_BL = {k: id(v) for k, v in dict(globals()).items()}   # çakışma kapısı: yüklenmeden önceki adlar

_BURA = os.path.dirname(os.path.abspath(__file__))
if _BURA not in sys.path:
    sys.path.insert(0, _BURA)
import col_qwen_kesif as K1     # noqa: E402  (_gec, _kapi_yol, _sha, _git, _f, QK_*; değiştirilmez)
import col_qwen_kesif2 as K2    # noqa: E402  (sozde_uzunluk; değiştirilmez)
import col_qwen_kesif3 as K3    # noqa: E402  (hata sınıfı)
import col_qwen_kesif4 as K4    # noqa: E402  (r1_sozde_denetim; değiştirilmez)
import col_kural_a1 as A1       # noqa: E402  (pencere, ozellik F1-F17, veri_yukle; değiştirilmez)
import col_binbn_betim as BB    # noqa: E402  (g_ozellik G1-G18, yuzdelik, BB_ISTEK, kimlik_tara, qwen_anahtar, bist_adim; değiştirilmez)

bllog = logging.getLogger("col.col_bolge_betim")
if not bllog.handlers:
    _ha = logging.StreamHandler(sys.stderr)
    _ha.setFormatter(logging.Formatter("%(asctime)s %(levelname)s col_bolge_betim: %(message)s", "%H:%M:%S"))
    bllog.addHandler(_ha)
    bllog.setLevel(logging.INFO)
    bllog.propagate = False


class BLHata(RuntimeError):
    """Durdurucu hata (kapı / veri / şema / ön kayıt)."""


# ================================================================ sabitler (ön kayıtla aynı; DEĞİŞMEZ)
BL_YOL = {
    "veri": BB.BB_YOL["veri"],
    "bolgeler": os.path.join(K1.QK_DIZIN, "CEMAL_BOLGELER.json"),
    "onkayit": os.path.join(K1.QK_DIZIN, "COL_BOLGE_BETIM_ON_KAYIT.md"),
    "sonuc": os.path.join(K1.QK_DIZIN, "COL_BOLGE_BETIM_SONUC.json"),
    "rapor": os.path.join(K1.QK_DIZIN, "COL_BOLGE_BETIM_RAPOR.md"),
    "bb_kod": os.path.abspath(BB.__file__), "a1_kod": os.path.abspath(A1.__file__),
    "bb_sonuc": BB.BB_YOL["sonuc"],
}
BL_SHA = {"veri": BB.BB_SHA["veri"],
          "bb_kod": "71705a3502dbdb229faa459d6b40f6daea71e30d2cd0930c089921a9bc30555b",
          "a1_kod": "abd506c1a10d87cfb04bfed909b36a3c8403ec2d4ffb9abef92398b56b207f40"}
BL_P = {"ayrisma": 0.007,          # bir mumun dört oranı ya da mumlar arası çarpan bu bağıl yayılımı aşarsa DOĞRULANAMADI
        "duzeltme_esik": 0.25,     # |günlük kapanış getirisi| > %25 -> DÜZELTME İZİ ŞÜPHESİ (BIST günlük sınırı %10)
        "duzeltme_geri": 250,      # bölge + öncesindeki 250 günlük bar
        "once_max": 250,           # ölçüm penceresi: her görünümde bölgeden önce en çok 250 bar (paket kitaplık pencereleri gibi)
        "hafta_min": 8,            # 1D bölge için haftalık görünüm yalnız bölge >= 8 haftalık mum içeriyorsa
        "qwen_hafta_once": 80,     # Qwen dosyası: haftalıkta bölgeden önce en çok 80 mum
        "hane": 2,                 # ekran hanesi (BIST TL fiyatı 2 hane; JSON sayısında sondaki sıfır kaybolduğu için JSON'dan okunmaz)
        "izgara_tol": 1e-3,        # TL; bant adımı ızgarasına uzaklık
        "hacim_uyari": 0.01,       # ekran hacmiyle bağıl fark bundan büyükse uyarı (çarpan fiyattan; hacim ölçüte girmez)
        "uc_alt": 10.0, "uc_ust": 90.0,   # ortak özellik kuralı: rastgele 400 içinde yüzdelik <= 10 ya da >= 90
        "dip_yakin": 1.01, "sivri_n": 2, "hacim_once": 30, "tepe_geri": 120}
BL_DURUM = {"tamam": "DOGRULANDI", "red": "DOGRULANAMADI"}
BL_ORTAK = {"hepsi": "BUTUN TARIHLI ORNEKLERDE UCTA", "kismen": "KISMEN", "yok": "-"}
BL_PERIYOT = {"1D": "daily", "1W": "weekly"}
BL_ALAN = ("kimlik", "hisse", "periyot", "ilk_mum", "son_mum", "sinif", "sinir", "dogrulama")
BL_OZ = list(BB.BB_G) + list(A1.A1_OZ)


def _f(x):
    return K1._f(x)


# ================================================================ 1) bölgeler, seri, haftalık
def bolgeler_oku(yol: str = BL_YOL["bolgeler"]) -> Dict[str, Any]:
    """CEMAL_BOLGELER.json (yalnız okunur). Döner {'bolgeler': [...], 'sha': ...}. Şema denetimi; kimlik tekil."""
    with open(K1._kapi_yol(yol), "rb") as fh:
        ham = fh.read()
    B = json.loads(ham.decode("utf-8"))["bolgeler"]
    gor = set()
    for b in B:
        eks = [k for k in BL_ALAN if k not in b]
        if eks:
            raise BLHata(f"bölge şeması eksik {b.get('kimlik')}: {eks}")
        if b["periyot"] not in BL_PERIYOT or b["sinif"] not in ("col", "degil") or b["kimlik"] in gor:
            raise BLHata(f"bölge şeması geçersiz: {b['kimlik']}")
        if pd.Timestamp(b["ilk_mum"]) > pd.Timestamp(b["son_mum"]) or not b["dogrulama"]:
            raise BLHata(f"bölge tarihleri / doğrulama mumu geçersiz: {b['kimlik']}")
        gor.add(b["kimlik"])
    return {"bolgeler": B, "sha": hashlib.sha256(ham).hexdigest()}


def haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """Pazartesi-cuma haftaları (W-FRI): O ilk, H en yüksek, L en düşük, C son, V toplam; en az 1 işlem günü olan hafta.
    İndeks = haftanın CUMA günü (o gün işlem olmasa da)."""
    if not len(d):
        return d.copy()
    g = d.groupby(d.index.to_period("W-FRI"))
    w = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(), "Close": g.Close.last(), "Volume": g.Volume.sum(),
                      "gun": g.Close.size()})
    w.index = pd.DatetimeIndex([p.end_time.normalize() for p in w.index])
    return w[w.gun >= 1]


def gunluk_al(hisse: str, son: str, V: Optional[Dict[str, pd.DataFrame]] = None) -> pd.DataFrame:
    """Günlük dosya serisi, bölgenin son gününde KESİLİR (sonrası burada atılır). V verilmezse V_BIST.pkl (sha denetimli)."""
    if V is None:
        s = K1._sha(BL_YOL["veri"])
        if s != BL_SHA["veri"]:
            raise BLHata(f"veri sha tutmuyor: {s}")
        with open(K1._kapi_yol(BL_YOL["veri"]), "rb") as fh:
            Vt = pickle.load(fh)
        if hisse not in Vt:
            raise BLHata(f"{hisse} veride yok")
        d = Vt[hisse]
        del Vt
    else:
        d = V[hisse]
    d = d[["Open", "High", "Low", "Close", "Volume"]].copy()
    if not (d.index.is_unique and d.index.is_monotonic_increasing):
        raise BLHata(f"{hisse}: tarih indeksi tekil / artan değil")
    d = d.loc[:pd.Timestamp(son)]
    if not np.all(np.isfinite(d.to_numpy(float))):
        raise BLHata(f"{hisse}: sonlu olmayan değer")
    return d


# ================================================================ 2) doğrulama: çarpan, ayrışma, fiyat adımı, düzeltme izi
def carpan_dogrula(kendi: pd.DataFrame, dogrulama: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Çarpan (dosya / ekran) = bütün doğrulama mumlarının fiyat oranlarının ORTANCASI. Bir mumun dört oranının bağıl yayılımı ya da mum
    ortancalarının bağıl yayılımı > %0,7 -> DOĞRULANAMADI. Mum kendi görünümünde yoksa -> DOĞRULANAMADI. Hacim yalnız bilgi."""
    oran, mum, neden = [], [], []
    for m in dogrulama:
        t = pd.Timestamp(m["tarih"])
        if t not in kendi.index:
            neden.append(f"{m['tarih']}: mum görünümde yok"); continue
        r = kendi.loc[t]
        o = np.array([r.Open / m["o"], r.High / m["h"], r.Low / m["l"], r.Close / m["c"]], float)
        md = float(np.median(o)); yay = float((o.max() - o.min()) / md)
        mum.append({"tarih": m["tarih"], "oranlar": [float(x) for x in o], "ortanca": md, "yayilim": yay,
                    "hacim_ekran_dosya": float(m["v"] / r.Volume) if m.get("v") else None})
        if yay > BL_P["ayrisma"]:
            neden.append(f"{m['tarih']}: dört oran %{100 * yay:.2f} ayrışıyor")
        oran += list(o)
    D: Dict[str, Any] = {"mumlar": mum, "n_mum": len(mum)}
    if oran:
        f = float(np.median(oran)); D["carpan"] = f
        ms = [x["ortanca"] for x in mum]
        D["mumlar_arasi_yayilim"] = float((max(ms) - min(ms)) / f)
        if D["mumlar_arasi_yayilim"] > BL_P["ayrisma"]:
            neden.append(f"mumlar arası çarpan %{100 * D['mumlar_arasi_yayilim']:.2f} ayrışıyor")
        for x in mum:
            if x["hacim_ekran_dosya"] is not None:
                x["hacim_bagil_fark"] = float(x["hacim_ekran_dosya"] / f - 1)
                x["hacim_uyari"] = bool(abs(x["hacim_bagil_fark"]) > BL_P["hacim_uyari"])
    else:
        neden.append("doğrulama mumu yok")
    D["neden"] = neden
    D["durum"] = BL_DURUM["red"] if neden else BL_DURUM["tamam"]
    return D


def adim_sinama(dg: pd.DataFrame, f: float) -> Dict[str, Any]:
    """Günlük ölçek fiyatı (dosya / f) her barda kendi BIST bant adımında mı. 'hepsi' = verilen bütün barlar; 'son_tutarli_bas' = sondan geriye
    kesintisiz tutan ilk gün."""
    P = dg[["Open", "High", "Low", "Close"]].to_numpy(float) / f
    bd = np.vectorize(BB.bist_adim)(P)
    dv = np.abs(P - np.round(P / bd) * bd)
    kotu = (dv > BL_P["izgara_tol"]).any(1)
    i = len(kotu)
    while i > 0 and not kotu[i - 1]:
        i -= 1
    return {"bar": int(len(P)), "izgara_disi_bar": int(kotu.sum()), "en_buyuk_sapma": float(dv.max()) if len(P) else math.nan,
            "hepsi": bool(len(P) and not kotu.any()), "son_tutarli_bas": str(dg.index[i].date()) if i < len(P) else None,
            "izgara_disi_ilk": str(dg.index[np.flatnonzero(kotu)[0]].date()) if kotu.any() else None,
            "izgara_disi_son": str(dg.index[np.flatnonzero(kotu)[-1]].date()) if kotu.any() else None}


def duzeltme_izi(dg: pd.DataFrame, s_gun: int) -> List[Dict[str, Any]]:
    """Bölge + öncesindeki 250 günlük barda |kapanış getirisi| > %25 olan günler (tarih, getiri)."""
    a = max(0, s_gun - BL_P["duzeltme_geri"])
    c = dg.Close.to_numpy(float)
    out = []
    for t in range(max(a, 1), len(c)):
        r = c[t] / c[t - 1] - 1
        if abs(r) > BL_P["duzeltme_esik"]:
            out.append({"tarih": str(dg.index[t].date()), "getiri": float(r)})
    return out


# ================================================================ 3) görünümler
def olcekle(dg: pd.DataFrame, f: float, yuvarla: bool) -> pd.DataFrame:
    """Ekran ölçeği: fiyat = dosya / f (yuvarla: bant adımı ızgarasına), hacim = dosya hacmi x f (tam sayı)."""
    G = pd.DataFrame(index=dg.index)
    for k in ("Open", "High", "Low", "Close"):
        x = dg[k].to_numpy(float) / f
        if yuvarla:
            bd = np.vectorize(BB.bist_adim)(x)
            x = np.round(np.round(x / bd) * bd, BL_P["hane"])
        G[k] = x
    G["Volume"] = np.round(dg["Volume"].to_numpy(float) * f)
    return G


def _bolge_sira(idx: pd.DatetimeIndex, ilk: pd.Timestamp, son: pd.Timestamp, haftalik_mi: bool) -> np.ndarray:
    """Görünümün bölge barları: günlükte tarih [ilk, son]; haftalıkta bölgenin bir gününü içeren haftalar (cuma etiketi; hafta = cuma-4 .. cuma)."""
    if haftalik_mi:
        return np.flatnonzero((idx >= ilk) & (idx - pd.Timedelta(days=4) <= son))
    return np.flatnonzero((idx >= ilk) & (idx <= son))


def gorunum(G: pd.DataFrame, ilk: str, son: str, haftalik_mi: bool) -> Dict[str, Any]:
    """Ölçek fiyatlı günlük seriden görünüm: haftalıksa topla; bölge barları; pencere = bölgeden önce en çok 250 bar + bölge."""
    V = haftalik(G) if haftalik_mi else G
    z = _bolge_sira(V.index, pd.Timestamp(ilk), pd.Timestamp(son), haftalik_mi)
    if not len(z):
        return {"m": 0}
    if not (np.diff(z) == 1).all() or z[-1] != len(V) - 1:
        raise BLHata("bölge barları ardışık değil ya da seri bölge sonunda kesilmemiş")
    a = max(0, int(z[0]) - BL_P["once_max"])
    V = V.iloc[a:]
    s = int(z[0]) - a
    return {"df": V[["Open", "High", "Low", "Close", "Volume"]], "s": s, "e": len(V) - 1, "m": len(V) - s, "once": s,
            "ad": "1W" if haftalik_mi else "1D"}


def hazirla(b: Dict[str, Any], V: Optional[Dict[str, pd.DataFrame]] = None) -> Dict[str, Any]:
    """Bir bölge: kesilmiş günlük seri, kendi görünümünde çarpan doğrulaması, fiyat adımı, düzeltme izi, görünümler.
    Görünüm kuralları: kendi periyodu her zaman; 1W bölgeye GÜNLÜK görünüm; 1D bölgeye HAFTALIK görünüm yalnız bölge >= 8 haftalık mum içeriyorsa."""
    dg = gunluk_al(b["hisse"], b["son_mum"], V)
    ilk, son = pd.Timestamp(b["ilk_mum"]), pd.Timestamp(b["son_mum"])
    hw = b["periyot"] == "1W"
    kendi_dosya = haftalik(dg) if hw else dg
    D = carpan_dogrula(kendi_dosya, b["dogrulama"])
    out: Dict[str, Any] = {"kimlik": b["kimlik"], "periyot": b["periyot"], "sinif": b["sinif"], "sinir": b["sinir"], "dogrulama": D, "gorunum": {}}
    if D["durum"] != BL_DURUM["tamam"]:
        return out
    f = D["carpan"]
    zg = np.flatnonzero((dg.index >= ilk) & (dg.index <= son))
    if not len(zg):
        raise BLHata(f"{b['kimlik']}: bölgede günlük bar yok")
    s_gun = int(zg[0])
    # fiyat adımı: ölçülen en geniş günlük aralıkta (haftalık görünümün 250 haftası ~ 1.250 gün; günlük 250 gün) -> bölge + öncesi 1.250 gün
    sp = dg.iloc[max(0, s_gun - 5 * BL_P["once_max"]):]
    A = adim_sinama(sp, f)
    out["adim"] = A
    out["adim_notu"] = "fiyat adımı sınaması geçti (ölçülen aralığın bütün günlük barları)" if A["hepsi"] else \
        f"yalnız ekran mumuyla doğrulandı ({D['n_mum']} mum); bant adımı ızgarası {A['son_tutarli_bas']} gününden itibaren tutuyor, öncesinde {A['izgara_disi_bar']} bar ızgara dışı"
    out["duzeltme_izi"] = duzeltme_izi(dg, s_gun)
    G = olcekle(dg, f, yuvarla=A["hepsi"])
    out["yuvarlandi"] = bool(A["hepsi"])
    kendi = gorunum(G, b["ilk_mum"], b["son_mum"], hw)
    out["gorunum"][b["periyot"]] = kendi
    if hw:
        out["gorunum"]["1D"] = gorunum(G, b["ilk_mum"], b["son_mum"], False)
    else:
        wv = gorunum(G, b["ilk_mum"], b["son_mum"], True)
        if wv["m"] >= BL_P["hafta_min"]:
            out["gorunum"]["1W"] = wv
        else:
            out["haftalik_notu"] = f"haftalıkta {wv['m']} mum: ölçülmedi"
    return out


# ================================================================ 4) ölçüm: G, F, elle okunur özet
def olc(g: Dict[str, Any]) -> Dict[str, Any]:
    d = g["df"]
    P = A1.pencere(d.Open, d.High, d.Low, d.Close, d.Volume)
    X = BB.g_ozellik(P, g["s"], g["e"])
    Fv = A1.ozellik(P, g["s"], g["e"])
    X.update({ad: float(Fv[j]) for j, ad in enumerate(A1.A1_OZ)})
    return X


def ozet(g: Dict[str, Any]) -> Dict[str, Any]:
    """Elle okunur özet (kendi periyodunda; bar no = bölge içi 1..m; geçerli barlar)."""
    d = g["df"]; s, e = g["s"], g["e"]
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "Volume"))
    ok = (h > l) & (v > 0)
    z = np.arange(s, e + 1); z = z[ok[z]]; m = len(z)
    pre = np.arange(0, s); pre = pre[ok[pre]]
    Z: Dict[str, Any] = {"mum": int(m), "once_bar": int(len(pre))}
    if not m:
        return Z
    lz = l[z]; dip = float(lz.min()); bar = lambda i: int(i - s + 1)
    tr = lambda i: str(d.index[i].date())
    tp = pre[-BL_P["tepe_geri"]:]
    if len(tp):
        tv = float(h[tp].max()); ti = int(tp[np.flatnonzero(h[tp] == tv)[-1]])
        Z.update({"tepe": tv, "tepe_tarih": tr(ti), "tepe_bolge_bar": int(np.sum(ok[ti + 1:s + 1])),
                  "dusus_tepe_bolge_acilis_yuzde": 100 * (o[z[0]] / tv - 1), "dusus_tepe_dip_yuzde": 100 * (dip / tv - 1)})
    Z.update({"dip": dip, "dip_bar": [bar(i) for i in z[lz == dip]], "dip_tarih": [tr(i) for i in z[lz == dip]],
              "dip_yakin_mum": int(np.sum(lz <= dip * BL_P["dip_yakin"])),
              "tam_esit_dip": int(np.sum(np.round(lz, BL_P["hane"]) == round(dip, BL_P["hane"])))})
    y = m // 2
    if y >= 1:
        d1, d2 = float(l[z[:y]].min()), float(l[z[-y:]].min())
        Z.update({"dip_ilk_yari": d1, "dip_ikinci_yari": d2, "dip_yukseliyor": bool(d2 > d1)})
    alt = np.minimum(o[z], c[z]) - l[z]; ust = h[z] - np.maximum(o[z], c[z])
    Z.update({"alt_fitil_ort": float(alt.mean()), "ust_fitil_ort": float(ust.mean()),
              "alt_ust": float(alt.mean() / ust.mean()) if ust.mean() > 0 else math.nan,
              "yesil_pay": float(np.mean(c[z] > o[z])), "kapanis_yeri_G5": float(np.mean((c[z] - l[z]) / (h[z] - l[z])))})
    p30 = pre[-BL_P["hacim_once"]:]
    if len(p30):
        Z["hacim_bolge_once30"] = float(np.median(v[z]) / np.median(v[p30]))
    if len(pre) >= 2:
        sb = int(pre[-1]); p31 = pre[:-1][-BL_P["hacim_once"]:]
        Z["dusus_son_bar_hacim_once30"] = float(v[sb] / np.median(v[p31]))
        Z["dusus_son_bar_tarih"] = tr(sb)
    sr = np.argsort(-ust, kind="stable")[:BL_P["sivri_n"]]
    Z["ust_sivri"] = [{"bar": bar(z[i]), "tarih": tr(z[i]), "H": float(h[z[i]]), "C": float(c[z[i]]), "ust_fitil": float(ust[i])} for i in sr]
    return Z


def ortak_kural(yz: Dict[str, Optional[float]]) -> Dict[str, Any]:
    """yz: bölge kimliği -> günlük görünüm değerinin rastgele 400 içindeki yüzdeliği (sinif 'col' olan, doğrulanmış bölgeler).
    HEPSİ <= 10 ya da HEPSİ >= 90 -> 'BÜTÜN TARİHLİ ÖRNEKLERDE UÇTA'; en az biri uçta, hepsi değil -> 'KISMEN'; tanımsız uçta sayılmaz."""
    vals = list(yz.values())
    alt = [x is not None and x <= BL_P["uc_alt"] for x in vals]; ust = [x is not None and x >= BL_P["uc_ust"] for x in vals]
    if vals and all(alt):
        return {"etiket": BL_ORTAK["hepsi"], "yan": "dusuk", "n": len(vals)}
    if vals and all(ust):
        return {"etiket": BL_ORTAK["hepsi"], "yan": "yuksek", "n": len(vals)}
    if any(alt) or any(ust):
        return {"etiket": BL_ORTAK["kismen"], "yan": None, "n": len(vals), "ucta": int(sum(a or u for a, u in zip(alt, ust)))}
    return {"etiket": BL_ORTAK["yok"], "yan": None, "n": len(vals)}


# ================================================================ 5) Qwen dosyası
def istek_metni(ad: str) -> str:
    """BINBN istek metni AYNEN; yalnız ilk cümlede 'daily' yerine görünümün adı."""
    k = "You are given the daily OHLCV bars"
    if BB.BB_ISTEK.count(k) != 1:
        raise BLHata("istek metninde ilk cümle bulunamadı")
    return BB.BB_ISTEK.replace(k, f"You are given the {ad} OHLCV bars", 1)


def qwen_cerceve(g: Dict[str, Any]) -> Dict[str, Any]:
    """Qwen'e gidecek çerçeve: haftalıkta bölgeden önce en çok 80 mum; fiyat ekran hanesine yuvarlı."""
    d = g["df"]; s = g["s"]
    if g["ad"] == "1W" and s > BL_P["qwen_hafta_once"]:
        d = d.iloc[s - BL_P["qwen_hafta_once"]:]; s = BL_P["qwen_hafta_once"]
    d = d.copy()
    for k in ("Open", "High", "Low", "Close"):
        d[k] = np.round(d[k].to_numpy(float), BL_P["hane"])
    d["Volume"] = d["Volume"].round().astype(np.int64)
    return {"df": d, "s": s}


def qwen_metin(g: Dict[str, Any]) -> str:
    q = qwen_cerceve(g)
    return istek_metni(BL_PERIYOT[g["ad"]]) + "\n\n" + BB.BB_AYRAC + "\n" + BB.qwen_csv(q["df"], q["s"]) + "\n"


def veri_komut(kimlik: str, klasor: str) -> Dict[str, Any]:
    cd = os.path.abspath(klasor)
    if cd == K1.KOK or cd.startswith(K1.KOK + os.sep):
        raise BLHata(f"Qwen dosyası repo içine yazılmaz: {cd}")
    BL = bolgeler_oku()
    b = next((x for x in BL["bolgeler"] if x["kimlik"] == kimlik), None)
    if b is None:
        raise BLHata(f"bölge yok: {kimlik}")
    H = hazirla(b)
    A: Dict[str, Any] = {"kimlik": kimlik, "dogrulama": H["dogrulama"], "bolgeler_sha": BL["sha"]}
    if H["dogrulama"]["durum"] != BL_DURUM["tamam"]:
        raise BLHata(f"{kimlik}: {BL_DURUM['red']}: {H['dogrulama']['neden']} (Qwen dosyası yazılmadı)")
    g = H["gorunum"][b["periyot"]]
    metin = qwen_metin(g)
    iz = BB.kimlik_tara(metin)
    if iz:
        raise BLHata(f"Qwen dosyasında kimlik izi: {iz}")
    q = qwen_cerceve(g)
    geri = BB.csv_oku(metin)
    if len(geri) != len(q["df"]) or int(geri.in_region.sum()) != g["m"] or int(geri.in_region.iloc[-1]) != 1 \
            or not np.allclose(geri[["open", "high", "low", "close"]].to_numpy(float), q["df"][["Open", "High", "Low", "Close"]].to_numpy(float)):
        raise BLHata("Qwen CSV geri okumada tutarsız")
    A.update(BB.qwen_anahtar(q["df"], q["s"]))
    A.update({"gorunum": g["ad"], "adim": H["adim"], "adim_notu": H["adim_notu"], "duzeltme_izi": H["duzeltme_izi"], "yuvarlandi": H["yuvarlandi"],
              "qwen_dosya_sha256": hashlib.sha256(metin.encode("utf-8")).hexdigest()})
    os.makedirs(cd, exist_ok=True)
    yv = os.path.join(cd, f"QWEN_{kimlik}_VERI.txt"); ya = os.path.join(cd, f"QWEN_{kimlik}_ANAHTAR.json")
    with open(yv, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(metin)
    with open(ya, "w", encoding="utf-8") as fh:
        json.dump(A, fh, ensure_ascii=False, indent=1, default=_f)
    bllog.info("yazıldı: %s (%d satır, bölge %d), %s", yv, len(q["df"]), g["m"], ya)
    return {"veri": yv, "anahtar": ya, "A": A}


# ================================================================ 6) paket tabanı (col_binbn_betim.kos ile AYNI hesap)
def paket_matris() -> Dict[str, Any]:
    D = A1.veri_yukle(); W, PW, HS = D["W"], D["PW"], D["hisse"]
    SL = K2.sozde_uzunluk(W)
    M: List[Dict[str, Any]] = []
    for r in W.itertuples():
        P = PW[r.win_id]; N = P["n"]
        if r.family == "LIBRARY":
            M.append({"tur": "LIB_YES" if r.label == "LIB_YES" else "LIB_NO", "w": r.win_id, "s": int(r.region_start), "e": int(r.region_end)})
        elif SL[r.win_id] is not None:
            M.append({"tur": "BG", "w": r.win_id, "s": N - SL[r.win_id], "e": N - 1})
    K4.r1_sozde_denetim([{"win_id": x["w"], "kume": "BG", "rs": x["s"], "re": x["e"]} for x in M if x["tur"] == "BG"])
    say = {t: sum(1 for x in M if x["tur"] == t) for t in ("LIB_YES", "LIB_NO", "BG")}
    if say["LIB_YES"] != 37 or say["LIB_NO"] != 7:
        raise BLHata(f"paket madde sayıları beklenmeyen: {say}")
    X = np.vstack([np.r_[[BB.g_ozellik(PW[x["w"]], x["s"], x["e"])[k] for k in BB.BB_G], A1.ozellik(PW[x["w"]], x["s"], x["e"])] for x in M])
    tur = np.array([x["tur"] for x in M])
    del D, PW, HS
    return {"col_37": X[tur == "LIB_YES"], "rastgele_400": X[tur == "BG"], "say": say}


# ================================================================ 7) ÖZ SINAMA (yalnız yapay veri)
def _yapay_gunluk(N: int = 400, tohum: int = 4, bas: str = "2030-01-07") -> pd.DataFrame:
    r = np.random.default_rng(tohum)
    ix = pd.bdate_range(bas, periods=N)
    ix = ix[r.random(N) > 0.05]                                        # tatil boşlukları
    n = len(ix)
    c = np.round((20 + np.cumsum(r.normal(0, 0.15, n)).clip(-15, None)) / 0.02) * 0.02
    o = np.round((c + r.normal(0, 0.05, n)) / 0.02) * 0.02; h = np.maximum(o, c) + 0.02 * r.integers(1, 6, n); l = np.minimum(o, c) - 0.02 * r.integers(1, 6, n)
    return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": r.integers(1000, 9000, n).astype(float)}, index=ix)


def ozsinama() -> Dict[str, Any]:
    S: Dict[str, Any] = {}

    def iddia(ad, ham, kosul):
        S[ad] = {"ham": ham, "sonuc": bool(kosul)}
        bllog.info("öz sınama: %s | ham %s | %s", ad, ham, "GEÇTİ" if kosul else "KALDI")
        if not kosul:
            raise BLHata(f"öz sınama KALDI: {ad} (ham {ham})")

    # (1) haftalık toplama (elle): pzt-sal-çar (perşembe-cuma tatil) + sonraki hafta yalnız cuma
    ix = pd.DatetimeIndex(["2030-01-07", "2030-01-08", "2030-01-09", "2030-01-18"])
    d = pd.DataFrame({"Open": [10.0, 11, 12, 20], "High": [12.0, 15, 13, 21], "Low": [9.0, 10, 8, 19], "Close": [11.0, 12, 9, 20.5],
                      "Volume": [100.0, 200, 300, 50]}, index=ix)
    w = haftalik(d)
    iddia("haftalık: O ilk, H en yüksek, L en düşük, C son, V toplam; cuma etiketi; boş hafta yok; tek günlü hafta var",
          {"index": [str(x.date()) for x in w.index], "satir": w.drop(columns="gun").to_numpy().tolist()},
          [str(x.date()) for x in w.index] == ["2030-01-11", "2030-01-18"] and w.iloc[0][["Open", "High", "Low", "Close", "Volume"]].tolist() == [10, 15, 8, 9, 600]
          and w.iloc[1][["Open", "High", "Low", "Close", "Volume"]].tolist() == [20, 21, 19, 20.5, 50])
    # (2) çarpan, ayrışma reddi
    fy = 0.5164
    dg = _yapay_gunluk(); dd = dg.copy(); dd[["Open", "High", "Low", "Close"]] *= fy; dd["Volume"] /= fy
    wk = haftalik(dd); wr = haftalik(dg)
    t1, t2 = wk.index[20], wk.index[50]
    mm = lambda t, k=1.0: {"tarih": str(t.date()), "o": float(wr.loc[t].Open) * k, "h": float(wr.loc[t].High) * k, "l": float(wr.loc[t].Low) * k,
                           "c": float(wr.loc[t].Close) * k, "v": float(wr.loc[t].Volume)}
    D1 = carpan_dogrula(wk, [mm(t1), mm(t2)])
    bozuk = mm(t1); bozuk["h"] *= 1.01
    D2 = carpan_dogrula(wk, [bozuk, mm(t2)])
    D3 = carpan_dogrula(wk, [mm(t1), mm(t2, 1.008)])
    D4 = carpan_dogrula(wk, [mm(t1), mm(t2, 1.004)])
    D5 = carpan_dogrula(wk, [{"tarih": "2030-01-09", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}])
    iddia("çarpan: iki temiz mum -> geri bulunur (DOĞRULANDI); bir mumun dört oranı %1 ayrışık -> DOĞRULANAMADI; mumlar arası %0,8 -> DOĞRULANAMADI; %0,4 -> geçer; görünümde olmayan tarih -> DOĞRULANAMADI",
          {"f": D1.get("carpan"), "durum": [x["durum"] for x in (D1, D2, D3, D4, D5)], "hacim_fark": D1["mumlar"][0]["hacim_bagil_fark"]},
          abs(D1["carpan"] - fy) < 1e-9 and [x["durum"] for x in (D1, D2, D3, D4, D5)] == [BL_DURUM["tamam"], BL_DURUM["red"], BL_DURUM["red"], BL_DURUM["tamam"], BL_DURUM["red"]]
          and abs(D1["mumlar"][0]["hacim_bagil_fark"]) < 1e-9)
    # (3) fiyat adımı ve düzeltme izi
    A = adim_sinama(dd, fy)
    dk = dd.copy(); dk.iloc[:30, :4] *= 1.013
    Ak = adim_sinama(dk, fy)
    iddia("fiyat adımı: ızgarada seri 'hepsi'; ilk 30 bar başka çarpanla -> ızgara dışı, tutarlı başlangıç 31. gün",
          {"hepsi": A["hepsi"], "kotu": Ak["izgara_disi_bar"], "bas": Ak["son_tutarli_bas"]},
          A["hepsi"] and not Ak["hepsi"] and 25 <= Ak["izgara_disi_bar"] <= 30 and Ak["son_tutarli_bas"] == str(dk.index[30].date()))
    dz = dg.copy(); c = dz.Close.to_numpy().copy(); c[200:] *= 1.30; dz["Close"] = c; c9 = dg.Close.to_numpy().copy(); c9[100:] *= 1.09
    di = duzeltme_izi(dz, 300); d9 = duzeltme_izi(dg.assign(Close=c9), 300)
    iddia("düzeltme izi: +%30 gün tarihiyle bulunur, +%9 bulunmaz; 250 günden eski gün bakılmaz",
          {"iz": di, "iz9": len(d9), "eski": len(duzeltme_izi(dz, 460))},
          len(di) == 1 and di[0]["tarih"] == str(dz.index[200].date()) and not d9 and len(duzeltme_izi(dz, 460)) == 0)
    # (4) görünüm kuralları + sonrası okunmuyor (hazirla, yapay V sözlüğü)
    gun = dd.index
    b1w = {"kimlik": "Y1", "hisse": "YAPAY", "periyot": "1W", "ilk_mum": str((wk.index[60] - pd.Timedelta(days=4)).date()), "son_mum": str(wk.index[69].date()),
           "sinif": "col", "sinir": "cemal", "dogrulama": [mm(wk.index[65])]}
    H = hazirla(b1w, {"YAPAY": dd})
    gw, gd = H["gorunum"]["1W"], H["gorunum"]["1D"]
    gunler = gun[(gun >= pd.Timestamp(b1w["ilk_mum"])) & (gun <= pd.Timestamp(b1w["son_mum"]))]
    iddia("1W bölge: kendi görünümü 10 mum; GÜNLÜK görünüm aynı takvim aralığı; pencere bölgeden önce en çok 250 bar; sonda kesik; ızgara tutunca yuvarlı",
          {"m_w": gw["m"], "m_d": gd["m"], "gun": len(gunler), "once_d": gd["once"], "yuvarla": H["yuvarlandi"]},
          gw["m"] == 10 and gd["m"] == len(gunler) and gd["once"] == min(250, int(np.sum(gun < pd.Timestamp(b1w["ilk_mum"])))) and gw["df"].index[-1] == wk.index[69]
          and gd["df"].index[-1] == gunler[-1] and H["yuvarlandi"] and abs(gd["df"].Close.iloc[-1] - dg.Close.loc[gunler[-1]]) < 1e-9)
    b1d = {"kimlik": "Y2", "hisse": "YAPAY", "periyot": "1D", "ilk_mum": str(gun[300].date()), "son_mum": str(gun[325].date()), "sinif": "col", "sinir": "cemal",
           "dogrulama": [{"tarih": str(gun[310].date()), "o": float(dg.Open.iloc[310]), "h": float(dg.High.iloc[310]), "l": float(dg.Low.iloc[310]),
                          "c": float(dg.Close.iloc[310]), "v": float(dg.Volume.iloc[310])}]}
    Hd = hazirla(b1d, {"YAPAY": dd})
    b1d8 = dict(b1d, son_mum=str(gun[345].date()))
    Hd8 = hazirla(b1d8, {"YAPAY": dd})
    iddia("1D bölge: < 8 haftalık mumda haftalık ölçülmez (not yazılır); >= 8'de haftalık görünüm var",
          {"not": Hd.get("haftalik_notu"), "8": list(Hd8["gorunum"]), "m_w8": Hd8["gorunum"].get("1W", {}).get("m")},
          "1W" not in Hd["gorunum"] and "ölçülmedi" in Hd.get("haftalik_notu", "") and "1W" in Hd8["gorunum"] and Hd8["gorunum"]["1W"]["m"] >= 8)
    dx = dd.copy(); dx.loc[dx.index > pd.Timestamp(b1w["son_mum"]), ["Open", "High", "Low", "Close"]] *= 7.0; dx.loc[dx.index > pd.Timestamp(b1w["son_mum"]), "Volume"] = 1.0
    Hx = hazirla(b1w, {"YAPAY": dx})
    esit = all(np.array_equal(Hx["gorunum"][k]["df"].to_numpy(), H["gorunum"][k]["df"].to_numpy()) for k in ("1W", "1D"))
    oz1 = {**olc(gw), **{"oz_" + k: str(v) for k, v in ozet(gw).items()}}; oz2 = {**olc(Hx["gorunum"]["1W"]), **{"oz_" + k: str(v) for k, v in ozet(Hx["gorunum"]["1W"]).items()}}
    ayni = all((isinstance(oz1[k], float) and math.isnan(oz1[k]) and math.isnan(oz2[k])) or oz1[k] == oz2[k] for k in oz1)
    iddia("sonrası okunmuyor: bölge sonrası barlar değişince görünümler, G / F ve özet aynı; Qwen metni aynı",
          {"gorunum": esit, "olcu": ayni}, esit and ayni and qwen_metin(gw) == qwen_metin(Hx["gorunum"]["1W"]))
    # (5) G / F görünüm üzerinde col_binbn_betim ve col_kural_a1 ile aynı (tanımlar değişmez)
    P = A1.pencere(gw["df"].Open, gw["df"].High, gw["df"].Low, gw["df"].Close, gw["df"].Volume)
    Gb = BB.g_ozellik(P, gw["s"], gw["e"]); Fb = A1.ozellik(P, gw["s"], gw["e"]); X = olc(gw)
    iddia("olc: G = col_binbn_betim.g_ozellik, F = col_kural_a1.ozellik (aynı pencere)", {"n": len(X)},
          all((math.isnan(X[k]) and math.isnan(Gb[k])) or X[k] == Gb[k] for k in BB.BB_G)
          and all((math.isnan(X[a]) and math.isnan(Fb[j])) or X[a] == Fb[j] for j, a in enumerate(A1.A1_OZ)) and len(X) == 36)
    # (6) elle özet (küçük örnek)
    ixs = pd.bdate_range("2031-01-06", periods=40)
    o = np.full(40, 10.0); h = np.full(40, 10.5); l = np.full(40, 9.5); c = np.full(40, 10.2); v = np.full(40, 100.0)
    h[10] = 20.0; v[29] = 900.0                                         # tepe bar 10; düşüşün son barı 29 (hacim 9 kat)
    zo = [5.0, 5.2, 5.1, 5.0, 5.3, 5.1, 5.2, 5.0, 5.1, 5.4]; zc = [5.2, 5.0, 5.2, 5.3, 5.1, 5.2, 5.0, 5.2, 5.3, 5.5]
    zl = [4.90, 4.94, 5.00, 4.90, 5.04, 5.00, 4.95, 4.99, 5.05, 5.10]; zh = [5.3, 5.3, 5.3, 5.6, 5.4, 5.3, 5.3, 5.3, 5.8, 5.6]
    o[30:], c[30:], l[30:], h[30:] = zo, zc, zl, zh; v[30:] = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
    gz = {"df": pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "Volume": v}, index=ixs), "s": 30, "e": 39, "m": 10, "ad": "1D"}
    Oz = ozet(gz)
    alt = np.minimum(zo, zc) - np.array(zl); ust = np.array(zh) - np.maximum(zo, zc)
    bek = {"mum": 10, "tepe": 20.0, "tepe_bolge_bar": 20, "dip": 4.9, "dip_bar": [1, 4], "dip_yakin_mum": 3, "tam_esit_dip": 2, "dip_ilk_yari": 4.9,
           "dip_ikinci_yari": 4.95, "dip_yukseliyor": True, "yesil_pay": 0.7, "hacim_bolge_once30": 550.0 / 100.0, "dusus_son_bar_hacim_once30": 9.0}
    fark = {k: (Oz.get(k), b) for k, b in bek.items() if not (Oz.get(k) == b or (isinstance(b, float) and abs(Oz.get(k, math.nan) - b) < 1e-12))}
    sv = [x["bar"] for x in Oz["ust_sivri"]]
    iddia("elle özet: tepe, tepeden bölgeye bar, dip ve barları, %1 içi, tam eşit dip, dip yarıları, yeşil pay, hacim oranları, iki üst sivri",
          {"fark": fark, "sivri": sv, "alt_ust": (_f(Oz["alt_ust"]), _f(alt.mean() / ust.mean())), "dusus": _f(Oz["dusus_tepe_dip_yuzde"])},
          not fark and sv == [9, 4] and abs(Oz["alt_ust"] - alt.mean() / ust.mean()) < 1e-12 and abs(Oz["dusus_tepe_dip_yuzde"] - (4.9 / 20 - 1) * 100) < 1e-9)
    # (7) ortak özellik kuralı
    ok_ = {"hepsi_alt": ortak_kural({"B1": 3.0, "B2": 10.0})["etiket"], "hepsi_ust": ortak_kural({"B1": 95.0, "B2": 90.0})["etiket"],
           "karisik_yan": ortak_kural({"B1": 3.0, "B2": 95.0})["etiket"], "biri": ortak_kural({"B1": 3.0, "B2": 50.0})["etiket"],
           "hic": ortak_kural({"B1": 40.0, "B2": 60.0})["etiket"], "tanimsiz": ortak_kural({"B1": 3.0, "B2": None})["etiket"]}
    iddia("ortak kural: hepsi aynı yanda uçta -> BÜTÜN; karışık yan / biri -> KISMEN; hiçbiri -> '-'; tanımsız uçta sayılmaz", ok_,
          ok_ == {"hepsi_alt": BL_ORTAK["hepsi"], "hepsi_ust": BL_ORTAK["hepsi"], "karisik_yan": BL_ORTAK["kismen"], "biri": BL_ORTAK["kismen"],
                  "hic": BL_ORTAK["yok"], "tanimsiz": BL_ORTAK["kismen"]})
    # (8) Qwen metni: 'weekly' / 'daily', 80 mum sınırı, kimliksiz
    mt = qwen_metin(gw); q = qwen_cerceve(gw); geri = BB.csv_oku(mt)
    iddia("Qwen: haftalıkta 'weekly' (metnin geri kalanı aynen), öncesi en çok 80 mum, bölge 10 satır, kimlik / tarih yok",
          {"once": q["s"], "satir": len(geri), "iz": BB.kimlik_tara(mt)},
          mt.startswith(BB.BB_ISTEK.replace("the daily OHLCV", "the weekly OHLCV", 1)) and q["s"] == min(80, gw["s"]) and int(geri.in_region.sum()) == 10
          and len(geri) == q["s"] + 10 and not BB.kimlik_tara(mt) and istek_metni("daily") == BB.BB_ISTEK)
    # (9) kaynak
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        kay = fh.read()
    yasak = [x for x in ("sinav" + "_bars", "sinav" + "_", "import " + "socket", "import " + "requests", "url" + "lib.request", "import " + "subprocess") if x in kay]
    iddia("kaynakta sınav dosyası / bölümü adı ve ağ / süreç modülü yok", yasak, not yasak)
    return S


# ================================================================ 8) ÖN KAPI
def on_kapi() -> Dict[str, Any]:
    import IZ_KARNE
    Z: Dict[str, Any] = {}
    Z["paket_sha"] = K1._sha(K1.QK_YOL["paket"])
    if Z["paket_sha"] != K1.QK_PAKET_SHA:
        raise BLHata(f"paket sha tutmuyor: {Z['paket_sha']}")
    for ad, bek in BL_SHA.items():
        s = K1._sha(BL_YOL[ad])
        if s != bek:
            raise BLHata(f"{ad} sha tutmuyor: {s}")
    for ad, bek in A1.A1_KOD_SHA.items():
        s = K1._sha(A1.A1_YOL[ad])
        if s != bek:
            raise BLHata(f"{ad} sha tutmuyor: {s}")
    IZ_KARNE.ik_kontrol_kapisi(BL_YOL["onkayit"])
    rel = os.path.relpath(BL_YOL["onkayit"], K1.KOK)
    son = K1._git("log", "-1", "--format=%H %cI", "--", rel).strip()
    if not son:
        raise BLHata("ön kayıt git'te commit'li değil")
    if K1._git("status", "--porcelain", "--", rel).strip():
        raise BLHata("ön kayıt commit'ten sonra değişmiş")
    Z["onkayit_commit"], Z["onkayit_commit_zaman"] = son.split(" ", 1)
    with open(BL_YOL["onkayit"], encoding="utf-8") as fh:
        m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", fh.read())
    kod = K1._sha(os.path.abspath(__file__))
    if not m or m.group(1) != kod:
        raise BLHata(f"ön kayıttaki kod sha dosyanın sha'sı ({kod[:12]}) değil")
    Z["kod_sha"] = kod
    Z["kos_zaman"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return Z


# ================================================================ 9) ÖLÇÜM (AŞAMA 2)
def kos() -> Dict[str, Any]:
    Z = on_kapi()
    BL = bolgeler_oku()
    Z["bolgeler_sha"] = BL["sha"]; Z["bolgeler"] = [b["kimlik"] for b in BL["bolgeler"]]
    bllog.info("ön kapı açık: ön kayıt %s, kod %s, bölgeler %s (sha %s)", Z["onkayit_commit"][:10], Z["kod_sha"][:12], Z["bolgeler"], BL["sha"][:12])
    PK = paket_matris()
    R: Dict[str, Any] = {"meta": Z, "parametre": BL_P, "ozellik": BL_OZ, "paket_say": PK["say"], "bolge": {}}
    for b in BL["bolgeler"]:
        H = hazirla(b)
        r: Dict[str, Any] = {k: H.get(k) for k in ("periyot", "sinif", "sinir", "dogrulama", "adim", "adim_notu", "duzeltme_izi", "yuvarlandi", "haftalik_notu")}
        r["hisse"] = b["hisse"]; r["ilk_mum"] = b["ilk_mum"]; r["son_mum"] = b["son_mum"]
        if H["dogrulama"]["durum"] != BL_DURUM["tamam"]:
            r["olcum"] = BL_DURUM["red"]; R["bolge"][b["kimlik"]] = r; continue
        r["gorunum"] = {}
        for ad, g in H["gorunum"].items():
            X = olc(g)
            gv = np.array([X[k] for k in BL_OZ], float)
            yz = {k: {"col_37": BB.yuzdelik(gv[j], PK["col_37"][:, j]), "rastgele_400": BB.yuzdelik(gv[j], PK["rastgele_400"][:, j])} for j, k in enumerate(BL_OZ)}
            r["gorunum"][ad] = {"m": g["m"], "once": g["once"], "deger": {k: _f(X[k]) for k in BL_OZ}, "yuzdelik": yz,
                                "karsilastirilabilir": ad == "1D", "ozet": ozet(g)}
            if ad == "1D" and b["kimlik"] == "B01" and os.path.exists(BL_YOL["bb_sonuc"]):      # tutarlılık: col_binbn_betim koşusuyla aynı
                with open(BL_YOL["bb_sonuc"], encoding="utf-8") as fh:
                    bb = json.load(fh)["binbn"]
                fk = [k for k in BB.BB_G if not ((bb["G_bolge"][k] is None and math.isnan(X[k])) or (bb["G_bolge"][k] is not None and abs(bb["G_bolge"][k] - X[k]) <= 1e-6 * max(1, abs(X[k]))))]
                r["bb_tutarlilik"] = {"farkli": fk}
                if fk:
                    raise BLHata(f"B01 günlük G değerleri col_binbn_betim sonucundan farklı: {fk}")
        R["bolge"][b["kimlik"]] = r
    cols = [k for k, r in R["bolge"].items() if r.get("sinif") == "col" and "gorunum" in r and "1D" in r["gorunum"]]
    R["ortak"] = {"bolgeler": cols, "kural": {k: ortak_kural({b: R["bolge"][b]["gorunum"]["1D"]["yuzdelik"][k]["rastgele_400"] for b in cols}) for k in BL_OZ}}
    with open(BL_YOL["sonuc"] + ".gecici", "w", encoding="utf-8") as fh:
        json.dump(R, fh, ensure_ascii=False, indent=1, default=lambda v: v.tolist() if isinstance(v, np.ndarray) else _f(v))
    os.replace(BL_YOL["sonuc"] + ".gecici", BL_YOL["sonuc"])
    rapor_yaz(R)
    bllog.info("yazıldı: %s, %s", BL_YOL["sonuc"], BL_YOL["rapor"])
    return R


def _s(x, d=3) -> str:
    return "tanımsız" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{d}f}".replace(".", ",")


def rapor_yaz(R: Dict[str, Any]) -> None:
    Z = R["meta"]
    L = ["# CEMAL'İN TARİHLİ BÖLGELERİ — GENEL BÖLGE BETİMLEMESİ (G1-G18, F1-F17, elle özet) — yalnız sayı", "",
         f"Paket sha {Z['paket_sha'][:12]} · kod sha {Z['kod_sha'][:12]} · ön kayıt commit {Z['onkayit_commit'][:10]} ({Z['onkayit_commit_zaman']}) · koşu {Z['kos_zaman']} · "
         f"bölgeler {', '.join(Z['bolgeler'])} (CEMAL_BOLGELER.json sha {Z['bolgeler_sha'][:12]})", "",
         f"Betimleme / aday: karar, iz iddiası, sonrası getirisi yok; n = bölge sayısı ({len(Z['bolgeler'])}). Yüzdelikler paket çöl 37 / rastgele 400 (günlük pencereler) "
         "içindedir; yalnız GÜNLÜK görünüm karşılaştırılabilir, haftalık görünümün yüzdelikleri 'ölçek farklı (bilgi)'.", ""]
    for kim, r in R["bolge"].items():
        D = r["dogrulama"]
        L += [f"## {kim} ({r['periyot']}, {r['ilk_mum']} .. {r['son_mum']}; sınıf {r['sinif']}; sınır {r['sinir']})", "",
              f"- Doğrulama: {D['durum']} ({D['n_mum']} mum; çarpan {_s(D.get('carpan'), 7)}; mumlar arası yayılım {_s(D.get('mumlar_arasi_yayilim'), 5)})"
              + (f"; neden: {'; '.join(D['neden'])}" if D["neden"] else "")]
        if r.get("olcum") == BL_DURUM["red"]:
            L += ["- ÖLÇÜLMEDİ (DOĞRULANAMADI)", ""]; continue
        L += [f"- Fiyat adımı: {r['adim_notu']}", f"- DÜZELTME İZİ ŞÜPHESİ: " + (", ".join(f"{x['tarih']} ({100 * x['getiri']:+.1f}%)" for x in r["duzeltme_izi"]) or "yok")]
        if r.get("haftalik_notu"):
            L.append(f"- {r['haftalik_notu']}")
        L.append("")
        gor = list(r["gorunum"])
        L += ["| özellik | " + " | ".join(f"{g} değer | {g} yüzdelik çöl 37 | {g} yüzdelik rastgele 400" + ("" if g == "1D" else " (ölçek farklı, bilgi)") for g in gor) + " |",
              "|---|" + "---|---|---|" * len(gor)]
        for k in BL_OZ:
            L.append(f"| {k} | " + " | ".join(f"{_s(r['gorunum'][g]['deger'][k])} | {_s(r['gorunum'][g]['yuzdelik'][k]['col_37'], 0)} | {_s(r['gorunum'][g]['yuzdelik'][k]['rastgele_400'], 0)}" for g in gor) + " |")
        O = r["gorunum"][r["periyot"]]["ozet"]
        L += ["", f"Elle okunur özet ({r['periyot']}):", "", "| ölçü | değer |", "|---|---|"]
        for k, v in O.items():
            L.append(f"| {k} | {v if not isinstance(v, float) else _s(v, 4)} |")
        L.append("")
    L += [f"## Ortak özellik kuralı (sınıf 'col', günlük görünüm, rastgele 400 içinde <= 10 ya da >= 90): bölgeler {', '.join(R['ortak']['bolgeler'])}", "",
          "| özellik | etiket | yan |", "|---|---|---|"]
    for k in BL_OZ:
        o = R["ortak"]["kural"][k]
        if o["etiket"] != BL_ORTAK["yok"]:
            L.append(f"| {k} | {o['etiket']} | {o['yan'] or '-'} |")
    with open(BL_YOL["rapor"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


# ================================================================ çakışma kapısı ve giriş
def _cakisma_kontrol_bl(_once=_CK_ONCE_BL, _dosya="col_bolge_betim.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bl()


def main(argv: List[str]) -> int:
    if not argv or argv[0] not in ("veri", "ozsinama", "kos"):
        print(__doc__); return 2
    try:
        if argv[0] == "veri":
            if len(argv) < 3:
                raise BLHata("kullanım: python col_bolge_betim.py veri <kimlik> <klasör>")
            V = veri_komut(argv[1], argv[2])
            print(json.dumps(V["A"], ensure_ascii=False, indent=1, default=_f))
        elif argv[0] == "ozsinama":
            S = ozsinama()
            print(json.dumps(S, ensure_ascii=False, indent=1, default=_f))
            print(f"ÖZ SINAMA GEÇTİ ({sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia)")
        else:
            kos()
        return 0
    except (BLHata, BB.BBHata, A1.A1Hata, K4.Q4Hata, K3.Q3Hata, K1.QKHata, K2.Q2Hata) as ex:
        bllog.error("%s", ex)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
