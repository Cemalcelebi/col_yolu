#!/usr/bin/env python3
"""GRAFİK SINAVI SET 1 (iş tanımı + EK 1, 30 Aralık 2026): kör grafik seti üretir.

Komutlar (python -I grafik_sinav.py ...):
  kur   aday satırları, sonrası, 20 YÜKSELEN + 20 DÜŞEN seçimi, anahtar (anahtar YALNIZ scratchpad'e)
  test  kesme testi: 20 rastgele satırda veri karar gününde fiziksel kesilir, özellikler yeniden hesaplanır
  pdf   kapak + 40 sayfa (ad, tarih, sektör yok; karar gününde kesik)
  --set 1 (varsayılan) | --set 2 (EK 4: tohum 20261231; set 1 şirketleri ve bilançosuna 10 işlem günü kalanlar çıkar).
  Set 2, set 1 `kur` komutunun aday tablosundan (aday.pkl) seçer; set 1 dosyalarına yazmaz.
Ekrana / loga sayfa bazında sınıf, sembol, getiri YAZILMAZ.

TEMEL ölçüsü: diskte gelir ve faaliyet kârı yok (secfs yalnız nakit, işletme nakit akışı, pay sayısı). En yakın yazım:
son bildirimdeki yıl başından beri işletme nakit akışı (OCF) > 0 VE geçen yılın aynı döneminden >= %10 büyük
(geçen yılki tutar >= 1 M$). Eşikler ve RÜZGÂR hesabı iz_ara4_oynak.py 'rt' kolundan (işlevler import edilir).
"""
from __future__ import annotations
import argparse, glob, json, logging, os, pickle, sys, textwrap
import numpy as np
import pandas as pd

GS_DIZIN = os.path.dirname(os.path.abspath(__file__))
GS_REPO = os.path.dirname(os.path.dirname(GS_DIZIN))
GS_IA = os.path.join(GS_REPO, "arastirma_cikti", "iz_ara")
GS_SCR = os.environ.get("GS_SCR", "/tmp/claude-0/s/528186383366/scratchpad/grafik_sinav")
os.environ["SCR"] = os.path.join(GS_SCR, "ov")
os.makedirs(os.environ["SCR"], exist_ok=True)
sys.path.insert(0, GS_IA)
import iz_ara4_oynak as OV  # noqa: E402  (rt kolunun işlevleri; değiştirilmez)

GS_FIYAT = "/tmp/veri/V_ABD.pkl"
GS_SECFS = "/tmp/iv/secfs/fs_*.csv.gz"
GS_OZET = os.path.join(GS_SCR, "k55", "sec_ozet.json")
GS_CIK = os.path.join(GS_SCR, "k55", "sembol_cik.json")
GS_ADAY = os.path.join(GS_SCR, "aday.pkl")
GS_SECP = os.path.join(GS_SCR, "sec_tablo.pkl")
GS_ANAHTAR = os.path.join(GS_SCR, "set1_anahtar.csv")
GS_OZETJ = os.path.join(GS_SCR, "kur_ozet.json")
GS_TESTJ = os.path.join(GS_SCR, "test_ozet.json")
GS_PDF = os.path.join(GS_DIZIN, "GRAFIK_SINAV_SET1_2026-12-30.pdf")

GS_TOHUM = 20261230
GS_TOHUM2 = 20261231
GS_BILANCO_GUN = 10          # EK 4: karar gününden sonraki işlem günü
GS_KESIK = pd.Timestamp("2026-08-31")
GS_BAS, GS_SON = pd.Timestamp("2018-01-01"), pd.Timestamp("2026-02-28")
GS_MIN_BAR = 530             # 104 hafta grafik + pay
GS_PENCERE = 1310            # 260 haftalık grafiğin kapladığı en çok bar (+ pay); sıçrama bu pencerede aranır
GS_GUN, GS_HAFTA = 250, 260  # grafikteki mum sayısı (Cemal: "geçmiş uzunca görünür olmalı")
GS_SICRAMA = 0.70
GS_UFUK = 120
GS_FIN = (6000, 6499)        # banka / kredi / aracı / sigorta: OCF faaliyet kârı yerine geçmez
GS_DISLA = set("DGXX QMLS LMB DCTH COLL ASPN ALGT ECHO PLOW JANX MTG GCT PGY EMPD RKLB ESAB CORT LINC MRCY RSI ALHC "
               "SMPL BBIO DIOD JBS ORCL SOUN NVDA AMD TSLA".split())
GS_ORAN = np.array([1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 35, 40, 50, 60, 75, 80, 100])
GS_ORAN = np.r_[GS_ORAN, 1 / GS_ORAN]

log = logging.getLogger("grafik_sinav")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")


class GSHata(RuntimeError):
    """Grafik sınavı hatası."""


# ---------------------------------------------------------------- VERİ
def gs_fiyat(kesik=GS_KESIK):
    with open(GS_FIYAT, "rb") as f:
        V = pickle.load(f)
    out = {}
    for s, d in V.items():
        d = d.rename(columns=str.capitalize)
        d.columns.name = None
        d.index = pd.DatetimeIndex(d.index).astype("datetime64[ns]")
        d = d[~d.index.duplicated(keep="last")].sort_index()
        d = d.loc[d.index <= kesik, ["Open", "High", "Low", "Close", "Volume"]].astype(float)
        if len(d):
            out[s] = d
    return out


