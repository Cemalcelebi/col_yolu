#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 1b — KAÇINMA İŞARETLERİ BAĞIMSIZ DENETİMİ (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK_KACINMA_ON_KAYIT_2026-12-08.md (+ IZ_ARA_IS_TANIMI_2026-12-07.md).
Bağımsızlık: ölçüm ajanının raporu / kodu okunmadı; ortak cetvel modülü çağrılmaz.
Bütün tanımlar ön kayıttan yeniden yazıldı. Ölçüm ajanının json'u yalnız `karsilastir`
komutunda, EN SON açılır.

Komutlar:
  hazirla     panel matrisleri + ileri test uzatması (IA_SCR/kacinma_denetim/)
  isaret      TB / TB2 / GB / KS işaretleri, karar günü yeniden hesabı
  dogrula     25 işaretli hisse-ay ham kaynaktan (eylem_ham csv, sec_ham json)
  kos         D1-D3 birincil + çürütme + olasılık + doz + yaygınlık + PL1 (50)
  ileri       ileri test (olay E2 / S2 + durum D1-D3)
  adlar       Cemal'in adları tablosu (2026-12-04)
  karsilastir ölçüm ajanının json'u ile sayı sayı (EN SON)
  hepsi       sırayla hepsi (karsilastir hariç)

Önek kd_; çakışma kapısı: yüklenirken bellekte aynı önekli ad varsa durur.
"""
import sys

# ---------------- çakışma kapısı ----------------
_KD_ONEK = "kd_"
_kd_mevcut = [k for k in list(globals().keys()) if k.startswith(_KD_ONEK)]
if _kd_mevcut and not globals().get("_KD_YENIDEN", False):
    raise RuntimeError("ÇAKIŞMA KAPISI: bellekte '%s' önekli adlar var: %s" % (_KD_ONEK, _kd_mevcut[:5]))

import os, json, gzip, glob, pickle, time, logging, math
import numpy as np
import pandas as pd

kd_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad"
kd_IA = os.path.join(kd_SCR, "iz_ara")
kd_PANEL = os.path.join(kd_SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
kd_VERI = os.path.join(kd_IA, "veri")
kd_ILERI_HAM = os.path.join(kd_IA, "kacinma", "ileri", "ham")
kd_OUT = os.path.join(kd_IA, "kacinma_denetim")
kd_REPO = os.path.dirname(os.path.abspath(__file__))
kd_JSON_OUT = os.path.join(kd_REPO, "iz_ara_kacinma_denetim.json")
kd_AJAN_JSON = os.path.join(kd_REPO, "iz_ara_kacinma_sonuc.json")
os.makedirs(kd_OUT, exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(sys.stdout),
                              logging.FileHandler(os.path.join(kd_OUT, "denetim.log"))])
kd_log = logging.getLogger("kd")

kd_TOHUM = 20261208
kd_DV_L = 200_000.0
kd_DV_B = 5_000_000.0
kd_NBAR = 120
kd_H = 60
kd_H250 = 250
kd_ESMIN = 15
kd_KNN = 20
kd_BOOT = 2000
kd_PL_TEKRAR = 50
kd_HARIC = {"ARI"}  # eylem verisi uyumsuz (veri raporu): evrenden çıkarılır
kd_KESIK = pd.Timestamp("2026-08-31")
kd_ILERI_SON = pd.Timestamp("2026-12-04")
kd_NT = ("NT 10-K", "NT 10-Q")


# =====================================================================
# yardımcılar
# =====================================================================
def kd_json_yaz(yol, obj):
    def _c(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (pd.Timestamp,)):
            return str(o.date())
        if isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(type(o))
    with open(yol, "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=_c)


def kd_json_oku(yol):
    with open(yol) as f:
        return json.load(f)


def kd_kume_boot(v, kume, B=kd_BOOT, tohum=kd_TOHUM, w=None):
    """Kümeli bootstrap (kümeler yerine koyarak çekilir). Ortalama, %95 yüzdelik aralık, iki yanlı p."""
    v = np.asarray(v, float)
    ok = np.isfinite(v)
    v = v[ok]
    kume = np.asarray(kume)[ok]
    n = len(v)
    if n == 0:
        return dict(n=0, ort=None, alt=None, ust=None, p=None, G=0)
    kod, ters = np.unique(kume, return_inverse=True)
    G = len(kod)
    S = np.bincount(ters, weights=v, minlength=G)
    N = np.bincount(ters, minlength=G).astype(float)
    rng = np.random.default_rng(tohum)
    st = np.empty(B)
    parca = max(1, int(2e7 // max(G, 1)))
    i = 0
    while i < B:
        b = min(parca, B - i)
        idx = rng.integers(0, G, size=(b, G))
        st[i:i + b] = S[idx].sum(1) / N[idx].sum(1)
        i += b
    ort = v.mean()
    alt, ust = np.percentile(st, [2.5, 97.5])
    p = 2 * min((st <= 0).mean(), (st >= 0).mean())
    return dict(n=int(n), ort=float(ort), alt=float(alt), ust=float(ust), p=float(min(1.0, p)), G=int(G))


def kd_kume_oran_boot(a, b, kume, B=kd_BOOT, tohum=kd_TOHUM):
    """ort(a) / ort(b), kümeli bootstrap aralığı."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b, kume = a[ok], b[ok], np.asarray(kume)[ok]
    if len(a) == 0 or b.mean() == 0:
        return dict(n=int(len(a)), kat=None, alt=None, ust=None)
    kod, ters = np.unique(kume, return_inverse=True)
    G = len(kod)
    SA = np.bincount(ters, weights=a, minlength=G)
    SB = np.bincount(ters, weights=b, minlength=G)
    rng = np.random.default_rng(tohum)
    idx = rng.integers(0, G, size=(B, G))
    with np.errstate(divide="ignore", invalid="ignore"):
        st = SA[idx].sum(1) / SB[idx].sum(1)
    st = st[np.isfinite(st)]
    return dict(n=int(len(a)), olay=float(a.mean()), es=float(b.mean()), kat=float(a.mean() / b.mean()),
                alt=float(np.percentile(st, 2.5)), ust=float(np.percentile(st, 97.5)))


def kd_kume_se_ci(v, kume):
    """Plasebo tekrarları için hızlı küme-dayanıklı aralık (normal yaklaşım)."""
    v = np.asarray(v, float); ok = np.isfinite(v); v = v[ok]; kume = np.asarray(kume)[ok]
    n = len(v)
    m = v.mean()
    kod, ters = np.unique(kume, return_inverse=True)
    G = len(kod)
    S = np.bincount(ters, weights=v - m, minlength=G)
    se = math.sqrt((S ** 2).sum()) / n * math.sqrt(G / max(G - 1, 1))
    return m, m - 1.96 * se, m + 1.96 * se


# =====================================================================
# 1. HAZIRLA: matrisler
# =====================================================================
def kd_panel_oku():
    with open(kd_PANEL, "rb") as f:
        d = pickle.load(f)
    return d["veri"]


def kd_ileri_oku():
    v = {}
    for f in sorted(glob.glob(os.path.join(kd_ILERI_HAM, "*.pkl"))):
        with open(f, "rb") as fh:
            d = pickle.load(fh)
        for k, df in d.items():
            if df is not None and len(df):
                df = df.copy()
                df.index = pd.to_datetime(df.index).tz_localize(None) if getattr(df.index, "tz", None) else pd.to_datetime(df.index)
                v[k] = df
    return v


def kd_matris(veri, semboller, alanlar=("Open", "High", "Low", "Close", "Adj Close", "Volume")):
    out = {}
    for a in alanlar:
        out[a] = pd.DataFrame({s: veri[s][a] for s in semboller if s in veri}).reindex(columns=semboller)
    idx = out[alanlar[0]].index
    for a in alanlar:
        out[a] = out[a].reindex(idx).sort_index()
    return out


def kd_takvim(M):
    gecerli = (M["Volume"] > 0) & (M["High"] > M["Low"])
    say = gecerli.sum(1)
    return say[say >= 500].index


