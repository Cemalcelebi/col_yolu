# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2b — D1 (KAÇINMA BİRLEŞİK) BAĞIMSIZ DENETİM (8 Aralık 2026).

İş tanımı / ön kayıt: arastirma_cikti/iz_ara/IZ_ARA2B_IS_TANIMI_2026-12-08.md (D1; ortak cetvel değişiklikleri:
bootstrap öncesi (giris_gunu, sembol) sıralaması, B = 20.000, tohum 1; eş dışlama 'ham okuma'; karar şartları
tablosu) ve IZ_ARA2_IS_TANIMI_2026-12-08.md (bölüm 1 ortak cetvel, bölüm 4 denetçi maddeleri).

KÖRLÜK: ölçüm ajanının raporu (IZ_ARA2B_RAPOR.md), kodu (iz_ara2b.py, test_iz_ara2b.py), uygulama notu
(IZ_ARA2B_KONTROL.md), sonuç json'ları ve satır dosyaları (olay_D*.csv) OKUNMAZ. Ölçüm json'u (iz_ara2b_sonuc.json)
yalnız `karsilastir` komutunda, bütün denetim sayıları ara dosyalara yazıldıktan SONRA açılır.

Girdiler: ham fiyat (fiyat_2013.pkl; ortak cetvel ile), veri2/sec_tum.parquet + veri2/sec_ham/ ham JSON,
veri2/sirket.parquet, veri2/bolunme.parquet, kimlikler t6/kimlik_H2.csv ve t2b/kimlik_D1.csv (yalnız sembol, t).
H2 (habersiz sıçrama) olayları önceki bağımsız denetçinin kodundan (iz_ara2_t6_denetim.py; ölçümle %100 aynı
kurulmuştu) içe aktarılır; o dosya DEĞİŞTİRİLMEZ.

