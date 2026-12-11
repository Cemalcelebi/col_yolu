# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 5 / KOL F2 — BATAN ŞİRKET KOLU: 'tepeden düşmüş hissede bilanço günü güçlü tepki' (A4_U1)
yaşayan evren yanlılığına dayanıyor mu?

Ön kayıt: IZ_ARA_EK13_A4_DENETIM_BATAN_ILERI2_ON_KAYIT_2026-12-08.md 'KOL F2' (değiştirilmez); tanımlar EK12 / EK8;
uygulama ayrıntıları IZ_ARA_A4_BATAN_KONTROL.md Y1 - Y17.

Önek `ab_`. iz_ara_cetvel, iz_ara_t2, iz_ara_8k, iz_ara_a4, iz_ara_veri ve FON_IZI (fi_k34_tiingo_eslem) DEĞİŞTİRİLMEDEN
içe aktarılır. Ham veri yalnız IA_SCR/batan/ altında (repoya girmez).

SIRA (değişmez): envanter -> sec -> secim -> tiingo -> olay -> test -> kos (bir kez).
Komutlar:  python iz_ara_a4_batan.py envanter | sec | secim | tiingo | olay | test | kos
Ağ: yalnız data.sec.gov/submissions (iz_ara_veri._iv_sec_getir; istemci adı col-yolu-arastirma/1.0) ve api.tiingo.com
(toplam en çok 400 sembol; anahtar koda yazılmaz, vekil ekler).
"""
from __future__ import annotations

_CK_ONCE_AB = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import gzip
import time
import pickle
import logging
import argparse
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ab_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
ab_REPO = os.path.abspath(os.path.join(ab_DIZIN, "..", ".."))
for _p in (ab_DIZIN, ab_REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_t2 as T2          # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_a4 as A4          # noqa: E402
import iz_ara_veri as IV        # noqa: E402

ab_SURUM = "iz_ara_a4_batan 1.0 (2026-12-08; Devir 5 kol F2)"
ab_SCR = os.path.join(C.IA_SCR, "batan")
ab_KONTROL = os.path.join(ab_DIZIN, "IZ_ARA_A4_BATAN_KONTROL.md")
ab_SONUC = os.path.join(ab_DIZIN, "iz_ara_a4_batan_sonuc.json")
ab_BILDIRIM = "/tmp/veri2/k34_bildirim.pkl"
ab_YAHOO = "/tmp/veri2/k34_yahoo.pkl"
ab_ESKI = "/tmp/iv/k34/k34_eski_kod.csv"
ab_ORNEK = "/tmp/iv/k34/k34_orneklem.csv"
ab_TICKERS = "/tmp/iv/secfs/company_tickers.json"
ab_TIINGO_LISTE = "/tmp/k55/supported_tickers.csv"
ab_BATAN_SON = pd.Timestamp("2026-05-29")
ab_TIINGO_TAVAN = 400
ab_TIINGO_HARCANAN = ("IVAC",)          # bağlantı sınaması (8 Aralık; yalnız meta isteği)
ab_SECIM_N = ab_TIINGO_TAVAN - len(ab_TIINGO_HARCANAN)
ab_SEED = 20261208
ab_H = 60
ab_ESIK = C.IA_ESIK_KUCUK              # 200 bin $
ab_BAS, ab_SON = pd.Timestamp("2013-01-01"), pd.Timestamp("2026-05-29")
ab_MIN_ES = 15
ab_FORMLAR = frozenset(["8-K", "8-K/A", "10-K", "10-Q", "25", "25-NSE", "15-12B", "15-12G", "15-15D", "NT 10-K", "NT 10-Q"])
ab_TIINGO_URL = "https://api.tiingo.com/tiingo/daily/{k}/prices"
ab_TIINGO_SUT = "date,open,high,low,close,volume,adjOpen,adjHigh,adjLow,adjClose,adjVolume"

_log = logging.getLogger("iz_ara_a4_batan")
if not _log.handlers:
    _hab = logging.StreamHandler(sys.stderr)
    _hab.setFormatter(logging.Formatter("%(asctime)s ab %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hab)
    _log.setLevel(logging.INFO)


class ABHata(RuntimeError):
    """Kol F2 hatası."""


def ab_kapi() -> None:
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ab_KONTROL)


def _scr(*ad: str) -> str:
    y = os.path.join(ab_SCR, *ad)
    os.makedirs(os.path.dirname(y), exist_ok=True)
    return y


def _jyaz(obj: Any, yol: str) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    g = yol + ".tmp"
    json.dump(C.ia_json_temiz(obj), open(g, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    os.replace(g, yol)


def _joku(yol: str) -> Any:
    return json.load(open(yol, encoding="utf-8"))


# ------------------------------------------------------------------ ENVANTER (Y1, Y2, Y13; getiri yok)
def _panel_cik() -> Tuple[set, List[str]]:
    meta = _joku(os.path.join(C.IA_SCR, "cetvel", "panel_meta.json"))
    sem = list(meta["sem"])
    es, yok, _ = IV.iv_cik_esle(sem)
    return {str(v) for v in es.values()}, sem


def ab_envanter_komut() -> Dict[str, Any]:
    ab_kapi()
    import FON_IZI as F
    B = pd.read_pickle(ab_BILDIRIM)
    B["cik"] = B["cik"].astype(str)
    pcik, psem = _panel_cik()
    ol = F.fi_k34_olaylar(B)
    E = pd.read_csv(ab_ESKI, dtype=str)
    TL = pd.read_csv(ab_TIINGO_LISTE)
    es = F.fi_k34_tiingo_eslem(E, TL, ol)
    Ti = TL[TL["assetType"].astype(str).str.lower() == "stock"].copy()
    Ti["ticker"] = Ti["ticker"].astype(str).str.upper()
    Ti = Ti.drop_duplicates("ticker").set_index("ticker")
    es["t_bas"] = pd.to_datetime(es["tiingo"].map(Ti["startDate"]), errors="coerce")
    es["t_son"] = pd.to_datetime(es["tiingo"].map(Ti["endDate"]), errors="coerce")
    es["t_borsa"] = es["tiingo"].map(Ti["exchange"])
    kodsuz = sorted(set(B.loc[B["kod"].isna(), "cik"]))
    kod_panelde = sorted(set(B.loc[B["kod"].notna(), "cik"]) & pcik)
    es["panelde_cik"] = es["cik"].isin(pcik)
    es["panel_sembol_cakisma"] = es["tiingo"].isin(psem)
    es["uygun"] = es["tiingo"].notna() & ~es["panelde_cik"] & ~es["panel_sembol_cakisma"] & (es["t_son"] < ab_BATAN_SON)
    E2 = E.merge(es[["cik", "tiingo", "t_bas", "t_son", "t_borsa", "panelde_cik", "panel_sembol_cakisma", "uygun"]],
                 on="cik", how="left")
    E2["sembollu"] = E2["kod"].notna()
    E2.to_csv(_scr("aday.csv"), index=False)
    Y = pd.read_pickle(ab_YAHOO)
    yerken = sorted(s for s, d in Y.items() if len(d) and d.index.max() < ab_BATAN_SON)
    yerken_panelde = [s for s in yerken if s in psem]
    # dış tahmin (bilgi): Tiingo listesinde ABD büyük borsalarındaki 'Stock' kodlarından bitişi 2013-01-01 .. 2026-05-28
    bor = {"NYSE", "NASDAQ", "AMEX", "NYSE MKT", "BATS", "NYSE ARCA", "NYSE NAT"}
    Tx = TL[(TL["assetType"].astype(str).str.lower() == "stock") & TL["exchange"].isin(bor)].copy()
    Tx["endDate"] = pd.to_datetime(Tx["endDate"], errors="coerce")
    Tx = Tx[(Tx["endDate"] >= "2013-01-01") & (Tx["endDate"] < ab_BATAN_SON) & ~Tx["ticker"].astype(str).str.upper().isin(psem)]
    tx_yil = Tx["endDate"].dt.year.value_counts().sort_index()
    oz = {
        "surum": ab_SURUM,
        "k34_bildirim_cik": int(B["cik"].nunique()),
        "kodsuz_cik": len(kodsuz),
        "kodlu_cik_panelde": len(kod_panelde),
        "kodsuz_cik_panelde": int(len(set(kodsuz) & pcik)),
        "kapak_bakilan_kodsuz_cik (K34 nakit tükenmesi olay kümesi)": int(len(E)),
        "kapak_bakilmayan_kodsuz_cik": int(len(set(kodsuz) - set(E["cik"]))),
        "kapakta_kodu_olan": int(E["kod"].notna().sum()),
        "kapakta_kodu_olmayan (işlem görmemiş)": int(E["kod"].isna().sum()),
        "tiingo_gecerli_eslesme": int(es["tiingo"].notna().sum()),
        "tiingo_bitis_2026_05_29_once": int((es["tiingo"].notna() & (es["t_son"] < ab_BATAN_SON)).sum()),
        "tiingo_panel_cik_cakisma": int((es["tiingo"].notna() & es["panelde_cik"]).sum()),
        "tiingo_panel_sembol_cakisma": int((es["tiingo"].notna() & es["panel_sembol_cakisma"]).sum()),
        "uygun_batan (Y2)": int(es["uygun"].sum()),
        "uygun_bitis_yil": {int(k): int(v) for k, v in es.loc[es["uygun"], "t_son"].dt.year.value_counts().sort_index().items()},
        "uygun_borsa": {str(k): int(v) for k, v in es.loc[es["uygun"], "t_borsa"].value_counts().items()},
        "uygun_Q_kodu": int(es.loc[es["uygun"], "tiingo"].astype(str).str.endswith("Q").sum()),
        "k34_orneklem_uygun_icinde": int(pd.read_csv(ab_ORNEK, dtype=str)["cik"].isin(es.loc[es["uygun"], "cik"]).sum()),
        "k34_yahoo_sembol": len(Y),
        "k34_yahoo_seri_2026_05_29_once_biten": yerken,
        "k34_yahoo_erken_biten_panelde": yerken_panelde,
        "k34_yahoo_erken_biten_not": "hepsi varant (W): hisse değil, kümeye girmez (Y1)",
        "dis_tahmin_tiingo_buyuk_borsa_bitis_2013_2026_05": int(len(Tx)),
        "dis_tahmin_bitis_yili": {int(k): int(v) for k, v in tx_yil.items()},
        "dis_tahmin_not": "Tiingo listesinde NYSE / NASDAQ / AMEX / BATS / ARCA 'Stock' kodları, bitişi 2013-01-01 .. 2026-05-28, "
                          "yaşayan panel sembolü değil; kod değişikliği ve tercihli pay da içerir: yalnız büyüklük fikri",
    }
    _jyaz(oz, _scr("envanter.json"))
    pd.Series(kodsuz, name="cik").to_csv(_scr("kodsuz_cik.csv"), index=False)
    return oz


# ------------------------------------------------------------------ SEC (Y5)
def _sec_yol(ad: str) -> str:
    return _scr("sec_ham", ad + ".gz")


def _sec_oku(ad: str) -> Optional[dict]:
    y = _sec_yol(ad)
    if not os.path.exists(y):
        return None
    with gzip.open(y, "rb") as f:
        return json.loads(f.read())


def _sec_yaz(ad: str, icerik: bytes) -> dict:
    js = json.loads(icerik)
    y = _sec_yol(ad); g = y + ".tmp"
    with gzip.open(g, "wb") as f:
        f.write(icerik)
    os.replace(g, y)
    return js


def _sec_cik(cik: int, oturum) -> int:
    ana = f"CIK{int(cik):010d}.json"
    js = _sec_oku(ana); yeni = 0
    if js is None:
        js = _sec_yaz(ana, IV._iv_sec_getir(ana, oturum)); yeni += 1
    for f in js.get("filings", {}).get("files", []):
        if _sec_oku(f["name"]) is None:
            _sec_yaz(f["name"], IV._iv_sec_getir(f["name"], oturum)); yeni += 1
    return yeni


def ab_sec_komut() -> Dict[str, Any]:
    ab_kapi()
    import requests
    from concurrent.futures import ThreadPoolExecutor, as_completed
    cikler = [int(x) for x in pd.read_csv(_scr("kodsuz_cik.csv"), dtype=str)["cik"]]
    ot = requests.Session(); hata: Dict[str, str] = {}; yeni = 0; t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        isler = {ex.submit(_sec_cik, c, ot): c for c in cikler}
        for n, f in enumerate(as_completed(isler), 1):
            c = isler[f]
            try:
                yeni += f.result()
            except FileNotFoundError as e:
                hata[str(c)] = f"404 {e}"
            except Exception as e:
                hata[str(c)] = repr(e)[:200]
            if n % 250 == 0:
                _log.info("sec %d / %d; yeni istek %d; hata %d; %.0f sn", n, len(cikler), yeni, len(hata), time.time() - t0)
    # ayrıştırma
    par = []; bilgi = {}
    for c in cikler:
        ana = _sec_oku(f"CIK{c:010d}.json")
        if ana is None:
            continue
        bl = [IV._iv_blok(ana["filings"]["recent"])]
        eks = 0
        for f in ana["filings"].get("files", []):
            e = _sec_oku(f["name"])
            if e is None:
                eks += 1; continue
            bl.append(IV._iv_blok(e))
        df = pd.concat(bl, ignore_index=True).drop_duplicates("accessionNumber")
        bilgi[c] = {"ad": ana.get("name"), "bildirim": int(len(df)), "eksik_ek": eks,
                    "tickers": ana.get("tickers"), "son_bildirim": df["filingDate"].max() if len(df) else None}
        df = df[df["form"].isin(ab_FORMLAR) & (df["filingDate"] >= IV.IV_SEC_BAS)].copy()
        df["cik"] = c
        par.append(df)
    S = pd.concat(par, ignore_index=True)
    k = pd.to_datetime(S["acceptanceDateTime"].replace("", np.nan), utc=True, errors="coerce")
    S["kabul_ny"] = k.dt.tz_convert(IV.IV_NY)
    S["filingDate"] = pd.to_datetime(S["filingDate"], errors="coerce")
    S = S.rename(columns={"accessionNumber": "accession"})
    S["items"] = S["items"].fillna("").astype(str)
    S["karar_gunu"] = pd.NaT
    m = S["kabul_ny"].notna()
    S.loc[m, "karar_gunu"] = IV.iv_karar_gunu(S.loc[m, "kabul_ny"]).to_numpy()
    S["karar_gunu"] = pd.to_datetime(S["karar_gunu"])
    S = S[["cik", "form", "filingDate", "kabul_ny", "items", "accession", "karar_gunu"]]
    S.to_parquet(_scr("sec_bildirim.parquet"), index=False)
    e8 = S[S["form"] == "8-K"]
    oz = {"cik": len(cikler), "indirilen": len(bilgi), "hata": hata, "yeni_istek": yeni,
          "satir": int(len(S)), "form": {k: int(v) for k, v in S["form"].value_counts().items()},
          "8k_olan_cik": int(e8["cik"].nunique()),
          "8k_kabul_saatli_cik": int(e8.loc[e8["kabul_ny"].notna(), "cik"].nunique()),
          "202_olan_cik": int(e8.loc[e8["items"].map(lambda x: "2.02" in K8.k8_madde(x)), "cik"].nunique()),
          "eksik_ek_cik": int(sum(1 for v in bilgi.values() if v["eksik_ek"])),
          "bugun_ticker_dolu": int(sum(1 for v in bilgi.values() if v["tickers"]))}
    pickle.dump(bilgi, open(_scr("sec_bilgi.pkl"), "wb"))
    _jyaz(oz, _scr("sec_ozet.json"))
    return oz


# ------------------------------------------------------------------ SEÇİM (Y3)
def ab_secim_komut() -> Dict[str, Any]:
    ab_kapi()
    if os.path.exists(_scr("secim.csv")):
        raise ABHata("seçim bir kez yapılır (secim.csv var)")
    A = pd.read_csv(_scr("aday.csv"), dtype={"cik": str})
    U = A[A["uygun"].fillna(False).astype(bool)].sort_values("cik").reset_index(drop=True)
    rng = np.random.default_rng(ab_SEED)
    n = min(ab_SECIM_N, len(U))
    sec = U.iloc[np.sort(rng.choice(len(U), size=n, replace=False))].copy()
    sec.to_csv(_scr("secim.csv"), index=False)
    oz = {"uygun": int(len(U)), "secilen": int(n), "tohum": ab_SEED, "agirlik_bilgi": float(len(U) / max(n, 1)),
          "tiingo_harcanan_sinama": list(ab_TIINGO_HARCANAN),
          "harcanan_secimde": [k for k in ab_TIINGO_HARCANAN if k in set(sec["tiingo"])],
          "toplam_tiingo_sembol_tavani": int(n + len([k for k in ab_TIINGO_HARCANAN if k not in set(sec["tiingo"])]))}
    if oz["toplam_tiingo_sembol_tavani"] > ab_TIINGO_TAVAN:
        raise ABHata("Tiingo tavanı aşılıyor")
    _jyaz(oz, _scr("secim.json"))
    return oz


# ------------------------------------------------------------------ TİİNGO (Y4)
def ab_tiingo_komut() -> Dict[str, Any]:
    ab_kapi()
    import requests
    sec = pd.read_csv(_scr("secim.csv"), dtype={"cik": str})
    kodlar = list(sec["tiingo"])
    harcanan = set(ab_TIINGO_HARCANAN)
    if len(set(kodlar) | harcanan) > ab_TIINGO_TAVAN:
        raise ABHata("Tiingo tavanı")
    gk = _scr("tiingo_istek.json")
    G = _joku(gk) if os.path.exists(gk) else {"istenen": sorted(harcanan), "durum": {}}
    s = requests.Session()
    for n, k in enumerate(kodlar, 1):
        y = _scr("tiingo", f"{k}.csv")
        if os.path.exists(y):
            continue
        if str(G["durum"].get(k, "")).startswith("HTTP"):
            continue  # kesin yanıt alınmış (ör. fiyat yok): yeniden istenmez
        if k not in G["istenen"]:
            if len(set(G["istenen"]) | {k}) > ab_TIINGO_TAVAN:
                raise ABHata("Tiingo tavanı (istek defteri)")
            G["istenen"].append(k)
            _jyaz(G, gk)
        for deneme in range(30):
            try:
                x = s.get(ab_TIINGO_URL.format(k=k), params={"startDate": "2012-01-01", "endDate": "2026-08-31",
                                                             "format": "csv", "columns": ab_TIINGO_SUT}, timeout=90)
            except Exception as e:
                _log.warning("Tiingo %s: %s", k, repr(e)[:120]); time.sleep(20); continue
            if x.status_code == 200 and x.text.startswith("date"):
                g = y + ".tmp"; open(g, "w").write(x.text); os.replace(g, y); G["durum"][k] = "indi"; break
            if x.status_code == 429 or "limit" in x.text.lower()[:300]:
                _log.warning("Tiingo %s: sınır (%s) %s; 10 dk bekleniyor", k, x.status_code, x.text[:160].replace("\n", " "))
                G["durum"][k] = f"sinir {x.status_code}"; _jyaz(G, gk)
                time.sleep(600); continue
            G["durum"][k] = f"HTTP {x.status_code} {x.text[:80]}"
            _log.warning("Tiingo %s: HTTP %s %s", k, x.status_code, x.text[:160].replace("\n", " "))
            if x.status_code in (403, 407):
                raise ABHata(f"Tiingo engel: HTTP {x.status_code} (dolanılmaz)")
            break
        _jyaz(G, gk)
        if n % 25 == 0:
            _log.info("Tiingo %d / %d", n, len(kodlar))
    oz = {"istenen_sembol": len(G["istenen"]), "indi": int(sum(1 for k in kodlar if os.path.exists(_scr("tiingo", f"{k}.csv")))),
          "durum_ozet": pd.Series(list(G["durum"].values())).str.split().str[0].value_counts().to_dict() if G["durum"] else {}}
    _jyaz(oz, _scr("tiingo_ozet.json"))
    return oz


def ab_tiingo_oku(k: str) -> Optional[pd.DataFrame]:
    y = _scr("tiingo", f"{k}.csv")
    if not os.path.exists(y):
        return None
    d = pd.read_csv(y, parse_dates=["date"])
    if len(d) == 0:
        return None
    ix = pd.DatetimeIndex(d["date"])
    if ix.tz is not None:
        ix = ix.tz_convert("America/New_York").tz_localize(None)
    d.index = ix.normalize()
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return pd.DataFrame({"Open": d["open"], "High": d["high"], "Low": d["low"], "Close": d["close"],
                         "Adj Close": d["adjClose"], "Volume": d["volume"]}, index=d.index)


# ------------------------------------------------------------------ BATAN PANELİ VE T ÖLÇÜLERİ (Y4, Y6, Y7, Y9)
def ab_veri_kur(takvim: pd.DatetimeIndex, semboller: List[str]) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    V: Dict[str, pd.DataFrame] = {}; say = {"fiyat_yok": [], "takvim_disi_gun": 0, "bos": []}
    for k in semboller:
        d = ab_tiingo_oku(k)
        if d is None:
            say["fiyat_yok"].append(k); continue
        ic = d.index.isin(takvim)
        say["takvim_disi_gun"] += int((~ic).sum())
        d = d[ic & (d.index <= C.IA_KESIK)]
        if len(d) == 0:
            say["bos"].append(k); continue
        V[k] = d
    return V, say


def ab_panel(V: Dict[str, pd.DataFrame], takvim: pd.DatetimeIndex) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    """Yaşayan takvime hizalı batan paneli + ham matrisler (H, L, Cr, V, O, A)."""
    Vr = {k: d.reindex(takvim) for k, d in V.items()}
    Pb = C.ia_panel_kur(Vr, ad="ABD_BATAN", kesik=C.IA_KESIK)
    if len(Pb["tarih"]) != len(takvim) or not (Pb["tarih"] == takvim).all():
        raise ABHata("batan paneli takvimi yaşayan takvimle aynı değil")
    T, N = len(takvim), len(Pb["sem"])
    Hm = {k: np.full((T, N), np.nan) for k in ("H", "L", "Cr", "V", "O", "A")}
    for j, s in enumerate(Pb["sem"]):
        d = Vr[s]
        Hm["H"][:, j] = d["High"].to_numpy(float); Hm["L"][:, j] = d["Low"].to_numpy(float)
        Hm["Cr"][:, j] = d["Close"].to_numpy(float); Hm["V"][:, j] = d["Volume"].to_numpy(float)
        Hm["O"][:, j] = d["Open"].to_numpy(float); Hm["A"][:, j] = d["Adj Close"].to_numpy(float)
    return Pb, Hm


def ab_olcu(Pb, Hm, med_yasayan: np.ndarray) -> Dict[str, np.ndarray]:
    """Y6: TG yaşayan ortancayla; HK / ÜY / DÜŞMÜŞ k8_olcu_hesapla formülüyle (batan evreni ortancası kullanılmaz)."""
    Kb = C.ia_kova(Pb, ab_ESIK)
    O = K8.k8_olcu_hesapla(Pb, Hm, Kb["ev"])
    ACf, gec = Pb["ACf"], Pb["gec"]
    with np.errstate(invalid="ignore", divide="ignore"):
        r1 = np.full_like(ACf, np.nan); r1[1:] = ACf[1:] / ACf[:-1] - 1.0
    r1[~gec] = np.nan
    O["TG"] = r1 - med_yasayan[:, None]
    O["med"] = med_yasayan
    return O


def ab_oyn_dilim(P, K1, Pb, evb: np.ndarray) -> np.ndarray:
    """Y9: batan hissenin OYN dilimi yaşayan U1 evrenine eklenmiş gibi."""
    T = len(P["tarih"]); Nb = evb.shape[1]
    q = np.full((T, Nb), -1, np.int8)
    for i in range(T):
        if not evb[i].any():
            continue
        lv = np.sort(P["oyn60"][i, K1["ev"][i]])
        n = len(lv)
        if n == 0:
            continue
        jb = np.nonzero(evb[i])[0]
        rk = np.searchsorted(lv, Pb["oyn60"][i, jb], side="right")
        q[i, jb] = np.minimum(np.floor(rk * 5 / (n + 1)).astype(int), 4)
    return q


def ab_yasayan() -> Dict[str, Any]:
    Y = A4.a4_yukle()
    return Y


def ab_hazirla(Y: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Yaşayan panel + batan paneli + batan SEC + batan olay tabloları (getiri yok)."""
    Y = Y or ab_yasayan()
    P, K1, O = Y["P"], Y["K1"], Y["O"]
    sec = pd.read_csv(_scr("secim.csv"), dtype={"cik": str})
    V, vs = ab_veri_kur(P["tarih"], list(sec["tiingo"]))
    Pb, Hm = ab_panel(V, P["tarih"])
    Ob = ab_olcu(Pb, Hm, O["med"])
    Kb = C.ia_kova(Pb, ab_ESIK)
    k1b = ab_oyn_dilim(P, K1, Pb, Kb["ev"])
    S = pd.read_parquet(_scr("sec_bildirim.parquet"))
    c2s = dict(zip(sec["cik"].astype(str), sec["tiingo"]))
    S["cik"] = S["cik"].astype(str)
    S = S[S["cik"].isin(c2s)].copy()
    S["sembol"] = S["cik"].map(c2s)
    S["cik"] = S["cik"].astype("int64")
    ham, tek, say = K8.k8_olay_kur(S, Pb["tarih"], Pb["j"], Ob)
    return {"Y": Y, "P": P, "K1": K1, "O": O, "sec": sec, "V": V, "vs": vs, "Pb": Pb, "Hm": Hm, "Ob": Ob, "Kb": Kb,
            "k1b": k1b, "S": S, "ham": ham, "tek": tek, "say": say}


