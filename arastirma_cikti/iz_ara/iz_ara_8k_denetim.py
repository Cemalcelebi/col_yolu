# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 2 / K3 — 8-K MADDELERİ: BAĞIMSIZ DENETİM (8 Aralık 2026)

Ön kayıt: IZ_ARA_EK8_8K_MADDE_ON_KAYIT_2026-12-08.md + IZ_ARA_IS_TANIMI_2026-12-07.md.
Bu dosya ölçüm ajanının kodunu (iz_ara_8k.py), ortak cetvel modülünü (iz_ara_cetvel.py) ve
iz_ara_t2.py'yi ÇAĞIRMAZ; tanımlar ön kayıttan yeniden yazıldı.

Komutlar:
  python -I iz_ara_8k_denetim.py hazirla   # fiyat matrisleri + ölçü matrisleri (IA_SCR/k8_denetim/mat.npz)
  python -I iz_ara_8k_denetim.py olay      # N1, A3, A5 olayları (getiri okunmadan) + kimlik karşılaştırma
  python -I iz_ara_8k_denetim.py elle      # 25 olay ham SEC + ham fiyatla
  python -I iz_ara_8k_denetim.py kesme     # geleceğe bakma: 300 olayda T sonrası silinince
  python -I iz_ara_8k_denetim.py olc       # FARK, FARK_B, çürütme, PL1 (50)
  python -I iz_ara_8k_denetim.py karsilastir  # EN SON: ölçüm json'larıyla
