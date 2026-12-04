"""test_col_bolge — Cemal'in tarihli bölgeleri: genel bölge betimleyici (col_bolge_betim) sınamaları (4 Aralık 2026).

Kod: arastirma_cikti/col_qwen/col_bolge_betim.py. Ön kayıt: arastirma_cikti/col_qwen/COL_BOLGE_BETIM_ON_KAYIT.md.
Sınanan: öz sınama (yapay veri); haftalık toplama; çarpan / ayrışma reddi; ortak özellik kuralı; görünüm kuralları; Qwen dosyasının repo
içine yazılmaması; saklı sınav / ağ modülü yokluğu; defter dosyaları; ön kayıt kod sha. Veri varsa: B01 / B02 doğrulaması (ölçüm değil).
Qwen dosyası varsa (COL_BOLGE_CIKTI): kimliksiz, sonrası yok, anahtarla tutarlı.
Çalıştır:  python test_col_bolge.py   (ya da python -m pytest -q test_col_bolge.py)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

KOK = os.path.dirname(os.path.abspath(__file__))
QD = os.path.join(KOK, "arastirma_cikti", "col_qwen")
if QD not in sys.path:
    sys.path.insert(0, QD)
import col_bolge_betim as BL  # noqa: E402
import col_qwen_kesif as K1   # noqa: E402

KOD = os.path.join(QD, "col_bolge_betim.py")
CIKTI = os.environ.get("COL_BOLGE_CIKTI", "")
DEFTER = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md"]


def _kaynak() -> str:
    with open(KOD, encoding="utf-8") as fh:
        return fh.read()


def test_ozsinama_gecer():
    S = BL.ozsinama()
    assert len(S) >= 12 and all(v["sonuc"] for v in S.values())


def test_haftalik_toplama():
    ix = pd.DatetimeIndex(["2030-01-07", "2030-01-10", "2030-01-14", "2030-01-15", "2030-01-17"])
    d = pd.DataFrame({"Open": [1.0, 2, 3, 4, 5], "High": [2.0, 3, 4, 9, 6], "Low": [0.5, 1, 2, 3, 1.5], "Close": [1.5, 2.5, 3.5, 4.5, 5.5],
                      "Volume": [1.0, 2, 3, 4, 5]}, index=ix)
    w = BL.haftalik(d)
    assert [str(x.date()) for x in w.index] == ["2030-01-11", "2030-01-18"]                  # cuma etiketi (17 perşembe son gün olsa da)
    assert w.iloc[1][["Open", "High", "Low", "Close", "Volume"]].tolist() == [3, 9, 1.5, 5.5, 12]


def test_carpan_ayrisma_reddi():
    ix = pd.DatetimeIndex(["2030-01-11", "2030-01-18"])
    k = pd.DataFrame({"Open": [2.0, 4.0], "High": [3.0, 5.0], "Low": [1.0, 3.0], "Close": [2.5, 4.5], "Volume": [10.0, 10.0]}, index=ix)
    m = lambda t, o, h, l_, c: {"tarih": t, "o": o, "h": h, "l": l_, "c": c, "v": 20}
    iyi = BL.carpan_dogrula(k, [m("2030-01-11", 4, 6, 2, 5), m("2030-01-18", 8, 10, 6, 9)])
    assert iyi["durum"] == BL.BL_DURUM["tamam"] and abs(iyi["carpan"] - 0.5) < 1e-12
    assert BL.carpan_dogrula(k, [m("2030-01-11", 4, 6.1, 2, 5)])["durum"] == BL.BL_DURUM["red"]                       # dört oran %1,6 ayrışık
    assert BL.carpan_dogrula(k, [m("2030-01-11", 4, 6, 2, 5), m("2030-01-18", 8.08, 10.1, 6.06, 9.09)])["durum"] == BL.BL_DURUM["red"]   # mumlar arası %1
    assert BL.carpan_dogrula(k, [m("2030-01-04", 4, 6, 2, 5)])["durum"] == BL.BL_DURUM["red"]                         # görünümde olmayan mum


def test_ortak_kural():
    E = BL.BL_ORTAK
    assert BL.ortak_kural({"B01": 0.0, "B02": 8.0})["etiket"] == E["hepsi"]
    assert BL.ortak_kural({"B01": 100.0, "B02": 92.0})["yan"] == "yuksek"
    assert BL.ortak_kural({"B01": 0.0, "B02": 50.0})["etiket"] == E["kismen"]
    assert BL.ortak_kural({"B01": 0.0, "B02": 100.0})["etiket"] == E["kismen"]
    assert BL.ortak_kural({"B01": 30.0, "B02": 50.0})["etiket"] == E["yok"]


def test_qwen_repo_icine_yazilmaz():
    with pytest.raises(BL.BLHata):
        BL.veri_komut("B02", os.path.join(QD, "bolge_deneme"))
    assert not os.path.exists(os.path.join(QD, "bolge_deneme"))


def test_sakli_sinav_ve_ag_yok():
    kay = _kaynak()
    for y in ("sinav" + "_bars", "sinav" + "_", "import socket", "import requests", "urllib.request", "import subprocess", "http.client"):
        assert y not in kay
    with pytest.raises(K1.QKHata):
        K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl")


def test_bolgeler_dosyasi_yalniz_okunur():
    kay = _kaynak()
    assert not re.search(r"open\([^)]*bolgeler[^)]*['\"][wa]", kay)
    B = BL.bolgeler_oku()
    assert {"B01", "B02"} <= {b["kimlik"] for b in B["bolgeler"]} and len(B["sha"]) == 64


def test_defter_dosyalarina_dokunulmadi():
    for f in DEFTER:
        r = subprocess.run(["git", "-C", KOK, "status", "--porcelain", "--", f], capture_output=True, text=True, check=True)
        assert r.stdout.strip() == "", f


def test_onkayit_kod_sha():
    yol = BL.BL_YOL["onkayit"]
    if not os.path.exists(yol):
        pytest.skip("ön kayıt yok")
    t = open(yol, encoding="utf-8").read()
    m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", t)
    assert m and m.group(1) == hashlib.sha256(open(KOD, "rb").read()).hexdigest()
    for g in ("ORTAK ÖZELLİK KURALI", "%0,7", "%25", "80 mum", ">= 8"):
        assert g in t, g


@pytest.mark.skipif(not os.path.exists(BL.BL_YOL["veri"]), reason="V_BIST.pkl yok")
def test_gercek_bolgeler_dogrulama():
    B = {b["kimlik"]: b for b in BL.bolgeler_oku()["bolgeler"]}
    H2 = BL.hazirla(B["B02"])
    assert H2["dogrulama"]["durum"] == BL.BL_DURUM["tamam"] and abs(H2["dogrulama"]["carpan"] - 0.5164) < 1e-3
    assert H2["gorunum"]["1W"]["m"] == 10 and "1D" in H2["gorunum"]
    assert H2["gorunum"]["1W"]["df"].index[-1] == pd.Timestamp("2024-12-13") and H2["gorunum"]["1D"]["df"].index[-1] <= pd.Timestamp("2024-12-13")
    H1 = BL.hazirla(B["B01"])
    assert abs(H1["dogrulama"]["carpan"] - 1.2067226) < 1e-6 and H1["adim"]["hepsi"] and H1["yuvarlandi"]
    assert "1W" not in H1["gorunum"] and "ölçülmedi" in H1["haftalik_notu"] and H1["gorunum"]["1D"]["m"] == 26


@pytest.mark.skipif(not (CIKTI and os.path.exists(os.path.join(CIKTI, "QWEN_B02_VERI.txt"))), reason="Qwen dosyası yok (COL_BOLGE_CIKTI)")
def test_qwen_b02_dosyasi():
    import col_binbn_betim as BB
    mt = open(os.path.join(CIKTI, "QWEN_B02_VERI.txt"), encoding="utf-8").read()
    A = json.load(open(os.path.join(CIKTI, "QWEN_B02_ANAHTAR.json"), encoding="utf-8"))
    assert BB.kimlik_tara(mt) == [] and mt.startswith(BL.istek_metni("weekly"))
    d = BB.csv_oku(mt)
    assert len(d) == A["satir"] <= 80 + A["bolge_satir"] and int(d.in_region.sum()) == A["bolge_satir"] == 10 and int(d.in_region.iloc[-1]) == 1
    assert hashlib.sha256(mt.encode("utf-8")).hexdigest() == A["qwen_dosya_sha256"]
    r = d[d.in_region == 1].iloc[5]                                                               # 15 Kas haftası (ekran mumu)
    assert [r.open, r.high, r.low, r.close] == [1.67, 1.80, 1.63, 1.77] and abs(r.volume / 554e6 - 1) < 0.01


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
