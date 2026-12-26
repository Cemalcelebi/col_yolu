# -*- coding: utf-8 -*-
"""Canlı ABD taraması: çöl + dönüş, karar günü 24 Aralık 2026 (ÇALIŞMA; öneri değil, yön ölçümü değil).
İş tanımı: CANLI_ABD_IS_TANIMI_2026-12-26.md. Tanımlar canli_2026-12-18/g12_kod.py aşama 3'ten değiştirilmeden alınır:
o dosyadaki ölçü işlevleri (_hisse_olc3, _evren_sira3, _sinif3, _teknik3 ...) ve eşik sözlüğü E içe aktarılıp KULLANILIR.

Ortam: C24_SCR = ağır dosya klasörü (fiyat, model, puan). Sıra:
  python -I c24_tara.py indir     # Yahoo günlük fiyat (önce 20 sembol içerik denetimi)
  python -I c24_tara.py saglama   # K, kapsama, 16 ve 18 Aralık kapanış sağlaması
  python -I c24_tara.py kapi      # BİLİNEN CEVAP KAPISI (16 Aralık'a kesik puan / abd_son.csv)
  python -I c24_tara.py puan      # K = 24 Aralık puanları (yalnız kapı geçtiyse)
  python -I c24_tara.py tablo     # aşama 3 tablosu, sayım, önceki 10 ad
  python -I c24_tara.py kesme     # karar gününden sonraki satırlar silinince çıktı değişmiyor (10 sembol)
  python -I c24_tara.py levha     # adsız levha + anahtar
"""
import importlib.util
import json
import logging
import os
import random
import subprocess
import sys
import time

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.abspath(__file__))
GOZ = os.path.dirname(KOK)
D18 = os.path.join(GOZ, "canli_2026-12-18")
D16 = os.path.join(GOZ, "canli_2026-12-16")
REPO = os.path.abspath(os.path.join(GOZ, "..", ".."))
SCR = os.environ.get("C24_SCR", "/tmp/claude-0/s/528186383366/scratchpad/canli")
FIYAT = os.path.join(SCR, "fiyat", "c24_fiyat.csv.gz")
C = dict(bas="2024-06-01", bit="2026-12-27", beklenen_K="2026-12-24", bas_puan="2026-11-24", esik=0.93598,
         kapi_rho=0.95, kapi_ortusme=0.70, tohum=20261224, col_donus_disi=10, rastgele=6)
OHLC = ["acilis", "yuksek", "dusuk", "kapanis"]
os.makedirs(os.path.join(SCR, "fiyat"), exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(os.path.join(SCR, "c24.log"), encoding="utf-8")])
log = logging.getLogger("c24")


class C24Hata(Exception):
    """Durdurucu hata."""


def modul(ad, yol):
    sp = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def yaz(ad, df):
    df.to_csv(os.path.join(KOK, ad), index=False)
    log.info("yazıldı: %s (%d satır)", ad, len(df))


def ozet_yaz(anahtar, deger):
    p = os.path.join(SCR, "c24_ozet.json")
    o = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    o[anahtar] = deger
    json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    log.info("%s: %s", anahtar, json.dumps(deger, ensure_ascii=False, default=str))


def temel18():
    return pd.read_csv(os.path.join(D18, "g12_temel_v1.csv"), dtype=str, keep_default_na=False)


# ------------------------------------------------------------------ 1) FİYAT
def _parca(yf, sem):
    d = yf.download([s.replace(".", "-") for s in sem], start=C["bas"], end=C["bit"], auto_adjust=False, actions=True,
                    group_by="ticker", threads=8, progress=False)
    out = []
    for s in sem:
        y = s.replace(".", "-")
        if y not in d.columns.get_level_values(0):
            continue
        x = d[y].dropna(subset=["Close"])
        if x.empty:
            continue
        out.append(pd.DataFrame({"sembol": s, "tarih": pd.to_datetime(x.index).tz_localize(None), "acilis": x["Open"].to_numpy(float),
                                 "yuksek": x["High"].to_numpy(float), "dusuk": x["Low"].to_numpy(float),
                                 "kapanis": x["Close"].to_numpy(float), "hacim": x["Volume"].to_numpy(float),
                                 "bolunme": x["Stock Splits"].fillna(0).to_numpy(float) if "Stock Splits" in x else 0.0}))
    return out


