"""bt_sonrasi — BOLLINGER TOPARLANMA dedektörünün bulduğu bölgelerin SONRASI (2 Aralık 2026; ön kayıt BT_SONRASI_ON_KAYIT.md).

Okuma sınırı: Cemal'in görsel onayı (BT_ONAY) gelmeden yapılan ölçümdür; sonuç CEMAL'İN KALIBI için hüküm değil, yalnız 'DEDEKTÖRÜN BULDUĞU BÖLGELER'
için okunur (CLAUDE.md Tespit geçerliliği).
Tek cetvel (15 mum): E = t+1 açılışı; ilk High >= 1,05 E (ik) / ilk Low <= 0,95 E (iz) -> KÂR ÖNCE / ZARAR ÖNCE / AYNI MUM / HİÇBİRİ.
Eşli kontrol: orta bandın üstüne dönen bar u (aynı zaman dilimi, aynı likidite / fiyat şartı, olay aralıkları dışında); eş hücre = takvim ayı x düşüş kovası.
Gruplar: V1 = bt_olay.pkl (dip korundu, ANA); V2 = dip KIRIK (BOLLINGER_TOPARLANMA.bt_tespit(dip_kip='kirik'); bilgi).
Komutlar:  python arastirma_cikti/bollinger_toparlanma/bt_sonrasi.py kos     ölçüm (önce kontrol kapısı) -> satır / kontrol pkl (kasa) + bt_sonrasi.json
           python arastirma_cikti/bollinger_toparlanma/bt_sonrasi.py oz      öz denetim (ayrı kodla 5 olay sınıfı + geleceğe bakma + kontrol sayıları)
           python arastirma_cikti/bollinger_toparlanma/bt_sonrasi.py rapor   BT_SONRASI_RAPOR.md (json'dan; ölçüm koşmaz)
Colab: exec(open(...).read()) (kod değiştiyse çalışma zamanını yeniden başlat).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BTS = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BTS_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "arastirma_cikti", "bollinger_toparlanma")
BTS_KOK = os.path.abspath(os.path.join(BTS_DIZIN, "..", ".."))
if BTS_KOK not in sys.path:
    sys.path.insert(0, BTS_KOK)

import BOLLINGER_TOPARLANMA as B  # noqa: E402

btslog = logging.getLogger("col.bt_sonrasi")
if not btslog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bt_sonrasi: %(message)s", "%H:%M:%S"))
    btslog.addHandler(_h)
    btslog.setLevel(logging.INFO)
    btslog.propagate = False


class BTSHata(RuntimeError):
    """Durdurucu hata (kapı, yeniden üretim eşitsizliği, geleceğe bakma, şema)."""


BTS_SURUM = "bt_sonrasi v1.0 (2026-12-02): 15 mum ±%5 cetveli, eşli kontrol (ay x düşüş kovası), plasebo, V1 / V2"

# ================================================================ AYAR (SABİT; ön kayıttaki değerler)
BTS_AYAR: Dict[str, Any] = {
    "ufuk": 15, "hedef": 0.05, "hedef10": 0.10,
    "kontrol_en_az_bar": {"gunluk": 270, "haftalik": 124},
    "dd_geri": {"gunluk": 250, "haftalik": 104},
    "kova_sinir": [-0.70, -0.50, -0.30],         # dd <= -0,70 | (-0,70, -0,50] | (-0,50, -0,30] | > -0,30
    "es_en_az": 10, "boot": 2000, "plasebo": 200, "tohum": 2921,
    "donem": {"D1": (2016, 2019), "D2": (2020, 2022)},
    "tutar_n": 100, "guc_etki": 0.05, "guc_esik": 0.80,
    "rng_geri": 20, "soba_once": 60, "soba_kat": 1.3,
}
BTS_YOL = {"onkayit": os.path.join(BTS_DIZIN, "BT_SONRASI_ON_KAYIT.md"), "kod": os.path.join(BTS_DIZIN, "bt_sonrasi.py"),
           "ham": B.BT_YOL["ham"], "json": os.path.join(BTS_DIZIN, "bt_sonrasi.json"), "rapor": os.path.join(BTS_DIZIN, "BT_SONRASI_RAPOR.md")}
BTS_DOSYA = {"satir": "bt_sonrasi_satir.pkl", "kontrol": "bt_kontrol.pkl", "oz": "bt_sonrasi_oz.json"}
BTS_SINIF = ("KAR_ONCE", "ZARAR_ONCE", "AYNI_MUM", "HICBIRI")
BTS_DONEM_AD = {"D1": "2016-2019", "D2": "2020-2022"}


def bts_sha(yol: str) -> str:
    return B.bt_dosya_sha(yol)


def bts_git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", BTS_KOK, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception as ex:                                                  # git yoksa ölçüm durmaz; json'a 'yok' yazılır
        btslog.warning("git sha okunamadı: %s", ex)
        return "yok"


def bts_kapi() -> Dict[str, Any]:
    """Ön kayıt kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satır varsa ölçüm başlamaz."""
    import IZ_KARNE
    r = IZ_KARNE.ik_kontrol_kapisi(BTS_YOL["onkayit"])
    btslog.info("kontrol kapısı açık (%d madde)", r["n"])
    return {"gecti": r["gecti"], "n": r["n"], "onkayit_sha": bts_sha(BTS_YOL["onkayit"])}


# ================================================================ 1) SINIF (tek cetvel)
def bts_sinif(H: np.ndarray, L: np.ndarray, C: np.ndarray, bas: np.ndarray, son: np.ndarray, E: np.ndarray,
              hedef: float) -> Tuple[np.ndarray, np.ndarray]:
    """Vektörel: her satır için yol = günlük barlar [bas, son) ; ik = ilk H >= (1+h)E, iz = ilk L <= (1-h)E.
    Döner: sınıf kodu (0 KÂR ÖNCE, 1 ZARAR ÖNCE, 2 AYNI MUM, 3 HİÇBİRİ) ve R = son kapanış / E - 1."""
    m = len(bas)
    if m == 0:
        return np.zeros(0, int), np.zeros(0)
    uz = son - bas
    if (uz <= 0).any():
        raise BTSHata("boş sonuç yolu")
    Lm = int(uz.max()); k = np.arange(Lm)[None, :]
    ix = bas[:, None] + k; ok = k < uz[:, None]; ix = np.where(ok, ix, bas[:, None])
    hk = (H[ix] >= (1 + hedef) * E[:, None]) & ok
    hz = (L[ix] <= (1 - hedef) * E[:, None]) & ok
    BIG = Lm + 10
    ik = np.where(hk.any(1), hk.argmax(1), BIG); iz = np.where(hz.any(1), hz.argmax(1), BIG)
    s = np.full(m, 3)
    s[ik < iz] = 0; s[iz < ik] = 1; s[(ik == iz) & (ik < BIG)] = 2
    R = C[son - 1] / E - 1.0
    return s, R


def bts_yol(dd_tarih: pd.DatetimeIndex, zd: str, seri_tarih: pd.DatetimeIndex, j: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Sinyal barı j (zaman diliminin indeksi) için günlük yol [bas, son). Günlük: j+1 .. j+15. Haftalık: haftalık j+1 .. j+15 barlarının günleri."""
    U = BTS_AYAR["ufuk"]
    if zd == "gunluk":
        return j + 1, j + 1 + U
    bas = np.searchsorted(dd_tarih.values, seri_tarih.values[j], side="right")
    son = np.searchsorted(dd_tarih.values, seri_tarih.values[j + U], side="right")
    return bas, son


