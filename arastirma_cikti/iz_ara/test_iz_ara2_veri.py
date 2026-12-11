# -*- coding: utf-8 -*-
"""iz_ara2_veri.py testleri. Birim testleri sentetik veriyle (ağ gerekmez); 'kurulu veri' testleri IA_SCR/veri2 ve
fiyat_2013.pkl varsa şema ve kesik denetler, yoksa ATLANDI yazar.
Çalıştırma: python -I arastirma_cikti/iz_ara/test_iz_ara2_veri.py   (ya da pytest)"""
import os
import sys
import gzip
import json
import pickle
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import iz_ara2_veri as V


def _takvim():
    t = pd.bdate_range("2023-06-01", "2026-08-31")
    tatil = pd.to_datetime(["2023-07-04", "2023-12-25", "2024-01-01", "2024-07-04", "2026-07-03"])
    return pd.DatetimeIndex(t[~t.isin(tatil)])


def test_karar_gunu_elle():
    tk = _takvim()
    k = pd.Series(pd.to_datetime([
        "2026-07-30T20:30:28Z",   # Per 16:30 EDT -> Cuma 31 Tem
        "2026-07-30T19:59:00Z",   # Per 15:59 EDT -> aynı gün
        "2024-01-05T21:00:00Z",   # Cuma 16:00:00 EST ('önce' değil) -> Pzt 8 Oca
        "2024-01-06T15:00:00Z",   # Cumartesi -> Pzt 8 Oca
        "2023-12-25T14:00:00Z",   # tatil 09:00 -> 26 Ara
        "2023-07-04T03:00:00Z",   # 3 Tem 23:00 EDT -> 5 Tem
        "2026-08-31T21:00:00Z",   # kesik günü 17:00 -> takvim dışı -> NaT
        "2023-01-10T15:00:00Z",   # takvimden önce -> NaT
        None,                      # kabul yok -> NaT
    ], utc=True)).dt.tz_convert(V.I2_NY)
    kg = V.i2_karar_gunu(k, tk)
    bek = ["2026-07-31", "2026-07-30", "2024-01-08", "2024-01-08", "2023-12-26", "2023-07-05", "NaT", "NaT", "NaT"]
    bul = [("NaT" if pd.isna(x) else str(pd.Timestamp(x).date())) for x in kg]
    assert bul == bek, bul


def test_karar_gunu_saatsiz_reddedilir():
    try:
        V.i2_karar_gunu(pd.Series(pd.to_datetime(["2024-01-05 10:00"])), _takvim())
        assert False, "saatsiz kabul geçti"
    except V.I2Hata:
        pass


def test_takvim_kur_esik_ve_kesik():
    ix = pd.to_datetime(["2013-01-02", "2013-01-03", "2013-01-04", "2026-08-31", "2026-09-01"])
    say = pd.Series([1500, 999, 1000, 2000, 2000], index=ix)
    tk = V.i2_takvim_kur(say, esik=1000, kesik=pd.Timestamp("2026-08-31"))
    assert [str(x.date()) for x in tk] == ["2013-01-02", "2013-01-04", "2026-08-31"], tk