def kd_hazirla():
    t0 = time.time()
    veri = kd_panel_oku()
    sem = sorted(veri.keys())
    kd_log.info("panel: %d sembol", len(sem))
    M = kd_matris(veri, sem)
    takvim = kd_takvim(M)
    for a in M:
        M[a] = M[a].reindex(takvim)
    kd_log.info("takvim %d gün %s .. %s", len(takvim), takvim[0].date(), takvim[-1].date())
    np.savez_compressed(os.path.join(kd_OUT, "panel.npz"),
                        **{a.replace(" ", "_"): M[a].values.astype(np.float64) for a in M},
                        tarih=np.array(takvim.values.astype("datetime64[D]")), sem=np.array(sem))

    # ---- ileri test uzatması ----
    ileri = kd_ileri_oku()
    kd_log.info("ileri ham: %d sembol", len(ileri))
    Mi = kd_matris(ileri, sem, ("Open", "High", "Low", "Close", "Adj Close", "Volume", "Stock Splits"))
    # örtüşme denetimi (2026-06-01 .. 2026-08-31): panel / ileri oranı
    ort = Mi["Close"].index[(Mi["Close"].index >= "2026-06-01") & (Mi["Close"].index <= "2026-08-31")]
    ortak = ort.intersection(M["Close"].index)
    oranC = (M["Close"].loc[ortak] / Mi["Close"].loc[ortak])
    oranA = (M["Adj Close"].loc[ortak] / Mi["Adj Close"].loc[ortak])
    medC = oranC.median()
    medA = oranA.median()
    sapC = (oranC.sub(medC, axis=1)).abs().max()
    ortusme = dict(gun=int(len(ortak)),
                   C_oran_medyan_1den_sapan_1pct=int(((medC - 1).abs() > 0.01).sum()),
                   A_oran_medyan_1den_sapan_1pct=int(((medA - 1).abs() > 0.01).sum()),
                   C_oran_ic_tutarsiz_1pct=int((sapC > 0.01).sum()),
                   sembol_ortak=int(medC.notna().sum()))
    kd_log.info("örtüşme: %s", ortusme)
    # ekleme: panel 2026-08-31'e kadar; sonrası ileri veri, son örtüşme günündeki orana göre ölçeklenir
    son = ortak.max()
    kC = (M["Close"].loc[son] / Mi["Close"].loc[son])
    kA = (M["Adj Close"].loc[son] / Mi["Adj Close"].loc[son])
    kC = kC.where(np.isfinite(kC), medC)
    kA = kA.where(np.isfinite(kA), medA)
    sonra = Mi["Close"].index[Mi["Close"].index > kd_KESIK]
    E = {}
    for a in ("Open", "High", "Low", "Close", "Adj Close", "Volume"):
        ek = Mi[a].loc[sonra].copy()
        if a in ("Open", "High", "Low", "Close"):
            ek = ek * kC
        elif a == "Adj Close":
            ek = ek * kA
        E[a] = pd.concat([M[a], ek])
    takvimE = kd_takvim(E)
    for a in E:
        E[a] = E[a].reindex(takvimE)
    kd_log.info("uzatılmış takvim %d gün .. %s", len(takvimE), takvimE[-1].date())
    np.savez_compressed(os.path.join(kd_OUT, "uzatma.npz"),
                        **{a.replace(" ", "_"): E[a].values.astype(np.float64) for a in E},
                        tarih=np.array(takvimE.values.astype("datetime64[D]")), sem=np.array(sem))
    # ileri bölünmeler
    sp = Mi["Stock Splits"]
    rows = []
    for s in sp.columns:
        x = sp[s].dropna()
        x = x[x != 0]
        for d, r in x.items():
            rows.append((s, pd.Timestamp(d), float(r)))
    ilb = pd.DataFrame(rows, columns=["sembol", "tarih", "oran"])
    ilb.to_csv(os.path.join(kd_OUT, "ileri_bolunme.csv"), index=False)
    kd_json_yaz(os.path.join(kd_OUT, "hazirla.json"), dict(ortusme=ortusme, takvim=len(takvim),
                takvimE=len(takvimE), ileri_sembol=len(ileri), ileri_bolunme=len(ilb),
                ileri_ters=int((ilb.oran < 1).sum()), sure=time.time() - t0))
    kd_log.info("hazirla bitti %.0f sn", time.time() - t0)


def kd_yukle(ad="panel"):
    z = np.load(os.path.join(kd_OUT, ad + ".npz"), allow_pickle=False)
    tarih = pd.DatetimeIndex(z["tarih"].astype("datetime64[ns]"))
    sem = list(z["sem"])
    M = {k: z[k] for k in ("Open", "High", "Low", "Close", "Adj_Close", "Volume")}
    return M, tarih, sem


# =====================================================================
# 2. ÖZELLİKLER (yalnız t'ye kadarki veri)
# =====================================================================
def kd_ozellik(M, tarih, sem, bolunme):
    O, H, L, C, AC, V = (M[k] for k in ("Open", "High", "Low", "Close", "Adj_Close", "Volume"))
    T, N = C.shape
    var = np.isfinite(C) & np.isfinite(AC)
    gecerli = (V > 0) & (H > L) & var
    with np.errstate(divide="ignore", invalid="ignore"):
        AO = O * (AC / C)
    DV = np.where(var & np.isfinite(V), C * V, np.nan)
    DV20 = pd.DataFrame(DV).rolling(20, min_periods=10).median().values
    nbar = np.cumsum(gecerli, axis=0)
    ACf = pd.DataFrame(AC).ffill().values
    with np.errstate(divide="ignore", invalid="ignore"):
        ret = np.where(var, AC, np.nan)
        ret = pd.DataFrame(ret).ffill().pct_change(fill_method=None).values
        ret = np.where(var, ret, np.nan)
    OYN = pd.DataFrame(ret).rolling(60, min_periods=40).std().values
    with np.errstate(divide="ignore", invalid="ignore"):
        MOM = ACf / np.vstack([np.full((60, N), np.nan), ACf[:-60]]) - 1
    # zamanında (PIT) kapanış: Yahoo Close bölünme düzeltmeli -> t'den SONRAKİ bölünmelerin oranları çarpılır
    sidx = {s: i for i, s in enumerate(sem)}
    carp = np.ones((T, N))
    for s, g in bolunme.groupby("sembol"):
        if s not in sidx:
            continue
        j = sidx[s]
        for d, r in zip(g.tarih, g.oran):
            if r <= 0 or not np.isfinite(r):
                continue
            k = np.searchsorted(tarih.values, np.datetime64(d), side="left")  # bölünme günü ve sonrası etkilenmez
            carp[:k, j] *= r
    PIT = C * carp
    return dict(gecerli=gecerli, AO=AO, AC=AC, ACf=ACf, DV20=DV20, nbar=nbar, OYN=OYN, MOM=MOM,
                PIT=PIT, Cadj=C, var=var)


# =====================================================================
# 3. İŞARETLER
# =====================================================================
def kd_karar_gunu(kabul_ny, takvim):
    """kabul NY saati < 16:00 ve işlem günü ise o gün; değilse sonraki ilk işlem günü."""
    tv = takvim.values.astype("datetime64[D]")
    k = pd.to_datetime(kabul_ny)
    gun = k.dt.tz_localize(None).dt.normalize().values.astype("datetime64[D]") if k.dt.tz is not None else k.dt.normalize().values.astype("datetime64[D]")
    saat = (k.dt.hour * 60 + k.dt.minute + k.dt.second / 60.0).values
    out = np.full(len(k), np.datetime64("NaT"), dtype="datetime64[D]")
    i = np.searchsorted(tv, gun, side="left")
    ayni = (i < len(tv)) & (np.where(i < len(tv), tv[np.minimum(i, len(tv) - 1)], np.datetime64("NaT")) == gun) & (saat < 16 * 60)
    j = np.where(ayni, i, np.searchsorted(tv, gun, side="right"))
    ok = (j < len(tv)) & ~pd.isna(gun)
    out[ok] = tv[j[ok]]
    # takvimin bittiği yer: son günden sonrası NaT
    return pd.to_datetime(out)


def kd_sec_oku():
    s = pd.read_parquet(os.path.join(kd_VERI, "sec_bildirim.parquet"))
    return s


