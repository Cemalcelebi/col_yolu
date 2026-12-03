"""test_bk_qwen — arastirma_cikti/buyuk_kazanan/bk_qwen_kural.py testleri (Qwen'in beş kuralı, keşif ölçümü).

1) özellikler: elle (ayrı döngüyle) hesaplanmış küçük dizide amp60, green20, maxup120, cnt10_120, updown60 doğru; sonlu olmayan bar atlanır
2) geleceğe bakma: t sonrası barlar değiştirilince özellik / bayrak aynı (sentetik); gerçek paket varsa bk_gelecek_testi (gunluge=False)
3) bayraklar: eşik sınırında (<=, <) doğru; R5 'en az 4 / 5'; updown60 paydası 0 -> şart yanlış; pencere eksik -> NaN
4) NET / KAT / KAT_BKy / UÇ-PAY / para bilinen tabloda doğru
5) KARAR-1: gömülü +10 puan etkide ADAY, etkisizde ADAY değil; KARAR-2 katman ağırlığı bilinen tabloda doğru
6) mekanik beklenti formülü Monte Carlo ile tutarlı
7) ön kayıt kapısı: dosya yok / git'e işlenmemiş -> BKQKHata
8) gerçek paket varsa: KÖR-48 tanım sağlaması Qwen sayılarını birebir üretir (yalnız 48 olay; keşif sonucu okunmaz)
9) çakışma kapısı ve e-posta taraması
10) EK-1: ay katmanlı NET / MH KAT / UÇ-PAY elle; ay bileşimi taşıyan sentetikte havuzlanmış NET yanlı, ay katmanlı NET yanlısız
13) 2. TUR: clv60 / hhi60 / gecelik pay elle; h == l; dv 0 / NaN; kısa pencere; geleceğe bakma; ay içi karıştırma; karar sınırları;
    olc3 commit edilmemiş ön kayıtla durur; çekirdek sentetik (kalibrasyon önce); TEK K1 tanım sağlaması (K2'ye dokunmaz)
Gerçek kuralların keşif sonucuna BAKILMAZ. Çalıştır: python test_bk_qwen.py
"""
import os
import re
import shutil
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "arastirma_cikti", "buyuk_kazanan"))
warnings.filterwarnings("ignore")
import bk_qwen_kural as Q  # noqa: E402

HATA = []


def kontrol(ad, kosul, ek=""):
    print(("  GEÇTİ  " if kosul else "  KALDI  ") + ad + (f"  ({ek})" if ek else ""))
    if not kosul:
        HATA.append(ad)


def _seri(n=200, tohum=1):
    rng = np.random.default_rng(tohum)
    C = 50 * np.exp(np.cumsum(rng.normal(0, 0.03, n)))
    C[150] = C[149] * 1.18          # +%18 sıçrama
    C[170] = C[169] * 1.11          # +%11
    O = C * (1 + rng.normal(0, 0.01, n))
    H = np.maximum(O, C) * (1 + rng.uniform(0, 0.03, n))
    L = np.minimum(O, C) * (1 - rng.uniform(0, 0.03, n))
    V = rng.uniform(1e5, 1e6, n)
    return O, H, L, C, V


def _elle(O, H, L, C, V, t):
    """Ayrı, döngülü elle hesap (geçerli bar = O/H/L/C sonlu)."""
    bar = [(O[i], H[i], L[i], C[i], V[i]) for i in range(t + 1) if all(np.isfinite(x) for x in (O[i], H[i], L[i], C[i]))]
    amp = sum((b[1] - b[2]) / b[3] for b in bar[-60:]) / 60
    yesil = sum(1 for b in bar[-20:] if b[3] > b[0]) / 20
    get = [(bar[k][3] / bar[k - 1][3] - 1, bar[k][4]) for k in range(1, len(bar))]
    g120 = [g for g, _ in get[-120:]]
    up = sum(v for g, v in get[-60:] if g > 0); dn = sum(v for g, v in get[-60:] if g < 0)
    return {"amp60": amp, "green20": yesil, "maxup120": max(g120), "cnt10_120": float(sum(1 for g in g120 if g >= 0.10)), "updown60": up / dn}


def test_ozellik():
    print("1) özellikler elle hesapla")
    O, H, L, C, V = _seri()
    t = 185
    for nan_gun in (None, 160):
        O2, H2, L2, C2, V2 = (x.copy() for x in (O, H, L, C, V))
        if nan_gun:
            for x in (O2, H2, L2, C2):
                x[nan_gun] = np.nan
        a = Q.bkqk_ozellik_tek(O2, H2, L2, C2, V2, t); b = _elle(O2, H2, L2, C2, V2, t)
        for k in b:
            kontrol(f"{k} (NaN gün {nan_gun})", abs(a[k] - b[k]) < 1e-12, f"{a[k]:.6f} / {b[k]:.6f}")
    a = Q.bkqk_ozellik_tek(O, H, L, C, V, t)
    kontrol("maxup120 = +%18 sıçrama", abs(a["maxup120"] - 0.18) < 1e-9)
    kontrol("cnt10_120 >= 2 (iki gömülü sıçrama)", a["cnt10_120"] >= 2)
    k = Q.bkqk_ozellik_tek(O, H, L, C, V, 100)
    kontrol("120 getiri yokken maxup120 / cnt10_120 NaN", np.isnan(k["maxup120"]) and np.isnan(k["cnt10_120"]))
    k = Q.bkqk_ozellik_tek(O, H, L, C, V, 40)
    kontrol("60 bar yokken amp60 / updown60 NaN, green20 dolu", np.isnan(k["amp60"]) and np.isnan(k["updown60"]) and np.isfinite(k["green20"]))


