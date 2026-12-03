"""guclu_havuz — GÜÇLÜ HAVUZ (3 Aralık 2026): 'bant daralması + kırılım' küçük yapısı SEKTÖR RÜZGÂRI olan ABD hisselerinde
15 mumda ikizlerinden iyi mi? Ön kayıtlı, tek koşu. Karar ölçüsü M2r (CLAUDE.md 'CETVEL DEĞİŞTİ'), karar kuralı 'KARAR KURALI DEĞİŞTİ'.

Ön kayıt: GUCLU_ON_KAYIT.md (bu klasör). Mevcut modüller DEĞİŞMEZ; yalnız içe alınır:
  fiyat + rüzgâr : bt_ileri.bi_ruzgar_panel (ORTAK_CETVEL.oc_veri('ABD') = /tmp/veri/V_ABD.pkl + /tmp/veri2/k34_yahoo.pkl; D9_YENIDEN
                   d9_ruzgar_panel, D9_PARAM = COL_v1 RUZ_* sabitleri; sektor_ABD.csv 'endustri')
  bar süzgeci    : oc_veri_hazirla (H > L, V > 0, O/H/L/C > 0 sonlu) + açılış [L, H]'ye kırpma (OLCU_SINAMA.os_veri ile aynı) ;
                   likidite / fiyat BOLLINGER_TOPARLANMA.BT_AYAR['likidite'] (20 gün ort. işlem değeri >= 500 bin USD, C >= 1; bt_ileri ile aynı)
  cetvel         : cetvel_duyarlilik (cv_sg_dizi, cv_yol, cv_olcu, _sira, cv_karar, _kural_hizli); bootstrap bt_sonrasi (ay kümeli 2.000)
Komutlar:  python arastirma_cikti/guclu_havuz/guclu_havuz.py say        AŞAMA 1a: sayım (getiri sütunu HESAPLANMAZ)
           python arastirma_cikti/guclu_havuz/guclu_havuz.py levha      AŞAMA 1b: guclu_levha.png (12 Y1 ∩ VAR olayı; t'de biter)
           python arastirma_cikti/guclu_havuz/guclu_havuz.py kos_sahte  AŞAMA 1c: sonuç sütunları karıştırılmış bütün yol (scratchpad; ekrana sonuç yok)
           python arastirma_cikti/guclu_havuz/guclu_havuz.py kos        AŞAMA 2: kapı -> kalibrasyon -> yanlış alarm denetimi -> A1 .. E (BİR KEZ)
Colab: exec(open(...).read()) (kod değiştiyse çalışma zamanını yeniden başlat).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_GH = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

GH_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "arastirma_cikti", "guclu_havuz")
GH_KOK = os.path.abspath(os.path.join(GH_DIZIN, "..", ".."))
for _p in (GH_KOK, os.path.join(GH_KOK, "arastirma_cikti", "bollinger_toparlanma"), os.path.join(GH_KOK, "arastirma_cikti", "kasa_acilis"),
           os.path.join(GH_KOK, "arastirma_cikti", "cetvel_duyarlilik")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ghlog = logging.getLogger("col.guclu_havuz")
if not ghlog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s guclu: %(message)s", "%H:%M:%S"))
    ghlog.addHandler(_h)
    ghlog.setLevel(logging.INFO)
    ghlog.propagate = False


class GHHata(RuntimeError):
    """Durdurucu hata (kesik aşımı, ikinci koşu, kapı, DUR şartı, tutarlılık, şema)."""


GH_SURUM = "guclu_havuz v1.0 (2026-12-03)"

# ================================================================ AYAR (SABİT; ön kayıt)
GH_AYAR: Dict[str, Any] = {
    "bant_n": 20, "bant_k": 2.0, "bant_ddof": 0,
    # DEĞİŞİKLİK 1 (ana model, göz kapısı; ölçümden önce): DARALMA = gen[t-1] <= gen[t-120 .. t-1] penceresinin 20. yüzdeliği
    # (t-1 dahil, en az 100 geçerli değer; np.percentile doğrusal). Eski DOk şartı kalktı.
    "dar_pencere": 120, "dar_en_az": 100, "dar_yuzdelik": 0.20,
    "kir_geri": 20, "kir_ilk": 10,                                          # Close[t] > max(Close[t-20..t-1]); t-10..t-1'de aynı şart yok
    "ufuk": 15, "tekil": 15,
    "olay_bas": "2016-01-01", "kesik": "2026-08-31",
    "hucre": {"2016-19": (2016, 2019), "2020-22": (2020, 2022), "2023-24": (2023, 2024), "2025-26": (2025, 2026)},
    "es_en_az": 10, "es_ay_en_cok": 3000,
    "es_tohum": {"A1": 20261211, "A2": 20261212, "B_olay": 20261213, "B_es": 20261214, "C": 20261215},
    "n_hucre": 30, "z_donem": 1.96, "dur_n": 300, "fa_esik": 0.05,
    "kal": {"tohum": 20261216, "S0": 500, "S": 300, "d": [0.03, 0.05], "bicim": "DUZGUN", "etki_d": 0.05},
    "kal_sahte": {"S0": 20, "S": 10},
    "levha_tohum": 20261220,                                           # DEĞİŞİKLİK 1: yeni tohum (sürüm 1: 20261217)
    "levha_hucre_basi": 3, "levha_bar": 120,
    "sahte_tohum": 20261218, "oz_tohum": 20261219, "oz_n": 5,
    "pay_yukari": [0.05, 0.10, 0.20], "pay_asagi": [0.05, 0.10],
    "sektor_disi": ["BILINMIYOR"],                                         # sektor_ABD.csv yer tutucu etiketi: sektör etiketi YOK sayılır (rüzgâr bilinmiyor)
}
GH_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/gh"
GH_YOL = {"onkayit": os.path.join(GH_DIZIN, "GUCLU_ON_KAYIT.md"), "kod": os.path.join(GH_DIZIN, "guclu_havuz.py"),
          "sayim": os.path.join(GH_DIZIN, "guclu_sayim.json"), "levha": os.path.join(GH_DIZIN, "guclu_levha.png"),
          "olcum": os.path.join(GH_DIZIN, "guclu_olcum.json"), "rapor": os.path.join(GH_DIZIN, "GUCLU_RAPOR.md"),
          "ham": os.environ.get("GH_HAM", "/root/.kasa/ham/guclu"), "sahte": os.path.join(GH_SCR, "sahte"),
          "bi_satir": "/root/.kasa/ham/kasa_acilis/bt_ileri_satir.pkl", "bi_kontrol": "/root/.kasa/ham/kasa_acilis/bt_ileri_kontrol.pkl",
          "bi_tam": "/root/.kasa/ham/kasa_acilis/tam/V_ABD.pkl",
          "ham_V": "/tmp/veri/V_ABD.pkl", "ham_k34": "/tmp/veri2/k34_yahoo.pkl"}
GH_DOSYA = {"olay": "gh_olay.pkl", "es": "gh_es.pkl", "satir": "gh_satir.pkl"}
_HUC = list(GH_AYAR["hucre"])


def gh_hy(ad: str, kok: Optional[str] = None) -> str:
    return os.path.join(kok or GH_YOL["ham"], GH_DOSYA[ad])


# ================================================================ 0) YARDIMCILAR (yazım, sızıntı, sha, git)
def _pkl_yaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yol + ".tmp", yol)


def _sizinti(metin: str, yol: str) -> None:
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", metin) or re.search(r"(api[_-]?key|token|sk-[A-Za-z0-9]{20,})", metin, re.I):
        raise GHHata(f"sızıntı taraması: e-posta / anahtar benzeri metin ({yol})")


def _json_def(o: Any) -> Any:
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, pd.Timestamp):
        return str(o.date())
    return str(o)


def _jyaz(yol: str, J: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    metin = json.dumps(J, ensure_ascii=False, indent=1, default=_json_def)
    _sizinti(metin, yol)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(yol + ".tmp", yol)


def _myaz(yol: str, metin: str) -> None:
    _sizinti(metin, yol)
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(yol + ".tmp", yol)


def gh_sha(yol: str) -> Optional[str]:
    if not os.path.exists(yol):
        return None
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def gh_git() -> Dict[str, Any]:
    try:
        sha = subprocess.run(["git", "-C", GH_KOK, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
        lg = subprocess.run(["git", "-C", GH_KOK, "log", "-1", "--format=%H %cI", "--", GH_YOL["onkayit"]], capture_output=True, text=True,
                            timeout=10).stdout.strip()
        dur = subprocess.run(["git", "-C", GH_KOK, "status", "--porcelain", "--", GH_DIZIN], capture_output=True, text=True, timeout=10).stdout.strip()
        return {"HEAD": sha, "onkayit_son_commit": lg or None, "klasor_degisik": dur.splitlines()[:20]}
    except Exception as ex:                                                  # git yoksa koşu durmaz; json'a hata yazılır
        ghlog.warning("git okunamadı: %s", ex)
        return {"hata": str(ex)}


def _hucre(tarih: Any) -> np.ndarray:
    y = pd.DatetimeIndex(tarih).year; out = np.full(len(y), "", dtype=object)
    for ad, (a, b) in GH_AYAR["hucre"].items():
        out[(y >= a) & (y <= b)] = ad
    return out


# ================================================================ 1) VERİ + RÜZGÂR PANELİ
_R: Dict[str, Any] = {}
_V: Dict[str, pd.DataFrame] = {}


def gh_veri() -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """bi_ruzgar_panel (oc_veri ABD + D9 paneli) -> fiyat sözlüğü (aynı kaynak) + açılış kırpması + Deger. Kesik denetimi."""
    global _R, _V
    if _V:
        return _V, _R
    import bt_ileri as BI
    _R = BI.bi_ruzgar_panel()
    kes = pd.Timestamp(GH_AYAR["kesik"]); n_kirp = 0; out: Dict[str, pd.DataFrame] = {}
    for s, d in _R["Vd"]["V"].items():
        if d.index.max() > kes:
            raise GHHata(f"{s}: KESİK AŞIMI {d.index.max().date()}")
        ok = (d.High > d.Low) & (d.Volume > 0) & np.isfinite(d[["Open", "High", "Low", "Close"]]).all(axis=1) & (d.Low > 0)
        d = d[ok].copy()
        bad = ((d.Open > d.High) | (d.Open < d.Low)).to_numpy()
        if bad.any():
            d.loc[bad, "Open"] = np.clip(d.Open.to_numpy(float), d.Low.to_numpy(float), d.High.to_numpy(float))[bad]
            n_kirp += int(bad.sum())
        d["Deger"] = d.Close * d.Volume * d.Kur
        out[s] = d.sort_index()
    _R["n_kirp"] = n_kirp
    _V = out
    ghlog.info("veri: %d hisse (açılış kırpılan bar %d); kaynak %s", len(out), n_kirp, pd.Series(_R["Vd"]["kaynak"]).value_counts().to_dict())
    return _V, _R


# ================================================================ 2) TANIMLAR (hepsi yalnız <= t verisiyle)
def gh_gen(C: np.ndarray) -> np.ndarray:
    s = pd.Series(C); A = GH_AYAR
    orta = s.rolling(A["bant_n"]).mean().to_numpy(); sd = s.rolling(A["bant_n"]).std(ddof=A["bant_ddof"]).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        return (2 * A["bant_k"] * sd) / orta


def gh_daralma(gen: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """t için: q[t] = gen[t-120 .. t-1] penceresinin (t-1 dahil, en az 100 geçerli) 20. yüzdeliği (doğrusal ara değer);
    dar[t] = gen[t-1] <= q[t]; gy[t] = gen[t-1]'in aynı penceredeki yüzdelik sırası (ortalama sıra / geçerli sayı; yalnız gösterim).
    Hesaplanamazsa q, gy NaN ve dar yanlış."""
    A = GH_AYAR; g = pd.Series(gen)
    r = g.rolling(A["dar_pencere"], min_periods=A["dar_en_az"])
    q_ = r.quantile(A["dar_yuzdelik"], interpolation="linear").to_numpy()            # q_[i] = pencere gen[i-119 .. i]
    gy_ = r.rank(pct=True).to_numpy() if hasattr(r, "rank") else np.full(len(gen), np.nan)
    n = len(gen)
    q = np.r_[np.nan, q_[:-1]] if n else q_; gy = np.r_[np.nan, gy_[:-1]] if n else gy_; gm = np.r_[np.nan, gen[:-1]] if n else gen
    with np.errstate(invalid="ignore"):
        dar = np.isfinite(q) & np.isfinite(gm) & (gm <= q)
    gy = np.where(np.isfinite(gm), gy, np.nan)
    return dar, q, gy


def gh_kirilim(C: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """ham[j] = C[j] > en yüksek(C[j-20 .. j-1]); kir[t] = ham[t] ve t-10 .. t-1'de ham yok (ilk kırılım)."""
    A = GH_AYAR; s = pd.Series(C)
    mx = s.rolling(A["kir_geri"]).max().shift(1).to_numpy()
    with np.errstate(invalid="ignore"):
        ham = np.isfinite(mx) & (C > mx)
    once = pd.Series(ham.astype(float)).rolling(A["kir_ilk"], min_periods=1).sum().shift(1).fillna(0).to_numpy()
    return ham, ham & (once == 0)