def gs_sec():
    """(E bildirim tablosu, B bölünme tablosu, NT geç bildirim, sic, cik). Her satırda bilinme günü (dosyalama)."""
    ozet = json.load(open(GS_OZET))
    cik_h = {s: int(c) for s, c in json.load(open(GS_CIK)).items()}
    ist = set(cik_h.values())
    sic = {}
    for s, c in cik_h.items():
        o = ozet.get(str(c)) or {}
        try:
            sic[s] = float(o.get("sic")) or np.nan
        except (TypeError, ValueError):
            sic[s] = np.nan
    nt, yillik = {}, {}
    for c in ist:
        o = ozet.get(str(c)) or {}
        F = pd.DataFrame({"form": o.get("form", []), "date": pd.to_datetime(pd.Series(o.get("date", []), dtype=str))})
        nt[c] = np.sort(F.loc[F.form.isin(["NT 10-K", "NT 10-Q"]), "date"].to_numpy("datetime64[ns]"))
        yillik[c] = np.sort(F.loc[F.form == "10-K", "date"].to_numpy("datetime64[ns]"))
    f = pd.concat([pd.read_csv(x) for x in sorted(glob.glob(GS_SECFS))], ignore_index=True)
    f = f[f.cik.isin(ist) & f.form.isin(OV.OV_TEMEL_FORMLAR) & f.value.notna()]
    for k in ("ddate", "period", "filed"):
        f[k] = pd.to_datetime(f[k].astype("Int64").astype(str), format="%Y%m%d", errors="coerce").astype("datetime64[ns]")
    f = f.dropna(subset=["ddate", "period", "filed"])
    ocf = f[(f.tag == "NetCashProvidedByUsedInOperatingActivities") & (f.uom == "USD") & f.qtrs.between(1, 4)]
    pay = f[f.tag.isin(["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"])
            & (f.uom == "shares") & (f.value > 0) & (f.qtrs <= 4)]
    og = {a: g for a, g in ocf.groupby("adsh")}
    pg = {a: g for a, g in pay.groupby("adsh")}
    bil = f.drop_duplicates("adsh")[["adsh", "cik", "form", "period", "filed"]].sort_values(["cik", "filed", "period"])

    def ocf_cift(g, p):
        """p'de biten en uzun (<= 4 çeyrek) dönem ve bir yıl önceki aynı uzunluk."""
        x = g[(g.ddate - p).abs() <= pd.Timedelta(days=10)]
        if not len(x):
            return np.nan, np.nan, 0
        q = int(x.qtrs.max())
        y = g[(g.qtrs == q) & ((g.ddate - (p - pd.DateOffset(years=1))).abs() <= pd.Timedelta(days=10))]
        return float(x[x.qtrs == q].value.iloc[0]), (float(y.value.iloc[0]) if len(y) else np.nan), q

    def pay_son(g, p):
        x = g[(g.ddate - p).abs() <= pd.Timedelta(days=10)]
        w = x[x.tag.str.startswith("Weighted")].sort_values("qtrs").value
        c = x[x.tag.str.startswith("Common")].value
        a = [float(w.iloc[0])] if len(w) else []
        a += [float(c.max())] if len(c) else []
        return max(a) if a else np.nan      # birim (bin) hatasına karşı büyüğü

    sat, bol = [], []
    for c, G in bil.groupby("cik"):
        gor, cf, bas = {}, 1.0, len(sat)     # anahtar -> (değer, o andaki cf, bildirim sırası); cf = birikimli çarpan
        for r in G.itertuples():
            P_ = pg.get(r.adsh)
            if P_ is not None:
                w = P_.drop_duplicates(["tag", "ddate", "qtrs"])
                an = list(zip(w.tag, w.ddate, w.qtrs)); de = w.value.to_numpy(float)
                orn = [k for k in an if k in gor and k[0][0] == "W"]
                yd = dict(zip(an, de))
                kal = [yd[k] / (gor[k][0] * cf / gor[k][1]) for k in orn]
                if kal:
                    m = float(np.median(kal))
                    yak = GS_ORAN[np.argmin(np.abs(np.log(GS_ORAN / m)))]
                    if abs(np.log(m)) > np.log(1.35) and abs(np.log(m / yak)) < 0.03 \
                            and np.mean(np.abs(np.log(np.array(kal) / yak)) < 0.03) >= 0.5:
                        # bölünme, uyuşmayan anahtarın son görüldüğü bildirim ile bu bildirim arasında oldu: aradaki
                        # bildirimler pay düzeyine göre yeni tabana alınır, tabanı belirsiz eski anahtarlar unutulur
                        son = max(gor[k][2] for k, u in zip(orn, kal) if abs(np.log(u / yak)) < 0.03)
                        yeni, gun = pay_son(P_, r.period), r.filed
                        for q_ in range(len(sat) - 1, bas - 1, -1):
                            x = sat[q_]
                            if q_ <= son or not (np.isfinite(x[6]) and np.isfinite(yeni)) \
                                    or abs(np.log(x[6] / yeni)) > abs(np.log(x[6] * yak / yeni)):
                                break
                            sat[q_] = x[:7] + (cf * yak,) + x[8:]
                            gun = min(gun, x[1])
                        gor = {k: g_ for k, g_ in gor.items() if g_[2] <= son}
                        cf *= yak
                        bol.append((c, gun, float(yak)))
                for k, v in zip(an, de):
                    gor[k] = (v, cf, len(sat))
            pv = pay_son(P_, r.period) if P_ is not None else np.nan
            a, b, q = ocf_cift(og[r.adsh], r.period) if r.adsh in og else (np.nan, np.nan, 0)
            sat.append((c, r.filed, r.period, a, b, q, pv, cf, "bildirim"))
            # 2020 uzantısı: FY2020 10-K'sındaki FY2019 / FY2018 sütunları; bilinme günü = FY2019 10-K'sının dosyalanma günü
            if r.form == "10-K" and r.filed.year == 2021:
                p1 = r.period - pd.DateOffset(years=1)
                y = yillik[c]
                y = y[(y > np.datetime64(p1)) & (y <= np.datetime64(p1 + pd.Timedelta(days=200)))
                      & (y < np.datetime64("2021-01-01"))]
                if len(y) and r.adsh in og:
                    a, b, q = ocf_cift(og[r.adsh], p1)
                    if q == 4:
                        sat.append((c, pd.Timestamp(y[0]), p1, a, b, 4, pay_son(P_, p1) if P_ is not None else np.nan,
                                    cf, "2020_uzanti"))
    E = pd.DataFrame(sat, columns=["cik", "bilinme", "donem", "ocf", "ocf_once", "q", "pay", "cf", "kaynak"])
    B = pd.DataFrame(bol, columns=["cik", "bilinme", "oran"])
    E["bilinme"] = E.bilinme.astype("datetime64[ns]"); E["donem"] = E.donem.astype("datetime64[ns]")
    cson = B.groupby("cik").oran.prod()
    E["pay_bugun"] = E.pay * E.cik.map(cson).fillna(1.0) / E.cf      # bugünkü (fiyat serisinin) pay tabanı
    return E.sort_values(["cik", "bilinme", "donem"]).reset_index(drop=True), B, nt, sic, cik_h