def test_gelecek():
    print("2) geleceğe bakma")
    O, H, L, C, V = _seri(260, 3)
    t = 190
    a = Q.bkqk_ozellik_tek(O, H, L, C, V, t)
    rng = np.random.default_rng(9)
    for x in (O, H, L, C, V):
        x[t + 1:] = x[t + 1:] * rng.uniform(0.2, 5.0, len(x) - t - 1)
    b = Q.bkqk_ozellik_tek(O, H, L, C, V, t)
    kontrol("t sonrası barlar değişince özellikler aynı", all((np.isnan(a[k]) and np.isnan(b[k])) or a[k] == b[k] for k in a))
    # matris yolu (bkqk_ozellik) ile de
    M = {a_: np.stack([x, x * 1.01], axis=1) for a_, x in zip("OHLCV", _seri(260, 4))}
    ol = pd.DataFrame({"j": [0, 1], "t_i": [200, 230], "sg60": [0.04, 0.05]}, index=["A", "B"])
    F1 = Q.bkqk_ozellik(M, ol)
    M2 = {k: v.copy() for k, v in M.items()}
    for v in M2.values():
        v[231:, :] = v[231:, :] * 3.0
        v[201:, 0] = np.nan
    F2 = Q.bkqk_ozellik(M2, ol)
    kontrol("matris yolu: t sonrası değişiklik özellik değiştirmez", np.allclose(F1.fillna(-9).to_numpy(), F2.fillna(-9).to_numpy(), rtol=0, atol=0))
    if os.path.exists(os.path.join(Q.BKQK_AYAR["kesif"], "manifest.json")) and os.environ.get("BKQ_HIZLI") != "1":
        import bk_ortak as BKO
        G = BKO.bk_gelecek_testi(Q.bkqk_ozellik_veri, aile=None, gunluge=False)
        kontrol("bk_gelecek_testi (gerçek paket, 3 kesik): hiçbir sütun reddedilmedi", not G["red"], f"geçen {len(G['gecti'])}, red {list(G['red'])}")


def test_bayrak():
    print("3) bayraklar")
    F = pd.DataFrame({"amp60": [0.065, 0.0651, np.nan, 0.05, 0.05], "sg60": [0.0699, 0.07, 0.05, 0.05, 0.05],
                      "green20": [0.45, 0.46, 0.5, 0.5, 0.55], "maxup120": [0.15, 0.1501, 0.1, 0.1, 0.1],
                      "cnt10_120": [3, 4, 1, 4, 4], "updown60": [1.0, 2.0, 0.5, np.nan, 0.9], "ud_pencere": [1, 1, 1, 1, 1]})
    B = Q.bkqk_bayrak(F)
    kontrol("R1 sınır (<= 0,065)", list(B.R1.iloc[:2]) == [1.0, 0.0] and np.isnan(B.R1.iloc[2]))
    kontrol("R2 sınır (< 0,07)", list(B.R2.iloc[:2]) == [1.0, 0.0])
    kontrol("R3 sınır (<= 0,45)", list(B.R3.iloc[:2]) == [1.0, 0.0])
    kontrol("R4 sınır (<= 0,15)", list(B.R4.iloc[:2]) == [1.0, 0.0])
    oy = Q.bkqk_r5_oy(F)
    kontrol("R5 oy sayısı", list(oy) == [5.0, 1.0, 4.0, 3.0, 3.0], str(list(oy)))
    kontrol("R5: 5/5 -> 1, 1/5 -> 0, amp NaN -> NaN, payda 0 (updown NaN) şart yanlış -> 3/5 -> 0", B.R5.iloc[0] == 1 and B.R5.iloc[1] == 0
            and np.isnan(B.R5.iloc[2]) and B.R5.iloc[3] == 0 and B.R5.iloc[4] == 0)
    F.loc[0, "ud_pencere"] = 0
    kontrol("updown60 penceresi yoksa R5 NaN", np.isnan(Q.bkqk_bayrak(F).R5.iloc[0]))


def _tablo_df():
    sat = []
    for i in range(200):
        R = i < 100; k = i % 100
        if R:
            bk, by = (1, 0) if k < 20 else ((0, 1) if k < 30 else (0, 0))
        else:
            bk, by = (1, 0) if k < 10 else ((0, 1) if k < 30 else (0, 0))
        r60 = 0.6 if bk else (-0.4 if by else 0.05)
        sat.append({"giris": pd.Timestamp(2017 + (i % 2) * 7, 1 + i % 12, 5), "hucre": "K1" if i % 2 == 0 else "K2", "BK": float(bk), "BKy": float(by),
                    "r60": r60, "fark": r60 - 0.01, "sg60": 0.04, "b": 1.0 if R else 0.0})
    return pd.DataFrame(sat)


def test_olculer():
    print("4) NET / KAT / UÇ-PAY / para bilinen tabloda")
    D = _tablo_df()
    H = Q.bkqk_hazir(D); W = Q.bkqk_W(H, 200, np.random.default_rng(1))
    T = Q.bkqk_tablo(H, D.b.to_numpy(), W)["birlesik"]
    kontrol("NET_R = (0,20-0,10)-(0,10-0,20) = 0,20", abs(T["NET"] - 0.20) < 1e-12, f"{T['NET']}")
    kontrol("KAT_R = 2", abs(T["KAT"] - 2.0) < 1e-12)
    kontrol("KAT_BKy = 0,5", abs(T["KAT_BKy"] - 0.5) < 1e-12)
    kontrol("UÇ-PAY = 20/30 - 10/30", abs(T["UC"] - (20 / 30 - 10 / 30)) < 1e-12)
    pr = (20 * 0.6 + 10 * -0.4 + 70 * 0.05) / 100 - (10 * 0.6 + 20 * -0.4 + 70 * 0.05) / 100
    kontrol("para r60 farkı", abs(T["para_r60"] - pr) < 1e-12 and abs(T["para_fark"] - pr) < 1e-12)
    kontrol("mekanik NET = 0 (aynı sg60)", abs(T["mek_NET"]) < 1e-12)
    kontrol("kapsama 0,5; n 100 / 100", T["kapsama"] == 0.5 and T["n_R"] == 100 and T["n_dis"] == 100)