def gh_hisse_bar(sem: str, d: pd.DataFrame, R: Dict[str, Any]) -> Optional[Dict[str, np.ndarray]]:
    """Bir hissenin temel süzgeçten geçen barları (t >= 2016-01-01, t + 15 <= son bar, likidite / fiyat, sg hesaplanabilir):
    t, dar (DARALMA), q20, gy, kir, y1 (ham), rüzgâr kodu (1 VAR / 0 YOK / -1 bilinmiyor), ruz. Sonuç (t+1 ..) OKUNMAZ."""
    import BOLLINGER_TOPARLANMA as B
    import cetvel_duyarlilik as CV
    A = GH_AYAR; Lq = B.BT_AYAR["likidite"]; n = len(d); U = A["ufuk"]
    if n < A["dar_en_az"] + A["bant_n"] + U + 2:
        return None
    C = d.Close.to_numpy(float)
    gen = gh_gen(C); dar, q20, gy = gh_daralma(gen); _, kir = gh_kirilim(C)
    sg = CV.cv_sg_dizi(C)
    deg = pd.Series(d["Deger"].to_numpy(float)).rolling(Lq["geri"]).mean().to_numpy()
    idx = np.arange(n); tar = d.index
    with np.errstate(invalid="ignore"):
        ok = ((tar >= pd.Timestamp(A["olay_bas"])) & (idx <= n - 1 - U) & np.isfinite(deg) & (deg >= Lq["gunluk"]) & (C >= Lq["fiyat_en_az"])
              & np.isfinite(sg) & (sg > CV.CV_AYAR["sg_en_kucuk"]))
    if not ok.any():
        return None
    t = idx[ok]
    with np.errstate(invalid="ignore"):
        y1 = dar & kir
    RP = R["RP"]; T = RP["tarih"]; k = T.searchsorted(tar[t])
    if (k >= len(T)).any() or not (T[np.minimum(k, len(T) - 1)] == tar[t]).all():
        raise GHHata(f"{sem}: bar günü rüzgâr panelinin takviminde yok")
    j = RP["kol"].get(sem)
    if j is None or R["sek"].get(str(sem).upper()) in GH_AYAR["sektor_disi"]:
        rz = np.full(len(t), np.nan); var = np.zeros(len(t), bool)
    else:
        rz = RP["ruz"][k, j]; var = RP["ruzgar"][k, j].astype(bool)
    kod = np.where(np.isfinite(rz), np.where(var, 1, 0), -1).astype(np.int8)
    return {"t": t.astype(np.int32), "tarih": tar[t].values, "dar": dar[t], "q20": q20[t], "gy": gy[t], "kir": kir[t], "y1": y1[t], "ruz_kod": kod, "ruz": rz}


def gh_tekil(t: np.ndarray) -> np.ndarray:
    """Hisse içi: bir olaydan sonraki 15 bar içinde yeni olay sayılmaz (sıralı, açgözlü)."""
    keep = np.zeros(len(t), bool); son = -10 ** 9
    for i, x in enumerate(t):
        if x > son + GH_AYAR["tekil"]:
            keep[i] = True; son = x
    return keep


