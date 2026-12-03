"""BK_BIRLESTIR — 'Büyük kazanan anatomisi' (BK) birleştirme: iki geçiş kapıları, havuzlar, kural biçimi, S5, birleşik kurallar, anatomi
(3 Aralık 2026; ön kayıt BK_ON_KAYIT.md §7, §13, §14). YALNIZ KEŞİF verisi (BK.bk_veri_yukle()); mühür dizinine dokunmaz.

Komutlar (sırayla):
  python arastirma_cikti/buyuk_kazanan/bk_birlestir.py gecis     -> GEÇİŞ 1 (günlükten) + yeniden üretim (6 test) + GEÇİŞ 2 (taban = oynak)
  python arastirma_cikti/buyuk_kazanan/bk_birlestir.py kural     -> havuzlar, eşik seçimi (K1), K2 sınaması, korelasyon, S5, birleşik kurallar
  python arastirma_cikti/buyuk_kazanan/bk_birlestir.py anatomi   -> anatomi tablosu (betimleme)
  python arastirma_cikti/buyuk_kazanan/bk_birlestir.py yaz       -> BK_KESIF_TABLO.md/.json, BK_ADAY_KURALLAR.md/.json

Ara çıktılar repo dışında: /root/.kasa/ham/bk/birlestir/. Koşullu günlük: /root/.kasa/ham/bk/gunluk/degerlendirme_kosullu.jsonl.
Kural EŞİĞİ yalnız K1'de seçilir (yalnız K2 özelliklerinde giriş 2023 yarısında); K2 sınamadır, tutmayan kural atılır, yerine eşik denenmez.
Ağ isteği yok; e-posta / anahtar yok. Colab'da kod değişirse çalışma zamanını yeniden başlat.
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BB = {k: id(v) for k, v in globals().items()}

import itertools  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_DIZIN = os.path.dirname(os.path.abspath(__file__))
if _DIZIN not in sys.path:
    sys.path.insert(0, _DIZIN)
import bk_ortak as BK  # noqa: E402

log = logging.getLogger("col.bk_birlestir")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_birlestir: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)

# ================================================================ AYAR (ön kayıt §7 / §13 / §14; burada sabitlenir, sonuca göre değişmez)
BB_AYAR: Dict[str, Any] = {
    "taban_oynak": 0.030,                 # §14 DEĞİŞİKLİK 1 (sg60 >= 0,030)
    "yalniz_k2_esik": 0.30,               # §13: K1'de dolu olay payı < %30 -> 'yalnız K2'
    "kapsama": [0.05, 0.40],              # §7
    "esik_yuzdelik": {"yuksek": [0.65, 0.75, 0.85], "dusuk": [0.35, 0.25, 0.15]},   # en çok 3 aday eşik (K1 taban dağılımından, yön tarafı)
    # likidite özellikleri kural biçiminde 'o günkü evren içi yüzdelik' olur (dolar düzeyi yıllar içinde kayar): bk_kurallar.likidite_evren_sira
    "likidite_harita": {("F3", "islem_degeri_20"): "es_islem_20", ("F3", "evren_sira_islem_degeri"): "es_islem_20",
                        ("F3", "islem_degeri_60"): "es_islem_60", ("F3", "amihud_60"): "es_amihud_60"},
    "kor_esik": 0.70,                     # §7 |Spearman| > 0,7 -> teke iner
    "azami_tek": 10, "azami_birlesik": 3, "birlesik_sart": 3,
    "s5_kume": 3, "s5_sektor": "Biotechnology",
    "kural_B": 5000,
    # ayna: ön listede yön 'iki' olan İKİLİ özelliklerde 'dusuk' testi (sınıf 0) 'yuksek'in aynasıdır: atılır, BH m'ine girmez
    # fiyat düzeyi (§14 DEĞİŞİKLİK 2): aile KODU okunarak; değerlendirilmiş olanlardan yalnız F6 sic_fiyat (C[t]'nin sektör içi sırası).
    # Değerlendirilmeden atılmış olanlar (F3: fiyat_duzey, fiyat_lt5, fiyat_lt10, piyasa_degeri, pd_lt250m, pd_lt2b, devir_hizi_60,
    # evren_sira_piyasa_degeri; F7: nakit_pd, fiyat_satis) günlükte yok. Test olarak koşulduğu için sic_fiyat BH m'inde SAYILIR, havuza girmez.
    "fiyat_duzeyi": [("F6", "sic_fiyat")],
    "fiyat_duzeyi_degerlendirilmemis": [("F3", a) for a in ["fiyat_duzey", "fiyat_lt5", "fiyat_lt10", "piyasa_degeri", "pd_lt250m", "pd_lt2b",
                                                             "devir_hizi_60", "evren_sira_piyasa_degeri"]] + [("F7", "nakit_pd"), ("F7", "fiyat_satis")],
    "tekrar_uretim": [("F1", "sma200_egim", "yuksek", None), ("F2", "sg60", "yuksek", None), ("F4", "yd_oran60", "yuksek", None),
                      ("F5", "yas_gun", "yuksek", None), ("F8", "n8k_90", "yuksek", None), ("F4", "fh_uyum", "yuksek", "fiyat_yukari_hacim_artan")],
}
BB_KOK = os.path.join(BK.BK_AYAR["yol"]["kok"], "birlestir")
BB_GUNLUK_K = os.path.join(BK.BK_AYAR["yol"]["gunluk"], "degerlendirme_kosullu.jsonl")
BB_GUNLUK_KURAL = os.path.join(BK.BK_AYAR["yol"]["gunluk"], "birlestir_kural.jsonl")


class BBHata(RuntimeError):
    """Durdurucu hata (eşitlik / sha / mühür)."""


def _muhur_kapisi() -> None:
    if os.path.realpath(BK.BK_AYAR["yol"]["kesif"]) == os.path.realpath(BK.BK_AYAR["yol"]["muhur"]):
        raise BBHata("keşif yolu mühür dizinine işaret ediyor")
    if os.environ.get("BK_DOGRULAMA") == "1":
        raise BBHata("BK_DOGRULAMA=1 ortamında birleştirme koşmaz")


def _onliste_tum() -> Dict[Tuple[str, str], Dict[str, Any]]:
    out = {}
    for k in range(1, 11):
        a = f"F{k}"
        for o in BK.bk_onliste_oku(a)["liste"]:
            out[(a, o["ad"])] = o
    return out


def _ozellik_tum() -> Dict[str, pd.DataFrame]:
    return {f"F{k}": pd.read_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"F{k}.pkl")) for k in range(1, 11)}


def _sinif(v: Any) -> Any:
    if v in (None, "-") or (isinstance(v, float) and np.isnan(v)):
        return None
    return v


def _sinif_tip(o: Dict[str, Any], s: Any) -> Any:
    """Günlükte sınıf str; ön listedeki tipine (int / str) çevir."""
    if s is None:
        return None
    for c in o.get("siniflar") or []:
        if str(c) == str(s):
            return c
    return s


def bb_k2_yarilar(x: pd.Series, O: pd.DataFrame, yon: str, tur: str, sinif: Any) -> Dict[str, Any]:
    """'Yalnız K2' S3'ü (§13): UÇ, verilen olay kümesinde §5 ay içi sırayla; KAT / NET giriş 2023 ve giriş 2024 yarılarında (K2 içinde)."""
    O = O.copy(); ay = BK._bk_ay(O.tarih)
    gec, uc = BK._bk_uc(x.reindex(O.index), ay, yon, tur, sinif)
    yil = pd.DatetimeIndex(O.giris).year.to_numpy(); hk = O.hucre.to_numpy()
    out = {}
    for y in (2023, 2024):
        m = (hk == "K2") & (yil == y)
        g1, g0 = BK._bk_grup(O, uc & m), BK._bk_grup(O, gec & ~uc & m)
        kat = (g1["P_BK"] / g0["P_BK"]) if g1["n"] and g0["n"] and g0["P_BK"] else None
        net = ((g1["P_BK"] - g1["P_BKy"]) - (g0["P_BK"] - g0["P_BKy"])) if g1["n"] and g0["n"] else None
        out[str(y)] = {"KAT": kat, "NET": net, "n_UC": g1["n"], "n_DIS": g0["n"]}
    out["S3_K2"] = bool(all(out[k]["KAT"] is not None and out[k]["KAT"] > 1 and out[k]["NET"] is not None and out[k]["NET"] > 0
                            for k in ("2023", "2024")))
    return out


