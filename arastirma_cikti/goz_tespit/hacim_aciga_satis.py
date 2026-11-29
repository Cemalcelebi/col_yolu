# HACİM-2: AÇIĞA SATIŞ HACMİ (ön kayıt HACIM2_ON_KAYIT.md). Ç284'ün devasa hacim olaylarında (ABD), olay günü açığa satış payı (FINRA günlük
# açığa satış hacmi dosyaları; borsa dışı raporlanan işlemler) sonucu ayırıyor mu. Komut: indir | say | kos. Ham dosyalar repoya konmaz.
import sys, os, json, subprocess, logging
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("hacim_aciga_satis"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__)); HAM = "/root/.kasa/ham/finra"; OLAY = "/root/.kasa/ham/goz_tespit/hacim_olay.pkl"
A = dict(bas="2018-08-01", son="2022-12-30", onceki=20, onceki_en_az=10, boot=500, tohum=2913, fark=0.04, n_en_az=30)
DON = (("d1819", "2018-08-01", "2019-12-31"), ("d2022", "2020-01-01", "2022-12-31")); OLC = ["SVR_GUN", "SVR_GORELI"]
def auc(a, b):
    a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if len(a) < 5 or len(b) < 5: return np.nan
    r = pd.Series(np.r_[a, b]).rank().to_numpy(); return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))
def olaylar() -> pd.DataFrame:
    E = pd.read_pickle(OLAY); E = E[(E.pazar == "ABD") & (E.tarih >= A["bas"])].copy(); E["fs"] = E.sembol.str.replace("-", ".", regex=False); E["donem2"] = None
    for ad, a, b in DON: E.loc[(E.tarih >= a) & (E.tarih <= b), "donem2"] = ad
    return E[E.donem2.notna()]
def indir() -> int:
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO); os.makedirs(HAM, exist_ok=True); E = olaylar(); sem = set(E.fs); gunler = [t for t in MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]["AAPL"].index if pd.Timestamp(A["bas"]) <= t <= pd.Timestamp(A["son"])]
    def al(t):
        g = t.strftime("%Y%m%d")
        for _ in range(3):
            r = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", f"https://cdn.finra.org/equity/regsho/daily/CNMSshvol{g}.txt"], capture_output=True)
            x = r.stdout.decode("utf-8", "replace")
            if x.startswith("Date|Symbol"):
                R = [q.split("|") for q in x.splitlines()[1:]]; return [(g, q[1], float(q[2]), float(q[4])) for q in R if len(q) >= 5 and q[1] in sem]
        return None
    with ThreadPoolExecutor(8) as ex: S = list(ex.map(al, gunler))
    yok = [gunler[i].strftime("%Y-%m-%d") for i, s in enumerate(S) if s is None]; D = pd.DataFrame([r for s in S if s for r in s], columns=["gun", "fs", "kisa", "toplam"]); D["tarih"] = pd.to_datetime(D.gun); D.drop(columns="gun").to_pickle(os.path.join(HAM, "svr.pkl"))
    print("gün", len(gunler), "inen", len(gunler) - len(yok), "inmeyen", len(yok), yok[:5], "| satır", len(D), "| hisse", D.fs.nunique()); return 0
def birlestir() -> pd.DataFrame:
    E = olaylar(); D = pd.read_pickle(os.path.join(HAM, "svr.pkl")); D = D[D.toplam > 0].sort_values(["fs", "tarih"]); D["svr"] = D.kisa / D.toplam
    D["onc"] = D.groupby("fs").svr.transform(lambda v: v.shift().rolling(A["onceki"], min_periods=A["onceki_en_az"]).mean())
    E = E.merge(D[["fs", "tarih", "svr", "onc", "toplam"]], on=["fs", "tarih"], how="left"); E["SVR_GUN"] = E.svr; E["SVR_GORELI"] = E.svr - E.onc; return E