Çakışma kapısı: önek d8_; yüklenirken bellekte aynı adlı nesne varsa durur.
"""
import sys, os, json, gzip, logging
_D8_ADLAR = ["d8_hazirla", "d8_olay", "d8_olc"]
for _a in _D8_ADLAR:
    if _a in globals():
        raise SystemExit("çakışma kapısı: bellekte " + _a + " var")
import numpy as np
import pandas as pd

D8_SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad"
D8_IA = D8_SCR + "/iz_ara"
D8_OUT = D8_IA + "/k8_denetim"
D8_FIYAT = D8_SCR + "/oneri_zemin/zemin_sonra_abd/fiyat_2013.pkl"
D8_SEC = D8_IA + "/veri/sec_bildirim.parquet"
D8_REPO = os.path.dirname(os.path.abspath(__file__))
D8_KESIK = pd.Timestamp("2026-08-31")
D8_ESIK = 200_000.0
D8_B = 5_000_000.0
D8_H = 60
D8_TEK = 60
D8_MINES = 15
os.makedirs(D8_OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.FileHandler(D8_OUT + "/denetim.log"), logging.StreamHandler()])
log = logging.getLogger("d8")
D8_PER = {"kesif": (pd.Timestamp("2013-01-01"), pd.Timestamp("2019-12-31")),
          "dogrulama": (pd.Timestamp("2020-01-01"), pd.Timestamp("2026-05-29"))}


# ---------------------------------------------------------------- hazırlık
def d8_ozellik(C, AC, O, H, L, V, nval0=None):
    """T kapanışına kadarki veriden ölçüler (nedensel; kesme testi bunu sınar)."""
    AO = O * (AC / C)
    valid = (V > 0) & (H > L) & np.isfinite(AC) & np.isfinite(O)
    DV = np.where(valid, C * V, np.nan)
    DV20 = pd.DataFrame(DV).rolling(20, min_periods=15).median().to_numpy()
    nval = np.cumsum(valid, axis=0)
    if nval0 is not None:
        nval = nval + nval0
    ACv = np.where(valid, AC, np.nan)
    ACf = pd.DataFrame(ACv).ffill().to_numpy()
    ret = ACf[1:] / ACf[:-1] - 1
    ret = np.vstack([np.full((1, ret.shape[1]), np.nan), ret])
    ret[~valid] = np.nan
    lr = np.log1p(ret)
    OYN = pd.DataFrame(lr).rolling(60, min_periods=40).std().to_numpy()
    MOM = np.full_like(ACf, np.nan)
    MOM[60:] = ACf[60:] / ACf[:-60] - 1
    U1 = (DV20 >= D8_ESIK) & (nval >= 120) & valid & np.isfinite(OYN) & np.isfinite(MOM)
    # kesitsel kovalar U1 içinde
    def kova(X, k):
        Xm = np.where(U1, X, np.nan)
        r = pd.DataFrame(Xm).rank(axis=1, pct=True).to_numpy()
        q = np.ceil(r * k)
        q[~U1] = np.nan
        return q
    qO, qM, qL = kova(OYN, 5), kova(MOM, 3), kova(DV20, 2)
    # TG (T kapanışında): getiri - U1 ortancası
    retU = np.where(U1, ret, np.nan)
    med = np.nanmedian(retU, axis=1)
    TG = ret - med[:, None]
    Vv = np.where(valid, V, np.nan)
    Vmed60 = pd.DataFrame(Vv).shift(1).rolling(60, min_periods=30).median().to_numpy()
    HK = Vv / Vmed60
    UY = np.where(valid, C >= (H + L) / 2, False)
    mx250 = pd.DataFrame(ACv).rolling(250, min_periods=120).max().to_numpy()
    DUS = np.full(ACf.shape, False)
    DUS[1:] = ACf[:-1] <= 0.60 * mx250[:-1]
    return dict(AO=AO, valid=valid, DV20=DV20, ACf=ACf, U1=U1, qO=qO, qM=qM, qL=qL, TG=TG, HK=HK, UY=UY, DUS=DUS)


def d8_hazirla():
    d = pd.read_pickle(D8_FIYAT)["veri"]
    sym = sorted(d.keys())
    cols = {}
    for c in ["Open", "High", "Low", "Close", "Adj Close", "Volume"]:
        cols[c] = pd.DataFrame({s: d[s][c] for s in sym})
    idx = cols["Close"].index
    idx = idx[idx <= D8_KESIK]
    M = {c: cols[c].reindex(idx).to_numpy(float) for c in cols}
    C, AC, O, H, L, V = M["Close"], M["Adj Close"], M["Open"], M["High"], M["Low"], M["Volume"]
    F = d8_ozellik(C, AC, O, H, L, V)
    AO, valid, DV20, ACf, U1, qO, qM, qL, TG, HK, UY, DUS = (F[k] for k in ["AO", "valid", "DV20", "ACf", "U1", "qO", "qM", "qL", "TG", "HK", "UY", "DUS"])
    # r60: giriş i+1 açılış, çıkış i+60 kapanış (giriş dahil 60. işlem günü)
    n = len(idx)
    R = np.full(ACf.shape, np.nan)
    SP = np.full(ACf.shape, False)
    rr = ACf[1:] / ACf[:-1]
    rr = np.vstack([np.full((1, rr.shape[1]), np.nan), rr])
    big = np.nan_to_num(rr, nan=0) > 3
    cs = np.cumsum(big, axis=0)
    gir_ok = np.full(ACf.shape, False)
    for i in range(n - D8_H):
        g, c = i + 1, i + D8_H
        ok = valid[g]
        gir_ok[i] = ok
        r = ACf[c] / AO[g] - 1
        sp = (cs[c] - cs[g - 1]) > 0  # pencere içinde (g..c) bir günde x3
        SP[i] = sp
        R[i] = np.where(ok & ~sp, r, np.nan)
    np.savez_compressed(D8_OUT + "/mat.npz", idx=idx.values.astype("datetime64[ns]"), sym=np.array(sym),
                        U1=U1, qO=qO, qM=qM, qL=qL, TG=TG, HK=HK, UY=UY, DUS=DUS, R=R, SP=SP,
                        gir_ok=gir_ok, DV20=DV20, valid=valid)
    log.info("hazırla: %d gün x %d sembol", n, len(sym))


def d8_yukle():
    z = np.load(D8_OUT + "/mat.npz", allow_pickle=False)
    return {k: z[k] for k in z.files}


# ---------------------------------------------------------------- olay
def d8_tepki(kabul, idx):
    """kabul (NY naive) -> T: 16:00'dan önce ve işlem günüyse o gün; değilse sonraki işlem günü."""
    once = (kabul.dt.hour < 16).to_numpy()
    gun = kabul.dt.normalize()
    pos = np.searchsorted(idx, gun.values.astype("datetime64[ns]"), side="left")
    ayni = (pos < len(idx)) & (idx[np.minimum(pos, len(idx) - 1)] == gun.values.astype("datetime64[ns]"))
    pos = np.where(once & ayni, pos, np.where(ayni, pos + 1, pos))
    return pos  # len(idx) => kesik ötesi


