# -*- coding: utf-8 -*-
"""Bölüm 3: çürütme sınamaları Ç1a..Ç6 + bilgi (tür karşılaştırması). Bağımsız kod."""
import sys, os, json, pickle, collections
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from den_ortak import *

V, T, P = pickle.load(open(os.path.join(OUT, "panel_cache.pkl"), "rb"))
n, u = P["R"].shape
B = pd.read_csv(os.path.join(W, "olay_B.csv")); B["yayin_t"] = pd.to_datetime(B.yayin_t, format="ISO8601")
B["k"] = [karar_gunu(T, t) for t in B.yayin_t]
B["j"] = B.sembol.map(P["kol"])
olB = olayli_maske(P, B.sembol, B.yayin_t)
BAS = pd.Timestamp("2022-07-01")
rng = np.random.default_rng(SEED)
J = {}

X3 = pd.read_csv(os.path.join(OUT, "satir_B3.csv"), parse_dates=["giris"])
X3v = X3.dropna(subset=["fark"]).reset_index(drop=True)
ay3 = X3v.giris.dt.to_period("M").astype(str).to_numpy()
gercek = float(X3v.fark.mean())


def fark_matrisi(olayli, anahtar=None):
    """F[d, j]: j hissesinin d günündeki eşli farkı (eş = aynı H (ve anahtar), ok, olaysız, j hariç; >= 3)."""
    F = np.full((n, u), np.nan)
    R = P["R"]; ok = P["ok"]
    for d in range(n):
        if not ok[d].any():
            continue
        key = P["H"][d].astype(np.int64) * 10
        if anahtar is not None:
            key = np.where(anahtar[d] >= 0, key + anahtar[d], -1)
        pool = ok[d] & ~olayli[d] & (key >= 0) & (P["H"][d] >= 0)
        cand = ok[d] & (key >= 0) & (P["H"][d] >= 0)
        if not cand.any():
            continue
        ks = key[pool]; rs = R[d, pool]
        uk, inv = np.unique(ks, return_inverse=True)
        S = np.bincount(inv, rs, len(uk)); N = np.bincount(inv, None, len(uk))
        jj = np.where(cand)[0]
        pos = np.searchsorted(uk, key[jj]); pos_ok = (pos < len(uk))
        pos_ok[pos_ok] &= uk[pos[pos_ok]] == key[jj][pos_ok]
        s = np.zeros(len(jj)); c = np.zeros(len(jj))
        s[pos_ok] = S[pos[pos_ok]]; c[pos_ok] = N[pos[pos_ok]]
        icinde = pool[jj]
        s = s - np.where(icinde, R[d, jj], 0); c = c - icinde
        with np.errstate(all="ignore"):
            F[d, jj] = np.where(c >= MINEŞ, R[d, jj] - s / c, np.nan)
    return F


F = fark_matrisi(olB)
# sağlama: F gerçek B3 olaylarında satır dosyasıyla aynı mı
chk = [F[T.get_loc(g), P["kol"][s]] for g, s in zip(X3v.giris, X3v.sembol)]
print("F sağlama maks fark", np.nanmax(np.abs(np.array(chk) - X3v.fark.to_numpy())))


def bildirim_yakin(maske_bildirim, once=60, sonra=20):
    """Y[d, j] = j hissesinde karar günü [d-once, d+sonra] olan (maskeli) bildirim var."""
    ev = np.zeros((n + 1, u))
    for k, j in zip(B.k[maske_bildirim], B.j[maske_bildirim]):
        if pd.notna(j) and 0 <= k < n:
            ev[k + 1, int(j)] += 1
    cs = np.cumsum(ev, 0)            # cs[i] = karar < i
    i = np.arange(n)
    a = np.clip(i - once, 0, n); b = np.clip(i + sonra + 1, 0, n)
    return (cs[b] - cs[a]) > 0


def hucre_gunleri(h):
    a, b = (D1 if h == "D1" else D2)
    return (T >= a) & (T <= b)