def ana(argv) -> int:
    kom = argv[1] if len(argv) > 1 else "say"
    if kom == "indir": return indir()
    E = birlestir()
    if kom == "say":
        print(E.groupby("donem2").agg(olay=("i", "size"), svr_var=("SVR_GUN", lambda v: v.notna().sum()), goreli_var=("SVR_GORELI", lambda v: v.notna().sum())).to_dict("index")); print("SVR_GUN dağılımı:", E.SVR_GUN.describe()[["25%", "50%", "75%"]].round(3).to_dict()); return 0
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "HACIM2_ON_KAYIT.md")); rng = np.random.default_rng(A["tohum"]); R = {}
    for dn, g in E.groupby("donem2"):
        o = dict(n=int(len(g)))
        for m in OLC:
            x = g.dropna(subset=[m]); y = x.s.to_numpy(); v = x[m].to_numpy(float); ay = x.ay.to_numpy(); aylar = np.unique(ay); idx = {a: np.where(ay == a)[0] for a in aylar}; bs = []; bf = []
            q = pd.qcut(pd.Series(v).rank(method="first"), 3, labels=False).to_numpy(); kar = (y == 1).astype(float); zar = (y == -1).astype(float); r15 = x.R15.to_numpy()
            for _ in range(A["boot"]):
                ii = np.concatenate([idx[a] for a in rng.choice(aylar, len(aylar))]); bs.append(auc(v[ii][y[ii] == 1], v[ii][y[ii] == -1])); bf.append(kar[ii][q[ii] == 2].mean() - kar[ii][q[ii] == 0].mean())
            o[m] = dict(n=int(len(x)), n_kar=int(kar.sum()), n_zarar=int(zar.sum()), auc=auc(v[y == 1], v[y == -1]), alt=float(np.nanpercentile(bs, 2.5)), ust=float(np.nanpercentile(bs, 97.5)),
                        ucluk=[dict(ort=float(np.median(v[q == i])), n=int((q == i).sum()), kar=float(kar[q == i].mean()), zarar=float(zar[q == i].mean()), R15=float(r15[q == i].mean()), R15_med=float(np.median(r15[q == i]))) for i in range(3)],
                        kar_fark=[float(kar[q == 2].mean() - kar[q == 0].mean()), float(np.nanpercentile(bf, 2.5)), float(np.nanpercentile(bf, 97.5))])
        R[dn] = o
    kar = {m: ("AYIRICI ADAYI" if all(np.isfinite(R[d][m]["auc"]) for d in R) and len({np.sign(R[d][m]["auc"] - 0.5) for d in R}) == 1 and all(abs(R[d][m]["auc"] - 0.5) >= A["fark"] and (R[d][m]["alt"] > 0.5 or R[d][m]["ust"] < 0.5) for d in R) else "AYIRMIYOR") for m in OLC}
    json.dump(dict(ayar=A, hucre=R, karar=kar), open(os.path.join(G, "hacim_aciga_satis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for dn, o in R.items():
        print(f"\n{dn}: olay {o['n']}")
        for m in OLC:
            x = o[m]; print(f"  {m}: n {x['n']} (kâr {x['n_kar']} / zarar {x['n_zarar']}), AUC {x['auc']:.3f} [{x['alt']:.3f}; {x['ust']:.3f}] -> {kar[m]}; üst - alt üçlük 'önce +%20' farkı {100*x['kar_fark'][0]:+.1f} [{100*x['kar_fark'][1]:+.1f}; {100*x['kar_fark'][2]:+.1f}]")
            print("     üçlükler (ortanca, n, önce +%20, önce -%10, R15 ort, R15 ortanca):", [(round(u['ort'], 3), u['n'], round(100 * u['kar']), round(100 * u['zarar']), round(100 * u['R15'], 1), round(100 * u['R15_med'], 1)) for u in x["ucluk"]])
    return 0
if __name__ == "__main__":
    try: sys.exit(ana(sys.argv))
    except Exception as e:
        log.error("durdu: %r", e); raise