def _sentetik(rng, etki, n_ay=108, n=60):
    sat = []
    for a in range(n_ay):
        yil = 2016 + a // 12; ay = 1 + a % 12
        for _ in range(n):
            sg = rng.uniform(0.03, 0.08); f = rng.random() < 0.3
            pbk = 0.08 + (etki if f else 0.0); pby = 0.08
            u = rng.random()
            bk, by = (1.0, 0.0) if u < pbk else ((0.0, 1.0) if u < pbk + pby else (0.0, 0.0))
            sat.append({"giris": pd.Timestamp(yil, ay, 10), "hucre": "K1" if yil <= 2022 else "K2", "BK": bk, "BKy": by,
                        "r60": 0.6 if bk else (-0.4 if by else 0.0), "fark": 0.0, "sg60": sg, "b": float(f)})
    return pd.DataFrame(sat)


def test_karar():
    print("5) KARAR-1 / KARAR-2")
    rng = np.random.default_rng(5)
    aday_etki = aday_yok = 0; n_yok = 100
    for t in range(n_yok):
        for etki, say in ((0.10, "e"), (0.0, "y")):
            if say == "e" and t >= 5:
                continue
            D = _sentetik(rng, etki)
            H = Q.bkqk_hazir(D); W = Q.bkqk_W(H, 1000, np.random.default_rng(t))
            e = Q.bkqk_karar1(Q.bkqk_tablo(H, D.b.to_numpy(), W, tam=False))
            if say == "e":
                aday_etki += e == "ADAY"
            else:
                aday_yok += e == "ADAY"
    kontrol("gömülü +10 puan: 5/5 ADAY", aday_etki == 5, f"{aday_etki}/5")
    kontrol("etkisiz: ADAY oranı <= %5 (tek yanlı %1 kuralı; 100 tekrar)", aday_yok / n_yok <= 0.05, f"{aday_yok}/{n_yok}")
    D = _sentetik(np.random.default_rng(6), 0.10)
    H = Q.bkqk_hazir(D); W = Q.bkqk_W(H, 1000, np.random.default_rng(2))
    K2 = Q.bkqk_katman(H, D.b.to_numpy(), Q.bkqk_katman_esik(D.sg60.to_numpy()), W["birlesik"])
    beklenen = sum(k["n_R"] * k["n_dis"] / (k["n_R"] + k["n_dis"]) * k["NET"] for k in K2["katmanlar"]) / \
        sum(k["n_R"] * k["n_dis"] / (k["n_R"] + k["n_dis"]) for k in K2["katmanlar"])
    kontrol("KARAR-2 katman ağırlıklı NET elle hesapla eşit", abs(K2["NET_katman"] - beklenen) < 1e-12)
    kontrol("KARAR-2 gömülü etkide VAR", K2["etiket"] == "VAR", K2["etiket"])
    # hücre anlamlı ters -> ADAY olmaz
    T = {"birlesik": {"NET_q01": 0.01, "NET95": [0.02, 0.08]}, "K1": {"n_R": 50, "n_dis": 500, "NET95": [-0.2, -0.01]},
         "K2": {"n_R": 50, "n_dis": 500, "NET95": [0.05, 0.2]}}
    kontrol("hücre anlamlı ters (n>=30) -> ADAY değil", Q.bkqk_karar1(T) != "ADAY")
    T["K1"]["n_R"] = 20
    kontrol("ters hücre n < 30 -> ADAY", Q.bkqk_karar1(T) == "ADAY")
    T = {"birlesik": {"NET_q01": -0.03, "NET95": [-0.02, 0.029]}}
    kontrol("üst uç < 0,03 -> TUTMADI", Q.bkqk_karar1(T) == "TUTMADI")
    T = {"birlesik": {"NET_q01": -0.03, "NET95": [-0.02, 0.031]}}
    kontrol("aksi -> ÖLÇÜLEMEDİ", Q.bkqk_karar1(T) == "ÖLÇÜLEMEDİ")


def test_mekanik():
    print("6) mekanik beklenti")
    rng = np.random.default_rng(3); s = 0.05; T = 60
    r = np.exp(s * np.sqrt(T) * rng.standard_normal(400000) - s * s * T / 2) - 1
    pbk, pby = Q.bkqk_mekanik(np.array([s]), T)
    kontrol("p_BK formül ~ Monte Carlo", abs(pbk[0] - (r >= 0.5).mean()) < 0.003, f"{pbk[0]:.4f} / {(r >= 0.5).mean():.4f}")
    kontrol("p_BKy formül ~ Monte Carlo", abs(pby[0] - (r <= -1 / 3).mean()) < 0.003, f"{pby[0]:.4f} / {(r <= -1 / 3).mean():.4f}")
    kontrol("sıfır aritmetik sürüklenme", abs(r.mean()) < 0.003)


def test_kapi():
    print("7) ön kayıt kapısı")
    try:
        Q.bkqk_onkayit_kapisi("/nonexistent/BK_QWEN_ON_KAYIT.md"); kontrol("dosya yok -> durur", False)
    except Q.BKQKHata:
        kontrol("dosya yok -> durur", True)
    d = tempfile.mkdtemp()
    try:
        y = os.path.join(d, "ON_KAYIT.md")
        shutil.copy(Q.BKQK_AYAR["onkayit"], y)
        try:
            Q.bkqk_onkayit_kapisi(y); kontrol("git'e işlenmemiş -> durur", False)
        except Q.BKQKHata as e:
            kontrol("git'e işlenmemiş -> durur", "işlenmemiş" in str(e), str(e)[:80])
    finally:
        shutil.rmtree(d, ignore_errors=True)


def test_kor48():
    print("8) KÖR-48 tanım sağlaması")
    if not os.path.exists(os.path.join(Q.BKQK_AYAR["kesif"], "olaylar.pkl")) or not os.path.exists(Q.BKQK_AYAR["anahtar"]):
        print("  ATLANDI (paket yok)"); return
    V = Q.bkqk_veri()
    ids = [v["olay_id"] for v in V["kor"].values()]
    X = Q.bkqk_satir({"R": V["R"].loc[ids], "M": V["M"], "kor": V["kor"]})
    S = Q.bkqk_sagla(X, V["kor"])
    kontrol("Qwen sayıları birebir (R1, sg60>=0,07, R3, R4, R5)", S["tuttu"], str(S["fark"]))


