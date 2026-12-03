"""BK_ORTAK — 'Büyük kazanan anatomisi' (BK) ortak altyapısı (3 Aralık 2026). Ön kayıt: arastirma_cikti/buyuk_kazanan/BK_ON_KAYIT.md.

Bütün özellik ailesi ajanları (F1-F10) YALNIZ bu dosyanın veri paketini ve değerlendirme fonksiyonunu kullanır; sayılar karşılaştırılabilir olsun.

Paket (repo DIŞI, BK_KOK = /root/.kasa/ham/bk):
  kesif/  KEŞİF paketi: her şey 2025-03-31'de kesik. Fiyat matrisleri (O, H, L, C, V; float32 .npy; tarih x sembol; temiz bar, geçersiz bar
          NaN), rüzgâr paneli (ruz, sepet, ruzgar, piy; kesik veriden hesaplı), olaylar (rüzgâr keşif olayları + kontrol örneklemi; sonuçlarla),
          sektör / evren tabloları, yan veriler (yalnız kamuya açıklık tarihi 'yayin' <= 2025-03-31 satırlar).
  muhur/  MÜHÜR: tam matrisler, tam yan veriler, bütün olaylar (keşif + ambargo + doğrulama) ve kontrol örneklemi. YALNIZ bk_muhur_ac() açar
          (BK_DOGRULAMA_ON_KAYIT.md git'te işlenmiş VE ortam BK_DOGRULAMA=1).
  gunluk/ degerlendirme.jsonl (her bk_degerlendir çağrısı bir satır; test sayısı buradan), gelecek.jsonl (gelecek testi sonuçları).
  ozellik/ F<k>.pkl (aile özellik sütunları).

Aile sözleşmesi: aile dosyası `ozellik(veri) -> DataFrame` (index olay_id, sütun = özellik adı) yazar; yalnız `veri` sözlüğünden okur;
olay satırında t_i (sinyal günü satırı) ve j (sembol sütunu) matris indeksidir. Sıra: bk_onliste_yaz -> ozellik -> bk_gelecek_testi ->
bk_degerlendir (gelecek testinden geçmemiş ya da değeri test edilen değerden farklı özellik değerlendirilemez).

Komutlar:
  python arastirma_cikti/buyuk_kazanan/bk_ortak.py kur     paket kurulumu (bir kez; var olanı ezmez; BK_YENIDEN=1 ile yeniden)
  python arastirma_cikti/buyuk_kazanan/bk_ortak.py say     sayım -> arastirma_cikti/buyuk_kazanan/bk_sayim.json (mühürde yalnız olay sayısı)
  python arastirma_cikti/buyuk_kazanan/bk_ortak.py sahte   sentetik sınama özeti -> bk_sahte.json
Ağ isteği yok; e-posta / anahtar yok. Colab'da kod değişirse çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BK = {k: id(v) for k, v in globals().items()}

import copy  # noqa: E402
import datetime as _dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KOK_BK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p_bk in (KOK_BK, os.path.join(KOK_BK, "arastirma_cikti", "kasa_acilis"), os.path.join(KOK_BK, "arastirma_cikti", "guclu_havuz")):
    if _p_bk not in sys.path:
        sys.path.insert(0, _p_bk)

bklog = logging.getLogger("col.bk_ortak")
if not bklog.handlers:
    _bk_h = logging.StreamHandler(sys.stderr)
    _bk_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_ortak: %(message)s", "%H:%M:%S"))
    bklog.addHandler(_bk_h)
    bklog.setLevel(logging.INFO)
    bklog.propagate = False

BK_SURUM = "BK_ORTAK v1.0 (2026-12-03): büyük kazanan anatomisi ortak altyapı (paket, değerlendirme, gelecek testi, mühür kapısı)"
_BK_KOK = os.environ.get("BK_KOK", "/root/.kasa/ham/bk")
_BK_CIKTI = os.path.dirname(os.path.abspath(__file__))

# ================================================================ AYAR (ön kayıt §3-§8; DEĞİŞMEZ — yollar ortam değişkeniyle)
BK_AYAR: Dict[str, Any] = {
    "surum": "1.0",
    "bolme": {"kesif_kesik": "2025-03-31", "kesif_giris_son": "2024-12-31", "ambargo": ["2025-01-01", "2025-03-31"],
              "dogrulama_bas": "2025-04-01", "kriz": "2026-08-31",
              "hucre": {"K1": [2016, 2022], "K2": [2023, 2024]}, "bolum_tarih": "giriş günü (t+1 açılışı)"},
    "etiket": {"BK": 0.50, "CBK": 1.00, "BKy": -1.0 / 3.0, "CBKy": -0.50, "r60": "rb_satir tanımı: giriş t+1 açılış; 60. işlem günü kapanışı"},
    "uc": {"yuksek": 0.80, "dusuk": 0.20, "ay_min": 10, "ay": "sinyal günü t'nin takvim ayı",
           "sira": "ay içi orta sıra yüzdeliği (rank_ortalama - 0,5) / n; ay içinde özelliği dolu olay < 10 ise ay dışarıda (bütün türlerde)"},
    "bootstrap": {"degerlendir": 1000, "kural": 5000, "tohum": 20261203, "kume": "sinyal günü ayı"},
    "oyn": {"pencere": 60, "kova": 3, "tanim": "sg60 = son 60 geçerli barın günlük ln getiri std (ddof 1; t kapanışı dahil; 61 kapanış)"},
    "kapi": {"S1_q": 0.10, "S2_p": 0.05},
    "kontrol": {"tohum": 1203, "cekim": 3, "tur_azami": 10,
                "tanim": "rüzgâr olayı başına 1 bar: aynı takvim ayı (t), sektörü bilinen (düzeltilmiş sözlük), rüzgâr bayrağı YOK (ruz sonlu, "
                         "ruzgar False), geçerli bar, evren_bas sonrası; giriş / havuz / r60 / eşli fark rüzgâr olaylarıyla AYNI fonksiyonla "
                         "(OC.oc_olay_hazirla tekil_gun=0 + OC.oc_esli); giriş bölümü ve hücresi olayınkiyle aynı; aynı bar iki kez seçilmez"},
    "gelecek": {"kesikler": ["2018-12-31", "2021-06-30", "2023-12-29"], "tol": 1e-9,
                "tanim": "|a - b| <= tol * max(1, |a|) ya da ikisi de NaN; kategorik eşitlik"},
    "onliste": {"azami": 25, "yon": ["yuksek", "dusuk", "iki"], "duzey": ["hisse", "sektor", "zaman"], "tur": ["surekli", "ikili", "kategorik"],
                "alan": ["ad", "formul", "yon", "duzey", "tur", "hipotez"]},
    "yol": {"kok": _BK_KOK, "kesif": os.path.join(_BK_KOK, "kesif"), "muhur": os.path.join(_BK_KOK, "muhur"),
            "gunluk": os.path.join(_BK_KOK, "gunluk"), "ozellik": os.path.join(_BK_KOK, "ozellik"),
            "cikti": _BK_CIKTI, "aile": os.path.join(_BK_CIKTI, "aile"),
            "onliste": os.environ.get("BK_ONLISTE", os.path.join(_BK_CIKTI, "onliste")),
            "onkayit": os.path.join(_BK_CIKTI, "BK_ON_KAYIT.md"),
            "dogrulama_onkayit": os.path.join(_BK_CIKTI, "BK_DOGRULAMA_ON_KAYIT.md"),
            "rb_satir": os.environ.get("BK_RB_SATIR", "/root/.kasa/ham/guclu/rb_satir.pkl"),
            "sektor_csv": os.environ.get("BK_SEKTOR", "/root/.kasa/ham/guclu/rb_sektor_abd_duzeltilmis.csv"),
            "veri": os.environ.get("OC_VERI", "/tmp/veri"), "veri2": os.environ.get("OC_VERI2", "/tmp/veri2"),
            "sec_temel": os.environ.get("BK_SEC_TEMEL", "/root/.kasa/ham/sec_temel/sec_temel_tam.pkl"),
            "k55": os.environ.get("BK_K55", "/tmp/k55"), "k36": os.environ.get("BK_K36", "/tmp/iv/k36/surucu.pkl")},
}
BK_SONUC_SUTUN = ["r60", "esli_r60", "sira", "fark", "BK", "CBK", "BKy", "CBKy"]
BK_MATRIS = ["O", "H", "L", "C", "V"]
BK_PANEL = ["ruz", "sepet", "ruzgar", "piy"]


class BKHata(RuntimeError):
    """Durdurucu hata: mühür kapısı / ön liste / gelecek testi / kesik aşımı / paket bozuk."""


_BK_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


# ================================================================ 0) YARDIMCILAR
def _bk_simdi() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _bk_sha_dosya(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bk_sha(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str, ensure_ascii=False).encode("utf-8")).hexdigest()


def bk_sembol(s: Any) -> str:
    """TEK sembol normu: büyük harf, boşluk yok, sektor_ABD.csv '.AM' soneki silinir (AAL.AM -> AAL). Fiyat evreni, olaylar, SEC ve Form 4
    tabloları zaten sonek taşımaz (envanter); '-' / '.' sınıf ayırıcıları (BRK-B) DEĞİŞTİRİLMEZ (evrende yok; eşleme yanlış birleştirmesin)."""
    return re.sub(r"\.AM$", "", str(s).upper().strip())


def bk_cik_harita(k55: Optional[str] = None) -> Dict[int, List[str]]:
    """CIK -> [sembol] (k55 sembol_cik.json: evren sembolü -> CIK; yoksa company_tickers.json bugünkü listesi)."""
    k55 = k55 or BK_AYAR["yol"]["k55"]
    out: Dict[int, List[str]] = {}
    yol = os.path.join(k55, "sembol_cik.json")
    if os.path.exists(yol):
        for s, c in json.load(open(yol, encoding="utf-8")).items():
            try:
                out.setdefault(int(c), []).append(bk_sembol(s))
            except (TypeError, ValueError):
                continue
    yol2 = os.path.join(k55, "company_tickers.json")
    if os.path.exists(yol2):
        for v in json.load(open(yol2, encoding="utf-8")).values():
            try:
                c = int(v["cik_str"]); s = bk_sembol(v["ticker"])
            except (KeyError, TypeError, ValueError):
                continue
            if c not in out:
                out[c] = [s]
    return out


def _bk_git(yol: str) -> Dict[str, Any]:
    """Dosyanın git durumu: son commit (yoksa None) ve çalışma ağacında değişmiş mi."""
    try:
        r = subprocess.run(["git", "-C", KOK_BK, "log", "-n1", "--format=%H %cI", "--", yol], capture_output=True, text=True, timeout=60)
        s = subprocess.run(["git", "-C", KOK_BK, "status", "--porcelain", "--", yol], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as ex:
        raise BKHata(f"git okunamadı: {ex}")
    c = r.stdout.strip().split()
    return {"commit": c[0] if c else None, "zaman": c[1] if len(c) > 1 else None, "degismis": bool(s.stdout.strip())}


def _bk_bolum(giris: pd.Series) -> np.ndarray:
    B = BK_AYAR["bolme"]; g = pd.DatetimeIndex(giris)
    out = np.full(len(g), "", dtype=object)
    out[g <= pd.Timestamp(B["kesif_giris_son"])] = "kesif"
    out[(g >= pd.Timestamp(B["ambargo"][0])) & (g <= pd.Timestamp(B["ambargo"][1]))] = "ambargo"
    out[g >= pd.Timestamp(B["dogrulama_bas"])] = "dogrulama"
    return out


def _bk_hucre(giris: pd.Series, bolum: np.ndarray) -> np.ndarray:
    y = pd.DatetimeIndex(giris).year.to_numpy(); out = np.full(len(y), "", dtype=object)
    for ad, (a, b) in BK_AYAR["bolme"]["hucre"].items():
        out[(bolum == "kesif") & (y >= a) & (y <= b)] = ad
    out[bolum == "ambargo"] = "AMB"
    m = bolum == "dogrulama"
    if m.any():
        out[m] = ["D" + str(v) for v in y[m]]
    return out


def bk_etiket(r60: Any) -> pd.DataFrame:
    """r60 -> BK / ÇBK / BKy / ÇBKy (0/1; r60 NaN -> NaN)."""
    r = pd.Series(r60, dtype=float); E = BK_AYAR["etiket"]
    out = pd.DataFrame({"BK": (r >= E["BK"]).astype(float), "CBK": (r >= E["CBK"]).astype(float),
                        "BKy": (r <= E["BKy"]).astype(float), "CBKy": (r <= E["CBKy"]).astype(float)}, index=r.index)
    out[r.isna()] = np.nan
    return out


def bk_sg60(C: np.ndarray, t_i: np.ndarray, j: np.ndarray, w: int = 60) -> np.ndarray:
    """Son w geçerli barın (t dahil; C NaN olmayan) günlük ln getiri std (ddof 1). 61 kapanış yoksa NaN."""
    out = np.full(len(t_i), np.nan)
    for k, (t, jj) in enumerate(zip(np.asarray(t_i, int), np.asarray(j, int))):
        c = np.asarray(C[max(0, t - 3 * w - 30):t + 1, jj], dtype=float)
        c = c[np.isfinite(c)]
        if len(c) < w + 1:
            c = np.asarray(C[:t + 1, jj], dtype=float); c = c[np.isfinite(c)]
            if len(c) < w + 1:
                continue
        c = c[-(w + 1):]
        out[k] = float(np.std(np.diff(np.log(c)), ddof=1))
    return out


def bk_r60_matris(O: np.ndarray, C: np.ndarray, g_i: np.ndarray, j: np.ndarray, ufuk: int = 60, ffill: int = 5) -> np.ndarray:
    """Bağımsız r60: C(g+ufuk-1; en çok ffill satır önceki son geçerli kapanış) / O(g) - 1 (OC.oc_panel R tanımı, matristen)."""
    out = np.full(len(g_i), np.nan)
    for k, (g, jj) in enumerate(zip(np.asarray(g_i, int), np.asarray(j, int))):
        e = g + ufuk - 1
        if g < 0 or e >= C.shape[0]:
            continue
        o = float(O[g, jj]); seg = np.asarray(C[max(0, e - ffill):e + 1, jj], dtype=float)
        f = np.where(np.isfinite(seg))[0]
        if not np.isfinite(o) or o <= 0 or not len(f):
            continue
        out[k] = float(seg[f[-1]]) / o - 1
    return out


# ================================================================ 1) PAKET KURMA
def _bk_kontrol_orneklem(olay: pd.DataFrame, RP: Dict[str, Any], Cm: np.ndarray, evb: np.ndarray, tarih: pd.DatetimeIndex, S: List[str],
                         PN: Dict[str, Any], sek: Dict[str, str]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Kontrol örneklemi (BK_AYAR['kontrol']). olay: rüzgâr olayları (olay_id, tarih, bolum, hucre). Sonuç sütunları OC ile."""
    import ORTAK_CETVEL as OC
    K = BK_AYAR["kontrol"]; rng = np.random.default_rng(K["tohum"])
    E0 = copy.deepcopy(OC.OC_ESIK); E0["olay"]["tekil_gun"] = 0
    sekli = np.array([sek.get(bk_sembol(s)) is not None for s in S])
    with np.errstate(invalid="ignore"):
        uygun = np.isfinite(RP["ruz"]) & ~RP["ruzgar"].astype(bool) & np.isfinite(Cm) & sekli[None, :] & (np.arange(len(tarih))[:, None] >= evb[None, :])
    ay = tarih.to_period("M")
    ay_hucre: Dict[Any, Tuple[np.ndarray, np.ndarray]] = {}
    for a in pd.PeriodIndex(olay.tarih, freq="M").unique():
        rr = np.where(ay == a)[0]
        r_, c_ = np.nonzero(uygun[rr])
        ay_hucre[a] = (rr[r_], c_)
    bekleyen = list(range(len(olay))); secilen: Dict[int, Dict[str, Any]] = {}; kullanildi: set = set()
    oid = olay.olay_id.to_numpy(); oay = pd.PeriodIndex(olay.tarih, freq="M"); obol = olay.bolum.to_numpy(); ohuc = olay.hucre.to_numpy()
    say = {"tur": 0, "cekim": 0, "gecerli": 0, "aday_yok": 0}
    for tur in range(K["tur_azami"]):
        if not bekleyen:
            break
        say["tur"] = tur + 1; sat = []
        for i in bekleyen:
            rr, cc = ay_hucre.get(oay[i], (np.array([], int), np.array([], int)))
            if not len(rr):
                continue
            for k in rng.integers(0, len(rr), K["cekim"]):
                sat.append((i, S[int(cc[k])], tarih[int(rr[k])]))
        say["cekim"] += len(sat)
        if not sat:
            break
        D = pd.DataFrame(sat, columns=["i", "sembol", "tarih"]); D["pazar"] = "ABD"
        X, _ = OC.oc_olay_hazirla(D[["sembol", "tarih", "pazar"]].drop_duplicates(), PN, E0)
        if len(X):
            X = OC.oc_esli(PN, X, E0).drop(columns=["_esler"])
            X["bolum"] = _bk_bolum(X.giris); X["hk"] = _bk_hucre(X.giris, X.bolum.to_numpy())
            X = X[np.isfinite(X.r60) & np.isfinite(X.fark)]
            M = D.merge(X, on=["sembol", "tarih"], how="inner", suffixes=("", "_x"))
        else:
            M = pd.DataFrame(columns=["i"])
        for r in M.itertuples(index=False):
            i = int(r.i)
            if i in secilen or (r.sembol, r.tarih) in kullanildi:
                continue
            if r.bolum != obol[i] or r.hk != ohuc[i]:
                continue
            secilen[i] = {"eslesen": oid[i], "sembol": r.sembol, "tarih": r.tarih, "giris": r.giris, "d": int(r.d), "j_oc": int(r.j),
                          "es_hucre": int(r.hucre), "r60": float(r.r60), "esli_r60": float(r.esli_r60), "sira": float(r.sira),
                          "fark": float(r.fark), "n_es": int(r.n_es), "bolum": r.bolum, "hucre": r.hk}
            kullanildi.add((r.sembol, r.tarih))
        bekleyen = [i for i in bekleyen if i not in secilen]
    say["gecerli"] = len(secilen); say["eksik"] = len(bekleyen)
    Kt = pd.DataFrame([secilen[i] for i in sorted(secilen)])
    return Kt, say