def bts_kova(dd: np.ndarray) -> np.ndarray:
    s = BTS_AYAR["kova_sinir"]
    return np.where(dd <= s[0], 0, np.where(dd <= s[1], 1, np.where(dd <= s[2], 2, 3)))


# ================================================================ 2) TARAMA (olay + kontrol satırları)
def _bts_aralik_maske(n: int, olaylar: List[Dict[str, Any]]) -> np.ndarray:
    m = np.zeros(n + 1, int)
    for o in olaylar:
        m[o["s"]] += 1; m[o["t"] + 1] -= 1
    return np.cumsum(m)[:n] > 0


def bts_hisse(sem: str, d0: pd.DataFrame, V1: Dict[Tuple[str, str], List[Dict[str, Any]]]) -> Tuple[List[Dict[str, Any]], List[pd.DataFrame], Dict[str, Any]]:
    """Bir hisse: V1 yeniden üretimi, V2, ham olay maskesi, kontrol barları, sınıflar. Yalnız <= t / <= u bilgisi dd / bant / likiditeye girer."""
    A = BTS_AYAR; BA = B.BT_AYAR; satir: List[Dict[str, Any]] = []; kont: List[pd.DataFrame] = []; ist: Dict[str, Any] = {}
    bas_d, son_d = pd.Timestamp(BA["donem"]["bas"]), pd.Timestamp(BA["donem"]["son"])
    Hd, Ld, Cd, Od = (d0[c].to_numpy(float) for c in ("High", "Low", "Close", "Open"))
    for zd in B.BT_ZD:
        d = B.bt_seri(d0, zd)
        if len(d) < BA["on_kosul"]["geri"][zd] + 40:
            continue
        n = len(d); tar = d.index
        O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
        v1 = B.bt_tespit(d, zd, filtre=True)
        v2a = B.bt_tespit(d, zd, filtre=True, dip_kip="kirik")
        v2 = [o for o in v2a if not any(o["s"] <= p["t"] and p["s"] <= o["t"] for p in v1)]
        ist[zd] = {"v1": len(v1), "v2_once": len(v2a), "v2": len(v2)}
        V1[(zd, sem)] = v1
        ham = B.bt_tespit_dizi(O, H, L, C, zd) + B.bt_tespit_dizi(O, H, L, C, zd, dip_kip="kirik")
        olay_ic = _bts_aralik_maske(n, ham)
        Bd = B.bt_bant(C); orta = Bd["orta"]
        hmax = pd.Series(H).rolling(A["dd_geri"][zd]).max().shift(1).to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            dd = C / hmax - 1.0
            rng20 = pd.Series((H - L) / C).rolling(A["rng_geri"]).mean().to_numpy()
        deg = pd.Series(d["Deger"].to_numpy(float)).rolling(BA["likidite"]["geri"]).mean().to_numpy()
        idx = np.arange(n)
        with np.errstate(invalid="ignore"):
            capraz = np.r_[False, (C[1:] > orta[1:]) & (C[:-1] <= orta[:-1])]
            uygun = (capraz & np.isfinite(deg) & (deg >= BA["likidite"][zd]) & (C >= BA["likidite"]["fiyat_en_az"])
                     & (idx <= n - 1 - A["ufuk"]) & (idx >= A["kontrol_en_az_bar"][zd]) & ~olay_ic
                     & (tar >= bas_d) & (tar <= son_d) & np.isfinite(dd))
        u = np.flatnonzero(uygun)
        if len(u):
            b, s = bts_yol(d0.index, zd, tar, u)
            E = Od[b]
            s5, R = bts_sinif(Hd, Ld, Cd, b, s, E, A["hedef"]); s10, _ = bts_sinif(Hd, Ld, Cd, b, s, E, A["hedef10"])
            kont.append(pd.DataFrame({"zd": zd, "sembol": sem, "u": u, "tarih": tar[u], "E": E, "sinif5": s5, "sinif10": s10, "R15": R,
                                      "dd": dd[u], "kova": bts_kova(dd[u]), "ay": tar[u].to_period("M").astype(str), "rng20": rng20[u],
                                      "yol_bar": s - b}))
        for grup, liste in (("V1", v1), ("V2", v2)):
            if not liste:
                continue
            t = np.array([o["t"] for o in liste])
            if (t + A["ufuk"] > n - 1).any():
                raise BTSHata(f"{sem} {zd}: t sonrası 15 bar yok")
            b, s = bts_yol(d0.index, zd, tar, t)
            E = Od[b]
            s5, R = bts_sinif(Hd, Ld, Cd, b, s, E, A["hedef"]); s10, _ = bts_sinif(Hd, Ld, Cd, b, s, E, A["hedef10"])
            for i, o in enumerate(liste):
                sb = o["s"]; w = L[max(0, sb - A["soba_once"]):sb]
                satir.append({"grup": grup, "zd": zd, "sembol": sem, "s": o["s"], "t": int(o["t"]), "t_tarih": tar[o["t"]], "E": float(E[i]),
                              "sinif5": int(s5[i]), "sinif10": int(s10[i]), "R15": float(R[i]), "dd": float(dd[o["t"]]),
                              "kova": int(bts_kova(np.array([dd[o["t"]]]))[0]), "ay": str(tar[o["t"]].to_period("M")),
                              "rng20": float(rng20[o["t"]]), "yol_bar": int(s[i] - b[i]), "dip": float(o["dip"]),
                              "soba_once_dip": float(w.min()) if len(w) else np.nan})
    return satir, kont, ist