# ---------------------------------------------------------------- ÖZELLİK (yalnız t ve öncesi)
def gs_panel(V):
    P = OV.IA.ia_panel_kur(V, ad="gs", kesik=GS_KESIK)
    P["R120"] = OV.ov_rt_r120(P["gec"], P["ACf"])
    x = pd.DataFrame(P["ACf"])
    P["lr"] = np.log(x / x.shift(1)).to_numpy()
    return P


def gs_ozellik(P, t, E, B, Bson, nt, sic, cik_h):
    """t karar gününde bütün hisselerin özellikleri. E / B / nt'de yalnız bilinme < t satırları kullanılır (gün içi saat
    bilinmediğinden aynı günkü bildirim sayılmaz). Bson: fiyatı gerçek seviyeye çeviren bölünme çarpanı kaynağı
    (fiyat serisinin düzeltmesinin tersi; seçimde yalnız ölçek)."""
    r = P["tarih"].get_loc(t)
    td = np.datetime64(t)
    satir = []
    Eg = {c: g for c, g in E[E.bilinme < t].groupby("cik")}
    Bg = {c: g for c, g in B[B.bilinme < t].groupby("cik")}
    ileri = Bson[Bson.bilinme >= t].groupby("cik").oran.prod().to_dict()
    tk = P["tarih"].to_numpy("datetime64[ns]")
    for j, s in enumerate(P["sem"]):
        if not P["gec"][r, j]:
            continue
        ix = np.nonzero(P["gec"][: r + 1, j])[0]
        d = {"sembol": s, "t": t, "r": r, "j": j, "n_bar": len(ix)}
        ka = P["ACf"][r, j]
        d["dv_ort20"] = float(P["DV"][ix[-20:], j].mean()) if len(ix) >= 20 else np.nan
        d["sicrama"] = float(np.nanmax(np.abs(P["lr"][ix[-min(len(ix), GS_PENCERE)]: r + 1, j]))) if len(ix) >= GS_MIN_BAR else np.nan
        c = cik_h.get(s, -1); d["cik"] = c; d["sic"] = sic.get(s, np.nan)
        d["fiyat"] = ka * ileri.get(c, 1.0)
        d.update(ocf=np.nan, ocf_once=np.nan, q=0, pd_m=np.nan, donem=pd.NaT, kaynak="")
        g = Eg.get(c)
        if g is not None:
            gp = g[g.pay_bugun.notna()]
            if len(gp) and (t - gp.donem.max()).days <= OV.OV_TAZE_GUN:
                d["pd_m"] = float(gp[gp.donem == gp.donem.max()].pay_bugun.iloc[-1]) * ka / 1e6
            go = g[g.ocf.notna()]
            if len(go) and (t - go.donem.max()).days <= OV.OV_TAZE_GUN:
                e = go[go.donem == go.donem.max()].iloc[-1]
                d.update(ocf=e.ocf, ocf_once=e.ocf_once, q=int(e.q), donem=e.donem, kaynak=e.kaynak)
        b500, b250 = tk[max(r - 499, 0)], tk[max(r - 249, 0)]
        bb = Bg.get(c)
        d["K1"] = bool(bb is not None and ((bb.oran < 1) & (bb.bilinme >= b500)).any())
        n = nt.get(c, np.array([], "datetime64[ns]"))
        d["K2"] = bool(((n >= b250) & (n < td)).any())
        satir.append(d)
    H = pd.DataFrame(satir)
    s2 = lambda a: np.array([sic.get(x, np.nan) // 100 for x in a], float)
    H["sektor_med"], H["RUZGAR"] = OV.ov_rt_ruzgar_hesap(H.sembol.to_numpy(), H.t.to_numpy(), P["tarih"], P["j"],
                                                         P["R120"], P["dv20"], s2(P["sem"]), s2(H.sembol))
    H["BUYUME"], H["KAR"], H["TEMEL"] = OV.ov_rt_temel(H.ocf, H.ocf_once, H.ocf)
    return H


GS_SARTLAR = [
    ("geçmiş >= 530 geçerli bar", lambda H: H.n_bar >= GS_MIN_BAR),
    ("grafik penceresinde |ln| > 0,7 sıçrama yok", lambda H: H.sicrama <= GS_SICRAMA),
    ("Cemal'in bildiği ad değil", lambda H: ~H.sembol.isin(GS_DISLA)),
    ("20 gün ort. işlem değeri >= 2 M$", lambda H: H.dv_ort20 >= 2e6),
    ("fiyat >= 3 $", lambda H: H.fiyat >= 3),
    ("pay sayısı / piyasa değeri verisi var", lambda H: H.pd_m.notna()),
    ("K1 ters bölünme yok", lambda H: ~H.K1),
    ("K2 geç bildirim yok", lambda H: ~H.K2),
    ("K3 + piyasa değeri 100 M$ - 5 B$", lambda H: H.pd_m.between(100, 5000)),
    ("banka / sigorta / aracı değil (SIC 6000-6499)", lambda H: ~H.sic.between(*GS_FIN)),
    ("RÜZGÂR verisi var", lambda H: H.RUZGAR.notna()),
    ("RÜZGÂR = 1 (sektör üst üçte bir)", lambda H: H.RUZGAR == 1),
    ("TEMEL verisi var (OCF, geçen yıl >= 1 M$)", lambda H: H.TEMEL.notna()),
    ("TEMEL = 1 (OCF > 0 ve >= %10 büyüme)", lambda H: H.TEMEL == 1),
]


def gs_suz(H, say=None):
    m = np.ones(len(H), bool)
    for ad, f in GS_SARTLAR:
        y = m & f(H).to_numpy(bool)
        if say is not None:
            say.append({"sart": ad, "elenen": int(m.sum() - y.sum()), "kalan": int(y.sum())})
        m = y
    return m


def gs_karar_gunleri(tarih):
    s = pd.Series(tarih, index=tarih)
    g = s.groupby([tarih.year, tarih.month]).max()
    return [t for t in g if GS_BAS <= t <= GS_SON]


def gs_sonra(P, V, H):
    """Giriş = t'den sonraki ilk geçerli açılış; r15 / r60 / r120 ve 60 geçerli barda kapanışla önce +%20 / -%20."""
    out = []
    for h in H.itertuples():
        ix = np.nonzero(P["gec"][:, h.j])[0]
        k = int(np.searchsorted(ix, h.r, side="right"))
        w = ix[k: k + GS_UFUK]
        d = dict(giris=np.nan, r15=np.nan, r60=np.nan, r120=np.nan, sinif="VERI_YOK", ileri_sicrama=np.nan)
        if len(w) >= 60:
            a = P["AO"][w[0], h.j]
            c = P["ACf"][w, h.j] / a - 1
            d.update(giris=a, r15=c[14], r60=c[59], r120=c[119] if len(w) >= GS_UFUK else np.nan)
            u = np.nonzero(c[:60] >= 0.20)[0]; z = np.nonzero(c[:60] <= -0.20)[0]
            u, z = (u[0] if len(u) else 999), (z[0] if len(z) else 999)
            d["sinif"] = "HICBIRI" if u == z == 999 else ("YUKSELEN" if u < z else "DUSEN")
            d["ileri_sicrama"] = float(np.nanmax(np.abs(P["lr"][w[0]: w[-1] + 1, h.j])))
        out.append(d)
    return pd.concat([H.reset_index(drop=True), pd.DataFrame(out)], axis=1)


def gs_es(D):
    for k in ("r15", "r60", "r120"):
        g = D.groupby("t")[k]
        t_, n_ = g.transform("sum"), g.transform("count")
        D["es_" + k] = np.where(n_ > 1, (t_ - D[k]) / (n_ - 1), np.nan)
    D["es_n"] = D.groupby("t")["r60"].transform("count") - 1
    return D


def gs_yol(n):
    """Set numarasına göre (anahtar, kur özeti, test özeti, pdf) yolları; set 1 yolları değişmez."""
    if n == 1:
        return GS_ANAHTAR, GS_OZETJ, GS_TESTJ, GS_PDF
    return (os.path.join(GS_SCR, f"set{n}_anahtar.csv"), os.path.join(GS_SCR, f"kur_ozet_set{n}.json"),
            os.path.join(GS_SCR, f"test_ozet_set{n}.json"), os.path.join(GS_DIZIN, f"GRAFIK_SINAV_SET{n}_2026-12-30.pdf"))


def gs_bilanco_gunleri(cikler):
    """cik -> sıralı bilanço günleri (8-K madde 2.02, 10-Q, 10-K dosyalama günü)."""
    ozet = json.load(open(GS_OZET))
    out = {}
    for c in cikler:
        o = ozet.get(str(c)) or {}
        g = [d for f, d, i in zip(o.get("form", []), o.get("date", []), o.get("items", []))
             if f in ("10-Q", "10-K") or (f == "8-K" and "2.02" in [x.strip() for x in str(i).split(",")])]
        out[c] = np.unique(np.array(g, "datetime64[D]"))
    return out


def gs_bilanco_uzaklik(D, tarih):
    """Karar gününden (dahil) sonraki ilk bilanço gününe kaç işlem günü var (0 = karar gününün kendisi; dosyalama saati
    bilinmediği için kapanıştan sonra olabilir). Takvimde sonrası yoksa NaN."""
    B = gs_bilanco_gunleri(set(D.cik))
    tk = pd.DatetimeIndex(tarih).to_numpy("datetime64[D]")
    out = np.full(len(D), np.nan)
    for i, (c, t) in enumerate(zip(D.cik, D.t.to_numpy("datetime64[D]"))):
        k = np.searchsorted(B[c], t, side="left")
        if k < len(B[c]):
            out[i] = np.searchsorted(tk, B[c][k], side="left") - np.searchsorted(tk, t, side="left")
    return out


def gs_sec40(D, tohum=GS_TOHUM):
    rng = np.random.default_rng(tohum)
    A = D[(D.ileri_sicrama <= GS_SICRAMA) & D.sinif.isin(["YUKSELEN", "DUSEN"])].reset_index(drop=True)
    A = A.iloc[rng.permutation(len(A))]
    sec, cik, yil = {"YUKSELEN": [], "DUSEN": []}, set(), {}
    sira = {s: list(A.index[A.sinif == s]) for s in sec}
    while any(len(v) < 20 for v in sec.values()):        # sırayla bir o sınıftan bir bu sınıftan
        for s in sec:
            if len(sec[s]) >= 20:
                continue
            while sira[s]:
                i = sira[s].pop(0); x = A.loc[i]
                if x.cik in cik or yil.get((s, x.t.year), 0) >= 3:
                    continue
                sec[s].append(i); cik.add(x.cik); yil[(s, x.t.year)] = yil.get((s, x.t.year), 0) + 1
                break
            else:
                raise GSHata(f"20 satır dolmadı: {[len(v) for v in sec.values()]}")
    K = A.loc[sec["YUKSELEN"] + sec["DUSEN"]]
    K = K.iloc[rng.permutation(len(K))].reset_index(drop=True)
    K.insert(0, "sayfa", np.arange(1, len(K) + 1))
    return K


# ---------------------------------------------------------------- KOMUTLAR
def gs_kur():
    V = gs_fiyat(); log.info("fiyat %d sembol", len(V))
    P = gs_panel(V)
    E, B, nt, sic, cik_h = gs_sec()
    log.info("bildirim %d, bölünme %d", len(E), len(B))
    pickle.dump((E, B, nt, sic, cik_h), open(GS_SECP, "wb"))
    par = []
    for t in gs_karar_gunleri(P["tarih"]):
        par.append(gs_ozellik(P, t, E, B, B, nt, sic, cik_h))
        if t.month == 12:
            log.info("özellik %d bitti", t.year)
    H = pd.concat(par, ignore_index=True)
    say = []
    m = gs_suz(H, say)
    D = gs_es(gs_sonra(P, V, H[m]))
    K = gs_sec40(D)
    K.drop(columns=["r", "j"]).to_csv(GS_ANAHTAR, index=False)
    pickle.dump({"H": H, "gecen": m, "D": D, "E": E, "B": B}, open(GS_ADAY, "wb"))
    yil = lambda x: {int(k): int(v) for k, v in x.t.dt.year.value_counts().sort_index().items()}
    O = D[D.sinif != "VERI_YOK"]
    oz = {"evren_satir": len(H), "evren_yil": yil(H), "eleme": say, "aday": len(D), "aday_yil": yil(D),
          "aday_sirket": int(D.cik.nunique()), "ileri_sicrama_elenen": int((D.ileri_sicrama > GS_SICRAMA).sum()),
          "veri_yok": int((D.sinif == "VERI_YOK").sum()), "n_olculen": len(O),
          "pay": {k: float((O.sinif == k).mean()) for k in ("YUKSELEN", "DUSEN", "HICBIRI")},
          "pay_yil": {int(y): {**{k: round(float((g.sinif == k).mean()), 3) for k in ("YUKSELEN", "DUSEN", "HICBIRI")},
                               "n": len(g)} for y, g in O.groupby(O.t.dt.year)},
          "secilen_uygun": {k: int(((D.sinif == k) & (D.ileri_sicrama <= GS_SICRAMA)).sum()) for k in ("YUKSELEN", "DUSEN")},
          "ortanca": {k: float(O[k].median()) for k in ("r15", "r60", "r120")},
          "bolunme": {"toplam": len(B), "ters": int((B.oran < 1).sum())}, "secilen": len(K)}
    json.dump(oz, open(GS_OZETJ, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(oz, ensure_ascii=False, indent=1))


def gs_kur2():
    A = pickle.load(open(GS_ADAY, "rb"))
    D = A["D"].reset_index(drop=True)
    if not np.array_equal(D.sembol.to_numpy(), A["H"].sembol[A["gecen"]].to_numpy()):
        raise GSHata("aday tablosu sırası bozuk")
    tarih = pd.DatetimeIndex(sorted(set().union(*[d.index for d in gs_fiyat().values()])))
    u = gs_bilanco_uzaklik(D, tarih)
    D["bilanco_uzaklik"] = u
    s1 = set(pd.read_csv(GS_ANAHTAR, usecols=["cik"]).cik)
    yakin = u <= GS_BILANCO_GUN
    say = {"aday": len(D), "bilanco_yakin_elenen": int(yakin.sum()), "bunun_karar_gunu_dosyalanan": int((u == 0).sum()),
           "bilanco_gunu_bilinmeyen_elenen": int(np.isnan(u).sum()),
           "yakin_elenen_sinif_payi": {k: float((D.sinif[yakin] == k).mean()) for k in ("YUKSELEN", "DUSEN", "HICBIRI")}}
    ok = u > GS_BILANCO_GUN
    N = gs_es(D[ok].drop(columns=[c for c in D if c.startswith("es_")]).copy())
    set1 = N.cik.isin(s1)
    K = gs_sec40(N[~set1], GS_TOHUM2)
    an, oz_y, _, _ = gs_yol(2)
    K.drop(columns=["r", "j"]).to_csv(an, index=False)
    pay = lambda x: {**{k: round(float((x.sinif == k).mean()), 4) for k in ("YUKSELEN", "DUSEN", "HICBIRI")}, "n": len(x)}
    M = N[~set1]
    say.update(kalan=len(N), kalan_sirket=int(N.cik.nunique()), set1_sirketi_elenen=int(set1.sum()), secim_havuzu=len(M),
               secim_havuzu_sirket=int(M.cik.nunique()), pay=pay(N), pay_yil={int(y): pay(g) for y, g in N.groupby(N.t.dt.year)},
               elenen_yil={int(y): int(v) for y, v in D.t[yakin].dt.year.value_counts().sort_index().items()},
               ortanca={k: float(N[k].median()) for k in ("r15", "r60", "r120")},
               uygun={k: int(((M.sinif == k) & (M.ileri_sicrama <= GS_SICRAMA)).sum()) for k in ("YUKSELEN", "DUSEN")},
               secilen=len(K), aday_satir=np.nonzero(A["gecen"])[0][np.nonzero(ok)[0][~set1.to_numpy()]].tolist())
    json.dump(say, open(oz_y, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in say.items() if k != "aday_satir"}, ensure_ascii=False, indent=1))


def gs_seri(V, s, t):
    """Grafik serileri; yalnız t ve öncesi. (günlük, haftalık) + ortalamalar + Bollinger."""
    d = V[s]; d = d[(d.index <= t) & (d.Volume > 0) & d.Close.notna() & d.Open.notna()]
    w = d.resample("W-FRI").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
    out = []
    for x, a, b, n in ((d, 50, 200, GS_GUN), (w, 10, 40, GS_HAFTA)):
        x = x.copy()
        x["m1"], x["m2"] = x.Close.rolling(a).mean(), x.Close.rolling(b).mean()
        o, sd = x.Close.rolling(20).mean(), x.Close.rolling(20).std(ddof=0)
        x["bo"], x["bu"], x["ba"] = o, o + 2 * sd, o - 2 * sd
        x = x.iloc[-n:]
        k = 100 / x.Close.iloc[0]
        f = [c for c in x.columns if c != "Volume"]
        x[f] = x[f] * k
        out.append(x)
    return out


def gs_test(n=1):
    A = pickle.load(open(GS_ADAY, "rb"))
    H, m, E, B = A["H"], A["gecen"], A["E"], A["B"]
    rng = np.random.default_rng(GS_TOHUM + n)
    havuz = np.nonzero(m)[0] if n == 1 else np.array(json.load(open(gs_yol(n)[1]))["aday_satir"])
    sec = np.r_[rng.choice(havuz, 10, replace=False), rng.choice(np.nonzero(~m & (H.t.dt.year >= 2020))[0], 10, replace=False)]
    V = gs_fiyat()
    _, _, nt, sic, cik_h = pickle.load(open(GS_SECP, "rb"))
    fark_satir = fark_tam = fark_grafik = satir_tam = 0
    ayr = {}
    for i in sec:
        t = H.t.iloc[i]
        Vk = {s: d[d.index <= t].copy() for s, d in V.items() if (d.index <= t).any()}
        nk = {c: a[a < np.datetime64(t)] for c, a in nt.items()}
        Y = gs_ozellik(gs_panel(Vk), t, E[E.bilinme < t].copy(), B[B.bilinme < t].copy(), B, nk, sic, cik_h)
        X = H[H.t == t].reset_index(drop=True)
        if list(X.sembol) != list(Y.sembol):
            raise GSHata("kesik panelde sembol listesi farklı")
        kol = [c for c in X.columns if c not in ("j",)]
        f = np.zeros(len(X), bool)
        for c in kol:
            if pd.api.types.is_numeric_dtype(X[c]) and X[c].dtype != bool:
                e = ~np.isclose(X[c].astype(float), Y[c].astype(float), rtol=1e-9, atol=1e-9, equal_nan=True)
            else:
                e = ~((X[c] == Y[c]) | (X[c].isna() & Y[c].isna())).to_numpy(bool)
            if e.any():
                ayr[c] = ayr.get(c, 0) + int(e.sum())
            f |= e
        f |= gs_suz(X) != gs_suz(Y)
        s = H.sembol.iloc[i]
        fark_satir += int(f[(X.sembol == s).to_numpy()].any()); fark_tam += int(f.sum()); satir_tam += len(X)
        for a, b in zip(gs_seri(V, s, t), gs_seri(Vk, s, t)):
            fark_grafik += int(not np.allclose(a.to_numpy(), b.to_numpy(), equal_nan=True) or a.index.max() > t + pd.Timedelta(days=6))
    oz = {"satir": len(sec), "satir_fark": fark_satir, "ayni_gun_butun_satir": satir_tam, "butun_satir_fark": fark_tam,
          "grafik_fark": fark_grafik, "sutun_fark": ayr}
    json.dump(oz, open(gs_yol(n)[2], "w"), ensure_ascii=False, indent=1)
    print(json.dumps(oz, ensure_ascii=False))
    if fark_satir or fark_tam or fark_grafik:
        raise GSHata("kesme testi KALDI")


def gs_mum(ax, av, x, a1, a2):
    from matplotlib.collections import LineCollection, PolyCollection
    n = np.arange(len(x)); o, h, l, c = (x[k].to_numpy() for k in ("Open", "High", "Low", "Close"))
    ye = c >= o; renk = np.where(ye, "#1a9850", "#d73027")
    ax.fill_between(n, x.ba, x.bu, color="#9e9e9e", alpha=0.16, lw=0)
    for k in ("bu", "ba"):
        ax.plot(n, x[k], color="#8a8a8a", lw=0.8)
    ax.plot(n, x.bo, color="#8a8a8a", lw=0.6, ls="--")
    ax.plot(n, x.m1, color="#1f5fbf", lw=1.1, label=a1); ax.plot(n, x.m2, color="#e08a00", lw=1.3, label=a2)
    ax.add_collection(LineCollection([((i, l[i]), (i, h[i])) for i in n], colors=renk, linewidths=0.7, zorder=3))
    e = max((h.max() - l.min()) * 0.0015, 1e-6)
    ax.add_collection(PolyCollection([((i - .36, min(o[i], c[i])), (i + .36, min(o[i], c[i])), (i + .36, max(o[i], c[i], o[i] + e)),
                                       (i - .36, max(o[i], c[i], o[i] + e))) for i in n], facecolors=renk, edgecolors=renk, linewidths=0.2, zorder=4))
    p = (h.max() - l.min()) * 0.05
    ax.set_ylim(l.min() - p, h.max() + p); ax.set_xlim(-1.5, len(x) + 1.5)
    ax.yaxis.tick_right(); ax.tick_params(axis="y", labelsize=8); ax.set_xticks([]); ax.grid(axis="y", color="#e6e6e6", lw=0.5)
    ax.set_axisbelow(True)
    for q in (ax, av):
        if q is not None:
            for k in ("top", "left"):
                q.spines[k].set_visible(False)
    if av is None:
        return
    av.bar(n, x.Volume.to_numpy() / x.Volume.max(), color=renk, width=0.72, alpha=0.75)
    av.set_xlim(-1.5, len(x) + 1.5); av.set_xticks([]); av.set_yticks([]); av.set_ylabel("hacim", fontsize=7)


def gs_pdf(n=1, cikti=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Rectangle
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    K = pd.read_csv(gs_yol(n)[0], parse_dates=["t"], keep_default_na=False, na_values=[""])
    V = gs_fiyat()
    boy = (13.0, 9.2)
    pdf_yol = cikti or gs_yol(n)[3]
    with PdfPages(pdf_yol, metadata={"Title": f"Grafik sınavı - Set {n}", "CreationDate": None}) as pdf:
        fg = plt.figure(figsize=boy)
        fg.text(0.08, 0.90, f"GRAFİK SINAVI — SET {n}", fontsize=24, weight="bold")
        fg.text(0.08, 0.865, "40 Amerikan hissesi, adsız ve tarihsiz", fontsize=14, color="#444")
        par = ["Soru: Temeli iyi ve sektör rüzgârı olumlu hisselerde, grafiğe bakıp sonrasını ayırabiliyor musun?",
               "Nasıl işaretlenir: Her sayfada sağ üstteki iki kutudan birini işaretle. "
               "✓ = yükselir / girerim.   ✗ = düşer / girmem.",
               "Grafikler tam karar gününde kesildi; sonrası gösterilmiyor. Hisselerin yarısı sonraki 60 işlem gününde önce "
               "+%20'yi, yarısı önce -%20'yi gördü; sayfalar karışık sırada.",
               "Bir hisseyi tanırsan o sayfayı işaretleme, kenarına 'tanıdım' yaz. Emin olmadığını boş bırakabilirsin.",
               "Üstteki grafik GÜNLÜK (son 250 mum) ve hacmi, alttaki HAFTALIK (son 260 hafta, yaklaşık 5 yıl; hissenin geçmişi "
               "daha kısaysa olduğu kadar). Gri bant Bollinger (20, 2); mavi ve "
               "turuncu çizgiler günlükte 50 ve 200 günlük, haftalıkta 10 ve 40 haftalık ortalama. Fiyat ilk mum = 100 olacak "
               "biçimde ölçeklendi.",
               "'Temel iyi' burada şu demek: son bilançoda işletmenin kasasına giren nakit artıda ve geçen yılın aynı dönemine "
               "göre en az %10 fazla (eldeki veride satış ve faaliyet kârı yoktu). 'Rüzgâr olumlu': sektörü son 120 günde "
               "sektörlerin en iyi üçte birinde. Haber metni okunmadı.",
               "Yalnız bugün hâlâ işlem gören hisseler var. Yarı yarıya seçim gerçek hayattaki oran değildir. Bu bir sınavdır; "
               "öneri değildir."]
        if n == 2:
            par[1] = "Nasıl işaretlenir: Her sayfada sağ üstteki iki kutudan birini işaretle. ✓ yükselir, ✗ düşer; emin olmadığını boş bırak."
            par[2] += " Bilançosuna 10 işlem gününden az kalmış hisseler bu sette yok."
            par[3] = "Bir hisseyi tanırsan o sayfayı işaretleme, kenarına 'tanıdım' yaz. İlk setteki şirketler bu sette yok."
        y = 0.79
        for p in par:
            s = textwrap.wrap(p, 118)
            fg.text(0.08, y, "\n".join(s), fontsize=13, va="top", linespacing=1.45)
            y -= 0.029 * len(s) + 0.027
        pdf.savefig(fg); plt.close(fg)
        for k in K.itertuples():
            g, w = gs_seri(V, k.sembol, k.t)
            if len(g) != GS_GUN or len(w) < 104:
                raise GSHata("sayfa penceresi eksik")
            fg = plt.figure(figsize=boy)
            fg.text(0.03, 0.965, f"Sayfa {k.sayfa} — temel iyi, rüzgâr olumlu", fontsize=15, weight="bold", va="center")
            for xx, ya in ((0.60, "✓ yükselir / girerim"), (0.80, "✗ düşer / girmem")):
                fg.add_artist(Rectangle((xx, 0.948), 0.024, 0.034, fill=False, ec="black", lw=1.5, transform=fg.transFigure))
                fg.text(xx + 0.031, 0.965, ya, fontsize=13, va="center")
            for x, u, h, ad, a1, a2 in ((g, 0.905, 0.385, f"GÜNLÜK — son {len(g)} mum", "50 günlük ort.", "200 günlük ort."),
                                        (w, 0.395, 0.375, f"HAFTALIK — son {len(w)} hafta", "10 haftalık ort.", "40 haftalık ort.")):
                ax = fg.add_axes([0.02, u - h, 0.93, h])
                av = fg.add_axes([0.02, u - h - 0.075, 0.93, 0.068]) if x is g else None
                gs_mum(ax, av, x, a1, a2)
                fg.text(0.03, u + 0.012, ad, fontsize=11, weight="bold", va="center")
                ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.995), ncol=2, fontsize=9, frameon=False, borderaxespad=0.1)
            pdf.savefig(fg); plt.close(fg)
    log.info("PDF %s, %.2f MB, %d sayfa", pdf_yol, os.path.getsize(pdf_yol) / 1e6, len(K) + 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("komut", choices=["kur", "test", "pdf"])
    ap.add_argument("--set", type=int, choices=[1, 2], default=1); ap.add_argument("--cikti", help="pdf için başka yol")
    a_ = ap.parse_args()
    try:
        {"kur": gs_kur if a_.set == 1 else gs_kur2, "test": lambda: gs_test(a_.set),
         "pdf": lambda: gs_pdf(a_.set, a_.cikti)}[a_.komut]()
    except GSHata as e:
        log.error("DURDU: %s", e); sys.exit(2)
    except Exception:
        log.exception("beklenmeyen hata"); sys.exit(1)