def gh_tara() -> pd.DataFrame:
    """Bütün hisseler: temel süzgeçten geçen bar tablosu + tekilleştirilmiş olay bayrağı."""
    V, R = gh_veri(); t0 = time.time(); parca = []; sem_l = sorted(V)
    for i, s in enumerate(sem_l):
        try:
            r = gh_hisse_bar(s, V[s], R)
        except GHHata:
            raise
        except Exception as ex:                                              # tek hisse hatası loglanır, tarama sürer
            ghlog.warning("%s atlandı: %s: %s", s, type(ex).__name__, ex); continue
        if r is None:
            continue
        df = pd.DataFrame(r); df["sembol"] = s
        o = np.zeros(len(df), bool); yy = np.flatnonzero(df.y1.to_numpy())
        if len(yy):
            o[yy[gh_tekil(df.t.to_numpy()[yy])]] = True
        df["olay"] = o
        parca.append(df)
        if (i + 1) % 1000 == 0:
            ghlog.info("tara: %d / %d (%.0f sn)", i + 1, len(sem_l), time.time() - t0)
    X = pd.concat(parca, ignore_index=True)
    X["sembol"] = X.sembol.astype("category")
    X["ay"] = pd.DatetimeIndex(X.tarih).to_period("M").astype(str)
    X["hucre"] = _hucre(X.tarih)
    if (X.hucre == "").any():
        raise GHHata("hücresiz bar")
    if pd.Timestamp(X.tarih.max()) > pd.Timestamp(GH_AYAR["kesik"]):
        raise GHHata("KESİK AŞIMI (bar)")
    ghlog.info("tara bitti (%.0f sn): %d bar, %d hisse, olay %d", time.time() - t0, len(X), X.sembol.nunique(), int(X.olay.sum()))
    return X


def _ornekle(m: np.ndarray, ay: np.ndarray, tohum: int) -> np.ndarray:
    """m maskeli barlardan her ay en çok 3.000 rastgele bar (tohum sabit) -> seçilen satır indeksleri."""
    ix = np.flatnonzero(m)
    if not len(ix):
        return ix
    rng = np.random.default_rng(tohum); r = rng.random(len(ix)); a = ay[ix]
    o = np.lexsort((r, a)); a_s = a[o]
    ilk = np.r_[0, np.flatnonzero(a_s[1:] != a_s[:-1]) + 1]
    pos = np.arange(len(o)) - np.repeat(ilk, np.diff(np.r_[ilk, len(o)]))
    return np.sort(ix[o[pos < GH_AYAR["es_ay_en_cok"]]])


def gh_havuzlar(X: pd.DataFrame) -> Dict[str, np.ndarray]:
    """Olay ve eş satır indeksleri (sonuç sütunu yok). Eş barlar olay barı değildir (yapı olmayan = Y1 ham şartı yanlış)."""
    ay = pd.factorize(X.ay)[0]; rk = X.ruz_kod.to_numpy(); y1 = X.y1.to_numpy(); kir = X.kir.to_numpy()
    dar = X.dar.to_numpy(); qok = np.isfinite(X.q20.to_numpy())
    S = GH_AYAR["es_tohum"]
    with np.errstate(invalid="ignore"):
        H = {"olay_VAR": np.flatnonzero(X.olay.to_numpy() & (rk == 1)), "olay_YOK": np.flatnonzero(X.olay.to_numpy() & (rk == 0)),
             "olay_BIL": np.flatnonzero(X.olay.to_numpy() & (rk == -1)),
             "es_A1": _ornekle((rk == 1) & ~y1, ay, S["A1"]),
             "es_A2": _ornekle((rk == 1) & kir & qok & ~dar, ay, S["A2"]),
             "B_olay": _ornekle(rk == 1, ay, S["B_olay"]), "B_es": _ornekle(rk == 0, ay, S["B_es"]),
             "es_C": _ornekle((rk == 0) & ~y1, ay, S["C"])}
        H["_aday"] = {"es_A1": int(((rk == 1) & ~y1).sum()), "es_A2": int(((rk == 1) & kir & qok & ~dar).sum()),
                      "B_olay": int((rk == 1).sum()), "B_es": int((rk == 0).sum()), "es_C": int(((rk == 0) & ~y1).sum())}
    return H


# ================================================================ 3) SAYIM (AŞAMA 1a; sonuç yok)
def _es_say(X: pd.DataFrame, ev: np.ndarray, es: np.ndarray) -> np.ndarray:
    c = X.ay.iloc[es].value_counts()
    return X.ay.iloc[ev].map(c).fillna(0).astype(int).to_numpy()


def gh_ruzgar_denet(X: pd.DataFrame, R: Dict[str, Any], k: int = 3000) -> Dict[str, Any]:
    """Vektörlü rüzgâr kodu = bt_ileri.bi_ruzgar_bayrak (rastgele k satır)."""
    import bt_ileri as BI
    rng = np.random.default_rng(7); ix = rng.choice(len(X), size=min(k, len(X)), replace=False)
    bay, _, _ = BI.bi_ruzgar_bayrak(X.sembol.iloc[ix].astype(str).reset_index(drop=True), pd.Series(X.tarih.iloc[ix].values), R)
    kod = np.where(bay == "VAR", 1, np.where(bay == "YOK", 0, -1))
    disi = X.sembol.iloc[ix].astype(str).str.upper().map(lambda s: R["sek"].get(s) in GH_AYAR["sektor_disi"]).to_numpy()
    kod = np.where(disi, -1, kod)                                            # yer tutucu sektör etiketi = bilinmiyor (GH_AYAR sektor_disi)
    esit = int((kod == X.ruz_kod.to_numpy()[ix]).sum())
    if esit != len(ix):
        raise GHHata(f"rüzgâr kodu bi_ruzgar_bayrak ile eşit değil: {len(ix) - esit} / {len(ix)}")
    return {"denetlenen": int(len(ix)), "esit": esit}


