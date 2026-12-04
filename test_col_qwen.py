# -*- coding: utf-8 -*-
"""test_col_qwen: COL_QWEN_R1 paketi (arastirma_cikti/col_qwen/col_qwen_paket.py) denetimi.
Veri / paket yoksa ilgili sınamalar 'ATLANDI' der ve geçer. Kullanım: python test_col_qwen.py [paket_yolu]"""
import io
import json
import lzma
import os
import pickle
import re
import subprocess
import sys
import zipfile

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "arastirma_cikti", "col_qwen"))
import col_qwen_paket as Q  # noqa: E402

# 'kesif' bölüm seçicidir (yalnız COL_QWEN_R1 keşif sınamaları + defter); paket yolu değildir
_ARG = [a for a in sys.argv[1:] if a not in ("kesif", "kesif2", "kesif3", "kesif4", "kesif5", "a1")]
PAKET = _ARG[0] if _ARG else os.path.join(Q.CQ_HAM, "COL_QWEN_R1.xlsx")
SONUC = {"GECTI": 0, "ATLANDI": 0, "KALDI": 0}


def sina(ad, f):
    try:
        r = f()
        if r == "ATLANDI":
            SONUC["ATLANDI"] += 1; print(f"ATLANDI  {ad}")
        else:
            SONUC["GECTI"] += 1; print(f"GECTI    {ad}" + (f"  ({r})" if r else ""))
    except AssertionError as ex:
        SONUC["KALDI"] += 1; print(f"KALDI    {ad}: {ex}")
    except Exception as ex:  # beklenmeyen hata da kalır
        SONUC["KALDI"] += 1; print(f"KALDI    {ad}: {type(ex).__name__}: {ex}")


def var(*y):
    return all(os.path.exists(x) for x in y)


_C = {}


def paket():
    if "p" not in _C:
        _C["p"] = Q.paket_oku(PAKET)
    return _C["p"]


def anahtar():
    if "a" not in _C:
        with open(os.path.join(Q.CQ_HAM, "paket_anahtar.pkl"), "rb") as f:
            _C["a"] = pickle.load(f)["pencere"]
    return _C["a"]


def t_kod_yasak():
    m = open(Q.__file__, encoding="utf-8").read()
    assert not re.search(r"GT11_|gt11_|COLB_|colb_goz", m), "kod GT11 / COLB dosya adı içeriyor"
    try:
        Q._kapi_yol("/x/GT11_onay_anahtar.json"); raise AssertionError("kapı GT11'i durdurmadı")
    except Q.CQHata:
        pass


def t_oku_kodu():
    if not var(PAKET):
        return "ATLANDI"
    z = zipfile.ZipFile(PAKET)
    bars = pd.read_csv(io.BytesIO(lzma.decompress(z.read("data/bars.csv.xz"))))
    wins = pd.read_excel(PAKET, sheet_name="WINDOWS")
    assert list(bars.columns) == ["win_id", "bar", "o", "h", "l", "c", "v", "in_region", "ok"]
    assert bars.win_id.nunique() == len(wins)
    oku = pd.read_excel(PAKET, sheet_name="OKU", header=None)[0].dropna().astype(str).tolist()
    m = "\n".join(oku)
    assert f"bars has {len(bars)} rows for {len(wins)} windows" in m, "OKU sayıları paketle aynı değil"
    assert "{" not in m.replace("{…}", ""), "OKU'da doldurulmamış yer"
    assert z.getinfo("data/bars.csv.xz").compress_type == zipfile.ZIP_STORED
    return f"{len(bars)} bar, {len(wins)} pencere"


def t_kimlik():
    if not var(PAKET, Q.CQ_YOL["sinav_pkl"]):
        return "ATLANDI"
    sem, yasak = Q.kimlik_metinleri()
    T = Q.metin_tara(PAKET, sem, yasak)
    assert T["temiz"], T["bulgu"][:10]
    # gömülü CSV: yalnız sayı ve win_id
    BR, WN, _ = paket()
    assert BR.win_id.str.fullmatch(r"W\d{4}").all()
    for k in ("note_en",):
        if k in WN:
            assert WN[k].isna().all() or not WN[k].astype(str).str.contains("Cemal").any()


def t_olcek_bolge():
    if not var(PAKET):
        return "ATLANDI"
    BR, WN, _ = paket()
    son = BR.groupby("win_id").c.last()
    assert np.allclose(son.to_numpy(float), 100.0, atol=1e-6), "son kapanış 100 değil"
    W = WN.set_index("win_id")
    for w, g in BR.groupby("win_id"):
        r = W.loc[w]; b = np.zeros(len(g), int)
        if pd.notna(r.region_start):
            b[int(r.region_start):int(r.region_end) + 1] = 1
        assert (g.in_region.to_numpy() == b).all(), f"{w}: in_region bölge dışında"
        assert (g.bar.to_numpy() == np.arange(len(g))).all() and len(g) == int(r.n_bars)
    assert ((WN.family == "BACKGROUND") == WN.region_start.isna()).all()


def t_sayim():
    if not var(PAKET, Q.CQ_YOL["bolme"], Q.CQ_YOL["paket_json"]):
        return "ATLANDI"
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8")); J = json.load(open(Q.CQ_YOL["paket_json"], encoding="utf-8"))
    BR, WN, _ = paket()
    assert (WN.family == "LIBRARY").sum() == len(B["library"])
    for l in ("LIB_YES", "LIB_NO"):
        assert (WN.label == l).sum() == sum(e["label"] == l for e in B["library"]), l
    assert (WN.family == "BACKGROUND").sum() == J["oku_sayilar"]["n_bg"]
    assert set(WN.family) == {"LIBRARY", "BACKGROUND"}, "GT / DS ailesi pakette"
    assert J["paket_sha256"] == Q._sha(PAKET), "PAKET.json sha paketle aynı değil"
    return f"LIBRARY {len(B['library'])} (LIB_NO {(WN.label == 'LIB_NO').sum()}), BG {J['oku_sayilar']['n_bg']}"


