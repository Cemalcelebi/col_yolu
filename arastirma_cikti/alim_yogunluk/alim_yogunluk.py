# -*- coding: utf-8 -*-
"""
ALIM_YOGUNLUK (Ç329) — KAP'ta yazılı alıcı (ana ortak / içeriden alım + şirketin kendi geri alımı) hacmin ne kadarıysa sonrası farklı mı.

CEMAL (5 Aralık 2026): geri alım ve ana ortak alımı haberleri ("sermaye oranı da yükseliyor"); "bir yere varma umudun varsa aç".
Bağ: K27 (Ç99) 6.637 KAP pay alım satım bildiriminde net alımdan sonra 60 günde eşlerin %2,6-4,5 gerisinde (İZ DEĞİL). Ölçülmemiş
iki şey: (1) alımın o günkü HACİMDEKİ PAYI (yoğunluk Y); (2) şirketin KENDİ GERİ ALIMI ve sürekliliği.

KURAL_MOTORU
  K1 VERİ     : BIST fiyatı yfinance'tan YENİDEN (auto_adjust=True, actions; V_BIST.pkl yalnız sembol listesi), veri denetimi
                (geçerli bar V>0 ve H>L; |günlük getiri| > %25 = şüpheli; Yahoo hacminin bölünmeye göre düzeltildiğinin denetimi),
                fon krizi kesiği 2026-08-31.
  K2 KAP-B    : KAP 'Payların Geri Alınmasına İlişkin Bildirim' listesi (konu 4028328d6233239a01629b43e4694fae), liste <= 8.000 ise
                bildirim gövdesi (geri alım tablosu: tarih, nominal adet, sermayeye oran, fiyat).
  K3 OLAY     : A kolu (K27 pay alım satım bildirimleri: net, Y = net adet / işlem günlerinin O GÜNKÜ birimdeki hacmi), B kolu
                (B1 başlangıç, B2 süreklilik, B3 günlük geri alım / hacim); karar günü = KAP yayını, giriş = yayın gününden sonraki ilk
                takvim günü açılışı; 20 işlem gününde tek olay; hücre D1 (giriş 2022-07..2023-12) / D2 (2024-01..kesik).
  K4 ÖLÇÜ     : FI_OLCUT r60 ve eşli fark (aynı gün, 60 gün momentum beşliği x 20 gün TL likidite üçlüsü, OLAYSIZ eş);
                bilgi: M2r 15 mum, ham 15 mum eşli fark, mutlak paylar (+%20 / 60 gün; +%5 önce -%5'ten / 15 mum).
  K5 KARAR    : 2 Aralık 2026 kuralı (hücreler birleşik, ay kümeli bootstrap %95 alt uç > 0, anlamlı ters hücre yok); BH-FDR q=0,10;
                etiket sınırı BIST-ADAY (bilgi; ileri test).
  K6 PLASEBO  : her olay yerine aynı gün, aynı evrenden olaysız rastgele hisse, 200 tekrar; pay > %10 ya da |yanlılık| > 0,5 puan ->
                ÖLÇÜLEMEDİ (CETVEL KUSURLU). kos'tan ÖNCE koşulur.
  K7 ÖZ SINAMA: sentetik piyasada gömülü +5 puan yakalama / yokken geçirmeme; bölünmeli hisse birim çevirme; bozuk tarih;
                tekilleştirme; kesik; FON_IZI.fi_olcut_panel ile eşitlik.

Komutlar (repo kökünden):  python arastirma_cikti/alim_yogunluk/alim_yogunluk.py <veri|olay|ozsinama|plasebo|kos|onkayit|sha>
  veri [liste|govde|fiyat|denetim|hepsi]   olay   ozsinama   plasebo   kos   onkayit (ön kayıt için sayı tabloları + sha)
Ham veri (fiyat, KAP satırları, olay tabloları) AY_VERI klasörüne yazılır (repo dışı). Repoya yalnız bu dosya, ön kayıt, rapor, sonuç.
Kod değişirse Colab'da çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_AY = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_AY = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if "__file__" in globals() else os.getcwd()
if KOK_AY not in sys.path:
    sys.path.insert(0, KOK_AY)

aylog = logging.getLogger("col.alim_yogunluk")
if not aylog.handlers:
    _ay_h = logging.StreamHandler(sys.stderr)
    _ay_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s alim_yogunluk: %(message)s", "%H:%M:%S"))
    aylog.addHandler(_ay_h)
    aylog.setLevel(logging.INFO)

AY_SURUM = "alim_yogunluk v1.0 (2026-12-05)"
_AY_VARSAYILAN_W = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/veri"
AY_YOL = {"w": os.environ.get("AY_VERI", _AY_VARSAYILAN_W),
          "kap_a": os.environ.get("AY_KAP_A", "/tmp/iv/kap_iceriden"),
          "v_bist": os.environ.get("AY_V_BIST", "/tmp/veri/V_BIST.pkl"),
          "cikti": os.path.join(KOK_AY, "arastirma_cikti", "alim_yogunluk")}
AY_DOSYA = {"onkayit": "ALIM_YOGUNLUK_ON_KAYIT.md", "rapor": "ALIM_YOGUNLUK_RAPOR.md", "sonuc": "ALIM_YOGUNLUK_SONUC.json",
            "fiyat": "fiyat.pkl", "fiyat_meta": "fiyat_meta.json", "denetim": "veri_denetim.json",
            "b_liste": "b_liste.csv", "b_aylar": "b_liste_aylar.txt", "b_govde": "b_govde.csv.gz", "b_bos": "b_govde_bos.txt",
            "olay_a": "olay_A.csv", "olay_b": "olay_B.csv", "hipotez": "olay_hipotez.csv", "sayilar": "olay_sayilari.json",
            "plasebo": "plasebo.json", "satir": "kos_satir.csv"}

# SABİT EŞİKLER (sonuç görülmeden yazıldı; değişmez). FI_OLCUT ile ortak olanlar içe aktarılan değerle denetlenir (ay_esik_denetle).
AY_ESIK: Dict[str, Any] = {
    "fiyat_bas": "2021-07-01", "kriz": "2026-08-31", "a_bas": "2022-07-01",
    "donem": (("D1", "2022-07-01", "2023-12-31"), ("D2", "2024-01-01", "2026-08-31")),
    "ufuk": 60, "mom": 60, "likit": 20, "mom_kova": 5, "likit_kova": 3, "es_asgari": 3,
    "tekil": 20, "olaysiz": 20, "takvim_asgari": 30,
    "y_a1": 0.10, "toptan": 1.0, "hacim_kat": 3.0, "hacim_gun": 20,
    "b1_bos": 60, "b2_pencere": 20, "b2_n": 10, "b3": 0.05, "b3_ust": 1.0, "b_govde_gun": 60,
    "b_program_re": r"başlat|karar|program|proğram|pogram", "b_bitis_re": r"sonland|iptal|tamamlan|sona er",
    "supheli": 0.25, "bozuk_gun": 30,
    "bilgi_y": (0.05, 0.20), "bilgi_y_kucuk": 0.01, "bilgi_doran": 0.5,
    "m15": 15, "m2r_vol": 60, "hedef": 0.05, "stop": -0.05, "x20": 0.20,
    "bootstrap": 2000, "tohum": 329, "plasebo_n": 200, "plasebo_pay": 0.10, "plasebo_yanli": 0.005,
    "etki": 0.05, "n_esik": 30, "z": 1.96, "bh_q": 0.10,
    "b_govde_sinir": 8000, "kap_konu_b": "4028328d6233239a01629b43e4694fae", "kap_konu_b_ad": "Payların Geri Alınmasına İlişkin Bildirim",
    "b_liste_bas": "2022-01-01", "b_sayim_bas": "2022-07-01", "kap_bekle": 0.35, "kap_is": 3,
    "haric": r"MENKUL DE[ĞG]ER|YATIRIM MENKUL|PORTF[ÖO]Y Y[ÖO]NET|B[ÜU]Y[ÜU]KŞEH|MENKUL KIYMET",
}
AY_HIPOTEZ = ("A1", "A2", "A3", "B1", "B2", "B3")
AY_BILGI = ("A_hepsi", "A_y05", "A_y20", "A_y001", "A_doran05", "B_duyuru_hepsi", "B_program")
_AY_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_AY_KOD_RE = re.compile(r"^[A-Z][A-Z0-9]{2,5}$")


# ---------------------------------------------------------------- yardımcılar
def _ay_w(ad: str) -> str:
    os.makedirs(AY_YOL["w"], exist_ok=True)
    return os.path.join(AY_YOL["w"], AY_DOSYA.get(ad, ad))


def ay_sha(yol: Optional[str] = None) -> str:
    yol = yol or os.path.abspath(__file__)
    with open(yol, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ay_esik_sha(E: Optional[Dict[str, Any]] = None) -> str:
    return hashlib.sha256(json.dumps(E or AY_ESIK, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def _ay_json_yaz(yol: str, J: Any) -> None:
    metin = json.dumps(J, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    ay_sizinti(metin, yol)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin)


def ay_sizinti(metin: str, yol: str = "?") -> None:
    """E-posta biçimli dizgi yazılacak metinde varsa durur (kullanıcı bilgisi hiçbir dosyaya yazılmaz)."""
    m = _AY_EPOSTA.search(metin or "")
    if m:
        raise RuntimeError(f"sızıntı kapısı: e-posta biçimli dizgi yazılmak üzere ({yol})")


def ay_esik_denetle(E: Dict[str, Any] = AY_ESIK) -> None:
    """FI_OLCUT ile ortak parametreler aynı olmalı (ufuk, momentum, likidite, kova sayıları, kriz)."""
    try:
        import FON_IZI as F   # yalnız içe aktarılır; FON_IZI kendi çakışma kapısını taşır
    except Exception as ex:
        aylog.warning("FON_IZI içe aktarılamadı, FI_OLCUT denetimi atlandı: %s", ex)
        return
    O = F.FI_OLCUT
    fark = [k for k in ("ufuk", "mom", "likit", "mom_kova", "likit_kova", "kriz") if O[k] != E[k]]
    if fark:
        raise RuntimeError(f"AY_ESIK FI_OLCUT'tan ayrılıyor: {fark}")


def ay_kod(x: Any) -> Optional[str]:
    """KAP kod alanından ilk hisse kodu ('ATAGY, AVC' -> ATAGY); geçersizse None."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return None
    k = str(x).split(",")[0].strip().upper()
    return k if _AY_KOD_RE.match(k) else None


# ---------------------------------------------------------------- K1 VERİ
def ay_evren(E: Dict[str, Any] = AY_ESIK) -> Tuple[List[str], Dict[str, int]]:
    """Evren = V_BIST.pkl sembol listesi ∪ A bildirimlerinde geçen semboller ∪ B listesinde geçen semboller."""
    say: Dict[str, int] = {}
    S = set()
    try:
        V = pd.read_pickle(AY_YOL["v_bist"]); S |= set(map(str, V)); say["v_bist"] = len(V)
    except Exception as ex:
        aylog.error("V_BIST sembol listesi okunamadı: %s", ex); say["v_bist"] = 0
    LA = pd.read_csv(os.path.join(AY_YOL["kap_a"], "liste.csv.gz"))
    a = set(x for x in (ay_kod(i) if isinstance(i, str) and i.strip() else ay_kod(k) for i, k in zip(LA.ilgili, LA.kod)) if x)
    say["a_sembol"] = len(a); S |= a
    yb = _ay_w("b_liste")
    if os.path.exists(yb):
        LB = pd.read_csv(yb)
        b = set(x for x in (ay_b_sembol(r) for r in LB.itertuples()) if x); say["b_sembol"] = len(b); S |= b
    say["evren"] = len(S)
    return sorted(S), say