def _test_tablosu(D: pd.DataFrame, OL: Dict[Tuple[str, str], Dict[str, Any]], O: pd.DataFrame, F: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Günlük testlerine ayna / fiyat düzeyi / yalnız K2 işaretleri."""
    Or = O[O.tur == "ruzgar"]; k1 = Or.hucre == "K1"
    D = D.copy()
    D["tur"] = [OL[(a, b)]["tur"] for a, b in zip(D.aile, D.ad)]
    D["onliste_yon"] = [OL[(a, b)]["yon"] for a, b in zip(D.aile, D.ad)]
    D["ayna"] = (D.tur == "ikili") & (D.onliste_yon == "iki") & (D.yon == "dusuk")
    D["fiyat_duzeyi"] = [(a, b) in BB_AYAR["fiyat_duzeyi"] for a, b in zip(D.aile, D.ad)]
    dolu = {}
    for a, b in set(zip(D.aile, D.ad)):
        dolu[(a, b)] = float(F[a][b].reindex(Or.index[k1]).notna().mean())
    D["K1_dolu"] = [dolu[(a, b)] for a, b in zip(D.aile, D.ad)]
    D["yalniz_K2"] = D.K1_dolu < BB_AYAR["yalniz_k2_esik"]
    D["test_id"] = [f"{a}.{b}.{y}" + (f".{s}" if s != "-" else "") for a, b, y, s in zip(D.aile, D.ad, D.yon, D.sinif)]
    return D


def _kapilar(D: pd.DataFrame, k2: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """S1 (BH; aynalar hariç), S2, S3 (yalnız K2'de yarılar), S4; havuz = dördü VE fiyat düzeyi değil."""
    D = D.copy()
    say = ~D.ayna
    D["q_KAT"] = np.nan
    D.loc[say, "q_KAT"] = BK.bk_bh(D.loc[say, "p_KAT"])
    D["S1"] = say & (D.KAT.astype(float) > 1) & (D.q_KAT <= BK.BK_AYAR["kapi"]["S1_q"])
    D["S3_gunluk"] = D.S3
    D["S3"] = [bool(k2[i]["S3_K2"]) if yk else bool(s3) for i, yk, s3 in zip(D.test_id, D.yalniz_K2, D.S3_gunluk)]
    D["S1_S4"] = D.S1 & D.S2 & D.S3 & D.S4
    D["havuz"] = D.S1_S4 & ~D.fiyat_duzeyi & ~D.ayna
    return D


def _esit(a: Any, b: Any, tol: float) -> bool:
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


def bb_tekrar_uretim(V: Dict[str, Any], F: Dict[str, pd.DataFrame], L: List[Dict[str, Any]], OL) -> List[Dict[str, Any]]:
    """Koşulsuz 6 testi (6 aile) bk_tablo ile (aynı tohum) yeniden üretir; günlük sayılarıyla karşılaştırır: KAT, NET 1e-9; p 1e-6."""
    out = []
    for a, ad, y, s in BB_AYAR["tekrar_uretim"]:
        kay = [k for k in L if k["aile"] == a and k["ad"] == ad and k["yon"] == y and str(k.get("sinif")) == str(s)]
        if not kay:
            raise BBHata(f"günlükte yok: {a}.{ad}.{y}.{s}")
        g = kay[-1]["sonuc"]; o = OL[(a, ad)]
        t = BK.bk_tablo(F[a][ad], V["olaylar"], y, o["tur"], _sinif_tip(o, s))
        r = BK._bk_ozet(t)
        kar = {"KAT": (r["KAT"], g["KAT"], 1e-9), "NET": (r["NET"], g["NET"], 1e-9), "OYN_KAT": (r["OYN_KAT"], g["OYN_KAT"], 1e-9),
               "p_KAT": (r["p_KAT"], g["p_KAT"], 1e-6), "p_NET": (r["p_NET"], g["p_NET"], 1e-6),
               "K1_KAT": (r["K1"]["KAT"], g["K1"]["KAT"], 1e-9), "K2_NET": (r["K2"]["NET"], g["K2"]["NET"], 1e-9),
               "kontrol_KAT": (r["kontrol"]["KAT"], g["kontrol"]["KAT"], 1e-9)}
        es = {k: _esit(v[0], v[1], v[2]) for k, v in kar.items()}
        out.append({"test": f"{a}.{ad}.{y}" + (f".{s}" if s else ""), "esit": all(es.values()),
                    "yeni": {k: v[0] for k, v in kar.items()}, "gunluk": {k: v[1] for k, v in kar.items()},
                    "en_buyuk_fark": max(abs(float(v[0]) - float(v[1])) for v in kar.values() if v[0] is not None and v[1] is not None)})
        if not out[-1]["esit"]:
            raise BBHata(f"yeniden üretim EŞİT DEĞİL: {out[-1]}")
    return out


def bb_bagimsiz_nokta(x: pd.Series, O: pd.DataFrame, yon: str) -> Dict[str, float]:
    """Bağımsız (bk_ortak kullanmadan) nokta tahmini: ay içi orta sıra, UÇ beşlik, KAT ve NET (sürekli özellik)."""
    X = O[O.tur == "ruzgar"][["tarih", "BK", "BKy"]].copy(); X["x"] = x.reindex(X.index).astype(float)
    X["ay"] = X.tarih.dt.strftime("%Y-%m"); X = X[X.x.notna()]
    X = X[X.groupby("ay").x.transform("size") >= 10]
    X["s"] = (X.groupby("ay").x.rank(method="average") - 0.5) / X.groupby("ay").x.transform("size")
    u = X.s >= 0.8 if yon == "yuksek" else X.s <= 0.2
    p1, p0 = X.BK[u].mean(), X.BK[~u].mean()
    return {"KAT": float(p1 / p0), "NET": float((p1 - X.BKy[u].mean()) - (p0 - X.BKy[~u].mean())), "n_UC": int(u.sum())}


def bb_gecis() -> Dict[str, Any]:
    _muhur_kapisi()
    os.makedirs(BB_KOK, exist_ok=True)
    V = BK.bk_veri_yukle(); O = V["olaylar"]
    if V.get("bolum") != "kesif" or V.get("kesik") is not None:
        raise BBHata("yalnız kesiksiz keşif verisi")
    OL = _onliste_tum(); F = _ozellik_tum()
    L = [json.loads(s) for s in open(os.path.join(BK.BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl"), encoding="utf-8") if s.strip()]
    D0 = BK.bk_kapilar()
    if D0.tekrar.sum() or D0.sha_farkli.sum():
        raise BBHata("günlükte tekrar / sha farkı var")
    # değer sha: özellik pkl = günlükteki değer
    for a, ad, sh in zip(D0.aile, D0.ad, D0.deger_sha):
        if BK.bk_deger_sha(F[a][ad]) != sh:
            raise BBHata(f"{a}.{ad}: pkl değeri günlükteki değerle aynı değil")
    D = _test_tablosu(D0, OL, O, F)
    log.info("GEÇİŞ 1: %d test; ayna %d; fiyat düzeyi %d; yalnız K2 %d", len(D), D.ayna.sum(), D.fiyat_duzeyi.sum(), D.yalniz_K2.sum())
    Or = O[O.tur == "ruzgar"]
    k2_1 = {i: bb_k2_yarilar(F[a][ad], Or, y, t, _sinif_tip(OL[(a, ad)], _sinif(s)))
            for i, a, ad, y, t, s, yk in zip(D.test_id, D.aile, D.ad, D.yon, D.tur, D.sinif, D.yalniz_K2) if yk}
    G1 = _kapilar(D, k2_1)
    # yeniden üretim (madde 2) + bağımsız nokta denetimi
    TU = bb_tekrar_uretim(V, F, L, OL)
    log.info("yeniden üretim: %d / %d eşit", sum(t["esit"] for t in TU), len(TU))
    taban = O.sg60 >= BB_AYAR["taban_oynak"]
    Ot = O[taban.fillna(False).to_numpy()]
    bag = {}
    for a, ad, y in [("F2", "sg60", "yuksek"), ("F4", "yd_oran60", "yuksek")]:
        b1 = bb_bagimsiz_nokta(F[a][ad], O, y); t1 = BK._bk_ozet(BK.bk_tablo(F[a][ad], O, y, "surekli", B=50))
        b2 = bb_bagimsiz_nokta(F[a][ad], Ot, y); t2 = BK._bk_ozet(BK.bk_tablo(F[a][ad], Ot, y, "surekli", B=50))
        bag[f"{a}.{ad}.{y}"] = {"kosulsuz": {"bagimsiz": b1, "bk_tablo": {"KAT": t1["KAT"], "NET": t1["NET"], "n_UC": t1["n_UC"]}},
                                "taban": {"bagimsiz": b2, "bk_tablo": {"KAT": t2["KAT"], "NET": t2["NET"], "n_UC": t2["n_UC"]}}}
        for k in ("kosulsuz", "taban"):
            x = bag[f"{a}.{ad}.{y}"][k]
            if not (_esit(x["bagimsiz"]["KAT"], x["bk_tablo"]["KAT"], 1e-9) and _esit(x["bagimsiz"]["NET"], x["bk_tablo"]["NET"], 1e-9)
                    and x["bagimsiz"]["n_UC"] == x["bk_tablo"]["n_UC"]):
                raise BBHata(f"bağımsız nokta tahmini eşit değil: {a}.{ad} {k}: {x}")
    # GEÇİŞ 2 (taban içi; aynı testler; bk_tablo saf fonksiyonu, aynı tohum)
    if os.path.exists(BB_GUNLUK_K):
        raise BBHata(f"koşullu günlük zaten var (tekrar koşu sayılır): {BB_GUNLUK_K}; eskisini adlandırıp yeniden koş")
    log.info("GEÇİŞ 2: taban %d rüzgâr + %d kontrol olayı", (Ot.tur == "ruzgar").sum(), (Ot.tur == "kontrol").sum())
    Or2 = Ot[Ot.tur == "ruzgar"]; k2_2 = {}
    rows = []
    with open(BB_GUNLUK_K, "a", encoding="utf-8") as f:
        for n, (i, a, ad, y, t, s, yk) in enumerate(zip(D.test_id, D.aile, D.ad, D.yon, D.tur, D.sinif, D.yalniz_K2)):
            o = OL[(a, ad)]; sn = _sinif_tip(o, _sinif(s)); x = F[a][ad]
            T = BK.bk_tablo(x, Ot, y, t, sn)
            r = BK._bk_ozet(T)
            if yk:
                k2_2[i] = bb_k2_yarilar(x, Or2, y, t, sn)
            sat = {"zaman_utc": BK._bk_simdi(), "aile": a, "ad": ad, "yon": y, "sinif": sn, "tur": t, "duzey": o["duzey"],
                   "taban": f"sg60 >= {BB_AYAR['taban_oynak']}", "deger_sha": BK.bk_deger_sha(x), "ayar_sha": BK.bk_sha(BK.BK_AYAR),
                   "sonuc": r, "K1_tablo": {k: T["ruzgar"]["K1"][k] for k in ("UC", "DIS")}, "K2_tablo": {k: T["ruzgar"]["K2"][k] for k in ("UC", "DIS")},
                   "birlesik_tablo": {k: T["ruzgar"]["birlesik"][k] for k in ("UC", "DIS", "KAT95", "NET95", "se_lnKAT", "se_NET")}}
            f.write(json.dumps(sat, ensure_ascii=False, default=str) + "\n")
            rows.append(sat)
            if n % 50 == 0:
                log.info("  geçiş 2: %d / %d", n, len(D))
    D2 = BK.bk_kapilar(gunluk_yol=BB_GUNLUK_K)
    D2 = D2.merge(D[["aile", "ad", "yon", "sinif", "tur", "onliste_yon", "ayna", "fiyat_duzeyi", "K1_dolu", "yalniz_K2", "test_id"]],
                  on=["aile", "ad", "yon", "sinif"], how="left", validate="1:1")
    if D2.test_id.isna().any() or len(D2) != len(D):
        raise BBHata("geçiş 2 test kümesi geçiş 1 ile aynı değil")
    G2 = _kapilar(D2, k2_2)
    # geçiş 1 birleşik tablo (UÇ / DIŞ) günlükte yok: aynı fonksiyonla (aynı tohum) havuz üyeleri için ayrıca alınır (kural aşamasında)
    out = {"G1": G1, "G2": G2, "k2_1": k2_1, "k2_2": k2_2, "tekrar_uretim": TU, "bagimsiz_nokta": bag,
           "taban_n": {"ruzgar": int((Ot.tur == "ruzgar").sum()), "kontrol": int((Ot.tur == "kontrol").sum())}}
    pd.to_pickle(out, os.path.join(BB_KOK, "gecis.pkl"))
    log.info("GEÇİŞ 1 havuz %d; GEÇİŞ 2 havuz %d", G1.havuz.sum(), G2.havuz.sum())
    return out


# ================================================================ KURAL AŞAMASI (§7, §14 DEĞİŞİKLİK 3)
def _kural_gunluk(kayit: Dict[str, Any]) -> None:
    with open(BB_GUNLUK_KURAL, "a", encoding="utf-8") as f:
        f.write(json.dumps({"zaman_utc": BK._bk_simdi(), **kayit}, ensure_ascii=False, default=str) + "\n")


def _kat_net(O: pd.DataFrame, b: pd.Series) -> Dict[str, Any]:
    """Nokta tahmini: KAT, NET (R = b True; R dışı = öteki olaylar; hepsi O içinde), kapsama, n."""
    b = b.reindex(O.index).fillna(False).astype(bool).to_numpy()
    n1, n0 = int(b.sum()), int((~b).sum())
    if not n1 or not n0:
        return {"KAT": None, "NET": None, "kapsama": n1 / max(len(O), 1), "n_R": n1, "BK_R": None}
    BKv, Yv = O.BK.to_numpy(), O.BKy.to_numpy()
    p1, p0 = BKv[b].mean(), BKv[~b].mean()
    return {"KAT": float(p1 / p0) if p0 > 0 else None, "NET": float((p1 - Yv[b].mean()) - (p0 - Yv[~b].mean())),
            "kapsama": n1 / len(O), "n_R": n1, "BK_R": int(BKv[b].sum())}


def _z_k1(O1: pd.DataFrame, b: pd.Series) -> Optional[float]:
    """K1 içinde NET / se (ay kümeli bootstrap 1.000; se = %95 aralık genişliği / 3,92). Yalnız K1 olayları."""
    r = BK.bk_kural_degerlendir("z", b.reindex(O1.index).fillna(False), O1, B=1000)
    lo, hi = r.get("NET95", [None, None])
    if r["NET_R"] is None or lo is None or hi is None or hi <= lo:
        return None
    return float(r["NET_R"] / ((hi - lo) / 3.92))


def _s5(O: pd.DataFrame, b: pd.Series, kume_top: List[Tuple[str, str]], sektor: str) -> Dict[str, Any]:
    """S5: en çok BK çıkaran 3 sektör-ay kümesi çıkarılınca ve Biotechnology çıkarılınca KAT > 1 ve NET > 0 (keşif birleşik, taban içi)."""
    ay = BK._bk_ay(O.tarih); kume = list(zip(O.endustri.astype(str), ay))
    m1 = ~pd.Series([k in set(kume_top) for k in kume], index=O.index)
    m2 = O.endustri.astype(str) != sektor
    a = _kat_net(O[m1], b); c = _kat_net(O[m2.to_numpy()], b)
    ok = lambda x: x["KAT"] is not None and x["KAT"] > 1 and x["NET"] is not None and x["NET"] > 0  # noqa: E731
    return {"kume_disi": a, "biotech_disi": c, "S5": bool(ok(a) and ok(c)), "S5_kume": bool(ok(a)), "S5_biotech": bool(ok(c))}


def _uye_ozellik(a: str, ad: str, F: Dict[str, pd.DataFrame], LIK: pd.DataFrame) -> Tuple[str, str, pd.Series]:
    k = BB_AYAR["likidite_harita"].get((a, ad))
    if k:
        return "LIK", k, LIK[k]
    return a, ad, F[a][ad]


def bb_kural() -> Dict[str, Any]:
    _muhur_kapisi()
    if os.path.exists(BB_GUNLUK_KURAL):
        raise BBHata(f"kural günlüğü zaten var (tekrar koşu): {BB_GUNLUK_KURAL}")
    R = pd.read_pickle(os.path.join(BB_KOK, "gecis.pkl"))
    V = BK.bk_veri_yukle(); O = V["olaylar"]; F = _ozellik_tum()
    import bk_kurallar as KR
    LIK = KR.likidite_evren_sira(V)
    if not np.allclose(LIK.es_islem_20.fillna(-9), F["F3"].evren_sira_islem_degeri.reindex(LIK.index).fillna(-9), atol=1e-12):
        raise BBHata("es_islem_20 F3 evren_sira_islem_degeri ile aynı değil")
    Or = O[(O.tur == "ruzgar")]
    tabanlar = {"tum": Or, "oynak": Or[Or.sg60 >= BB_AYAR["taban_oynak"]]}
    # S5 kümeleri: keşif rüzgâr olaylarında en çok BK çıkaran 3 (alt sektör, sinyal ayı)
    kk = Or.assign(ay=BK._bk_ay(Or.tarih)).groupby(["endustri", "ay"]).BK.sum().sort_values(ascending=False)
    kume_top = [(str(e), str(a)) for (e, a) in kk.index[:BB_AYAR["s5_kume"]]]
    log.info("S5 kümeleri: %s (BK %s)", kume_top, kk.iloc[:3].tolist())
    # ---- 1) tek kurallar: aday eşikler (K1), seçim (K1 NET en büyük, kapsama %5-%40)
    adaylar = []
    for havuz, G, taban in (("havuz-1", R["G1"], "tum"), ("havuz-2", R["G2"], "oynak")):
        for _, h in G[G.havuz].iterrows():
            Ot = tabanlar[taban]; O1 = Ot[Ot.hucre == "K1"]
            kaynak, sutun, x = _uye_ozellik(h.aile, h.ad, F, LIK)
            sn = _sinif(h.sinif)
            if h.tur == "kategorik":
                es = [("==", sn)]
            elif h.tur == "ikili":
                es = [(">=", 0.5)]
            else:
                v = pd.to_numeric(x.reindex(O1.index), errors="coerce").dropna()
                qs = BB_AYAR["esik_yuzdelik"][h.yon]
                islem = ">=" if h.yon == "yuksek" else "<="
                es = []
                for q in qs:
                    e = float(np.quantile(v, q))
                    if (islem, e) not in es:
                        es.append((islem, e))
            sec = None
            for islem, e in es:
                b = KR._sart(x.reindex(O1.index), islem, e)
                kn = _kat_net(O1, b)
                ok = BB_AYAR["kapsama"][0] <= kn["kapsama"] <= BB_AYAR["kapsama"][1] and kn["NET"] is not None
                _kural_gunluk({"asama": "tek_esik_K1", "havuz": havuz, "taban": taban, "test": h.test_id, "kaynak": kaynak, "sutun": sutun,
                               "islem": islem, "esik": e, "K1": kn, "kapsama_ok": ok})
                if ok and (sec is None or kn["NET"] > sec["K1"]["NET"]):
                    sec = {"islem": islem, "esik": e, "K1": kn}
            if sec is None:
                log.info("  %s %s: kapsamaya uyan eşik yok", havuz, h.test_id); continue
            bK1 = KR._sart(x.reindex(O1.index), sec["islem"], sec["esik"])
            adaylar.append({"havuz": havuz, "taban": taban, "test": h.test_id, "aile": h.aile, "ad": h.ad, "yon": h.yon, "tur": h.tur,
                            "kaynak": kaynak, "sutun": sutun, "islem": sec["islem"], "esik": sec["esik"], "K1": sec["K1"],
                            "z_K1": _z_k1(O1, bK1), "q_KAT": float(h.q_KAT), "p_NET": float(h.p_NET)})
    # ---- 2) korelasyon (|Spearman| > 0,7, K1 rüzgâr olayları, iki tabanın kesişimi = oynak olaylar varsa onlar) -> teke
    def _deger(a_):
        x = (F[a_["aile"]][a_["ad"]] if a_["kaynak"] != "LIK" else LIK[a_["sutun"]])
        if a_["tur"] == "kategorik":
            return (x.astype(object) == a_["esik"]).astype(float).where(x.notna())
        return pd.to_numeric(x, errors="coerce")
    atilan = []
    sira = sorted(adaylar, key=lambda a_: -(a_["z_K1"] or -99))
    kalan: List[Dict[str, Any]] = []
    for a_ in sira:
        cakisan = None
        for k_ in kalan:
            ortak = tabanlar["oynak"] if "oynak" in (a_["taban"], k_["taban"]) else tabanlar["tum"]
            ortak = ortak[ortak.hucre == "K1"]
            r = float(pd.concat([_deger(a_).reindex(ortak.index), _deger(k_).reindex(ortak.index)], axis=1).corr("spearman").iloc[0, 1])
            if abs(r) > BB_AYAR["kor_esik"]:
                # aynı tabanda K1 NET'i, farklı tabanda K1 z'si yüksek olan kalır (kalan listesi z sırasıyla dolar)
                ayni = a_["taban"] == k_["taban"]
                ust = (a_["K1"]["NET"] > k_["K1"]["NET"]) if ayni else ((a_["z_K1"] or -99) > (k_["z_K1"] or -99))
                cakisan = (k_, r, ust); break
        if cakisan is None:
            kalan.append(a_); continue
        k_, r, ust = cakisan
        if ust:
            kalan[kalan.index(k_)] = a_; atilan.append({"atilan": f"{k_['havuz']}:{k_['test']}", "kalan": f"{a_['havuz']}:{a_['test']}", "r": r})
        else:
            atilan.append({"atilan": f"{a_['havuz']}:{a_['test']}", "kalan": f"{k_['havuz']}:{k_['test']}", "r": r})
        _kural_gunluk({"asama": "korelasyon", **atilan[-1]})
    # ---- 3) K2 sınaması + S5
    tek = []
    for a_ in kalan:
        Ot = tabanlar[a_["taban"]]; x = (F[a_["aile"]][a_["ad"]] if a_["kaynak"] != "LIK" else LIK[a_["sutun"]])
        b = KR._sart(x.reindex(Ot.index), a_["islem"], a_["esik"])
        k2 = _kat_net(Ot[Ot.hucre == "K2"], b)
        a_["K2"] = k2; a_["K2_ok"] = bool(k2["KAT"] is not None and k2["KAT"] > 1 and k2["NET"] is not None and k2["NET"] > 0)
        a_["S5"] = _s5(Ot, b, kume_top, BB_AYAR["s5_sektor"]); a_["birlesik"] = _kat_net(Ot, b)
        _kural_gunluk({"asama": "tek_K2_S5", "havuz": a_["havuz"], "test": a_["test"], "K2": k2, "S5": a_["S5"]})
        tek.append(a_)
    kap = lambda d: BB_AYAR["kapsama"][0] <= d["kapsama"] <= BB_AYAR["kapsama"][1]  # noqa: E731  (keşif birleşik kapsama; dağılım şartı)
    for a_ in tek:
        a_["kapsama_birlesik_ok"] = bool(kap(a_["birlesik"]))
    gecen = sorted([a_ for a_ in tek if a_["K2_ok"] and a_["S5"]["S5"] and a_["kapsama_birlesik_ok"]], key=lambda a_: -(a_["z_K1"] or -99))
    tek_dondur = gecen[:BB_AYAR["azami_tek"]]
    # ---- 4) birleşik kurallar: korelasyondan kalan tek kurallardan 2-3 şartın VE'si (eşikler donmuş); K1'de kurulur, K2'de sınanır
    bay = {}
    for a_ in kalan:
        x = (F[a_["aile"]][a_["ad"]] if a_["kaynak"] != "LIK" else LIK[a_["sutun"]])
        bay[a_["havuz"] + ":" + a_["test"]] = KR._sart(x.reindex(Or.index), a_["islem"], a_["esik"])
    taban_of = {a_["havuz"] + ":" + a_["test"]: a_["taban"] for a_ in kalan}
    oz_of = {a_["havuz"] + ":" + a_["test"]: (a_["aile"], a_["ad"]) for a_ in kalan}
    birlesik_aday = []; n_den = 0
    for r_ in (2, BB_AYAR["birlesik_sart"]):
        for kom in itertools.combinations(sorted(bay), r_):
            if len({oz_of[k] for k in kom}) < r_:
                continue        # aynı özellik iki kez (iki havuz) olmaz
            n_den += 1
            taban = "oynak" if any(taban_of[k] == "oynak" for k in kom) else "tum"
            Ot = tabanlar[taban]; O1 = Ot[Ot.hucre == "K1"]
            b = pd.concat([bay[k].reindex(Ot.index) for k in kom], axis=1).all(axis=1)
            kn = _kat_net(O1, b)
            uye_net = [_kat_net(O1, bay[k].reindex(O1.index))["NET"] for k in kom]
            ok = (BB_AYAR["kapsama"][0] <= kn["kapsama"] <= BB_AYAR["kapsama"][1] and kn["NET"] is not None
                  and all(u is not None for u in uye_net) and kn["NET"] > max(uye_net))
            z = _z_k1(O1, b) if ok else None
            _kural_gunluk({"asama": "birlesik_K1", "uyeler": list(kom), "taban": taban, "K1": kn, "uye_K1_NET": uye_net, "ok": ok, "z_K1": z})
            if ok:
                birlesik_aday.append({"uyeler": list(kom), "taban": taban, "K1": kn, "z_K1": z, "bayrak": b})
    birlesik_aday.sort(key=lambda c: -(c["z_K1"] or -99))
    secilen = []
    for c in birlesik_aday:
        if len(secilen) >= BB_AYAR["azami_birlesik"]:
            break
        O1 = tabanlar["oynak"][tabanlar["oynak"].hucre == "K1"]
        if any(abs(float(pd.concat([c["bayrak"].reindex(O1.index).astype(float), s["bayrak"].reindex(O1.index).astype(float)], axis=1)
                         .corr().iloc[0, 1])) > BB_AYAR["kor_esik"] for s in secilen):
            continue
        secilen.append(c)
    birlesik = []
    for c in secilen:       # K1'de seçilen en çok 3 birleşim; K2'de tutmayan atılır (yerine yenisi alınmaz)
        Ot = tabanlar[c["taban"]]; b = c["bayrak"]
        k2 = _kat_net(Ot[Ot.hucre == "K2"], b)
        c["K2"] = k2; c["K2_ok"] = bool(k2["KAT"] is not None and k2["KAT"] > 1 and k2["NET"] is not None and k2["NET"] > 0)
        c["S5"] = _s5(Ot, b, kume_top, BB_AYAR["s5_sektor"]); c["birlesik"] = _kat_net(Ot, b)
        c["kapsama_birlesik_ok"] = bool(BB_AYAR["kapsama"][0] <= c["birlesik"]["kapsama"] <= BB_AYAR["kapsama"][1])
        _kural_gunluk({"asama": "birlesik_K2_S5", "uyeler": c["uyeler"], "K2": k2, "S5": c["S5"]})
        birlesik.append(c)
    out = {"adaylar": adaylar, "korelasyon_atilan": atilan, "tek": tek, "tek_dondur": tek_dondur, "birlesik_denenen": n_den,
           "birlesik_k1_uygun": len(birlesik_aday), "birlesik_secilen": birlesik,
           "birlesik_dondur": [c for c in birlesik if c["K2_ok"] and c["S5"]["S5"] and kap(c["birlesik"])], "kume_top": kume_top,
           "kume_top_BK": [int(v) for v in kk.iloc[:3]], "kalan": kalan}
    pd.to_pickle(out, os.path.join(BB_KOK, "kural.pkl"))
    log.info("tek aday %d; korelasyondan kalan %d; K2+S5 geçen %d; dondurulan tek %d; birleşim denendi %d, K1 uygun %d, seçilen %d, donan %d",
             len(adaylar), len(kalan), len(gecen), len(tek_dondur), n_den, len(birlesik_aday), len(birlesik), len(out["birlesik_dondur"]))
    return out


# ================================================================ ANATOMİ (betimleme; test değil)
BB_HIPOTEZ = {   # (iii) büyük kazananı ayırmayan aileler: hipotez -> testler
    "'sıkı dosya' bileşiği (F7)": ["F7.siki_dosya.yuksek"],
    "daralma + kırılım (F10)": ["F10.daralma_kirilim.yuksek", "F10.vcp_daralma.yuksek", "F10.kirilim20_bugun.yuksek", "F10.bb_gen_yuzdelik.dusuk"],
    "hacim patlaması (F4)": ["F4.patl20.yuksek", "F4.patl60.yuksek", "F4.vsin_60.yuksek"],
    "içeriden alım (F8; yalnız K2)": ["F8.iceriden_90.yuksek", "F8.iceriden_180.yuksek", "F8.iceriden_tutar_180.yuksek", "F8.iceriden_alici_180.yuksek"],
    "52 hafta zirvesine yakınlık (F1)": ["F1.zirve_yakin_250.yuksek", "F1.yeni_zirve_250.yuksek", "F1.yeni_zirve_60.yuksek"],
    "bilanço boşluğu (F8)": ["F8.bilanco_bosluk_yukari.yuksek", "F8.bilanco_bosluk_hacim.yuksek"],
}


def _betim(X: pd.DataFrame, ort_dis: Optional[np.ndarray] = None) -> Dict[str, Any]:
    n = len(X)
    if not n:
        return {"n": 0}
    m = np.ones(n, bool) if ort_dis is None else ~ort_dis
    return {"n": n, "P_BK": float(X.BK.mean()), "P_CBK": float(X.CBK.mean()), "P_BKy": float(X.BKy.mean()), "P_CBKy": float(X.CBKy.mean()),
            "ort_fark": float(X.fark[m].mean()), "ortanca_r60": float(X.r60.median()), "BK": int(X.BK.sum()), "BKy": int(X.BKy.sum())}


def bb_anatomi() -> Dict[str, Any]:
    _muhur_kapisi()
    V = BK.bk_veri_yukle(); O = V["olaylar"]; O = O[O.r60.notna()]
    R = pd.read_pickle(os.path.join(BB_KOK, "gecis.pkl"))
    out: Dict[str, Any] = {"i": {}, "kontrol_r60_20_ustu": {}}
    sup = (O.tur == "kontrol") & (O.r60 > 20)
    out["kontrol_r60_20_ustu"] = {"n": int(sup.sum()), "olay": O[sup].index.tolist(), "r60": O[sup].r60.round(2).tolist(),
                                  "not": "kontrol örnekleminde r60 > 20 (+%2000): veri hatası şüphesi; ortalama farktan çıkarıldı, sayımlarda kaldı"}
    for tur in ("ruzgar", "kontrol"):
        for hk in ("K1", "K2", "birlesik"):
            X = O[(O.tur == tur) & ((O.hucre == hk) if hk != "birlesik" else True)]
            for dil, m in (("oynak", X.sg60 >= BB_AYAR["taban_oynak"]), ("sakin", X.sg60 < BB_AYAR["taban_oynak"]), ("hepsi", X.sg60.notna() | True)):
                Y = X[m.to_numpy()]
                out["i"][f"{tur}|{hk}|{dil}"] = _betim(Y, (Y.r60 > 20).to_numpy() if tur == "kontrol" else None)
    Or = O[O.tur == "ruzgar"]; bk = Or[Or.BK == 1]
    kume = Or.assign(ay=BK._bk_ay(Or.tarih)).groupby(["endustri", "ay"]).BK.sum().sort_values(ascending=False)
    top10 = set(kume.index[:10])
    bk_k = list(zip(bk.endustri.astype(str), BK._bk_ay(bk.tarih)))
    out["ii"] = {"BK": int(len(bk)), "biotech": int((bk.endustri == "Biotechnology").sum()),
                 "top10_kume": int(sum(k in top10 for k in bk_k)), "top10_liste": [[e, a, int(v)] for (e, a), v in kume.iloc[:10].items()],
                 "oynak_pay": float((bk.sg60 >= BB_AYAR["taban_oynak"]).mean()),
                 "K1": {"BK": int((bk.hucre == "K1").sum()), "biotech": int(((bk.hucre == "K1") & (bk.endustri == "Biotechnology")).sum())},
                 "K2": {"BK": int((bk.hucre == "K2").sum()), "biotech": int(((bk.hucre == "K2") & (bk.endustri == "Biotechnology")).sum())},
                 "BKy_biotech": int(((Or.BKy == 1) & (Or.endustri == "Biotechnology")).sum()), "BKy": int(Or.BKy.sum()),
                 "olay_biotech": int((Or.endustri == "Biotechnology").sum()), "olay": int(len(Or))}
    G1, G2 = R["G1"].set_index("test_id"), R["G2"].set_index("test_id")
    sut = ["KAT", "NET", "p_KAT", "p_NET", "q_KAT", "OYN_KAT", "S1", "S2", "S3", "S4"]
    out["iii"] = {h: [{"test": t, "G1": {k: (G1.loc[t, k].item() if hasattr(G1.loc[t, k], "item") else G1.loc[t, k]) for k in sut},
                       "G2": {k: (G2.loc[t, k].item() if hasattr(G2.loc[t, k], "item") else G2.loc[t, k]) for k in sut}} for t in ts]
                  for h, ts in BB_HIPOTEZ.items()}
    # (iv) iki kuyruk: geçiş 1, aynalar hariç, NET <= 0, KAT en büyük 10 (özellik başına en iyi yön); P(BKy) UÇ / dışı bk_tablo ile
    A = R["G1"][~R["G1"].ayna & (R["G1"].NET <= 0) & (R["G1"].KAT > 1)].sort_values("KAT", ascending=False)
    A = A.drop_duplicates(["aile", "ad"]).head(10)
    F = _ozellik_tum(); OL = _onliste_tum(); iv = []
    for _, h in A.iterrows():
        T = BK.bk_tablo(F[h.aile][h.ad], V["olaylar"], h.yon, h.tur, _sinif_tip(OL[(h.aile, h.ad)], _sinif(h.sinif)), B=20)
        b = T["ruzgar"]["birlesik"]
        iv.append({"test": h.test_id, "KAT": float(h.KAT), "NET": float(h.NET), "KAT_BKy": b["UC"]["P_BKy"] / b["DIS"]["P_BKy"],
                   "P_BK": [b["UC"]["P_BK"], b["DIS"]["P_BK"]], "P_BKy": [b["UC"]["P_BKy"], b["DIS"]["P_BKy"]], "n_UC": b["UC"]["n"]})
    out["iv"] = iv
    pd.to_pickle(out, os.path.join(BB_KOK, "anatomi.pkl"))
    return out


# ================================================================ YAZ (dondurulan kuralların keşif tablosu + md / json)
def _f(x: Any, d: int = 2, yuzde: bool = False) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    x = float(x)
    return f"{100 * x:.{d}f}" if yuzde else f"{x:.{d}f}"


def bb_kural_tablo(V: Dict[str, Any], B: pd.DataFrame, K: List[Dict[str, Any]], KP: Dict[str, Any]) -> List[Dict[str, Any]]:
    O = V["olaylar"]; Or = O[(O.tur == "ruzgar") & O.r60.notna()]; Ok = O[(O.tur == "kontrol") & O.r60.notna()]
    kal = {a_["havuz"] + ":" + a_["test"]: a_ for a_ in KP["tek"]}
    bir = {"+".join(c["uyeler"]): c for c in KP["birlesik_secilen"]}
    out = []
    for k in K:
        t = Or if k["taban"] == "tum" else Or[Or.sg60 >= BB_AYAR["taban_oynak"]]
        tk = Ok if k["taban"] == "tum" else Ok[Ok.sg60 >= BB_AYAR["taban_oynak"]]
        r = BK.bk_kural_degerlendir(k["kimlik"], B[k["kimlik"]], t, B=BB_AYAR["kural_B"])
        rk = BK.bk_kural_degerlendir(k["kimlik"] + "_kontrol", B[k["kimlik"]], tk.assign(tur="ruzgar"), B=1000)
        if k["tur"] == "tek":
            src = [a_ for a_ in KP["tek_dondur"] if a_["sutun"] == k["sart"][0][1] and a_["taban"] == k["taban"]][0]
        else:
            src = [c for c in KP["birlesik_dondur"]][0]
        out.append({"kural": {kk: v for kk, v in k.items()}, "kesif": {kk: v for kk, v in r.items() if kk not in ("yil",)}, "yil": r.get("yil"),
                    "kontrol": {"KAT_R": rk["KAT_R"], "NET_R": rk["NET_R"], "kapsama": rk["kapsama"], "R": rk["R"], "DIS": rk["DIS"],
                                "KAT95": rk.get("KAT95"), "NET95": rk.get("NET95")},
                    "S5": src["S5"], "z_K1": src["z_K1"], "K1_secim": src["K1"], "K2_sinama": src["K2"],
                    "kaynak": src.get("havuz", "birlesik") + ":" + (src.get("test") or "+".join(src.get("uyeler", [])))})
    _ = (kal, bir)
    return out


def bb_yaz() -> Dict[str, Any]:
    _muhur_kapisi()
    import bk_kurallar as KR
    V = BK.bk_veri_yukle()
    R = pd.read_pickle(os.path.join(BB_KOK, "gecis.pkl")); KP = pd.read_pickle(os.path.join(BB_KOK, "kural.pkl"))
    A = bb_anatomi()
    B = KR.kural_bayraklari(V)
    eski = pd.read_pickle(os.path.join(BB_KOK, "bayrak.pkl"))
    if not eski.reindex(B.index).equals(B):
        raise BBHata("kural bayrakları önceki koşuyla aynı değil")
    GT = json.load(open(os.path.join(BB_KOK, "kural_gelecek.json"), encoding="utf-8"))
    KT = bb_kural_tablo(V, B, KR.KURALLAR, KP)
    # günlükler: K1 / K2 (test başına)
    def _gun(yol):
        d = {}
        for s in open(yol, encoding="utf-8"):
            if s.strip():
                x = json.loads(s); sn = x.get("sinif")
                d[f"{x['aile']}.{x['ad']}.{x['yon']}" + (f".{sn}" if sn not in (None, "-") else "")] = x["sonuc"]
        return d
    L1 = _gun(os.path.join(BK.BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl")); L2 = _gun(BB_GUNLUK_K)
    G1, G2 = R["G1"], R["G2"]
    satir = []
    for (_, a), (_, b) in zip(G1.iterrows(), G2.set_index("test_id").loc[G1.test_id].reset_index().iterrows()):
        satir.append({"test": a.test_id, "tur": a.tur, "ayna": bool(a.ayna), "fiyat_duzeyi": bool(a.fiyat_duzeyi), "yalniz_K2": bool(a.yalniz_K2),
                      **{f"G1_{k}": (None if pd.isna(a[k]) else (bool(a[k]) if isinstance(a[k], (bool, np.bool_)) else float(a[k])))
                         for k in ["KAT", "NET", "p_KAT", "p_NET", "q_KAT", "OYN_KAT", "S1", "S2", "S3", "S4", "havuz"]},
                      "G1_K1": L1[a.test_id]["K1"], "G1_K2": L1[a.test_id]["K2"], "G1_n_UC": L1[a.test_id]["n_UC"],
                      **{f"G2_{k}": (None if pd.isna(b[k]) else (bool(b[k]) if isinstance(b[k], (bool, np.bool_)) else float(b[k])))
                         for k in ["KAT", "NET", "p_KAT", "p_NET", "q_KAT", "OYN_KAT", "S1", "S2", "S3", "S4", "havuz"]},
                      "G2_K1": L2[a.test_id]["K1"], "G2_K2": L2[a.test_id]["K2"], "G2_n_UC": L2[a.test_id]["n_UC"]})
    ozet = {"test_sayisi": len(G1), "ayna_atilan": G1[G1.ayna].test_id.tolist(), "BH_m": int((~G1.ayna).sum()),
            "fiyat_duzeyi_havuz_disi": [f"{a}.{b}" for a, b in BB_AYAR["fiyat_duzeyi"]],
            "fiyat_duzeyi_degerlendirilmemis": [f"{a}.{b}" for a, b in BB_AYAR["fiyat_duzeyi_degerlendirilmemis"]],
            "yalniz_K2": G1[G1.yalniz_K2].test_id.tolist(), "k2_yarilar_G1": R["k2_1"], "k2_yarilar_G2": R["k2_2"],
            "G1_kapi": {k: int(G1[k].sum()) for k in ["S1", "S2", "S3", "S4", "S1_S4", "havuz"]},
            "G2_kapi": {k: int(G2[k].sum()) for k in ["S1", "S2", "S3", "S4", "S1_S4", "havuz"]},
            "taban_n": R["taban_n"], "tekrar_uretim": R["tekrar_uretim"], "bagimsiz_nokta": R["bagimsiz_nokta"]}
    json.dump({"ozet": ozet, "anatomi": A, "testler": satir}, open(os.path.join(_DIZIN, "BK_KESIF_TABLO.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)
    kural_json = {"surum": KR.KR_SURUM, "uyari": "KEŞİF kuralları; doğrulanmamıştır (iz / aday değildir)", "gelecek_testi": GT,
                  "kume_top3": KP["kume_top"], "kume_top3_BK": KP["kume_top_BK"], "birlesik_denenen": KP["birlesik_denenen"],
                  "birlesik_k1_uygun": KP["birlesik_k1_uygun"], "esik_adaylari": len(KP["adaylar"]),
                  "korelasyon_atilan": KP["korelasyon_atilan"],
                  "tek_sinanan": [{kk: v for kk, v in a_.items()} for a_ in KP["tek"]],
                  "birlesik_sinanan": [{kk: v for kk, v in c.items() if kk != "bayrak"} for c in KP["birlesik_secilen"]], "kurallar": KT}
    json.dump(kural_json, open(os.path.join(_DIZIN, "BK_ADAY_KURALLAR.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    _md_kesif(ozet, A, satir, G1, G2)
    _md_kural(kural_json)
    log.info("yazıldı: BK_KESIF_TABLO.md/.json, BK_ADAY_KURALLAR.md/.json")
    return {"ozet": ozet}


def _md_kesif(oz, A, satir, G1, G2) -> None:
    L = ["# BK KEŞİF TABLOSU — iki geçiş (3 Aralık 2026; bk_birlestir.py)", "",
         "Keşif verisi (giriş <= 2024-12-31). Bu tablo SONUÇ DEĞİLDİR: keşif tablosudur; hiçbir satır iz ya da aday değildir. Mühür açılmadı.", "",
         "## 0. ANATOMİ (betimleme; test değil, doğrudan sayım)", "",
         "### (i) Oynak (sg60 >= 0,030) ve sakin olaylar; rüzgâr ve kontrol yan yana",
         f"Kontrol örnekleminde r60 > 20 olan {A['kontrol_r60_20_ustu']['n']} satır veri hatası şüphesiyle ortalama farktan çıkarıldı "
         f"(sayımlarda kaldı): {', '.join(f'{o} ({r})' for o, r in zip(A['kontrol_r60_20_ustu']['olay'], A['kontrol_r60_20_ustu']['r60']))}.", "",
         "| hücre | dilim | rüzgâr n | P(BK) % | P(ÇBK) % | P(BKy) % | ort. fark % | ortanca r60 % | kontrol n | P(BK) % | P(ÇBK) % | P(BKy) % | ort. fark % | ortanca r60 % |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for hk in ("K1", "K2", "birlesik"):
        for dil in ("oynak", "sakin", "hepsi"):
            a = A["i"][f"ruzgar|{hk}|{dil}"]; b = A["i"][f"kontrol|{hk}|{dil}"]
            L.append(f"| {hk} | {dil} | {a['n']} | {_f(a['P_BK'], 2, 1)} | {_f(a['P_CBK'], 2, 1)} | {_f(a['P_BKy'], 2, 1)} | {_f(a['ort_fark'], 2, 1)} | "
                     f"{_f(a['ortanca_r60'], 2, 1)} | {b['n']} | {_f(b['P_BK'], 2, 1)} | {_f(b['P_CBK'], 2, 1)} | {_f(b['P_BKy'], 2, 1)} | "
                     f"{_f(b['ort_fark'], 2, 1)} | {_f(b['ortanca_r60'], 2, 1)} |")
    ii = A["ii"]
    L += ["", "### (ii) Büyük kazananların yeri",
          f"- Keşif rüzgâr olaylarında BK {ii['BK']}; bunların {ii['biotech']}'i (%{100 * ii['biotech'] / ii['BK']:.1f}) Biotechnology "
          f"(K1 {ii['K1']['biotech']} / {ii['K1']['BK']}, K2 {ii['K2']['biotech']} / {ii['K2']['BK']}); Biotechnology olayların "
          f"%{100 * ii['olay_biotech'] / ii['olay']:.1f}'i, BKy'lerin {ii['BKy_biotech']} / {ii['BKy']}'i.",
          f"- En büyük 10 sektör-ay kümesinden gelen BK: {ii['top10_kume']} (%{100 * ii['top10_kume'] / ii['BK']:.1f}). Kümeler (alt sektör, ay, BK): "
          + "; ".join(f"{e} {a} {v}" for e, a, v in ii["top10_liste"]) + ".",
          f"- BK'lerin %{100 * ii['oynak_pay']:.1f}'i oynak dilimde.", "",
          "### (iii) Büyük kazananı AYIRMAYAN hipotezler (geçiş 1 / geçiş 2: KAT, NET puan, q, S1-S4 geçen)", "",
          "| hipotez | test | G1 KAT | G1 NET | G1 q | G1 kapı | G2 KAT | G2 NET | G2 q | G2 kapı |", "|---|---|---|---|---|---|---|---|---|---|"]
    kp = lambda d: "".join(k[1] for k in ("S1", "S2", "S3", "S4") if d[k]) or "-"  # noqa: E731
    for h, ts in A["iii"].items():
        for t in ts:
            a, b = t["G1"], t["G2"]
            L.append(f"| {h} | {t['test']} | {_f(a['KAT'])} | {_f(a['NET'], 2, 1)} | {_f(a['q_KAT'], 3)} | {kp(a)} | {_f(b['KAT'])} | "
                     f"{_f(b['NET'], 2, 1)} | {_f(b['q_KAT'], 3)} | {kp(b)} |")
    L += ["", "### (iv) İki kuyruğu birden büyüten en güçlü 10 özellik (geçiş 1; KAT > 1, NET <= 0; KAT sırasıyla)", "",
          "| test | UÇ n | P(BK) UÇ / dışı % | KAT | P(BKy) UÇ / dışı % | KAT(BKy) | NET puan |", "|---|---|---|---|---|---|---|"]
    for x in A["iv"]:
        L.append(f"| {x['test']} | {x['n_UC']} | {_f(x['P_BK'][0], 1, 1)} / {_f(x['P_BK'][1], 1, 1)} | {_f(x['KAT'])} | "
                 f"{_f(x['P_BKy'][0], 1, 1)} / {_f(x['P_BKy'][1], 1, 1)} | {_f(x['KAT_BKy'])} | {_f(x['NET'], 2, 1)} |")
    L += ["", "## 1. Kapı özeti", "",
          f"- Test: {oz['test_sayisi']} (günlük). Ayna (ön listede 'iki' yönlü İKİLİ özelliklerin 0 sınıfı) atıldı: {len(oz['ayna_atilan'])} -> BH m = {oz['BH_m']}.",
          f"- Fiyat düzeyi (§14 D2) havuz dışı: {', '.join(oz['fiyat_duzeyi_havuz_disi'])} (BH m'inde sayıldı). Ailelerce zaten değerlendirilmemiş: "
          f"{', '.join(oz['fiyat_duzeyi_degerlendirilmemis'])}.",
          f"- Yalnız K2 (K1 dolu < %30; S3 giriş 2023 / 2024 yarılarında): {', '.join(oz['yalniz_K2'])}.",
          f"- GEÇİŞ 1 (koşulsuz): {oz['G1_kapi']}. GEÇİŞ 2 (taban sg60 >= 0,030; rüzgâr {oz['taban_n']['ruzgar']}, kontrol {oz['taban_n']['kontrol']}): {oz['G2_kapi']}.",
          "", "## 2. Bütün testler (test başına bir satır; G1 = koşulsuz, G2 = oynak taban; NET puan; kapı = S1..S4 geçenler; H = havuz)", "",
          "| test | G1 KAT | G1 NET | G1 p_NET | G1 q | G1 OYN | G1 K1 KAT/NET | G1 K2 KAT/NET | G1 kapı | G2 KAT | G2 NET | G2 p_NET | G2 q | G2 OYN | G2 K1 KAT/NET | G2 K2 KAT/NET | G2 kapı | not |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in satir:
        k1 = lambda d: f"{_f(d['KAT'])}/{_f(d['NET'], 1, 1)}"  # noqa: E731
        g = lambda p: ("".join(k[1] for k in ("S1", "S2", "S3", "S4") if s[f"{p}_{k}"]) or "-") + (" H" if s[f"{p}_havuz"] else "")  # noqa: E731
        notu = ",".join(x for x, v in (("ayna", s["ayna"]), ("fiyat", s["fiyat_duzeyi"]), ("yalnızK2", s["yalniz_K2"])) if v)
        L.append(f"| {s['test']} | {_f(s['G1_KAT'])} | {_f(s['G1_NET'], 2, 1)} | {_f(s['G1_p_NET'], 3)} | {_f(s['G1_q_KAT'], 3)} | {_f(s['G1_OYN_KAT'])} | "
                 f"{k1(s['G1_K1'])} | {k1(s['G1_K2'])} | {g('G1')} | {_f(s['G2_KAT'])} | {_f(s['G2_NET'], 2, 1)} | {_f(s['G2_p_NET'], 3)} | "
                 f"{_f(s['G2_q_KAT'], 3)} | {_f(s['G2_OYN_KAT'])} | {k1(s['G2_K1'])} | {k1(s['G2_K2'])} | {g('G2')} | {notu} |")
    L += ["", "Yeniden üretim: koşulsuz 6 test (F1, F2, F4 x2, F5, F8) bk_tablo ile aynı tohumla günlükle eşit (en büyük fark 0). "
          "Bağımsız (bk_ortak'sız) nokta tahmini 2 test x 2 geçişte KAT / NET / UÇ n eşit.", ""]
    open(os.path.join(_DIZIN, "BK_KESIF_TABLO.md"), "w", encoding="utf-8").write("\n".join(L))


def _md_kural(J: Dict[str, Any]) -> None:
    L = ["# BK ADAY KURALLAR — keşifte dondurulan kurallar (3 Aralık 2026; bk_kurallar.py)", "",
         "BUNLAR KEŞİF KURALLARIDIR; doğrulanmamıştır. İz / aday değildir. Doğrulama: ön kayıt §8, mühürlü dönem (giriş >= 2025-04-01).", "",
         f"- Gelecek testi (bk_gelecek_testi, 3 kesik): geçen {J['gelecek_testi']['gecti']}, red {J['gelecek_testi']['red'] or 'yok'}.",
         f"- Tek kural: {len(J['tek_sinanan'])} özellik K1 eşiğiyle K2'de sınandı ({J['esik_adaylari']} havuz üyesinden korelasyonla teke inen "
         f"{len(J['korelasyon_atilan'])} atıldı). Birleşik: {J['birlesik_denenen']} birleşim denendi, {J['birlesik_k1_uygun']}'i K1 şartlarına uydu, "
         f"K1 z sırasıyla {len(J['birlesik_sinanan'])}'ü K2'de sınandı.",
         f"- S5 kümeleri (keşifte en çok BK çıkaran 3 sektör-ay): {J['kume_top3']} (BK {J['kume_top3_BK']}); ayrıca Biotechnology çıkarılır.", "",
         "## Dondurulan kurallar (keşif birleşik; taban içinde; KAT / NET %95 aralığı ay kümeli bootstrap 5.000)", "",
         "| kural | taban | tanım | kapsama % | n R | BK R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | KAT [%95] | NET puan [%95] | K1 KAT / NET | K2 KAT / NET | S5 küme KAT / NET | S5 biotech KAT / NET | kontrol KAT / NET |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in J["kurallar"]:
        k, e = x["kural"], x["kesif"]; h = e["hucreler"]
        L.append(f"| {k['kimlik']} | {k['taban']} | {k['tanim']} | {_f(e['kapsama'], 1, 1)} | {e['R']['n']} | {e['BK_R']} | "
                 f"{_f(e['R']['P_BK'], 1, 1)} / {_f(e['DIS']['P_BK'], 1, 1)} | {_f(e['R']['P_CBK'], 1, 1)} / {_f(e['DIS']['P_CBK'], 1, 1)} | "
                 f"{_f(e['R']['P_BKy'], 1, 1)} / {_f(e['DIS']['P_BKy'], 1, 1)} | {_f(e['R']['P_CBKy'], 1, 1)} / {_f(e['DIS']['P_CBKy'], 1, 1)} | "
                 f"{_f(e['KAT_R'])} [{_f(e['KAT95'][0])}, {_f(e['KAT95'][1])}] | {_f(e['NET_R'], 2, 1)} [{_f(e['NET95'][0], 2, 1)}, {_f(e['NET95'][1], 2, 1)}] | "
                 f"{_f(h['K1']['KAT_R'])} / {_f(h['K1']['NET_R'], 2, 1)} | {_f(h['K2']['KAT_R'])} / {_f(h['K2']['NET_R'], 2, 1)} | "
                 f"{_f(x['S5']['kume_disi']['KAT'])} / {_f(x['S5']['kume_disi']['NET'], 2, 1)} | {_f(x['S5']['biotech_disi']['KAT'])} / "
                 f"{_f(x['S5']['biotech_disi']['NET'], 2, 1)} | {_f(x['kontrol']['KAT_R'])} / {_f(x['kontrol']['NET_R'], 2, 1)} |")
    L += ["", "## Kural ayrıntısı (formül, kaynak, K1 / K2 hücre tabloları)", ""]
    for x in J["kurallar"]:
        k, e = x["kural"], x["kesif"]
        L += [f"### {k['kimlik']} ({k['tur']}; taban {k['taban']}; {k['gecis']})", f"- Tanım: {k['tanim']}", f"- Formül: `{k['formul']}`",
              f"- Kaynak özellik: {k['kaynak_ozellik']}; şartlar {k['sart']}; seçim K1 z = {_f(x['z_K1'])}",
              "", "| hücre | n R | P(BK) R / dışı % | P(ÇBK) R / dışı % | P(BKy) R / dışı % | P(ÇBKy) R / dışı % | ort. fark R / dışı % | ortanca r60 R / dışı % | KAT | NET puan | kapsama % |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for hk in ("K1", "K2"):
            q = e["hucreler"][hk]
            L.append(f"| {hk} | {q['R']['n']} | {_f(q['R']['P_BK'], 1, 1)} / {_f(q['DIS']['P_BK'], 1, 1)} | {_f(q['R']['P_CBK'], 1, 1)} / {_f(q['DIS']['P_CBK'], 1, 1)} | "
                     f"{_f(q['R']['P_BKy'], 1, 1)} / {_f(q['DIS']['P_BKy'], 1, 1)} | {_f(q['R']['P_CBKy'], 1, 1)} / {_f(q['DIS']['P_CBKy'], 1, 1)} | "
                     f"{_f(q['R']['ort_fark'], 1, 1)} / {_f(q['DIS']['ort_fark'], 1, 1)} | {_f(q['R']['ortanca_r60'], 1, 1)} / {_f(q['DIS']['ortanca_r60'], 1, 1)} | "
                     f"{_f(q['KAT_R'])} | {_f(q['NET_R'], 2, 1)} | {_f(q['kapsama'], 1, 1)} |")
        L.append("")
    L += ["## Sınanıp dondurulMAYAN tek kurallar (K1 eşiği; neden)", "", "| havuz | özellik | şart | K1 KAT / NET | K2 KAT / NET | S5 | neden |", "|---|---|---|---|---|---|---|"]
    for a_ in J["tek_sinanan"]:
        ok = a_["K2_ok"] and a_["S5"]["S5"] and a_.get("kapsama_birlesik_ok", True)
        if ok:
            continue
        ned = ", ".join(n for n, v in (("K2 tutmadı", not a_["K2_ok"]), ("S5 küme", not a_["S5"]["S5_kume"]), ("S5 biotech", not a_["S5"]["S5_biotech"]),
                                       ("birleşik kapsama", not a_.get("kapsama_birlesik_ok", True))) if v)
        L.append(f"| {a_['havuz']} | {a_['test']} | {a_['sutun']} {a_['islem']} {a_['esik'] if isinstance(a_['esik'], str) else round(a_['esik'], 5)} | "
                 f"{_f(a_['K1']['KAT'])} / {_f(a_['K1']['NET'], 2, 1)} | {_f(a_['K2']['KAT'])} / {_f(a_['K2']['NET'], 2, 1)} | {a_['S5']['S5']} | {ned} |")
    L += ["", "## Sınanan birleşik kurallar", "", "| üyeler | taban | K1 kapsama % | K1 KAT / NET | K1 z | K2 KAT / NET | S5 | birleşik kapsama % | sonuç |",
          "|---|---|---|---|---|---|---|---|---|"]
    for c in J["birlesik_sinanan"]:
        ok = c["K2_ok"] and c["S5"]["S5"] and c["kapsama_birlesik_ok"]
        L.append(f"| {' + '.join(c['uyeler'])} | {c['taban']} | {_f(c['K1']['kapsama'], 1, 1)} | {_f(c['K1']['KAT'])} / {_f(c['K1']['NET'], 2, 1)} | {_f(c['z_K1'])} | "
                 f"{_f(c['K2']['KAT'])} / {_f(c['K2']['NET'], 2, 1)} | {c['S5']['S5']} | {_f(c['birlesik']['kapsama'], 1, 1)} | "
                 f"{'DONDURULDU' if ok else 'atıldı (' + ('K2 tutmadı' if not c['K2_ok'] else 'birleşik kapsama < %5' if not c['kapsama_birlesik_ok'] else 'S5') + ')'} |")
    L += ["", "Korelasyonla teke inenler (|Spearman| > 0,7; K1): " + "; ".join(f"{x['atilan']} -> {x['kalan']} (r {x['r']:.2f})" for x in J["korelasyon_atilan"]), ""]
    open(os.path.join(_DIZIN, "BK_ADAY_KURALLAR.md"), "w", encoding="utf-8").write("\n".join(L))


def _cakisma_kontrol_bb(_once=_CK_ONCE_BB, _dosya="bk_birlestir.py"):
    g = globals()
    std = {"_CK_ONCE_BB", "_cakisma_kontrol_bb", "_DIZIN", "_h", "log"}
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bb()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description="BK birleştirme")
    ap.add_argument("komut", choices=["gecis", "kural", "anatomi", "yaz"])
    a_ = ap.parse_args()
    try:
        if a_.komut == "gecis":
            R_ = bb_gecis()
            print("tekrar üretim:", json.dumps(R_["tekrar_uretim"], ensure_ascii=False, default=str)[:3000])
        else:
            fn = globals().get(f"bb_{a_.komut}")
            if fn is None:
                raise BBHata(f"komut henüz yok: {a_.komut}")
            fn()
    except (BBHata, BK.BKHata) as ex:
        log.error("DURDU: %s", ex); sys.exit(1)
    except Exception as ex:  # noqa: BLE001
        log.exception("beklenmeyen hata: %s", ex); sys.exit(2)