def d8_olay():
    M = d8_yukle()
    idx = pd.DatetimeIndex(M["idx"])
    sym = list(M["sym"]); sp = {s: j for j, s in enumerate(sym)}
    s = pd.read_parquet(D8_SEC)
    s8 = s[s["form"] == "8-K"].copy()
    say = {"8k_satir": int(len(s8)), "kabul_yok": int(s8["kabul_ny"].isna().sum())}
    s8 = s8[s8["kabul_ny"].notna()]
    s8 = s8[s8["sembol"].isin(sp)]
    say["panelde"] = int(len(s8))
    kab = s8["kabul_ny"].dt.tz_localize(None)
    s8["ti"] = d8_tepki(kab, idx.values)
    s8 = s8[(s8["ti"] >= 1) & (s8["ti"] < len(idx))]
    s8["si"] = s8["sembol"].map(sp)
    say["takvimde"] = int(len(s8))
    it = s8["items"].fillna("").str.split(",")
    s8["m302"] = it.apply(lambda x: "3.02" in x)
    s8["m202"] = it.apply(lambda x: "2.02" in x)
    ti, si = s8["ti"].to_numpy(), s8["si"].to_numpy()
    s8["TG"] = M["TG"][ti, si]; s8["HK"] = M["HK"][ti, si]; s8["UY"] = M["UY"][ti, si]
    s8["DUS"] = M["DUS"][ti, si]
    tanim = {
        "N1": s8["m302"],
        "A3": s8["m202"] & (s8["TG"] >= 0.10),
        "A5": s8["m202"] & (s8["TG"] >= 0.05) & (s8["HK"] >= 2) & s8["UY"].astype(bool),
    }
    ham, tek = {}, {}
    for k, m in tanim.items():
        e = s8[m][["sembol", "si", "ti", "accession", "kabul_ny", "items", "TG", "HK", "UY", "DUS"]]
        e = e.sort_values(["si", "ti", "kabul_ny"]).drop_duplicates(["si", "ti"])
        ham[k] = e
        keep, last = [], {}
        for r in e.itertuples():
            l = last.get(r.si)
            if l is None or r.ti - l >= D8_TEK:
                keep.append(True); last[r.si] = r.ti
            else:
                keep.append(False)
        tek[k] = e[np.array(keep, bool)].copy()
        say[k] = {"ham_sembol_gun": int(len(e)), "tekil": int(len(tek[k]))}
    pd.to_pickle({"ham": ham, "tek": tek, "say": say}, D8_OUT + "/olay.pkl")
    # kimlik karşılaştırma
    kim = pd.read_csv(D8_IA + "/k8/olay_kimlik.csv", parse_dates=["T"])
    kar = {}
    for k in tanim:
        a = set(zip(tek[k]["sembol"], idx[tek[k]["ti"].to_numpy()]))
        b = set(zip(kim.loc[kim.tanim == k, "sembol"], kim.loc[kim.tanim == k, "T"]))
        h = set(zip(ham[k]["sembol"], idx[ham[k]["ti"].to_numpy()]))
        kar[k] = {"denetci_tekil": len(a), "olcum_kimlik": len(b), "ortak": len(a & b),
                  "denetci_fazla": len(a - b), "olcum_fazla": len(b - a),
                  "olcum_fazla_denetci_hamda": len((b - a) & h),
                  "ornek_denetci_fazla": [f"{x[0]} {x[1].date()}" for x in sorted(a - b)[:8]],
                  "ornek_olcum_fazla": [f"{x[0]} {x[1].date()}" for x in sorted(b - a)[:8]]}
    say["kimlik"] = kar
    json.dump(say, open(D8_OUT + "/olay_say.json", "w"), ensure_ascii=False, indent=1, default=str)
    log.info(json.dumps(say, ensure_ascii=False, default=str))


# ---------------------------------------------------------------- ölçüm
def d8_kol(e, M, idx, kol, per):
    """olay satırlarını evren kolu + dönemle süz, giriş günü ekle."""
    ti, si = e["ti"].to_numpy(), e["si"].to_numpy()
    U1 = M["U1"][ti, si]
    dv = M["DV20"][ti, si]
    ev = U1 if kol == "U1" else (U1 & (dv < D8_B)) if kol == "U2" else (U1 & (dv >= D8_B))
    gi = ti + 1
    gok = gi < len(idx)
    gdate = np.where(gok, idx.values[np.minimum(gi, len(idx) - 1)], np.datetime64("NaT"))
    a, b = D8_PER[per]
    inper = (gdate >= np.datetime64(a)) & (gdate <= np.datetime64(b))
    out = e[ev & inper].copy()
    out["giris_gunu"] = gdate[ev & inper]
    return out, {"evren_disi": int((~ev & inper).sum()), "donemde": int(inper.sum())}


def d8_esler(M, ti, si, haric_ti_si, kol, uzak=None):
    """aynı gün, aynı OYN x MOM x LİK kovası; en az 15; düşürme LİK -> MOM."""
    U = M["U1"][ti]
    if kol == "U2":
        U = U & (M["DV20"][ti] < D8_B)
    elif kol == "B":
        U = U & (M["DV20"][ti] >= D8_B)
    Rr = M["R"][ti]
    ok = U & np.isfinite(Rr)
    ok[si] = False
    if haric_ti_si is not None:
        ok[haric_ti_si] = False
    o, m, l = M["qO"][ti], M["qM"][ti], M["qL"][ti]
    for duz, mask in ((0, (o == o[si]) & (m == m[si]) & (l == l[si])),
                      (1, (o == o[si]) & (m == m[si])), (2, (o == o[si]))):
        sel = ok & mask
        if sel.sum() >= D8_MINES:
            return Rr[sel], duz
    return None, 3