def ayni_sirket_plasebo(yasak, ad):
    gun = {h: hucre_gunleri(h) for h in ("D1", "D2")}
    aday = {}
    for (s, h) in set(zip(X3v.sembol, X3v.hucre)):
        j = P["kol"][s]
        m = gun[h] & np.isfinite(F[:, j]) & ~yasak[:, j]
        aday[(s, h)] = np.where(m)[0]
    has = np.array([len(aday[(s, h)]) > 0 for s, h in zip(X3v.sembol, X3v.hucre)])
    dus_sem = sorted({s for s, h, k in zip(X3v.sembol, X3v.hucre, has) if not k})
    idx = np.where(has)[0]
    gercek_alt = float(X3v.fark.to_numpy()[idx].mean())
    r = np.random.default_rng(SEED)
    ort = []
    for _ in range(200):
        f = np.array([F[aday[(X3v.sembol[i], X3v.hucre[i])][r.integers(len(aday[(X3v.sembol[i], X3v.hucre[i])]))], P["kol"][X3v.sembol[i]]] for i in idx])
        ort.append(f.mean())
    ort = np.array(ort)
    # olay başına beklenen plasebo = o sembol-hücrenin bütün aday günlerinin ortalama farkı
    bek = np.array([np.nanmean(F[aday[(X3v.sembol[i], X3v.hucre[i])], P["kol"][X3v.sembol[i]]]) for i in idx])
    fark = X3v.fark.to_numpy()[idx] - bek
    oz = ozet(fark, ay3[idx], np.random.default_rng(SEED))
    aday_n = np.array([len(aday[(X3v.sembol[i], X3v.hucre[i])]) for i in idx])
    # mutlak paylar: plasebo günlerinde r60 > 0
    pr = np.array([np.mean(P["R"][aday[(X3v.sembol[i], X3v.hucre[i])], P["kol"][X3v.sembol[i]]] > 0) for i in idx])
    res = dict(olay_n=int(len(X3v)), plasebolu_olay=int(len(idx)), dusen_olay=int((~has).sum()), dusen_sembol=dus_sem,
               dusen_sembol_n=len(dus_sem), aday_gun_medyan=float(np.median(aday_n)),
               gercek_ort_tum=gercek, gercek_ort_alt=gercek_alt, plasebo_ort=float(ort.mean()),
               plasebo_p025=float(np.quantile(ort, 0.025)), plasebo_p975=float(np.quantile(ort, 0.975)),
               pay_plasebo_ge_gercek=float((ort >= gercek_alt).mean()),
               sart_tuttu=bool(gercek_alt > np.quantile(ort, 0.975)),
               fark_gercek_eksi_plasebo=oz, r60_pos_olay=float((X3v.r60.to_numpy()[idx] > 0).mean()),
               r60_pos_plasebo_gun=float(pr.mean()))
    print(ad, json.dumps(res, ensure_ascii=False, default=float))
    return res


# Ç1a: önceki 60 / sonraki 20 işlem gününde oranı >= %5 bildirim yok (anomali dahil: oran >= 0,05 olan her bildirim)
J["C1a"] = ayni_sirket_plasebo(bildirim_yakin((B.b3_oran >= 0.05).fillna(False).to_numpy()), "C1a")
# Ç1b: önceki 60 / sonraki 20 işlem gününde HİÇ geri alım bildirimi yok
J["C1b"] = ayni_sirket_plasebo(bildirim_yakin(np.ones(len(B), bool)), "C1b")


def olay_kur(maske, ad):
    el = collections.Counter(); rows = []
    for r in B[maske].itertuples():
        gi, ned = olculebilir(P, V, r.sembol, r.yayin_t)
        if ned:
            el[ned] += 1; continue
        rows.append(dict(indeks=int(r.indeks), sembol=r.sembol, yayin=r.yayin_t, gi=gi, giris=T[gi], hucre=hucre(T[gi]), oran=r.b3_oran))
    once = len(rows); rows = tekil(rows); out = []
    for r in rows:
        e = esle(P, r["gi"], P["kol"][r["sembol"]], olB)
        rr = dict(r)
        rr.update({k: v for k, v in e.items() if k != "es_idx"} if e else dict(r60=np.nan, esli_r60=np.nan, es_n=0, fark=np.nan, sira=np.nan))
        out.append(rr)
    X = pd.DataFrame(out)
    print(ad, "bayrak", int(maske.sum()), dict(el), "tekil once", once, "olay", len(X), "eşli", int(X.fark.notna().sum()))
    return X, dict(bayrak=int(maske.sum()), elenen=dict(el), tekil_once=once, olay=len(X))


gB = pd.Series([T[g] if (g := giris_gunu(T, t)) is not None else pd.NaT for t in B.yayin_t], index=B.index)
bas = (gB >= BAS).fillna(False)
satirli = B.satirli.astype(bool)
# Ç2: oranı < %2 satırlı bildirim; önceki 20 işlem gününde (karar günü k-20 .. k, kendisi hariç) oranı >= %5 bildirim yok
yuksek = (B.b3_oran >= 0.05).fillna(False).to_numpy()
on20 = np.zeros(len(B), bool)
for s, g in B.groupby("sembol"):
    kk = g.k.to_numpy(); yy = yuksek[g.index]
    for ii, (idx, k) in enumerate(zip(g.index, kk)):
        m = (kk >= k - 20) & (kk <= k) & yy
        m[ii] = False
        on20[idx] = m.any()
