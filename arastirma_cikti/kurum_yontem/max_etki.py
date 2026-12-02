# AŞIRI GÜNLÜK SIÇRAMA (MAX) ÖLÇÜMÜ (ön kayıt MAX_ON_KAYIT.md). Her ay sonu: hissenin o aydaki en büyük günlük getirisi (MAX); sonraki ay ve
# sonraki 12 ay getirisi MAX onluklarına göre. ABD ve AVRUPA, <= 2022 (kasa kapalı). Komut: say | kos.
import sys, os, json, logging
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("max_etki"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__))
A = dict(gun_en_az=15, likidite=500_000.0, fiyat_abd=1.0, kirp=(-1.0, 2.0), ay_hisse_en_az=50, boot=2000, tohum=2917)
DON = (("d1619", "2016-01", "2019-12"), ("d2022", "2020-01", "2022-11"))
def hisse(sem, d, pazar):
    if len(d) < 300: return None
    C, O, V = d["Close"], d["Open"], d["Volume"]; kur = d["Kur"] if "Kur" in d else 1.0; r = C.pct_change()
    g = pd.DataFrame({"r": r, "C": C, "O": O, "dv": (C * V * kur).rolling(20, min_periods=15).mean(), "vol": r.rolling(60, min_periods=40).std(), "ay": d.index.to_period("M")})
    T = g.groupby("ay").agg(MAX=("r", "max"), n=("r", "count"), Cson=("C", "last"), Oilk=("O", "first"), dv=("dv", "last"), vol=("vol", "last")); T = T[T.n >= A["gun_en_az"]]
    if len(T) < 3: return None
    T = T.reindex(pd.period_range(T.index.min(), T.index.max(), freq="M")); T["R1"] = T.Cson.shift(-1) / T.Oilk.shift(-1) - 1; T["R12"] = T.Cson.shift(-12) / T.Oilk.shift(-1) - 1
    T = T.dropna(subset=["MAX", "R1", "dv", "vol"]); T = T[(T.dv >= A["likidite"]) & ((T.Cson >= A["fiyat_abd"]) if pazar == "ABD" else True)]
    if not len(T): return None
    T = T.reset_index(names="ay"); T["sembol"] = sem; T["pazar"] = pazar; return T[["pazar", "sembol", "ay", "MAX", "vol", "R1", "R12"]]
def panel() -> pd.DataFrame:
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO); P = []
    for pz in ("ABD", "AVR"):
        V = MI.mi_veri(pz, GT.GT_YOL["acik"])["V"]; P += [x for x in (hisse(s, d, pz) for s, d in V.items()) if x is not None]
    P = pd.concat(P, ignore_index=True); P["ays"] = P.ay.astype(str); P["donem"] = None
    for ad, a, b in DON: P.loc[(P.ays >= a) & (P.ays <= b), "donem"] = ad
    P = P[P.donem.notna()].copy(); n = P.groupby(["pazar", "ays"]).sembol.transform("size"); P = P[n >= A["ay_hisse_en_az"]].copy()
    P["onluk"] = P.groupby(["pazar", "ays"]).MAX.transform(lambda v: np.ceil(v.rank(pct=True) * 10).clip(1, 10)).astype(int)
    P["vb"] = P.groupby(["pazar", "ays"]).vol.transform(lambda v: np.ceil(v.rank(pct=True) * 5).clip(1, 5)).astype(int)
    P["mb"] = P.groupby(["pazar", "ays", "vb"]).MAX.transform(lambda v: np.ceil(v.rank(pct=True) * 5).clip(1, 5)).astype(int); P["R1k"] = P.R1.clip(*A["kirp"]); return P
