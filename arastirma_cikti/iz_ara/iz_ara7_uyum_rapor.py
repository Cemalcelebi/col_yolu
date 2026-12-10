# -*- coding: utf-8 -*-
"""İZ ARA 7 EK — BÖLÜM B (UYUM) AŞAMA 2 raporu: iz_ara7_uyum_sonuc.json (kos çıktısı; değişmez) + satır dosyasından
IZ_ARA7_UYUM_RAPOR.md üretir. Karar kos'ta verildi; bu betik yalnız okur, satır dosyasını yazar ve BİLGİ tablolarını
(portföyler, pazar bazında ortanca / ilk 10, oynaklık beşte biri içinde SEÇİLEN) hesaplar.

  IA_SCR=$SCR/iz_ara python -I iz_ara7_uyum_rapor.py satir     satır dosyası ($IA_SCR/t7u/satir_uyum.parquet)
  IA_SCR=$SCR/iz_ara python -I iz_ara7_uyum_rapor.py portfoy   BİLGİ portföyleri (iz_ara7_uyum_rapor_bilgi.json)
  IA_SCR=$SCR/iz_ara python -I iz_ara7_uyum_rapor.py rapor     IZ_ARA7_UYUM_RAPOR.md
"""
from __future__ import annotations

import os
import sys
import json
import argparse

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_uyum as U  # noqa: E402

DIZ = os.path.dirname(os.path.abspath(__file__))
SONUC = os.path.join(DIZ, "iz_ara7_uyum_sonuc.json")
BILGI = os.path.join(DIZ, "iz_ara7_uyum_rapor_bilgi.json")
RAPOR = os.path.join(DIZ, "IZ_ARA7_UYUM_RAPOR.md")
SATIR = U.u7_yol("satir_uyum.parquet")
MODELLER = ("Y-B", "Y-C", "Y-A")