def t_lib_uzunluk():
    if not var(PAKET, Q.CQ_YOL["kitaplik_olcu"], Q.CQ_YOL["kalibre_veri"]):
        return "ATLANDI"
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8")); A = anahtar(); BR, WN, _ = paket()
    W = WN.set_index("win_id"); KT = {int(k["no"]): k for k in Q.kitaplik_oku()}; notlar = []
    for w, v in A.items():
        if v["family"] != "LIBRARY":
            continue
        L = int(W.loc[w].region_end - W.loc[w].region_start + 1); H = v["ham"]
        zon = H.index[int(W.loc[w].region_start):]
        assert str(zon[0].date()) >= v["ref"]["bas"] and str(zon[-1].date()) <= v["ref"]["bit"], f"{w}: bölge tarihleri listeyle uyuşmuyor"
        if v["ref"].get("kaynak_liste") == "kitaplik":
            k = KT[int(v["ref"]["kitaplik_no"])]
            if L != int(k["bar"]):
                VB = Q.veri_mi("BIST", "tam").get(k["sembol"])
                assert VB is not None, f"{w}: uzunluk {L} != kitaplık {k['bar']}"
                vz = set(VB.index[(VB.index >= pd.Timestamp(k["bas"])) & (VB.index <= pd.Timestamp(k["bit"]))])
                assert vz <= set(zon) and len(set(zon) - vz) == L - int(k["bar"]), f"{w}: uzunluk farkı açıklanamadı"
                notlar.append(f"no {k['no']}: {L} / {k['bar']} (kitaplık verisinde {L - int(k['bar'])} gün eksik)")
    return "; ".join(notlar) or "hepsi aynı"


def t_sinav_sizinti():
    if not var(PAKET, Q.CQ_YOL["sinav_pkl"]):
        return "ATLANDI"
    BR, _, _ = paket()
    with open(Q.CQ_YOL["sinav_pkl"], "rb") as f:
        S = pickle.load(f)["pencere"]
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8"))
    assert len(S) == len(B["sinav_gt"]) + len(B["sinav_ds"])
    r = Q.sinav_sizinti(BR, S)
    assert not r["pakette_bulunan"], f"sınav penceresi pakette: {r['pakette_bulunan'][:5]}"
    return f"{len(S)} sınav penceresi"


def t_bg_sembol_tarih():
    if not var(PAKET, os.path.join(Q.CQ_HAM, "paket_anahtar.pkl")):
        return "ATLANDI"
    A = anahtar(); X = Q.sinav_sembolleri(); B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8"))
    for r in B["sinav_gt"]:
        X[r["pazar"]].add(r["sembol"])
    pz = {"TR": "BIST", "US": "ABD"}
    kotu = [f"{v['market']}:{v['sembol']}" for v in A.values() if v["family"] == "BACKGROUND" and v["sembol"] in X[pz[v["market"]]]]
    assert not kotu, f"arka planda sınav sembolü: {kotu[:5]}"
    for w, v in A.items():
        if v["market"] == "US":
            assert v["ham"].index[-1] <= pd.Timestamp("2022-12-31"), f"{w}: ABD 2022 sonrası"
        assert v["ham"].index[-1] <= pd.Timestamp("2026-08-31"), f"{w}: kriz sonrası"
    from collections import Counter
    c = Counter((v["market"], v["sembol"]) for v in A.values() if v["family"] == "BACKGROUND")
    assert max(c.values()) <= 2, "aynı sembolden 2'den çok arka plan"


def t_bolme_belirlenimci():
    if not var(Q.CQ_YOL["bolme"], Q.CQ_YOL["kitaplik_olcu"], Q.CQ_YOL["kalibre_veri"]):
        return "ATLANDI"
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8"))
    KT = Q.kitaplik_oku(); LIB, _ = Q.kutuphane(KT)
    assert [(e["lib_key"], e["sembol"], e["bas"], e["L"], e["src"]) for e in LIB] == [(e["lib_key"], e["sembol"], e["bas"], e["L"], e["src"]) for e in B["library"]]
    G, _, _ = Q.sinav_gt({e["kitaplik_no"] for e in LIB if e["kaynak_liste"] == "kitaplik"}, {e["sembol"] for e in LIB})
    D, _ = Q.sinav_ds()
    assert [(g["set"], g["sayfa"], g["label"]) for g in G] == [(g["set"], g["sayfa"], g["label"]) for g in B["sinav_gt"]]
    assert [(g["set"], g["sayfa"], g["label"]) for g in D] == [(g["set"], g["sayfa"], g["label"]) for g in B["sinav_ds"]]
    assert B["tohum"] == Q.CQ_TOHUM == 20261203


def t_etiket_kaynagi():
    """Etiket yalnız Cemal'in yanıt dosyası (sinif4); işaretsiz yok."""
    if not var(Q.CQ_YOL["bolme"]):
        return "ATLANDI"
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8"))
    for ad, _, fc in Q.CQ_GT_SET:
        Cm = json.load(open(os.path.join(Q.CQ_GT, fc), encoding="utf-8"))
        for g in B["sinav_gt"]:
            if g["set"] == ad:
                assert Cm["sinif4"][str(g["sayfa"])] == g["cemal"] and int(g["sayfa"]) not in Cm.get("isaretsiz", [])


def t_prior_work():
    if not var(PAKET):
        return "ATLANDI"
    wb = pd.ExcelFile(PAKET)
    if "PRIOR_WORK" not in wb.sheet_names:
        assert not os.path.exists(Q.CQ_PW_YOL) or "PRIOR_WORK" in wb.sheet_names, "PRIOR_WORK json var ama sayfa yok (paket yeniden koşulmalı)"
        return "ATLANDI"
    P = pd.read_excel(PAKET, sheet_name="PRIOR_WORK")
    J = json.load(open(Q.CQ_PW_YOL, encoding="utf-8"))
    assert len(P) == len(J["rows"]), f"PRIOR_WORK sayfa {len(P)} satır, json {len(J['rows'])} (json paketten sonra değişmiş: paket yeniden koşulmalı)"
    assert "ref" not in P.columns and list(P.columns) == Q.CQ_PW_KOL
    return f"{len(P)} satır"