def kd_bolunme_oku(ileri=False):
    e = pd.read_parquet(os.path.join(kd_VERI, "eylem.parquet"))
    b = e[e.bolunme_orani != 0][["sembol", "tarih", "bolunme_orani"]].rename(columns={"bolunme_orani": "oran"})
    b = b[~b.sembol.isin(kd_HARIC)]
    if ileri:
        ib = pd.read_csv(os.path.join(kd_OUT, "ileri_bolunme.csv"), parse_dates=["tarih"])
        ib = ib[(ib.tarih > kd_KESIK)]
        b = pd.concat([b, ib[~ib.sembol.isin(kd_HARIC)]], ignore_index=True)
    b["tarih"] = pd.to_datetime(b.tarih).dt.normalize()
    return b.drop_duplicates(["sembol", "tarih"]).sort_values(["sembol", "tarih"]).reset_index(drop=True)


def kd_bolunme_tum():
    """PIT düzeltmesi için bütün bölünmeler (panel indirildiği güne kadar: eylem + ileri ham)."""
    e = pd.read_parquet(os.path.join(kd_VERI, "eylem.parquet"))
    b = e[e.bolunme_orani != 0][["sembol", "tarih", "bolunme_orani"]].rename(columns={"bolunme_orani": "oran"})
    ib = pd.read_csv(os.path.join(kd_OUT, "ileri_bolunme.csv"), parse_dates=["tarih"])
    ib = ib[ib.tarih > kd_KESIK]
    b = pd.concat([b, ib], ignore_index=True)
    b["tarih"] = pd.to_datetime(b.tarih).dt.normalize()
    return b.drop_duplicates(["sembol", "tarih"])


def kd_olay_indeks(df, tarih_sutun, tarih, sem):
    """olay tarihini takvim indeksine: o gün ya da sonraki ilk işlem günü."""
    sidx = {s: i for i, s in enumerate(sem)}
    tv = tarih.values.astype("datetime64[ns]")
    d = pd.to_datetime(df[tarih_sutun]).values.astype("datetime64[ns]")
    k = np.searchsorted(tv, d, side="left")
    j = df.sembol.map(sidx)
    ok = j.notna().values & (k < len(tv)) & ~pd.isna(df[tarih_sutun]).values
    return j.values[ok].astype(int), k[ok], ok


def kd_sayac(j_arr, k_arr, N, karar_idx, pencere):
    """karar günleri x sembol: [ti-pencere+1, ti] aralığındaki olay sayısı ve son olay indeksi."""
    say = np.zeros((len(karar_idx), N), dtype=np.int32)
    son = np.full((len(karar_idx), N), -1, dtype=np.int64)
    ilk = np.full((len(karar_idx), N), -1, dtype=np.int64)
    if len(j_arr) == 0:
        return say, son, ilk
    o = np.lexsort((k_arr, j_arr))
    j_arr = j_arr[o]; k_arr = k_arr[o]
    for a, ti in enumerate(karar_idx):
        m = (k_arr <= ti) & (k_arr >= ti - pencere + 1)
        if m.any():
            jj = j_arr[m]; kk = k_arr[m]
            np.add.at(say[a], jj, 1)
            np.maximum.at(son[a], jj, kk)
            tmp = np.full(N, np.iinfo(np.int64).max)
            np.minimum.at(tmp, jj, kk)
            ilk[a] = np.where(tmp == np.iinfo(np.int64).max, -1, tmp)
    return say, son, ilk


def kd_isaretler(tarih, sem, karar_idx, sec, bolunme):
    N = len(sem)
    # ters bölünmeler (geçerlilik günü <= t)
    tb = bolunme[bolunme.oran < 1]
    j, k, _ = kd_olay_indeks(tb, "tarih", tarih, sem)
    TB, TBson, _ = kd_sayac(j, k, N, karar_idx, 500)
    # SEC: karar günü kabul saatinden yeniden hesaplanır (bağımsız)
    s = sec.copy()
    s["kg"] = kd_karar_gunu(s["kabul_ny"], tarih)
    def _form(m):
        x = s[m]
        jj, kk, _ = kd_olay_indeks(x.assign(_d=x.kg), "_d", tarih, sem)
        return jj, kk
    out = dict(TB=TB, TBson=TBson)
    m_nt = s.form.isin(kd_NT)
    out["GB"], out["GBson"], _ = kd_sayac(*_form(m_nt), N, karar_idx, 250)
    it = s["items"].fillna("")
    m8 = s.form.isin(["8-K", "8-K/A"])
    out["GZ"], out["GZson"], _ = kd_sayac(*_form(m8 & it.str.contains(r"(?:^|,)4\.02(?:,|$)")), N, karar_idx, 250)
    out["KU"], out["KUson"], _ = kd_sayac(*_form(m8 & it.str.contains(r"(?:^|,)3\.01(?:,|$)")), N, karar_idx, 250)
    out["RS"], out["RSson"], _ = kd_sayac(*_form(s.form == "424B5"), N, karar_idx, 250)
    return out, s


def kd_karar_gunleri(tarih, bas="2015-01", son="2026-05"):
    s = pd.Series(np.arange(len(tarih)), index=tarih)
    ay = s.groupby(tarih.to_period("M")).min()
    ay = ay[(ay.index >= pd.Period(bas)) & (ay.index <= pd.Period(son))]
    return ay.values, [str(p) for p in ay.index]


# =====================================================================
# 4. HİSSE-AY TABLOSU (DURUM testi)
# =====================================================================
def kd_tablo(F, tarih, sem, karar_idx, ay_adi, isa, dv_esik=kd_DV_L, x3=True, H=kd_H, olasilik=True):
    T, N = F["AC"].shape
    kayit = []
    son_i = T - 1
    for a, ti in enumerate(karar_idx):
        e = ti + 1
        x = e + H - 1
        if x > son_i:
            continue
        U = (F["DV20"][ti] >= dv_esik) & (F["nbar"][ti] >= kd_NBAR) & np.isfinite(F["OYN"][ti]) & np.isfinite(F["MOM"][ti])
        U &= np.array([s not in kd_HARIC for s in sem])
        ju = np.where(U)[0]
        if len(ju) == 0:
            continue
        oyn = F["OYN"][ti, ju]; mom = F["MOM"][ti, ju]; dv = F["DV20"][ti, ju]; pit = F["PIT"][ti, ju]
        def _kova(v, k):
            r = pd.Series(v).rank(method="first").values / len(v)
            return np.minimum((r * k - 1e-12).astype(int), k - 1)
        qO = _kova(oyn, 5); qM = _kova(mom, 3); qL = _kova(dv, 2)
        def _yp(v):
            return pd.Series(v).rank(pct=True).values
        pO, pM, pD = _yp(oyn), _yp(mom), _yp(dv)
        pP = _yp(np.where(np.isfinite(pit), pit, np.nan))
        pPadj = _yp(F["Cadj"][ti, ju])
        gir_ok = F["gecerli"][e, ju] & np.isfinite(F["AO"][e, ju]) & (F["AO"][e, ju] > 0)
        giris = F["AO"][e, ju]
        acw = F["ACf"][e:x + 1, ju]
        r = acw[-1] / giris - 1
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.vstack([acw[0:1] / giris, acw[1:] / acw[:-1]])
        x3b = np.nanmax(np.where(np.isfinite(g), g, 0), axis=0) > 3
        rec = dict(ai=np.full(len(ju), a), ti=np.full(len(ju), ti), j=ju, qO=qO, qM=qM, qL=qL,
                   pO=pO, pM=pM, pD=pD, pP=pP, pPadj=pPadj, gir_ok=gir_ok, r=r, x3=x3b, dv20=dv,
                   TB=isa["TB"][a, ju], GB=isa["GB"][a, ju], TBson=isa["TBson"][a, ju],
                   GZ=isa["GZ"][a, ju], RS=isa["RS"][a, ju], KU=isa["KU"][a, ju])
        if olasilik:
            x2 = e + kd_H250 - 1
            if x2 <= son_i:
                w = F["ACf"][e:x2 + 1, ju]
                rec["dbl"] = (np.nanmax(w, 0) >= 2 * giris).astype(float)
                rec["half"] = (np.nanmin(w, 0) <= 0.5 * giris).astype(float)
                rec["dbl250"] = (w[-1] >= 2 * giris).astype(float)
                rec["half250"] = (w[-1] <= 0.5 * giris).astype(float)
                rec["r250"] = w[-1] / giris - 1
            else:
                for c in ("dbl", "half", "dbl250", "half250", "r250"):
                    rec[c] = np.full(len(ju), np.nan)
        kayit.append(pd.DataFrame(rec))
    D = pd.concat(kayit, ignore_index=True)
    D["KS"] = ((D.TB > 0) | (D.GB > 0)).astype(int)
    D["ay"] = [ay_adi[i] for i in D.ai]
    D["yil"] = D.ay.str[:4].astype(int)
    D["hs"] = [sem[j] for j in D.j]
    giris_tarih = tarih[D.ti.values + 1]
    yil = giris_tarih.year
    D["hucre"] = np.where(yil <= 2017, "2015-17", np.where(yil <= 2022, "2018-22", "2023-26"))
    D["x3_kural"] = x3
    return D


