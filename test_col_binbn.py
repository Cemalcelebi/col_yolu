"""test_col_binbn — BINBN çöl bölgesi: Qwen veri dosyası + ek özellik betimlemesi (G1-G18, T1-T4) sınamaları (4 Aralık 2026).

Kod: arastirma_cikti/col_qwen/col_binbn_betim.py. Ön kayıt: arastirma_cikti/col_qwen/COL_BINBN_BETIM_ON_KAYIT.md.
Sınanan: öz sınama (yapay veri); G tanımlarının elle hesaplanan değeri; geleceğe bakma; saklı sınav yolunun kodda olmadığı ve yol kapısının
kapalı olduğu; Qwen metninde kimlik / tarih olmadığı; Qwen dosyasının repo içine yazılmadığı; ağ modülü olmadığı; defter dosyalarına
dokunulmadığı; ön kayıttaki kod sha ve istek metni. Veri / çıktı dosyaları varsa: çarpan ve ızgara, Qwen dosyası (bölge sonrası satır yok),
repo çıktılarında ham fiyat satırı / kimlik yok.
Çalıştır:  python test_col_binbn.py   (ya da python -m pytest -q test_col_binbn.py)
"""
from __future__ import annotations

import hashlib
import json
import math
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
import col_binbn_betim as BB  # noqa: E402
import col_qwen_kesif as K1   # noqa: E402

KOD = os.path.join(QD, "col_binbn_betim.py")
ONKAYIT = BB.BB_YOL["onkayit"]
QWEN_DIZIN = os.environ.get("COL_BINBN_CIKTI", "")
DEFTER = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md"]


def _kaynak() -> str:
    with open(KOD, encoding="utf-8") as fh:
        return fh.read()


def test_ozsinama_gecer():
    S = BB.ozsinama()
    assert len(S) >= 20 and all(v["sonuc"] for v in S.values())


def test_g_tanimlari_elle():
    P = BB._el_ornek(); X = BB.g_ozellik(P, 30, 39)
    zc = np.array([10.4, 10.2] * 4 + [10.4, 10.8]); med = float(np.median(zc))
    assert X["G1_taban_temas"] == pytest.approx(0.6)
    assert X["G2_taban_seri"] == pytest.approx(0.3)
    assert X["G8_hacim_egilim"] == pytest.approx(800 / 300)
    assert X["G10_yesil_pay"] == pytest.approx(0.6)
    assert X["G7_ust_sivri"] == pytest.approx(0.1)
    assert X["G13_geri_donus"] == pytest.approx(30 / 21)
    assert X["G14_dusus_hizi"] == pytest.approx(math.log(4) / 10)
    assert X["G17_tasma_asim"] == pytest.approx((12 - med) / (med - 10))
    assert X["G18_son_bar"] == pytest.approx(0.4 / 0.6)
    assert set(X) == set(BB.BB_G) and len(BB.BB_G) == 19          # G1-G18, G15 iki değer


def test_gelecege_bakma():
    r = np.random.default_rng(3); n = 120
    c = 30 * np.exp(np.cumsum(r.normal(0, 0.02, n))); o = c * np.exp(r.normal(0, 0.01, n))
    h = np.maximum(o, c) * 1.01; l_ = np.minimum(o, c) * 0.99
    P = BB.A1.pencere(o, h, l_, c, np.ones(n)); X = BB.g_ozellik(P, 60, 99)
    c2 = c.copy(); c2[100:] *= 3; h2 = h.copy(); h2[100:] *= 5
    X2 = BB.g_ozellik(BB.A1.pencere(o, h2, l_, c2, np.ones(n)), 60, 99)
    for k in BB.BB_G:
        assert (math.isnan(X[k]) and math.isnan(X2[k])) or X[k] == X2[k], k


def test_sakli_sinav_okunmaz():
    kay = _kaynak()
    for y in ("sinav" + "_bars", "sinav" + "_", "/root/.kasa/ham/col_qwen/" + "sinav"):
        assert y not in kay
    with pytest.raises(K1.QKHata):
        K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl")


def test_ag_ve_surec_modulu_yok():
    kay = _kaynak()
    for y in ("import socket", "import requests", "urllib.request", "import subprocess", "http.client"):
        assert y not in kay


