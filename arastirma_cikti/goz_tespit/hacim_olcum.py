# HACİM ÖLÇÜMÜ (ön kayıt: HACIM_ON_KAYIT.md; Cemal 29 Kas 2026: 'hacim, yani aç'). H1: düşmüş hissede devasa hacim günü -> ertesi açılış girişi,
# 15 mum (önce +%20 / önce -%10; R15); kontrol = aynı hisse-dönemin düşmüş ama sıradan hacimli günleri. H2: o günün mum ölçüleri (alım mı satım mı)
# sonucu ayırıyor mu. H3: 'çölde hacim kurur' (bölge hacmi / önceki hacim) alım mumu sonrası kâr-zararı ayırıyor mu (k3_B). Komut: say | kos.
import sys, os, json, pickle, logging
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as sw
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("hacim_olcum"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__))
A = dict(mom=-0.30, vr=5.0, vr_kontrol=2.0, likidite=500_000.0, fiyat_abd=1.0, ufuk=15, kar=0.20, zarar=0.10, tekil=15, kontrol_en_az=30, boot=500, tohum=2912, fark=0.04, n_en_az=30)
DON = (("d1619", "2016-01-01", "2019-12-31"), ("d2022", "2020-01-01", "2022-12-31")); MUM = ["CLV", "ALT_FITIL", "GUN_GETIRI", "VR"]
def auc(a, b):
    a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if len(a) < 5 or len(b) < 5: return np.nan
    r = pd.Series(np.r_[a, b]).rank().to_numpy(); return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))
def hisse(sem: str, d: pd.DataFrame, pazar: str, sonuc: bool):
    """Bir hissenin bütün geçerli günleri: koşullar (yalnız <= i) ve, sonuc=True ise, i + 1 .. i + 15 sonucu."""
    O, H, L, C, V = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close", "Volume")); n = len(C); u = A["ufuk"]
    if n < 60 + u + 2: return None
    kur = d["Kur"].to_numpy(float) if "Kur" in d else np.ones(n); i = np.arange(60, n - u - 1); cs = np.cumsum(np.r_[0.0, V]); ds = np.cumsum(np.r_[0.0, C * V * kur])
    v20 = (cs[i] - cs[i - 20]) / 20; T = pd.DataFrame(dict(i=i, mom=C[i] / C[i - 60] - 1, vr=np.where(v20 > 0, V[i] / np.where(v20 > 0, v20, 1), np.nan), dv20=(ds[i] - ds[i - 20]) / 20, fiyat=C[i]))
    gt = d.index[i + 1]; son = d.index[i + u]; T["donem"] = None
    for ad, a, b in DON: T.loc[(gt >= a) & (gt <= b) & (son <= pd.Timestamp("2022-12-31")), "donem"] = ad
    T = T[T.donem.notna() & (T.mom <= A["mom"]) & (T.dv20 >= A["likidite"]) & ((T.fiyat >= A["fiyat_abd"]) if pazar == "ABD" else True) & T.vr.notna()].copy()
    if not len(T): return None
    T["tur"] = np.where(T.vr >= A["vr"], "OLAY", np.where(T.vr < A["vr_kontrol"], "KONTROL", "ARA")); T = T[T.tur != "ARA"]
    ol = T[T.tur == "OLAY"]; tut = []; son_i = -10 ** 9
    for j in ol.i.to_numpy():
        if j - son_i >= A["tekil"]: tut.append(j); son_i = j
    T = T[(T.tur == "KONTROL") | T.i.isin(tut)].copy(); ii = T.i.to_numpy(); T["sembol"] = sem; T["pazar"] = pazar; T["ay"] = pd.DatetimeIndex(d.index[ii + 1]).strftime("%Y-%m"); T["tarih"] = d.index[ii]
    boy = H[ii] - L[ii]; T["CLV"] = np.where(boy > 0, (C[ii] - L[ii]) / np.where(boy > 0, boy, 1), np.nan); T["ALT_FITIL"] = np.where(boy > 0, (np.minimum(O[ii], C[ii]) - L[ii]) / np.where(boy > 0, boy, 1), np.nan)
    T["GUN_GETIRI"] = C[ii] / C[ii - 1] - 1; T["YESIL"] = (C[ii] > O[ii]).astype(float); T["VR"] = T.vr
    if sonuc:
        e = O[ii + 1]; Hw = sw(H, u)[ii + 1]; Lw = sw(L, u)[ii + 1]; up = Hw >= (1 + A["kar"]) * e[:, None]; dn = Lw <= (1 - A["zarar"]) * e[:, None]
        iu = np.where(up.any(1), up.argmax(1), 99); ia = np.where(dn.any(1), dn.argmax(1), 99); T["s"] = np.where(iu < ia, 1, np.where(ia < iu, -1, np.where(iu < 99, 2, 0))); T["R15"] = C[ii + u] / e - 1
    return T