def ay_fiyat_indir(semboller: List[str], E: Dict[str, Any] = AY_ESIK, parti: int = 40) -> Dict[str, Any]:
    """yfinance, auto_adjust=True, actions=True; başlangıç E['fiyat_bas'], bitiş BUGÜN (sonraki bölünmeler hacim çarpanı için gerekir);
    fiyatlar sonra kriz gününde kesilir. Döner: {sembol: DataFrame(Open High Low Close Volume Bolunme)}, kayıp listesi."""
    import yfinance as yf
    V: Dict[str, pd.DataFrame] = {}; kayip: List[str] = []
    bit = (pd.Timestamp.today().normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    def al(grup: List[str]) -> Dict[str, pd.DataFrame]:
        out = {}
        d = yf.download([g + ".IS" for g in grup], start=E["fiyat_bas"], end=bit, auto_adjust=True, actions=True,
                        group_by="ticker", threads=True, progress=False)
        if d is None or not len(d):
            return out
        for g in grup:
            t = g + ".IS"
            if isinstance(d.columns, pd.MultiIndex):
                if t not in d.columns.get_level_values(0):
                    continue
                x = d[t].copy()
            else:
                x = d.copy()
            x = x.dropna(subset=[c for c in ("Open", "High", "Low", "Close") if c in x], how="all")
            if not len(x) or "Close" not in x:
                continue
            if "Stock Splits" not in x:
                x["Stock Splits"] = 0.0
            x = x[["Open", "High", "Low", "Close", "Volume", "Stock Splits"]].rename(columns={"Stock Splits": "Bolunme"})
            x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize()
            out[g] = x.astype(float)
        return out

    for k in range(0, len(semboller), parti):
        grup = semboller[k:k + parti]
        for deneme in range(3):
            try:
                R = al(grup); break
            except Exception as ex:
                aylog.warning("yfinance parti %d deneme %d: %s", k, deneme + 1, str(ex)[:120]); R = {}; time.sleep(5 * (deneme + 1))
        V.update(R)
        eksik = [g for g in grup if g not in R]
        for g in eksik:                                   # tek tek bir kez daha
            try:
                r1 = al([g])
                if g in r1:
                    V[g] = r1[g]
                else:
                    kayip.append(g)
            except Exception as ex:
                aylog.warning("yfinance %s: %s", g, str(ex)[:100]); kayip.append(g)
        aylog.info("fiyat %d/%d sembol, %d veri, %d kayıp", min(k + parti, len(semboller)), len(semboller), len(V), len(kayip))
        time.sleep(1.0)
    return {"V": V, "kayip": sorted(set(kayip)), "bit": bit}


def ay_gun_carpani(bol: pd.Series) -> pd.Series:
    """Her gün için o günden SONRAKİ bölünmelerin çarpımı (Yahoo hacmi / çarpan = o günün birimindeki adet).
    Yahoo bölünme günü s'de ratio r: s'den ÖNCEKİ günlerin hacmi r ile çarpılmış gelir."""
    r = bol.fillna(0.0).where(bol.fillna(0.0) > 0, 1.0).astype(float)
    sonra = r[::-1].cumprod()[::-1]          # s dahil sonrası
    return (sonra / r).astype(float)          # s hariç: t'den sonraki (t < s) bölünmeler


def ay_kes(V: Dict[str, pd.DataFrame], E: Dict[str, Any] = AY_ESIK) -> Dict[str, pd.DataFrame]:
    """Kriz kesiği: OHLCV kriz gününde kesilir; hacim gün birimi çarpanı kesikten ÖNCE bütün seriden hesaplanır (Carpan sütunu)."""
    kriz = pd.Timestamp(E["kriz"]); out = {}
    for s, d in V.items():
        d = d.sort_index(); d = d[~d.index.duplicated(keep="last")].copy()
        d["Carpan"] = ay_gun_carpani(d["Bolunme"]) if "Bolunme" in d else 1.0
        out[s] = d[d.index <= kriz]
    return out


def ay_veri_denetim(V: Dict[str, pd.DataFrame], E: Dict[str, Any] = AY_ESIK) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """Geçerli bar (V>0, H>L) ve şüpheli gün (|geçerli bardan geçerli bara getiri| > %25) bayrakları; Yahoo hacminin bölünmede
    düzeltilip düzeltilmediği (bölünme öncesi/sonrası 20 geçerli gün hacim ortancası oranı ~1 ise düzeltilmiş)."""
    D: Dict[str, Any] = {"sembol": len(V), "bar": 0, "gecerli": 0, "hacimsiz": 0, "kilitli": 0, "supheli_gun": 0, "supheli_sembol": 0,
                         "bolunme": 0, "bolunme_hacim_oran": []}
    out = {}
    for s, d in V.items():
        d = d.copy()
        g = (d.Volume > 0) & (d.High > d.Low) & np.isfinite(d.Close) & (d.Open > 0)
        d["gecerli"] = g
        # şüpheli: hacimli (V>0) bardan hacimli bara kapanış getirisi; kilitli tavan / taban barları gerçek fiyattır ve dahil
        # (düzeltme 5 Ara: yalnız geçerli barlarla hesaplanınca art arda kilitli tavanlar tek sıçrama sanılıyordu)
        c = d.Close.where((d.Volume > 0) & np.isfinite(d.Close))
        ret = c / c.ffill().shift(1) - 1
        d["supheli"] = (ret.abs() > E["supheli"]).fillna(False) & (d.Volume > 0)
        d["birim_supheli"] = False
        D["bar"] += len(d); D["gecerli"] += int(g.sum()); D["hacimsiz"] += int((d.Volume <= 0).sum())
        D["kilitli"] += int(((d.Volume > 0) & (d.High <= d.Low)).sum()); D["supheli_gun"] += int(d.supheli.sum())
        D["supheli_sembol"] += int(d.supheli.any())
        for t in d.index[d.get("Bolunme", pd.Series(0, index=d.index)).fillna(0) > 0]:
            i = d.index.get_loc(t); vg = d.Volume.where(g)
            on = vg.iloc[max(0, i - 25):i].dropna().tail(20); so = vg.iloc[i:i + 25].dropna().head(20)
            if len(on) >= 10 and len(so) >= 10 and on.median() > 0:
                r_, o_ = float(d.Bolunme.loc[t]), float(so.median() / on.median())
                D["bolunme"] += 1; D["bolunme_hacim_oran"].append((s, str(t.date()), r_, o_))
                # K6: çarpan >= 1,5 ve hacim oranı çarpana 1'den yakınsa Yahoo bu bölünmede hacmi düzeltmemiş olabilir:
                # bölünmeden önceki günlerin hacim birimi belirsiz (Y hesaplanmaz, sayılır)
                if r_ >= 1.5 and abs(np.log(o_) - np.log(r_)) < abs(np.log(o_)):
                    d.loc[d.index < t, "birim_supheli"] = True; D["birim_supheli_bolunme"] = D.get("birim_supheli_bolunme", 0) + 1
        out[s] = d
    o = np.array([x[3] for x in D["bolunme_hacim_oran"]]); r = np.array([x[2] for x in D["bolunme_hacim_oran"]])
    if len(o):
        # düzeltilmiş hacimde oran ~1; düzeltilmemişte ~r. log uzaklığıyla hangisine yakın.
        yakin1 = np.abs(np.log(o)) < np.abs(np.log(o) - np.log(r))
        D["bolunme_ozet"] = {"n": int(len(o)), "oran_medyan": float(np.median(o)), "carpan_medyan": float(np.median(r)),
                             "duzeltilmis_gibi_pay": float(yakin1.mean())}
    D["bolunme_hacim_oran"] = D["bolunme_hacim_oran"][:40]
    return out, D


def ay_takvim(V: Dict[str, pd.DataFrame], E: Dict[str, Any] = AY_ESIK) -> pd.DatetimeIndex:
    """BIST işlem takvimi: en az E['takvim_asgari'] sembolde geçerli bar olan günler."""
    say = pd.concat([d["gecerli"].astype(int) for d in V.values()], axis=1, sort=True).fillna(0).sum(axis=1)
    return pd.DatetimeIndex(say.index[say >= E["takvim_asgari"]]).sort_values()


def ay_veri_yukle() -> Tuple[Dict[str, pd.DataFrame], pd.DatetimeIndex, Dict[str, Any]]:
    yol = _ay_w("fiyat")
    if not os.path.exists(yol):
        raise RuntimeError(f"fiyat yok: önce 'veri fiyat' ({yol})")
    # denetim BÜTÜN seride (kesikten sonraki bölünmeler de hacim birimini etkiler), sonra kriz kesiği
    tam = ay_kes(pd.read_pickle(yol), dict(AY_ESIK, kriz="2100-01-01")); tam, D = ay_veri_denetim(tam)
    kriz = pd.Timestamp(AY_ESIK["kriz"]); V = {s: d[d.index <= kriz] for s, d in tam.items()}
    D["kesik_sonrasi_bar"] = int(sum((d.index > kriz).sum() for d in tam.values()))
    D["supheli_gun_kesik_ici"] = int(sum(d.supheli.sum() for d in V.values()))
    D["supheli_sembol_kesik_ici"] = int(sum(d.supheli.any() for d in V.values()))
    return V, ay_takvim(V), D


# ---------------------------------------------------------------- K2 KAP B kolu
def _ay_kap():
    import FON_IZI as F     # oturum + kibar istek (artan bekleme) FON_IZI'den içe aktarılır
    return F


def ay_b_sembol(r: Any) -> Optional[str]:
    il = getattr(r, "ilgili", None)
    if isinstance(il, str) and il.strip():
        return ay_kod(il)
    return ay_kod(getattr(r, "kod", None))


def ay_b_liste(E: Dict[str, Any] = AY_ESIK, bit: Optional[str] = None) -> pd.DataFrame:
    """KAP geri alım bildirimi listesi ay ay (2000 sınırına çarpan ay ikiye bölünür); kaldığı yerden sürer. Ağ hatası: o ay atlanır,
    log'a yazılır (dolanma yok)."""
    F = _ay_kap(); yol = _ay_w("b_liste"); yol_a = _ay_w("b_aylar")
    L = pd.read_csv(yol) if os.path.exists(yol) else pd.DataFrame()
    bitti = set(open(yol_a).read().split()) if os.path.exists(yol_a) else set()
    son = pd.Timestamp(bit or E["kriz"]); s = F._fi_kap_oturum(); hata = []

    def sorgu(a: pd.Timestamp, b: pd.Timestamp) -> List[Dict[str, Any]]:
        r = F._fi_kap_istek(s, "POST", F._FI_KAP + "/tr/api/disclosure/members/byCriteria", deneme=6,
                            data=json.dumps({"fromDate": str(a.date()), "toDate": str(b.date()), "mkkMemberOidList": [],
                                             "subjectList": [E["kap_konu_b"]]}))
        if r is None:
            raise RuntimeError(f"KAP geri alım listesi {a.date()}..{b.date()} alınamadı")
        J = r.json(); time.sleep(E["kap_bekle"])
        if len(J) >= 2000:
            if a == b:
                raise RuntimeError(f"KAP geri alım listesi {a.date()}: tek günde 2000")
            m = a + pd.Timedelta(days=int((b - a).days // 2))
            return sorgu(a, m) + sorgu(m + pd.Timedelta(days=1), b)
        return J

    for bas in pd.date_range(E["b_liste_bas"], son, freq="MS"):
        anahtar = str(bas.date())
        if anahtar in bitti:
            continue
        bit_ = min(bas + pd.offsets.MonthEnd(0), son)
        try:
            J = sorgu(bas, bit_)
        except Exception as ex:
            aylog.error("%s", ex); hata.append(anahtar); continue
        yeni = [{"yayin": j.get("publishDate"), "unvan": j.get("kapTitle"), "kod": j.get("stockCodes"), "ilgili": j.get("relatedStocks"),
                 "ozet": j.get("summary"), "indeks": j.get("disclosureIndex")} for j in J
                if (j.get("subject") or "").strip() == E["kap_konu_b_ad"]]
        if yeni:
            L = pd.concat([L, pd.DataFrame(yeni)], ignore_index=True).drop_duplicates("indeks", keep="last")
        bitti.add(anahtar)
        L.to_csv(yol, index=False)
        with open(yol_a, "w") as f:
            f.write("\n".join(sorted(bitti)))
        aylog.info("B liste %s: %d bildirim (toplam %d)", anahtar, len(yeni), len(L))
    if hata:
        aylog.error("B liste: %d ay alınamadı: %s", len(hata), hata)
    return L


def _ay_sayi(x: str) -> float:
    x = (x or "").replace("%", "").replace("\xa0", " ").strip().replace(".", "").replace(",", ".")
    try:
        return float(x) if x not in ("", "-") else np.nan
    except ValueError:
        return np.nan


def ay_b_ayristir(html: str) -> Tuple[List[Dict[str, Any]], str]:
    """Geri alım bildirimi gövdesi: 'Geri Alım İşlemlerinin Detayları' tablosu (İşleme Konu Pay, İşlem Tarihi, Nominal Tutar (TL) =
    adet, Sermayeye Oranı, İşlem Fiyatı). Satırlar kümülatiftir (programın bütün günleri). Döner: satırlar, işlemin niteliği."""
    from bs4 import BeautifulSoup
    S = BeautifulSoup(html, "html.parser"); nitelik = ""; sat: List[Dict[str, Any]] = []
    for tr in S.find_all("tr"):
        c = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"], recursive=False)]
        if len(c) == 2 and c[0].startswith("Geri Alım İşleminin") and "Niteli" in c[0] and not nitelik:
            nitelik = c[1][:60]
    bas: Optional[Dict[str, int]] = None
    for tr in S.find_all("tr"):
        c = [td.get_text(" ", strip=True) for td in tr.find_all(["td", "th"], recursive=False)]
        if len(c) >= 4 and any("İşlem Tarihi" in x for x in c) and any("Nominal" in x for x in c):
            bas = {"pay": 0, "tarih": next(i for i, x in enumerate(c) if "İşlem Tarihi" in x),
                   "adet": next(i for i, x in enumerate(c) if "Nominal" in x),
                   "oran": next((i for i, x in enumerate(c) if "Sermayeye" in x), -1),
                   "fiyat": next((i for i, x in enumerate(c) if "Fiyat" in x), -1)}
            continue
        if bas is not None and len(c) > bas["adet"] and re.match(r"^\d{2}[./]\d{2}[./]\d{4}$", c[bas["tarih"]] or ""):
            sat.append({"pay": c[bas["pay"]][:40], "tarih": pd.to_datetime(c[bas["tarih"]].replace("/", "."), format="%d.%m.%Y", errors="coerce"),
                        "adet": _ay_sayi(c[bas["adet"]]), "oran": _ay_sayi(c[bas["oran"]]) if bas["oran"] >= 0 else np.nan,
                        "fiyat": _ay_sayi(c[bas["fiyat"]]) if bas["fiyat"] >= 0 else np.nan})
    return sat, nitelik


def ay_b_govde(L: pd.DataFrame, E: Dict[str, Any] = AY_ESIK, sinir: Optional[int] = None) -> pd.DataFrame:
    """Listedeki bildirimlerin gövdesi (paralel, kibar hız); yalnız yayından önceki E['b_govde_gun'] günün satırları saklanır
    (tablo kümülatif). Kaldığı yerden sürer. Sınır kapısı çağıranda (liste sayısı <= E['b_govde_sinir'])."""
    from concurrent.futures import ThreadPoolExecutor
    F = _ay_kap(); yol = _ay_w("b_govde"); yol_b = _ay_w("b_bos")
    G = pd.read_csv(yol, parse_dates=["tarih"]) if os.path.exists(yol) else pd.DataFrame(columns=["indeks"])
    bos = set(int(x) for x in open(yol_b).read().split()) if os.path.exists(yol_b) else set()
    yayin = dict(zip(L.indeks.astype(int), pd.to_datetime(L.yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")))
    yap = [i for i in L.indeks.astype(int) if i not in set(G.indeks.astype(int)) | bos][:sinir]
    aylog.info("B gövde: %d bildirim indirilecek (%d zaten var)", len(yap), len(L) - len(yap))

    def is_(parca: List[int]) -> Tuple[List[Dict[str, Any]], List[int]]:
        s = F._fi_kap_oturum(); sat, b = [], []
        for i in parca:
            r = F._fi_kap_istek(s, "GET", F._FI_KAP + f"/tr/Bildirim/{i}", deneme=4); time.sleep(E["kap_bekle"])
            if r is None:          # ağ / hız sınırı: boş SAYILMAZ, sonraki çalıştırmada yeniden denenir
                aylog.warning("B %s alınamadı (yeniden denenecek)", i); continue
            try:
                R, nit = ay_b_ayristir(r.text)
            except Exception as ex:
                aylog.warning("B %s ayrıştırılamadı: %s", i, ex); R, nit = [], ""
            y = yayin.get(i)
            if y is not None and pd.notna(y):
                R = [x for x in R if pd.notna(x["tarih"]) and y.normalize() - pd.Timedelta(days=E["b_govde_gun"]) <= x["tarih"] <= y.normalize() + pd.Timedelta(days=1)]
            (sat.extend({"indeks": i, "nitelik": nit, **x} for x in R) if R else b.append(i))
        return sat, b
    t0 = time.time()
    for k in range(0, len(yap), 300):
        blok = yap[k:k + 300]; parcalar = [blok[j::E["kap_is"]] for j in range(E["kap_is"])]
        with ThreadPoolExecutor(E["kap_is"]) as ex:
            for sat, b in ex.map(is_, parcalar):
                if sat:
                    G = pd.concat([G, pd.DataFrame(sat)], ignore_index=True)
                bos |= set(b)
        G.to_csv(yol, index=False)
        with open(yol_b, "w") as f:
            f.write("\n".join(map(str, sorted(bos))))
        aylog.info("B gövde %d/%d, %d satır, %d boş, %.0f sn", min(k + 300, len(yap)), len(yap), len(G), len(bos), time.time() - t0)
    return G


# ---------------------------------------------------------------- K3 OLAY
def _ay_ilk_sonra(takvim: pd.DatetimeIndex, t: pd.Timestamp) -> int:
    """Takvimde t gününden SONRAKİ ilk günün sırası (yayın seans içinde olsa da ertesi gün)."""
    return int(takvim.searchsorted(pd.Timestamp(t).normalize(), side="right"))


def _ay_son_once(takvim: pd.DatetimeIndex, t: pd.Timestamp) -> int:
    """Takvimde t gününe eşit ya da önceki son günün sırası (karar günü sırası)."""
    return int(takvim.searchsorted(pd.Timestamp(t).normalize(), side="right")) - 1


def ay_bozuk_ele(I: pd.DataFrame, yayin: pd.Series, E: Dict[str, Any] = AY_ESIK) -> Tuple[pd.DataFrame, int]:
    """İşlem günü yayın gününden SONRA ya da yayından E['bozuk_gun'] günden eskiyse (ör. 2202-11-28) satır atılır (K2)."""
    y = I.indeks.map(yayin).dt.normalize()
    t = pd.to_datetime(I.tarih, errors="coerce")
    iyi = t.notna() & y.notna() & (t <= y) & (t >= y - pd.Timedelta(days=E["bozuk_gun"]))
    return I[iyi].copy(), int((~iyi).sum())


def ay_tekil(X: pd.DataFrame, takvim: pd.DatetimeIndex, ayri: int) -> pd.DataFrame:
    """Aynı hissede 'ayri' işlem günü içinde yalnız İLK olay (giriş sırasına göre)."""
    X = X.sort_values(["giris", "yayin"]); gi = takvim.get_indexer(pd.DatetimeIndex(X.giris)); sec, son = [], {}
    for idx, s, i in zip(X.index, X.sembol, gi):
        if s in son and i - son[s] < ayri:
            continue
        son[s] = i; sec.append(idx)
    return X.loc[sec]


def ay_hucre(giris: pd.Series, E: Dict[str, Any] = AY_ESIK) -> pd.Series:
    g = pd.to_datetime(giris); h = pd.Series(None, index=giris.index, dtype=object)
    for ad, a, b in E["donem"]:
        h[(g >= a) & (g <= b)] = ad
    return h


def ay_olculebilir(X: pd.DataFrame, V: Dict[str, pd.DataFrame], takvim: pd.DatetimeIndex, E: Dict[str, Any] = AY_ESIK) -> pd.Series:
    """Olay ölçülebilir mi; değilse neden: 'sembol_yok', 'giris_yok', 'giris_gecersiz' (hacimsiz / kilitli), 'kesik' (giriş + 60
    takvim günü kriz kesiğini aşıyor), 'donem_disi', 'supheli' (giriş-61 .. giriş+59 penceresinde |getiri| > %25 günü)."""
    kriz_i = int(takvim.searchsorted(pd.Timestamp(E["kriz"]), side="right")) - 1
    neden = []
    for r in X.itertuples():
        d = V.get(r.sembol)
        if d is None:
            neden.append("sembol_yok"); continue
        if pd.isna(r.giris):
            neden.append("kesik" if pd.notna(getattr(r, "yayin", pd.NaT)) and pd.Timestamp(r.yayin) >= pd.Timestamp(E["kriz"]) else "giris_yok"); continue
        gi = takvim.get_loc(r.giris) if r.giris in takvim else None
        if gi is None:
            neden.append("giris_yok"); continue
        if gi + E["ufuk"] - 1 > kriz_i:
            neden.append("kesik"); continue
        if r.giris not in d.index or not bool(d.gecerli.get(r.giris, False)):
            neden.append("giris_gecersiz"); continue
        if r.hucre is None or (isinstance(r.hucre, float) and np.isnan(r.hucre)):
            neden.append("donem_disi"); continue
        a = takvim[max(0, gi - E["mom"] - 1)]; b = takvim[min(len(takvim) - 1, gi + E["ufuk"] - 1)]
        if bool(d.supheli.loc[a:b].any()):
            neden.append("supheli"); continue
        neden.append("")
    return pd.Series(neden, index=X.index)


def ay_olay_A(V: Dict[str, pd.DataFrame], takvim: pd.DatetimeIndex, E: Dict[str, Any] = AY_ESIK,
              L: Optional[pd.DataFrame] = None, I: Optional[pd.DataFrame] = None) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """A kolu: bildirim başına net (son - bas, yoksa alım - satım), sembol (ilgili ilk kod, yoksa kod), işlem günleri, Y = net / işlem
    günlerinin O GÜNKÜ birimdeki hacmi (Yahoo hacmi / sonraki bölünme çarpanı), hacim patlaması, oran farkı; karar = yayın."""
    say: Dict[str, int] = {}
    if L is None:
        L = pd.read_csv(os.path.join(AY_YOL["kap_a"], "liste.csv.gz"))
    if I is None:
        I = pd.read_csv(os.path.join(AY_YOL["kap_a"], "islem.csv.gz"))
    say["liste"] = len(L); say["islem_satir"] = len(I)
    L = L.copy(); L["yayin_t"] = pd.to_datetime(L.yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")
    L = L[~L.unvan.astype(str).str.upper().str.contains(E["haric"], regex=True)]
    say["liste_araci_haric"] = len(L)
    I, say["bozuk_tarih_satir"] = ay_bozuk_ele(I, L.set_index("indeks").yayin_t, E)
    say["islem_satir_iyi"] = len(I)
    I = I.assign(_net=np.where(np.isfinite(I.son) & np.isfinite(I.bas), I.son - I.bas, I.alim.fillna(0) - I.satim.fillna(0)),
                 _yonsuz=(I.kaynak.astype(str) == "pdf") & I.alim.fillna(0).isin([0.0, 1.0]) & I.satim.fillna(0).isin([0.0, 1.0]))
    I["tarih"] = pd.to_datetime(I.tarih)
    G = I.groupby("indeks").agg(net=("_net", "sum"), oran_bas=("oran_bas", "first"), oran_son=("oran_son", "last"),
                                yonsuz=("_yonsuz", "all"), gunler=("tarih", lambda s: tuple(sorted(set(s)))))
    B = L.merge(G, left_on="indeks", right_index=True)
    say["bildirim_satirli"] = len(B)
    B["sembol"] = [ay_kod(i) if isinstance(i, str) and i.strip() else ay_kod(k) for i, k in zip(B.ilgili, B.kod)]
    B = B.dropna(subset=["yayin_t", "sembol"])
    say["bildirim_sembollu"] = len(B)
    sat = []
    for r in B.itertuples():
        gi = _ay_ilk_sonra(takvim, r.yayin_t)
        giris = takvim[gi] if gi < len(takvim) else pd.NaT
        d = V.get(r.sembol); Y = np.nan; hacim = np.nan; patlama = np.nan; gun_n = 0; birim_s = False
        if d is not None and not r.yonsuz and r.net != 0:
            vg = (d.Volume / d.Carpan).where(d.gecerli)
            h = [vg.get(t, np.nan) for t in r.gunler]; h = [x for x in h if np.isfinite(x) and x > 0]; gun_n = len(h)
            if any(bool(d.birim_supheli.get(t, False)) for t in r.gunler):
                birim_s = True; h = []
            if h:
                hacim = float(sum(h)); Y = float(r.net / hacim)
            kat = []
            for t in r.gunler:
                if t in vg.index and np.isfinite(vg.get(t, np.nan)):
                    i = vg.index.get_loc(t); once = vg.iloc[:i].dropna().tail(E["hacim_gun"])
                    if len(once) >= 10 and once.median() > 0:
                        kat.append(float(vg.loc[t] / once.median()))
            patlama = max(kat) if kat else np.nan
        sat.append({"indeks": int(r.indeks), "sembol": r.sembol, "yayin": r.yayin_t, "giris": giris, "net": float(r.net),
                    "doran": float(r.oran_son - r.oran_bas) if np.isfinite(r.oran_son) and np.isfinite(r.oran_bas) else np.nan,
                    "oran_bas": r.oran_bas, "oran_son": r.oran_son, "yonsuz": bool(r.yonsuz), "gun_n": gun_n, "hacim_gun_birim": hacim,
                    "Y": Y, "hacim_kat": patlama, "birim_supheli": birim_s, "unvan": r.unvan})
    X = pd.DataFrame(sat)
    X["alim"] = (X.net > 0) & ((X.doran > 0) | X.doran.isna())
    X["toptan"] = X.alim & (X.Y > E["toptan"])
    X["hucre"] = ay_hucre(X.giris, E)
    say["net_alim"] = int(X.alim.sum()); say["net_alim_yonsuz"] = int((X.alim & X.yonsuz).sum())
    say["net_alim_birim_supheli"] = int((X.alim & X.birim_supheli).sum())
    yy = X.alim & ~X.yonsuz & ~X.birim_supheli & X.Y.isna()
    say["net_alim_Y_yok_sembol_yok"] = int((yy & ~X.sembol.isin(list(V))).sum())
    say["net_alim_Y_yok_islem_gunu_hacmi_yok"] = int((yy & X.sembol.isin(list(V)) & (X.gun_n == 0)).sum())
    say["net_alim_Y_var"] = int((X.alim & X.Y.notna()).sum()); say["toptan_Y_gt_1"] = int(X.toptan.sum())
    return X.sort_values("giris").reset_index(drop=True), say


def ay_olay_B(V: Dict[str, pd.DataFrame], takvim: pd.DatetimeIndex, E: Dict[str, Any] = AY_ESIK,
              LB: Optional[pd.DataFrame] = None, G: Optional[pd.DataFrame] = None) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """B kolu: bildirim başına sembol, karar günü (yayına eşit ya da önceki son takvim günü), giriş; B1 (önceki 60 işlem gününde
    bildirim yok), B2 (son 20 işlem gününde >= 10 ayrı karar günü; ilk ulaşılan gün), B3 (gövde varsa: bildirimin kendi günlerinin
    geri alım adedi / o günlerin gün birimi hacmi >= 0,05; kendi günleri = önceki bildirimin yayın gününden sonra, yayın gününe dek)."""
    say: Dict[str, int] = {}
    if LB is None:
        yb = _ay_w("b_liste")
        if not os.path.exists(yb):
            return pd.DataFrame(), {"durum": "VERİ YOK"}
        LB = pd.read_csv(yb)
    say["liste"] = len(LB)
    LB = LB.copy(); LB["yayin_t"] = pd.to_datetime(LB.yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")
    LB["sembol"] = [ay_b_sembol(r) for r in LB.itertuples()]
    LB = LB.dropna(subset=["yayin_t", "sembol"]).sort_values("yayin_t")
    say["sembollu"] = len(LB)
    LB["k"] = [_ay_son_once(takvim, t) for t in LB.yayin_t]
    LB["gi"] = [_ay_ilk_sonra(takvim, t) for t in LB.yayin_t]
    LB["giris"] = [takvim[i] if i < len(takvim) else pd.NaT for i in LB.gi]
    LB["b1"] = False; LB["b2"] = False
    for s, g in LB.groupby("sembol"):
        k = g.k.to_numpy(); onceki = np.r_[-10 ** 9, k[:-1]]
        LB.loc[g.index, "b1"] = (k - onceki) > E["b1_bos"]
        gunler = np.unique(k); ilk_ulasti = set(); onc = -1
        for kk in gunler:
            n = int(((gunler > kk - E["b2_pencere"]) & (gunler <= kk)).sum())
            if n >= E["b2_n"] and onc < E["b2_n"]:
                ilk_ulasti.add(kk)
            onc = n
        # olay = sayının ilk kez 10'a ulaştığı karar günündeki ilk bildirim
        ilk = g[g.k.isin(ilk_ulasti)].groupby("k").head(1).index
        LB.loc[ilk, "b2"] = True
    LB["b3_oran"] = np.nan; LB["b3_birim_supheli"] = False; LB["satirli"] = False
    if G is not None and len(G):
        G = G.copy(); G["tarih"] = pd.to_datetime(G.tarih)
        onceki_yayin = LB.groupby("sembol").yayin_t.shift(1)
        for r, oy in zip(LB.itertuples(), onceki_yayin):
            d = V.get(r.sembol); g = G[G.indeks == r.indeks]
            if not len(g):
                continue
            ust = r.yayin_t.normalize(); alt = oy.normalize() if pd.notna(oy) else g.tarih.max() - pd.Timedelta(days=1)
            g = g[(g.tarih > alt) & (g.tarih <= ust)]
            if not len(g):
                continue
            # AŞAMA 1b: kendi günlerine ait en az bir işlem satırı (adet > 0) = 'satırlı' (gerçek geri alım işlemi)
            LB.loc[r.Index, "satirli"] = bool((g.adet > 0).any())
            if d is None:
                continue
            if bool(d.birim_supheli.reindex(g.tarih.unique()).fillna(False).any()):
                LB.loc[r.Index, "b3_birim_supheli"] = True; continue
            vg = (d.Volume / d.Carpan).where(d.gecerli); gun = g.groupby("tarih").adet.sum()
            h = vg.reindex(gun.index)
            ok = h.notna() & (h > 0) & gun.notna()
            if ok.any():
                LB.loc[r.Index, "b3_oran"] = float(gun[ok].sum() / h[ok].sum())
        # AŞAMA 1b (ana modelin kararı, sonuç görülmeden): oran > 1 = borsa dışı / birim anomalisi, hipoteze girmez (A'daki Y > 1 gibi)
        LB["b3_anomali"] = LB.b3_oran > E["b3_ust"]
        LB["b3"] = (LB.b3_oran >= E["b3"]) & ~LB.b3_anomali
        say["b3_oran_var"] = int(LB.b3_oran.notna().sum()); say["b3_birim_supheli"] = int(LB.b3_birim_supheli.sum())
        say["b3_oran_gt_1"] = int(LB.b3_anomali.sum())
    else:
        LB["b3"] = False; LB["b3_anomali"] = False; say["b3_oran_var"] = 0
    ay_b1_yeni(LB, takvim, E, govde_var=G is not None and len(G) > 0)
    say["satirli"] = int(LB.satirli.sum()); say["b1_yeni_bayrak"] = int(LB.b1_yeni.sum())
    say["b1_geriye_bakis_eksik"] = int(LB.b1_geriye_eksik.sum()); say["b_program_bayrak"] = int(LB.b_program.sum())
    LB["hucre"] = ay_hucre(LB.giris, E)
    return LB.reset_index(drop=True), say


def _ay_kucuk(x: Any) -> str:
    """Türkçe büyük harfleri doğru küçültür (İ -> i, I -> ı)."""
    return str(x if isinstance(x, str) else "").replace("İ", "i").replace("I", "ı").lower()


def ay_b1_yeni(LB: pd.DataFrame, takvim: pd.DatetimeIndex, E: Dict[str, Any] = AY_ESIK, govde_var: bool = True) -> None:
    """AŞAMA 1b (ana modelin kararı, 5 Ara 2026, sonuç görülmeden; kusur: iş tanımı 'geri alım BAŞLANGICI' dedi, satırsız program /
    karar / sonlandırma duyurusunu başlangıç saymak tanım hatasıydı).
    b1_yeni: SATIRLI bildirim (kendi günlerinde adet > 0 satır) VE aynı hissede önceki 60 işlem gününde (karar günü farkı <= 60)
      satırlı başka bildirim yok. Satırsız duyurular olay olamaz ve sessizlik sayımını bozmaz.
    b_program (bilgi): satırsız VE özeti başlat / karar / program içeren, sonlandırma / iptal / tamamlanma / sona er İÇERMEYEN duyuru;
      aynı hissede önceki 60 işlem gününde aynı türden duyuru yok.
    Geriye bakış tamlığı: gövde yalnız 2022-07-01'den sonra indirildi; karar günü - 60 bu günden önceye düşüyorsa önceki bildirimlerin
      satırlı olup olmadığı bilinmez -> o bildirim b1_yeni / b_program olamaz (b1_geriye_eksik, sayılır)."""
    LB["b1_yeni"] = False; LB["b_program"] = False; LB["b1_geriye_eksik"] = False
    if not govde_var:
        return
    k0 = int(takvim.searchsorted(pd.Timestamp(E["b_sayim_bas"]), side="left"))
    oz = LB.ozet.map(_ay_kucuk) if "ozet" in LB else pd.Series("", index=LB.index)
    prog = ~LB.satirli & oz.str.contains(E["b_program_re"], regex=True) & ~oz.str.contains(E["b_bitis_re"], regex=True)
    tam = (LB.k - E["b1_bos"]) >= k0
    for s, g in LB.groupby("sembol"):
        for bayrak, aday in (("b1_yeni", g.satirli), ("b_program", prog.loc[g.index])):
            k = g.k[aday].to_numpy(); onceki = np.r_[-10 ** 9, k[:-1]]
            ix = g.index[aday.to_numpy()]
            ilk = (k - onceki) > E["b1_bos"]
            LB.loc[ix, bayrak] = ilk & tam.loc[ix].to_numpy()
            if bayrak == "b1_yeni":
                LB.loc[ix, "b1_geriye_eksik"] = ilk & ~tam.loc[ix].to_numpy()


def ay_hipotez_olaylari(XA: pd.DataFrame, XB: pd.DataFrame, V: Dict[str, pd.DataFrame], takvim: pd.DatetimeIndex,
                        E: Dict[str, Any] = AY_ESIK, b3_var: bool = False) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Hipotez + bilgi satırı başına: bayrak -> ölçülebilirlik (elenme nedeni sayılır) -> 20 işlem günü tekilleştirme. Sıra: önce
    ölçülemeyenler (sembol yok, kesik, şüpheli ...) atılır, sonra tekilleştirilir."""
    tanim: Dict[str, Tuple[str, pd.Series]] = {}
    if len(XA):
        Yok = XA.Y.notna() & (XA.Y > 0) & (XA.Y <= E["toptan"])
        a1 = XA.alim & Yok & (XA.Y >= E["y_a1"])
        tanim.update({"A1": ("A", a1), "A2": ("A", a1 & (XA.hacim_kat >= E["hacim_kat"])), "A3": ("A", XA.alim & Yok),
                      "A_hepsi": ("A", XA.alim), "A_y05": ("A", XA.alim & Yok & (XA.Y >= E["bilgi_y"][0])),
                      "A_y20": ("A", XA.alim & Yok & (XA.Y >= E["bilgi_y"][1])),
                      "A_y001": ("A", XA.alim & Yok & (XA.Y < E["bilgi_y_kucuk"])),
                      "A_doran05": ("A", XA.alim & (XA.doran >= E["bilgi_doran"]))})
    if len(XB):
        bas = XB.giris >= pd.Timestamp(E["b_sayim_bas"])
        tanim.update({"B2": ("B", XB.b2 & bas)})
        if b3_var:
            # AŞAMA 1b: B1 = ilk gerçek geri alım işlemi (gövde gerekir); eski B1 bilgi satırı 'B_duyuru_hepsi'; 'B_program' bilgi
            tanim["B1"] = ("B", XB.b1_yeni.fillna(False).astype(bool) & bas)
            tanim["B3"] = ("B", XB.b3.fillna(False).astype(bool) & bas)
            tanim["B_program"] = ("B", XB.b_program.fillna(False).astype(bool) & bas)
        tanim["B_duyuru_hepsi"] = ("B", XB.b1 & bas)
    out, say = [], {}
    for h, (kol, m) in tanim.items():
        X = (XA if kol == "A" else XB)[m.fillna(False).astype(bool)].copy()
        if kol == "B" and "yayin_t" in X:
            X["yayin"] = X["yayin_t"]      # AŞAMA 1c: B satırlarında yayin = gerçek yayın zamanı (ISO), ham KAP dizgisi değil
        X["neden"] = ay_olculebilir(X, V, takvim, E) if len(X) else pd.Series(dtype=str)
        ham = len(X); el = X.neden.value_counts().to_dict(); X = X[X.neden == ""]
        T = ay_tekil(X, takvim, E["tekil"]) if len(X) else X
        T = T.assign(hipotez=h, kol=kol)
        cols = ["hipotez", "kol", "indeks", "sembol", "yayin", "giris", "hucre"] + (["Y", "net", "doran", "hacim_kat"] if kol == "A" else ["b3_oran"])
        out.append(T[cols])
        say[h] = {"bayrak": int(ham), "elenen": {k: int(v) for k, v in el.items() if k}, "tekil_once": int(len(X)), "olay": int(len(T)),
                  "hucre": {ad: int((T.hucre == ad).sum()) for ad, _, _ in E["donem"]}}
    H = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    return H, say


# ---------------------------------------------------------------- K4 ÖLÇÜ (panel, eşleme)
def ay_panel(V: Dict[str, pd.DataFrame], takvim: Optional[pd.DatetimeIndex] = None, E: Dict[str, Any] = AY_ESIK,
             maske: bool = True) -> Dict[str, Any]:
    """FI_OLCUT ile AYNI tanım (fi_olcut_panel): R = Cf[d+59] / Op[d] - 1 (Cf: kapanış ffill en çok 5 gün), giriş öncesi 60 gün
    momentum (d-1 / d-61), 20 gün TL likidite ortancası (d-1'e dek), her gün momentum beşliği x likidite üçlüsü hücresi.
    Ek (maske=True): giriş barı geçerli (V>0, H>L) ve d-61 .. d+59 penceresinde şüpheli gün yok (K3, K6). Bilgi ölçüleri: z15
    (M2r için), r15, x20 (60 günde High >= 1,2 x giriş), h5 (15 mumda +%5 önce -%5'ten; aynı gün ikisi = stop)."""
    S = sorted(V)
    idx = takvim if takvim is not None else pd.DatetimeIndex(sorted(set().union(*[V[s].index for s in S])))
    kriz = idx.searchsorted(pd.Timestamp(E["kriz"]), side="right")
    def tab(c: str) -> np.ndarray:
        return pd.DataFrame({s: V[s][c] for s in S}).reindex(idx).to_numpy(float)
    Op, Cl, Hi, Lo, Vo = tab("Open"), tab("Close"), tab("High"), tab("Low"), tab("Volume")
    Tl = pd.DataFrame(Cl * Vo, index=idx)
    n, u = Cl.shape; h = E["ufuk"]; son = min(n, kriz)
    Cf = pd.DataFrame(Cl).ffill(limit=5).to_numpy()
    R = np.full((n, u), np.nan)
    with np.errstate(all="ignore"):
        if son - h + 1 > 0:
            R[:son - h + 1] = Cf[h - 1:son] / Op[:son - h + 1] - 1
        M = np.full((n, u), np.nan); M[E["mom"] + 1:] = Cf[E["mom"]:-1] / Cf[:-E["mom"] - 1] - 1
    Lq = Tl.rolling(E["likit"], min_periods=10).median().shift(1).to_numpy()
    ok = np.isfinite(R) & np.isfinite(M) & np.isfinite(Lq) & np.isfinite(Op) & (Op > 0)
    if maske:
        gec = np.column_stack([V[s]["gecerli"].reindex(idx).fillna(False).to_numpy(bool) if "gecerli" in V[s] else np.ones(n, bool) for s in S])
        sup = np.column_stack([V[s]["supheli"].reindex(idx).fillna(False).to_numpy(float) if "supheli" in V[s] else np.zeros(n) for s in S])
        cs = np.vstack([np.zeros((1, u)), np.cumsum(sup, axis=0)])
        a = np.clip(np.arange(n) - E["mom"] - 1, 0, n); b = np.clip(np.arange(n) + h, 0, n)
        pencere = cs[b] - cs[a]
        ok &= gec & (pencere == 0)
    Hc = np.full((n, u), -1, int)
    for d in range(n):
        g = ok[d]
        if g.sum() < 30:
            continue
        mq = pd.qcut(pd.Series(M[d, g]).rank(method="first"), E["mom_kova"], labels=False).to_numpy()
        lq = pd.qcut(pd.Series(Lq[d, g]).rank(method="first"), E["likit_kova"], labels=False).to_numpy()
        Hc[d, g] = mq * E["likit_kova"] + lq
    # bilgi ölçüleri
    k = E["m15"]; Z15 = np.full((n, u), np.nan); R15 = np.full((n, u), np.nan); X20 = np.full((n, u), np.nan); H5 = np.full((n, u), np.nan)
    with np.errstate(all="ignore"):
        lr = np.log(Cf[1:] / Cf[:-1]); lr = np.vstack([np.full((1, u), np.nan), lr])
        sd = pd.DataFrame(lr).rolling(E["m2r_vol"], min_periods=40).std().shift(1).to_numpy()
        if son - k + 1 > 0:
            R15[:son - k + 1] = Cf[k - 1:son] / Op[:son - k + 1] - 1
        Z15 = np.log1p(R15) / (sd * np.sqrt(k))
        HiF = np.where(np.isfinite(Hi), Hi, -np.inf); LoF = np.where(np.isfinite(Lo), Lo, np.inf)
        for d in range(max(0, son - h + 1)):
            X20[d] = (np.max(HiF[d:d + h], axis=0) >= (1 + E["x20"]) * Op[d]).astype(float)
        for d in range(max(0, son - k + 1)):
            up = HiF[d:d + k] >= (1 + E["hedef"]) * Op[d]; dn = LoF[d:d + k] <= (1 + E["stop"]) * Op[d]
            iu = np.where(up.any(0), up.argmax(0), 10 ** 6); idn = np.where(dn.any(0), dn.argmax(0), 10 ** 6)
            H5[d] = ((iu < idn)).astype(float)
    return {"tarih": idx, "sembol": S, "kol": {s: i for i, s in enumerate(S)}, "R": R, "H": Hc, "ok": ok,
            "Z15": Z15, "R15": R15, "X20": X20, "H5": H5}


def ay_olayli_maske(P: Dict[str, Any], bildirim: pd.DataFrame, E: Dict[str, Any] = AY_ESIK) -> np.ndarray:
    """olayli[d, j] = j hissesinde [d-20, d-1] işlem günlerinde (karar günü) bu kolun bildirimi var. Eş havuzu olaysız olmalı."""
    n, u = len(P["tarih"]), len(P["sembol"]); ev = np.zeros((n + 1, u))
    for s, t in zip(bildirim.sembol, bildirim.yayin):
        j = P["kol"].get(s)
        if j is None or pd.isna(t):
            continue
        k = _ay_son_once(P["tarih"], t)
        if 0 <= k < n:
            ev[k + 1, j] += 1                                   # karar günü k
    cs = np.cumsum(ev, axis=0)                                 # cs[i] = karar günü < i olanların sayısı
    i = np.arange(n); a = np.clip(i - E["olaysiz"], 0, n)
    return (cs[i] - cs[a]) > 0                                 # karar günü in [d-20, d-1]


def ay_esli(P: Dict[str, Any], X: pd.DataFrame, olayli: np.ndarray, E: Dict[str, Any] = AY_ESIK) -> pd.DataFrame:
    """Olay başına: r60, eşli ortalama r60, fark; M2r (z15 sırası - 0,50), r15 farkı, x20 / h5 olay ve eş payları.
    Eş = aynı gün, aynı hücre, ok, olaysız, olayın kendisi hariç; en az E['es_asgari'] eş."""
    ti = {t: i for i, t in enumerate(P["tarih"])}; sat = []
    for r in X.itertuples():
        d = ti.get(pd.Timestamp(r.giris)); j = P["kol"].get(r.sembol)
        if d is None or j is None or not P["ok"][d, j]:
            sat.append(None); continue
        m = (P["H"][d] == P["H"][d, j]) & P["ok"][d] & ~olayli[d]; m[j] = False
        if m.sum() < E["es_asgari"]:
            sat.append(None); continue
        e = P["R"][d, m]; z = P["Z15"][d, m]; zz = P["Z15"][d, j]
        zg = z[np.isfinite(z)]
        m2r = (((zg < zz).sum() + 0.5 * (zg == zz).sum()) / len(zg) - 0.5) if np.isfinite(zz) and len(zg) else np.nan
        sat.append({"r60": P["R"][d, j], "esli_r60": float(e.mean()), "es_n": int(m.sum()), "fark": float(P["R"][d, j] - e.mean()),
                    "m2r": m2r, "r15_fark": float(P["R15"][d, j] - np.nanmean(P["R15"][d, m])),
                    "x20": P["X20"][d, j], "x20_es": float(np.nanmean(P["X20"][d, m])), "h5": P["H5"][d, j], "h5_es": float(np.nanmean(P["H5"][d, m]))})
    bos = {"r60": np.nan, "esli_r60": np.nan, "es_n": 0, "fark": np.nan, "m2r": np.nan, "r15_fark": np.nan, "x20": np.nan, "x20_es": np.nan,
           "h5": np.nan, "h5_es": np.nan}
    Y = pd.DataFrame([s if s is not None else bos for s in sat], index=X.index)
    return pd.concat([X, Y], axis=1)


# ---------------------------------------------------------------- K5 KARAR
def ay_boot(f: np.ndarray, ay: np.ndarray, B: int, rng: np.random.Generator) -> np.ndarray:
    """Ay kümeli bootstrap ortalamaları (aylar yerine koyarak çekilir; ortalama = çekilen ayların toplamı / sayısı)."""
    f = np.asarray(f, float); ay = np.asarray(ay)
    a, inv = np.unique(ay, return_inverse=True)
    S = np.bincount(inv, f, len(a)); N = np.bincount(inv, None, len(a))
    sec = rng.integers(0, len(a), size=(B, len(a)))
    with np.errstate(all="ignore"):
        return S[sec].sum(1) / N[sec].sum(1)


def ay_hucre_ozet(X: pd.DataFrame, B: int, rng: np.random.Generator, kol: str = "fark") -> Dict[str, Any]:
    X = X.dropna(subset=[kol])
    if not len(X):
        return {"n": 0}
    ay = pd.to_datetime(X.giris).dt.to_period("M").astype(str).to_numpy(); f = X[kol].to_numpy(float)
    b = ay_boot(f, ay, B, rng)
    return {"n": int(len(X)), "ay_n": int(len(np.unique(ay))), "ort": float(f.mean()), "medyan": float(np.median(f)),
            "alt95": float(np.quantile(b, 0.025)), "ust95": float(np.quantile(b, 0.975)), "se": float(b.std(ddof=1)),
            "p_iki": float(min(1.0, 2 * min((b <= 0).mean(), (b >= 0).mean())))}


def ay_karar(hucreler: Dict[str, Dict[str, Any]], birlesik: Dict[str, Any], E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """2 Aralık 2026 kuralı. GEÇTİ: birleşik alt95 > 0, birleşik n >= 30 ve n >= 30 hiçbir hücrenin üst95'i < 0 değil.
    Değilse: birleşik n < 30 -> ÖLÇÜLEMEDİ (N YETERSİZ); üst95 < etki -> TUTMADI; aksi ÖLÇÜLEMEDİ. DÖNEMSEL: en yüksek ve en düşük
    hücre farkı için z >= 1,96. Etiket sınırı: BIST-ADAY (bilgi; ileri test)."""
    if birlesik.get("n", 0) < E["n_esik"]:
        k = "ÖLÇÜLEMEDİ (N YETERSİZ)"
    else:
        ters = [h for h, v in hucreler.items() if v.get("n", 0) >= E["n_esik"] and v["ust95"] < 0]
        if birlesik["alt95"] > 0 and not ters:
            k = "GEÇTİ -> BIST-ADAY (bilgi; ileri test)"
        elif birlesik["ust95"] < E["etki"]:
            k = "TUTMADI"
        else:
            k = "ÖLÇÜLEMEDİ"
    H = [v for v in hucreler.values() if v.get("n", 0) >= 2 and np.isfinite(v.get("se", np.nan))]
    donemsel = False; z = np.nan
    if len(H) >= 2:
        a = max(H, key=lambda v: v["ort"]); b = min(H, key=lambda v: v["ort"])
        z = float((a["ort"] - b["ort"]) / np.sqrt(a["se"] ** 2 + b["se"] ** 2)) if (a["se"] ** 2 + b["se"] ** 2) > 0 else np.nan
        donemsel = bool(np.isfinite(z) and z >= E["z"])
    return {"karar": k, "donemsel": donemsel, "z": z}


def ay_bh(p: Dict[str, float], q: float) -> Dict[str, bool]:
    """Benjamini-Hochberg: p değerleri sıralanır, en büyük k için p_(k) <= k/m q olanlar ve öncekiler reddedilir."""
    ad = [k for k in p if np.isfinite(p[k])]; m = len(ad)
    if not m:
        return {}
    s = sorted(ad, key=lambda k: p[k]); kmax = 0
    for i, k in enumerate(s, 1):
        if p[k] <= i / m * q:
            kmax = i
    return {k: (i < kmax) for i, k in enumerate(s)}


def ay_spearman_boot(X: pd.DataFrame, B: int, rng: np.random.Generator) -> Dict[str, Any]:
    """A3 doz: Spearman rho(Y, fark), ay kümeli bootstrap (aylar yerine koyarak)."""
    X = X.dropna(subset=["fark", "Y"])
    if len(X) < 3:
        return {"n": int(len(X))}
    ay = pd.to_datetime(X.giris).dt.to_period("M").astype(str).to_numpy(); a = np.unique(ay)
    grup = {k: np.where(ay == k)[0] for k in a}; y = X.Y.to_numpy(float); f = X.fark.to_numpy(float)
    def rho(i: np.ndarray) -> float:
        return float(pd.Series(y[i]).rank().corr(pd.Series(f[i]).rank()))
    r0 = rho(np.arange(len(X))); b = []
    for _ in range(B):
        i = np.concatenate([grup[k] for k in rng.choice(a, len(a), replace=True)]); b.append(rho(i))
    b = np.array(b); b = b[np.isfinite(b)]
    return {"n": int(len(X)), "rho": r0, "alt95": float(np.quantile(b, 0.025)), "ust95": float(np.quantile(b, 0.975)),
            "p_iki": float(min(1.0, 2 * min((b <= 0).mean(), (b >= 0).mean()))), "doz": bool(np.quantile(b, 0.025) > 0)}


def ay_degerlendir(T: pd.DataFrame, E: Dict[str, Any] = AY_ESIK, B: Optional[int] = None) -> Dict[str, Any]:
    """Bir hipotezin eşlenmiş olay tablosu -> hücreler, birleşik, karar, bilgi ölçüleri."""
    B = B or E["bootstrap"]; rng = np.random.default_rng(E["tohum"])
    huc = {ad: ay_hucre_ozet(T[T.hucre == ad], B, rng) for ad, _, _ in E["donem"]}
    bir = ay_hucre_ozet(T, B, rng)
    out = {"hucre": huc, "birlesik": bir, **ay_karar(huc, bir, E)}
    Tv = T.dropna(subset=["fark"])
    out["bilgi"] = {"m2r": ay_hucre_ozet(Tv, B, rng, "m2r"), "r15_fark": ay_hucre_ozet(Tv, B, rng, "r15_fark"),
                    "x20_olay": float(Tv.x20.mean()) if len(Tv) else np.nan, "x20_es": float(Tv.x20_es.mean()) if len(Tv) else np.nan,
                    "h5_olay": float(Tv.h5.mean()) if len(Tv) else np.nan, "h5_es": float(Tv.h5_es.mean()) if len(Tv) else np.nan,
                    "ort_r60": float(Tv.r60.mean()) if len(Tv) else np.nan, "ort_esli": float(Tv.esli_r60.mean()) if len(Tv) else np.nan}
    return out


# ---------------------------------------------------------------- K6 PLASEBO
def ay_plasebo_hipotez(P: Dict[str, Any], X: pd.DataFrame, olayli: np.ndarray, E: Dict[str, Any] = AY_ESIK,
                       tekrar: Optional[int] = None, B: Optional[int] = None, tohum: Optional[int] = None) -> Dict[str, Any]:
    """Her olay yerine aynı giriş günü, aynı evrenden (ok), olaysız rastgele hisse; onun eşli farkı (kendi hücresi, olaysız eşler).
    Döner: tekrarların 'birleşik alt95 > 0' payı, ortalama yanlılık (birleşik ortalama eşli farkın ortalaması)."""
    tekrar = tekrar or E["plasebo_n"]; B = B or E["bootstrap"]
    rng = np.random.default_rng(E["tohum"] + 1 if tohum is None else tohum)
    ti = {t: i for i, t in enumerate(P["tarih"])}
    gunler = [ti.get(pd.Timestamp(g)) for g in X.giris]; ay = pd.to_datetime(X.giris).dt.to_period("M").astype(str).to_numpy()
    # gün başına aday listesi ve her adayın eşli farkı (önceden hesaplanır)
    on: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}
    for d in set(g for g in gunler if g is not None):
        aday = np.where(P["ok"][d] & ~olayli[d])[0]; fk = np.full(len(aday), np.nan)
        Hd = P["H"][d]; Rd = P["R"][d]
        for c in np.unique(Hd[aday]):
            uy = aday[Hd[aday] == c]
            if len(uy) < E["es_asgari"] + 1:
                continue
            top = Rd[uy].sum(); fk[np.isin(aday, uy)] = Rd[uy] - (top - Rd[uy]) / (len(uy) - 1)
        on[d] = (aday[np.isfinite(fk)], fk[np.isfinite(fk)])
    gec = 0; ortlar = []
    for _ in range(tekrar):
        f = np.full(len(X), np.nan)
        for i, d in enumerate(gunler):
            if d is None or d not in on or not len(on[d][1]):
                continue
            f[i] = on[d][1][rng.integers(len(on[d][1]))]
        m = np.isfinite(f)
        if m.sum() < 3:
            continue
        b = ay_boot(f[m], ay[m], B, rng); ortlar.append(float(f[m].mean())); gec += int(np.quantile(b, 0.025) > 0)
    n = len(ortlar)
    pay = gec / n if n else np.nan; yanli = float(np.mean(ortlar)) if n else np.nan
    kusur = bool(n and (pay > E["plasebo_pay"] or abs(yanli) > E["plasebo_yanli"]))
    return {"tekrar": n, "gecme_payi": pay, "yanlilik": yanli, "kusurlu": kusur}


# ---------------------------------------------------------------- yükleme ve sürücüler
def ay_olay_yukle(E: Dict[str, Any] = AY_ESIK) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # AŞAMA 1c düzeltmesi: tarih sütunları yalnız ISO biçimli sütunlardan, AÇIK biçimle okunur. olay_B.csv'deki 'yayin' KAP'ın ham
    # dizgisidir (gg.aa.yyyy); tarih değeri 'yayin_t'dedir (biçimsiz okuma ay.gün sanıp çöküyordu / yanlış okuyabilirdi).
    def oku(ad: str) -> pd.DataFrame:
        y = _ay_w(ad)
        return pd.read_csv(y) if os.path.exists(y) else pd.DataFrame()
    def iso(x: pd.Series) -> pd.Series:
        return pd.to_datetime(x, format="ISO8601")
    XA, XB, H = oku("olay_a"), oku("olay_b"), oku("hipotez")
    for X, kol in ((XA, ("yayin", "giris")), (H, ("yayin", "giris")), (XB, ("yayin_t", "giris"))):
        for c in kol:
            if c in X:
                X[c] = iso(X[c])
    if "yayin_t" in XB:
        XB["yayin"] = XB["yayin_t"]
    return XA, XB, H


def ay_komut_veri(adim: str = "hepsi", E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    ay_esik_denetle(E); J: Dict[str, Any] = {}
    if adim in ("liste", "hepsi"):
        try:
            L = ay_b_liste(E); J["b_liste"] = int(len(L))
        except Exception as ex:
            aylog.error("B kolu liste: %s -> VERİ YOK", ex); J["b_liste"] = f"VERİ YOK: {ex}"
    if adim in ("govde", "hepsi"):
        yb = _ay_w("b_liste")
        if os.path.exists(yb):
            L = pd.read_csv(yb); y = pd.to_datetime(L.yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")
            m = (y >= pd.Timestamp(E["b_sayim_bas"])) & (y < pd.Timestamp(E["kriz"]) + pd.Timedelta(days=1))
            n = int(m.sum()); J["b_liste_sayim"] = n
            if n <= E["b_govde_sinir"]:      # gövde yalnız sayım penceresi (2022-07-01 .. kesik); öncesi liste yalnız B1 geriye bakışı için
                G = ay_b_govde(L[m], E); J["b_govde_satir"] = int(len(G))
            else:
                J["b_govde"] = f"ÖLÇÜLMEDİ (gövde indirilmedi: {n} bildirim)"
    if adim in ("fiyat", "hepsi"):
        S, say = ay_evren(E); J["evren"] = say
        R = ay_fiyat_indir(S, E)
        pd.to_pickle(R["V"], _ay_w("fiyat"))
        _ay_json_yaz(_ay_w("fiyat_meta"), {"surum": AY_SURUM, "indirme": pd.Timestamp.now().isoformat(), "bit": R["bit"],
                                            "istenen": len(S), "gelen": len(R["V"]), "kayip": R["kayip"], "evren": say})
        J["fiyat"] = {"istenen": len(S), "gelen": len(R["V"]), "kayip": len(R["kayip"])}
    if adim in ("denetim", "hepsi"):
        V, takvim, D = ay_veri_yukle()
        D["takvim_gun"] = len(takvim); D["takvim_ilk"] = str(takvim[0].date()); D["takvim_son"] = str(takvim[-1].date())
        _ay_json_yaz(_ay_w("denetim"), D); J["denetim"] = {k: v for k, v in D.items() if k != "bolunme_hacim_oran"}
    return J


def ay_birim_denetim(XA: pd.DataFrame, V: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    """K6 birim: oran_bas ve oran_son dolu bildirimlerde örtük sermaye S = |net| / (|oran farkı| / 100); aynı hissenin 180 gün içindeki
    öteki bildirimlerinin örtük sermaye ortancasıyla oranı (tutarlı: 0,8-1,25); bölünme / bedelsiz arası çiftlerde S oranı ~ çarpan mı;
    günlük devir = işlem günü gün birimi hacmi / S (makul: < 0,5)."""
    X = XA[np.isfinite(XA.oran_bas) & np.isfinite(XA.oran_son) & (XA.oran_son != XA.oran_bas) & (XA.net != 0)].copy()
    X["S"] = X.net.abs() / ((X.oran_son - X.oran_bas).abs() / 100)
    X = X[(X.S > 0) & np.isfinite(X.S)].sort_values("yayin")
    tut, capraz = [], []
    for s, g in X.groupby("sembol"):
        t = g.yayin.to_numpy(); S = g.S.to_numpy()
        for i in range(len(g)):
            m = (np.abs((t - t[i]).astype("timedelta64[D]").astype(int)) <= 180); m[i] = False
            if m.sum():
                tut.append(S[i] / np.median(S[m]))
        d = V.get(s)
        if d is not None and len(g) >= 2:
            bol = d.Bolunme[d.Bolunme > 0] if "Bolunme" in d else pd.Series(dtype=float)
            for (t1, s1), (t2, s2) in zip(zip(g.yayin[:-1], g.S[:-1]), zip(g.yayin[1:], g.S[1:])):
                b = bol[(bol.index > t1) & (bol.index <= t2)]
                if len(b):
                    capraz.append((s, str(pd.Timestamp(t1).date()), str(pd.Timestamp(t2).date()), float(b.prod()), float(s2 / s1)))
    tut = np.array(tut)
    devir = (X.hacim_gun_birim / X.gun_n.clip(lower=1) / X.S).dropna()
    return {"n_oranli": int(len(X)), "tutarlilik_n": int(len(tut)), "tutarli_pay_0.8_1.25": float(((tut > 0.8) & (tut < 1.25)).mean()) if len(tut) else np.nan,
            "tutarlilik_medyan": float(np.median(tut)) if len(tut) else np.nan,
            "bolunme_arasi_cift": len(capraz), "bolunme_arasi_ornek": capraz[:15],
            "bolunme_arasi_uyum_pay": float(np.mean([abs(np.log(c[4]) - np.log(c[3])) < abs(np.log(c[4])) for c in capraz])) if capraz else np.nan,
            "gunluk_devir_medyan": float(devir.median()) if len(devir) else np.nan, "gunluk_devir_p99": float(devir.quantile(0.99)) if len(devir) else np.nan}


def ay_komut_olay(E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """Olay tabloları ve SAYILAR (getiri / eşli fark HESAPLANMAZ)."""
    ay_esik_denetle(E)
    V, takvim, D = ay_veri_yukle()
    XA, sa = ay_olay_A(V, takvim, E)
    G = None; b3_var = False
    if os.path.exists(_ay_w("b_govde")):
        G = pd.read_csv(_ay_w("b_govde"), parse_dates=["tarih"]); b3_var = len(G) > 0
    XB, sb = ay_olay_B(V, takvim, E, G=G)
    H, sh = ay_hipotez_olaylari(XA, XB, V, takvim, E, b3_var=b3_var)
    XA.to_csv(_ay_w("olay_a"), index=False)
    if len(XB):
        XB.to_csv(_ay_w("olay_b"), index=False)
    H.to_csv(_ay_w("hipotez"), index=False)
    kayip_a = sorted(set(XA.sembol) - set(V)); kayip_b = sorted(set(XB.sembol) - set(V)) if len(XB) else []
    J = {"surum": AY_SURUM, "kod_sha": ay_sha(), "esik_sha": ay_esik_sha(E), "A": sa, "B": sb, "hipotez": sh,
         "A_kayip_sembol": len(kayip_a), "A_kayip_bildirim": int(XA.sembol.isin(kayip_a).sum()),
         "A_kayip_netalim": int((XA.sembol.isin(kayip_a) & XA.alim).sum()),
         "B_kayip_sembol": len(kayip_b), "B_kayip_bildirim": int(XB.sembol.isin(kayip_b).sum()) if len(XB) else 0,
         "kayip_ornek": (kayip_a + kayip_b)[:40], "birim": ay_birim_denetim(XA, V),
         "Y_dagilim": {q: float(XA[XA.alim & XA.Y.notna()].Y.quantile(q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9, 0.99)}}
    if os.path.exists(_ay_w("b_liste")):
        y = pd.to_datetime(pd.read_csv(_ay_w("b_liste")).yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")
        J["b_sayim"] = int(((y >= pd.Timestamp(E["b_sayim_bas"])) & (y < pd.Timestamp(E["kriz"]) + pd.Timedelta(days=1))).sum())
    if G is not None:
        nbos = len(open(_ay_w("b_bos")).read().split()) if os.path.exists(_ay_w("b_bos")) else 0
        J["b_govde_ozet"] = (f"{int(G.indeks.nunique())} bildirimde tablo satırı ({len(G)} satır, yayından önceki "
                             f"{E['b_govde_gun']} gün); {nbos} bildirim satırsız (program başlatma / sonlandırma / karar duyurusu ya da biçim dışı)")
    _ay_json_yaz(_ay_w("sayilar"), J)
    return J


def ay_hazirla_olcum(E: Dict[str, Any] = AY_ESIK) -> Tuple[Dict[str, Any], pd.DataFrame, Dict[str, np.ndarray]]:
    V, takvim, _ = ay_veri_yukle(); XA, XB, H = ay_olay_yukle(E)
    P = ay_panel(V, takvim, E)
    ol = {"A": ay_olayli_maske(P, XA, E)}
    if len(XB):
        ol["B"] = ay_olayli_maske(P, XB, E)
    return P, H, ol


def ay_komut_plasebo(E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """Gerçek sonuç okunmadan ÖNCE koşulur; plasebo.json'a kod sha ile yazar."""
    ay_esik_denetle(E)
    P, H, ol = ay_hazirla_olcum(E); J: Dict[str, Any] = {"kod_sha": ay_sha(), "esik_sha": ay_esik_sha(E), "zaman": pd.Timestamp.now().isoformat()}
    for h in AY_HIPOTEZ:
        X = H[H.hipotez == h]
        if not len(X):
            J[h] = {"durum": "olay yok"}; continue
        J[h] = ay_plasebo_hipotez(P, X, ol[X.kol.iloc[0]], E)
        aylog.info("plasebo %s: %s", h, J[h])
    _ay_json_yaz(_ay_w("plasebo"), J)
    return J


def ay_onkayit_denetle(E: Dict[str, Any] = AY_ESIK) -> str:
    """kos kapısı: (1) IZ_KARNE kontrol kapısı; (2) ön kayıttaki AY_KOD_SHA ve AY_ESIK_SHA bugünkü dosyayla aynı; (3) plasebo aynı
    kod sha ile koşulmuş."""
    yol = os.path.join(AY_YOL["cikti"], AY_DOSYA["onkayit"])
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(yol)
    metin = open(yol, encoding="utf-8").read()
    k = re.search(r"AY_KOD_SHA:\s*`?([0-9a-f]{64})", metin); e = re.search(r"AY_ESIK_SHA:\s*`?([0-9a-f]{64})", metin)
    if not k or k.group(1) != ay_sha():
        raise RuntimeError("ön kayıt kapısı: AY_KOD_SHA yok ya da kod ön kayıttan sonra değişti")
    if not e or e.group(1) != ay_esik_sha(E):
        raise RuntimeError("ön kayıt kapısı: AY_ESIK_SHA yok ya da eşikler değişti")
    pj = _ay_w("plasebo")
    if not os.path.exists(pj) or json.load(open(pj)).get("kod_sha") != ay_sha():
        raise RuntimeError("plasebo kapısı: plasebo bu kodla koşulmamış (önce 'plasebo')")
    return yol


def ay_komut_kos(E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """AŞAMA 2: kapılar -> eşleme -> değerlendirme -> SONUC.json + RAPOR.md (rapor taslağı; yorum ana modelce yazılır)."""
    ay_esik_denetle(E); ay_onkayit_denetle(E)
    PL = json.load(open(_ay_w("plasebo"), encoding="utf-8"))
    P, H, ol = ay_hazirla_olcum(E)
    S, satir = ay_kos_cekirdek(P, H, ol, PL, E)
    pd.concat(satir, ignore_index=True).to_csv(_ay_w("satir"), index=False)
    _ay_json_yaz(os.path.join(AY_YOL["cikti"], AY_DOSYA["sonuc"]), S)
    return S


def ay_kos_cekirdek(P: Dict[str, Any], H: pd.DataFrame, ol: Dict[str, np.ndarray], PL: Dict[str, Any],
                    E: Dict[str, Any] = AY_ESIK) -> Tuple[Dict[str, Any], List[pd.DataFrame]]:
    """Eşleme + değerlendirme + plasebo etiketi + BH (dosya yazmaz; sentetik testte de koşulur)."""
    S: Dict[str, Any] = {"surum": AY_SURUM, "kod_sha": ay_sha(), "esik_sha": ay_esik_sha(E), "zaman": pd.Timestamp.now().isoformat(),
                         "hipotez": {}, "bilgi": {}}
    satir = []
    for h in AY_HIPOTEZ + AY_BILGI:
        X = H[H.hipotez == h]
        if not len(X):
            (S["hipotez"] if h in AY_HIPOTEZ else S["bilgi"])[h] = {"durum": "olay yok"}; continue
        T = ay_esli(P, X, ol[X.kol.iloc[0]], E); satir.append(T)
        R = ay_degerlendir(T, E)
        if h == "A3":
            R["doz"] = ay_spearman_boot(T, E["bootstrap"], np.random.default_rng(E["tohum"]))
        if h in AY_HIPOTEZ:
            pl = PL.get(h, {})
            R["plasebo"] = pl
            if pl.get("kusurlu"):
                R["karar"] = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
            S["hipotez"][h] = R
        else:
            S["bilgi"][h] = R
    p = {h: (S["hipotez"][h].get("doz", {}).get("p_iki", np.nan) if h == "A3" else S["hipotez"][h].get("birlesik", {}).get("p_iki", np.nan))
         for h in S["hipotez"] if isinstance(S["hipotez"][h], dict) and "durum" not in S["hipotez"][h]}
    S["bh"] = {"q": E["bh_q"], "p": p, "red": ay_bh(p, E["bh_q"])}
    return S, satir


# ---------------------------------------------------------------- K7 ÖZ SINAMA (sentetik)
def ay_sentetik_piyasa(n_hisse: int = 240, n_gun: int = 1060, tohum: int = 1, bas: str = "2022-01-03") -> Dict[str, pd.DataFrame]:
    """Geometrik rastgele yürüyüş (günlük oynaklık %2,5), rastgele hacim; bütün barlar geçerli."""
    rng = np.random.default_rng(tohum); idx = pd.bdate_range(bas, periods=n_gun); V = {}
    for i in range(n_hisse):
        r = rng.normal(0.0003, 0.025, n_gun); c = 10 * np.exp(np.cumsum(r)); o = c * np.exp(rng.normal(0, 0.005, n_gun))
        hi = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.01, n_gun))) + 1e-6; lo = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.01, n_gun)))
        v = rng.lognormal(12 + rng.normal(0, 1), 0.5, n_gun)
        d = pd.DataFrame({"Open": o, "High": hi, "Low": lo, "Close": c, "Volume": v, "Bolunme": 0.0}, index=idx)
        d["Carpan"] = 1.0; d["gecerli"] = True; d["supheli"] = False; d["birim_supheli"] = False
        V[f"S{i:03d}"] = d
    return V


def ay_sentetik_olay(V: Dict[str, pd.DataFrame], n: int, tohum: int, E: Dict[str, Any], gom: float = 0.0) -> pd.DataFrame:
    """Rastgele olaylar (aynı hissede >= 70 gün arayla); gom > 0 ise olay hissesinin giriş sonrası fiyatına r60'ı yaklaşık 'gom'
    artıracak doğrusal kayma gömülür (giriş açılışı değişmez; giriş+59 ve sonrası x (1 + gom))."""
    rng = np.random.default_rng(tohum); S = sorted(V); idx = V[S[0]].index; sat = []; son: Dict[str, int] = {}
    kriz_i = int(idx.searchsorted(pd.Timestamp(E["kriz"]), side="right")) - 1
    deneme = 0
    while len(sat) < n and deneme < n * 50:
        deneme += 1
        s = S[rng.integers(len(S))]; gi = int(rng.integers(E["mom"] + 70, min(len(idx), kriz_i + 1) - E["ufuk"]))
        if s in son and abs(gi - son[s]) < 70:
            continue
        son[s] = gi; sat.append({"sembol": s, "giris": idx[gi], "yayin": idx[gi - 1], "indeks": len(sat)})
        if gom:
            d = V[s]; f = np.ones(len(idx)); k = np.arange(len(idx)) - gi
            f[gi:] = 1 + gom * np.clip(k[gi:] / (E["ufuk"] - 1), 0, 1)
            for c in ("High", "Low", "Close"):
                d[c] = d[c].to_numpy() * f
            fo = f.copy(); fo[gi] = 1.0
            d["Open"] = d["Open"].to_numpy() * fo
            d["High"] = np.maximum(d[["Open", "High", "Close"]].max(axis=1), d["High"])
    X = pd.DataFrame(sat)
    X["hucre"] = ay_hucre(X.giris, E); X["kol"] = "A"
    return X


def ay_ozsinama(tekrar: int = 12, n_olay: int = 300, B: int = 400, E: Dict[str, Any] = AY_ESIK, hizli: bool = False) -> Dict[str, Any]:
    """Sentetik öz sınama. Ölçütler (önceden yazılı): +5 puan gömülü -> GEÇTİ payı >= %80; gömülü yok -> GEÇTİ payı <= %10 (sentetik
    tekrar sayısı küçük; sınırda payı raporla); plasebo yanlılığı |.| <= 0,5 puan; birim / bozuk tarih / tekil / kesik / eşitlik testleri."""
    Ez = dict(E); Ez["bootstrap"] = B; Ez["kriz"] = "2026-03-31"; Ez["donem"] = (("D1", "2022-07-01", "2023-12-31"), ("D2", "2024-01-01", "2026-03-31"))
    J: Dict[str, Any] = {"tekrar": tekrar, "n_olay": n_olay, "B": B}
    sonuc = {"gomulu": [], "yok": []}
    for t in range(tekrar):
        for ad, gom in (("gomulu", 0.05), ("yok", 0.0)):
            V = ay_sentetik_piyasa(tohum=100 + t); X = ay_sentetik_olay(V, n_olay, 500 + t, Ez, gom)
            P = ay_panel(V, None, Ez); ol = ay_olayli_maske(P, X.assign(yayin=X.yayin), Ez)
            T = ay_esli(P, X, ol, Ez); R = ay_degerlendir(T, Ez, B)
            sonuc[ad].append({"karar": R["karar"], "ort": R["birlesik"].get("ort"), "alt95": R["birlesik"].get("alt95"), "n": R["birlesik"].get("n")})
            if ad == "yok" and t == 0:
                pl = ay_plasebo_hipotez(P, X, ol, Ez, tekrar=40 if not hizli else 15, B=B, tohum=7)
                J["plasebo_sentetik"] = pl
    J["gomulu_gecti_payi"] = float(np.mean([r["karar"].startswith("GEÇTİ") for r in sonuc["gomulu"]]))
    J["yok_gecti_payi"] = float(np.mean([r["karar"].startswith("GEÇTİ") for r in sonuc["yok"]]))
    J["gomulu_ort_fark"] = float(np.mean([r["ort"] for r in sonuc["gomulu"]])); J["yok_ort_fark"] = float(np.mean([r["ort"] for r in sonuc["yok"]]))
    J["ayrinti"] = sonuc
    J["birim"] = ay_test_birim(); J["bozuk"] = ay_test_bozuk(); J["tekil"] = ay_test_tekil(); J["kesik"] = ay_test_kesik(E)
    J["esitlik_fi_olcut"] = ay_test_esitlik(); J["olaysiz"] = ay_test_olaysiz(E); J["b_ayristir"] = ay_test_b_ayristir()
    J["gecti"] = bool(J["gomulu_gecti_payi"] >= 0.8 and J["yok_gecti_payi"] <= 0.10 and all(
        J[k]["gecti"] for k in ("birim", "bozuk", "tekil", "kesik", "esitlik_fi_olcut", "olaysiz", "b_ayristir")) and
        abs(J["plasebo_sentetik"]["yanlilik"]) <= E["plasebo_yanli"])
    return J


def ay_test_birim() -> Dict[str, Any]:
    """Bölünmeli sentetik hisse: gerçek gün adedi 1.000.000, 2:1 bölünme (Yahoo: bölünme öncesi hacim x2 gelir). KAP adedi 200.000
    (bölünme öncesi gün) -> Y = 0,20 olmalı; bölünme sonrası gün (gerçek hacim 2.000.000, KAP 200.000) -> 0,10."""
    idx = pd.bdate_range("2024-01-01", periods=10)
    bol = pd.Series(0.0, index=idx); bol.iloc[5] = 2.0
    yahoo_hacim = pd.Series([1_000_000 * 2] * 5 + [2_000_000] * 5, index=idx, dtype=float)
    c = ay_gun_carpani(bol); gun = yahoo_hacim / c
    y_once = 200_000 / gun.iloc[2]; y_sonra = 200_000 / gun.iloc[7]
    # iki bölünme (2 ve 1,5): ilk günün çarpanı 3
    bol2 = bol.copy(); bol2.iloc[8] = 1.5; c2 = ay_gun_carpani(bol2)
    ok = abs(y_once - 0.20) < 1e-12 and abs(y_sonra - 0.10) < 1e-12 and abs(c2.iloc[0] - 3.0) < 1e-12 and abs(c2.iloc[6] - 1.5) < 1e-12 and c2.iloc[9] == 1.0
    return {"gecti": bool(ok), "y_once": float(y_once), "y_sonra": float(y_sonra), "carpan_ilk": float(c2.iloc[0])}


def ay_test_bozuk() -> Dict[str, Any]:
    """Bozuk işlem tarihleri: 2202-11-28 (yayından sonra), yayından 40 gün eski -> atılır; yayın günü ve 3 gün önce kalır."""
    yayin = pd.Series({1: pd.Timestamp("2023-05-10 18:00"), 2: pd.Timestamp("2023-05-10 18:00")})
    I = pd.DataFrame({"indeks": [1, 1, 1, 2], "tarih": ["2202-11-28", "2023-03-31", "2023-05-10", "2023-05-07"]})
    I["tarih"] = pd.to_datetime(I.tarih, errors="coerce")
    K, atilan = ay_bozuk_ele(I, yayin)
    return {"gecti": bool(atilan == 2 and len(K) == 2 and set(K.tarih.dt.strftime("%Y-%m-%d")) == {"2023-05-10", "2023-05-07"}), "atilan": atilan}


def ay_test_tekil() -> Dict[str, Any]:
    """Aynı hissede 0., 5., 19., 20., 45. işlem günü olayları: 20 günde tek -> 0, 20, 45 kalır; öteki hisse etkilenmez."""
    t = pd.bdate_range("2024-01-01", periods=60)
    X = pd.DataFrame({"sembol": ["A"] * 5 + ["B"], "giris": [t[0], t[5], t[19], t[20], t[45], t[5]], "yayin": [t[0]] * 6})
    T = ay_tekil(X, t, 20)
    kal = sorted((s, int(t.get_loc(g))) for s, g in zip(T.sembol, T.giris))
    return {"gecti": kal == [("A", 0), ("A", 20), ("A", 45), ("B", 5)], "kalan": kal}


def ay_test_kesik(E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """Giriş + 59 takvim günü kriz gününü aşan olay 'kesik' elenir; tam sığan kalır; panel R kesikten sonra NaN."""
    idx = pd.bdate_range("2026-04-01", "2026-09-30")
    d = pd.DataFrame({"Open": 10.0, "High": 10.5, "Low": 9.5, "Close": 10.0, "Volume": 1e5, "Bolunme": 0.0}, index=idx)
    V = ay_kes({"A": d}, E); V, _ = ay_veri_denetim(V); takvim = V["A"].index
    kriz_i = len(takvim) - 1; sig = takvim[kriz_i - E["ufuk"] + 1]; tas = takvim[kriz_i - E["ufuk"] + 2]
    X = pd.DataFrame({"sembol": ["A", "A"], "giris": [sig, tas], "hucre": ["D2", "D2"]})
    n = ay_olculebilir(X, V, takvim, E).tolist()
    return {"gecti": n == ["", "kesik"] and takvim[-1] <= pd.Timestamp(E["kriz"]), "neden": n, "son_gun": str(takvim[-1].date())}


def ay_test_esitlik() -> Dict[str, Any]:
    """Temiz sentetik veride ay_panel (maskesiz) R, H, ok == FON_IZI.fi_olcut_panel (aynı tanım)."""
    try:
        import FON_IZI as F
    except Exception as ex:
        return {"gecti": False, "hata": str(ex)}
    V = ay_sentetik_piyasa(n_hisse=60, n_gun=300, tohum=3)
    Vf = {s: d[["Open", "High", "Low", "Close", "Volume"]] for s, d in V.items()}
    A = ay_panel(V, None, AY_ESIK, maske=False); B = F.fi_olcut_panel(Vf, F.FI_OLCUT)
    r = np.allclose(np.nan_to_num(A["R"], nan=-9), np.nan_to_num(B["R"], nan=-9)); o = bool((A["ok"] == B["ok"]).all())
    h = bool((A["H"] == B["H"]).all())
    return {"gecti": bool(r and o and h), "R": bool(r), "ok": o, "H": h}


def ay_test_olaysiz(E: Dict[str, Any] = AY_ESIK) -> Dict[str, Any]:
    """Olaysız maske: karar günü k olan bildirim, k+1 .. k+20 günlerinde hisseyi eş havuzundan çıkarır; k ve k+21'de çıkarmaz."""
    V = ay_sentetik_piyasa(n_hisse=5, n_gun=100, tohum=9); P = ay_panel(V, None, E, maske=False)
    t = P["tarih"]; B = pd.DataFrame({"sembol": ["S001"], "yayin": [t[40] + pd.Timedelta(hours=19)]})
    m = ay_olayli_maske(P, B, E); j = P["kol"]["S001"]
    ok = (not m[40, j]) and m[41, j] and m[60, j] and (not m[61, j]) and not m[:, P["kol"]["S002"]].any()
    return {"gecti": bool(ok)}


def ay_test_b_ayristir() -> Dict[str, Any]:
    """Geri alım gövdesi ayrıştırıcısı (KAP sayfa düzeninin küçük örneği)."""
    html = ("<table><tr><td>Geri Alım İşleminin  Niteliği</td><td>Geri Alım Programı Çerçevesinde</td></tr></table><table>"
            "<tr><td>İşleme Konu Pay</td><td>İşlem Tarihi</td><td>İşleme Konu Payların Nominal Tutarı (TL)</td><td>Sermayeye Oranı (%)</td>"
            "<td>İşlem Fiyatı (TL/Adet)</td><td>Varsa</td></tr>"
            "<tr><td>B Grubu, XYZ, TRAXYZ</td><td>27.05.2022</td><td>150.000</td><td>0,072</td><td>34,56</td><td>-</td></tr>"
            "<tr><td>B Grubu, XYZ, TRAXYZ</td><td>30.05.2022</td><td>1.090.000</td><td>0,543</td><td>36,4</td><td>-</td></tr></table>")
    R, nit = ay_b_ayristir(html)
    ok = len(R) == 2 and R[1]["adet"] == 1_090_000 and abs(R[0]["oran"] - 0.072) < 1e-12 and R[1]["tarih"] == pd.Timestamp("2022-05-30") and nit.startswith("Geri Alım Programı")
    return {"gecti": bool(ok), "n": len(R)}


# ---------------------------------------------------------------- ön kayıt yardımcısı
def ay_onkayit_tablolari(E: Dict[str, Any] = AY_ESIK) -> str:
    """Ön kayıt için olay sayısı tabloları (yalnız SAYI) + sha satırları."""
    J = json.load(open(_ay_w("sayilar"), encoding="utf-8")); s = []
    s.append("| Hipotez | bayrak | elenen (neden: sayı) | tekil öncesi | olay | D1 | D2 |\n|---|---|---|---|---|---|---|")
    for h, v in J["hipotez"].items():
        s.append(f"| {h} | {v['bayrak']} | {', '.join(f'{k}: {x}' for k, x in v['elenen'].items()) or '-'} | {v['tekil_once']} | {v['olay']} | "
                 f"{v['hucre'].get('D1', 0)} | {v['hucre'].get('D2', 0)} |")
    s.append("")
    s.append(f"AY_KOD_SHA: `{ay_sha()}`")
    s.append(f"AY_ESIK_SHA: `{ay_esik_sha(E)}`")
    return "\n".join(s)


def _cakisma_kontrol_ay(_once=_CK_ONCE_AY, _dosya="alim_yogunluk.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_AY", "_CK_KAYIT", "_cakisma_kontrol_ay", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "annotations", "Any", "Dict", "List", "Optional", "Tuple")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ay()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=AY_SURUM)
    ap.add_argument("komut", choices=["veri", "olay", "ozsinama", "plasebo", "kos", "onkayit", "sha"])
    ap.add_argument("adim", nargs="?", default="hepsi")
    a = ap.parse_args()
    fh = logging.FileHandler(_ay_w("alim_yogunluk.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); aylog.addHandler(fh)
    try:
        if a.komut == "veri":
            print(json.dumps(ay_komut_veri(a.adim), ensure_ascii=False, indent=1, default=str))
        elif a.komut == "olay":
            print(json.dumps(ay_komut_olay(), ensure_ascii=False, indent=1, default=str))
        elif a.komut == "ozsinama":
            J = ay_ozsinama(hizli=(a.adim == "hizli")); _ay_json_yaz(_ay_w("ozsinama.json"), J)
            print(json.dumps({k: v for k, v in J.items() if k != "ayrinti"}, ensure_ascii=False, indent=1, default=str))
            sys.exit(0 if J["gecti"] else 1)
        elif a.komut == "plasebo":
            print(json.dumps(ay_komut_plasebo(), ensure_ascii=False, indent=1, default=str))
        elif a.komut == "kos":
            S = ay_komut_kos(); print(json.dumps({h: v.get("karar") for h, v in S["hipotez"].items()}, ensure_ascii=False, indent=1))
        elif a.komut == "onkayit":
            print(ay_onkayit_tablolari())
        elif a.komut == "sha":
            print(ay_sha(), ay_esik_sha())
    except Exception as ex:
        aylog.exception("komut %s başarısız: %s", a.komut, ex)
        sys.exit(2)