def test_qwen_metni_kimliksiz_ve_sirali():
    r = np.random.default_rng(1); n = 40
    c = np.round((95 + np.cumsum(r.normal(0, 1, n))) / 0.05) * 0.05
    G = pd.DataFrame({"Open": c, "High": c + 0.5, "Low": c - 0.5, "Close": c, "Volume": np.arange(1, n + 1) * 1000},
                     index=pd.bdate_range("2024-12-02", periods=n))
    mt = BB.qwen_metin(G, 25)
    assert BB.kimlik_tara(mt) == []
    assert "2024" not in mt and "2025" not in mt
    d = BB.csv_oku(mt)
    assert list(d.columns) == ["bar", "open", "high", "low", "close", "volume", "in_region"]
    assert (d.bar.to_numpy() == np.arange(1, n + 1)).all() and d.in_region.tolist() == [0] * 25 + [1] * 15
    assert mt.startswith(BB.BB_ISTEK)
    for k in ("BINBN", "17.12.2024", "2024-12-17", "BIST", "Borsa Istanbul"):
        assert BB.kimlik_tara(k)


def test_qwen_dosyasi_repo_icine_yazilmaz(tmp_path):
    with pytest.raises(BB.BBHata):
        BB.veri_komut(os.path.join(KOK, "arastirma_cikti", "col_qwen", "binbn_deneme"))
    assert not os.path.exists(os.path.join(KOK, "arastirma_cikti", "col_qwen", "binbn_deneme"))


def test_defter_dosyalarina_dokunulmadi():
    for f in DEFTER:
        r = subprocess.run(["git", "-C", KOK, "status", "--porcelain", "--", f], capture_output=True, text=True, check=True)
        assert r.stdout.strip() == "", f


def test_onkayit_kod_sha_ve_istek_metni():
    if not os.path.exists(ONKAYIT):
        pytest.skip("ön kayıt yok")
    with open(ONKAYIT, encoding="utf-8") as fh:
        t = fh.read()
    m = re.search(r"Kod sha256:\s*`?([0-9a-f]{64})", t)
    assert m and m.group(1) == hashlib.sha256(open(KOD, "rb").read()).hexdigest()
    assert BB.BB_ISTEK in t
    for g in ("G1 taban_temas", "G18 son_bar", "T4", "p x 18", "0,20"):
        assert g in t, g


@pytest.mark.skipif(not os.path.exists(BB.BB_YOL["veri"]), reason="V_BIST.pkl yok")
def test_binbn_carpan_ve_izgara():
    H = BB.binbn_hazirla()
    D = H["dogrulama"]
    assert abs(D["carpan"]["carpan"] - 1.20672) < 1e-4
    assert D["izgara"]["adim"]["0.05"]["izgara_disi_fiyat"] == 0 and not D["izgara"]["kotu_bar_gun"]
    assert D["izgara"]["bant_adimi_disi_fiyat"] == 0
    assert all(x["tuttu"] for x in D["ekran"].values())
    assert H["G"].index[-1] == pd.Timestamp(BB.BB_BOLGE[1])                       # bölge sonrası yok
    assert D["bolge_n"] == len(H["G"]) - H["s"] and D["gecersiz_bar"] == 0


@pytest.mark.skipif(not (QWEN_DIZIN and os.path.exists(os.path.join(QWEN_DIZIN, "QWEN_BOLGE_VERI.txt"))), reason="Qwen dosyası yok (COL_BINBN_CIKTI)")
def test_qwen_dosyasi():
    with open(os.path.join(QWEN_DIZIN, "QWEN_BOLGE_VERI.txt"), encoding="utf-8") as fh:
        mt = fh.read()
    A = json.load(open(os.path.join(QWEN_DIZIN, "QWEN_BOLGE_ANAHTAR.json"), encoding="utf-8"))
    assert BB.kimlik_tara(mt) == [] and mt.startswith(BB.BB_ISTEK)
    d = BB.csv_oku(mt)
    assert len(d) == A["satir"] and int(d.in_region.sum()) == A["bolge_satir"] and int(d.in_region.iloc[-1]) == 1
    assert d.in_region.iloc[A["bolge_ilk_bar"] - 1:].eq(1).all() and d.in_region.iloc[:A["bolge_ilk_bar"] - 1].eq(0).all()
    z = d[d.in_region == 1]
    assert z.low.min() == pytest.approx(A["bolge_dibi"]) and z.high.max() == pytest.approx(A["bolge_tavani"])
    assert hashlib.sha256(mt.encode("utf-8")).hexdigest() == A["qwen_dosya_sha256"]


def test_repo_ciktilarinda_ham_fiyat_yok():
    for yol in (BB.BB_YOL["sonuc"], BB.BB_YOL["rapor"]):
        if not os.path.exists(yol):
            continue
        t = open(yol, encoding="utf-8").read()
        assert "lib_key" not in t and "sembol" not in t and "win_id" not in t
        assert BB.BB_BOLGE[0] not in t and BB.BB_BOLGE[1] not in t                    # BINBN gün tarihleri yok
        assert "open,high,low,close" not in t and not re.search(r"^\d+,\d+\.\d{2},\d+\.\d{2},", t, flags=re.M)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