def bt(x, rng):
    x = np.asarray(x, float); b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(A["boot"])]; return [float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
def ana(argv) -> int:
    kom = argv[1] if len(argv) > 1 else "say"; P = panel()
    if kom == "say":
        s = {f"{pz}|{dn}": dict(hisse_ay=int(len(g)), ay=int(g.ays.nunique()), hisse=int(g.sembol.nunique())) for (pz, dn), g in P.groupby(["pazar", "donem"])}
        json.dump(s, open(os.path.join(G, "max_sayim.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(s); return 0
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "MAX_ON_KAYIT.md")); rng = np.random.default_rng(A["tohum"]); out = {}
    for (pz, dn), g in P.groupby(["pazar", "donem"]):
        m = g.groupby(["ays", "onluk"]).R1k.mean().unstack(); f = (m[10] - m[1]).dropna(); fo = (m[10] - m[[5, 6]].mean(axis=1)).dropna()
        q = g.groupby(["ays", "vb", "mb"]).R1k.mean().unstack(); cs = (q[5] - q[1]).groupby("ays").mean().dropna()
        def ol(x): return dict(n=int(len(x)), esik_max=float(x.MAX.median()), R1_ort=float(x.R1k.mean()), R1_med=float(x.R1.median()), ay_eksi20=float((x.R1 <= -0.20).mean()), ay_arti20=float((x.R1 >= 0.20).mean()),
                               y_n=int(x.R12.notna().sum()), y_med=float(x.R12.median()), y_eksi50=float((x.R12.dropna() <= -0.50).mean()), y_arti100=float((x.R12.dropna() >= 1.00).mean()))
        out[f"{pz}|{dn}"] = dict(ay=int(len(f)), onluk_ort={int(k): float(v) for k, v in m.mean().items()}, fark_10_1=bt(f, rng), fark_10_orta=bt(fo, rng), cift_siralama=bt(cs, rng), D1=ol(g[g.onluk == 1]), ORTA=ol(g[g.onluk.isin([5, 6])]), D10=ol(g[g.onluk == 10]), HEPSI=ol(g))
    abd = all(out[k]["fark_10_1"][2] < 0 for k in out if k.startswith("ABD")); avr = all(out[k]["fark_10_1"][2] < 0 for k in out if k.startswith("AVR")); yon = all(out[k]["fark_10_1"][0] < 0 for k in out)
    k = "KAÇINMA KURALI ADAYI (dört hücre)" if abd and avr else ("ABD-ADAY" if abd else ("YÖN VAR" if yon else "TUTMADI"))
    json.dump(dict(ayar=A, karar=k, hucre=out), open(os.path.join(G, "max_etki.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("KARAR:", k)
    for h, o in out.items():
        print(f"\n{h} ({o['ay']} ay): sonraki ay ortalama getirisi onluklara göre (1 = en sakin .. 10 = en çok sıçrayan):", " ".join(f"{100*o['onluk_ort'][i]:+.1f}" for i in range(1, 11)))
        print(f"   10 - 1 farkı {100*o['fark_10_1'][0]:+.2f} [{100*o['fark_10_1'][1]:+.2f}; {100*o['fark_10_1'][2]:+.2f}] puan/ay | 10 - orta {100*o['fark_10_orta'][0]:+.2f} [{100*o['fark_10_orta'][1]:+.2f}; {100*o['fark_10_orta'][2]:+.2f}] | oynaklık içinde (çift sıralama) {100*o['cift_siralama'][0]:+.2f} [{100*o['cift_siralama'][1]:+.2f}; {100*o['cift_siralama'][2]:+.2f}]")
        for ad in ("D1", "ORTA", "D10", "HEPSI"): v = o[ad]; print(f"   {ad:<5} ayın en büyük günü ortanca %{100*v['esik_max']:.0f} | sonraki ay: ortanca %{100*v['R1_med']:+.1f}, -%20 ve altı %{100*v['ay_eksi20']:.0f}, +%20 ve üstü %{100*v['ay_arti20']:.0f} | 12 ay: ortanca %{100*v['y_med']:+.0f}, -%50 ve altı %{100*v['y_eksi50']:.0f}, +%100 ve üstü %{100*v['y_arti100']:.0f} (n {v['y_n']})")
    return 0
if __name__ == "__main__":
    try: sys.exit(ana(sys.argv))
    except Exception as e:
        log.error("durdu: %r", e); raise
