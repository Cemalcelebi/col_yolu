# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 3 — A ajanı: TEMEL (XBRL) — E1 zarardan kâra geçiş, E2 F-skor yüksek, E3 varlık büyümesi.

İş tanımı ve ön kayıt: arastirma_cikti/iz_ara/IZ_ARA3_IS_TANIMI_2026-12-09.md (commit d49cc26); ortak cetvel, KARAR
şartları tablosu, kalibrasyon 60, PL1, olasılık tablosu ve portföy IZ_ARA2_IS_TANIMI_2026-12-08.md bölüm 1 ve
IZ_ARA2B_IS_TANIMI_2026-12-08.md bölüm 1 AYNEN. Uygulama ayrıntıları ölçümden önce IZ_ARA3_TEMEL_KONTROL.md'de (U1 - U24).

Önek `e3_`. Ortak cetvel (iz_ara_cetvel.py 1.1), iz_ara2b.py (sıralama, B = 20.000 karar istatistiği, kalibrasyon
kümesi, BH), iz_ara2_t6.py (tekilleştirme, portföy) DEĞİŞTİRİLMEDEN içe aktarılır.

  E1 ZARARDAN KÂRA GEÇİŞ [yukarı;  60] OperatingIncomeLoss çeyrek q > 0, önceki 4 çeyreğin dördü < 0 (boşluksuz),
                                       q geliri >= 5 M$; olay günü q'yu ilk taşıyan dosyanın karar günü; şirket başına
                                       > 250 geçerli bar
  E2 F-SKOR YÜKSEK       [yukarı;  60] Piotroski dokuz madde (10-K), skor >= 8; 10-K karar günü
  E3 VARLIK BÜYÜMESİ     [kaçınma; 60] Assets / önceki 10-K Assets - 1 >= +0,50; 10-K karar günü

Geleceğe bakma kapısı: her olgu (kavram, start, end) için bilgi günü = o olguyu İLK taşıyan dosyanın karar günü
(accn -> sec_tum accession -> karar_gunu; eşleşmezse filed'den SONRAKİ ilk işlem günü); sonradan düzeltilen değer
kullanılmaz.

SIRA (değişmez): cikar -> olay -> test -> kalibrasyon -> plasebo -> kos (BİR KEZ) -> dogrula.
Komutlar:  python -I iz_ara3_temel.py cikar | olay | test | kalibrasyon [--kod E1 --bas 0 --son 50] | plasebo | kos |
           dogrula
Ortam: IA_SCR (= $SCR/iz_ara). Ham satırlar yalnız IA_SCR/t3a altına yazılır (repoya girmez).
Colab notu: kod değişirse çalışma zamanını yeniden başlatın (exec önbelleği).
"""
from __future__ import annotations

_CK_ONCE_E3 = {k: id(v) for k, v in globals().items()}

import os
import sys
import gzip
import json
import time
import pickle
import hashlib
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

os.environ.setdefault("IA_SCR", "/tmp/claude-0/s/332912054668/scratchpad/iz_ara")
e3_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
e3_REPO = os.path.abspath(os.path.join(e3_DIZIN, "..", ".."))
if e3_DIZIN not in sys.path:
    sys.path.insert(0, e3_DIZIN)
import iz_ara_cetvel as C  # noqa: E402
import iz_ara2b as B2  # noqa: E402
import iz_ara2_t6 as T6  # noqa: E402

# ------------------------------------------------------------------ SABİTLER (iş tanımından; değiştirilmez)
e3_SURUM = "iz_ara3_temel 1.0 (2026-12-09; Devir 3 A ajanı)"
e3_SCR = os.path.join(C.IA_SCR, "t3a")
e3_VERI = os.path.join(C.IA_SCR, "veri2")
e3_CF = os.path.join(e3_VERI, "companyfacts")
e3_KONTROL = os.path.join(e3_DIZIN, "IZ_ARA3_TEMEL_KONTROL.md")
e3_SONUC = os.path.join(e3_DIZIN, "iz_ara3_temel_sonuc.json")
e3_KAL_DOSYA = os.path.join(e3_SCR, "kalibrasyon60.json")
e3_PANEL_SHA = "5b7d29c7"
e3_ESIK = C.IA_ESIK_L
e3_H = 60
e3_BILGI_H = (20, 250)
e3_ANLAMLI = 0.05
e3_MIN_N = 100
e3_B = 20000
e3_TOHUM = 1
e3_TEKRAR = 200
e3_HARIC_GERI = C.IA_HARIC_GERI          # [t-59, t]
e3_KAL_N_MAX = 5000
e3_KAL_ETKI = (0.03, 0.05)
e3_KAL_ESIK = 0.05
e3_KAL_TOHUM = 202612090
e3_BH_Q = 0.10
e3_TOHUM_PL1 = 11
e3_TOHUM_PL2 = 22
e3_TOHUM_OLAS = 33
e3_PL2_UZAK = 120
e3_KESIMLER = ("2016-06-30", "2020-03-16", "2024-11-29")
e3_SIC_ALT, e3_SIC_UST = 6000, 6799
# XBRL tanımları
e3_CEYREK_GUN = (80, 100)
e3_YIL_GUN = (350, 380)
e3_ARDISIK_GUN = (75, 105)               # ardışık çeyrek sonları arası (U6)
e3_Q4_TOL = 7                            # yıllık başlangıç ile ilk çeyrek başlangıcı toleransı (gün)
e3_DOGRUDAN_Q4_TOL = 3
e3_GELIR = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet")
e3_E1_GELIR_MIN = 5_000_000.0
e3_E1_ONCEKI = 4
e3_E1_TEKIL = 250                         # > 250 geçerli bar
e3_E23_TEKIL = 60                         # E2 / E3 güvenlik tekilleştirmesi (U12)
e3_F_ESIK = 8
e3_F_DUSUK = 2
e3_E3_ESIK = 0.50
e3_E3_BILGI = 1.00
e3_PAY_ARTIS = 0.02
e3_KAVRAM_USD = ("OperatingIncomeLoss", "NetIncomeLoss") + e3_GELIR + (
    "NetCashProvidedByUsedInOperatingActivities", "Assets", "LongTermDebt", "LongTermDebtNoncurrent", "AssetsCurrent",
    "LiabilitiesCurrent", "GrossProfit", "CostOfRevenue", "CostOfGoodsAndServicesSold", "StockholdersEquity")
e3_PAY_KAVRAM = "EntityCommonStockSharesOutstanding"
e3_HIP: Dict[str, Dict[str, Any]] = {
    "E1": {"ad": "ZARARDAN KÂRA GEÇİŞ", "yon": "yukari", "no": 1},
    "E2": {"ad": "F-SKOR YÜKSEK (>= 8)", "yon": "yukari", "no": 2},
    "E3": {"ad": "VARLIK BÜYÜMESİ (>= +%50)", "yon": "kacinma", "no": 3},
}
e3_HUCRE = tuple(h[0] for h in C.IA_HUCRELER)

_log = logging.getLogger("iz_ara3_temel")
if not _log.handlers:
    _he3 = logging.StreamHandler(sys.stderr)
    _he3.setFormatter(logging.Formatter("%(asctime)s e3 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_he3)
    _log.setLevel(logging.INFO)


class E3Hata(RuntimeError):
    """Devir 3 A ajanı ölçüm hatası (girdi / sıra / veri)."""


def _dosya_gunlugu() -> None:
    os.makedirs(e3_SCR, exist_ok=True)
    yol = os.path.abspath(os.path.join(e3_SCR, "t3a.log"))
    for hh in _log.handlers:
        if isinstance(hh, logging.FileHandler) and os.path.abspath(getattr(hh, "baseFilename", "")) == yol:
            return
    fh = logging.FileHandler(yol, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s e3 %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    _log.addHandler(fh)


def _jyaz(obj: Any, yol: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    gec = yol + ".gecici"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(C.ia_json_temiz(obj), f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)
    return yol


def _pk_yaz(obj: Any, ad: str) -> None:
    os.makedirs(e3_SCR, exist_ok=True)
    yol = os.path.join(e3_SCR, ad); gec = yol + ".gecici"
    with open(gec, "wb") as f:
        pickle.dump(obj, f)
    os.replace(gec, yol)


def _pk_oku(ad: str) -> Any:
    yol = os.path.join(e3_SCR, ad)
    if not os.path.exists(yol):
        raise E3Hata(f"{ad} yok (önceki komut koşulmadı)")
    with open(yol, "rb") as f:
        return pickle.load(f)


def e3_kapi() -> None:
    """Ön uçuş kontrol kapısı (IZ_KARNE.ik_kontrol_kapisi); eksik / HAYIR varsa durur."""
    if e3_REPO not in sys.path:
        sys.path.insert(0, e3_REPO)
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(e3_KONTROL)


def e3_panel_sha() -> str:
    h = hashlib.sha256()
    with open(C.IA_FIYAT, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    d = h.hexdigest()
    if not d.startswith(e3_PANEL_SHA):
        raise E3Hata(f"fiyat paneli sha256 {d[:12]} beklenen {e3_PANEL_SHA} ile başlamıyor")
    return d


def _panel() -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    P = C.ia_panel_yukle()
    K = C.ia_kova(P, e3_ESIK)
    return P, K


def _son_satir(P) -> int:
    return int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"), np.datetime64(C.IA_KESIK), side="right") - 1)


# ------------------------------------------------------------------ KOMUT: cikar (ham XBRL -> uzun tablo)
def _cf_tek(yol: str) -> List[Tuple]:
    """Tek companyfacts dosyasından gerekli kavramların satırları (USD; dei paylar 'shares')."""
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        d = json.load(f)
    cik = int(d.get("cik") or int(os.path.basename(yol)[3:13]))
    facts = d.get("facts", {}) or {}
    out: List[Tuple] = []
    ug = facts.get("us-gaap", {}) or {}
    for k in e3_KAVRAM_USD:
        for x in ((ug.get(k) or {}).get("units", {}) or {}).get("USD", []) or []:
            out.append((cik, k, x.get("start"), x.get("end"), x.get("val"), x.get("accn"), x.get("form"),
                        x.get("filed"), x.get("fp"), x.get("fy")))
    dei = facts.get("dei", {}) or {}
    for x in ((dei.get(e3_PAY_KAVRAM) or {}).get("units", {}) or {}).get("shares", []) or []:
        out.append((cik, e3_PAY_KAVRAM, x.get("start"), x.get("end"), x.get("val"), x.get("accn"), x.get("form"),
                    x.get("filed"), x.get("fp"), x.get("fy")))
    return out


def _cf_parca(yollar: List[str]) -> Tuple[List[Tuple], Dict[str, str]]:
    sat: List[Tuple] = []; hata: Dict[str, str] = {}
    for y in yollar:
        try:
            sat.extend(_cf_tek(y))
        except Exception as e:  # bozuk dosya sayılır, durdurmaz
            hata[os.path.basename(y)] = repr(e)[:200]
    return sat, hata


def e3_cikar(zorla: bool = False) -> Dict[str, Any]:
    """3.753 companyfacts dosyasından uzun tablo t3a/olgular.parquet (ağ yok)."""
    _dosya_gunlugu()
    hedef = os.path.join(e3_SCR, "olgular.parquet")
    if os.path.exists(hedef) and not zorla:
        O = pd.read_parquet(hedef)
        return {"satir": int(len(O)), "cik": int(O["cik"].nunique()), "onbellek": True}
    yollar = sorted(os.path.join(e3_CF, f) for f in os.listdir(e3_CF) if f.endswith(".json.gz"))
    t0 = time.time()
    from multiprocessing import Pool
    parcalar = [yollar[k::16] for k in range(16)]
    with Pool(4) as pool:
        sonuc = pool.map(_cf_parca, parcalar)
    sat = [x for s, _ in sonuc for x in s]
    hata = {k: v for _, h in sonuc for k, v in h.items()}
    O = pd.DataFrame(sat, columns=["cik", "kavram", "start", "end", "val", "accn", "form", "filed", "fp", "fy"])
    O["cik"] = O["cik"].astype(np.int64)
    bozuk_tarih: Dict[str, int] = {}
    for c in ("start", "end", "filed"):
        s_ = O[c].astype("string")
        ok = s_.str.slice(0, 4).between("1900", "2100") | s_.isna()
        bozuk_tarih[c] = int((~ok.fillna(False)).sum())      # ör. '0202-02-01' (kaynak yazım hatası) -> boş
        O[c] = pd.to_datetime(s_.where(ok.fillna(False)), errors="coerce").astype("datetime64[ns]")
    O["val"] = pd.to_numeric(O["val"], errors="coerce").astype(float)
    for c in ("kavram", "accn", "form", "fp"):
        O[c] = O[c].astype(str)
    O["fy"] = pd.to_numeric(O["fy"], errors="coerce")
    O = O[O["end"].notna() & np.isfinite(O["val"])].reset_index(drop=True)
    O.to_parquet(hedef, index=False)
    R = {"dosya": len(yollar), "hata": hata, "bozuk_tarih": bozuk_tarih, "satir": int(len(O)), "cik": int(O["cik"].nunique()),
         "kavram_satir": {k: int(v) for k, v in O["kavram"].value_counts().items()},
         "sure_sn": round(time.time() - t0, 1)}
    _jyaz(R, os.path.join(e3_SCR, "cikar.json"))
    _log.info("cikar: %s", {k: v for k, v in R.items() if k != "kavram_satir"})
    return R


# ------------------------------------------------------------------ BİLGİ GÜNÜ (geleceğe bakma kapısı)
def e3_sec_oku() -> pd.DataFrame:
    S = pd.read_parquet(os.path.join(e3_VERI, "sec_tum.parquet"),
                        columns=["sembol", "cik", "form", "filingDate", "karar_gunu", "items", "accession"])
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"]).astype("datetime64[ns]")
    S["filingDate"] = pd.to_datetime(S["filingDate"]).astype("datetime64[ns]")
    return S


def e3_bilgi_gunu(O: pd.DataFrame, S: pd.DataFrame, takvim: pd.DatetimeIndex) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Her satır için bilgi günü: accn sec_tum'da ve karar_gunu doluysa o; değilse filed'den SONRAKİ ilk işlem günü
    (takvim sonrasıysa NaT = veri ufku dışı). U3."""
    km = S.dropna(subset=["karar_gunu"]).groupby("accession")["karar_gunu"].min()
    var = set(S["accession"].astype(str))
    kg = O["accn"].map(km).to_numpy("datetime64[ns]")
    tak = takvim.to_numpy("datetime64[ns]")
    fil = O["filed"].to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, fil, side="right")
    yedek = np.where(r < len(tak), tak[np.minimum(r, len(tak) - 1)], np.datetime64("NaT"))
    yedek = np.where(np.isnat(fil), np.datetime64("NaT"), yedek)
    eslesti = ~np.isnat(kg)
    out = np.where(eslesti, kg, yedek).astype("datetime64[ns]")
    acc_var = O["accn"].isin(var).to_numpy()
    say = {"satir": int(len(O)), "accn_eslesti_karar_dolu": int(eslesti.sum()),
           "accn_sec_var_karar_bos": int((acc_var & ~eslesti).sum()), "accn_sec_yok": int((~acc_var).sum()),
           "eslesmeyen_pay": float(1 - eslesti.mean()) if len(O) else None,
           "eslesmeyen_pay_2013_sonrasi_filed": float(1 - eslesti[fil >= np.datetime64("2013-01-01")].mean())
           if (fil >= np.datetime64("2013-01-01")).any() else None,
           "bilgi_nat": int(np.isnat(out).sum())}
    return out, say


