# -*- coding: utf-8 -*-
"""İZ ARAMA DEVRİ 1e — 'SMA üstüne boşluklu açılış' BAĞIMSIZ DENETİMİ.

Ön kayıt: arastirma_cikti/iz_ara/IZ_ARA_EK4_GAP_SMA_ON_KAYIT_2026-12-08.md
Bu kod ölçüm ajanının kodunu / raporunu / ortak cetvelini KULLANMAZ; tanımları
ön kayıttan yeniden yazar. Komutlar:
  python -I iz_ara_gap_denetim.py bbio      # BBIO bilinen cevap kapısı
  python -I iz_ara_gap_denetim.py panel     # ham panelden gün-hisse tablosu
  python -I iz_ara_gap_denetim.py kos       # olay, eş, M2r, çürütme, plasebo
  python -I iz_ara_gap_denetim.py kiyas     # kimlik kopyası + (EN SON) sonuç json kıyası
Ara dosyalar: <scratchpad>/iz_ara/gap_denetim/
"""
import os, sys, json, pickle, logging, time
import numpy as np
import pandas as pd

for _ad in ("gd_",):
    pass  # çakışma kapısı: bu modül yalnız gd_ önekli ad tanımlar
_ONCEKI = set(globals())

SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad"
GD_OUT = os.path.join(SCR, "iz_ara", "gap_denetim")
GD_GAP = os.path.join(SCR, "iz_ara", "gap")
GD_ABD = os.path.join(SCR, "oneri_zemin", "zemin_sonra_abd", "fiyat_2013.pkl")
GD_AVR = "/tmp/veri/V_AVR.pkl"
GD_EYLEM = os.path.join(SCR, "iz_ara", "veri", "eylem.parquet")
GD_REPO = os.path.dirname(os.path.abspath(__file__))
GD_KESIK = pd.Timestamp("2026-08-31")
GD_NS = (200, 50, 20)
GD_GAPMIN = 0.01
GD_LIQ = 1e6
GD_UF = 15
GD_REPS = 2000
GD_SEED = 20261208

os.makedirs(GD_OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.StreamHandler(sys.stdout),
                              logging.FileHandler(os.path.join(GD_OUT, "denetim.log"))])
gd_log = logging.getLogger("gd")


# ---------------------------------------------------------------- tanımlar
def gd_seri(df, pazar):
    """Geçerli barlar (V>0, H>L), düzeltilmiş AO / AC, işlem değeri, fiyat >= 1 sütunu."""
    df = df[df.index <= GD_KESIK]
    df = df.dropna(subset=["Open", "High", "Low", "Close", "Volume"])
    df = df[(df["Volume"] > 0) & (df["High"] > df["Low"])]
    if pazar == "ABD":
        ac = df["Adj Close"].to_numpy(float)
        cl = df["Close"].to_numpy(float)
        f = ac / cl
        ao = df["Open"].to_numpy(float) * f
        dv = cl * df["Volume"].to_numpy(float)
        px = cl
    else:  # V_AVR: Yahoo düzeltilmiş OHLC (Adj Close yok); işlem değeri Kur ile EUR
        ac = df["Close"].to_numpy(float)
        cl = ac
        ao = df["Open"].to_numpy(float)
        dv = cl * df["Volume"].to_numpy(float) * df["Kur"].to_numpy(float)
        px = cl
    ok = np.isfinite(ac) & np.isfinite(ao) & (ac > 0) & (ao > 0)
    return (df.index[ok].values.astype("datetime64[D]"), ao[ok], ac[ok], dv[ok], px[ok],
            df["Volume"].to_numpy(float)[ok], cl[ok])


def gd_sma(ac, N):
    """sma[i] = ortalama(ac[i-N .. i-1]) = SMA_N(t-1); i < N için nan."""
    n = len(ac)
    out = np.full(n, np.nan)
    if n > N:
        cs = np.concatenate([[0.0], np.cumsum(ac)])
        i = np.arange(N, n)
        out[N:] = (cs[i] - cs[i - N]) / N
    return out


def gd_ozellik(tar, ao, ac, dv, px):
    """Her bar i (= gün t) için yalnız t-1'e kadarki veriden kurulan alanlar + t'deki açılış."""
    n = len(ac)
    prev = np.full(n, np.nan); prev[1:] = ac[:-1]
    g = ao / prev - 1.0
    out = {"g": g}
    for N in GD_NS:
        s = gd_sma(ac, N)
        out[f"sma{N}"] = s
        out[f"d{N}"] = prev / s - 1.0
        out[f"A{N}"] = (prev < s) & (g >= GD_GAPMIN) & (ao > s)
    dvs = pd.Series(dv)
    med20 = dvs.rolling(20, min_periods=20).median().shift(1).to_numpy()
    pxp = np.full(n, np.nan); pxp[1:] = px[:-1]
    out["liq"] = (med20 >= GD_LIQ) & (pxp >= 1.0)
    out["dv20"] = med20
    lr = np.full(n, np.nan); lr[1:] = np.log(ac[1:] / ac[:-1])
    s60 = pd.Series(lr).rolling(60, min_periods=60).std().shift(1).to_numpy()
    out["s60"] = s60
    # giriş t+1 açılış; çıkış t+15 kapanış; t+16. geçerli bar şartı
    z = np.full(n, np.nan); r = np.full(n, np.nan)
    if n > 16:
        i = np.arange(0, n - 16)
        r[i] = ac[i + 15] / ao[i + 1] - 1.0
        z[i] = np.log(ac[i + 15] / ao[i + 1]) / (s60[i] * np.sqrt(GD_UF))
    out["r"] = r; out["z"] = z
    return out