def t_lib_no():
    """LIB_NO yalnız 18 Eylül setinin OLUMSUZ kutuları (Cemal'in kendi çizimi): who_drew HUMAN; LIB_YES kutusuyla örtüşmez."""
    if not var(PAKET, Q.CQ_YOL["bolme"]):
        return "ATLANDI"
    B = json.load(open(Q.CQ_YOL["bolme"], encoding="utf-8")); E = pd.read_csv(Q.CQ_YOL["kalibre_etiket"])
    ol = {f"N{i + 1:02d}" for i, r in enumerate(E.itertuples()) if r.sinif == "OLUMSUZ"}
    ln = [e for e in B["library"] if e["label"] == "LIB_NO"]
    assert {e["lib_key"] for e in ln} <= ol and all(e["kaynak_liste"] == "kalibre_etiketler" for e in ln)
    assert {e["lib_key"] for e in ln} | {e["lib_key"] for e in B["library_alinmayan"] if e.get("label") == "LIB_NO"} == ol, "OLUMSUZ kutusu kayboldu"
    _, WN, _ = paket()
    assert (WN[WN.family == "LIBRARY"].who_drew == "HUMAN").all()
    return f"{len(ln)} LIB_NO"


def t_src():
    if not var(PAKET, os.path.join(Q.CQ_HAM, "paket_anahtar.pkl")):
        return "ATLANDI"
    _, WN, _ = paket(); A = anahtar()
    assert set(WN.src) <= {"A", "B"}
    for w, s_ in zip(WN.win_id, WN.src):
        assert s_ == Q.CQ_AYAR["src"][A[w]["kaynak"]], w
    return dict(WN.groupby(["family", "src"]).size())


def t_tr_bg_25():
    if not var(PAKET):
        return "ATLANDI"
    _, WN, _ = paket()
    m = (WN.family == "BACKGROUND") & (WN.market == "TR")
    assert (WN[m].max_abs_ret <= 0.25 + 1e-9).all(), "TR arka planda > %25 günlük hareket"


def t_reader2_libkey():
    if not var(PAKET, Q.CQ_YOL["bolme"]):
        return "ATLANDI"
    _, WN, _ = paket(); A = anahtar()
    assert "lib_key" not in WN.columns
    sem, _ = Q.kimlik_metinleri()
    with zipfile.ZipFile(PAKET) as z:
        m = " ".join(z.read(i.filename).decode("utf-8", "replace") for i in z.infolist() if i.filename != Q.CQ_XZ_UYE)
    assert not re.search(r"(?<![A-Za-z0-9])[KEN]\d{2}(?![A-Za-z0-9])", re.sub(r"<[^>]+>", " ", m)), "lib_key pakette"
    y = Q.CQ_AYAR["goz_yol"]
    if not os.path.exists(y):
        assert "reader2_view" not in WN.columns
        return "goz dosyası yok"
    G = json.load(open(y, encoding="utf-8"))["etiket"]
    assert "reader2_view" in WN.columns
    for w, f, r in zip(WN.win_id, WN.family, WN.reader2_view):
        bek = (G.get(A[w]["lib_key"]) or None) if f == "LIBRARY" else None
        assert (pd.isna(r) and bek is None) or r == bek, (w, r, bek)
    oku = "\n".join(pd.read_excel(PAKET, sheet_name="OKU", header=None)[0].dropna().astype(str))
    assert "Column reader2_view is NOT the analyst's label" in oku
    return f"{sum(1 for v in G.values() if v)} dolu"


def t_defter():
    r = subprocess.run(["git", "status", "--porcelain", "--", "IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md"],
                       cwd=KOK, capture_output=True, text=True)
    assert r.stdout.strip() == "", f"defter dosyaları değişmiş: {r.stdout}"


# ---------------------------------------------------------------- COL_QWEN_R1 keşif (col_qwen_kesif.py): Qwen U1-U5 + bölge bulucu
def _qk():
    import col_qwen_kesif as QK
    return QK


def t_kesif_ozsinama():
    S = _qk().ozsinama()
    return f"{sum(1 for v in S.values() if v is True)} iddia; rastgele yürüyüş 50 tohumda ateşleme {S['rastgele_yuruyus_50_atesleme']}"


def t_kesif_sinav_kapali():
    QK = _qk()
    kay = open(QK.__file__, encoding="utf-8").read()
    assert ("sinav" + "_bars") not in kay, "keşif kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "keşif kodu BOLME sınav bölümlerine atıf yapıyor"
    for y in ("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl", "/x/GT11_a.json", "/x/COLB_onay_anahtar.json", "/root/.kasa/ham/bk/a"):
        try:
            QK._kapi_yol(y); raise AssertionError(f"yol kapısı durdurmadı: {y}")
        except QK.QKHata:
            pass


def t_kesif_esik_yanit():
    """Qwen eşikleri yanıt metniyle aynı (eşik DEĞİŞMEZ)."""
    QK = _qk(); E = QK.QK_ESIK
    m = open(QK.QK_YOL["yanit"], encoding="utf-8").read()
    for parca in ("Δclv >= +0.10", "mean(clv, son 1/3) >= 0.55", "min_low_zone + 0.5*ATR30", "gaps[-1] >= 8", "1.5*median(gaps[:-1])",
                  "<= 0.70", "<= 0.50 * zone_height", ">= 1.20", "<= 1.00", "|gapdown| >= 3", ">= 0.60", "pos120 > 0.35",
                  "< 2.0 * max(high,Z)", "> 6*ATR30", "> 0.70: continue", "> 0.5*n", "< 0.95 *", "min(low,Z)*1.001", "score >= 3",
                  "[20,24,28,32,40,48,64,80,96,128]"):
        assert parca in m, f"yanıtta yok: {parca}"
    assert (E["U1_dclv"], E["U1_son"], E["U2_son_aralik"], E["U2_kat"], E["U3_tr_oran"], E["U3_yuk_oran"], E["U4_yon"], E["U4_hacim"],
            E["U5_n"], E["U5_pay"], E["B_pos120"], E["B_tepe_kat"], E["B_yuk_atr"], E["B_tr_oran"], E["B_ikinci_yari"], E["B_son10_kat"],
            E["B_skor"], E["B_n"]) == (0.10, 0.55, 8, 1.5, 0.70, 0.50, 1.20, 1.00, 3, 0.60, 0.35, 2.0, 6.0, 0.70, 0.95, 1.001, 3,
                                        [20, 24, 28, 32, 40, 48, 64, 80, 96, 128])


