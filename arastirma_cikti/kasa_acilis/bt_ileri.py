"""bt_ileri — KASA AÇILIŞI (2 Aralık 2026): BT_ILERI (soba ileri testi) ve BT_RUZGAR (sektör rüzgârı varken soba).

Ana ön kayıt: arastirma_cikti/kasa/KASA_ACILIS_20261202_ON_KAYIT.md (commit 006761f). Alt ön kayıt: BT_ILERI_ON_KAYIT.md (bu klasör).
Tanım ve cetvel BT2_ON_KAYIT.md ile AYNEN: dedektör BOLLINGER_TOPARLANMA.bt_tespit_dizi (s_kalici, buyuk_dusus, daralma_orani), cetvel /
eşleme / bootstrap / güç / plasebo bt_sonrasi.py (bts_yol, bts_sinif, bts_kova, bts_esle, bts_hucre, bts_boot_ort, bts_guc, bts_plasebo).
Mevcut modüller DEĞİŞMEZ; yalnız içe alınır. Bu sürücü yalnız günlük mum (bt2 ANA kararı günlük).
  A  BT_ILERI : BT-2 N = 1 (kapılı; bilgi), BT-2D N = 3 (ANA), BT-2D N = 5 (bilgi); t 2023-01-01 .. (15 mumu 2026-08-31 içinde);
               hücreler 2023-24 / 2025-26; eş hücre ay x düşüş kovası (x N); BT-2D kontrolleri DOk <= 0,50.
  B  BT_RUZGAR: BT-2 N = 1 (kapılı) 2016-2026 (2016-22 olayları açık veri listesinden, bt2_olay.pkl); rüzgâr bayrağı D9_YENIDEN.d9_ruzgar_panel
               (D9 evreni OC.oc_veri ABD + sektor_ABD.csv) t kapanışında; kontrol = N = 1 kontrol barlarından u'da rüzgâr VAR; eş = takvim çeyreği.
Komutlar:  python arastirma_cikti/kasa_acilis/bt_ileri.py hazirla   tam seri kopyası (V_ABD2 -> açık evren, 2015-01-01 .. 2026-08-31) + eşitlik denetimi
           python arastirma_cikti/kasa_acilis/bt_ileri.py say       AŞAMA 1: tutarlılık + sayım (sonuç / sınıf HESAPLANMAZ)
           python arastirma_cikti/kasa_acilis/bt_ileri.py kos [--sahte]   AŞAMA 2: ölçüm (önce IZ_KARNE kontrol kapısı); --sahte: sonuç sütunları
                                                                      karıştırılır, çıktılar scratchpad'e, ekrana sonuç basılmaz (kod yolu denemesi)
           python arastirma_cikti/kasa_acilis/bt_ileri.py rapor     BT_ILERI_RAPOR.md (json'dan)
Colab: exec(open(...).read()) (kod değiştiyse çalışma zamanını yeniden başlat).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BI = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BI_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(os.getcwd(), "arastirma_cikti", "kasa_acilis")
BI_KOK = os.path.abspath(os.path.join(BI_DIZIN, "..", ".."))
BI_BT_DIZIN = os.path.join(BI_KOK, "arastirma_cikti", "bollinger_toparlanma")
for _p in (BI_KOK, BI_BT_DIZIN):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import BOLLINGER_TOPARLANMA as B  # noqa: E402
import bt_sonrasi as BTS  # noqa: E402

bilog = logging.getLogger("col.bt_ileri")
if not bilog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bt_ileri: %(message)s", "%H:%M:%S"))
    bilog.addHandler(_h)
    bilog.setLevel(logging.INFO)
    bilog.propagate = False


class BIHata(RuntimeError):
    """Durdurucu hata (kesik aşımı, tutarlılık, kapı, şema)."""


BI_SURUM = "bt_ileri v1.0 (2026-12-02): kasa açılışı BT_ILERI + BT_RUZGAR (BT-2 / BT-2D dedektörü, Ç293 cetveli, yeni karar kuralı)"

# ================================================================ AYAR (SABİT; ana ön kayıt + alt ön kayıt)
BI_AYAR: Dict[str, Any] = {
    "zd": "gunluk",
    "tanimlar": [["BT-2", 1], ["BT-2D", 3], ["BT-2D", 5]], "ana": ["BT-2D", 3],
    "seri_bas": "2015-01-01", "olay_bas": "2016-01-01", "acik_son": "2022-12-31", "ileri_bas": "2023-01-01", "kesik": "2026-08-31",
    "A_hucre": {"2023-24": [2023, 2024], "2025-26": [2025, 2026]},
    "B_hucre": {"2016-19": [2016, 2019], "2020-22": [2020, 2022], "2023-24": [2023, 2024], "2025-26": [2025, 2026]},
    "n_hucre": 30, "etki": 0.05, "B_dur": 60, "z_donem": 1.96,
    "is_sayisi": 2, "sahte_tohum": 20261202,
}
BI_YOL = {"onkayit": os.path.join(BI_DIZIN, "BT_ILERI_ON_KAYIT.md"), "kod": os.path.join(BI_DIZIN, "bt_ileri.py"),
          "ana_onkayit": os.path.join(BI_KOK, "arastirma_cikti", "kasa", "KASA_ACILIS_20261202_ON_KAYIT.md"),
          "json": os.path.join(BI_DIZIN, "bt_ileri.json"), "sayim": os.path.join(BI_DIZIN, "bt_ileri_sayim.json"),
          "rapor": os.path.join(BI_DIZIN, "BT_ILERI_RAPOR.md"), "bt2_json": os.path.join(BI_BT_DIZIN, "bt2.json"),
          "ham": os.environ.get("BI_HAM", "/root/.kasa/ham/kasa_acilis"), "v2": "/root/.kasa/ham/veri3/V_ABD2.pkl",
          "acik": "/tmp/mum_izi/acik/V_ABD.pkl", "bt2_olay": "/root/.kasa/ham/bollinger_toparlanma/bt2_olay.pkl",
          "sahte": "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/ka/sahte"}
BI_DOSYA = {"satir": "bt_ileri_satir.pkl", "kontrol": "bt_ileri_kontrol.pkl", "olay": "bt_ileri_olay.pkl", "tam_bilgi": "tam_bilgi.json",
            "oz": "bt_ileri_oz.json"}
BI_TAM = os.path.join(BI_YOL["ham"], "tam")                                   # yükleyiciye verilen kopya klasörü (V_ABD.pkl)


def bi_hy(ad: str, kok: Optional[str] = None) -> str:
    return os.path.join(kok or BI_YOL["ham"], BI_DOSYA[ad])


def _pkl_yaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yol + ".tmp", yol)


def bi_git_sha() -> str:
    try:
        return subprocess.run(["git", "-C", BI_KOK, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception as ex:                                                  # git yoksa koşu durmaz; json'a 'yok'
        bilog.warning("git sha okunamadı: %s", ex)
        return "yok"


def bi_git_izli(yol: str) -> Dict[str, Any]:
    """Dosya git'te işlenmiş ve değişmemiş mi (bilgi; ön kayıt sırası denetimi ana modelde)."""
    try:
        r1 = subprocess.run(["git", "-C", BI_KOK, "log", "-1", "--format=%H %cI", "--", yol], capture_output=True, text=True, timeout=10).stdout.strip()
        r2 = subprocess.run(["git", "-C", BI_KOK, "status", "--porcelain", "--", yol], capture_output=True, text=True, timeout=10).stdout.strip()
        return {"son_commit": r1 or None, "degisik": bool(r2)}
    except Exception as ex:
        return {"hata": str(ex)}