def gd_bbio():
    p = os.path.join(GD_GAP, "bbio.csv")
    df = pd.read_csv(p, parse_dates=["Date"]).set_index("Date")
    df = df[(df["Volume"] > 0) & (df["High"] > df["Low"])]
    ac = df["Close"].to_numpy(float); ao = df["Open"].to_numpy(float)
    tar = df.index.values.astype("datetime64[D]")
    sonuc = {}
    for gun in ("2026-10-30", "2026-10-15"):
        i = int(np.where(tar == np.datetime64(gun))[0][0])
        satir = {"onceki_kapanis": ac[i - 1], "acilis": ao[i], "kapanis": ac[i],
                 "bosluk": ao[i] / ac[i - 1] - 1}
        for N in GD_NS:
            s = gd_sma(ac, N)[i]
            g = ao[i] / ac[i - 1] - 1
            satir[f"sma{N}"] = s
            satir[f"A{N}"] = bool(ac[i - 1] < s and g >= GD_GAPMIN and ao[i] > s)
            satir[f"K{N}"] = bool(g >= GD_GAPMIN and ao[i] <= s and ac[i] > s)
        sonuc[gun] = satir
    beklenen = {("2026-10-30", "A200"): True, ("2026-10-30", "A50"): False,
                ("2026-10-30", "A20"): False, ("2026-10-15", "K20"): True,
                ("2026-10-15", "A20"): False}
    tut = {f"{g}_{k}": sonuc[g][k] == v for (g, k), v in beklenen.items()}
    sonuc["kapi"] = tut
    sonuc["gecti"] = all(tut.values())
    gd_log.info("BBIO: %s", json.dumps(sonuc, default=float, indent=1))
    json.dump(sonuc, open(os.path.join(GD_OUT, "bbio.json"), "w"), default=float, indent=1)
    return sonuc


# ---------------------------------------------------------------- panel
def gd_panel():
    t0 = time.time()
    satirlar = []
    buyuk = []  # |g| > %40 günler (bütün geçerli barlar, likidite şartsız)
    kaynak = [("ABD", pickle.load(open(GD_ABD, "rb"))["veri"]),
              ("AVR", pickle.load(open(GD_AVR, "rb")))]
    sid = 0
    semb = []
    for pazar, sozluk in kaynak:
        for s, df in sozluk.items():
            tar, ao, ac, dv, px, vol, cl = gd_seri(df, pazar)
            if len(ac) < 62:
                continue
            o = gd_ozellik(tar, ao, ac, dv, px)
            n = len(ac)
            anyA = o["A200"] | o["A50"] | o["A20"]
            # o gün ve önceki 15 geçerli barda herhangi bir A (ham) olayı
            cs = np.concatenate([[0], np.cumsum(anyA.astype(int))])
            ii = np.arange(n)
            anyA15 = (cs[ii + 1] - cs[np.maximum(ii - 15, 0)]) > 0
            # büyük boşluklar
            gg = o["g"]
            k = np.where(np.abs(gg) > 0.40)[0]
            for j in k:
                buyuk.append((pazar, s, str(tar[j]), float(gg[j]), float(vol[j]),
                              float(np.nanmedian(vol[max(0, j - 20):j])) if j > 0 else np.nan,
                              float(ac[j + 1] / ao[j] - 1) if j + 1 < n else np.nan,
                              float(ac[j] / ao[j] - 1), bool(o["liq"][j]),
                              bool(o["A200"][j]), bool(o["A50"][j]), bool(o["A20"][j])))
            m = np.arange(n) >= 61
            d = pd.DataFrame({
                "sid": np.int32(sid), "pz": np.int8(0 if pazar == "ABD" else 1),
                "i": ii[m].astype(np.int32), "tar": tar[m],
                "g": o["g"][m].astype(np.float32),
                "liq": o["liq"][m], "s60": o["s60"][m],
                "z": o["z"][m], "r": o["r"][m].astype(np.float32),
                "anyA15": anyA15[m], "dv20": o["dv20"][m].astype(np.float32),
            })
            for N in GD_NS:
                d[f"d{N}"] = o[f"d{N}"][m].astype(np.float32)
                d[f"A{N}"] = o[f"A{N}"][m]
            satirlar.append(d)
            semb.append((sid, pazar, s))
            sid += 1
    P = pd.concat(satirlar, ignore_index=True)
    P.to_pickle(os.path.join(GD_OUT, "panel.pkl"))
    pd.DataFrame(semb, columns=["sid", "pazar", "sembol"]).to_csv(os.path.join(GD_OUT, "sembol.csv"), index=False)
    B = pd.DataFrame(buyuk, columns=["pazar", "sembol", "t", "g", "hacim_t", "hacim_onceki20_ort",
                                     "ertesi_kapanis_acilisa", "gun_ici", "liq", "A200", "A50", "A20"])
    B.to_csv(os.path.join(GD_OUT, "buyuk_bosluk.csv"), index=False)
    gd_log.info("panel: %d satır, %d hisse, |g|>%%40: %d gün, %.0f sn", len(P), sid, len(B), time.time() - t0)