def t_kesif_paket_sha():
    QK = _qk()
    if not var(QK.QK_YOL["paket"]):
        return "ATLANDI"
    assert QK._sha(QK.QK_YOL["paket"]) == QK.QK_PAKET_SHA, "paket sha keşif ön kaydıyla aynı değil"


def t_kesif_yanit_degismedi():
    r = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/col_qwen/COL_QWEN_R1_YANIT.md", "arastirma_cikti/col_qwen/col_qwen_paket.py"],
                       cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"Qwen yanıtı / paket kodu değişmiş: {degisen}"
    QK = _qk()
    assert QK._sha(QK.QK_YOL["yanit"]) == QK.QK_YANIT_SHA, "Qwen yanıt dosyasının sha'sı değişmiş"


KESIF_SINAMALAR = [("keşif: öz sınama (U1-U5, yapı kapıları, bulucu, geleceğe bakma)", t_kesif_ozsinama),
                   ("keşif: saklı sınav kapalı", t_kesif_sinav_kapali), ("keşif: eşikler Qwen yanıtıyla aynı", t_kesif_esik_yanit),
                   ("keşif: paket sha", t_kesif_paket_sha), ("keşif: Qwen yanıtı / paket kodu değişmedi", t_kesif_yanit_degismedi)]


# ---------------------------------------------------------------- COL_QWEN_R2 keşif-2 (col_qwen_kesif2.py): Qwen G1-G4 + yeni bulucu
def _q2():
    import col_qwen_kesif2 as Q2
    return Q2


def t_kesif2_ozsinama():
    S = _q2().ozsinama()
    r = S["rastgele_seri"]
    return f"{sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia; rastgele seri bulucu {r['bulucu_atesleme']}/{r['tohum']}"


def t_kesif2_sinav_kapali():
    Q2 = _q2()
    kay = open(Q2.__file__, encoding="utf-8").read()
    assert ("sinav" + "_bars") not in kay, "keşif-2 kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "keşif-2 kodu BOLME sınav bölümlerine atıf yapıyor"
    try:
        Q2.K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl"); raise AssertionError("yol kapısı durdurmadı")
    except Q2.K1.QKHata:
        pass


def t_kesif2_esik_yanit():
    Q2 = _q2(); E = Q2.Q2_ESIK
    m = open(Q2.Q2_YOL["yanit"], encoding="utf-8").read()
    for parca in ("ceil(0.20*m)", ">= 1.005 * minlow", ">= 0.95 * min(l over first half of Z)", "l_t <= minlow + 0.50*ATR30) >= 4",
                  "<= 1.20", "< 40: return SHORT", "for n in 8 .. min(130, T-29)", "if valid bars in [s-30, s-1] < 10: continue",
                  "needs ≥10 valid there else FAIL", "floor((s+T)/2)"):
        assert parca in m, f"yanıtta yok: {parca}"
    assert (E["G1_pay"], E["G1_kat"], E["G2_kat"], E["G3_atr_kat"], E["G3_n"], E["G4_kat"], E["once"], E["atr_min"], E["B_min_gecerli"],
            E["B_n_min"], E["B_n_max"], E["B_on"]) == (0.20, 1.005, 0.95, 0.50, 4, 1.20, 30, 10, 40, 8, 130, 29)
    for w in Q2.Q2_QWEN_GECEN_YES + list(Q2.Q2_QWEN_GECMEYEN_B) + Q2.Q2_QWEN_GECEN_NO:
        assert w in m, f"Qwen listesinde yok: {w}"
    assert len(Q2.Q2_QWEN_GECEN_YES) == 23 and len(Q2.Q2_QWEN_GECEN_NO) == 4


def t_kesif2_sha():
    Q2 = _q2()
    assert Q2.K1._sha(Q2.Q2_YOL["yanit"]) == Q2.Q2_YANIT_SHA, "Qwen R2 yanıtı değişmiş"
    assert Q2.K1._sha(Q2.Q2_YOL["k1_kod"]) == Q2.Q2_K1_SHA, "col_qwen_kesif.py değişmiş (R1 ön kaydı ona bağlı)"
    if var(Q2.K1.QK_YOL["paket"]):
        assert Q2.K1._sha(Q2.K1.QK_YOL["paket"]) == Q2.K1.QK_PAKET_SHA


def t_kesif2_dokunulmaz():
    r = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/col_qwen/col_qwen_kesif.py", "arastirma_cikti/col_qwen/col_qwen_paket.py",
                        "arastirma_cikti/col_qwen/COL_QWEN_R1_YANIT.md", "arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_ON_KAYIT.md",
                        "arastirma_cikti/col_qwen/COL_QWEN_R2_YANIT.md"], cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"dokunulmaz dosya değişmiş: {degisen}"


KESIF2_SINAMALAR = [("keşif-2: öz sınama (G1-G4, bulucu, şerit sonu, geleceğe bakma, rastgele seri)", t_kesif2_ozsinama),
                    ("keşif-2: saklı sınav kapalı", t_kesif2_sinav_kapali), ("keşif-2: eşikler / listeler Qwen R2 yanıtıyla aynı", t_kesif2_esik_yanit),
                    ("keşif-2: sha (R2 yanıt, R1 kod, paket)", t_kesif2_sha), ("keşif-2: dokunulmaz dosyalar değişmedi", t_kesif2_dokunulmaz)]


# ---------------------------------------------------------------- COL_QWEN_R3 keşif-3 (col_qwen_kesif3.py): Qwen'in V2 dedektör kodu aynen
def _q3():
    import col_qwen_kesif3 as Q3
    return Q3


def t_kesif3_ozsinama():
    S = _q3().ozsinama(rastgele=False)     # rastgele seri sayımı (200 x 600 bar, ~45 sn) `ozsinama` komutunda
    return f"{sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia; G {S['G_kod_saglamligi']['tarih_indeksi']}"


