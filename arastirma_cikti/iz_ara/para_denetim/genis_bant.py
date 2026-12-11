# -*- coding: utf-8 -*-
"""
GENİŞ BANT SEÇİMİ - para hesabında kura yerine bant genişliğine göre hisse seçimi (BİLGİ sayımı; sınama DEĞİL).

Cemal (10 Aralık 2026): "PEKİ her hisse kura yerine daralmış bölge yerineen geniş bolingerin olduğu HİSSE seçilse"

TANIMLAR (sonuç görülmeden yazıldı; bu dosya koşudan önce commit edilir):
  Kural, işlemler ve para kuralı AYNI (Ç386 düzeltilmiş kural = temiz işlem seti; Ç393 para kuralı V1; maliyet %0,2).
  Değişen TEK şey: aynı gün boş yuvadan çok sinyal gelince hangi hissenin alınacağı.
  GEN  = sinyal günü t'de (üst bant - alt bant) / orta bant  (20 gün, 2 sapma; yalnız t'ye kadarki kapanışlar).
  GENK = GEN[t] / hissenin kendi GEN'inin t-250 .. t-1 ortancası (en az 120 geçerli gün)  ('kendi geçmişine göre geniş').
  Kollar (aynı gün adayları arasında sıra):
    KURA       : rastgele (200 kura)                         [taban]
    EN_GENIS   : GEN en büyük olan önce (tek yol)            [Cemal'in sorusu]
    EN_DAR     : GEN en küçük olan önce (tek yol)            [karşıtı]
    GENIS5     : o günün adaylarının en geniş beşte biri önce, içinde kura (200 kura)
    DAR5       : o günün adaylarının en dar beşte biri önce, içinde kura (200 kura)
    K_*        : aynı dört kol GENK ile
  Yazılacaklar: yıl sonu $ (2014 - 2025; her yıl 1.000 $ ile baştan), 12 yıl ve 2021-25 ortalama kâr / zarar,
    ekside biten yıl sayısı, en kötü yıl, beklemeyi geçen yıl sayısı, yıl içi en düşük; sürekli hesap (2014- ve 2021-);
    seçilen işlemlerin kârlı payı, ortalaması, -%20 altı ve +%20 üstü payı. Ayrıca bütün işlemlerde GEN beşte birleri.
  OKUMA SINIRI: ABD 2014-2026 bu kural ailesine açık veridir (Devir 7); bu sayım ön kayıtlı sınama değildir, hüküm
    değiştirmez; yalnız bugün yaşayan hisseler; EN_GENIS / EN_DAR tek yoldur (kura yok), yıllık sonucu gürültülüdür.

Kullanım: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=... python -I para_denetim/genis_bant.py
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import iz_ara7_boll as B7   # noqa: E402
import iz_ara7_para as PA   # noqa: E402

NT = 200
TEMIZ = os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet")
CIKTI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "genis_bant_sonuc.json")


def main() -> int:
    P, K = PA.pa_panel()
    tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
    ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
    V, d = PA.pa_islem_yukle(TEMIZ, P)
    ALT, UST = B7.b7_bant(P["ACf"], P["gec"])
    with np.errstate(invalid="ignore", divide="ignore"):
        GEN = (UST - ALT) / ((UST + ALT) / 2.0)
    GEN[~np.isfinite(GEN)] = np.nan
    med = pd.DataFrame(GEN).rolling(250, min_periods=120).median().shift(1).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        GENK = GEN / med
    t = d["t"].to_numpy(np.int64); j = d["j"].to_numpy(np.int64); g = d["g"].to_numpy(np.int64)
    assert (t < g).all(), "sinyal günü giriş gününden önce olmalı"
    d["gen"] = GEN[t, j]; d["genk"] = GENK[t, j]
    print("islem", len(d), "| GEN eksik", int(d["gen"].isna().sum()), "| GENK eksik", int(d["genk"].isna().sum()))
    print("GEN yuzdelikler (5/25/50/75/95): " + " ".join("%.3f" % v for v in np.nanpercentile(d["gen"], [5, 25, 50, 75, 95])))

    # ---------------- 1) bütün işlemlerde GEN beşte birleri (sinyal yılı içinde)
    kap = d[~d["acik"]].copy()
    kap["yil"] = pd.to_datetime(kap["sinyal_gunu"]).dt.year
    out = {"tanim": "bkz. dosya başı", "besli": {}, "para": {}}
    for olcu in ("gen", "genk"):
        kk = kap[kap[olcu].notna()].copy()
        kk["b"] = kk.groupby("yil")[olcu].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
        for don, m in (("2014-26", kk["yil"] >= 2014), ("2014-20", kk["yil"] <= 2020), ("2021-26", kk["yil"] >= 2021)):
            print("\n%s BESTE BIRLER %s (1 = en dar, 5 = en genis)" % (olcu.upper(), don))
            print("  b      n   olcu_ort  karli%   ort%   ortanca%  enkotu5%  <=-20%  >=+20%  gun")
            for b in range(5):
                z = kk[m & (kk["b"] == b)]
                r = z["r"].to_numpy() * 100
                sat = dict(n=int(len(z)), olcu=float(z[olcu].median()), karli=float((r > 0).mean() * 100), ort=float(r.mean()),
                           ortanca=float(np.median(r)), kotu5=float(np.percentile(r, 5)), a20=float((r <= -20).mean() * 100),
                           u20=float((r >= 20).mean() * 100), gun=float(z["sure"].mean()))
                out["besli"]["%s|%s|%d" % (olcu, don, b + 1)] = sat
                print("  %d %6d   %7.3f   %5.1f  %+5.2f   %+6.2f   %+7.1f   %5.1f   %5.1f  %4.1f" % (
                    b + 1, sat["n"], sat["olcu"], sat["karli"], sat["ort"], sat["ortanca"], sat["kotu5"], sat["a20"], sat["u20"], sat["gun"]))

    # ---------------- 2) para hesabı kolları
    def besli_bayrak(olcu: np.ndarray, genis: bool) -> np.ndarray:
        s = pd.Series(olcu)
        sira = s.groupby(g).rank(method="first", ascending=not genis)      # 1 = en geniş (genis) / en dar
        n = s.groupby(g).transform("count")
        return ((sira <= np.ceil(n / 5.0)) & s.notna()).to_numpy().astype(float)

    kollar = {"KURA": ("kura", None)}
    for on, olcu in (("", d["gen"].to_numpy()), ("K_", d["genk"].to_numpy())):
        kollar[on + "EN_GENIS"] = ("tek", olcu)
        kollar[on + "EN_DAR"] = ("tek", -olcu)
        kollar[on + "GENIS5"] = ("kura", besli_bayrak(olcu, True))
        kollar[on + "DAR5"] = ("kura", besli_bayrak(olcu, False))

    def siralar(tur, puan):
        if puan is None:
            return [PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k) for k in range(NT)]
        if tur == "tek":
            return [PA.pa_sira_puan(V, puan, PA.PA_TOHUM_TABAN)]
        return [PA.pa_sira_puan(V, puan, PA.PA_TOHUM_TABAN + k) for k in range(NT)]

    hep = PA.pa_hep_tut(P, K)
    hep_d = {y: 1000.0 * (1.0 + hep[y]) for y in range(2014, 2026)}
    print("\nBEKLEMEK yil sonu $: " + " ".join("%d:%.0f" % (y, hep_d[y]) for y in hep_d))
    r_all = V.r
    for ad, (tur, puan) in kollar.items():
        S = siralar(tur, puan)
        yil = {}
        sec_r = []
        for yl in range(2014, 2026):
            d0 = ix("%d-01-01" % yl); d1 = ix("%d-12-31" % yl, "right") - 1
            a = [PA.pa_sim(V, s, d0, d1, "V1", denetim=True) for s in S]
            for o in a:
                kk_ = o["_sec"]; kk_ = kk_[(~V.acik[kk_]) & (V.x[kk_] <= d1)]
                sec_r.append(r_all[kk_])
            tt = np.array([o["toplam_son"] for o in a])
            yil[yl] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)),
                           eksi=float((tt < 1000).mean()), kapali=float(np.median([o["n_kapali"] for o in a])),
                           karli=float(np.mean([o["kar_payi"] for o in a])), en_dusuk=float(np.median([o["en_dusuk"] for o in a])),
                           en_dusuk_min=float(np.min([o["en_dusuk"] for o in a])))
        sr = np.concatenate(sec_r) * 100
        kz = np.array([yil[y]["ortanca"] - 1000 for y in yil])
        oz = dict(ort12=float(kz.mean()), ort2125=float(kz[-5:].mean()), ort1420=float(kz[:7].mean()), eksi_yil=int((kz < 0).sum()),
                  en_kotu=float(kz.min()), en_kotu_yil=int(list(yil)[int(kz.argmin())]), en_iyi=float(kz.max()),
                  bekleme_ustu=int(sum(yil[y]["ortanca"] > hep_d[y] for y in yil)), kapali=float(np.mean([yil[y]["kapali"] for y in yil])),
                  sec_karli=float((sr > 0).mean() * 100), sec_ort=float(sr.mean()), sec_ortanca=float(np.median(sr)),
                  sec_a20=float((sr <= -20).mean() * 100), sec_u20=float((sr >= 20).mean() * 100), sec_kotu5=float(np.percentile(sr, 5)),
                  yil_ici_en_dusuk=float(min(yil[y]["en_dusuk_min"] for y in yil)))
        surekli = {}
        for kn, b0 in (("B1", ix("2014-01-02")), ("B2", ix("2021-01-04"))):
            a = [PA.pa_sim(V, s, b0, V.T - 1, "V1") for s in S]
            tt = np.array([o["toplam_son"] for o in a])
            surekli[kn] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)),
                               alti=float((tt < 1000).mean()), depo=float(np.median([o["D"] for o in a])),
                               yuva=float(np.median([o["N"] for o in a])), dd=float(np.median([o["dd_yuzde"] for o in a])))
        out["para"][ad] = dict(yil=yil, ozet=oz, surekli=surekli, kura=len(S))
        print("\n== %s (%d yol)" % (ad, len(S)))
        print("   yil sonu $: " + " ".join("%d:%.0f" % (y, yil[y]["ortanca"]) for y in yil))
        print("   12 yil ort %+.0f | 2014-20 ort %+.0f | 2021-25 ort %+.0f | eksi yil %d | en kotu %+.0f (%d) | en iyi %+.0f | beklemeyi gecen yil %d/12 | yil ici en dusuk %.0f" % (
            oz["ort12"], oz["ort1420"], oz["ort2125"], oz["eksi_yil"], oz["en_kotu"], oz["en_kotu_yil"], oz["en_iyi"], oz["bekleme_ustu"], oz["yil_ici_en_dusuk"]))
        print("   secilen islemler: yilda %.0f | karli %.1f%% | ort %+.2f%% | ortanca %+.2f%% | en kotu %%5 %+.1f%% | <=-20%%: %.1f%% | >=+20%%: %.1f%%" % (
            oz["kapali"], oz["sec_karli"], oz["sec_ort"], oz["sec_ortanca"], oz["sec_kotu5"], oz["sec_a20"], oz["sec_u20"]))
        for kn in ("B1", "B2"):
            s_ = surekli[kn]
            print("   %s surekli: %.0f [%.0f; %.0f] | 1000 alti %.0f%% | depo %.0f | yuva %.0f | en derin dusus %.0f%%" % (
                kn, s_["ortanca"], s_["p5"], s_["p95"], s_["alti"] * 100, s_["depo"], s_["yuva"], s_["dd"] * 100))
    out["bekleme"] = hep_d
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\nyazildi:", CIKTI)
    return 0


if __name__ == "__main__":
    sys.exit(main())