# ---------------------------------------------------------------- ölçüm
def gd_hucre(pz, yil):
    if pz == 0:
        return np.where(yil <= 2017, "ABD 2014-17", np.where(yil <= 2022, "ABD 2018-22", "ABD 2023-26"))
    return np.where(yil <= 2019, "AVR 2016-19", np.where(yil <= 2022, "AVR 2020-22", "AVR 2023-26"))


def gd_donem(P):
    y = P["tar"].dt.year if hasattr(P["tar"], "dt") else pd.DatetimeIndex(P["tar"]).year
    y = np.asarray(y)
    return ((P["pz"].to_numpy() == 0) & (y >= 2014)) | ((P["pz"].to_numpy() == 1) & (y >= 2016))


def gd_quintile(P):
    """s60 beşte biri: aynı pazar, aynı gün, likit ve s60'ı olan hisseler içinde."""
    q = np.full(len(P), -1, np.int8)
    m = P["liq"].to_numpy() & np.isfinite(P["s60"].to_numpy()) & (P["s60"].to_numpy() > 0)
    sub = P.loc[m, ["pz", "tar", "s60"]]
    rk = sub.groupby(["pz", "tar"])["s60"].rank(method="first", pct=True).to_numpy()
    q[m] = np.minimum((rk * 5 - 1e-9).astype(int), 4)
    return q


def gd_dbin(d):
    return np.where(d >= -0.05, 0, np.where(d >= -0.10, 1, 2)).astype(np.int8)


class GdHavuz:
    """Eş havuzu: (pazar, gün, q, dbin) grupları; sıralı z ile vektörel sıra sorgusu."""

    def __init__(self, tarnum, pz, q, db, z, r, sid):
        self.K = 1e4
        k_full = ((tarnum.astype(np.int64) * 2 + pz) * 5 + q) * 3 + db
        k_q = (tarnum.astype(np.int64) * 2 + pz) * 5 + q
        self.full = self._kur(k_full, z, r, sid)
        self.qq = self._kur(k_q, z, r, sid)

    def _kur(self, k, z, r, sid):
        u, gid = np.unique(k, return_inverse=True)
        zc = np.clip(z, -999, 999)
        o = np.lexsort((zc, gid))
        gid_s = gid[o]
        comb = gid_s * self.K + zc[o]
        bas = np.searchsorted(gid_s, np.arange(len(u)), "left")
        son = np.searchsorted(gid_s, np.arange(len(u)), "right")
        rsum = np.concatenate([[0.0], np.cumsum(r[o].astype(float))])
        return {"u": u, "comb": comb, "bas": bas, "son": son, "rsum": rsum,
                "sid": sid[o], "zs": zc[o]}

    def _say(self, H, k, z):
        """grup anahtarı k için: n, z'den küçük sayısı, eşit sayısı, r toplamı."""
        j = np.searchsorted(H["u"], k)
        j = np.minimum(j, len(H["u"]) - 1)
        var = H["u"][j] == k
        zc = np.clip(z, -999, 999)
        bas = H["bas"][j]; son = H["son"][j]
        lt = np.searchsorted(H["comb"], j * self.K + zc, "left") - bas
        le = np.searchsorted(H["comb"], j * self.K + zc, "right") - bas
        n = son - bas
        rs = H["rsum"][son] - H["rsum"][bas]
        n = np.where(var, n, 0); lt = np.where(var, lt, 0); le = np.where(var, le, 0); rs = np.where(var, rs, 0.0)
        return n, lt, le - lt, rs

    def sira(self, tarnum, pz, q, db, z):
        """Ön kayıt gevşetme sırası: tam -> uzaklık dilimi yok -> komşu oynaklık dilimleri."""
        base = (tarnum.astype(np.int64) * 2 + pz)
        n1, lt1, eq1, r1 = self._say(self.full, ((base * 5 + q) * 3 + db), z)
        n2, lt2, eq2, r2 = self._say(self.qq, base * 5 + q, z)
        n3 = n2.copy(); lt3 = lt2.copy(); eq3 = eq2.copy(); r3 = r2.copy()
        for dq in (-1, 1):
            qq = q + dq
            ok = (qq >= 0) & (qq <= 4)
            a, b, c, d = self._say(self.qq, base * 5 + np.clip(qq, 0, 4), z)
            n3 += np.where(ok, a, 0); lt3 += np.where(ok, b, 0); eq3 += np.where(ok, c, 0); r3 += np.where(ok, d, 0)
        kad = np.where(n1 >= 5, 0, np.where(n2 >= 5, 1, np.where(n3 >= 5, 2, 3)))
        n = np.choose(np.minimum(kad, 2), [n1, n2, n3])
        lt = np.choose(np.minimum(kad, 2), [lt1, lt2, lt3])
        eq = np.choose(np.minimum(kad, 2), [eq1, eq2, eq3])
        rs = np.choose(np.minimum(kad, 2), [r1, r2, r3])
        return kad, n, lt, eq, rs


def gd_boot(deger, kume, reps=GD_REPS, seed=GD_SEED):
    deger = np.asarray(deger, float)
    ok = np.isfinite(deger)
    deger = deger[ok]; kume = np.asarray(kume)[ok]
    if len(deger) == 0:
        return dict(n=0, ort=np.nan, alt=np.nan, ust=np.nan, p=np.nan)
    u, k = np.unique(kume, return_inverse=True)
    s = np.bincount(k, weights=deger); c = np.bincount(k).astype(float)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(u), np.ones(len(u)) / len(u), size=reps).astype(float)
    b = (W @ s) / (W @ c)
    ort = deger.mean()
    p = 2 * min((b <= 0).mean(), (b >= 0).mean())
    return dict(n=int(len(deger)), ort=float(ort), alt=float(np.quantile(b, .025)),
                ust=float(np.quantile(b, .975)), p=float(min(p, 1.0)), medyan=float(np.median(deger)))