def bts_tara() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    t0 = time.time(); V = B.bt_veri(); X1 = B.bt_olay_oku()
    satir: List[Dict[str, Any]] = []; kont: List[pd.DataFrame] = []; V1: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    ist = {z: {"v1": 0, "v2_once": 0, "v2": 0, "hata": 0} for z in B.BT_ZD}
    for i, (sem, d0) in enumerate(sorted(V.items())):
        try:
            s_, k_, is_ = bts_hisse(sem, d0, V1)
        except BTSHata:
            raise
        except Exception as ex:                                              # tek hisse hatası sayılır ve loglanır (rapora yazılır)
            for z in B.BT_ZD:
                ist[z]["hata"] += 1
            btslog.warning("%s: %s", sem, ex)
            continue
        satir += s_; kont += k_
        for z, v in is_.items():
            for k in ("v1", "v2_once", "v2"):
                ist[z][k] += v[k]
        if (i + 1) % 1000 == 0:
            btslog.info("tara: %d / %d hisse (%.0f sn)", i + 1, len(V), time.time() - t0)
    S = pd.DataFrame(satir); K = pd.concat(kont, ignore_index=True)
    # K11: V1 yeniden üretimi bt_olay.pkl ile birebir
    a = set(map(tuple, X1[["zd", "sembol", "s", "t"]].astype(str).to_numpy()))
    b = set(map(tuple, S[S.grup == "V1"][["zd", "sembol", "s", "t"]].astype(str).to_numpy()))
    if a != b:
        raise BTSHata(f"V1 yeniden üretimi bt_olay.pkl'den farklı: pkl {len(a)}, yeniden {len(b)}, fark {len(a ^ b)}")
    ist["v1_esit"] = True
    if (S.t_tarih > B.BT_KESIK).any() or (K.tarih > B.BT_KESIK).any():
        raise BTSHata("KESİK AŞIMI")
    ist["sure_sn"] = round(time.time() - t0, 1)
    btslog.info("tara bitti: olay %s, kontrol %s", S.groupby(["grup", "zd"]).size().to_dict(), K.groupby("zd").size().to_dict())
    return S, K, ist


# ================================================================ 3) EŞLEME + İSTATİSTİK
def bts_esle(S: pd.DataFrame, K: pd.DataFrame, ek: Optional[str] = None) -> pd.DataFrame:
    """Olay satırına eş hücre kontrol payları (KPk, ZPk, KP10k, ZP10k, R15k, es_n). ek: eş hücreye eklenen sütun (sağlamlık)."""
    anah = ["zd", "ay", "kova"] + ([ek] if ek else [])
    g = K.assign(k5=(K.sinif5 == 0).astype(float), z5=(K.sinif5 == 1).astype(float), k10=(K.sinif10 == 0).astype(float),
                 z10=(K.sinif10 == 1).astype(float)).groupby(anah).agg(es_n=("u", "size"), KPk=("k5", "mean"), ZPk=("z5", "mean"),
                                                                       KP10k=("k10", "mean"), ZP10k=("z10", "mean"), R15k=("R15", "mean")).reset_index()
    M = S.drop(columns=[c for c in ("es_n", "KPk", "ZPk", "KP10k", "ZP10k", "R15k") if c in S.columns]).merge(g, on=anah, how="left")
    M["es_n"] = M["es_n"].fillna(0).astype(int)
    M["donem"] = np.where(M.t_tarih.dt.year <= BTS_AYAR["donem"]["D1"][1], "D1", "D2")
    M["iK"] = (M.sinif5 == 0).astype(float); M["iZ"] = (M.sinif5 == 1).astype(float)
    M["dK"] = M.iK - M.KPk; M["dZ"] = M.iZ - M.ZPk
    return M


def _boot_agirlik(aylar: np.ndarray, tohum: int) -> Tuple[np.ndarray, np.ndarray]:
    """Ay kümeli bootstrap ağırlıkları: (boot x ay) çekim sayısı; ay listesi sıralı."""
    au = np.unique(aylar); rng = np.random.default_rng(tohum)
    c = rng.integers(0, len(au), size=(BTS_AYAR["boot"], len(au)))
    W = np.zeros((BTS_AYAR["boot"], len(au)))
    np.add.at(W, (np.repeat(np.arange(BTS_AYAR["boot"]), len(au)), c.ravel()), 1.0)
    return au, W


def bts_boot_ort(df: pd.DataFrame, sutun: str, tohum: int) -> Dict[str, float]:
    """Olay ortalamasının ay kümeli bootstrap'ı (havuz ortalaması = ağırlıklı toplam / ağırlıklı n)."""
    au, W = _boot_agirlik(df.ay.to_numpy(), tohum)
    g = df.groupby("ay")[sutun].agg(["sum", "size"]).reindex(au)
    b = (W @ g["sum"].to_numpy()) / (W @ g["size"].to_numpy())
    return {"ort": float(df[sutun].mean()), "alt": float(np.percentile(b, 2.5)), "ust": float(np.percentile(b, 97.5)), "se": float(b.std(ddof=1))}


def bts_plasebo(M: pd.DataFrame, K: pd.DataFrame, tohum: int, ek: Optional[str] = None) -> np.ndarray:
    """Her olay yerine kendi eş hücresinden rastgele kontrol barı; 200 sahte setin Fark_K'si."""
    anah = ["zd", "ay", "kova"] + ([ek] if ek else [])
    rng = np.random.default_rng(tohum); P = BTS_AYAR["plasebo"]; top = np.zeros(P); n = 0
    Kg = {k: (g.sinif5.to_numpy() == 0).astype(float) for k, g in K.groupby(anah)}
    for k, g in M.groupby(anah):
        kk = Kg[k if isinstance(k, tuple) else (k,)]
        m = len(g); sec = kk[rng.integers(0, len(kk), size=(P, m))]
        top += (sec - g.KPk.to_numpy()[None, :]).sum(1); n += m
    return top / max(n, 1)


def bts_guc(se: float) -> float:
    if not (se and np.isfinite(se) and se > 0):
        return float("nan")
    return 0.5 * (1 + math.erf((BTS_AYAR["guc_etki"] / se - 1.96) / math.sqrt(2)))