def indir():
    import yfinance as yf
    sem = temel18()["sembol"].tolist()
    ilk = _parca(yf, sem[:20])
    if len(ilk) < 18:
        raise C24Hata(f"ilk 20 sembolden yalnız {len(ilk)} geldi")
    for x in ilk:   # içerik denetimi: boş / kaymış sütun
        kotu = int(((x.yuksek < x[["acilis", "kapanis", "dusuk"]].max(axis=1) * 0.999) | (x.dusuk > x[["acilis", "kapanis"]].min(axis=1) * 1.001)).sum())
        if len(x) < 100 or kotu > 3 or x[OHLC].isna().any().any() or x.hacim.median() < 1000:
            log.warning("içerik uyarısı %s: satır %d, tutarsız mum %d", x.sembol.iloc[0], len(x), kotu)
    log.info("ilk 20: %d geldi; örnek\n%s", len(ilk), ilk[0].tail(3).to_string())
    hepsi = list(ilk)
    for i in range(20, len(sem), 100):
        hepsi += _parca(yf, sem[i:i + 100])
        log.info("%d / %d istendi, %d geldi", min(i + 100, len(sem)), len(sem), len(hepsi))
        time.sleep(1)
    for tur in range(3):
        gelen = {x.sembol.iloc[0] for x in hepsi}
        eksik = [s for s in sem if s not in gelen]
        if not eksik:
            break
        log.info("tekrar %d: %d eksik", tur + 1, len(eksik))
        time.sleep(5)
        for i in range(0, len(eksik), 25):
            hepsi += _parca(yf, eksik[i:i + 25])
    a = pd.concat(hepsi, ignore_index=True)
    a.to_csv(FIYAT, index=False)
    gelen = set(a.sembol)
    ozet_yaz("indirme", {"istenen": len(sem), "gelen": len(gelen), "gelmeyen": sorted(set(sem) - gelen), "satir": len(a)})


def fiyat(kesik=None):
    a = pd.read_csv(FIYAT, parse_dates=["tarih"])
    return a if kesik is None else a[a.tarih <= pd.Timestamp(kesik)].copy()


def karar_gunu(a):
    g = a.groupby("tarih").sembol.nunique()
    K = g[g >= 0.9 * a.sembol.nunique()].index.max()
    if str(K.date()) != C["beklenen_K"]:
        raise C24Hata(f"karar günü beklenen {C['beklenen_K']} değil: {K.date()}")
    return K


def saglama():
    a = fiyat()
    g = a.groupby("tarih").sembol.nunique()
    K = karar_gunu(a)
    out = {"K": str(K.date()), "K_mumu_olan": int(g[K]), "son_gunler": {str(k.date()): int(v) for k, v in g.tail(8).items()}}
    m = a[a.tarih == "2026-12-16"].set_index("sembol").kapanis
    s = pd.read_csv(os.path.join(D16, "abd_son.csv")).drop_duplicates("sembol").set_index("sembol").kapanis
    t = temel18().set_index("sembol").kapanis_K
    t = pd.to_numeric(t, errors="coerce").dropna()
    m18 = a[a.tarih == "2026-12-18"].set_index("sembol").kapanis
    for ad, eski, yeni in (("16_aralik", s, m), ("18_aralik", t, m18)):
        o = (yeni / eski).dropna()
        out[ad] = {"ortak": len(o), "eskide_olup_yenide_olmayan": sorted(set(eski.index) - set(yeni.index)),
                   "oran_ortanca": float(o.median()), "fark_1yuzde_ustu": int(((o - 1).abs() > 0.01).sum()),
                   "adlar": {k: round(float(v), 4) for k, v in o[(o - 1).abs() > 0.01].items()}}
    b = a[(a.bolunme > 0) & (a.tarih > "2026-12-16")]
    out["16_aralik_sonrasi_bolunme"] = b[["sembol", "tarih", "bolunme"]].astype(str).to_dict("records")
    ozet_yaz("saglama", out)