def gd_olaylar(P, N, donem, dedup=True, haric=None):
    A = P[f"A{N}"].to_numpy() & P["liq"].to_numpy() & donem
    if haric is not None:
        A = A & ~haric
    idx = np.where(A)[0]
    sid = P["sid"].to_numpy()[idx]; ii = P["i"].to_numpy()[idx]
    keep = np.ones(len(idx), bool)
    if dedup:
        son_s = -1; son_i = -10 ** 9
        for k in range(len(idx)):
            if sid[k] == son_s and ii[k] - son_i <= GD_UF:
                keep[k] = False
            else:
                son_s = sid[k]; son_i = ii[k]
    return idx[keep], int((~keep).sum())


def gd_olc(P, N, idx, H, q, tarnum, etiket=""):
    z = P["z"].to_numpy()[idx]
    ok = np.isfinite(z)
    atilan_t16 = int((~ok).sum())
    idx = idx[ok]; z = z[ok]
    pz = P["pz"].to_numpy()[idx]
    db = gd_dbin(P[f"d{N}"].to_numpy()[idx])
    kad, n, lt, eq, rs = H.sira(tarnum[idx], pz, q[idx], db, z)
    ok2 = kad < 3
    atilan_es = int((~ok2).sum())
    idx = idx[ok2]; z = z[ok2]; kad = kad[ok2]; n = n[ok2]; lt = lt[ok2]; eq = eq[ok2]; rs = rs[ok2]
    m2r = (lt + 0.5 * eq) / n - 0.5
    r = P["r"].to_numpy()[idx].astype(float)
    es_r = rs / n
    T = pd.DataFrame({"sid": P["sid"].to_numpy()[idx], "tar": P["tar"].to_numpy()[idx],
                      "pz": P["pz"].to_numpy()[idx], "m2r": m2r, "r": r, "es_r": es_r,
                      "fark": r - es_r, "es_n": n, "kad": kad, "z": z, "row": idx,
                      "g": P["g"].to_numpy()[idx], "dv20": P["dv20"].to_numpy()[idx]})
    tar = pd.DatetimeIndex(T["tar"])
    # küme = giriş ayı (giriş t+1; ayı t'nin ayından farklı olabilir: giriş tarihini panelden al)
    T["giris"] = P["tar"].to_numpy()[idx + 1] if True else None
    gidx = idx + 1
    ayni = P["sid"].to_numpy()[np.minimum(gidx, len(P) - 1)] == T["sid"].to_numpy()
    assert ayni.all(), "giriş satırı başka hisseye düştü"
    T["ay"] = pd.DatetimeIndex(T["giris"]).to_period("M").astype(str)
    T["hucre"] = np.where(T["pz"] == 0, gd_hucre(0, tar.year), gd_hucre(1, tar.year))
    return T, atilan_t16, atilan_es


def gd_ozet(T):
    o = {"n": int(len(T)), "m2r": gd_boot(T["m2r"], T["ay"]), "ham": gd_boot(T["fark"], T["ay"]),
         "olay_r_ort": float(T["r"].mean()), "olay_r_medyan": float(T["r"].median()),
         "es_r_ort": float(T["es_r"].mean()), "olay_arti_pay": float((T["r"] > 0).mean()),
         "gevsetme": {str(k): int(v) for k, v in T["kad"].value_counts().items()}, "hucre": {}}
    for h, Th in T.groupby("hucre"):
        o["hucre"][h] = {"n": int(len(Th)), "m2r": gd_boot(Th["m2r"], Th["ay"]),
                         "ham": gd_boot(Th["fark"], Th["ay"])}
    return o


def gd_portfoy(T, P, rng=None, degistir=None):
    """10 yuva, giriş t+1 açılış, 15 mum tut; yuva doluysa olay atlanır. Getiri = alınan işlemlerin r toplamı / 10."""
    giris = pd.DatetimeIndex(T["giris"]).values
    cikis = P["tar"].to_numpy()[T["row"].to_numpy() + 15]
    o = np.lexsort((T["sid"].to_numpy(), giris))
    acik = []
    alinan = []
    for k in o:
        acik = [c for c in acik if c >= giris[k]]  # çıkış günü kapanışta biter; aynı gün açılışta yuva dolu sayılır
        if len(acik) < 10:
            acik.append(cikis[k]); alinan.append(k)
    return np.array(alinan)


