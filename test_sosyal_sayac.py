"""arastirma_cikti/sosyal/sosyal_sayac.py agsiz testleri."""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import traceback

KOK = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "sosyal_sayac", os.path.join(KOK, "arastirma_cikti", "sosyal", "sosyal_sayac.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
S.BEKLEME = 0


def sahte_getir(n, st_hata=False, sayfa_sayisi=1):
    cagrilar = []

    def getir(url):
        cagrilar.append(url)
        if "stocktwits" in url:
            if st_hata:
                raise RuntimeError("HTTP 403")
            return {"symbols": [{"symbol": "ZZZ", "title": "Z Şirketi", "watchlist_count": 3}]}
        sayfa = int(url.rsplit("/", 1)[1])
        return {"pages": sayfa_sayisi, "results": [
            {"rank": i + 1, "ticker": f"T{sayfa}_{i}", "name": "Ad", "mentions": 100 - i, "upvotes": 1,
             "rank_24h_ago": i, "mentions_24h_ago": 5} for i in range(n)]}

    getir.cagrilar = cagrilar
    return getir


def kos(fonk, *arg, **kw):
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        sonuc = fonk(*arg, **kw)
    return sonuc, cikti.getvalue()


def test_ayristirma():
    kod, _ = kos(S.ic_sinama)
    assert kod == 0


def test_yazma_ve_sayfalar():
    with tempfile.TemporaryDirectory() as d:
        S.getir = sahte_getir(60, sayfa_sayisi=3)
        kod, _ = kos(S.topla, "2026-01-01", d)
        assert kod == 0
        with open(os.path.join(d, "2026-01-01.json"), encoding="utf-8") as f:
            ham = f.read()
        veri = json.loads(ham)
        assert veri["sayim"]["all-stocks"] == 180  # pages=3 < 5: orada durur
        assert veri["sayim"]["stocks"] == 120      # azami 2 sayfa
        assert veri["sayim"]["stocktwits"] == 1
        assert "Z Şirketi" in ham and "\n" not in ham
        assert "stocktwits_hata" not in veri and "apewisdom_hata" not in veri
        assert os.listdir(d) == ["2026-01-01.json"]


def test_var_olani_ezmez():
    with tempfile.TemporaryDirectory() as d:
        yol = os.path.join(d, "2026-01-01.json")
        with open(yol, "w") as f:
            f.write("ESKI")
        S.getir = sahte_getir(60)
        kod, cikti = kos(S.topla, "2026-01-01", d)
        assert kod == 0 and "zaten var" in cikti
        assert open(yol).read() == "ESKI" and S.getir.cagrilar == []


def test_saglik_kapisi():
    with tempfile.TemporaryDirectory() as d:
        S.getir = sahte_getir(49)
        kod, _ = kos(S.main, ["topla", "--tarih", "2026-01-01", "--klasor", d])
        assert kod == 1 and os.listdir(d) == []


def test_stocktwits_hatasi_surer():
    with tempfile.TemporaryDirectory() as d:
        S.getir = sahte_getir(60, st_hata=True)
        kod, _ = kos(S.topla, "2026-01-01", d)
        assert kod == 0
        with open(os.path.join(d, "2026-01-01.json"), encoding="utf-8") as f:
            veri = json.load(f)
        assert "403" in veri["stocktwits_hata"] and veri["kaynaklar"]["stocktwits"] == []


def _gun_yaz(d, tarih, sayim):
    satirlar = [{"kod": k, "anilma": v} for k, v in sayim.items()]
    with open(os.path.join(d, f"{tarih}.json"), "w", encoding="utf-8") as f:
        json.dump({"kaynaklar": {"apewisdom": {"all-stocks": satirlar}}}, f)


def test_ozet():
    with tempfile.TemporaryDirectory() as d:
        _gun_yaz(d, "2026-01-01", {"AAA": 10, "BBB": 8, "CIKAN": 4})
        kod, cikti = kos(S.ozet, 7, d)
        assert kod == 0 and "tek gun" in cikti
        _gun_yaz(d, "2026-01-02", {"AAA": 25, "BBB": 5, "YENI": 9})
        ref, son, satirlar = S.ozet_tablo(S.gunleri_oku(d, "all-stocks"), 7)
        assert (str(ref), str(son)) == ("2026-01-01", "2026-01-02")
        t = {s["kod"]: s for s in satirlar}
        assert t["AAA"]["degisim"] == 15 and t["BBB"]["degisim"] == -3
        assert t["YENI"]["once"] is None and t["YENI"]["degisim"] is None and str(t["YENI"]["ilk"]) == "2026-01-02"
        assert t["CIKAN"]["son"] is None and t["CIKAN"]["once"] == 4
        assert [s["kod"] for s in satirlar] == ["AAA", "BBB", "YENI", "CIKAN"]
        kod, cikti = kos(S.ozet, 7, d)
        assert kod == 0 and "+15" in cikti
        _gun_yaz(d, "2026-02-01", {"AAA": 30})  # pencere disindaki gunler referans olmaz
        ref, son, _ = S.ozet_tablo(S.gunleri_oku(d, "all-stocks"), 7)
        assert ref == son


def main():
    testler = [v for k, v in globals().items() if k.startswith("test_") and callable(v)]
    gecen = 0
    for t in testler:
        try:
            t()
            gecen += 1
        except Exception:
            print(f"HATA {t.__name__}\n{traceback.format_exc()}")
    print(f"test_sosyal_sayac: {gecen}/{len(testler)} OK")
    return 0 if gecen == len(testler) else 1


if __name__ == "__main__":
    sys.exit(main())