def gh_say(yaz: bool = True) -> Dict[str, Any]:
    V, R = gh_veri(); X = gh_tara(); H = gh_havuzlar(X)
    den = gh_ruzgar_denet(X, R)
    sek = R["sek"]; kay = pd.Series(R["Vd"]["kaynak"])
    J: Dict[str, Any] = {"surum": GH_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "evren": {"hisse_oc_veri": len(V), "kaynak": kay.value_counts().to_dict(), "fiyat_kaynagi":
                                   "ORTAK_CETVEL.oc_veri('ABD'): /tmp/veri/V_ABD.pkl + /tmp/veri2/k34_yahoo.pkl (k34 hisseleri evren_bas = ilk_giris "
                                   "gününden önce rüzgârsız), fon / ETF evren dışı; bt_ileri.bi_ruzgar_panel aracılığıyla",
                                   "V_ABD_sha": gh_sha(GH_YOL["ham_V"]), "k34_sha": gh_sha(GH_YOL["ham_k34"]),
                                   "sektor_listesi": len(sek), "sektorlu_hisse": int(sum(1 for s in V if sek.get(str(s).upper()) is not None)),
                                   "acilis_kirpilan": R.get("n_kirp"), "en_gec": R["en_gec"], "panel_gun": len(R["RP"]["tarih"]),
                                   "temel_suzgec_bar": int(len(X)), "temel_suzgec_hisse": int(X.sembol.nunique())},
                         "ruzgar_denetim": den, "olay": {}, "es": {}, "pay": {},
                         "sektor_disi_hisse": int(sum(1 for s in V if sek.get(str(s).upper()) in GH_AYAR["sektor_disi"]))}
    olay = X.olay.to_numpy()
    J["olay"]["y1_ham_bar"] = int(X.y1.sum()); J["olay"]["tekil_olay"] = int(olay.sum())
    tab = []
    for kol, ad in (("olay_VAR", "VAR"), ("olay_YOK", "YOK"), ("olay_BIL", "BİLİNMİYOR")):
        ev = H[kol]
        es_ad = {"VAR": "es_A1", "YOK": "es_C"}.get(ad)
        esn = _es_say(X, ev, H[es_ad]) if es_ad else np.zeros(len(ev), int)
        for h in _HUC + ["TOPLAM"]:
            m = np.ones(len(ev), bool) if h == "TOPLAM" else (X.hucre.iloc[ev].to_numpy() == h)
            e = ev[m]; ol = m & (esn >= GH_AYAR["es_en_az"]) if es_ad else np.zeros(len(ev), bool)
            ays = X.ay.iloc[ev[ol]] if ol.any() else pd.Series(dtype=str)
            tab.append({"ruzgar": ad, "hucre": h, "olay": int(len(e)), "olculebilir": int(ol.sum()) if es_ad else None,
                        "hisse": int(X.sembol.iloc[e].nunique()), "ay": int(X.ay.iloc[e].nunique()),
                        "en_kalabalik_ay_payi": float(ays.value_counts().iloc[0] / len(ays)) if len(ays) else None,
                        "en_kalabalik_ay": str(ays.value_counts().index[0]) if len(ays) else None})
    J["olay"]["tablo"] = tab
    nvar = next(r for r in tab if r["ruzgar"] == "VAR" and r["hucre"] == "TOPLAM")["olculebilir"]
    J["DUR"] = bool(nvar < GH_AYAR["dur_n"]); J["A1_olculebilir"] = int(nvar)
    for k in ("es_A1", "es_A2", "B_olay", "B_es", "es_C"):
        e = H[k]
        J["es"][k] = {"aday": H["_aday"][k], "secilen": int(len(e)), "ay": int(X.ay.iloc[e].nunique()),
                      "hucre": {h: int((X.hucre.iloc[e] == h).sum()) for h in _HUC}}
    for kol in ("olay_VAR", "olay_YOK"):
        es_ad = {"olay_VAR": "es_A1", "olay_YOK": "es_C"}[kol]; esn = _es_say(X, H[kol], H[es_ad])
        J["es"][f"{kol}_es_n_ortanca"] = float(np.median(esn)) if len(esn) else None
    esn2 = _es_say(X, H["olay_VAR"], H["es_A2"])
    J["es"]["A2_olculebilir"] = int((esn2 >= GH_AYAR["es_en_az"]).sum())
    with np.errstate(invalid="ignore"):
        J["pay"] = {"daralma_hesaplanabilir": float(np.isfinite(X.q20).mean()), "DARALMA": float(X.dar.mean()),
                    "DARALMA_hesaplanabilirde": float(X.dar[np.isfinite(X.q20)].mean()),
                    "KIRILIM": float(X.kir.mean()), "Y1_ham": float(X.y1.mean()),
                    "ruzgar_VAR": float((X.ruz_kod == 1).mean()), "ruzgar_YOK": float((X.ruz_kod == 0).mean()),
                    "ruzgar_BIL": float((X.ruz_kod == -1).mean()),
                    "ruzgar_VAR_hucre": {h: float((X.ruz_kod[X.hucre == h] == 1).mean()) for h in _HUC}}
    ev = H["olay_VAR"]; sk = X.sembol.iloc[ev].astype(str).map(lambda s: sek.get(s.upper(), "?"))
    vc = sk.value_counts()
    J["sektor_VAR"] = {"sektor_sayisi": int(len(vc)), "en_kalabalik_5": [[k, int(v), float(v / len(sk))] for k, v in vc.head(5).items()],
                       "ilk5_toplam_pay": float(vc.head(5).sum() / len(sk)) if len(sk) else None}
    J["kod_sha"] = gh_sha(GH_YOL["kod"])
    if yaz:
        os.makedirs(GH_YOL["ham"], exist_ok=True)
        _pkl_yaz(gh_hy("olay"), X.iloc[np.flatnonzero(olay)][["sembol", "t", "tarih", "ay", "hucre", "dar", "q20", "gy", "kir", "y1", "ruz_kod", "ruz"]]
                 .reset_index(drop=True))
        E = []
        for k in ("es_A1", "es_A2", "B_olay", "B_es", "es_C"):
            E.append(X.iloc[H[k]][["sembol", "t", "tarih", "ay", "hucre", "dar", "q20", "gy", "kir", "y1", "ruz_kod"]].assign(rol=k))
        _pkl_yaz(gh_hy("es"), pd.concat(E, ignore_index=True))
        J["olay_sha"] = gh_sha(gh_hy("olay")); J["es_sha"] = gh_sha(gh_hy("es"))
        _jyaz(GH_YOL["sayim"], J)
    return J