# ------------------------------------------------------------------ biçim
def yz(x, n=2):
    """oran -> '%1,34' / '-%1,34'."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    s = f"{abs(x) * 100:.{n}f}".replace(".", ",")
    return ("-%" if x < 0 and round(abs(x) * 100, n) != 0 else "%") + s


def sy(x, n=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:.{n}f}".replace(".", ",")


def ar(d):
    return f"{yz(d['fark'])} [{yz(d['alt'])}; {yz(d['ust'])}]"


def ev(b):
    return "—" if b is None else ("EVET" if b else "HAYIR")


def ps(x):
    return "—" if x is None else f"{x:.4f}".replace(".", ",")


# ------------------------------------------------------------------ satır dosyası
def satir_kur() -> pd.DataFrame:
    tah = pd.read_parquet(U.U7_TAHMIN)
    KS = U.u7_joku(U.U7_KESIF_JSON)["M_yildiz"]
    out = []
    for pz in ("ABD", "AVR"):
        d = U.u7_birim(pz)
        oi = pd.read_parquet(U.U7_OLCU_ISLEM[pz])
        oz = pd.read_parquet(U.U7_OZ_PQ[pz], columns=["i", "oyn60"])
        t = tah[tah["pazar"] == pz].drop(columns=["pazar"])
        donem = np.where(d["sinama"], "sinama", np.where(d["egitim"], "egitim", "ambargo_disi"))
        s = pd.DataFrame({"pazar": pz, "i": d["i"].to_numpy(), "sembol": d["sembol"].to_numpy(),
                          "giris_gunu": pd.to_datetime(d["giris_gunu"]).to_numpy(),
                          "cikis_gunu": pd.to_datetime(d["cikis_gunu"]).to_numpy(),
                          "r": d["r"].to_numpy(float), "es_ort": d["es_ort"].to_numpy(float),
                          "esli_fark": d["fark"].to_numpy(float), "uydu": d["uydu"].to_numpy(bool),
                          "sure": d["sure"].to_numpy(), "acik": d["acik"].to_numpy(bool), "donem": donem,
                          "q_" + KS["olcu"]: oi["q_" + KS["olcu"]].to_numpy(),
                          "mstar_uc": U.u7_uc_maske(oi, KS["olcu"], KS["yon"]),
                          "oyn60": oz["oyn60"].to_numpy(float)})
        s = s.merge(t, on="i", how="left", validate="1:1")
        out.append(s)
    S = pd.concat(out, ignore_index=True)
    S.to_parquet(SATIR, index=False)
    return S


def satir() -> pd.DataFrame:
    return pd.read_parquet(SATIR)


# ------------------------------------------------------------------ BİLGİ portföyleri
def portfoy() -> dict:
    S = satir()
    B: dict = {}
    for k, pz in enumerate(("ABD", "AVR")):
        P, K, Hf, Lf = U.u7_panel(pz)
        es = U.u7_es_abd(P, K) if pz == "ABD" else U.u7_es_avr()
        d = U.u7_birim(pz)
        Sp = S[S["pazar"] == pz].set_index("i").loc[d["i"].to_numpy()]
        sin = d["sinama"].to_numpy(bool)
        bas = int(np.searchsorted(P["tarih"].to_numpy("datetime64[ns]"),
                                  np.datetime64(U.U7_SIN_BAS if pz == "ABD" else U.U7_AVR_SIN_BAS), "left"))
        hep = U.B7.b7_hep_tut_L(P, K, bas)
        maskeler = {"TUMU": sin, "M*_UC": sin & Sp["mstar_uc"].to_numpy(bool),
                    "M*_OTEKILER": sin & ~Sp["mstar_uc"].to_numpy(bool)}
        for ad in MODELLER:
            maskeler[f"{ad}_SECILEN"] = sin & Sp[f"secilen_{ad}"].to_numpy(bool)
        B[pz] = {}
        for q, (ad, m) in enumerate(maskeler.items()):
            tab = d[m]
            o = U.u7_p2(P, K, tab, U.B7.b7_es_alt(es, m), tab["r"].to_numpy(float), bas,
                        U.U7_P2_TOHUM + 1000 * k + 10 * q, hep=hep)
            o["n"] = int(m.sum())
            B[pz][ad] = o
            print(pz, ad, "tamam", flush=True)
        del P, K, Hf, Lf
    U.u7_json_yaz(B, BILGI)
    return B


# ------------------------------------------------------------------ satırdan hesaplar
def grup_ozet(f, r, uy, a, b):
    """a = SEÇİLEN / UÇ, b = karşıt: ortanca farkı, ilk 10 hariç D."""
    o = {"ortanca_esli_fark_farki": float(np.median(f[a]) - np.median(f[b])) if a.any() and b.any() else np.nan,
         "uydu_a": float(uy[a].mean()) if a.any() else np.nan, "uydu_b": float(uy[b].mean()) if b.any() else np.nan,
         "n_a": int(a.sum()), "n_b": int(b.sum())}
    if a.sum() > 10:
        fa = f[a]
        o["D_ilk10_haric"] = float(np.mean(np.sort(fa)[:-10]) - np.mean(f[b]))
    return o


def mutlak(r, su, uy):
    return U.u7_mutlak(np.asarray(r, float), np.asarray(su, float), np.asarray(uy, bool))


def rapor() -> str:
    R = U.u7_joku(SONUC)
    KS = U.u7_joku(U.U7_KESIF_JSON)
    EG = U.u7_joku(U.U7_EGIT_JSON)
    PL = U.u7_joku(U.U7_PL_JSON)
    KAL = U.u7_joku(U.U7_KAL_JSON)
    BI = U.u7_joku(BILGI) if os.path.exists(BILGI) else None
    S = satir()
    s = S[S["donem"] == "sinama"]
    MS = KS["M_yildiz"]
    L: list = []
    w = L.append

    w("# İZ ARAMA DEVRİ 7 EK — BÖLÜM B (UYUM): banda dokunup geri dönmeye uyan hisseyi önceden bulan ölçü ve makine — RAPOR (AŞAMA 2)")
    w("")
    w(f"Ön kayıt 05b2d8c + EK 4 267b421; mühür ea65d98 (kod sha {R['muhur']['kod_sha256'][:12]}…). `kos` TEK KEZ koştu "
      f"({R['zaman']}; {round(R['sure_sn'])} sn). Sayılar iz_ara7_uyum_sonuc.json (kos çıktısı) ve satır dosyasından bu "
      "betikle (iz_ara7_uyum_rapor.py) üretildi. Oranlar yüzde; D = ortalama eşli fark farkı (yüzde puan).")
    w("")
    w(f"Sınama birimi: ABD {R['n_sinama']['ABD']:,} işlem (giriş 2021-01-04 .. 2026-05-29), AVRUPA {R['n_sinama']['AVR']:,} "
      "işlem (giriş 2017-01-02 .. 2026-05-29). UYDU = kârlı kapandı VE süre <= 40 gün.".replace(",", "."))
    w("")

    # ---------------- BULGU TABLOSU
    w("## BULGU TABLOSU")
    w("")
    w("Birincil: U2 (M* = adım verimi `verim`, yüksek beşte bir), Y-B (ağaç), Y-C (LSTM). Y-A (lojistik) bilgi. "
      "U2'de grup = UÇ / ÖTEKİLER; makinelerde SEÇİLEN / SEÇİLMEYEN.")
    w("")
    w("| Kol | Kapsam | UYDU payı (grup / karşıt) | UYDU farkı [%95] | D [%95] | p tek (D) | ham r farkı | ilk 10 hariç D | ortanca eşli fark farkı |")
    w("|---|---|---|---|---|---|---|---|---|")
    kollar = [("U2", "mstar_uc")] + [(m, f"secilen_{m}") for m in MODELLER]
    for ad, sut in kollar:
        k = R[ad]["karar"]
        for kap in ("BİRLEŞİK", "ABD", "AVR"):
            sub = s if kap == "BİRLEŞİK" else s[s["pazar"] == kap]
            a = sub[sut].to_numpy(bool)
            f = sub["esli_fark"].to_numpy(float); r = sub["r"].to_numpy(float); uy = sub["uydu"].to_numpy(bool)
            g = grup_ozet(f, r, uy, a, ~a)
            if kap == "BİRLEŞİK":
                uf, D, p, rf, d10 = k["uydu_farki"], k["D"], k["p_tek"], k["r_farki"], k["D_ilk10_haric"]
            else:
                pk = k["pazar"][kap]
                uf, D, p, rf, d10 = pk["uydu_farki"], pk["D"], pk["D"]["p_tek"], pk["r_farki"], g.get("D_ilk10_haric")
            w(f"| {ad} | {kap} | {yz(g['uydu_a'], 1)} / {yz(g['uydu_b'], 1)} | {ar(uf)} | {ar(D)} | {ps(p)} | {yz(rf)} | "
              f"{yz(d10)} | {yz(g['ortanca_esli_fark_farki'])} |")
    w("")
    w("| Kol | (a) TANIYOR | (b) KAZANDIRIYOR | (c) KULLANILABİLİR | ETİKET (ön kayıt) | BH için p (D, tek yanlı) |")
    w("|---|---|---|---|---|---|")
    for ad, _ in kollar:
        k = R[ad]["karar"]
        c = R[ad]["portfoy"].get("c")
        w(f"| {ad}{' (bilgi)' if ad == 'Y-A' else ''} | {ev(k['a'])} | {ev(k['b'])} | "
          f"{'ölçülmedi ((a) ya da (b) HAYIR)' if c is None else ev(c)} | {R[ad]['etiket']['etiket']} | {ps(k['p_tek'])} |")
    w("")
    k = R["U2"]["karar"]
    w(f"OKUMA (sayı): U2'de UÇ işlemlerinin eşli farkı ÖTEKİLER'den {yz(k['D']['fark'])} [{yz(k['D']['alt'])}; "
      f"{yz(k['D']['ust'])}] yüksek, iki pazarda da aynı yönde ((b) şartlarının hepsi EVET); ama UYDU payı farkı "
      f"{yz(k['uydu_farki']['fark'])} [{yz(k['uydu_farki']['alt'])}; {yz(k['uydu_farki']['ust'])}] (alt uç < 0): "
      "ön kayıttaki etiket kuralı (a) HAYIR ise 'TANIMIYOR' der ve (b)'ye bakmaz. Makinelerin üçü de UYDU'yu tanıyor "
      "(alt uç > 0) ama seçtiklerinin eşli farkı seçmediklerinden farklı değil.")
    w("")
    w("Plasebo (AŞAMA 1): Y-B (b) EVET " + f"{PL['Y-B']['b_evet_sayisi']} / {PL['Y-B']['tekrar']}, Y-C "
      f"{PL['Y-C']['b_evet_sayisi']} / {PL['Y-C']['tekrar']} (temiz). Kalibrasyon Y-B {KAL['yakalanan']} / {KAL['tekrar']} "
      "(tamam): 'TUTMADI' etiketleri geçerli.")
    w("")
    w(f"SEÇİLEN eşiği: sınama işlemlerinin hepsinde eşik pazarın son 250 satırlık tahminlerinden kuruldu (eğitim eşiğine "
      f"düşen pay: " + ", ".join(f"{a} {yz(v, 1)}" for a, v in R["esik_kaynagi_egitim_payi"].items()) + ").")
    w("")

    # ---------------- 32 ADAY
    w("## 32 ADAY (bilgi)")
    w("")
    kes = {t["aday"]: t for t in KS["tablo"]}
    abd = {t["aday"]: t for t in R["U2_bilgi_32_aday_pazar"]["ABD"]}
    avr = {t["aday"]: t for t in R["U2_bilgi_32_aday_pazar"]["AVR"]}
    bir = {t["aday"]: t for t in R["U2_bilgi_32_aday_sinama"]}
    from scipy.stats import spearmanr
    ad_ = list(kes)
    kd = np.array([kes[a]["D"] for a in ad_])
    rho_abd = spearmanr(kd, [abd[a]["D"] for a in ad_]).correlation
    rho_avr = spearmanr(kd, [avr[a]["D"] for a in ad_]).correlation
    w(f"Keşif D sırası ile sınama D sırası arasında Spearman: birleşik {sy(R['U2_bilgi_kesif_sinama_sira_kor'])}, "
      f"ABD {sy(rho_abd)}, AVRUPA {sy(rho_avr)}.")
    w("")
    w("| Aday | Keşif şartı | Keşif D (ABD 2014-19) | Sınama D birleşik | ABD sınama D | AVRUPA D | ABD UYDU UÇ / ÖT. | AVRUPA UYDU UÇ / ÖT. |")
    w("|---|---|---|---|---|---|---|---|")
    for a in sorted(ad_, key=lambda x: -kes[x]["D"]):
        w(f"| {a}{' (M*)' if a == MS['aday'] else ''} | {'EVET' if kes[a]['sartlar'] else 'hayır'} | {yz(kes[a]['D'])} | "
          f"{yz(bir[a]['D'])} | {yz(abd[a]['D'])} | {yz(avr[a]['D'])} | {yz(abd[a]['uydu_uc'], 1)} / "
          f"{yz(abd[a]['uydu_otekiler'], 1)} | {yz(avr[a]['uydu_uc'], 1)} / {yz(avr[a]['uydu_otekiler'], 1)} |")
    w("")
    w("Keşifte şartı sağlayan 5 aday: " + "; ".join(
        f"{a} keşif {yz(kes[a]['D'])} -> ABD {yz(abd[a]['D'])}, AVRUPA {yz(avr[a]['D'])}"
        for a in sorted(ad_, key=lambda x: -kes[x]["D"]) if kes[a]["sartlar"]) + ".")
    w("")
    w("Saygı ölçüleri (EK 4; M15 / M16): " + "; ".join(
        f"{a} keşif {yz(kes[a]['D'])} -> ABD {yz(abd[a]['D'])}, AVRUPA {yz(avr[a]['D'])} "
        f"(UYDU ABD {yz(abd[a]['uydu_uc'], 1)} / {yz(abd[a]['uydu_otekiler'], 1)})"
        for a in ("tasma_derinlik:dusuk", "tasma_derinlik:yuksek", "tasma_gun:dusuk", "tasma_gun:yuksek")) + ".")
    w("")
    w("Bu tablo karar değildir (tek birincil U2 = M*); 32 aday arasından sınamada seçim yapılmaz.")
    w("")

    # ---------------- TÜR KONTROLÜ
    T = R["U2"]["tur_kontrolu"]
    w("## TÜR KONTROLÜ")
    w("")
    w("Aynı hisse, sinyal gününün ayında, sinyalsiz rastgele bir günde aynı çıkış kuralıyla açılan işlem; eşli fark aynı "
      "yöntemle (hissenin kendisi eşten çıkarılır).")
    w("")
    w("| Grup | Kural işlemi n | Kural eşli fark | Rastgele gün n | Rastgele gün eşli fark | KURAL PAYI |")
    w("|---|---|---|---|---|---|")
    for g in ("UC", "OTEKILER"):
        t = T[g]
        w(f"| {'UÇ' if g == 'UC' else 'ÖTEKİLER'} | {t['n_kural']} | {yz(t['kural_esli_fark'])} | {t['n_rastgele']} | "
          f"{yz(t['rastgele_esli_fark'])} | {yz(t['kural_payi'])} |")
    w("")
    w(f"UÇ'un kural payı ÖTEKİLER'den büyük: {ev(T['uc_kural_payi_otekilerden_buyuk'])}. 'HİSSE TÜRÜ ETKİSİ' etiketi "
      "ön kayıtta yalnız (a) ve (b) EVET iken uygulanır; (a) HAYIR olduğu için etiket TANIMIYOR'dur. Bilgi: UÇ'un "
      "üstünlüğü kural payında da görülüyor (tür etkisi tek başına açıklamıyor). Rastgele gün işlemlerinin eşli farkı "
      "iki grupta da eksi (keşifte de öyleydi).")
    w("")

    # ---------------- İKİ KUYRUK
    w("## İKİ KUYRUK (sınama; birleşik)")
    w("")
    w("| Grup | n | kazanan | ortalama r | ortanca r | en kötü %5 | r <= -%20 | r >= +%20 | ortanca süre | UYDU |")
    w("|---|---|---|---|---|---|---|---|---|---|")

    def satir_m(ad, m):
        o = mutlak(s["r"][m], s["sure"][m], s["uydu"][m])
        w(f"| {ad} | {o['n']} | {yz(o['kazanan_payi'], 1)} | {yz(o['ortalama'])} | {yz(o['ortanca'])} | "
          f"{yz(o['en_kotu_5'], 1)} | {yz(o['r_le_eksi20_payi'], 1)} | {yz(o['r_ge_arti20_payi'], 1)} | "
          f"{sy(o['sure_ortanca'], 0)} | {yz(o['uydu_payi'], 1)} |")
    u = s["mstar_uc"].to_numpy(bool)
    satir_m("M* UÇ", u); satir_m("M* ÖTEKİLER", ~u); satir_m("TÜMÜ", np.ones(len(s), bool))
    for m in MODELLER:
        a = s[f"secilen_{m}"].to_numpy(bool)
        satir_m(f"{m} SEÇİLEN", a); satir_m(f"{m} SEÇİLMEYEN", ~a)
    w("")
    w("Oynaklık beşte biri içinde (aynı giriş ayında oyn60 beşte biri; 0 = en sakin):")
    w("")
    w("| oyn beşte biri | M* UÇ n | UÇ r <= -%20 | ÖT. r <= -%20 | UÇ r >= +%20 | ÖT. r >= +%20 | UÇ eşli | ÖT. eşli | Y-B SEÇ. n | Y-B SEÇ. r <= -%20 | Y-B SEÇMEYEN r <= -%20 | Y-B SEÇ. eşli | Y-B SEÇMEYEN eşli |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    ay = pd.to_datetime(s["giris_gunu"]).dt.to_period("M").astype("int64").to_numpy()
    oy = s["oyn60"].to_numpy(float)
    qo = np.full(len(s), -1)
    for a_ in np.unique(ay):
        m = (ay == a_) & np.isfinite(oy)
        if m.sum() >= 5:
            qo[m] = np.searchsorted(np.percentile(oy[m], [20, 40, 60, 80]), oy[m], "right")
    rr = s["r"].to_numpy(float); ff = s["esli_fark"].to_numpy(float); sb = s["secilen_Y-B"].to_numpy(bool)
    kuy = {x["oyn_besli"]: x for x in R["U2_bilgi_iki_kuyruk_oyn"]}
    for q in range(5):
        m = qo == q
        x = kuy[q]
        w(f"| {q} | {x['n_uc']} | {yz(x['uc_r_le_eksi20'], 1)} | {yz(x['otekiler_r_le_eksi20'], 1)} | "
          f"{yz(x['uc_r_ge_arti20'], 1)} | {yz(x['otekiler_r_ge_arti20'], 1)} | {yz(x['uc_esli'])} | {yz(x['otekiler_esli'])} | "
          f"{int((m & sb).sum())} | {yz(np.mean(rr[m & sb] <= -0.2), 1)} | {yz(np.mean(rr[m & ~sb] <= -0.2), 1)} | "
          f"{yz(np.mean(ff[m & sb]))} | {yz(np.mean(ff[m & ~sb]))} |")
    w("")

    # ---------------- MAKİNE
    w("## MAKİNE")
    w("")
    w("Eğitim (ABD 2014-19; modelin gördüğü veri) ve sınama (ABD 2021-26 + AVRUPA) yan yana; ezber payı = eğitim - sınama.")
    w("")
    w("| Kol | Eğitim UYDU farkı | Sınama UYDU farkı | Eğitim D [%95] | Sınama D [%95] | D ezber payı |")
    w("|---|---|---|---|---|---|")
    et = EG["egitim_tablolari"]; em = EG["egitim_makinesiz_taban"]
    for ad in MODELLER:
        e = et[ad]["karar"]; k = R[ad]["karar"]
        w(f"| {ad} | {yz(e['uydu_farki']['fark'], 1)} | {yz(k['uydu_farki']['fark'], 1)} | {ar(e['D'])} | {ar(k['D'])} | "
          f"{yz(e['D']['fark'] - k['D']['fark'])} |")
    for ad, kk in (("M* UÇ (makinesiz)", R["U2"]["karar"]), ("Ç387 kural (i) (makinesiz)",
                                                               R["makinesiz_taban"]["C387_kural_i"]["karar"])):
        e = em["M*_UC" if ad.startswith("M*") else "C387_kural_i"]
        w(f"| {ad} | {yz(e['uydu_farki']['fark'], 1)} | {yz(kk['uydu_farki']['fark'], 1)} | {ar(e['D'])} | {ar(kk['D'])} | "
          f"{yz(e['D']['fark'] - kk['D']['fark'])} |")
    w("")
    w(f"Doğrulama log kaybı (AŞAMA 1): sabit taban {sy(EG['dogrulama_log_kayip_sabit'], 5)}, Y-A "
      f"{sy(EG['Y-A']['dogrulama_log_kayip'], 5)}, Y-B {sy(EG['Y-B']['dogrulama_log_kayip'], 5)} (ızgara 3 x 200), "
      f"Y-C {sy(EG['Y-C']['dogrulama_log_kayip'], 5)} (250 günlük dizi).")
    w("")
    w("Permütasyon önemi (Y-B; log kaybı artışı): doğrulama (AŞAMA 1) ve ABD sınama (AŞAMA 2), ilk 15:")
    w("")
    w("| # | Doğrulama | artış | ABD sınama | artış |")
    w("|---|---|---|---|---|")
    pd_ = EG["Y-B"]["permutasyon_onemi_dogrulama_ilk15"]; pS = R["olcu_ciktisi"]["Y-B_permutasyon_onemi_sinama_ABD_ilk15"]
    for q in range(15):
        w(f"| {q + 1} | {pd_[q]['ozellik']} | {sy(pd_[q]['log_kayip_artisi'], 5)} | {pS[q]['ozellik']} | "
          f"{sy(pS[q]['log_kayip_artisi'], 5)} |")
    w("")
    yc = R["olcu_ciktisi"].get("Y-C_ozellik_sira_kor_ilk10", [])
    w("Y-C tahmininin özelliklerle sıra korelasyonu (sınama; ilk 10): " +
      ", ".join(f"{x['ozellik']} {sy(x['rho'])}" for x in yc) + ".")
    ya = R["olcu_ciktisi"].get("Y-C_artik_ayirma")
    if ya:
        k = ya["karar"]
        w(f"Y-C'nin 50 özellikle açıklanamayan kısmı (artık > eğitim 80. yüzdeliği): UYDU farkı {ar(k['uydu_farki'])}, "
          f"D {ar(k['D'])}.")
    w("")
    if BI:
        w("Portföyler (BİLGİ; ön kayıtta (c) yalnız (a) ve (b) EVET iken ölçülür ve hiçbir kolda ölçülmedi; burada karar "
          "değil, istenen bilgi olarak; 10 yuva, %0,2 maliyet, 200 dolum sırası ortancası, sınama başlangıcından):")
        w("")
        w("| Pazar | Grup | n | toplam | yıllık | yıl sonu en büyük düşüş | rastgele p50 | rastgele p90 | rastgele yüzdelik | hep tut L yıllık |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for pz in ("ABD", "AVR"):
            for g, o in BI[pz].items():
                w(f"| {pz} | {g} | {o['n']} | {yz(o['kural_maliyetli_toplam'], 1)} | {yz(o['kural_maliyetli_yillik'], 1)} | "
                  f"{yz(o['kural_en_buyuk_dusus_yil_sonu'], 1)} | {yz(o['rastgele_maliyetli_p50'], 1)} | "
                  f"{yz(o['rastgele_maliyetli_p90'], 1)} | {yz(o['kural_rastgele_yuzdelik'], 0)} | {yz(o['hep_tut_L_yillik'], 1)} |")
        w("")

    # ---------------- ÖLÇÜ ÇIKTISI
    w("## ÖLÇÜ ÇIKTISI: M* (verim yüksek) UÇ işlemlerinin mutlak tablosu, üç dönem")
    w("")
    w("| Dönem | Grup | n | kazanan | ortalama r | ortanca r | en kötü %5 | r <= -%20 | ortanca süre | portföy yıllık | en büyük düşüş |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for don, sub, pz in (("ABD eğitim 2014-19", S[(S["pazar"] == "ABD") & (S["donem"] == "egitim")], None),
                         ("ABD sınama 2021-26", s[s["pazar"] == "ABD"], "ABD"), ("AVRUPA 2017-26", s[s["pazar"] == "AVR"], "AVR")):
        uu = sub["mstar_uc"].to_numpy(bool)
        for g, m, pk in (("UÇ", uu, "M*_UC"), ("ÖTEKİLER", ~uu, "M*_OTEKILER"), ("TÜMÜ", np.ones(len(sub), bool), "TUMU")):
            o = mutlak(sub["r"][m], sub["sure"][m], sub["uydu"][m])
            py = pdus = "—"
            if pz and BI:
                py = yz(BI[pz][pk]["kural_maliyetli_yillik"], 1); pdus = yz(BI[pz][pk]["kural_en_buyuk_dusus_yil_sonu"], 1)
            elif pz is None:
                py = pdus = "ölçülmedi"
            w(f"| {don} | {g} | {o['n']} | {yz(o['kazanan_payi'], 1)} | {yz(o['ortalama'])} | {yz(o['ortanca'])} | "
              f"{yz(o['en_kotu_5'], 1)} | {yz(o['r_le_eksi20_payi'], 1)} | {sy(o['sure_ortanca'], 0)} | {py} | {pdus} |")
    w("")
    kal = R["U2_bilgi_kalicilik"]
    w("M*'ın hisse düzeyinde kalıcılığı (bu yıl sonu UÇ'ta olan hissenin gelecek yıl sonu da UÇ'ta olma payı; şans %20): " +
      "; ".join(f"{pz} " + ", ".join(f"{x['yil']} {yz(x['gelecek_yil_uc_payi'], 0)}" for x in kal[pz]["yillar"]) for pz in kal) + ".")
    w("")

    # ---------------- AVRUPA
    w("## AVRUPA")
    w("")
    w("Avrupa bakılmamış doğrulama kolu olarak birleşik karara girdi (ayrı satırlar BULGU TABLOSU'nda). Hiçbir kolda "
      "pazar anlamlı ters değil. Avrupa'da M* UÇ'un UYDU farkı " +
      ar(R["U2"]["karar"]["pazar"]["AVR"]["uydu_farki"]) + " (ABD'de " + ar(R["U2"]["karar"]["pazar"]["ABD"]["uydu_farki"]) +
      "); D " + ar(R["U2"]["karar"]["pazar"]["AVR"]["D"]) + ". Avrupa fiyatları temettü düzeltmesiz; yalnız bugün işlem "
      "gören büyük / orta şirketler.")
    w("")
    w("## PLASEBO / KALİBRASYON (AŞAMA 1)")
    w("")
    w(f"Karıştırma plasebosu (UYDU, eşli fark ve r aynı giriş ayında birlikte karıştırılır, model yeniden eğitilir): "
      f"Y-B (b) EVET {PL['Y-B']['b_evet_sayisi']} / 20, (a) EVET {PL['Y-B']['a_evet_sayisi']} / 20; Y-C (b) EVET "
      f"{PL['Y-C']['b_evet_sayisi']} / 3. Kalibrasyon (verim en düşük beşte birine +%1,5 eşli fark ve r, UYDU olmayanların "
      f"%15'i UYDU; kapsama {yz(KAL['kapsama_payi_kullanilan'], 1)}): Y-B {KAL['yakalanan']} / 5 yakaladı.")
    w("")
    w("## SINIRLAR")
    w("")
    w("- Yalnız bugün yaşayan hisseler (ABD ve Avrupa); mutlak getiriler yukarı yanlı.")
    w("- ABD sınama dönemi Ç387'de bir kez açılmıştı (ikinci bakış); Avrupa ilk kez açıldı.")
    w("- Avrupa fiyatları temettü düzeltmesiz; 4 saatlik veri yok.")
    w("- Portföyler bilgi olarak hesaplandı; (c) ön kayıt gereği ölçülmedi.")
    w("- Geçen sonuç en çok ADAY olurdu; çoklu sınama (BH) ailesini ana model kurar.")
    w("")
    w("## KONTROL LİSTESİ")
    w("")
    w("IZ_ARA7_UYUM_KONTROL.md (K1-K13 EVET, K14 UYGULANMAZ; U1-U24). `kos` IZ_KARNE kapısından geçti, mühür commit "
      "ea65d98 doğrulandı (mühür dosyası commit'tekiyle bayt bayt aynı, kod / kontrol / 18 ara dosya sha256'ları aynı), "
      "kos_yapildi.txt yazıldı (tek koşu). Kos sonrası yeniden üretim (K11): Y-B SEÇİLEN n "
      f"{R['yeniden_uretim']['Y-B_secilen_n']}, eşli fark SEÇİLEN {yz(R['yeniden_uretim']['Y-B_secilen_ort_esli'])} / "
      f"SEÇİLMEYEN {yz(R['yeniden_uretim']['Y-B_secilmeyen_ort_esli'])} (parquet'lerden ayrı kodla).")
    w("")
    w("## SAPMA")
    w("")
    w("- AŞAMA 1 sapmaları: KONTROL dosyası U22 (M15 / M16 olay ve pencere yorumu), U23 (ad çakışması; ölçü sütunları `u_` "
      "önekli), U24 (kesme testinde tahmin toleransı 1e-12).")
    w("- Rapordaki portföyler, ortanca farkı, pazar bazında 'ilk 10 hariç D' ve oynaklık beşte biri içinde SEÇİLEN "
      "satırları kos çıktısında yoktu; bu betik satır dosyasından BİLGİ olarak hesapladı (karar değişmez).")
    w("- Ortanca süre işlem başına panel satırı (x - g).")
    w("")
    w("## HATA")
    w("")
    w("- AŞAMA 1: (1) sentetik test beklentisi D-20 olayında yanlış yazılmıştı (3/6 -> 4/6); (2) kesme testinde tahminler "
      "kayan noktada birebir istendi (1,1e-16 fark); (3) özellik adı çakışması (`sal_dk` iki kez); (4) model dosyası "
      "`__main__` sınıf adıyla yazıldı. Dördü de koşudan / mühürden önce düzeltildi.")
    w("- AŞAMA 2: kos sırasında bellek ölçüm döngüsü yanlış süreci izledi: kos'un en yüksek belleği ÖLÇÜLEMEDİ "
      "(koşu 116 sn'de hata vermeden bitti; 6 GB tavanının tutulduğu doğrulanmadı).")
    w("")
    w("## ÖNERİLEN DEFTER KAYDI (taslak; defteri yalnız ana model yazar)")
    w("")
    k = R["U2"]["karar"]; kb = R["Y-B"]["karar"]; kc = R["Y-C"]["karar"]
    w(f"Ç (BÖLÜM B UYUM; ABD sınama 2021-26 + Avrupa 2017-26; 83.020 işlem): Bollinger (20; 2) stopsuz işlemlerinde "
      f"banda dokunup 40 günde kârla dönen (UYDU) işlemi önceden ayıran ölçü aranıp 32 adaydan ABD 2014-19'da adım "
      f"verimi yüksek beşte bir (M*) seçildi. Sınamada M* UÇ işlemleri eşlerinden {yz(k['D']['fark'])} "
      f"[{yz(k['D']['alt'])}; {yz(k['D']['ust'])}] daha iyi (iki pazarda aynı yön) ama UYDU payı farkı anlamsız "
      f"({yz(k['uydu_farki']['fark'])}): etiket TANIMIYOR. Makine (ağaç / LSTM / lojistik) UYDU'yu tanıyor (ağaç "
      f"{yz(kb['uydu_farki']['fark'])}, LSTM {yz(kc['uydu_farki']['fark'])}) ama seçtiklerinin eşli farkı aynı "
      f"(ağaç {yz(kb['D']['fark'])} [{yz(kb['D']['alt'])}; {yz(kb['D']['ust'])}], LSTM {yz(kc['D']['fark'])}): "
      "TANIYOR AMA KAZANDIRMIYOR: TUTMADI. Plasebo temiz, kalibrasyon 5 / 5. Saygı ölçüleri (taşma derinliği / günü) "
      "keşifte ve sınamada ayırmadı. Kural yazılmadı. BH p: U2 " + ps(k["p_tek"]) + ", Y-B " + ps(kb["p_tek"]) + ", Y-C " +
      ps(kc["p_tek"]) + ".")
    w("")
    w("## DENETİM İÇİN DOSYALAR")
    w("")
    w(f"- Satır dosyası (işlem başına): `{SATIR}`. Sütunlar: pazar, i, sembol, giris_gunu, cikis_gunu, r, es_ort, "
      f"esli_fark (= r - es_ort), uydu, sure, acik, donem (egitim / ambargo_disi / sinama), q_verim (M* beşte biri, "
      "-1 = eksik), mstar_uc (UÇ bayrağı), oyn60, sinama, tahmin_Y-B / tahmin_Y-C / tahmin_Y-A, secilen_Y-B / "
      "secilen_Y-C / secilen_Y-A.")
    w("- Yeniden üretim: `s = df[df.donem == 'sinama']`; D = s[s.mstar_uc].esli_fark.mean() - s[~s.mstar_uc].esli_fark.mean(); "
      "UYDU payları s.groupby('mstar_uc').uydu.mean(); makinede mstar_uc yerine secilen_<model>; pazar ayrımı için "
      "pazar sütunu. Güven aralıkları pazar x giriş ayı kümeli özyükleme (B = 10.000; iz_ara7_uyum.u7_karar_ab).")
    w(f"- Kos çıktısı: `{SONUC}`; bilgi portföyleri: `{BILGI}`; tahminler `{U.U7_TAHMIN}`; mühür "
      "arastirma_cikti/iz_ara/iz_ara7_uyum_muhur.json; ara dosyalar " + U.U7_DIR + ".")
    w("")
    metin = "\n".join(L) + "\n"
    with open(RAPOR, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("komut", choices=["satir", "portfoy", "rapor"])
    a = ap.parse_args()
    {"satir": satir_kur, "portfoy": portfoy, "rapor": rapor}[a.komut]()
    print("tamam", a.komut)