def gd_kos():
    P = pd.read_pickle(os.path.join(GD_OUT, "panel.pkl"))
    P["tar"] = pd.to_datetime(P["tar"])
    gd_log.info("panel okundu: %d", len(P))
    donem = gd_donem(P)
    q = gd_quintile(P)
    tarnum = (P["tar"].values.astype("datetime64[D]").astype(np.int64)).astype(np.int64)
    sonuc = {}
    olaylar = {}
    rng = np.random.default_rng(GD_SEED)
    for N in GD_NS:
        d = P[f"d{N}"].to_numpy()
        es_m = (P["liq"].to_numpy() & (d < 0) & ~P["anyA15"].to_numpy() & np.isfinite(P["z"].to_numpy())
                & (q >= 0) & donem)
        e = np.where(es_m)[0]
        H = GdHavuz(tarnum[e], P["pz"].to_numpy()[e], q[e], gd_dbin(d[e]), P["z"].to_numpy()[e],
                    P["r"].to_numpy()[e], P["sid"].to_numpy()[e])
        idx, at_dedup = gd_olaylar(P, N, donem)
        ham_say = int((P[f"A{N}"].to_numpy() & P["liq"].to_numpy() & donem).sum())
        T, at16, ates = gd_olc(P, N, idx, H, q, tarnum)
        gd_log.info("A%d: ham %d, tekil %d (tekilleştirme %d), t+16 yok %d, eşsiz %d, ölçülen %d",
                    N, ham_say, len(idx), at_dedup, at16, ates, len(T))
        S = gd_ozet(T)
        S["sayim"] = {"ham_likit_donem": ham_say, "tekil": int(len(idx)), "atilan_tekil": at_dedup,
                      "atilan_t16": at16, "atilan_es": ates, "olculen": int(len(T))}
        # (f) çürütme
        ay_say = T["ay"].value_counts()
        en_ay = ay_say.index[0]
        S["f_en_kalabalik_ay"] = {"ay": en_ay, "n_ay": int(ay_say.iloc[0]),
                                  "m2r": gd_boot(T.loc[T["ay"] != en_ay, "m2r"], T.loc[T["ay"] != en_ay, "ay"])}
        # takvim ayı = giriş ayı (yıl-ay); ayrıca olay günü t ayına göre
        ay_t = pd.DatetimeIndex(T["tar"]).to_period("M").astype(str)
        en_t = ay_t.value_counts().index[0]
        S["f_en_kalabalik_ay_t"] = {"ay": en_t, "m2r": gd_boot(T.loc[ay_t != en_t, "m2r"], T.loc[ay_t != en_t, "ay"])}
        top = T["fark"].nlargest(10).index
        S["f_ilk10_haric_ham"] = gd_boot(T.drop(top)["fark"], T.drop(top)["ay"])
        S["ilk10_pay"] = float(T.loc[top, "fark"].sum() / T["fark"].sum()) if T["fark"].sum() != 0 else None
        S["ilk10_haric_m2r"] = gd_boot(T.drop(T["m2r"].nlargest(10).index)["m2r"], T.drop(T["m2r"].nlargest(10).index)["ay"])
        # B evreni >= 5 M
        Tb = T[T["dv20"] >= 5e6]
        S["B5M"] = {"n": int(len(Tb)), "m2r": gd_boot(Tb["m2r"], Tb["ay"]), "ham": gd_boot(Tb["fark"], Tb["ay"])}
        # |g| > %40 olaylar
        Tg = T[np.abs(T["g"]) > 0.40]
        S["g40_olay_n"] = int(len(Tg))
        Tn = T[np.abs(T["g"]) <= 0.40]
        S["g40_haric"] = {"n": int(len(Tn)), "m2r": gd_boot(Tn["m2r"], Tn["ay"]), "ham": gd_boot(Tn["fark"], Tn["ay"])}
        # PL1: her olay yerine aynı gün kendi eş havuzundan rastgele hisse (kendisi hariç sıra), 200 tekrar
        S["PL1"] = gd_pl1(T, P, H, q, tarnum, N, rng)
        # PL2: aynı hisse, olaysız rastgele gün
        S["PL2"] = gd_pl2(T, P, H, q, tarnum, N, donem, rng, reps=50)
        # Portföy
        S["portfoy"] = gd_port_ozet(T, P, H, q, tarnum, N, rng)
        sonuc[f"A{N}"] = S
        T.drop(columns=["row"]).to_csv(os.path.join(GD_OUT, f"olay_A{N}_denetim.csv"), index=False)
        olaylar[N] = T
        gd_log.info("A%d özet: %s", N, json.dumps({k: S[k] for k in ("n", "m2r", "ham")}, default=float))
    json.dump(sonuc, open(os.path.join(GD_OUT, "kos.json"), "w"), default=float, indent=1)
    return sonuc


