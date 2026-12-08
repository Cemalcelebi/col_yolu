# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 1 — T2 BAĞIMSIZ DENETİM (7 Aralık 2026).

İş tanımı: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bölüm 1, 3 (T2) ve 4 (Denetçi).
Bağımsızlık: ölçüm ajanının raporu / kodu ve ortak cetvel modülü (iz_ara_cetvel.py) KULLANILMAZ.
Kaynak: ham fiyat paneli (fiyat_2013.pkl), ham SEC submissions JSON önbelleği (IA_SCR/veri/sec_ham/*.gz),
company_tickers.json; ölçüm ajanının olay dosyalarından yalnız (sembol, t) yeniden kurma karşılaştırmasında;
getiri sütunları ve iz_ara_t2_sonuc.json yalnız `karsilastir` komutunda (en son) açılır.

Önek: `dt2_` (yüklenirken bellekte aynı adlı başka nesne varsa duran çakışma kapısı).
Komutlar: hazirla | sec | olay | dogrula | olc | karsilastir | hepsi
Çıktı: IA_SCR/t2_denetim/ (ara dosyalar), arastirma_cikti/iz_ara/iz_ara_t2_denetim.json
"""
import os
import sys
import json
import gzip
import glob
import time
import pickle
import logging

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- çakışma kapısı
_DT2_ADLAR = [
    "dt2_yol", "dt2_hazirla", "dt2_yukle", "dt2_sec", "dt2_karar_gunu", "dt2_olay", "dt2_dogrula",
    "dt2_olc", "dt2_karsilastir", "dt2_boot", "dt2_main", "DT2_HIP",
]
if __name__ != "__main__":
    _g = sys.modules.get("__main__").__dict__ if sys.modules.get("__main__") else {}
    _carp = [a for a in _DT2_ADLAR if a in _g and getattr(_g[a], "__module__", None) != __name__]
    if _carp:
        raise RuntimeError(f"çakışma kapısı: bellekte aynı ad var: {_carp}")

LOG = logging.getLogger("dt2")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IA_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/iz_ara"
PANEL = os.path.join(IA_SCR, "..", "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
SEC_HAM = os.path.join(IA_SCR, "veri", "sec_ham")
TICKERS = "/tmp/iv/secfs/company_tickers.json"
OUT = os.path.join(IA_SCR, "t2_denetim")
AJAN = os.path.join(IA_SCR, "t2")
JSON_OUT = os.path.join(REPO, "arastirma_cikti", "iz_ara", "iz_ara_t2_denetim.json")
KONTROL_MD = os.path.join(REPO, "arastirma_cikti", "iz_ara", "IZ_ARA_T2_DENETIM.md")
KESIK = pd.Timestamp("2026-08-31")
H = 60                      # ufuk
DV_ESIK = 200_000.0         # T2 evren şartı
DV_B = 5_000_000.0          # B evreni
MIN_BAR = 120
MIN_ES = 15
TOHUM = 20261207
PL2_N = int(os.environ.get("DT2_PL2_N", "50"))
SICRAMA = os.environ.get("DT2_SICRAMA", "1") == "1"   # cetvel 1.1 x3 sıçrama kuralı

# hipotez: (kod, yön, geriye bakış günü, form kümesi, item)
DT2_HIP = {
    "S1": dict(ad="13D ilk başvuru", yon=+1, geri=365, formlar={"SC 13D", "SCHEDULE 13D"}, item=None),
    "S2": dict(ad="Geç bildirim (NT 10-K / NT 10-Q)", yon=-1, geri=180, formlar={"NT 10-K", "NT 10-Q"}, item=None),
    "S3": dict(ad="Kotasyon uyarısı (8-K 3.01)", yon=-1, geri=180, formlar={"8-K"}, item="3.01"),
    "S4": dict(ad="Güvenilmez bilanço (8-K 4.02)", yon=-1, geri=180, formlar={"8-K"}, item="4.02"),
    "S5": dict(ad="Raf üzerinden satış (424B5)", yon=-1, geri=180, formlar={"424B5"}, item=None),
    "S6": dict(ad="İhraççı ihale teklifi (SC TO-I)", yon=+1, geri=180, formlar={"SC TO-I"}, item=None),
    "S7": dict(ad="13G ilk başvuru (bilgi)", yon=+1, geri=180, formlar={"SC 13G", "SCHEDULE 13G"}, item=None),
}
TUM_FORM = set().union(*[h["formlar"] for h in DT2_HIP.values()])


def dt2_yol(*a):
    os.makedirs(OUT, exist_ok=True)
    return os.path.join(OUT, *a)


# ---------------------------------------------------------------- 1) panel matrisleri
def dt2_hazirla():
    t0 = time.time()
    p = pickle.load(open(PANEL, "rb"))["veri"]
    semb = sorted(p.keys())
    tum = sorted(set().union(*[set(pd.DatetimeIndex(p[s].index)) for s in semb]))
    tum = pd.DatetimeIndex(tum)
    tum = tum[tum <= KESIK]
    N, T0 = len(semb), len(tum)
    pos = pd.Series(np.arange(T0), index=tum)
    O = np.full((T0, N), np.nan); Hh = O.copy(); L = O.copy(); C = O.copy(); A = O.copy(); V = O.copy()
    for j, s in enumerate(semb):
        df = p[s]
        idx = pd.DatetimeIndex(df.index)
        m = idx <= KESIK
        ii = pos[idx[m]].values
        O[ii, j] = df["Open"].values[m]; Hh[ii, j] = df["High"].values[m]; L[ii, j] = df["Low"].values[m]
        C[ii, j] = df["Close"].values[m]; A[ii, j] = df["Adj Close"].values[m]; V[ii, j] = df["Volume"].values[m]
    gecerli = (V > 0) & (Hh > L)
    takvim = gecerli.sum(1) >= 500
    LOG.info("takvim: %d / %d gün (>=500 geçerli bar)", takvim.sum(), T0)
    tarih = tum[takvim]
    O, Hh, L, C, A, V, gecerli = [x[takvim] for x in (O, Hh, L, C, A, V, gecerli)]
    AO = O * (A / C)
    DV = C * V
    np.savez(dt2_yol("panel.npz"), tarih=tarih.values.astype("datetime64[D]"), semb=np.array(semb),
             AO=AO, AC=A, DV=DV, gecerli=gecerli)
    LOG.info("panel: T=%d N=%d (%.0f sn)", len(tarih), N, time.time() - t0)


def dt2_yukle():
    z = np.load(dt2_yol("panel.npz"), allow_pickle=False)
    return {k: z[k] for k in z.files}


def _turet(P, dv_esik):
    """Gün t için evren ve kovalar (yalnız t'ye kadarki veri)."""
    AC, DV, gec = P["AC"], P["DV"], P["gecerli"]
    T, N = AC.shape
    acdf = pd.DataFrame(AC)
    ret = acdf / acdf.shift(1) - 1                                  # bar yoksa NaN
    oyn = ret.rolling(60, min_periods=40).std().values
    acf = acdf.ffill(limit=5)
    mom = (acf / acf.shift(60) - 1).values
    dvd = pd.DataFrame(np.where(gec, DV, np.nan))
    dv20 = dvd.rolling(20, min_periods=10).median().values
    nbar = np.cumsum(gec, axis=0)
    evr = (dv20 >= dv_esik) & (nbar >= MIN_BAR) & np.isfinite(AC) & np.isfinite(oyn) & np.isfinite(mom)

    def kova(x, k):
        y = pd.DataFrame(np.where(evr, x, np.nan)).rank(axis=1, pct=True).values
        q = np.ceil(y * k)
        q[~evr] = 0
        return np.clip(q, 0, k).astype(np.int8)
    ko, km, kl = kova(oyn, 5), kova(mom, 3), kova(dv20, 2)
    # ileri getiri: giriş satırı e (geçerli bar), çıkış e+H-1 kapanışı (AC, en çok 5 gün ileri doldurulmuş)
    acff = acf.values
    R = np.full((T, N), np.nan)
    girisok = gec & np.isfinite(P["AO"]) & (P["AO"] > 0)
    R[: T - H + 1] = acff[H - 1:] / P["AO"][: T - H + 1] - 1
    R[~girisok] = np.nan
    if SICRAMA:
        # cetvel 1.1 kuralı (IZ_ARA_CETVEL_RAPOR.md'deki yazılı tanımdan bağımsız yazım): pencerede (giriş .. çıkış)
        # AC bir günde x3'ten fazla artıyorsa olay / eş ölçülmez
        sic = ((acf / acf.shift(1)) > 3).astype(float).rolling(H, min_periods=1).sum().values
        J = np.zeros((T, N), bool)
        J[: T - H + 1] = sic[H - 1:] > 0
        R[J] = np.nan
    return dict(evr=evr, ko=ko, km=km, kl=kl, R=R, dv20=dv20)


# ---------------------------------------------------------------- 2) SEC ham ayrıştırma (bağımsız)
def dt2_karar_gunu(kabul_ny, takvim):
    """kabul NY saati < 16:00 ve o gün işlem günüyse o gün; değilse o günden sonraki ilk işlem günü."""
    gun = kabul_ny.dt.tz_localize(None).dt.normalize()
    saat = kabul_ny.dt.hour * 3600 + kabul_ny.dt.minute * 60 + kabul_ny.dt.second
    tk = pd.DatetimeIndex(takvim)
    i_ayni = tk.searchsorted(gun.values, side="left")
    ayni = (i_ayni < len(tk)) & (tk[np.minimum(i_ayni, len(tk) - 1)] == gun.values)
    once = (saat < 16 * 3600).values
    i_sonra = tk.searchsorted(gun.values, side="right")
    i = np.where(ayni & once, i_ayni, i_sonra)
    out = pd.Series(pd.NaT, index=kabul_ny.index, dtype="datetime64[ns]")
    ok = i < len(tk)
    out[ok] = tk[i[ok]]
    out[gun.isna().values] = pd.NaT
    return out


def dt2_sec():
    t0 = time.time()
    P = dt2_yukle()
    semb = list(P["semb"])
    tk = json.load(open(TICKERS))
    t2c = {}
    for v in tk.values():
        t2c.setdefault(v["ticker"].upper(), int(v["cik_str"]))
    eslesme, eksik = {}, []
    for s in semb:
        for c in (s, s.replace("-", "."), s.replace("-", "")):
            if c.upper() in t2c:
                eslesme[s] = t2c[c.upper()]; break
        else:
            eksik.append(s)
    LOG.info("CIK eşleşme %d / %d; eşleşmeyen %s", len(eslesme), len(semb), eksik[:10])
    satirlar = []
    cikler = sorted(set(eslesme.values()))
    for cik in cikler:
        dosyalar = sorted(glob.glob(os.path.join(SEC_HAM, f"CIK{cik:010d}*.json.gz")))
        for f in dosyalar:
            d = json.load(gzip.open(f))
            r = d["filings"]["recent"] if "filings" in d else d
            fm = r["form"]
            for k in range(len(fm)):
                if fm[k] in TUM_FORM:
                    satirlar.append((cik, fm[k], r["filingDate"][k], r["acceptanceDateTime"][k],
                                     r["items"][k] if "items" in r else "", r["accessionNumber"][k]))
    df = pd.DataFrame(satirlar, columns=["cik", "form", "filingDate", "kabul", "items", "accession"])
    df = df.drop_duplicates(["cik", "accession"])
    df["filingDate"] = pd.to_datetime(df["filingDate"])
    df = df[df["filingDate"] >= "2012-01-01"]
    df["kabul_ny"] = pd.to_datetime(df["kabul"], utc=True, errors="coerce").dt.tz_convert("America/New_York")
    takvim = P["tarih"].astype("datetime64[ns]")
    df["t"] = dt2_karar_gunu(df["kabul_ny"], takvim)
    c2s = {}
    for s, c in eslesme.items():
        c2s.setdefault(c, []).append(s)
    df["sembol"] = df["cik"].map(lambda c: c2s[c])
    df = df.explode("sembol")
    df.drop(columns=["kabul"]).to_pickle(dt2_yol("sec.pkl"))
    sayim = df.groupby("form").size().to_dict()
    json.dump({"eslesen": len(eslesme), "eksik": eksik, "satir": len(df), "form": sayim},
              open(dt2_yol("sec_ozet.json"), "w"), indent=1, ensure_ascii=False)
    LOG.info("SEC: %d satır (%.0f sn) %s", len(df), time.time() - t0, sayim)


# ---------------------------------------------------------------- 3) olaylar (getiri okumadan)
def _hip_satir(sec, kod):
    h = DT2_HIP[kod]
    x = sec[sec["form"].isin(h["formlar"])]
    if h["item"]:
        x = x[x["items"].fillna("").str.split(",").apply(lambda L: h["item"] in [i.strip() for i in L])]
    return x


def dt2_olay():
    sec = pd.read_pickle(dt2_yol("sec.pkl"))
    P = dt2_yukle()
    tarih = pd.DatetimeIndex(P["tarih"].astype("datetime64[ns]"))
    olaylar, ozet = {}, {}
    for kod, h in DT2_HIP.items():
        x = _hip_satir(sec, kod).sort_values(["sembol", "filingDate", "kabul_ny"])
        # "ilk": aynı şirkette önceki geri gün içinde aynı tür yok (filingDate ile; 2012 satırları dahil)
        onceki = x.groupby("sembol")["filingDate"].shift(1)
        ilk = onceki.isna() | ((x["filingDate"] - onceki).dt.days > h["geri"])
        y = x[ilk & x["t"].notna()].copy()
        y = y.drop_duplicates(["sembol", "t"])
        not_ = {}
        if kod == "S1":
            say = y.groupby("sembol").size()
            cik = say[say > 5].index.tolist()
            not_["baslayan_cikarilan"] = cik
            y = y[~y["sembol"].isin(cik)]
        if kod == "S7":
            ham = x.copy(); ham["yil"] = ham["filingDate"].dt.year
            yy = ham[(ham["yil"] >= 2013)].groupby(["sembol", "yil"]).size()
            cik = sorted(set(yy[yy > 20].index.get_level_values(0)))
            # birebir okuma ("ilk" olay sayısı yılda > 20) koşulu 180 gün kuralıyla hiç tutamaz: bilgi
            yi = y.copy(); yi["yil"] = yi["t"].dt.year
            lit = yi.groupby(["sembol", "yil"]).size()
            not_["birebir_okuma_cikan"] = sorted(set(lit[lit > 20].index.get_level_values(0)))
            not_["baslayan_cikarilan_ham13G"] = cik
            y = y[~y["sembol"].isin(cik)]
        if kod == "S5":
            # doz: son 365 günde 424B5 sayısı (olay dahil)
            d = []
            for s, g in y.groupby("sembol"):
                tum = x[x["sembol"] == s]["filingDate"].values
                for fd in g["filingDate"].values:
                    d.append(((tum <= fd) & (tum > fd - np.timedelta64(365, "D"))).sum())
            y = y.sort_values(["sembol", "filingDate"]); y["doz"] = d
        olaylar[kod] = y[["sembol", "t", "filingDate", "kabul_ny", "form", "items", "accession"] +
                         (["doz"] if kod == "S5" else [])].reset_index(drop=True)
        ozet[kod] = {"ilk_olay": int(len(y)), **{k: (len(v) if isinstance(v, list) else v) for k, v in not_.items()},
                     "not": {k: v[:30] for k, v in not_.items()}}
        LOG.info("%s: %d ilk olay (takvim içinde)", kod, len(y))
    pickle.dump(olaylar, open(dt2_yol("olaylar.pkl"), "wb"))
    json.dump(ozet, open(dt2_yol("olay_ozet.json"), "w"), indent=1, ensure_ascii=False, default=str)


# ---------------------------------------------------------------- 4) 25 olay ham kaynaktan doğrulama
def dt2_dogrula():
    P = dt2_yukle()
    tarih = pd.DatetimeIndex(P["tarih"].astype("datetime64[ns]"))
    semb = list(P["semb"]); sj = {s: j for j, s in enumerate(semb)}
    sec = pd.read_pickle(dt2_yol("sec.pkl"))
    rng = np.random.default_rng(TOHUM)
    sonuc = {}
    for kod, h in DT2_HIP.items():
        a = pd.read_csv(os.path.join(AJAN, f"olay_{kod}.csv"), usecols=["sembol", "t", "giris_gunu", "giris"])
        sec_i = rng.choice(len(a), size=min(25, len(a)), replace=False)
        x = _hip_satir(sec, kod)
        sat = []
        for i in sec_i:
            r = a.iloc[i]; s = r["sembol"]; t = pd.Timestamp(r["t"])
            xs = x[x["sembol"] == s]
            gun = xs[xs["t"] == t]
            var = len(gun) > 0
            ilk = False; kamu = False
            if var:
                fd = gun["filingDate"].min()
                ilk = not ((xs["filingDate"] < fd) & (xs["filingDate"] >= fd - pd.Timedelta(days=h["geri"]))).any()
                k = gun["kabul_ny"].min()
                kamu = (k.tz_localize(None) < t + pd.Timedelta(hours=16))
            ti = tarih.searchsorted(t)
            gg = tarih[ti + 1] if ti + 1 < len(tarih) else None
            ao = P["AO"][ti + 1, sj[s]] if gg is not None else np.nan
            giris_ok = (gg is not None and pd.Timestamp(r["giris_gunu"]) == gg and
                        abs(ao / r["giris"] - 1) < 1e-6)
            sat.append(dict(sembol=s, t=str(t.date()), ham_bildirim=bool(var), ilk=bool(ilk),
                            kabul_t16_once=bool(kamu), giris_t1_acilis=bool(giris_ok),
                            kabul=str(gun["kabul_ny"].min()) if var else None,
                            accession=gun["accession"].iloc[0] if var else None))
        df = pd.DataFrame(sat)
        sonuc[kod] = {"n": len(df), "ham_bildirim": int(df.ham_bildirim.sum()), "ilk": int(df.ilk.sum()),
                      "kabul_t16_once": int(df.kabul_t16_once.sum()), "giris_t1_acilis": int(df.giris_t1_acilis.sum()),
                      "hatali": df[~(df.ham_bildirim & df.ilk & df.kabul_t16_once & df.giris_t1_acilis)].to_dict("records")}
        LOG.info("%s doğrulama: %s", kod, {k: v for k, v in sonuc[kod].items() if k != "hatali"})
    json.dump(sonuc, open(dt2_yol("dogrula.json"), "w"), indent=1, ensure_ascii=False, default=str)


# ---------------------------------------------------------------- 5) ölçüm
def dt2_boot(fark, ay, rng, B=2000):
    ay = np.asarray(ay); fark = np.asarray(fark, float)
    u, inv = np.unique(ay, return_inverse=True)
    s = np.bincount(inv, weights=fark); c = np.bincount(inv).astype(float)
    idx = rng.integers(0, len(u), (B, len(u)))
    m = s[idx].sum(1) / c[idx].sum(1)
    alt, ust = np.percentile(m, [2.5, 97.5])
    p = min(1.0, 2 * min((m <= 0).mean(), (m >= 0).mean()))
    return float(alt), float(ust), float(p)


def _hucre(g):
    y = g.year
    return "2013-17" if y <= 2017 else ("2018-22" if y <= 2022 else "2023-26")


class _Olcer:
    """Bir hipotez + bir evren için eş toplamları (gün x kova)."""

    def __init__(self, P, D, olay_ti, olay_sj):
        T, N = D["R"].shape
        self.T, self.N = T, N
        # son 60 işlem gününde (t-59 .. t) olay yaşamış mı
        yas = np.zeros((T, N), bool)
        for ti, j in zip(olay_ti, olay_sj):
            yas[ti: min(T, ti + 60), j] = True
        self.yas = yas
        ko, km, kl = D["ko"].astype(int), D["km"].astype(int), D["kl"].astype(int)
        self.k3 = np.where(ko > 0, (ko - 1) * 6 + (km - 1) * 2 + (kl - 1), -1)
        self.k2 = np.where(ko > 0, (ko - 1) * 3 + (km - 1), -1)
        self.k1 = np.where(ko > 0, ko - 1, -1)
        Rn = np.full((T, N), np.nan); Rn[:-1] = D["R"][1:]      # gün t olayının getirisi (giriş t+1)
        self.Rt = Rn
        self.uyg = D["evr"] & ~yas & np.isfinite(Rn)             # eş adayı
        self.S, self.C = {}, {}
        for ad, k, nk in (("3", self.k3, 30), ("2", self.k2, 15), ("1", self.k1, 5)):
            S = np.zeros((T, nk)); C = np.zeros((T, nk))
            for t in range(T):
                m = self.uyg[t]
                if m.any():
                    S[t] = np.bincount(k[t, m], weights=Rn[t, m], minlength=nk)
                    C[t] = np.bincount(k[t, m], minlength=nk)
            self.S[ad], self.C[ad] = S, C
        self.evr = D["evr"]

    def es(self, ti, sj):
        """(t, j) dizileri için eş ortalaması, eş sayısı, düşen şart düzeyi (3/2/1)."""
        ti = np.asarray(ti); sj = np.asarray(sj)
        out_m = np.full(len(ti), np.nan); out_n = np.zeros(len(ti)); duz = np.zeros(len(ti), int)
        kendi = self.uyg[ti, sj]
        r = np.where(kendi, self.Rt[ti, sj], 0.0)
        bitti = np.zeros(len(ti), bool)
        for ad, k in (("3", self.k3), ("2", self.k2), ("1", self.k1)):
            kk = k[ti, sj]
            ok = kk >= 0
            s = np.where(ok, self.S[ad][ti, np.maximum(kk, 0)], 0) - r
            c = np.where(ok, self.C[ad][ti, np.maximum(kk, 0)], 0) - kendi
            yeni = ~bitti & ok & ((c >= MIN_ES) | (ad == "1")) & (c > 0)
            out_m[yeni] = s[yeni] / c[yeni]; out_n[yeni] = c[yeni]; duz[yeni] = int(ad)
            bitti |= yeni
        return out_m, out_n, duz

    def sira(self, ti, sj, duz):
        out = np.full(len(ti), np.nan)
        for i, (t, j, d) in enumerate(zip(ti, sj, duz)):
            k = {3: self.k3, 2: self.k2, 1: self.k1}.get(d)
            if k is None:
                continue
            m = self.uyg[t] & (k[t] == k[t, j]); m[j] = False
            e = self.Rt[t, m]; r = self.Rt[t, j]
            out[i] = ((e < r).sum() + 0.5 * (e == r).sum()) / len(e) - 0.5
        return out


def _ozet(df, yon, rng):
    f = df["fark"].values; ay = df["ay"].values
    alt, ust, p = dt2_boot(f, ay, rng)
    srt = np.sort(f)[::-1] if yon > 0 else np.sort(f)
    ilk10 = srt[:10]
    kalan = (f.sum() - ilk10.sum()) / max(1, len(f) - 10)
    hucre = {}
    ters = []
    for hc, g in df.groupby("hucre"):
        a, u, pp = dt2_boot(g["fark"].values, g["ay"].values, rng)
        hucre[hc] = dict(n=int(len(g)), fark=float(g["fark"].mean()), alt=a, ust=u)
        if len(g) >= 30 and ((yon > 0 and u < 0) or (yon < 0 and a > 0)):
            ters.append(hc)
    return dict(n=int(len(f)), fark_ort=float(f.mean()), fark_medyan=float(np.median(f)), ci_alt=alt, ci_ust=ust,
                p=p, sira_ort=float(np.nanmean(df["sira"].values)), ilk10_pay=float(ilk10.sum() / f.sum()) if f.sum() else None,
                ilk10_haric_ort=float(kalan), ilk10_haric_isaret=int(np.sign(kalan)), hucreler=hucre, ters_hucre=ters,
                olay_r=float(df["r"].mean()), es_r=float(df["es_ort"].mean()), olay_arti_pay=float((df["r"] > 0).mean()))


_D_ONBELLEK = {}


def _olc_evren(P, dv_esik, olaylar_ti, kod, ol, rng, plasebo=True):
    if dv_esik not in _D_ONBELLEK:
        _D_ONBELLEK[dv_esik] = _turet(P, dv_esik)
    D = _D_ONBELLEK[dv_esik]
    tarih = pd.DatetimeIndex(P["tarih"].astype("datetime64[ns]"))
    ti_all, sj_all = olaylar_ti
    O = _Olcer(P, D, ti_all, sj_all)
    ti, sj = ol["ti"].values, ol["sj"].values
    T = O.T
    say = {"ham": int(len(ti))}
    ok = ti + H < T                                              # pencere kesiği aşmasın (giriş ti+1, çıkış ti+H)
    say["kesik_disi"] = int((~ok).sum())
    ok &= D["evr"][ti, sj]
    say["evren_disi"] = int((ti + H < T).sum() - ok.sum())
    ok2 = ok & np.isfinite(O.Rt[ti, sj])
    say["giris_gecersiz"] = int(ok.sum() - ok2.sum())
    ti, sj = ti[ok2], sj[ok2]
    sub = ol[ok2].copy()
    em, en, duz = O.es(ti, sj)
    sub["r"] = O.Rt[ti, sj]; sub["es_ort"] = em; sub["es_n"] = en; sub["duz"] = duz
    sub = sub[np.isfinite(em)].copy()
    ti, sj, duz = sub["ti"].values, sub["sj"].values, sub["duz"].values
    sub["fark"] = sub["r"] - sub["es_ort"]
    sub["sira"] = O.sira(ti, sj, duz)
    giris = tarih[ti + 1]
    sub["giris_gunu"] = giris
    sub["ay"] = giris.strftime("%Y-%m")
    sub["hucre"] = [_hucre(g) for g in giris]
    say["olculen"] = int(len(sub))
    say["es_dusus"] = {"LIK_dustu": int((sub.duz == 2).sum()), "MOM_dustu": int((sub.duz == 1).sum())}
    yon = DT2_HIP[kod]["yon"]
    sonuc = _ozet(sub, yon, rng)
    sonuc["sayim"] = say
    if not plasebo:
        return sonuc, sub, O
    # PL1: aynı gün, evrenden olaysız rastgele hisse (50 tekrar)
    pl1_m, pl1_kes = [], []
    aday_gun = {}
    for t in np.unique(ti):
        aday_gun[t] = np.flatnonzero(O.uyg[t])
    for rep in range(50):
        rs = np.array([rng.choice(aday_gun[t]) for t in ti])
        m, n, _ = O.es(ti, rs)
        f = O.Rt[ti, rs] - m
        g = np.isfinite(f)
        a, u, _ = dt2_boot(f[g], sub["ay"].values[g], rng, B=1000)
        pl1_m.append(np.nanmean(f)); pl1_kes.append((a > 0) if yon > 0 else (u < 0))
    sonuc["pl1"] = dict(tekrar=50, pay=float(np.mean(pl1_kes)), yanlilik=float(np.mean(pl1_m)),
                        temiz=bool(np.mean(pl1_kes) <= 0.10 and abs(np.mean(pl1_m)) <= 0.005))
    # PL2: aynı şirket, aynı türden her olaydan >= 120 işlem günü uzak rastgele gün (50 tekrar)
    olay_gun = {}
    for t, j in zip(ti_all, sj_all):
        olay_gun.setdefault(j, []).append(t)
    pl2 = np.full((PL2_N, len(ti)), np.nan)
    for i, (t, j) in enumerate(zip(ti, sj)):
        gunler = np.flatnonzero(O.uyg[:, j] & np.isfinite(O.Rt[:, j]))
        og = np.array(olay_gun[j])
        uzak = np.abs(gunler[:, None] - og[None, :]).min(1) >= 120
        gunler = gunler[uzak]
        if len(gunler) == 0:
            continue
        sec_ = rng.choice(gunler, size=PL2_N, replace=True)
        m, n, _ = O.es(sec_, np.full(PL2_N, j))
        pl2[:, i] = O.Rt[sec_, j] - m
    pl2_ort_olay = np.nanmean(pl2, axis=0)
    g = np.isfinite(pl2_ort_olay)
    d = sub["fark"].values[g] - pl2_ort_olay[g]
    a, u, pp = dt2_boot(d, sub["ay"].values[g], rng)
    sonuc["pl2"] = dict(tekrar=PL2_N, n=int(g.sum()), ort=float(np.nanmean(pl2_ort_olay)),
                        gercek_eksi_pl2=float(d.mean()), alt=a, ust=u, p=pp)
    return sonuc, sub, O


def _karar(s, yon, pl=True):
    alt, ust = s["ci_alt"], s["ci_ust"]
    if s["n"] < 100:
        return "ÖLÇÜLEMEDİ"
    anl_yon = (alt > 0) if yon > 0 else (ust < 0)
    anl_ters = (ust < 0) if yon > 0 else (alt > 0)
    if anl_ters:
        return "TERS"
    if pl and not s["pl1"]["temiz"]:
        return "CETVEL KUSURLU"
    if anl_yon:
        pl2ok = (s["pl2"]["alt"] > 0) if yon > 0 else (s["pl2"]["ust"] < 0)
        sira_ok = (s["sira_ort"] > 0) if yon > 0 else (s["sira_ort"] < 0)
        if (not s["ters_hucre"]) and pl2ok and s["ilk10_haric_isaret"] == yon and sira_ok:
            return "ADAY"
        return "ADAY DEĞİL (ek şart kaldı)"
    uc = ust if yon > 0 else -alt
    if uc < 0.05:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


def dt2_olc():
    t0 = time.time()
    try:
        sys.path.insert(0, REPO)
        import IZ_KARNE
        IZ_KARNE.ik_kontrol_kapisi(KONTROL_MD)
    except RuntimeError:
        raise
    P = dt2_yukle()
    tarih = pd.DatetimeIndex(P["tarih"].astype("datetime64[ns]"))
    sj = {s: j for j, s in enumerate(P["semb"])}
    olaylar = pickle.load(open(dt2_yol("olaylar.pkl"), "rb"))
    rng = np.random.default_rng(TOHUM)
    sonuc = {}
    for kod, ol in olaylar.items():
        ol = ol.copy()
        ol["ti"] = tarih.searchsorted(ol["t"].values)
        ol["sj"] = ol["sembol"].map(sj).values
        ol = ol[tarih[np.minimum(ol["ti"], len(tarih) - 1)] == ol["t"].values]
        yon = DT2_HIP[kod]["yon"]
        LOG.info("%s ölçülüyor (%d olay)", kod, len(ol))
        s, sub, _ = _olc_evren(P, DV_ESIK, (ol["ti"].values, ol["sj"].values), kod, ol, rng)
        if kod == "S5":
            from scipy.stats import spearmanr
            s["doz_rho"] = float(spearmanr(sub["doz"], sub["fark"]).correlation)
        # çürütme
        c = {}
        f = sub.copy()
        srt = f.sort_values("fark", ascending=(yon < 0))
        c["ilk10_haric"] = _kisa(_ozet(srt.iloc[10:], yon, rng))
        ay_en = f["ay"].value_counts().idxmax()
        c["kalabalik_ay_haric"] = dict(ay=ay_en, n_ay=int((f["ay"] == ay_en).sum()), **_kisa(_ozet(f[f["ay"] != ay_en], yon, rng)))
        for hc in ("2013-17", "2018-22", "2023-26"):
            g = f[f["hucre"] != hc]
            if len(g) > 10:
                c[f"hucre_haric_{hc}"] = _kisa(_ozet(g, yon, rng))
        sb, subb, _ = _olc_evren(P, DV_B, (ol["ti"].values, ol["sj"].values), kod, ol, rng, plasebo=False)
        c["B_evreni"] = _kisa(sb)
        s["curutme"] = c
        s["karar"] = _karar(s, yon)
        s["kod"] = kod; s["ad"] = DT2_HIP[kod]["ad"]; s["yon"] = "yukari" if yon > 0 else "kacinma"
        sonuc[kod] = s
        sub[["sembol", "t", "giris_gunu", "r", "es_ort", "es_n", "fark", "sira", "hucre", "ay", "duz"]].to_csv(
            dt2_yol(f"denetim_olay_{kod}.csv"), index=False)
        LOG.info("%s: n=%d fark=%.4f [%.4f, %.4f] pl1=%s karar=%s (%.0f sn)", kod, s["n"], s["fark_ort"], s["ci_alt"],
                 s["ci_ust"], s["pl1"], s["karar"], time.time() - t0)
        json.dump(sonuc, open(dt2_yol("olc.json"), "w"), indent=1, ensure_ascii=False, default=float)


def _kisa(s):
    return {k: s[k] for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort", "ilk10_haric_isaret")}


# ---------------------------------------------------------------- 6) karşılaştırma (EN SON)
def dt2_karsilastir():
    olaylar = pickle.load(open(dt2_yol("olaylar.pkl"), "rb"))
    benim = json.load(open(dt2_yol("olc.json")))
    onun = json.load(open(os.path.join(REPO, "arastirma_cikti", "iz_ara", "iz_ara_t2_sonuc.json")))
    dog = json.load(open(dt2_yol("dogrula.json")))
    kar = {}
    for kod in DT2_HIP:
        a = pd.read_csv(os.path.join(AJAN, f"olay_{kod}.csv"))
        a["t"] = pd.to_datetime(a["t"])
        b = pd.read_csv(dt2_yol(f"denetim_olay_{kod}.csv")); b["t"] = pd.to_datetime(b["t"])
        hk = set(zip(olaylar[kod]["sembol"], olaylar[kod]["t"]))
        ak = set(zip(a["sembol"], a["t"])); bk = set(zip(b["sembol"], b["t"]))
        m = a.merge(b, on=["sembol", "t"], suffixes=("_a", "_b"))
        kar[kod] = dict(
            olcum_ortak=len(ak & bk), olcum_yalniz_ajan=len(ak - bk), olcum_yalniz_denetci=len(bk - ak),
            ajan_olcumu_denetci_ham_listede=len(ak & hk), ajan_olcumu_ham_listede_yok=len(ak - hk),
            ornek_yalniz_ajan=[(s, str(t.date())) for s, t in sorted(ak - bk)[:8]],
            ornek_yalniz_denetci=[(s, str(t.date())) for s, t in sorted(bk - ak)[:8]],
            ortak_r_kor=float(np.corrcoef(m["r_a"], m["r_b"])[0, 1]) if len(m) > 2 else None,
            ortak_r_mutlak_fark_medyan=float((m["r_a"] - m["r_b"]).abs().median()) if len(m) else None,
            ortak_fark_kor=float(np.corrcoef(m["fark_a"], m["fark_b"])[0, 1]) if len(m) > 2 else None,
            ortak_es_ort_mutlak_fark_medyan=float((m["es_ort_a"] - m["es_ort_b"]).abs().median()) if len(m) else None,
            ortak_esn_medyan_a=float(m["es_n_a"].median()) if len(m) else None,
            ortak_esn_medyan_b=float(m["es_n_b"].median()) if len(m) else None,
            ajan_dosya_fark_ort=float(a["fark"].mean()), ajan_dosya_n=int(len(a)),
        )
        o = next((x for x in onun.get("hipotez", []) if isinstance(x, dict) and x.get("kod") == kod), None)
        if o is None and isinstance(onun, dict):
            for v in onun.values():
                if isinstance(v, dict) and kod in v:
                    o = v[kod]; break
        kar[kod]["ajan_json"] = {k: o.get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p", "sira_ort",
                                                       "ilk10_pay", "ilk10_haric_isaret", "ters_hucre", "pl1", "pl2",
                                                       "doz_rho", "oneri_karar", "mutlak")} if isinstance(o, dict) else None
        kar[kod]["denetci"] = {k: benim[kod].get(k) for k in ("n", "fark_ort", "fark_medyan", "ci_alt", "ci_ust", "p",
                                                             "sira_ort", "ilk10_pay", "ilk10_haric_isaret", "ters_hucre",
                                                             "pl1", "pl2", "doz_rho", "karar", "sayim", "hucreler", "curutme")}
    json.dump(dict(dogrulama=dog, karsilastirma=kar, olay_ozet=json.load(open(dt2_yol("olay_ozet.json")))),
              open(JSON_OUT, "w"), indent=1, ensure_ascii=False, default=str)
    LOG.info("yazıldı: %s", JSON_OUT)


def dt2_main(arg):
    {"hazirla": dt2_hazirla, "sec": dt2_sec, "olay": dt2_olay, "dogrula": dt2_dogrula, "olc": dt2_olc,
     "karsilastir": dt2_karsilastir}[arg]()


if __name__ == "__main__":
    for a in (sys.argv[1:] or ["hazirla"]):
        if a == "hepsi":
            for b in ("hazirla", "sec", "olay", "dogrula", "olc"):
                dt2_main(b)
        else:
            dt2_main(a)