def d8_haric_mat(ham_e, n, ns):
    """olay günü + sonraki 59 gün içinde o hisse eş olamaz (son 60 günde olayı olan)."""
    X = np.zeros((n, ns), bool)
    for t, s in zip(ham_e["ti"].to_numpy(), ham_e["si"].to_numpy()):
        X[t:t + 60, s] = True
    return X


def d8_satirlar(e, M, idx, kol, X):
    rows, say = [], {"r_yok": 0, "es_yok": 0, "lik_dustu": 0, "mom_dustu": 0, "sicrama": 0, "giris_gecersiz": 0}
    for r in e.itertuples():
        ti, si = r.ti, r.si
        if ti + D8_H >= len(idx):
            say["r_yok"] += 1; continue
        rv = M["R"][ti, si]
        if not np.isfinite(rv):
            if not M["gir_ok"][ti, si]:
                say["giris_gecersiz"] += 1
            elif M["SP"][ti, si]:
                say["sicrama"] += 1
            else:
                say["r_yok"] += 1
            continue
        es, duz = d8_esler(M, ti, si, X[ti], kol)
        if es is None:
            say["es_yok"] += 1; continue
        if duz == 1: say["lik_dustu"] += 1
        if duz == 2: say["mom_dustu"] += 1
        sira = (np.sum(es < rv) + 0.5 * np.sum(es == rv)) / len(es) - 0.5
        rows.append(dict(sembol=r.sembol, si=si, ti=ti, T=idx[ti], giris_gunu=pd.Timestamp(r.giris_gunu),
                         r=rv, es_ort=es.mean(), es_n=len(es), fark=rv - es.mean(), sira=sira,
                         TG=r.TG, DUS=r.DUS))
    return pd.DataFrame(rows), say


def d8_boot(v, kume, B=2000, seed=20261208, trim=None):
    v = np.asarray(v, float); kume = np.asarray(kume)
    if len(v) == 0:
        return dict(n=0)
    u, inv = np.unique(kume, return_inverse=True)
    S = np.bincount(inv, weights=v); N = np.bincount(inv)
    rng = np.random.default_rng(seed)
    bs = np.empty(B)
    for b in range(B):
        k = rng.integers(0, len(u), len(u))
        bs[b] = S[k].sum() / N[k].sum()
    m = v.mean()
    p = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
    return dict(n=int(len(v)), ort=round(100 * m, 3), medyan=round(100 * np.median(v), 3),
                alt=round(100 * np.percentile(bs, 2.5), 3), ust=round(100 * np.percentile(bs, 97.5), 3),
                p_iki=round(min(1.0, p), 4), kume=int(len(u)))


def d8_ozet(df, yon, ekle=True):
    if len(df) == 0:
        return {"n": 0}
    ay = pd.DatetimeIndex(df["giris_gunu"]).to_period("M").astype(str)
    o = d8_boot(df["fark"].to_numpy(), ay)
    o["sira_ort"] = round(float(df["sira"].mean()), 4)
    o["olay_r_ort"] = round(100 * df["r"].mean(), 3)
    o["es_r_ort"] = round(100 * df["es_ort"].mean(), 3)
    o["olay_r_medyan"] = round(100 * df["r"].median(), 3)
    if ekle:
        f = df["fark"].to_numpy()
        srt = np.sort(f)
        top = srt[:10] if yon == "asagi" else srt[-10:]
        rest = srt[10:] if yon == "asagi" else srt[:-10]
        o["ilk10_haric_ort"] = round(100 * rest.mean(), 3)
        o["ilk10_pay"] = round(float(top.sum() / f.sum()), 3) if f.sum() != 0 else None
        yil = pd.DatetimeIndex(df["giris_gunu"]).year
        hc = {}
        for ad, (a, b) in {"2013-17": (2013, 2017), "2018-19": (2018, 2019), "2020-22": (2020, 2022),
                           "2023-26": (2023, 2026)}.items():
            m = (yil >= a) & (yil <= b)
            if m.sum():
                sub = df[m]
                hc[ad] = d8_boot(sub["fark"].to_numpy(), pd.DatetimeIndex(sub["giris_gunu"]).to_period("M").astype(str))
        o["hucreler"] = hc
    return o


def d8_ikiz(M, idx, ev, K8, esik_lo, esik_hi, dus=False):
    """FARK_B ikizleri: T +-10 (yoksa +-20), aynı OYN beşte biri, TG dilimde, +-2 günde 8-K yok, U1."""
    TG, U1, qO, R = M["TG"], M["U1"], M["qO"], M["R"]
    out = []
    say = {"pencere10": 0, "pencere20": 0, "yok": 0}
    for r in ev.itertuples():
        ti, si = r.ti, r.si
        q = qO[ti, si]
        got = None
        for w in (10, 20):
            a, b = max(0, ti - w), min(len(idx) - 1, ti + w)
            tg = TG[a:b + 1]
            m = U1[a:b + 1] & (qO[a:b + 1] == q) & (tg >= esik_lo) & (tg < esik_hi) & ~K8[a:b + 1] & np.isfinite(R[a:b + 1])
            if dus:
                m &= M["DUS"][a:b + 1]
            m[ti - a, si] = False
            if m.sum() >= 10:
                got = (R[a:b + 1][m], w); break
        if got is None:
            say["yok"] += 1; out.append(np.nan); continue
        say["pencere%d" % got[1]] += 1
        out.append(r.r - got[0].mean())
    return np.array(out), say


