"""test_bk — arastirma_cikti/buyuk_kazanan/bk_ortak.py testleri (BK büyük kazanan anatomisi ortak altyapısı).

1) sentetik POZİTİF: UÇ'ta BK olasılığı 2 kat gömülü özellik S1-S4'ten >= %80 denemede geçer
2) sentetik NEGATİF-1: rastgele özellik, 200 denemede p_KAT <= 0,05 oranı %2-%9 (sentetik olaylar VE gerçek keşif olayları)
3) sentetik NEGATİF-2: yalnız oynaklık taşıyan özellik (BK ve BKy birlikte; NET 0): KAT > 1, S2 ve S2+S4 geçme <= %10
4) gelecek testi: t+5 kapanışı ve sonuç sütunu kullanan özellik reddedilir; temiz özellik geçer
5) mühür kapısı: BK_DOGRULAMA yok / ön kayıt commit'i yok -> hata
6) ön liste: ikinci yazım hata; ön listede olmayan / gelecek testinden geçmemiş / değeri farklı özellik değerlendirilemez; tam akış (rastgele özellik)
7) keşif paketinde 2025-03-31 sonrası bar / satır yok; keşif olaylarında giriş > 2024-12-31 yok; dosya sha'ları manifest'le aynı
8) olay sayıları rb_satir.pkl'den bağımsız sayımla eşit; r60 50 keşif + 50 kontrol olayında matristen bağımsız yeniden hesapla eşit (1e-6)
9) çakışma kapısı; e-posta / anahtar taraması
Gerçek bir özelliğin sonuçla ilişkisine BAKILMAZ (yalnız rastgele / sentetik özellik). Günlük ve ön liste geçici dizine yazılır.
Çalıştır: python test_bk.py   (paket: /root/.kasa/ham/bk/kesif; yoksa 'python arastirma_cikti/buyuk_kazanan/bk_ortak.py kur')
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "arastirma_cikti", "buyuk_kazanan"))
warnings.filterwarnings("ignore")
import bk_ortak as BK  # noqa: E402

GECTI, KALDI = [], []


def kontrol(ad, kosul, ek=""):
    (GECTI if kosul else KALDI).append(ad)
    print(("  OK   " if kosul else "  HATA ") + ad + (f"  ({ek})" if ek else ""), flush=True)


def hata_verir(f, tur=Exception):
    try:
        f()
    except tur as ex:  # noqa: BLE001
        return str(ex)[:160] or type(ex).__name__
    return None


def _u(oid, tuz):
    return int(hashlib.sha256(f"{tuz}|{oid}".encode()).hexdigest()[:12], 16) / float(16 ** 12)


def main():
    print("== test_bk ==", flush=True)
    tmp = tempfile.mkdtemp(prefix="test_bk_")
    BK.BK_AYAR["yol"]["gunluk"] = os.path.join(tmp, "gunluk"); BK.BK_AYAR["yol"]["onliste"] = os.path.join(tmp, "onliste")
    V = BK.bk_veri_yukle(); O = V["olaylar"]; B = BK.BK_AYAR["bolme"]

    # 1-3) sentetik sınama
    S = BK.bk_sahte_sinama(deneme=(100, 200, 200), gercek_olaylar=O)
    print("  sahte:", json.dumps(S, ensure_ascii=False), flush=True)
    kontrol("1 POZİTİF (KAT 2) S1-S4 >= %80", S["pozitif"]["S1_S4_gecme"] >= 0.80, f"{S['pozitif']}")
    n1 = S["negatif1_sentetik"]["p_KAT_le_005"]
    kontrol("2a NEGATİF-1 sentetik p_KAT <= 0,05 oranı %2-%9", 0.02 <= n1 <= 0.09, f"{n1:.3f}")
    n1g = S["negatif1_gercek_olay"]["p_KAT_le_005"]
    kontrol("2b NEGATİF-1 gerçek keşif olayları (rastgele özellik) p_KAT oranı %2-%9", 0.02 <= n1g <= 0.09, f"{n1g:.3f}")
    n2 = S["negatif2_oynaklik"]
    kontrol("3a NEGATİF-2 oynaklık: KAT > 1 (>= %90 deneme)", n2["KAT_gt_1"] >= 0.90, f"{n2['KAT_gt_1']:.2f}")
    kontrol("3b NEGATİF-2 oynaklık: S2 ve S4 birlikte geçme <= %10", n2["S2_ve_S4"] <= 0.10, f"{n2}")
    kontrol("3c NEGATİF-2 oynaklık: S1-S4 hepsi <= %10", n2["S1_S4_hepsi"] <= 0.10, f"{n2['S1_S4_hepsi']:.3f}")

    # 4) gelecek testi
    def sizinti(v):
        Oo = v["olaylar"]; C = v["C"]; n = C.shape[0]
        t5 = np.minimum(Oo.t_i.to_numpy() + 5, n - 1); t1 = np.minimum(Oo.t_i.to_numpy() + 1, n - 1)
        return pd.DataFrame({"t5_kapanis": np.asarray(C[t5, Oo.j.to_numpy()], float), "sonuc_r60": Oo.r60.to_numpy(float),
                             "t1_acilis": np.asarray(v["O"][t1, Oo.j.to_numpy()], float)}, index=Oo.index)

    def temiz(v):
        Oo = v["olaylar"]; C = v["C"]; t = Oo.t_i.to_numpy(); j = Oo.j.to_numpy()
        with np.errstate(all="ignore"):
            r20 = np.asarray(C[t, j], float) / np.asarray(C[np.maximum(t - 20, 0), j], float) - 1
        return pd.DataFrame({"r20": r20}, index=Oo.index)
    G1 = BK.bk_gelecek_testi(sizinti, veri_tam=V, gunluge=False)
    kontrol("4a t+5 kapanışı GELECEĞE BAKIYOR diye reddedilir", "t5_kapanis" in G1["red"] and G1["red"]["t5_kapanis"][0] == "GELECEĞE BAKIYOR",
            str(G1["red"].get("t5_kapanis"))[:120])
    kontrol("4b sonuç sütunu (r60) kullanan özellik reddedilir", "sonuc_r60" in G1["red"])
    kontrol("4b2 t+1 açılışı (giriş fiyatı) kullanan özellik reddedilir", "t1_acilis" in G1["red"], str(G1["red"].get("t1_acilis"))[:100])
    G2 = BK.bk_gelecek_testi(temiz, veri_tam=V, gunluge=False)
    kontrol("4c temiz özellik (t'ye kadar 20 gün getirisi) geçer", G2["gecti"] == ["r20"] and not G2["red"], str(G2["red"])[:120])
    kontrol("4d üç kesik varsayılan", len(G2["kesikler"]) == 3 and all(G2["olay_kesik"][d]["olay"] > 0 for d in G2["kesikler"]))

    # 5) mühür kapısı
    eski_env = os.environ.pop("BK_DOGRULAMA", None)
    kontrol("5a BK_DOGRULAMA yokken bk_muhur_ac hata", hata_verir(BK.bk_muhur_ac, BK.BKHata) is not None)
    os.environ["BK_DOGRULAMA"] = "1"
    eski_yol = BK.BK_AYAR["yol"]["dogrulama_onkayit"]
    sahte = os.path.join(tmp, "BK_DOGRULAMA_ON_KAYIT.md"); open(sahte, "w").write("taslak\n")
    BK.BK_AYAR["yol"]["dogrulama_onkayit"] = sahte
    m = hata_verir(BK.bk_muhur_ac, BK.BKHata)
    kontrol("5b ön kayıt git'te işlenmemişken bk_muhur_ac hata", m is not None and "işlenmemiş" in m, m)
    BK.BK_AYAR["yol"]["dogrulama_onkayit"] = eski_yol
    g = BK._bk_git(eski_yol)
    if not g["commit"]:
        kontrol("5c gerçek BK_DOGRULAMA_ON_KAYIT.md commit'i yok -> hata", hata_verir(BK.bk_muhur_ac, BK.BKHata) is not None)
    os.environ.pop("BK_DOGRULAMA", None)
    if eski_env is not None:
        os.environ["BK_DOGRULAMA"] = eski_env
    kontrol("5d bk_veri_yukle keşif dizinini açar (mühür değil)", V["bolum"] == "kesif" and V["manifest"]["bolum"] == "kesif")

    # 6) ön liste + tam akış (rastgele özellik)
    L = [{"ad": "rastgele_x", "formul": "olay_id sha -> [0,1)", "yon": "iki", "duzey": "hisse", "tur": "surekli", "hipotez": "yok (test)"},
         {"ad": "rastgele_y", "formul": "olay_id sha -> [0,1)", "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "yok (test)"}]
    BK.bk_onliste_yaz("TEST", L)
    kontrol("6a ön liste ikinci kez yazılamaz", hata_verir(lambda: BK.bk_onliste_yaz("TEST", L), BK.BKHata) is not None)
    kontrol("6b 26 özellikli ön liste reddedilir", hata_verir(lambda: BK.bk_onliste_yaz("TEST2", [dict(L[1], ad=f"a{i}") for i in range(26)]),
                                                             BK.BKHata) is not None)
    kontrol("6c kategorik özellik 'siniflar' olmadan reddedilir",
            hata_verir(lambda: BK.bk_onliste_yaz("TEST3", [dict(L[1], tur="kategorik")]), BK.BKHata) is not None)

    def rast(v):
        return pd.DataFrame({"rastgele_x": [_u(i, "x") for i in v["olaylar"].index], "rastgele_y": [_u(i, "y") for i in v["olaylar"].index],
                             "listede_yok": [_u(i, "z") for i in v["olaylar"].index]}, index=v["olaylar"].index)
    F = rast(V)
    kontrol("6d ön listede olmayan özellik değerlendirilemez",
            "ön listesinde yok" in str(hata_verir(lambda: BK.bk_degerlendir("TEST", "listede_yok", F["listede_yok"], veri=V), BK.BKHata)))
    kontrol("6e gelecek testinden geçmemiş özellik değerlendirilemez",
            "gelecek testinden" in str(hata_verir(lambda: BK.bk_degerlendir("TEST", "rastgele_x", F["rastgele_x"], veri=V), BK.BKHata)))
    G3 = BK.bk_gelecek_testi(rast, aile="TEST", veri_tam=V)
    kontrol("6f rastgele özellik gelecek testinden geçer", set(G3["gecti"]) == {"rastgele_x", "rastgele_y", "listede_yok"}, str(G3["red"]))
    kontrol("6g değeri değiştirilmiş özellik değerlendirilemez (sha)",
            "aynı değil" in str(hata_verir(lambda: BK.bk_degerlendir("TEST", "rastgele_y", F["rastgele_y"] * 2, veri=V), BK.BKHata)))
    R = BK.bk_degerlendir("TEST", "rastgele_x", F["rastgele_x"], veri=V)
    sat = [json.loads(s) for s in open(os.path.join(BK.BK_AYAR["yol"]["gunluk"], "degerlendirme.jsonl"), encoding="utf-8")]
    kontrol("6h 'iki' yönlü özellik iki test + iki günlük satırı", len(R["testler"]) == 2 and len(sat) == 2 and {s["yon"] for s in sat} == {"yuksek", "dusuk"})
    t = R["testler"][0]
    tam = all(k in t["ruzgar"][h]["UC"] for h in ("K1", "K2", "birlesik") for k in ("n", "P_BK", "P_CBK", "P_BKy", "P_CBKy", "ort_fark", "ortanca_r60"))
    kontrol("6i standart tablo alanları (UÇ / DIŞ x K1 / K2 / birleşik; KAT, NET, OYN-KAT, p; kontrol)",
            tam and all(k in t["ruzgar"]["birlesik"] for k in ("KAT", "NET", "OYN_KAT", "p_KAT", "p_NET", "se_lnKAT", "se_NET"))
            and t["kontrol"].get("KAT") is not None and abs(t["ruzgar"]["birlesik"]["UC"]["n"] / t["ruzgar"]["gecerli"] - 0.20) < 0.01)
    kontrol("6j günlük satırı ön liste sha + değer sha taşır", all(s["onliste_sha"] and s["deger_sha"] for s in sat))
    D = BK.bk_kapilar(aile_desen=r"^TEST$")
    kontrol("6k bk_kapilar günlükten q ve S1-S4 üretir", len(D) == 2 and {"q_KAT", "S1", "S2", "S3", "S4", "ADAY"} <= set(D.columns))
    q = BK.bk_bh([0.01, 0.04, 0.03, 0.2, None])
    kontrol("6l BH q değerleri", np.allclose(q[:4], [0.04, 0.16 / 3, 0.16 / 3, 0.2]) and np.isnan(q[4]), str(q))
    Kr = BK.bk_kural_degerlendir("rastgele_kural", F["rastgele_x"] >= 0.8, O, B=500)
    kontrol("6m kural biçimi tablo (KAT_R, NET_R, aralıklar, hücreler)", Kr["KAT_R"] is not None and Kr["KAT95"][0] is not None
            and {"K1", "K2"} <= set(Kr["hucreler"]) and abs(Kr["kapsama"] - 0.2) < 0.02)
    es = BK.bk_evren_sira(V, np.asarray(V["C"], float))
    kontrol("6n evren içi sıra (0,1) aralığında ve dolu", es.notna().mean() > 0.99 and es.min() > 0 and es.max() < 1)

    # 7) keşif paketi kesik
    kes = pd.Timestamp(B["kesif_kesik"])
    kontrol("7a keşif matrislerinde 2025-03-31 sonrası bar yok", V["tarih"].max() <= kes and V["C"].shape[0] == len(V["tarih"]))
    yb = {a: V["yan"][a].yayin.max() for a in V["yan"].keys()}
    kontrol("7b keşif yan verilerinde yayin > 2025-03-31 satır yok", all(v <= kes for v in yb.values()) and len(yb) >= 6, str({k: str(v.date()) for k, v in yb.items()}))
    kontrol("7c keşif olaylarında giriş > 2024-12-31 yok, yalnız keşif bölümü", O.giris.max() <= pd.Timestamp(B["kesif_giris_son"])
            and set(O.bolum) == {"kesif"} and set(O.hucre) == {"K1", "K2"})
    kontrol("7d keşif olay ölçü penceresi kesik içinde", O.cikis.max() <= kes)
    kontrol("7e keşif dizininde sonuç tarihi kesik sonrası olay yok", (O.tarih <= kes).all())
    man = V["manifest"]; d = BK.BK_AYAR["yol"]["kesif"]
    sha_ok = all(BK._bk_sha_dosya(os.path.join(d, f)) == h for f, h in man["dosya_sha"].items())
    kontrol("7f keşif dosya sha'ları manifest'le aynı", sha_ok)
    kontrol("7g k34_bildirim 'son' (gelecek) ve k28 çeyrek dilim sütunları pakette yok",
            "son" not in V["yan"]["k34_bildirim"].columns and not ({"ust", "alt", "analist_ust", "col_ust"} & set(V["yan"]["k28_bilanco"].columns)))
    Vk = BK.bk_veri_yukle(kesik="2020-06-30")
    kontrol("7h kesikli yükleme: bar / yayin / olay <= kesik, sonuç sütunları NaN", Vk["tarih"].max() <= pd.Timestamp("2020-06-30")
            and Vk["olaylar"].tarih.max() <= pd.Timestamp("2020-06-30") and Vk["olaylar"].r60.isna().all()
            and Vk["yan"]["sec_temel"].yayin.max() <= pd.Timestamp("2020-06-30"))
    kontrol("7i kesik paket sonundan sonra olamaz", hata_verir(lambda: BK.bk_veri_yukle(kesik="2025-06-30"), BK.BKHata) is not None)

    # 8) sayım ve r60 yeniden hesap (bağımsız kod)
    R0 = pd.read_pickle(BK.BK_AYAR["yol"]["rb_satir"])
    R0 = R0[(R0["kosu"] == "ii") & (R0["donem"] != "") & R0["r60"].notna() & R0["fark"].notna()]
    gir = pd.to_datetime(R0["giris"])
    say = {"kesif": int((gir <= "2024-12-31").sum()), "ambargo": int(((gir >= "2025-01-01") & (gir <= "2025-03-31")).sum()),
           "dogrulama": int((gir >= "2025-04-01").sum())}
    mo = json.load(open(os.path.join(BK.BK_AYAR["yol"]["muhur"], "manifest.json"), encoding="utf-8"))["olay"]
    kontrol("8a olay sayıları rb_satir'den bağımsız sayımla eşit", say["kesif"] == int((O.tur == "ruzgar").sum())
            and all(mo.get(f"ruzgar|{b}") == n for b, n in say.items()) and sum(say.values()) == len(R0), f"{say} {mo}")
    k1 = int(((gir.dt.year >= 2016) & (gir.dt.year <= 2022)).sum()); k2 = int(((gir.dt.year >= 2023) & (gir.dt.year <= 2024)).sum())
    kontrol("8b K1 / K2 hücre sayıları", k1 == int(((O.tur == "ruzgar") & (O.hucre == "K1")).sum()) and k2 == int(((O.tur == "ruzgar") & (O.hucre == "K2")).sum()))
    rng = np.random.default_rng(42); tarih = pd.DatetimeIndex(V["tarih"])
    for tur in ("ruzgar", "kontrol"):
        x = O[O.tur == tur]; x = x.loc[rng.choice(x.index, 50, replace=False)]; fark = []
        for oid, r in x.iterrows():
            s = pd.Series(np.asarray(V["C"][:, r.j], float), index=tarih).ffill(limit=5)
            g = tarih.get_loc(pd.Timestamp(r.giris))
            o = float(V["O"][g, r.j]); y = s.iloc[g + 59] / o - 1
            fark.append(abs(y - r.r60))
        kontrol(f"8c r60 yeniden hesap ({tur}, 50 olay) |fark| <= 1e-6", max(fark) <= 1e-6, f"en büyük {max(fark):.2e}")
    k = O[O.tur == "kontrol"]
    if True:
        kontrol("8d kontrol örneklemi: aynı ay, aynı hücre, bayrak YOK, tekil bar",
                (pd.DatetimeIndex(k.tarih).to_period("M") == pd.DatetimeIndex(O.loc[k.eslesen.to_numpy(), "tarih"]).to_period("M")).all()
                and (k.hucre.to_numpy() == O.loc[k.eslesen.to_numpy(), "hucre"].to_numpy()).all()
                and not np.asarray(V["ruzgar"][k.t_i.to_numpy(), k.j.to_numpy()]).any()
                and not k.duplicated(["sembol", "tarih"]).any())
    rz = O[O.tur == "ruzgar"]
    kontrol("8e rüzgâr olaylarında paket paneli bayrak VAR", bool(np.asarray(V["ruzgar"][rz.t_i.to_numpy(), rz.j.to_numpy()]).all()))
    sg = BK.bk_sg60(np.asarray(V["C"]), rz.t_i.to_numpy()[:30], rz.j.to_numpy()[:30])
    kontrol("8f sg60 paketteki değerle aynı", np.allclose(sg, rz.sg60.to_numpy()[:30], equal_nan=True))

    # 9) çakışma kapısı + e-posta
    yol = os.path.join(KOK, "arastirma_cikti", "buyuk_kazanan", "bk_ortak.py")
    ns = {"__name__": "bk_cakisma_testi", "__file__": yol, "bk_sha": object()}
    m = hata_verir(lambda: exec(compile(open(yol, encoding="utf-8").read(), yol, "exec"), ns), RuntimeError)
    kontrol("9a çakışma kapısı: bellekteki ad ezilince durur", m is not None and "EZDİ" in m, m)
    ns2 = {"__name__": "bk_cakisma_testi2", "__file__": yol}
    kontrol("9b çakışma kapısı: temiz ad alanında yüklenir", hata_verir(lambda: exec(compile(open(yol, encoding="utf-8").read(), yol, "exec"), ns2)) is None)
    ep = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    anahtar = re.compile(r"(api[_-]?key|token|secret|password)\s*=\s*['\"][A-Za-z0-9]{12,}", re.I)
    dz = os.path.join(KOK, "arastirma_cikti", "buyuk_kazanan")
    yollar = [os.path.abspath(__file__)] + [os.path.join(dz, f) for f in os.listdir(dz) if f.endswith((".py", ".md", ".json"))]
    sorun = [y for y in yollar if os.path.isfile(y) and (ep.search(open(y, encoding="utf-8").read()) or anahtar.search(open(y, encoding="utf-8").read()))]
    kontrol("9c e-posta / anahtar yok", not sorun, str(sorun))

    # 10-12) görsel kol 2 (KÖR-2): kopukluk sınıfı, puanlama, tekrar kurulum
    test_kor2(tmp)

    n = len(GECTI) + len(KALDI)
    if KALDI:
        print("KALAN:", KALDI)
    print(f"test_bk: {len(GECTI)}/{n} OK")
    if KALDI:
        sys.exit(1)


def _kop_df(c, v, idx):
    D = pd.DataFrame({"O": c, "H": c * 1.02, "L": c * 0.98, "C": c, "V": v}, index=idx)
    D["TV"] = c * v
    return D


def test_kor2(tmp):
    """KÖR-2 (bk_gorsel2): 10) kopukluk sınıfı sentetik + önbellek örnekleri; 11) kor2_puan sahte anahtar + sahte yanıt, bootstrap
    bağımsız yeniden hesap, sızıntı taraması; 12) kor2_sec --tekrar sha256 (anahtar ve mühür varsa)."""
    import glob
    import bk_gorsel2 as G2
    G2.bkg2log.setLevel("WARNING")
    print("  -- KÖR-2 --", flush=True)
    # 10) kopukluk
    rng = np.random.default_rng(20261204)
    n = 1200
    idx = pd.bdate_range("2010-01-01", periods=n)
    poz, neg, yuru = [], [], []
    for _ in range(300):
        ov = rng.uniform(0.3, 0.8)
        c = 20 * np.exp(np.cumsum(rng.normal(0, 0.025, n)))
        v = 1e5 * np.exp(rng.normal(0, ov, n))
        # pozitif: kayıtsız bölünme (fiyat q kat, adet 1/q kat; iki yön, q 4..50)
        k = int(rng.integers(100, n - 50))
        q = np.exp(rng.uniform(np.log(4), np.log(50)))
        q = q if rng.random() < 0.5 else 1 / q
        c2, v2 = c.copy(), v.copy()
        c2[k:] *= q
        v2[k:] /= q
        poz.append(G2.bkg2_kesim(_kop_df(c2, v2, idx))[1]["kopukluk_sinif"])
        # negatif: hacimli gerçek çöküş / sıçrama (sıçrama günü adet m kat, işlem değeri >= 3 kat; fazla adet üstel söner)
        g = np.exp(rng.normal(0, ov, n))
        c = 20 * np.exp(np.cumsum(rng.normal(0, 0.025, n)))
        k = int(rng.integers(100, n - 5))
        q = np.exp(rng.uniform(np.log(4), np.log(30)))
        q = q if rng.random() < 0.5 else 1 / q
        while True:
            m = np.exp(rng.uniform(np.log(5), np.log(200)))
            if m * q >= 3:
                break
        c4 = c.copy()
        c4[k:] *= q
        yo, duz = rng.uniform(1, 5), np.exp(rng.uniform(np.log(0.5), np.log(2)))
        kal = duz / q
        v4 = 1e5 * g
        v4[k:] = 1e5 * (kal * g[k:] + (m - kal) * 0.5 ** (np.arange(n - k) / yo))
        neg.append(G2.bkg2_kesim(_kop_df(c4, v4, idx))[1]["kopukluk_sinif"])
        # sıçramasız rastgele yürüyüş
        c = 20 * np.exp(np.cumsum(rng.normal(0, 0.025, n)))
        S, b = G2.bkg2_kesim(_kop_df(c, 1e5 * np.exp(rng.normal(0, ov, n)), idx))
        yuru.append(b["atilan_gun"] > 0 or bool(b["kopukluk"]))
    p_kusur = np.mean([x == "KUSUR" for x in poz])
    n_kusur = np.mean([x == "KUSUR" for x in neg])
    print(f"  kopukluk: pozitif {dict(pd.Series(poz).value_counts())}, negatif {dict(pd.Series(neg).value_counts())}", flush=True)
    kontrol("10a gömülü kayıtsız bölünme (300) >= %95 KUSUR", p_kusur >= 0.95, f"{p_kusur:.3f}")
    kontrol("10b gömülü hacimli gerçek hareket (300) <= %2 KUSUR", n_kusur <= 0.02, f"{n_kusur:.3f}")
    kontrol("10c sıçramasız rastgele yürüyüş (300) 0 kesim", not any(yuru), str(sum(yuru)))
    ornek = {}
    for yol in sorted(glob.glob(os.path.join(G2.BKG2_CANLI_AYAR["onbellek"], "*.json"))):
        ham = json.load(open(yol, encoding="utf-8"))
        if not ham:
            continue
        D = pd.DataFrame({"O": [r.get("adjOpen") for r in ham], "H": [r.get("adjHigh") for r in ham], "L": [r.get("adjLow") for r in ham],
                          "C": [r.get("adjClose") for r in ham], "V": [r.get("adjVolume") for r in ham],
                          "TV": [(r.get("close") or np.nan) * (r.get("volume") or np.nan) for r in ham]},
                         index=pd.DatetimeIndex([pd.Timestamp(r["date"][:10]) for r in ham]), dtype=float)
        D = D[~D.index.duplicated(keep="last")].sort_index()
        D = D[np.isfinite(D[["O", "H", "L", "C", "V"]]).all(axis=1) & (D.H >= D.L) & (D.V > 0)]
        for s in G2.bkg2_kesim(D)[1]["kopukluk"]:
            ornek.setdefault(round(s["oran"], 3), []).append(s["sinif"])
    if 30.0 in ornek and 0.204 in ornek:
        kontrol("10d önbellek: 30 katlık sahte sıçrama KUSUR, hacimli çöküş (oran 0,204) GERCEK",
                set(ornek[30.0]) == {"KUSUR"} and set(ornek[0.204]) == {"GERCEK"}, f"30: {ornek[30.0]}, 0,204: {ornek[0.204]}")
    else:
        print("  (önbellek yok: 10d atlandı)")

    # 11) puanlama: sahte anahtar (60 grafik, 30 çift), sahte yanıtlar
    d = os.path.join(tmp, "kor2")
    os.makedirs(d, exist_ok=True)
    r2 = np.random.default_rng(5)
    sinif = ["BK", "BKy"] * 30
    cift = [i // 2 + 1 for i in range(60)]
    sira = r2.permutation(60)
    graf = {f"{no + 1:02d}": {"olay_id": f"X{i}", "sembol": f"S{i}", "sinif": sinif[i], "cift": cift[i], "t_i": 0, "j": 0,
                              "tarih": "2020-01-01", "r60": 0.0, "sg60": 0.0, "yc": "2020Q1"} for no, i in enumerate(sira)}
    ay = os.path.join(d, "anahtar_sahte.json")
    json.dump({"grafik": graf}, open(ay, "w", encoding="utf-8"))
    dogru = r2.random(60) < 0.75
    belge = []
    for k, g in graf.items():
        isr = "✓" if (g["sinif"] == "BK") == dogru[int(k) - 1] else "✗"
        belge.append({"no": int(k), "karar": isr, "bolgeler": [], "guncel": 1, "surum": "kor2-v1"})
    yj = os.path.join(d, "yanit_isabetli.json")
    json.dump(belge, open(yj, "w", encoding="utf-8"), ensure_ascii=False)
    P = G2.kor2_puan(yj, "test", anahtar_yol=ay, yaz=False, B=500, karistirma=500)
    ks = sorted(graf)
    sk = np.array([1 if b["karar"] == "✓" else -1 for b in sorted(belge, key=lambda x: x["no"])], float)
    yk = np.array([1 if graf[k]["sinif"] == "BK" else 0 for k in ks])
    a1, a0 = sk[yk == 1], sk[yk == 0]
    elle = np.mean([(x > z) + 0.5 * (x == z) for x in a1 for z in a0])
    kontrol("11a isabetli sahte okuyucu: AUC elle hesapla aynı ve 0,60-0,90 aralığında",
            abs(P["olcu"]["auc"] - elle) < 1e-12 and 0.60 <= elle <= 0.90 and P["olcu"]["n"] == 60, f"{P['olcu']['auc']:.3f} / elle {elle:.3f}")
    kontrol("11b isabet + binom + karıştırma + son bölge alanları var",
            P["isabet"]["karar_verilen"] == 60 and 0 < P["isabet"]["binom_p_iki_yanli"] <= 1 and 0 < P["karistirma_p"] <= 1
            and "isaret_+1" in P["son_bolge"])
    # sayım: 10 yanıtsız, 5 kararsız, 6 yalnız son bölge (3 yükselir, 2 düşer, 1 belirsiz), 4 çelişki, 1 son bölge olmayan bölge
    b2 = []
    for i, k in enumerate(ks):
        no = int(k)
        if i < 10:
            b2.append({"no": no, "karar": None, "bolgeler": [], "guncel": 1})
        elif i < 15:
            b2.append({"no": no, "karar": "?", "bolgeler": [], "guncel": 1})
        elif i < 21:
            et = ["yükselir: taban savunması", "yükselir: başka", "yükselir: başka", "düşer: aşağı eğim", "düşer: tavan savunması",
                  "belirsiz"][i - 15]
            b2.append({"no": no, "karar": None, "bolgeler": [{"zd": "G", "bas": 1, "son": 9, "etiket": et, "sonBolge": True}], "guncel": 1})
        elif i < 25:
            b2.append({"no": no, "karar": "✓", "bolgeler": [{"zd": "H", "bas": 1, "son": 9, "etiket": "düşer: aşağı eğim", "sonBolge": True}],
                       "guncel": 1})
        elif i < 26:
            b2.append({"no": no, "karar": None, "bolgeler": [{"zd": "G", "bas": 1, "son": 5, "etiket": "yükselir: başka", "sonBolge": False}],
                       "guncel": 1})
        else:
            b2.append({"id": f"g{no:02d}", "data": {"no": no, "karar": "✗", "bolgeler": [], "guncel": 1}})
    yj2 = os.path.join(d, "yanit_sayim.json")
    json.dump({"docs": b2}, open(yj2, "w", encoding="utf-8"), ensure_ascii=False)
    P2 = G2.kor2_puan(yj2, "test2", anahtar_yol=ay, yaz=False, B=300, karistirma=300)
    s = P2["sayim"]
    kontrol("11c sayım: yanıtsız 11, kararsız 5 + 1 belirsiz, son bölge kullanılan 6, çelişki 4, yanıtlı 49",
            s["yanitsiz"] == 11 and s["kararsiz"] == 6 and s["son_bolge_kullanilan"] == 6 and s["celiski"] == 4 and P2["yanitli"] == 49
            and s["genel"] == 43, str(s) + f" yanitli {P2['yanitli']}")
    yj3 = os.path.join(d, "yanit_az.json")
    json.dump(belge[:39] + [{"no": int(k), "karar": None, "bolgeler": []} for k in ks[39:]], open(yj3, "w", encoding="utf-8"),
              ensure_ascii=False)
    P3 = G2.kor2_puan(yj3, "test3", anahtar_yol=ay, yaz=False, B=200, karistirma=200)
    kontrol("11d 39 yanıtlı -> YETERSİZ YANIT", P3["olcu"]["karar"] == "YETERSİZ YANIT" and P3["yanitli"] == 39, P3["olcu"]["karar"])
    mt = os.path.join(d, "model.txt")
    open(mt, "w", encoding="utf-8").write("no|puan|gerekçe\n" + "\n".join(
        f"{k}|{5 if graf[k]['sinif'] == 'BK' else 1}|x" for k in ks[:50]) + "\n07|x|bozuk\n99|3|yok\n" + f"{ks[0]}|2|tekrar\n")
    P4 = G2.kor2_puan(mt, "model", anahtar_yol=ay, yaz=False, B=200, karistirma=200)
    kontrol("11e model metni: 50 geçerli, AUC 1, bozuk 2, tekrar 1, karar 'bilgi'",
            P4["yanitli"] == 50 and P4["olcu"]["auc"] == 1.0 and P4["sayim"]["bozuk"] == 2 and P4["sayim"]["tekrar"] == 1
            and P4["olcu"]["karar"].startswith("bilgi"), str(P4["sayim"]))
    # bootstrap bağımsız yeniden hesap: aynı çekimlerle döngüyle AUC
    p = sk
    kume = np.array([graf[k]["cift"] for k in ks])
    bs = G2.kor2_bootstrap(p, yk, kume, 50, np.random.default_rng(11))
    rr = np.random.default_rng(11)
    ku = np.unique(kume)
    cek = rr.integers(0, len(ku), size=(50, len(ku)))
    elle_bs = []
    for row in cek:
        ii = np.concatenate([np.flatnonzero(kume == ku[c]) for c in row])
        elle_bs.append(G2.kor2_auc(p[ii], yk[ii]))
    kontrol("11f çift kümeli bootstrap döngüyle aynı (50 çekim)", np.allclose(bs, elle_bs), f"{np.max(np.abs(bs - np.array(elle_bs))):.2e}")
    kontrol("11g karar eşikleri", G2.kor2_karar(0.51, 0.9, 40) == "TUTTU (ADAY)" and G2.kor2_karar(0.40, 0.64, 60) == "TUTMADI"
            and G2.kor2_karar(0.45, 0.80, 60) == "ÖLÇÜLEMEDİ" and G2.kor2_karar(0.9, 1.0, 39) == "YETERSİZ YANIT")
    # sızıntı taraması yakalar mı
    dd = os.path.join(d, "sayfa")
    os.makedirs(os.path.join(dd, "v"), exist_ok=True)
    open(os.path.join(dd, "KOR2.html"), "w").write("<title>x</title> 2021-03-04 ")
    ser = {z: {"c": [1.0, 100.0], "ay": [1, 0], "gs": [0, 1]} for z in ("G", "H", "A")}
    open(os.path.join(dd, "v", "01.js"), "w").write(G2.kor2_v_js(1, ser).replace("1.0", "1.0") + "// ABCX")
    Dn = G2.kor2_denetim(dd, ["ABCX"], n=1)
    kontrol("11h sızıntı taraması ISO tarihi ve sembolü yakalar", not Dn["GECTI"] and len(Dn["sorun"]) >= 2, str(Dn["sorun"]))

    # 12) tekrar kurulum
    if os.path.exists(G2.KOR2_ANAHTAR) and os.path.exists(G2.KOR2_MUHUR):
        T = G2.kor2_sec(tekrar=True)
        kontrol("12 kor2_sec --tekrar: anahtar sha256 mühürle ve dosyayla aynı", T["muhur_ile_esit"] and T["dosya_ile_esit"] in (True, None),
                T["anahtar_sha256"][:16])
    else:
        print("  (KOR2 anahtarı yok: 12 atlandı)")


if __name__ == "__main__":
    main()