def ab_son_satir(Hm) -> np.ndarray:
    """Her batan sembolün son sonlu (ham) Adj Close satırı."""
    A = np.isfinite(Hm["A"]) & (Hm["A"] > 0)
    T = A.shape[0]
    son = np.where(A.any(0), T - 1 - np.argmax(A[::-1], axis=0), -1)
    return son


def ab_olay_satirlar(H: Dict[str, Any]) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Batan A4 tekil olayları -> dönem / evren / giriş süzgeci (getiri yok)."""
    Pb, Kb = H["Pb"], H["Kb"]
    D = H["tek"]["A4"].copy()
    T = len(Pb["tarih"])
    say = {"tekil_a4": int(len(D)), "ham_a4": int(len(H["ham"]["A4"]))}
    i = D["satir"].to_numpy(np.int64); j = D["sembol"].map(Pb["j"]).to_numpy(np.int64)
    g = pd.Series(K8.k8_giris_gunu(Pb, i))
    dm = ((g >= ab_BAS) & (g <= ab_SON)).to_numpy()
    say["donem_disi"] = int((~dm).sum())
    son = A4._son_satir(Pb, C.IA_KESIK)
    ii = np.minimum(i, T - 2)
    ev = Kb["ev"][ii, j]
    gg = Pb["gec"][ii + 1, j]
    ks = (i + ab_H) <= son
    tut = dm.copy()
    for ad, m in (("evren_disi", ~ev), ("giris_gecersiz", ~gg), ("kesik_asan", ~ks)):
        say[ad] = int((tut & m).sum()); tut &= ~m
    X = D[tut].copy().reset_index(drop=True)
    X["_i"] = i[tut]; X["_j"] = j[tut]
    X["giris_gunu"] = Pb["tarih"][X["_i"].to_numpy() + 1]
    X["hucre"] = C._hucre(X["giris_gunu"])
    X["oyn_q"] = H["k1b"][X["_i"].to_numpy(), X["_j"].to_numpy()]
    X["dv20"] = Pb["dv20"][X["_i"].to_numpy(), X["_j"].to_numpy()]
    say["donemde_evrende_gecerli_giris"] = int(len(X))
    return X, say


def ab_olay_komut() -> Dict[str, Any]:
    ab_kapi()
    H = ab_hazirla()
    X, say = ab_olay_satirlar(H)
    Pb = H["Pb"]
    son = ab_son_satir(H["Hm"])
    sec = H["sec"]
    sb = pd.DataFrame({"sembol": Pb["sem"], "seri_ilk": [Pb["tarih"][max(0, int(np.argmax(np.isfinite(H["Hm"]["A"][:, j]))))]
                                                          for j in range(len(Pb["sem"]))],
                       "seri_son": [Pb["tarih"][s] if s >= 0 else pd.NaT for s in son]})
    sb.to_csv(_scr("seri_sinir.csv"), index=False)
    gec_son = sb["seri_son"] < ab_BATAN_SON
    # kapsama sayımları (Y13)
    env = _joku(_scr("envanter.json")); so = _joku(_scr("sec_ozet.json"))
    S = H["S"]
    e8 = S[(S["form"] == "8-K") & S["kabul_ny"].notna()]
    fiyatli = set(Pb["sem"])
    fiyat_ve_8k = fiyatli & set(e8["sembol"])
    fiyat_ve_8k_batan = fiyat_ve_8k & set(sb.loc[gec_son, "sembol"])
    payda1 = env["kodsuz_cik"] - env["kapakta_kodu_olmayan (işlem görmemiş)"]
    kap = {"kapsanan_sirket (OHLCV + 8-K, seri 2026-05-29 öncesi biter)": len(fiyat_ve_8k_batan),
           "birincil_payda (kodsuz CIK - işlem görmediği bilinen)": payda1,
           "birincil_kapsama": len(fiyat_ve_8k_batan) / payda1,
           "ikincil_payda_uygun_batan_Y2": env["uygun_batan (Y2)"],
           "ikincil_kapsama_uygun": len(fiyat_ve_8k_batan) / env["uygun_batan (Y2)"],
           "ikincil_payda_eski_kodu_bilinen": env["kapakta_kodu_olan"],
           "ikincil_kapsama_eski_kodlu": len(fiyat_ve_8k_batan) / env["kapakta_kodu_olan"],
           "secilen": int(len(sec)), "fiyat_inen": len(fiyatli), "fiyat_yok": H["vs"]["fiyat_yok"],
           "fiyat_bos_takvimde": H["vs"]["bos"], "takvim_disi_gun_atilan": H["vs"]["takvim_disi_gun"],
           "seri_2026_05_29_veya_sonra_biten (küme dışı)": sorted(set(sb.loc[~gec_son, "sembol"])),
           "fiyatli_8k_kabul_saatli": len(fiyat_ve_8k),
           "2013_2020_batanlari": "eldeki kaynakların hiçbirinde yok (k34_bildirim 2021 sonrası XBRL bildirimleri)"}
    X = X[X["sembol"].isin(sb.loc[gec_son, "sembol"])].reset_index(drop=True)
    kimlik = X[["sembol", "t"]].assign(tanim="A4_U1_BATAN")[["tanim", "sembol", "t"]].rename(columns={"t": "T"})
    kimlik["T"] = pd.to_datetime(kimlik["T"]).dt.date.astype(str)
    kimlik.to_csv(_scr("olay_kimlik.csv"), index=False)
    # K10: rastgele 3 batan A4 olayı ham JSON'la
    rng = np.random.default_rng(104)
    k10 = []
    for x in rng.choice(len(X), size=min(3, len(X)), replace=False) if len(X) else []:
        r = X.iloc[int(x)]
        hm = _ham_bul(int(r["cik"]), str(r["accession"]))
        esit = None
        if hm is not None:
            kab = pd.Timestamp(hm["acceptanceDateTime"]).tz_convert("America/New_York")
            esit = bool(hm["form"] == "8-K" and str(kab) == str(r["kabul"]) and (hm["items"] or "") == (r["items"] or ""))
        k10.append({"sembol": r["sembol"], "t": str(pd.Timestamp(r["t"]).date()), "items": r["items"], "kabul": r["kabul"],
                    "esit": esit})
    oz = {"surum": ab_SURUM, "sayim_8k": {k: H["say"][k] for k in ("satir_8k", "kabul_saati_yok", "karar_gunu_bos",
                                                                    "takvimde_degil", "olay_adayi_bildirim")},
          "A3_ham": int(len(H["ham"]["A3"])), "A4": say, "batan_olay": int(len(X)),
          "batan_sirket": int(X["sembol"].nunique()),
          "hucre": X["hucre"].value_counts().to_dict(), "kapsama": kap, "k10": k10,
          "yasayan_A4_U1_n": 2998, "oran_yasayana": len(X) / 2998}
    X.to_pickle(_scr("olay.pkl"))
    _jyaz(oz, _scr("olay_ozet.json"))
    return oz


def _ham_bul(cik: int, acc: str) -> Optional[Dict[str, Any]]:
    ana = _sec_oku(f"CIK{cik:010d}.json")
    if ana is None:
        return None
    bl = [ana["filings"]["recent"]] + [_sec_oku(f["name"]) or {} for f in ana["filings"].get("files", [])]
    for b in bl:
        a = b.get("accessionNumber", [])
        if acc in a:
            k = a.index(acc)
            return {"form": b["form"][k], "acceptanceDateTime": b["acceptanceDateTime"][k], "items": b["items"][k]}
    return None


# ------------------------------------------------------------------ r60 (Y8) — saf matris işlevi
def ab_pencere(Pb, Hm, kesik=C.IA_KESIK) -> Dict[str, np.ndarray]:
    """R_i (son fiyat; ACf ileri dolu), R_ii (seri T+60'tan önce bittiyse -1), val (a4_pencere aynen), bitti."""
    R, val = A4.a4_pencere(Pb, ab_H, kesik)
    son = ab_son_satir(Hm)
    T = R.shape[0]
    d = np.arange(T)[:, None]
    bitti = son[None, :] < d + ab_H
    Rii = np.where(bitti & np.isfinite(R), -1.0, R)
    return {"R_i": R, "R_ii": Rii, "val": val, "bitti": bitti}


# ------------------------------------------------------------------ TEST (Y15, Y16)
def _sentetik() -> Dict[str, Any]:
    tak = pd.bdate_range("2020-01-01", periods=400)
    base = 10 * np.exp(np.cumsum(np.full(400, 0.001)))

    def df(n_son: int, sicra_gun: Optional[int] = None, gecersiz: Optional[int] = None):
        c = base.copy()
        if sicra_gun is not None:
            c[sicra_gun:] *= 4.0
        d = pd.DataFrame({"Open": c * 0.99, "High": c * 1.02, "Low": c * 0.97, "Close": c, "Adj Close": c,
                          "Volume": 1e6}, index=tak)
        if gecersiz is not None:
            d.iloc[gecersiz, d.columns.get_loc("Volume")] = 0
        return d.iloc[: n_son + 1]
    i0 = 200
    V = {"A_BITER30": df(i0 + 30), "B_SURER": df(399), "C_TAM60": df(i0 + 60), "D_GIRISYOK": df(399, gecersiz=i0 + 1),
         "E_SICRAMA": df(399, sicra_gun=i0 + 40)}
    Vr = {k: v.reindex(tak) for k, v in V.items()}
    Pb = C.ia_panel_kur(Vr, ad="SENTETIK_AB", kesik=None)
    Hm = {"A": np.column_stack([Vr[s]["Adj Close"].to_numpy(float) for s in Pb["sem"]])}
    W = ab_pencere(Pb, Hm, kesik=tak[-1])
    j = Pb["j"]; giris = base[i0 + 1] * 0.99
    out = {}
    a = j["A_BITER30"]
    out["a_biter30"] = {"r_i": W["R_i"][i0, a], "bek_i": base[i0 + 30] / giris - 1, "r_ii": W["R_ii"][i0, a], "bek_ii": -1.0,
                        "val": bool(W["val"][i0, a])}
    out["a_biter30"]["tuttu"] = bool(abs(out["a_biter30"]["r_i"] - out["a_biter30"]["bek_i"]) < 1e-12
                                     and out["a_biter30"]["r_ii"] == -1.0 and out["a_biter30"]["val"])
    b = j["B_SURER"]
    bek = base[i0 + 60] / giris - 1
    out["b_surer"] = {"r_i": W["R_i"][i0, b], "r_ii": W["R_ii"][i0, b], "bek": bek,
                      "tuttu": bool(abs(W["R_i"][i0, b] - bek) < 1e-12 and W["R_ii"][i0, b] == W["R_i"][i0, b])}
    c_ = j["C_TAM60"]
    out["c_tam60"] = {"r_i": W["R_i"][i0, c_], "r_ii": W["R_ii"][i0, c_], "bek": bek,
                      "tuttu": bool(abs(W["R_i"][i0, c_] - bek) < 1e-12 and W["R_ii"][i0, c_] == W["R_i"][i0, c_])}
    d_ = j["D_GIRISYOK"]
    out["d_girisyok"] = {"val": bool(W["val"][i0, d_]), "tuttu": not bool(W["val"][i0, d_])}
    e_ = j["E_SICRAMA"]
    out["e_sicrama"] = {"val": bool(W["val"][i0, e_]), "tuttu": not bool(W["val"][i0, e_])}
    # (ii) 1 gün önce biten: son satır i0+59 -> -1
    return {"gecti": all(v["tuttu"] for v in out.values()), "ayrinti": out}


def _kesme(H: Dict[str, Any], X: pd.DataFrame, n: int = 100, seed: int = 61) -> Dict[str, Any]:
    """Y16: batan ham fiyat T'den sonra silinip TG, DÜŞMÜŞ, U1 evreni, OYN dilimi bağımsız yeniden hesaplanır."""
    Pb, P, K1 = H["Pb"], H["P"], H["K1"]
    rng = np.random.default_rng(seed)
    sec = X.iloc[np.sort(rng.choice(len(X), size=min(n, len(X)), replace=False))] if len(X) else X
    tak = Pb["tarih"]
    fark = 0; orn = []
    for _, x in sec.iterrows():
        i = int(x["_i"]); s = x["sembol"]
        d = ab_tiingo_oku(s)
        d = d[d.index.isin(tak) & (d.index <= tak[i])].reindex(tak[: i + 1])   # T'den sonrası silinmiş
        O_ = d["Open"].to_numpy(float); Hh = d["High"].to_numpy(float); L = d["Low"].to_numpy(float)
        Cc = d["Close"].to_numpy(float); A = d["Adj Close"].to_numpy(float); Vv = d["Volume"].to_numpy(float)
        with np.errstate(invalid="ignore"):
            gec = (Vv > 0) & (Hh > L) & np.isfinite(O_) & np.isfinite(Cc) & np.isfinite(A) & (Cc > 0) & (A > 0) & (O_ > 0)
        Af = pd.Series(np.where((A > 0) & np.isfinite(A), A, np.nan)).ffill().to_numpy()
        w = (Cc * Vv)[max(0, i - 19): i + 1]
        dv20 = np.nanmedian(w) if np.isfinite(w).sum() >= 15 else np.nan
        with np.errstate(all="ignore"):
            lr = np.log(Af[max(1, i - 59): i + 1] / Af[max(0, i - 60): i])
        oyn = np.nanstd(lr, ddof=1) if np.isfinite(lr).sum() >= 40 else np.nan
        mom = Af[i] / Af[i - 60] - 1.0 if i >= 60 else np.nan
        ev = bool(dv20 >= ab_ESIK and gec.sum() >= 120 and np.isfinite(oyn) and np.isfinite(mom) and np.isfinite(Af[i]))
        r1 = Af[i] / Af[i - 1] - 1.0 if gec[i] else np.nan
        tg = r1 - H["O"]["med"][i]
        pw = Af[max(0, i - 250): i]
        dus = bool(np.isfinite(pw).sum() >= 120 and np.isfinite(Af[i - 1]) and Af[i - 1] <= 0.60 * np.nanmax(pw))
        lv = np.sort(P["oyn60"][i, K1["ev"][i]])
        q = int(min(np.floor(np.searchsorted(lv, oyn, side="right") * 5 / (len(lv) + 1)), 4)) if ev else -1
        jb = Pb["j"][s]
        a4 = bool("2.02" in K8.k8_madde(x["items"]) and np.isfinite(tg) and tg >= 0.10 and dus)
        e_ = (ev == bool(H["Kb"]["ev"][i, jb]) and dus == bool(H["Ob"]["DUS"][i, jb])
              and abs(tg - H["Ob"]["TG"][i, jb]) < 1e-12 and q == int(H["k1b"][i, jb]) and a4)
        if not e_:
            fark += 1
            if len(orn) < 10:
                orn.append({"sembol": s, "t": str(tak[i].date()), "ev": ev, "dus": dus, "tg": tg, "q": q,
                            "panel": [bool(H["Kb"]["ev"][i, jb]), bool(H["Ob"]["DUS"][i, jb]), float(H["Ob"]["TG"][i, jb]),
                                      int(H["k1b"][i, jb])]})
    return {"gecti": fark == 0, "olay": int(len(sec)), "fark": fark, "ornek": orn}


def ab_test_komut() -> Dict[str, Any]:
    ab_kapi()
    R: Dict[str, Any] = {"y15_sentetik": _sentetik()}
    _log.info("sentetik: %s", R["y15_sentetik"]["gecti"])
    H = ab_hazirla()
    X = pd.read_pickle(_scr("olay.pkl"))
    R["y16_kesme"] = _kesme(H, X)
    R["gecti"] = bool(R["y15_sentetik"]["gecti"] and R["y16_kesme"]["gecti"])
    _jyaz(R, _scr("test.json"))
    return R


# ------------------------------------------------------------------ EŞ (Y10, Y11)
class ab_Havuz:
    """Yaşayan EŞ D2 havuzu (a4_D2) + isteğe bağlı batan hisse-günleri. Her gün x OYN dilimi toplamları."""

    def __init__(self, D2, Vb: Optional[np.ndarray] = None, Rb: Optional[np.ndarray] = None,
                 k1b: Optional[np.ndarray] = None):
        self.D2 = D2
        T = D2.R.shape[0]
        self.Sb = np.zeros((T, 5)); self.Cb = np.zeros((T, 5), np.int64)
        self.Vb, self.Rb, self.k1b = Vb, Rb, k1b
        if Vb is not None:
            Rz = np.where(Vb, Rb, 0.0)
            for q in range(5):
                m = Vb & (k1b == q)
                self.Sb[:, q] = np.where(m, Rz, 0.0).sum(1); self.Cb[:, q] = m.sum(1)
        self.Sball = self.Sb.sum(1); self.Cball = self.Cb.sum(1)

    def es(self, i: np.ndarray, q: np.ndarray, kendi_l: np.ndarray, kendi_b: np.ndarray, rk_l: np.ndarray,
           rk_b: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """kendi_l / kendi_b: olay havuzdaysa (yaşayan / batan) kendisi çıkarılır (o dilimde ise dilim toplamından)."""
        D = self.D2
        okq = q >= 0; qq = np.where(okq, q, 0)
        kl = kendi_l & okq; kb = kendi_b & okq
        n1 = D.Cn[i, qq] + self.Cb[i, qq] - kl - kb
        s1 = D.S[i, qq] + self.Sb[i, qq] - np.where(kl, rk_l, 0.0) - np.where(kb, rk_b, 0.0)
        n2 = D.Call[i] + self.Cball[i] - kendi_l - kendi_b
        s2 = D.Sall[i] + self.Sball[i] - np.where(kendi_l, rk_l, 0.0) - np.where(kendi_b, rk_b, 0.0)
        es = np.full(len(i), np.nan); n = np.zeros(len(i), np.int64); dz = np.zeros(len(i), np.int8)
        a = okq & (n1 >= ab_MIN_ES); b = ~a & (n2 >= ab_MIN_ES)
        with np.errstate(invalid="ignore", divide="ignore"):
            es[a] = s1[a] / n1[a]; es[b] = s2[b] / n2[b]
        n[a] = n1[a]; n[b] = n2[b]; dz[a] = 1; dz[b] = 2
        return es, n, dz

    def sira_yasayan(self, i: np.ndarray, q: np.ndarray, dz: np.ndarray, r: np.ndarray) -> np.ndarray:
        """SIRA_D2 (bilgi; yalnız yaşayan havuz; olay havuzda değil)."""
        out = np.full(len(i), np.nan)
        for k in range(len(i)):
            if dz[k] == 0 or not np.isfinite(r[k]):
                continue
            arr = self.D2._sirali(int(i[k]), int(q[k]) if dz[k] == 1 else -1)
            if len(arr):
                az = np.searchsorted(arr, r[k], "left"); es_ = np.searchsorted(arr, r[k], "right") - az
                out[k] = (az + 0.5 * es_) / len(arr) - 0.5

        return out


def ab_batan_havuz(H: Dict[str, Any], W: Dict[str, np.ndarray], olcu: str) -> Tuple[np.ndarray, np.ndarray]:
    """Y11: batan hisse-günleri (U1 evreni & DÜŞMÜŞ & son 60 günde batan A3 yok & val)."""
    Pb = H["Pb"]; T, Nb = W["R_i"].shape
    A = H["ham"]["A3"]
    a3r = A4.A3.a3_pencere_matris(T, Nb, A["satir"].to_numpy(np.int64), A["sembol"].map(Pb["j"]).to_numpy(np.int64), 60)
    Vb = H["Kb"]["ev"] & H["Ob"]["DUS"] & ~a3r & W["val"]
    Rb = W["R_i"] if olcu == "i" else W["R_ii"]
    return Vb, Rb


# ------------------------------------------------------------------ DEVRALMA (Y14)
def ab_devralma(H: Dict[str, Any]) -> pd.DataFrame:
    Pb, Hm = H["Pb"], H["Hm"]
    son = ab_son_satir(Hm)
    S = H["S"]
    rows = []
    for j, s in enumerate(Pb["sem"]):
        if son[j] < 0:
            continue
        ts = Pb["tarih"][son[j]]
        z = S[(S["sembol"] == s) & (S["form"] == "8-K") & (S["filingDate"] >= ts - pd.Timedelta(days=120))
              & (S["filingDate"] <= ts + pd.Timedelta(days=30))]
        mz = [K8.k8_madde(x) for x in z["items"]]
        d8 = any(("2.01" in m) or ("5.01" in m) for m in mz)
        i8 = any("1.03" in m for m in mz)
        g = np.nonzero(Pb["gec"][: son[j] + 1, j])[0]
        dfiyat = False
        if len(g) >= 21:
            gg = g[-20:]
            with np.errstate(invalid="ignore", divide="ignore"):
                boy = (Hm["H"][gg, j] - Hm["L"][gg, j]) / Hm["Cr"][gg, j]
                kay = Hm["Cr"][g[-1], j] / Hm["Cr"][g[-21], j] - 1.0
            dfiyat = bool(np.nanmedian(boy) < 0.005 and abs(kay) <= 0.02)
        rows.append({"sembol": s, "seri_son": ts, "devralma_8k": d8, "devralma_fiyat": dfiyat,
                     "devralma": bool(d8 or dfiyat), "iflas": bool(str(s).endswith("Q") or i8)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ KOS (bir kez)
def _ist(df: pd.DataFrame, deger: str) -> Dict[str, Any]:
    v = df[np.isfinite(df[deger].astype(float))].copy()
    if len(v) == 0:
        return {"n": 0}
    v["r"] = v["r60_olcu"] if "r60_olcu" in v.columns else v["r60"]
    ist = C.ia_karar_istatistigi(v, yon="yukari", deger=deger)
    return {k: ist.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "kume_sayisi",
                                    "ilk10_pay", "ilk10_haric_ort", "ilk10_haric_isaret", "hucreler", "ters_hucre")}


def _kisa(o: Dict[str, Any]) -> Dict[str, Any]:
    return {k: o.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "ters_hucre")}


def ab_kos_komut() -> Dict[str, Any]:
    ab_kapi()
    yt = _scr("test.json")
    if not os.path.exists(yt) or not _joku(yt).get("gecti"):
        raise ABHata("önce `test` geçmeli")
    isa = _scr("kos_yapildi.txt")
    if os.path.exists(isa):
        raise ABHata("kos bir kez koşulur (" + open(isa).read().strip() + ")")
    open(isa, "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    H = ab_hazirla()
    P, O = H["P"], H["O"]
    X = pd.read_pickle(_scr("olay.pkl"))
    tab = pickle.load(open(os.path.join(A4.a4_SCR, "olay.pkl"), "rb"))
    Rv = A4.a4_pencere(P, A4.a4_H, C.IA_KESIK)
    D2 = A4.a4_d2_kur(P, O, tab, "U1", Rv=Rv)
    W = ab_pencere(H["Pb"], H["Hm"])
    Pb = H["Pb"]
    # ---- batan olay r60 (Y8)
    i = X["_i"].to_numpy(np.int64); j = X["_j"].to_numpy(np.int64)
    val = W["val"][i, j]
    # val'in düşürdüğü: r yok / sıçrama (giriş ve kesik olay_satirlar'da süzüldü)
    sic = C.ia_sicrama_cs(Pb, C.IA_SICRAMA_MOD)
    sic_at = (sic[i + ab_H, j] - sic[i, j]) > 0
    say_at = {"sicrama_atilan": int((~val & sic_at).sum()), "r_yok_ya_da_baska": int((~val & ~sic_at).sum())}
    X = X[val].reset_index(drop=True); i = i[val]; j = j[val]
    X["r60_i"] = W["R_i"][i, j]; X["r60_ii"] = W["R_ii"][i, j]; X["bitti60"] = W["bitti"][i, j]
    X["giris"] = Pb["AO"][i + 1, j]
    dv = ab_devralma(H)
    X = X.merge(dv[["sembol", "devralma", "devralma_8k", "devralma_fiyat", "iflas", "seri_son"]], on="sembol", how="left")
    X["r60_iib"] = np.where(X["devralma"].fillna(False).astype(bool), X["r60_i"], X["r60_ii"])
    q = X["oyn_q"].to_numpy(np.int64)
    z = np.zeros(len(X), bool); zr = np.zeros(len(X))
    Hv = ab_Havuz(D2)
    es, n, dz = Hv.es(i, q, z, z, zr, zr)
    X["es_d2_ort"] = es; X["es_d2_n"] = n; X["es_d2_duzey"] = dz
    for o in ("i", "ii", "iib"):
        X[f"fark_d2_{o}"] = X[f"r60_{o}"] - X["es_d2_ort"]
    X["sira_d2_i"] = Hv.sira_yasayan(i, q, dz, X["r60_i"].to_numpy(float))
    # ---- yaşayan satırlar (Y12)
    L = pd.read_csv(os.path.join(A4.a4_SCR, "satir_A4_U1.csv"), parse_dates=["T", "giris_gunu", "cikis_gunu"])
    takv = P["tarih"].to_numpy("datetime64[ns]")
    li = np.searchsorted(takv, L["T"].to_numpy("datetime64[ns]")).astype(np.int64)
    lj = L["sembol"].map(P["j"]).to_numpy(np.int64)
    lq = D2.k1[li, lj].astype(np.int64)
    kl = D2.V[li, lj]; rkl = np.where(kl, np.nan_to_num(D2.R[li, lj]), 0.0)
    les, ln, ldz = Hv.es(li, lq, kl, np.zeros(len(L), bool), rkl, np.zeros(len(L)))
    yeniden = np.abs(les - L["es_d2_ort"].to_numpy(float))
    yen = {"karsilastirilan": int(np.isfinite(yeniden).sum()), "en_buyuk_fark": float(np.nanmax(yeniden)),
           "esit_1e9": int((yeniden < 1e-9).sum())}
    if not (yen["esit_1e9"] == len(L)):
        raise ABHata(f"yaşayan EŞ D2 yeniden üretilemedi: {yen}")
    # ---- birleşik (ana eş)
    lsat = pd.DataFrame({"sembol": L["sembol"], "T": L["T"], "giris_gunu": L["giris_gunu"], "hucre": L["hucre"],
                         "kaynak": "yasayan", "r60": L["r60"], "es_ort": L["es_d2_ort"],
                         "fark_d2_i": L["fark_d2"], "fark_d2_ii": L["fark_d2"], "fark_d2_iib": L["fark_d2"]})
    bsat = pd.DataFrame({"sembol": X["sembol"], "T": pd.to_datetime(X["t"]), "giris_gunu": pd.to_datetime(X["giris_gunu"]),
                         "hucre": X["hucre"], "kaynak": "batan", "r60": X["r60_i"], "es_ort": X["es_d2_ort"],
                         "fark_d2_i": X["fark_d2_i"], "fark_d2_ii": X["fark_d2_ii"], "fark_d2_iib": X["fark_d2_iib"]})
    B = pd.concat([lsat, bsat], ignore_index=True)
    J: Dict[str, Any] = {"surum": ab_SURUM, "tarih": time.strftime("%Y-%m-%d %H:%M"), "olay_ozet": _joku(_scr("olay_ozet.json")),
                         "envanter": _joku(_scr("envanter.json")), "sec": _joku(_scr("sec_ozet.json")),
                         "secim": _joku(_scr("secim.json")), "tiingo": _joku(_scr("tiingo_ozet.json")),
                         "test": _joku(yt), "atilan_r": say_at, "yasayan_es_d2_yeniden": yen}
    nb = len(X)
    J["batan"] = {
        "n": int(nb), "sirket": int(X["sembol"].nunique()),
        "olculemeyen_es": int((dz == 0).sum()), "oyn_dustu": int((dz == 2).sum()),
        "oran_yasayana": nb / len(L),
        "r60_i": {"ort": float(X["r60_i"].mean()), "ortanca": float(X["r60_i"].median()), "arti_pay": float((X["r60_i"] > 0).mean())},
        "r60_ii": {"ort": float(X["r60_ii"].mean()), "ortanca": float(X["r60_ii"].median())},
        "r60_iib": {"ort": float(X["r60_iib"].mean()), "ortanca": float(X["r60_iib"].median())},
        "seri_60_gunde_biten_pay": float(X["bitti60"].mean()), "seri_60_gunde_biten_n": int(X["bitti60"].sum()),
        "devralma_isaretli_olay": int(X["devralma"].fillna(False).sum()),
        "devralma_isaretli_bitti60": int((X["devralma"].fillna(False) & X["bitti60"]).sum()),
        "iflas_isaretli_olay": int(X["iflas"].fillna(False).sum()),
        "es_d2_ort": float(np.nanmean(X["es_d2_ort"])) if nb else None,
        "fark_d2_i": _kisa(_ist(bsat, "fark_d2_i")) if nb else {"n": 0},
        "fark_d2_ii": _kisa(_ist(bsat, "fark_d2_ii")) if nb else {"n": 0},
        "fark_d2_iib": _kisa(_ist(bsat, "fark_d2_iib")) if nb else {"n": 0},
        "sira_d2_i_ort": float(np.nanmean(X["sira_d2_i"])) if nb else None,
        "hucre": X["hucre"].value_counts().to_dict(),
        "devralma_sirket": dv[["devralma", "devralma_8k", "devralma_fiyat", "iflas"]].sum().astype(int).to_dict(),
        "devralma_sirket_n": int(len(dv)),
    }
    J["yasayan_yalniz"] = _kisa(_ist(lsat, "fark_d2_i"))
    J["birlesik"] = {o: _ist(B, f"fark_d2_{o}") for o in ("i", "ii", "iib")}
    # ---- ağırlıklı (bilgi): batan olay ağırlığı uygun / seçilen
    w = J["secim"]["agirlik_bilgi"]
    J["birlesik_agirlikli_bilgi"] = {}
    for o in ("i", "ii"):
        f = B[f"fark_d2_{o}"].to_numpy(float); wv = np.where(B["kaynak"] == "batan", w, 1.0)
        ok = np.isfinite(f)
        kid = C._kume_kimlik(B.loc[ok, "giris_gunu"], "ay")
        Wb = C._boot_agirlik(int(kid.max()) + 1, C.IA_B, 20261207)
        so = np.bincount(kid, weights=f[ok] * wv[ok]); sw = np.bincount(kid, weights=wv[ok])
        bt = (Wb @ so) / (Wb @ sw)
        J["birlesik_agirlikli_bilgi"][o] = {"agirlik": w, "fark_ort": float((f[ok] * wv[ok]).sum() / wv[ok].sum()),
                                           "ci_alt": float(np.percentile(bt, 2.5)), "ci_ust": float(np.percentile(bt, 97.5))}
    # ---- EŞ D2+ (Y11): batan hisse-günleri havuza eklenir; bütün olaylar yeniden
    J["birlesik_es_d2_arti"] = {}
    for o in ("i", "ii"):
        Vb, Rb = ab_batan_havuz(H, W, o)
        Hp = ab_Havuz(D2, Vb, Rb, H["k1b"])
        kb = Vb[i, j]; rkb = np.where(kb, np.nan_to_num(Rb[i, j]), 0.0)
        bes, _, bdz = Hp.es(i, q, np.zeros(nb, bool), kb, np.zeros(nb), rkb)
        les2, _, ldz2 = Hp.es(li, lq, kl, np.zeros(len(L), bool), rkl, np.zeros(len(L)))
        B2 = B.copy()
        B2["fark"] = np.concatenate([L["r60"].to_numpy(float) - les2, X[f"r60_{o}"].to_numpy(float) - bes])
        J["birlesik_es_d2_arti"][o] = {"havuz_batan_hisse_gun": int(Vb.sum()),
                                       "havuz_batan_hisse_gun_bitti60": int((Vb & W["bitti"]).sum()),
                                       "yasayan_yalniz_yeni_havuz": _kisa(_ist(B2[B2["kaynak"] == "yasayan"], "fark")),
                                       "birlesik": _kisa(_ist(B2, "fark"))}
    # ---- okuma (EK13 ön kayıtlı)
    kap = J["olay_ozet"]["kapsama"]["birincil_kapsama"]
    bi = J["birlesik"]["i"]
    kural = ("yaşayan evren yanlılığı sonucu değiştirmiyor (kapsanan kümede)" if (bi["fark_ort"] > 0 and bi["ci_alt"] > 0)
             else "sonuç yaşayan evrene bağlı: KIRILGAN")
    J["okuma"] = {"birincil_kapsama": kap, "kural_i": kural,
                  "onkayitli_okuma": "ÖLÇÜLEMEDİ (kapsama)" if kap < 0.50 else kural,
                  "not": "(ii) yalnız alt sınır bilgisidir"}
    # ---- K11 (Y17)
    J["k11"] = ab_k11(B, J, X, P["tarih"])
    cols = ["sembol", "t", "giris_gunu", "hucre", "giris", "TG", "dv20", "oyn_q", "r60_i", "r60_ii", "r60_iib", "bitti60",
            "es_d2_ort", "es_d2_n", "es_d2_duzey", "fark_d2_i", "fark_d2_ii", "fark_d2_iib", "sira_d2_i", "devralma",
            "devralma_8k", "devralma_fiyat", "iflas", "seri_son", "items", "accession"]
    X[[c for c in cols if c in X.columns]].rename(columns={"t": "T"}).to_csv(_scr("satir_batan_A4_U1.csv"), index=False)
    B.to_csv(_scr("satir_birlesik_A4_U1.csv"), index=False)
    _jyaz(J, ab_SONUC)
    return J


def ab_k11(B: pd.DataFrame, J: Dict[str, Any], X: pd.DataFrame, tak: pd.DatetimeIndex) -> Dict[str, Any]:
    out: Dict[str, Any] = {"hucre": [], "r": []}
    y = pd.to_datetime(B["giris_gunu"]).dt.year
    for ad, a, b in C.IA_HUCRELER[1:]:
        m = (y >= a) & (y <= b) & np.isfinite(B["fark_d2_i"])
        yeni = float(B.loc[m, "fark_d2_i"].sum() / m.sum())
        eski = J["birlesik"]["i"]["hucreler"][ad]["fark_ort"]
        out["hucre"].append({"hucre": ad, "yeniden": yeni, "json": eski, "esit": abs(yeni - eski) < 1e-9})
    rng = np.random.default_rng(80)
    for k in (rng.choice(len(X), size=min(5, len(X)), replace=False) if len(X) else []):
        x = X.iloc[int(k)]
        d = pd.read_csv(_scr("tiingo", f"{x['sembol']}.csv"), parse_dates=["date"])
        d["date"] = pd.DatetimeIndex(d["date"]).tz_localize(None) if pd.DatetimeIndex(d["date"]).tz is not None else d["date"]
        d = d.set_index(d["date"].dt.normalize())
        g = pd.Timestamp(x["giris_gunu"])
        gi = float(d.loc[g, "open"]) * float(d.loc[g, "adjClose"]) / float(d.loc[g, "close"])
        cik = tak[int(np.searchsorted(tak, g)) + ab_H - 1]                 # giriş + 59 işlem günü (yaşayan takvim)
        dd = d[(d.index <= cik) & d["adjClose"].notna()]
        ri = float(dd["adjClose"].iloc[-1]) / gi - 1.0
        rii = -1.0 if d.index.max() < cik else ri
        out["r"].append({"sembol": x["sembol"], "giris_gunu": str(g.date()), "cikis_gunu": str(cik.date()),
                         "giris_ham": gi, "giris_satir": float(x["giris"]), "r60_i_ham": ri, "r60_ii_ham": rii,
                         "r60_i": float(x["r60_i"]), "r60_ii": float(x["r60_ii"]),
                         "esit": bool(abs(ri - float(x["r60_i"])) < 1e-9 and abs(rii - float(x["r60_ii"])) < 1e-9)})
    out["hucre_esit"] = f"{sum(h['esit'] for h in out['hucre'])} / {len(out['hucre'])}"
    out["r_esit"] = f"{sum(r['esit'] for r in out['r'])} / {len(out['r'])}"
    return out


# ------------------------------------------------------------------ ÇAKIŞMA KAPISI
def _cakisma_kontrol_ab(_once=_CK_ONCE_AB, _dosya="iz_ara_a4_batan.py"):
    g = globals(); kayit = g.setdefault("_CK_KAYIT_AB", {})
    atla = ("_CK_ONCE_AB", "_CK_KAYIT_AB", "_cakisma_kontrol_ab", "In", "Out", "_", "_i", "_ii", "_iii",
            "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "gzip", "time", "pickle", "logging", "argparse", "annotations", "Any", "Dict",
           "List", "Optional", "Tuple", "C", "T2", "K8", "A4", "IV", "_log", "_scr", "_jyaz", "_joku", "_ist", "_kisa", "_p")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ab()


def _ana(argv=None) -> int:
    ap = argparse.ArgumentParser(description="İz arama Devir 5 kol F2: batan şirket kolu (A4_U1)")
    ap.add_argument("komut", choices=["envanter", "sec", "secim", "tiingo", "olay", "test", "kos"])
    a = ap.parse_args(argv)
    f = {"envanter": ab_envanter_komut, "sec": ab_sec_komut, "secim": ab_secim_komut, "tiingo": ab_tiingo_komut,
         "olay": ab_olay_komut, "test": ab_test_komut, "kos": ab_kos_komut}[a.komut]
    try:
        R = f()
        if a.komut != "kos":
            print(json.dumps(C.ia_json_temiz(R), ensure_ascii=False, indent=1, default=str)[:15000])
        else:
            print("kos bitti")
        if a.komut == "test" and not R.get("gecti"):
            return 3
        return 0
    except (ABHata, C.IAHata, K8.K8Hata, A4.A4Hata, IV.IVHata) as e:
        _log.error("%s", e)
        return 2


if __name__ == "__main__" and "get_ipython" not in globals():
    sys.exit(_ana())