def _yf_sentetik():
    ix = pd.DatetimeIndex(pd.bdate_range("2026-08-26", "2026-09-04"), name="Date")
    n = len(ix)
    alan = ["Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits"]
    sut = {}
    for t in ("AAA", "BBB", "CCC", "DDD"):
        for a in alan:
            sut[(t, a)] = np.full(n, np.nan)
    for a in ("Open", "High", "Low", "Close", "Adj Close"):
        sut[("AAA", a)] = np.linspace(10, 11, n)
    sut[("AAA", "Volume")] = np.full(n, 1000.0)
    sut[("AAA", "Dividends")] = np.zeros(n); sut[("AAA", "Stock Splits")] = np.zeros(n)
    sut[("AAA", "Stock Splits")][1] = 4.0            # 2026-08-27: kesikten önce
    sut[("AAA", "Stock Splits")][6] = 0.1            # 2026-09-03: kesikten SONRA (tabloda kalmalı)
    sut[("AAA", "Stock Splits")][2] = 1.0            # oran 1 -> bölünme değil
    sut[("AAA", "Close")][3] = np.nan                # Close'suz satır atılır
    for a in ("Open", "High", "Low", "Close", "Adj Close", "Volume"):
        sut[("BBB", a)][5:] = 5.0                    # yalnız kesik sonrası
    sut[("BBB", "Stock Splits")] = np.zeros(n)
    D = pd.DataFrame(sut, index=ix)
    D.columns = pd.MultiIndex.from_tuples(D.columns)
    D = D.drop(columns=[("DDD", "Volume")])          # alan eksik
    return D


def test_yf_ayir_coklu():
    D = _yf_sentetik()
    f, b, d = V.i2_yf_ayir(D, ["AAA", "BBB", "CCC", "DDD", "EEE"], kesik=pd.Timestamp("2026-08-31"))
    assert set(f) == {"AAA"}, f.keys()
    a = f["AAA"]
    assert list(a.columns) == V.I2_GEREK
    assert a.index.max() <= pd.Timestamp("2026-08-31") and len(a) == 3, a      # 26, 27, 28 (31'i Close'suz değil)
    assert pd.Timestamp("2026-08-31") not in a.index or not np.isnan(a.loc["2026-08-31", "Close"])
    assert d == {"AAA": "tamam", "BBB": "yalniz_kesik_sonrasi", "CCC": "veri_yok", "DDD": "alan_eksik",
                 "EEE": "sutun_yok"}, d
    B = pd.DataFrame(b)
    assert sorted(zip(B["sembol"], B["tarih"].dt.strftime("%Y-%m-%d"), B["oran"])) == [
        ("AAA", "2026-08-27", 4.0), ("AAA", "2026-09-03", 0.1)], B


def test_yf_ayir_ters_duzey_ve_tek():
    D = _yf_sentetik()
    D2 = D.swaplevel(axis=1)                         # (alan, sembol)
    f, b, d = V.i2_yf_ayir(D2, ["AAA"], kesik=pd.Timestamp("2026-08-31"))
    assert set(f) == {"AAA"} and len(b) == 2
    tek = D["AAA"].copy()
    f, b, d = V.i2_yf_ayir(tek, ["AAA"], kesik=pd.Timestamp("2026-08-31"))
    assert set(f) == {"AAA"} and d["AAA"] == "tamam"
    try:
        V.i2_yf_ayir(tek, ["AAA", "BBB"])
        assert False, "tek düzey + çok sembol geçti"
    except V.I2Hata:
        pass
    f, b, d = V.i2_yf_ayir(None, ["AAA"])
    assert f == {} and d == {"AAA": "bos_yanit"}


def test_cik_esle_bicim():
    with tempfile.TemporaryDirectory() as td:
        yol = os.path.join(td, "t.json")
        json.dump({"0": {"cik_str": 1067983, "ticker": "BRK.B", "title": "x"},
                   "1": {"cik_str": 320193, "ticker": "AAPL", "title": "y"},
                   "2": {"cik_str": 999, "ticker": "AAPL", "title": "ikinci (yok sayılır)"}}, open(yol, "w"))
        es, yok, bicim = V.i2_cik_esle(["AAPL", "BRK-B", "ZZZZ"], yol)
    assert es == {"AAPL": 320193, "BRK-B": 1067983}, es
    assert yok == ["ZZZZ"] and bicim == {"BRK-B": "BRK.B"}


def _blok(acc, fd, kabul, form, items):
    return {"accessionNumber": acc, "filingDate": fd, "acceptanceDateTime": kabul, "form": form, "items": items}