D1 TANIMI (ön kayıttan, bu dosyada yeniden yazıldı):
  D1 = H2 (HABERSİZ sıçrama: t-5 .. t hiç F_H yok; tekil; ölçülen) İÇİNDEN İŞARET(t) taşıyanlar.
  İŞARET(t) = TB ya da GB.
    TB: son 500 takvim satırında (t dahil: satır t-499 .. t) 0 < bölünme oranı < 1 (veri2/bolunme.parquet;
        Yahoo günü takvimde değilse sonraki işlem günü).
    GB: son 250 takvim satırında (t-249 .. t) form tam 'NT 10-K' ya da 'NT 10-Q' bildiriminin karar günü
        (kabul NY 16:00'dan önce ve işlem günüyse o gün; değilse sonraki işlem günü).
    RS (bilgi): son 250 satırda form '424B5' karar günü.
  Eş dışlama 'ham okuma': son 60 geçerli barda (cetvel: satır t-59 .. t) herhangi bir SIÇRAMA ya da DÜŞÜŞ günü
  (tekilleştirmeden önce) yaşamış hisse eş olamaz. SIÇRAMA günü = T6 tanımı (kuşkusuz aday günleri);
  DÜŞÜŞ günü (D2 tanımı) = r_t <= -max(0,08; 3 x s60) VE DV_t >= 3 x ortanca(DV, t-20 .. t-1) VE t geçerli bar
  (birincil 'yazılı' okuma; 'ayna' okuma = + t-1 geçerli + L evreni: duyarlılık).
  Birincil istatistik: 60 gün FARK; satırlar (giris_gunu, sembol) ile sıralanır; ay kümeli bootstrap B = 20.000,
  tohum 1 (cetvelin ia_karar_istatistigi; hücreler tohum 2).

Komutlar: python -I iz_ara2b_d1_denetim.py test | olay | dogrula | ist | pl1 | curut | kasa | kesme | ozet | hepsi
          karsilastir (SON ADIM; ölçüm json'unu açar)
Ara dosyalar: $IA_SCR/t2b_denetim/. Repoya giden: bu kod, IZ_ARA2B_D1_DENETIM.md, iz_ara2b_d1_denetim.json.
"""
from __future__ import annotations

_CK_ONCE_DD1 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import gzip
import time
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------------ ORTAM
if not os.environ.get("IA_SCR"):
    raise RuntimeError("IA_SCR ortam değişkeni gerekli (ör. $SCR/iz_ara); ayrı satırda export edin")
DD_KOD_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if DD_KOD_DIZIN not in sys.path:
    sys.path.insert(0, DD_KOD_DIZIN)
import iz_ara_cetvel as C  # noqa: E402  (yalnız içe aktarılır; değiştirilmez)
import iz_ara2_t6_denetim as D6  # noqa: E402  (önceki denetçinin kodu; yalnız içe aktarılır)

# önceki denetçinin kendi log dosyasına yazmamak için onun dosya işleyicisi çıkarılır (yalnız bu süreçte)
for _hh in list(D6._log.handlers):
    if isinstance(_hh, logging.FileHandler):
        D6._log.removeHandler(_hh)
        _hh.close()

DD_SURUM = "iz_ara2b_d1_denetim 1.0 (2026-12-08)"
DD_SCR = os.environ["IA_SCR"]
DD_DIZIN = os.path.join(DD_SCR, "t2b_denetim")
DD_VERI2 = os.path.join(DD_SCR, "veri2")
DD_KIMLIK_D1 = os.path.join(DD_SCR, "t2b", "kimlik_D1.csv")
DD_KIMLIK_H2 = os.path.join(DD_SCR, "t6", "kimlik_H2.csv")
DD_SONUC_OLCUM = os.path.join(DD_KOD_DIZIN, "iz_ara2b_sonuc.json")
DD_JSON = os.path.join(DD_KOD_DIZIN, "iz_ara2b_d1_denetim.json")
DD_H = 60
DD_B = 20000                       # karar bootstrap'ı (ön kayıt)
DD_TOHUM_KARAR = 1                 # karar bootstrap tohumu (ön kayıt)
DD_TOHUM = 20261208                # örnek seçimi / plasebo tohumu (denetçinin)
DD_YON = "kacinma"
DD_ANLAMLI = 0.05                  # 5 puan
DD_TB_PEN, DD_GB_PEN, DD_RS_PEN = 500, 250, 250
DD_HARIC_GERI = C.IA_HARIC_GERI    # 59 -> satır t-59 .. t
DD_MIN_ES_ISARETLI = 5
NT_FORMLAR = ("NT 10-K", "NT 10-Q")

os.makedirs(DD_DIZIN, exist_ok=True)
_log = logging.getLogger("iz_ara2b_d1_denetim")
if not _log.handlers:
    _fmt = logging.Formatter("%(asctime)s dd1 %(levelname)s %(message)s", "%H:%M:%S")
    _h1 = logging.StreamHandler(sys.stderr); _h1.setFormatter(_fmt); _log.addHandler(_h1)
    _h2 = logging.FileHandler(os.path.join(DD_DIZIN, "denetim.log"), encoding="utf-8"); _h2.setFormatter(_fmt)
    _log.addHandler(_h2)
    _log.setLevel(logging.INFO)


class DDHata(RuntimeError):
    """D1 denetim hatası (veri / girdi / tutarsızlık)."""


def _ara_yaz(ad: str, obj: Any) -> str:
    yol = os.path.join(DD_DIZIN, ad)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1)
    os.replace(tmp, yol)
    return yol


def _ara_oku(ad: str) -> Dict[str, Any]:
    yol = os.path.join(DD_DIZIN, ad)
    if not os.path.exists(yol):
        raise DDHata(f"ara dosya yok: {yol} (önce ilgili komutu koşun)")
    return json.load(open(yol, encoding="utf-8"))


def _anahtar(df: pd.DataFrame) -> pd.Series:
    return df["sembol"].astype(str) + "|" + pd.to_datetime(df["t"]).dt.strftime("%Y-%m-%d")


def _kimlik_oku(yol: str) -> pd.DataFrame:
    if not os.path.exists(yol):
        raise DDHata(f"kimlik dosyası yok: {yol}")
    d = pd.read_csv(yol)
    if list(d.columns)[:2] != ["sembol", "t"]:
        raise DDHata(f"kimlik dosyası sütunları beklenmedik: {list(d.columns)}")
    d["t"] = pd.to_datetime(d["t"])
    return d[["sembol", "t"]]


def _karsilastir_kume(benim: pd.DataFrame, kimlik: pd.DataFrame) -> Dict[str, Any]:
    a = set(_anahtar(benim)); b = set(_anahtar(kimlik))
    return {"denetim_n": len(a), "olcum_n": len(b), "ortak": len(a & b), "yalniz_olcumde": len(b - a),
            "yalniz_denetimde": len(a - b), "ornek_yalniz_olcumde": sorted(b - a)[:10],
            "ornek_yalniz_denetimde": sorted(a - b)[:10]}


# ------------------------------------------------------------------ OLAY SAYAÇLARI (kümülatif; satır penceresi)
_DD: Dict[str, Any] = {}


def dd_cs(T: int, N: int, satir: np.ndarray, sut: np.ndarray) -> np.ndarray:
    """Gün x sembol olay göstergesinin kümülatif sayacı; cs[k] = satır < k olay sayısı (baş sıfır satırı)."""
    M = np.zeros((T, N), np.int32)
    ok = (satir >= 0) & (satir < T) & (sut >= 0)
    np.add.at(M, (satir[ok], sut[ok]), 1)
    return np.vstack([np.zeros((1, N), np.int32), np.cumsum(M, axis=0, dtype=np.int32)])


def dd_say(cs: np.ndarray, i: np.ndarray, j: np.ndarray, W: int) -> np.ndarray:
    """Satır i-W+1 .. i (dahil) arasındaki olay sayısı."""
    lo = np.maximum(i - W + 1, 0)
    return cs[i + 1, j] - cs[lo, j]


def dd_say_satir(cs: np.ndarray, i: int, W: int) -> np.ndarray:
    """Tek bir gün için bütün semboller: satır i-W+1 .. i arasındaki olay sayısı."""
    return cs[i + 1] - cs[max(i - W + 1, 0)]


def dd_isaret_kaynak(P: Dict[str, Any], bolunme: Optional[pd.DataFrame] = None, sec: Optional[pd.DataFrame] = None
                     ) -> Dict[str, Any]:
    """TB / GB / RS olay tabloları (satır, sütun) ve kümülatif sayaçları. Karar günü kabul saatinden yeniden
    hesaplanır (d6_karar_gunu) ve sec_tum'daki karar_gunu ile karşılaştırılır (bilgi)."""
    a = f"isaret:{P['_kimlik']}"
    if a in _DD:
        return _DD[a]
    tak = P["tarih"]; tv = tak.to_numpy("datetime64[ns]")
    T, N = len(tak), len(P["sem"])
    if bolunme is None:
        bolunme = pd.read_parquet(os.path.join(DD_VERI2, "bolunme.parquet"))
    b = bolunme.copy(); b["tarih"] = pd.to_datetime(b["tarih"]).astype("datetime64[ns]")
    b = b[(b["oran"] > 0) & (b["oran"] < 1) & b["sembol"].isin(P["j"].keys())].copy()
    b = b[b["tarih"] <= tak[-1]]
    r = np.searchsorted(tv, b["tarih"].to_numpy("datetime64[ns]"), side="left")
    b = b[r < T].copy(); b["satir"] = r[r < T].astype(np.int64)
    b["j"] = b["sembol"].map(P["j"]).astype(np.int64)
    b["takvim_disi_kaydirildi"] = tv[b["satir"].to_numpy()] != b["tarih"].to_numpy("datetime64[ns]")
    if sec is None:
        sec = pd.read_parquet(os.path.join(DD_VERI2, "sec_tum.parquet"),
                              columns=["sembol", "cik", "form", "kabul_ny", "karar_gunu", "accession"])
    s = sec[sec["form"].isin(list(NT_FORMLAR) + ["424B5"]) & sec["sembol"].isin(P["j"].keys())].copy()
    s["kg_dd"] = D6.d6_karar_gunu(s["kabul_ny"], tak)
    kg0 = pd.to_datetime(s["karar_gunu"])
    kg_fark = int(((s["kg_dd"] != kg0) & ~(s["kg_dd"].isna() & kg0.isna()) & (kg0 <= tak[-1])).sum())
    s = s[s["kg_dd"].notna()].copy()
    s["satir"] = np.searchsorted(tv, s["kg_dd"].to_numpy("datetime64[ns]")).astype(np.int64)
    s["j"] = s["sembol"].map(P["j"]).astype(np.int64)
    gb = s[s["form"].isin(NT_FORMLAR)].reset_index(drop=True)
    rs = s[s["form"] == "424B5"].reset_index(drop=True)
    out = {"tb": b.reset_index(drop=True), "gb": gb, "rs": rs,
           "cs_tb": dd_cs(T, N, b["satir"].to_numpy(), b["j"].to_numpy()),
           "cs_gb": dd_cs(T, N, gb["satir"].to_numpy(), gb["j"].to_numpy()),
           "cs_rs": dd_cs(T, N, rs["satir"].to_numpy(), rs["j"].to_numpy()),
           "sayim": {"tb_satir": int(len(b)), "tb_takvim_disi_kaydirildi": int(b["takvim_disi_kaydirildi"].sum()),
                     "gb_satir": int(len(gb)), "rs_satir": int(len(rs)), "karar_gunu_fark_sec_tum": kg_fark}}
    _DD[a] = out
    return out


def dd_isaret_olay(IS: Dict[str, Any], i: np.ndarray, j: np.ndarray) -> pd.DataFrame:
    """Olay (i, j) için işaret sayıları."""
    return pd.DataFrame({"tb_n": dd_say(IS["cs_tb"], i, j, DD_TB_PEN), "gb_n": dd_say(IS["cs_gb"], i, j, DD_GB_PEN),
                         "rs_n": dd_say(IS["cs_rs"], i, j, DD_RS_PEN)})


def dd_isaret_satir(IS: Dict[str, Any], i: int) -> np.ndarray:
    return (dd_say_satir(IS["cs_tb"], i, DD_TB_PEN) > 0) | (dd_say_satir(IS["cs_gb"], i, DD_GB_PEN) > 0)


# ------------------------------------------------------------------ DÜŞÜŞ GÜNLERİ (eş dışlama için; tekilleştirme öncesi)
def dd_dusus_ham(P, K, okuma: str = "yazili") -> pd.DataFrame:
    """D2 DÜŞÜŞ günleri (tekilleştirme öncesi). 'yazili': r_t <= -max(0,08; 3 x s60) VE DV_t >= 3 x ortanca(DV,
    t-20 .. t-1) VE t geçerli bar. 'ayna': + t-1 geçerli + L evreni (t) (sıçrama tanımının aynası; duyarlılık)."""
    S = D6.d6_seriler(P, "A")
    gec = P["gec"]; DV = P["DV"]
    with np.errstate(invalid="ignore"):
        m = (gec & np.isfinite(S["r1"]) & np.isfinite(S["s60_onceki"])
             & (S["r1"] <= -np.maximum(0.08, 3.0 * S["s60_onceki"]))
             & np.isfinite(S["dvmed20_onceki"]) & (DV >= 3.0 * S["dvmed20_onceki"]))
    if okuma == "ayna":
        g1 = np.zeros_like(gec); g1[1:] = gec[1:] & gec[:-1]
        m &= g1 & K["ev"]
    elif okuma != "yazili":
        raise DDHata("düşüş okuması 'yazili' ya da 'ayna'")
    ii, jj = np.nonzero(m)
    return pd.DataFrame({"sembol": [P["sem"][x] for x in jj], "t": P["tarih"][ii]})


# ------------------------------------------------------------------ OLAY KURULUMU
def dd_kur(P, K, IS=None, okuma_dusus: str = "yazili") -> Dict[str, Any]:
    """Sıçrama (T6 / d6), H2 tekil, işaret, D1 tekil ve eş dışlama kümesi."""
    a = f"kur:{P['_kimlik']}:{okuma_dusus}"
    if a in _DD:
        return _DD[a]
    HB = D6.d6_haber(P)
    sic = D6.d6_sicrama(P, K, HB, "A")
    IS = IS or dd_isaret_kaynak(P)
    isr = dd_isaret_olay(IS, sic["i"].to_numpy(np.int64), sic["j"].to_numpy(np.int64))
    for c in isr.columns:
        sic[c] = isr[c].to_numpy()
    sic["TB"] = sic["tb_n"] > 0; sic["GB"] = sic["gb_n"] > 0; sic["RS"] = sic["rs_n"] > 0
    sic["ISARET"] = sic["TB"] | sic["GB"]
    h2 = sic[sic["grup"] == "HABERSIZ"].reset_index(drop=True)
    d1 = h2[h2["ISARET"]].reset_index(drop=True)
    sic_ham = sic.attrs["ham"]
    dus_ham = dd_dusus_ham(P, K, okuma_dusus)
    haric = pd.concat([sic_ham, dus_ham], ignore_index=True).drop_duplicates().reset_index(drop=True)
    out = {"sic": sic, "h2": h2, "d1": d1, "sic_ham": sic_ham, "dus_ham": dus_ham, "haric": haric, "HB": HB,
           "IS": IS}
    _DD[a] = out
    return out


def dd_olc(olay: pd.DataFrame, haric: pd.DataFrame, P, esik: float = C.IA_ESIK_L, sira: bool = True
           ) -> pd.DataFrame:
    s = C.ia_satirlar(olay[["sembol", "t"]].copy(), h=DD_H, esik=esik, haric=haric[["sembol", "t"]].copy(), P=P,
                      sira=sira)
    say = s.attrs.get("sayim")
    # olay bilgisi sütunları (işaret, r_t) aynen taşınır
    ek = [c for c in ("r_t", "tb_n", "gb_n", "rs_n", "TB", "GB", "RS", "ISARET", "haber_10") if c in olay.columns]
    if ek and len(s):
        b = olay.assign(_a=_anahtar(olay)).drop_duplicates("_a").set_index("_a")
        aa = _anahtar(s)
        for c in ek:
            s[c] = b.loc[aa, c].to_numpy()
    s = s.sort_values(["giris_gunu", "sembol"]).reset_index(drop=True)   # ön kayıt: bootstrap öncesi sıralama
    s.attrs["sayim"] = say
    return s


def kmt_olay() -> Dict[str, Any]:
    P, K = D6.d6_panel()
    IS = dd_isaret_kaynak(P)
    U = dd_kur(P, K, IS)
    sic, h2, d1, haric = U["sic"], U["h2"], U["d1"], U["haric"]
    kimD1 = _kimlik_oku(DD_KIMLIK_D1); kimH2 = _kimlik_oku(DD_KIMLIK_H2)
    R: Dict[str, Any] = {"surum": DD_SURUM, "isaret_kaynak": IS["sayim"],
                         "sicrama": sic.attrs["sayim"], "grup": sic["grup"].value_counts().to_dict(),
                         "sic_ham_n": int(len(U["sic_ham"])), "dus_ham_n": int(len(U["dus_ham"])),
                         "haric_n": int(len(haric)),
                         "kimlik": {"D1_n": int(len(kimD1)), "D1_yinelenen": int(_anahtar(kimD1).duplicated().sum()),
                                    "H2_n": int(len(kimH2))}}
    # H2 ölçülen (T6 'ham' eş dışlaması = sıçrama günleri) ve kimlik_H2 ile karşılaştırma
    s_h2_t6 = dd_olc(h2, U["sic_ham"], P, sira=False)
    R["H2_olculen_t6_haric"] = {"n": int(len(s_h2_t6)), "sayim": s_h2_t6.attrs["sayim"],
                                "karsilastirma_kimlik_H2": _karsilastir_kume(s_h2_t6, kimH2)}
    s_h2 = dd_olc(h2, haric, P)
    R["H2_olculen_d1_haric"] = {"n": int(len(s_h2)), "sayim": s_h2.attrs["sayim"],
                                "karsilastirma_kimlik_H2": _karsilastir_kume(s_h2, kimH2)}
    # D1
    R["H2_tekil_n"] = int(len(h2))
    R["D1_tekil"] = {"n": int(len(d1)), "TB": int(d1["TB"].sum()), "GB": int(d1["GB"].sum()),
                     "TB_ve_GB": int((d1["TB"] & d1["GB"]).sum()), "RS_bilgi": int(d1["RS"].sum())}
    s_d1 = dd_olc(d1, haric, P)
    R["D1_olculen"] = {"n": int(len(s_d1)), "sayim": s_d1.attrs["sayim"],
                       "hucre": s_d1["hucre"].value_counts().to_dict(),
                       "TB": int(s_d1["TB"].sum()), "GB": int(s_d1["GB"].sum()),
                       "TB_ve_GB": int((s_d1["TB"] & s_d1["GB"]).sum()), "RS_bilgi": int(s_d1["RS"].sum()),
                       "kova_duzey": s_d1["kova_duzey"].value_counts().to_dict()}
    R["karsilastirma_D1_olculen"] = _karsilastir_kume(s_d1, kimD1)
    R["karsilastirma_D1_tekil"] = _karsilastir_kume(d1, kimD1)
    # fark tanısı
    R["tani"] = _tani_d1(P, K, U, s_d1, kimD1)
    # duyarlılık: düşüş günleri 'ayna' okuması ve yalnız sıçrama günleri ile eş dışlama (olay kümesi değişmez)
    U2 = dd_kur(P, K, IS, "ayna")
    R["haric_ayna_n"] = int(len(U2["haric"]))
    s_d1_ayna = dd_olc(d1, U2["haric"], P)
    s_d1_sic = dd_olc(d1, U["sic_ham"], P)
    R["D1_olculen_haric_ayna_n"] = int(len(s_d1_ayna)); R["D1_olculen_haric_sicrama_n"] = int(len(s_d1_sic))
    # TB duyarlılığı: 0,5 < oran < 1 satırları
    tb = IS["tb"]
    R["tb_oran_05_1_satir"] = int(((tb["oran"] > 0.5) & (tb["oran"] < 1)).sum())
    s_d1.to_pickle(os.path.join(DD_DIZIN, "satir_D1.pkl"))
    s_h2.to_pickle(os.path.join(DD_DIZIN, "satir_H2.pkl"))
    s_d1_ayna.to_pickle(os.path.join(DD_DIZIN, "satir_D1_haric_ayna.pkl"))
    s_d1_sic.to_pickle(os.path.join(DD_DIZIN, "satir_D1_haric_sicrama.pkl"))
    d1.to_pickle(os.path.join(DD_DIZIN, "olay_D1_tekil.pkl"))
    h2.to_pickle(os.path.join(DD_DIZIN, "olay_H2_tekil.pkl"))
    haric.to_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    U["sic_ham"].to_pickle(os.path.join(DD_DIZIN, "haric_sicrama_ham.pkl"))
    _ara_yaz("olay.json", R)
    _log.info("D1 tekil %d, ölçülen %d; kimlik karşılaştırma %s", len(d1), len(s_d1),
              {k: R["karsilastirma_D1_olculen"][k] for k in ("ortak", "yalniz_olcumde", "yalniz_denetimde")})
    return R


def _tani_d1(P, K, U, s_d1, kim) -> Dict[str, Any]:
    """Yalnız ölçümde / yalnız denetimde olayların nedeni."""
    sic = U["sic"]
    a_sic = _anahtar(sic)
    bilgi = sic.assign(_a=a_sic).set_index("_a")
    a_olc = set(_anahtar(s_d1)); a_kim = _anahtar(kim)
    yo = kim[~a_kim.isin(a_olc)].copy()
    neden = []
    for _, r in yo.iterrows():
        an = f"{r['sembol']}|{r['t'].strftime('%Y-%m-%d')}"
        if an not in bilgi.index:
            neden.append("denetimde sıçrama tekil olayı değil"); continue
        b = bilgi.loc[an]
        if b["grup"] != "HABERSIZ":
            neden.append(f"denetimde grup {b['grup']}"); continue
        if not b["ISARET"]:
            neden.append("denetimde işaret yok"); continue
        neden.append("denetimde D1 tekil, cetvel ölçmedi")
    yo["neden"] = neden
    yd = s_d1[~_anahtar(s_d1).isin(set(a_kim))]
    return {"yalniz_olcumde_neden": yo["neden"].value_counts().to_dict(),
            "yalniz_olcumde_ornek": yo.head(10).assign(t=lambda d: d["t"].dt.strftime("%Y-%m-%d")).to_dict("records"),
            "yalniz_denetimde_n": int(len(yd)),
            "yalniz_denetimde_ornek": yd[["sembol", "t", "tb_n", "gb_n"]].head(10)
            .assign(t=lambda d: pd.to_datetime(d["t"]).dt.strftime("%Y-%m-%d")).to_dict("records")}


# ------------------------------------------------------------------ İSTATİSTİK
def dd_ist(s: pd.DataFrame, yon: str = DD_YON, B: int = DD_B, seed: int = DD_TOHUM_KARAR) -> Dict[str, Any]:
    s = s.sort_values(["giris_gunu", "sembol"]).reset_index(drop=True)
    R = C.ia_karar_istatistigi(s, yon=yon, B=B, seed=seed)
    if len(s):
        f = s["fark"].to_numpy(float)
        R["olay_r_ort"] = float(s["r"].mean()); R["olay_r_medyan"] = float(s["r"].median())
        R["es_r_ort"] = float(s["es_ort"].mean()); R["es_r_medyan"] = float(s["es_ort"].median())
        R["olay_arti_pay"] = float((s["r"] > 0).mean())
        o = np.argsort(f) if yon == "kacinma" else np.argsort(-f)
        m = np.ones(len(f), bool); m[o[:10]] = False
        if m.sum() > 1:
            kid = C._kume_kimlik(s["giris_gunu"][m], "ay")
            b = C._boot_ort(f[m], kid, B, seed)
            R["ilk10_haric_ci"] = [float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))]
    return R