def t_kesif3_sinav_kapali():
    Q3 = _q3()
    kay = open(Q3.__file__, encoding="utf-8").read()
    assert ("sinav" + "_bars") not in kay, "keşif-3 kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "keşif-3 kodu BOLME sınav bölümlerine atıf yapıyor"
    assert "yfinance" not in Q3.qwen_blok(), "çalıştırılan blokta ağ çağrısı"
    try:
        Q3.K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl"); raise AssertionError("yol kapısı durdurmadı")
    except Q3.K1.QKHata:
        pass


def t_kesif3_blok_esik():
    """Çalıştırılan blok yanıttaki ilk python bloğu (sha); v2_T sabitleri blok metninde aynen geçiyor."""
    Q3 = _q3(); b = Q3.qwen_blok()
    import hashlib
    assert hashlib.sha256(b.encode("utf-8")).hexdigest() == Q3.Q3_BLOK_SHA
    for parca in ("< 60", "< W.index[2]", "(0.05 * L)", "(0.55 * L)", "[-30:]", "< 10", "(0.70 * median_tr_pre)", "< 1.12",
                  "math.ceil(0.20 * m)", "1.000 < defense_ratio <= 1.20", "0.25 * (max_high_Z - min_low_Z)", "touch_count < 4", "def find_desert_zones(df, L=250)"):
        assert parca in b, f"blokta yok: {parca}"
    E = Q3.Q3_ESIK
    assert (E["W_min"], E["capa_sira"], E["m_alt"], E["m_ust"], E["on_n"], E["on_min"], E["K1"], E["K2"], E["K45_alt"], E["K45_ust"], E["son_pay"],
            E["K6_bant"], E["K6_n"], Q3.Q3_L) == (60, 2, 0.05, 0.55, 30, 10, 0.70, 1.12, 1.000, 1.20, 0.20, 0.25, 4, 250)


def t_kesif3_sha():
    Q3 = _q3()
    assert Q3.K1._sha(Q3.Q3_YOL["yanit"]) == Q3.Q3_YANIT_SHA, "Qwen R3 yanıtı değişmiş"
    assert Q3.K1._sha(Q3.Q3_YOL["k1_kod"]) == Q3.Q3_K1_SHA, "col_qwen_kesif.py değişmiş"
    assert Q3.K1._sha(Q3.Q3_YOL["k2_kod"]) == Q3.Q3_K2_SHA, "col_qwen_kesif2.py değişmiş"


def t_kesif3_dokunulmaz():
    r = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/col_qwen/col_qwen_kesif.py", "arastirma_cikti/col_qwen/col_qwen_kesif2.py",
                        "arastirma_cikti/col_qwen/col_qwen_paket.py", "arastirma_cikti/col_qwen/COL_QWEN_R1_YANIT.md",
                        "arastirma_cikti/col_qwen/COL_QWEN_R1_KESIF_ON_KAYIT.md", "arastirma_cikti/col_qwen/COL_QWEN_R2_YANIT.md",
                        "arastirma_cikti/col_qwen/COL_QWEN_R2_KESIF_ON_KAYIT.md", "arastirma_cikti/col_qwen/COL_QWEN_R3_YANIT.md"],
                       cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"dokunulmaz dosya değişmiş: {degisen}"


KESIF3_SINAMALAR = [("keşif-3: öz sınama (aynen işlev = v2_T, durumlar, yapay çöl, geleceğe bakma, G)", t_kesif3_ozsinama),
                    ("keşif-3: saklı sınav kapalı, ağ yok", t_kesif3_sinav_kapali), ("keşif-3: blok sha ve sabitler", t_kesif3_blok_esik),
                    ("keşif-3: sha (R3 yanıt, R1 / R2 kod)", t_kesif3_sha), ("keşif-3: dokunulmaz dosyalar değişmedi", t_kesif3_dokunulmaz)]


# ---------------------------------------------------------------- COL_QWEN_R4 keşif-4 (col_qwen_kesif4.py): Qwen'in V3.1 dedektör kodu aynen
def _q4():
    import col_qwen_kesif4 as Q4
    return Q4


def t_kesif4_ozsinama():
    S = _q4().ozsinama()
    return f"{sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia; tarih indeksi {S['G_kod_saglamligi']['tarih_indeksi']}"


def t_kesif4_sinav_kapali():
    Q4 = _q4()
    with open(Q4.__file__, encoding="utf-8") as fh:
        kay = fh.read()
    assert ("sinav" + "_bars") not in kay, "keşif-4 kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "keşif-4 kodu BOLME sınav bölümlerine atıf yapıyor"
    assert not re.search(r"yfinance|requests|urllib|socket|subprocess", Q4.qwen_blok()), "çalıştırılan blokta ağ / süreç çağrısı"
    try:
        Q4.K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl"); raise AssertionError("yol kapısı durdurmadı")
    except Q4.K1.QKHata:
        pass


def t_kesif4_blok_esik():
    """Çalıştırılan blok yanıttaki tek python bloğu (sha); yeni kapıların sabitleri blok metninde aynen geçiyor; ilk adımlar V2 ile aynı."""
    Q4 = _q4(); b = Q4.qwen_blok()
    import hashlib
    assert hashlib.sha256(b.encode("utf-8")).hexdigest() == Q4.Q4_BLOK_SHA
    for parca in ("def find_desert_zones_v3_1(df, L=250, ema_period=20, bb_period=20, bb_std=2)", "ewm(span=ema_period, adjust=False)",
                  "rolling(window=bb_period)", "+ 1e-10", "(mean_lwick_first * 0.65)", "mean_body_Z < 0.30", "iloc[-10:]", "(pre_30_bb_width * 0.35)",
                  "np.polyfit(x_norm, y_norm, 2)", "end_slope = 2 * a + b", "a <= 0 or end_slope <= 0", "iloc[-5:]", "above_ema_count < 3",
                  "len(Z) >= 10", "len(Z) >= 5", "< W.index[2]", "(0.70 * median_tr_pre)", "< 1.12", "1.000 < defense_ratio <= 1.20", "touch_count < 4"):
        assert parca in b, f"blokta yok: {parca}"
    E = Q4.Q4_ESIK
    assert (E["ema"], E["bb_n"], E["bb_std"], E["eps"], E["K7a"], E["K7b"], E["K8_son"], E["K8"], E["K9_min"], E["K10_son"], E["K10_n"], Q4.Q4_L) == \
        (20, 20, 2, 1e-10, 0.65, 0.30, 10, 0.35, 10, 5, 3, 250)
    assert len(Q4.Q4_FISHER) == 11