def e3_ilk_olgular(O: pd.DataFrame) -> pd.DataFrame:
    """(cik, kavram, start, end) başına İLK taşıyan dosyanın satırı (bilgi, filed, accn sırası); NaT bilgi en sona."""
    X = O[O["kavram"] != e3_PAY_KAVRAM].copy()
    X["_b"] = X["bilgi"].fillna(pd.Timestamp("2262-01-01"))
    X["_s"] = X["start"].fillna(pd.Timestamp("1677-09-22"))
    X = X.sort_values(["cik", "kavram", "_s", "end", "_b", "filed", "accn"], kind="mergesort")
    X = X.drop_duplicates(["cik", "kavram", "_s", "end"], keep="first")
    return X.drop(columns=["_b", "_s"]).reset_index(drop=True)


# ------------------------------------------------------------------ ÇEYREK DİZİSİ (U5)
def e3_ceyrek(df: pd.DataFrame) -> pd.DataFrame:
    """Tek şirket, tek kavram (ilk açıklanan değerler): çeyreklik akış dizisi (end başına bir değer).
    Doğrudan: süre 80 - 100 gün. 4. çeyrek: yıllık (350 - 380 gün) eksi aynı mali yılın üç çeyreği (hepsi varsa;
    o yılın sonunda zamanında (bilgi günü türetilmişinkinden geç olmayan) doğrudan çeyrek yoksa; U25);
    bilgi = girdilerin en geç bilgi günü (10-K)."""
    kol = ["end", "start", "val", "bilgi", "kaynak", "accn"]
    d = df[df["start"].notna()]
    if len(d) == 0:
        return pd.DataFrame(columns=kol)
    dur = (d["end"] - d["start"]).dt.days.to_numpy()
    q = d[(dur >= e3_CEYREK_GUN[0]) & (dur <= e3_CEYREK_GUN[1])].copy()
    q["_y"] = np.abs((q["end"] - q["start"]).dt.days - 91)
    q["_b"] = q["bilgi"].fillna(pd.Timestamp("2262-01-01"))
    q = q.sort_values(["end", "_b", "_y"], kind="mergesort").drop_duplicates("end", keep="first")
    q["kaynak"] = "dogrudan"
    a = d[(dur >= e3_YIL_GUN[0]) & (dur <= e3_YIL_GUN[1])].copy()
    a["_b"] = a["bilgi"].fillna(pd.Timestamp("2262-01-01"))
    a = a.sort_values(["end", "_b"], kind="mergesort").drop_duplicates("end", keep="first")
    ek = []
    qe = q["end"].to_numpy("datetime64[ns]")
    gun = np.timedelta64(1, "D")
    dus: set = set()
    for _, A in a.iterrows():
        Ae = np.datetime64(A["end"], "ns"); As = np.datetime64(A["start"], "ns")
        # U25: yıl sonunda (±3 gün) doğrudan çeyrek varsa ve bilgi günü türetilmişinkinden geç DEĞİLSE doğrudan olan
        # kullanılır; doğrudan çeyrek yalnız SONRADAN (ör. ertesi yılın karşılaştırmalı dosyasında) geldiyse zamanında
        # olan türetilmiş kullanılır (eski yazım, sonradan gelen doğrudan değeri geçmişe taşıyordu).
        yakin = np.flatnonzero(np.abs((qe - Ae) / gun) <= e3_DOGRUDAN_Q4_TOL) if len(qe) else np.zeros(0, int)
        sec = q[(q["start"] >= A["start"] - pd.Timedelta(days=e3_Q4_TOL)) & (q["end"] <= A["end"] - pd.Timedelta(days=60))
                & (q["end"] > A["start"])].sort_values("end")
        if len(sec) != 3:
            continue
        if abs((sec["start"].iloc[0] - A["start"]).days) > e3_Q4_TOL:
            continue
        ee = list(sec["end"]) + [A["end"]]
        ara = [(ee[k + 1] - ee[k]).days for k in range(3)]
        if not all(e3_ARDISIK_GUN[0] <= x <= e3_ARDISIK_GUN[1] for x in ara):
            continue
        b = [A["bilgi"]] + list(sec["bilgi"])
        bilgi = pd.NaT if any(pd.isna(x) for x in b) else max(b)
        if len(yakin):
            qb = q["_b"].to_numpy("datetime64[ns]")[yakin]
            tb = np.datetime64(bilgi if pd.notna(bilgi) else pd.Timestamp("2262-01-01"), "ns")
            if np.min(qb) <= tb:
                continue
            dus.update(int(i) for i in yakin)
        ek.append({"end": A["end"], "start": sec["end"].iloc[-1] + pd.Timedelta(days=1),
                   "val": float(A["val"] - sec["val"].sum()), "bilgi": bilgi, "kaynak": "turetilmis",
                   "accn": A["accn"]})
    if dus:
        q = q.iloc[[i for i in range(len(q)) if i not in dus]]
    out = pd.concat([q[kol], pd.DataFrame(ek, columns=kol)], ignore_index=True) if ek else q[kol].copy()
    out = out.sort_values("end", kind="mergesort").reset_index(drop=True)
    # U25: çeyrek sonları ±3 gün içinde olan satırlar AYNI çeyrektir (ör. sonradan gelen karşılaştırmalı dosyada
    # 2024-02-28 / 2024-02-29 yazım farkı); en erken bilgi günlü olan (eşitse önce gelen) tutulur. Aksi halde sonradan
    # gelen kopya, çeyrek dizisini geçmişe dönük değiştiriyordu.
    if len(out) > 1:
        en = out["end"].to_numpy("datetime64[ns]")
        bb = pd.to_datetime(out["bilgi"]).fillna(pd.Timestamp("2262-01-01")).to_numpy("datetime64[ns]")
        tut = []; grup = [0]
        for i in range(1, len(out)):
            if (en[i] - en[grup[0]]) / gun <= e3_DOGRUDAN_Q4_TOL:
                grup.append(i)
            else:
                tut.append(min(grup, key=lambda z: (bb[z], z))); grup = [i]
        tut.append(min(grup, key=lambda z: (bb[z], z)))
        out = out.iloc[tut].reset_index(drop=True)
    return out


def _ardisik(ends: np.ndarray, a: int, b: int) -> bool:
    """ends[a..b] ardışık çeyrek sonları mı (aralar 75 - 105 gün)."""
    if a < 0:
        return False
    d = np.diff(ends[a:b + 1]) / np.timedelta64(1, "D")
    return bool(np.all((d >= e3_ARDISIK_GUN[0]) & (d <= e3_ARDISIK_GUN[1])))


