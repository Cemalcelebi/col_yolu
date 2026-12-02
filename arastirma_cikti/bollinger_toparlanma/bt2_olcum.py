"""bt2_olcum — BT-2: büyük düşüş kapısı zorunlu + S'de art arda N kapanış (2 Aralık 2026; ön kayıt BT2_ON_KAYIT.md, commit 0bb29ab).

Okuma sınırı: sonuç 'dedektörün (BT-2) bulduğu bölgeler' içindir; Cemal'in görsel onayı eski S ile alındı, S-N için ayrı onay yok.
Tanım: BOLLINGER_TOPARLANMA.bt_tespit(..., s_kalici=N, buyuk_dusus=True); N = 1 (eski S, bilgi) / 3 (ANA) / 5 (ikinci); V2 = dip kırık (yalnız N = 3).
Cetvel / eşli kontrol / bootstrap / güç / plasebo: bt_sonrasi.py (Ç293) fonksiyonları AYNEN (bts_yol, bts_sinif, bts_kova, bts_esle, bts_hucre).
Kontrol barı u: orta üstü koşusunun tam N'inci barı + u'da büyük düşüş kapısı + aynı likidite / fiyat + u >= 270 (haftalık 124) + bütün ham BT
aralıklarının dışında. Eş hücre = zaman dilimi x N x takvim ayı x düşüş kovası.
Komutlar:  python arastirma_cikti/bollinger_toparlanma/bt2_olcum.py kapi    denetim (a): eski V1 olaylarında kapı = sat_kapi.pkl KAPI (sonuç okumaz)
           python arastirma_cikti/bollinger_toparlanma/bt2_olcum.py kos     ölçüm (önce kontrol kapısı) -> bt2_olay / bt2_satir / bt2_kontrol (kasa) + bt2.json
           python arastirma_cikti/bollinger_toparlanma/bt2_olcum.py oz      öz denetim (ayrı kodla 5 olayın S-N barı + sınıfı; geleceğe bakma)
           python arastirma_cikti/bollinger_toparlanma/bt2_olcum.py rapor   BT2_RAPOR.md (json'dan; ölçüm koşmaz)
Colab: exec(open(...).read()) (kod değiştiyse çalışma zamanını yeniden başlat).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BT2 = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BT2_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "arastirma_cikti", "bollinger_toparlanma")
BT2_KOK = os.path.abspath(os.path.join(BT2_DIZIN, "..", ".."))
for _p in (BT2_KOK, BT2_DIZIN):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import BOLLINGER_TOPARLANMA as B  # noqa: E402
import bt_sonrasi as BTS  # noqa: E402

bt2log = logging.getLogger("col.bt2_olcum")
if not bt2log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bt2: %(message)s", "%H:%M:%S"))
    bt2log.addHandler(_h)
    bt2log.setLevel(logging.INFO)
    bt2log.propagate = False


class BT2Hata(RuntimeError):
    """Durdurucu hata (kapı, yeniden üretim eşitsizliği, geleceğe bakma, şema)."""


BT2_SURUM = "bt2_olcum v1.0 (2026-12-02): BT-2 (büyük düşüş kapısı + S-N kalıcılık), Ç293 cetveli ve eşli kontrolü"

# ================================================================ AYAR (SABİT; ön kayıttaki değerler)
BT2_OLCUM_AYAR: Dict[str, Any] = {
    "N": (1, 3, 5), "ana_N": 3, "v2_N": 3,
    "daralma_geri": {"gunluk": 120, "haftalik": 52}, "daralma_esik": 0.25,
    "ckz_kapili_v1": {"gunluk": 1264, "haftalik": 187},       # Ç294 (önce çakışma, sonra kapı) kapılı V1 sayısı; denetim (b)
    "kapi_satir": 2169, "is_sayisi": 4,
}
BT2_YOL = {"onkayit": os.path.join(BT2_DIZIN, "BT2_ON_KAYIT.md"), "kod": os.path.join(BT2_DIZIN, "bt2_olcum.py"), "ham": B.BT_YOL["ham"],
           "json": os.path.join(BT2_DIZIN, "bt2.json"), "rapor": os.path.join(BT2_DIZIN, "BT2_RAPOR.md")}
BT2_DOSYA = {"olay": "bt2_olay.pkl", "satir": "bt2_satir.pkl", "kontrol": "bt2_kontrol.pkl", "oz": "bt2_oz.json", "kapi": "bt2_kapi_denetim.json",
             "sat_kapi": "sat_kapi.pkl"}
BT2_DONEM_AD = {"D1": "2016-2019", "D2": "2020-2022"}


def bt2_hy(ad: str) -> str:
    return os.path.join(BT2_YOL["ham"], BT2_DOSYA[ad])


def bt2_git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", BT2_KOK, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception as ex:                                                  # git yoksa ölçüm durmaz; json'a 'yok' yazılır
        bt2log.warning("git sha okunamadı: %s", ex)
        return "yok"


def bt2_kapi_on_kayit() -> Dict[str, Any]:
    """Ön kayıt kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi): eksik / HAYIR satır varsa ölçüm başlamaz."""
    import IZ_KARNE
    r = IZ_KARNE.ik_kontrol_kapisi(BT2_YOL["onkayit"])
    bt2log.info("kontrol kapısı açık (%d madde)", r["n"])
    return {"gecti": r["gecti"], "n": r["n"], "onkayit_sha": B.bt_dosya_sha(BT2_YOL["onkayit"])}


def _pkl_yaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yol + ".tmp", yol)


# ================================================================ 1) DENETİM (a): kapı bayrağı = sat_kapi.pkl KAPI (sonuç okunmaz)
def bt2_kapi_denetim() -> Dict[str, Any]:
    X = B.bt_olay_oku(); V = B.bt_veri()
    sk = pd.read_pickle(bt2_hy("sat_kapi"))
    sk = sk[sk.grup == "V1"][["zd", "sembol", "s", "t", "KAPI", "dd2", "zirve_yas", "r1y"]]   # yalnız kapı sütunları (sınıf / getiri okunmaz)
    cache: Dict[Tuple[str, str], Tuple[np.ndarray, np.ndarray]] = {}
    out = []
    for r in X.itertuples():
        k = (r.sembol, r.zd)
        if k not in cache:
            w = B.bt_seri(V[r.sembol], r.zd); cache[k] = (w.High.to_numpy(float), w.Close.to_numpy(float))
        H, C = cache[k]; q = B.bt_buyuk_dusus(H, C, int(r.s), r.zd)
        out.append({"zd": r.zd, "sembol": r.sembol, "s": int(r.s), "t": int(r.t), "dd2_y": q[0], "yas_y": q[1], "r1y_y": q[2], "KAPI_y": q[3]})
    Y = pd.DataFrame(out).merge(sk, on=["zd", "sembol", "s", "t"], how="outer", indicator=True)
    es = Y[Y._merge == "both"]
    J = {"satir_olay": int(len(X)), "satir_sat_kapi_V1": int(len(sk)), "eslesen": int(len(es)), "eslesmeyen": int((Y._merge != "both").sum()),
         "KAPI_esit": int((es.KAPI_y == es.KAPI.astype(bool)).sum()),
         "dd2_esit": int(np.isclose(es.dd2_y, es.dd2, equal_nan=True).sum()), "yas_esit": int(np.isclose(es.yas_y, es.zirve_yas, equal_nan=True).sum()),
         "r1y_esit": int(np.isclose(es.r1y_y, es.r1y, equal_nan=True).sum()),
         "kapili": {zd: int(es[(es.zd == zd) & es.KAPI_y].shape[0]) for zd in B.BT_ZD}}
    J["birebir"] = bool(J["eslesen"] == J["satir_olay"] == J["satir_sat_kapi_V1"] == BT2_OLCUM_AYAR["kapi_satir"] and J["KAPI_esit"] == J["eslesen"])
    B.bt_jyaz(bt2_hy("kapi"), J)
    if not J["birebir"]:
        raise BT2Hata(f"denetim (a) tutmadı: {J}")
    bt2log.info("denetim (a): %d satırda kapı birebir; kapılı %s", J["eslesen"], J["kapili"])
    return J


# ================================================================ 2) TARAMA (bir hisse; süreç havuzu)
_V: Dict[str, pd.DataFrame] = {}


def _aralik_maske(n: int, olaylar: List[Dict[str, Any]]) -> np.ndarray:
    m = np.zeros(n + 1, int)
    for o in olaylar:
        m[o["s"]] += 1; m[o["t"] + 1] -= 1
    return np.cumsum(m)[:n] > 0


def bt2_daralma_sira(gen: np.ndarray, e: int, zd: str) -> float:
    """U6: e-G .. e-1 barlarından genişliği gen[e]'den KÜÇÜK olanların payı (0 = en dar); yalnız geçmiş."""
    G = BT2_OLCUM_AYAR["daralma_geri"][zd]
    if e - G < 0:
        return float("nan")
    w = gen[e - G:e]
    if not (np.isfinite(w).all() and np.isfinite(gen[e])):
        return float("nan")
    return float(np.mean(w < gen[e]))


