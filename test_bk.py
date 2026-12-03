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

    n = len(GECTI) + len(KALDI)
    if KALDI:
        print("KALAN:", KALDI)
    print(f"test_bk: {len(GECTI)}/{n} OK")
    if KALDI:
        sys.exit(1)


if __name__ == "__main__":
    main()