def gd_pl1(T, P, H, q, tarnum, N, rng, reps=200):
    """Havuzdan rastgele bir eş seç; sırası öteki eşler içinde (kendisi hariç)."""
    row = T["row"].to_numpy()
    pz = P["pz"].to_numpy()[row]; db = gd_dbin(P[f"d{N}"].to_numpy()[row]); kad = T["kad"].to_numpy()
    tn = tarnum[row]; qq = q[row]
    base = tn.astype(np.int64) * 2 + pz
    # olayın kullandığı havuzdan rastgele üye: kad 0 -> full grup, 1 -> q grubu, 2 -> q-1..q+1
    Hf, Hq = H.full, H.qq
    def uye(Hx, k):
        j = np.searchsorted(Hx["u"], k); j = np.minimum(j, len(Hx["u"]) - 1)
        return j, Hx["bas"][j], Hx["son"][j]
    jf, bf, sf = uye(Hf, (base * 5 + qq) * 3 + db)
    jq, bq, sq = uye(Hq, base * 5 + qq)
    jm, bm, sm = uye(Hq, base * 5 + np.clip(qq - 1, 0, 4))
    jp, bp, sp = uye(Hq, base * 5 + np.clip(qq + 1, 0, 4))
    nm = np.where(qq - 1 >= 0, sm - bm, 0); np_ = np.where(qq + 1 <= 4, sp - bp, 0); nq = sq - bq
    alt = []; ort = []
    for rep in range(reps):
        u = rng.random(len(T))
        zsel = np.empty(len(T)); rsel = np.empty(len(T))
        # kad 0
        k0 = kad == 0
        pos = bf + np.floor(u * (sf - bf)).astype(int)
        zsel[k0] = Hf["zs"][pos[k0]]
        k1 = kad == 1
        pos = bq + np.floor(u * nq).astype(int)
        zsel[k1] = Hq["zs"][pos[k1]]
        k2 = kad == 2
        tot = nm + nq + np_
        x = np.floor(u * tot).astype(int)
        p2 = np.where(x < nm, bm + x, np.where(x < nm + nq, bq + (x - nm), bp + (x - nm - nq)))
        zsel[k2] = Hq["zs"][p2[k2]]
        _, n, lt, eq, _ = H.sira(tn, pz, qq, db, zsel)
        # kendisi hariç
        m = (lt + 0.5 * (eq - 1)) / (n - 1) - 0.5
        b = gd_boot(m, T["ay"].to_numpy(), reps=500, seed=rep)
        alt.append(b["alt"]); ort.append(b["ort"])
    alt = np.array(alt); ort = np.array(ort)
    return {"tekrar": reps, "ort_m2r": float(ort.mean()), "alt_ustu0_pay": float((alt > 0).mean()),
            "temiz": bool(abs(ort.mean()) <= 0.005 and (alt > 0).mean() <= 0.10)}


def gd_pl2(T, P, H, q, tarnum, N, donem, rng, reps=50):
    """Aynı hisse, olaysız rastgele gün: kapanış(t-1) < SMA_N, likit, dönem içinde, z var,
    hissenin her (ham) A_N olayından en az 30 geçerli bar uzak. Gerçek - PL2."""
    sid = P["sid"].to_numpy(); ii = P["i"].to_numpy()
    A = P[f"A{N}"].to_numpy()
    d = P[f"d{N}"].to_numpy()
    aday = P["liq"].to_numpy() & (d < 0) & np.isfinite(P["z"].to_numpy()) & donem & (q >= 0)
    # A_N'ye uzaklık: her hissede en yakın A satırına bar uzaklığı
    uzak = np.ones(len(P), bool)
    Aidx = np.where(A)[0]
    # hisse içinde ±30 bar maskesi
    cs = np.zeros(len(P) + 1, int)
    mark = np.zeros(len(P), int); mark[Aidx] = 1
    cs[1:] = np.cumsum(mark)
    # P hisse içinde ardışık; satır = (sid, i), i ardışık (i>=61)
    lo = np.arange(len(P)) - 30; hi = np.arange(len(P)) + 30
    sbas = np.searchsorted(sid, sid, "left"); sson = np.searchsorted(sid, sid, "right") - 1
    lo = np.maximum(lo, sbas); hi = np.minimum(hi, sson)
    uzak = (cs[hi + 1] - cs[lo]) == 0
    aday &= uzak
    adays = np.where(aday)[0]
    asid = sid[adays]
    Tsid = T["sid"].to_numpy()
    b0 = np.searchsorted(asid, Tsid, "left"); b1 = np.searchsorted(asid, Tsid, "right")
    var = b1 > b0
    ortlar = []
    farklar = []
    for rep in range(reps):
        u = rng.random(len(T))
        pos = b0 + np.floor(u * (b1 - b0)).astype(int)
        rows = adays[np.minimum(pos[var], len(adays) - 1)]
        z = P["z"].to_numpy()[rows]
        pz = P["pz"].to_numpy()[rows]; db = gd_dbin(d[rows])
        kad, n, lt, eq, _ = H.sira(tarnum[rows], pz, q[rows], db, z)
        # gün kendi havuzunda olabilir (anyA15 yoksa): kendisini çıkar
        icinde = ~P["anyA15"].to_numpy()[rows]
        n2 = n - icinde; eq2 = eq - icinde
        ok = (kad < 3) & (n2 >= 1)
        m = (lt + 0.5 * eq2) / np.maximum(n2, 1) - 0.5
        m = np.where(ok, m, np.nan)
        ortlar.append(np.nanmean(m))
        # gerçek - PL2, olay ağırlıklı, aynı küme (olayın ayı)
        mm = np.full(len(T), np.nan); mm[var] = m
        farklar.append(mm)
    PL = np.nanmean(np.vstack(farklar), axis=0)  # olay başına PL2 ortalaması
    fark = T["m2r"].to_numpy() - PL
    b = gd_boot(fark, T["ay"].to_numpy())
    return {"tekrar": reps, "pl2_ort": float(np.mean(ortlar)), "olay_pl2_yok": int((~var).sum()),
            "gercek_eksi_pl2": b}