def bt2_hisse(sem: str) -> Dict[str, Any]:
    """Bir hisse: N = 1 / 3 / 5 kapılı V1, N = 3 kapılı V2, kapısız eski V1 (K11), ham aralık maskesi, kontrol barları, sınıflar."""
    d0 = _V[sem]; A = BTS.BTS_AYAR; BA = B.BT_AYAR; OA = BT2_OLCUM_AYAR
    res: Dict[str, Any] = {"olay": [], "kontrol": [], "eski": [], "huni": {}, "hata": None}
    try:
        bas_d, son_d = pd.Timestamp(BA["donem"]["bas"]), pd.Timestamp(BA["donem"]["son"])
        Hd, Ld, Cd, Od = (d0[c].to_numpy(float) for c in ("High", "Low", "Close", "Open"))
        for zd in B.BT_ZD:
            d = B.bt_seri(d0, zd)
            if len(d) < BA["on_kosul"]["geri"][zd] + 40:
                continue
            n = len(d); tar = d.index; don = (tar >= bas_d) & (tar <= son_d)
            O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
            res["eski"] += [(zd, sem, int(o["s"]), int(o["t"])) for o in B.bt_tespit(d, zd, filtre=True)]
            ham: List[Dict[str, Any]] = []
            for N in OA["N"]:
                for dk in B.BT_DIP_KIP:
                    ham += B.bt_tespit_dizi(O, H, L, C, zd, dip_kip=dk, s_kalici=N)
            olay_ic = _aralik_maske(n, ham)
            Bd = B.bt_bant(C); orta, gen = Bd["orta"], Bd["gen"]
            hmax = pd.Series(H).rolling(A["dd_geri"][zd]).max().shift(1).to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                dd = C / hmax - 1.0
            deg = pd.Series(d["Deger"].to_numpy(float)).rolling(BA["likidite"]["geri"]).mean().to_numpy()
            idx = np.arange(n)
            with np.errstate(invalid="ignore"):
                ust = C > orta
            kos = np.zeros(n, int)                                           # orta üstü koşu uzunluğu (bar i dahil)
            for i in range(n):
                kos[i] = (kos[i - 1] + 1 if i > 0 else 1) if ust[i] else 0
            listeler: Dict[Tuple[str, int], List[Dict[str, Any]]] = {}
            for N in OA["N"]:
                h: Dict[str, int] = {}
                listeler[("V1", N)] = B.bt_tespit(d, zd, filtre=True, s_kalici=N, buyuk_dusus=True, huni=h, huni_maske=don)
                res["huni"][f"{zd}|{N}"] = h
            v2a = B.bt_tespit(d, zd, filtre=True, s_kalici=OA["v2_N"], buyuk_dusus=True, dip_kip="kirik")
            v1r = listeler[("V1", OA["v2_N"])]
            listeler[("V2", OA["v2_N"])] = [o for o in v2a if not any(o["s"] <= p["t"] and p["s"] <= o["t"] for p in v1r)]
            res["huni"][f"{zd}|V2once"] = {"v2_once": len(v2a), "v2": len(listeler[("V2", OA["v2_N"])])}
            for (grup, N), liste in listeler.items():
                if not liste:
                    continue
                t = np.array([o["t"] for o in liste])
                if (t + A["ufuk"] > n - 1).any():
                    raise BT2Hata(f"{sem} {zd}: t sonrası 15 bar yok")
                b, s_ = BTS.bts_yol(d0.index, zd, tar, t)
                E = Od[b]
                s5, R = BTS.bts_sinif(Hd, Ld, Cd, b, s_, E, A["hedef"]); s10, _ = BTS.bts_sinif(Hd, Ld, Cd, b, s_, E, A["hedef10"])
                for i, o in enumerate(liste):
                    ti = int(o["t"])
                    r = {"N": N, "grup": grup, "zd": zd, "sembol": sem}
                    for k in ("s", "e", "b1", "b1s", "b2", "b2s", "t1", "t"):
                        r[k] = int(o[k]); r[f"{k}_tarih"] = tar[int(o[k])]
                    r.update({"dip": float(o["dip"]), "deger20": float(o["deger20"]), "kapi_dd2": o["kapi_dd2"], "kapi_zirve_yas": o["kapi_zirve_yas"],
                              "kapi_r1y": o["kapi_r1y"], "daralma_sira": bt2_daralma_sira(gen, int(o["e"]), zd), "sikisma": float(o["sikisma"]),
                              "C_t1": float(C[int(o["t1"])]), "C_t": float(C[ti]),
                              # sonuç alanları (satır dosyasına gider)
                              "E": float(E[i]), "sinif5": int(s5[i]), "sinif10": int(s10[i]), "R15": float(R[i]), "dd": float(dd[ti]),
                              "kova": int(BTS.bts_kova(np.array([dd[ti]]))[0]), "ay": str(tar[ti].to_period("M")), "yol_bar": int(s_[i] - b[i])})
                    res["olay"].append(r)
            for N in OA["N"]:
                with np.errstate(invalid="ignore"):
                    onceki = np.r_[np.zeros(N, bool), C[:-N] <= orta[:-N]] if n > N else np.zeros(n, bool)
                    aday = ((kos == N) & onceki & np.isfinite(deg) & (deg >= BA["likidite"][zd]) & (C >= BA["likidite"]["fiyat_en_az"])
                            & (idx <= n - 1 - A["ufuk"]) & (idx >= A["kontrol_en_az_bar"][zd]) & ~olay_ic & don & np.isfinite(dd))
                u_ = [int(u) for u in np.flatnonzero(aday) if B.bt_buyuk_dusus(H, C, int(u), zd)[3]]
                if not u_:
                    continue
                u = np.array(u_, int)
                b, s_ = BTS.bts_yol(d0.index, zd, tar, u)
                E = Od[b]
                s5, R = BTS.bts_sinif(Hd, Ld, Cd, b, s_, E, A["hedef"]); s10, _ = BTS.bts_sinif(Hd, Ld, Cd, b, s_, E, A["hedef10"])
                res["kontrol"].append(pd.DataFrame({"N": N, "zd": zd, "sembol": sem, "u": u, "tarih": tar[u], "E": E, "sinif5": s5, "sinif10": s10,
                                                    "R15": R, "dd": dd[u], "kova": BTS.bts_kova(dd[u]), "ay": tar[u].to_period("M").astype(str),
                                                    "yol_bar": s_ - b}))
    except BT2Hata:
        raise
    except Exception as ex:                                                  # tek hisse hatası sayılır ve loglanır (rapora yazılır)
        res = {"olay": [], "kontrol": [], "eski": [], "huni": {}, "hata": f"{sem}: {type(ex).__name__}: {ex}"}
    return res