def kd_kontroller(D, x3=True, vals=("r",), knn_fiyat="pP", tum_satir=True):
    """Her satır için Kontrol 1 (kova eşi; KS=0) ve Kontrol 2 (en yakın 20; KS=0) ortalamaları.
    KS=0 satırlarda kontrol kümesinden satırın kendisi çıkarılır (plasebo için)."""
    D = D.copy()
    gecer = D.gir_ok.values & np.isfinite(D.r.values)
    if x3:
        gecer &= ~D.x3.values
    D["gecer"] = gecer
    for v in vals:
        D["k1_" + v] = np.nan
        D["k2_" + v] = np.nan
    D["k1_n"] = 0; D["k1_dus"] = -1; D["k2_n"] = 0
    out_idx = []
    for ai, g in D.groupby("ai", sort=True):
        ix = g.index.values
        kont = g.gecer.values & (g.KS.values == 0)
        hedef = g.gecer.values  # sonuç gereken satırlar
        # ---- Kontrol 1 ----
        for v in vals:
            pass
        kO, kM, kL = g.qO.values, g.qM.values, g.qL.values
        anah3 = kO * 100 + kM * 10 + kL
        anah2 = kO * 100 + kM * 10
        anah1 = kO * 100
        res = {v: np.full(len(g), np.nan) for v in vals}
        nn = np.zeros(len(g), int); dus = np.full(len(g), -1)
        valsarr = {v: g[v].values.astype(float) for v in vals}
        for seviye, an in enumerate((anah3, anah2, anah1)):
            dfk = pd.DataFrame({"a": an[kont]})
            cnt = dfk.groupby("a").size()
            sums = {v: pd.Series(valsarr[v][kont]).groupby(an[kont]).sum() for v in vals}
            c_all = cnt.reindex(an).fillna(0).values
            ben = kont.astype(int)  # kendisi kontrolse çıkar
            n_eff = c_all - ben
            yap = hedef & (dus < 0) & ((n_eff >= kd_ESMIN) | (seviye == 2))
            yap &= n_eff >= 1
            for v in vals:
                s_all = sums[v].reindex(an).fillna(0).values
                s_eff = s_all - np.where(kont, valsarr[v], 0)
                res[v][yap] = s_eff[yap] / n_eff[yap]
            nn[yap] = n_eff[yap]; dus[yap] = seviye
        for v in vals:
            D.loc[ix, "k1_" + v] = res[v]
        D.loc[ix, "k1_n"] = nn; D.loc[ix, "k1_dus"] = dus
        # ---- Kontrol 2 ----
        X = np.column_stack([g.pO.values, g.pM.values, g.pD.values, g[knn_fiyat].values])
        Xok = np.isfinite(X).all(1)
        kk = np.where(kont & Xok)[0]
        hh = np.where(hedef & Xok)[0]
        if len(kk) > kd_KNN and len(hh):
            Xk = X[kk]
            for b0 in range(0, len(hh), 1500):
                hb = hh[b0:b0 + 1500]
                d2 = ((X[hb][:, None, :] - Xk[None, :, :]) ** 2).sum(-1)
                # kendisini çıkar
                pos = {v_: i_ for i_, v_ in enumerate(kk)}
                for r_i, h in enumerate(hb):
                    if h in pos:
                        d2[r_i, pos[h]] = np.inf
                sec_ = np.argpartition(d2, kd_KNN, axis=1)[:, :kd_KNN]
                for v in vals:
                    vv = valsarr[v][kk]
                    D.loc[ix[hb], "k2_" + v] = np.nanmean(vv[sec_], axis=1)
                D.loc[ix[hb], "k2_n"] = kd_KNN
    for v in vals:
        D["f1_" + v] = D[v] - D["k1_" + v]
        D["f2_" + v] = D[v] - D["k2_" + v]
    return D


# =====================================================================
# 5. TESTLER
# =====================================================================
kd_TESTLER = {"D1": "TB", "D2": "GB", "D3": "KS"}


def kd_isaret_maske(D, kod):
    if kod == "D1":
        return D.TB.values > 0
    if kod == "D2":
        return D.GB.values > 0
    if kod == "D3":
        return D.KS.values > 0
    raise KeyError(kod)


def kd_ozet(Dm, fcol, B=kd_BOOT):
    v = Dm[fcol].values.astype(float)
    ok = np.isfinite(v)
    Dm = Dm[ok]; v = v[ok]
    if len(v) == 0:
        return dict(n=0)
    ay = kd_kume_boot(v, Dm.ay.values, B=B)
    sir = kd_kume_boot(v, Dm.hs.values, B=B, tohum=kd_TOHUM + 1)
    o = np.argsort(v)  # en negatif önce (kaçınma yönü)
    ilk10 = v[o[:10]]
    kalan = v[o[10:]]
    ab = np.argsort(-np.abs(v))
    hucre = {}
    for h, g in Dm.assign(_v=v).groupby("hucre"):
        hb = kd_kume_boot(g._v.values, g.ay.values, B=B)
        hucre[h] = dict(n=hb["n"], ort=hb["ort"], alt=hb["alt"], ust=hb["ust"],
                        ters=bool(hb["n"] >= 30 and hb["alt"] is not None and hb["alt"] > 0))
    return dict(n=int(len(v)), sirket=int(Dm.hs.nunique()), ay_sayisi=int(Dm.ay.nunique()),
                ort=float(v.mean()), medyan=float(np.median(v)),
                ay_alt=ay["alt"], ay_ust=ay["ust"], ay_p=ay["p"],
                sirket_alt=sir["alt"], sirket_ust=sir["ust"], sirket_p=sir["p"],
                ilk10_pay=float(ilk10.sum() / v.sum()) if v.sum() != 0 else None,
                ilk10_haric_ort=float(kalan.mean()) if len(kalan) else None,
                abs10_haric_ort=float(v[ab[10:]].mean()) if len(v) > 10 else None,
                hucreler=hucre, ters_hucre=[h for h, x in hucre.items() if x["ters"]],
                olay_r=float(Dm.r.mean()))


def kd_karar(o1, o2, oB1, oB2, pl):
    if o1.get("n", 0) < 100:
        return "ÖLÇÜLEMEDİ (n < 100)"
    ust_ok = all(x is not None and x < 0 for x in (o1["ay_ust"], o1["sirket_ust"], o2["ay_ust"], o2["sirket_ust"]))
    ters = bool(o1["ters_hucre"] or o2["ters_hucre"])
    ilk10 = (o1["ilk10_haric_ort"] < 0) and (o2["ilk10_haric_ort"] < 0)
    med = (o1["medyan"] < 0) and (o2["medyan"] < 0)
    B_ok = (oB1.get("ort") is not None and oB1["ort"] <= 0) and (oB2.get("ort") is not None and oB2["ort"] <= 0)
    pl_ok = pl.get("temiz", False)
    if ust_ok and not ters and ilk10 and med and B_ok and pl_ok:
        return "ADAY"
    if any(x is not None and x > 0 for x in (o1["ay_alt"], o2["ay_alt"])):
        return "TERS"
    if not pl_ok:
        return "ÖLÇÜLEMEDİ (CETVEL KUSURLU)"
    if (o1["ay_alt"] <= 0 <= o1["ay_ust"]) and o1["ay_alt"] > -0.05 and o2["ay_alt"] > -0.05:
        return "TUTMADI"
    return "ADAY DEĞİL (şartlardan biri tutmadı: " + ",".join(
        k for k, v in dict(ust=ust_ok, ters_yok=not ters, ilk10=ilk10, medyan=med, B=B_ok).items() if not v) + ")"