def d8_pl1(e_df, M, idx, kol, X, yon, tekrar=50, seed=11):
    rng = np.random.default_rng(seed)
    U1 = M["U1"]
    res = []
    for t in range(tekrar):
        rows = []
        for r in e_df.itertuples():
            ti = r.ti
            U = U1[ti].copy()
            if kol == "U2":
                U &= M["DV20"][ti] < D8_B
            cand = np.where(U & ~X[ti] & np.isfinite(M["R"][ti]))[0]
            if len(cand) == 0:
                continue
            s = rng.choice(cand)
            es, duz = d8_esler(M, ti, s, X[ti], kol)
            if es is None:
                continue
            rows.append((M["R"][ti, s] - es.mean(), r.giris_gunu))
        f = np.array([x[0] for x in rows]); ay = pd.DatetimeIndex([x[1] for x in rows]).to_period("M").astype(str)
        b = d8_boot(f, ay, B=500, seed=1000 + t)
        res.append(b)
    alt = np.array([x["alt"] for x in res]); ust = np.array([x["ust"] for x in res]); ort = np.array([x["ort"] for x in res])
    pay = float((ust < 0).mean()) if yon == "asagi" else float((alt > 0).mean())
    return {"tekrar": tekrar, "yanlis_anlamli_pay": round(pay, 3), "yanlilik_puan": round(float(ort.mean()), 3),
            "pay_ters_yon": round(float((alt > 0).mean() if yon == "asagi" else (ust < 0).mean()), 3),
            "temiz": bool(pay <= 0.10 and abs(ort.mean()) <= 0.5)}


def d8_ayni_sirket(df, M, idx, kol, X, seed=33):
    """N1 bilgi: aynı şirket, olaydan >= 250 gün önce ve >= 250 gün sonra rastgele gün."""
    rng = np.random.default_rng(seed)
    out = {"once": [], "sonra": []}
    n = len(idx)
    for r in df.itertuples():
        for yon, rngs in (("once", (0, r.ti - 250)), ("sonra", (r.ti + 250, n - D8_H - 1))):
            a, b = rngs
            if b <= a:
                continue
            gun = np.arange(a, b + 1)
            gun = gun[M["U1"][gun, r.si] & np.isfinite(M["R"][gun, r.si])]
            if kol == "U2":
                gun = gun[M["DV20"][gun, r.si] < D8_B]
            if len(gun) == 0:
                continue
            g = rng.choice(gun)
            es, _ = d8_esler(M, g, r.si, X[g], kol)
            if es is None:
                continue
            out[yon].append((M["R"][g, r.si] - es.mean(), idx[g + 1]))
    res = {}
    for yon, v in out.items():
        if v:
            f = np.array([x[0] for x in v]); ay = pd.DatetimeIndex([x[1] for x in v]).to_period("M").astype(str)
            res[yon] = d8_boot(f, ay)
    return res


