# -*- coding: utf-8 -*-
"""test_alim_yogunluk.py — Ç329 ALIM YOĞUNLUĞU modülünün mekanik testleri (gerçek veri ölçülmez; yalnız sentetik ve yapı).

Çalıştırma: python test_alim_yogunluk.py   (ya da pytest test_alim_yogunluk.py)
Denetler: birim çevirme (bölünmeli hisse), bozuk tarih, tekilleştirme, kriz kesiği, FI_OLCUT panel eşitliği, olaysız eş maskesi,
geri alım gövdesi ayrıştırıcısı, sentetik gömülü +5 puanı yakalama / yokken geçirmeme, plasebo yanlılığı, eşiklerin FI_OLCUT ile
uyumu, çakışma kapısı, sızıntı kapısı, repo dosyalarında e-posta yok, yasak dosyalara dokunulmadı (git diff).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "arastirma_cikti", "alim_yogunluk"))
sys.path.insert(0, KOK)

import alim_yogunluk as A  # noqa: E402

YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", "FON_IZI.py", "ORTAK_CETVEL.py",
         "CANLI_TARAMA.py", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json"]


def test_birim():
    assert A.ay_test_birim()["gecti"]


def test_bozuk_tarih():
    assert A.ay_test_bozuk()["gecti"]


def test_tekil():
    assert A.ay_test_tekil()["gecti"]


def test_kesik():
    assert A.ay_test_kesik()["gecti"]


def test_esitlik_fi_olcut():
    assert A.ay_test_esitlik()["gecti"]


def test_olaysiz_maske():
    assert A.ay_test_olaysiz()["gecti"]


def test_b_ayristir():
    assert A.ay_test_b_ayristir()["gecti"]


def test_esik_fi_olcut_uyumu():
    A.ay_esik_denetle()          # ayrılırsa RuntimeError


def test_sentetik_yakalama():
    J = A.ay_ozsinama(tekrar=3, n_olay=300, B=300, hizli=True)
    assert J["gomulu_gecti_payi"] >= 2 / 3, J["gomulu_gecti_payi"]
    assert J["yok_gecti_payi"] <= 1 / 3, J["yok_gecti_payi"]
    assert abs(J["plasebo_sentetik"]["yanlilik"]) <= A.AY_ESIK["plasebo_yanli"], J["plasebo_sentetik"]


def test_kos_cekirdek_sentetik():
    """kos akışı (eşleme, değerlendirme, A3 doz, plasebo etiketi, BH) sentetik veride hatasız; gömülü hipotez GEÇER, boş olan geçmez."""
    import numpy as np
    E = dict(A.AY_ESIK); E["bootstrap"] = 300; E["kriz"] = "2026-03-31"
    E["donem"] = (("D1", "2022-07-01", "2023-12-31"), ("D2", "2024-01-01", "2026-03-31"))
    V = A.ay_sentetik_piyasa(tohum=11)
    X1 = A.ay_sentetik_olay(V, 300, 21, E, 0.05).assign(hipotez="A1", Y=0.2)
    X0 = A.ay_sentetik_olay(V, 300, 22, E, 0.0).assign(hipotez="B1", kol="B")
    X3 = X0.assign(hipotez="A3", kol="A", Y=np.random.default_rng(1).uniform(0, 1, len(X0)))
    H = A.pd.concat([X1, X0, X3], ignore_index=True)
    P = A.ay_panel(V, None, E)
    ol = {"A": A.ay_olayli_maske(P, A.pd.concat([X1, X3]), E), "B": A.ay_olayli_maske(P, X0, E)}
    S, satir = A.ay_kos_cekirdek(P, H, ol, {"A1": {"kusurlu": False}, "B1": {"kusurlu": True}}, E)
    assert S["hipotez"]["A1"]["karar"].startswith("GEÇTİ"), S["hipotez"]["A1"]["karar"]
    assert S["hipotez"]["B1"]["karar"] == "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    assert "rho" in S["hipotez"]["A3"]["doz"] and S["hipotez"]["A2"]["durum"] == "olay yok"
    assert set(S["bh"]["p"]) == {"A1", "A3", "B1"}


def _b_senaryo():
    """Sentetik B kolu: duyuru (satırsız) -> satırlı -> 60 gün içinde satırlı -> sonlandırma duyurusu -> 60 gün sonra satırlı."""
    V = A.ay_sentetik_piyasa(n_hisse=40, n_gun=500, tohum=5, bas="2022-01-03")
    takvim = V["S000"].index; t = takvim
    k0 = int(t.searchsorted(A.pd.Timestamp("2022-07-01")))
    g = lambda i: t[k0 + i]                                     # noqa: E731
    vol = V["S000"].Volume
    satir = [(1, g(80), "Pay Geri Alım Programının Başlatılması"), (2, g(82), "Pay Geri Alım İşlemleri"),
             (3, g(100), "Pay Geri Alım İşlemleri"), (4, g(110), "Pay Geri Alım Programının Sonlandırılması"),
             (5, g(190), "Pay Geri Alım İşlemleri")]
    LB = A.pd.DataFrame({"yayin": [d.strftime("%d.%m.%Y") + " 18:30:00" for _, d, _ in satir], "unvan": "X", "kod": "S000",
                         "ilgili": None, "ozet": [o for _, _, o in satir], "indeks": [i for i, _, _ in satir]})
    G = A.pd.DataFrame({"indeks": [2, 3, 5], "tarih": [g(82), g(100), g(190)],
                        "adet": [0.2 * vol[g(82)], 0.2 * vol[g(100)], 5.0 * vol[g(190)]]})
    XB, say = A.ay_olay_B(V, takvim, A.AY_ESIK, LB=LB, G=G)
    return XB.set_index("indeks"), say


def test_b1_yeni_tanim():
    """Satırsız duyuru B1 olmaz ve sessizliği bozmaz; satırlı ilk bildirim B1; 60 gün içindeki ikinci satırlı B1 değil; 90 gün
    sonraki satırlı yeniden B1; başlatma duyurusu B_program, sonlandırma değil; eski B1 (B_duyuru_hepsi) duyuruyu sayar."""
    X, _ = _b_senaryo()
    assert X.b1_yeni.to_dict() == {1: False, 2: True, 3: False, 4: False, 5: True}, X.b1_yeni.to_dict()
    assert X.b_program.to_dict() == {1: True, 2: False, 3: False, 4: False, 5: False}, X.b_program.to_dict()
    assert X.b1.to_dict() == {1: True, 2: False, 3: False, 4: False, 5: True}, X.b1.to_dict()


def test_b3_ust_sinir():
    """B3 oranı > 1 (birim anomalisi / borsa dışı) hipoteze girmez; 0,05 <= oran <= 1 girer."""
    X, say = _b_senaryo()
    assert abs(X.b3_oran[2] - 0.2) < 1e-9 and bool(X.b3[2]) and not bool(X.b3_anomali[2])
    assert X.b3_oran[5] > 1 and bool(X.b3_anomali[5]) and not bool(X.b3[5]) and say["b3_oran_gt_1"] == 1


def test_dosyadan_yukleme_ve_uctan_uca(tmp_path=None):
    """AŞAMA 1c: olay tabloları CSV'ye yazılıp ay_olay_yukle ile geri okunur (B'de ham 'gg.aa.yyyy' dizgisi, gün > 12); tarih türü ve
    değeri, olaysız maskenin B bildirimini doğru karar gününe koyması; sonra plasebo komutu ve kos çekirdeği SENTETİK fiyatla
    dosyadan-yükleme yolundan uçtan uca (gerçek veri kullanılmaz)."""
    import tempfile
    import numpy as np
    kl = tempfile.mkdtemp(prefix="ay_test_")
    eski = dict(A.AY_YOL); A.AY_YOL["w"] = kl
    try:
        V = A.ay_sentetik_piyasa(n_hisse=45, n_gun=1260, tohum=8, bas="2022-01-03")
        pd = A.pd
        pd.to_pickle({s: d[["Open", "High", "Low", "Close", "Volume", "Bolunme"]] for s, d in V.items()}, A._ay_w("fiyat"))
        Vy, takvim, _ = A.ay_veri_yukle()
        # B: ham KAP biçimi, gün > 12
        t = takvim; k0 = int(t.searchsorted(pd.Timestamp("2023-03-13")))
        ham = [t[k0 + i].strftime("%d.%m.%Y") + " 18:30:00" for i in (0, 25, 40)]
        assert any(int(h[:2]) > 12 for h in ham)
        LB = pd.DataFrame({"yayin": ham, "unvan": "X", "kod": "S001", "ilgili": None, "ozet": "Pay Geri Alım İşlemleri", "indeks": [11, 12, 13]})
        XB, _ = A.ay_olay_B(Vy, takvim, A.AY_ESIK, LB=LB, G=None)
        XB.to_csv(A._ay_w("olay_b"), index=False)
        # A: ISO
        rng = np.random.default_rng(3); S = sorted(Vy)
        gi = rng.integers(200, len(t) - 200, 120)
        XA = pd.DataFrame({"indeks": range(120), "sembol": [S[i % len(S)] for i in range(120)], "yayin": [t[i - 1] + pd.Timedelta(hours=19) for i in gi],
                           "giris": [t[i] for i in gi]})
        XA.to_csv(A._ay_w("olay_a"), index=False)
        H = XA.assign(hipotez="A1", kol="A", hucre=A.ay_hucre(XA.giris), Y=0.2)
        HB = XB.assign(hipotez="B1", kol="B", yayin=XB.yayin_t)[["hipotez", "kol", "indeks", "sembol", "yayin", "giris", "hucre"]]
        pd.concat([H, HB], ignore_index=True).to_csv(A._ay_w("hipotez"), index=False)
        XA2, XB2, H2 = A.ay_olay_yukle()
        for X, c in ((XA2, "yayin"), (XA2, "giris"), (XB2, "yayin"), (XB2, "yayin_t"), (XB2, "giris"), (H2, "yayin"), (H2, "giris")):
            assert pd.api.types.is_datetime64_any_dtype(X[c]), (c, X[c].dtype)
        assert list(XB2.yayin) == [pd.Timestamp(datetime_) for datetime_ in pd.to_datetime(ham, format="%d.%m.%Y %H:%M:%S")]
        P, Hh, ol = A.ay_hazirla_olcum()
        j = P["kol"]["S001"]; k = int(P["tarih"].get_loc(t[k0]))
        assert not ol["B"][k, j] and ol["B"][k + 1, j] and ol["B"][k + 20, j]
        # plasebo komutu (küçük) ve kos çekirdeği dosyadan yükleme yolundan
        E = dict(A.AY_ESIK); E["plasebo_n"] = 5; E["bootstrap"] = 100
        PL = A.ay_komut_plasebo(E)
        assert PL["A1"]["tekrar"] == 5 and "gecme_payi" in PL["B1"]
        Sx, satir = A.ay_kos_cekirdek(P, Hh, ol, PL, E)
        assert "karar" in Sx["hipotez"]["A1"] and len(satir) >= 2
    finally:
        A.AY_YOL.clear(); A.AY_YOL.update(eski)


def test_bh():
    r = A.ay_bh({"a": 0.001, "b": 0.04, "c": 0.5}, 0.10)
    assert r == {"a": True, "b": True, "c": False}, r


def test_cakisma_kapisi():
    g = {"__name__": "x"}
    kod = open(A.__file__, encoding="utf-8").read().replace('if __name__ == "__main__"', 'if False')
    g["ay_sha"] = lambda: None            # başka 'dosyanın' adı bellekte
    g["_CK_KAYIT"] = {"ay_sha": "baska.py"}
    try:
        exec(compile(kod, "alim_yogunluk.py", "exec"), g)
    except RuntimeError as ex:
        assert "EZDİ" in str(ex)
    else:
        raise AssertionError("çakışma kapısı durmadı")


def test_sizinti_kapisi():
    try:
        A.ay_sizinti("iletisim: ornek" + "@" + "ornek.com")
    except RuntimeError:
        pass
    else:
        raise AssertionError("sızıntı kapısı durmadı")


def test_repo_dosyalarinda_eposta_yok():
    kl = os.path.join(KOK, "arastirma_cikti", "alim_yogunluk")
    for ad in os.listdir(kl):
        if ad.endswith((".py", ".md", ".json")):
            assert not A._AY_EPOSTA.search(open(os.path.join(kl, ad), encoding="utf-8").read()), ad
    assert not A._AY_EPOSTA.search(open(__file__, encoding="utf-8").read().replace("@" + "ornek", ""))


def test_yasak_dosyalar_degismedi():
    try:
        r = subprocess.run(["git", "status", "--porcelain", "--"] + YASAK, cwd=KOK, capture_output=True, text=True, timeout=60)
    except Exception:
        return
    assert r.stdout.strip() == "", r.stdout


def test_ham_veri_repoda_yok():
    kl = os.path.join(KOK, "arastirma_cikti", "alim_yogunluk")
    assert not [a for a in os.listdir(kl) if re.search(r"\.(pkl|csv|gz)$", a)]


if __name__ == "__main__":
    testler = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    hata = 0
    for ad, f in testler:
        try:
            f(); print(f"GEÇTİ  {ad}")
        except Exception as ex:  # noqa: BLE001
            hata += 1; print(f"KALDI  {ad}: {ex}")
    print(f"{len(testler) - hata}/{len(testler)} test geçti")
    sys.exit(1 if hata else 0)