def kd_plasebo(D, kod, tekrar=kd_PL_TEKRAR, tohum=kd_TOHUM + 7):
    """PL1: her işaretli satır yerine aynı gün KS=0 rastgele satır (kendi kontrolleri kendisi hariç)."""
    rng = np.random.default_rng(tohum)
    m = kd_isaret_maske(D, kod) & D.gecer.values
    Dm = D[m]
    havuz = D[(D.KS.values == 0) & D.gecer.values & np.isfinite(D.f1_r.values) & np.isfinite(D.f2_r.values)]
    hg = {ai: g.index.values for ai, g in havuz.groupby("ai")}
    say = Dm.groupby("ai").size()
    sonuc = {"f1": [], "f2": []}
    for t in range(tekrar):
        sec = []
        for ai, n in say.items():
            p = hg.get(ai)
            if p is None or len(p) == 0:
                continue
            sec.append(rng.choice(p, size=n, replace=len(p) < n))
        sec = np.concatenate(sec)
        P = D.loc[sec]
        for f, col in (("f1", "f1_r"), ("f2", "f2_r")):
            mm, lo, hi = kd_kume_se_ci(P[col].values, P.ay.values)
            sonuc[f].append((mm, lo, hi))
    out = {}
    temiz = True
    for f in ("f1", "f2"):
        a = np.array(sonuc[f])
        pay = float((a[:, 2] < 0).mean())
        yan = float(a[:, 0].mean())
        out[f] = dict(ust_sifir_alti_pay=pay, yanlilik=yan, tekrar=tekrar,
                      temiz=bool(pay <= 0.10 and abs(yan) <= 0.005))
        temiz &= out[f]["temiz"]
    out["temiz"] = bool(temiz)
    return out


def kd_olasilik(D, kod):
    m = kd_isaret_maske(D, kod) & D.gir_ok.values & np.isfinite(D.dbl.values)
    Dm = D[m]
    out = {"n": int(len(Dm))}
    for c in ("half", "dbl", "half250", "dbl250"):
        for k in ("k1", "k2"):
            out[f"{c}_{k}"] = kd_kume_oran_boot(Dm[c].values, Dm[f"{k}_{c}"].values, Dm.ay.values)
    out["r250_medyan_olay"] = float(np.nanmedian(Dm.r250.values))
    out["r250_medyan_k1"] = float(np.nanmedian(Dm.k1_r250.values))
    out["r250_medyan_k2"] = float(np.nanmedian(Dm.k2_r250.values))
    return out


def kd_kos():
    t0 = time.time()
    M, tarih, sem = kd_yukle("panel")
    bol_pit = kd_bolunme_tum()
    F = kd_ozellik(M, tarih, sem, bol_pit)
    karar_idx, ay_adi = kd_karar_gunleri(tarih, "2015-01", "2026-05")
    sec = kd_sec_oku()
    bol = kd_bolunme_oku()
    isa, s = kd_isaretler(tarih, sem, karar_idx, sec, bol)
    kd_log.info("karar günü %d; işaretler kuruldu", len(karar_idx))
    # karar günü karşılaştırması (bağımsız hesap vs parquet)
    kgk = s[["karar_gunu", "kg"]].dropna()
    kg_uyum = dict(karsilastirilan=int(len(kgk)), farkli=int((kgk.karar_gunu.values.astype("datetime64[D]") != kgk.kg.values.astype("datetime64[D]")).sum()))
    kd_log.info("karar günü uyumu: %s", kg_uyum)

    sonuc = {"karar_gunu_uyumu": kg_uyum, "karar_gunleri": len(karar_idx)}
    vals = ("r", "dbl", "half", "dbl250", "half250", "r250")
    tablolar = {}
    for ad, dv, x3, fiyat in (("L", kd_DV_L, True, "pP"), ("L_x3yok", kd_DV_L, False, "pP"),
                              ("B", kd_DV_B, True, "pP"), ("L_fiyatadj", kd_DV_L, True, "pPadj")):
        D = kd_tablo(F, tarih, sem, karar_idx, ay_adi, isa, dv_esik=dv, x3=x3)
        D = kd_kontroller(D, x3=x3, vals=vals, knn_fiyat=fiyat)
        tablolar[ad] = D
        D.drop(columns=[]).to_pickle(os.path.join(kd_OUT, f"tablo_{ad}.pkl"))
        kd_log.info("tablo %s: %d satır (%.0f sn)", ad, len(D), time.time() - t0)

    D = tablolar["L"]
    # sayımlar
    sonuc["sayim"] = dict(
        satir_evren=int(len(D)), giris_gecersiz=int((~D.gir_ok).sum()),
        x3_atilan=int((D.gir_ok & D.x3).sum()),
        x3_atilan_isaretli={k: int((kd_isaret_maske(D, k) & D.gir_ok.values & D.x3.values).sum()) for k in kd_TESTLER},
        isaretli={k: int((kd_isaret_maske(D, k) & D.gecer.values).sum()) for k in kd_TESTLER},
        k1_dus={k: {str(int(a)): int(b) for a, b in D[kd_isaret_maske(D, k) & D.gecer.values].k1_dus.value_counts().items()} for k in kd_TESTLER})

    testler = {}
    for kod in kd_TESTLER:
        m = lambda X: X[kd_isaret_maske(X, kod) & X.gecer.values]
        o1 = kd_ozet(m(D), "f1_r"); o2 = kd_ozet(m(D), "f2_r")
        DB = tablolar["B"]
        oB1 = kd_ozet(m(DB), "f1_r"); oB2 = kd_ozet(m(DB), "f2_r")
        Dx = tablolar["L_x3yok"]
        ox1 = kd_ozet(m(Dx), "f1_r"); ox2 = kd_ozet(m(Dx), "f2_r")
        Da = tablolar["L_fiyatadj"]
        oa2 = kd_ozet(m(Da), "f2_r")
        pl = kd_plasebo(D, kod)
        kd_log.info("%s PL1: %s", kod, pl)
        # çürütme: en kalabalık ay hariç, tek hücre hariç
        Dm = m(D)
        kal = Dm.ay.value_counts().idxmax()
        cur = {"en_kalabalik_ay": kal}
        for f in ("f1_r", "f2_r"):
            x = Dm[Dm.ay != kal]
            cur[f"{f}_kalabalik_ay_haric"] = kd_kume_boot(x[f].values, x.ay.values)
            for h in ("2015-17", "2018-22", "2023-26"):
                x = Dm[Dm.hucre != h]
                cur[f"{f}_{h}_haric"] = kd_kume_boot(x[f].values, x.ay.values)
        es_mutlak = dict(olay_r=float(Dm.r.mean()), k1_r=float(Dm.k1_r.mean()), k2_r=float(Dm.k2_r.mean()),
                         olay_arti_pay=float((Dm.r > 0).mean()))
        karar = kd_karar(o1, o2, oB1, oB2, pl)
        testler[kod] = dict(isaret=kd_TESTLER[kod], fark1=o1, fark2=o2, B_fark1=oB1, B_fark2=oB2,
                            x3_atilmadan_fark1=ox1, x3_atilmadan_fark2=ox2, fiyat_duzeltmeli_knn_fark2=oa2,
                            pl1=pl, curutme=cur, mutlak=es_mutlak, olasilik=kd_olasilik(D, kod),
                            denetci_karari=karar)
        kd_log.info("%s: n=%d f1=%.4f [%.4f;%.4f] f2=%.4f [%.4f;%.4f] karar=%s", kod, o1["n"], o1["ort"], o1["ay_alt"],
                    o1["ay_ust"], o2["ort"], o2["ay_alt"], o2["ay_ust"], karar)
    sonuc["testler"] = testler

    # doz (bilgi)
    Dg = D[D.gecer]
    tbm = Dg[Dg.TB > 0]
    gecen = tbm.ti.values - tbm.TBson.values
    doz = {"TB2": kd_kume_boot(tbm[tbm.TB >= 2].f1_r.values, tbm[tbm.TB >= 2].ay.values),
           "TB1": kd_kume_boot(tbm[tbm.TB == 1].f1_r.values, tbm[tbm.TB == 1].ay.values),
           "TB2_f2": kd_kume_boot(tbm[tbm.TB >= 2].f2_r.values, tbm[tbm.TB >= 2].ay.values),
           "TB1_f2": kd_kume_boot(tbm[tbm.TB == 1].f2_r.values, tbm[tbm.TB == 1].ay.values)}
    for ad, lo, hi in (("0-125", 0, 125), ("126-250", 126, 250), ("251-500", 251, 500)):
        x = tbm[(gecen >= lo) & (gecen <= hi)]
        doz["gecen_" + ad] = kd_kume_boot(x.f1_r.values, x.ay.values)
    sonuc["doz"] = doz

    # PL-ZAMAN (bilgi)
    tbtum = bol[bol.oran < 1]
    jj, kk, _ = kd_olay_indeks(tbtum, "tarih", tarih, sem)
    ilk_k = pd.Series(kk).groupby(jj).min(); son_k = pd.Series(kk).groupby(jj).max()
    Dz = Dg[Dg.j.isin(ilk_k.index)]
    once = Dz[Dz.ti.values <= ilk_k.reindex(Dz.j).values - 120]
    sonra = Dz[Dz.ti.values > son_k.reindex(Dz.j).values + 500]
    sonuc["pl_zaman"] = dict(once_120=kd_kume_boot(once.f1_r.values, once.ay.values),
                             sonra_500=kd_kume_boot(sonra.f1_r.values, sonra.ay.values))

    # yaygınlık
    yay = {}
    Dy = D[D.gir_ok]
    for y, g in Dy.groupby("yil"):
        ust = g[g.qO == 4]
        yay[int(y)] = dict(n=len(g), TB=float((g.TB > 0).mean()), GB=float((g.GB > 0).mean()), KS=float((g.KS > 0).mean()),
                           ust_n=len(ust), ust_TB=float((ust.TB > 0).mean()), ust_GB=float((ust.GB > 0).mean()),
                           ust_KS=float((ust.KS > 0).mean()))
    sonuc["yayginlik"] = yay
    # temiz piyango havuzu (bilgi)
    Dp = D[D.gir_ok & np.isfinite(D.dbl) & (D.qO == 4)]
    pig = {}
    for ad, g in (("KS0", Dp[Dp.KS == 0]), ("KS1", Dp[Dp.KS > 0])):
        pig[ad] = dict(n=len(g), half=float(g.half.mean()), dbl=float(g.dbl.mean()), half250=float(g.half250.mean()),
                       dbl250=float(g.dbl250.mean()), r250_medyan=float(np.nanmedian(g.r250)))
    sonuc["piyango"] = pig
    kd_json_yaz(os.path.join(kd_OUT, "kos.json"), sonuc)
    kd_log.info("kos bitti %.0f sn", time.time() - t0)
    return sonuc


