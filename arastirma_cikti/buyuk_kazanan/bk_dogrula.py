"""BK_DOGRULA — 'Büyük kazanan anatomisi' (BK) MÜHÜRLÜ DOĞRULAMA (BK_DOGRULAMA_ON_KAYIT.md D1-D5; 3 Aralık 2026).

Dondurulmuş 7 kural (bk_kurallar.py) mühürlü dönemde (rüzgâr olayı, giriş >= 2025-04-01) ön kayda birebir uyarak ölçülür.
Komutlar (SIRA DEĞİŞMEZ; ortam BK_DOGRULAMA=1 şart):
    BK_DOGRULAMA=1 python arastirma_cikti/buyuk_kazanan/bk_dogrula.py sayim     # sha + kontrol kapısı + sayım + bayrak + 2 kesikle gelecek sınaması
    BK_DOGRULAMA=1 python arastirma_cikti/buyuk_kazanan/bk_dogrula.py kalibre   # D4 (a) (b) (c) -> BK_DOGRULAMA_KALIBRASYON.json
    BK_DOGRULAMA=1 python arastirma_cikti/buyuk_kazanan/bk_dogrula.py sonuc     # D3 + D5 + anatomi + hipotez sayımı -> SONUC.json, RAPOR.md
Veri yalnız bk_ortak.bk_muhur_ac() ile gelir; mutlak mühür yolu yazılmaz. Satır verisi / önbellek repo DIŞINDA (BK kök / dogrulama).
Kural, eşik, taban, etiket ve karar kuralı DEĞİŞMEZ (ön kayıt). Keşif günlüğüne (degerlendirme.jsonl / gelecek.jsonl) hiçbir şey yazılmaz.
Ağ isteği yok; e-posta / anahtar yok. Colab'da kod değişirse çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_DG = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_DG_DIZIN = os.path.dirname(os.path.abspath(__file__))
_DG_KOK = os.path.dirname(os.path.dirname(_DG_DIZIN))
for _p in (_DG_DIZIN, os.path.join(_DG_DIZIN, "aile"), _DG_KOK):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bk_ortak as BK  # noqa: E402
import bk_kurallar as KR  # noqa: E402

dglog = logging.getLogger("col.bk_dogrula")
if not dglog.handlers:
    _dg_h = logging.StreamHandler(sys.stderr)
    _dg_h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_dogrula: %(message)s", "%H:%M:%S"))
    dglog.addHandler(_dg_h)
    dglog.setLevel(logging.INFO)
    dglog.propagate = False

DG_SURUM = "BK_DOGRULA v1.0 (2026-12-03)"
_DG_IS = os.path.join(BK.BK_AYAR["yol"]["kok"], "dogrulama")

# ================================================================ AYAR (ön kayıt D1-D5; DEĞİŞMEZ)
DG_AYAR: Dict[str, Any] = {
    "sha": {"bk_kurallar.py": "35bcd5e9834ddf7fdad2db23969ad68e270527062632324aeccc4554e9d282ad",
            "bk_ortak.py": "2e6e84ce87d79c693893d4d55e38302b8cf7da979fc384050c9c48223ed89a60"},
    "aile_commit": "0123e78", "aile_dosya": ["aile/F4_hacim.py", "aile/F6_sektorici.py", "aile/F8_bildirim.py"],
    "dogrulama_bas": "2025-04-01", "beklenen": {"dogrulama": 2858, "ambargo": 531},
    "kesikler": ["2025-09-30", "2026-01-30"],
    "yan_sonu_islem_gunu": 5, "yan_kalan_min": 1000, "yan_kurallar": ["R1", "R7"],
    "etiket": {"BK": 0.50, "CBK": 1.00, "BKy": -1.0 / 3.0, "CBKy": -0.50},
    "oynak": KR.KR_OYNAK,
    "tohum": 20261203, "B": 5000, "B_kal": 1000, "alfa": 0.05, "m": 7, "n_min": 100, "bk_min": 10, "tutmadi_ust": 1.5,
    "payda_sifir_azami": 0.05,
    "kal": {"a_tekrar": 2000, "a_esik": 0.10, "b_tekrar": 1000, "b_kapsama": 0.20, "b_kat": [1.5, 2.0], "b_min": 0.50,
            "c_tekrar": 1000, "c_kapsama": 0.20, "c_esik": 0.10, "sure_azami_sn": 900},
    "B_hip": 1000, "uc_yuksek": 0.80, "ay_min": 10,
    "hipotez": [("F7", "F7_temel", "siki_dosya", "ikili"), ("F10", "F10_yapi", "daralma_kirilim", "ikili"),
                ("F4", "F4_hacim", "patl60", "surekli"), ("F2", None, "sg60", "surekli"), ("F8", "F8_bildirim", "iceriden_180", "ikili")],
    "anatomi_kesif": {"A1": 0.869, "A2": [8.72, 9.35], "A3": [0.283, 0.105], "A4": 0.009},
    "kume_top": 3, "kume_sektor": "Biotechnology",
    "yol": {"is": _DG_IS, "satir": os.path.join(_DG_IS, "dogrulama_satir.pkl"),
            "sayim": os.path.join(_DG_DIZIN, "BK_DOGRULAMA_SAYIM.json"),
            "kalibrasyon": os.path.join(_DG_DIZIN, "BK_DOGRULAMA_KALIBRASYON.json"),
            "sonuc": os.path.join(_DG_DIZIN, "BK_DOGRULAMA_SONUC.json"), "rapor": os.path.join(_DG_DIZIN, "BK_DOGRULAMA_RAPOR.md"),
            "onkayit": BK.BK_AYAR["yol"]["dogrulama_onkayit"]},
}
DG_KURAL = [k["kimlik"] for k in KR.KURALLAR]


class DGHata(RuntimeError):
    """Durdurucu hata: sha / kapı / sayım uyuşmazlığı / kalibrasyon yok."""


# ================================================================ 0) KAPILAR
def dg_sha_kontrol() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for ad, bek in DG_AYAR["sha"].items():
        s = BK._bk_sha_dosya(os.path.join(_DG_DIZIN, ad)); out[ad] = s
        if s != bek:
            raise DGHata(f"{ad} sha {s} ön kayıt D1 ile ({bek}) aynı değil: ÖLÇÜM DURDU")
    try:
        r = subprocess.run(["git", "-C", _DG_KOK, "diff", "--quiet", DG_AYAR["aile_commit"], "--"] +
                           [os.path.join("arastirma_cikti", "buyuk_kazanan", f) for f in DG_AYAR["aile_dosya"]], capture_output=True, timeout=60)
    except Exception as ex:  # noqa: BLE001
        raise DGHata(f"git diff çalışmadı: {ex}") from ex
    if r.returncode != 0:
        raise DGHata(f"aile dosyaları commit {DG_AYAR['aile_commit']} halinden farklı: ÖLÇÜM DURDU ({r.stderr.decode()[:200]})")
    out["aile_commit_esit"] = True
    return out


def dg_kontrol_kapisi() -> Dict[str, Any]:
    import IZ_KARNE
    k = IZ_KARNE.ik_kontrol_kapisi(DG_AYAR["yol"]["onkayit"])     # geçmezse RuntimeError
    return {"gecti": bool(k["gecti"]), "n": k["n"]}


def dg_veri() -> Dict[str, Any]:
    if os.environ.get("BK_DOGRULAMA") != "1":
        raise DGHata("ortam BK_DOGRULAMA=1 değil")
    return BK.bk_muhur_ac()


# ================================================================ 1) KESİK (gelecek sınaması; mühür sözlüğü elle kesilir)
class _DGYanKesik:
    def __init__(self, yan: Any, kesik: pd.Timestamp):
        self._y = yan; self._k = kesik; self._c: Dict[str, pd.DataFrame] = {}

    def keys(self) -> List[str]:
        return list(self._y.keys())

    def __contains__(self, ad: str) -> bool:
        return ad in self._y

    def __iter__(self):
        return iter(self._y.keys())

    def __getitem__(self, ad: str) -> pd.DataFrame:
        if ad not in self._c:
            x = self._y[ad]; self._c[ad] = x[x.yayin <= self._k].reset_index(drop=True)
        return self._c[ad]


def dg_kes(V: Dict[str, Any], kesik: str) -> Dict[str, Any]:
    """bk_ortak._bk_yukle_dizin kesik mantığının aynısı, mühür sözlüğünde: bar tarihi <= kesik, yayin <= kesik, t <= kesik olaylar, sonuç NaN."""
    k = pd.Timestamp(kesik).normalize()
    n = int(V["tarih"].searchsorted(k, side="right"))
    out = {kk: V[kk] for kk in ("sembol", "kol", "manifest", "ayar", "sektor", "evren")}
    out.update({"bolum": "muhur_kesik", "kesik": str(k.date()), "tarih": V["tarih"][:n]})
    for a in BK.BK_MATRIS + BK.BK_PANEL:
        out[a] = V[a][:n]
    Ol = V["olaylar"]; Ol = Ol[Ol.tarih <= k].copy()
    for c in BK.BK_SONUC_SUTUN + ["cikis", "esli_r60"]:
        if c in Ol:
            Ol[c] = np.nan if c != "cikis" else pd.NaT
    Ol["g_i"] = -1
    Ol.loc[Ol.giris > k, "giris"] = pd.NaT
    out["olaylar"] = Ol
    out["yan"] = _DGYanKesik(V["yan"], k)
    return out


# ================================================================ 2) BAYRAK / ÖZELLİK (önbellek repo dışında)
def _anahtar(V: Dict[str, Any], ek: str) -> str:
    return hashlib.sha256(json.dumps([DG_AYAR["sha"], V["manifest"].get("dosya_sha"), ek], sort_keys=True).encode()).hexdigest()[:16]


def _onbellek(V: Dict[str, Any], ad: str, fonk) -> pd.DataFrame:
    os.makedirs(DG_AYAR["yol"]["is"], exist_ok=True)
    yol = os.path.join(DG_AYAR["yol"]["is"], f"{ad}_{_anahtar(V, ad)}.pkl")
    if os.path.exists(yol):
        try:
            return pd.read_pickle(yol)
        except Exception as ex:  # noqa: BLE001
            dglog.warning("önbellek okunamadı (%s): yeniden hesap", ex)
    t0 = time.time(); X = fonk(); X.to_pickle(yol)
    dglog.info("%s hesaplandı (%.0f sn) -> önbellek", ad, time.time() - t0)
    return X


def dg_bayrak(V: Dict[str, Any]) -> pd.DataFrame:
    return _onbellek(V, "bayrak", lambda: KR.kural_bayraklari(V))


def dg_kaynak(V: Dict[str, Any], kaynak: str) -> pd.DataFrame:
    return _onbellek(V, f"kaynak_{kaynak}", lambda: KR._kaynak(V, kaynak, {}))


def dg_sg60(V: Dict[str, Any]) -> pd.Series:
    O = V["olaylar"]
    return _onbellek(V, "sg60", lambda: pd.DataFrame({"sg60": BK.bk_sg60(V["C"], O.t_i.to_numpy(int), O.j.to_numpy(int))}, index=O.index)).sg60


def dg_yan_sonu(V: Dict[str, Any], tablo: str = "sec_bildirim", form: Optional[str] = "8-K") -> Dict[str, Any]:
    """Yan verinin son yayın günü Y; sınır = Y - 5 işlem günü (Y paket takvimi içindeyse takvimden, değilse iş günü takvimiyle)."""
    x = V["yan"][tablo]
    if form is not None and "form" in x:
        x = x[x.form.astype(str) == form]
    Y = pd.Timestamp(x.yayin.max()).normalize(); T = V["tarih"]; g = DG_AYAR["yan_sonu_islem_gunu"]
    if Y <= T[-1]:
        p = int(T.searchsorted(Y, side="right")) - 1; sinir = pd.Timestamp(T[max(p - g, 0)])
    else:
        sinir = pd.Timestamp(np.busday_offset(Y.date(), -g, roll="backward"))
    return {"tablo": tablo, "form": form, "Y": str(Y.date()), "sinir": str(sinir.date())}


def dg_olay(V: Dict[str, Any], bay: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Bütün olaylar (keşif + ambargo + doğrulama; rüzgâr + kontrol) + bayraklar + taban + yan sonu dışlaması (R1 / R7 için 'dis_R')."""
    O = V["olaylar"].copy()
    O["sg60_k"] = dg_sg60(V).reindex(O.index)
    O["oynak"] = O.sg60_k >= DG_AYAR["oynak"]
    O["ay_g"] = pd.DatetimeIndex(O.giris).to_period("M").astype(str)
    O["ay_t"] = pd.DatetimeIndex(O.tarih).to_period("M").astype(str)
    O["yil"] = pd.DatetimeIndex(O.giris).year
    for k in DG_KURAL:
        O[k] = bay[k].reindex(O.index).fillna(False).astype(bool)
    ys = dg_yan_sonu(V)
    O["yan_disi"] = O.tarih > pd.Timestamp(ys["sinir"])
    return O, ys