# ================================================================ 4) LEVHA (AŞAMA 1b; t'de biter)
def gh_levha() -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    V, R = gh_veri(); X = gh_tara(); H = gh_havuzlar(X)
    ev = X.iloc[H["olay_VAR"]]
    rng = np.random.default_rng(GH_AYAR["levha_tohum"]); sec = []
    for h in _HUC:
        g = ev[ev.hucre == h]
        if len(g):
            sec += list(g.index[rng.choice(len(g), size=min(GH_AYAR["levha_hucre_basi"], len(g)), replace=False)])
    sec = list(rng.permutation(sec))
    fig, ax = plt.subplots(3, 4, figsize=(20, 12)); W = GH_AYAR["levha_bar"]
    for p, ix in enumerate(sec):
        a = ax.flat[p]; r = X.loc[ix]; d = V[str(r.sembol)]; t = int(r.t)
        C = d.Close.to_numpy(float); orta = pd.Series(C).rolling(20).mean().to_numpy(); sd = pd.Series(C).rolling(20).std(ddof=0).to_numpy()
        mx20 = pd.Series(C).rolling(20).max().shift(1).to_numpy()
        lo = max(0, t - W + 1); x = np.arange(lo, t + 1) - t
        O, Hh, L = (d[c].to_numpy(float)[lo:t + 1] for c in ("Open", "High", "Low")); Cc = C[lo:t + 1]
        renk = np.where(Cc >= O, "#2a9d8f", "#c0392b")
        a.vlines(x, L, Hh, color=renk, linewidth=0.7)
        a.bar(x, np.maximum(np.abs(Cc - O), 1e-9 * Cc), bottom=np.minimum(Cc, O), color=renk, width=0.7)
        a.plot(x, orta[lo:t + 1], color="#555", lw=0.8); a.plot(x, (orta + 2 * sd)[lo:t + 1], color="#1f77b4", lw=0.8)
        a.plot(x, (orta - 2 * sd)[lo:t + 1], color="#1f77b4", lw=0.8); a.plot(x, mx20[lo:t + 1], color="#e67e22", lw=0.9, ls="--")
        a.axvline(0, color="#999", lw=0.5, ls=":")
        a.set_title(f"Panel {p + 1}  |  gen[t-1] 120 bar yüzdeliği = %{100 * r.gy:.0f}", fontsize=11); a.set_xticks([-120, -90, -60, -30, 0]); a.tick_params(labelsize=8)
    for q in range(len(sec), 12):
        ax.flat[q].axis("off")
    fig.suptitle("Y1 ∩ rüzgâr VAR: rastgele 12 olay (grafik t barında biter; sonrası yok). Mavi: Bollinger 20/2, gri: orta, turuncu kesik: "
                 "önceki 20 günün en yüksek kapanışı", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig(GH_YOL["levha"], dpi=80); plt.close(fig)
    ghlog.info("levha yazıldı: %s (%d panel)", GH_YOL["levha"], len(sec))
    return GH_YOL["levha"]


# ================================================================ 5) SONUÇ ÖLÇÜLERİ (yalnız kos / kos_sahte)
def gh_sonuc(V: Dict[str, pd.DataFrame], Z: pd.DataFrame, tcol: str = "t") -> pd.DataFrame:
    """Satırlar için E = O[t+1], yol t+1 .. t+15: M2 (Z15), lnR, R15, en yüksek / en düşük getiri; sg <= t."""
    import cetvel_duyarlilik as CV
    Z = Z.reset_index(drop=True); P = len(Z); U = GH_AYAR["ufuk"]
    E = np.full(P, np.nan); sg = np.full(P, np.nan); H = np.full((P, U), np.nan); L = np.full((P, U), np.nan); C = np.full((P, U), np.nan)
    for sem, ix in Z.groupby("sembol", observed=True).groups.items():
        ii = Z.index.get_indexer(ix); d = V[str(sem)]
        Y = CV.cv_yol(d, Z.loc[ix, tcol].to_numpy(int))
        E[ii] = Y["E"]; sg[ii] = Y["sg"]; H[ii] = Y["H"]; L[ii] = Y["L"]; C[ii] = Y["C"]
    if not (np.isfinite(sg) & (sg > CV.CV_AYAR["sg_en_kucuk"])).all():
        raise GHHata("sg hesaplanamayan satır (temel süzgeçle çelişki)")
    M = CV.cv_olcu({"E": E, "sg": sg, "H": H, "L": L, "C": C})
    with np.errstate(invalid="ignore", divide="ignore"):
        out = Z.assign(E=E, sg=sg, M2=M["M2"], lnR=np.log(C[:, -1] / E), R15=M["R15"], ust=H.max(1) / E - 1, alt=L.min(1) / E - 1)
    return out


_SONUC_SUT = ["E", "sg", "M2", "lnR", "R15", "ust", "alt"]


def _paylar(df: pd.DataFrame) -> Dict[str, np.ndarray]:
    o = {}
    for x in GH_AYAR["pay_yukari"]:
        o[f"up{int(round(100 * x))}"] = (df.ust.to_numpy() >= x).astype(float)
    for x in GH_AYAR["pay_asagi"]:
        o[f"dn{int(round(100 * x))}"] = (df.alt.to_numpy() <= -x).astype(float)
    return o


def gh_esle(ev: pd.DataFrame, es: pd.DataFrame, anah: str = "ay") -> pd.DataFrame:
    """Olaya aynı anahtarın (takvim ayı / çeyreği) eşleri: es_n, eş ortalamaları; M2r sırası (cetvel_duyarlilik._sira, eşitlikte orta sıra)."""
    import cetvel_duyarlilik as CV
    ev = ev.reset_index(drop=True).assign(**_paylar(ev)); es = es.reset_index(drop=True).assign(**_paylar(es))
    sut = ["M2", "R15"] + [c for c in ev.columns if re.fullmatch(r"(up|dn)\d+", c)]
    g = es.groupby(anah).agg(es_n=("M2", "size"), **{f"es_{c}": (c, "mean") for c in sut}).reset_index()
    M = ev.merge(g, on=anah, how="left")
    M["es_n"] = M.es_n.fillna(0).astype(int)
    kod = pd.factorize(pd.concat([M[anah], es[anah]]).astype(str))[0]
    r, m = CV._sira(M.M2.to_numpy(float), kod[:len(M)], es.M2.to_numpy(float), kod[len(M):])
    M["sira"] = r; M["d_M2r"] = M.sira - 0.5; M["d_M2"] = M.M2 - M.es_M2; M["d_R15"] = M.R15 - M.es_R15
    return M


def _boot_fark(df: pd.DataFrame, col: str) -> Dict[str, float]:
    import cetvel_duyarlilik as CV
    return CV.cv_boot(df, col)


def gh_karsila(ev: pd.DataFrame, es: pd.DataFrame, etki: Optional[float], anah: str = "ay", karar: bool = False) -> Tuple[Dict[str, Any], pd.DataFrame]:
    """Bir karşılaştırma: eşleme, eşsizler düşer (en az 10 eş), karar kuralı (cv_karar; M2r), bilgi satırları."""
    import cetvel_duyarlilik as CV
    M = gh_esle(ev, es, anah)
    esiz = int((M.es_n < GH_AYAR["es_en_az"]).sum()); M = M[M.es_n >= GH_AYAR["es_en_az"]].reset_index(drop=True)
    if karar:
        et = {"gecti": "ADAY (mekanik tanım; görsel onay ve ileri test şart)", "tutmadi": "TUTMADI", "olcemedi": "ÖLÇÜLEMEDİ"}
    else:
        et = {"gecti": "GEÇTİ (bilgi)", "tutmadi": "TUTMADI (bilgi)", "olcemedi": "ÖLÇÜLEMEDİ (bilgi)"}
    K = CV.cv_karar(M, "d_M2r", etki, _HUC, **et) if len(M) >= 2 else {"etiket": et["olcemedi"], "hucre": [], "birlesik": {"n": int(len(M))}}
    for h in K.get("hucre", []):
        g = M[M.hucre == h["hucre"]]
        h["ort_sira_50"] = float(100 * g.sira.mean()) if len(g) else None
    J: Dict[str, Any] = {"n_tum": int(len(M) + esiz), "esiz": esiz, "n": int(len(M)), "es_n_ortanca": float(M.es_n.median()) if len(M) else None,
                         "M2r": K}
    if len(M) >= 2:
        J["ort_sira_50"] = float(100 * M.sira.mean())
        bm = _boot_fark(M, "d_M2"); J["M2"] = {"fark": bm["ort"], "GA": [bm["alt"], bm["ust"]]}
        J["R15"] = {"olay_ort": float(M.R15.mean()), "olay_ortanca": float(M.R15.median()), "ikiz_ort": float(M.es_R15.mean()),
                    "ikiz_ortanca_bar": float(es.R15.median()), "fark_ort": float(M.d_R15.mean())}
        J["pay"] = {c: {"olay": float(M[c].mean()), "ikiz": float(M[f"es_{c}"].mean())} for c in M.columns if re.fullmatch(r"(up|dn)\d+", c)}
        J["hucre_bilgi"] = {h: {"n": int((M.hucre == h).sum()), "R15_olay": float(M.R15[M.hucre == h].mean()) if (M.hucre == h).any() else None,
                                "R15_ikiz": float(M.es_R15[M.hucre == h].mean()) if (M.hucre == h).any() else None,
                                "up10": [float(M.up10[M.hucre == h].mean()), float(M.es_up10[M.hucre == h].mean())] if (M.hucre == h).any() else None,
                                "up20": [float(M.up20[M.hucre == h].mean()), float(M.es_up20[M.hucre == h].mean())] if (M.hucre == h).any() else None}
                            for h in _HUC}
    return J, M


def gh_fark_fark(Ma: pd.DataFrame, Mc: pd.DataFrame, col: str = "d_M2r") -> Dict[str, Any]:
    """D: A1 farkı − C farkı; ay kümeli ortak bootstrap (aynı ay ağırlıkları iki kola; bt_sonrasi._boot_agirlik, tohum 2921)."""
    import bt_sonrasi as BTS
    if len(Ma) < 2 or len(Mc) < 2:
        return {"fark": None}
    au, W = BTS._boot_agirlik(np.r_[Ma.ay.to_numpy(), Mc.ay.to_numpy()], BTS.BTS_AYAR["tohum"])
    def kol(M: pd.DataFrame) -> np.ndarray:
        g = M.groupby("ay")[col].agg(["sum", "size"]).reindex(au).fillna(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            return (W @ g["sum"].to_numpy()) / (W @ g["size"].to_numpy())
    b = kol(Ma) - kol(Mc); b = b[np.isfinite(b)]
    f = float(Ma[col].mean() - Mc[col].mean())
    return {"fark": f, "GA": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], "se": float(b.std(ddof=1)), "gecerli_boot": int(len(b))}


# ================================================================ 6) KALİBRASYON (A1 eş havuzu; sahte olay)
def gh_kalibre(P: pd.DataFrame, ev_say: pd.Series, KA: Dict[str, Any]) -> Dict[str, Any]:
    """Havuz: A1 eş barları (rüzgâr VAR, yapı yok; sonuçlu). Ay başına sahte olay sayısı k = min(gerçek A1 olay sayısı, max(0, m - 10)).
    S0 (üstünlük yok) yanlış alarm; DÜZGÜN +d gömülü (yol bar j'de exp(d·j/15); M2 için yalnız C[t+15] -> Z + d / (sg·√15)) yakalama ve ortalama fark.
    Kural: cetvel_duyarlilik._kural_hizli (analitik ay kümeli se; birleşik alt uç > 0 ve n >= 30 hücrelerin hiçbiri ters değil)."""
    import cetvel_duyarlilik as CV
    P = P.reset_index(drop=True); rng = np.random.default_rng(KA["tohum"])
    ayk, ay_ad = pd.factorize(P.ay); na = len(ay_ad); dk = np.array([_HUC.index(h) for h in P.hucre])
    m = np.bincount(ayk, minlength=na); hedef = ev_say.reindex(ay_ad).fillna(0).astype(int).to_numpy()
    kh = np.minimum(hedef, np.maximum(0, m - GH_AYAR["es_en_az"]))
    srt = np.argsort(ayk, kind="stable"); bas = np.searchsorted(ayk[srt], np.arange(na), "left")
    Zr = P.lnR.to_numpy() / (P.sg.to_numpy() * math.sqrt(GH_AYAR["ufuk"])); zk = CV.CV_AYAR["Z_kirp"]
    taban = np.clip(Zr, -zk, zk)
    off = 2 * zk + 10.0; Wd = 4 * off
    sen = {"S0": 0.0}
    for d in KA["d"]:
        sen[f"{KA['bicim']}|{d:+.2f}"] = d
    out: Dict[str, Any] = {"hedef_toplam": int(hedef.sum()), "kirpilmis_toplam": int(kh.sum()), "ay": int(na), "havuz": int(len(P)), "sen": {}}
    for sad, d in sen.items():
        T = KA["S0"] if sad == "S0" else KA["S"]
        SO = np.clip(Zr + d / (P.sg.to_numpy() * math.sqrt(GH_AYAR["ufuk"])), -zk, zk) if d else taban
        gec = 0; ort = []
        for _ in range(T):
            r = rng.random(len(P)); o = np.lexsort((r, ayk)); pos = np.arange(len(P)) - bas[ayk[o]]
            sec = o[pos < kh[ayk[o]]]
            kal = np.ones(len(P), bool); kal[sec] = False
            hs = ayk[sec]
            kk = np.sort(ayk[kal] * Wd + off + taban[kal]); ke = hs * Wd + off + SO[sec]
            lo = np.searchsorted(kk, hs * Wd, "left")
            l_ = np.searchsorted(kk, ke, "left") - lo; e_ = np.searchsorted(kk, ke, "right") - lo - l_
            cnr = (m - np.bincount(hs, minlength=na))[hs]
            dd = (l_ + 0.5 * e_) / cnr - 0.5
            ok, mu = CV._kural_hizli(dd, hs, dk[sec], na)
            gec += int(ok); ort.append(mu)
        out["sen"][sad] = {"T": T, "yakalama": gec / T, "ort_fark": float(np.nanmean(ort))}
        ghlog.info("kalibre %s: yakalama %.3f, ort fark %+.4f (T %d)", sad, gec / T, np.nanmean(ort), T)
    out["yanlis_alarm"] = out["sen"]["S0"]["yakalama"]
    out["anlamli_etki"] = out["sen"][f"{KA['bicim']}|{KA['etki_d']:+.2f}"]["ort_fark"]
    out["DUR"] = bool(out["yanlis_alarm"] > GH_AYAR["fa_esik"])
    return out


# ================================================================ 7) E (soba + rüzgâr; mevcut satırlardan; kör değil)
def gh_E_satir() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    import bt_ileri as BI
    S = pd.read_pickle(GH_YOL["bi_satir"]); K = pd.read_pickle(GH_YOL["bi_kontrol"])
    ev = S[(S.alan == "B") & (S.ruzgar == "VAR")][["sembol", "t", "t_tarih", "ay", "ceyrek", "hucre"]].reset_index(drop=True)
    es = K[(K.N == 1) & (K.ruzgar == "VAR")][["sembol", "u", "tarih", "ay", "ceyrek"]].rename(columns={"u": "t", "tarih": "t_tarih"}).reset_index(drop=True)
    es["hucre"] = _hucre(es.t_tarih)
    Vb = BI.bi_veri()
    for X in (ev, es):
        for sem, g in X.groupby("sembol"):
            d = Vb[sem]
            if (d.index[g.t.to_numpy(int)] != pd.DatetimeIndex(g.t_tarih)).any():
                raise GHHata(f"E: {sem} bar indeksi tarihle tutmuyor")
    return ev, es, Vb


# ================================================================ 8) ÖZ DENETİM (ayrı kod; ham fiyattan)
def _ham_seri(raw: Dict[str, Any], s: str) -> pd.DataFrame:
    d = raw[s].copy()
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    ix = pd.DatetimeIndex(d.index); d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize()
    d = d[~d.index.duplicated(keep="last")].sort_index()
    d = d[d.index <= pd.Timestamp(GH_AYAR["kesik"])]
    rows = []
    for tt, r in d.iterrows():
        o, h, l, c, v = (float(r[k]) for k in ("Open", "High", "Low", "Close", "Volume"))
        if all(math.isfinite(x) for x in (o, h, l, c, v)) and h > l and v > 0 and c > 0 and o > 0 and l > 0:
            rows.append((tt, min(max(o, l), h), h, l, c))
    return pd.DataFrame(rows, columns=["tarih", "O", "H", "L", "C"]).set_index("tarih")


def _el_gen(C: List[float], k: int) -> float:
    w = C[k - 19:k + 1]; mu = sum(w) / 20.0
    return 4.0 * math.sqrt(sum((x - mu) ** 2 for x in w) / 20.0) / mu


def _el_kir_ham(C: List[float], j: int) -> bool:
    return j >= 20 and C[j] > max(C[j - 20:j])


def gh_oz(sat: pd.DataFrame, R: Dict[str, Any], J: Dict[str, Any]) -> Dict[str, Any]:
    import D9_YENIDEN as D9
    A1 = sat[sat.rol == "A1_olay"].reset_index(drop=True)
    rng = np.random.default_rng(GH_AYAR["oz_tohum"]); sec = rng.choice(len(A1), size=min(GH_AYAR["oz_n"], len(A1)), replace=False)
    rawV = pd.read_pickle(GH_YOL["ham_V"]); rawV = rawV["veri"] if isinstance(rawV, dict) and "veri" in rawV else rawV
    rawK = pd.read_pickle(GH_YOL["ham_k34"])
    Vd = R["Vd"]; evb = Vd.get("evren_bas", {}); es_all = sat[sat.rol == "A1_es"]
    out = []
    for i in sec:
        r = A1.loc[i]; s = str(r.sembol); kay = Vd["kaynak"][s]
        d = _ham_seri(rawV if kay.startswith("V_") else rawK, s)
        C = list(d.C); tt = pd.Timestamp(r.tarih); t = list(d.index).index(tt)
        w = sorted(x for x in (_el_gen(C, k) if k >= 19 else float("nan") for k in range(t - 120, t)) if math.isfinite(x))
        pos = 0.2 * (len(w) - 1); lo_ = int(math.floor(pos)); q = w[lo_] + (w[min(lo_ + 1, len(w) - 1)] - w[lo_]) * (pos - lo_)
        g1 = _el_gen(C, t - 1); dar = bool(len(w) >= 100 and g1 <= q)
        kir = _el_kir_ham(C, t) and not any(_el_kir_ham(C, j) for j in range(t - 10, t))
        E = float(d.O.iloc[t + 1])
        lr = [math.log(C[j] / C[j - 1]) for j in range(t - 59, t + 1)]; mu = sum(lr) / 60.0
        sg = math.sqrt(sum((x - mu) ** 2 for x in lr) / 60.0)
        Z = max(-4.0, min(4.0, math.log(C[t + 15] / E) / (sg * math.sqrt(15))))
        # geleceğe bakma: seri t'de kesilince daralma / kırılım / sg aynı
        Ck = C[:t + 1]
        sg_k = math.sqrt(sum((x - mu) ** 2 for x in [math.log(Ck[j] / Ck[j - 1]) for j in range(t - 59, t + 1)]) / 60.0)
        ez = es_all[es_all.ay == r.ay].M2.to_numpy()
        kucuk = sum(1 for z in ez if z < Z - 1e-12); esit = sum(1 for z in ez if abs(z - Z) <= 1e-12)
        sira = (kucuk + 0.5 * esit) / len(ez)
        veri = {k: v for k, v in Vd["V"].items() if (k not in evb) or (pd.Timestamp(evb[k]) <= tt)}
        rr = D9.d9_ruzgar_ref(veri, R["sek"], tt, D9.D9_PARAM)
        bay = "BİLİNMİYOR"
        if s in rr.index and np.isfinite(rr.loc[s, "ruz"]):
            bay = "VAR" if bool(rr.loc[s, "ruzgar"]) else "YOK"
        o = {"panel": int(i), "q20": [q, float(r.q20)], "dar": dar, "kir": kir, "ruzgar": bay, "E": [E, float(r.E)], "sg": [sg, float(r.sg), sg_k],
             "M2": [Z, float(r.M2)], "sira": [sira, float(r.sira)]}
        o["esit"] = bool(abs(q - r.q20) < 1e-9 * abs(q) and dar and kir and bay == "VAR" and abs(E - r.E) < 1e-9 * E and abs(sg - r.sg) < 1e-12
                         and abs(sg_k - sg) < 1e-15 and abs(Z - r.M2) < 1e-9 and abs(sira - r.sira) < 1e-12)
        out.append(o)
    # iki A1 hücresi satır dosyasından bağımsız kod (döngülü sıra)
    hc = []
    huc_json = {h["hucre"]: h for h in J["A1"]["M2r"]["hucre"]}
    es_g = {a: np.sort(g.M2.to_numpy()) for a, g in es_all.groupby("ay")}
    for h in ("2023-24", "2025-26"):
        g = A1[A1.hucre == h]; vals = []
        for z, a in zip(g.M2.to_numpy(), g.ay.to_numpy()):
            e = es_g[a]; vals.append((np.searchsorted(e, z, "left") + 0.5 * (np.searchsorted(e, z, "right") - np.searchsorted(e, z, "left"))) / len(e) - 0.5)
        f = float(np.mean(vals)) if vals else float("nan")
        hc.append({"hucre": h, "n": int(len(g)), "fark_yeniden": f, "fark_json": huc_json[h]["fark"], "esit": bool(abs(f - huc_json[h]["fark"]) < 1e-12)})
    # sayım ile tutarlılık: sonuçlu satır dosyasındaki A1 olay sayısı = json
    return {"olay": out, "tum_olay_esit": bool(all(o["esit"] for o in out)), "hucre": hc, "tum_hucre_esit": bool(all(h["esit"] for h in hc))}


# ================================================================ 9) KOŞU
def gh_kapi() -> Dict[str, Any]:
    import IZ_KARNE as IK
    G = IK.ik_kontrol_kapisi(GH_YOL["onkayit"])
    return {"gecti": G["gecti"], "n": G["n"], "onkayit_sha": gh_sha(GH_YOL["onkayit"])}


def gh_kos(sahte: bool = False) -> Dict[str, Any]:
    t0 = time.time()
    kapi = gh_kapi()
    jyol = os.path.join(GH_YOL["sahte"], "guclu_olcum.json") if sahte else GH_YOL["olcum"]
    ryol = os.path.join(GH_YOL["sahte"], "GUCLU_RAPOR.md") if sahte else GH_YOL["rapor"]
    kok = os.path.join(GH_YOL["sahte"], "ham") if sahte else GH_YOL["ham"]
    if not sahte and os.path.exists(GH_YOL["olcum"]):
        raise GHHata("guclu_olcum.json zaten var (ikinci koşu DURUR)")
    say = json.load(open(GH_YOL["sayim"], encoding="utf-8"))
    if say.get("DUR"):
        raise GHHata(f"DUR: Y1 ∩ VAR ölçülebilir olay {say.get('A1_olculebilir')} < {GH_AYAR['dur_n']} (ölçülmez)")
    V, R = gh_veri(); X = gh_tara(); H = gh_havuzlar(X)
    if int(X.olay.sum()) != say["olay"]["tekil_olay"]:
        raise GHHata("tarama sayımla tutmuyor (olay sayısı)")
    roller = {"olay_VAR": H["olay_VAR"], "olay_YOK": H["olay_YOK"], "es_A1": H["es_A1"], "es_A2": H["es_A2"], "B_olay": H["B_olay"],
              "B_es": H["B_es"], "es_C": H["es_C"]}
    tek = np.unique(np.concatenate(list(roller.values())))
    Zs = gh_sonuc(V, X.iloc[tek][["sembol", "t", "tarih", "ay", "hucre", "dar", "q20", "gy", "kir", "y1", "ruz_kod"]])
    Zs.index = tek
    E_ev, E_es, Vb = gh_E_satir()
    E_all = gh_sonuc(Vb, pd.concat([E_ev.assign(_k=0), E_es.assign(_k=1)], ignore_index=True))
    if sahte:                                                                # sonuç sütunları birlikte karıştırılır
        rng = np.random.default_rng(GH_AYAR["sahte_tohum"])
        Zs[_SONUC_SUT] = Zs[_SONUC_SUT].to_numpy()[rng.permutation(len(Zs))]
        E_all[_SONUC_SUT] = E_all[_SONUC_SUT].to_numpy()[rng.permutation(len(E_all))]
    D = {k: Zs.loc[v].reset_index(drop=True) for k, v in roller.items()}
    # --- kalibrasyon (A1 eş havuzu) ve yanlış alarm denetimi
    KA = dict(GH_AYAR["kal"]);
    if sahte:
        KA.update(GH_AYAR["kal_sahte"])
    kal = gh_kalibre(D["es_A1"], D["olay_VAR"].groupby("ay").size(), KA)
    J: Dict[str, Any] = {"surum": GH_SURUM, "sahte": sahte, "ayar": GH_AYAR, "kapi": kapi, "git": gh_git(), "kod_sha": gh_sha(GH_YOL["kod"]),
                         "sayim_sha": gh_sha(GH_YOL["sayim"]), "kalibrasyon": kal, "baslangic": time.strftime("%Y-%m-%d %H:%M:%S")}
    if kal["DUR"]:
        J["DUR"] = f"S0 yanlış alarm {kal['yanlis_alarm']:.3f} > {GH_AYAR['fa_esik']}: ölçüm DURDU, sonuç okunmadı"
        _jyaz(jyol, J); gh_rapor(jyol, ryol)
        raise GHHata(J["DUR"])
    etki = kal["anlamli_etki"]
    JA1, MA1 = gh_karsila(D["olay_VAR"], D["es_A1"], etki, karar=True)
    JA2, MA2 = gh_karsila(D["olay_VAR"], D["es_A2"], etki)
    JB, MB = gh_karsila(D["B_olay"], D["B_es"], etki)
    JC, MC = gh_karsila(D["olay_YOK"], D["es_C"], etki)
    JD = gh_fark_fark(MA1, MC)
    E_ev2 = E_all[E_all._k == 0].drop(columns="_k"); E_es2 = E_all[E_all._k == 1].drop(columns="_k")
    JE, ME = gh_karsila(E_ev2, E_es2, etki, anah="ceyrek")
    J.update({"A1": JA1, "A2": JA2, "B": JB, "C": JC, "D": JD, "E": JE, "karar": JA1["M2r"]["etiket"],
              "E_not": "soba (BT-2 N = 1) rüzgâr VAR olayları bt_ileri_satir B kolu; eş bt_ileri_kontrol N = 1 rüzgâr VAR, aynı takvim çeyreği; "
                       "fiyat kasa_acilis/tam/V_ABD.pkl (bt_ileri.bi_veri); bu veri eski cetvelle görüldü (kör değil)"})
    sat = pd.concat([MA1.assign(rol="A1_olay"), D["es_A1"].assign(rol="A1_es"), MA2.assign(rol="A2_olay"), D["es_A2"].assign(rol="A2_es"),
                     MB.assign(rol="B_olay"), D["B_es"].assign(rol="B_es"), MC.assign(rol="C_olay"), D["es_C"].assign(rol="C_es"),
                     ME.assign(rol="E_olay"), E_es2.assign(rol="E_es")], ignore_index=True)
    sat["sembol"] = sat.sembol.astype(str)
    _pkl_yaz(gh_hy("satir", kok), sat)
    J["satir_sha"] = gh_sha(gh_hy("satir", kok))
    try:
        J["oz"] = gh_oz(sat, R, J)
    except Exception as ex:                                                  # öz denetim hatası rapora yazılır; koşu sonucu korunur
        ghlog.error("öz denetim hatası: %s: %s", type(ex).__name__, ex)
        J["oz"] = {"hata": f"{type(ex).__name__}: {ex}"}
    J["bitis"] = time.strftime("%Y-%m-%d %H:%M:%S"); J["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(jyol, J); gh_rapor(jyol, ryol)
    return J


# ================================================================ 10) RAPOR
def _s(x: Any, k: int = 3) -> str:
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{k}f}".replace(".", ",")


def _n1(x: Any) -> str:
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.1f}".replace(".", ",")