# ------------------------------------------------------------------ 2) MAKİNE
def _tara_kos(kesik, bas, onek):
    """Depodaki canli_abd_tara.py'yi (değiştirilmeden) kendi işlevleriyle koşar; yalnız BAS sabiti verilir."""
    f = os.path.join(SCR, "fiyat", f"kesik_{kesik}.csv.gz")
    fiyat(kesik)[["sembol", "tarih"] + OHLC + ["hacim"]].to_csv(f, index=False)
    kod = ("import sys, json, os; sys.path.insert(0, sys.argv[1]);\n"
           "import canli_abd_tara as T; T.BAS = sys.argv[2]; T.main(sys.argv[3], sys.argv[4], sys.argv[5])")
    env = dict(os.environ, GO_TMP=os.path.join(SCR, "go_tmp2"), GO_VERI=os.path.join(SCR, "veri"), OMP_NUM_THREADS="4")
    kopya = os.path.join(SCR, "repo", "arastirma_cikti", "goz_ogren")
    r = subprocess.run([sys.executable, "-I", "-c", kod, kopya, bas, f, os.path.join(SCR, "veri2", "k31_fin.pkl"), onek], env=env, cwd=SCR)
    if r.returncode:
        raise C24Hata(f"canli_abd_tara koşusu düştü ({r.returncode})")


def kapi():
    onek = os.path.join(SCR, "kapi16")
    _tara_kos("2026-12-16", "2026-11-16", onek)
    y = pd.read_csv(onek + "_son.csv").set_index(["sembol", "periyot"]).puan
    e = pd.read_csv(os.path.join(D16, "abd_son.csv")).set_index(["sembol", "periyot"]).puan
    out, gecti = {"eski_satir": len(e), "yeni_satir": len(y)}, True
    b = pd.concat([e.rename("e"), y.rename("y")], axis=1).dropna()
    out["ortak"] = len(b)
    for ad, x in (("hepsi", b), ("1D", b.xs("1D", level=1)), ("1W", b.xs("1W", level=1))):
        A, B = set(x.index[x.e >= C["esik"]]), set(x.index[x.y >= C["esik"]])
        out[ad] = {"n": len(x), "spearman": round(float(x.corr(method="spearman").iloc[0, 1]), 5),
                   "fark_ortanca": float((x.e - x.y).abs().median()), "fark_max": float((x.e - x.y).abs().max()),
                   "esik_ustu_eski": len(A), "esik_ustu_yeni": len(B), "ortak_ust": len(A & B),
                   "ortusme_eskinin_payi": round(len(A & B) / max(len(A), 1), 3), "ortusme_birlesim_payi": round(len(A & B) / max(len(A | B), 1), 3)}
    h = out["hepsi"]
    gecti = h["spearman"] >= C["kapi_rho"] and min(h["ortusme_eskinin_payi"], h["ortusme_birlesim_payi"]) >= C["kapi_ortusme"]
    out["GECTI"] = bool(gecti)
    ozet_yaz("kapi", out)


def puan():
    o = json.load(open(os.path.join(SCR, "c24_ozet.json"), encoding="utf-8"))
    if not o.get("kapi", {}).get("GECTI"):
        raise C24Hata("bilinen cevap kapısı geçmedi: puanlama yapılmaz (COL boş kalır)")
    _tara_kos(C["beklenen_K"], C["bas_puan"], os.path.join(SCR, "c24"))


# ------------------------------------------------------------------ 3) TABLO
def _g12():
    return modul("g12_kod", os.path.join(D18, "g12_kod.py"))


def _gecerli(a):
    ok = np.isfinite(a[OHLC]).all(axis=1) & (a[OHLC] > 0).all(axis=1) & (a.hacim.fillna(0) > 0) & (a.yuksek >= a.dusuk)
    return a[ok].sort_values(["sembol", "tarih"])