def dd_iki_grup(s1: pd.DataFrame, s2: pd.DataFrame, B: int = DD_B, seed: int = DD_TOHUM_KARAR) -> Dict[str, Any]:
    """ort FARK(s1) - ort FARK(s2); giriş ayı kümeli bootstrap (aylar iki grup birlikte örneklenir; d6_h3)."""
    return D6.d6_h3(s1, s2, B=B, seed=seed)


def dd_eslesik_fark(d: np.ndarray, giris: pd.Series, B: int = DD_B, seed: int = DD_TOHUM_KARAR) -> Dict[str, Any]:
    """Olay başına fark serisi (ör. D1 FARK - durum) için ay kümeli bootstrap."""
    ok = np.isfinite(d)
    df = pd.DataFrame({"d": d[ok], "g": pd.to_datetime(giris[ok]).to_numpy()}).sort_values("g")
    kid = C._kume_kimlik(df["g"], "ay")
    b = C._boot_ort(df["d"].to_numpy(), kid, B, seed)
    return {"n": int(ok.sum()), "ort": float(df["d"].mean()), "medyan": float(df["d"].median()),
            "ci_alt": float(np.nanpercentile(b, 2.5)), "ci_ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b)}


def _kisa(R: Dict[str, Any]) -> Dict[str, Any]:
    return {k: R.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                  "ilk10_haric_ort", "ilk10_haric_isaret", "ters_hucre", "olay_r_medyan",
                                  "es_r_medyan")}