def bts_hucre(M: pd.DataFrame, K: pd.DataFrame, grup: str, zd: str, donem: str, tohum: int) -> Dict[str, Any]:
    A = BTS_AYAR
    g0 = M[(M.grup == grup) & (M.zd == zd) & (M.donem == donem)]
    g = g0[g0.es_n >= A["es_en_az"]]
    r: Dict[str, Any] = {"grup": grup, "zd": zd, "donem": donem, "n_tum": int(len(g0)), "esiz": int(len(g0) - len(g)), "n": int(len(g))}
    if len(g) < 2:
        r["tutar"] = False
        return r
    bk = bts_boot_ort(g, "dK", tohum); bz = bts_boot_ort(g, "dZ", tohum)
    r.update({"KP": float(g.iK.mean()), "KPk": float(g.KPk.mean()), "Fark_K": bk["ort"], "GA_K": [bk["alt"], bk["ust"]], "se_K": bk["se"],
              "ZP": float(g.iZ.mean()), "ZPk": float(g.ZPk.mean()), "Fark_Z": bz["ort"], "GA_Z": [bz["alt"], bz["ust"]],
              "guc": bts_guc(bk["se"]), "ay_sayi": int(g.ay.nunique()), "es_n_ortanca": float(g.es_n.median())})
    r["tutar"] = bool(r["n"] >= A["tutar_n"] and r["Fark_K"] > 0 and r["GA_K"][0] > 0 and r["Fark_Z"] <= 0)
    pl = bts_plasebo(g, K, tohum)
    r["plasebo"] = {"ort": float(pl.mean()), "sd": float(pl.std(ddof=1)), "p5": float(np.percentile(pl, 5)), "p95": float(np.percentile(pl, 95)),
                    "gercek_sira": float((np.sum(pl < r["Fark_K"]) + 0.5 * np.sum(pl == r["Fark_K"])) / len(pl))}
    # bilgi: ±%10, R15
    r["sinif5_pay"] = {BTS_SINIF[k]: float((g.sinif5 == k).mean()) for k in range(4)}
    r["sinif10_pay"] = {BTS_SINIF[k]: float((g.sinif10 == k).mean()) for k in range(4)}
    r["KP10"] = float((g.sinif10 == 0).mean()); r["KP10k"] = float(g.KP10k.mean())
    r["ZP10"] = float((g.sinif10 == 1).mean()); r["ZP10k"] = float(g.ZP10k.mean())
    dR = g.R15 - g.R15k
    r["R15"] = {"ort": float(g.R15.mean()), "ortanca": float(g.R15.median()), "es_ort": float(g.R15k.mean()),
                "fark_ort": float(dR.mean()), "fark_ortanca": float(dR.median())}
    return r


def bts_karar(h1: Dict[str, Any], h2: Dict[str, Any]) -> str:
    if h1.get("tutar") and h2.get("tutar"):
        return "AÇIK VERİDE ADAY (dedektör bölgeleri)"
    for h in (h1, h2):
        if not h.get("tutar") and np.isfinite(h.get("guc", float("nan"))) and h["guc"] >= BTS_AYAR["guc_esik"]:
            return "TUTMADI (dedektör bölgeleri)"
    return "ÖLÇÜLEMEDİ"


def bts_v1v2(M: pd.DataFrame, zd: str, donem: str, tohum: int) -> Dict[str, Any]:
    """V1 KP − V2 KP ve Fark_K(V1) − Fark_K(V2): aynı ay kümeleri iki gruptan birlikte çekilir."""
    g = M[(M.zd == zd) & (M.donem == donem) & (M.es_n >= BTS_AYAR["es_en_az"]) & M.grup.isin(["V1", "V2"])]
    if g.grup.nunique() < 2:
        return {"zd": zd, "donem": donem, "yok": True}
    au, W = _boot_agirlik(g.ay.to_numpy(), tohum)
    def ag(grup: str, s: str) -> Tuple[np.ndarray, np.ndarray]:
        h = g[g.grup == grup].groupby("ay")[s].agg(["sum", "size"]).reindex(au).fillna(0.0)
        return h["sum"].to_numpy(), h["size"].to_numpy()
    out: Dict[str, Any] = {"zd": zd, "donem": donem, "n1": int((g.grup == "V1").sum()), "n2": int((g.grup == "V2").sum())}
    for ad, s in (("KP", "iK"), ("Fark_K", "dK")):
        s1, n1 = ag("V1", s); s2, n2 = ag("V2", s)
        with np.errstate(invalid="ignore", divide="ignore"):
            b = (W @ s1) / (W @ n1) - (W @ s2) / (W @ n2)
        b = b[np.isfinite(b)]
        nok = float(g[g.grup == "V1"][s].mean() - g[g.grup == "V2"][s].mean())
        out[ad] = {"fark": nok, "alt": float(np.percentile(b, 2.5)), "ust": float(np.percentile(b, 97.5)), "boot_gecerli": int(len(b))}
    return out