def test_sec_blok_uzunluk():
    try:
        V.i2_sec_blok({"accessionNumber": ["a", "b"], "filingDate": ["2020-01-01"], "acceptanceDateTime": ["", ""],
                       "form": ["4", "4"], "items": ["", ""]})
        assert False
    except V.I2Hata:
        pass


def test_sec_ayristir_sentetik():
    eski = V.I2_DIZIN
    with tempfile.TemporaryDirectory() as td:
        V.I2_DIZIN = td
        try:
            os.makedirs(os.path.join(td, "sec_ham"))
            ana = {"name": "ÖRNEK", "sic": "6770", "sicDescription": "Blank Checks", "entityType": "operating",
                   "exchanges": ["Nasdaq"], "tickers": ["XYZ"], "formerNames": [{"name": "ESKİ", "from": "x", "to": "y"}],
                   "filings": {"recent": _blok(["0001-26-1", "0001-11-1", "0001-24-2"],
                                               ["2026-07-30", "2011-12-30", "2024-01-05"],
                                               ["2026-07-30T20:30:28.000Z", "2011-12-30T15:00:00.000Z",
                                                "2024-01-05T19:00:00.000Z"],
                                               ["4", "10-12B", "8-K"], ["", "", "2.02,9.01"]),
                               "files": [{"name": "CIK0000000001-submissions-001.json"}]}}
            ek = _blok(["0001-15-1", "0001-24-2"], ["2015-03-02", "2024-01-05"],
                       ["2015-03-02T13:00:00.000Z", "2024-01-05T19:00:00.000Z"], ["10-12B", "8-K"], ["", "2.02,9.01"])
            with gzip.open(os.path.join(td, "sec_ham", "CIK0000000001.json.gz"), "wb") as f:
                f.write(json.dumps(ana).encode())
            with gzip.open(os.path.join(td, "sec_ham", "CIK0000000001-submissions-001.json.gz"), "wb") as f:
                f.write(json.dumps(ek).encode())
            tk = pd.DatetimeIndex(pd.bdate_range("2013-01-02", "2026-08-31"))
            tum, S, bilgi = V.i2_sec_ayristir({"XYZ": 1}, takvim=tk)
        finally:
            V.I2_DIZIN = eski
    assert list(tum.columns) == ["sembol", "cik", "form", "filingDate", "kabul_utc", "kabul_ny", "karar_gunu", "items",
                                 "accession"]
    assert len(tum) == 3, tum                         # 2011 satırı atıldı; yinelenen accession bir kez
    assert set(tum["form"]) == {"4", "10-12B", "8-K"}  # form süzülmez
    r = tum[tum["accession"] == "0001-26-1"].iloc[0]
    assert str(r["kabul_ny"]) == "2026-07-30 16:30:28-04:00" and str(r["karar_gunu"].date()) == "2026-07-31"
    r = tum[tum["accession"] == "0001-24-2"].iloc[0]
    assert r["items"] == "2.02,9.01" and str(r["karar_gunu"].date()) == "2024-01-05"
    assert str(tum[tum["accession"] == "0001-15-1"].iloc[0]["karar_gunu"].date()) == "2015-03-02"
    assert len(S) == 1 and S.iloc[0]["sic"] == "6770" and json.loads(S.iloc[0]["formerNames"])[0]["name"] == "ESKİ"
    assert json.loads(S.iloc[0]["tickers"]) == ["XYZ"] and bilgi[1]["bildirim_hepsi"] == 4


_WIKI = """<html><body><table class="wikitable sortable" id="changes"><tbody>
<tr><th rowspan="2">Effective Date</th><th colspan="2">Added</th><th colspan="2">Removed</th><th rowspan="2">Reason</th></tr>
<tr><th>Ticker</th><th>Security</th><th>Ticker</th><th>Security</th></tr>
<tr><td rowspan="2">March 18, 2024</td><td>SMCI</td><td>Supermicro</td><td>WHR</td><td>Whirlpool</td><td rowspan="2">Market capitalization change.<sup>[7]</sup></td></tr>
<tr><td>DECK</td><td>Deckers</td><td>ZION</td><td>Zions</td></tr>
<tr><td>June 30, 2026</td><td></td><td></td><td>CAG</td><td>Conagra</td><td>Market capitalization change.</td></tr>
</tbody></table></body></html>"""