# ================================================================ 1) VERİ: tam seri kopyası + yükleyici
def bi_veri_hazirla() -> Dict[str, Any]:
    """V_ABD2 -> açık evrenin sembolleri, 2015-01-01 .. 2026-08-31 (özgün dosya değişmez). Açık kopyayla <= 2022 barlarının eşitliği sayılır."""
    hedef = os.path.join(BI_TAM, "V_ABD.pkl"); bilgi_yol = bi_hy("tam_bilgi")
    if os.path.exists(hedef) and os.path.exists(bilgi_yol):
        return json.load(open(bilgi_yol, encoding="utf-8"))
    t0 = time.time()
    A = pd.read_pickle(BI_YOL["acik"]); A = A["veri"] if isinstance(A, dict) and "veri" in A else A
    V2 = pd.read_pickle(BI_YOL["v2"]); V2 = V2["veri"] if isinstance(V2, dict) and "veri" in V2 else V2
    bas, kes, acs = pd.Timestamp(BI_AYAR["seri_bas"]), pd.Timestamp(BI_AYAR["kesik"]), pd.Timestamp(BI_AYAR["acik_son"])
    out: Dict[str, pd.DataFrame] = {}; esit = 0; esit_degil: List[str] = []; yok: List[str] = []
    for s, a in A.items():
        if s not in V2:
            yok.append(s); continue
        v = V2.pop(s); ix = pd.DatetimeIndex(v.index)                       # bellek: kaynak sözlükten çıkarılır (özgün dosya değişmez)
        v.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize().astype("datetime64[ns]")
        v = v[(v.index >= bas) & (v.index <= kes)]
        out[s] = v
        a2 = a.copy(); a2.index = pd.DatetimeIndex(a2.index).astype("datetime64[ns]")
        vv = v[v.index <= acs][list(a2.columns)]
        if a2.index.equals(vv.index) and np.array_equal(a2.to_numpy(float), vv.to_numpy(float), equal_nan=True):
            esit += 1
        else:
            esit_degil.append(s)
    disari = sorted(V2)                                                      # kalanlar = açık evrende olmayanlar
    ilk = pd.Series({s: pd.DatetimeIndex(V2[s].index).min() for s in disari}) if disari else pd.Series(dtype="datetime64[ns]")
    del A, V2
    en_gec = max(d.index.max() for d in out.values())
    assert en_gec <= kes, f"KESİK AŞIMI {en_gec}"
    os.makedirs(BI_TAM, exist_ok=True)
    _pkl_yaz(hedef, out)
    J = {"kaynak": BI_YOL["v2"], "kaynak_sha": B.bt_dosya_sha(BI_YOL["v2"]), "acik_sha": B.bt_dosya_sha(BI_YOL["acik"]), "hisse": len(out),
         "acik_ile_esit_2022": esit, "esit_degil": esit_degil[:50], "esit_degil_n": len(esit_degil), "v2de_yok": yok,
         "evren_disi_v2": len(disari), "evren_disi_ilk_yil": {int(k): int(v) for k, v in ilk.dt.year.value_counts().sort_index().items()} if len(ilk) else {},
         "en_gec": str(en_gec.date()), "kopya_sha": B.bt_dosya_sha(hedef), "sure_sn": round(time.time() - t0, 1)}
    B.bt_jyaz(bilgi_yol, J)
    if esit_degil:
        raise BIHata(f"tam seri <= 2022 açık kopyayla eşit değil: {len(esit_degil)} hisse ({esit_degil[:5]})")
    bilog.info("tam seri kopyası: %d hisse, <= 2022 açıkla birebir %d; en geç %s", len(out), esit, J["en_gec"])
    return J


def bi_veri() -> Dict[str, pd.DataFrame]:
    """B.bt_veri ile aynı süzgeç (MUM_IZI.mi_veri -> OLCU_SINAMA.os_veri; H > L, V > 0, L > 0, sonlu OHLC), kesik 2026-08-31."""
    import MUM_IZI as MI
    bi_veri_hazirla()
    V = MI.mi_veri("ABD", BI_TAM)["V"]
    kes = pd.Timestamp(BI_AYAR["kesik"]); out: Dict[str, pd.DataFrame] = {}; atilan = 0
    for s, d in V.items():
        if d is None or not len(d):
            continue
        if d.index.max() > kes:
            raise BIHata(f"{s}: KESİK AŞIMI {d.index.max().date()}")
        d = d[["Open", "High", "Low", "Close", "Volume"] + (["Kur"] if "Kur" in d.columns else [])].copy()
        ok = (d.High > d.Low) & (d.Volume > 0) & np.isfinite(d[["Open", "High", "Low", "Close"]]).all(axis=1) & (d.Low > 0)
        atilan += int((~ok).sum())
        d = d[ok]
        if "Kur" not in d.columns:
            d["Kur"] = 1.0
        d["Deger"] = d.Close * d.Volume * d.Kur
        out[s] = d.sort_index()
    bilog.info("ABD tam seri: %d hisse (geçersiz bar atıldı: %d)", len(out), atilan)
    return out


# ================================================================ 2) TESPİT (bt_tespit'in süzgeci, dönem parametreli)
def bi_tespit(d: pd.DataFrame, zd: str, bas: pd.Timestamp, son: pd.Timestamp, **kw: Any) -> List[Dict[str, Any]]:
    """B.bt_tespit(filtre=True) ile AYNI süzgeç; yalnız dönem [bas, son] parametre (BT_AYAR['donem'] 2016-2022 sabit olduğu için).
    Sıra: ham liste (kapı / DO ham listede) -> dönem, t sonrası >= 15 bar (yalnız sayı), likidite, fiyat -> çakışma ayıklaması."""
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    ham = B.bt_tespit_dizi(O, H, L, C, zd, **kw)
    A = B.BT_AYAR; Lq = A["likidite"]; n = len(d); tar = d.index
    deg = pd.Series(d["Deger"].to_numpy(float)).rolling(Lq["geri"]).mean().to_numpy()
    kal = []
    for o in ham:
        t = o["t"]
        if not (bas <= tar[t] <= son):
            continue
        if n - 1 - t < A["sonra_en_az"]:
            continue
        if not (np.isfinite(deg[t]) and deg[t] >= Lq[zd] and C[t] >= Lq["fiyat_en_az"]):
            continue
        kal.append(dict(o, deger20=float(deg[t])))
    return B.bt_cakisma_ayikla(kal)


def _aralik_maske(n: int, olaylar: List[Dict[str, Any]]) -> np.ndarray:
    m = np.zeros(n + 1, int)
    for o in olaylar:
        m[o["s"]] += 1; m[o["t"] + 1] -= 1
    return np.cumsum(m)[:n] > 0


_V: Dict[str, pd.DataFrame] = {}
_SONUC = False


def bi_hisse(sem: str) -> Dict[str, Any]:
    """Bir hisse (günlük): üç tanımın olayları + N = 1 / 3 / 5 kontrol barları. _SONUC False ise sonuç yolu (E, sınıf, R15) HESAPLANMAZ."""
    d = _V[sem]; A = BTS.BTS_AYAR; BA = B.BT_AYAR; zd = BI_AYAR["zd"]
    res: Dict[str, Any] = {"olay": [], "kontrol": [], "hata": None, "acik_n": 0}
    try:
        if len(d) < BA["on_kosul"]["geri"][zd] + 40:
            return res
        bas, son = pd.Timestamp(BI_AYAR["olay_bas"]), pd.Timestamp(BI_AYAR["kesik"])
        n = len(d); tar = d.index; don = (tar >= bas) & (tar <= son)
        res["acik_n"] = int((tar <= pd.Timestamp(BI_AYAR["acik_son"])).sum())
        O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
        ham: List[Dict[str, Any]] = []
        for N in (1, 3, 5):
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
        kos = np.zeros(n, int)
        for i in range(n):
            kos[i] = (kos[i - 1] + 1 if i > 0 else 1) if ust[i] else 0
        for tn, N in BI_AYAR["tanimlar"]:
            liste = bi_tespit(d, zd, bas, son, s_kalici=N, buyuk_dusus=True, daralma_orani=(tn == "BT-2D"))
            if not liste:
                continue
            t = np.array([o["t"] for o in liste])
            if (t + A["ufuk"] > n - 1).any():
                raise BIHata(f"{sem}: t sonrası 15 bar yok")
            if _SONUC:
                b, s_ = BTS.bts_yol(tar, zd, tar, t); E = O[b]
                s5, R = BTS.bts_sinif(H, L, C, b, s_, E, A["hedef"]); s10, _ = BTS.bts_sinif(H, L, C, b, s_, E, A["hedef10"])
            for i, o in enumerate(liste):
                ti = int(o["t"])
                r = {"tanim": tn, "N": N, "grup": "V1", "zd": zd, "sembol": sem}
                for k in ("s", "e", "b1", "b1s", "b2", "b2s", "t1", "t"):
                    r[k] = int(o[k]); r[f"{k}_tarih"] = tar[int(o[k])]
                r.update({"dip": float(o["dip"]), "deger20": float(o["deger20"]), "kapi_dd2": o["kapi_dd2"], "kapi_zirve_yas": o["kapi_zirve_yas"],
                          "kapi_r1y": o["kapi_r1y"], "DO": float(o["DO"]), "sikisma": float(o["sikisma"]), "C_t1": float(C[int(o["t1"])]),
                          "C_t": float(C[ti]), "dd": float(dd[ti]), "kova": int(BTS.bts_kova(np.array([dd[ti]]))[0]),
                          "ay": str(tar[ti].to_period("M")), "ceyrek": str(tar[ti].to_period("Q")),
                          "son_alti": bool(ti > res["acik_n"] - 1 - BA["sonra_en_az"])})   # açık veride '15 bar sonra' yetmezdi
                if _SONUC:
                    r.update({"E": float(E[i]), "sinif5": int(s5[i]), "sinif10": int(s10[i]), "R15": float(R[i]), "yol_bar": int(s_[i] - b[i])})
                res["olay"].append(r)
        for N in (1, 3, 5):
            with np.errstate(invalid="ignore"):
                onceki = np.r_[np.zeros(N, bool), C[:-N] <= orta[:-N]] if n > N else np.zeros(n, bool)
                aday = ((kos == N) & onceki & np.isfinite(deg) & (deg >= BA["likidite"][zd]) & (C >= BA["likidite"]["fiyat_en_az"])
                        & (idx <= n - 1 - A["ufuk"]) & (idx >= A["kontrol_en_az_bar"][zd]) & ~olay_ic & don & np.isfinite(dd))
            u_ = [int(u) for u in np.flatnonzero(aday) if B.bt_buyuk_dusus(H, C, int(u), zd)[3]]
            if not u_:
                continue
            u = np.array(u_, int)
            DOk = np.array([B.bt_daralma_orani_kontrol(gen, int(x)) for x in u])
            k = {"N": N, "zd": zd, "sembol": sem, "u": u, "tarih": tar[u], "DOk": DOk, "dd": dd[u], "kova": BTS.bts_kova(dd[u]),
                 "ay": tar[u].to_period("M").astype(str), "ceyrek": tar[u].to_period("Q").astype(str)}
            if _SONUC:
                b, s_ = BTS.bts_yol(tar, zd, tar, u); E = O[b]
                s5, R = BTS.bts_sinif(H, L, C, b, s_, E, A["hedef"]); s10, _ = BTS.bts_sinif(H, L, C, b, s_, E, A["hedef10"])
                k.update({"E": E, "sinif5": s5, "sinif10": s10, "R15": R, "yol_bar": s_ - b})
            res["kontrol"].append(pd.DataFrame(k))
    except BIHata:
        raise
    except Exception as ex:                                                  # tek hisse hatası sayılır ve loglanır
        res = {"olay": [], "kontrol": [], "hata": f"{sem}: {type(ex).__name__}: {ex}", "acik_n": 0}
    return res