def d8_olc():
    M = d8_yukle()
    idx = pd.DatetimeIndex(M["idx"])
    n, ns = M["R"].shape
    O = pd.read_pickle(D8_OUT + "/olay.pkl")
    # +-2 günde herhangi 8-K (8-K / 8-K/A) matrisi
    s = pd.read_parquet(D8_SEC)
    sym = list(M["sym"]); sp = {x: j for j, x in enumerate(sym)}
    k8 = s[s["form"].isin(["8-K", "8-K/A"]) & s["kabul_ny"].notna() & s["sembol"].isin(sp)]
    ti = d8_tepki(k8["kabul_ny"].dt.tz_localize(None), idx.values)
    sk = k8["sembol"].map(sp).to_numpy()
    m = ti < n
    K = np.zeros((n, ns), bool)
    K[ti[m], sk[m]] = True
    K8 = K.copy()
    for dlt in (1, 2):
        K8[dlt:] |= K[:-dlt]; K8[:-dlt] |= K[dlt:]
    sonuc = {}
    for tan, yon in (("N1", "asagi"), ("A3", "yukari"), ("A5", "yukari")):
        X = d8_haric_mat(O["ham"][tan], n, ns)
        kollar = ("U1", "U2") if tan == "N1" else ("U1",)
        for kol in kollar + (("B",) if tan == "A3" else ()):
            for per in ("kesif", "dogrulama"):
                e, sy = d8_kol(O["tek"][tan], M, idx, kol, per)
                df, sy2 = d8_satirlar(e, M, idx, kol, X)
                sy.update(sy2)
                key = f"{tan}_{kol}_{per}"
                o = d8_ozet(df, yon)
                o["sayim"] = sy
                if tan in ("A3", "A5") and kol == "U1" and len(df):
                    lo, hi = (0.10, np.inf) if tan == "A3" else (None, None)
                    if tan == "A5":
                        # A5: +%5..+%10 ya da >= +%10 hangisindeyse
                        fb = np.full(len(df), np.nan); syb = {"pencere10": 0, "pencere20": 0, "yok": 0}
                        for lo_, hi_ in ((0.05, 0.10), (0.10, np.inf)):
                            mm = (df["TG"] >= lo_) & (df["TG"] < hi_)
                            if mm.sum():
                                f_, s_ = d8_ikiz(M, idx, df[mm], K8, lo_, hi_)
                                fb[mm.to_numpy()] = f_
                                for kk in syb: syb[kk] += s_[kk]
                    else:
                        fb, syb = d8_ikiz(M, idx, df, K8, lo, hi)
                    mm = np.isfinite(fb)
                    ay = pd.DatetimeIndex(df["giris_gunu"][mm]).to_period("M").astype(str)
                    o["FARK_B"] = d8_boot(fb[mm], ay); o["FARK_B"]["sayim"] = syb
                # çürütmeler
                if tan == "N1" and len(df):
                    f = df.copy()
                    ay = pd.DatetimeIndex(f["giris_gunu"]).to_period("M").astype(str)
                    kal = ay.value_counts().idxmax()
                    g = f[ay != kal]
                    o["cur_kalabalik_ay_haric"] = {"ay": kal, **d8_boot(g["fark"], pd.DatetimeIndex(g["giris_gunu"]).to_period("M").astype(str))}
                    o["cur_sirket_kumeli"] = d8_boot(f["fark"], f["sembol"])
                    o["cur_ayni_sirket_250"] = d8_ayni_sirket(f, M, idx, kol, X)
                if tan == "A3" and len(df):
                    f = df["fark"].to_numpy()
                    lo, hi = np.percentile(f, [1, 99])
                    mm = (f >= lo) & (f <= hi)
                    ay = pd.DatetimeIndex(df["giris_gunu"]).to_period("M").astype(str)
                    o["cur_kirpilmis_1"] = d8_boot(f[mm], ay[mm])
                sonuc[key] = o
                df.to_pickle(D8_OUT + f"/satir_{key}.pkl")
                log.info("%s %s", key, json.dumps({k: v for k, v in o.items() if k != "hucreler"}, ensure_ascii=False, default=str))
        # PL1 (50) N1_U1, A3_U1; iki dönem
        if tan in ("N1", "A3"):
            for per in ("kesif", "dogrulama"):
                df = pd.read_pickle(D8_OUT + f"/satir_{tan}_U1_{per}.pkl")
                sonuc[f"PL1_{tan}_U1_{per}"] = d8_pl1(df, M, idx, "U1", X, yon)
                log.info("PL1 %s %s %s", tan, per, sonuc[f"PL1_{tan}_U1_{per}"])
    json.dump(sonuc, open(D8_OUT + "/olc.json", "w"), ensure_ascii=False, indent=1, default=str)


# ---------------------------------------------------------------- ham fiyat matrisi (kesme / elle)
def d8_ham_mat():
    d = pd.read_pickle(D8_FIYAT)["veri"]
    sym = sorted(d.keys())
    cols = {c: pd.DataFrame({s: d[s][c] for s in sym}) for c in ["Open", "High", "Low", "Close", "Adj Close", "Volume"]}
    idx = cols["Close"].index
    idx = idx[idx <= D8_KESIK]
    return d, sym, idx, {c: cols[c].reindex(idx).to_numpy(float) for c in cols}