def gd_port_ozet(T, P, H, q, tarnum, N, rng, reps=200):
    al = gd_portfoy(T, P)
    olay = T["r"].to_numpy()[al].sum() / 10
    # rastgele: aynı alınan işlemler yerine aynı gün aynı havuzdan rastgele hisse
    row = T["row"].to_numpy()[al]
    sub = T.iloc[al]
    pz = sub["pz"].to_numpy(); kad = sub["kad"].to_numpy()
    tn = tarnum[row]; qq = q[row]; db = gd_dbin(P[f"d{N}"].to_numpy()[row])
    base = tn.astype(np.int64) * 2 + pz
    Hf, Hq = H.full, H.qq
    def uye(Hx, k):
        j = np.searchsorted(Hx["u"], k); j = np.minimum(j, len(Hx["u"]) - 1)
        return Hx["bas"][j], Hx["son"][j]
    bf, sf = uye(Hf, (base * 5 + qq) * 3 + db)
    bq, sq = uye(Hq, base * 5 + qq)
    bm, sm = uye(Hq, base * 5 + np.clip(qq - 1, 0, 4)); bp, sp = uye(Hq, base * 5 + np.clip(qq + 1, 0, 4))
    nm = np.where(qq - 1 >= 0, sm - bm, 0); np_ = np.where(qq + 1 <= 4, sp - bp, 0); nq = sq - bq
    # r'yi sıralı havuz düzeninde almak için z sırasındaki satırların r'si gerekir: rsum farkı
    def r_at(Hx, pos):
        return Hx["rsum"][pos + 1] - Hx["rsum"][pos]
    rast = []
    for rep in range(reps):
        u = rng.random(len(sub))
        rr = np.empty(len(sub))
        k0 = kad == 0; pos = bf + np.floor(u * (sf - bf)).astype(int); rr[k0] = r_at(Hf, pos[k0])
        k1 = kad == 1; pos = bq + np.floor(u * nq).astype(int); rr[k1] = r_at(Hq, pos[k1])
        k2 = kad == 2; tot = nm + nq + np_; x = np.floor(u * tot).astype(int)
        p2 = np.where(x < nm, bm + x, np.where(x < nm + nq, bq + (x - nm), bp + (x - nm - nq)))
        rr[k2] = r_at(Hq, p2[k2])
        rast.append(rr.sum() / 10)
    rast = np.array(rast)
    return {"alinan": int(len(al)), "olay_toplam": float(olay), "rastgele_p90": float(np.quantile(rast, .9)),
            "rastgele_ort": float(rast.mean()), "rastgeleden_buyuk_pay": float((olay > rast).mean()),
            "gecti": bool((olay > rast).mean() >= 0.90 and olay > np.quantile(rast, .9))}


# ---------------------------------------------------------------- ölçüm ajanının (ön kayıtta olmayan) ayıklaması
def gd_kural():
    """Kimlik kıyasında bulunan fark: ölçüm ajanı (1) eylem.parquet'te bölünme / ayrılma kaydı olan
    olay günlerini atmış, (2) NFE 2026-01-02 (boşluk +%4.900; düzeltilmemiş ters bölünme) satırını atmış,
    (3) dönemi giriş günüyle (t+1) seçmiş. Burada üç varyantla aynı ölçü: kuralsız (ön kayıt) / kurallı."""
    P = pd.read_pickle(os.path.join(GD_OUT, "panel.pkl")); P["tar"] = pd.to_datetime(P["tar"])
    sem = pd.read_csv(os.path.join(GD_OUT, "sembol.csv"))
    E = pd.read_parquet(GD_EYLEM); E = E[E["bolunme_orani"] != 0]
    ad = sem.set_index("sid")["sembol"].reindex(P["sid"].to_numpy()).to_numpy()
    anah = pd.Series(ad).str.cat(P["tar"].dt.strftime("%Y-%m-%d").to_numpy(), sep="|")
    es = set(E["sembol"] + "|" + E["tarih"].dt.strftime("%Y-%m-%d"))
    bol = anah.isin(es).to_numpy() & (P["pz"].to_numpy() == 0)
    nfe = (anah == "NFE|2026-01-02").to_numpy()
    donem = gd_donem(P)
    # giriş günü dönemi: aynı hissenin sonraki satırı
    sid = P["sid"].to_numpy()
    nxt = np.r_[P["tar"].to_numpy()[1:], np.datetime64("NaT")]
    ayni = np.r_[sid[1:] == sid[:-1], False]
    yil_g = pd.DatetimeIndex(np.where(ayni, nxt, P["tar"].to_numpy())).year.to_numpy()
    donem_g = ((P["pz"].to_numpy() == 0) & (yil_g >= 2014)) | ((P["pz"].to_numpy() == 1) & (yil_g >= 2016))
    q = gd_quintile(P)
    tarnum = P["tar"].values.astype("datetime64[D]").astype(np.int64)
    out = {}
    for N in GD_NS:
        d = P[f"d{N}"].to_numpy()
        es_m = (P["liq"].to_numpy() & (d < 0) & ~P["anyA15"].to_numpy() & np.isfinite(P["z"].to_numpy()) & (q >= 0) & donem_g)
        e = np.where(es_m)[0]
        H = GdHavuz(tarnum[e], P["pz"].to_numpy()[e], q[e], gd_dbin(d[e]), P["z"].to_numpy()[e],
                    P["r"].to_numpy()[e], P["sid"].to_numpy()[e])
        K = pd.read_csv(os.path.join(GD_GAP, f"olay_A{N}_kimlik.csv")); ks = set(zip(K.pazar, K.sembol, K.t))
        for ad_v, hr in (("bolunme_gunu_haric", bol), ("bolunme_gunu_ve_NFE_haric", bol | nfe)):
            idx, _ = gd_olaylar(P, N, donem_g, haric=hr)
            T, a16, aes = gd_olc(P, N, idx, H, q, tarnum)
            T = T.merge(sem, on="sid"); T["t"] = pd.DatetimeIndex(T["tar"]).strftime("%Y-%m-%d")
            b = set(zip(T.pazar, T.sembol, T.t))
            out[f"A{N}_{ad_v}"] = {"n": int(len(T)), "ortak": len(b & ks), "onda_fazla": len(ks - b),
                                   "bende_fazla": len(b - ks), "onda_fazla_ornek": sorted(ks - b)[:5],
                                   "bende_fazla_ornek": sorted(b - ks)[:5],
                                   "m2r": gd_boot(T["m2r"], T["ay"]), "ham": gd_boot(T["fark"], T["ay"]),
                                   "hucre": {h: gd_boot(x["m2r"], x["ay"]) for h, x in T.groupby("hucre")}}
            gd_log.info("kural A%d %s: %s", N, ad_v, json.dumps({k: out[f"A{N}_{ad_v}"][k] for k in ("n", "ortak", "onda_fazla", "bende_fazla", "m2r")}, default=str))
    json.dump(out, open(os.path.join(GD_OUT, "kural.json"), "w"), indent=1, default=str)