def t_kesif4_sha():
    Q4 = _q4()
    assert Q4.K1._sha(Q4.Q4_YOL["yanit"]) == Q4.Q4_YANIT_SHA, "Qwen R4 yanıtı değişmiş"
    assert Q4.K1._sha(Q4.Q4_YOL["k1_kod"]) == Q4.K3.Q3_K1_SHA, "col_qwen_kesif.py değişmiş"
    assert Q4.K1._sha(Q4.Q4_YOL["k2_kod"]) == Q4.K3.Q3_K2_SHA, "col_qwen_kesif2.py değişmiş"
    assert Q4.K1._sha(Q4.Q4_YOL["k3_kod"]) == Q4.Q4_K3_SHA, "col_qwen_kesif3.py değişmiş"


def t_kesif4_dokunulmaz():
    r = subprocess.run(["git", "status", "--porcelain", "--"] + [f"arastirma_cikti/col_qwen/{x}" for x in (
        "col_qwen_kesif.py", "col_qwen_kesif2.py", "col_qwen_kesif3.py", "col_qwen_paket.py", "COL_QWEN_R1_YANIT.md", "COL_QWEN_R1_KESIF_ON_KAYIT.md",
        "COL_QWEN_R2_YANIT.md", "COL_QWEN_R2_KESIF_ON_KAYIT.md", "COL_QWEN_R3_YANIT.md", "COL_QWEN_R3_KESIF_ON_KAYIT.md", "COL_QWEN_R3_KESIF_SONUC.json",
        "COL_QWEN_R4_YANIT.md", "COL_QWEN_GOZ.json")], cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"dokunulmaz dosya değişmiş: {degisen}"


KESIF4_SINAMALAR = [("keşif-4: öz sınama (on kapı pozitif, tek kapı negatifleri, v31_T = aynen işlev, V3.1 ⊆ V2, K8 NaN, geleceğe bakma)", t_kesif4_ozsinama),
                    ("keşif-4: saklı sınav kapalı, ağ yok", t_kesif4_sinav_kapali), ("keşif-4: blok sha ve sabitler", t_kesif4_blok_esik),
                    ("keşif-4: sha (R4 yanıt, R1 / R2 / R3 kod)", t_kesif4_sha), ("keşif-4: dokunulmaz dosyalar değişmedi", t_kesif4_dokunulmaz)]


# ---------------------------------------------------------------- ÇÖL KURALI ARAMA-1 (col_kural_a1.py): sabit arama alanı, hisse gruplu kat-dışı
def _a1():
    import col_kural_a1 as A1
    return A1


def t_a1_ozsinama():
    S = _a1().ozsinama()
    return f"{sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia"


def t_a1_sinav_kapali():
    A1 = _a1()
    with open(A1.__file__, encoding="utf-8") as fh:
        kay = fh.read()
    assert ("sinav" + "_bars") not in kay, "A1 kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "A1 kodu BOLME sınav bölümlerine atıf yapıyor"
    assert not re.search(r"^\s*(import|from)\s+(yfinance|requests|urllib|socket|subprocess|http)", kay, re.M), "A1 kodunda ağ / süreç modülü"
    assert "_kapi_yol(K1.QK_YOL[\"anahtar\"])" in kay, "anahtar dosyası yol kapısından geçmiyor"
    try:
        A1.K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl"); raise AssertionError("yol kapısı durdurmadı")
    except A1.K1.QKHata:
        pass


def t_a1_sabitler():
    """Arama alanı ön kayıtla aynı (sabit): 12 özellik ve yönleri, zorunlu kapılar (AŞAMA 1c), ızgara, kabul eşikleri, biçim seçimi, kat / tohum, referans etiketi."""
    A1 = _a1()
    assert A1.A1_IZGARA == [17, 23, 28, 30, 36, 53, 87] and A1.A1_IZGARA_YUZDE == [5, 20, 35, 50, 65, 80, 95]
    assert len(A1.A1_OZ) == 17 and [A1.A1_YON[k] for k in A1.A1_OZ].count("dusuk") == 13 and [A1.A1_YON[k] for k in A1.A1_OZ].count("yuksek") == 2
    assert A1.A1_OZ[12:] == ["F13_serit_dusus", "F14_dip_duzluk", "F15_dusus_kontrast", "F16_egim", "F17_mum_genel"], "AŞAMA 1c özellikleri"
    K = A1.A1_KABUL
    assert (K["K1_rastgele_max"], K["K1_col_min"], K["K1_auc_min"], K["K2_ates_min"], K["K2_iou"], K["K2_iou_pay"], K["K2_bg_max"], K["K2_sentetik_max"],
            K["K3_neg_max"]) == (0.08, 0.50, 0.80, 0.50, 0.30, 0.50, 0.08, 0.08, 0.15)
    P = A1.A1_P
    assert (P["yuzde_pos"], P["rastgele_pay"], P["C"], P["kat"], P["tohum_n"], P["secim_auc"], P["secim_pay"], P["neg_kat"], P["pre_n"], P["pre_min"],
            P["k120_min"], P["rs_n"], P["kar_n"]) == (85, 0.05, 1.0, 5, 20, 0.03, 0.10, 2.5, 30, 10, 40, 200, 200)
    assert (P["p60_n"], P["p60_min"], P["p15_n"], P["p15_min"], P["p15_ust"], P["once_min"], P["duz_alt"], P["duz_ust"]) == (60, 10, 15, 5, 3, 30, 10, 90)
    assert A1.A1_ZORUNLU == ["F17_mum_genel", "F2_bb_oran", "F5_dip_savunma", "F11_alt_ust"] and P["yuzde_zorunlu"] == 90 and len(A1.A1_PJ) == 13, "zorunlu kapılar (1c)"
    assert K["K3_negb_min_n"] == 15 and A1.A1_ETIKET == {"kaynak": "paket"}
    assert A1.A1_KARAR == {"evet": "KABUL SARTLARI SAGLANDI (referans)", "hayir": "BU YONTEMLE KURAL YOK (referans)"}, "referans etiketi (D4)"
    with open(A1.__file__, encoding="utf-8") as fh:
        assert "SINAVA GIDER" not in fh.read(), "referans koşusunda 'sınava gider' etiketi olmamalı (D4)"


def t_a1_sha():
    A1 = _a1()
    for ad, bek in A1.A1_KOD_SHA.items():
        assert A1.K1._sha(A1.A1_YOL[ad]) == bek, f"{ad} değişmiş"
    assert A1.K1.QK_PAKET_SHA.startswith("e76e13d4")


def t_a1_dokunulmaz():
    r = subprocess.run(["git", "status", "--porcelain", "--"] + [f"arastirma_cikti/col_qwen/{x}" for x in (
        "col_qwen_kesif.py", "col_qwen_kesif2.py", "col_qwen_kesif3.py", "col_qwen_kesif4.py", "col_qwen_paket.py", "COL_QWEN_R1_YANIT.md",
        "COL_QWEN_R1_KESIF_ON_KAYIT.md", "COL_QWEN_R2_YANIT.md", "COL_QWEN_R2_KESIF_ON_KAYIT.md", "COL_QWEN_R3_YANIT.md", "COL_QWEN_R3_KESIF_ON_KAYIT.md",
        "COL_QWEN_R3_KESIF_SONUC.json", "COL_QWEN_R4_YANIT.md", "COL_QWEN_R4_KESIF_ON_KAYIT.md", "COL_QWEN_R4_KESIF_SONUC.json", "COL_QWEN_GOZ.json")],
        cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"dokunulmaz dosya değişmiş: {degisen}"


A1_SINAMALAR = [("A1: öz sınama (özellikler elle, geleceğe bakma, eğitim katı yalıtımı, gruplama, bulucu, NEG-a / NEG-b)", t_a1_ozsinama),
                ("A1: saklı sınav kapalı, ağ yok", t_a1_sinav_kapali), ("A1: arama alanı ve kabul eşikleri sabit", t_a1_sabitler),
                ("A1: sha (R1-R4 kod, paket)", t_a1_sha), ("A1: dokunulmaz dosyalar değişmedi", t_a1_dokunulmaz)]


# ---------------------------------------------------------------- COL_QWEN_R5 keşif-5 (col_qwen_kesif5.py): Qwen'in V6 'erken' dedektör kodu aynen
def _q5():
    import col_qwen_kesif5 as Q5
    return Q5


def t_kesif5_ozsinama():
    S = _q5().ozsinama()
    return f"{sum(1 for v in S.values() if isinstance(v, dict) and v.get('sonuc') is True)} iddia; E6 {S['E_kod_kusurlari']['E6_gecersiz_bar_bollinger']}"


def t_kesif5_sinav_kapali():
    Q5 = _q5()
    with open(Q5.__file__, encoding="utf-8") as fh:
        kay = fh.read()
    assert ("sinav" + "_bars") not in kay, "keşif-5 kodunda sınav dosyası adı geçiyor"
    assert not re.search(r"sinav_(gt|ds|kalibre)", kay), "keşif-5 kodu BOLME sınav bölümlerine atıf yapıyor"
    assert not re.search(r"^\s*(import|from)\s+(yfinance|requests|urllib|socket|subprocess|http)", kay, re.M), "keşif-5 kodunda ağ / süreç modülü"
    assert not re.search(r"yfinance|requests|urllib|socket|subprocess|open\(", Q5.qwen_blok()), "çalıştırılan blokta ağ / dosya / süreç çağrısı"
    try:
        Q5.K1._kapi_yol("/root/.kasa/ham/col_qwen/" + "sinav" + "_bars.pkl"); raise AssertionError("yol kapısı durdurmadı")
    except Q5.K1.QKHata:
        pass


def t_kesif5_blok_esik():
    """Çalıştırılan blok yanıttaki tek python bloğu (sha); sabitler blok metninde aynen geçiyor."""
    Q5 = _q5(); b = Q5.qwen_blok()
    import hashlib
    assert hashlib.sha256(b.encode("utf-8")).hexdigest() == Q5.Q5_BLOK_SHA
    for parca in ("def find_desert_early_v6(df, L=250, ema_period=20, bb_period=20, bb_std=2)", "df = df.copy().reset_index(drop=True)",
                  "ewm(span=ema_period, adjust=False)", "(2 * bb_std * sd) / mid", "w = valid_idx[valid_idx <= T][-L:]", "if len(w) < 60:",
                  "if d_pos < 2:", "m < max(8, int(0.05 * L)) or m > int(0.55 * L)", "valid_idx[valid_idx < s][-30:]", "if len(pre) < 10:",
                  "P['close'].max() / min_low_Z < 1.12", "Z['tr'].median() > 0.70 * P['tr'].median()", "math.ceil(0.20 * m)",
                  "1.000 < def_ratio <= 1.20", "min_low_Z + 0.25 * (max_high_Z - min_low_Z)", "(Z['low'] <= touch_thr).sum() < 4",
                  "d_in_Z / max(m - 1, 1) > 0.40", "Z['bb_width'].iloc[-10:].median()", "df['bb_width'].iloc[max(0, s - L):s].max()",
                  "bb_last > 0.35 * bb_hist", "lw / uw > 0.85", "Z.iloc[-5:]", "ema_median_dist / last5['close'].mean() > 0.02"):
        assert parca in b, f"blokta yok: {parca}"


def t_kesif5_sabitler():
    """Yeniden yazımın sabitleri bloktakilerle, ölçü / referans sabitleri ön kayıtla aynı."""
    Q5 = _q5(); E = Q5.Q5_ESIK
    assert (E["W_min"], E["capa_sira"], E["m_alt"], E["m_ust"], E["on_n"], E["on_min"], E["K1"], E["K2"], E["K3_pay"], E["K3_alt"], E["K3_ust"],
            E["K4_bant"], E["K4_n"], E["K5"], E["K6_son"], E["K6"], E["K7"], E["K8_son"], E["K8"], E["ema"], E["bb_n"], E["bb_std"], Q5.Q5_L) == \
        (60, 2, 12, 137, 30, 10, 1.12, 0.70, 0.20, 1.000, 1.20, 0.25, 4, 0.40, 10, 0.35, 0.85, 5, 0.02, 20, 20, 2, 250)
    assert Q5.Q5_KAPI == ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"] and Q5.Q5_CEMAL4 == ["K2", "K3", "K6", "K7"]
    assert Q5.Q5_REF == {"rastgele_max": 0.08, "col_min": 0.50}
    assert Q5.Q5_KARAR == {"evet": "REFERANS CIZGISINI GECTI", "hayir": "REFERANS CIZGISINI GECMEDI"}
    A = Q5.Q5_A
    assert (A["iou_isabet"], A["once_n"], A["yakin"], A["kar_n"], A["kar_min_bar"], A["tohum0"]) == (0.30, 30, 5, 200, 150, 20261203)
    assert Q5.Q5_RS == {"n": 200, "N": 600, "sig": 0.03}


def t_kesif5_sha():
    Q5 = _q5()
    assert Q5.K1._sha(Q5.Q5_YOL["yanit"]) == Q5.Q5_YANIT_SHA, "Qwen R5 yanıtı değişmiş"
    for ad, bek in list(Q5.Q5_KOD_SHA.items()) + list(Q5.Q5_KARSI_SHA.items()):
        assert Q5.K1._sha(Q5.Q5_YOL[ad]) == bek, f"{ad} değişmiş"
    assert Q5.K1.QK_PAKET_SHA.startswith("e76e13d4")


def t_kesif5_dokunulmaz():
    r = subprocess.run(["git", "status", "--porcelain", "--"] + [f"arastirma_cikti/col_qwen/{x}" for x in (
        "col_qwen_kesif.py", "col_qwen_kesif2.py", "col_qwen_kesif3.py", "col_qwen_kesif4.py", "col_kural_a1.py", "col_qwen_paket.py",
        "COL_QWEN_R1_YANIT.md", "COL_QWEN_R1_KESIF_ON_KAYIT.md", "COL_QWEN_R2_YANIT.md", "COL_QWEN_R2_KESIF_ON_KAYIT.md", "COL_QWEN_R2_KESIF_SONUC.json",
        "COL_QWEN_R3_YANIT.md", "COL_QWEN_R3_KESIF_ON_KAYIT.md", "COL_QWEN_R3_KESIF_SONUC.json", "COL_QWEN_R4_YANIT.md", "COL_QWEN_R4_KESIF_ON_KAYIT.md",
        "COL_QWEN_R4_KESIF_SONUC.json", "COL_KURAL_A1_ON_KAYIT.md", "COL_KURAL_A1_SONUC.json", "COL_QWEN_R5_YANIT.md", "COL_QWEN_GOZ.json")],
        cwd=KOK, capture_output=True, text=True)
    degisen = [x for x in r.stdout.splitlines() if x.strip() and not x.startswith("??")]
    assert not degisen, f"dokunulmaz dosya değişmiş: {degisen}"


KESIF5_SINAMALAR = [("keşif-5: öz sınama (sekiz kapı pozitif, tek kapı negatifleri, K5 ölü / K3 alt eşitlik, v6_T = aynen işlev, geleceğe bakma, kod kusurları)",
                     t_kesif5_ozsinama), ("keşif-5: saklı sınav kapalı, ağ yok", t_kesif5_sinav_kapali), ("keşif-5: blok sha ve sabitler", t_kesif5_blok_esik),
                    ("keşif-5: ölçü ve referans sabitleri", t_kesif5_sabitler), ("keşif-5: sha (R5 yanıt, R1-R4 / A1 kod, karşılaştırma SONUC)", t_kesif5_sha),
                    ("keşif-5: dokunulmaz dosyalar değişmedi", t_kesif5_dokunulmaz)]


if __name__ == "__main__" and "kesif5" in sys.argv[1:]:
    for ad, f in KESIF5_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__" and "a1" in sys.argv[1:]:
    for ad, f in A1_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__" and "kesif4" in sys.argv[1:]:
    for ad, f in KESIF4_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__" and "kesif3" in sys.argv[1:]:
    for ad, f in KESIF3_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__" and "kesif2" in sys.argv[1:]:
    for ad, f in KESIF2_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__" and "kesif" in sys.argv[1:]:
    for ad, f in KESIF_SINAMALAR + [("defter dosyaları değişmedi", t_defter)]:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)


if __name__ == "__main__":
    for ad, f in [("kod GT11 / COLB okumuyor", t_kod_yasak), ("OKU okuma kodu çalışıyor", t_oku_kodu), ("kimlik / sembol / tarih yok", t_kimlik),
                  ("ölçek ve bölge", t_olcek_bolge), ("sayımlar BOLME / PAKET ile aynı", t_sayim), ("LIBRARY bölge uzunlukları", t_lib_uzunluk),
                  ("sınav pencereleri pakette yok", t_sinav_sizinti), ("arka plan sembol / tarih", t_bg_sembol_tarih),
                  ("bölme belirlenimci", t_bolme_belirlenimci), ("LIB_NO kaynağı", t_lib_no), ("src sütunu", t_src),
                  ("TR arka planda > %25 yok", t_tr_bg_25), ("reader2_view / lib_key pakette yok", t_reader2_libkey), ("etiket kaynağı Cemal", t_etiket_kaynagi), ("PRIOR_WORK", t_prior_work),
                  ("defter dosyaları değişmedi", t_defter)] + KESIF_SINAMALAR + KESIF2_SINAMALAR + KESIF3_SINAMALAR + KESIF4_SINAMALAR + A1_SINAMALAR + KESIF5_SINAMALAR:
        sina(ad, f)
    print(SONUC)
    sys.exit(1 if SONUC["KALDI"] else 0)