def bt2_tara() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    global _V
    t0 = time.time(); _V = B.bt_veri(); X1 = B.bt_olay_oku()
    semler = sorted(_V); out: List[Dict[str, Any]] = []
    isn = BT2_OLCUM_AYAR["is_sayisi"]
    try:
        import multiprocessing as mp
        ctx = mp.get_context("fork")
        with ctx.Pool(isn) as P:
            for i, r in enumerate(P.imap(bt2_hisse, semler, chunksize=16)):
                out.append(r)
                if (i + 1) % 1000 == 0:
                    bt2log.info("tara: %d / %d hisse (%.0f sn)", i + 1, len(semler), time.time() - t0)
    except (ValueError, OSError) as ex:                                     # fork yoksa sıralı
        bt2log.warning("süreç havuzu açılmadı (%s); sıralı", ex)
        out = [bt2_hisse(s) for s in semler]
    hatalar = [r["hata"] for r in out if r["hata"]]
    for h in hatalar[:20]:
        bt2log.warning(h)
    S = pd.DataFrame([o for r in out for o in r["olay"]])
    K = pd.concat([k for r in out for k in r["kontrol"]], ignore_index=True)
    huni: Dict[str, Dict[str, int]] = {}
    for r in out:
        for k, v in r["huni"].items():
            hh = huni.setdefault(k, {})
            for a, b in v.items():
                hh[a] = hh.get(a, 0) + b
    # K11: kapısız N = 1 V1 yeniden üretimi = bt_olay.pkl
    a = set(map(tuple, X1[["zd", "sembol", "s", "t"]].astype(str).to_numpy()))
    b = {tuple(map(str, x)) for r in out for x in r["eski"]}
    if a != b:
        raise BT2Hata(f"eski V1 yeniden üretimi bt_olay.pkl'den farklı: pkl {len(a)}, yeniden {len(b)}, fark {len(a ^ b)}")
    if (S.t_tarih > B.BT_KESIK).any() or (K.tarih > B.BT_KESIK).any():
        raise BT2Hata("KESİK AŞIMI")
    if not ((S.s < S.e) & (S.e < S.b1) & (S.b1s < S.b2) & (S.b2s < S.t1) & (S.t1 <= S.t) & (S.t - S.b2s <= B.BT_AYAR["t_en_cok"])
            & (S.t - S.b2s >= S.N)).all():
        raise BT2Hata("olay sırası / S-N aralığı bozuk")
    if not ((S.kapi_dd2 <= -0.5) & (S.kapi_r1y <= -0.3)).all():
        raise BT2Hata("kapıdan geçmeyen olay var")
    ist = {"hisse": len(semler), "hata": len(hatalar), "hata_ornek": hatalar[:5], "eski_v1_esit": True, "huni": huni,
           "sure_sn": round(time.time() - t0, 1)}
    # denetim (b): N = 1 kapılı V1 sayısı vs Ç294 (önce çakışma, sonra kapı)
    e1 = S[(S.N == 1) & (S.grup == "V1")]
    yeni = set(map(tuple, e1[["zd", "sembol", "s", "t"]].astype(str).to_numpy()))
    eski_kapili: set = set()
    cache: Dict[Tuple[str, str], Tuple[np.ndarray, np.ndarray]] = {}
    for r in X1.itertuples():
        k = (r.sembol, r.zd)
        if k not in cache:
            w = B.bt_seri(_V[r.sembol], r.zd); cache[k] = (w.High.to_numpy(float), w.Close.to_numpy(float))
        if B.bt_buyuk_dusus(*cache[k], int(r.s), r.zd)[3]:
            eski_kapili.add((r.zd, r.sembol, str(r.s), str(r.t)))
    ist["denetim_b"] = {zd: {"N1_kapili_yeni": int((e1.zd == zd).sum()), "c294_kapili": BT2_OLCUM_AYAR["ckz_kapili_v1"][zd],
                             "eski_kapili_yeniden": sum(1 for x in eski_kapili if x[0] == zd),
                             "ortak": sum(1 for x in yeni & eski_kapili if x[0] == zd),
                             "yalniz_yeni": sum(1 for x in yeni - eski_kapili if x[0] == zd),
                             "yalniz_eski": sum(1 for x in eski_kapili - yeni if x[0] == zd)} for zd in B.BT_ZD}
    bt2log.info("tara bitti (%.0f sn): olay %s; kontrol %s; denetim b %s", ist["sure_sn"], S.groupby(["N", "grup", "zd"]).size().to_dict(),
                K.groupby(["N", "zd"]).size().to_dict(), ist["denetim_b"])
    return S, K, ist