def _yz(x: Any) -> str:
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"%{100 * x:.1f}".replace(".", ",")


def _blok(ad: str, x: Dict[str, Any]) -> List[str]:
    K = x["M2r"]; b = K.get("birlesik", {})
    L = [f"### {ad}", "", f"Olay {x['n_tum']}, eşsiz (ayda < 10 eş) {x['esiz']}, ölçülen {x['n']}; eş sayısı ortancası {x.get('es_n_ortanca')}.", "",
         "| hücre | n | M2r farkı [%95 GA] | ortalama sıra (50 üzerinden) |", "|---|---|---|---|"]
    for h in K.get("hucre", []):
        L.append(f"| {h['hucre']} | {h['n']} | {_s(h['fark'])} [{_s(h['GA'][0])}; {_s(h['GA'][1])}] | {_n1(h.get('ort_sira_50'))} |")
    if b.get("n"):
        L.append(f"| BİRLEŞİK | {b['n']} | {_s(b.get('fark'))} [{_s(b.get('GA', [None, None])[0])}; {_s(b.get('GA', [None, None])[1])}] | "
                 f"{_n1(x.get('ort_sira_50'))} |")
    dz = K.get("donem_z")
    L += ["", f"Etiket: **{K['etiket']}**" + (f" (ters hücre: {K['ters_hucre']})" if K.get("ters_hucre") else "")
          + (f"; dönem farkı {dz['en_yuksek']} − {dz['en_dusuk']} = {_s(dz['fark'])}, z {_s(dz['z'], 2)}" if dz else ""), ""]
    if "R15" in x:
        r = x["R15"]
        L.append(f"Ham R15: olay ort {_yz(r['olay_ort'])}, ortanca {_yz(r['olay_ortanca'])}; ikiz (ay ortalaması) {_yz(r['ikiz_ort'])}; "
                 f"M2 (oynaklık birimli getiri) farkı {_s(x['M2']['fark'])} [{_s(x['M2']['GA'][0])}; {_s(x['M2']['GA'][1])}].")
        L.append("Mutlak paylar (15 mumda, olay / ikiz): " + "; ".join(
            f"{'+' if c.startswith('up') else '−'}%{c[2:]} {_yz(v['olay'])} / {_yz(v['ikiz'])}" for c, v in x["pay"].items()) + ".")
        L.append("")
    return L