# ---------------------------------------------------------------- kesme testi
def gd_kesme(n=200):
    """Rastgele 200 olayda veri t'den sonra silinince olay ve SMA / s60 / likidite aynı mı."""
    abd = pickle.load(open(GD_ABD, "rb"))["veri"]; avr = pickle.load(open(GD_AVR, "rb"))
    sem = pd.read_csv(os.path.join(GD_OUT, "sembol.csv"))
    rng = np.random.default_rng(7)
    fark = 0; say = 0; ornek = []
    for N in GD_NS:
        T = pd.read_csv(os.path.join(GD_OUT, f"olay_A{N}_denetim.csv"), parse_dates=["tar"])
        sec = T.iloc[rng.choice(len(T), size=min(n, len(T)), replace=False)]
        for _, row in sec.iterrows():
            pazar, s = sem.loc[sem.sid == row.sid, ["pazar", "sembol"]].iloc[0]
            df = (abd if pazar == "ABD" else avr)[s]
            tam = gd_seri(df, pazar); kes = gd_seri(df[df.index <= row.tar], pazar)
            o1 = gd_ozellik(*tam[:5]); o2 = gd_ozellik(*kes[:5])
            i = len(kes[0]) - 1
            assert str(kes[0][i]) == str(row.tar.date())
            ayni = (o1[f"A{N}"][i] == o2[f"A{N}"][i]) and (o1["liq"][i] == o2["liq"][i]) and \
                np.isclose(o1[f"sma{N}"][i], o2[f"sma{N}"][i]) and np.isclose(o1["s60"][i], o2["s60"][i]) and \
                bool(o2[f"A{N}"][i])
            say += 1; fark += (not ayni)
            if not ayni:
                ornek.append((N, pazar, s, str(row.tar.date())))
    out = {"karar": say, "fark": fark, "ornek": ornek[:10]}
    gd_log.info("kesme: %s", out)
    json.dump(out, open(os.path.join(GD_OUT, "kesme.json"), "w"), indent=1)
    return out


# ---------------------------------------------------------------- kimlik kıyası
def gd_kimlik():
    sem = pd.read_csv(os.path.join(GD_OUT, "sembol.csv"))
    out = {}
    for N in GD_NS:
        K = pd.read_csv(os.path.join(GD_GAP, f"olay_A{N}_kimlik.csv"))
        T = pd.read_csv(os.path.join(GD_OUT, f"olay_A{N}_denetim.csv"), parse_dates=["tar"])
        T = T.merge(sem, on="sid")
        T["t"] = T["tar"].dt.strftime("%Y-%m-%d")
        a = set(zip(K.pazar, K.sembol, K.t)); b = set(zip(T.pazar, T.sembol, T.t))
        out[f"A{N}"] = {"onun": len(a), "benim": len(b), "ortak": len(a & b),
                        "onda_fazla": len(a - b), "bende_fazla": len(b - a),
                        "onda_fazla_ornek": sorted(a - b)[:15], "bende_fazla_ornek": sorted(b - a)[:15]}
        pd.DataFrame(sorted(a - b), columns=["pazar", "sembol", "t"]).to_csv(os.path.join(GD_OUT, f"A{N}_onda_fazla.csv"), index=False)
        pd.DataFrame(sorted(b - a), columns=["pazar", "sembol", "t"]).to_csv(os.path.join(GD_OUT, f"A{N}_bende_fazla.csv"), index=False)
    gd_log.info("kimlik: %s", json.dumps({k: {kk: v[kk] for kk in ("onun", "benim", "ortak", "onda_fazla", "bende_fazla")} for k, v in out.items()}))
    json.dump(out, open(os.path.join(GD_OUT, "kimlik.json"), "w"), indent=1, default=str)
    return out


_YENI = set(globals()) - _ONCEKI - {"_ONCEKI", "_ad"}
_kotu = [a for a in _YENI if not (a.startswith("gd_") or a.startswith("GD") or a.startswith("Gd") or a in ("os", "sys", "json", "pickle", "logging", "time", "np", "pd", "SCR"))]
if _kotu:
    raise RuntimeError(f"çakışma kapısı: beklenmeyen ad(lar) {_kotu}")

if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else ""
    if kom == "bbio":
        gd_bbio()
    elif kom == "panel":
        gd_panel()
    elif kom == "kos":
        gd_kos()
    elif kom == "kesme":
        gd_kesme()
    elif kom == "kural":
        gd_kural()
    elif kom == "kimlik":
        gd_kimlik()
    else:
        print(__doc__)