def panel(pazar: str, sonuc: bool) -> pd.DataFrame:
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO); V = MI.mi_veri(pazar, GT.GT_YOL["acik"])["V"]; P = [hisse(s, d, pazar, sonuc) for s, d in V.items()]; return pd.concat([p for p in P if p is not None], ignore_index=True)
def boot(x: np.ndarray, ay: np.ndarray, rng) -> list:
    aylar = np.unique(ay); idx = {a: np.where(ay == a)[0] for a in aylar}; b = [np.nanmean(x[np.concatenate([idx[a] for a in rng.choice(aylar, len(aylar))])]) for _ in range(A["boot"])]
    return [float(np.nanmean(x)), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
def h1h2(P: pd.DataFrame, rng) -> dict:
    out = {}
    for (pz, dn), g in P.groupby(["pazar", "donem"]):
        ol = g[g.tur == "OLAY"]; ko = g[g.tur == "KONTROL"]; K = ko.groupby("sembol").agg(n=("R15", "size"), r=("R15", "mean"), kar=("s", lambda v: (v == 1).mean()), zar=("s", lambda v: (v == -1).mean()))
        K = K[K.n >= A["kontrol_en_az"]]; e = ol[ol.sembol.isin(K.index)]; k = K.loc[e.sembol]; ay = e.ay.to_numpy(); o = dict(n_olay=int(len(ol)), n_kontrollu=int(len(e)), hisse=int(e.sembol.nunique()), ay=int(len(np.unique(ay))))
        if len(e) >= A["n_en_az"]:
            o.update(R15=float(e.R15.mean()), R15_med=float(e.R15.median()), kontrol_R15=float(k.r.mean()), kar_pay=float((e.s == 1).mean()), zarar_pay=float((e.s == -1).mean()), hicbiri=float((e.s == 0).mean()), kontrol_kar=float(k.kar.mean()), kontrol_zarar=float(k.zar.mean()),
                     TF15=boot(e.R15.to_numpy() - k.r.to_numpy(), ay, rng), kar_fark=boot((e.s.to_numpy() == 1) - k.kar.to_numpy(), ay, rng), zarar_fark=boot((e.s.to_numpy() == -1) - k.zar.to_numpy(), ay, rng))
            y = e.s.to_numpy(); o["mum"] = {m: auc(e[m].to_numpy(float)[y == 1], e[m].to_numpy(float)[y == -1]) for m in MUM}; o["mum_n"] = [int((y == 1).sum()), int((y == -1).sum())]
            for ad, m in (("yesil", e.YESIL == 1), ("kirmizi", e.YESIL == 0)): o[ad] = dict(n=int(m.sum()), kar=float((e.s[m] == 1).mean()), zarar=float((e.s[m] == -1).mean()), R15=float(e.R15[m].mean()))
            for ad, m in (("clv_ust", e.CLV >= 0.67), ("clv_alt", e.CLV <= 0.33)): o[ad] = dict(n=int(m.sum()), kar=float((e.s[m] == 1).mean()), zarar=float((e.s[m] == -1).mean()), R15=float(e.R15[m].mean()))
        out[f"{pz}|{dn}"] = o
    return out
def h3(rng) -> dict:
    import MUM_IZI as MI, GOZ_TESPIT as GT
    B = pickle.load(open("/root/.kasa/ham/goz_tespit/k3/k3_B.pkl", "rb")); B = B[(B.pazar == "ABD") & (~B.kir_kesik) & (B.kol == "ANA") & B.s5.isin([1, -1])].copy(); V = MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]; x = []
    for r in B.itertuples():
        v = V[r.sembol]["Volume"].to_numpy(float); s, t = int(r.s), int(r.t); o = v[max(0, s - 60):s].mean() if s >= 20 else np.nan; x.append(v[s:t + 1].mean() / o if o and o > 0 else np.nan)
    B["KURUMA"] = x; B["ay"] = pd.to_datetime(B.giris_tarih).dt.strftime("%Y-%m"); out = {}
    for dn, g in B.groupby("donem"):
        v = g.KURUMA.to_numpy(float); y = g.s5.to_numpy(); ay = g.ay.to_numpy(); aylar = np.unique(ay); idx = {a: np.where(ay == a)[0] for a in aylar}; bs = []
        for _ in range(A["boot"]):
            ii = np.concatenate([idx[a] for a in rng.choice(aylar, len(aylar))]); bs.append(auc(v[ii][y[ii] == 1], v[ii][y[ii] == -1]))
        q = pd.qcut(pd.Series(v).rank(method="first"), 5, labels=False).to_numpy(); out[dn] = dict(n=int(len(g)), auc=auc(v[y == 1], v[y == -1]), alt=float(np.nanpercentile(bs, 2.5)), ust=float(np.nanpercentile(bs, 97.5)), med=float(np.nanmedian(v)),
                                                                                        beslik=[dict(ort=float(np.nanmedian(v[q == i])), kar=float((y[q == i] == 1).mean())) for i in range(5)])
    return out