def gh_rapor(jyol: Optional[str] = None, ryol: Optional[str] = None) -> str:
    jyol = jyol or GH_YOL["olcum"]
    if not os.path.exists(jyol):
        raise GHHata(f"ölçüm json'u yok: {jyol}")
    J = json.load(open(jyol, encoding="utf-8")); ryol = ryol or GH_YOL["rapor"]
    k = J["kalibrasyon"]
    L = ["# GÜÇLÜ HAVUZ — RAPOR" + (" (SAHTE KOŞU: sonuç sütunları karıştırılmış; anlamsız)" if J.get("sahte") else ""), "",
         f"Sürüm {J['surum']}; kod sha {str(J.get('kod_sha'))[:12]}; ön kayıt sha {str(J['kapi'].get('onkayit_sha'))[:12]}; "
         f"satır dosyası sha {str(J.get('satir_sha'))[:12]}; koşu {J.get('baslangic')} .. {J.get('bitis')}.", "",
         "## Kalibrasyon (A1 eş havuzundan sahte olaylar; ölçümden önce)", "",
         f"Havuz {k['havuz']} bar, {k['ay']} ay; sahte olay {k['kirpilmis_toplam']} (gerçek A1 sayısı {k['hedef_toplam']}, ayda en az 10 eş kalacak biçimde kırpılmış).", "",
         "| senaryo | benzetim | kural geçti payı | ortalama M2r farkı |", "|---|---|---|---|"]
    for s, v in k["sen"].items():
        L.append(f"| {s} | {v['T']} | {_yz(v['yakalama'])} | {_s(v['ort_fark'])} |")
    L += ["", f"Yanlış alarm (S0) {_yz(k['yanlis_alarm'])} (eşik %5); ANLAMLI ETKİ (+%5 DÜZGÜN ortalama fark) = {_s(k['anlamli_etki'])}.", ""]
    if J.get("DUR"):
        L += [f"**DUR**: {J['DUR']}", ""]
    else:
        L += ["## Sonuç", "", f"**A1 kararı: {J['karar']}**", ""]
        L += _blok("A1 (KARAR): Y1 ∩ rüzgâr VAR — eş: rüzgâr VAR, yapı yok, aynı ay", J["A1"])
        L += _blok("A2 (bilgi): Y1 ∩ VAR — eş: rüzgâr VAR, kırılım var, daralma yok (gen[t-1] > 120 barlık 20. yüzdelik)", J["A2"])
        L += _blok("B (bilgi): rüzgâr VAR barlar — eş: rüzgâr YOK barlar", J["B"])
        L += _blok("C (bilgi): Y1 ∩ rüzgâr YOK — eş: rüzgâr YOK, yapı yok", J["C"])
        d = J["D"]
        L += ["### D (bilgi): etkileşim = A1 farkı − C farkı", "", f"{_s(d.get('fark'))} [{_s((d.get('GA') or [None, None])[0])}; "
              f"{_s((d.get('GA') or [None, None])[1])}] (ay kümeli ortak bootstrap).", ""]
        L += _blok("E (bilgi; kör değil): soba BT-2 N = 1 ∩ rüzgâr VAR — eş: soba kontrol barı N = 1, rüzgâr VAR, aynı çeyrek", J["E"])
        Z = J.get("oz", {})
        L += ["## Öz denetim", ""]
        if "hata" in Z:
            L.append(f"HATA: {Z['hata']}")
        else:
            for o in Z["olay"]:
                L.append(f"- olay {o['panel']}: q20 {o['q20'][0]:.6f} / {o['q20'][1]:.6f}; daralma {o['dar']}; kırılım {o['kir']}; rüzgâr {o['ruzgar']}; E {o['E'][0]:.4f} / "
                         f"{o['E'][1]:.4f}; sg {o['sg'][0]:.6f} / {o['sg'][1]:.6f} (t'de kesik {o['sg'][2]:.6f}); M2 {o['M2'][0]:.5f} / {o['M2'][1]:.5f}; "
                         f"sıra {o['sira'][0]:.5f} / {o['sira'][1]:.5f} -> {'eşit' if o['esit'] else 'EŞİT DEĞİL'}")
            L.append("- İki A1 hücresi satır dosyasından bağımsız kodla: " + "; ".join(
                f"{h['hucre']} n {h['n']} {_s(h['fark_yeniden'], 5)} / json {_s(h['fark_json'], 5)} ({'eşit' if h['esit'] else 'EŞİT DEĞİL'})" for h in Z["hucre"]))
    L += ["", "## KONTROL LİSTESİ", "", "GUCLU_ON_KAYIT.md tablosu (14 satır); IZ_KARNE.ik_kontrol_kapisi `kos` başında açıldı.", "",
          "## HATA", "", "(koşu sonrası notlar aşağıya eklenir)", ""]
    metin = "\n".join(L) + "\n"
    _myaz(ryol, metin)
    return metin