# ================================================================ 3) ANALİZ
def bt2_karar(h1: Dict[str, Any], h2: Dict[str, Any]) -> str:
    if h1.get("tutar") and h2.get("tutar"):
        return "AÇIK VERİDE ADAY (BT-2)"
    for h in (h1, h2):
        g = h.get("guc", float("nan"))
        if not h.get("tutar") and g is not None and np.isfinite(g) and g >= BTS.BTS_AYAR["guc_esik"]:
            return "TUTMADI (BT-2)"
    return "ÖLÇÜLEMEDİ"


def bt2_analiz(S: pd.DataFrame, K: pd.DataFrame) -> Tuple[Dict[str, Any], pd.DataFrame]:
    T = BTS.BTS_AYAR["tohum"]; OA = BT2_OLCUM_AYAR; esen = BTS.BTS_AYAR["es_en_az"]
    J: Dict[str, Any] = {"hucre": [], "karar": {}, "bilgi": {}}
    M = BTS.bts_esle(S, K, ek="N")
    for N in OA["N"]:
        Mn, Kn = M[M.N == N], K[K.N == N]
        for grup in (("V1", "V2") if N == OA["v2_N"] else ("V1",)):
            for zd in B.BT_ZD:
                for dn in ("D1", "D2"):
                    h = BTS.bts_hucre(Mn, Kn, grup, zd, dn, T); h["N"] = N
                    J["hucre"].append(h)
    H = {(h["N"], h["grup"], h["zd"], h["donem"]): h for h in J["hucre"]}
    for N in OA["N"]:
        for zd in B.BT_ZD:
            J["karar"][f"{zd}|N={N}"] = bt2_karar(H[(N, "V1", zd, "D1")], H[(N, "V1", zd, "D2")])
    J["karar_ana"] = J["karar"][f"gunluk|N={OA['ana_N']}"]
    J["emare"] = {zd: bool(J["karar"][f"{zd}|N=5"].startswith("AÇIK") and not J["karar"][f"{zd}|N=3"].startswith("AÇIK")) for zd in B.BT_ZD}
    Me = M[(M.es_n >= esen) & (M.grup == "V1")]
    # geç giriş maliyeti
    J["bilgi"]["gec_giris"] = {}
    for N in OA["N"]:
        for zd in B.BT_ZD:
            g = Me[(Me.N == N) & (Me.zd == zd)]
            if len(g):
                J["bilgi"]["gec_giris"][f"{zd}|N={N}"] = {"n": int(len(g)), "E_t1_kapanis_ortanca": float((g.E / g.C_t1 - 1).median()),
                                                         "E_t_kapanis_ortanca": float((g.E / g.C_t - 1).median()),
                                                         "t_t1_bar_ortanca": float((g.t - g.t1).median())}
    # daralma ayrımı
    J["bilgi"]["daralma"] = []
    for N in OA["N"]:
        for zd in B.BT_ZD:
            g = Me[(Me.N == N) & (Me.zd == zd)]
            for ad, h in (("net (<= 0,25)", g[g.daralma_sira <= OA["daralma_esik"]]), ("değil (> 0,25)", g[g.daralma_sira > OA["daralma_esik"]]),
                          ("hesaplanamadı", g[g.daralma_sira.isna()])):
                r = {"N": N, "zd": zd, "daralma": ad, "n": int(len(h))}
                if len(h):
                    r.update({"KP": float(h.iK.mean()), "KPk": float(h.KPk.mean()), "Fark_K": float(h.dK.mean())})
                J["bilgi"]["daralma"].append(r)
    # sayılar
    J["olay_sayi"] = {f"{grup}|{zd}|N={N}|{dn}": int(len(g)) for (grup, zd, N, dn), g in M.groupby(["grup", "zd", "N", "donem"])}
    J["olay_kova"] = {f"{grup}|{zd}|N={N}": {int(a): int(b) for a, b in g.groupby("kova").size().items()} for (grup, zd, N), g in S.groupby(["grup", "zd", "N"])}
    J["kontrol_sayi"] = {}
    for (N, zd), k in K.groupby(["N", "zd"]):
        c = k.groupby(["ay", "kova"]).size()
        J["kontrol_sayi"][f"{zd}|N={N}"] = {"bar": int(len(k)), "hisse": int(k.sembol.nunique()), "hucre": int(len(c)), "hucre_ortanca": float(c.median()),
                                            "hucre_10_alti": int((c < esen).sum()), "KP_genel": float((k.sinif5 == 0).mean()),
                                            "ZP_genel": float((k.sinif5 == 1).mean()), "kova": {int(a): int(b) for a, b in k.groupby("kova").size().items()}}
    return J, M