def ana(argv) -> int:
    kom = argv[1] if len(argv) > 1 else "say"
    if kom == "say":
        for pz in ("ABD", "AVR"):
            try: P = panel(pz, False); print(pz, P.groupby(["donem", "tur"]).size().unstack().to_dict("index"), "| olaylı hisse", P[P.tur == "OLAY"].sembol.nunique())
            except Exception as e: print(pz, "okunamadı:", repr(e)[:120])
        return 0
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "HACIM_ON_KAYIT.md")); rng = np.random.default_rng(A["tohum"]); P = []
    for pz in ("ABD", "AVR"):
        try: P.append(panel(pz, True))
        except Exception as e: log.warning("%s okunamadı: %r", pz, e)
    P = pd.concat(P, ignore_index=True); R = dict(ayar=A, h1h2=h1h2(P, rng), h3=h3(rng)); json.dump(R, open(os.path.join(G, "hacim_olcum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    P[P.tur == "OLAY"].to_pickle("/root/.kasa/ham/goz_tespit/hacim_olay.pkl")
    for k, o in R["h1h2"].items():
        print(f"\n{k}: olay {o['n_olay']}, kontrollü {o['n_kontrollu']}, hisse {o['hisse']}, ay {o['ay']}")
        if "TF15" in o:
            print(f"  15 mum getirisi: olay %{100*o['R15']:+.1f} (ortanca %{100*o['R15_med']:+.1f}), kontrol %{100*o['kontrol_R15']:+.1f}; fark {100*o['TF15'][0]:+.1f} [{100*o['TF15'][1]:+.1f}; {100*o['TF15'][2]:+.1f}]")
            print(f"  önce +%20: olay %{100*o['kar_pay']:.0f}, kontrol %{100*o['kontrol_kar']:.0f}; fark {100*o['kar_fark'][0]:+.1f} [{100*o['kar_fark'][1]:+.1f}; {100*o['kar_fark'][2]:+.1f}] | önce -%10: olay %{100*o['zarar_pay']:.0f}, kontrol %{100*o['kontrol_zarar']:.0f}; fark {100*o['zarar_fark'][0]:+.1f} [{100*o['zarar_fark'][1]:+.1f}; {100*o['zarar_fark'][2]:+.1f}] | hiçbiri %{100*o['hicbiri']:.0f}")
            print("  mum AUC (kâr önce / zarar önce; n %s):" % o["mum_n"], {m: round(v, 3) for m, v in o["mum"].items()})
            print("  ", {a: (o[a]["n"], round(100 * o[a]["kar"]), round(100 * o[a]["zarar"]), round(100 * o[a]["R15"], 1)) for a in ("yesil", "kirmizi", "clv_ust", "clv_alt")}, "(n, önce +%20, önce -%10, R15)")
    print("\nH3 KURUMA (bölge hacmi / önceki 60 mum hacmi; alım mumu sonrası kâr-zarar; ABD ANA):")
    for dn, o in R["h3"].items(): print(f"  {dn}: n {o['n']}, AUC {o['auc']:.3f} [{o['alt']:.3f}; {o['ust']:.3f}], ortanca {o['med']:.2f}; beşlik (ortanca, kâr önce %):", [(round(b['ort'], 2), round(100 * b['kar'])) for b in o["beslik"]])
    return 0
if __name__ == "__main__":
    try: sys.exit(ana(sys.argv))
    except Exception as e:
        log.error("durdu: %r", e); raise