# ================================================================ ÇAKIŞMA KAPISI + GİRİŞ
def _cakisma_kontrol_gh(_once=_CK_ONCE_GH, _dosya="guclu_havuz.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_gh()


def _gh_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="guclu_havuz")
    ap.add_argument("komut", choices=["say", "levha", "kos_sahte", "kos", "rapor"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "say":
            J = gh_say()
            print(json.dumps({k: J[k] for k in ("evren", "olay", "es", "pay", "sektor_VAR", "DUR", "A1_olculebilir", "ruzgar_denetim")},
                             ensure_ascii=False, indent=1, default=_json_def))
        elif a.komut == "levha":
            print(gh_levha())
        elif a.komut == "kos_sahte":
            J = gh_kos(sahte=True)
            print("SAHTE koşu bitti (sonuç basılmaz). Anahtarlar:", sorted(J), "| öz denetim:",
                  {k: v for k, v in J.get("oz", {}).items() if k.startswith("tum") or k == "hata"})
        elif a.komut == "kos":
            J = gh_kos(sahte=False)
            print(json.dumps({"karar": J.get("karar"), "oz": {k: v for k, v in J.get("oz", {}).items() if k.startswith("tum")}}, ensure_ascii=False))
        elif a.komut == "rapor":
            gh_rapor()
    except (GHHata, RuntimeError, AssertionError) as ex:
        ghlog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_gh_ana())