def tablo_hesap(a, K, G, puan_df, semboller=None, evren_dis=None):
    """g12_kod.stage3 ile aynı adımlar; ölçüler doğrudan g12 işlevlerinden. a: K'ye kadar kesik ham fiyat."""
    E = G.E
    a = a[a.tarih <= K]
    bol = a[a.bolunme > 0].sort_values(["sembol", "tarih"])
    k18s = a[a.tarih == "2026-12-18"].set_index("sembol").kapanis.to_dict()
    if K < pd.Timestamp("2026-12-18"):       # yalnız kesme denetimi: PD ölçeği karar günü kapanışına bağlanır
        k18s = a[a.tarih == K].set_index("sembol").kapanis.to_dict()
    a = _gecerli(a)
    a = a[a.tarih >= "2025-06-01"].copy()   # g12 fiyat dosyasının başlangıcı (beta penceresi ve mum sayısı aynı kalsın)
    devr = set(pd.read_csv(DEVR)["sembol"].astype(str))
    son, n = a.groupby("sembol").tarih.max(), a.groupby("sembol").size()
    s2 = [s for s in son[son == K].index if n[s] >= E["min_mum"]]
    a["deger"] = a.kapanis * a.hacim
    son20 = a[a.sembol.isin(s2)].groupby("sembol").tail(20).groupby("sembol").deger.median()
    evren = sorted(s for s in s2 if son20.get(s, 0) >= E["islem_degeri_min"] and s not in devr)
    Cc = G._seri_kur3(a, evren)
    R = G._gunluk_getiri3(Cc)
    M = R[evren].median(axis=1, skipna=True)
    M[R[evren].notna().sum(axis=1) < 50] = np.nan
    t2 = temel18().set_index("sembol")
    if puan_df is not None:
        puan_df = puan_df.assign(son=pd.to_datetime(puan_df.son))
        if puan_df.son.max() > K:
            raise C24Hata("puan kesme hatası")
        cp = puan_df[puan_df.puan >= E["col_esik"]].groupby("sembol").periyot.apply(lambda v: "+".join(sorted(set(v))))
        pmax = puan_df.groupby("sembol").puan.max()
    gr = {s: g for s, g in a[a.sembol.isin(evren)].groupby("sembol")}
    recs = []
    for s in (semboller or evren):
        r = G._hisse_olc3(s, Cc, R, M, K)
        r["aralik_sira"] = G._evren_sira3(Cc[evren], pd.Timestamp(r["tepe_gunu"]), r["hisse_aralik_getiri"], K)
        r.update(G._teknik3(s, Cc))
        r["sinif"] = G._sinif3(r)
        x = Cc[s].dropna()
        g = gr[s]
        r["g5"] = x.iloc[-1] / x.iloc[-6] - 1
        r["sma50_konum"] = r["kapanis"] / r["sma50"] - 1
        r["islem_degeri_20g_m"] = float(son20[s]) / 1e6
        if puan_df is not None:
            r["COL"], r["COL_periyot"], r["puan_max_1ay"], r["puan_yok"] = s in cp.index, cp.get(s, ""), pmax.get(s, np.nan), s not in pmax.index
        else:
            r["COL"], r["COL_periyot"], r["puan_max_1ay"], r["puan_yok"] = "", "", np.nan, True
        t = t2.loc[s]
        for c in ("TEMEL", "KAR_ARTI", "SATIS_ORAN", "SATIS_ORAN_onceki", "K1_TERS_BOLUNME", "K1_tarih", "K1_oran", "K2_GEC_BILDIRIM",
                  "K2_tarih", "pay", "pay_1yil_once", "PAY_ARTIS", "ocf_q", "ocf_ttm", "gelir_q", "son_10q_10k_filed", "eksik_sutun"):
            r[c] = t[c]
        # K1 fiyat dosyasındaki bölünmelerden baştan (g12 kuralı: son 500 gün, oran < 1); K2 penceresi 250 gün, yeni güne göre
        b = bol[(bol.sembol == s) & (bol.tarih >= K - pd.Timedelta(days=500)) & (bol.tarih <= K) & (bol.bolunme < 1)]
        r["K1_TERS_BOLUNME"], r["K1_tarih"], r["K1_oran"] = (1, str(b.tarih.iloc[-1].date()), float(b.bolunme.iloc[-1])) if len(b) else (0, "", "")
        if r["K2_tarih"] and pd.Timestamp(r["K2_tarih"]) < K - pd.Timedelta(days=250):
            r["K2_GEC_BILDIRIM"], r["K2_tarih"] = 0, ""
        # tazelik, PD_M ve K3 yeni karar gününe göre
        taz = (K - pd.Timestamp(t["son_10q_10k_filed"])).days if t["son_10q_10k_filed"] else np.nan
        r["tazelik_gun"] = taz
        r["ESKI_VERI"] = "" if np.isnan(taz) else int(taz > 100)
        r["TEMEL_18"] = t["TEMEL"]
        if r["TEMEL"] == "SAGLAM" and r["ESKI_VERI"] == 1:
            r["TEMEL"] = "SAGLAM_DEGIL"      # g12 aşama 2: SAGLAM için ESKI_VERI != 1 şartı
        pay, pd18 = (pd.to_numeric(t[c], errors="coerce") for c in ("pay", "PD_M"))
        k18 = k18s.get(s, np.nan)            # aynı (bölünme düzeltmeli) seriden 18 Aralık kapanışı
        if np.isfinite(pd18) and np.isfinite(k18) and k18 > 0:
            r["PD_M"] = pd18 * r["kapanis"] / k18   # pay x yeni kapanış; g12'nin bölünme düzeltmesi (pd_duzeltildi) korunur
        else:
            r["PD_M"] = pay * r["kapanis"] / 1e6 if np.isfinite(pay) else np.nan
        r["K3_PD50"] = "" if not np.isfinite(r["PD_M"]) else int(r["PD_M"] < 50)
        r["KAPIDAN_KALDI"] = int(any(str(r[c]) in ("1", "1.0") for c in ("K1_TERS_BOLUNME", "K2_GEC_BILDIRIM", "K3_PD50")))
        y = g.tail(20)
        r["boy20_ortanca"] = float(((y.yuksek - y.dusuk) / y.kapanis).median())
        r["govde20_ortanca"] = float(((y.kapanis - y.acilis).abs() / y.acilis).median())
        r["evrende"] = 1
        recs.append(r)
    H = pd.DataFrame(recs).sort_values("sembol").reset_index(drop=True)
    return H, evren, a