def d8_kesme(n_olay=300, seed=8):
    """T'den sonraki satırlar silinince (yalnız T'ye kadarki veri) tanım, TG, HK, ÜY, DÜŞMÜŞ, U1 ve kovalar aynı mı."""
    M = d8_yukle()
    O = pd.read_pickle(D8_OUT + "/olay.pkl")
    d, sym, idx, H = d8_ham_mat()
    s = pd.read_parquet(D8_SEC)
    rng = np.random.default_rng(seed)
    hav = pd.concat([O["tek"][k].assign(tanim=k) for k in ("N1", "A3", "A5")])
    hav = hav[hav["ti"] >= 520]
    sec = hav.iloc[rng.choice(len(hav), n_olay, replace=False)]
    valid_full = M["valid"]
    fark = {"TG": 0, "HK": 0, "UY": 0, "DUS": 0, "U1": 0, "qO": 0, "qM": 0, "qL": 0, "T": 0, "tanim": 0}
    detay = []
    for r in sec.itertuples():
        ti, si = r.ti, r.si
        a = ti - 519
        sl = {c: H[c][a:ti + 1] for c in H}  # T'den sonrası YOK
        nval0 = valid_full[:a].sum(axis=0)
        F = d8_ozellik(sl["Close"], sl["Adj Close"], sl["Open"], sl["High"], sl["Low"], sl["Volume"], nval0=nval0)
        def es(x, y):
            return (np.isnan(x) and np.isnan(y)) or (x == y) or (np.isfinite(x) and np.isfinite(y) and abs(x - y) < 1e-9)
        row = {"tanim": r.tanim, "sembol": r.sembol, "T": str(idx[ti].date())}
        for k in ("TG", "HK", "qO", "qM", "qL", "DV20"):
            x, y = float(F[k][-1, si]), float(M[k][ti, si])
            if k != "DV20" and not es(x, y):
                fark[k] += 1
        for k in ("UY", "DUS", "U1"):
            if bool(F[k][-1, si]) != bool(M[k][ti, si]):
                fark[k] += 1
        # kovalar bütün kesitte aynı mı (olayın eşleri dahil)
        for k in ("qO", "qM", "qL"):
            x, y = F[k][-1], M[k][ti]
            row["kesit_" + k + "_fark"] = int(np.sum(~((x == y) | (np.isnan(x) & np.isnan(y)))))
        # tepki günü: takvim T'de kesik
        sub = s[(s["accession"] == r.accession) & (s["form"] == "8-K")]
        tk = d8_tepki(sub["kabul_ny"].dt.tz_localize(None), idx.values[:ti + 1])
        if not (len(tk) and tk[0] == ti):
            fark["T"] += 1
        tg, hk, uy = F["TG"][-1, si], F["HK"][-1, si], bool(F["UY"][-1, si])
        it = str(sub["items"].iloc[0]).split(",")
        ok = {"N1": "3.02" in it, "A3": ("2.02" in it) and tg >= 0.10,
              "A5": ("2.02" in it) and tg >= 0.05 and hk >= 2 and uy}[r.tanim]
        if not ok:
            fark["tanim"] += 1
        detay.append(row)
    kesit = {k: int(sum(x["kesit_" + k + "_fark"] for x in detay)) for k in ("qO", "qM", "qL")}
    out = {"olay": n_olay, "fark": fark, "kesit_kova_fark_toplam": kesit,
           "tanim_dagilim": sec["tanim"].value_counts().to_dict()}
    # sızıntılı kopya: T+1 satırı eklenirse TG / kova değişmeli mi? (denetimin gücü) -> T+5'e kadar veri ile HK / TG sabit kalır mı
    json.dump(out, open(D8_OUT + "/kesme.json", "w"), ensure_ascii=False, indent=1)
    log.info("kesme %s", out)