def bt2_kos() -> Dict[str, Any]:
    kapi = bt2_kapi_on_kayit()
    S, K, ist = bt2_tara()
    olay_s = ["N", "grup", "zd", "sembol", "s", "e", "b1", "b1s", "b2", "b2s", "t1", "t", "s_tarih", "e_tarih", "b1_tarih", "b1s_tarih", "b2_tarih",
              "b2s_tarih", "t1_tarih", "t_tarih", "dip", "deger20", "kapi_dd2", "kapi_zirve_yas", "kapi_r1y", "daralma_sira", "sikisma"]
    _pkl_yaz(bt2_hy("olay"), S[olay_s].copy())
    J, M = bt2_analiz(S, K)
    sat = M[["N", "grup", "zd", "sembol", "s", "e", "t1", "t", "t_tarih", "E", "C_t1", "C_t", "sinif5", "sinif10", "R15", "dd", "kova", "ay", "KPk", "ZPk",
             "es_n", "daralma_sira", "donem", "yol_bar"]].rename(columns={"es_n": "es_hucre_n"})
    _pkl_yaz(bt2_hy("satir"), sat)
    _pkl_yaz(bt2_hy("kontrol"), K)
    J.update({"surum": BT2_SURUM, "ayar": BT2_OLCUM_AYAR, "cetvel_ayar": BTS.BTS_AYAR, "dedektor_bt2_ayar": B.BT2_AYAR, "kapi": kapi, "ist": ist,
              "git_sha": bt2_git_sha(), "kod_sha": B.bt_dosya_sha(BT2_YOL["kod"]), "cetvel_kod_sha": B.bt_dosya_sha(BTS.BTS_YOL["kod"]),
              "dedektor_sha": B.bt_kod_sha(), "dedektor_ayar_sha": B.bt_ayar_sha(), "olay_sha": B.bt_dosya_sha(bt2_hy("olay")),
              "satir_sha": B.bt_dosya_sha(bt2_hy("satir")), "kontrol_sha": B.bt_dosya_sha(bt2_hy("kontrol")), "zaman": time.strftime("%Y-%m-%d %H:%M:%S")})
    B.bt_jyaz(BT2_YOL["json"], J)
    bt2log.info("kararlar: %s | emare %s", J["karar"], J["emare"])
    return J


# ================================================================ 4) ÖZ DENETİM (ayrı kod: el döngüsüyle bant, S-N, kapı ve sınıf)
def _el_orta(C: np.ndarray, k: int) -> float:
    return float(np.mean(C[k - 19:k + 1])) if k >= 19 else float("nan")


def _el_kapi(H: np.ndarray, C: np.ndarray, i: int, zd: str) -> bool:
    a = {"gunluk": (500, 120, 250), "haftalik": (104, 26, 52)}[zd]
    lo = max(0, i - a[0]); seg = H[lo:i]
    if len(seg) < 1 or i - a[2] < 0:
        return False
    j = lo + int(np.argmax(seg))
    return bool(C[i] / seg.max() - 1 <= -0.5 and i - j >= a[1] and C[i] / C[i - a[2]] - 1 <= -0.3)