def kmt_ist() -> Dict[str, Any]:
    s = pd.read_pickle(os.path.join(DD_DIZIN, "satir_D1.pkl"))
    R: Dict[str, Any] = {"birincil": dd_ist(s)}
    # bilgi: cetvel varsayılanı (B = 2.000, tohum 20261207) ve sırasız satırlarla (bootstrap sırası etkisi)
    R["bilgi_B2000_varsayilan"] = _kisa(C.ia_karar_istatistigi(s, yon=DD_YON))
    rng = np.random.default_rng(7)
    s_kar = s.iloc[rng.permutation(len(s))].reset_index(drop=True)
    R["bilgi_karisik_sira_B20000"] = _kisa(C.ia_karar_istatistigi(s_kar, yon=DD_YON, B=DD_B, seed=DD_TOHUM_KARAR))
    # eş dışlama okumaları (duyarlılık)
    for ad, dosya in (("haric_ayna", "satir_D1_haric_ayna.pkl"), ("haric_yalniz_sicrama", "satir_D1_haric_sicrama.pkl")):
        R[f"duyarlilik_{ad}"] = _kisa(dd_ist(pd.read_pickle(os.path.join(DD_DIZIN, dosya))))
    # 250 gün olasılık (kullanılabilirlik: yarıya inme KAT'ı)
    P, K = D6.d6_panel()
    d1 = pd.read_pickle(os.path.join(DD_DIZIN, "olay_D1_tekil.pkl"))
    haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    R["olasilik_250"] = C.ia_olasilik(d1[["sembol", "t"]], ufuk=250, haric=haric, P=P)
    # bilgi ufukları 20 ve 250
    for h in (20, 250):
        sh = C.ia_satirlar(d1[["sembol", "t"]].copy(), h=h, haric=haric, P=P, sira=True)
        R[f"bilgi_ufuk_{h}"] = _kisa(dd_ist(sh))
    _ara_yaz("ist.json", R)
    b = R["birincil"]
    _log.info("D1 birincil: n %d FARK %.4f [%.4f; %.4f] p %.4f medyan %.4f SIRA %.4f", b["n"], b["fark_ort"],
              b["ci_alt"], b["ci_ust"], b["p"], b["fark_medyan"], b.get("sira_ort", float("nan")))
    return R


# ------------------------------------------------------------------ PL1 (50 tekrar)
def kmt_pl1(tekrar: int = 50) -> Dict[str, Any]:
    P, K = D6.d6_panel()
    s = pd.read_pickle(os.path.join(DD_DIZIN, "satir_D1.pkl"))
    haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    t0 = time.time()
    p = C.ia_pl1(s, yon=DD_YON, haric=haric, tekrar=tekrar, seed=101, P=P)
    p["sure_sn"] = round(time.time() - t0, 1)
    p["not"] = "rastgele hisse = aynı (t, çıkış) çiftinde L evreninden, eş dışlama kümesinde (sıçrama + düşüş, son 60 " \
               "satır) olmayan hisse; eşleri aynı kurala göre; her tekrarın aralığı B = 2.000 (cetvel varsayılanı)"
    _ara_yaz("pl1.json", p)
    _log.info("PL1 D1: pay %.3f yanlılık %.3f puan temiz %s", p["pay"], p["yanlilik"], p["temiz"])
    return p


# ------------------------------------------------------------------ ÇÜRÜTME
def _alt(s: pd.DataFrame, m) -> pd.DataFrame:
    return s[np.asarray(m, bool)].reset_index(drop=True)


def kmt_curut() -> Dict[str, Any]:
    P, K = D6.d6_panel()
    s = pd.read_pickle(os.path.join(DD_DIZIN, "satir_D1.pkl"))
    d1 = pd.read_pickle(os.path.join(DD_DIZIN, "olay_D1_tekil.pkl"))
    haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    f = s["fark"].to_numpy(float)
    sen: Dict[str, pd.DataFrame] = {"tam": s}
    o = np.argsort(f); m = np.ones(len(s), bool); m[o[:10]] = False
    sen["en_buyuk10_haric (en eksi 10)"] = _alt(s, m)
    o2 = np.argsort(-np.abs(f)); m2 = np.ones(len(s), bool); m2[o2[:10]] = False
    sen["mutlak_en_buyuk10_haric"] = _alt(s, m2)
    ay = pd.to_datetime(s["giris_gunu"]).dt.strftime("%Y-%m")
    kal = ay.value_counts().idxmax()
    sen[f"kalabalik_ay_haric ({kal}; n {int((ay == kal).sum())})"] = _alt(s, ay != kal)
    for ad, _, _ in C.IA_HUCRELER:
        sen[f"hucre_haric_{ad}"] = _alt(s, s["hucre"] != ad)
    D6.d6_kova_b(P)
    sB = dd_olc(d1, haric, P, esik=C.IA_ESIK_B)
    sen["B_evreni (DV20 >= 5 M$)"] = sB
    kap = D6._kapanis_duzeltmesiz(P, s)
    sen["t_kapanis_5_alti_haric"] = _alt(s, ~(kap < 5.0))
    sen["yalniz_TB (H2 ve TB)"] = _alt(s, s["TB"].astype(bool))
    sen["yalniz_GB (H2 ve GB)"] = _alt(s, s["GB"].astype(bool))
    sen["bilgi_TB_GBsiz"] = _alt(s, s["TB"].astype(bool) & ~s["GB"].astype(bool))
    sen["bilgi_GB_TBsiz"] = _alt(s, s["GB"].astype(bool) & ~s["TB"].astype(bool))
    sen["bilgi_RS_var"] = _alt(s, s["RS"].astype(bool))
    sen["bilgi_RS_yok"] = _alt(s, ~s["RS"].astype(bool))
    sen["bilgi_sicrama_penceresi_haric"] = _alt(s, ~s["sicrama"].astype(bool))
    # TB duyarlılığı: oran <= 0,5 (0,5 - 1 arası bölünmeler ayrılma düzeltmesi olabilir)
    IS = dd_isaret_kaynak(P)
    tb05 = IS["tb"][IS["tb"]["oran"] <= 0.5]
    cs05 = dd_cs(len(P["tarih"]), len(P["sem"]), tb05["satir"].to_numpy(), tb05["j"].to_numpy())
    i = np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), pd.to_datetime(s["t"]).to_numpy("datetime64[ns]"))
    j = s["sembol"].map(P["j"]).to_numpy(np.int64)
    tb05_m = dd_say(cs05, i, j, DD_TB_PEN) > 0
    sen["bilgi_TB_oran_05_alti_ya_da_GB"] = _alt(s, tb05_m | s["GB"].astype(bool).to_numpy())
    # SEC kapsamı (denetçinin eki): t-250 .. t-6 arasında hiç F_H bildirimi olmayan olay, bugünkü sembolün CIK'i o
    # dönemi kapsamıyor olabilir (önceki şirketin fiyat geçmişi; 'habersiz' sözü mekanik) -> hariç
    HB = D6.d6_haber(P)
    n_once = D6._haber_say(HB["cs"], i, j, -250, -6)
    sen["bilgi_sec_kapsam_ici (t-250..t-6 en az bir F_H)"] = _alt(s, n_once > 0)
    R_kapsam = {"kapsam_disi_n": int((n_once == 0).sum()),
                "kapsam_disi_olay": s.loc[n_once == 0, ["sembol", "t"]].assign(
                    t=lambda d: pd.to_datetime(d["t"]).dt.strftime("%Y-%m-%d")).to_dict("records")}
    R: Dict[str, Any] = {"sec_kapsam": R_kapsam, "kalabalik_ay": kal, "t_kapanis_5_alti_n": int((kap < 5.0).sum()),
                         "t_kapanis_bilinmeyen_n": int(np.isnan(kap).sum()),
                         "B_evreni_sayim": sB.attrs.get("sayim"), "senaryo": {}}
    for ad, d in sen.items():
        R["senaryo"][ad] = _kisa(dd_ist(d)) if len(d) else {"n": 0}
        r = R["senaryo"][ad]
        _log.info("çürütme %-40s n %5s FARK %s [%s; %s]", ad, r.get("n"), r.get("fark_ort"), r.get("ci_alt"),
                  r.get("ci_ust"))
    _ara_yaz("curut.json", R)
    return R