def d8_elle(n=25, seed=25):
    """25 olay: ham SEC JSON (accession, acceptanceDateTime UTC, form, items) + ham fiyat (TG, giriş)."""
    M = d8_yukle()
    O = pd.read_pickle(D8_OUT + "/olay.pkl")
    d = pd.read_pickle(D8_FIYAT)["veri"]
    idx = pd.DatetimeIndex(M["idx"])
    rng = np.random.default_rng(seed)
    parca = []
    for k, m in (("N1", 9), ("A3", 8), ("A5", 8)):
        e = O["tek"][k]
        e = e[M["U1"][e["ti"].to_numpy(), e["si"].to_numpy()]]
        parca.append(e.iloc[rng.choice(len(e), m, replace=False)].assign(tanim=k))
    sec = pd.concat(parca)
    s = pd.read_parquet(D8_SEC)
    sonuc = []
    for r in sec.itertuples():
        cik = int(s.loc[s["accession"] == r.accession, "cik"].iloc[0])
        bul = None
        import glob
        for f in sorted(glob.glob(D8_IA + f"/veri/sec_ham/CIK{cik:010d}*.json.gz")):
            j = json.load(gzip.open(f))
            rec = j.get("filings", {}).get("recent", j)
            acc = rec.get("accessionNumber", [])
            if r.accession in acc:
                i = acc.index(r.accession)
                bul = {k2: rec[k2][i] for k2 in ("form", "filingDate", "acceptanceDateTime", "items")}
                break
        row = {"tanim": r.tanim, "sembol": r.sembol, "accession": r.accession, "ham": bul}
        if bul is None:
            row["sonuc"] = "HAM BULUNAMADI"; sonuc.append(row); continue
        utc = pd.Timestamp(bul["acceptanceDateTime"])
        if utc.tzinfo is None:
            utc = utc.tz_localize("UTC")
        ny = utc.tz_convert("America/New_York").tz_localize(None)
        x = d[r.sembol]
        x = x[x.index <= D8_KESIK]
        gunler = x.index  # sembolün kendi işlem günleri
        cal = idx
        gun = ny.normalize()
        if ny.hour < 16 and gun in cal:
            T = gun
        else:
            T = cal[cal > gun][0]
        # TG: AC(T)/AC(önceki geçerli bar) - 1 - o gün U1 ortancası (ortanca matristen; tek kesitsel girdi)
        val = (x["Volume"] > 0) & (x["High"] > x["Low"])
        xv = x[val]
        once = xv[xv.index < T]
        tg_ham = x.loc[T, "Adj Close"] / once["Adj Close"].iloc[-1] - 1
        ti = idx.get_loc(T)
        med = tg_ham - M["TG"][ti, r.si]  # ortanca (matris) = ham getiri - TG
        tgi = M["TG"][ti, r.si]
        gir = cal[cal > T][0]
        ao = x.loc[gir, "Open"] * x.loc[gir, "Adj Close"] / x.loc[gir, "Close"]
        items = (bul.get("items") or "").split(",")
        hk = x.loc[T, "Volume"] / x["Volume"].where(val).loc[:T].iloc[:-1].tail(60).median() if r.tanim == "A5" else None
        uy = bool(x.loc[T, "Close"] >= (x.loc[T, "High"] + x.loc[T, "Low"]) / 2)
        kosul = {"N1": "3.02" in items, "A3": "2.02" in items and tgi >= 0.10,
                 "A5": "2.02" in items and tgi >= 0.05 and (hk or 0) >= 2 and uy}[r.tanim]
        row.update({"kabul_ny": str(ny), "T_ham": str(T.date()), "T_kod": str(idx[r.ti].date()),
                    "T_ayni": bool(T == idx[r.ti]), "form_8K": bul["form"] == "8-K",
                    "tg_ham_getiri": round(float(tg_ham), 5), "U1_ortanca": round(float(med), 5), "TG": round(float(tgi), 5),
                    "TG_kod": round(float(r.TG), 5), "HK_ham": None if hk is None else round(float(hk), 3), "UY": uy,
                    "giris_gunu": str(gir.date()), "giris_AO": round(float(ao), 4),
                    "giris_sembolde_islem": bool(gir in gunler), "kosul_tutuyor": bool(kosul)})
        row["sonuc"] = "TUTTU" if (row["T_ayni"] and row["form_8K"] and kosul) else "TUTMADI"
        sonuc.append(row)
    json.dump(sonuc, open(D8_OUT + "/elle.json", "w"), ensure_ascii=False, indent=1, default=str)
    log.info("elle: %d / %d tuttu", sum(x["sonuc"] == "TUTTU" for x in sonuc), len(sonuc))


def d8_karsilastir():
    """EN SON adım: ölçüm ajanının json'ları (kesif + sonuc) ile denetçinin sayıları."""
    olc = json.load(open(D8_OUT + "/olc.json"))
    K = {v["kod"]: v for v in json.load(open(D8_REPO + "/iz_ara_8k_kesif.json"))["hipotez"]}
    S = {v["kod"]: v for v in json.load(open(D8_REPO + "/iz_ara_8k_sonuc.json"))["karar"]}
    kar = {}
    for h in ["N1_U1", "N1_U2", "A3_U1", "A5_U1"]:
        for per, src in (("kesif", K), ("dogrulama", S)):
            m, o = olc[f"{h}_{per}"], src[h]
            r = {"denetci": {k: m[k] for k in ("n", "ort", "alt", "ust", "medyan")},
                 "olcum": {"n": o["n"], "ort": round(100 * o["fark_ort"], 3), "alt": round(100 * o["ci_alt"], 3),
                           "ust": round(100 * o["ci_ust"], 3), "medyan": round(100 * o["fark_medyan"], 3)},
                 "olcum_etiket": o.get("kesif_etiket") or o.get("etiket")}
            if "FARK_B" in m:
                fb = o["fark_b"]
                r["FARK_B"] = {"denetci": {k: m["FARK_B"][k] for k in ("n", "ort", "alt", "ust")},
                               "olcum": {"n": fb["olcululen"], "ort": round(100 * fb["fark_b_ort"], 3),
                                         "alt": round(100 * fb["ci_alt"], 3), "ust": round(100 * fb["ci_ust"], 3)}}
            kar[f"{h}_{per}"] = r
    json.dump(kar, open(D8_OUT + "/karsilastir.json", "w"), ensure_ascii=False, indent=1)
    for k, v in kar.items():
        log.info("%s %s", k, v)


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else ""
    {"hazirla": d8_hazirla, "olay": d8_olay, "olc": d8_olc, "kesme": d8_kesme, "elle": d8_elle, "karsilastir": d8_karsilastir}.get(k, lambda: print(__doc__))()