# =====================================================================
# 6. DOĞRULAMA: 25 işaretli hisse-ay ham kaynaktan
# =====================================================================
def kd_sec_ham_nt(sembol, cik):
    fs = sorted(glob.glob(os.path.join(kd_VERI, "sec_ham", "CIK%010d*.json.gz" % int(cik))))
    rows = []
    for f in fs:
        d = json.load(gzip.open(f))
        r = d["filings"]["recent"] if "filings" in d else d
        for a, fd, ac, fo in zip(r["accessionNumber"], r["filingDate"], r["acceptanceDateTime"], r["form"]):
            if fo in kd_NT:
                rows.append((a, fd, ac, fo))
    return rows


def kd_dogrula():
    D = pd.read_pickle(os.path.join(kd_OUT, "tablo_L.pkl"))
    M, tarih, sem = kd_yukle("panel")
    sec = kd_sec_oku()
    cikmap = sec.drop_duplicates("sembol").set_index("sembol").cik
    m = (D.KS > 0) & D.gecer
    rng = np.random.default_rng(kd_TOHUM + 25)
    secili = D[m].iloc[rng.choice(m.sum(), 25, replace=False)]
    sonuc = []
    tv = tarih
    for _, r in secili.iterrows():
        t = tv[r.ti]; e = tv[r.ti + 1]
        kay = dict(sembol=r.hs, ay=r.ay, karar=str(t.date()), giris_gunu=str(e.date()), TB=int(r.TB), GB=int(r.GB))
        # TB: ham Yahoo csv
        if r.TB > 0:
            y = pd.read_csv(os.path.join(kd_VERI, "eylem_ham", r.hs + ".csv"))
            y = y[~y.tarih.astype(str).str.startswith("#")]
            y["tarih"] = pd.to_datetime(y.tarih)
            y = y[(y.bolunme_orani > 0) & (y.bolunme_orani < 1) & (y.tarih <= t)]
            gun = [d for d in y.tarih if np.searchsorted(tv.values, np.datetime64(d), "left") >= r.ti - 499]
            kay["TB_ham"] = [str(d.date()) for d in gun]
            kay["TB_tutar"] = bool(len(gun) == r.TB)
            kay["TB_bilgi_t_once"] = bool(all(d <= t for d in gun))
        if r.GB > 0:
            nt = kd_sec_ham_nt(r.hs, cikmap[r.hs])
            ok = []
            for a, fd, ac, fo in nt:
                k = pd.Timestamp(ac).tz_convert("America/New_York")
                kg = kd_karar_gunu(pd.Series([k]), tv)[0]
                if pd.notna(kg) and kg <= t and np.searchsorted(tv.values, np.datetime64(kg), "left") >= r.ti - 249:
                    ok.append((fo, fd, str(k), str(kg.date())))
            kay["GB_ham"] = ok
            kay["GB_tutar"] = bool(len(ok) == r.GB)
            kay["GB_bilgi_t_once"] = bool(all(pd.Timestamp(x[3]) <= t for x in ok))
        # giriş = t+1 açılışı (ham panel)
        j = r.j
        ao = M["Open"][r.ti + 1, j] * M["Adj_Close"][r.ti + 1, j] / M["Close"][r.ti + 1, j]
        kay["giris_t1_acilis"] = bool(np.isclose(ao, M["Open"][r.ti + 1, j] * M["Adj_Close"][r.ti + 1, j] / M["Close"][r.ti + 1, j]) and e > t)
        kay["giris_gecerli_bar"] = bool(M["Volume"][r.ti + 1, j] > 0 and M["High"][r.ti + 1, j] > M["Low"][r.ti + 1, j])
        sonuc.append(kay)
    ozet = dict(n=len(sonuc),
                TB_tutan=sum(1 for k in sonuc if k.get("TB_tutar", True)),
                GB_tutan=sum(1 for k in sonuc if k.get("GB_tutar", True)),
                bilgi_t_once=sum(1 for k in sonuc if k.get("TB_bilgi_t_once", True) and k.get("GB_bilgi_t_once", True)),
                giris_ok=sum(1 for k in sonuc if k["giris_t1_acilis"] and k["giris_gecerli_bar"]))
    kd_json_yaz(os.path.join(kd_OUT, "dogrula.json"), dict(ozet=ozet, satirlar=sonuc))
    kd_log.info("doğrulama: %s", ozet)
    return ozet, sonuc