def _taban_maske(O: pd.DataFrame, kural: str) -> np.ndarray:
    k = next(x for x in KR.KURALLAR if x["kimlik"] == kural)
    m = np.ones(len(O), bool) if k["taban"] == "tum" else O.oynak.to_numpy(bool)
    if kural in DG_AYAR["yan_kurallar"]:
        m = m & ~O.yan_disi.to_numpy(bool)
    return m


# ================================================================ 3) İSTATİSTİK ÇEKİRDEĞİ (ay düzeyi sayım matrisleri)
def _ay_matris(ay: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    ays, inv = np.unique(ay, return_inverse=True)
    A = np.zeros((len(ay), len(ays))); A[np.arange(len(ay)), inv] = 1.0
    return ays, A


def _sayim(A: np.ndarray, R: np.ndarray, G: np.ndarray, bk: np.ndarray, by: np.ndarray) -> Dict[str, np.ndarray]:
    """R, G: (n, k) bool (R içi, taban içi). Döner ay x kural sayımları."""
    u = (R & G).astype(float); d = (G & ~R).astype(float)
    return {"n1": A.T @ u, "b1": A.T @ (u * bk[:, None]), "y1": A.T @ (u * by[:, None]),
            "n0": A.T @ d, "b0": A.T @ (d * bk[:, None]), "y0": A.T @ (d * by[:, None])}


def _kat_net(W: np.ndarray, S: Dict[str, np.ndarray]) -> Tuple[np.ndarray, ...]:
    N1, B1, Y1, N0, B0, Y0 = (W @ S[k] for k in ("n1", "b1", "y1", "n0", "b0", "y0"))
    with np.errstate(invalid="ignore", divide="ignore"):
        p1, p0 = B1 / N1, B0 / N0
        kat = p1 / p0
        net = (p1 - Y1 / N1) - (p0 - Y0 / N0)
    kok = (N1 > 0) & (N0 > 0) & (B0 > 0); nok = (N1 > 0) & (N0 > 0)
    return kat, net, kok, nok


def _boot_W(rng: np.random.Generator, B: int, M: int) -> np.ndarray:
    return rng.multinomial(M, np.full(M, 1.0 / M), size=B).astype(float)


def _ozet(S: Dict[str, np.ndarray], W: np.ndarray) -> List[Dict[str, Any]]:
    M = S["n1"].shape[0]
    kat0, net0, _, _ = _kat_net(np.ones((1, M)), S)
    kat, net, kok, nok = _kat_net(W, S)
    out = []
    for i in range(S["n1"].shape[1]):
        kb = kat[kok[:, i], i]; nb = net[nok[:, i], i]
        gecersiz = 1.0 - min(kok[:, i].mean(), nok[:, i].mean())
        n1 = int(S["n1"][:, i].sum()); b1 = int(S["b1"][:, i].sum()); n0 = int(S["n0"][:, i].sum()); b0 = int(S["b0"][:, i].sum())
        out.append({"n_R": n1, "BK_R": b1, "BKy_R": int(S["y1"][:, i].sum()), "n_dis": n0, "BK_dis": b0, "BKy_dis": int(S["y0"][:, i].sum()),
                    "KAT": float(kat0[0, i]) if np.isfinite(kat0[0, i]) else None, "NET": float(net0[0, i]) if np.isfinite(net0[0, i]) else None,
                    "KAT95": [float(np.quantile(kb, .025)), float(np.quantile(kb, .975))] if len(kb) else [None, None],
                    "NET95": [float(np.quantile(nb, .025)), float(np.quantile(nb, .975))] if len(nb) else [None, None],
                    "p_KAT": float((1 + np.sum(kb <= 1.0)) / (len(kb) + 1)) if len(kb) else 1.0,
                    "B_gecerli": int(len(kb)), "gecersiz_pay": float(gecersiz)})
    return out


def _holm(p: List[float], alfa: float, m: int) -> List[bool]:
    p = [1.0 if v is None else float(v) for v in p]; o = np.argsort(p); gec = [False] * len(p)
    for r, i in enumerate(o):
        if p[i] <= alfa / (m - r):
            gec[i] = True
        else:
            break
    return gec


def _karar(o: Dict[str, Any], holm_gec: bool) -> str:
    A = DG_AYAR
    if o["gecersiz_pay"] > A["payda_sifir_azami"]:
        return "ÖLÇÜLEMEDİ"
    if o["n_R"] >= A["n_min"] and o["BK_R"] >= A["bk_min"] and holm_gec and o["NET95"][0] is not None and o["NET95"][0] > 0:
        return "TUTTU (ADAY)"
    if o["KAT95"][1] is not None and o["KAT95"][1] < A["tutmadi_ust"]:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


def _tuttu(o: Dict[str, Any], p_esik: float) -> bool:
    A = DG_AYAR
    return bool(o["gecersiz_pay"] <= A["payda_sifir_azami"] and o["n_R"] >= A["n_min"] and o["BK_R"] >= A["bk_min"]
                and o["p_KAT"] <= p_esik and o["NET95"][0] is not None and o["NET95"][0] > 0)


def _nokta(O: pd.DataFrame, r: np.ndarray, g: np.ndarray) -> Dict[str, Any]:
    """R içi / R dışı (taban içinde) nokta değerleri (aralıksız; bilgi satırları için)."""
    a, b = O[r & g], O[g & ~r]

    def P(x, c):
        return float(x[c].mean()) if len(x) else None
    kat = (P(a, "BK") / P(b, "BK")) if len(a) and len(b) and P(b, "BK") else None
    net = ((P(a, "BK") - P(a, "BKy")) - (P(b, "BK") - P(b, "BKy"))) if len(a) and len(b) else None
    return {"n_R": int(len(a)), "BK_R": int(a.BK.sum()) if len(a) else 0, "n_dis": int(len(b)), "BK_dis": int(b.BK.sum()) if len(b) else 0,
            "KAT": kat, "NET": net}


# ================================================================ 4) SAYIM
def _dog(O: pd.DataFrame, tur: str = "ruzgar", bolum: str = "dogrulama") -> pd.DataFrame:
    return O[(O.tur == tur) & (O.bolum == bolum)]


def dg_sayim() -> Dict[str, Any]:
    t0 = time.time()
    sha = dg_sha_kontrol(); dglog.info("sha D1 ile aynı; aile dosyaları %s ile aynı", DG_AYAR["aile_commit"])
    kapi = dg_kontrol_kapisi(); dglog.info("IZ_KARNE kontrol kapısı geçti (%d madde)", kapi["n"])
    V = dg_veri(); bay = dg_bayrak(V); O, ys = dg_olay(V, bay)
    Dr = _dog(O); Am = _dog(O, bolum="ambargo")
    if len(Dr) != DG_AYAR["beklenen"]["dogrulama"]:
        raise DGHata(f"doğrulama rüzgâr olayı {len(Dr)} != {DG_AYAR['beklenen']['dogrulama']}: ÖLÇÜM DURDU (ana modele yaz)")
    if len(Am) != DG_AYAR["beklenen"]["ambargo"]:
        raise DGHata(f"ambargo rüzgâr olayı {len(Am)} != {DG_AYAR['beklenen']['ambargo']}: ÖLÇÜM DURDU")
    if (Dr.giris < pd.Timestamp(DG_AYAR["dogrulama_bas"])).any():
        raise DGHata("doğrulama bölümünde giriş < 2025-04-01 olay var")
    sg_fark = float(np.nanmax(np.abs(Dr.sg60_k - Dr.sg60))) if Dr.sg60.notna().any() else None
    out: Dict[str, Any] = {"zaman_utc": BK._bk_simdi(), "surum": DG_SURUM, "sha": sha, "kontrol_kapisi": kapi, "muhur": V["muhur_kapi"],
                           "olay": {"dogrulama_ruzgar": int(len(Dr)), "ambargo_ruzgar": int(len(Am)),
                                    "dogrulama_kontrol": int(len(_dog(O, "kontrol"))), "ambargo_kontrol": int(len(_dog(O, "kontrol", "ambargo"))),
                                    "dogrulama_sembol": int(Dr.sembol.nunique()), "r60_dolu": int(Dr.r60.notna().sum())},
                           "ay_giris": {"sayi": int(Dr.ay_g.nunique()), "ilk": str(Dr.ay_g.min()), "son": str(Dr.ay_g.max()),
                                        "ay_basina": {str(k): int(v) for k, v in Dr.ay_g.value_counts().sort_index().items()}},
                           "ay_t_sayi": int(Dr.ay_t.nunique()), "ay_t_farkli_olay": int((Dr.ay_t != Dr.ay_g).sum()),
                           "yil": {str(k): int(v) for k, v in Dr.yil.value_counts().sort_index().items()},
                           "giris_araligi": [str(Dr.giris.min().date()), str(Dr.giris.max().date())],
                           "oynak_taban": {"dogrulama_ruzgar": int(Dr.oynak.sum()), "dogrulama_kontrol": int(_dog(O, "kontrol").oynak.sum()),
                                           "sg60_nan": int(Dr.sg60_k.isna().sum()), "sg60_sutun_azami_fark": sg_fark},
                           "yan_sonu": {**ys, "R1_R7_cikan_dogrulama": int(Dr.yan_disi.sum()),
                                        "R1_kalan": int((~Dr.yan_disi).sum()), "R7_kalan": int((Dr.oynak & ~Dr.yan_disi).sum())},
                           "yan_8k_aylik_2026": {}}
    sb = V["yan"]["sec_bildirim"]; s8 = sb[sb.form.astype(str) == "8-K"]
    s8 = s8[s8.yayin >= pd.Timestamp("2025-01-01")]
    out["yan_8k_aylik_2026"] = {str(k): int(v) for k, v in s8.yayin.dt.to_period("M").value_counts().sort_index().items()}
    # kapsama (R içi olay sayısı; getiri yok)
    kap: Dict[str, Any] = {}
    for k in DG_KURAL:
        d = {}
        for ad, X in (("kesif", _dog(O, bolum="kesif")), ("ambargo", Am), ("dogrulama", Dr), ("dogrulama_kontrol", _dog(O, "kontrol"))):
            g = _taban_maske(X, k); r = X[k].to_numpy(bool)
            d[ad] = {"taban": int(g.sum()), "R": int((r & g).sum()), "kapsama": float((r & g).sum() / max(g.sum(), 1))}
            if (r & ~g).any() and k not in DG_AYAR["yan_kurallar"]:
                raise DGHata(f"{k}: taban dışı olayda bayrak True ({int((r & ~g).sum())})")
        kap[k] = d
    out["kapsama"] = kap
    # kaynak özellik dolu oranı (doğrulama rüzgâr; taban içinde): NaN özellik kuralda False sayılır
    dolu = {}
    for k in KR.KURALLAR:
        g = _taban_maske(Dr, k["kimlik"])
        for kaynak, sutun, _, _ in k["sart"]:
            x = dg_kaynak(V, kaynak)[sutun].reindex(Dr.index)
            dolu[f"{k['kimlik']}:{kaynak}.{sutun}"] = float(x[g].notna().mean())
    out["ozellik_dolu_taban_ici"] = dolu
    # bayrak yeniden üretimi: kaynak özelliklerden bağımsız (bk_kurallar._sart kullanmadan)
    tekrar = {}
    for k in KR.KURALLAR:
        tb = np.ones(len(O), bool) if k["taban"] == "tum" else O.oynak.to_numpy(bool)
        b = tb.copy()
        for kaynak, sutun, islem, esik in k["sart"]:
            x = dg_kaynak(V, kaynak)[sutun].reindex(O.index)
            if islem == "==":
                b &= (x.astype(object) == esik).fillna(False).to_numpy(bool)
            else:
                v = pd.to_numeric(x, errors="coerce").to_numpy(float)
                with np.errstate(invalid="ignore"):
                    b &= (v >= esik) if islem == ">=" else (v <= esik)
        tekrar[k["kimlik"]] = int((b != bay[k["kimlik"]].reindex(O.index).to_numpy(bool)).sum())
    out["bayrak_yeniden_uretim_fark"] = tekrar
    # gelecek sınaması: 2 kesik
    gl: Dict[str, Any] = {}
    for kes in DG_AYAR["kesikler"]:
        t1 = time.time(); Vk = dg_kes(V, kes)
        Bk = KR.kural_bayraklari(Vk); ids = Vk["olaylar"].index
        a = bay.reindex(ids); b = Bk.reindex(ids)
        fark = {k: int((a[k].to_numpy(bool) != b[k].to_numpy(bool)).sum()) for k in DG_KURAL}
        gl[kes] = {"olay": int(len(ids)), "dogrulama_ruzgar_kesik_oncesi": int(((Vk["olaylar"].tur == "ruzgar") &
                                                                             (Vk["olaylar"].bolum == "dogrulama")).sum()),
                   "fark": fark, "gecti": bool(sum(fark.values()) == 0), "sure_sn": round(time.time() - t1, 1)}
        dglog.info("gelecek sınaması %s: %d olay, fark %s", kes, len(ids), fark)
    out["gelecek"] = gl
    if not all(v["gecti"] for v in gl.values()):
        dglog.error("GELECEK SINAMASI GEÇMEDİ: %s", {k: v["fark"] for k, v in gl.items()})
    out["sure_sn"] = round(time.time() - t0, 1)
    _yaz_json(DG_AYAR["yol"]["sayim"], out)
    return out


def _yaz_json(yol: str, x: Any) -> None:
    s = json.dumps(x, ensure_ascii=False, indent=1, default=str)
    if BK._BK_EPOSTA.search(s):
        raise DGHata(f"{yol}: e-posta deseni bulundu, yazılmadı")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(s)
    dglog.info("yazıldı: %s", os.path.basename(yol))


# ================================================================ 5) KALİBRASYON (D4)
def _hazirla(O: pd.DataFrame, ay_sut: str = "ay_g") -> Dict[str, Any]:
    Dr = _dog(O)
    ays, A = _ay_matris(Dr[ay_sut].to_numpy())
    G = np.stack([_taban_maske(Dr, k) for k in DG_KURAL], 1)
    R = np.stack([Dr[k].to_numpy(bool) for k in DG_KURAL], 1)
    return {"Dr": Dr, "ays": ays, "A": A, "G": G, "R": R, "bk": Dr.BK.to_numpy(float), "by": Dr.BKy.to_numpy(float),
            "ay_inv": A.argmax(1)}


def _permute(rng: np.random.Generator, R: np.ndarray, G: np.ndarray, ay_inv: np.ndarray, gruplar: List[List[int]]) -> np.ndarray:
    """Bayraklar ay x taban içinde karıştırılır; aynı tabanlı kurallar ortak permütasyonla (aralarındaki ilişki korunur)."""
    n = len(ay_inv); Rp = R.copy(); idx = np.arange(n)
    for grp in gruplar:
        u = rng.random(n)
        for i in grp:
            c = np.where(G[:, i], ay_inv, -1)
            o_orj = np.lexsort((idx, c)); o_ras = np.lexsort((u, c))
            Rp[o_orj, i] = R[o_ras, i]
    return Rp


def dg_kalibre() -> Dict[str, Any]:
    t0 = time.time(); dg_sha_kontrol(); dg_kontrol_kapisi()
    V = dg_veri(); bay = dg_bayrak(V); O, ys = dg_olay(V, bay); H = _hazirla(O)
    A, G, R, bk, by, inv = H["A"], H["G"], H["R"], H["bk"], H["by"], H["ay_inv"]; M = A.shape[1]; Dr = H["Dr"]
    K = DG_AYAR["kal"]; Bk = DG_AYAR["B_kal"]; alfa = DG_AYAR["alfa"]; m = DG_AYAR["m"]
    ss = np.random.SeedSequence(DG_AYAR["tohum"]); ra, rb, rc = (np.random.default_rng(s) for s in ss.spawn(3))
    tb = {k["kimlik"]: k["taban"] for k in KR.KURALLAR}
    gruplar = [[i for i, k in enumerate(DG_KURAL) if tb[k] == t] for t in ("tum", "oynak")]
    # (a) yanlış alarm
    t1 = time.time(); en_az_bir = 0; kural_say = np.zeros(len(DG_KURAL), int); gecersiz_say = 0
    for _ in range(K["a_tekrar"]):
        Rp = _permute(ra, R, G, inv, gruplar)
        oz = _ozet(_sayim(A, Rp, G, bk, by), _boot_W(ra, Bk, M))
        hg = _holm([o["p_KAT"] for o in oz], alfa, m)
        kr = [_karar(o, h) == "TUTTU (ADAY)" for o, h in zip(oz, hg)]
        en_az_bir += int(any(kr)); kural_say += np.array(kr, int); gecersiz_say += int(any(o["gecersiz_pay"] > DG_AYAR["payda_sifir_azami"] for o in oz))
    a = {"tekrar": K["a_tekrar"], "B": Bk, "en_az_bir_TUTTU_orani": en_az_bir / K["a_tekrar"],
         "kural_basina_TUTTU": {k: int(v) for k, v in zip(DG_KURAL, kural_say)}, "gecersiz_cekim_asimi_tekrar": gecersiz_say,
         "esik": K["a_esik"], "kusur": bool(en_az_bir / K["a_tekrar"] > K["a_esik"]), "sure_sn": round(time.time() - t1, 1),
         "permutasyon": "ay (giriş ayı) x taban; aynı tabanlı kurallar ortak permütasyon (tüm: R1, R6; oynak: R2-R5, R7)"}
    dglog.info("(a) yanlış alarm %.4f (%.0f sn)", a["en_az_bir_TUTTU_orani"], a["sure_sn"])
    # taban maskeleri ve ay payları (R3 gerçek ay kapsaması, oynak taban içinde)
    tab = {"tum": np.ones(len(Dr), bool), "oynak": Dr.oynak.to_numpy(bool)}
    i3 = DG_KURAL.index("R3"); g3 = G[:, i3]
    kap3 = np.array([(R[:, i3] & g3 & (inv == mm)).sum() / max((g3 & (inv == mm)).sum(), 1) for mm in range(M)])
    b: Dict[str, Any] = {"tekrar": K["b_tekrar"], "B": Bk, "p_esik": alfa / m, "R3_ay_kapsama": {str(H["ays"][i]): float(kap3[i]) for i in range(M)}}
    c: Dict[str, Any] = {"tekrar": K["c_tekrar"], "B": Bk}
    for tn, g in tab.items():
        n_m = np.array([(g & (inv == mm)).sum() for mm in range(M)], float)
        c_m = K["b_kapsama"] * kap3 * n_m.sum() / max((kap3 * n_m).sum(), 1e-12)
        pi_m = np.array([bk[g & (inv == mm)].mean() if (g & (inv == mm)).any() else 0.0 for mm in range(M)])
        Gs = g[:, None]
        for KAT in K["b_kat"]:
            t1 = time.time(); yak = 0; n_R = []
            p1 = KAT * c_m / (1 - c_m + KAT * c_m)
            with np.errstate(invalid="ignore", divide="ignore"):
                p0 = np.clip((c_m - pi_m * p1) / np.where(pi_m < 1, 1 - pi_m, np.nan), 0, 1)
            pe = np.where(bk[None, :] > 0.5, p1[inv][None, :], np.nan_to_num(p0)[inv][None, :])[0]
            for _ in range(K["b_tekrar"]):
                f = (rb.random(len(Dr)) < pe) & g
                oz = _ozet(_sayim(A, f[:, None], Gs, bk, by), _boot_W(rb, Bk, M))[0]
                yak += int(_tuttu(oz, alfa / m)); n_R.append(oz["n_R"])
            b[f"{tn}_KAT{KAT}"] = {"yakalama": yak / K["b_tekrar"], "ort_n_R": float(np.mean(n_R)), "sure_sn": round(time.time() - t1, 1)}
            dglog.info("(b) %s KAT %.1f yakalama %.3f", tn, KAT, yak / K["b_tekrar"])
        b[f"{tn}_yetersiz"] = bool(b[f"{tn}_KAT2.0"]["yakalama"] < K["b_min"])
        # (c) oynaklık sahte kuralı: p = 2 x kapsama x (sg60'ın ay içi taban içi sırası)
        sg = Dr.sg60_k.to_numpy(float); s = np.full(len(Dr), np.nan)
        for mm in range(M):
            w = g & (inv == mm) & np.isfinite(sg)
            if w.sum():
                s[w] = (pd.Series(sg[w]).rank(method="average").to_numpy() - 0.5) / w.sum()
        pc = np.nan_to_num(2 * K["c_kapsama"] * s)
        t1 = time.time(); tut_gevsek = tut_siki = 0; netler = []
        for _ in range(K["c_tekrar"]):
            f = (rc.random(len(Dr)) < pc) & g
            oz = _ozet(_sayim(A, f[:, None], Gs, bk, by), _boot_W(rc, Bk, M))[0]
            tut_gevsek += int(_tuttu(oz, alfa)); tut_siki += int(_tuttu(oz, alfa / m)); netler.append(oz["NET"])
        c[tn] = {"TUTTU_orani_p005": tut_gevsek / K["c_tekrar"], "TUTTU_orani_p0007": tut_siki / K["c_tekrar"],
                 "karar_esigi": "p_KAT <= 0,05 (Holm'un en gevşek basamağı; en tutucu okuma)",
                 "kusur": bool(tut_gevsek / K["c_tekrar"] > K["c_esik"]), "ort_kapsama": float(pc[g].mean()),
                 "sure_sn": round(time.time() - t1, 1)}
        dglog.info("(c) %s oynaklık sahte TUTTU %.3f (p<=0,05) / %.3f (p<=0,05/7)", tn, c[tn]["TUTTU_orani_p005"], c[tn]["TUTTU_orani_p0007"])
    out = {"zaman_utc": BK._bk_simdi(), "surum": DG_SURUM, "tohum": DG_AYAR["tohum"], "tohum_akis": "SeedSequence(tohum).spawn(3) -> a, b, c",
           "olay": int(len(Dr)), "ay": int(M), "a": a, "b": b, "c": c, "bayrak_sha": BK.bk_sha(bay.reindex(Dr.index).astype(int).to_dict("list")),
           "sure_sn": round(time.time() - t0, 1)}
    if out["sure_sn"] > K["sure_azami_sn"]:
        dglog.warning("kalibrasyon süresi %.0f sn > %d", out["sure_sn"], K["sure_azami_sn"])
    _yaz_json(DG_AYAR["yol"]["kalibrasyon"], out)
    return out


# ================================================================ 6) SONUÇ (D3 + D5 + anatomi + hipotezler)
def _kural_tablo(O: pd.DataFrame, ay_sut: str, B: int, tohum: int) -> List[Dict[str, Any]]:
    H = _hazirla(O, ay_sut); rng = np.random.default_rng(tohum)
    oz = _ozet(_sayim(H["A"], H["R"], H["G"], H["bk"], H["by"]), _boot_W(rng, B, H["A"].shape[1]))
    hg = _holm([o["p_KAT"] for o in oz], DG_AYAR["alfa"], DG_AYAR["m"])
    for k, o, h in zip(DG_KURAL, oz, hg):
        o.update({"kural": k, "holm": bool(h), "karar_ham": _karar(o, h), "ay": int(H["A"].shape[1])})
    return oz


def _pay(x: pd.DataFrame) -> Dict[str, Any]:
    if not len(x):
        return {"n": 0}
    E = DG_AYAR["etiket"]; ok = x.r60 <= 20
    return {"n": int(len(x)), "P_BK": float(x.BK.mean()), "P_CBK": float(x.CBK.mean()), "P_BKy": float(x.BKy.mean()), "P_CBKy": float(x.CBKy.mean()),
            "pay_r60_ge_50": float((x.r60 >= E["BK"]).mean()), "pay_r60_le_m33": float((x.r60 <= E["BKy"]).mean()),
            "ort_fark": float(x.fark.mean()), "ort_fark_r60_le_20": float(x.fark[ok].mean()) if ok.any() else None,
            "ortanca_r60": float(x.r60.median())}


def _kume_notu(O: pd.DataFrame, k: str) -> Dict[str, Any]:
    Dr = _dog(O); kk = Dr.groupby(["endustri", "ay_t"]).BK.sum().sort_values(ascending=False)
    top = [tuple(x) for x in kk.index[:DG_AYAR["kume_top"]]]
    kume = pd.Series(list(zip(Dr.endustri.astype(str), Dr.ay_t)), index=Dr.index)
    g = _taban_maske(Dr, k); r = Dr[k].to_numpy(bool)
    m1 = ~kume.isin(top).to_numpy(); m2 = (Dr.endustri != DG_AYAR["kume_sektor"]).to_numpy()
    a = _nokta(Dr, r, g & m1); b = _nokta(Dr, r, g & m2)
    ok = lambda z: bool(z["KAT"] is not None and z["KAT"] > 1 and z["NET"] is not None and z["NET"] > 0)  # noqa: E731
    return {"kume_top3": [[e, a_, int(kk[(e, a_)])] for e, a_ in top], "kume_disi": a, "biotech_disi": b,
            "okuma": "küme sağlam" if ok(a) and ok(b) else "kümeye bağlı"}


def _hip_ozellik(V: Dict[str, Any], aile: str, modul: Optional[str], ad: str) -> pd.Series:
    if modul is None:      # F2.sg60 = bk_sg60 tanımı (F2 ön listesi formülü)
        return dg_sg60(V)
    import importlib
    mod = importlib.import_module(modul)
    return _onbellek(V, f"hip_{aile}", lambda: mod.ozellik(V))[ad]


def _hip_olc(Dr: pd.DataFrame, x: pd.Series, tur: str, B: int, rng: np.random.Generator) -> Dict[str, Any]:
    """§5 ölçüsü (kendi uygulaması): ay = sinyal ayı t; ay içi dolu olay >= 10; sürekli: sıra (rank-0,5)/n >= 0,80; ikili: değer = 1."""
    ay = Dr.ay_t.to_numpy(); v = x.reindex(Dr.index); dolu = v.notna().to_numpy()
    say = pd.Series(dolu).groupby(ay).transform("sum").to_numpy(); gec = dolu & (say >= DG_AYAR["ay_min"])
    if tur == "surekli":
        xs = pd.to_numeric(v, errors="coerce").where(gec)
        rk = xs.groupby(ay).rank(method="average").to_numpy(); n = pd.Series(gec).groupby(ay).transform("sum").to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            uc = ((rk - 0.5) / n) >= DG_AYAR["uc_yuksek"]
    else:
        uc = pd.to_numeric(v, errors="coerce").to_numpy(float) > 0.5
    uc = uc & gec
    ays, A = _ay_matris(ay)
    S = _sayim(A, uc[:, None], gec[:, None], Dr.BK.to_numpy(float), Dr.BKy.to_numpy(float))
    W = _boot_W(rng, B, A.shape[1])
    o = _ozet(S, W)[0]
    kat, net, kok, nok = _kat_net(W, S)
    lk = np.log(kat[kok[:, 0], 0]); lk = lk[np.isfinite(lk)]; nt = net[nok[:, 0], 0]
    se_k = float(np.std(lk, ddof=1)) if len(lk) > 10 else None; se_n = float(np.std(nt, ddof=1)) if len(nt) > 10 else None
    o["p_KAT_se"] = BK._bk_phi_ust(math.log(o["KAT"]) / se_k) if o["KAT"] and o["KAT"] > 0 and se_k else None
    o["p_NET_se"] = BK._bk_phi_ust(o["NET"] / se_n) if o["NET"] is not None and se_n else None
    o["gecerli"] = int(gec.sum()); o["dolu_pay"] = float(dolu.mean())
    o["UC"] = _pay(Dr[uc]); o["DIS"] = _pay(Dr[gec & ~uc])
    return o


def _a2(O: pd.DataFrame, B: int, rng: np.random.Generator) -> Dict[str, Any]:
    X = O[(O.bolum == "dogrulama") & O.oynak & O.r60.notna()]
    ays, A = _ay_matris(X.ay_g.to_numpy()); rz = (X.tur == "ruzgar").to_numpy(float); kt = 1 - rz
    cols = np.stack([rz, rz * X.BK, rz * X.BKy, kt, kt * X.BK, kt * X.BKy], 1)
    S = A.T @ cols; W = _boot_W(rng, B, A.shape[1]); T = W @ S; T0 = S.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        d_bk = T[:, 1] / T[:, 0] - T[:, 4] / T[:, 3]; d_by = T[:, 2] / T[:, 0] - T[:, 5] / T[:, 3]
    d_bk = d_bk[np.isfinite(d_bk)]; d_by = d_by[np.isfinite(d_by)]
    out = {"n_ruzgar": int(T0[0]), "n_kontrol": int(T0[3]), "P_BK_ruzgar": T0[1] / T0[0], "P_BK_kontrol": T0[4] / T0[3],
           "P_BKy_ruzgar": T0[2] / T0[0], "P_BKy_kontrol": T0[5] / T0[3],
           "fark_BK": T0[1] / T0[0] - T0[4] / T0[3], "fark_BK95": [float(np.quantile(d_bk, .025)), float(np.quantile(d_bk, .975))],
           "fark_BKy": T0[2] / T0[0] - T0[5] / T0[3], "fark_BKy95": [float(np.quantile(d_by, .025)), float(np.quantile(d_by, .975))]}
    lo, hi = out["fark_BK95"]
    out["okuma"] = "çürüdü (rüzgâr oynak dilimde BK payını artırıyor)" if lo > 0 else (
        "yinelendi (aralık sıfırı kapsıyor)" if lo <= 0 <= hi else "ters (rüzgâr payı düşük)")
    return {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in out.items()}


def dg_sonuc() -> Dict[str, Any]:
    if not os.path.exists(DG_AYAR["yol"]["kalibrasyon"]):
        raise DGHata("BK_DOGRULAMA_KALIBRASYON.json yok: önce 'kalibre' (D4: kalibrasyon sonuçtan önce)")
    KAL = json.load(open(DG_AYAR["yol"]["kalibrasyon"], encoding="utf-8"))
    t0 = time.time(); dg_sha_kontrol(); dg_kontrol_kapisi()
    V = dg_veri(); bay = dg_bayrak(V); O, ys = dg_olay(V, bay); Dr = _dog(O)
    if BK.bk_sha(bay.reindex(Dr.index).astype(int).to_dict("list")) != KAL["bayrak_sha"]:
        raise DGHata("bayraklar kalibrasyondaki bayraklarla aynı değil (sha)")
    if len(Dr) != DG_AYAR["beklenen"]["dogrulama"]:
        raise DGHata("doğrulama olay sayısı tutmuyor")
    # --- D3 kural tablosu (giriş ayı kümesi; ön kayıt D3) + t ayı duyarlılık (en tutucu: farklıysa ÖLÇÜLEMEDİ)
    T = _kural_tablo(O, "ay_g", DG_AYAR["B"], DG_AYAR["tohum"])
    Tt = _kural_tablo(O, "ay_t", DG_AYAR["B"], DG_AYAR["tohum"])
    a_kusur = KAL["a"]["kusur"]; tb = {k["kimlik"]: k["taban"] for k in KR.KURALLAR}
    for o, ot in zip(T, Tt):
        k = o["kural"]; neden = []
        o["karar_t_ayi"] = ot["karar_ham"]; o["KAT95_t_ayi"] = ot["KAT95"]; o["NET95_t_ayi"] = ot["NET95"]; o["p_KAT_t_ayi"] = ot["p_KAT"]
        karar = o["karar_ham"]
        if ot["karar_ham"] != karar:
            karar = "ÖLÇÜLEMEDİ"; neden.append(f"SINIRDA: t ayı kümesinde {ot['karar_ham']}")
        if k in DG_AYAR["yan_kurallar"]:
            kalan = int((~Dr.yan_disi).sum()) if tb[k] == "tum" else int((Dr.oynak & ~Dr.yan_disi).sum())
            o["yan_kalan"] = kalan
            o["yan_cikan"] = int(Dr.yan_disi.sum()) if tb[k] == "tum" else int((Dr.oynak & Dr.yan_disi).sum())
            if kalan < DG_AYAR["yan_kalan_min"]:
                karar = "ÖLÇÜLEMEDİ"; neden.append(f"yan veri sonrası kalan {kalan} < 1.000")
        if a_kusur:
            karar = "ÖLÇÜLEMEDİ"; neden.append("kalibrasyon (a) yanlış alarm > %10")
        if KAL["b"].get(f"{tb[k]}_yetersiz"):
            karar = "ÖLÇÜLEMEDİ"; neden.append(f"kalibrasyon (b) {tb[k]} tabanında KAT 2 yakalama < %50")
        if KAL["c"][tb[k]]["kusur"]:
            karar = "ÖLÇÜLEMEDİ"; neden.append(f"kalibrasyon (c) {tb[k]} tabanında oynaklık sahte kuralı > %10")
        o["karar"] = karar; o["karar_neden"] = neden
        g = _taban_maske(Dr, k); r = Dr[k].to_numpy(bool)
        o["R_pay"] = _pay(Dr[r & g]); o["DIS_pay"] = _pay(Dr[g & ~r])
        o["kume_notu"] = _kume_notu(O, k) if karar.startswith("TUTTU") else None
        # D5 bilgi satırları
        o["yil"] = {str(y): _nokta(Dr, r, g & (Dr.yil == y).to_numpy()) for y in sorted(Dr.yil.unique())}
        Kt = _dog(O, "kontrol"); gk = _taban_maske(Kt, k); rk = Kt[k].to_numpy(bool)
        o["kontrol"] = {**_nokta(Kt, rk, gk), "R_pay": _pay(Kt[rk & gk]), "DIS_pay": _pay(Kt[gk & ~rk])}
        Am = _dog(O, bolum="ambargo"); ga = _taban_maske(Am, k); ra_ = Am[k].to_numpy(bool)
        o["ambargo"] = _nokta(Am, ra_, ga)
        Ke = _dog(O, bolum="kesif"); gke = _taban_maske(Ke, k)
        o["kapsama_kesif"] = float((Ke[k].to_numpy(bool) & gke).sum() / max(gke.sum(), 1))
        o["kapsama_dogrulama"] = float((r & g).sum() / max(g.sum(), 1))
    # --- anatomi A1-A4
    rng = np.random.default_rng(DG_AYAR["tohum"] + 1)
    bk = Dr[Dr.BK == 1]; AK = DG_AYAR["anatomi_kesif"]
    A1 = float(bk.oynak.mean()) if len(bk) else None
    A3 = {"BK_pay": float((bk.endustri == "Biotechnology").mean()) if len(bk) else None, "olay_pay": float((Dr.endustri == "Biotechnology").mean())}
    sak = Dr[~Dr.oynak & Dr.sg60_k.notna()]
    anat = {"A1": {"deger": A1, "kesif": AK["A1"], "okuma": "yinelendi" if A1 is not None and A1 >= 0.75 else "yinelenmedi", "BK": int(len(bk))},
            "A2": _a2(O, DG_AYAR["B"], rng), "A3": {**A3, "kesif": AK["A3"]},
            "A4": {"P_BK_sakin": float(sak.BK.mean()), "n_sakin": int(len(sak)), "kesif": AK["A4"]},
            "taban_oran": {"ruzgar": _pay(Dr), "kontrol": _pay(_dog(O, "kontrol")), "oynak_ruzgar": _pay(Dr[Dr.oynak]),
                           "sakin_ruzgar": _pay(sak), "ambargo_ruzgar": _pay(_dog(O, bolum="ambargo"))}}
    # --- ayırmayan hipotezlerin ileri sayımı (§5; karar değil)
    hip: Dict[str, Any] = {}; rng_h = np.random.default_rng(DG_AYAR["tohum"] + 2)
    k30 = dg_yan_sonu(V, "k30_alim", None)
    for aile, modul, ad, tur in DG_AYAR["hipotez"]:
        try:
            x = _hip_ozellik(V, aile, modul, ad).reindex(O.index)
            if aile == "F8" and ad == "iceriden_180":    # yan veri sonu (D2 ilkesi): k30 verisi bitince 'alım yok' sayılmaz
                x = x.where(~(O.tarih > pd.Timestamp(k30["sinir"])))
            hip[f"{aile}.{ad}"] = _hip_olc(Dr, x, tur, DG_AYAR["B_hip"], rng_h)
            if aile == "F8" and ad == "iceriden_180":
                hip[f"{aile}.{ad}"]["yan_sonu"] = k30
        except Exception as ex:  # noqa: BLE001
            dglog.exception("hipotez %s.%s ölçülemedi", aile, ad); hip[f"{aile}.{ad}"] = {"hata": f"{type(ex).__name__}: {ex}"}
    # --- K6: r60 > 20
    X = O[O.bolum.isin(["dogrulama", "ambargo"])]
    buyuk = X[X.r60 > 20][["tur", "bolum", "sembol", "tarih", "giris", "r60", "fark"]]
    out = {"zaman_utc": BK._bk_simdi(), "surum": DG_SURUM, "kalibrasyon": {"a": KAL["a"]["en_az_bir_TUTTU_orani"],
           "b": {k: v for k, v in KAL["b"].items() if k != "R3_ay_kapsama"}, "c": KAL["c"]},
           "kurallar": T, "anatomi": anat, "hipotez": hip, "yan_sonu": ys,
           "r60_gt_20": [{k: (str(v) if k in ("tarih", "giris") else v) for k, v in r.items()} for r in buyuk.reset_index().to_dict("records")],
           "sure_sn": round(time.time() - t0, 1)}
    _yaz_json(DG_AYAR["yol"]["sonuc"], out)
    # satır verisi repo dışında
    S = X.reset_index()[["olay_id", "sembol", "endustri", "giris", "ay_g", "tur", "bolum", "r60", "fark", "sg60_k", "oynak"] + DG_KURAL +
                        ["BK", "CBK", "BKy", "CBKy", "yan_disi"]].rename(columns={"endustri": "alt_sektor", "ay_g": "ay", "bolum": "donem",
                                                                                  "sg60_k": "sg60", "CBK": "ÇBK", "CBKy": "ÇBKy"})
    os.makedirs(DG_AYAR["yol"]["is"], exist_ok=True); S.to_pickle(DG_AYAR["yol"]["satir"])
    dglog.info("satır verisi: %d satır (repo dışında)", len(S))
    dg_rapor(out, KAL)
    return out


# ================================================================ 7) RAPOR
def _y(x: Any, d: int = 1, pct: bool = True) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return (f"%{100 * x:.{d}f}" if pct else f"{x:.{d}f}").replace(".", ",")


def _a(iv: List[Any], d: int = 2, pct: bool = False) -> str:
    return f"[{_y(iv[0], d, pct)}; {_y(iv[1], d, pct)}]"


def dg_rapor(S: Dict[str, Any], KAL: Dict[str, Any]) -> None:
    L: List[str] = ["# BK DOĞRULAMA RAPORU (mühürlü dönem: rüzgâr olayı, giriş >= 2025-04-01)", "",
                    f"Kod: bk_dogrula.py ({DG_SURUM}); ön kayıt BK_DOGRULAMA_ON_KAYIT.md D1-D5. Olay {DG_AYAR['beklenen']['dogrulama']}; "
                    f"ay kümesi {S['kurallar'][0]['ay']} (giriş ayı); bootstrap {DG_AYAR['B']}, tohum {DG_AYAR['tohum']}.", "",
                    "## Kalibrasyon (D4; sonuçtan önce)",
                    f"- (a) yanlış alarm (en az bir kural TUTTU): {_y(KAL['a']['en_az_bir_TUTTU_orani'], 2)} ({KAL['a']['tekrar']} karıştırma; sınır %10).",
                    f"- (b) yakalama (p <= 0,05/7): tüm KAT 1,5 {_y(KAL['b']['tum_KAT1.5']['yakalama'])}, KAT 2 {_y(KAL['b']['tum_KAT2.0']['yakalama'])}; "
                    f"oynak KAT 1,5 {_y(KAL['b']['oynak_KAT1.5']['yakalama'])}, KAT 2 {_y(KAL['b']['oynak_KAT2.0']['yakalama'])} (sınır KAT 2 >= %50).",
                    f"- (c) oynaklık sahte kuralı TUTTU (p <= 0,05 / p <= 0,05/7): tüm {_y(KAL['c']['tum']['TUTTU_orani_p005'])} / "
                    f"{_y(KAL['c']['tum']['TUTTU_orani_p0007'])}; oynak {_y(KAL['c']['oynak']['TUTTU_orani_p005'])} / "
                    f"{_y(KAL['c']['oynak']['TUTTU_orani_p0007'])} (sınır %10).", "",
                    "## Kural tablosu (D3)", "",
                    "| Kural | taban | taban n | R n | R BK / BKy | P(BK) R / dışı | P(BKy) R / dışı | KAT [%95] | p_KAT | Holm | NET puan [%95] | ham karar | KARAR |",
                    "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    tb = {k["kimlik"]: k["taban"] for k in KR.KURALLAR}
    for o in S["kurallar"]:
        R, D = o["R_pay"], o["DIS_pay"]
        L.append(f"| {o['kural']} | {tb[o['kural']]} | {o['n_R'] + o['n_dis']} | {o['n_R']} | {o['BK_R']} / {o['BKy_R']} | "
                 f"{_y(R.get('P_BK'))} / {_y(D.get('P_BK'))} | {_y(R.get('P_BKy'))} / {_y(D.get('P_BKy'))} | "
                 f"{_y(o['KAT'], 2, False)} {_a(o['KAT95'])} | {_y(o['p_KAT'], 4, False)} | {'geçti' if o['holm'] else 'geçmedi'} | "
                 f"{_y(o['NET'] * 100 if o['NET'] is not None else None, 1, False)} {_a([v * 100 if v is not None else None for v in o['NET95']], 1)} | "
                 f"{o['karar_ham']} | **{o['karar']}** |")
    L += ["", "Mutlak paylar (60. gün r60 >= +%50 / <= -%33; R içi | R dışı): " + "; ".join(
        f"{o['kural']} {_y(o['R_pay'].get('pay_r60_ge_50'))} / {_y(o['R_pay'].get('pay_r60_le_m33'))} | "
        f"{_y(o['DIS_pay'].get('pay_r60_ge_50'))} / {_y(o['DIS_pay'].get('pay_r60_le_m33'))}" for o in S["kurallar"]) + ".",
          "Karar nedenleri / t ayı duyarlılığı: " + "; ".join(f"{o['kural']}: t ayı {o['karar_t_ayi']}" + (f" ({', '.join(o['karar_neden'])})" if o['karar_neden'] else "")
                                                         for o in S["kurallar"]) + ".",
          "", "**K7 sınırı:** evrende borsadan silinen hisse yok (yaşayan + nakdi biten ama işlem gören); büyük kayıp payı eksik sayılır, "
          "NET yukarı yanlıdır. Karar göreli (R içi / R dışı aynı evren).", ""]
    for o in S["kurallar"]:
        if o["kume_notu"]:
            kn = o["kume_notu"]
            L.append(f"- Küme notu {o['kural']}: ilk 3 küme {kn['kume_top3']} çıkınca KAT {_y(kn['kume_disi']['KAT'], 2, False)}, NET {_y(kn['kume_disi']['NET'])}; "
                     f"Biotechnology çıkınca KAT {_y(kn['biotech_disi']['KAT'], 2, False)}, NET {_y(kn['biotech_disi']['NET'])}: {kn['okuma']}.")
    L += ["## Bilgi satırları (D5; karar değil)", "",
          "| Kural | 2025 n / BK / KAT / NET | 2026 n / BK / KAT / NET | P(ÇBK) R / dışı | ort. fark R / dışı | (r60<=20) | ortanca r60 R / dışı | kontrol KAT / NET (n_R) | ambargo KAT / NET (n_R) | kapsama keşif / doğ. |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for o in S["kurallar"]:
        y = o["yil"]; R, D = o["R_pay"], o["DIS_pay"]
        f = lambda z: f"{z['n_R']} / {z['BK_R']} / {_y(z['KAT'], 2, False)} / {_y(z['NET'])}"  # noqa: E731
        L.append(f"| {o['kural']} | {f(y.get('2025', {'n_R': 0, 'BK_R': 0, 'KAT': None, 'NET': None}))} | "
                 f"{f(y.get('2026', {'n_R': 0, 'BK_R': 0, 'KAT': None, 'NET': None}))} | {_y(R.get('P_CBK'))} / {_y(D.get('P_CBK'))} | "
                 f"{_y(R.get('ort_fark'))} / {_y(D.get('ort_fark'))} | {_y(R.get('ort_fark_r60_le_20'))} / {_y(D.get('ort_fark_r60_le_20'))} | "
                 f"{_y(R.get('ortanca_r60'))} / {_y(D.get('ortanca_r60'))} | {_y(o['kontrol']['KAT'], 2, False)} / {_y(o['kontrol']['NET'])} ({o['kontrol']['n_R']}) | "
                 f"{_y(o['ambargo']['KAT'], 2, False)} / {_y(o['ambargo']['NET'])} ({o['ambargo']['n_R']}) | {_y(o['kapsama_kesif'])} / {_y(o['kapsama_dogrulama'])} |")
    A = S["anatomi"]; a2 = A["A2"]
    L += ["", "## Anatomi yinelemesi (betimleme)",
          f"- A1 BK'lerin oynak dilimden payı: {_y(A['A1']['deger'])} (BK {A['A1']['BK']}; keşif %86,9): {A['A1']['okuma']}.",
          f"- A2 oynak dilim, rüzgâr - kontrol: P(BK) {_y(a2['P_BK_ruzgar'])} - {_y(a2['P_BK_kontrol'])} = {_y(a2['fark_BK'])} "
          f"{_a(a2['fark_BK95'], 1, True)}; P(BKy) {_y(a2['P_BKy_ruzgar'])} - {_y(a2['P_BKy_kontrol'])} = {_y(a2['fark_BKy'])} {_a(a2['fark_BKy95'], 1, True)} "
          f"(n {a2['n_ruzgar']} / {a2['n_kontrol']}): {a2['okuma']}.",
          f"- A3 Biotechnology payı: BK {_y(A['A3']['BK_pay'])}, olay {_y(A['A3']['olay_pay'])} (keşif %28,3 / %10,5).",
          f"- A4 sakin dilimde P(BK): {_y(A['A4']['P_BK_sakin'])} (n {A['A4']['n_sakin']}; keşif %0,9).",
          f"- Taban oran (doğrulama rüzgâr): P(BK) {_y(A['taban_oran']['ruzgar']['P_BK'])}, P(BKy) {_y(A['taban_oran']['ruzgar']['P_BKy'])}; "
          f"kontrol {_y(A['taban_oran']['kontrol']['P_BK'])} / {_y(A['taban_oran']['kontrol']['P_BKy'])}.", "",
          "## Ayırmayan hipotezlerin ileri sayımı (§5 ölçüsü; UÇ; karar değil)", "",
          "| Özellik | geçerli / UÇ n | P(BK) UÇ / dışı | P(BKy) UÇ / dışı | KAT [%95] | NET puan [%95] | p_KAT (se) |", "|---|---|---|---|---|---|---|"]
    for ad, h in S["hipotez"].items():
        if "hata" in h:
            L.append(f"| {ad} | HATA: {h['hata'][:60]} | | | | | |"); continue
        L.append(f"| {ad} | {h['gecerli']} / {h['n_R']} | {_y(h['UC'].get('P_BK'))} / {_y(h['DIS'].get('P_BK'))} | {_y(h['UC'].get('P_BKy'))} / "
                 f"{_y(h['DIS'].get('P_BKy'))} | {_y(h['KAT'], 2, False)} {_a(h['KAT95'])} | "
                 f"{_y(h['NET'] * 100 if h['NET'] is not None else None, 1, False)} {_a([v * 100 if v is not None else None for v in h['NET95']], 1)} | "
                 f"{_y(h['p_KAT_se'], 3, False)} |")
    L += ["", f"## K6: r60 > 20 olan satırlar ({len(S['r60_gt_20'])})"]
    L += [f"- {r['tur']} {r['bolum']} {r['sembol']} {r['tarih'][:10]} r60 {r['r60']:.2f}" for r in S["r60_gt_20"]] or ["- yok"]
    L += ["", "## KONTROL LİSTESİ ve HATA", "Ayrıntı teslim mesajında (ana model deftere işler)."]
    if len(L) > 120:
        dglog.warning("rapor %d satır > 120", len(L))
    s = "\n".join(L) + "\n"
    if BK._BK_EPOSTA.search(s):
        raise DGHata("raporda e-posta deseni")
    with open(DG_AYAR["yol"]["rapor"], "w", encoding="utf-8") as f:
        f.write(s)
    dglog.info("rapor: %d satır", len(L))


def _cakisma_kontrol_dg(_once=_CK_ONCE_DG, _dosya="bk_dogrula.py"):
    g = globals()
    std = {"_CK_ONCE_DG", "_cakisma_kontrol_dg", "_DG_DIZIN", "_DG_KOK", "_p", "dglog", "_dg_h"}
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_dg()

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    kom = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if kom == "sayim":
            r = dg_sayim()
            print(json.dumps({k: r[k] for k in ("olay", "ay_giris", "yil", "oynak_taban", "yan_sonu", "kapsama", "gelecek",
                                                 "bayrak_yeniden_uretim_fark", "ozellik_dolu_taban_ici", "ay_t_farkli_olay")},
                             ensure_ascii=False, indent=1, default=str))
        elif kom == "kalibre":
            r = dg_kalibre(); print(json.dumps({k: r[k] for k in ("a", "b", "c", "sure_sn")}, ensure_ascii=False, indent=1, default=str))
        elif kom == "sonuc":
            dg_sonuc(); print(open(DG_AYAR["yol"]["rapor"], encoding="utf-8").read())
        else:
            print(__doc__); sys.exit(2)
    except (DGHata, BK.BKHata) as ex:
        dglog.error("DURDU: %s", ex); sys.exit(1)