# ------------------------------------------------------------------ KASA SORUSU
def _haric_cs(P, haric: pd.DataFrame) -> np.ndarray:
    hi, hj, _ = C._satir_esle(P, haric, "t")
    ok = (hi >= 0) & (hj >= 0)
    return dd_cs(len(P["tarih"]), len(P["sem"]), hi[ok], hj[ok])


def dd_isaretli_es(P, K, s: pd.DataFrame, haric: pd.DataFrame, IS: Dict[str, Any], min_es: int = DD_MIN_ES_ISARETLI
                   ) -> pd.DataFrame:
    """Her ölçülen olay için: (c) İŞARETLİ EŞ kolu (aynı kova, işaretli, eş dışlama kümesinde değil; k3 -> k2 -> k1,
    en az min_es) ve (d) DURUM: aynı hücredeki işaretli hisselerin standart eşlerine (aynı hücre, kendisi hariç)
    ortalama farkı. Ayrıca standart eş ortalaması cetvelin es_ort'u ile karşılaştırılır (iç sağlama)."""
    tv = P["tarih"].to_numpy("datetime64[ns]")
    T = len(tv)
    Hcs = _haric_cs(P, haric)
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    i_ = np.searchsorted(tv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]"))
    e_ = np.searchsorted(tv, pd.to_datetime(s["cikis_gunu"]).to_numpy("datetime64[ns]"))
    j_ = s["sembol"].map(P["j"]).to_numpy(np.int64)
    duz_ad = {"OYNxMOMxLIK": 3, "OYNxMOM": 2, "OYN": 1}
    rows = []
    for k in range(len(s)):
        i, e, j = int(i_[k]), int(e_[k]), int(j_[k])
        with np.errstate(invalid="ignore", divide="ignore"):
            R = P["ACf"][e] / P["AO"][i + 1] - 1.0
        excl = (Hcs[i + 1] - Hcs[max(i - DD_HARIC_GERI, 0)]) > 0
        pool = K["ev"][i] & P["gec"][i + 1] & np.isfinite(R) & ~excl & ((sic[e] - sic[i]) == 0)
        pool_self = bool(pool[j]); pool[j] = False
        isr = dd_isaret_satir(IS, i)
        M = pool & isr
        r = float(s["r"].iloc[k])
        out = {"sembol": s["sembol"].iloc[k], "t": s["t"].iloc[k], "giris_gunu": s["giris_gunu"].iloc[k],
               "fark": float(s["fark"].iloc[k]), "olay_pool_icinde": pool_self}
        # iç sağlama: cetvelin seçtiği düzeyde standart eş ortalaması
        d_c = duz_ad[s["kova_duzey"].iloc[k]]
        kod = K[f"k{d_c}"][i]
        cell = pool & (kod == kod[j])
        out["std_es_ort_yeniden"] = float(R[cell].mean()) if cell.any() else np.nan
        out["std_es_n_yeniden"] = int(cell.sum())
        out["std_isaretli_pay"] = float((cell & isr).sum() / max(cell.sum(), 1))
        out["c_fark"] = np.nan; out["c_n"] = 0; out["c_duzey"] = 0
        out["d_durum"] = np.nan; out["c_isaretsiz_fark"] = np.nan
        for d in (3, 2, 1):
            kod = K[f"k{d}"][i]
            cell = pool & (kod == kod[j])
            Mc = M & cell
            if Mc.sum() >= min_es:
                out["c_fark"] = r - float(R[Mc].mean()); out["c_n"] = int(Mc.sum()); out["c_duzey"] = d
                nstd = int(cell.sum()); Sstd = float(R[cell].sum())
                if nstd - 1 >= 1:
                    Rk = R[Mc]
                    out["d_durum"] = float(np.mean(Rk - (Sstd - Rk) / (nstd - 1)))
                Ns = cell & ~isr
                if Ns.sum() >= 1:
                    out["c_isaretsiz_fark"] = r - float(R[Ns].mean())
                out["c_std_n"] = nstd
                break
        rows.append(out)
    return pd.DataFrame(rows)


def dd_durum_havuz(P, K, s: pd.DataFrame, haric: pd.DataFrame, IS: Dict[str, Any]) -> pd.DataFrame:
    """(d) havuz okuması: D1 olay günlerinde (tekil gün), L evreninde, işaretli ve eş dışlama kümesinde olmayan
    bütün hisseler -> standart eşlerine farkı (cetvel; aynı hariç). Her satır bir hisse-gün."""
    tv = P["tarih"].to_numpy("datetime64[ns]")
    Hcs = _haric_cs(P, haric)
    gunler = np.unique(np.searchsorted(tv, pd.to_datetime(s["t"]).to_numpy("datetime64[ns]")))
    sat = []
    for i in gunler:
        excl = (Hcs[i + 1] - Hcs[max(i - DD_HARIC_GERI, 0)]) > 0
        m = K["ev"][i] & dd_isaret_satir(IS, int(i)) & ~excl
        for jj in np.nonzero(m)[0]:
            sat.append((P["sem"][jj], P["tarih"][i]))
    ol = pd.DataFrame(sat, columns=["sembol", "t"])
    return dd_olc(ol, haric, P, sira=False)