DEVR = os.path.join(REPO, "arastirma_cikti", "oneri", "kucuk_mum_devralma.csv")


def _puan_df():
    p = os.path.join(SCR, "c24_puan.csv.gz")
    return pd.read_csv(p) if os.path.exists(p) else None


def _suz(H, T):
    return H[H.tepeden_dusus <= -T / 100.0]


def _cd(H):
    return _suz(H, 30)[lambda q: (q.COL == True) & q.DONUS & (q.TEMEL == "SAGLAM") & (q.KAPIDAN_KALDI == 0)]  # noqa: E712


def tablo():
    a = fiyat()
    K = karar_gunu(a)
    G, P = _g12(), _puan_df()
    H, evren, _ = tablo_hesap(a, K, G, P)
    # son 5 takvim işlem gününün kaçında hacim > 0 (geçersiz mumlar atılmadan ham dosyadan)
    gunler = sorted(a.tarih[a.tarih <= K].unique())[-5:]
    hv = a[a.tarih.isin(gunler) & (a.hacim > 0)].groupby("sembol").size()
    H["son5_hacimli_gun"] = H.sembol.map(hv).fillna(0).astype(int)
    H["son5in3u_hacim"] = (H.son5_hacimli_gun >= 3).astype(int)
    H["tatil_notu"] = "24 Aralik yarim gun; tatil haftasi (mumlar ve hacim butun piyasada kucuk)"
    col = P is not None
    if col:       # bilgi: puanın eşiği geçtiği son karar günü ve K günündeki puan
        H["COL_son_gun"] = H.sembol.map(P[P.puan >= C["esik"]].groupby("sembol").son.max())
        H["puan_K"] = H.sembol.map(P[P.son == C["beklenen_K"]].groupby("sembol").puan.max())
    else:
        H["COL"] = False
    H.to_pickle(os.path.join(SCR, "H.pkl"))
    kol = ["sembol", "dusus_esigi"] + [c for c in H.columns if c != "sembol"]
    yaz("c24_dusmus_hepsi.csv", _suz(H, 10).assign(dusus_esigi=10)[kol])
    ay = pd.concat([_suz(H, T)[lambda q: (q.sinif == "A") & (q.TEMEL == "SAGLAM") & (q.KAPIDAN_KALDI == 0) & (q.COL | q.DONUS)]
                    .assign(dusus_esigi=T) for T in (25, 15, 10)]).sort_values(["sembol", "dusus_esigi"])
    yaz("c24_ayolu.csv", ay[kol])
    cd = _cd(H).assign(dusus_esigi=30)
    yaz("c24_col_donus.csv", cd[kol])
    say = []
    for T in (10, 15, 25):
        q = _suz(H, T)
        say.append({"dusus_esigi": T, "evren": len(H), "dusmus": len(q), "A": int((q.sinif == "A").sum()), "ARA": int((q.sinif == "ARA").sum()),
                    "B": int((q.sinif == "B").sum()), "SAGLAM": int((q.TEMEL == "SAGLAM").sum()), "COL": int(q.COL.sum()) if col else "",
                    "DONUS": int(q.DONUS.sum()), "kapidan_kalan": int(q.KAPIDAN_KALDI.sum()),
                    "liste": int((ay.dusus_esigi == T).sum()), "col_donus_liste": len(cd) if col else ""})
    yaz("c24_asama3_sayim.csv", pd.DataFrame(say))
    # makinesiz üst küme: çöl şartı hariç bütün şartlar
    q = _suz(H, 30)[lambda q: q.DONUS & (q.TEMEL == "SAGLAM") & (q.KAPIDAN_KALDI == 0)]
    ozet_yaz("tablo", {"sayim": say, "col_donus": cd.sembol.tolist(), "col_haric_ayni_suzgec": q.sembol.tolist() if len(q) < 80 else len(q),
                       "ayolu": ay[["sembol", "dusus_esigi"]].values.tolist()})
    # önceki 10
    e = pd.read_csv(os.path.join(D18, "g12_col_donus.csv")).set_index("sembol")
    out = []
    for s in e.index:
        r = {"sembol": s, "kapanis_18": e.kapanis[s]}
        h = H[H.sembol == s]
        if h.empty:
            r.update(listede=0, neden="evrende değil")
        else:
            h = h.iloc[0]
            ned = []
            if not h.tepeden_dusus <= -0.30: ned.append("tepeden düşüş %30'un altına indi")
            if col and not h.COL: ned.append("son bir ayda çöl puanı eşik altında")
            if not h.DONUS: ned.append("50 günlük ortalama şartı tutmuyor (kapanış ortalamanın %s, son 10 günde %d gün üstünde)" % ("üstünde" if h.ustte_50 else "altında", h.son10_ustte_50))
            if h.TEMEL != "SAGLAM": ned.append("TEMEL " + h.TEMEL)
            if h.KAPIDAN_KALDI: ned.append("kaçınma kapısı")
            r.update(kapanis_24=h.kapanis, degisim=h.kapanis / e.kapanis[s] - 1, listede=int(s in set(cd.sembol)), neden="; ".join(ned),
                     tepeden_dusus=h.tepeden_dusus, sma50_konum=h.sma50_konum, son10_ustte_50=h.son10_ustte_50, sma200_konum=h.sma200_konum,
                     g5=h.g5, g20=h.g20, puan_max_1ay=h.puan_max_1ay, puan_max_18=e.puan_max_1ay[s], tazelik_gun=h.tazelik_gun)
        out.append(r)
    yaz("c24_onceki10.csv", pd.DataFrame(out))
    print(pd.DataFrame(out).to_string())