def bk_paket_kur(yeniden: Optional[bool] = None) -> Dict[str, Any]:
    """KEŞİF ve MÜHÜR paketlerini kurar. Var olan paketi ezmez (BK_YENIDEN=1 ya da yeniden=True). Mühür sonuçları ÖZETLENMEZ, basılmaz."""
    import ORTAK_CETVEL as OC
    import D9_YENIDEN as D9
    import ruzgar_bilinmiyor as RB
    t0 = time.time(); warnings.filterwarnings("ignore", category=RuntimeWarning)
    Y = BK_AYAR["yol"]; B = BK_AYAR["bolme"]; kes = pd.Timestamp(B["kesif_kesik"])
    yeniden = (os.environ.get("BK_YENIDEN") == "1") if yeniden is None else yeniden
    for d in ("kesif", "muhur"):
        if os.path.exists(os.path.join(Y[d], "manifest.json")) and not yeniden:
            raise BKHata(f"paket zaten var: {Y[d]} (yeniden kurmak için BK_YENIDEN=1)")
        os.makedirs(os.path.join(Y[d], "yan"), exist_ok=True)
    for d in ("gunluk", "ozellik"):
        os.makedirs(Y[d], exist_ok=True)
    # --- fiyat (ruzgar_bilinmiyor / sr_avr ile aynı evren: OC.oc_veri ABD, /tmp/veri)
    Vd = OC.oc_veri("ABD", klasor=Y["veri"], veri2=Y["veri2"]); V = Vd["V"]; S = sorted(V)
    tarih = pd.DatetimeIndex(sorted(set().union(*[V[s].index for s in S])))
    bklog.info("evren %d hisse, %d gün (%s .. %s)", len(S), len(tarih), tarih[0].date(), tarih[-1].date())
    kol = {"O": "Open", "H": "High", "L": "Low", "C": "Close", "V": "Volume"}
    Mt = {k: pd.DataFrame({s: V[s][c] for s in S}).reindex(tarih).to_numpy(np.float32) for k, c in kol.items()}
    evb = np.array([tarih.searchsorted(Vd["evren_bas"][s]) if s in Vd["evren_bas"] else 0 for s in S])
    kesif_n = int(tarih.searchsorted(kes, side="right"))
    # --- sektör (düzeltilmiş; rb_E(True) ile aynı sözlük)
    Ef = RB.rb_E(True, Y["sektor_csv"]); sek = D9.d9_sektor("ABD", Ef)
    T = pd.read_csv(Y["sektor_csv"]); T["sembol"] = T.sembol.map(bk_sembol); T = T.drop_duplicates("sembol")
    T = T[T.sembol.isin(set(S))][["sembol", "sektor", "endustri"]].reset_index(drop=True)
    # --- rüzgâr paneli: tam veri (mühür) ve kesik veri (keşif); kesik satırlarda eşitlik = nedensellik denetimi
    RPf = D9.d9_ruzgar_panel(Vd, sek, D9.D9_PARAM)
    Vk = dict(Vd); Vk["V"] = {s: V[s][V[s].index <= kes] for s in S}
    RPk = D9.d9_ruzgar_panel(Vk, sek, D9.D9_PARAM)
    if list(RPk["sembol"]) != S or list(RPf["sembol"]) != S or not RPf["tarih"].equals(tarih) or not RPk["tarih"].equals(tarih[:kesif_n]):
        raise BKHata("rüzgâr paneli takvimi / sembolleri fiyat matrisiyle aynı değil")

    def _esit(a: np.ndarray, b: np.ndarray) -> int:
        a = np.asarray(a, float); b = np.asarray(b, float)
        return int((~((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= 1e-12))).sum())
    neden = {"ruz_fark": _esit(RPf["ruz"][:kesif_n], RPk["ruz"]), "sepet_fark": _esit(RPf["sepet"][:kesif_n], RPk["sepet"]),
             "ruzgar_fark": int((RPf["ruzgar"][:kesif_n] != RPk["ruzgar"]).sum()), "piy_fark": _esit(RPf["piy"][:kesif_n], RPk["piy"])}
    bklog.info("rüzgâr paneli nedensellik (tam vs kesik, <= %s): %s (%.0f sn)", kes.date(), neden, time.time() - t0)
    # --- olaylar (rb_satir, kosu ii)
    R = pd.read_pickle(Y["rb_satir"])
    R = R[(R.kosu == "ii") & (R.donem != "") & R.r60.notna() & R.fark.notna()].copy().reset_index(drop=True)
    kolj = {s: i for i, s in enumerate(S)}
    R["j_pk"] = R.sembol.map(kolj)
    if R.j_pk.isna().any():
        raise BKHata(f"olay sembolü evrende yok: {R[R.j_pk.isna()].sembol.unique()[:10]}")
    if not (R.j_pk.astype(int) == R.j).all():
        raise BKHata("olay sütun indeksi (rb j) paket sembol sırasıyla aynı değil")
    R["t_i"] = tarih.get_indexer(pd.DatetimeIndex(R.tarih)); R["g_i"] = tarih.get_indexer(pd.DatetimeIndex(R.giris))
    if (R.t_i < 0).any() or (R.g_i < 0).any() or not (R.g_i == R.d).all():
        raise BKHata("olay tarih / giriş takvimde yok ya da rb d ile aynı değil")
    R["bolum"] = _bk_bolum(R.giris); R["hucre_bk"] = _bk_hucre(R.giris, R.bolum.to_numpy())
    if (R.bolum == "").any() or (R.hucre_bk == "").any():
        raise BKHata("bölümsüz / hücresiz olay")
    ruz_bay = RPf["ruzgar"][R.t_i.to_numpy(), R.j.to_numpy()]
    R["olay_id"] = "R_" + R.sembol + "_" + pd.DatetimeIndex(R.tarih).strftime("%Y%m%d")
    if R.olay_id.duplicated().any():
        raise BKHata("olay_id tekil değil")
    Ol = pd.DataFrame({"olay_id": R.olay_id, "tur": "ruzgar", "bolum": R.bolum, "sembol": R.sembol, "j": R.j.astype(int),
                       "tarih": pd.DatetimeIndex(R.tarih), "t_i": R.t_i.astype(int), "giris": pd.DatetimeIndex(R.giris), "g_i": R.g_i.astype(int),
                       "hucre": R.hucre_bk, "donem_oc": R.donem, "es_hucre": R.hucre.astype(int), "eslesen": ""})
    # --- kontrol örneklemi
    PN = OC.oc_panel(Vd)
    if PN["sembol"] != S or not PN["tarih"].equals(tarih):
        raise BKHata("OC paneli sembol / takvim farklı")
    Kt, ksay = _bk_kontrol_orneklem(Ol.rename(columns={}), RPf, Mt["C"], evb, tarih, S, PN, sek)
    Kt["olay_id"] = "K_" + Kt.eslesen.str[2:]
    Kt["j"] = Kt.sembol.map(kolj).astype(int); Kt["t_i"] = tarih.get_indexer(pd.DatetimeIndex(Kt.tarih))
    Kt["g_i"] = tarih.get_indexer(pd.DatetimeIndex(Kt.giris))
    if not (Kt.g_i == Kt.d).all() or not (Kt.j == Kt.j_oc).all():
        raise BKHata("kontrol indeksleri OC paneliyle aynı değil")
    Kt["tur"] = "kontrol"; Kt["donem_oc"] = ""
    # --- ortak sütunlar
    sut = ["olay_id", "tur", "bolum", "sembol", "j", "tarih", "t_i", "giris", "g_i", "hucre", "donem_oc", "es_hucre", "eslesen"]
    A = pd.concat([Ol[sut].assign(r60=R.r60.to_numpy(), esli_r60=R.esli_r60.to_numpy(), sira=R.sira.to_numpy(), fark=R.fark.to_numpy()),
                   Kt[sut + ["r60", "esli_r60", "sira", "fark"]]], ignore_index=True)
    st = T.set_index("sembol")
    A["sektor"] = A.sembol.map(st.sektor); A["endustri"] = A.sembol.map(st.endustri)
    A["sg60"] = bk_sg60(Mt["C"], A.t_i.to_numpy(), A.j.to_numpy(), BK_AYAR["oyn"]["pencere"])
    Et = bk_etiket(A.r60.to_numpy()); Et.index = A.index
    A = pd.concat([A, Et], axis=1)
    A["cikis"] = tarih[np.minimum(A.g_i.to_numpy() + 59, len(tarih) - 1)]
    kesif = A[A.bolum == "kesif"].reset_index(drop=True)
    if (kesif.cikis > kes).any() or (kesif.giris > pd.Timestamp(B["kesif_giris_son"])).any():
        raise BKHata(f"keşif olayının ölçü penceresi kesiği aşıyor: {int((kesif.cikis > kes).sum())}")
    # --- yan veriler
    yan_tam = bk_yan_hazirla(set(S))
    # --- yaz
    man: Dict[str, Any] = {}
    for bol, n_sat, Rp, olay_df in (("kesif", kesif_n, RPk, kesif), ("muhur", len(tarih), RPf, A)):
        d = Y[bol]; dos: Dict[str, str] = {}
        for k in BK_MATRIS:
            np.save(os.path.join(d, f"{k}.npy"), np.ascontiguousarray(Mt[k][:n_sat]))
        np.save(os.path.join(d, "tarih.npy"), tarih[:n_sat].values.astype("datetime64[D]"))
        np.save(os.path.join(d, "sembol.npy"), np.array(S, dtype="U16"))
        np.save(os.path.join(d, "ruz.npy"), np.asarray(Rp["ruz"][:n_sat], np.float32))
        np.save(os.path.join(d, "sepet.npy"), np.asarray(Rp["sepet"][:n_sat], np.float32))
        np.save(os.path.join(d, "ruzgar.npy"), np.asarray(Rp["ruzgar"][:n_sat], bool))
        np.save(os.path.join(d, "piy.npy"), np.asarray(Rp["piy"][:n_sat], np.float64))
        olay_df.to_pickle(os.path.join(d, "olaylar.pkl"))
        T.to_pickle(os.path.join(d, "sektor.pkl"))
        pd.DataFrame({"sembol": S, "j": range(len(S)), "kaynak": [Vd["kaynak"].get(s, "") for s in S],
                      "evren_bas": [Vd["evren_bas"].get(s, pd.NaT) for s in S], "evren_bas_i": evb}).to_pickle(os.path.join(d, "evren.pkl"))
        yan_ozet = {}
        for ad, df in yan_tam.items():
            x = df[df.yayin <= kes].reset_index(drop=True) if bol == "kesif" else df
            x.to_pickle(os.path.join(d, "yan", f"{ad}.pkl"))
            yan_ozet[ad] = {"satir": int(len(x)), "yayin_min": str(x.yayin.min().date()) if len(x) else None,
                            "yayin_max": str(x.yayin.max().date()) if len(x) else None}
        for f in sorted(os.listdir(d)) + ["yan/" + g for g in sorted(os.listdir(os.path.join(d, "yan")))]:
            p = os.path.join(d, f)
            if os.path.isfile(p) and f != "manifest.json":
                dos[f] = _bk_sha_dosya(p)
        m = {"surum": BK_SURUM, "bolum": bol, "zaman_utc": _bk_simdi(), "kesik": str(tarih[n_sat - 1].date()), "satir": n_sat,
             "sembol": len(S), "olay": {f"{a}|{b}": int(v) for (a, b), v in olay_df.groupby(["tur", "bolum"]).size().items()},
             "yan": yan_ozet, "dosya_sha": dos, "ruzgar_nedensellik": neden, "kontrol_cekim": ksay,
             "olay_ruzgar_bayrak_var": int(ruz_bay.sum()), "olay_n": int(len(R)), "ayar_sha": bk_sha(BK_AYAR),
             "kaynak": {"rb_satir": Y["rb_satir"], "rb_satir_sha": _bk_sha_dosya(Y["rb_satir"]), "sektor_csv_sha": _bk_sha_dosya(Y["sektor_csv"]),
                        "V_ABD_sha": _bk_sha_dosya(os.path.join(Y["veri"], "V_ABD.pkl"))}}
        with open(os.path.join(d, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1, default=str)
        man[bol] = {"satir": n_sat, "olay": m["olay"]}
    bklog.info("paket kuruldu (%.0f sn): %s", time.time() - t0, json.dumps(man, ensure_ascii=False))
    return man


def bk_yan_hazirla(evren: set) -> Dict[str, pd.DataFrame]:
    """Yan veriler: her tabloya 'yayin' (kamuya açıklık günü) sütunu; geleceği taşıyan sütunlar atılır; yalnız evren sembolleri."""
    Y = BK_AYAR["yol"]; out: Dict[str, pd.DataFrame] = {}
    cik = bk_cik_harita()

    harita = pd.DataFrame([(c, s) for c, ss in cik.items() for s in ss], columns=["_cik", "sembol"])

    def cik_ac(df: pd.DataFrame, c: str) -> pd.DataFrame:
        """CIK -> sembol (bir CIK birden çok sembole açılabilir); eşlenemeyen satır düşer."""
        d = df.drop(columns=["sembol"], errors="ignore").assign(_cik=pd.to_numeric(df[c], errors="coerce"))
        d = d[d._cik.notna()].astype({"_cik": np.int64})
        return d.merge(harita, on="_cik", how="inner").drop(columns=["_cik"]).reset_index(drop=True)
    try:
        x = pd.read_pickle(Y["sec_temel"]); x["sembol"] = x.sembol.map(bk_sembol)
        x["yayin"] = pd.to_datetime(x.filed).dt.normalize(); out["sec_temel"] = x[x.sembol.isin(evren)].reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        bklog.warning("sec_temel atlandı: %s", ex)
    try:
        x = pd.read_pickle(os.path.join(Y["veri2"], "k31_fin.pkl")); x["sembol"] = x.sembol.map(bk_sembol)
        x["yayin"] = pd.to_datetime(x.filed).dt.normalize(); out["k31_fin"] = x[x.sembol.isin(evren)].reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k31_fin atlandı: %s", ex)
    try:
        x = pd.read_pickle(os.path.join(Y["veri2"], "k34_bildirim.pkl")).drop(columns=["son"], errors="ignore")   # 'son' = CIK'in son başvurusu (GELECEK)
        x = cik_ac(x, "cik"); x["yayin"] = pd.to_datetime(x.filed).dt.normalize()
        out["k34_bildirim"] = x[x.sembol.isin(evren)].reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k34_bildirim atlandı: %s", ex)
    try:
        x = pd.read_pickle(os.path.join(Y["veri2"], "k30_alim.pkl")); x["sembol"] = x.sembol.map(bk_sembol)
        x["yayin"] = pd.to_datetime(x.D).dt.normalize(); out["k30_alim"] = x[x.sembol.isin(evren)].reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k30_alim atlandı: %s", ex)
    try:
        x = pd.read_pickle(os.path.join(Y["veri2"], "k28_X_abd.pkl"))
        x = x.drop(columns=["ust", "alt", "analist_ust", "col_ust"], errors="ignore")   # çeyrek içi dilimler: çeyreğin SONRAKİ tepkilerini görür
        x["sembol"] = x.sembol.map(bk_sembol); x["yayin"] = pd.to_datetime(x.tepki_son).dt.normalize()
        out["k28_bilanco"] = x[x.sembol.isin(evren)].reset_index(drop=True)
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k28 atlandı: %s", ex)
    try:
        J = json.load(open(os.path.join(Y["k55"], "sec_ozet.json"), encoding="utf-8")); sat = []
        for c, v in J.items():
            f, d, it = v.get("form", []), v.get("date", []), v.get("items", [])
            if len(f) == len(d):
                sat.append(pd.DataFrame({"cik": int(c), "form": f, "tarih": d, "items": it if len(it) == len(f) else [""] * len(f)}))
        x = pd.concat(sat, ignore_index=True); x["yayin"] = pd.to_datetime(x.tarih, errors="coerce").dt.normalize()
        x = cik_ac(x.dropna(subset=["yayin"]).drop(columns=["tarih"]), "cik")
        x = x[x.sembol.isin(evren)].reset_index(drop=True)
        for c in ("form", "items", "sembol"):
            x[c] = x[c].astype("category")
        out["sec_bildirim"] = x
    except Exception as ex:  # noqa: BLE001
        bklog.warning("sec_bildirim (k55) atlandı: %s", ex)
    try:
        H = pd.read_pickle(os.path.join(Y["veri2"], "k40_saatlik.pkl")); sat = []
        for k, d in H.items():
            d = d.copy(); d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
            ix = pd.DatetimeIndex(d.index); ix = ix.tz_localize(None) if ix.tz is not None else ix   # yerel borsa saati
            sat.append(pd.DataFrame({"endeks": k, "zaman": ix, **{c: d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close") if c in d}}))
        x = pd.concat(sat, ignore_index=True); x["yayin"] = x.zaman.dt.normalize(); out["k40_saatlik"] = x
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k40 atlandı: %s", ex)
    try:
        H = pd.read_pickle(Y["k36"]); sat = []
        for k, s in H.items():
            s = pd.Series(s).dropna(); ix = pd.DatetimeIndex(s.index); ix = ix.tz_localize(None) if ix.tz is not None else ix
            sat.append(pd.DataFrame({"seri": k, "tarih": ix.normalize(), "deger": s.to_numpy(float)}))
        x = pd.concat(sat, ignore_index=True); x["yayin"] = x.tarih; out["k36_surucu"] = x
    except Exception as ex:  # noqa: BLE001
        bklog.warning("k36 atlandı: %s", ex)
    for ad, x in out.items():
        if x.yayin.isna().any():
            out[ad] = x[x.yayin.notna()].reset_index(drop=True)
    return out


# ================================================================ 2) YÜKLEME
class _BKYan:
    """Yan veriler: ilk erişimde yüklenir; kesik verilmişse yayin <= kesik satırlar."""

    def __init__(self, dizin: str, adlar: Iterable[str], kesik: Optional[pd.Timestamp]):
        self._d = dizin; self._adlar = sorted(adlar); self._k = kesik; self._c: Dict[str, pd.DataFrame] = {}

    def keys(self) -> List[str]:
        return list(self._adlar)

    def __contains__(self, ad: str) -> bool:
        return ad in self._adlar

    def __iter__(self):
        return iter(self._adlar)

    def __getitem__(self, ad: str) -> pd.DataFrame:
        if ad not in self._adlar:
            raise KeyError(f"yan veri yok: {ad} (var: {self._adlar})")
        if ad not in self._c:
            x = pd.read_pickle(os.path.join(self._d, "yan", f"{ad}.pkl"))
            if self._k is not None:
                x = x[x.yayin <= self._k].reset_index(drop=True)
            self._c[ad] = x
        return self._c[ad]

    def __repr__(self) -> str:
        return f"_BKYan({self._adlar}, kesik={self._k})"


def _bk_yukle_dizin(dizin: str, bolum: str, kesik: Optional[str]) -> Dict[str, Any]:
    man_yol = os.path.join(dizin, "manifest.json")
    if not os.path.exists(man_yol):
        raise BKHata(f"paket yok: {dizin} (python arastirma_cikti/buyuk_kazanan/bk_ortak.py kur)")
    man = json.load(open(man_yol, encoding="utf-8"))
    tarih = pd.DatetimeIndex(np.load(os.path.join(dizin, "tarih.npy")))
    k = None
    if kesik is not None:
        k = pd.Timestamp(kesik).normalize()
        if k > tarih[-1]:
            raise BKHata(f"kesik {k.date()} paketin son gününden ({tarih[-1].date()}) sonra")
    n = int(tarih.searchsorted(k, side="right")) if k is not None else len(tarih)
    out: Dict[str, Any] = {"bolum": bolum, "kesik": str(k.date()) if k is not None else None, "tarih": tarih[:n],
                           "sembol": np.load(os.path.join(dizin, "sembol.npy")), "manifest": man, "ayar": copy.deepcopy(BK_AYAR)}
    out["kol"] = {s: i for i, s in enumerate(out["sembol"])}
    for a in BK_MATRIS + BK_PANEL:
        m = np.load(os.path.join(dizin, f"{a}.npy"), mmap_mode="r")
        out[a] = m[:n]
    Ol = pd.read_pickle(os.path.join(dizin, "olaylar.pkl")).set_index("olay_id")
    if k is not None:
        Ol = Ol[Ol.tarih <= k].copy()
        for c in BK_SONUC_SUTUN + ["cikis", "esli_r60"]:
            if c in Ol:
                Ol[c] = np.nan if c != "cikis" else pd.NaT
        Ol["g_i"] = -1
        Ol.loc[Ol.giris > k, "giris"] = pd.NaT
    out["olaylar"] = Ol
    out["sektor"] = pd.read_pickle(os.path.join(dizin, "sektor.pkl"))
    out["evren"] = pd.read_pickle(os.path.join(dizin, "evren.pkl"))
    out["yan"] = _BKYan(dizin, [f[:-4] for f in os.listdir(os.path.join(dizin, "yan")) if f.endswith(".pkl")], k)
    return out


def bk_veri_yukle(kesik: Optional[str] = None) -> Dict[str, Any]:
    """KEŞİF veri sözlüğü (mmap matrisler, olaylar sonuçlarla, rüzgâr paneli, yan veriler). kesik verilirse: bar tarihi <= kesik, yayin <= kesik,
    yalnız t <= kesik olaylar; sonuç sütunları NaN, g_i = -1 (gelecek testi için). MÜHÜR dizinini ASLA açmaz."""
    d = BK_AYAR["yol"]["kesif"]
    if os.path.realpath(d) == os.path.realpath(BK_AYAR["yol"]["muhur"]):
        raise BKHata("keşif yolu mühür dizinine işaret ediyor")
    return _bk_yukle_dizin(d, "kesif", kesik)


def bk_muhur_ac() -> Dict[str, Any]:
    """MÜHÜR verisi: yalnız (1) BK_DOGRULAMA_ON_KAYIT.md git'te işlenmiş ve değişmemiş VE (2) ortam BK_DOGRULAMA=1 ise."""
    yol = BK_AYAR["yol"]["dogrulama_onkayit"]
    if os.environ.get("BK_DOGRULAMA") != "1":
        raise BKHata("mühür kapalı: ortam değişkeni BK_DOGRULAMA=1 değil")
    if not os.path.exists(yol):
        raise BKHata(f"mühür kapalı: doğrulama ön kaydı yok ({yol})")
    g = _bk_git(yol)
    if not g["commit"]:
        raise BKHata("mühür kapalı: BK_DOGRULAMA_ON_KAYIT.md git'te işlenmemiş")
    if g["degismis"]:
        raise BKHata("mühür kapalı: BK_DOGRULAMA_ON_KAYIT.md commit'ten sonra değişmiş")
    bklog.warning("MÜHÜR AÇILDI (ön kayıt commit %s %s)", g["commit"][:10], g["zaman"])
    V = _bk_yukle_dizin(BK_AYAR["yol"]["muhur"], "muhur", None)
    V["muhur_kapi"] = g
    return V


# ================================================================ 3) ÖN LİSTE
def _bk_onliste_yol(aile: str) -> str:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", str(aile)):
        raise BKHata(f"aile adı geçersiz: {aile}")
    return os.path.join(BK_AYAR["yol"]["onliste"], f"{aile}_onliste.json")


def bk_onliste_yaz(aile: str, liste: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Aile ön listesi (en çok 25 özellik); bir kez yazılır, değiştirilemez. Kategorik özellikte 'siniflar' (test edilecek sınıflar) zorunlu."""
    O = BK_AYAR["onliste"]; yol = _bk_onliste_yol(aile)
    if os.path.exists(yol):
        raise BKHata(f"ön liste zaten yazılmış, değiştirilemez: {yol}")
    if not isinstance(liste, list) or not 1 <= len(liste) <= O["azami"]:
        raise BKHata(f"ön liste 1..{O['azami']} özellik olmalı (gelen {len(liste) if isinstance(liste, list) else type(liste)})")
    adlar = set()
    for o in liste:
        eks = [a for a in O["alan"] if not str(o.get(a, "")).strip()]
        if eks:
            raise BKHata(f"ön liste alanı eksik {eks}: {o.get('ad')}")
        if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", str(o["ad"])) or o["ad"] in adlar:
            raise BKHata(f"özellik adı geçersiz ya da tekrar: {o['ad']}")
        adlar.add(o["ad"])
        for a in ("yon", "duzey", "tur"):
            if o[a] not in O[a]:
                raise BKHata(f"{o['ad']}: {a}={o[a]} geçersiz ({O[a]})")
        if o["tur"] == "kategorik" and not o.get("siniflar"):
            raise BKHata(f"{o['ad']}: kategorik özellikte 'siniflar' listesi zorunlu")
    kayit = {"aile": aile, "zaman_utc": _bk_simdi(), "surum": BK_SURUM, "liste": liste}
    kayit["sha"] = bk_sha({"aile": aile, "liste": liste})
    if _BK_EPOSTA.search(json.dumps(kayit, ensure_ascii=False)):
        raise BKHata("ön listede e-posta biçimli parça var")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, "x", encoding="utf-8") as f:
        json.dump(kayit, f, ensure_ascii=False, indent=1)
    bklog.info("ön liste yazıldı: %s (%d özellik, sha %s)", yol, len(liste), kayit["sha"][:12])
    return kayit


def bk_onliste_oku(aile: str) -> Dict[str, Any]:
    yol = _bk_onliste_yol(aile)
    if not os.path.exists(yol):
        raise BKHata(f"ön liste yok: {yol}")
    k = json.load(open(yol, encoding="utf-8"))
    if bk_sha({"aile": k.get("aile"), "liste": k.get("liste")}) != k.get("sha") or k.get("aile") != aile:
        raise BKHata(f"ön liste sha tutmuyor (dosya değiştirilmiş): {yol}")
    k["dosya_sha"] = _bk_sha_dosya(yol)
    return k


# ================================================================ 4) GELECEK TESTİ
def bk_deger_sha(x: pd.Series) -> str:
    """Özellik değerinin parmak izi (dolu satırlar, index sırası; sayısal float64, öteki str)."""
    s = pd.Series(x).dropna().sort_index()
    h = hashlib.sha256("|".join(map(str, s.index)).encode("utf-8"))
    if pd.api.types.is_bool_dtype(s) or pd.api.types.is_numeric_dtype(s):
        h.update(np.ascontiguousarray(s.to_numpy(np.float64)).tobytes())
    else:
        h.update("|".join(map(str, s.to_numpy())).encode("utf-8"))
    return h.hexdigest()


def _bk_sutun_esit(a: pd.Series, b: pd.Series, tol: float) -> np.ndarray:
    if (pd.api.types.is_numeric_dtype(a) or pd.api.types.is_bool_dtype(a)) and (pd.api.types.is_numeric_dtype(b) or pd.api.types.is_bool_dtype(b)):
        x = a.to_numpy(np.float64); y = b.to_numpy(np.float64)
        with np.errstate(invalid="ignore"):
            return (np.isnan(x) & np.isnan(y)) | (np.abs(x - y) <= tol * np.maximum(1.0, np.abs(x))) | (x == y)
    return ((a.isna() & b.isna()) | (a.astype(object) == b.astype(object))).to_numpy()


def bk_gelecek_testi(ozellik_fonk: Callable[[Dict[str, Any]], pd.DataFrame], kesikler: Optional[List[str]] = None, aile: Optional[str] = None,
                     veri_tam: Optional[Dict[str, Any]] = None, gunluge: bool = True) -> Dict[str, Any]:
    """ozellik(bk_veri_yukle()) ile ozellik(bk_veri_yukle(kesik=D)) t <= D olaylarında karşılaştırılır. Fark (NaN eşitliği dahil) olan sütun
    'GELECEĞE BAKIYOR' diye reddedilir; kesikte hata veren fonksiyonun bütün sütunları reddedilir. Sonuç gelecek.jsonl'e (değer sha'sıyla)."""
    G = BK_AYAR["gelecek"]
    Vt = veri_tam if veri_tam is not None else bk_veri_yukle()
    if kesikler is None:   # varsayılan kesikler, o gün ya da öncesinde olay olan son güne çekilir (t+1 sızıntısı da görünsün)
        ot = pd.DatetimeIndex(Vt["olaylar"].tarih.unique()).sort_values()
        kesikler = [str(ot[ot <= pd.Timestamp(D)].max().date()) for D in G["kesikler"]]
    Ft = ozellik_fonk(Vt)
    if not isinstance(Ft, pd.DataFrame):
        raise BKHata("ozellik(veri) DataFrame döndürmedi")
    if Ft.index.duplicated().any():
        raise BKHata("özellik index'i (olay_id) tekil değil")
    yabanci = set(Ft.index) - set(Vt["olaylar"].index)
    if yabanci:
        raise BKHata(f"özellik index'inde olay_id olmayan satır: {list(yabanci)[:5]}")
    red: Dict[str, List[str]] = {}; ozet: Dict[str, Any] = {}
    for D in kesikler:
        Vk = bk_veri_yukle(kesik=D)
        ids = Vk["olaylar"].index
        try:
            Fk = ozellik_fonk(Vk)
        except Exception as ex:  # noqa: BLE001
            for c in Ft.columns:
                red.setdefault(str(c), []).append(f"{D}: kesikte hata ({type(ex).__name__}: {str(ex)[:120]})")
            continue
        for c in Ft.columns:
            if c not in Fk.columns:
                red.setdefault(str(c), []).append(f"{D}: kesikte sütun yok"); continue
            a = Ft[c].reindex(ids); b = Fk[c].reindex(ids)
            es = _bk_sutun_esit(a, b, G["tol"])
            if not es.all():
                red.setdefault(str(c), []).append(f"{D}: {int((~es).sum())} / {len(ids)} olayda fark")
        ozet[D] = {"olay": int(len(ids))}
    sonuc = {"zaman_utc": _bk_simdi(), "aile": aile, "kesikler": kesikler, "olay_kesik": ozet,
             "gecti": sorted(str(c) for c in Ft.columns if str(c) not in red), "red": {k: ["GELECEĞE BAKIYOR"] + v for k, v in red.items()},
             "deger_sha": {str(c): bk_deger_sha(Ft[c]) for c in Ft.columns if str(c) not in red}}
    if red:
        bklog.warning("GELECEĞE BAKIYOR: %s", sorted(red))
    if gunluge and aile:
        os.makedirs(BK_AYAR["yol"]["gunluk"], exist_ok=True)
        with open(os.path.join(BK_AYAR["yol"]["gunluk"], "gelecek.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(sonuc, ensure_ascii=False, default=str) + "\n")
    return sonuc


def _bk_gelecek_kaydi(aile: str, ad: str) -> Optional[Dict[str, Any]]:
    yol = os.path.join(BK_AYAR["yol"]["gunluk"], "gelecek.jsonl"); son = None
    if os.path.exists(yol):
        for sat in open(yol, encoding="utf-8"):
            try:
                k = json.loads(sat)
            except json.JSONDecodeError:
                continue
            if k.get("aile") == aile and ad in k.get("gecti", []) and k.get("deger_sha", {}).get(ad):
                son = k
    return son


# ================================================================ 5) DEĞERLENDİRME
def _bk_ay(t: pd.Series) -> np.ndarray:
    return pd.DatetimeIndex(t).to_period("M").astype(str).to_numpy()


def _bk_uc(x: pd.Series, ay: np.ndarray, yon: str, tur: str, sinif: Any = None) -> Tuple[np.ndarray, np.ndarray]:
    """Döner (gecerli, uc): gecerli = özellik dolu VE ayında dolu olay >= ay_min; uc = UÇ üyeliği (§5)."""
    U = BK_AYAR["uc"]; v = x.notna().to_numpy()
    say = pd.Series(v).groupby(ay).transform("sum").to_numpy()
    gec = v & (say >= U["ay_min"])
    uc = np.zeros(len(x), bool)
    if tur == "surekli":
        xs = pd.to_numeric(x, errors="coerce").where(gec)
        r = xs.groupby(ay).rank(method="average").to_numpy(); n = pd.Series(gec).groupby(ay).transform("sum").to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            sira = (r - 0.5) / n
        uc = (sira >= U["yuksek"]) if yon == "yuksek" else (sira <= U["dusuk"])
    elif tur == "ikili":
        b = pd.to_numeric(x.astype(float), errors="coerce").to_numpy() > 0.5
        uc = b if yon == "yuksek" else ~b
    elif tur == "kategorik":
        e = (x.astype(object) == sinif).to_numpy()
        uc = e if yon != "dusuk" else ~e
    else:
        raise BKHata(f"tür bilinmiyor: {tur}")
    return gec, (uc & gec)


def _bk_grup(O: pd.DataFrame, m: np.ndarray) -> Dict[str, Any]:
    x = O[m]; n = int(len(x))
    if not n:
        return {"n": 0, "P_BK": None, "P_CBK": None, "P_BKy": None, "P_CBKy": None, "ort_fark": None, "ortanca_r60": None}
    return {"n": n, "P_BK": float(x.BK.mean()), "P_CBK": float(x.CBK.mean()), "P_BKy": float(x.BKy.mean()), "P_CBKy": float(x.CBKy.mean()),
            "ort_fark": float(x.fark.mean()), "ortanca_r60": float(x.r60.median())}


def _bk_kat_net(a: np.ndarray, ay_: np.ndarray, n1: np.ndarray, b1: np.ndarray, y1: np.ndarray, n0: np.ndarray, b0: np.ndarray,
                y0: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Ağırlık matrisi a (B x ay) ile ay toplamlarından KAT ve NET."""
    N1, B1, Y1 = a @ n1, a @ b1, a @ y1; N0, B0, Y0 = a @ n0, a @ b0, a @ y0
    with np.errstate(invalid="ignore", divide="ignore"):
        p1, p0 = B1 / N1, B0 / N0
        kat = p1 / p0
        net = (p1 - Y1 / N1) - (p0 - Y0 / N0)
    return kat, net


def _bk_mh(O: pd.DataFrame, uc: np.ndarray, gec: np.ndarray) -> Optional[float]:
    """OYN-KAT: sg60 üçlükleri (geçerli olaylarda) içinde Mantel-Haenszel risk oranı."""
    x = O[gec].assign(uc=uc[gec]); x = x[np.isfinite(x.sg60)]
    if len(x) < 3 * BK_AYAR["oyn"]["kova"]:
        return None
    x["k"] = pd.qcut(x.sg60.rank(method="first"), BK_AYAR["oyn"]["kova"], labels=False)
    pay = payda = 0.0
    for _, g in x.groupby("k"):
        N = len(g); a = g.BK[g.uc].sum(); n1 = g.uc.sum(); c = g.BK[~g.uc].sum(); n0 = (~g.uc).sum()
        if N == 0 or n1 == 0 or n0 == 0:
            continue
        pay += a * n0 / N; payda += c * n1 / N
    return float(pay / payda) if payda > 0 else None


def _bk_boot(O: pd.DataFrame, uc: np.ndarray, gec: np.ndarray, B: int, rng: np.random.Generator) -> Dict[str, Any]:
    ay = O.ay.to_numpy()[gec]; u = uc[gec]; bk = O.BK.to_numpy()[gec]; by = O.BKy.to_numpy()[gec]
    ays, inv = np.unique(ay, return_inverse=True); M = len(ays)
    if M < 2 or u.sum() == 0 or (~u).sum() == 0:
        return {"se_lnKAT": None, "se_NET": None, "KAT95": [None, None], "NET95": [None, None], "ay": int(M)}
    f = lambda w: np.bincount(inv, weights=w, minlength=M).astype(float)  # noqa: E731
    n1, b1, y1 = f(u * 1.0), f(u * bk), f(u * by); n0, b0, y0 = f(~u * 1.0), f(~u * bk), f(~u * by)
    I = rng.integers(0, M, size=(B, M)); W = np.zeros((B, M))
    np.add.at(W, (np.repeat(np.arange(B), M), I.ravel()), 1.0)
    kat, net = _bk_kat_net(W, None, n1, b1, y1, n0, b0, y0)
    with np.errstate(divide="ignore", invalid="ignore"):
        lk = np.log(kat)
    lk = lk[np.isfinite(lk)]; nt = net[np.isfinite(net)]
    return {"se_lnKAT": float(np.std(lk, ddof=1)) if len(lk) > 10 else None, "se_NET": float(np.std(nt, ddof=1)) if len(nt) > 10 else None,
            "KAT95": [float(np.exp(np.quantile(lk, 0.025))), float(np.exp(np.quantile(lk, 0.975)))] if len(lk) > 10 else [None, None],
            "NET95": [float(np.quantile(nt, 0.025)), float(np.quantile(nt, 0.975))] if len(nt) > 10 else [None, None],
            "boot_gecerli": int(len(lk)), "ay": int(M)}


def _bk_phi_ust(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def _bk_alt_tablo(O: pd.DataFrame, x: pd.Series, yon: str, tur: str, sinif: Any, B: int, rng: np.random.Generator,
                  hucreler: Iterable[str] = ("K1", "K2")) -> Dict[str, Any]:
    O = O.copy(); O["ay"] = _bk_ay(O.tarih)
    gec, uc = _bk_uc(x.reindex(O.index), O.ay.to_numpy(), yon, tur, sinif)
    out: Dict[str, Any] = {"kapsama": float(x.reindex(O.index).notna().mean()) if len(O) else None, "gecerli": int(gec.sum()),
                           "uc_pay": float(uc.sum() / max(gec.sum(), 1))}
    hk = O.hucre.to_numpy()
    for ad, msk in [(h, hk == h) for h in hucreler] + [("birlesik", np.ones(len(O), bool))]:
        g1, g0 = _bk_grup(O, uc & msk), _bk_grup(O, gec & ~uc & msk)
        kat = (g1["P_BK"] / g0["P_BK"]) if g1["n"] and g0["n"] and g0["P_BK"] else None
        net = ((g1["P_BK"] - g1["P_BKy"]) - (g0["P_BK"] - g0["P_BKy"])) if g1["n"] and g0["n"] else None
        oyn = _bk_mh(O[msk], uc[msk], gec[msk]) if msk.any() else None
        bt = _bk_boot(O[msk], uc[msk], gec[msk], B, rng) if msk.any() else {}
        pk = pn = None
        if kat and kat > 0 and bt.get("se_lnKAT"):
            pk = _bk_phi_ust(math.log(kat) / bt["se_lnKAT"])
        if net is not None and bt.get("se_NET"):
            pn = _bk_phi_ust(net / bt["se_NET"])
        out[ad] = {"UC": g1, "DIS": g0, "KAT": kat, "NET": net, "OYN_KAT": oyn, "p_KAT": pk, "p_NET": pn, **{k: v for k, v in bt.items()}}
    return out


def bk_tablo(deger: pd.Series, olaylar: pd.DataFrame, yon: str, tur: str = "surekli", sinif: Any = None, B: Optional[int] = None,
             tohum: Optional[int] = None) -> Dict[str, Any]:
    """§5 standart tablo (saf fonksiyon; ön liste / günlük yok — bk_degerlendir ve sentetik sınama kullanır).
    olaylar: index olay_id; sütunlar tur ('ruzgar' | 'kontrol'), tarih, hucre, r60, fark, BK, CBK, BKy, CBKy, sg60."""
    if yon not in ("yuksek", "dusuk"):
        raise BKHata(f"bk_tablo tek yön alır: {yon}")
    B = B or BK_AYAR["bootstrap"]["degerlendir"]; rng = np.random.default_rng(BK_AYAR["bootstrap"]["tohum"] if tohum is None else tohum)
    x = pd.Series(deger)
    Or = olaylar[olaylar.tur == "ruzgar"]; Ok = olaylar[olaylar.tur == "kontrol"]
    T = _bk_alt_tablo(Or, x, yon, tur, sinif, B, rng)
    Tk = _bk_alt_tablo(Ok, x, yon, tur, sinif, B, rng, hucreler=()) if len(Ok) else {}
    b = T["birlesik"]
    S = {"S1_on": bool(b["KAT"] is not None and b["KAT"] > 1 and b["p_KAT"] is not None),
         "S2": bool(b["NET"] is not None and b["NET"] > 0 and b["p_NET"] is not None and b["p_NET"] <= BK_AYAR["kapi"]["S2_p"]),
         "S3": bool(all(T[h]["KAT"] is not None and T[h]["KAT"] > 1 and T[h]["NET"] is not None and T[h]["NET"] > 0 for h in ("K1", "K2"))),
         "S4": bool(b["OYN_KAT"] is not None and b["OYN_KAT"] > 1)}
    return {"yon": yon, "tur": tur, "sinif": sinif, "B": B, "ruzgar": T,
            "kontrol": {"KAT": Tk.get("birlesik", {}).get("KAT"), "NET": Tk.get("birlesik", {}).get("NET"),
                        "n_UC": Tk.get("birlesik", {}).get("UC", {}).get("n"), "kapsama": Tk.get("kapsama"),
                        "p_KAT": Tk.get("birlesik", {}).get("p_KAT"), "p_NET": Tk.get("birlesik", {}).get("p_NET")} if Tk else {},
            "S": S}


_BK_KAPI_GECTI = {"durum": False}


def _bk_kontrol_kapisi() -> None:
    if _BK_KAPI_GECTI["durum"]:
        return
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(BK_AYAR["yol"]["onkayit"])   # geçmezse RuntimeError: ölçüm başlamaz
    _BK_KAPI_GECTI["durum"] = True


def _bk_ozet(t: Dict[str, Any]) -> Dict[str, Any]:
    b = t["ruzgar"]["birlesik"]
    r = {"KAT": b["KAT"], "NET": b["NET"], "OYN_KAT": b["OYN_KAT"], "p_KAT": b["p_KAT"], "p_NET": b["p_NET"],
         "n_UC": b["UC"]["n"], "n_DIS": b["DIS"]["n"], "kapsama": t["ruzgar"]["kapsama"],
         "K1": {"KAT": t["ruzgar"]["K1"]["KAT"], "NET": t["ruzgar"]["K1"]["NET"]}, "K2": {"KAT": t["ruzgar"]["K2"]["KAT"], "NET": t["ruzgar"]["K2"]["NET"]},
         "kontrol": t["kontrol"], "S": t["S"]}
    return r


def bk_degerlendir(aile: str, ad: str, deger: pd.Series, veri: Optional[Dict[str, Any]] = None, _gelecek_zorunlu: bool = True) -> Dict[str, Any]:
    """§5 standart tablo; ad ön listede olmalı, değer gelecek testinden geçmiş değerle (sha) aynı olmalı. 'iki' yön -> iki test (iki satır),
    kategorik -> ön listedeki her sınıf ayrı test. Her test degerlendirme.jsonl'e bir satır. İlk çağrıda IZ_KARNE kontrol kapısı."""
    L = bk_onliste_oku(aile); oz = {o["ad"]: o for o in L["liste"]}
    if ad not in oz:
        raise BKHata(f"'{ad}' {aile} ön listesinde yok: değerlendirilemez")
    _bk_kontrol_kapisi()
    o = oz[ad]; deger = pd.Series(deger)
    gk = None
    if _gelecek_zorunlu:
        gk = _bk_gelecek_kaydi(aile, ad)
        if gk is None:
            raise BKHata(f"{aile}.{ad}: gelecek testinden geçmiş kayıt yok (önce bk_gelecek_testi(ozellik, aile='{aile}'))")
        if gk["deger_sha"][ad] != bk_deger_sha(deger):
            raise BKHata(f"{aile}.{ad}: değer, gelecek testinden geçen değerle aynı değil (sha)")
    V = veri if veri is not None else _bk_veri_onbellek()
    if V.get("bolum") != "kesif" or V.get("kesik") is not None:
        raise BKHata("bk_degerlendir yalnız kesiksiz KEŞİF verisiyle çalışır")
    yonler = ["yuksek", "dusuk"] if o["yon"] == "iki" else [o["yon"]]
    siniflar = o.get("siniflar") if o["tur"] == "kategorik" else [None]
    out = {"aile": aile, "ad": ad, "onliste": o, "testler": []}
    os.makedirs(BK_AYAR["yol"]["gunluk"], exist_ok=True)
    for y in yonler:
        for s in siniflar:
            t = bk_tablo(deger, V["olaylar"], y, o["tur"], s)
            t.update({"aile": aile, "ad": ad})
            out["testler"].append(t)
            sat = {"zaman_utc": _bk_simdi(), "aile": aile, "ad": ad, "yon": y, "sinif": s, "tur": o["tur"], "duzey": o["duzey"],
                   "onliste_sha": L["sha"], "onliste_dosya_sha": L["dosya_sha"], "deger_sha": bk_deger_sha(deger),
                   "gelecek_zaman": gk["zaman_utc"] if gk else None, "ayar_sha": bk_sha(BK_AYAR), "sonuc": _bk_ozet(t)}
            with open(os.path.join(BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(sat, ensure_ascii=False, default=str) + "\n")
    return out


_BK_ONBELLEK: Dict[str, Any] = {}


def _bk_veri_onbellek() -> Dict[str, Any]:
    if "V" not in _BK_ONBELLEK:
        _BK_ONBELLEK["V"] = bk_veri_yukle()
    return _BK_ONBELLEK["V"]


def bk_bh(p: Iterable[Any]) -> np.ndarray:
    """Benjamini-Hochberg q değerleri (NaN p -> NaN q; m = dolu p sayısı)."""
    p = np.asarray([np.nan if v is None else float(v) for v in p], float); q = np.full(len(p), np.nan)
    ok = np.isfinite(p); m = int(ok.sum())
    if not m:
        return q
    ps = p[ok]; o = np.argsort(ps); r = ps[o] * m / np.arange(1, m + 1)
    r = np.minimum.accumulate(r[::-1])[::-1]; r = np.minimum(r, 1.0)
    qq = np.empty(m); qq[o] = r; q[ok] = qq
    return q


def bk_kapilar(gunluk_yol: Optional[str] = None, aile_desen: str = r"^F([1-9]|1[0-9])$") -> pd.DataFrame:
    """Günlükten S1-S4 (§7): test anahtarı (aile, ad, yön, sınıf); tekrar değerlendirilen test SON kaydıyla sayılır ve 'tekrar' sütununda yazılır.
    S1: KAT > 1 ve BH q(p_KAT) <= 0,10 (bütün testler üzerinden)."""
    yol = gunluk_yol or os.path.join(BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl")
    if not os.path.exists(yol):
        return pd.DataFrame()
    S = [json.loads(s) for s in open(yol, encoding="utf-8") if s.strip()]
    S = [s for s in S if re.fullmatch(aile_desen, str(s.get("aile")))]   # şablon (F0) / test aileleri sayılmaz
    if not S:
        return pd.DataFrame()
    D = pd.DataFrame([{"aile": s["aile"], "ad": s["ad"], "yon": s["yon"], "sinif": s.get("sinif"), "zaman": s["zaman_utc"],
                       "deger_sha": s.get("deger_sha"), **{k: s["sonuc"].get(k) for k in ("KAT", "NET", "OYN_KAT", "p_KAT", "p_NET", "n_UC", "kapsama")},
                       "S2": s["sonuc"]["S"]["S2"], "S3": s["sonuc"]["S"]["S3"], "S4": s["sonuc"]["S"]["S4"]} for s in S])
    D["sinif"] = [("-" if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)) for v in D.sinif]
    anah = ["aile", "ad", "yon", "sinif"]
    D["tekrar"] = D.groupby(anah, dropna=False).zaman.transform("size") - 1
    D["sha_farkli"] = D.groupby(anah, dropna=False).deger_sha.transform("nunique") > 1
    D = D.groupby(anah, as_index=False, dropna=False).tail(1).reset_index(drop=True)
    D["q_KAT"] = bk_bh(D.p_KAT)
    D["S1"] = (D.KAT.astype(float) > 1) & (D.q_KAT <= BK_AYAR["kapi"]["S1_q"])
    D["ADAY"] = D.S1 & D.S2 & D.S3 & D.S4
    return D


def bk_kural_degerlendir(ad: str, bayrak: pd.Series, olaylar: pd.DataFrame, B: Optional[int] = None, alfa: float = 0.05,
                         tohum: Optional[int] = None, hucre_sutun: str = "hucre") -> Dict[str, Any]:
    """Kural biçimi (§7-§8): R = bayrak True. KAT_R, NET_R, kapsama, hücreler, ay kümeli bootstrap (varsayılan 5.000): KAT %95 iki yanlı,
    KAT tek yanlı alt uç (alfa; Holm düzeltmesini çağıran verir), NET %95. Yalnız tur == 'ruzgar' satırları (sütun varsa)."""
    B = B or BK_AYAR["bootstrap"]["kural"]; rng = np.random.default_rng(BK_AYAR["bootstrap"]["tohum"] if tohum is None else tohum)
    O = olaylar[olaylar.tur == "ruzgar"].copy() if "tur" in olaylar else olaylar.copy()
    O = O[O.r60.notna()]
    b = pd.Series(bayrak).reindex(O.index)
    gec = b.notna().to_numpy(); r = b.fillna(False).astype(bool).to_numpy() & gec
    O["ay"] = _bk_ay(O.tarih)

    def ozet(m: np.ndarray) -> Dict[str, Any]:
        g1, g0 = _bk_grup(O, r & m), _bk_grup(O, gec & ~r & m)
        kat = (g1["P_BK"] / g0["P_BK"]) if g1["n"] and g0["n"] and g0["P_BK"] else None
        net = ((g1["P_BK"] - g1["P_BKy"]) - (g0["P_BK"] - g0["P_BKy"])) if g1["n"] and g0["n"] else None
        return {"R": g1, "DIS": g0, "KAT_R": kat, "NET_R": net, "BK_R": int(O.BK.to_numpy()[r & m].sum()) if g1["n"] else 0,
                "kapsama": float((r & m).sum() / max((gec & m).sum(), 1))}
    tum = np.ones(len(O), bool); res = ozet(tum)
    ay = O.ay.to_numpy()[gec]; u = r[gec]; bk = O.BK.to_numpy()[gec]; by = O.BKy.to_numpy()[gec]
    ays, inv = np.unique(ay, return_inverse=True); M = len(ays)
    if M >= 2 and u.any() and (~u).any():
        f = lambda w: np.bincount(inv, weights=w, minlength=M).astype(float)  # noqa: E731
        n1, b1, y1 = f(u * 1.0), f(u * bk), f(u * by); n0, b0, y0 = f(~u * 1.0), f(~u * bk), f(~u * by)
        kat_b, net_b = [], []
        for s in range(0, B, 1000):
            k = min(1000, B - s); I = rng.integers(0, M, size=(k, M)); W = np.zeros((k, M))
            np.add.at(W, (np.repeat(np.arange(k), M), I.ravel()), 1.0)
            kk, nn = _bk_kat_net(W, None, n1, b1, y1, n0, b0, y0); kat_b.append(kk); net_b.append(nn)
        kb = np.concatenate(kat_b); nb = np.concatenate(net_b); kb = kb[np.isfinite(kb)]; nb = nb[np.isfinite(nb)]
        res.update({"KAT95": [float(np.quantile(kb, 0.025)), float(np.quantile(kb, 0.975))] if len(kb) else [None, None],
                    "KAT_alt_tek": float(np.quantile(kb, alfa)) if len(kb) else None, "alfa": alfa,
                    "NET95": [float(np.quantile(nb, 0.025)), float(np.quantile(nb, 0.975))] if len(nb) else [None, None],
                    "B": B, "boot_gecerli": int(len(kb)), "ay": int(M)})
    else:
        res.update({"KAT95": [None, None], "KAT_alt_tek": None, "alfa": alfa, "NET95": [None, None], "B": B, "ay": int(M)})
    res["hucreler"] = {str(h): ozet((O[hucre_sutun] == h).to_numpy()) for h in sorted(O[hucre_sutun].dropna().unique())} if hucre_sutun in O else {}
    res["yil"] = {str(y): ozet((pd.DatetimeIndex(O.giris).year == y)) for y in sorted(pd.DatetimeIndex(O.giris).year.unique())} if "giris" in O else {}
    res["ad"] = ad
    return res


# ================================================================ 6) EVREN İÇİ SIRA (kural biçimi)
def bk_evren_sira(veri: Dict[str, Any], deger_matrisi_ya_da_fonk: Any, olaylar: Optional[pd.DataFrame] = None) -> pd.Series:
    """'O günkü evren içi yüzdelik': her olay için, olay günü t satırında, geçerli barı olan (C sonlu) ve evrene girmiş (evren_bas) hisseler
    arasında değerin orta sıra yüzdeliği (rank_ortalama - 0,5) / n. Matris veri['tarih'] x veri['sembol'] hizalı olmalı (yalnız <= t bilgisi
    taşıdığını çağıran güvence eder; sıra yalnız o günün kesitinden)."""
    M = deger_matrisi_ya_da_fonk(veri) if callable(deger_matrisi_ya_da_fonk) else deger_matrisi_ya_da_fonk
    M = np.asarray(M, dtype=float); O = veri["olaylar"] if olaylar is None else olaylar
    if M.shape[1] != len(veri["sembol"]) or M.shape[0] > len(veri["tarih"]):
        raise BKHata(f"matris boyu {M.shape} veri ile hizalı değil ({len(veri['tarih'])} x {len(veri['sembol'])})")
    evb = veri["evren"].sort_values("j").evren_bas_i.to_numpy()
    out = pd.Series(np.nan, index=O.index)
    for t, g in O.groupby("t_i"):
        t = int(t)
        if t >= M.shape[0]:
            continue
        row = M[t].copy(); ok = np.isfinite(row) & np.isfinite(np.asarray(veri["C"][t], float)) & (t >= evb)
        if ok.sum() < 2:
            continue
        r = pd.Series(np.where(ok, row, np.nan)).rank(method="average").to_numpy(); n = ok.sum()
        jj = g.j.to_numpy(int)
        out.loc[g.index] = np.where(ok[jj], (r[jj] - 0.5) / n, np.nan)
    return out


# ================================================================ 7) SAYIM
def bk_sayim(yaz: bool = True) -> Dict[str, Any]:
    """§11: keşif olay / etiket sayıları; kontrol sayıları; mühürde YALNIZ olay sayısı (manifest'ten)."""
    V = bk_veri_yukle(); O = V["olaylar"]; out: Dict[str, Any] = {"zaman_utc": _bk_simdi(), "surum": BK_SURUM}
    tab = {}
    for tur in ("ruzgar", "kontrol"):
        x = O[O.tur == tur]
        for h in ["K1", "K2", "toplam"]:
            y = x if h == "toplam" else x[x.hucre == h]
            tab[f"{tur}|{h}"] = {"n": int(len(y)), "sembol": int(y.sembol.nunique()), "ay": int(pd.DatetimeIndex(y.tarih).to_period("M").nunique()),
                                 **{e: int(y[e].sum()) for e in ("BK", "CBK", "BKy", "CBKy")},
                                 **{f"P_{e}": (float(y[e].mean()) if len(y) else None) for e in ("BK", "CBK", "BKy", "CBKy")}}
    out["kesif"] = tab
    mm = os.path.join(BK_AYAR["yol"]["muhur"], "manifest.json")
    out["muhur_olay_sayisi"] = json.load(open(mm, encoding="utf-8"))["olay"] if os.path.exists(mm) else None
    out["kesif_manifest"] = {k: V["manifest"][k] for k in ("kesik", "satir", "sembol", "olay", "yan", "ruzgar_nedensellik", "kontrol_cekim",
                                                           "olay_ruzgar_bayrak_var", "olay_n")}
    if yaz:
        with open(os.path.join(BK_AYAR["yol"]["cikti"], "bk_sayim.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    return out


# ================================================================ 8) SENTETİK SINAMA
def bk_sentetik_olaylar(rng: np.random.Generator, ay_K1: int = 84, ay_K2: int = 24, n_ay: Tuple[int, int] = (80, 160),
                        ay_sok: float = 0.06, sig_med: float = 0.22) -> pd.DataFrame:
    """Sentetik olaylar (gerçek sonuç kullanılmaz): ln r60 = ay şoku + sigma_i * t5 (birim varyans); simetrik ln eşikler (BK +%50 / BKy -%33,3)
    ile oynaklık BK ve BKy'yi birlikte artırır (NET = 0). sg60 = sigma_i / kök 60 x gürültü (oynaklık vekili)."""
    sat = []
    for m in range(ay_K1 + ay_K2):
        hk = "K1" if m < ay_K1 else "K2"; n = int(rng.poisson(n_ay[0] if hk == "K1" else n_ay[1]))
        t0 = pd.Timestamp("2016-01-01") + pd.DateOffset(months=m)
        sig = np.exp(rng.normal(np.log(sig_med), 0.35, n)); z = rng.standard_t(5, n) / math.sqrt(5 / 3)
        lr = rng.normal(0, ay_sok) + sig * z
        sat.append(pd.DataFrame({"tarih": t0 + pd.to_timedelta(rng.integers(0, 27, n), unit="D"), "hucre": hk, "sig": sig,
                                 "sg60": sig / math.sqrt(60) * np.exp(rng.normal(0, 0.15, n)), "lr": lr}))
    O = pd.concat(sat, ignore_index=True)
    O["r60"] = np.exp(O.lr) - 1; O["fark"] = O.r60 - O.groupby(_bk_ay(O.tarih)).r60.transform("mean"); O["tur"] = "ruzgar"
    Et = bk_etiket(O.r60.to_numpy()); Et.index = O.index
    O = pd.concat([O, Et], axis=1)
    O.index = [f"S{i}" for i in range(len(O))]; O.index.name = "olay_id"
    return O


def _bk_gec(t: Dict[str, Any], q: Optional[float] = None) -> Dict[str, bool]:
    S = dict(t["S"]); b = t["ruzgar"]["birlesik"]
    S["S1"] = bool(S["S1_on"] and (b["p_KAT"] if q is None else q) <= BK_AYAR["kapi"]["S1_q"])
    S["hepsi"] = S["S1"] and S["S2"] and S["S3"] and S["S4"]
    return S


def bk_sahte_sinama(deneme: Tuple[int, int, int] = (100, 200, 200), tohum: int = 7, B: Optional[int] = None,
                    gercek_olaylar: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """(1) POZİTİF: UÇ'ta BK olasılığı 2 kat (gömülü); (2) NEGATİF-1: rastgele özellik (sentetik ve, verilirse, gerçek keşif olaylarında);
    (3) NEGATİF-2: yalnız oynaklık taşıyan özellik (BK ve BKy birlikte; NET 0). Gerçek sonuçla ilişkisi olan HİÇBİR özellik kullanılmaz."""
    rng = np.random.default_rng(tohum); B = B or BK_AYAR["bootstrap"]["degerlendir"]; out: Dict[str, Any] = {}
    # (1) pozitif
    gec, katlar = 0, []
    for i in range(deneme[0]):
        O = bk_sentetik_olaylar(rng); x = pd.Series(rng.random(len(O)), index=O.index)
        _, uc = _bk_uc(x, _bk_ay(O.tarih), "yuksek", "surekli")
        pb, py = O.BK.mean(), O.BKy.mean(); f = pb / (1 - pb - py)
        aday = uc & (O.BK.to_numpy() == 0) & (O.BKy.to_numpy() == 0) & (rng.random(len(O)) < f)
        O.loc[aday, "r60"] = 0.5 + rng.exponential(0.3, int(aday.sum()))
        O["fark"] = O.r60 - O.groupby(_bk_ay(O.tarih)).r60.transform("mean")
        O[["BK", "CBK", "BKy", "CBKy"]] = bk_etiket(O.r60.to_numpy()).to_numpy()
        t = bk_tablo(x, O, "yuksek", B=B, tohum=i); S = _bk_gec(t); gec += S["hepsi"]; katlar.append(t["ruzgar"]["birlesik"]["KAT"])
    out["pozitif"] = {"deneme": deneme[0], "S1_S4_gecme": gec / deneme[0], "KAT_ortanca": float(np.median(katlar))}
    # (2) negatif-1
    p = []
    for i in range(deneme[1]):
        O = bk_sentetik_olaylar(rng); x = pd.Series(rng.random(len(O)), index=O.index)
        p.append(bk_tablo(x, O, "yuksek", B=B, tohum=1000 + i)["ruzgar"]["birlesik"]["p_KAT"])
    p = np.array([np.nan if v is None else v for v in p], float)
    out["negatif1_sentetik"] = {"deneme": deneme[1], "p_KAT_le_005": float(np.nanmean(p <= 0.05)), "nan": int(np.isnan(p).sum())}
    if gercek_olaylar is not None:
        Og = gercek_olaylar[gercek_olaylar.tur == "ruzgar"]; p2, pn2 = [], []
        for i in range(deneme[1]):
            x = pd.Series(rng.random(len(Og)), index=Og.index)
            t = bk_tablo(x, Og, "yuksek", B=B, tohum=2000 + i)["ruzgar"]["birlesik"]; p2.append(t["p_KAT"]); pn2.append(t["p_NET"])
        p2 = np.array([np.nan if v is None else v for v in p2], float); pn2 = np.array([np.nan if v is None else v for v in pn2], float)
        out["negatif1_gercek_olay"] = {"deneme": deneme[1], "p_KAT_le_005": float(np.nanmean(p2 <= 0.05)),
                                       "p_NET_le_005": float(np.nanmean(pn2 <= 0.05)), "not": "rastgele özellik; gerçek keşif olay sonuçları"}
    # (3) negatif-2 (oynaklık)
    s2 = s4 = s24 = hep = kat1 = 0
    for i in range(deneme[2]):
        O = bk_sentetik_olaylar(rng); x = pd.Series(O.sig.to_numpy() * np.exp(rng.normal(0, 0.10, len(O))), index=O.index)
        t = bk_tablo(x, O, "yuksek", B=B, tohum=3000 + i); S = _bk_gec(t)
        s2 += S["S2"]; s4 += S["S4"]; s24 += S["S2"] and S["S4"]; hep += S["hepsi"]; kat1 += (t["ruzgar"]["birlesik"]["KAT"] or 0) > 1
    n = deneme[2]
    out["negatif2_oynaklik"] = {"deneme": n, "KAT_gt_1": kat1 / n, "S2_gecme": s2 / n, "S4_gecme": s4 / n, "S2_ve_S4": s24 / n, "S1_S4_hepsi": hep / n}
    return out


# ================================================================ 9) ÇAKIŞMA KAPISI
def _cakisma_kontrol_bk(_once=_CK_ONCE_BK, _dosya="bk_ortak.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    atla = ("_CK_ONCE_BK", "_cakisma_kontrol_bk", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "warnings", "copy", "_dt", "math", "subprocess",
           "annotations", "Any", "Callable", "Dict", "Iterable", "List", "Optional", "Tuple")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bk()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=BK_SURUM)
    ap.add_argument("komut", choices=["kur", "say", "sahte"])
    a_ = ap.parse_args()
    try:
        if a_.komut == "kur":
            print(json.dumps(bk_paket_kur(), ensure_ascii=False, indent=1, default=str))
        elif a_.komut == "say":
            print(json.dumps(bk_sayim(), ensure_ascii=False, indent=1, default=str))
        else:
            Og_ = bk_veri_yukle()["olaylar"] if os.path.exists(os.path.join(BK_AYAR["yol"]["kesif"], "manifest.json")) else None
            R_ = bk_sahte_sinama(gercek_olaylar=Og_)
            with open(os.path.join(BK_AYAR["yol"]["cikti"], "bk_sahte.json"), "w", encoding="utf-8") as f_:
                json.dump(R_, f_, ensure_ascii=False, indent=1, default=str)
            print(json.dumps(R_, ensure_ascii=False, indent=1, default=str))
    except BKHata as ex:
        bklog.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        bklog.exception("beklenmeyen hata: %s", ex); sys.exit(2)