def bi_tara(sonuc: bool) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    global _V, _SONUC
    t0 = time.time(); _V = bi_veri(); _SONUC = bool(sonuc)
    semler = sorted(_V); out: List[Dict[str, Any]] = []
    try:
        import multiprocessing as mp
        ctx = mp.get_context("fork")
        with ctx.Pool(BI_AYAR["is_sayisi"]) as P:
            for i, r in enumerate(P.imap(bi_hisse, semler, chunksize=16)):
                out.append(r)
                if (i + 1) % 1000 == 0:
                    bilog.info("tara: %d / %d hisse (%.0f sn)", i + 1, len(semler), time.time() - t0)
    except (ValueError, OSError) as ex:
        bilog.warning("süreç havuzu açılmadı (%s); sıralı", ex)
        out = [bi_hisse(s) for s in semler]
    hatalar = [r["hata"] for r in out if r["hata"]]
    for h in hatalar[:20]:
        bilog.warning(h)
    S = pd.DataFrame([o for r in out for o in r["olay"]])
    K = pd.concat([k for r in out for k in r["kontrol"]], ignore_index=True)
    kes = pd.Timestamp(BI_AYAR["kesik"])
    if (S.t_tarih > kes).any() or (K.tarih > kes).any():
        raise BIHata("KESİK AŞIMI")
    if not ((S.s < S.e) & (S.e < S.b1) & (S.b1s < S.b2) & (S.b2s < S.t1) & (S.t1 <= S.t) & (S.t - S.b2s <= B.BT_AYAR["t_en_cok"])
            & (S.t - S.b2s >= S.N)).all():
        raise BIHata("olay sırası / S-N aralığı bozuk")
    if not ((S.kapi_dd2 <= -0.5) & (S.kapi_r1y <= -0.3)).all():
        raise BIHata("kapıdan geçmeyen olay var")
    if not (S[S.tanim == "BT-2D"].DO <= 0.50).all():
        raise BIHata("BT-2D'de DO şartını sağlamayan olay var")
    if sonuc:
        if not ((S.yol_bar == BTS.BTS_AYAR["ufuk"]).all() and (K.yol_bar == BTS.BTS_AYAR["ufuk"]).all()):
            raise BIHata("15 mumluk sonuç yolu eksik")
    ist = {"hisse": len(semler), "hata": len(hatalar), "hata_ornek": hatalar[:5], "sure_sn": round(time.time() - t0, 1)}
    bilog.info("tara bitti (%.0f sn): olay %s; kontrol %s", ist["sure_sn"], S.groupby(["tanim", "N"]).size().to_dict(), K.groupby("N").size().to_dict())
    return S, K, ist


# ================================================================ 3) TUTARLILIK (t <= 2022 = bt2_olay.pkl)
def bi_tutarlilik(S: pd.DataFrame) -> Dict[str, Any]:
    X = pd.read_pickle(BI_YOL["bt2_olay"]); acs = pd.Timestamp(BI_AYAR["acik_son"])
    J: Dict[str, Any] = {"bt2_olay_sha": B.bt_dosya_sha(BI_YOL["bt2_olay"]), "tanim": {}}
    tamam = True
    for tn, N in BI_AYAR["tanimlar"]:
        x = X[(X.tanim == tn) & (X.N == N) & (X.grup == "V1") & (X.zd == "gunluk")]
        y = S[(S.tanim == tn) & (S.N == N) & (S.t_tarih <= acs)]
        ka = {(r.sembol, int(r.s), int(r.t)): r for r in x.itertuples()}
        kb = {(r.sembol, int(r.s), int(r.t)): r for r in y.itertuples()}
        ortak = set(ka) & set(kb); yalniz_yeni = set(kb) - set(ka); yalniz_eski = set(ka) - set(kb)
        sut_esit = sum(1 for k in ortak if all(getattr(ka[k], c) == getattr(kb[k], c) for c in ("e", "b1", "b1s", "b2", "b2s", "t1"))
                       and abs(ka[k].DO - kb[k].DO) < 1e-12)
        yy = y.set_index(["sembol", "s", "t"])
        yeni_son = sum(1 for k in yalniz_yeni if bool(yy.loc[k, "son_alti"]))
        r = {"acik": len(ka), "tam_t2022": len(kb), "ortak": len(ortak), "sutun_esit": sut_esit, "yalniz_yeni": len(yalniz_yeni),
             "yalniz_yeni_son15": yeni_son, "yalniz_eski": len(yalniz_eski), "yalniz_eski_ornek": [list(map(str, k)) for k in sorted(yalniz_eski)[:5]],
             "yalniz_yeni_ornek": [[k[0], str(yy.loc[k, "t_tarih"].date())] for k in sorted(yalniz_yeni)[:5]]}
        r["birebir"] = bool(len(yalniz_eski) == 0 and sut_esit == len(ortak) and yeni_son == len(yalniz_yeni))
        tamam &= r["birebir"]
        J["tanim"][f"{tn}|N={N}"] = r
    J["birebir"] = bool(tamam)
    if not tamam:
        raise BIHata(f"tutarlılık TUTMADI: {J}")
    bilog.info("tutarlılık: %s", {k: (v["ortak"], v["yalniz_yeni"], v["yalniz_eski"]) for k, v in J["tanim"].items()})
    return J


# ================================================================ 4) RÜZGÂR (D9_YENIDEN; t / u kapanışına kadarki veri)
def bi_ruzgar_panel() -> Dict[str, Any]:
    import ORTAK_CETVEL as OC
    import D9_YENIDEN as D9
    Vd = OC.oc_veri("ABD")
    en_gec = max(d.index.max() for d in Vd["V"].values())
    assert en_gec <= pd.Timestamp(BI_AYAR["kesik"]), f"rüzgâr evreni KESİK AŞIMI {en_gec}"
    sek = D9.d9_sektor("ABD")
    t0 = time.time(); RP = D9.d9_ruzgar_panel(Vd, sek, D9.D9_PARAM, bas=BI_AYAR["olay_bas"])
    bilog.info("rüzgâr paneli: %d gün x %d hisse (%.0f sn); sektör listesi %d", len(RP["tarih"]), len(RP["sembol"]), time.time() - t0, len(sek))
    return {"RP": RP, "sek": sek, "Vd": Vd, "evren": len(Vd["V"]), "en_gec": str(en_gec.date()), "d9_param": D9.D9_PARAM}


