"""BK aile F1 — FİYAT KONUMU VE GEÇMİŞ GETİRİ (aile/F1_fiyat.py; şablon: bk_aile_sablon.py).

Bütün özellikler yalnız olay hissesinin t ve öncesi GEÇERLİ kapanışlarından (veri['C'] sonlu) hesaplanır; 'n gün' = son n geçerli bar
(t dahil). Tek istisna: minervini_sablon özelliğinin RS koşulu (12-1 momentumun o günkü evren içi yüzdeliği, bk_evren_sira; t satırının
kesiti). t_i satırından sonraki hiçbir matris satırı okunmaz (her sütun [0 .. t_i] dilimiyle kesilir).

Komutlar (sıra değişmez):
  python aile/F1_fiyat.py onliste      -> ön listeyi bir kez yazar (değiştirilemez)
  python aile/F1_fiyat.py gelecek      -> özellikleri hesaplar, gelecek testini koşar, F1.pkl yazar
  python aile/F1_fiyat.py denetim      -> dolu pay (K1 / K2), yüzdelikler, sabit sütun / sonsuz denetimi (sonuca bakmaz)
  python aile/F1_fiyat.py degerlendir  -> her özellik bir kez bk_degerlendir; F1_sonuc.json
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any, Dict, List

import numpy as np
import pandas as pd

_KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _KOK)
import bk_ortak as BK  # noqa: E402

AILE = "F1"
log = logging.getLogger(f"col.bk_{AILE}")

# Çakışma kapısı (CLAUDE.md): bu modül bellekte aynı adlı başka bir F1 tanımını ezmez.
if "_F1_FIYAT_YUKLENDI" in globals() and globals().get("AILE") != "F1":
    raise RuntimeError("çakışma kapısı: bellekte başka bir aile tanımı var (AILE != F1)")
_F1_FIYAT_YUKLENDI = True

_GH = "George-Hwang 2004 (52 hafta zirvesine yakınlık yüksek getiri; BK_WEB_AKADEMIK H5)"
_YA = "Yartseva 2025 (multibagger: dibe yakın ve son 3-6 ayı düşmüş iyi, 1 ay momentum artı; BK_WEB_UYGULAYICI H5, AKADEMIK H16)"
_JT = "Jegadeesh-Titman momentum (orta vade süreklilik) / O'Neil-AAII göreli güç (BK_WEB_UYGULAYICI H6)"

ONLISTE: List[Dict[str, Any]] = [
    {"ad": "r5", "formul": "C[t] / C[t-5 geçerli bar] - 1 (6 geçerli kapanış şart)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "kısa vade geri dönüş (Jegadeesh 1990, Lehmann 1990) ile kısa vade süreklilik çelişir -> iki"},
    {"ad": "r20", "formul": "C[t] / C[t-20] - 1 (21 geçerli kapanış)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_YA}: 1 ay momentum artı; kısa vade geri dönüş literatürü eksi -> iki"},
    {"ad": "r60", "formul": "C[t] / C[t-60] - 1 (61 geçerli kapanış)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_YA}: 3 ay getirisi eksi; {_JT}: artı -> iki"},
    {"ad": "r120", "formul": "C[t] / C[t-120] - 1 (121 geçerli kapanış)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_YA}: 6 ay getirisi eksi; {_JT}: 6 ay momentum artı -> iki"},
    {"ad": "r250", "formul": "C[t] / C[t-250] - 1 (251 geçerli kapanış)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_JT} artı; uzun vade geri dönüş (De Bondt-Thaler) eksi -> iki"},
    {"ad": "mom_12_1", "formul": "C[t-20] / C[t-250] - 1 (250 gün getirisi, son 20 gün hariç; 251 geçerli kapanış)", "yon": "iki",
     "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_JT}: yüksek göreli güç (O'Neil RS ort. %87) kazanan öncesi tipik; Yartseva: multibagger içinde ters -> iki"},
    {"ad": "zirve_yakin_250", "formul": "C[t] / max(son 250 geçerli kapanış, t dahil) (250 kapanış şart); 250 gün tepeden düşüş "
     "derinliği = 1 - bu değer (aynı sıra; ayrı test değil)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": f"{_GH} yüksek; {_YA} düşük (zirveye yakınlık eksi) -> çelişki, iki"},
    {"ad": "dip_uzak_250", "formul": "C[t] / min(son 250 geçerli kapanış) - 1 (250 kapanış şart)", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "Minervini / AAII: dipten >= %25 yukarıda (yüksek); Yartseva: dibe yakın (düşük) -> iki"},
    {"ad": "aralik_konum_250", "formul": "(C[t] - min250) / (max250 - min250), son 250 geçerli kapanış; max = min ise NaN", "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": f"{_YA}: 12 ay aralıktaki yer eksi ve güçlü anlamlı; {_GH} artı -> iki"},
    {"ad": "dusus_tum", "formul": "C[t] / max(bütün geçerli kapanışlar <= t) - 1 (veri 2015-06-01'de başlar; en az 120 kapanış şart)",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "tepeden derin düşüş: Cemal çöl tanımı / dipten dönüş (düşük = derin, iyi?) ile çöken hissenin çökmeye devamı çelişir -> iki"},
    {"ad": "yeni_zirve_250", "formul": "1 eğer C[t] >= max(son 250 geçerli kapanış, t dahil), değilse 0 (250 kapanış şart)", "yon": "iki",
     "duzey": "hisse", "tur": "ikili", "hipotez": f"{_GH} / O'Neil yeni zirve kırılımı; Yartseva tersi -> iki"},
    {"ad": "yeni_zirve_60", "formul": "1 eğer C[t] >= max(son 60 geçerli kapanış, t dahil), değilse 0 (60 kapanış şart)", "yon": "iki",
     "duzey": "hisse", "tur": "ikili", "hipotez": "kısa vade kırılım (uygulayıcı) ile kısa vade geri dönüş çelişir -> iki"},
    {"ad": "sma20_konum", "formul": "C[t] / ort(son 20 geçerli kapanış) - 1", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "kısa trend üstü (uygulayıcı) ile aşırı uzama geri dönüşü çelişir -> iki"},
    {"ad": "sma50_konum", "formul": "C[t] / ort(son 50 geçerli kapanış) - 1", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Minervini: C > SMA50 (yüksek); Yartseva dip (düşük) -> iki"},
    {"ad": "sma200_konum", "formul": "C[t] / ort(son 200 geçerli kapanış) - 1", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Minervini / uzun trend: C > SMA200 (yüksek); Yartseva dip / geri dönüş (düşük) -> iki"},
    {"ad": "sma200_egim", "formul": "SMA200[t] / SMA200[t-20 geçerli bar] - 1 (220 kapanış şart)", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "Minervini: SMA200 20 gün önceden yüksek (yükselen uzun trend) iyi; dip dönüşü için düşen eğim -> iki"},
    {"ad": "sma_dizilim", "formul": "kategorik: 'boga' C>SMA20>SMA50>SMA200; 'ayi' C<SMA20<SMA50<SMA200; diğer 'karisik' "
     "(200 kapanış şart)", "yon": "yuksek", "duzey": "hisse", "tur": "kategorik", "siniflar": ["boga", "ayi"],
     "hipotez": "ortalamaların dizilimi: boğa dizilimi (Minervini aşama 2) iyi; ayı dizilimi (dip, Yartseva) iyi -> iki sınıf ayrı test"},
    {"ad": "minervini_sablon", "formul": "1 eğer 8 koşul: C>SMA150, C>SMA200; SMA150>SMA200; SMA200[t]>SMA200[t-20]; SMA50>SMA150 ve "
     "SMA50>SMA200; C>SMA50; C>=1,25 x min250 kapanış; C>=0,75 x max250 kapanış; RS = mom_12_1'in t günü evren içi yüzdeliği >= 0,70 "
     "(bk_evren_sira); 251 kapanış şart", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "Minervini trend şablonu (BK_WEB_UYGULAYICI H8, GÖRÜŞ) yüksek; Yartseva tersi -> iki"},
    {"ad": "bilgi_surekliligi", "formul": "ID = işaret(r250) x (düşen gün payı - yükselen gün payı), son 250 günlük getiri (251 "
     "kapanış); düşük ID = sürekli bilgi", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Da-Gurun-Warachka 2014 (BK_WEB_AKADEMIK H8): sürekli (düşük ID) gelen artış sürer; ani sıçrama (yüksek ID) piyango / "
     "büyük hareket ile ilgili olabilir -> iki"},
    {"ad": "maks_geri_cekilme_250", "formul": "min_k (C[k] / max(C[..k]) - 1), son 250 geçerli kapanış penceresi içinde (<= 0)",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "derin geri çekilme yaşamış hisse (çöl / dip) ile çöken hissenin sürmesi çelişir -> iki"},
    {"ad": "dipten_toparlanma", "formul": "(C[t] - min250) / (max(son 250 penceresinde dibe kadarki kapanışlar) - min250); payda 0 ise "
     "NaN; 1'i geçebilir", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "dipten erken toparlanma (çöl kırılımı, dönüş) iyi mi, toparlanmamış dip mi iyi (Yartseva) -> iki"},
    {"ad": "yartseva_dip", "formul": "1 eğer aralik_konum_250 <= 0,25 VE r120 < 0, değilse 0 (ikisi de dolu şart)", "yon": "iki",
     "duzey": "hisse", "tur": "ikili",
     "hipotez": f"{_YA} birleşik (dibe yakın ve son 6 ayı düşmüş = sonraki yıl getirisi yüksek); örneklem kazananlara göre seçilmiş -> iki"},
]

_AD = [o["ad"] for o in ONLISTE]


# ----------------------------------------------------------------------------------------------- hesap çekirdeği
def _sma(w: np.ndarray, n: int, son: int = 0) -> float:
    """w: geçerli kapanışlar (t sonda). son=k: t-k barında biten n ortalaması."""
    if len(w) < n + son:
        return np.nan
    e = len(w) - son
    return float(w[e - n:e].mean())


def _olay_ozellik(w: np.ndarray) -> Dict[str, Any]:
    """w: hissenin t dahil bütün geçerli kapanışları (float64, artan zaman). Döner: özellik sözlüğü (RS hariç minervini ön koşulları)."""
    n = len(w); c = w[-1]; r: Dict[str, Any] = {a: np.nan for a in _AD}
    r["_mv_on"] = np.nan
    if n < 2 or not np.isfinite(c) or c <= 0:
        return r
    for a, k in (("r5", 5), ("r20", 20), ("r60", 60), ("r120", 120), ("r250", 250)):
        if n >= k + 1:
            r[a] = c / w[-1 - k] - 1.0
    if n >= 251:
        r["mom_12_1"] = w[-21] / w[-251] - 1.0
    if n >= 250:
        p = w[-250:]; mx = p.max(); mn = p.min()
        r["zirve_yakin_250"] = c / mx
        r["dip_uzak_250"] = c / mn - 1.0
        r["aralik_konum_250"] = (c - mn) / (mx - mn) if mx > mn else np.nan
        r["yeni_zirve_250"] = float(c >= mx)
        runmax = np.maximum.accumulate(p)
        r["maks_geri_cekilme_250"] = float((p / runmax - 1.0).min())
        kd = int(np.argmin(p)); tepe = p[:kd + 1].max()
        r["dipten_toparlanma"] = (c - mn) / (tepe - mn) if tepe > mn else np.nan
    if n >= 120:
        r["dusus_tum"] = c / w.max() - 1.0
    if n >= 60:
        r["yeni_zirve_60"] = float(c >= w[-60:].max())
    s20, s50, s150, s200 = _sma(w, 20), _sma(w, 50), _sma(w, 150), _sma(w, 200)
    if np.isfinite(s20):
        r["sma20_konum"] = c / s20 - 1.0
    if np.isfinite(s50):
        r["sma50_konum"] = c / s50 - 1.0
    if np.isfinite(s200):
        r["sma200_konum"] = c / s200 - 1.0
        r["sma_dizilim"] = "boga" if (c > s20 > s50 > s200) else ("ayi" if (c < s20 < s50 < s200) else "karisik")
    s200g = _sma(w, 200, son=20)
    if np.isfinite(s200) and np.isfinite(s200g):
        r["sma200_egim"] = s200 / s200g - 1.0
    if n >= 251:
        g = np.diff(np.log(w[-251:]))
        isaret = np.sign(r["r250"])
        r["bilgi_surekliligi"] = float(isaret * ((g < 0).mean() - (g > 0).mean()))
        mx = w[-250:].max(); mn = w[-250:].min()
        r["_mv_on"] = float(c > s150 and c > s200 and s150 > s200 and s200 > s200g and s50 > s150 and s50 > s200 and c > s50
                            and c >= 1.25 * mn and c >= 0.75 * mx)
    if np.isfinite(r["aralik_konum_250"]) and np.isfinite(r["r120"]):
        r["yartseva_dip"] = float(r["aralik_konum_250"] <= 0.25 and r["r120"] < 0)
    return r


def _mom_matris(veri: Dict[str, Any]) -> np.ndarray:
    """12-1 momentum matrisi (tarih x sembol): her hücre o hissenin o güne kadarki geçerli kapanışlarından (yalnız geçmiş)."""
    C = veri["C"]; T, J = C.shape
    M = np.full((T, J), np.nan)
    for j in range(J):
        col = np.asarray(C[:, j], dtype=np.float64); idx = np.flatnonzero(np.isfinite(col))
        if len(idx) < 251:
            continue
        cv = col[idx]
        with np.errstate(invalid="ignore", divide="ignore"):
            M[idx[250:], j] = cv[230:-20] / cv[:-250] - 1.0
    return M


def ozellik(veri: Dict[str, Any]) -> pd.DataFrame:
    """Yalnız veri sözlüğü; her olay için t_i dahil, sonrası hariç kapanışlar."""
    O = veri["olaylar"]; C = veri["C"]
    sat: Dict[str, Dict[str, Any]] = {}
    for j, g in O.groupby("j"):
        j = int(j)
        try:
            col = np.asarray(C[:, j], dtype=np.float64)
        except Exception as e:  # noqa: BLE001
            log.error("sütun okunamadı j=%s: %s", j, e); continue
        for oid, ti in zip(g.index, g.t_i.to_numpy(int)):
            if ti < 0 or ti >= len(col) or not np.isfinite(col[ti]):
                sat[oid] = {a: np.nan for a in _AD}; continue
            w = col[:ti + 1]; w = w[np.isfinite(w)]
            sat[oid] = _olay_ozellik(w)
    F = pd.DataFrame.from_dict(sat, orient="index").reindex(O.index)
    rs = BK.bk_evren_sira(veri, _mom_matris(veri), olaylar=O)
    on = F.pop("_mv_on").astype(float)
    F["minervini_sablon"] = np.where(on.notna() & rs.notna(), ((on > 0.5) & (rs >= 0.70)).astype(float), np.nan)
    F["sma_dizilim"] = F["sma_dizilim"].astype(object).where(F["sma_dizilim"].notna(), None)
    for a in _AD:
        if a != "sma_dizilim":
            F[a] = pd.to_numeric(F[a], errors="coerce").astype(float)
    return F[_AD]


# ----------------------------------------------------------------------------------------------- adımlar
def _yol_pkl() -> str:
    return os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl")


def adim_onliste() -> Dict[str, Any]:
    yol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol):
        k = BK.bk_onliste_oku(AILE); log.info("ön liste zaten var (sha %s)", k["sha"][:12]); return k
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def adim_gelecek() -> Dict[str, Any]:
    BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    if G["red"]:
        log.warning("gelecek testi reddetti: %s", G["red"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(_yol_pkl())
    return {"gecti": G["gecti"], "red": G["red"]}


def adim_denetim() -> Dict[str, Any]:
    """Sonuca bakmadan: dolu pay (K1 / K2, rüzgâr), yüzdelikler, sonsuz / sabit sütun."""
    V = BK.bk_veri_yukle(); O = V["olaylar"]; F = pd.read_pickle(_yol_pkl())
    out = {}
    R = O.tur == "ruzgar"
    for a in _AD:
        x = F[a]
        d = {"dolu_K1": float(x[R & (O.hucre == "K1")].notna().mean()), "dolu_K2": float(x[R & (O.hucre == "K2")].notna().mean()),
             "dolu_kontrol": float(x[~R].notna().mean())}
        if a == "sma_dizilim":
            d["siniflar"] = {str(k): int(v) for k, v in x[R].value_counts(dropna=False).items()}
        else:
            xv = x[R].dropna().to_numpy(float)
            d["sonsuz"] = int((~np.isfinite(xv)).sum())
            d["yuzdelik_1_25_50_75_99"] = [float(v) for v in np.percentile(xv[np.isfinite(xv)], [1, 25, 50, 75, 99])] if len(xv) else None
            d["essiz"] = int(len(np.unique(xv)))
            if a in ("yeni_zirve_250", "yeni_zirve_60", "minervini_sablon", "yartseva_dip"):
                d["pay_1"] = float(xv.mean()) if len(xv) else None
        out[a] = d
    return out


def adim_degerlendir() -> Dict[str, Any]:
    L = BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    gec = json.load(open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_gelecek.json"), encoding="utf-8"))
    F = pd.read_pickle(_yol_pkl())
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": gec, "ozellik": {}, "tablo": {}}
    for o in L["liste"]:
        if o["ad"] not in gec["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        try:
            Rr = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        except Exception as e:  # noqa: BLE001
            log.exception("değerlendirme hatası %s", o["ad"]); sonuc["ozellik"][o["ad"]] = {"durum": f"HATA: {e}"}; continue
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in Rr["testler"]]
        sonuc["tablo"][o["ad"]] = [{"yon": t["yon"], "sinif": t["sinif"],
                                   "birlesik": {k: t["ruzgar"]["birlesik"][k] for k in ("UC", "DIS", "KAT", "NET", "OYN_KAT", "p_KAT", "p_NET")},
                                   "K1": {k: t["ruzgar"]["K1"][k] for k in ("KAT", "NET")},
                                   "K2": {k: t["ruzgar"]["K2"][k] for k in ("KAT", "NET")},
                                   "kapsama": t["ruzgar"]["kapsama"], "kontrol": t["kontrol"]} for t in Rr["testler"]]
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    komut = sys.argv[1] if len(sys.argv) > 1 else ""
    if komut == "onliste":
        k = adim_onliste(); print("ön liste sha", k["sha"], len(k["liste"]))
    elif komut == "gelecek":
        g = adim_gelecek()
        with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_gelecek.json"), "w", encoding="utf-8") as f:
            json.dump(g, f, ensure_ascii=False, indent=1)
        print(json.dumps(g, ensure_ascii=False))
    elif komut == "denetim":
        print(json.dumps(adim_denetim(), ensure_ascii=False, indent=1))
    elif komut == "degerlendir":
        s = adim_degerlendir(); print("değerlendirildi:", len(s["ozellik"]))
    else:
        print(__doc__)