def kmt_kasa(okuma: str = "birlesik") -> Dict[str, Any]:
    """okuma 'birlesik': eş dışlama = sıçrama + düşüş günleri (denetimin birincil okuması); 'sicrama': yalnız
    sıçrama günleri (hipotezin kendi olay türü; karşılaştırma adımında ölçümün okuması olduğu görüldü)."""
    P, K = D6.d6_panel()
    IS = dd_isaret_kaynak(P)
    if okuma == "birlesik":
        s = pd.read_pickle(os.path.join(DD_DIZIN, "satir_D1.pkl"))
        sH2 = pd.read_pickle(os.path.join(DD_DIZIN, "satir_H2.pkl"))
        haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    elif okuma == "sicrama":
        haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_sicrama_ham.pkl"))
        s = pd.read_pickle(os.path.join(DD_DIZIN, "satir_D1_haric_sicrama.pkl"))
        sH2 = dd_olc(pd.read_pickle(os.path.join(DD_DIZIN, "olay_H2_tekil.pkl")), haric, P)
    else:
        raise DDHata("kasa okuması 'birlesik' ya da 'sicrama'")
    R: Dict[str, Any] = {"okuma": okuma}
    # (a) H2 ve İŞARETSİZ
    sa = _alt(sH2, ~sH2["ISARET"].astype(bool))
    R["a_H2_isaretsiz"] = _kisa(dd_ist(sa))
    R["H2_tum (aynı eş dışlaması)"] = _kisa(dd_ist(sH2))
    # (b) D1 - (H2 ∧ İŞARETSİZ)
    R["b_D1_eksi_H2_isaretsiz"] = dd_iki_grup(s, sa)
    # (c) + (d) olay başına
    E = dd_isaretli_es(P, K, s, haric, IS)
    E.to_pickle(os.path.join(DD_DIZIN, f"kasa_olay_basi_{okuma}.pkl"))
    fark_es = np.abs(E["fark"].to_numpy() - (s["r"].to_numpy() - E["std_es_ort_yeniden"].to_numpy()))
    R["ic_saglama_std_es"] = {"en_buyuk_mutlak_fark": float(np.nanmax(fark_es)),
                              "olay_pool_icinde": int(E["olay_pool_icinde"].sum()),
                              "std_es_n_es": int((E["std_es_n_yeniden"].to_numpy() == s["es_n"].to_numpy()).sum()),
                              "n": int(len(E))}
    R["std_eslerde_isaretli_pay_ort"] = float(E["std_isaretli_pay"].mean())
    Ec = E[np.isfinite(E["c_fark"])].copy()
    sc = Ec.rename(columns={"c_fark": "fark_c"})
    sc = sc.assign(fark=sc["fark_c"]).drop(columns=["fark_c"])
    sc["hucre"] = C._hucre(sc["giris_gunu"]); sc["r"] = np.nan; sc["es_ort"] = np.nan
    Rc = C.ia_karar_istatistigi(sc.sort_values(["giris_gunu", "sembol"]).reset_index(drop=True), yon=DD_YON,
                                B=DD_B, seed=DD_TOHUM_KARAR)
    R["c_isaretli_es_kolu"] = {**_kisa(Rc), "n_olay_D1": int(len(E)), "es_yetersiz": int((~np.isfinite(E["c_fark"])).sum()),
                               "duzey": Ec["c_duzey"].value_counts().to_dict(), "es_n_medyan": float(Ec["c_n"].median())}
    # (d) durum: olay başına (aynı hücre), D1'in ölçülen farkıyla aynı olaylar
    Ed = E[np.isfinite(E["d_durum"])].copy()
    sd = Ed.assign(fark=Ed["d_durum"]); sd["hucre"] = C._hucre(sd["giris_gunu"])
    Rd = C.ia_karar_istatistigi(sd.sort_values(["giris_gunu", "sembol"]).reset_index(drop=True), yon=DD_YON,
                                B=DD_B, seed=DD_TOHUM_KARAR)
    R["d_durum_olay_basi"] = _kisa(Rd)
    # D1 - durum (olay başına eşleşik) ve ayrışım: FARK = (c) + (d) aynı düzeyde
    dd = Ed["fark"].to_numpy() - Ed["d_durum"].to_numpy()
    R["D1_eksi_durum_eslesik"] = dd_eslesik_fark(dd, Ed["giris_gunu"])
    R["D1_fark_ayni_olaylar"] = dd_eslesik_fark(Ed["fark"].to_numpy(), Ed["giris_gunu"])
    R["c_eksi_isaretsiz_eslesik"] = dd_eslesik_fark(Ec["c_fark"].to_numpy() - Ec["c_isaretsiz_fark"].to_numpy(),
                                                    Ec["giris_gunu"])
    R["c_isaretsiz_es_kolu"] = dd_eslesik_fark(Ec["c_isaretsiz_fark"].to_numpy(), Ec["giris_gunu"])
    # (d) havuz okuması
    sdh = dd_durum_havuz(P, K, s, haric, IS)
    sdh.to_pickle(os.path.join(DD_DIZIN, f"satir_durum_havuz_{okuma}.pkl"))
    R["d_durum_havuz"] = {**_kisa(dd_ist(sdh)), "hisse_gun": int(len(sdh)),
                          "gun": int(pd.to_datetime(sdh["t"]).nunique())}
    R["D1_eksi_durum_havuz"] = dd_iki_grup(s, sdh)
    R["olasilik_250_H2_isaretsiz"] = C.ia_olasilik(
        pd.read_pickle(os.path.join(DD_DIZIN, "olay_H2_tekil.pkl")).query("not ISARET")[["sembol", "t"]],
        ufuk=250, haric=haric, P=P)
    R["olasilik_250_D1"] = C.ia_olasilik(pd.read_pickle(os.path.join(DD_DIZIN, "olay_D1_tekil.pkl"))[["sembol", "t"]],
                                         ufuk=250, haric=haric, P=P)
    if okuma == "sicrama":
        R["D1_ist_tam"] = dd_ist(s)
        R["B_evreni"] = _kisa(dd_ist(dd_olc(pd.read_pickle(os.path.join(DD_DIZIN, "olay_D1_tekil.pkl")), haric, P,
                                            esik=C.IA_ESIK_B)))
    _ara_yaz("kasa.json" if okuma == "birlesik" else f"kasa_{okuma}.json", R)
    _log.info("kasa: (a) %.4f | (b) %.4f [%.4f; %.4f] | (c) %.4f [%.4f; %.4f] | (d) %.4f [%.4f; %.4f] | D1-durum %.4f "
              "[%.4f; %.4f] | havuz d %.4f; D1-havuz %.4f [%.4f; %.4f]",
              R["a_H2_isaretsiz"]["fark_ort"], R["b_D1_eksi_H2_isaretsiz"]["h3"], R["b_D1_eksi_H2_isaretsiz"]["ci_alt"],
              R["b_D1_eksi_H2_isaretsiz"]["ci_ust"], R["c_isaretli_es_kolu"]["fark_ort"],
              R["c_isaretli_es_kolu"]["ci_alt"], R["c_isaretli_es_kolu"]["ci_ust"], R["d_durum_olay_basi"]["fark_ort"],
              R["d_durum_olay_basi"]["ci_alt"], R["d_durum_olay_basi"]["ci_ust"], R["D1_eksi_durum_eslesik"]["ort"],
              R["D1_eksi_durum_eslesik"]["ci_alt"], R["D1_eksi_durum_eslesik"]["ci_ust"],
              R["d_durum_havuz"]["fark_ort"], R["D1_eksi_durum_havuz"]["h3"], R["D1_eksi_durum_havuz"]["ci_alt"],
              R["D1_eksi_durum_havuz"]["ci_ust"])
    return R


# ------------------------------------------------------------------ HAM DOĞRULAMA (tohumlu 25)
def _sec_ham_items(cik: int) -> pd.DataFrame:
    ana = os.path.join(DD_VERI2, "sec_ham", f"CIK{cik:010d}.json.gz")
    if not os.path.exists(ana):
        raise DDHata(f"ham SEC dosyası yok: {ana}")
    d = json.load(gzip.open(ana))
    parcalar = [d["filings"]["recent"]]
    for f in d["filings"].get("files", []):
        yol = os.path.join(DD_VERI2, "sec_ham", f["name"].replace(".json", "") + ".json.gz")
        if not os.path.exists(yol):
            raise DDHata(f"ek SEC dosyası yok: {yol}")
        parcalar.append(json.load(gzip.open(yol)))
    rows = []
    for p in parcalar:
        it = p.get("items", [""] * len(p["form"]))
        for k in range(len(p["form"])):
            rows.append((p["form"][k], p["filingDate"][k], p["acceptanceDateTime"][k], p["accessionNumber"][k],
                         it[k] if k < len(it) else ""))
    df = pd.DataFrame(rows, columns=["form", "filingDate", "kabul", "accession", "items"])
    df["kabul_utc"] = pd.to_datetime(df["kabul"], utc=True, errors="coerce")
    df["kabul_ny"] = df["kabul_utc"].dt.tz_convert("America/New_York")
    return df


def kmt_dogrula(n: int = 25) -> Dict[str, Any]:
    P, K = D6.d6_panel()
    ham = D6._ham_fiyat()
    takv = D6._ham_takvim(ham)
    if not takv.equals(P["tarih"]):
        raise DDHata("ham takvim (>= 1.000 sembol geçerli bar) panel takvimiyle aynı değil")
    tv = takv.to_numpy("datetime64[ns]")
    sirket = pd.read_parquet(os.path.join(DD_VERI2, "sirket.parquet"), columns=["sembol", "cik"])
    cikmap = dict(zip(sirket["sembol"], sirket["cik"]))
    bol = pd.read_parquet(os.path.join(DD_VERI2, "bolunme.parquet")); bol["tarih"] = pd.to_datetime(bol["tarih"])
    kim = _kimlik_oku(DD_KIMLIK_D1)
    rng = np.random.default_rng(DD_TOHUM)
    sec = kim.iloc[np.sort(rng.choice(len(kim), size=min(n, len(kim)), replace=False))].reset_index(drop=True)
    haric = pd.read_pickle(os.path.join(DD_DIZIN, "haric_ham.pkl"))
    sat = C.ia_satirlar(sec, h=DD_H, haric=haric, P=P)
    sat_map = {f"{a}|{pd.Timestamp(b).strftime('%Y-%m-%d')}": (g, r_) for a, b, g, r_ in
               zip(sat["sembol"], sat["t"], sat["giris"], sat["r"])}
    sonuc = []
    for _, r in sec.iterrows():
        o = D6._dogrula_tek("H2", r["sembol"], r["t"], ham, takv, cikmap, sat_map)
        t = pd.Timestamp(r["t"]); i = takv.get_loc(t)
        karar_ani = t.tz_localize("America/New_York") + pd.Timedelta(hours=16)
        # TB: ham bölünme tablosu (Yahoo); satır t-499 .. t; günün t'den önce ya da t'de olması
        b = bol[(bol["sembol"] == r["sembol"]) & (bol["oran"] > 0) & (bol["oran"] < 1)].copy()
        b["satir"] = np.searchsorted(tv, b["tarih"].to_numpy("datetime64[ns]"), side="left")
        tbm = b[(b["satir"] >= i - DD_TB_PEN + 1) & (b["satir"] <= i)]
        o["TB"] = bool(len(tbm)); o["TB_tarih"] = ",".join(str(x.date()) for x in tbm["tarih"])
        o["TB_oran"] = ",".join(f"{x:.4f}" for x in tbm["oran"])
        o["k_TB_t_once"] = bool((tbm["tarih"] <= t).all()) if len(tbm) else True
        # GB: ham SEC JSON (NT 10-K / NT 10-Q kabul zamanı)
        cik = cikmap.get(r["sembol"])
        o["GB"] = False; o["GB_kabul_ny"] = ""; o["k_GB_karar_ani_once"] = True; o["RS"] = False
        o["bilgi_8K_503_303_tb_30g"] = None
        if cik is not None:
            S = _sec_ham_items(int(cik))
            nt = S[S["form"].isin(NT_FORMLAR)].copy()
            nt["kg"] = D6.d6_karar_gunu(nt["kabul_ny"].reset_index(drop=True), takv).to_numpy()
            nt = nt[nt["kg"].notna()]
            nt["kgi"] = np.searchsorted(tv, nt["kg"].to_numpy("datetime64[ns]"))
            gbm = nt[(nt["kgi"] >= i - DD_GB_PEN + 1) & (nt["kgi"] <= i)]
            o["GB"] = bool(len(gbm))
            o["GB_kabul_ny"] = ",".join(f"{a} {x}" for a, x in zip(gbm["form"], gbm["kabul_ny"].astype(str)))
            o["k_GB_karar_ani_once"] = bool((gbm["kabul_ny"] < karar_ani).all()) if len(gbm) else True
            rsx = S[S["form"] == "424B5"].copy()
            rsx["kg"] = D6.d6_karar_gunu(rsx["kabul_ny"].reset_index(drop=True), takv).to_numpy()
            rsx = rsx[rsx["kg"].notna()]
            rsi = np.searchsorted(tv, rsx["kg"].to_numpy("datetime64[ns]"))
            o["RS"] = bool(((rsi >= i - DD_RS_PEN + 1) & (rsi <= i)).any())
            if len(tbm):
                k8 = S[(S["form"] == "8-K")].copy()
                k8["fd"] = pd.to_datetime(k8["filingDate"])
                v = []
                for td in tbm["tarih"]:
                    w = k8[(k8["fd"] >= td - pd.Timedelta(days=30)) & (k8["fd"] <= td + pd.Timedelta(days=30))]
                    v.append(bool(w["items"].astype(str).str.contains("5.03|3.03").any()))
                o["bilgi_8K_503_303_tb_30g"] = all(v)
        o["k_isaret"] = bool(o["TB"] or o["GB"])
        kk = [c for c in o if c.startswith("k_")]
        o["tuttu"] = bool(all(o[c] for c in kk))
        o["not"] = "; ".join([c for c in kk if not o[c]])
        sonuc.append(o)
    tablo = pd.DataFrame(sonuc)
    tablo.to_csv(os.path.join(DD_DIZIN, "dogrula_D1.csv"), index=False)
    R = {"n": int(len(tablo)), "hepsi_tuttu": int(tablo["tuttu"].sum()),
         "tutmayan": tablo.loc[~tablo["tuttu"], ["sembol", "t", "not"]].to_dict("records"),
         "TB": int(tablo["TB"].sum()), "GB": int(tablo["GB"].sum()), "RS": int(tablo["RS"].sum()),
         "bilgi_kapanis_sonrasi_haber": int((tablo["bilgi_kapanis_sonrasi_haber"] > 0).sum()),
         "bilgi_8K_503_303": tablo["bilgi_8K_503_303_tb_30g"].value_counts(dropna=False).to_dict()}
    for c in [c for c in tablo.columns if c.startswith("k_")]:
        R[c] = int(tablo[c].sum())
    R["ornek"] = tablo[["sembol", "t", "r_t", "dv_orani", "TB_tarih", "TB_oran", "GB_kabul_ny", "t1", "giris_ham",
                        "r60_ham", "tuttu"]].head(25).to_dict("records")
    _ara_yaz("dogrula.json", R)
    _log.info("doğrulama: %d / %d tuttu (TB %d, GB %d)", R["hepsi_tuttu"], R["n"], R["TB"], R["GB"])
    return R