def test_wiki_tablo():
    t = V.i2_wiki_tablo(_WIKI)
    assert list(t.columns) == ["tarih", "eklenen", "eklenen_ad", "cikan", "cikan_ad", "neden", "tarih_ham"]
    assert len(t) == 3
    assert [str(x.date()) for x in t["tarih"]] == ["2024-03-18", "2024-03-18", "2026-06-30"]
    assert t.loc[1, "eklenen"] == "DECK" and t.loc[1, "cikan"] == "ZION" and "capitalization" in t.loc[1, "neden"]
    assert pd.isna(t.loc[2, "eklenen"]) and t.loc[2, "cikan"] == "CAG"
    try:
        V.i2_wiki_tablo("<table id='changes'><tr><th>a</th></tr><tr><td>1</td></tr></table>")
        assert False
    except V.I2Hata:
        pass


def test_frame_satirlar():
    js = {"data": [{"accn": "0000320193-24-000123", "cik": 320193, "entityName": "Apple", "loc": "US-CA",
                    "end": "2023-09-30", "val": 29965000000}]}
    x = V.i2_frame_satirlar(js, "us-gaap", "CashAndCashEquivalentsAtCarryingValue", "USD", "CY2023Q3I")
    assert len(x) == 1 and x.iloc[0]["val"] == 29965000000.0 and str(x.iloc[0]["end"].date()) == "2023-09-30"
    assert x.iloc[0]["kavram"] == "CashAndCashEquivalentsAtCarryingValue" and x.iloc[0]["donem"] == "CY2023Q3I"
    assert len(V.i2_frame_satirlar({"data": []}, "dei", "EntityCommonStockSharesOutstanding", "shares", "CY2013Q1I")) == 0
    assert V.I2_FRAMES_DONEM[0] == "CY2012Q4I" and V.I2_FRAMES_DONEM[-1] == "CY2026Q2I" and len(V.I2_FRAMES_DONEM) == 55
    assert len(V.I2_FRAMES_KAVRAM) == 10


def test_adres_kapisi():
    for url in ("https://www.sec.gov/files/company_tickers.json", "http://data.sec.gov/x", "https://example.com/"):
        try:
            V._i2_sec_getir(url)
            assert False, url
        except V.I2Hata:
            pass


def test_cakisma_kapisi():
    kod = open(V.__file__, encoding="utf-8").read()
    g = {"__name__": "x", "__file__": V.__file__, "i2_karar_gunu": "baska_dosyanin_adi"}
    try:
        exec(compile(kod, "iz_ara2_veri.py", "exec"), g)
        assert False, "kapı durmadı"
    except RuntimeError as e:
        assert "EZDİ" in str(e)
    g2 = {"__name__": "y", "__file__": V.__file__}
    exec(compile(kod, "iz_ara2_veri.py", "exec"), g2)
    exec(compile(kod, "iz_ara2_veri.py", "exec"), g2)      # aynı dosyanın yeniden yüklenmesi serbest


