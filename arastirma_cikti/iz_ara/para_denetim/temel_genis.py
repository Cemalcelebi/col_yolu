# -*- coding: utf-8 -*-
"""
TEMEL SÜZGECİ + GENİŞ BANT - Bollinger para hesabı yalnız temeli sağlam oynak hisselerde (BİLGİ sayımı; sınama DEĞİL).

Cemal (10 Aralık 2026): "biz alınca zaten temel analiz yapacağız öyle batan hiseyi alacak değiliz o işte kaçarız bu
örneğin dgxx veya qmls hisseler seçen bur anlayış zarari olur ama vatan şirket binde bir bile olmaz"

TANIMLAR (sonuç görülmeden yazıldı; bu dosya koşudan önce commit edilir):
  İşlemler: düzeltilmiş Bollinger kuralı (temiz set). Para kuralı: Ç393 V1 (1.000 $; alım 100 $; 10 yuva; maliyet %0,2).
  Temel bilgisi: Ç378 oynak havuz ay sonu satırları (satir_k1 + satir_k2_tam; her bilgi o ay sonunda bilinen; kesme testli).
    Bir işleme, sinyal gününden ÖNCEKİ (ya da aynı gün) en son ay sonu satırı bağlanır; 35 günden eskiyse bağlanmaz.
    Satır yalnız hisse o ay sonunda OYNAK HAVUZDA ise vardır (60 günlük günlük oynaklık >= %3; işlem değeri >= 500 bin $).
  Gruplar:
    HAVUZ     : satırı olan işlem (oynak hisse).
    KAPI      : HAVUZ ve kaçınma işareti yok: son 500 günde ters bölünme yok, son 250 günde geç bildirim yok,
                piyasa değeri biliniyor ve >= 50 M$.
    KALITE    : KAPI ve son 4 çeyrek faaliyet kârı artı ve son 4 çeyrek geliri >= 10 M$.
    TEMEL     : KAPI ve son çeyrek faaliyet kârı artı ve son çeyrek geliri bir yıl öncesinin en az %10 üstünde
                (önceki >= 1 M$)  [Ç379 'temeli iyi' tanımı].
    ISARETLI  : HAVUZ ve kaçınma işaretlerinden en az biri var (karşıt grup).
  Kollar: her grupta KURA (200) ve EN GENİŞ BANT (tek yol; GEN = sinyal gününde (üst - alt) / orta bant).
  Dönem: her yıl 1.000 $ ile baştan 2015 - 2024; süren hesap 2015 - 2024 ve 2021 - 2024 (temel satırları Ağustos 2025'te bitiyor).
  BEKLEMEK (aynı grup): önceki yılın Aralık ay sonunda o grupta olan hisseleri eşit ağırlıkla yıl boyu tutmak
    (ilk gün açılış -> son gün kapanış); süren hesapta yıllık yeniden dengeli bileşik.
  Yazılacaklar: yıl sonu $, ortalama kâr / zarar, en kötü yıl, doluluk (paranın hissede olduğu pay), işlem sayısı,
    seçilen işlemlerin kârlı payı / ortalaması / -%20 altı / +%20 üstü; DGXX ve QMLS'in satırları ve kural işlemleri.
  OKUMA SINIRI: ön kayıtlı sınama değil; ABD 2014-26 bu kural ailesine açık veri; yalnız bugün yaşayan hisseler
    (veride batan şirket HİÇ yok); temel bayrakları kaba vekildir (Cemal'in dosya incelemesi değildir).

Kullanım: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=... python -I para_denetim/temel_genis.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import iz_ara7_boll as B7   # noqa: E402
import iz_ara7_para as PA   # noqa: E402

NT = 200
TEMIZ = os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet")
T4 = os.path.join(PA.PA_IA_SCR, "t4")
GECICI = os.path.join(PA.PA_SCR, "denet_para", "tg")
CIKTI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temel_genis_sonuc.json")
YILLAR = list(range(2015, 2025))
SUT = ["sembol", "t", "ay", "b_tb", "b_gb", "t_pd_alt50", "t_fk_ttm_arti", "t_gelir10", "q_gelir", "q_gelir_once", "q_fk", "pd", "sg60"]


def gruplar(m: pd.DataFrame) -> pd.DataFrame:
    """Ay sonu satırından grup bayrakları (NaN = bilinmiyor -> grup dışı)."""
    hav = m["t"].notna().to_numpy()
    tb = m["b_tb"].to_numpy(float); gb = m["b_gb"].to_numpy(float); pk = m["t_pd_alt50"].to_numpy(float)
    kapi = hav & (tb == 0) & (gb == 0) & (pk == 0)
    isaretli = hav & ((tb == 1) | (gb == 1) | (pk == 1))
    kalite = kapi & (m["t_fk_ttm_arti"].to_numpy(float) == 1) & (m["t_gelir10"].to_numpy(float) == 1)
    qg = m["q_gelir"].to_numpy(float); qo = m["q_gelir_once"].to_numpy(float); qf = m["q_fk"].to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        buy = np.isfinite(qg) & np.isfinite(qo) & (qo >= 1e6) & (qg / qo - 1.0 >= 0.10)
    temel = kapi & buy & np.isfinite(qf) & (qf > 0)
    return pd.DataFrame({"HAVUZ": hav, "KAPI": kapi, "KALITE": kalite, "TEMEL": temel, "ISARETLI": isaretli}, index=m.index)


def main() -> int:
    os.makedirs(GECICI, exist_ok=True)
    P, K = PA.pa_panel()
    tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
    sem = list(P["sem"]); jmap = {s: i for i, s in enumerate(sem)}
    ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
    AO, ACf = P["AO"], P["ACf"]
    M = pd.concat([pd.read_parquet(os.path.join(T4, f))[SUT] for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
    M["t"] = pd.to_datetime(M["t"]).astype("datetime64[ns]")
    M = M.sort_values(["t", "sembol"]).drop_duplicates(["sembol", "t"]).reset_index(drop=True)
    print("ay sonu satiri", len(M), "| hisse", M["sembol"].nunique(), "|", str(M["t"].min())[:10], "..", str(M["t"].max())[:10])
    Mg = pd.concat([M, gruplar(M)], axis=1)
    print("satirlarda grup paylari: " + " ".join("%s %.1f%%" % (g, Mg[g].mean() * 100) for g in ("KAPI", "KALITE", "TEMEL", "ISARETLI")))

    d = pd.read_parquet(TEMIZ)
    d = d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    d["sg"] = pd.to_datetime(d["sinyal_gunu"]).astype("datetime64[ns]")
    d["sira0"] = np.arange(len(d))
    b = pd.merge_asof(d[["sira0", "sembol", "sg"]].sort_values("sg"), M.rename(columns={"t": "t_ay"}).assign(t=lambda x: x["t_ay"]).sort_values("t_ay"),
                      left_on="sg", right_on="t_ay", by="sembol", direction="backward", tolerance=pd.Timedelta(days=35))
    b = b.sort_values("sira0").reset_index(drop=True)
    assert (b["sira0"].to_numpy() == d["sira0"].to_numpy()).all()
    assert (b["t"].isna() | (b["t"] <= b["sg"])).all(), "ay sonu satırı sinyal gününden sonra olamaz"
    G = gruplar(b)
    for g in G.columns:
        d[g] = G[g].to_numpy()
    ALT, UST = B7.b7_bant(ACf, P["gec"])
    t_ = d["t"].to_numpy(np.int64); j_ = d["j"].to_numpy(np.int64)
    d["gen"] = ((UST[t_, j_] - ALT[t_, j_]) / ((UST[t_, j_] + ALT[t_, j_]) / 2.0))
    d["yil"] = pd.to_datetime(d["sinyal_gunu"]).dt.year
    dd = d[(d["yil"] >= 2015) & (d["yil"] <= 2024)]
    print("islem 2015-24:", len(dd), "| grup paylari: " + " ".join("%s %d (%.1f%%)" % (g, dd[g].sum(), dd[g].mean() * 100) for g in G.columns))

    out = {"islem": {}, "para": {}, "bekle": {}, "hisse": {}}
    # ---------------- işlem düzeyi
    print("\nISLEM DUZEYI 2015-24 (kapanmis islemler)")
    print("  grup         donem      n  karli%   ort%  ortanca%  enkotu5%  <=-20%  >=+20%   gun")
    kap = dd[~dd["acik"]]
    for g in ["TUM"] + list(G.columns):
        for don, m in (("2015-24", kap["yil"] >= 2015), ("2015-20", kap["yil"] <= 2020), ("2021-24", kap["yil"] >= 2021)):
            z = kap[m] if g == "TUM" else kap[m & kap[g]]
            r = z["r"].to_numpy() * 100
            if len(r) < 20:
                continue
            s = dict(n=int(len(r)), karli=float((r > 0).mean() * 100), ort=float(r.mean()), ortanca=float(np.median(r)), kotu5=float(np.percentile(r, 5)),
                     a20=float((r <= -20).mean() * 100), u20=float((r >= 20).mean() * 100), gun=float(z["sure"].mean()))
            out["islem"]["%s|%s" % (g, don)] = s
            print("  %-10s %s %6d  %5.1f  %+5.2f   %+6.2f   %+7.1f   %5.1f   %5.1f  %5.1f" % (g, don, s["n"], s["karli"], s["ort"], s["ortanca"], s["kotu5"], s["a20"], s["u20"], s["gun"]))

    # ---------------- beklemek (aynı grup; önceki Aralık ay sonu üyeliği)
    hep = PA.pa_hep_tut(P, K)
    bek = {"TUM": {y: 1000.0 * (1.0 + hep[y]) for y in YILLAR}}
    for g in G.columns:
        bek[g] = {}
        for y in YILLAR:
            uy = Mg[(Mg["ay"] == (y - 1) * 100 + 12) & Mg[g]]["sembol"].unique()
            d0 = ix("%d-01-01" % y); d1 = ix("%d-12-31" % y, "right") - 1
            jj = np.array([jmap[s] for s in uy if s in jmap], int)
            with np.errstate(invalid="ignore", divide="ignore"):
                r = ACf[d1, jj] / AO[d0, jj] - 1.0
            r = r[np.isfinite(r)]
            bek[g][y] = (1000.0 * (1.0 + float(r.mean())), int(len(r)), float(np.median(r)), float((r <= -0.5).mean()), float((r >= 1.0).mean())) if len(r) else (np.nan, 0, np.nan, np.nan, np.nan)
    print("\nBEKLEMEK (ayni grup; yil sonu $ | hisse sayisi)")
    for g in bek:
        if g == "TUM":
            print("  %-9s " % g + " ".join("%d:%.0f" % (y, bek[g][y]) for y in YILLAR))
            out["bekle"][g] = {int(y): float(bek[g][y]) for y in YILLAR}
        else:
            print("  %-9s " % g + " ".join("%d:%.0f(%d)" % (y, bek[g][y][0], bek[g][y][1]) for y in YILLAR))
            print("            ortanca hisse %%: " + " ".join("%d:%+.0f" % (y, bek[g][y][2] * 100) for y in YILLAR) +
                  " | yariya inen %%: " + " ".join("%.0f" % (bek[g][y][3] * 100) for y in YILLAR) + " | ikiye katlayan %%: " + " ".join("%.0f" % (bek[g][y][4] * 100) for y in YILLAR))
            out["bekle"][g] = {int(y): dict(dolar=bek[g][y][0], n=bek[g][y][1], ortanca=bek[g][y][2], yari=bek[g][y][3], iki=bek[g][y][4]) for y in YILLAR}
    bd = lambda g, y: bek[g][y] if g == "TUM" else bek[g][y][0]

    # ---------------- para hesabı
    def kos(ad, grup, tur):
        z = d if grup == "TUM" else d[d[grup]]
        yol = os.path.join(GECICI, "islem_%s.parquet" % grup)
        z.drop(columns=["sg", "sira0"]).to_parquet(yol)
        V, zz = PA.pa_islem_yukle(yol, P)
        if tur == "kura":
            S = [PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k) for k in range(NT)]
        else:
            S = [PA.pa_sira_puan(V, zz["gen"].to_numpy(), PA.PA_TOHUM_TABAN)]
        yil = {}; sec_r = []
        for y in YILLAR:
            d0 = ix("%d-01-01" % y); d1 = ix("%d-12-31" % y, "right") - 1
            a = [PA.pa_sim(V, s, d0, d1, "V1", denetim=True) for s in S]
            for o in a:
                kk = o["_sec"]; kk = kk[(~V.acik[kk]) & (V.x[kk] <= d1)]; sec_r.append(V.r[kk])
            tt = np.array([o["toplam_son"] for o in a])
            yil[y] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)), kapali=float(np.median([o["n_kapali"] for o in a])),
                          doluluk=float(np.mean([o["doluluk"] for o in a])), en_dusuk=float(np.min([o["en_dusuk"] for o in a])))
        sr = np.concatenate(sec_r) * 100
        kz = np.array([yil[y]["ortanca"] - 1000 for y in YILLAR]); bz = np.array([bd(grup, y) - 1000 for y in YILLAR])
        oz = dict(ort=float(kz.mean()), ort1520=float(kz[:6].mean()), ort2124=float(kz[6:].mean()), eksi_yil=int((kz < 0).sum()), en_kotu=float(kz.min()),
                  en_kotu_yil=int(YILLAR[int(kz.argmin())]), bekle_ort=float(np.nanmean(bz)), bekle1520=float(np.nanmean(bz[:6])), bekle2124=float(np.nanmean(bz[6:])),
                  bekle_ustu=int(np.sum(kz > bz)), kapali=float(np.mean([yil[y]["kapali"] for y in YILLAR])), doluluk=float(np.mean([yil[y]["doluluk"] for y in YILLAR])),
                  sec_karli=float((sr > 0).mean() * 100), sec_ort=float(sr.mean()), sec_a20=float((sr <= -20).mean() * 100), sec_u20=float((sr >= 20).mean() * 100),
                  yil_ici_en_dusuk=float(min(yil[y]["en_dusuk"] for y in YILLAR)))
        sur = {}
        for kn, b0, ys in (("2015-24", "2015-01-02", YILLAR), ("2021-24", "2021-01-04", YILLAR[6:])):
            a = [PA.pa_sim(V, s, ix(b0), ix("2024-12-31", "right") - 1, "V1") for s in S]
            tt = np.array([o["toplam_son"] for o in a])
            bb = 1000.0 * float(np.prod([bd(grup, y) / 1000.0 for y in ys]))
            sur[kn] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)), alti=float((tt < 1000).mean()),
                           dd=float(np.median([o["dd_yuzde"] for o in a])), bekle=bb)
        out["para"][ad] = dict(yil=yil, ozet=oz, surekli=sur, yol=len(S), islem=int(len(z)))
        print("\n== %s (%d islem; %d yol)" % (ad, len(z), len(S)))
        print("   yil sonu $: " + " ".join("%d:%.0f" % (y, yil[y]["ortanca"]) for y in YILLAR))
        print("   ort k/z %+.0f (2015-20 %+.0f | 2021-24 %+.0f) | AYNI GRUBU BEKLEMEK %+.0f (%+.0f | %+.0f) | beklemeyi gecen yil %d/10 | eksi yil %d | en kotu %+.0f (%d) | yil ici en dusuk %.0f" % (
            oz["ort"], oz["ort1520"], oz["ort2124"], oz["bekle_ort"], oz["bekle1520"], oz["bekle2124"], oz["bekle_ustu"], oz["eksi_yil"], oz["en_kotu"], oz["en_kotu_yil"], oz["yil_ici_en_dusuk"]))
        print("   doluluk %.0f%% | yilda %.0f islem | secilen: karli %.1f%% ort %+.2f%% <=-20: %.1f%% >=+20: %.1f%%" % (oz["doluluk"] * 100, oz["kapali"], oz["sec_karli"], oz["sec_ort"], oz["sec_a20"], oz["sec_u20"]))
        for kn in sur:
            s_ = sur[kn]
            print("   suren %s: %.0f [%.0f; %.0f] | 1000 alti %.0f%% | en derin dusus %.0f%% | ayni grubu beklemek %.0f" % (kn, s_["ortanca"], s_["p5"], s_["p95"], s_["alti"] * 100, s_["dd"] * 100, s_["bekle"]))

    kos("TUM KURA", "TUM", "kura")
    for g in ("HAVUZ", "KAPI", "KALITE", "TEMEL", "ISARETLI"):
        kos(g + " KURA", g, "kura")
        if g != "ISARETLI":
            kos(g + " EN GENIS", g, "tek")

    # ---------------- Cemal'in iki hissesi (bilgi)
    for s in ("DGXX", "QMLS"):
        ms = Mg[Mg["sembol"] == s].sort_values("t")
        print("\n%s ay sonu satiri: %d" % (s, len(ms)))
        if len(ms):
            print(ms[["t", "sg60", "pd", "b_tb", "b_gb", "t_pd_alt50", "t_fk_ttm_arti", "t_gelir10", "KAPI", "KALITE", "TEMEL", "ISARETLI"]].tail(8).to_string(index=False))
        zs = d[d["sembol"] == s].sort_values("g")
        print("%s kural islemleri (temiz set): %d" % (s, len(zs)))
        if len(zs):
            print(zs[["sinyal_gunu", "giris_gunu", "cikis_gunu", "giris", "cikis", "r", "sure", "acik", "KAPI", "KALITE", "TEMEL", "ISARETLI"]].tail(14).to_string(index=False))
            out["hisse"][s] = dict(n=int(len(zs)), top_r=float(zs.loc[~zs["acik"], "r"].sum()), kapi=int(zs["KAPI"].sum()), isaretli=int(zs["ISARETLI"].sum()))
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    print("\nyazildi:", CIKTI)
    return 0


if __name__ == "__main__":
    sys.exit(main())