def bt2_oz(k: int = 5) -> Dict[str, Any]:
    O_ = pd.read_pickle(bt2_hy("olay")); S = pd.read_pickle(bt2_hy("satir")); K = pd.read_pickle(bt2_hy("kontrol"))
    V = B.bt_veri(); rng = np.random.default_rng(BTS.BTS_AYAR["tohum"] + 11); out: Dict[str, Any] = {"sn": [], "gelecek": []}
    S2 = S[(S.grup == "V1") & S.N.isin([3, 5])]
    sec = S2.iloc[rng.choice(len(S2), k, replace=False)]
    for _, r in sec.iterrows():
        o = O_[(O_.N == r.N) & (O_.grup == r.grup) & (O_.zd == r.zd) & (O_.sembol == r.sembol) & (O_.t == r.t)].iloc[0]
        d = V[r.sembol]; w = d if r.zd == "gunluk" else B.bt_haftalik(d)
        C = w.Close.to_numpy(float); H = w.High.to_numpy(float); b2s = int(o.b2s); N = int(r.N)
        t_el = None
        for kk in range(b2s + N, min(b2s + 15, len(C) - 1) + 1):
            if all(C[j] > _el_orta(C, j) for j in range(kk - N + 1, kk + 1)):
                t_el = kk; break
        t1_el = next(j for j in range(b2s + 1, len(C)) if C[j] > _el_orta(C, j))
        t_tar = w.index[int(r.t)]; son_tar = w.index[int(r.t) + 15]
        yol = d.loc[(d.index > t_tar) & (d.index <= son_tar)] if r.zd == "haftalik" else d.loc[d.index > t_tar].iloc[:15]
        E = float(yol.Open.iloc[0]); sinif = 3
        for _, bar in yol.iterrows():
            k5 = bar.High >= 1.05 * E; z5 = bar.Low <= 0.95 * E
            if k5 and z5:
                sinif = 2; break
            if k5:
                sinif = 0; break
            if z5:
                sinif = 1; break
        out["sn"].append({"N": N, "zd": r.zd, "sembol": r.sembol, "t_tarih": str(r.t_tarih.date()), "t_satir": int(r.t), "t_el": t_el, "t1_satir": int(o.t1),
                          "t1_el": int(t1_el), "kapi_el": _el_kapi(H, C, int(o.s), r.zd), "E_el": E, "E_satir": float(r.E), "sinif_el": sinif,
                          "sinif_satir": int(r.sinif5), "esit": bool(t_el == int(r.t) and t1_el == int(o.t1) and _el_kapi(H, C, int(o.s), r.zd)
                                                                     and sinif == int(r.sinif5) and abs(E - r.E) < 1e-9)})
    # geleceğe bakma: olay t'ye kadar kesik seride aynı olay; kontrol u'ya kadar kesik seride dd / orta / likidite / kapı aynı
    for _, o in O_.sample(10, random_state=3).iterrows():
        d = B.bt_seri(V[o.sembol], o.zd); t = int(o.t)
        k_ = [x for x in B.bt_tespit(d.iloc[:t + 1], o.zd, filtre=False, s_kalici=int(o.N), buyuk_dusus=True,
                                     dip_kip="kirik" if o.grup == "V2" else "korundu") if x["t"] == t]
        es = bool(k_ and all(k_[0][c] == o[c] for c in ("s", "e", "b1", "b1s", "b2", "b2s", "t1")))
        gen_a = B.bt_bant(d.Close.to_numpy(float))["gen"]; gen_b = B.bt_bant(d.iloc[:int(o.e) + 1].Close.to_numpy(float))["gen"]
        ds = bool(np.isclose(bt2_daralma_sira(gen_a, int(o.e), o.zd), bt2_daralma_sira(gen_b, int(o.e), o.zd), equal_nan=True))
        out["gelecek"].append({"tip": "olay", "N": int(o.N), "zd": o.zd, "sembol": o.sembol, "i": t, "esit": bool(es and ds)})
    for _, r in K.sample(10, random_state=4).iterrows():
        d = B.bt_seri(V[r.sembol], r.zd); i = int(r.u)
        def olc(x: pd.DataFrame) -> Tuple[float, ...]:
            H, C = x.High.to_numpy(float), x.Close.to_numpy(float)
            hm = pd.Series(H).rolling(BTS.BTS_AYAR["dd_geri"][r.zd]).max().shift(1).to_numpy()
            return (C[i] / hm[i] - 1, B.bt_bant(C)["orta"][i], pd.Series(x["Deger"].to_numpy(float)).rolling(20).mean().to_numpy()[i],
                    float(B.bt_buyuk_dusus(H, C, i, r.zd)[3]))
        a = olc(d); b = olc(d.iloc[:i + 1])
        out["gelecek"].append({"tip": "kontrol", "N": int(r.N), "zd": r.zd, "sembol": r.sembol, "i": i,
                               "esit": bool(np.allclose(a, b, equal_nan=True) and abs(a[0] - r.dd) < 1e-9 and a[3] == 1.0)})
    out["tum_sn_esit"] = all(x["esit"] for x in out["sn"]); out["tum_gelecek_esit"] = all(x["esit"] for x in out["gelecek"])
    B.bt_jyaz(bt2_hy("oz"), out)
    if not (out["tum_sn_esit"] and out["tum_gelecek_esit"]):
        raise BT2Hata(f"öz denetim tutmadı: {out}")
    return out


# ================================================================ 5) RAPOR
def _y(x: Any) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"%{100 * x:.1f}".replace(".", ",")


def _p(x: Any) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{100 * x:+.1f}".replace(".", ",")


def _f(x: Any) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{x:.2f}".replace(".", ",")