def bts_analiz(S: pd.DataFrame, K: pd.DataFrame) -> Dict[str, Any]:
    A = BTS_AYAR; T = A["tohum"]; J: Dict[str, Any] = {"hucre": [], "karar": {}, "v1v2": [], "bilgi": {}}
    M = bts_esle(S, K)
    for grup in ("V1", "V2"):
        for zd in B.BT_ZD:
            for dn in ("D1", "D2"):
                J["hucre"].append(bts_hucre(M, K, grup, zd, dn, T))
    H = {(h["grup"], h["zd"], h["donem"]): h for h in J["hucre"]}
    for zd in B.BT_ZD:
        J["karar"][zd] = bts_karar(H[("V1", zd, "D1")], H[("V1", zd, "D2")])
    for zd in B.BT_ZD:
        vv = [bts_v1v2(M, zd, dn, T) for dn in ("D1", "D2")]
        J["v1v2"] += vv
        ok = all(not v.get("yok") for v in vv)
        ayir = {}
        for ad in ("KP", "Fark_K"):
            if not ok:
                ayir[ad] = "ölçülemedi"; continue
            yon = [np.sign(v[ad]["fark"]) for v in vv]
            kes = [v[ad]["alt"] <= 0 <= v[ad]["ust"] for v in vv]
            ayir[ad] = "ayırıyor" if (yon[0] == yon[1] != 0 and not any(kes)) else "ayırmıyor / ölçülemedi"
        J["bilgi"].setdefault("dip_ayirir", {})[zd] = ayir
    # bilgi: yıl yıl
    Me = M[M.es_n >= A["es_en_az"]]
    J["bilgi"]["yil"] = {f"{grup}|{zd}": {int(y): {"n": int(len(h)), "KP": float(h.iK.mean()), "KPk": float(h.KPk.mean()), "ZP": float(h.iZ.mean()),
                                                     "ZPk": float(h.ZPk.mean())} for y, h in Me[(Me.grup == grup) & (Me.zd == zd)].groupby(Me.t_tarih.dt.year)}
                         for grup in ("V1", "V2") for zd in B.BT_ZD}
    # sağlamlık: eş hücre + aynı ay içi 20 bar aralık üçlüsü (kesimler kontrol barlarından)
    q = K.groupby(["zd", "ay"]).rng20.quantile([1 / 3, 2 / 3]).unstack()
    q.columns = ["q1", "q2"]
    def ucl(df: pd.DataFrame) -> pd.Series:
        x = df.merge(q, left_on=["zd", "ay"], right_index=True, how="left")
        return pd.Series(np.where(x.rng20 <= x.q1, 0, np.where(x.rng20 <= x.q2, 1, 2)), index=df.index)
    K2 = K.copy(); K2["ucl"] = ucl(K2); S2 = S.copy(); S2["ucl"] = ucl(S2)
    M2 = bts_esle(S2, K2, ek="ucl")
    J["bilgi"]["saglamlik_ucl"] = []
    for grup in ("V1", "V2"):
        for zd in B.BT_ZD:
            for dn in ("D1", "D2"):
                g = M2[(M2.grup == grup) & (M2.zd == zd) & (M2.donem == dn)]; ge = g[g.es_n >= A["es_en_az"]]
                r = {"grup": grup, "zd": zd, "donem": dn, "n": int(len(ge)), "esiz": int(len(g) - len(ge))}
                if len(ge) >= 2:
                    b = bts_boot_ort(ge, "dK", T); r.update({"KP": float(ge.iK.mean()), "KPk": float(ge.KPk.mean()), "Fark_K": b["ort"], "GA_K": [b["alt"], b["ust"]]})
                J["bilgi"]["saglamlik_ucl"].append(r)
    # V1: soba dibi > 1,3 x sobadan önceki 60 barın dibi
    J["bilgi"]["soba_yuksek"] = []
    for zd in B.BT_ZD:
        g = Me[(Me.grup == "V1") & (Me.zd == zd)].copy()
        g["yuksek"] = g.dip > A["soba_kat"] * g.soba_once_dip
        for y, h in g.groupby("yuksek"):
            J["bilgi"]["soba_yuksek"].append({"zd": zd, "soba_dibi_yuksek": bool(y), "n": int(len(h)), "KP": float(h.iK.mean()), "KPk": float(h.KPk.mean()),
                                              "Fark_K": float(h.dK.mean())})
    # kontrol sayıları (öz denetim c)
    J["kontrol_sayi"] = {}
    for zd in B.BT_ZD:
        k = K[K.zd == zd]; c = k.groupby(["ay", "kova"]).size()
        J["kontrol_sayi"][zd] = {"bar": int(len(k)), "hisse": int(k.sembol.nunique()), "hucre": int(len(c)), "hucre_ortanca": float(c.median()),
                                 "hucre_en_az": int(c.min()), "hucre_10_alti": int((c < A["es_en_az"]).sum()),
                                 "olay_basi_es_ortanca": {grup: float(Me[(Me.grup == grup) & (Me.zd == zd)].es_n.median()) for grup in ("V1", "V2")},
                                 "KP_genel": float((k.sinif5 == 0).mean()), "ZP_genel": float((k.sinif5 == 1).mean()),
                                 "kova": {int(a): int(b) for a, b in k.groupby("kova").size().items()}}
    J["olay_kova"] = {f"{grup}|{zd}": {int(a): int(b) for a, b in S[(S.grup == grup) & (S.zd == zd)].groupby("kova").size().items()}
                      for grup in ("V1", "V2") for zd in B.BT_ZD}
    return J


def bts_kos() -> Dict[str, Any]:
    kapi = bts_kapi()
    S, K, ist = bts_tara()
    os.makedirs(BTS_YOL["ham"], exist_ok=True)
    M = bts_esle(S, K)
    sat = M[["grup", "zd", "sembol", "s", "t", "t_tarih", "E", "sinif5", "sinif10", "R15", "dd", "kova", "ay", "KPk", "ZPk", "es_n",
             "rng20", "yol_bar", "dip", "soba_once_dip", "donem"]].rename(columns={"es_n": "es_hucre_n"})
    for ad, X in ((BTS_DOSYA["satir"], sat), (BTS_DOSYA["kontrol"], K)):
        y = os.path.join(BTS_YOL["ham"], ad)
        with open(y + ".tmp", "wb") as f:
            pickle.dump(X, f)
        os.replace(y + ".tmp", y)
    J = bts_analiz(S, K)
    J.update({"surum": BTS_SURUM, "ayar": BTS_AYAR, "kapi": kapi, "ist": ist, "git_sha": bts_git_sha(), "kod_sha": bts_sha(BTS_YOL["kod"]),
              "dedektor_sha": B.bt_kod_sha(), "dedektor_ayar_sha": B.bt_ayar_sha(), "olay_sha": bts_sha(os.path.join(B.BT_YOL["ham"], B.BT_DOSYA["olay"])),
              "satir_sha": bts_sha(os.path.join(BTS_YOL["ham"], BTS_DOSYA["satir"])), "kontrol_sha": bts_sha(os.path.join(BTS_YOL["ham"], BTS_DOSYA["kontrol"])),
              "zaman": time.strftime("%Y-%m-%d %H:%M:%S")})
    B.bt_jyaz(BTS_YOL["json"], J)
    btslog.info("kararlar: %s", J["karar"])
    return J