m2 = satirli & B.b3_oran.notna() & (B.b3_oran < 0.02) & bas & ~pd.Series(on20)
X2, s2 = olay_kur(m2.to_numpy(), "C2")
X2v = X2.dropna(subset=["fark"]).reset_index(drop=True)
ay2 = X2v.giris.dt.to_period("M").astype(str).to_numpy()
c2 = ozet(X2v.fark, ay2, np.random.default_rng(SEED))
c2h = {h: ozet(X2v.fark[X2v.hucre == h], ay2[(X2v.hucre == h).to_numpy()], np.random.default_rng(SEED)) for h in ("D1", "D2")}
# (B3 - düşük) ortak ay kümeli bootstrap
aylar = np.unique(np.r_[ay3, ay2]); r = np.random.default_rng(SEED)
gA = {a: X3v.fark.to_numpy()[ay3 == a] for a in aylar}; gD = {a: X2v.fark.to_numpy()[ay2 == a] for a in aylar}
SA = np.array([gA[a].sum() for a in aylar]); NA_ = np.array([len(gA[a]) for a in aylar])
SD = np.array([gD[a].sum() for a in aylar]); ND = np.array([len(gD[a]) for a in aylar])
sec = r.integers(0, len(aylar), size=(2000, len(aylar)))
with np.errstate(all="ignore"):
    bd = SA[sec].sum(1) / NA_[sec].sum(1) - SD[sec].sum(1) / ND[sec].sum(1)
bd = bd[np.isfinite(bd)]
J["C2"] = dict(sayim=s2, dusuk=c2, dusuk_hucre=c2h, b3_ort=gercek, fark_b3_eksi_dusuk=float(gercek - X2v.fark.mean()),
               fark_alt95=float(np.quantile(bd, 0.025)), fark_ust95=float(np.quantile(bd, 0.975)),
               sart_tuttu=bool(np.quantile(bd, 0.025) > 0), r60_pos_olay=float((X2v.r60 > 0).mean()),
               sira_ort=float(X2v.sira.mean()))
print("C2", json.dumps(J["C2"], ensure_ascii=False, default=float))

# Ç3: doz, bütün satırlı oranı hesaplanan (0..1) bildirimler
m3 = satirli & B.b3_oran.notna() & (B.b3_oran <= 1.0) & bas
X3d, s3 = olay_kur(m3.to_numpy(), "C3")
X3dv = X3d.dropna(subset=["fark"]).reset_index(drop=True)
ayd = X3dv.giris.dt.to_period("M").astype(str).to_numpy()
def rho(o, f):
    return float(pd.Series(o).rank().corr(pd.Series(f).rank()))
r0 = rho(X3dv.oran.to_numpy(), X3dv.fark.to_numpy())
al = np.unique(ayd); grp = {a: np.where(ayd == a)[0] for a in al}; r = np.random.default_rng(SEED); bs = []
o_ = X3dv.oran.to_numpy(); f_ = X3dv.fark.to_numpy()
for _ in range(2000):
    ii = np.concatenate([grp[a] for a in r.choice(al, len(al), replace=True)]); bs.append(rho(o_[ii], f_[ii]))
bs = np.array(bs)
dil = [(0, 0.01, "<%1"), (0.01, 0.02, "%1-2"), (0.02, 0.05, "%2-5"), (0.05, 0.10, "%5-10"), (0.10, 9, ">=%10")]
dt = {}
for a, b, ad in dil:
    m = (X3dv.oran >= a) & (X3dv.oran < b)
    dt[ad] = dict(n=int(m.sum()), ort=float(X3dv.fark[m].mean()), medyan=float(X3dv.fark[m].median()), sira=float(X3dv.sira[m].mean()),
                  r60_pos=float((X3dv.r60[m] > 0).mean()))
J["C3"] = dict(sayim=s3, n=int(len(X3dv)), rho=r0, alt95=float(np.quantile(bs, 0.025)), ust95=float(np.quantile(bs, 0.975)),
               sart_tuttu=bool(np.quantile(bs, 0.025) > 0), dilim=dt)
print("C3", json.dumps(J["C3"], ensure_ascii=False, default=float))

# Ç4: oynaklık üçlüsü ek eşleme
VT = np.full((n, u), -1, int)
for d in range(n):
    g = np.where(P["ok"][d] & np.isfinite(P["VOL"][d]))[0]
    if len(g) < 30:
        continue
    rk = np.argsort(np.argsort(P["VOL"][d, g], kind="stable"), kind="stable")
    VT[d, g] = rk * 3 // len(g)
out4 = []
for row in X3v.itertuples():
    gi = T.get_loc(row.giris); j = P["kol"][row.sembol]
    e = esle(P, gi, j, olB, anahtar=VT)
    out4.append(dict(giris=row.giris, hucre=row.hucre, fark=e["fark"] if e else np.nan, es_n=e["es_n"] if e else 0,
                     r60=row.r60, esli=e["esli_r60"] if e else np.nan, vt=VT[gi, j]))