def bi_ruzgar_bayrak(sem: pd.Series, tarih: pd.Series, R: Dict[str, Any]) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Her satır: bayrak VAR / YOK / BİLİNMİYOR, ruz, neden. Karar günü = t (ya da u) kapanışı (panel o günün kapanışına kadarki veriyle)."""
    RP, sek = R["RP"], R["sek"]; m = len(sem)
    bay = np.full(m, "BİLİNMİYOR", dtype=object); ruz = np.full(m, np.nan); ned = np.full(m, "", dtype=object)
    T = RP["tarih"]; k = T.searchsorted(pd.DatetimeIndex(tarih), side="right") - 1
    for i, (s, tt, kk) in enumerate(zip(sem.to_numpy(), pd.DatetimeIndex(tarih), k)):
        if s not in RP["kol"]:
            ned[i] = "rüzgâr evreninde yok"; continue
        if sek.get(str(s).upper()) is None:
            ned[i] = "sektor_ABD.csv'de yok"; continue
        if kk < 0 or T[kk] != tt:
            ned[i] = "gün panel takviminde yok"; continue
        j = RP["kol"][s]; r = RP["ruz"][kk, j]
        if not np.isfinite(r):
            ned[i] = "sepet < 4 üye ya da 60 bar yok"; continue
        ruz[i] = float(r); bay[i] = "VAR" if bool(RP["ruzgar"][kk, j]) else "YOK"
    return bay, ruz, ned


# ================================================================ 5) HÜCRE ATAMA ve SAYIM
def _hucre(tarih: pd.Series, H: Dict[str, List[int]]) -> np.ndarray:
    y = pd.DatetimeIndex(tarih).year; out = np.full(len(y), "", dtype=object)
    for ad, (a, b) in H.items():
        out[(y >= a) & (y <= b)] = ad
    return out


def bi_A_olay(S: pd.DataFrame) -> pd.DataFrame:
    x = S[S.t_tarih >= pd.Timestamp(BI_AYAR["ileri_bas"])].copy()
    x["hucre"] = _hucre(x.t_tarih, BI_AYAR["A_hucre"])
    if (x.hucre == "").any():
        raise BIHata("A: hücresiz olay")
    return x


def bi_A_kontrol(K: pd.DataFrame, tn: str, N: int) -> pd.DataFrame:
    k = K[K.N == N]
    if tn == "BT-2D":
        k = k[np.isfinite(k.DOk) & (k.DOk <= 0.50)]
    return k


def bi_B_olay(S: pd.DataFrame) -> pd.DataFrame:
    """BT-2 N = 1: t <= 2022 açık veri listesi (bt2_olay.pkl anahtarları; tutarlılıkla birebir), t >= 2023 tam seri."""
    X = pd.read_pickle(BI_YOL["bt2_olay"])
    x = X[(X.tanim == "BT-2") & (X.N == 1) & (X.grup == "V1") & (X.zd == "gunluk")]
    acik = set(zip(x.sembol, x.s.astype(int), x.t.astype(int)))
    y = S[(S.tanim == "BT-2") & (S.N == 1)]
    eski = y[y.t_tarih <= pd.Timestamp(BI_AYAR["acik_son"])]
    eski = eski[[k in acik for k in zip(eski.sembol, eski.s.astype(int), eski.t.astype(int))]]
    if len(eski) != len(acik):
        raise BIHata(f"B: açık liste {len(acik)} / tam seride bulunan {len(eski)}")
    z = pd.concat([eski, y[y.t_tarih >= pd.Timestamp(BI_AYAR["ileri_bas"])]], ignore_index=True)
    z["hucre"] = _hucre(z.t_tarih, BI_AYAR["B_hucre"])
    return z


def _ay_ozet(x: pd.DataFrame, ay: str = "ay") -> Dict[str, Any]:
    if not len(x):
        return {"olay": 0, "hisse": 0, "ay": 0, "en_kalabalik_ay": None, "en_kalabalik_ay_pay": None}
    v = x[ay].value_counts()
    return {"olay": int(len(x)), "hisse": int(x.sembol.nunique()), "ay": int(x[ay].nunique()), "en_kalabalik_ay": str(v.index[0]),
            "en_kalabalik_ay_pay": float(v.iloc[0] / len(x))}


def bi_sayim(S: pd.DataFrame, K: pd.DataFrame, R: Dict[str, Any]) -> Dict[str, Any]:
    """Yalnız sayı (sonuç sütunu yok)."""
    esen = BTS.BTS_AYAR["es_en_az"]; J: Dict[str, Any] = {"A": [], "B": {}}
    X = bi_A_olay(S)
    for tn, N in BI_AYAR["tanimlar"]:
        k = bi_A_kontrol(K, tn, N); kc = k.groupby(["ay", "kova"]).size()
        for h in BI_AYAR["A_hucre"]:
            x = X[(X.tanim == tn) & (X.N == N) & (X.hucre == h)]
            es = np.array([int(kc.get((a, kv), 0)) for a, kv in zip(x.ay, x.kova)])
            yil = BI_AYAR["A_hucre"][h]; ky = k[(k.tarih.dt.year >= yil[0]) & (k.tarih.dt.year <= yil[1])]
            J["A"].append({"tanim": tn, "N": N, "hucre": h, **_ay_ozet(x), "eşli": int((es >= esen).sum()), "eşsiz": int((es < esen).sum()),
                           "es_hucre_ortanca": float(np.median(es)) if len(es) else None, "kontrol_bar": int(len(ky)),
                           "kontrol_hisse": int(ky.sembol.nunique())})
    Z = bi_B_olay(S)
    bay, ruz, ned = bi_ruzgar_bayrak(Z.sembol, Z.t_tarih, R)
    Z = Z.assign(ruzgar=bay)
    K1 = K[K.N == 1]
    kb, _, kn = bi_ruzgar_bayrak(K1.sembol, K1.tarih, R)
    K1 = K1.assign(ruzgar=kb, hucre=_hucre(K1.tarih, BI_AYAR["B_hucre"]))
    kv = K1[K1.ruzgar == "VAR"].groupby("ceyrek").size()
    for h in BI_AYAR["B_hucre"]:
        z = Z[Z.hucre == h]; k1 = K1[K1.hucre == h]; zv = z[z.ruzgar == "VAR"]
        es = np.array([int(kv.get(c, 0)) for c in zv.ceyrek])
        J["B"][h] = {"olay": int(len(z)), "VAR": int((z.ruzgar == "VAR").sum()), "YOK": int((z.ruzgar == "YOK").sum()),
                     "BİLİNMİYOR": int((z.ruzgar == "BİLİNMİYOR").sum()), "VAR_ozet": _ay_ozet(zv),
                     "VAR_eşli": int((es >= esen).sum()), "VAR_eşsiz": int((es < esen).sum()),
                     "VAR_es_ortanca": float(np.median(es)) if len(es) else None,
                     "kontrol_VAR": int((k1.ruzgar == "VAR").sum()), "kontrol_YOK": int((k1.ruzgar == "YOK").sum()),
                     "kontrol_BİLİNMİYOR": int((k1.ruzgar == "BİLİNMİYOR").sum())}
    top = int((Z.ruzgar == "VAR").sum())
    J["B_toplam_VAR"] = top; J["B_DUR"] = bool(top < BI_AYAR["B_dur"])
    J["B_bilinmiyor_neden"] = pd.Series(ned[bay == "BİLİNMİYOR"]).value_counts().to_dict()
    J["B_kontrol_bilinmiyor_neden"] = pd.Series(kn[kb == "BİLİNMİYOR"]).value_counts().to_dict()
    J["B_son15_disari"] = int(((S.tanim == "BT-2") & (S.N == 1) & (S.t_tarih <= pd.Timestamp(BI_AYAR["acik_son"])) & S.son_alti).sum())
    J["ruzgar_evren"] = {"hisse": R["evren"], "sektor_listesi": len(R["sek"]), "en_gec": R["en_gec"],
                         "soba_evreni_kapsanan": int(sum(1 for s in S.sembol.unique() if s in R["RP"]["kol"] and R["sek"].get(str(s).upper())))}
    return J


# ================================================================ 6) ANALİZ
def _boot(df: pd.DataFrame, sutun: str) -> Dict[str, float]:
    return BTS.bts_boot_ort(df, sutun, BTS.BTS_AYAR["tohum"])


def bi_karar(hucreler: List[Dict[str, Any]], bir: Dict[str, Any], gecti: str, tutmadi: str) -> Dict[str, Any]:
    """Yeni karar kuralı (CLAUDE.md 2 Ara): birleşik alt uç > 0 ve n >= 30 hücrelerin hiçbiri anlamlı ters (üst uç < 0) değil -> gecti;
    birleşik üst uç < etki -> tutmadi; öteki ÖLÇÜLEMEDİ. Dönemsel: en yüksek / en düşük hücre farkı z >= 1,96."""
    ters = [h["hucre"] for h in hucreler if h.get("n", 0) >= BI_AYAR["n_hucre"] and h.get("GA_K") and h["GA_K"][1] < 0]
    if bir.get("n", 0) < 2 or not bir.get("GA_K"):
        etiket = "ÖLÇÜLEMEDİ"
    elif bir["GA_K"][0] > 0 and not ters:
        etiket = gecti
    elif bir["GA_K"][1] < BI_AYAR["etki"]:
        etiket = tutmadi
    else:
        etiket = "ÖLÇÜLEMEDİ"
    dz = None; donemsel = False
    hh = [h for h in hucreler if h.get("n", 0) >= BI_AYAR["n_hucre"] and h.get("se_K")]
    if len(hh) >= 2:
        a = max(hh, key=lambda h: h["Fark_K"]); b = min(hh, key=lambda h: h["Fark_K"])
        z = (a["Fark_K"] - b["Fark_K"]) / math.sqrt(a["se_K"] ** 2 + b["se_K"] ** 2)
        dz = {"en_yuksek": a["hucre"], "en_dusuk": b["hucre"], "fark": a["Fark_K"] - b["Fark_K"], "z": z}
        donemsel = bool(z >= BI_AYAR["z_donem"])
    if donemsel and etiket == gecti:
        etiket = etiket + " (DÖNEMSEL)"
    return {"etiket": etiket, "ters_hucre": ters, "donem_z": dz, "donemsel": donemsel}


def _birlesik(g: pd.DataFrame, Kp: pd.DataFrame, anah: List[str]) -> Dict[str, Any]:
    r: Dict[str, Any] = {"n": int(len(g))}
    if len(g) < 2:
        return r
    bk = _boot(g, "dK"); bz = _boot(g, "dZ")
    r.update({"KP": float(g.iK.mean()), "KPk": float(g.KPk.mean()), "Fark_K": bk["ort"], "GA_K": [bk["alt"], bk["ust"]], "se_K": bk["se"],
              "ZP": float(g.iZ.mean()), "ZPk": float(g.ZPk.mean()), "Fark_Z": bz["ort"], "GA_Z": [bz["alt"], bz["ust"]], "guc": BTS.bts_guc(bk["se"]),
              "ay_sayi": int(g.ay.nunique())})
    pl = _plasebo(g, Kp, anah)
    r["plasebo"] = {"ort": float(pl.mean()), "sd": float(pl.std(ddof=1)), "p5": float(np.percentile(pl, 5)), "p95": float(np.percentile(pl, 95)),
                    "gercek_sira": float((np.sum(pl < r["Fark_K"]) + 0.5 * np.sum(pl == r["Fark_K"])) / len(pl))}
    return r


def _plasebo(M: pd.DataFrame, K: pd.DataFrame, anah: List[str]) -> np.ndarray:
    """bts_plasebo ile aynı (anahtar parametreli): her olay yerine kendi eş hücresinden rastgele kontrol barı; 200 sahte set."""
    rng = np.random.default_rng(BTS.BTS_AYAR["tohum"]); P = BTS.BTS_AYAR["plasebo"]; top = np.zeros(P); n = 0
    Kg = {(k if isinstance(k, tuple) else (k,)): (g.sinif5.to_numpy() == 0).astype(float) for k, g in K.groupby(anah)}
    for k, g in M.groupby(anah):
        kk = Kg[k if isinstance(k, tuple) else (k,)]
        m = len(g); sec = kk[rng.integers(0, len(kk), size=(P, m))]
        top += (sec - g.KPk.to_numpy()[None, :]).sum(1); n += m
    return top / max(n, 1)


def bi_analiz_A(S: pd.DataFrame, K: pd.DataFrame) -> Tuple[Dict[str, Any], pd.DataFrame]:
    T = BTS.BTS_AYAR["tohum"]; esen = BTS.BTS_AYAR["es_en_az"]
    X = bi_A_olay(S); J: Dict[str, Any] = {"hucre": [], "birlesik": {}, "karar": {}}; Ms = []
    for tn, N in BI_AYAR["tanimlar"]:
        Kn = bi_A_kontrol(K, tn, N)
        M = BTS.bts_esle(X[(X.tanim == tn) & (X.N == N)], Kn, ek="N")
        M["donem"] = M["hucre"]                                              # bts_hucre dönem süzgeci = hücre
        Ms.append(M)
        hs = []
        for h in BI_AYAR["A_hucre"]:
            r = BTS.bts_hucre(M, Kn, "V1", "gunluk", h, T)
            r.pop("tutar", None)                                             # eski tek hücre kuralı kullanılmaz
            r.update({"tanim": tn, "N": N, "hucre": h}); hs.append(r); J["hucre"].append(r)
        g = M[M.es_n >= esen]
        b = _birlesik(g, Kn, ["zd", "ay", "kova"]); b.update({"tanim": tn, "N": N})
        J["birlesik"][f"{tn}|N={N}"] = b
        J["karar"][f"{tn}|N={N}"] = bi_karar(hs, b, "İLERİ TESTTE TUTTU", "İLERİ TESTTE TUTMADI")
    a = BI_AYAR["ana"]; J["karar_ana"] = J["karar"][f"{a[0]}|N={a[1]}"]["etiket"]
    return J, pd.concat(Ms, ignore_index=True)


def _esle_ceyrek(Z: pd.DataFrame, Kc: pd.DataFrame) -> pd.DataFrame:
    g = Kc.assign(k5=(Kc.sinif5 == 0).astype(float), z5=(Kc.sinif5 == 1).astype(float), k10=(Kc.sinif10 == 0).astype(float),
                  z10=(Kc.sinif10 == 1).astype(float)).groupby(["zd", "ceyrek"]).agg(
        es_n=("u", "size"), KPk=("k5", "mean"), ZPk=("z5", "mean"), KP10k=("k10", "mean"), ZP10k=("z10", "mean"), R15k=("R15", "mean")).reset_index()
    M = Z.merge(g, on=["zd", "ceyrek"], how="left")
    M["es_n"] = M["es_n"].fillna(0).astype(int)
    M["iK"] = (M.sinif5 == 0).astype(float); M["iZ"] = (M.sinif5 == 1).astype(float)
    M["dK"] = M.iK - M.KPk; M["dZ"] = M.iZ - M.ZPk
    return M


def _hucre_B(M: pd.DataFrame, Kc: pd.DataFrame, h: str) -> Dict[str, Any]:
    esen = BTS.BTS_AYAR["es_en_az"]
    g0 = M[M.hucre == h]; g = g0[g0.es_n >= esen]
    r = _birlesik(g, Kc, ["zd", "ceyrek"]) if len(g) >= 2 else {"n": int(len(g))}
    r.update({"hucre": h, "n_tum": int(len(g0)), "esiz": int(len(g0) - len(g)), "n": int(len(g))})
    if len(g) >= 2:
        r["es_n_ortanca"] = float(g.es_n.median())
        r["R15"] = {"ort": float(g.R15.mean()), "ortanca": float(g.R15.median()), "es_ort": float(g.R15k.mean()), "fark_ort": float((g.R15 - g.R15k).mean())}
    return r


def bi_analiz_B(S: pd.DataFrame, K: pd.DataFrame, R: Dict[str, Any], say: Dict[str, Any]) -> Tuple[Dict[str, Any], pd.DataFrame]:
    esen = BTS.BTS_AYAR["es_en_az"]
    Z = bi_B_olay(S); bay, ruz, ned = bi_ruzgar_bayrak(Z.sembol, Z.t_tarih, R)
    Z = Z.assign(ruzgar=bay, ruz=ruz)
    K1 = K[K.N == 1]; kb, kr, _ = bi_ruzgar_bayrak(K1.sembol, K1.tarih, R)
    K1 = K1.assign(ruzgar=kb, ruz=kr)
    J: Dict[str, Any] = {"DUR": bool(say["B_DUR"]), "toplam_VAR": int(say["B_toplam_VAR"])}
    Ms = []
    for kol in ("VAR", "YOK"):
        Kc = K1[K1.ruzgar == kol]
        M = _esle_ceyrek(Z[Z.ruzgar == kol], Kc); M["kol"] = kol; Ms.append(M)
        hs = [_hucre_B(M, Kc, h) for h in BI_AYAR["B_hucre"]]
        J[f"hucre_{kol}"] = hs
        g = M[(M.es_n >= esen) & M.hucre.isin([h["hucre"] for h in hs if h["n"] >= BI_AYAR["n_hucre"]])]
        J[f"birlesik_{kol}"] = _birlesik(g, Kc, ["zd", "ceyrek"])
        J[f"birlesik_{kol}"]["hucreler"] = [h["hucre"] for h in hs if h["n"] >= BI_AYAR["n_hucre"]]
    if J["DUR"]:
        J["karar"] = {"etiket": "ÖRNEKLEM YOK (rüzgâr VAR soba olayı < 60; ölçüm koşulmadı)"}
        J.pop("hucre_VAR"); J.pop("birlesik_VAR")
    else:
        J["karar"] = bi_karar(J["hucre_VAR"], J["birlesik_VAR"], "ADAY (birleşik)", "TUTMADI")
    a, b = J.get("birlesik_VAR", {}), J["birlesik_YOK"]
    if a.get("se_K") and b.get("se_K"):
        d = a["Fark_K"] - b["Fark_K"]; se = math.sqrt(a["se_K"] ** 2 + b["se_K"] ** 2)
        J["VAR_eksi_YOK"] = {"fark": d, "se": se, "z": d / se, "GA": [d - 1.96 * se, d + 1.96 * se]}
    return J, pd.concat(Ms, ignore_index=True)


# ================================================================ 7) ÖZ DENETİM (ayrı kod)
def _el_orta(C: np.ndarray, k: int) -> float:
    return float(np.mean(C[k - 19:k + 1])) if k >= 19 else float("nan")


def _el_gen(C: np.ndarray, k: int) -> float:
    w = C[k - 19:k + 1]
    return float(4 * w.std(ddof=0) / w.mean())


def _el_kapi(H: np.ndarray, C: np.ndarray, i: int) -> bool:
    lo = max(0, i - 500); seg = H[lo:i]
    if len(seg) < 1 or i - 250 < 0:
        return False
    j = lo + int(np.argmax(seg))
    return bool(C[i] / seg.max() - 1 <= -0.5 and i - j >= 120 and C[i] / C[i - 250] - 1 <= -0.3)


def _el_seri(raw: Dict[str, pd.DataFrame], s: str) -> pd.DataFrame:
    """Ham kopyadan, yükleyici kullanmadan: H > L, V > 0, L > 0, O > 0, C > 0, sonlu; açılış [L, H]'ye kırpılır (os_veri ile aynı)."""
    d = raw[s][["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
    d = d[~d.index.duplicated(keep="last")].sort_index()
    d = d[d.index <= pd.Timestamp(BI_AYAR["kesik"])]
    ok = np.isfinite(d.to_numpy()).all(1) & (d.High > d.Low) & (d.Volume > 0) & (d.Low > 0) & (d.Open > 0) & (d.Close > 0)
    d = d[ok].copy(); d["Open"] = d.Open.clip(d.Low, d.High)
    return d


def bi_oz(kok: str, sahte: bool, k: int = 5) -> Dict[str, Any]:
    S = pd.read_pickle(bi_hy("satir", kok)); K = pd.read_pickle(bi_hy("kontrol", kok))
    raw = pd.read_pickle(os.path.join(BI_TAM, "V_ABD.pkl")); rng = np.random.default_rng(BTS.BTS_AYAR["tohum"] + 23)
    out: Dict[str, Any] = {"sn": [], "gelecek": [], "hucre": [], "ruzgar": []}
    S2 = S[(S.alan == "A") & (S.t_tarih >= pd.Timestamp(BI_AYAR["ileri_bas"]))]
    for _, r in S2.iloc[rng.choice(len(S2), min(k, len(S2)), replace=False)].iterrows():
        d = _el_seri(raw, r.sembol); C = d.Close.to_numpy(float); H = d.High.to_numpy(float); L = d.Low.to_numpy(float)
        t = int(r.t); N = int(r.N); b2s = int(r.b2s)
        t_el = next((kk for kk in range(b2s + N, min(b2s + 15, len(C) - 1) + 1)
                     if all(C[j] > _el_orta(C, j) for j in range(kk - N + 1, kk + 1))), None)
        t1_el = next(j for j in range(b2s + 1, len(C)) if C[j] > _el_orta(C, j))
        do_el = float(np.median([_el_gen(C, j) for j in range(int(r.e) + 1, t + 1)]) / max(_el_gen(C, j) for j in range(int(r.s) - 60, int(r.s))))
        yol = d.iloc[t + 1:t + 16]; E = float(yol.Open.iloc[0]); sinif = 3
        for _, bar in yol.iterrows():
            k5 = bar.High >= 1.05 * E; z5 = bar.Low <= 0.95 * E
            if k5 and z5:
                sinif = 2; break
            if k5:
                sinif = 0; break
            if z5:
                sinif = 1; break
        esit = bool(t_el == t and t1_el == int(r.t1) and _el_kapi(H, C, int(r.s)) and abs(E - r.E) < 1e-9 and abs(do_el - r.DO) < 1e-9
                    and d.index[t] == r.t_tarih and (sahte or sinif == int(r.sinif5)))
        out["sn"].append({"tanim": r.tanim, "N": N, "t_tarih": str(r.t_tarih.date()), "t_el": t_el, "t_satir": t, "E_el": E, "E_satir": float(r.E),
                          "sinif_el": sinif, "sinif_satir": int(r.sinif5), "DO_el": do_el, "DO_satir": float(r.DO), "esit": esit})
    # geleceğe bakma: olay t'ye kadar kesik seride aynı olay; kontrol u'ya kadar kesik seride dd / orta / likidite / kapı / DOk aynı
    for _, o in S2.sample(min(8, len(S2)), random_state=5).iterrows():
        d = B.bt_seri(_V[o.sembol], "gunluk") if o.sembol in _V else None
        if d is None:
            continue
        t = int(o.t); x = d.iloc[:t + 1]
        Oo, Hh, Ll, Cc = (x[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
        k_ = [z for z in B.bt_tespit_dizi(Oo, Hh, Ll, Cc, "gunluk", s_kalici=int(o.N), buyuk_dusus=True, daralma_orani=o.tanim == "BT-2D") if z["t"] == t]
        es = bool(k_ and all(k_[0][c] == o[c] for c in ("s", "e", "b1", "b1s", "b2", "b2s", "t1")) and abs(k_[0]["DO"] - o.DO) < 1e-12)
        out["gelecek"].append({"tip": "olay", "tanim": o.tanim, "N": int(o.N), "i": t, "esit": es})
    K2 = K[K.tarih >= pd.Timestamp(BI_AYAR["ileri_bas"])]
    for _, r in K2.sample(min(8, len(K2)), random_state=6).iterrows():
        d = _V[r.sembol]; i = int(r.u)

        def olc(x: pd.DataFrame) -> Tuple[float, ...]:
            Hh, Cc = x.High.to_numpy(float), x.Close.to_numpy(float)
            hm = pd.Series(Hh).rolling(250).max().shift(1).to_numpy()
            return (Cc[i] / hm[i] - 1, B.bt_bant(Cc)["orta"][i], pd.Series(x["Deger"].to_numpy(float)).rolling(20).mean().to_numpy()[i],
                    float(B.bt_buyuk_dusus(Hh, Cc, i, "gunluk")[3]), B.bt_daralma_orani_kontrol(B.bt_bant(Cc)["gen"], i))
        a = olc(d); b = olc(d.iloc[:i + 1])
        out["gelecek"].append({"tip": "kontrol", "N": int(r.N), "i": i, "esit": bool(np.allclose(a, b, equal_nan=True) and abs(a[0] - r.dd) < 1e-9
                                                                                     and a[3] == 1.0 and np.isclose(a[4], r.DOk, equal_nan=True))})
    # rüzgâr: panel değeri = COL_v1 sektor_ruzgar kopyası (d9_ruzgar_ref; seri t'de kesilir)
    try:
        import D9_YENIDEN as D9
        R = _R
        zz = S[(S.alan == "B") & (S.ruzgar.isin(["VAR", "YOK"]))]
        for _, o in zz.sample(min(3, len(zz)), random_state=7).iterrows():
            evb = R["Vd"].get("evren_bas", {}); tt = pd.Timestamp(o.t_tarih)   # d9_gelecek_denetimi ile aynı: evren_bas öncesi hisse yok
            kes = {s: x[x.index <= tt] for s, x in R["Vd"]["V"].items() if not (s in evb and tt < pd.Timestamp(evb[s]))}
            ref = D9.d9_ruzgar_ref(kes, R["sek"], tt, R["d9_param"])
            rv = float(ref.loc[o.sembol, "ruz"]) if o.sembol in ref.index else float("nan")
            out["ruzgar"].append({"t_tarih": str(o.t_tarih.date()), "panel": float(o.ruz), "ref": rv, "esit": bool(np.isclose(rv, o.ruz, atol=1e-9))})
    except Exception as ex:                                                  # rüzgâr denetimi yapılamazsa rapora yazılır
        out["ruzgar"].append({"hata": str(ex), "esit": False})
    # 2 hücre satır dosyasından bağımsız yeniden üretim (A: ANA iki hücre)
    for h in BI_AYAR["A_hucre"]:
        a = S[(S.alan == "A") & (S.tanim == "BT-2D") & (S.N == 3) & (S.hucre == h)]
        k = K[(K.N == 3) & (K.DOk <= 0.50)]
        kp = k.groupby(["ay", "kova"]).agg(nk=("sinif5", "size"), kpk=("sinif5", lambda x: float(np.mean(x == 0))))
        a = a.join(kp, on=["ay", "kova"]); a = a[a.nk >= 10]
        f = float(np.mean((a.sinif5 == 0).astype(float) - a.kpk)) if len(a) else float("nan")
        out["hucre"].append({"hucre": h, "n": int(len(a)), "Fark_K_yeniden": f})
    out["tum_sn_esit"] = all(x["esit"] for x in out["sn"]); out["tum_gelecek_esit"] = all(x["esit"] for x in out["gelecek"])
    out["tum_ruzgar_esit"] = all(x["esit"] for x in out["ruzgar"])
    return out


# ================================================================ 8) KOŞU
_R: Dict[str, Any] = {}


def bi_kapi() -> Dict[str, Any]:
    import IZ_KARNE
    r = IZ_KARNE.ik_kontrol_kapisi(BI_YOL["onkayit"])
    bilog.info("kontrol kapısı açık (%d madde)", r["n"])
    return {"gecti": r["gecti"], "n": r["n"], "onkayit_sha": B.bt_dosya_sha(BI_YOL["onkayit"]), "onkayit_git": bi_git_izli(BI_YOL["onkayit"]),
            "ana_onkayit_git": bi_git_izli(BI_YOL["ana_onkayit"])}


def bi_say() -> Dict[str, Any]:
    global _R
    tam = bi_veri_hazirla()
    S, K, ist = bi_tara(sonuc=False)
    if any(c in S.columns for c in ("sinif5", "R15", "E")) or any(c in K.columns for c in ("sinif5", "R15", "E")):
        raise BIHata("say: sonuç sütunu hesaplanmış (olmamalı)")
    tut = bi_tutarlilik(S)
    _R = bi_ruzgar_panel()
    J = {"surum": BI_SURUM, "tam": tam, "ist": ist, "tutarlilik": tut, "sayim": bi_sayim(S, K, _R), "kod_sha": B.bt_dosya_sha(BI_YOL["kod"]),
         "git_sha": bi_git_sha(), "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    B.bt_jyaz(BI_YOL["sayim"], J)
    return J


def bi_kos(sahte: bool = False) -> Dict[str, Any]:
    global _R
    kapi = bi_kapi()
    kok_ham = os.path.join(BI_YOL["sahte"], "ham") if sahte else BI_YOL["ham"]
    jyol = os.path.join(BI_YOL["sahte"], "bt_ileri.json") if sahte else BI_YOL["json"]
    if not sahte and os.path.exists(BI_YOL["json"]):
        raise BIHata("bt_ileri.json zaten var (ikinci koşu DURUR)")
    S, K, ist = bi_tara(sonuc=True)
    tut = bi_tutarlilik(S)
    if sahte:                                                                # sonuç sütunları olay + kontrol havuzunda birlikte karıştırılır
        rng = np.random.default_rng(BI_AYAR["sahte_tohum"])
        Y = pd.concat([S[["E", "sinif5", "sinif10", "R15"]], K[["E", "sinif5", "sinif10", "R15"]]], ignore_index=True)
        p = rng.permutation(len(Y)); Y = Y.iloc[p].reset_index(drop=True)
        S[["sinif5", "sinif10", "R15"]] = Y.iloc[:len(S)][["sinif5", "sinif10", "R15"]].to_numpy()
        K[["sinif5", "sinif10", "R15"]] = Y.iloc[len(S):][["sinif5", "sinif10", "R15"]].to_numpy()
        S["sinif5"] = S.sinif5.astype(int); K["sinif5"] = K.sinif5.astype(int); S["sinif10"] = S.sinif10.astype(int); K["sinif10"] = K.sinif10.astype(int)
    _R = bi_ruzgar_panel()
    say = bi_sayim(S, K, _R)
    JA, MA = bi_analiz_A(S, K)
    JB, MB = bi_analiz_B(S, K, _R, say)
    MA = MA.assign(alan="A"); MB = MB.assign(alan="B")
    sut = ["alan", "tanim", "N", "grup", "zd", "sembol", "s", "e", "b1", "b1s", "b2", "b2s", "t1", "t", "t_tarih", "E", "C_t1", "C_t", "sinif5", "sinif10",
           "R15", "dd", "kova", "ay", "ceyrek", "hucre", "KPk", "ZPk", "es_n", "DO", "yol_bar", "son_alti"]
    sat = pd.concat([MA[sut], MB[sut + ["kol", "ruz"]].assign(ruzgar=MB.kol)], ignore_index=True)
    Kb, Kr, _ = bi_ruzgar_bayrak(K.sembol, K.tarih, _R)
    K = K.assign(ruzgar=np.where(K.N == 1, Kb, "-"), ruz=np.where(K.N == 1, Kr, np.nan))
    _pkl_yaz(bi_hy("satir", kok_ham), sat); _pkl_yaz(bi_hy("kontrol", kok_ham), K)
    _pkl_yaz(bi_hy("olay", kok_ham), S.drop(columns=[c for c in ("E", "sinif5", "sinif10", "R15", "yol_bar") if c in S.columns]))
    J = {"surum": BI_SURUM, "sahte": sahte, "ayar": BI_AYAR, "cetvel_ayar": BTS.BTS_AYAR, "dedektor_bt2_ayar": B.BT2_AYAR, "kapi": kapi, "ist": ist,
         "tutarlilik": tut, "sayim": say, "A": JA, "B": JB, "git_sha": bi_git_sha(), "kod_sha": B.bt_dosya_sha(BI_YOL["kod"]),
         "dedektor_sha": B.bt_kod_sha(), "cetvel_kod_sha": B.bt_dosya_sha(BTS.BTS_YOL["kod"]), "satir_sha": B.bt_dosya_sha(bi_hy("satir", kok_ham)),
         "kontrol_sha": B.bt_dosya_sha(bi_hy("kontrol", kok_ham)), "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        J["oz"] = bi_oz(kok_ham, sahte)
    except Exception as ex:                                                  # öz denetim hatası rapora yazılır, koşu sonucu korunur
        bilog.error("öz denetim hatası: %s", ex)
        J["oz"] = {"hata": f"{type(ex).__name__}: {ex}"}
    os.makedirs(os.path.dirname(jyol), exist_ok=True)
    B.bt_jyaz(jyol, J)
    bi_rapor(jyol, os.path.join(BI_YOL["sahte"], "BT_ILERI_RAPOR.md") if sahte else BI_YOL["rapor"])
    return J


# ================================================================ 9) RAPOR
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


def _satir(ad: str, h: Dict[str, Any]) -> str:
    if h.get("n", 0) < 2 or not h.get("GA_K"):
        return f"| {ad} | {h.get('n', 0)} | {h.get('esiz', '-')} | - | - | - | - | - | - | - |"
    return (f"| {ad} | {h['n']} | {h.get('esiz', '-')} | {_y(h['KP'])} | {_y(h['KPk'])} | {_p(h['Fark_K'])} [{_p(h['GA_K'][0])}; {_p(h['GA_K'][1])}] | "
            f"{_y(h['ZP'])} | {_y(h['ZPk'])} | {_p(h['Fark_Z'])} [{_p(h['GA_Z'][0])}; {_p(h['GA_Z'][1])}] | {_f(h.get('guc'))} |")


_BAS = "| hücre | n | eşsiz | önce kâr payı (KP) | eş kontrol KPk | Fark_K [%95 GA] | önce zarar ZP | ZPk | Fark_Z [%95 GA] | güç |"
_CIZ = "|---|---|---|---|---|---|---|---|---|---|"


def bi_rapor(jyol: Optional[str] = None, ryol: Optional[str] = None) -> str:
    J = json.load(open(jyol or BI_YOL["json"], encoding="utf-8")); A = J["A"]; Bj = J["B"]; Sy = J["sayim"]
    try:
        B2 = json.load(open(BI_YOL["bt2_json"], encoding="utf-8"))
    except (OSError, ValueError):
        B2 = {"hucre": []}
    L_ = [f"# BT_ILERI / BT_RUZGAR — SONUÇ (kasa açılışı, 2 Aralık 2026){' — SAHTE (karıştırılmış sonuç; kod yolu denemesi)' if J['sahte'] else ''}", "",
          f"Ana ön kayıt KASA_ACILIS_20261202_ON_KAYIT.md (006761f); alt ön kayıt BT_ILERI_ON_KAYIT.md (sha {J['kapi']['onkayit_sha'][:12]}). "
          f"Kod git {J['git_sha'][:12]}; sürücü sha {J['kod_sha'][:12]}; dedektör sha {J['dedektor_sha'][:12]}; koşu {J['zaman']}.",
          "Okuma sınırı: sonuç 'dedektörün (BT-2 / BT-2D) bulduğu bölgeler' içindir; yalnız ABD, günlük mum; yaşayan evren (batanlar yok); "
          "fiyatlar 2026-08-31'de kesik.", "",
          "## 1. A — BT_ILERI (t 2023-01-01 .. ; 15 mum, önce +%5 / önce −%5; eş = ay x düşüş kovası x N; BT-2D kontrolü DOk <= 0,50)", ""]
    for tn, N in BI_AYAR["tanimlar"]:
        k = f"{tn}|N={N}"; kr = A["karar"][k]; b = A["birlesik"][k]
        rol = "ANA" if [tn, N] == BI_AYAR["ana"] else "bilgi"
        L_ += [f"### {tn} N = {N} ({rol}): **{kr['etiket']}**", "", _BAS, _CIZ]
        for h in A["hucre"]:
            if h["tanim"] == tn and h["N"] == N:
                L_.append(_satir(h["hucre"], h))
        L_.append(_satir("BİRLEŞİK 2023-26", b))
        for h in B2.get("hucre", []):
            if h.get("tanim") == tn and h.get("N") == N and h.get("grup") == "V1" and h.get("zd") == "gunluk":
                L_.append(_satir(f"açık veri {BTS.BTS_AYAR['donem'][h['donem']][0]}-{BTS.BTS_AYAR['donem'][h['donem']][1]} (bt2.json)", h))
        dz = kr.get("donem_z")
        L_ += ["", f"Anlamlı ters hücre: {kr['ters_hucre'] or 'yok'}; hücre farkı z: {_f(dz['z']) if dz else '-'} "
               f"({'DÖNEMSEL' if kr['donemsel'] else 'dönem farkı anlamlı değil'}); birleşik plasebo sırası {_y(b.get('plasebo', {}).get('gercek_sira'))} "
               f"(plasebo ort. {_p(b.get('plasebo', {}).get('ort'))}, %95 {_p(b.get('plasebo', {}).get('p95'))}).", ""]
    L_ += ["## 2. B — BT_RUZGAR (BT-2 N = 1; rüzgâr D9_YENIDEN, t kapanışında; eş = takvim çeyreği; kontrol u'da rüzgâr VAR)", "",
           "| hücre | olay | rüzgâr VAR | YOK | bilinmiyor | VAR eşli / eşsiz | kontrol VAR / YOK / bilinmiyor |", "|---|---|---|---|---|---|---|"]
    for h, v in Sy["B"].items():
        L_.append(f"| {h} | {v['olay']} | {v['VAR']} | {v['YOK']} | {v['BİLİNMİYOR']} | {v['VAR_eşli']} / {v['VAR_eşsiz']} | "
                  f"{v['kontrol_VAR']} / {v['kontrol_YOK']} / {v['kontrol_BİLİNMİYOR']} |")
    L_ += ["", f"Rüzgâr VAR soba toplam {Sy['B_toplam_VAR']} (DUR eşiği 60): **{Bj['karar']['etiket']}**", ""]
    if not Bj["DUR"]:
        L_ += ["Rüzgâr VAR olayları (eş = rüzgâr VAR kontrolleri):", "", _BAS, _CIZ]
        for h in Bj["hucre_VAR"]:
            L_.append(_satir(h["hucre"], h))
        L_.append(_satir(f"BİRLEŞİK ({', '.join(Bj['birlesik_VAR'].get('hucreler', []))})", Bj["birlesik_VAR"]))
        L_ += ["", f"Anlamlı ters hücre: {Bj['karar'].get('ters_hucre') or 'yok'}; dönem z: "
               f"{_f(Bj['karar']['donem_z']['z']) if Bj['karar'].get('donem_z') else '-'}.", ""]
    L_ += ["Bilgi: rüzgâr YOK olayları (eş = rüzgâr YOK kontrolleri):", "", _BAS, _CIZ]
    for h in Bj["hucre_YOK"]:
        L_.append(_satir(h["hucre"], h))
    L_.append(_satir("BİRLEŞİK", Bj["birlesik_YOK"]))
    if "VAR_eksi_YOK" in Bj:
        v = Bj["VAR_eksi_YOK"]
        L_ += ["", f"Bilgi: Fark_K(VAR) − Fark_K(YOK) = {_p(v['fark'])} puan [%95 {_p(v['GA'][0])}; {_p(v['GA'][1])}], z {_f(v['z'])}."]
    T = J["tutarlilik"]
    L_ += ["", "## 3. Tutarlılık (tam seriyle dedektör, t <= 2022 = bt2_olay.pkl)", "",
           "| tanım | açık liste | tam seri t <= 2022 | ortak (sütunlar eşit) | yalnız tam seri (hepsi açık verinin son 15 barında) | yalnız açık |", "|---|---|---|---|---|---|"]
    for k, v in T["tanim"].items():
        L_.append(f"| {k} | {v['acik']} | {v['tam_t2022']} | {v['ortak']} ({v['sutun_esit']}) | {v['yalniz_yeni']} ({v['yalniz_yeni_son15']}) | {v['yalniz_eski']} |")
    L_ += ["", "## 4. Sayım", "", "| tanım | N | hücre | olay | hisse | ay | en kalabalık ay (pay) | eşli / eşsiz | eş hücre ortanca | kontrol barı |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in Sy["A"]:
        L_.append(f"| {r['tanim']} | {r['N']} | {r['hucre']} | {r['olay']} | {r['hisse']} | {r['ay']} | {r['en_kalabalik_ay']} ({_y(r['en_kalabalik_ay_pay'])}) | "
                  f"{r['eşli']} / {r['eşsiz']} | {r['es_hucre_ortanca']} | {r['kontrol_bar']} |")
    L_ += ["", f"Rüzgâr evreni: {Sy['ruzgar_evren']}; olay 'bilinmiyor' nedenleri {Sy['B_bilinmiyor_neden']}.", ""]
    Z = J.get("oz", {})
    L_ += ["## 5. Öz denetim", ""]
    if "hata" in Z:
        L_.append(f"Öz denetim HATA: {Z['hata']}")
    else:
        L_ += [f"- 5 rastgele 2023+ olayın S barı, t1, kapı, DO, giriş ve sınıfı ham kopyadan ayrı kodla: {'hepsi eşit' if Z['tum_sn_esit'] else 'EŞİT DEĞİL'}.",
               f"- Geleceğe bakma (olay t'de / kontrol u'da kesik seri): {'hepsi eşit' if Z['tum_gelecek_esit'] else 'EŞİT DEĞİL'} ({len(Z['gelecek'])} satır).",
               f"- Rüzgâr paneli = d9_ruzgar_ref (seri t'de kesik): {'hepsi eşit' if Z['tum_ruzgar_esit'] else 'EŞİT DEĞİL'} ({Z['ruzgar']}).",
               "- ANA iki hücre satır dosyasından bağımsız kodla: " + "; ".join(f"{h['hucre']} n {h['n']}, Fark_K {_p(h['Fark_K_yeniden'])}" for h in Z["hucre"])]
    L_ += ["", "## 6. KONTROL LİSTESİ", "", f"BT_ILERI_ON_KAYIT.md tablosu; kapı kos başında açıldı ({J['kapi']['n']} madde).", "", "## 7. HATA", "",
           "(koşu sonrası notlar aşağıya eklenir)", ""]
    metin = "\n".join(L_) + "\n"
    B.bt_yaz(ryol or BI_YOL["rapor"], metin)
    return metin


def _cakisma_kontrol_bi(_once=_CK_ONCE_BI, _dosya="bt_ileri.py"):
    g = globals(); ezilen = [k for k, v in _once.items() if not k.startswith("_") and k in g and id(g[k]) != v]
    if ezilen:
        raise RuntimeError(f"{_dosya}: çakışma kapısı: bellekteki adlar ezildi {ezilen[:8]} -> çalışma zamanını yeniden başlat")


_cakisma_kontrol_bi()


def _bi_ana(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="bt_ileri")
    ap.add_argument("komut", choices=["hazirla", "say", "kos", "rapor"])
    ap.add_argument("--sahte", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.komut == "hazirla":
            print(json.dumps(B._bt_json(bi_veri_hazirla()), ensure_ascii=False, indent=1))
        elif a.komut == "say":
            J = bi_say(); print(json.dumps(B._bt_json({"tutarlilik": J["tutarlilik"], "sayim": J["sayim"]}), ensure_ascii=False, indent=1))
        elif a.komut == "kos":
            J = bi_kos(sahte=a.sahte)
            if a.sahte:
                print("SAHTE koşu bitti (sonuç basılmaz); öz denetim anahtarları:", sorted(J.get("oz", {}).keys()),
                      "| A karar anahtarları:", sorted(J["A"]["karar"]), "| B:", sorted(J["B"].keys()))
            else:
                print(json.dumps(B._bt_json({"A": J["A"]["karar"], "B": J["B"]["karar"], "oz": {k: v for k, v in J["oz"].items() if k.startswith("tum")}}),
                                 ensure_ascii=False, indent=1))
        elif a.komut == "rapor":
            print(bi_rapor())
    except (BIHata, BTS.BTSHata, B.BTHata, RuntimeError, AssertionError) as ex:
        bilog.error("DURDU: %s", ex)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_bi_ana())