# ================================================================ 4) ÖZ DENETİM (ayrı kod: tarih dilimiyle, sınıf fonksiyonu kullanılmaz)
def bts_oz(k: int = 5) -> Dict[str, Any]:
    S = pd.read_pickle(os.path.join(BTS_YOL["ham"], BTS_DOSYA["satir"])); K = pd.read_pickle(os.path.join(BTS_YOL["ham"], BTS_DOSYA["kontrol"]))
    V = B.bt_veri(); rng = np.random.default_rng(BTS_AYAR["tohum"] + 7); out: Dict[str, Any] = {"sinif": [], "gelecek": []}
    sec = S.iloc[rng.choice(len(S), k, replace=False)]
    for _, r in sec.iterrows():
        d = V[r.sembol]
        w = d if r.zd == "gunluk" else B.bt_haftalik(d)
        t_tar = w.index[r.t]; son_tar = w.index[r.t + 15]
        yol = d.loc[(d.index > t_tar) & (d.index <= son_tar)] if r.zd == "haftalik" else d.loc[d.index > t_tar].iloc[:15]
        E = yol.Open.iloc[0]; sinif = "HICBIRI"
        for _, bar in yol.iterrows():
            k5 = bar.High >= 1.05 * E; z5 = bar.Low <= 0.95 * E
            if k5 and z5:
                sinif = "AYNI_MUM"; break
            if k5:
                sinif = "KAR_ONCE"; break
            if z5:
                sinif = "ZARAR_ONCE"; break
        out["sinif"].append({"grup": r.grup, "zd": r.zd, "sembol": r.sembol, "t_tarih": str(r.t_tarih.date()), "E_elle": float(E), "E_satir": float(r.E),
                             "sinif_elle": sinif, "sinif_satir": BTS_SINIF[int(r.sinif5)], "R15_elle": float(yol.Close.iloc[-1] / E - 1), "R15_satir": float(r.R15),
                             "yol_bar": int(len(yol)), "esit": bool(sinif == BTS_SINIF[int(r.sinif5)] and abs(E - r.E) < 1e-9)})
    # geleceğe bakma: t / u'ya kadar kesik seride dd, orta bant, likidite, 20 bar aralık aynı mı
    ornek = pd.concat([S.sample(10, random_state=1).assign(i=lambda x: x.t, tip="olay"), K.sample(10, random_state=2).assign(i=lambda x: x.u, tip="kontrol")])
    for _, r in ornek.iterrows():
        d0 = V[r.sembol]; d = B.bt_seri(d0, r.zd); i = int(r.i)
        def olc(x: pd.DataFrame) -> Tuple[float, float, float, float]:
            H, L, C = x.High.to_numpy(float), x.Low.to_numpy(float), x.Close.to_numpy(float)
            hm = pd.Series(H).rolling(BTS_AYAR["dd_geri"][r.zd]).max().shift(1).to_numpy()
            return (C[i] / hm[i] - 1, B.bt_bant(C)["orta"][i], pd.Series(x["Deger"].to_numpy(float)).rolling(20).mean().to_numpy()[i],
                    pd.Series((H - L) / C).rolling(20).mean().to_numpy()[i])
        a = olc(d); b = olc(d.iloc[:i + 1])
        out["gelecek"].append({"tip": r.tip, "zd": r.zd, "sembol": r.sembol, "i": i, "esit": bool(np.allclose(a, b, equal_nan=True)),
                               "dd_satir_esit": bool(abs(a[0] - r.dd) < 1e-9)})
    out["tum_sinif_esit"] = all(x["esit"] for x in out["sinif"]); out["tum_gelecek_esit"] = all(x["esit"] and x["dd_satir_esit"] for x in out["gelecek"])
    B.bt_jyaz(os.path.join(BTS_YOL["ham"], BTS_DOSYA["oz"]), out)
    if not (out["tum_sinif_esit"] and out["tum_gelecek_esit"]):
        raise BTSHata(f"öz denetim tutmadı: {out}")
    return out


# ================================================================ 5) RAPOR
def _y(x: Any, p: bool = True) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"%{100 * x:.1f}".replace(".", ",") if p else f"{x:.2f}".replace(".", ",")


def _ga(g: Optional[List[float]]) -> str:
    return f"[{_y(g[0])}; {_y(g[1])}]" if g else "-"


BTS_RAPOR_NOT = """- K1 EVET: eş = aynı zaman dilimi x takvim ayı x düşüş kovası, aynı tür bar (orta bant üstüne dönüş), aynı likidite / fiyat şartı, aynı giriş ve cetvel; plasebo ortalaması bütün hücrelerde mutlak değerce en çok %0,6 (cetvel yansız).
- K2 EVET: öz denetim (b) 20 / 20 eşit; dd / bant / likidite / aralık rolling + shift; sonuç yolu yalnız t+1'den.
- K3 EVET: bt_veri süzgeci (atılan geçersiz bar 0; kaynak zaten süzülmüş).
- K4 EVET: V1 / V2 hisse içi çakışmasız; V2'den V1 ile kesişen 96 günlük / 14 haftalık olay atıldı; kontrol barları ham olay aralıklarının dışında; R15 ortancası yazıldı.
- K5 EVET: E = t+1 açılışı (öz denetim (a) 5 / 5 eşit).
- K6 EVET: ABD, USD, tek kip.
- K7 EVET: yaşayan evren; sınır bölüm 8'de.
- K8 EVET: iki dönem ayrı; n >= 100 ve güç şartı; haftalık hücrelerde güç %29-39: ÖLÇÜLEMEDİ.
- K9 EVET: ön kayıt commit 7572d49 (07:18:41 UTC) < koşu (07:24:01); eşik değişmedi; bu rapordaki notlar yalnız gösterim.
- K10 UYGULANMAZ: metin ayrıştırma yok.
- K11 EVET: V1 dedektörden yeniden üretildi = bt_olay.pkl; 4 hücre (V1 günlük iki dönem, V1 haftalık 2020-2022, V2 günlük 2020-2022) satır + kontrol dosyasından ayrı kısa kodla yeniden üretildi, KP / KPk / Fark_K / Fark_Z eşit.
- K12 EVET: sonuç 'dedektör bölgeleri' için; Cemal'in kalıbı için hüküm yok.
- K13 EVET: kapı kos başında; yasak dosyalara dokunulmadı; BOLLINGER_TOPARLANMA.py değişti (dip_kip yolu) -> Colab'da çalışma zamanını yeniden başlat.
- K14 UYGULANMAZ: gerçek para kararı değil.

## 10. HATA
- H1 (ön kayıt kurgusu): haftalık cetvelde yol 15 haftalık mumun günlük barlarıdır (~73 bar); ±%5 hemen her olayda vurulur (HİÇBİRİ %0). Haftalık KP, 3 aylık pencerede 'önce hangi yön' sorusudur, günlükle aynı ufuk değildir.
- H2 (ön kayıt kurgusu): günlükte de KP + ZP ~%95: ±%5 / 15 bar cetveli neredeyse yazı-tura yönüdür; KPk ~%47 taban buna göre okunur.
- H3 (ön kayıt kurgusu): K1 maddesi momentum x likidite eşini ister; ön kayıt düşüş kovası x ay kullandı (likidite yalnız eşik olarak eşit). Sağlamlık satırı (aralık üçlüsü) sonucu değiştirmedi.
- H4 (ön kayıt kurgusu): karar kuralı 'en az bir dönemde tutmuyor ve o dönemde güç >= 0,80' -> günlük TUTMADI yalnız 2020-2022 hücresinin gücüne (%82) dayanıyor; 2016-2019 gücü %68 (tek başına ÖLÇÜLEMEDİ olurdu).
- H5 (uygulama yorumu): 'u >= 270. bar' sıfırdan sayılan indeks >= 270 olarak uygulandı (bir bar daha sıkı); 'önceki 250 bar' = u−250 .. u−1.
- H6 (kendi): koşu anında bt_sonrasi.py ve dedektör değişikliği henüz commit edilmemişti; json'daki git sha ön kayıt commit'idir, dedektör sha'sı json'dakiyle aynı; bt_sonrasi.py'de koşudan sonra yalnız rapor not metni (BTS_RAPOR_NOT; gösterim) değişti, bu yüzden dosya sha'sı json'daki koşu sha'sından farklıdır.
- H7 (kendi / yan etki): BOLLINGER_TOPARLANMA.py'ye dip_kip eklenince dedektör kod sha'sı değişti (BT_RAPOR'daki 8a9da08e eski); varsayılan davranış aynı (V1 birebir yeniden üretildi, testler geçti); bt_olay.pkl yeniden yazılmadı.
"""