def test_kurulu_veri_sema():
    """Kurulu veri varsa: şema, kesik, sembol tutarlılığı (yoksa atlanır)."""
    d2 = V.I2_DIZIN
    gerek = ["sec_tum.parquet", "sirket.parquet", "bolunme.parquet", "frames.parquet", "sp500_degisim.csv"]
    if not os.path.exists(V.I2_FIYAT) or not all(os.path.exists(os.path.join(d2, x)) for x in gerek):
        print("  ATLANDI: kurulu veri yok"); return
    F = pickle.load(open(V.I2_FIYAT, "rb"))
    assert set(F) == {"veri", "evren", "kesim", "veri_bas"} and F["kesim"] == "2026-08-31"
    assert F["veri_bas"] == "2013-01-01"
    for s in list(F["veri"])[:50] + ["AAPL"]:
        df = F["veri"][s]
        assert list(df.columns) == V.I2_GEREK and df.index.max() <= V.I2_KESIK and df.index.is_monotonic_increasing
    sec = pd.read_parquet(os.path.join(d2, "sec_tum.parquet"), columns=["sembol", "cik", "form", "filingDate",
                                                                        "kabul_utc", "kabul_ny", "karar_gunu",
                                                                        "items", "accession"])
    assert sec["filingDate"].min() >= V.I2_SEC_BAS
    assert set(sec["sembol"]) <= set(F["veri"])
    kg = sec["karar_gunu"].dropna()
    assert kg.max() <= V.I2_KESIK
    m = sec["karar_gunu"].notna() & sec["kabul_ny"].notna()
    assert (sec.loc[m, "karar_gunu"] >= sec.loc[m, "kabul_ny"].dt.tz_localize(None).dt.normalize()).all()
    B = pd.read_parquet(os.path.join(d2, "bolunme.parquet"))
    assert list(B.columns) == ["sembol", "tarih", "oran"] and ((B["oran"] > 0) & (B["oran"] != 1)).all()
    W = pd.read_csv(os.path.join(d2, "sp500_degisim.csv"))
    assert list(W.columns)[:6] == ["tarih", "eklenen", "eklenen_ad", "cikan", "cikan_ad", "neden"]
    Fr = pd.read_parquet(os.path.join(d2, "frames.parquet"))
    assert list(Fr.columns)[:6] == ["kavram", "donem", "cik", "accn", "end", "val"]
    assert set(Fr["kavram"]) <= {t for _, t, _ in V.I2_FRAMES_KAVRAM}


def test_ek_companyfacts():
    """EK (iş tanımı dışı) companyfacts tablosu varsa: şema ve AAPL 2023-09-30 nakdinin İLK 10-K bildirimi (yoksa atlanır)."""
    yol = os.path.join(V.I2_DIZIN, "ek_companyfacts.parquet")
    if not os.path.exists(yol):
        print("  ATLANDI: ek_companyfacts.parquet yok"); return
    C = pd.read_parquet(yol)
    assert list(C.columns) == ["cik", "kavram", "end", "val", "accn", "form", "filed", "fy", "fp", "frame"]
    assert set(C["kavram"]) <= {t for _, t, _ in V.I2_FRAMES_KAVRAM}
    a = C[(C["cik"] == 320193) & (C["kavram"] == "CashAndCashEquivalentsAtCarryingValue")
          & (C["end"] == pd.Timestamp("2023-09-30")) & C["form"].isin(["10-Q", "10-K"])].sort_values("filed")
    assert len(a) >= 2, "AAPL nakdi en az iki kez bildirilmiş olmalı (ilk + karşılaştırmalı)"
    ilk = a.iloc[0]
    assert ilk["accn"] == "0000320193-23-000106" and ilk["filed"] == pd.Timestamp("2023-11-03")
    assert abs(ilk["val"] - 29.965e9) < 1


if __name__ == "__main__":
    import time
    hata = 0
    for ad, f in list(globals().items()):
        if ad.startswith("test_") and callable(f):
            t0 = time.time()
            try:
                f(); print(f"GEÇTİ  {ad} ({time.time() - t0:.1f} sn)")
            except Exception as e:
                hata += 1; print(f"KALDI  {ad}: {type(e).__name__}: {e}")
    print("SONUÇ:", "HEPSİ GEÇTİ" if hata == 0 else f"{hata} test kaldı")
    sys.exit(1 if hata else 0)