def g12_yeniden():
    """Tanım sağlaması: aynı kod 18 Aralık'a kesik yeni fiyatla koşulunca 18 Aralık tablosu çıkıyor mu (COL hariç)."""
    K = pd.Timestamp("2026-12-18")
    H, evren, _ = tablo_hesap(fiyat(K), K, _g12(), None)
    e = pd.read_csv(os.path.join(D18, "g12_dusmus_hepsi.csv")).set_index("sembol")
    y = _suz(H, 10).set_index("sembol")
    ort = e.index.intersection(y.index)
    out = {"evren": len(evren), "evren_18": 1366, "dusmus10": len(y), "dusmus10_18": len(e), "ortak": len(ort),
           "yalniz_eski": sorted(set(e.index) - set(y.index)), "yalniz_yeni": sorted(set(y.index) - set(e.index))}
    for c in ("sinif", "TEMEL", "DONUS", "KAPIDAN_KALDI"):
        f = e.loc[ort, c].astype(str) != y.loc[ort, c].astype(str)
        out[c + "_farkli"] = f[f].index.tolist()
    for c in ("tepeden_dusus", "BETA_ARTIK", "PAY_PIYASA", "sma200_konum", "PD_M"):
        out[c + "_max_fark"] = float((e.loc[ort, c].astype(float) - y.loc[ort, c].astype(float)).abs().max())
    ozet_yaz("g12_yeniden_uretim_18_aralik", out)