def bt2_rapor() -> str:
    J = json.load(open(BT2_YOL["json"], encoding="utf-8")); I = J["ist"]
    L_: List[str] = ["# BT-2 — SONUÇ (2 Aralık 2026): büyük düşüş kapısı zorunlu + S'de art arda N kapanış", "",
                     f"Ön kayıt: BT2_ON_KAYIT.md (commit 0bb29ab; ölçümden önce). Kod git sha {J['git_sha'][:12]}; ölçüm kodu sha {J['kod_sha'][:12]}; "
                     f"dedektör sha {J['dedektor_sha'][:12]}; olay dosyası sha {J['olay_sha'][:12]}; koşu {J['zaman']}.",
                     "Okuma sınırı: sonuç 'dedektörün (BT-2) bulduğu bölgeler' içindir. Cemal'in görsel onayı eski S ile alındı (kapılı sayfalarda %92 ✓); "
                     "S-N için ayrı onay yok. Yalnız ABD; yaşayan evren (batanlar yok); 2023+ bakılmadı.", "",
                     "## 1. Sayılar ve huni", "",
                     f"Hisse {I['hisse']}; hisse hatası {I['hata']}; kapısız eski V1 yeniden üretimi bt_olay.pkl ile birebir: {I['eski_v1_esit']}; süre {I['sure_sn']} sn.", "",
                     "Huni (V1, b1 dönem içinde; kapılı aday = soba + büyük düşüş kapısı + (1) + (2) + dip korundu; sonra S-N bulunan; sonra dönem / 15 bar / likidite; sonra çakışmasız):", "",
                     "| zaman dilimi | N | soba | büyük düşüş kapısı | (1) | (2) | dip korundu (kapılı aday) | S-N bulundu | likidite / dönem | çakışmasız |", "|---|---|---|---|---|---|---|---|---|---|"]
    for zd in B.BT_ZD:
        for N in BT2_OLCUM_AYAR["N"]:
            h = I["huni"].get(f"{zd}|{N}", {})
            L_.append(f"| {zd} | {N} | {h.get('soba', 0)} | {h.get('buyuk_dusus', 0)} | {h.get('b1', 0)} | {h.get('b2', 0)} | {h.get('dip', 0)} | {h.get('t', 0)} | "
                      f"{h.get('likidite', 0)} | {h.get('cakismasiz', 0)} |")
    L_ += ["", "Not: huni sayaçları dönem içindeki b1'e göre sayılır; likidite / dönem süzgeci t'ye göredir (Ç292 huni kuralı).", "",
           "Olay sayısı (çakışmasız; eşsizler dahil): " + "; ".join(f"{k} {v}" for k, v in sorted(J["olay_sayi"].items())), "",
           "V2 (N = 3): " + "; ".join(f"{k.split('|')[0]} önce {v['v2_once']} / V1 ile kesişen atıldıktan sonra {v['v2']}" for k, v in I["huni"].items() if k.endswith("V2once")), "",
           "Kontrol barları (kapılı, orta üstü koşusunun tam N'inci barı): " + "; ".join(
               f"{k} bar {v['bar']}, hisse {v['hisse']}, eş hücre {v['hucre']} (ortanca {v['hucre_ortanca']:.0f}; < 10: {v['hucre_10_alti']}), genel KP {_y(v['KP_genel'])} / ZP {_y(v['ZP_genel'])}"
               for k, v in sorted(J["kontrol_sayi"].items())), "",
           "## 2. Denetim (a) ve (b)", ""]
    try:
        A = json.load(open(bt2_hy("kapi"), encoding="utf-8"))
        L_.append(f"(a) Eski V1 olaylarında ({A['satir_olay']} satır) dedektörün kapı bayrağı sat_kapi.pkl KAPI sütunuyla: eşleşen {A['eslesen']}, KAPI eşit {A['KAPI_esit']}, "
                  f"dd2 / zirve yaşı / r1y eşit {A['dd2_esit']} / {A['yas_esit']} / {A['r1y_esit']}; birebir: {A['birebir']}; kapılı {A['kapili']}.")
    except (OSError, ValueError) as ex:
        L_.append(f"(a) denetim dosyası okunamadı: {ex}")
    for zd, v in I["denetim_b"].items():
        L_.append(f"(b) {zd}: N = 1 + kapı (kapı ham listede, çakışmadan önce) {v['N1_kapili_yeni']}; Ç294 (önce çakışma, sonra kapı) {v['c294_kapili']} "
                  f"(yeniden hesap {v['eski_kapili_yeniden']}); ortak {v['ortak']}; yalnız yeni {v['yalniz_yeni']}; yalnız eski {v['yalniz_eski']}.")
    L_ += ["", "## 3. Hücre tablosu (±%5, 15 mum; eşli kontrol = aynı zaman dilimi x N x takvim ayı x düşüş kovası; kontrol de kapılı)", "",
           "| N | grup | zaman dilimi | dönem | n | eşsiz | KP | KPk | Fark_K [%95 GA] | ZP | ZPk | Fark_Z [%95 GA] | güç | TUTAR |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        if h["n"] >= 2:
            L_.append(f"| {h['N']} | {h['grup']} | {h['zd']} | {BT2_DONEM_AD[h['donem']]} | {h['n']} | {h['esiz']} | {_y(h['KP'])} | {_y(h['KPk'])} | "
                      f"{_p(h['Fark_K'])} [{_p(h['GA_K'][0])}; {_p(h['GA_K'][1])}] | {_y(h['ZP'])} | {_y(h['ZPk'])} | {_p(h['Fark_Z'])} [{_p(h['GA_Z'][0])}; {_p(h['GA_Z'][1])}] | "
                      f"{_f(h['guc'])} | {'EVET' if h['tutar'] else 'HAYIR'} |")
        else:
            L_.append(f"| {h['N']} | {h['grup']} | {h['zd']} | {BT2_DONEM_AD[h['donem']]} | {h['n']} | {h['esiz']} | - | - | - | - | - | - | - | HAYIR |")
    L_ += ["", "## 4. Kararlar (ön kayıttaki kural; eşik değişmedi)", "", f"- ANA (V1, günlük, N = 3): **{J['karar_ana']}**"]
    for k, v in J["karar"].items():
        L_.append(f"- {k}: {v}" + (" (N = 1: bilgi, karar değil)" if k.endswith("N=1") else ""))
    L_.append(f"- EMARE kuralı (yalnız N = 5 tutarsa): {J['emare']}")
    L_ += ["", "## 5. Plasebo (her olay yerine eş hücresinden rastgele kapılı kontrol barı; 200 set)", "",
           "| N | grup | zaman dilimi | dönem | plasebo ort. | sd | %5 / %95 | gerçek Fark_K sırası |", "|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        if "plasebo" in h:
            p = h["plasebo"]
            L_.append(f"| {h['N']} | {h['grup']} | {h['zd']} | {BT2_DONEM_AD[h['donem']]} | {_p(p['ort'])} | {_p(p['sd'])} | {_p(p['p5'])} / {_p(p['p95'])} | {_y(p['gercek_sira'])} |")
    L_ += ["", "## 6. Bilgi satırları (karar değil)", "", "### 6a. ±%10 ve R15", "",
           "| N | grup | zaman dilimi | dönem | KP10 | KP10k | ZP10 | ZP10k | R15 ort. | R15 ortanca | eş R15 ort. | R15 eşli fark ort. / ortanca |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h in J["hucre"]:
        if h["n"] >= 2:
            R = h["R15"]
            L_.append(f"| {h['N']} | {h['grup']} | {h['zd']} | {BT2_DONEM_AD[h['donem']]} | {_y(h['KP10'])} | {_y(h['KP10k'])} | {_y(h['ZP10'])} | {_y(h['ZP10k'])} | "
                      f"{_p(R['ort'])} | {_p(R['ortanca'])} | {_p(R['es_ort'])} | {_p(R['fark_ort'])} / {_p(R['fark_ortanca'])} |")
    L_ += ["", "### 6b. Geç giriş maliyeti (eşi olan V1 olayları; E = t+1 açılışı; t1 = ilk orta üstü kapanış)", "",
           "| zaman dilimi | N | n | E / Close[t1] − 1 ortanca | E / Close[t] − 1 ortanca | t − t1 ortanca (bar) |", "|---|---|---|---|---|---|"]
    for k, v in J["bilgi"]["gec_giris"].items():
        zd, N = k.split("|")
        L_.append(f"| {zd} | {N[2:]} | {v['n']} | {_p(v['E_t1_kapanis_ortanca'])} | {_p(v['E_t_kapanis_ortanca'])} | {v['t_t1_bar_ortanca']:.0f} |")
    L_ += ["", "### 6c. Daralma (soba sonu genişliğinin önceki 120 günlük / 52 haftalık bardaki sırası; eşi olan V1; iki dönem birlikte)", "",
           "| N | zaman dilimi | daralma | n | KP | KPk | Fark_K |", "|---|---|---|---|---|---|---|"]
    for r in J["bilgi"]["daralma"]:
        L_.append(f"| {r['N']} | {r['zd']} | {r['daralma']} | {r['n']} | {_y(r.get('KP'))} | {_y(r.get('KPk'))} | {_p(r.get('Fark_K'))} |")
    L_ += ["", "Düşüş kovası dağılımı (t'de; 0: dd <= −0,70; 1: (−0,70, −0,50]; 2: (−0,50, −0,30]; 3: > −0,30): " + "; ".join(f"{k} {v}" for k, v in sorted(J["olay_kova"].items())), ""]
    L_ += ["## 7. KONTROL LİSTESİ", "", "Ön kayıttaki tablo (BT2_ON_KAYIT.md) aynen geçerli; kapı kos başında IZ_KARNE.ik_kontrol_kapisi ile açıldı "
           f"({J['kapi']['n']} madde; ön kayıt sha {J['kapi']['onkayit_sha'][:12]}).", ""]
    try:
        Z = json.load(open(bt2_hy("oz"), encoding="utf-8"))
        L_.append(f"Öz denetim (bt2_oz.json): 5 rastgele olayın S-N barı, t1, kapı ve sınıfı ayrı kodla: {'hepsi eşit' if Z['tum_sn_esit'] else 'EŞİT DEĞİL'}; "
                  f"geleceğe bakma (10 olay kesik seride aynı olay + daralma; 10 kontrol kesik seride dd / orta / likidite / kapı): {'hepsi eşit' if Z['tum_gelecek_esit'] else 'EŞİT DEĞİL'}.")
    except (OSError, ValueError):
        L_.append("Öz denetim: henüz koşmadı.")
    L_ += ["", "## 8. HATA", "", "(koşu sonrası ana modele / alt ajana ait notlar aşağıya eklenir)", ""]
    metin = "\n".join(L_) + "\n"
    B.bt_yaz(BT2_YOL["rapor"], metin)
    return metin


def _cakisma_kontrol_bt2(_once=_CK_ONCE_BT2, _dosya="bt2_olcum.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bt2()


def _bt2_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="bt2_olcum")
    ap.add_argument("komut", choices=["kapi", "kos", "oz", "rapor"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "kapi":
            print(json.dumps(B._bt_json(bt2_kapi_denetim()), ensure_ascii=False, indent=1))
        elif a.komut == "kos":
            J = bt2_kos(); print(json.dumps(B._bt_json({"karar": J["karar"], "emare": J["emare"], "denetim_b": J["ist"]["denetim_b"]}), ensure_ascii=False, indent=1))
        elif a.komut == "oz":
            Z = bt2_oz(); print(json.dumps(B._bt_json({"tum_sn_esit": Z["tum_sn_esit"], "tum_gelecek_esit": Z["tum_gelecek_esit"]}), ensure_ascii=False, indent=1))
        elif a.komut == "rapor":
            print(bt2_rapor())
    except (BT2Hata, BTS.BTSHata, B.BTHata, RuntimeError) as ex:
        bt2log.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_bt2_ana())