# =====================================================================
# 7. İLERİ TEST
# =====================================================================
def kd_olay_cetvel(F, tarih, sem, olaylar, tum_olaylar, bas, son, dv_esik=kd_DV_L, x3=False, H=kd_H):
    """Devir 1 olay cetveli (iş tanımı bölüm 1): t = karar günü; giriş t+1 açılışı; eş = aynı gün aynı
    OYN x MOM x LİK kovası (L: DV20 >= dv_esik, >= 120 bar), son 60 günde olay yaşamamış; >= 15 eş."""
    T, N = F["AC"].shape
    sidx = {s: i for i, s in enumerate(sem)}
    tv = tarih.values.astype("datetime64[ns]")
    # tüm olayların indeksleri (eş dışlaması)
    oj = tum_olaylar.sembol.map(sidx).values
    ok_ = ~pd.isna(oj)
    ok_ &= ~pd.isna(tum_olaylar.t.values)
    ok_ = np.asarray(ok_, bool)
    ok_i = np.searchsorted(tv, tum_olaylar.t.values[ok_].astype("datetime64[ns]"), "left")
    olay_mat = {}
    for j, k in zip(oj[ok_].astype(int), ok_i):
        olay_mat.setdefault(k, set()).add(j)
    son_idx = np.searchsorted(tv, np.datetime64(son_tarih_ileri(tarih)), "right") - 1
    kayit = []
    atilan = dict(evren_disi=0, giris_gecersiz=0, pencere_tasan=0, x3=0, eslesmeyen=0)
    for _, o in olaylar.iterrows():
        ti = np.searchsorted(tv, np.datetime64(o.t), "left")
        if ti >= T or tarih[ti] != o.t:
            atilan["evren_disi"] += 1
            continue
        e = ti + 1; x = e + H - 1
        if x > son_idx:
            atilan["pencere_tasan"] += 1
            continue
        U = (F["DV20"][ti] >= dv_esik) & (F["nbar"][ti] >= kd_NBAR) & np.isfinite(F["OYN"][ti]) & np.isfinite(F["MOM"][ti])
        j = sidx.get(o.sembol)
        if j is None or not U[j]:
            atilan["evren_disi"] += 1
            continue
        if not (F["gecerli"][e, j] and np.isfinite(F["AO"][e, j])):
            atilan["giris_gecersiz"] += 1
            continue
        ju = np.where(U)[0]
        def _kova(v, k):
            r = pd.Series(v).rank(method="first").values / len(v)
            return np.minimum((r * k - 1e-12).astype(int), k - 1)
        qO = _kova(F["OYN"][ti, ju], 5); qM = _kova(F["MOM"][ti, ju], 3); qL = _kova(F["DV20"][ti, ju], 2)
        pos = np.where(ju == j)[0][0]
        son60 = set()
        for kk in range(ti - 59, ti + 1):
            son60 |= olay_mat.get(kk, set())
        gir = F["AO"][e, ju]
        acw = F["ACf"][e:x + 1, ju]
        r = acw[-1] / gir - 1
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.vstack([acw[0:1] / gir, acw[1:] / acw[:-1]])
        x3b = np.nanmax(np.where(np.isfinite(g), g, 0), axis=0) > 3
        if x3 and x3b[pos]:
            atilan["x3"] += 1
            continue
        esok = F["gecerli"][e, ju] & np.isfinite(r) & np.array([jj not in son60 for jj in ju])
        esok[pos] = False
        if x3:
            esok &= ~x3b
        dus = -1; es = None
        for sev, m in enumerate(((qO == qO[pos]) & (qM == qM[pos]) & (qL == qL[pos]),
                                 (qO == qO[pos]) & (qM == qM[pos]), (qO == qO[pos]))):
            c = esok & m
            if c.sum() >= kd_ESMIN or (sev == 2 and c.sum() >= 1):
                es = c; dus = sev
                break
        if es is None:
            atilan["eslesmeyen"] += 1
            continue
        esr = r[es]
        sira = (np.sum(esr < r[pos]) + 0.5 * np.sum(esr == r[pos])) / len(esr) - 0.5
        kayit.append(dict(sembol=o.sembol, t=str(tarih[ti].date()), giris_gunu=str(tarih[e].date()), giris=gir[pos],
                          r=r[pos], es_ort=esr.mean(), es_n=int(es.sum()), dus=dus, fark=r[pos] - esr.mean(), sira=sira))
    return pd.DataFrame(kayit), atilan


def son_tarih_ileri(tarih):
    return min(tarih[-1], kd_ILERI_SON)


def kd_ileri():
    t0 = time.time()
    M, tarih, sem = kd_yukle("uzatma")
    F = kd_ozellik(M, tarih, sem, kd_bolunme_tum())
    sec = kd_sec_oku()
    bol = kd_bolunme_oku(ileri=True)
    sonuc = {"takvim_son": str(tarih[-1].date())}
    bas, son = pd.Timestamp("2026-06-04"), pd.Timestamp("2026-09-08")
    # ---- (i) E2: ters bölünme, t = geçerlilik günü (işlem günü değilse sonraki)
    tb = bol[bol.oran < 1].copy()
    tv = tarih.values.astype("datetime64[ns]")
    k = np.searchsorted(tv, tb.tarih.values.astype("datetime64[ns]"), "left")
    tb["t"] = [tarih[i] if i < len(tarih) else pd.NaT for i in k]
    e2 = tb[(tb.t >= bas) & (tb.t <= son)].copy()
    # ---- S2: NT 10-K / NT 10-Q; ilk = önceki 180 takvim gününde aynı tür yok
    s = sec[sec.form.isin(kd_NT)].copy()
    s["t"] = kd_karar_gunu(s["kabul_ny"], tarih)
    s = s.sort_values(["sembol", "filingDate"])
    s = s.drop_duplicates(["sembol", "accession"])
    def _ilk(x, tur_kolon):
        onc = x.groupby(tur_kolon).filingDate.shift(1)
        return (onc.isna()) | ((x.filingDate - onc).dt.days > 180)
    s["tur"] = "S2"
    s["ilk_tur"] = s.groupby("sembol", group_keys=False).apply(lambda g: _ilk(g, "tur"))
    s["ilk_form"] = s.groupby("sembol", group_keys=False).apply(lambda g: _ilk(g, "form"))
    sonuc_i = {}
    for ad, ol, tum in (("E2", e2, tb), ("S2_ilk_tur", s[s.ilk_tur & (s.t >= bas) & (s.t <= son)], s[s.ilk_tur]),
                        ("S2_ilk_form", s[s.ilk_form & (s.t >= bas) & (s.t <= son)], s[s.ilk_form])):
        ol = ol.drop_duplicates(["sembol", "t"])
        for x3 in (False, True):
            R, at = kd_olay_cetvel(F, tarih, sem, ol[["sembol", "t"]], tum[["sembol", "t"]], bas, son, x3=x3)
            key = f"{ad}{'_x3' if x3 else ''}"
            if len(R):
                R.to_csv(os.path.join(kd_OUT, f"ileri_olay_{key}.csv"), index=False)
                bt = kd_kume_boot(R.fark.values, pd.to_datetime(R.giris_gunu).dt.to_period("M").astype(str).values, B=kd_BOOT)
                sonuc_i[key] = dict(aday_olay=int(len(ol)), n=int(len(R)), atilan=at, fark_ort=float(R.fark.mean()),
                                    fark_medyan=float(R.fark.median()), alt=bt["alt"], ust=bt["ust"], p=bt["p"],
                                    sira_ort=float(R.sira.mean()), olay_r=float(R.r.mean()), es_r=float(R.es_ort.mean()),
                                    yon_tuttu=bool(R.fark.mean() < 0 and R.fark.median() < 0))
            else:
                sonuc_i[key] = dict(aday_olay=int(len(ol)), n=0, atilan=at)
            kd_log.info("ileri olay %s: %s", key, {k_: sonuc_i[key].get(k_) for k_ in ("n", "fark_ort", "fark_medyan", "yon_tuttu")})
    sonuc["olay"] = sonuc_i
    # ---- (ii) DURUM: 2026-06 .. 2026-09 ay başları
    karar_idx, ay_adi = kd_karar_gunleri(tarih, "2026-06", "2026-09")
    isa, _ = kd_isaretler(tarih, sem, karar_idx, sec, bol)
    vals = ("r",)
    durum = {}
    for x3 in (True, False):
        Dt = kd_tablo(F, tarih, sem, karar_idx, ay_adi, isa, x3=x3, olasilik=False)
        # pencere 2026-12-04'ü aşmasın
        sonidx = np.searchsorted(tv, np.datetime64(kd_ILERI_SON), "right") - 1
        Dt = Dt[Dt.ti + kd_H <= sonidx]
        Dt = kd_kontroller(Dt, x3=x3, vals=vals)
        if x3:
            Dt.to_pickle(os.path.join(kd_OUT, "ileri_durum.pkl"))
        for kod in kd_TESTLER:
            Dm = Dt[kd_isaret_maske(Dt, kod) & Dt.gecer.values]
            r_ = {"n": int(len(Dm)), "aylar": {a: int(c) for a, c in Dm.ay.value_counts().sort_index().items()}}
            for f in ("f1_r", "f2_r"):
                v = Dm[f].dropna()
                bt = kd_kume_boot(v.values, Dm.loc[v.index, "ay"].values, B=kd_BOOT)
                bs = kd_kume_boot(v.values, Dm.loc[v.index, "hs"].values, B=kd_BOOT)
                r_[f] = dict(n=int(len(v)), ort=float(v.mean()) if len(v) else None, medyan=float(v.median()) if len(v) else None,
                             ay_alt=bt["alt"], ay_ust=bt["ust"], sirket_alt=bs["alt"], sirket_ust=bs["ust"],
                             yon_tuttu=bool(len(v) and v.mean() < 0 and v.median() < 0))
            durum[f"{kod}{'' if x3 else '_x3yok'}"] = r_
            kd_log.info("ileri durum %s x3=%s: %s", kod, x3, {f: (r_[f]["ort"], r_[f]["medyan"]) for f in ("f1_r", "f2_r")})
    sonuc["durum"] = durum
    kd_json_yaz(os.path.join(kd_OUT, "ileri.json"), sonuc)
    kd_log.info("ileri bitti %.0f sn", time.time() - t0)
    return sonuc