# ------------------------------------------------------------------ KESME (geleceğe bakma)
def kmt_kesme(kesimler=("2018-06-29", "2022-03-31", "2025-01-31")) -> Dict[str, Any]:
    """Veri kesim gününde FİZİKSEL kesilir (fiyat <= kesim; bölünme tarihi <= kesim; bildirim karar günü kesik
    takvimde); H2 + işaret yeniden kurulur; t <= kesim olan D1 olayları (TB / GB bayraklarıyla) tam veriyle aynı."""
    P, K = D6.d6_panel()
    U = dd_kur(P, K)
    tam = U["d1"]
    tam_h2 = U["h2"]
    ham = D6._ham_fiyat()
    bol = pd.read_parquet(os.path.join(DD_VERI2, "bolunme.parquet")); bol["tarih"] = pd.to_datetime(bol["tarih"])
    sec = pd.read_parquet(os.path.join(DD_VERI2, "sec_tum.parquet"),
                          columns=["sembol", "cik", "form", "kabul_ny", "karar_gunu", "accession"])
    R: Dict[str, Any] = {}
    for ks in kesimler:
        kt = P["tarih"][int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)]
        kv = {s_: df[df.index <= kt] for s_, df in ham.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kv, ad="kesme_dd1", kesik=kt)
        Kk = C.ia_kova(Pk, C.IA_ESIK_L)
        ISk = dd_isaret_kaynak(Pk, bolunme=bol[bol["tarih"] <= kt], sec=sec)
        Uk = dd_kur(Pk, Kk, ISk)
        a = set(_anahtar(Uk["d1"]) + "|" + Uk["d1"]["TB"].astype(str) + Uk["d1"]["GB"].astype(str))
        tt = tam[tam["t"] <= kt]
        b = set(_anahtar(tt) + "|" + tt["TB"].astype(str) + tt["GB"].astype(str))
        a2 = set(_anahtar(Uk["h2"])); b2 = set(_anahtar(tam_h2[tam_h2["t"] <= kt]))
        R[str(kt.date())] = {"D1_kesik": len(a), "D1_tam": len(b), "D1_fark": len(a ^ b),
                             "H2_kesik": len(a2), "H2_tam": len(b2), "H2_fark": len(a2 ^ b2),
                             "ornek_fark": sorted(a ^ b)[:6]}
        _log.info("kesme %s: %s", kt.date(), R[str(kt.date())])
        kim = Pk["_kimlik"]
        for bel in (_DD, D6._D6, C._IA_BELLEK):
            for k_ in [k_ for k_ in list(bel) if k_.endswith(kim) or (kim + ":") in k_]:
                del bel[k_]
        del Pk, Kk, ISk, Uk, kv
    R["toplam_fark"] = int(sum(v["D1_fark"] + v["H2_fark"] for v in R.values() if isinstance(v, dict)))
    # işaret kaynağının zamanı: bütün D1 olaylarında son TB günü <= t, son GB kabulü < t 16:00 NY
    IS = U["IS"]
    tv = P["tarih"].to_numpy("datetime64[ns]")
    gb = IS["gb"]; tb = IS["tb"]
    ihlal_gb = 0; ihlal_tb = 0; say_gb = 0; say_tb = 0
    for _, r in tam.iterrows():
        i, j = int(r["i"]), int(r["j"])
        g = gb[(gb["j"] == j) & (gb["satir"] >= i - DD_GB_PEN + 1) & (gb["satir"] <= i)]
        say_gb += len(g)
        karar_ani = pd.Timestamp(r["t"]).tz_localize("America/New_York") + pd.Timedelta(hours=16)
        ihlal_gb += int((g["kabul_ny"] >= karar_ani).sum())
        b = tb[(tb["j"] == j) & (tb["satir"] >= i - DD_TB_PEN + 1) & (tb["satir"] <= i)]
        say_tb += len(b); ihlal_tb += int((b["tarih"] > r["t"]).sum())
    R["isaret_zamani"] = {"gb_bildirim": say_gb, "gb_karar_anindan_sonra": ihlal_gb, "tb_bolunme": say_tb,
                          "tb_t_sonrasi": ihlal_tb}
    _ara_yaz("kesme.json", R)
    return R


# ------------------------------------------------------------------ KARAR ÖNERİSİ (ön kayıt tablosu)
def dd_karar(ist: Dict[str, Any], pl1_temiz: bool, anlamli: float = DD_ANLAMLI) -> Dict[str, Any]:
    alt, ust = ist["ci_alt"], ist["ci_ust"]
    beklenen = ust < 0
    ters = alt > 0
    sartlar = {"aralik_beklenen_yonde_0_kesmiyor": bool(beklenen), "anlamli_ters_hucre_yok": not ist.get("ters_hucre"),
               "plasebo_temiz": bool(pl1_temiz), "ilk10_haric_isaret_ayni": ist.get("ilk10_haric_isaret") == -1,
               "sira_ayni_yonde": (ist.get("sira_ort") or 0) < 0}
    if not pl1_temiz:
        k = "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    elif beklenen:
        k = "ADAY (BH'den geçmezse EMARE)" if all(sartlar.values()) else \
            "EMARE (" + ", ".join(a for a, v in sartlar.items() if not v) + ")"
    elif ters:
        k = "TERS"
    else:
        k = "TUTMADI" if -alt < anlamli else "ÖLÇÜLEMEDİ"
    return {"karar": k, "sartlar": sartlar, "n": ist["n"]}