X4 = pd.DataFrame(out4); X4v = X4.dropna(subset=["fark"])
ay4 = X4v.giris.dt.to_period("M").astype(str).to_numpy()
c4 = ozet(X4v.fark, ay4, np.random.default_rng(SEED))
c4h = {h: ozet(X4v.fark[X4v.hucre == h], ay4[(X4v.hucre == h).to_numpy()], np.random.default_rng(SEED)) for h in ("D1", "D2")}
J["C4"] = dict(n_girdi=len(X3v), n=int(len(X4v)), dusen=int(X4.fark.isna().sum()), birlesik=c4, hucre=c4h, sart_tuttu=bool(c4["alt95"] > 0),
               karar_kurali=karar(c4h, c4), es_n_ort=float(X4v.es_n.mean()), vt_dagilim=X4.vt.value_counts().to_dict(),
               r60_pos_olay=float((X4v.r60 > 0).mean()), esli_r60_ort=float(X4v.esli.mean()))
print("C4", json.dumps(J["C4"], ensure_ascii=False, default=float))

# Ç5: kuyruk
f = X3v.fark.to_numpy(); lo, hi = np.quantile(f, [0.01, 0.99]); mk = (f >= lo) & (f <= hi)
kir = ozet(f[mk], ay3[mk], np.random.default_rng(SEED))
win = ozet(np.clip(f, lo, hi), ay3, np.random.default_rng(SEED))
ilk = X3v.sort_values("giris").groupby("sembol").head(1)
ayi = ilk.giris.dt.to_period("M").astype(str).to_numpy()
ilk_oz = ozet(ilk.fark, ayi, np.random.default_rng(SEED))
med = ozet(f, ay3, np.random.default_rng(SEED), stat="median")
sira = ozet(X3v.sira.to_numpy() - 0.5, ay3, np.random.default_rng(SEED))
top = X3v.sort_values("fark", ascending=False)
pay_top10 = float(top.fark.head(10).sum() / X3v.fark.sum())
sem_kat = X3v.groupby("sembol").fark.agg(["count", "sum"]).sort_values("sum", ascending=False)
J["C5"] = dict(kirpik_1_99=kir, kirp_sinir=[float(lo), float(hi)], winsor_1_99=win, sembol_ilk=ilk_oz, medyan=med, sira_eksi_05=sira,
               en_buyuk10_toplam_payi=pay_top10, en_buyuk10=top.head(10)[["sembol", "giris", "r60", "fark"]].astype(str).to_dict("records"),
               sembol_katki_ilk5=sem_kat.head(5).reset_index().astype(str).to_dict("records"), sembol_n=int(X3v.sembol.nunique()),
               ust_sembol_haric=ozet(X3v.fark[X3v.sembol != sem_kat.index[0]], ay3[(X3v.sembol != sem_kat.index[0]).to_numpy()], np.random.default_rng(SEED)))
print("C5", json.dumps(J["C5"], ensure_ascii=False, default=float))

# Ç6: takvim
yr = X3v.giris.dt.year.astype(str) + np.where(X3v.giris.dt.year.isin([2022]), "-2y", np.where(X3v.giris.dt.year.isin([2026]), "-1y", ""))
J["C6"] = {k: dict(n=int(len(g)), ort=float(g.fark.mean()), medyan=float(g.fark.median()), r60_pos=float((g.r60 > 0).mean()),
                   esli_r60=float(g.esli_r60.mean())) for k, g in X3v.groupby(yr)}
print("C6", json.dumps(J["C6"], ensure_ascii=False, default=float))

# BİLGİ: B3 olayı vs eşleri tür karşılaştırması
ev, es = collections.defaultdict(list), collections.defaultdict(list)
for row in X3v.itertuples():
    gi = T.get_loc(row.giris); j = P["kol"][row.sembol]
    e = esle(P, gi, j, olB)
    for ad, Mx in (("oynaklik", P["VOL"]), ("likidite_TL", P["Lq"]), ("momentum60", P["M"])):
        ev[ad].append(Mx[gi, j]); es[ad].append(np.nanmedian(Mx[gi, e["es_idx"]]))
tur = {}
for ad in ev:
    a = np.array(ev[ad], float); b = np.array(es[ad], float)
    tur[ad] = dict(olay_medyan=float(np.nanmedian(a)), es_medyan_medyan=float(np.nanmedian(b)), oran=float(np.nanmedian(a) / np.nanmedian(b)),
                   olay_buyuk_payi=float(np.nanmean(a > b)))
J["tur"] = tur
print("tur", json.dumps(tur, ensure_ascii=False, default=float))
json.dump(J, open(os.path.join(OUT, "bolum3_kendi.json" if SEED == 329 else f"bolum3_tohum{SEED}.json"), "w"), ensure_ascii=False, indent=1, default=float)