# ------------------------------------------------------------------ 4) KESME
def kesme():
    """Fiyat dosyasına K'den sonrası (varsa gerçek, ayrıca yapay x3 satırlar) eklenir; K'de kesilen hesapla çıktı aynı olmalı.
    İkinci kol: karar günü 9 Aralık alınır; tam dosyayla ve fiziksel kesik dosyayla sonuç karşılaştırılır."""
    a, G = fiyat(), _g12()
    out = {}
    for ad, K in (("K_24_aralik_yapay_gelecek", pd.Timestamp(C["beklenen_K"])), ("K_09_aralik_gercek_gelecek", pd.Timestamp("2026-12-09"))):
        tam = a
        if ad.startswith("K_24"):
            ek = a[a.tarih == K].copy()
            ek[OHLC] *= 3
            ek["tarih"] = K + pd.Timedelta(days=4)
            tam = pd.concat([a, ek], ignore_index=True)
        H1, ev, _ = tablo_hesap(tam, K, G, None)
        sec = sorted(random.Random(C["tohum"]).sample(ev, 10))
        H2, _, _ = tablo_hesap(tam[tam.tarih <= K], K, G, None, semboller=sec)
        x, y, fark = H1[H1.sembol.isin(sec)].reset_index(drop=True), H2.reset_index(drop=True), []
        for c in x.columns:
            for i in range(len(x)):      # sayı sayıyla, metin metinle (10 satırlık tabloda sütun türü değişebilir: 1 / 1.0)
                u, v = x.at[i, c], y.at[i, c]
                try:
                    ayni = float(u) == float(v) or (np.isnan(float(u)) and np.isnan(float(v)))
                except (TypeError, ValueError):
                    ayni = str(u) == str(v)
                if not ayni:
                    fark.append([x.at[i, "sembol"], c, str(u), str(v)])
        out[ad] = {"semboller": sec, "silinen_satir": int((tam.tarih > K).sum()), "karsilastirilan_hucre": int(x.size),
                   "farkli_hucre": len(fark), "ornek": fark[:5]}
    # makine kolu: aynı 10 sembol, tam dosyadan 16 Aralık'ta biten puan ile 24 Aralık koşusundaki ortak karar günleri
    p1, p2 = os.path.join(SCR, "kapi16_puan.csv.gz"), os.path.join(SCR, "c24_puan.csv.gz")
    if os.path.exists(p1) and os.path.exists(p2):
        k = ["sembol", "periyot", "son"]
        u, v = pd.read_csv(p1), pd.read_csv(p2)
        m = u[u.periyot == "1D"].merge(v[v.periyot == "1D"], on=k, suffixes=("_16", "_24"))
        out["makine_ortak_gunler"] = {"satir": len(m), "farkli_puan": int(((m.puan_16 - m.puan_24).abs() > 1e-12).sum())}
    ozet_yaz("kesme", out)