def bts_rapor() -> str:
    J = json.load(open(BTS_YOL["json"], encoding="utf-8"))
    ozy = os.path.join(BTS_YOL["ham"], BTS_DOSYA["oz"]); OZ = json.load(open(ozy, encoding="utf-8")) if os.path.exists(ozy) else None
    ZA = B.BT_ZD_AD; DA = BTS_DONEM_AD
    L_ = ["# BT SONRASI — DEDEKTÖRÜN BULDUĞU BÖLGELERİN 15 MUMLUK SONRASI (2 Aralık 2026)", "",
          "OKUMA SINIRI: Cemal'in görsel onayı (BT_ONAY) gelmedi. Bu sonuç CEMAL'İN KALIBI için hüküm DEĞİLDİR; yalnız DEDEKTÖRÜN BULDUĞU BÖLGELER için okunur.",
          "", f"Ön kayıt: BT_SONRASI_ON_KAYIT.md (sha {J['kapi']['onkayit_sha'][:12]}; kontrol kapısı açık). Kod sha {J['kod_sha'][:12]}; dedektör sha {J['dedektor_sha'][:12]} "
          f"(ayar {J['dedektor_ayar_sha'][:12]}); olay dosyası sha {J['olay_sha'][:12]}; satır {J['satir_sha'][:12]}; kontrol {J['kontrol_sha'][:12]}; git {J['git_sha'][:12]}; koşu {J['zaman']}.",
          f"V1 dedektörden yeniden üretildi, bt_olay.pkl ile birebir: {J['ist']['v1_esit']}. Hisse hatası: " + ", ".join(f"{ZA[z]} {J['ist'][z]['hata']}" for z in B.BT_ZD) + ".",
          "", "## 1. Olay ve kontrol sayıları", "", "| zaman dilimi | V1 | V2 (önce) | V2 (V1 ile kesişen atıldı) | kontrol barı | kontrol hissesi | eş hücre (ay x kova) | hücre başına ortanca kontrol | olay başına eş hücre n ortancası V1 / V2 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for z in B.BT_ZD:
        I = J["ist"][z]; C = J["kontrol_sayi"][z]
        L_.append(f"| {ZA[z]} | {I['v1']} | {I['v2_once']} | {I['v2']} | {C['bar']} | {C['hisse']} | {C['hucre']} (< 10: {C['hucre_10_alti']}) | {C['hucre_ortanca']:.0f} | "
                  f"{C['olay_basi_es_ortanca']['V1']:.0f} / {C['olay_basi_es_ortanca']['V2']:.0f} |")
    L_ += ["", "Düşüş kovası dağılımı (0: dd <= −0,70; 1: (−0,70, −0,50]; 2: (−0,50, −0,30]; 3: > −0,30): " +
           "; ".join(f"{k} {v}" for k, v in J["olay_kova"].items()) + "; kontrol " + "; ".join(f"{ZA[z]} {J['kontrol_sayi'][z]['kova']}" for z in B.BT_ZD), "",
           "## 2. Hücre tablosu (±%5, 15 mum; eşli kontrol = aynı ay x düşüş kovası)", "",
           "| grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] | ZP | ZPk | Fark_Z [%95 GA] | güç | TUTAR |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        L_.append(f"| {h['grup']} | {ZA[h['zd']]} | {DA[h['donem']]} | {h['n']} | {h['esiz']} | {_y(h.get('KP'))} | {_y(h.get('KPk'))} | {_y(h.get('Fark_K'))} {_ga(h.get('GA_K'))} | "
                  f"{_y(h.get('ZP'))} | {_y(h.get('ZPk'))} | {_y(h.get('Fark_Z'))} {_ga(h.get('GA_Z'))} | {_y(h.get('guc'))} | {'EVET' if h.get('tutar') else 'HAYIR'} |")
    L_ += ["", "## 3. Karar (ön kayıttaki kural; V1)", ""] + [f"- **{ZA[z]}**: {J['karar'][z]}" for z in B.BT_ZD]
    L_ += ["", "## 4. Plasebo (her olay yerine kendi eş hücresinden rastgele kontrol barı; 200 sahte set)", "",
           "| grup | zaman dilimi | dönem | gerçek Fark_K | plasebo ortalaması | plasebo sd | plasebo %5 / %95 | gerçeğin sırası |", "|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        p = h.get("plasebo")
        if p:
            L_.append(f"| {h['grup']} | {ZA[h['zd']]} | {DA[h['donem']]} | {_y(h['Fark_K'])} | {_y(p['ort'])} | {_y(p['sd'])} | {_y(p['p5'])} / {_y(p['p95'])} | {_y(p['gercek_sira'])} |")
    L_ += ["", "## 5. Dip şartı ayırıyor mu (V1 − V2; ay kümeli bootstrap, aynı aylar birlikte)", "",
           "| zaman dilimi | dönem | n V1 / V2 | KP farkı [%95 GA] | Fark_K farkı [%95 GA] |", "|---|---|---|---|---|"]
    for v in J["v1v2"]:
        if v.get("yok"):
            L_.append(f"| {ZA[v['zd']]} | {DA[v['donem']]} | - | - | - |"); continue
        L_.append(f"| {ZA[v['zd']]} | {DA[v['donem']]} | {v['n1']} / {v['n2']} | {_y(v['KP']['fark'])} [{_y(v['KP']['alt'])}; {_y(v['KP']['ust'])}] | "
                  f"{_y(v['Fark_K']['fark'])} [{_y(v['Fark_K']['alt'])}; {_y(v['Fark_K']['ust'])}] |")
    L_ += [""] + [f"- {ZA[z]}: KP farkı {a['KP']}; Fark_K farkı {a['Fark_K']}" for z, a in J["bilgi"]["dip_ayirir"].items()]
    L_ += ["", "## 6. Bilgi satırları (karar değil)", "", "### 6a. ±%10 sınıfları ve R15", "",
           "| grup | zaman dilimi | dönem | KP10 | KP10k | ZP10 | ZP10k | R15 ort / ortanca | eş R15 ort | R15 eşli farkı ort / ortanca |", "|---|---|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        if "R15" in h:
            R = h["R15"]
            L_.append(f"| {h['grup']} | {ZA[h['zd']]} | {DA[h['donem']]} | {_y(h['KP10'])} | {_y(h['KP10k'])} | {_y(h['ZP10'])} | {_y(h['ZP10k'])} | "
                      f"{_y(R['ort'])} / {_y(R['ortanca'])} | {_y(R['es_ort'])} | {_y(R['fark_ort'])} / {_y(R['fark_ortanca'])} |")
    L_ += ["", "Sınıf payları (±%5): " + "; ".join(f"{h['grup']} {ZA[h['zd']]} {DA[h['donem']]}: " + ", ".join(f"{k} {_y(v)}" for k, v in h['sinif5_pay'].items())
                                                for h in J["hucre"] if "sinif5_pay" in h), "", "### 6b. Yıl yıl KP / KPk (eşi olan olaylar)", "",
           "| grup | zaman dilimi | yıl | n | KP | KPk | ZP | ZPk |", "|---|---|---|---|---|---|---|---|"]
    for k, yy in J["bilgi"]["yil"].items():
        g, z = k.split("|")
        for y, r in yy.items():
            L_.append(f"| {g} | {ZA[z]} | {y} | {r['n']} | {_y(r['KP'])} | {_y(r['KPk'])} | {_y(r['ZP'])} | {_y(r['ZPk'])} |")
    L_ += ["", "### 6c. Sağlamlık: eş hücre = ay x düşüş kovası x aynı ay içi 20 bar ortalama (High−Low)/Close üçlüsü", "",
           "| grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] |", "|---|---|---|---|---|---|---|---|"]
    for r in J["bilgi"]["saglamlik_ucl"]:
        L_.append(f"| {r['grup']} | {ZA[r['zd']]} | {DA[r['donem']]} | {r['n']} | {r['esiz']} | {_y(r.get('KP'))} | {_y(r.get('KPk'))} | {_y(r.get('Fark_K'))} {_ga(r.get('GA_K'))} |")
    L_ += ["", "### 6d. V1: soba dibi sobadan önceki 60 barın dibinin 1,3 katından yüksek mi (yalnız sayı ve KP)", "",
           "| zaman dilimi | soba dibi yüksek | n | KP | KPk | Fark_K |", "|---|---|---|---|---|---|"]
    for r in J["bilgi"]["soba_yuksek"]:
        L_.append(f"| {ZA[r['zd']]} | {'evet' if r['soba_dibi_yuksek'] else 'hayır'} | {r['n']} | {_y(r['KP'])} | {_y(r['KPk'])} | {_y(r['Fark_K'])} |")
    L_ += ["", "## 7. Öz denetim", ""]
    if OZ:
        L_ += ["(a) 5 rastgele olayın sınıfı ham günlük seriden ayrı kodla (tarih dilimi, bar bar döngü) yeniden hesaplandı:", "",
               "| grup | zaman dilimi | sembol | t | E elle / satır | sınıf elle | sınıf satır | R15 elle / satır | yol bar | eşit |", "|---|---|---|---|---|---|---|---|---|---|"]
        for x in OZ["sinif"]:
            L_.append(f"| {x['grup']} | {ZA[x['zd']]} | {x['sembol']} | {x['t_tarih']} | {x['E_elle']:.4f} / {x['E_satir']:.4f} | {x['sinif_elle']} | {x['sinif_satir']} | "
                      f"{_y(x['R15_elle'])} / {_y(x['R15_satir'])} | {x['yol_bar']} | {x['esit']} |")
        L_ += ["", f"(b) Geleceğe bakma: 10 olay + 10 kontrol barında dd, orta bant, 20 bar likidite ve 20 bar aralık, seri t / u'da kesilerek yeniden hesaplandı; "
               f"hepsi eşit: {OZ['tum_gelecek_esit']} ({sum(x['esit'] for x in OZ['gelecek'])} / {len(OZ['gelecek'])})."]
    else:
        L_ += ["(öz denetim koşmadı)"]
    L_ += ["", "(c) Kontrol barı sayıları bölüm 1'de (hücre başına ortanca ve 10'un altındaki hücre sayısı).", "",
           "## 8. Sınırlar", "", "- Yalnız ABD; evren bugün işlem gören hisseler (batanlar yok; olay ve kontrol aynı evrenden; mutlak paylar yukarı yanlı okunur).",
           "- 2023 ve sonrası bakılmadı (açık veri <= 2022-12-31).", "- Cemal'in görsel onayı yok: sonuç yalnız dedektörün bulduğu bölgeler için.",
           "- Dedektör rastgele yürüyüşte de aynı sıklıkta olay buluyor (BT_RAPOR §3).", "", "## 9. KONTROL LİSTESİ", "",
           "Ön kayıttaki tablo (BT_SONRASI_ON_KAYIT.md) aynen geçerli; kapı kos başında IZ_KARNE.ik_kontrol_kapisi ile açıldı. Koşu sonrası:", ""]
    L_ += [BTS_RAPOR_NOT]
    metin = "\n".join(L_) + "\n"
    B.bt_yaz(BTS_YOL["rapor"], metin)
    return metin


def _cakisma_kontrol_bts(_once=_CK_ONCE_BTS, _dosya="bt_sonrasi.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bts()


def _bts_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="bt_sonrasi")
    ap.add_argument("komut", choices=["kos", "oz", "rapor"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "kos":
            J = bts_kos(); print(json.dumps(B._bt_json({"karar": J["karar"], "bilgi_dip": J["bilgi"]["dip_ayirir"]}), ensure_ascii=False, indent=1))
        elif a.komut == "oz":
            print(json.dumps(B._bt_json(bts_oz()), ensure_ascii=False, indent=1))
        elif a.komut == "rapor":
            print(bts_rapor())
    except (BTSHata, B.BTHata, RuntimeError) as ex:
        btslog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_bts_ana())