def e3_gelir_ceyrek(G: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Çeyrek sonu başına gelir: Revenues, yoksa RFCC..., yoksa SalesRevenueNet (o çeyrekte ilk dolu)."""
    parca = []
    for sira, k in enumerate(e3_GELIR):
        g = G.get(k)
        if g is not None and len(g):
            x = g[["end", "val", "bilgi"]].copy(); x["sira"] = sira; x["kavram"] = k
            parca.append(x)
    if not parca:
        return pd.DataFrame(columns=["end", "val", "bilgi", "sira", "kavram"])
    X = pd.concat(parca, ignore_index=True)
    # U25 (kesme testi hatası düzeltmesi): kavram önceliği en erken bilgi gününden SONRA gelir; aksi halde sonradan
    # (karşılaştırmalı) gelen üst öncelikli kavram olay gününü geleceğe göre değiştiriyordu.
    X["_b"] = pd.to_datetime(X["bilgi"]).fillna(pd.Timestamp("2262-01-01"))
    X = X.sort_values(["end", "_b", "sira"], kind="mergesort").drop(columns="_b")
    return X.drop_duplicates("end", keep="first").reset_index(drop=True)


def e3_e1_sirket(F: pd.DataFrame, kavram: str = "OperatingIncomeLoss") -> List[Dict[str, Any]]:
    """Tek şirket (ilk açıklanan olgular): E1 ham olayları (tekilleştirme öncesi)."""
    Q = e3_ceyrek(F[F["kavram"] == kavram])
    if len(Q) < e3_E1_ONCEKI + 1:
        return []
    G = {k: e3_ceyrek(F[F["kavram"] == k]) for k in e3_GELIR}
    R = e3_gelir_ceyrek(G)
    rmap = {pd.Timestamp(e): (v, b, kv) for e, v, b, kv in zip(R["end"], R["val"], R["bilgi"], R["kavram"])}
    ends = Q["end"].to_numpy("datetime64[ns]"); v = Q["val"].to_numpy(float)
    bil = Q["bilgi"].to_numpy("datetime64[ns]")
    out = []
    for k in range(e3_E1_ONCEKI, len(Q)):
        if not (v[k] > 0 and np.all(v[k - e3_E1_ONCEKI:k] < 0) and _ardisik(ends, k - e3_E1_ONCEKI, k)):
            continue
        e = pd.Timestamp(ends[k])
        if e not in rmap or not (rmap[e][0] >= e3_E1_GELIR_MIN):
            continue
        b = list(bil[k - e3_E1_ONCEKI:k + 1]) + [np.datetime64(rmap[e][1], "ns") if pd.notna(rmap[e][1])
                                                  else np.datetime64("NaT")]
        if any(np.isnat(x) for x in b):
            continue
        t = max(b)
        sekiz = bool(k >= 8 and np.all(v[k - 8:k] < 0) and _ardisik(ends, k - 8, k))
        out.append({"q_end": e, "q_val": float(v[k]), "q_bilgi": pd.Timestamp(bil[k]), "q_kaynak": Q["kaynak"].iloc[k],
                    "q_accn": Q["accn"].iloc[k], "gelir": float(rmap[e][0]), "gelir_kavram": rmap[e][2],
                    "onceki": [float(x) for x in v[k - e3_E1_ONCEKI:k]], "t_bilgi": pd.Timestamp(t),
                    "t_q_den_gec": bool(t > bil[k]), "sekiz_ceyrek": sekiz})
    return out


# ------------------------------------------------------------------ YILLIK (E2 / E3; U8 - U11)
_NAT_I = np.iinfo(np.int64).min
_GUN_NS = 86_400_000_000_000
_BUYUK_B = pd.Timestamp("2262-01-01").value


def _np_bol(g: pd.DataFrame) -> Dict[pd.Timestamp, Tuple[np.ndarray, ...]]:
    """Kavram olgularını end'e göre numpy dizilerine böl (satır sırası korunur): (end, start, val, bilgi) ns / float."""
    e = g["end"].to_numpy("datetime64[ns]").view(np.int64)
    st = g["start"].to_numpy("datetime64[ns]").view(np.int64)
    v = g["val"].to_numpy(float)
    b = pd.to_datetime(g["bilgi"]).to_numpy("datetime64[ns]").view(np.int64)
    out: Dict[pd.Timestamp, Tuple[np.ndarray, ...]] = {}
    sira = np.argsort(e, kind="mergesort")
    es = e[sira]
    sinir = np.flatnonzero(np.diff(es)) + 1
    for parca in np.split(sira, sinir):
        if len(parca):
            out[pd.Timestamp(e[parca[0]])] = (e[parca], st[parca], v[parca], b[parca])
    return out


def _ts(x: np.int64) -> Any:
    return pd.NaT if x == _NAT_I else pd.Timestamp(int(x))


def _yillik_np(d: Tuple[np.ndarray, ...]) -> Optional[Tuple[float, Any]]:
    """_yillik ile aynı mantık (numpy): start dolu, süre 350 - 380 gün; sıra (bilgi; NaT en son), |süre - 365|; kararlı."""
    e, st, v, b = d
    ok = st != _NAT_I
    if not ok.any():
        return None
    dur = np.where(ok, (e - st) // _GUN_NS, -1)
    ok &= (dur >= e3_YIL_GUN[0]) & (dur <= e3_YIL_GUN[1])
    if not ok.any():
        return None
    i = np.flatnonzero(ok)
    bb = np.where(b[i] == _NAT_I, _BUYUK_B, b[i]); yy = np.abs(dur[i] - 365)
    k = i[np.lexsort((yy, bb))[0]]
    return float(v[k]), _ts(b[k])


def _anlik_np(d: Tuple[np.ndarray, ...]) -> Optional[Tuple[float, Any]]:
    """_anlik ile aynı mantık (numpy): start boş; sıra bilgi (NaT en son); kararlı."""
    e, st, v, b = d
    i = np.flatnonzero(st == _NAT_I)
    if len(i) == 0:
        return None
    bb = np.where(b[i] == _NAT_I, _BUYUK_B, b[i])
    k = i[np.argsort(bb, kind="mergesort")[0]]
    return float(v[k]), _ts(b[k])


def _end_dilim(F: Any, E: pd.Timestamp) -> Optional[pd.DataFrame]:
    """Kavram olguları: DataFrame ya da {end: DataFrame} (hız için önceden bölünmüş); E sonlu satırlar."""
    if isinstance(F, dict):
        return F.get(pd.Timestamp(E))
    d = F[F["end"] == E]
    return d if len(d) else None


def _yillik(Fd: Dict[str, pd.DataFrame], kavram: str, E: pd.Timestamp) -> Optional[Tuple[float, pd.Timestamp]]:
    F = Fd.get(kavram)
    if F is None:
        return None
    d = _end_dilim(F, E)
    if d is None:
        return None
    if isinstance(d, tuple):
        return _yillik_np(d)
    d = d[d["start"].notna()]
    if len(d) == 0:
        return None
    dur = (d["end"] - d["start"]).dt.days
    d = d[(dur >= e3_YIL_GUN[0]) & (dur <= e3_YIL_GUN[1])]
    if len(d) == 0:
        return None
    d = d.assign(_y=np.abs((d["end"] - d["start"]).dt.days - 365),
                 _b=d["bilgi"].fillna(pd.Timestamp("2262-01-01"))).sort_values(["_b", "_y"], kind="mergesort")
    return float(d["val"].iloc[0]), d["bilgi"].iloc[0]


def _anlik(Fd: Dict[str, pd.DataFrame], kavram: str, E: pd.Timestamp) -> Optional[Tuple[float, pd.Timestamp]]:
    F = Fd.get(kavram)
    if F is None:
        return None
    d = _end_dilim(F, E)
    if d is None:
        return None
    if isinstance(d, tuple):
        return _anlik_np(d)
    d = d[d["start"].isna()]
    if len(d) == 0:
        return None
    d = d.assign(_b=d["bilgi"].fillna(pd.Timestamp("2262-01-01"))).sort_values("_b", kind="mergesort")
    return float(d["val"].iloc[0]), d["bilgi"].iloc[0]


def e3_10k_listesi(Oc: pd.DataFrame) -> pd.DataFrame:
    """Şirketin 10-K'ları (ham olgular; form tam '10-K'): accn, E = o accn'deki Assets anlık olgularının en geç end'i,
    karar = accn'nin bilgi günü; aynı E için en erken 10-K. Sütunlar: accn, E, karar."""
    d = Oc[(Oc["form"] == "10-K") & (Oc["kavram"] == "Assets") & Oc["start"].isna()]
    if len(d) == 0:
        return pd.DataFrame(columns=["accn", "E", "karar"])
    g = d.groupby("accn").agg(E=("end", "max"), karar=("bilgi", "min")).reset_index()
    g = g.assign(_b=g["karar"].fillna(pd.Timestamp("2262-01-01"))).sort_values(["E", "_b", "accn"], kind="mergesort")
    g = g.drop_duplicates("E", keep="first").drop(columns="_b").sort_values("E").reset_index(drop=True)
    return g


def _pay(Oc: pd.DataFrame, accn: str) -> Tuple[Optional[float], str]:
    d = Oc[(Oc["kavram"] == e3_PAY_KAVRAM) & (Oc["accn"] == accn)]
    if len(d) == 0:
        return None, "yok"
    d = d[d["end"] == d["end"].max()]
    v = np.unique(d["val"].to_numpy(float))
    if len(v) != 1:
        return None, "coklu"
    return float(v[0]), "tamam"


def e3_yillik_sirket(Oc: pd.DataFrame, F: pd.DataFrame) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Tek şirket: her 10-K (önceki 10-K'sı 350 - 380 gün önce olan) için F-skor maddeleri ve varlık büyümesi."""
    F = {k: g for k, g in F.groupby("kavram")} if isinstance(F, pd.DataFrame) else F
    # hız: her kavramı end'e göre bir kez böl (sonuç aynı; _end_dilim iki biçimi de kabul eder)
    F = {k: (_np_bol(g) if isinstance(g, pd.DataFrame) else g) for k, g in F.items()}
    _pay_g = {a: g for a, g in Oc[Oc["kavram"] == e3_PAY_KAVRAM].groupby("accn", sort=False)}
    say = {"10k": 0, "onceki_yok_ya_da_aralik": 0, "fskor_hesaplanamadi": 0, "fskor": 0, "e3_hesaplanamadi": 0}
    L = e3_10k_listesi(Oc)
    say["10k"] = int(len(L))
    out: List[Dict[str, Any]] = []
    for k in range(len(L)):
        E, accn, kar = L["E"].iloc[k], L["accn"].iloc[k], L["karar"].iloc[k]
        if k == 0 or not (e3_YIL_GUN[0] <= (E - L["E"].iloc[k - 1]).days <= e3_YIL_GUN[1]):
            say["onceki_yok_ya_da_aralik"] += 1
            continue
        Ep, accp = L["E"].iloc[k - 1], L["accn"].iloc[k - 1]
        bil: List[Any] = [kar]
        rec: Dict[str, Any] = {"E": E, "E_onceki": Ep, "accn": accn, "accn_onceki": accp, "karar_10k": kar}
        At, Ap = _anlik(F, "Assets", E), _anlik(F, "Assets", Ep)
        # E3
        if At is not None and Ap is not None and Ap[0] > 0:
            rec["buyume"] = At[0] / Ap[0] - 1.0
            rec["t_e3"] = max([kar, At[1], Ap[1]]) if not any(pd.isna(x) for x in (kar, At[1], Ap[1])) else pd.NaT
        else:
            rec["buyume"] = None; rec["t_e3"] = pd.NaT; say["e3_hesaplanamadi"] += 1
        # E2 maddeleri
        # U25: aday kavramlar arasında seçim zamana göre: EN ERKEN bilgi günlü aday, eşitse iş tanımı önceliği.
        def ilk_aday(adaylar):
            iyi, iyi_b = None, None
            for x in adaylar:
                if x is None:
                    continue
                b = pd.Timestamp("2262-01-01") if pd.isna(x[1]) else x[1]
                if iyi is None or b < iyi_b:
                    iyi, iyi_b = x, b
            return iyi

        def gelir(EE):
            return ilk_aday([_yillik(F, kv, EE) for kv in e3_GELIR])

        def ltd_aday(EE):
            return ilk_aday([_anlik(F, kv, EE) for kv in ("LongTermDebt", "LongTermDebtNoncurrent")])

        def gm(EE):
            r = gelir(EE)
            if r is None or not (r[0] > 0):
                return None
            ad = []
            gp = _yillik(F, "GrossProfit", EE)
            if gp is not None:
                ad.append((gp[0] / r[0], gp[1]))
            for kv in ("CostOfRevenue", "CostOfGoodsAndServicesSold"):
                c = _yillik(F, kv, EE)
                if c is not None:
                    ad.append(((r[0] - c[0]) / r[0], c[1]))
            x = ilk_aday(ad)
            return None if x is None else (x[0], [r[1], x[1]])

        NIt, NIp = _yillik(F, "NetIncomeLoss", E), _yillik(F, "NetIncomeLoss", Ep)
        CFt = _yillik(F, "NetCashProvidedByUsedInOperatingActivities", E)
        ACt, ACp = _anlik(F, "AssetsCurrent", E), _anlik(F, "AssetsCurrent", Ep)
        LCt, LCp = _anlik(F, "LiabilitiesCurrent", E), _anlik(F, "LiabilitiesCurrent", Ep)
        Rt, Rp = gelir(E), gelir(Ep)
        GMt, GMp = gm(E), gm(Ep)
        Dt_a, Dp_a = ltd_aday(E), ltd_aday(Ep)
        sht, dt = _pay(_pay_g.get(accn, Oc.iloc[:0]), accn); shp, dp = _pay(_pay_g.get(accp, Oc.iloc[:0]), accp)
        # U25: LTD 'yoksa 0' kuralı zamana göre: aday ancak bilgi günü öteki bütün girdilerin en geç bilgi gününe
        # (T0; 10-K karar günü dahil) eşit ya da önceyse kullanılır; değilse 0 (sonradan gelen LTD olayı kaydırmaz).
        _t0 = [kar] + [x[1] for x in (NIt, NIp, CFt, At, Ap, ACt, ACp, LCt, LCp, Rt, Rp) if x is not None] \
            + (GMt[1] if GMt else []) + (GMp[1] if GMp else [])
        T0 = pd.NaT if any(pd.isna(b) for b in _t0) else max(_t0)

        def ltd_sec(x):
            if x is None or pd.isna(x[1]) or pd.isna(T0) or x[1] > T0:
                return (0.0, None)
            return x
        Dt, Dp = ltd_sec(Dt_a), ltd_sec(Dp_a)
        SE = _anlik(F, "StockholdersEquity", E)
        rec.update({"NI": NIt[0] if NIt else None, "CFO": CFt[0] if CFt else None, "A": At[0] if At else None,
                    "A_onceki": Ap[0] if Ap else None, "pay": sht, "pay_onceki": shp, "pay_durum": dt + "/" + dp,
                    "SE": SE[0] if SE else None, "gelir": Rt[0] if Rt else None})
        m: Dict[str, Optional[bool]] = {}
        A_ok = At is not None and Ap is not None and At[0] > 0 and Ap[0] > 0
        m["F1"] = (NIt[0] > 0) if NIt else None
        m["F2"] = (CFt[0] > 0) if CFt else None
        m["F3"] = (NIt[0] / At[0] > NIp[0] / Ap[0]) if (NIt and NIp and A_ok) else None
        m["F4"] = (CFt[0] > NIt[0]) if (CFt and NIt) else None
        m["F5"] = (Dt[0] / At[0] <= Dp[0] / Ap[0]) if A_ok else None
        m["F6"] = (ACt[0] / LCt[0] > ACp[0] / LCp[0]) if (ACt and ACp and LCt and LCp and LCt[0] > 0
                                                          and LCp[0] > 0) else None
        m["F7"] = (sht <= (1 + e3_PAY_ARTIS) * shp) if (sht is not None and shp is not None and shp > 0) else None
        m["F8"] = (GMt[0] > GMp[0]) if (GMt and GMp) else None
        m["F9"] = (Rt[0] / At[0] > Rp[0] / Ap[0]) if (Rt and Rp and A_ok) else None
        rec["maddeler"] = m
        if all(x is not None for x in m.values()):
            rec["skor"] = int(sum(bool(x) for x in m.values()))
            for x in (NIt, NIp, CFt, At, Ap, ACt, ACp, LCt, LCp, Rt, Rp):
                bil.append(x[1])
            bil += [Dt[1], Dp[1]] + GMt[1] + GMp[1]
            bil = [b for b in bil if b is not None]
            rec["t_e2"] = pd.NaT if any(pd.isna(b) for b in bil) else max(bil)
            say["fskor"] += 1
        else:
            rec["skor"] = None; rec["t_e2"] = pd.NaT; say["fskor_hesaplanamadi"] += 1
        out.append(rec)
    return out, say


# ------------------------------------------------------------------ PANEL ÇAPINDA OLAY KURULUMU
def _sirket_isle(arg: Tuple[int, pd.DataFrame, pd.DataFrame]) -> Tuple[int, list, list, list, Dict[str, int]]:
    cik, Oc, Fc = arg
    e1 = e3_e1_sirket(Fc, "OperatingIncomeLoss")
    e1n = e3_e1_sirket(Fc, "NetIncomeLoss")
    yil, say = e3_yillik_sirket(Oc, Fc)
    return cik, e1, e1n, yil, say


def e3_sirket_tablosu() -> Tuple[Dict[int, str], Dict[int, float]]:
    s = pd.read_parquet(os.path.join(e3_VERI, "sirket.parquet"), columns=["sembol", "cik", "sic"])
    if s["sembol"].nunique() != len(s) or s["cik"].nunique() != len(s):
        raise E3Hata("sirket.parquet: sembol - CIK birebir değil")
    return dict(zip(s["cik"].astype(np.int64), s["sembol"].astype(str))), \
        dict(zip(s["cik"].astype(np.int64), pd.to_numeric(s["sic"], errors="coerce").astype(float)))


def _satir_sutun(df: pd.DataFrame, P: Dict[str, Any], tcol: str = "t") -> pd.DataFrame:
    tak = P["tarih"].to_numpy("datetime64[ns]")
    t = pd.to_datetime(df[tcol]).to_numpy("datetime64[ns]")
    r = np.searchsorted(tak, t, side="left")
    ok = (r < len(tak))
    ok[ok] &= tak[r[ok]] == t[ok]
    df = df.copy()
    df["satir"] = np.where(ok, r, -1).astype(np.int64)
    df["j"] = df["sembol"].map(P["j"]).fillna(-1).astype(np.int64)
    return df


def _tekil(df: pd.DataFrame, P: Dict[str, Any], ara: int) -> pd.DataFrame:
    if len(df) == 0:
        return df.copy()
    d = df.sort_values(["j", "satir", "sembol"], kind="mergesort").reset_index(drop=True)
    tut = T6.t6_tekil(d["satir"].to_numpy(np.int64), d["j"].to_numpy(np.int64), P["ngec"], ara=ara)
    return d[tut].sort_values(["t", "sembol"], kind="mergesort").reset_index(drop=True)


def e3_olay_kur(O: pd.DataFrame, S: pd.DataFrame, P: Dict[str, Any], cik_sem: Dict[int, str],
                cik_sic: Dict[int, float], havuz: int = 4) -> Dict[str, Any]:
    """Ham olgular -> bilgi günü -> ilk açıklanan olgular -> şirket başına E1 / E1N / yıllık tablo -> süzgeçler
    (panel sembolü, SIC, karar günü takvimde) -> ham ve tekil olay listeleri. Getiri okumaz."""
    t0 = time.time()
    O = O.copy()
    O["bilgi"], bsay = e3_bilgi_gunu(O, S, P["tarih"])
    F = e3_ilk_olgular(O)
    gO = {k: g for k, g in O.groupby("cik", sort=True)}
    gF = {k: g for k, g in F.groupby("cik", sort=True)}
    isler = [(c, gO[c], gF.get(c, F.iloc[:0])) for c in gO]
    if havuz > 1:
        from multiprocessing import Pool
        with Pool(havuz) as pool:
            sonuc = pool.map(_sirket_isle, isler, chunksize=20)
    else:
        sonuc = [_sirket_isle(x) for x in isler]
    e1, e1n, yil = [], [], []
    ysay: Dict[str, int] = {}
    for cik, a, b, c, sy in sonuc:
        for x in a:
            x["cik"] = cik; e1.append(x)
        for x in b:
            x["cik"] = cik; e1n.append(x)
        for x in c:
            x["cik"] = cik; yil.append(x)
        for k, v in sy.items():
            ysay[k] = ysay.get(k, 0) + int(v)
    kol1 = ["cik", "q_end", "q_val", "q_bilgi", "q_kaynak", "q_accn", "gelir", "gelir_kavram", "onceki", "t_bilgi",
            "t_q_den_gec", "sekiz_ceyrek"]
    E1 = pd.DataFrame(e1, columns=kol1); E1N = pd.DataFrame(e1n, columns=kol1)
    for X in (E1, E1N):
        X["onceki"] = X["onceki"].map(lambda v: ";".join(f"{z:.0f}" for z in v))
    Y = pd.DataFrame(yil)
    if len(Y) == 0:
        Y = pd.DataFrame(columns=["cik", "E", "E_onceki", "accn", "accn_onceki", "karar_10k", "buyume", "t_e3", "skor",
                                  "t_e2", "NI", "CFO", "A", "A_onceki", "pay", "pay_onceki", "pay_durum", "SE", "gelir"])
    elif len(Y):
        mad = pd.DataFrame(list(Y["maddeler"])).add_prefix("m_")
        Y = pd.concat([Y.drop(columns="maddeler"), mad], axis=1)
    say: Dict[str, Any] = {"bilgi_gunu": bsay, "ilk_olgu_satir": int(len(F)), "sirket": int(len(gO)), "yillik": ysay}

    # U25: tetikleyen dosyanın (E1: q accn; E2 / E3: 10-K accn) filed tarihi panel takviminin ilk gününden önceyse
    # olay düşer (bilgi günü yedeği onu takvimin ilk gününe yığıyordu: eski bilgi 'yeni olay' sayılıyordu).
    filed_map = pd.to_datetime(O.groupby("accn")["filed"].min())
    tak0 = pd.Timestamp(P["tarih"][0])

    def suz(df: pd.DataFrame, tcol: str, ad: str, acol: str) -> pd.DataFrame:
        s = {"ham": int(len(df))}
        if len(df) == 0:
            say[ad] = s
            return pd.DataFrame(columns=list(df.columns) + ["sembol", "t", "sic", "satir", "j"])
        d = df.copy()
        d["sembol"] = d["cik"].map(cik_sem)
        d["sic"] = d["cik"].map(cik_sic)
        d["t"] = pd.to_datetime(d[tcol])
        m_sem = d["sembol"].isin(P["j"].keys())
        s["sembol_panel_disi"] = int((~m_sem).sum()); d = d[m_sem]
        m_sic = (d["sic"] >= e3_SIC_ALT) & (d["sic"] <= e3_SIC_UST)
        s["sic_6000_6799_dusen"] = int(m_sic.sum()); d = d[~m_sic]
        s["sic_yok_kalan"] = int(d["sic"].isna().sum())
        m_t = d["t"].notna()
        s["t_yok"] = int((~m_t).sum()); d = d[m_t]
        fl = pd.to_datetime(d[acol].map(filed_map))
        m_f = fl.notna() & (fl >= tak0)
        s["tetik_dosya_takvim_oncesi"] = int((~m_f).sum()); d = d[m_f]
        d = _satir_sutun(d, P)
        m_tak = d["satir"] >= 0
        s["t_takvim_disi"] = int((~m_tak).sum()); d = d[m_tak]
        # U25: t'de ya da önce hiç geçerli barı olmayan sembol (halka arz öncesi olay; ölçülemez ve sembolün sonradan
        # panele girmesi geleceğe ait bilgi) düşer.
        m_l = P["ngec"][d["satir"].to_numpy(), d["j"].to_numpy()] >= 1 if len(d) else np.zeros(0, bool)
        s["t_ilk_bar_oncesi"] = int((~m_l).sum()); d = d[m_l]
        d = d.sort_values(["t", "sembol"], kind="mergesort").drop_duplicates(["sembol", "t"], keep="first")
        s["kalan_ham"] = int(len(d))
        say[ad] = s
        return d.reset_index(drop=True)

    E1h = suz(E1, "t_bilgi", "E1", "q_accn"); E1Nh = suz(E1N, "t_bilgi", "E1N", "q_accn")
    Yt2 = suz(Y[Y["skor"].notna()], "t_e2", "fskor_tum", "accn")
    E2h = Yt2[Yt2["skor"].astype(float) >= e3_F_ESIK].reset_index(drop=True)
    E2Dh = Yt2[Yt2["skor"].astype(float) <= e3_F_DUSUK].reset_index(drop=True)
    Yt3 = suz(Y[Y["buyume"].notna()], "t_e3", "buyume_tum", "accn")
    E3h = Yt3[Yt3["buyume"].astype(float) >= e3_E3_ESIK].reset_index(drop=True)
    tab: Dict[str, Any] = {"ham": {"E1": E1h, "E2": E2h, "E3": E3h, "E1N": E1Nh, "E2D": E2Dh}}
    tab["olay"] = {"E1": _tekil(E1h, P, e3_E1_TEKIL), "E2": _tekil(E2h, P, e3_E23_TEKIL),
                   "E3": _tekil(E3h, P, e3_E23_TEKIL), "E1N": _tekil(E1Nh, P, e3_E1_TEKIL),
                   "E2D": _tekil(E2Dh, P, e3_E23_TEKIL)}
    tab["fskor_tum"] = Yt2
    tab["buyume_tum"] = Yt3
    for k in tab["olay"]:
        say.setdefault("tekil", {})[k] = int(len(tab["olay"][k]))
    say["sure_sn"] = round(time.time() - t0, 1)
    tab["sayim"] = say
    return tab


def e3_haric(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    """Eş dışlama: o hipotezin BÜTÜN ham olay günleri (tekilleştirme öncesi; U13)."""
    return tab["ham"][kod][["sembol", "t"]].copy()


_E3_ATILACAK = ("satir", "j")


def e3_olay_listesi(kod: str, tab: Dict[str, Any]) -> pd.DataFrame:
    O = tab["olay"][kod]
    sut = [c for c in O.columns if c not in _E3_ATILACAK]
    return O[sut].copy()


def _tablo() -> Dict[str, Any]:
    return _pk_oku("olay_tablolari.pkl")


# ------------------------------------------------------------------ K10: ham json'dan bağımsız elle doğrulama
def _ham_satirlar(cik: int, kavram: str, taksonomi: str = "us-gaap") -> List[Dict[str, Any]]:
    with gzip.open(os.path.join(e3_CF, f"CIK{cik:010d}.json.gz"), "rt", encoding="utf-8") as f:
        d = json.load(f)
    birim = "shares" if taksonomi == "dei" else "USD"
    return list(((d.get("facts", {}).get(taksonomi, {}).get(kavram) or {}).get("units", {}) or {}).get(birim, []) or [])


def _ham_ilk(rows: List[Dict[str, Any]], start: Optional[str], end: str, karar: Dict[str, Any]) -> Dict[str, Any]:
    """Bağımsız yazım: aynı (start, end) satırlarından en erken karar günlü (yoksa en erken filed) satır."""
    ad = [r for r in rows if r.get("end") == end and (r.get("start") == start)]
    if not ad:
        return {}

    def anahtar(r):
        k = karar.get(r.get("accn"))
        return (str(k) if k is not None and str(k) != "NaT" else "9999" + str(r.get("filed")), r.get("filed"), r.get("accn"))
    ad.sort(key=anahtar)
    r = ad[0]
    return {"val": r.get("val"), "accn": r.get("accn"), "form": r.get("form"), "filed": r.get("filed"),
            "karar": str(karar.get(r.get("accn"))), "satir_sayisi": len(ad),
            "degerler_hepsi": sorted({float(x.get("val")) for x in ad})}


def e3_k10(tab: Dict[str, Any], S: pd.DataFrame, cik_sem: Dict[int, str], n: int = 3, seed: int = 10) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    karar = dict(zip(S["accession"].astype(str), S["karar_gunu"]))
    form = dict(zip(S["accession"].astype(str), S["form"]))
    R: Dict[str, Any] = {}
    for kod in ("E1", "E2", "E3"):
        O = tab["olay"][kod]
        sec = rng.choice(len(O), size=min(n, len(O)), replace=False)
        L = []
        for k in sec:
            x = O.iloc[int(k)]
            cik = int(x["cik"])
            rec: Dict[str, Any] = {"sembol": x["sembol"], "cik": cik, "t": str(pd.Timestamp(x["t"]).date())}
            if kod == "E1":
                oi = _ham_satirlar(cik, "OperatingIncomeLoss")
                qe = str(pd.Timestamp(x["q_end"]).date())
                cey = sorted({(r.get("start"), r.get("end")) for r in oi if r.get("start") and r.get("end")
                              and 80 <= (pd.Timestamp(r["end"]) - pd.Timestamp(r["start"])).days <= 100})
                ends = sorted({e for s_, e in cey if e <= qe})[-5:]
                rec["q_end"] = qe; rec["q_kaynak"] = x["q_kaynak"]
                rec["ham_ceyrekler"] = {}
                for e in ends:
                    st = [s_ for s_, ee in cey if ee == e][0]
                    rec["ham_ceyrekler"][e] = _ham_ilk(oi, st, e, karar)
                rec["tablo"] = {"q_val": float(x["q_val"]), "onceki": x["onceki"], "gelir": float(x["gelir"]),
                                "gelir_kavram": x["gelir_kavram"], "q_accn": x["q_accn"]}
                gk = _ham_satirlar(cik, x["gelir_kavram"])
                if x["q_kaynak"] == "dogrudan":
                    st = rec["ham_ceyrekler"].get(qe, {})
                    gs = [r for r in gk if r.get("end") == qe and r.get("start") and
                          80 <= (pd.Timestamp(r["end"]) - pd.Timestamp(r["start"])).days <= 100]
                    rec["ham_gelir"] = _ham_ilk(gk, gs[0]["start"], qe, karar) if gs else {}
                rec["q_accn_sec"] = {"form": form.get(x["q_accn"]), "karar_gunu": str(karar.get(x["q_accn"]))}
            else:
                E = str(pd.Timestamp(x["E"]).date()); Ep = str(pd.Timestamp(x["E_onceki"]).date())
                A = _ham_satirlar(cik, "Assets")
                rec["E"] = E; rec["E_onceki"] = Ep
                rec["ham_A"] = _ham_ilk(A, None, E, karar); rec["ham_A_onceki"] = _ham_ilk(A, None, Ep, karar)
                rec["tablo"] = {"A": x["A"], "A_onceki": x["A_onceki"], "buyume": x["buyume"], "skor": x["skor"],
                                "accn": x["accn"]}
                rec["accn_sec"] = {"form": form.get(x["accn"]), "karar_gunu": str(karar.get(x["accn"]))}
                if kod == "E2":
                    for kv in ("NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities"):
                        rr = _ham_satirlar(cik, kv)
                        st = [r.get("start") for r in rr if r.get("end") == E and r.get("start")
                              and 350 <= (pd.Timestamp(E) - pd.Timestamp(r["start"])).days <= 380]
                        rec["ham_" + kv] = _ham_ilk(rr, st[0], E, karar) if st else {}
                    rec["tablo"].update({"NI": x["NI"], "CFO": x["CFO"], "pay": x["pay"], "pay_onceki": x["pay_onceki"],
                                         "maddeler": {m: x[m] for m in x.index if str(m).startswith("m_")}})
                    sh = _ham_satirlar(cik, e3_PAY_KAVRAM, "dei")
                    rec["ham_pay"] = sorted({(r.get("end"), r.get("val")) for r in sh if r.get("accn") == x["accn"]})
                    rec["ham_pay_onceki"] = sorted({(r.get("end"), r.get("val")) for r in sh
                                                    if r.get("accn") == x["accn_onceki"]})
            L.append(rec)
        R[kod] = L
    return R


# ------------------------------------------------------------------ KOMUT: olay (GETİRİ OKUMADAN)
def e3_olcmeye_hazir(O: pd.DataFrame, P, K, h: int = e3_H) -> np.ndarray:
    if len(O) == 0:
        return np.zeros(0, bool)
    return B2.b2_olcmeye_hazir(O, P, K, h)


def e3_olay() -> Dict[str, Any]:
    e3_kapi(); _dosya_gunlugu()
    t0 = time.time()
    e3_cikar()
    O = pd.read_parquet(os.path.join(e3_SCR, "olgular.parquet"))
    S = e3_sec_oku()
    P, K = _panel()
    cik_sem, cik_sic = e3_sirket_tablosu()
    tab = e3_olay_kur(O, S, P, cik_sem, cik_sic)
    _pk_yaz(tab, "olay_tablolari.pkl")
    oz: Dict[str, Any] = {"surum": e3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "sayim": tab["sayim"],
                          "hipotez": {}}
    for kod in ("E1", "E2", "E3", "E1N", "E2D"):
        Ot = tab["olay"][kod]
        ok = e3_olcmeye_hazir(Ot, P, K)
        rec = {"ham": int(len(tab["ham"][kod])), "olay": int(len(Ot)), "olcmeye_hazir": int(ok.sum()),
               "hucre_olcmeye_hazir": B2._hucre_say(Ot, P, ok) if len(Ot) else {},
               "ay_agirlik": {k: int(v) for k, v in pd.Series(P["tarih"][Ot["satir"].to_numpy()[ok]])
                              .dt.strftime("%Y-%m").value_counts().sort_index().items()} if ok.any() else {},
               "sic_yok": int(Ot["sic"].isna().sum()) if len(Ot) else 0}
        oz["hipotez"][kod] = rec
    E1 = tab["olay"]["E1"]
    oz["E1_ek"] = {"turetilmis_q4": int((E1["q_kaynak"] == "turetilmis").sum()),
                   "t_q_den_gec": int(E1["t_q_den_gec"].sum()), "sekiz_ceyrek": int(E1["sekiz_ceyrek"].sum()),
                   "gelir_kavram": {k: int(v) for k, v in E1["gelir_kavram"].value_counts().items()}}
    Yt = tab["fskor_tum"]
    oz["E2_ek"] = {"skor_dagilimi": {str(int(k)): int(v) for k, v in Yt["skor"].value_counts().sort_index().items()},
                   "fskor_satir_panel": int(len(Yt))}
    E3 = tab["olay"]["E3"]
    oz["E3_ek"] = {"buyume_ge_1": int((E3["buyume"] >= e3_E3_BILGI).sum()),
                   "buyume_dagilim_tum": {q: float(tab["buyume_tum"]["buyume"].quantile(q)) for q in (0.1, 0.5, 0.9)}}
    oz["k10"] = e3_k10(tab, S, cik_sem)
    oz["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(oz, os.path.join(e3_SCR, "olay_ozet.json"))
    for kod in ("E1", "E2", "E3"):
        tab["olay"][kod][["sembol", "t"]].assign(hipotez=kod)[["hipotez", "sembol", "t"]].to_csv(
            os.path.join(e3_SCR, f"kimlik_tum_{kod}.csv"), index=False)
    return oz


# ------------------------------------------------------------------ TEST (a): yapay veri
def _yapay_veri() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any], Dict[int, str], Dict[int, float]]:
    """Yapay olgu tablosu, SEC dizini ve panel (U20 a). Gerçek veri okumaz."""
    tak = pd.bdate_range("2013-01-01", "2018-12-31")
    rows: List[Tuple] = []; sec: List[Tuple] = []
    sayac = [0]

    def accn(cik: int, filed: str, form: str, sec_var: bool = True) -> str:
        sayac[0] += 1
        a = f"{cik:010d}-{sayac[0]:02d}-{sayac[0]:06d}"
        if sec_var:
            f = pd.Timestamp(filed)
            k = tak[tak.searchsorted(f, side="right")]       # karar = filed'den sonraki iş günü (16:00 sonrası kabul)
            sec.append((f"S{cik}", cik, form, f, k, "", a))
        return a

    def olgu(cik, kav, start, end, val, a, form, filed):
        rows.append((cik, kav, pd.Timestamp(start) if start else pd.NaT, pd.Timestamp(end), float(val), a, form,
                     pd.Timestamp(filed), "", np.nan))

    Q = [("2013-10-01", "2013-12-31"), ("2014-01-01", "2014-03-31"), ("2014-04-01", "2014-06-30"),
         ("2014-07-01", "2014-09-30"), ("2014-10-01", "2014-12-31"), ("2015-01-01", "2015-03-31"),
         ("2015-04-01", "2015-06-30"), ("2015-07-01", "2015-09-30"), ("2015-10-01", "2015-12-31"),
         ("2016-01-01", "2016-03-31"), ("2016-04-01", "2016-06-30")]

    def e1_sirket(cik, gelir_q, bosluk=False, sec_yok_q=None, duzelt=False):
        # 2013Q4 doğrudan (-), 2014 Q1-Q3 doğrudan (-), 2014 Q4 yalnız yıllıktan (-), 2015Q1 (+), gelir gelir_q
        for k, (s, e) in enumerate(Q[:4]):
            if bosluk and k == 2:
                continue
            f = (pd.Timestamp(e) + pd.Timedelta(days=40)).strftime("%Y-%m-%d")
            a = accn(cik, f, "10-Q")
            olgu(cik, "OperatingIncomeLoss", s, e, -1e6, a, "10-Q", f)
            olgu(cik, "Revenues", s, e, gelir_q, a, "10-Q", f)
        f = "2015-02-20"; a = accn(cik, f, "10-K")
        olgu(cik, "OperatingIncomeLoss", "2014-01-01", "2014-12-31", -4e6, a, "10-K", f)
        olgu(cik, "Revenues", "2014-01-01", "2014-12-31", 4 * gelir_q, a, "10-K", f)
        s, e = Q[5]; f = "2015-05-08"
        a = accn(cik, f, "10-Q", sec_var=(sec_yok_q != 5))
        olgu(cik, "OperatingIncomeLoss", s, e, 2e6, a, "10-Q", f)
        olgu(cik, "Revenues", s, e, gelir_q, a, "10-Q", f)
        if duzelt:   # sonradan düzeltme: 2016'daki 10-Q 2015Q1'i zarar gösteriyor (kullanılmamalı)
            a2 = accn(cik, "2016-05-06", "10-Q")
            olgu(cik, "OperatingIncomeLoss", s, e, -5e5, a2, "10-Q", "2016-05-06")
        return a

    e1_sirket(1, 6e6, sec_yok_q=5, duzelt=True)        # AAA: olay; bilgi yedeği; düzeltme yok sayılır
    e1_sirket(2, 4e6)                                   # BBB: gelir < 5 M$ -> olay yok
    e1_sirket(3, 6e6, bosluk=True)                      # CCC: 2014Q2 yok -> boşluk -> olay yok
    e1_sirket(5, 6e6)                                   # EEE: SIC 6500 -> düşer
    e1_sirket(6, 6e6)                                   # FFF: SIC yok -> kalır
    # DDD (4): olay türetilmiş 4. çeyrekte
    cik = 4
    for (s, e) in Q[:4]:
        f = (pd.Timestamp(e) + pd.Timedelta(days=40)).strftime("%Y-%m-%d"); a = accn(cik, f, "10-Q")
        olgu(cik, "OperatingIncomeLoss", s, e, -1e6, a, "10-Q", f)
        olgu(cik, "RevenueFromContractWithCustomerExcludingAssessedTax", s, e, 10e6, a, "10-Q", f)
    f = "2015-02-27"; a_ddd = accn(cik, f, "10-K")
    olgu(cik, "OperatingIncomeLoss", "2014-01-01", "2014-12-31", 2e6, a_ddd, "10-K", f)
    olgu(cik, "RevenueFromContractWithCustomerExcludingAssessedTax", "2014-01-01", "2014-12-31", 40e6, a_ddd, "10-K", f)

    def yil(cik, E, a, form, f, d):
        st = (pd.Timestamp(E) - pd.Timedelta(days=364)).strftime("%Y-%m-%d")
        for kv, v in d.items():
            if kv in ("Assets", "LongTermDebt", "AssetsCurrent", "LiabilitiesCurrent", "StockholdersEquity"):
                olgu(cik, kv, None, E, v, a, form, f)
            elif kv == "pay":
                v2 = v if isinstance(v, list) else [v]
                for z in v2:
                    rows.append((cik, e3_PAY_KAVRAM, pd.NaT, pd.Timestamp(f) - pd.Timedelta(days=10), float(z), a, form,
                                 pd.Timestamp(f), "", np.nan))
            else:
                olgu(cik, kv, st, E, v, a, form, f)

    base14 = {"NetIncomeLoss": 1, "Assets": 100, "NetCashProvidedByUsedInOperatingActivities": 2, "LongTermDebt": 30,
              "AssetsCurrent": 50, "LiabilitiesCurrent": 40, "Revenues": 100, "GrossProfit": 30, "pay": 10,
              "StockholdersEquity": 50}
    base15 = {"NetIncomeLoss": 5, "Assets": 110, "NetCashProvidedByUsedInOperatingActivities": 8, "LongTermDebt": 20,
              "AssetsCurrent": 60, "LiabilitiesCurrent": 40, "Revenues": 130, "GrossProfit": 45, "pay": 10.1,
              "StockholdersEquity": 60}
    # HHH (8): skor 9; 2015 10-K'da 2014 varlığı sonradan 120 (karşılaştırmalı düzeltme; kullanılmamalı)
    a14 = accn(8, "2015-02-25", "10-K"); yil(8, "2014-12-31", a14, "10-K", "2015-02-25", base14)
    a15 = accn(8, "2016-02-24", "10-K"); yil(8, "2015-12-31", a15, "10-K", "2016-02-24", base15)
    olgu(8, "Assets", None, "2014-12-31", 120, a15, "10-K", "2016-02-24")
    # III (9): pay %10 artış (F7 yanlış), brüt kâr yok -> CostOfRevenue; varlık +%60 -> E3; skor 8 -> E2
    b14 = dict(base14); b14.pop("GrossProfit"); b14["CostOfRevenue"] = 70
    b15 = dict(base15); b15.pop("GrossProfit"); b15.update({"CostOfRevenue": 120, "Revenues": 200, "Assets": 160,
                                                             "pay": 11})
    a = accn(9, "2015-02-25", "10-K"); yil(9, "2014-12-31", a, "10-K", "2015-02-25", b14)
    a = accn(9, "2016-02-24", "10-K"); yil(9, "2015-12-31", a, "10-K", "2016-02-24", b15)
    # JJJ (10): 10-K kapağında iki farklı pay -> F-skor hesaplanamaz; E3 hesaplanır (+%10)
    j15 = dict(base15); j15["pay"] = [10.1, 3.0]
    a = accn(10, "2015-02-25", "10-K"); yil(10, "2014-12-31", a, "10-K", "2015-02-25", base14)
    a = accn(10, "2016-02-24", "10-K"); yil(10, "2015-12-31", a, "10-K", "2016-02-24", j15)
    # KKK (11): iki 10-K arası iki yıl -> eşleşme yok (E3 olayı yok, +%100 olsa da)
    k16 = dict(base15); k16["Assets"] = 200
    a = accn(11, "2015-02-25", "10-K"); yil(11, "2014-12-31", a, "10-K", "2015-02-25", base14)
    a = accn(11, "2017-02-24", "10-K"); yil(11, "2016-12-31", a, "10-K", "2017-02-24", k16)
    O = pd.DataFrame(rows, columns=["cik", "kavram", "start", "end", "val", "accn", "form", "filed", "fp", "fy"])
    O["cik"] = O["cik"].astype(np.int64)
    S = pd.DataFrame(sec, columns=["sembol", "cik", "form", "filingDate", "karar_gunu", "items", "accession"])
    sem = ["S1", "S2", "S3", "S4", "S5", "S6", "S8", "S9", "S10", "S11"]
    ciks = [1, 2, 3, 4, 5, 6, 8, 9, 10, 11]
    N = len(sem); T = len(tak)
    P = {"tarih": tak, "sem": sem, "j": {s: k for k, s in enumerate(sem)},
         "ngec": np.cumsum(np.ones((T, N), np.int32), axis=0)}
    cik_sem = dict(zip(ciks, sem))
    cik_sic = {c: 3000.0 for c in ciks}; cik_sic[5] = 6500.0; cik_sic[6] = np.nan
    return O, S, P, cik_sem, cik_sic


def e3_test_yapay() -> Dict[str, Any]:
    O, S, P, cs, cc = _yapay_veri()
    tab = e3_olay_kur(O, S, P, cs, cc, havuz=1)
    R: Dict[str, Any] = {}
    tak = P["tarih"]
    E1 = tab["olay"]["E1"]
    e1s = sorted(E1["sembol"])
    beklenen_t_aaa = tak[tak.searchsorted(pd.Timestamp("2015-05-08"), side="right")]
    t_ddd = tak[tak.searchsorted(pd.Timestamp("2015-02-27"), side="right")]
    aaa = E1[E1["sembol"] == "S1"]; ddd = E1[E1["sembol"] == "S4"]
    R["E1"] = {"semboller": e1s, "tuttu": bool(
        e1s == ["S1", "S4", "S6"] and len(aaa) == 1 and pd.Timestamp(aaa["t"].iloc[0]) == beklenen_t_aaa
        and abs(aaa["q_val"].iloc[0] - 2e6) < 1 and len(ddd) == 1 and ddd["q_kaynak"].iloc[0] == "turetilmis"
        and abs(ddd["q_val"].iloc[0] - 5e6) < 1 and pd.Timestamp(ddd["t"].iloc[0]) == t_ddd
        and abs(ddd["gelir"].iloc[0] - 10e6) < 1 and tab["sayim"]["E1"]["sic_6000_6799_dusen"] == 1
        and tab["sayim"]["E1"]["sic_yok_kalan"] == 1)}
    Y = tab["fskor_tum"]
    sk = dict(zip(Y["sembol"], Y["skor"]))
    hhh = Y[Y["sembol"] == "S8"]
    R["E2"] = {"skor": {k: (None if pd.isna(v) else int(v)) for k, v in sk.items()},
               "tuttu": bool(sk.get("S8") == 9 and sk.get("S9") == 8 and "S10" not in sk and "S11" not in sk
                             and sorted(tab["olay"]["E2"]["sembol"]) == ["S8", "S9"]
                             and float(hhh["A_onceki"].iloc[0]) == 100.0
                             and not bool(Y.loc[Y["sembol"] == "S9", "m_F7"].iloc[0]))}
    E3 = tab["olay"]["E3"]
    bt = tab["buyume_tum"]
    R["E3"] = {"semboller": sorted(E3["sembol"]), "tuttu": bool(
        sorted(E3["sembol"]) == ["S9"] and "S11" not in set(bt["sembol"]) and "S10" in set(bt["sembol"])
        and abs(float(E3["buyume"].iloc[0]) - 0.6) < 1e-12
        and pd.Timestamp(E3["t"].iloc[0]) == tak[tak.searchsorted(pd.Timestamp("2016-02-24"), side="right")])}
    # tekilleştirme (> 250 geçerli bar) doğrudan
    df = pd.DataFrame({"sembol": ["S1"] * 4, "t": tak[[10, 200, 261, 512]]})
    df = _satir_sutun(df, P)
    tk = _tekil(df, P, e3_E1_TEKIL)
    R["tekil"] = {"tutulan_satir": list(map(int, tk["satir"])), "tuttu": list(map(int, tk["satir"])) == [10, 261, 512]}
    # kesme (yapay): 2015-06-30'da kes -> o güne kadarki olaylar aynı
    kt = pd.Timestamp("2015-06-30")
    Ok = O[O["filed"] <= kt]; Sk = S[S["karar_gunu"] <= kt]
    tk2 = e3_olay_kur(Ok, Sk, P, cs, cc, havuz=1)
    es = True
    for kod in ("E1", "E2", "E3"):
        a = sorted(zip(tab["olay"][kod]["sembol"], tab["olay"][kod]["t"]))
        a = [x for x in a if x[1] <= kt]
        b = sorted(zip(tk2["olay"][kod]["sembol"], tk2["olay"][kod]["t"]))
        b = [x for x in b if x[1] <= kt]
        es &= a == b
    R["kesme_yapay"] = {"tuttu": bool(es)}
    # bilgi günü yedeği: SEC'te olmayan accn -> filed'den sonraki iş günü
    bg, say = e3_bilgi_gunu(O, S, tak)
    R["bilgi_yedek"] = {"accn_sec_yok": say["accn_sec_yok"], "tuttu": say["accn_sec_yok"] == 2}
    # sıralama: karıştırılmış satırlar sıralandıktan sonra aynı aralık / p
    rng = np.random.default_rng(3)
    n = 400
    s = pd.DataFrame({"sembol": [f"X{k % 37}" for k in range(n)],
                      "giris_gunu": pd.to_datetime("2015-01-05") + pd.to_timedelta(rng.integers(0, 900, n), unit="D"),
                      "fark": rng.normal(0.01, 0.2, n), "sira": rng.uniform(-0.5, 0.5, n), "r": rng.normal(0, .2, n),
                      "es_ort": rng.normal(0, .05, n), "es_n": 20})
    s["hucre"] = C._hucre(s["giris_gunu"])
    a1 = B2.b2_ist(B2.b2_sirala(s), "yukari")
    a2 = B2.b2_ist(B2.b2_sirala(s.sample(frac=1, random_state=5)), "yukari")
    R["sira_bagimsiz"] = {"tuttu": bool(a1["ci_alt"] == a2["ci_alt"] and a1["p"] == a2["p"])}
    R["gecti"] = bool(all(v["tuttu"] for k, v in R.items() if isinstance(v, dict)))
    return R


# ------------------------------------------------------------------ TEST (b): kesme (gerçek veri), (c) gömülü
def _kume_e(df: pd.DataFrame, kt: pd.Timestamp, sut: Tuple[str, ...] = ()) -> List[Tuple]:
    if len(df) == 0:
        return []
    d = df[pd.to_datetime(df["t"]) <= kt]
    vals = [d[c].map(lambda v: round(float(v), 9) if isinstance(v, (int, float, np.floating)) and pd.notna(v)
                     else str(v)).tolist() for c in sut]
    return sorted(zip(d["sembol"], pd.to_datetime(d["t"]), *vals))


def e3_test_kesme(kesimler=e3_KESIMLER, n_es: int = 30) -> Dict[str, Any]:
    """Fiyat dosyası fiziksel kesilir; olgular filed <= kesim; SEC karar_gunu <= kesim (boş karar_gunu: filingDate <=
    kesim); kesime kadarki ham ve tekil olaylar + değerleri birebir aynı; kesime yakın olayların eş adayları aynı."""
    P, K = _panel()
    O = pd.read_parquet(os.path.join(e3_SCR, "olgular.parquet"))
    S = e3_sec_oku()
    cs, cc = e3_sirket_tablosu()
    tam = _tablo()
    with open(C.IA_FIYAT, "rb") as f:
        d = pickle.load(f)["veri"]
    rng = np.random.default_rng(12)
    R: Dict[str, Any] = {}
    ok_hep = True
    sutlar = {"E1": ("q_end", "q_val", "gelir"), "E2": ("skor", "E"), "E3": ("buyume", "E"), "E1N": ("q_val",),
              "E2D": ("skor",)}
    for ks in kesimler:
        t0 = time.time()
        c = int(np.searchsorted(P["tarih"], pd.Timestamp(ks), side="right") - 1)
        kt = P["tarih"][c]
        kesik = {s: df[df.index <= kt] for s, df in d.items() if (df.index <= kt).any()}
        Pk = C.ia_panel_kur(kesik, ad="kesme_e3", kesik=kt)
        Ok = O[O["filed"] <= kt]
        Sk = S[(S["karar_gunu"] <= kt) | (S["karar_gunu"].isna() & (S["filingDate"] <= kt))]
        kk = e3_olay_kur(Ok, Sk, Pk, cs, cc)
        fark: Dict[str, Any] = {}
        for kod, sut in sutlar.items():
            for tur in ("ham", "olay"):
                ka, kb = _kume_e(tam[tur][kod], kt, sut), _kume_e(kk[tur][kod], kt, sut)
                e = ka == kb
                fark[f"{tur}_{kod}"] = {"tam": len(ka), "kesik": len(kb), "esit": bool(e)}
                ok_hep &= bool(e)
        es_fark = 0; es_n = 0
        for kod in ("E1", "E2", "E3"):
            kim = tam["olay"][kod][pd.to_datetime(tam["olay"][kod]["t"]) <= kt]
            kim = kim.sort_values(["t", "sembol"], kind="mergesort").tail(40)
            for k in rng.choice(len(kim), size=min(n_es // 3, len(kim)), replace=False):
                x = kim.iloc[int(k)]
                try:
                    a = C.ia_es_adaylari(x["sembol"], x["t"], e3_ESIK, haric=e3_haric(kod, tam), P=P)
                    b = C.ia_es_adaylari(x["sembol"], x["t"], e3_ESIK, haric=e3_haric(kod, kk), P=Pk)
                except C.IAHata:
                    continue
                es_n += 1; es_fark += int(a != b)
        fark["es_aday"] = {"olay": es_n, "fark": es_fark}
        ok_hep &= es_fark == 0
        fark["sure_sn"] = round(time.time() - t0, 1)
        R[str(kt.date())] = fark
        _log.info("kesme %s: %s", kt.date(), json.dumps(C.ia_json_temiz(fark), ensure_ascii=False))
        del Pk, kesik, kk
    R["gecti"] = bool(ok_hep)
    return R


def e3_satir(olay: pd.DataFrame, haric: pd.DataFrame, P: Dict[str, Any], h: int = e3_H, esik: float = e3_ESIK,
             sira: bool = True, ek: float = 0.0, haric_geri: int = e3_HARIC_GERI) -> pd.DataFrame:
    s = C.ia_satirlar(olay, h=h, esik=esik, haric=haric, haric_geri=haric_geri, P=P, sira=sira, ek_getiri=ek)
    return B2.b2_sirala(s)


def e3_ist(s: pd.DataFrame, yon: str) -> Dict[str, Any]:
    return C.ia_karar_istatistigi(s, yon=yon, B=e3_B, seed=e3_TOHUM)


def e3_test_gomulu(tab: Dict[str, Any], P) -> Dict[str, Any]:
    R: Dict[str, Any] = {}
    ok = True
    for kod, h in e3_HIP.items():
        n = int(min(max(len(tab["olay"][kod]), 100), 3000))
        ol = C.ia_rastgele_olaylar(n, seed=900 + h["no"], esik=e3_ESIK, h=e3_H, P=P)
        isr = 1.0 if h["yon"] == "yukari" else -1.0
        sonuc = {}
        for et in (0.0, 0.10):
            s = e3_satir(ol, e3_haric(kod, tab), P, sira=False, ek=isr * et)
            ist = e3_ist(s, h["yon"])
            yak = (ist["ci_alt"] > 0) if h["yon"] == "yukari" else (ist["ci_ust"] < 0)
            sonuc[f"etki_{isr * et:+.2f}"] = {"n": ist["n"], "fark_ort": ist["fark_ort"], "ci_alt": ist["ci_alt"],
                                              "ci_ust": ist["ci_ust"], "beklenen_yonde_anlamli": bool(yak)}
        R[kod] = sonuc
        ok &= sonuc[f"etki_{isr * 0.10:+.2f}"]["beklenen_yonde_anlamli"]
    R["gecti"] = bool(ok)
    return R


def e3_test() -> Dict[str, Any]:
    e3_kapi(); _dosya_gunlugu()
    tab = _tablo()
    R: Dict[str, Any] = {"surum": e3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S")}
    R["a_yapay"] = e3_test_yapay()
    _log.info("test (a) yapay: %s", R["a_yapay"]["gecti"])
    R["b_kesme"] = e3_test_kesme()
    _log.info("test (b) kesme: %s", R["b_kesme"]["gecti"])
    P, K = _panel()
    R["c_gomulu"] = e3_test_gomulu(tab, P)
    _log.info("test (c) gömülü: %s", R["c_gomulu"]["gecti"])
    R["gecti"] = bool(R["a_yapay"]["gecti"] and R["b_kesme"]["gecti"] and R["c_gomulu"]["gecti"])
    _jyaz(R, os.path.join(e3_SCR, "test.json"))
    return R


# ------------------------------------------------------------------ KOMUT: kalibrasyon 60 (plasebodan önce; parçalı)
def _test_gecti() -> None:
    yt = os.path.join(e3_SCR, "test.json")
    if not os.path.exists(yt) or not json.load(open(yt, encoding="utf-8")).get("gecti"):
        raise E3Hata("önce `test` komutu geçmeli")


def e3_kalibrasyon_kod(kod: str, bas: int = 0, son: int = e3_TEKRAR) -> Dict[str, Any]:
    """Tekrar [bas, son) parçası; ham sayımlar t3a/kal_<kod>_<bas>_<son>.json. Birleştirme plasebo adımında."""
    e3_kapi(); _dosya_gunlugu(); _test_gecti()
    P, K = _panel(); tab = _tablo()
    oz = json.load(open(os.path.join(e3_SCR, "olay_ozet.json"), encoding="utf-8"))
    h = e3_HIP[kod]
    ay = oz["hipotez"][kod]["ay_agirlik"]
    n = int(min(oz["hipotez"][kod]["olcmeye_hazir"], e3_KAL_N_MAX))
    haric = e3_haric(kod, tab)
    hi, hj, _ = C._satir_esle(P, haric, "t"); m = (hi >= 0) & (hj >= 0)
    CSo = B2._cs_matris(len(P["tarih"]), len(P["sem"]), hi[m], hj[m])
    isr = 1.0 if h["yon"] == "yukari" else -1.0
    kay: Dict[str, Any] = {"yanlis_aday_yukari": 0, "yanlis_aday_kacinma": 0, "yanlis_aralik_yukari": 0,
                           "yanlis_aralik_kacinma": 0, "ters_hucre_yukari": 0, "ters_hucre_kacinma": 0, "ort_n": [],
                           "ort_fark": [], "ay_kume": [],
                           "yakala": {str(d): {"aday": 0, "aralik": 0} for d in e3_KAL_ETKI}, "gecerli_tekrar": 0}
    t0 = time.time()
    for r in range(bas, son):
        ol = B2.b2_rastgele_kume(n, e3_KAL_TOHUM + 1000 * h["no"] + r, ay, P, K, CSo)
        s0 = e3_satir(ol, haric, P)
        if len(s0) < 10:
            continue
        kay["gecerli_tekrar"] += 1
        kay["ort_n"].append(len(s0)); kay["ort_fark"].append(float(s0["fark"].mean()))
        kay["ay_kume"].append(int(s0["ay"].nunique()))
        for yon in ("yukari", "kacinma"):
            ist = e3_ist(s0, yon)
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay[f"yanlis_aday_{yon}"] += 1
            if (yon == "yukari" and ist["ci_alt"] > 0) or (yon == "kacinma" and ist["ci_ust"] < 0):
                kay[f"yanlis_aralik_{yon}"] += 1
            if ist["ters_hucre"]:
                kay[f"ters_hucre_{yon}"] += 1
        for d in e3_KAL_ETKI:
            s1 = e3_satir(ol, haric, P, ek=isr * d)
            ist = e3_ist(s1, h["yon"])
            if C.ia_oneri_karar(ist, min_n=0)["karar"] == "ADAY":
                kay["yakala"][str(d)]["aday"] += 1
            if (h["yon"] == "yukari" and ist["ci_alt"] > 0) or (h["yon"] == "kacinma" and ist["ci_ust"] < 0):
                kay["yakala"][str(d)]["aralik"] += 1
        if (r + 1 - bas) % 10 == 0:
            _log.info("kalibrasyon %s n=%d: %d / [%d, %d) (%.0f sn); yanlış ADAY yukarı %d kaçınma %d", kod, n, r + 1,
                      bas, son, time.time() - t0, kay["yanlis_aday_yukari"], kay["yanlis_aday_kacinma"])
    kay.update({"kod": kod, "n": n, "bas": bas, "son": son, "sure_sn": round(time.time() - t0, 1),
                "zaman": time.strftime("%Y-%m-%d %H:%M:%S")})
    _jyaz(kay, os.path.join(e3_SCR, f"kal_{kod}_{bas}_{son}.json"))
    return {k: v for k, v in kay.items() if k not in ("ort_n", "ort_fark", "ay_kume")}


def e3_kal_birlestir() -> Dict[str, Any]:
    out: Dict[str, Any] = {"surum": e3_SURUM, "cetvel": C.IA_SURUM, "h": e3_H, "B": e3_B, "tohum_bootstrap": e3_TOHUM,
                           "kural": "beklenen yönde yanlış ADAY > 0,05 -> ÖLÇÜLEMEDİ (CETVEL KUSURLU); ters yönde "
                                    "> 0,05 -> TERS etiketi verilmez", "hipotez": {}}
    for kod, h in e3_HIP.items():
        parca = sorted(f for f in os.listdir(e3_SCR) if f.startswith(f"kal_{kod}_") and f.endswith(".json"))
        if not parca:
            raise E3Hata(f"önce `kalibrasyon` ({kod})")
        J = [json.load(open(os.path.join(e3_SCR, f), encoding="utf-8")) for f in parca]
        aral = sorted((j["bas"], j["son"]) for j in J)
        kapsam = set()
        for a, b in aral:
            kapsam |= set(range(a, b))
        if kapsam != set(range(e3_TEKRAR)) or sum(b - a for a, b in aral) != e3_TEKRAR:
            raise E3Hata(f"kalibrasyon {kod}: parçalar 0 .. {e3_TEKRAR} aralığını tam ve örtüşmesiz kapsamıyor: {aral}")
        g = sum(j["gecerli_tekrar"] for j in J) or 1
        top = lambda k: sum(j[k] for j in J)  # noqa: E731
        on = [x for j in J for x in j["ort_n"]]; of = [x for j in J for x in j["ort_fark"]]
        ak = [x for j in J for x in j["ay_kume"]]
        R = {"kod": kod, "yon": h["yon"], "n": J[0]["n"], "tekrar": e3_TEKRAR, "gecerli_tekrar": g,
             "olculen_n_ortanca": float(np.median(on)) if on else None,
             "ay_kume_ortanca": float(np.median(ak)) if ak else None,
             "fark_ort_ortalama_puan": float(np.mean(of) * 100) if of else None,
             "fark_ort_sd_puan": float(np.std(of) * 100) if of else None,
             "yanlis_aday_yukari": top("yanlis_aday_yukari") / g, "yanlis_aday_kacinma": top("yanlis_aday_kacinma") / g,
             "yanlis_aralik_yukari": top("yanlis_aralik_yukari") / g,
             "yanlis_aralik_kacinma": top("yanlis_aralik_kacinma") / g,
             "ters_hucre_yukari": top("ters_hucre_yukari") / g, "ters_hucre_kacinma": top("ters_hucre_kacinma") / g,
             "yakala": {str(d): {"aday": sum(j["yakala"][str(d)]["aday"] for j in J) / g,
                                 "aralik": sum(j["yakala"][str(d)]["aralik"] for j in J) / g} for d in e3_KAL_ETKI},
             "sure_sn": sum(j["sure_sn"] for j in J), "parcalar": aral}
        bek = "yukari" if h["yon"] == "yukari" else "kacinma"
        ters = "kacinma" if bek == "yukari" else "yukari"
        R["yanlis_aday_beklenen"] = R[f"yanlis_aday_{bek}"]; R["yanlis_aday_ters"] = R[f"yanlis_aday_{ters}"]
        R["kusurlu"] = bool(R["yanlis_aday_beklenen"] > e3_KAL_ESIK)
        R["ters_yon_uyari"] = bool(R["yanlis_aday_ters"] > e3_KAL_ESIK)
        out["hipotez"][kod] = R
    _jyaz(out, e3_KAL_DOSYA)
    return out


# ------------------------------------------------------------------ PL2: aynı şirket, olaysız gün, aynı hücre dönemi
def e3_pl2(satirlar: pd.DataFrame, yon: str, haric: pd.DataFrame, P: Dict[str, Any], uzak: int = e3_PL2_UZAK,
           tekrar: int = e3_TEKRAR, seed: int = e3_TOHUM_PL2, B: int = e3_B) -> Dict[str, Any]:
    """Her ölçülmüş olay için AYNI şirketin rastgele günü: şirketin bütün ham olay günlerinden en az `uzak` geçerli bar
    uzak (iki yönde), giriş günü olayla AYNI hücrede (2013-17 / 2018-22 / 2023-26), aynı ufuk, eşler aynı cetvel
    kuralıyla. t5_pl2 çekirdeği + hücre şartı. Dönüş: dağılım özeti + olay başına PL2 FARK ortalaması (gerçek FARK
    okunmaz; gerçek - PL2 kos'ta)."""
    import iz_ara2_t5 as T5
    P, K, i, e, j, hi, hj = C._hazirla_pl(satirlar, e3_ESIK, haric, e3_HARIC_GERI, 0, P)
    T, N = len(P["tarih"]), len(P["sem"])
    son = _son_satir(P)
    yakin = T5.t5_pl2_yakin(P["ngec"], hi, hj, "iki", uzak)
    gun = np.arange(T)
    hucre_g = C._hucre(pd.Series(P["tarih"][np.minimum(gun + 1, T - 1)]))
    olay_h = satirlar["hucre"].to_numpy()
    dl = e - i
    n = len(i)
    F = np.full((tekrar, n), np.nan)
    rng = np.random.default_rng(seed)
    gun_say = np.zeros(n, np.int64)
    sic = C.ia_sicrama_cs(P, C.IA_SICRAMA_MOD)
    for d in np.unique(dl):
        for hc in np.unique(olay_h[dl == d]):
            olay = np.nonzero((dl == d) & (olay_h == hc))[0]
            sinir = (gun + d <= son) & (gun + 1 < T) & (hucre_g == hc)
            if not sinir.any():
                continue
            uyg = K["ev"] & ~yakin & sinir[:, None]
            uyg[:-1] &= P["gec"][1:]
            uyg[-1] = False
            H = C._Havuz(P, K, gun[sinir], gun[sinir] + d, hi, hj, e3_HARIC_GERI, 0, sic)
            satir_idx = np.full(T, -1); satir_idx[gun[sinir]] = np.arange(sinir.sum())
            Rv = np.zeros((T, N), bool); Rv[gun[sinir]] = H.maske
            uyg &= Rv
            del Rv
            js_, ts_ = np.nonzero(uyg.T)
            cnt = np.bincount(js_, minlength=N); ofs = np.cumsum(cnt) - cnt
            jo = j[olay]; c = cnt[jo]
            gun_say[olay] = c
            for r in range(tekrar):
                u = rng.random(len(olay))
                sec = ofs[jo] + np.minimum((u * c).astype(np.int64), np.maximum(c - 1, 0))
                tt = ts_[np.where(c > 0, sec, 0)] if len(ts_) else np.zeros(len(olay), np.int64)
                p = satir_idx[tt]
                rr = H.R[p, jo]
                eo, en, du, _ = H.es(p, jo, rr, (3, 2, 1), C.IA_MIN_ES)
                f = rr - eo
                f[(c == 0) | (du == 0)] = np.nan
                F[r, olay] = f
            del H, uyg
    kid = C._kume_kimlik(satirlar["giris_gunu"], "ay")
    oz = C._pl_ozet(F, kid, yon, B, seed + 7)
    with np.errstate(invalid="ignore", divide="ignore"):
        say_ok = np.isfinite(F).sum(axis=0)
        pl2_olay = np.where(say_ok > 0, np.nansum(F, axis=0) / np.maximum(say_ok, 1), np.nan)
    return {"ad": "PL2", "uzaklik_gecerli_bar": uzak, "hucre_sarti": True, "tekrar": tekrar,
            "ort": float(np.nanmean(F)) if np.isfinite(F).any() else None,
            "pl2_tekrar_ort_sd": float(np.nanstd(np.nanmean(F, axis=1))) if np.isfinite(F).any() else None,
            "olay_pl2_yok": int((say_ok == 0).sum()), "aday_gun_ortanca": float(np.median(gun_say)) if n else None,
            "pay_ayni_sirket": oz["pay"], "yanlilik_ayni_sirket": oz["yanlilik"], "_pl2_olay": pl2_olay}


def e3_pl2_gercek(satirlar: pd.DataFrame, pl2_olay: np.ndarray, B: int = e3_B, seed: int = e3_TOHUM_PL2) -> Dict[str, Any]:
    kid = C._kume_kimlik(satirlar["giris_gunu"], "ay")
    dd = satirlar["fark"].to_numpy(float) - pl2_olay
    ok = np.isfinite(dd)
    if not ok.any():
        return {"gercek_eksi_pl2": None, "alt": None, "ust": None, "p": None, "olay_pl2_var": 0}
    b = C._boot_ort(dd[ok], kid[ok], B, seed + 9)
    return {"gercek_eksi_pl2": float(dd[ok].mean()), "alt": float(np.nanpercentile(b, 2.5)),
            "ust": float(np.nanpercentile(b, 97.5)), "p": C._p_iki(b), "olay_pl2_var": int(ok.sum()),
            "olay_pl2_yok": int((~ok).sum())}


# ------------------------------------------------------------------ KOMUT: plasebo (gerçek sonuçtan ÖNCE)
def e3_plasebo() -> Dict[str, Any]:
    e3_kapi(); _dosya_gunlugu(); _test_gecti()
    KAL = e3_kal_birlestir()
    P, K = _panel(); tab = _tablo()
    R: Dict[str, Any] = {"surum": e3_SURUM, "zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
                         "kalibrasyon_kusurlu": {k: v["kusurlu"] for k, v in KAL["hipotez"].items()}}
    satir: Dict[str, pd.DataFrame] = {}
    pl2v: Dict[str, np.ndarray] = {}
    for kod, h in e3_HIP.items():
        t0 = time.time()
        haric = e3_haric(kod, tab)
        s = e3_satir(e3_olay_listesi(kod, tab), haric, P)
        satir[kod] = s
        pl1 = C.ia_pl1(s, yon=h["yon"], esik=e3_ESIK, haric=haric, tekrar=e3_TEKRAR, seed=e3_TOHUM_PL1, B=e3_B, P=P)
        s_gizli = s.copy(); s_gizli["fark"] = np.nan; s_gizli["r"] = np.nan; s_gizli["es_ort"] = np.nan
        pl2 = e3_pl2(s_gizli, h["yon"], haric, P)
        pl2v[kod] = pl2.pop("_pl2_olay")
        R[kod] = {"n_satir": int(len(s)), "sayim": s.attrs.get("sayim", {}),
                  "kova_duzey": {k: int(v) for k, v in s["kova_duzey"].value_counts().items()},
                  "hucre_n": {k: int(v) for k, v in s["hucre"].value_counts().items()},
                  "pl1": {k: pl1.get(k) for k in ("pay", "pay_ters_yon", "yanlilik", "yanlilik_sd", "temiz", "tekrar",
                                                  "olay_basi_gecerli")},
                  "pl2_dagilim": pl2}
        _log.info("%s plasebo %.1f sn: n %d; PL1 pay %.3f yanlılık %.3f temiz %s; PL2 ort %s", kod, time.time() - t0,
                  len(s), pl1["pay"], pl1["yanlilik"], pl1["temiz"], pl2.get("ort"))
    _pk_yaz(satir, "satirlar.pkl")
    _pk_yaz(pl2v, "pl2_olay.pkl")
    _jyaz(R, os.path.join(e3_SCR, "plasebo.json"))
    return R


# ------------------------------------------------------------------ KARAR (U17)
def e3_karar(kod: str, ist: Dict[str, Any], pl1: Dict[str, Any], kal: Dict[str, Any], pl2: Dict[str, Any],
             pl2_ort: Optional[float], bh_gecti: Optional[bool]) -> Dict[str, Any]:
    h = e3_HIP[kod]; yukari = h["yon"] == "yukari"
    n = ist.get("n", 0) or 0
    alt, ust = ist.get("ci_alt"), ist.get("ci_ust")
    if not n or alt is None:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": ["olay yok"], "sartlar": {}}
    f = ist.get("fark_ort") or 0.0
    pl2_yari = bool(pl2_ort is not None and np.sign(pl2_ort) == np.sign(f) and f != 0 and abs(pl2_ort) > abs(f) / 2)
    sart = {"aralik_beklenen": bool((alt > 0) if yukari else (ust < 0)),
            "ters_hucre_yok": not ist.get("ters_hucre"),
            "plasebo_temiz": bool(pl1.get("temiz")),
            "ilk10_haric_isaret_ayni": ist.get("ilk10_haric_isaret") == (1 if yukari else -1),
            "sira_ayni_yon": bool(ist.get("sira_ort") is not None and ((ist["sira_ort"] > 0) if yukari
                                                                        else (ist["sira_ort"] < 0))),
            "kalibrasyon_beklenen_temiz": not kal.get("kusurlu", True),
            "kalibrasyon_ters_temiz": not kal.get("ters_yon_uyari", True),
            "pl2_gercek_eksi_pl2_anlamli": bool(pl2.get("alt") is not None and ((pl2["alt"] > 0) if yukari
                                                                                 else (pl2["ust"] < 0))),
            "pl2_yariyi_asmiyor": not pl2_yari,
            "bh_gecti_3p_bilgi": bh_gecti}
    anl_ters = (ust < 0) if yukari else (alt > 0)
    if n < e3_MIN_N:
        return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"n {n} < {e3_MIN_N}"], "sartlar": sart}
    if not sart["kalibrasyon_beklenen_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["kalibrasyon 60 beklenen yönde yanlış ADAY > %5"],
                "sartlar": sart}
    if not sart["plasebo_temiz"]:
        return {"karar": "ÖLÇÜLEMEDİ (CETVEL KUSURLU)", "neden": ["PL1 kusurlu"], "sartlar": sart}
    if sart["aralik_beklenen"]:
        dusen = [k for k in ("ters_hucre_yok", "ilk10_haric_isaret_ayni", "sira_ayni_yon",
                             "pl2_gercek_eksi_pl2_anlamli") if not sart[k]]
        if not sart["pl2_yariyi_asmiyor"]:
            dusen.append("PL2 farkı olay farkının yarısından büyük (şirket türü etkisi)")
        if dusen:
            return {"karar": "EMARE", "neden": [f"düşen şart: {x}" for x in dusen], "sartlar": sart,
                    "aday_sartlari_tam": False}
        return {"karar": "ADAY (BH 8 p ile ana modelce; geçmezse EMARE)", "neden": [], "sartlar": sart,
                "aday_sartlari_tam": True, "kullanilabilirlik_sorulur": True}
    if anl_ters:
        if not sart["kalibrasyon_ters_temiz"]:
            return {"karar": "ÖLÇÜLEMEDİ", "neden": ["aralık ters yönde anlamlı ama kalibrasyon ters yönde > %5"],
                    "sartlar": sart}
        return {"karar": "TERS", "neden": [], "sartlar": sart}
    uc = ust if yukari else -alt
    if uc < e3_ANLAMLI:
        return {"karar": "TUTMADI", "neden": [f"beklenen uç {uc:.4f} < {e3_ANLAMLI}"], "sartlar": sart}
    return {"karar": "ÖLÇÜLEMEDİ", "neden": [f"aralık geniş (beklenen uç {uc:.4f} >= {e3_ANLAMLI})"], "sartlar": sart}


def _alt_ist(s: pd.DataFrame, m: np.ndarray, yon: str) -> Dict[str, Any]:
    m = np.asarray(m, bool)
    if m.sum() < 10:
        return {"n": int(m.sum())}
    x = e3_ist(s[m].reset_index(drop=True), yon)
    return {k: x.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                  "ilk10_haric_isaret", "hucre_sayilari")}


def _ist_ozet(ist: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_pay",
                                    "ilk10_haric_ort", "ilk10_haric_isaret", "hucre_sayilari", "ters_hucre",
                                    "kume_sayisi")}


def _mutlak(s: pd.DataFrame) -> Dict[str, Any]:
    if len(s) == 0:
        return {}
    return {"olay_r_ort": float(s["r"].mean()), "olay_r_medyan": float(s["r"].median()),
            "es_r_ort": float(s["es_ort"].mean()), "es_r_medyan": float(s["es_ort"].median()),
            "olay_arti_pay": float((s["r"] > 0).mean()), "es_n_medyan": float(s["es_n"].median())}


def _olas_ozet(ot: Dict[str, Any]) -> Dict[str, Any]:
    return {k: ot.get(k) for k in ("n", "p100_olay", "p100_es", "kat100", "kat100_alt", "kat100_ust", "p50_olay",
                                   "p50_es", "kat50", "kat50_alt", "kat50_ust", "p50_son_olay", "p50_son_es",
                                   "kat50_son", "kat50_son_alt", "kat50_son_ust", "p100_son_olay", "p100_son_es")}


# ------------------------------------------------------------------ DURUM TESTİ (E3; iş tanımı 1)
def e3_durum(tab: Dict[str, Any], P: Dict[str, Any], kod: str = "E3", pencere: int = 250) -> Dict[str, Any]:
    """Satır = hisse-ay (her ayın ilk işlem günü, 2013-07 .. 2026-05); İŞARETLİ = son `pencere` takvim satırında
    (t dahil) o hipotezin ham olayı var; eşler = aynı gün aynı kovadaki İŞARETSİZ hisseler (cetvel; dışlama
    penceresi pencere-1 satır). 60 gün; ay kümeli B 20.000."""
    H = tab["ham"][kod]
    T, N = len(P["tarih"]), len(P["sem"])
    CS = B2._cs_matris(T, N, H["satir"].to_numpy(np.int64), H["j"].to_numpy(np.int64))
    tar = P["tarih"]
    ay = pd.Series(tar).dt.to_period("M")
    ilk = np.nonzero((ay != ay.shift(1)).to_numpy())[0]
    ilk = ilk[(tar[ilk] >= pd.Timestamp("2013-07-01")) & (tar[ilk] <= pd.Timestamp("2026-05-31"))]
    sat = []
    for i in ilk:
        a = max(i - pencere + 1, 0)
        isr = (CS[i + 1] - CS[a]) > 0
        for jx in np.nonzero(isr)[0]:
            sat.append((P["sem"][jx], tar[i]))
    D = pd.DataFrame(sat, columns=["sembol", "t"])
    s = e3_satir(D, H[["sembol", "t"]], P, haric_geri=pencere - 1)
    ist = e3_ist(s, e3_HIP[kod]["yon"])
    return {"isaretli_hisse_ay": int(len(D)), "olculen": int(len(s)), "sirket": int(s["sembol"].nunique()),
            **_ist_ozet(ist), "mutlak": _mutlak(s), "pencere_satir": pencere,
            "not": "aynı şirket ardışık aylarda tekrar eder (60 günlük pencereler örtüşür); BİLGİ"}


# ------------------------------------------------------------------ KOMUT: kos (gerçek ölçüm BİR KEZ)
def e3_kos(zorla: bool = False) -> Dict[str, Any]:
    e3_kapi(); _dosya_gunlugu()
    isaret = os.path.join(e3_SCR, "kos_yapildi.txt")
    if os.path.exists(isaret) and not zorla:
        raise E3Hata("gerçek ölçüm bir kez koşulur; kos zaten yapıldı (" + open(isaret).read().strip() + ")")
    for f in ("plasebo.json", "satirlar.pkl", "pl2_olay.pkl", "test.json", "olay_ozet.json"):
        if not os.path.exists(os.path.join(e3_SCR, f)):
            raise E3Hata(f"önce `plasebo` komutu ({f} yok)")
    KAL = e3_kal_birlestir()
    sha = e3_panel_sha()
    with open(isaret, "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S"))
    t0 = time.time()
    P, K = _panel(); tab = _tablo()
    satir = _pk_oku("satirlar.pkl"); pl2v = _pk_oku("pl2_olay.pkl")
    PLJ = json.load(open(os.path.join(e3_SCR, "plasebo.json"), encoding="utf-8"))
    OZ = json.load(open(os.path.join(e3_SCR, "olay_ozet.json"), encoding="utf-8"))
    TJ = json.load(open(os.path.join(e3_SCR, "test.json"), encoding="utf-8"))
    sonuc: Dict[str, Any] = {"surum": e3_SURUM, "cetvel": C.IA_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"),
                             "on_kayit": "IZ_ARA3_IS_TANIMI_2026-12-09.md (d49cc26); IZ_ARA3_TEMEL_KONTROL.md",
                             "panel_sha256": sha, "h": e3_H, "anlamli": e3_ANLAMLI, "esik_dv20": e3_ESIK, "B": e3_B,
                             "tohum": e3_TOHUM, "olay_ozet": {k: OZ.get(k) for k in ("sayim", "hipotez", "E1_ek",
                                                                                     "E2_ek", "E3_ek")},
                             "test_gecti": TJ.get("gecti"), "kalibrasyon60": KAL["hipotez"], "hipotez": []}
    ist_d: Dict[str, Dict[str, Any]] = {}
    for kod, h in e3_HIP.items():
        s = satir[kod]
        s = s.assign(hipotez=kod)
        for hh in e3_BILGI_H:   # r20 / r250 (bilgi sütunları; satır eşlemesi sembol + t)
            sb = e3_satir(e3_olay_listesi(kod, tab), e3_haric(kod, tab), P, h=hh, sira=False)
            mm = s[["sembol", "t"]].merge(sb[["sembol", "t", "r", "fark"]].rename(
                columns={"r": f"r{hh}", "fark": f"fark{hh}"}), on=["sembol", "t"], how="left")
            s[f"r{hh}"] = mm[f"r{hh}"].to_numpy(); s[f"fark{hh}"] = mm[f"fark{hh}"].to_numpy()
        satir[kod] = s
        cols = ["hipotez", "sembol", "t", "giris_gunu", "cikis_gunu", "hucre", "giris", "r", "es_ort", "es_n", "fark",
                "sira", "r20", "fark20", "r250", "fark250", "kova_duzey", "oyn_kova", "ay", "sicrama", "cik"]
        ek = [c for c in ("q_end", "q_val", "q_kaynak", "gelir", "onceki", "sekiz_ceyrek", "t_q_den_gec", "E", "E_onceki", "karar_10k", "skor",
                          "buyume", "A", "A_onceki", "accn", "q_accn") if c in s.columns]
        s[[c for c in cols if c in s.columns] + ek].rename(columns={"r": "r60", "es_ort": "es_ort60", "fark": "FARK"}).to_csv(
            os.path.join(e3_SCR, f"olay_{kod}.csv"), index=False)
        s.assign(karar_gunu=s["t"])[["hipotez", "sembol", "karar_gunu"]].to_csv(
            os.path.join(e3_SCR, f"kimlik_{kod}.csv"), index=False)
        ist_d[kod] = e3_ist(s, h["yon"])
        _log.info("%s n %d fark %.4f [%.4f; %.4f] p %.4f", kod, ist_d[kod]["n"], ist_d[kod]["fark_ort"],
                  ist_d[kod]["ci_alt"], ist_d[kod]["ci_ust"], ist_d[kod]["p"])
    bh3 = B2.b2_bh({k: v.get("p") for k, v in ist_d.items()})
    sonuc["bh_e1_e3_bilgi"] = bh3
    aile: Dict[str, Optional[float]] = {k: v.get("p") for k, v in ist_d.items()}
    yb = os.path.join(e3_DIZIN, "iz_ara3_sec_sonuc.json")
    if os.path.exists(yb):
        try:
            J = json.load(open(yb, encoding="utf-8"))
            for hh in J.get("hipotez", []):
                if hh.get("kod") in ("G1", "G2a", "G2b", "G2", "G3", "G4"):
                    aile[hh["kod"]] = hh.get("p")
        except Exception as e:  # B ajanı dosyası okunamazsa bilgi eksik kalır
            _log.warning("B ajanı json okunamadı: %s", e)
    sonuc["bh_devir3_mevcut_p"] = {"p": aile, "m": len(aile), "sonuc": B2.b2_bh(aile),
                                   "not": "8 birincil p'nin BH'si ana modelindir; B ajanı json'u yoksa yalnız E1 - E3"}
    for kod, h in e3_HIP.items():
        s = satir[kod]; ist = ist_d[kod]
        haric = e3_haric(kod, tab)
        pl1 = PLJ[kod]["pl1"]
        pl2d = PLJ[kod]["pl2_dagilim"]
        pl2 = {**pl2d, **e3_pl2_gercek(s, pl2v[kod])}
        kb = e3_karar(kod, ist, pl1, KAL["hipotez"][kod], pl2, pl2d.get("ort"), bh3[kod]["gecti"])
        mut = _mutlak(s)
        kul = None
        if h["yon"] == "yukari":
            try:
                port = T6.t6_portfoy(s, P, K, haric)
            except Exception as e:  # kovasında eşi olmayan olay -> portföy yazılamaz, nedeniyle
                port = {"hata": repr(e)[:300]}
            kul = {"olay_medyan>0": mut["olay_r_medyan"] > 0,
                   "olay_medyan>es_medyan": mut["olay_r_medyan"] > mut["es_r_medyan"],
                   "portfoy>p90": bool(port.get("sart_p90"))}
        else:
            port = {"not": "UYGULANMAZ (kaçınma hipotezi; kullanılabilirlik = KAT50 ve yarıda payı)"}
        karar = kb["karar"]
        if h["yon"] == "yukari" and kb.get("kullanilabilirlik_sorulur"):
            karar = karar + (" (KULLANILABİLİR)" if all(kul.values()) else " — OLASILIK ETKİSİ VAR, KULLANILABİLİR DEĞİL")
        ol = e3_olay_listesi(kod, tab).sort_values(["t", "sembol"], kind="mergesort").reset_index(drop=True)
        ot = C.ia_olasilik(ol[["sembol", "t"]], esik=e3_ESIK, ufuk=250, haric=haric, B=e3_B, seed=e3_TOHUM_OLAS, P=P)
        bilgi_ufuk = {}
        for hh in e3_BILGI_H:
            sb = e3_satir(e3_olay_listesi(kod, tab), haric, P, h=hh)
            bilgi_ufuk[str(hh)] = {**_ist_ozet(e3_ist(sb, h["yon"])), "mutlak": _mutlak(sb)}
        sB = e3_satir(e3_olay_listesi(kod, tab), haric, P, esik=C.IA_ESIK_B)
        bk = _ist_ozet(e3_ist(sB, h["yon"])) if len(sB) else {"n": 0}
        bilgi: Dict[str, Any] = {}
        if kod == "E1":
            bilgi["sekiz_ceyrek_zarar"] = _alt_ist(s, s["sekiz_ceyrek"].astype(bool).to_numpy(), "yukari")
            bilgi["turetilmis_q4"] = _alt_ist(s, (s["q_kaynak"] == "turetilmis").to_numpy(), "yukari")
            bilgi["dogrudan_ceyrek"] = _alt_ist(s, (s["q_kaynak"] == "dogrudan").to_numpy(), "yukari")
            # bilgi kolu (olay tablosu sonrası, getiri okunmadan eklendi): karar günü çeyreğin ilk bilgi gününe eşit
            # olanlar (gelir değeri başka kavramdan sonra gelen 120 olay medyan ~300 gün gecikmeli; HATA bölümü)
            if "t_q_den_gec" in s.columns:
                bilgi["zamaninda_t_eq_q_bilgi"] = _alt_ist(s, ~s["t_q_den_gec"].astype(bool).to_numpy(), "yukari")
            sn = e3_satir(e3_olay_listesi("E1N", tab), e3_haric("E1N", tab), P)
            bilgi["E1N_net_kar_tanimi"] = {**_ist_ozet(e3_ist(sn, "yukari")), "mutlak": _mutlak(sn)}
            C.ia_csv_yaz(sn, os.path.join(e3_SCR, "olay_E1N_bilgi.csv"))
        if kod == "E2":
            sd = e3_satir(e3_olay_listesi("E2D", tab), e3_haric("E2D", tab), P)
            bilgi["skor_le_2_kacinma"] = {**_ist_ozet(e3_ist(sd, "kacinma")), "mutlak": _mutlak(sd)}
            C.ia_csv_yaz(sd, os.path.join(e3_SCR, "olay_E2D_bilgi.csv"))
            bilgi["skor_dagilimi_panel"] = OZ.get("E2_ek", {}).get("skor_dagilimi")
            bilgi["skor_9"] = _alt_ist(s, (s["skor"] == 9).to_numpy(), "yukari")
            # bilgi kolu (olay tablosu sonrası, getiri okunmadan eklendi): t == 10-K karar günü olanlar (154 / 1.983
            # olayda girdilerden biri yalnız sonraki yılların karşılaştırmalı dosyasında; olay 6 aydan fazla geç)
            if "karar_10k" in s.columns:
                zm = (pd.to_datetime(s["t"]) == pd.to_datetime(s["karar_10k"])).to_numpy()
                bilgi["zamaninda_t_eq_10k"] = _alt_ist(s, zm, "yukari")
            bilgi["deger_bm_ust_ucte_bir"] = e3_bm_bilgi(tab, s, P)
        if kod == "E3":
            bilgi["buyume_ge_1"] = _alt_ist(s, (s["buyume"] >= e3_E3_BILGI).to_numpy(), "kacinma")
            bilgi["durum_testi"] = e3_durum(tab, P, "E3")
        k = {"kod": kod, "ad": h["ad"], "yon": h["yon"], "ufuk": e3_H, "n": ist["n"],
             "tekil_olay": OZ["hipotez"][kod]["olay"], "ham_olay": OZ["hipotez"][kod]["ham"],
             "sayim": PLJ[kod]["sayim"], "kova_duzey": PLJ[kod]["kova_duzey"],
             "hucre_sayilari": ist.get("hucre_sayilari"), "fark_ort": ist.get("fark_ort"),
             "fark_medyan": ist.get("fark_medyan"), "ci_alt": ist.get("ci_alt"), "ci_ust": ist.get("ci_ust"),
             "p": ist.get("p"), "kume_sayisi": ist.get("kume_sayisi"), "sira_ort": ist.get("sira_ort"),
             "ilk10_pay": ist.get("ilk10_pay"), "ilk10_haric_ort": ist.get("ilk10_haric_ort"),
             "ilk10_haric_isaret": ist.get("ilk10_haric_isaret"), "hucreler": ist.get("hucreler"),
             "ters_hucre": ist.get("ters_hucre"), "sicrama_olay": ist.get("sicrama_olay"),
             "sicrama_haric": ist.get("sicrama_haric"), "pl1": pl1, "pl2": pl2,
             "doz_rho": None, "doz": {"not": "UYGULANMAZ (iş tanımında doz yok)"},
             "kalibrasyon60": {x: KAL["hipotez"][kod].get(x) for x in ("n", "yanlis_aday_yukari", "yanlis_aday_kacinma",
                                                                       "yakala", "kusurlu", "ters_yon_uyari")},
             "bh_3p_bilgi": bh3[kod], "mutlak": mut, "olasilik": _olas_ozet(ot), "olasilik_tam": ot, "portfoy": port,
             "kullanilabilirlik": kul, "bilgi_ufuk": bilgi_ufuk, "B_kolu": bk, "bilgi": bilgi,
             "oneri_karar": karar, "oneri_neden": kb["neden"], "karar_sartlari": kb.get("sartlar")}
        sonuc["hipotez"].append(k)
        _log.info("%s karar %s (%s)", kod, karar, kb["neden"])
    sonuc["sure_sn"] = round(time.time() - t0, 1)
    _jyaz(sonuc, e3_SONUC)
    return sonuc


def e3_bm_bilgi(tab: Dict[str, Any], s: pd.DataFrame, P: Dict[str, Any]) -> Dict[str, Any]:
    """Defter / piyasa değeri üst üçte biri (her takvim yılında bütün F-skorlu şirket-yıllar içinde) ∩ skor >= 8.
    Piyasa değeri = 10-K kapağı pay sayısı x t günü DÜZELTMESİZ kapanış (Close x t'den sonraki bölünme oranları)."""
    Y = tab["fskor_tum"].copy()
    Bd = B2.b2_bolunme_oku()
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    Y["kapanis"] = B2._duzeltmesiz_kapanis(veri, Bd, Y[["sembol", "t"]].reset_index(drop=True))
    del veri
    Y["PD"] = Y["pay"].astype(float) * Y["kapanis"]
    Y["BM"] = np.where((Y["PD"] > 0) & (Y["SE"].astype(float) > 0), Y["SE"].astype(float) / Y["PD"], np.nan)
    Y["yil"] = pd.to_datetime(Y["t"]).dt.year
    Y["ust"] = Y.groupby("yil")["BM"].transform(lambda x: x >= x.quantile(2 / 3))
    ust = set(zip(Y.loc[Y["ust"] == True, "sembol"], pd.to_datetime(Y.loc[Y["ust"] == True, "t"])))  # noqa: E712
    m = np.array([(a, pd.Timestamp(b)) in ust for a, b in zip(s["sembol"], s["t"])])
    return {"bm_hesaplanan_sirket_yil": int(Y["BM"].notna().sum()), "kapanis_yok": int(Y["kapanis"].isna().sum()),
            "E2_ust_ucte_bir": _alt_ist(s, m, "yukari")}


# ------------------------------------------------------------------ KOMUT: dogrula (K11; bağımsız kod)
def e3_dogrula() -> Dict[str, Any]:
    if not os.path.exists(e3_SONUC):
        raise E3Hata("önce `kos`")
    Sj = json.load(open(e3_SONUC, encoding="utf-8"))
    rng = np.random.default_rng(77)
    with open(C.IA_FIYAT, "rb") as f:
        veri = pickle.load(f)["veri"]
    tab = _tablo()
    R: Dict[str, Any] = {}
    for h in Sj["hipotez"]:
        kod = h["kod"]
        d = pd.read_csv(os.path.join(e3_SCR, f"olay_{kod}.csv"), parse_dates=["t", "giris_gunu", "cikis_gunu"])
        yil = d["giris_gunu"].dt.year
        hucre = np.where(yil <= 2017, "2013-17", np.where(yil <= 2022, "2018-22", "2023-26"))
        hc = {}
        for ad in e3_HUCRE:
            m = hucre == ad
            yeni = float((d.loc[m, "r60"] - d.loc[m, "es_ort60"]).mean()) if m.sum() else None
            eski = (h["hucreler"] or {}).get(ad, {}).get("fark_ort")
            hc[ad] = {"n": int(m.sum()), "yeniden": yeni, "json": eski,
                      "esit": (yeni is None and eski is None) or (yeni is not None and eski is not None
                                                                   and abs(yeni - eski) < 1e-9)}
        rr = []
        for k in rng.choice(len(d), size=min(5, len(d)), replace=False):
            x = d.iloc[int(k)]
            df = veri[x["sembol"]]
            df = df[~df.index.duplicated(keep="last")]
            g = df.loc[x["giris_gunu"]]; c = df.loc[x["cikis_gunu"]]
            giris = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
            r = float(c["Adj Close"]) / giris - 1.0
            rr.append({"sembol": x["sembol"], "giris_gunu": str(x["giris_gunu"].date()), "r_ham": r,
                       "r_csv": float(x["r60"]), "esit": abs(r - float(x["r60"])) < 1e-9})
        haric = e3_haric(kod, tab)
        es_kont = []
        tam = d[d["kova_duzey"] == "OYNxMOMxLIK"]
        for k in rng.choice(len(tam), size=min(2, len(tam)), replace=False):
            x = tam.iloc[int(k)]
            ad = C.ia_es_adaylari(x["sembol"], x["t"], esik=e3_ESIK, haric=haric)
            rs = []
            for sm in ad["aday_k3"]:
                df = veri[sm]
                df = df[~df.index.duplicated(keep="last")]
                if x["giris_gunu"] not in df.index:
                    continue
                g = df.loc[x["giris_gunu"]]
                if not (float(g["Volume"]) > 0 and float(g["High"]) > float(g["Low"])):
                    continue
                gi = float(g["Open"]) * float(g["Adj Close"]) / float(g["Close"])
                ac = df["Adj Close"][(df.index >= x["t"]) & (df.index <= x["cikis_gunu"])].dropna()
                ac = ac[ac > 0]
                if not np.isfinite(gi) or len(ac) == 0:
                    continue
                if (np.log(ac / ac.shift(1)).dropna() > np.log(3.0)).any():
                    continue
                rs.append(float(ac.iloc[-1]) / gi - 1.0)
            es_kont.append({"sembol": x["sembol"], "t": str(x["t"].date()), "es_n_ham": len(rs),
                            "es_n_csv": int(x["es_n"]), "es_ort_ham": float(np.mean(rs)) if rs else None,
                            "es_ort_csv": float(x["es_ort60"]),
                            "esit": bool(rs) and len(rs) == int(x["es_n"]) and abs(np.mean(rs) - x["es_ort60"]) < 1e-9})
        R[kod] = {"hucre": hc, "r": rr, "es": es_kont, "ortalama_yeniden": float(d["FARK"].mean()),
                  "ortalama_json": h["fark_ort"], "medyan_yeniden": float(d["FARK"].median()),
                  "medyan_json": h["fark_medyan"], "n_yeniden": int(len(d)), "n_json": h["n"]}
    R["gecti"] = bool(all(all(v["esit"] for v in R[k]["hucre"].values()) and all(x["esit"] for x in R[k]["r"])
                          and all(x["esit"] for x in R[k]["es"])
                          and abs(R[k]["ortalama_yeniden"] - R[k]["ortalama_json"]) < 1e-9
                          and R[k]["n_yeniden"] == R[k]["n_json"] for k in e3_HIP))
    _jyaz(R, os.path.join(e3_SCR, "dogrula.json"))
    return R


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_e3(_once=_CK_ONCE_E3, _dosya="iz_ara3_temel.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_E3", {})
    atla = ("_CK_ONCE_E3", "_CK_KAYIT_E3", "_cakisma_kontrol_e3", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "gzip", "np", "pd", "json", "time", "pickle", "hashlib", "logging", "argparse", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "C", "B2", "T6", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_e3()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 3 A ajanı: E1 - E3 (TEMEL)")
    ap.add_argument("komut", choices=["cikar", "olay", "test", "kalibrasyon", "plasebo", "kos", "dogrula"])
    ap.add_argument("--kod", default=None, help="kalibrasyon için hipotez (E1 / E2 / E3)")
    ap.add_argument("--bas", type=int, default=0)
    ap.add_argument("--son", type=int, default=e3_TEKRAR)
    a = ap.parse_args(argv)
    try:
        if a.komut == "kalibrasyon":
            if not a.kod:
                raise E3Hata("kalibrasyon --kod E1 / E2 / E3 ister")
            R = e3_kalibrasyon_kod(a.kod, a.bas, a.son)
        else:
            f = {"cikar": e3_cikar, "olay": e3_olay, "test": e3_test, "plasebo": e3_plasebo, "kos": e3_kos,
                 "dogrula": e3_dogrula}[a.komut]
            R = f()
        print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:30000])
        if a.komut in ("test", "dogrula") and not R.get("gecti"):
            return 3
        return 0
    except (E3Hata, C.IAHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