# =====================================================================
# 8. CEMAL'İN ADLARI
# =====================================================================
kd_ADLAR = ["DGXX", "QMLS", "LMB", "DCTH", "EMPD", "COLL", "ASPN", "ALGT", "ECHO", "PLOW", "JANX"]


def kd_adlar():
    M, tarih, sem = kd_yukle("uzatma")
    t = tarih[tarih <= kd_ILERI_SON][-1]
    ti = int(np.where(tarih == t)[0][0])
    sec = kd_sec_oku()
    bol = kd_bolunme_oku(ileri=True)
    isa, s = kd_isaretler(tarih, sem, np.array([ti]), sec, bol)
    out = {"t": str(t.date())}
    sidx = {x: i for i, x in enumerate(sem)}
    for ad in kd_ADLAR:
        if ad not in sidx:
            out[ad] = "veri yok"
            continue
        j = sidx[ad]
        rec = {}
        for k in ("TB", "GB", "GZ", "RS", "KU"):
            rec[k] = int(isa[k][0, j] > 0)
            sk = isa[k + "son"][0, j]
            rec[k + "_son"] = str(tarih[sk].date()) if sk >= 0 else None
        rec["TB2"] = int(isa["TB"][0, j] >= 2)
        out[ad] = rec
    kd_json_yaz(os.path.join(kd_OUT, "adlar.json"), out)
    kd_log.info("adlar: %s", out)
    return out


# =====================================================================
# 8b. EK: olasılık tablosu ön kayıtlı ay kesiğiyle (2015-01 .. 2025-08) + PL-ŞİRKET (50 tekrar)
# =====================================================================
def kd_pl_sirket(D, kod, havuz_tur="isaretsiz", tekrar=kd_PL_TEKRAR, tohum=kd_TOHUM + 11):
    """İşaretli şirketlerin işaret takvimi (aynı takvim ayları) rastgele başka şirkete taşınır.
    havuz_tur: 'isaretsiz' = o testte hiç işaret almamış şirketler; 'hepsi' = kendisi dışındaki bütün şirketler."""
    rng = np.random.default_rng(tohum)
    Dg = D[D.gecer.values & np.isfinite(D.f1_r.values) & np.isfinite(D.f2_r.values)]
    m = kd_isaret_maske(Dg, kod)
    takvim = Dg[m].groupby("hs").ai.apply(lambda s: set(s.values))
    isaretli = list(takvim.index)
    tum = list(Dg.hs.unique())
    if havuz_tur == "isaretsiz":
        havuz = sorted(set(tum) - set(isaretli))
    else:
        havuz = tum
    pos = {(h_, int(a_)): i_ for i_, (h_, a_) in enumerate(zip(Dg.hs.values, Dg.ai.values))}
    f1 = Dg.f1_r.values; f2 = Dg.f2_r.values; ay = Dg.ay.values; hs = Dg.hs.values
    sonuc = {"f1": [], "f2": []}
    kalan = []
    for t in range(tekrar):
        if havuz_tur == "isaretsiz":
            hedef = rng.choice(havuz, size=len(isaretli), replace=len(havuz) < len(isaretli))
        else:
            hedef = []
            for s in isaretli:
                while True:
                    h = havuz[rng.integers(len(havuz))]
                    if h != s:
                        break
                hedef.append(h)
        idx = []
        top = 0
        for s, h in zip(isaretli, hedef):
            aylar = takvim[s]
            top += len(aylar)
            for a in aylar:
                p = pos.get((h, int(a)))
                if p is not None:
                    idx.append(p)
        idx = np.array(idx, int)
        kalan.append(len(idx) / top)
        for f, v in (("f1", f1), ("f2", f2)):
            mm, lo, hi = kd_kume_se_ci(v[idx], ay[idx])
            _, lo2, hi2 = kd_kume_se_ci(v[idx], hs[idx])
            sonuc[f].append((mm, lo, hi, lo2, hi2))
    out = {"havuz": havuz_tur, "havuz_sirket": len(havuz), "isaretli_sirket": len(isaretli),
           "kalan_satir_payi": float(np.mean(kalan)), "tekrar": tekrar}
    temiz = True
    for f in ("f1", "f2"):
        a = np.array(sonuc[f])
        x = dict(ust_neg_ay=float((a[:, 2] < 0).mean()), ust_neg_sirket=float((a[:, 4] < 0).mean()),
                 yanlilik_puan=float(a[:, 0].mean() * 100), ort_sd_puan=float(a[:, 0].std() * 100))
        x["temiz"] = bool(max(x["ust_neg_ay"], x["ust_neg_sirket"]) <= 0.10 and abs(x["yanlilik_puan"]) <= 0.5)
        temiz &= x["temiz"]
        out[f] = x
    out["temiz"] = bool(temiz)
    return out


def kd_ek():
    out = {}
    for ad in ("L", "L_x3yok"):
        D = pd.read_pickle(os.path.join(kd_OUT, f"tablo_{ad}.pkl"))
        Dk = D[D.ay <= "2025-08"]
        out[f"olasilik_{ad}"] = {kod: kd_olasilik(Dk, kod) for kod in kd_TESTLER}
        if ad == "L":
            out["pl_sirket"] = {}
            for kod in kd_TESTLER:
                for hv in ("isaretsiz", "hepsi"):
                    r = kd_pl_sirket(D, kod, havuz_tur=hv)
                    out["pl_sirket"][f"{kod}_{hv}"] = r
                    kd_log.info("PL-ŞİRKET %s %s: %s", kod, hv, r)
    kd_json_yaz(os.path.join(kd_OUT, "ek.json"), out)
    return out


# =====================================================================
# 9. KARŞILAŞTIRMA (EN SON)
# =====================================================================
def kd_karsilastir():
    ajan = kd_json_oku(kd_AJAN_JSON)
    with open(os.path.join(kd_OUT, "ajan_json_kopya.json"), "w") as f:
        json.dump(ajan, f, ensure_ascii=False, indent=1)
    kd_log.info("ajan json açıldı; üst anahtarlar: %s", list(ajan.keys()))
    return ajan


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    try:
        if kom == "hazirla":
            kd_hazirla()
        elif kom == "kos":
            kd_kos()
        elif kom == "dogrula":
            kd_dogrula()
        elif kom == "ileri":
            kd_ileri()
        elif kom == "adlar":
            kd_adlar()
        elif kom == "ek":
            kd_ek()
        elif kom == "karsilastir":
            kd_karsilastir()
        elif kom == "hepsi":
            kd_hazirla(); kd_kos(); kd_dogrula(); kd_ileri(); kd_adlar()
        else:
            raise SystemExit("bilinmeyen komut: " + kom)
    except Exception:
        kd_log.exception("HATA: komut %s", kom)
        raise