def test_surec():
    print("9) çakışma kapısı / e-posta")
    try:
        Q._cakisma_kontrol_bkqk(); kontrol("çakışma kapısı temiz yüklemede geçer", True)
    except RuntimeError:
        kontrol("çakışma kapısı temiz yüklemede geçer", False)
    g = Q.__dict__
    once = dict(Q._CK_ONCE_BKQK); once["bkqk_tablo"] = -1
    try:
        Q._cakisma_kontrol_bkqk(_once=once); kontrol("ezilen ad yakalanır", False)
    except RuntimeError:
        kontrol("ezilen ad yakalanır", "bkqk_tablo" in g)
    ep = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    for f in (os.path.abspath(Q.__file__), os.path.abspath(__file__), Q.BKQK_AYAR["onkayit"]):
        kontrol(f"e-posta yok: {os.path.basename(f)}", not ep.search(open(f, encoding="utf-8").read()))


def test_ek1():
    print("10) EK-1 ay katmanlı")
    # elle: iki ay; ay1: R 10 olay (BK 4, BKy 1), dışı 30 (BK 3, BKy 6); ay2: R 20 (BK 2, BKy 2), dışı 20 (BK 1, BKy 5)
    sat = []
    def ekle(ay, R, n, bk, by):
        for i in range(n):
            b_, y_ = (1.0, 0.0) if i < bk else ((0.0, 1.0) if i < bk + by else (0.0, 0.0))
            sat.append({"giris": pd.Timestamp(2018, ay, 3), "hucre": "K1", "BK": b_, "BKy": y_, "r60": 0.6 if b_ else (-0.4 if y_ else 0.0),
                        "fark": 0.1 if R else 0.0, "sg60": 0.04, "b": 1.0 if R else 0.0})
    ekle(1, True, 10, 4, 1); ekle(1, False, 30, 3, 6); ekle(2, True, 20, 2, 2); ekle(2, False, 20, 1, 5)
    D = pd.DataFrame(sat); H = Q.bkqk_hazir(D); W = Q.bkqk_W(H, 200, np.random.default_rng(1))
    T = Q.bkqk_tablo2(H, D.b.to_numpy(), W)["birlesik"]
    w1, w2 = 10 * 30 / 40, 20 * 20 / 40
    d1 = (0.4 - 0.1) - (0.1 - 0.2); d2 = (0.1 - 0.1) - (0.05 - 0.25)
    kontrol("ay katmanlı NET elle", abs(T["NET"] - (w1 * d1 + w2 * d2) / (w1 + w2)) < 1e-12, f"{T['NET']}")
    mh = (4 * 30 / 40 + 2 * 20 / 40) / (3 * 10 / 40 + 1 * 20 / 40)
    kontrol("MH KAT_R elle", abs(T["KAT"] - mh) < 1e-12, f"{T['KAT']} / {mh}")
    mhy = (1 * 30 / 40 + 2 * 20 / 40) / (6 * 10 / 40 + 5 * 20 / 40)
    kontrol("MH KAT_BKy elle", abs(T["KAT_BKy"] - mhy) < 1e-12)
    u1, u0 = (5, 9), (4, 6)
    du = [4 / 5 - 3 / 9, 2 / 4 - 1 / 6]; wu = [5 * 9 / 14, 4 * 6 / 10]
    kontrol("ay katmanlı UÇ-PAY elle", abs(T["UC"] - (wu[0] * du[0] + wu[1] * du[1]) / sum(wu)) < 1e-12)
    kontrol("para eşli fark ay katmanlı = 0,10", abs(T["para_fark"] - 0.10) < 1e-12)
    # ay bileşimi: kapsama ve taban dengesi aydan aya değişiyor; bayrak ay içinde sonuçtan bağımsız
    rng = np.random.default_rng(21); sat = []
    for a in range(60):
        taban = 0.04 if a % 2 else 0.16; kap = 0.8 if a % 2 else 0.2
        for _ in range(80):
            u = rng.random()
            bk, by = (1.0, 0.0) if u < taban else ((0.0, 1.0) if u < 0.20 else (0.0, 0.0))
            sat.append({"giris": pd.Timestamp(2016 + a // 12, 1 + a % 12, 3), "hucre": "K1", "BK": bk, "BKy": by, "r60": 0.0, "fark": 0.0,
                        "sg60": 0.04, "b": float(rng.random() < kap)})
    D = pd.DataFrame(sat); H = Q.bkqk_hazir(D); W = Q.bkqk_W(H, 100, np.random.default_rng(2))
    havuz, kat = [], []
    taban_ = np.argsort(H["kod"], kind="stable"); b0 = D.b.to_numpy()
    for t in range(40):
        o = np.lexsort((rng.random(len(D)), H["kod"])); P = np.empty_like(b0); P[taban_] = b0[o]
        havuz.append(Q.bkqk_tablo(H, P, W, tam=False)["birlesik"]["NET"]); kat.append(Q.bkqk_tablo2(H, P, W, tam=False)["birlesik"]["NET"])
    kontrol("ay içi karıştırma: havuzlanmış NET yanlı (|ort| > 3 puan)", abs(np.mean(havuz)) > 0.03, f"{np.mean(havuz):+.4f}")
    kontrol("ay içi karıştırma: ay katmanlı NET yanlısız (|ort| < 0,5 puan)", abs(np.mean(kat)) < 0.005, f"{np.mean(kat):+.4f}")


def test_paket2():
    """bk_qwen_paket2: pencere kesimi, ölçekleme, sızıntı kapıları (sentetik)."""
    import bk_qwen_paket2 as P2
    O, H, L, C, V = _seri(400, tohum=7)
    O, H, L, C, V = (x.copy() for x in (O, H, L, C, V))
    C[100] = np.nan                                   # geçersiz bar atlanır
    t = 300
    p = P2.bkq2_pencere(O, H, L, C, V, t, 249)
    gec = [i for i in range(t + 1) if np.isfinite(C[i])][-250:]
    kontrol("P2 pencere 250 geçerli bar, bar -249..0", len(p["bar"]) == 250 and p["bar"][0] == -249 and p["bar"][-1] == 0)
    kontrol("P2 pencere satırları = son 250 geçerli satır, max = t", list(p["satir"]) == gec and int(p["satir"].max()) == t)
    kontrol("P2 bar 0 kapanışı 100", abs(p["c"][-1] - 100.0) < 1e-12)
    r_ham = C[gec][1:] / C[gec][:-1] - 1
    r_pen = p["c"][1:] / p["c"][:-1] - 1
    kontrol("P2 ölçekleme oranları korur", np.allclose(r_ham, r_pen) and np.allclose((H[gec] - L[gec]) / C[gec], (p["h"] - p["l"]) / p["c"]))
    kontrol("P2 dv = C x V / 1000", np.allclose(p["dv"], C[gec] * V[gec] / 1000))
    # bölünme: fiyat / 2, adet x 2 -> ölçekli fiyat ve dv aynı
    p2 = P2.bkq2_pencere(O / 2, H / 2, L / 2, C / 2, V * 2, t, 249)
    kontrol("P2 bölünmeye duyarsız (fiyat ve dv)", np.allclose(p["c"], p2["c"]) and np.allclose(p["dv"], p2["dv"]))
    # gelecek: t sonrası değişince pencere aynı
    C2 = C.copy(); C2[t + 1:] *= 3
    p3 = P2.bkq2_pencere(O, H, L, C2, V, t, 249)
    kontrol("P2 t sonrası barlar pencereyi değiştirmez", np.array_equal(p["c"], p3["c"]))
    kontrol("P2 kısa geçmiş: daha az bar", len(P2.bkq2_pencere(O, H, L, C, V, 50, 249)["bar"]) == 51)
    C3 = C.copy(); C3[t] = np.nan
    kontrol("P2 sinyal günü geçersizse pencere yok", P2.bkq2_pencere(O, H, L, C3, V, t, 249) is None)
    y = P2._bkq2_yuvarla(np.array([123.456789, 0.00123456789, 98765.4321, 0.0]), 5)
    kontrol("P2 5 anlamlı basamak", np.allclose(y, [123.46, 0.0012346, 98765.0, 0.0]))
    # sızıntı kapıları
    E = pd.DataFrame({"event_id": [1, 2], "kind": ["wind", "control"], "signal_date": ["2022-12-29", "2022-06-01"],
                      "entry_date": ["2022-12-30", "2022-06-02"]})
    def w(eid, bars, c0=100.0):
        return pd.DataFrame({"event_id": eid, "bar": bars, "o": 1.0, "h": 1.0, "l": 1.0, "c": [1.0] * (len(bars) - 1) + [c0], "dv": 1})
    W = {"wind": w(1, [-2, -1, 0]), "control": w(2, [-1, 0])}
    kontrol("P2 kapı temiz veride geçer", P2.bkq2_sizinti_kapisi(E, W)["tuttu"])
    def durur(E_, W_):
        try:
            P2.bkq2_sizinti_kapisi(E_, W_)
            return False
        except P2.BKQ2Hata:
            return True
    E1 = E.copy(); E1.loc[0, "signal_date"] = "2023-01-03"
    E2 = E.copy(); E2.loc[0, "entry_date"] = "2023-01-03"
    kontrol("P2 kapı: 2023 sinyali durdurur", durur(E1, W))
    kontrol("P2 kapı: 2023 girişi durdurur", durur(E2, W))
    kontrol("P2 kapı: bar > 0 durdurur", durur(E, {"wind": w(1, [-1, 0, 1]), "control": W["control"]}))
    kontrol("P2 kapı: bar 0 c != 100 durdurur", durur(E, {"wind": w(1, [-1, 0], 99.0), "control": W["control"]}))
    kontrol("P2 kapı: eksik event_id durdurur", durur(E, {"wind": w(1, [-1, 0]), "control": w(3, [-1, 0])}))
    kontrol("P2 kapı: olay_id sütunu durdurur", durur(E.assign(olay_id="x"), W))
    # olay seçimi: K2, sınır dışı, mühürlü, r60 > 20 kontrol atılır
    R = pd.DataFrame({"olay_id": ["a", "b", "c", "d", "e", "f"], "tur": ["ruzgar", "ruzgar", "kontrol", "kontrol", "ruzgar", "ruzgar"],
                      "hucre": ["K1", "K2", "K1", "K1", "K1", "K1"],
                      "tarih": pd.to_datetime(["2020-01-02", "2023-01-03", "2020-01-02", "2020-01-02", "2022-12-30", "2021-05-05"]),
                      "giris": pd.to_datetime(["2020-01-03", "2023-01-04", "2020-01-03", "2020-01-03", "2023-01-03", "2021-05-06"]),
                      "r60": [0.1, 0.1, 25.0, 0.2, 0.1, 0.3], "sembol": list("ABCDEF")})
    X, say = P2.bkq2_olaylar(R, {"f"})
    kontrol("P2 olay seçimi (K1, sınır, mühürlü, r60 > 20 kontrol)", sorted(X.olay_id) == ["a", "d"] and say["sinir_disi_atilan"] == 1
            and say["muhurlu_set_cikarilan"] == 1 and say["kontrol_r60_20_ustu_atilan"] == 1)
    try:
        P2.bkq2_yaz(os.path.join(KOK, "gecici_cikti_deneme"))
        kontrol("P2 repo içi çıktı durur", False)
    except P2.BKQ2Hata:
        kontrol("P2 repo içi çıktı durur", not os.path.exists(os.path.join(KOK, "gecici_cikti_deneme")))


def test_tek():
    """bk_qwen_paket2 'tek': xz gömme + geri okuma + Content_Types + ZIP zamanı + kapılar + repo içi çıktı (sentetik)."""
    import lzma
    import zipfile
    import bk_qwen_paket2 as P2
    d = tempfile.mkdtemp()
    try:
        E = pd.DataFrame({"event_id": [3, 7], "kind": ["wind", "wind"], "signal_date": ["2021-03-01", "2022-12-29"],
                          "entry_date": ["2021-03-02", "2022-12-30"], "class": ["NONE", "BIG_WINNER"]})
        W = pd.DataFrame({"event_id": [3, 3, 7, 7, 7], "bar": [-1, 0, -2, -1, 0], "o": [99.5, 100.2, 0.0012346, 98.0, 101.0],
                          "h": [101.0, 101.0, 0.0013, 99.0, 102.0], "l": [98.0, 99.0, 0.0011, 97.0, 99.5], "c": [99.0, 100.0, 0.0012, 98.5, 100.0],
                          "dv": pd.array([12, 0, None, 5, 7], dtype="Int64")})
        yol = os.path.join(d, "t.xlsx")
        P2._bkq2_xlsx(yol, ["OKU satırı"], E)
        veri = lzma.compress(P2.bkq2_csv_metin(W), preset=6)
        P2.bkq2_zip_gom(yol, veri)
        P2.bkq2_zip_gom(yol, veri)                     # ikinci gömme: tek üye, tek Default
        Wr, _ = P2.bkq2_tek_oku_veri(yol)
        kontrol("TEK gömülü veri geri okunur (birebir)", Wr.equals(W.astype({"dv": "Int64"})) or Wr.astype({"dv": "Int64"}).equals(W))
        with zipfile.ZipFile(yol) as z:
            ct = z.read("[Content_Types].xml").decode("utf-8")
            ad = [i.filename for i in z.infolist()]
            kontrol("TEK Content_Types xz Default tek kez", ct.count('Extension="xz"') == 1)
            kontrol("TEK üye tek ve ZIP_STORED", ad.count(P2.BKQ2_TEK["uye"]) == 1 and z.getinfo(P2.BKQ2_TEK["uye"]).compress_type == zipfile.ZIP_STORED)
            kontrol("TEK ZIP zamanları sabit", all(i.date_time == P2.BKQ2_TEK["zip_zaman"] for i in z.infolist()))
        from openpyxl import load_workbook
        wb = load_workbook(yol, read_only=True)
        kontrol("TEK openpyxl açar (OKU, EVENTS)", wb.sheetnames == ["OKU", "EVENTS"] and wb["EVENTS"].max_row == 3)
        wb.close()
        kontrol("TEK kapı temiz veride geçer", P2.bkq2_sizinti_kapisi(E, {"wind": Wr})["tuttu"])
        def durur(E_, W_):
            try:
                P2.bkq2_sizinti_kapisi(E_, {"wind": W_})
                return False
            except P2.BKQ2Hata:
                return True
        W2 = Wr.copy(); W2.loc[4, "bar"] = 1
        E2 = E.copy(); E2.loc[1, "signal_date"] = "2023-01-02"
        kontrol("TEK kapı: bar > 0 durdurur", durur(E, W2))
        kontrol("TEK kapı: 2023 sinyali durdurur", durur(E2, Wr))
        try:
            P2.bkq2_tek(os.path.join(KOK, "gecici_tek_deneme"))
            kontrol("TEK repo içi çıktı durur", False)
        except P2.BKQ2Hata:
            kontrol("TEK repo içi çıktı durur", not os.path.exists(os.path.join(KOK, "gecici_tek_deneme")))
        try:
            P2.bkq2_tek(d, parca=3)
            kontrol("TEK --parca yalnız 2", False)
        except P2.BKQ2Hata:
            kontrol("TEK --parca yalnız 2", True)
        except Exception as e:  # noqa: BLE001
            kontrol("TEK --parca yalnız 2", False, str(e))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def test_tur2():
    """2. TUR: Qwen'in üç kuralı (clv60, hhi60, gecelik pay) — özellik, bayrak, geleceğe bakma, karıştırma, karar, kapı, çekirdek (sentetik)."""
    print("13) 2. tur")
    A = Q.BKQK2_AYAR
    # elle: 130 bar; ayrı döngü
    rng = np.random.default_rng(5); n = 130
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n))); o = c * (1 + rng.normal(0, 0.01, n))
    h = np.maximum(o, c) * (1 + rng.uniform(0, 0.02, n)); lo = np.minimum(o, c) * (1 - rng.uniform(0, 0.02, n))
    dv = rng.integers(0, 50, n).astype(float); dv[-3] = np.nan
    h[-5] = lo[-5] = c[-5] = o[-5]                      # h == l barı
    F = Q.bkqk2_ozellik_pencere(o, h, lo, c, dv)
    clv = sum(((c[i] - lo[i]) / (h[i] - lo[i]) if h[i] > lo[i] else 0.0) for i in range(n - 60, n)) / 60
    dd = [0.0 if not np.isfinite(dv[i]) or dv[i] <= 0 else dv[i] for i in range(n - 60, n)]; S = sum(dd)
    hhi = sum((x / S) ** 2 for x in dd)
    on = sum(np.log(o[i] / c[i - 1]) for i in range(n - 120, n)); inn = sum(np.log(c[i] / o[i]) for i in range(n - 120, n))
    kontrol("T2 clv60 elle (h == l -> 0)", abs(F["clv60"] - clv) < 1e-12, f"{F['clv60']:.6f} / {clv:.6f}")
    kontrol("T2 hhi60 elle (dv NaN / 0 -> 0)", abs(F["hhi60"] - hhi) < 1e-12)
    kontrol("T2 gecelik pay elle (bar -119..0, c[-120] kullanılır)", abs(F["ovr120"] - on / (abs(on) + abs(inn))) < 1e-12)
    # kısa pencere: 50 bar -> mevcut barlarla; ilk gecelik terim atlanır
    k = 50; Fk = Q.bkqk2_ozellik_pencere(o[-k:], h[-k:], lo[-k:], c[-k:], dv[-k:])
    on_k = sum(np.log(o[i] / c[i - 1]) for i in range(n - k + 1, n)); in_k = sum(np.log(c[i] / o[i]) for i in range(n - k, n))
    clv_k = sum(((c[i] - lo[i]) / (h[i] - lo[i]) if h[i] > lo[i] else 0.0) for i in range(n - k, n)) / k
    kontrol("T2 kısa pencere: gecelik ilk terim atlanır", abs(Fk["ovr120"] - on_k / (abs(on_k) + abs(in_k))) < 1e-12)
    kontrol("T2 kısa pencere: clv60 mevcut barlarla", abs(Fk["clv60"] - clv_k) < 1e-12)
    # dv hepsi 0 / NaN -> hhi NaN -> R2 YANLIŞ; R1 ayrı
    F0 = Q.bkqk2_ozellik_pencere(o, h, lo, c, np.where(np.arange(n) % 2, 0.0, np.nan))
    B0 = Q.bkqk2_bayrak(pd.DataFrame([{**F0, "clv60": 0.9}]))
    kontrol("T2 dv toplamı 0 -> hhi NaN, R2 = 0, R1 = 1", np.isnan(F0["hhi60"]) and B0.R2[0] == 0.0 and B0.R1[0] == 1.0)
    # eşik sınırları ve pencere yok
    Fx = pd.DataFrame({"clv60": [0.55, 0.5499, 0.55, np.nan], "hhi60": [0.03, 0.01, 0.0301, 0.01], "ovr120": [0.60, 0.5999, np.nan, 0.7],
                       "n_bar": [100, 100, 100, np.nan]})
    Bx = Q.bkqk2_bayrak(Fx)
    kontrol("T2 bayrak sınırları (>=, <=; NaN -> 0; pencere yok -> NaN)",
            list(Bx.R1[:3]) == [1.0, 0.0, 1.0] and list(Bx.R2[:3]) == [1.0, 0.0, 0.0] and list(Bx.R3[:3]) == [1.0, 0.0, 0.0] and Bx.iloc[3].isna().all())
    kontrol("T2 dvp paket yuvarlaması (0,07 -> 7,0 evren dışı)", Q.bkqk2_dvp(0.07) == 7.0 and not (Q.bkqk2_dvp(0.07) < A["dvp_ust"]) and Q.bkqk2_dvp(0.069994) < 7.0)
    # geleceğe bakma: üreteç penceresi ve tablo yolu
    O, H, L, C, V = _seri(300, tohum=9); t = 250
    M = {a: x.reshape(-1, 1).copy() for a, x in zip("OHLCV", (O, H, L, C, V))}
    p1 = Q.bkqk2_pencere_uret(M, 0, t)
    M2 = {a: x.copy() for a, x in M.items()}
    for a in "OHLC":
        M2[a][t + 1:, 0] *= 1.7
    M2["V"][t + 1:, 0] *= 9
    p2 = Q.bkqk2_pencere_uret(M2, 0, t)
    f1 = Q.bkqk2_ozellik_pencere(p1["o"], p1["h"], p1["l"], p1["c"], p1["dv"]); f2 = Q.bkqk2_ozellik_pencere(p2["o"], p2["h"], p2["l"], p2["c"], p2["dv"])
    kontrol("T2 t sonrası barlar özelliği değiştirmez (üreteç)", f1 == f2 and int(p1["satir"].max()) == t and abs(p1["c"][-1] - 100) < 1e-9)
    Wt = pd.DataFrame({"event_id": 1, "bar": p1["bar"], "o": p1["o"], "h": p1["h"], "l": p1["l"], "c": p1["c"], "dv": p1["dv"]})
    Wg = pd.concat([Wt, pd.DataFrame({"event_id": 1, "bar": [1, 2], "o": [500.0, 1.0], "h": [900.0, 2.0], "l": [1.0, 0.5], "c": [800.0, 0.6], "dv": [1e9, 1e9]})])
    ft, fg = Q.bkqk2_ozellik_tablo(Wt).loc[1].to_dict(), Q.bkqk2_ozellik_tablo(Wg).loc[1].to_dict()
    kontrol("T2 tablo yolu bar > 0 satırlarını okumaz", ft == fg and abs(ft["clv60"] - f1["clv60"]) < 1e-12)
    # ay içi karıştırma: ay başına kural içi sayısı korunur
    kod = np.repeat(np.arange(6), 25); Bm = (np.random.default_rng(3).random((150, 3)) < 0.3).astype(float); Bm[5, 0] = np.nan
    P = Q.bkqk2_ay_karistir(kod, Bm, np.random.default_rng(4))
    kontrol("T2 ay içi karıştırma kural içi sayısını korur",
            all(np.nansum(P[kod == a], axis=0).tolist() == np.nansum(Bm[kod == a], axis=0).tolist() for a in range(6)) and np.isnan(P).sum() == 1
            and not np.array_equal(np.nan_to_num(P), np.nan_to_num(Bm)))
    # karar sınırları
    def T(q, lo_, hi, hucre=None):
        d = {"birlesik": {"n_R": 100, "n_dis": 900, "NET_qalfa": q, "NET95": [lo_, hi]}}
        d.update(hucre or {})
        return d
    ters = {"2023": {"n_R": 30, "n_dis": 30, "NET95": [-0.2, -0.001]}}
    ters_az = {"2023": {"n_R": 29, "n_dis": 300, "NET95": [-0.2, -0.001]}}
    kontrol("T2 karar: alt uç > 0 -> ADAY", Q.bkqk2_karar(T(0.001, 0.01, 0.1)) == "ADAY")
    kontrol("T2 karar: alt uç = 0 -> ADAY değil", Q.bkqk2_karar(T(0.0, 0.01, 0.1)) == "ÖLÇÜLEMEDİ")
    kontrol("T2 karar: n >= 30 ters hücre -> ADAY değil", Q.bkqk2_karar(T(0.01, 0.02, 0.1, ters)) == "ÖLÇÜLEMEDİ")
    kontrol("T2 karar: n < 30 ters hücre sayılmaz", Q.bkqk2_karar(T(0.01, 0.02, 0.1, ters_az)) == "ADAY")
    kontrol("T2 karar: üst uç < +3 -> TUTMADI", Q.bkqk2_karar(T(-0.05, -0.04, 0.0299)) == "TUTMADI")
    kontrol("T2 karar: üst uç = +3 -> ÖLÇÜLEMEDİ", Q.bkqk2_karar(T(-0.05, -0.04, 0.03)) == "ÖLÇÜLEMEDİ")
    kontrol("T2 alfa = 0,05 / 3", abs(A["alfa"] - 0.0166667) < 1e-6)
    # kapı: ön kayıt yok / git'e işlenmemiş -> durur
    try:
        Q.bkqk2_olc3_kapisi("/nonexistent/BK_QWEN2_ON_KAYIT.md"); kontrol("T2 olc3 ön kayıt yok -> durur", False)
    except Q.BKQKHata:
        kontrol("T2 olc3 ön kayıt yok -> durur", True)
    d = tempfile.mkdtemp()
    try:
        y = os.path.join(d, "BK_QWEN2_ON_KAYIT.md")
        kaynak = A["onkayit"] if os.path.isfile(A["onkayit"]) else Q.BKQK_AYAR["onkayit"]
        shutil.copy(kaynak, y)
        eski = A["onkayit"]; A["onkayit"] = y
        try:
            Q.bkqk2_olc3(); kontrol("T2 olc3 commit edilmemiş ön kayıtla durur", False)
        except Q.BKQKHata as e:
            kontrol("T2 olc3 commit edilmemiş ön kayıtla durur", "işlenmemiş" in str(e), str(e)[:70])
        finally:
            A["onkayit"] = eski
        # çekirdek, sentetik: kalibrasyon json'u sonuçtan ÖNCE yazılır; gömülü büyük etki ADAY
        rng = np.random.default_rng(8); sat = []
        for a in range(24):
            for i in range(70):
                b1 = float(rng.random() < 0.2); u = rng.random()
                pbk = 0.30 if b1 else 0.08
                bk, by = (1.0, 0.0) if u < pbk else ((0.0, 1.0) if u < pbk + 0.08 else (0.0, 0.0))
                sat.append({"tur": "ruzgar" if i < 60 else "kontrol", "giris": pd.Timestamp(2023 + a // 12, 1 + a % 12, 5),
                            "tarih": pd.Timestamp(2023 + a // 12, 1 + a % 12, 4), "sg60": 0.03 + 0.05 * rng.random(), "r60": 0.0, "fark": 0.1 * b1,
                            "BK": bk, "BKy": by, "R1": b1, "R2": b1 * float(rng.random() < 0.7), "R3": float(rng.random() < 0.25),
                            "clv60": rng.random(), "hhi60": rng.random(), "ovr120": rng.random(), "n_bar": 250.0, "muhurlu": bool(rng.random() < 0.05)})
        X2 = pd.DataFrame(sat); X2["dvp"] = Q.bkqk2_dvp(X2.sg60.to_numpy()); X2.index = [f"e{i}" for i in range(len(X2))]
        X1 = X2.copy(); X1["giris"] = X1.giris - pd.DateOffset(years=4); X1["tarih"] = X1.tarih - pd.DateOffset(years=4); X1.index = [f"k{i}" for i in range(len(X1))]
        X1 = X1[X1.tur == "ruzgar"]
        ck = {"kalib": os.path.join(d, "k.json"), "sonuc": os.path.join(d, "s.json"), "rapor": os.path.join(d, "r.md"), "satir": os.path.join(d, "z.pkl")}
        sag = {"olculecek": ["R1", "R2", "R3"], "tuttu": True}
        J = Q.bkqk2_cekirdek({"sentetik": True}, sag, X2, X1, ck, B=200, kalib_tekrar=(20, 10), auc_B=30)
        kontrol("T2 çekirdek: dosyalar yazıldı", all(os.path.isfile(v) for v in ck.values()))
        kontrol("T2 çekirdek: kalibrasyon sonuçtan önce", os.path.getmtime(ck["kalib"]) <= os.path.getmtime(ck["sonuc"]))
        kontrol("T2 çekirdek: gömülü etki (R1 +22 puan) ADAY", J["okuma"]["R1"]["ham"] == "ADAY", str(J["okuma"]["R1"]))
        kontrol("T2 çekirdek: etkisiz R3 ADAY değil", J["okuma"]["R3"]["ham"] != "ADAY", str(J["okuma"]["R3"]))
        kontrol("T2 çekirdek: yıl hücreleri 2023 / 2024", {"2023", "2024"} <= set(J["ana"]["R1"]))
        kontrol("T2 çekirdek: öz denetim tuttu", J["oz_denetim"]["tuttu"])
        kontrol("T2 çekirdek: R1 ve R2 birlikte -> tek mekanizma notu", ("not" in J["okuma"]) == (J["okuma"]["R1"]["KARAR"] == "ADAY" and J["okuma"]["R2"]["KARAR"] == "ADAY"))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    # gerçek TEK dosyası varsa: K1 tanım sağlaması (dosya yolu; K2'ye dokunmaz)
    if os.path.isfile(A["tek"]):
        S = Q.bkqk2_sagla(uretec=False)
        kontrol("T2 TEK K1 tanım sağlaması birebir (evren, R1, R2, R3)", S["tuttu"], str({k: v["durum"] for k, v in S["kural"].items()}))
    else:
        print("  ATLANDI (TEK dosyası yok)")


if __name__ == "__main__":
    for f in (test_ozellik, test_gelecek, test_bayrak, test_olculer, test_karar, test_mekanik, test_kapi, test_kor48, test_surec, test_ek1, test_paket2, test_tek, test_tur2):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            kontrol(f"{f.__name__} istisna", False, f"{type(e).__name__}: {e}")
    print("\nSONUÇ:", "HEPSİ GEÇTİ" if not HATA else f"{len(HATA)} KALDI: {HATA}")
    sys.exit(1 if HATA else 0)