# ------------------------------------------------------------------ 5) LEVHA
def _ciz(ax, axv, x):
    from matplotlib.patches import Rectangle
    n = len(x)
    for i, (o, h, l, c) in enumerate(x[OHLC].to_numpy()):
        r = "#1a9850" if c >= o else "#d73027"
        ax.vlines(i, l, h, color=r, lw=0.7)
        ax.add_patch(Rectangle((i - 0.35, min(o, c)), 0.7, max(abs(c - o), (h - l) * 0.01), color=r, lw=0))
    axv.bar(range(n), x.hacim, color="#9aa5b1", width=0.8)
    ax.fill_between(range(n), x.alt, x.ust, color="0.6", alpha=0.22, lw=0)
    ax.plot(range(n), x.orta, color="0.5", lw=0.6)
    if x.sma50.notna().any():
        ax.plot(range(n), x.sma50, color="#2166ac", lw=0.8)
    lo, hi = x.dusuk.min(), x.yuksek.max()
    ax.set_ylim(lo - 0.04 * (hi - lo), hi + 0.04 * (hi - lo))
    ax.set_xlim(-1, n + 1)
    axv.set_xlim(-1, n + 1)     # hacim çubukları mumlarla hizalı
    if ax.get_yscale() != "linear":
        raise C24Hata("eksen doğrusal değil")
    for q in (ax, axv):
        q.set_xticks([])
        q.tick_params(labelsize=6)
    axv.set_yticks([])


def _gost(d):
    d = d.copy()
    c = d.kapanis
    d["orta"], sd = c.rolling(20).mean(), c.rolling(20).std(ddof=0)
    d["ust"], d["alt"], d["sma50"] = d.orta + 2 * sd, d.orta - 2 * sd, c.rolling(50).mean()
    return d


def levha():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    H = pd.read_pickle(os.path.join(SCR, "H.pkl"))
    a = _gecerli(fiyat(C["beklenen_K"]))
    rng = random.Random(C["tohum"])
    cd = _cd(H).sembol.tolist()
    kol = {s: "col_donus" for s in cd}
    # COL olup DONUS olmayan: g12 süzgecindeki öteki şartlar (düşüş, TEMEL, kapı) ARANMAZ; iş tanımı yalnız COL ve DONUS dedi
    for s in H[(H.COL == True) & (~H.DONUS)].sort_values("puan_max_1ay", ascending=False).sembol.head(C["col_donus_disi"]):  # noqa: E712
        kol[s] = "col_donus_yok"
    for s in rng.sample(sorted(set(H.sembol) - set(kol)), C["rastgele"]):
        kol[s] = "rastgele"
    sira = sorted(kol)
    rng.shuffle(sira)
    anahtar, say = {}, 0
    for p in range(0, len(sira), 6):
        say += 1
        ns = len(sira[p:p + 6])
        fig = plt.figure(figsize=(15, 19 * ns / 6 + 0.1), dpi=100)
        dis = fig.add_gridspec(ns, 2, hspace=0.16, wspace=0.07, left=0.035, right=0.99, top=1 - 0.09 / ns, bottom=0.06 / ns)
        for j, s in enumerate(sira[p:p + 6]):
            no = p + j + 1
            anahtar[str(no)] = {"sembol": s, "kol": kol[s], "levha": f"lv{say}.png"}
            d = a[a.sembol == s].set_index("tarih")
            w = d.resample("W-FRI").agg({"acilis": "first", "yuksek": "max", "dusuk": "min", "kapanis": "last", "hacim": "sum"}).dropna()
            for k, (x, n, t) in enumerate(((d, 130, "Günlük"), (w, 70, "Haftalık"))):
                g = dis[j, k].subgridspec(2, 1, height_ratios=[5, 1], hspace=0.02)
                ax, av = fig.add_subplot(g[0]), fig.add_subplot(g[1])
                _ciz(ax, av, _gost(x).tail(n))
                ax.set_title(f"{no} · {t}", fontsize=10, loc="left", pad=2)
        fig.savefig(os.path.join(KOK, f"lv{say}.png"))
        plt.close(fig)
    json.dump(anahtar, open(os.path.join(KOK, "c24_levha_anahtar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log.info("levha: %d hücre, %d sayfa (kol dağılımı anahtarda)", len(sira), say)


KOMUT = {"indir": indir, "saglama": saglama, "kapi": kapi, "puan": puan, "g12_yeniden": g12_yeniden, "tablo": tablo, "kesme": kesme, "levha": levha}
if __name__ == "__main__":
    try:
        KOMUT[sys.argv[1]]()
    except (IndexError, KeyError):
        log.exception("komut: %s", " / ".join(KOMUT))
        sys.exit(2)
    except Exception:
        log.exception("HATA")
        sys.exit(1)