def kmt_ozet() -> Dict[str, Any]:
    R = {"surum": DD_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"), "cetvel": C.IA_SURUM,
         "on_kayit": "IZ_ARA2B_IS_TANIMI_2026-12-08.md (D1) + IZ_ARA2_IS_TANIMI_2026-12-08.md (bölüm 1, 4)",
         "korluk": "ölçüm raporu, kodu, kontrol dosyası, sonuç json'ları ve olay_D*.csv açılmadı; ölçüm json'u "
                   "yalnız SON adımda (karsilastir)"}
    for ad in ("olay", "dogrula", "ist", "pl1", "curut", "kasa", "kesme"):
        R[ad] = _ara_oku(f"{ad}.json")
    if os.path.exists(os.path.join(DD_DIZIN, "kasa_sicrama.json")):
        R["kasa_sicrama"] = _ara_oku("kasa_sicrama.json")
    R["oneri"] = dd_karar(R["ist"]["birincil"], R["pl1"]["temiz"])
    if os.path.exists(os.path.join(DD_DIZIN, "karsilastir.json")):
        R["karsilastir"] = _ara_oku("karsilastir.json")
    with open(DD_JSON + ".tmp", "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(R), f, ensure_ascii=False, indent=1)
    os.replace(DD_JSON + ".tmp", DD_JSON)
    _log.info("öneri: %s", R["oneri"])
    return R


# ------------------------------------------------------------------ KARŞILAŞTIRMA (SON ADIM)
def _sayi(x) -> Optional[float]:
    try:
        return None if x is None or isinstance(x, (dict, list, str, bool)) else float(x)
    except (TypeError, ValueError):
        return None


def _bul(obj: Any, yol: str) -> Any:
    for p in yol.split("."):
        if isinstance(obj, dict) and p in obj:
            obj = obj[p]
        else:
            return None
    return obj


def kmt_karsilastir() -> Dict[str, Any]:
    """SON ADIM: ölçümün json'u açılır; D1 bölümü sayı sayı karşılaştırılır. Denetim sayıları bu adımdan ÖNCE
    ara dosyalara yazılmış olmalı."""
    for ad in ("olay", "ist", "pl1", "curut", "kasa", "kesme", "dogrula"):
        _ara_oku(f"{ad}.json")
    if not os.path.exists(DD_SONUC_OLCUM):
        raise DDHata(f"ölçüm json'u yok: {DD_SONUC_OLCUM}")
    O = json.load(open(DD_SONUC_OLCUM, encoding="utf-8"))
    hip = O.get("hipotez")
    D1 = None
    if isinstance(hip, list):
        D1 = next((h for h in hip if h.get("kod") == "D1"), None)
    elif isinstance(hip, dict):
        D1 = hip.get("D1")
    if D1 is None:
        D1 = O.get("D1")
    if D1 is None:
        raise DDHata("ölçüm json'unda D1 bulunamadı")
    _ara_yaz("olcum_D1_kopya.json", D1)
    ist = _ara_oku("ist.json")["birincil"]; pl1 = _ara_oku("pl1.json"); olay = _ara_oku("olay.json")
    rows = []
    for a in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay", "ilk10_haric_ort",
              "ilk10_haric_isaret"):
        b, o = ist.get(a), D1.get(a)
        bs, os_ = _sayi(b), _sayi(o)
        rows.append({"alan": a, "denetim": b, "olcum": o,
                     "fark": (bs - os_) if (bs is not None and os_ is not None) else None})
    for h in ("2013-17", "2018-22", "2023-26"):
        for a in ("n", "fark_ort", "ci_alt", "ci_ust"):
            b = ist.get("hucreler", {}).get(h, {}).get(a); o = _bul(D1, f"hucreler.{h}.{a}")
            bs, os_ = _sayi(b), _sayi(o)
            rows.append({"alan": f"hucre.{h}.{a}", "denetim": b, "olcum": o,
                         "fark": (bs - os_) if (bs is not None and os_ is not None) else None})
    rows.append({"alan": "ters_hucre", "denetim": ist.get("ters_hucre"), "olcum": D1.get("ters_hucre")})
    for a in ("pay", "yanlilik", "temiz", "tekrar"):
        rows.append({"alan": f"pl1.{a}", "denetim": pl1.get(a), "olcum": _bul(D1, f"pl1.{a}")})
    R = {"olcum_json": {"surum": O.get("surum"), "tarih": O.get("tarih")}, "satirlar": rows,
         "olcum_D1_anahtarlar": sorted(D1.keys()) if isinstance(D1, dict) else None,
         "olcum_D1_oneri": D1.get("oneri_karar"), "olay_karsilastirma": olay.get("karsilastirma_D1_olculen")}
    _ara_yaz("karsilastir.json", R)
    return R


# ------------------------------------------------------------------ TEST (birim)
def kmt_test() -> Dict[str, Any]:
    sonuc: Dict[str, bool] = {}
    # pencere sayımı: olay satırları 0, 10, 499, 500; t = 500 -> W=500: satır 1 .. 500 -> 10, 499, 500
    cs = dd_cs(600, 1, np.array([0, 10, 499, 500]), np.zeros(4, np.int64))
    sonuc["pencere_500"] = bool(dd_say(cs, np.array([500]), np.array([0]), 500)[0] == 3
                                and dd_say(cs, np.array([499]), np.array([0]), 500)[0] == 3
                                and dd_say(cs, np.array([9]), np.array([0]), 500)[0] == 1)
    sonuc["pencere_t_dahil"] = bool(dd_say(cs, np.array([10]), np.array([0]), 1)[0] == 1
                                    and dd_say(cs, np.array([11]), np.array([0]), 1)[0] == 0)
    sonuc["pencere_satir"] = bool(dd_say_satir(cs, 500, 250)[0] == 2)
    # karar kuralı tablosu
    ist = {"ci_alt": -0.06, "ci_ust": -0.01, "ters_hucre": [], "ilk10_haric_isaret": -1, "sira_ort": -0.03, "n": 600}
    sonuc["karar_aday"] = dd_karar(ist, True)["karar"].startswith("ADAY")
    sonuc["karar_emare"] = dd_karar({**ist, "sira_ort": 0.01}, True)["karar"].startswith("EMARE")
    sonuc["karar_tutmadi"] = dd_karar({**ist, "ci_alt": -0.03, "ci_ust": 0.02}, True)["karar"] == "TUTMADI"
    sonuc["karar_olculemedi"] = dd_karar({**ist, "ci_alt": -0.08, "ci_ust": 0.02}, True)["karar"] == "ÖLÇÜLEMEDİ"
    sonuc["karar_kusurlu"] = dd_karar(ist, False)["karar"].startswith("ÖLÇÜLEMEDİ (CETVEL")
    sonuc["karar_ters"] = dd_karar({**ist, "ci_alt": 0.01, "ci_ust": 0.05}, True)["karar"] == "TERS"
    # ayrışım: FARK = (c) + (d) aynı hücrede, tüm hücre işaretli + işaretsiz ise kimlik tutar (yaklaşık)
    rng = np.random.default_rng(3)
    R = rng.normal(0, 0.1, 40); isr = np.zeros(40, bool); isr[:10] = True; r = -0.2
    std = R.mean()
    c = r - R[isr].mean(); d = np.mean(R[isr] - (R.sum() - R[isr]) / 39)
    sonuc["ayrisim_yaklasik"] = bool(abs((r - std) - (c + d)) < 0.01)
    # eşleşik bootstrap: sabit fark
    g = pd.Series(pd.date_range("2020-01-01", periods=60, freq="7D"))
    e = dd_eslesik_fark(np.full(60, -0.02), g, B=500)
    sonuc["eslesik_sabit"] = bool(abs(e["ci_alt"] + 0.02) < 1e-12 and abs(e["ci_ust"] + 0.02) < 1e-12)
    sonuc["gecti"] = bool(all(sonuc.values()))
    print(json.dumps(sonuc, ensure_ascii=False))
    return sonuc


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_dd1(_once=_CK_ONCE_DD1, _dosya="iz_ara2b_d1_denetim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_DD1", {})
    atla = ("_CK_ONCE_DD1", "_CK_KAYIT_DD1", "_cakisma_kontrol_dd1", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "gzip", "time", "logging", "argparse", "annotations", "Any", "Dict",
           "List", "Optional", "Tuple", "C", "D6", "_log", "_fmt", "_h1", "_h2", "_hh")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_dd1()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İZ ARAMA DEVRİ 2b — D1 bağımsız denetim")
    ap.add_argument("komut", choices=["test", "olay", "dogrula", "ist", "pl1", "curut", "kasa", "kesme", "ozet",
                                      "hepsi", "karsilastir"])
    a = ap.parse_args(argv)
    try:
        if a.komut == "test":
            return 0 if kmt_test()["gecti"] else 3
        if a.komut in ("olay", "hepsi"):
            kmt_olay()
        if a.komut in ("dogrula", "hepsi"):
            kmt_dogrula()
        if a.komut in ("ist", "hepsi"):
            kmt_ist()
        if a.komut in ("pl1", "hepsi"):
            kmt_pl1()
        if a.komut in ("curut", "hepsi"):
            kmt_curut()
        if a.komut in ("kasa", "hepsi"):
            kmt_kasa("birlesik"); kmt_kasa("sicrama")
        if a.komut in ("kesme", "hepsi"):
            if kmt_kesme()["toplam_fark"] != 0:
                raise DDHata("kesme testinde fark var (geleceğe bakma kuşkusu)")
        if a.komut in ("ozet", "hepsi"):
            kmt_ozet()
        if a.komut == "karsilastir":
            kmt_karsilastir(); kmt_ozet()
        return 0
    except (DDHata, D6.D6Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
