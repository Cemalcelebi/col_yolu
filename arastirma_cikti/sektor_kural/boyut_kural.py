# BOYUT KURALI ÖLÇÜMÜ (ön kayıt: BOYUT_ON_KAYIT.md). Oynak hisselerde (Cemal'in aldığı türden) 12 ay tutulan portföyün sonucu, hisse sayısına ve
# aynı / farklı sektör seçimine göre: -%50 ve +%100 olasılığı, ortanca, kötü %10. Rastgele çekilişle (sinyal yok); ABD 2016-22. Komut: say | kos.
import sys, os, json, logging
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
log = logging.getLogger("boyut_kural"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__))
A = dict(ufuk=252, cekilis=300, oynak_pay=0.20, likidite=500_000.0, fiyat=1.0, boot=500, tohum=2915, kayip=-0.50, kazanc=1.00, hesap_kayip=-0.30)
DON = (("d1619", "2016-01-01", "2018-12-31"), ("d2022", "2020-01-01", "2021-12-31")); KOL = [("K1", 1, None), ("K2S", 2, "ayni"), ("K2F", 2, "farkli"), ("K4S", 4, "ayni"), ("K4F", 4, "farkli"), ("K8F", 8, "farkli")]
def hazirla():
    import sektor_kural as SK
    M, end = SK.veri(); R, RB, I, S = SK.sepet(M, end); C, O, V = M["Close"], M["Open"], M["Volume"]; vol = R.rolling(60, min_periods=40).std(); dv = (C * V).rolling(20, min_periods=15).mean()
    uy = (C >= A["fiyat"]) & (dv >= A["likidite"]) & vol.notna(); oy = uy & vol.ge(vol.where(uy).quantile(1 - A["oynak_pay"], axis=1), axis=0); r12 = C.shift(-A["ufuk"]) / O.shift(-1) - 1
    ilk = pd.Series(C.index, index=C.index).groupby(C.index.strftime("%Y-%m")).first(); H = {}
    for dn, a, b in DON:
        for t in ilk[(ilk >= a) & (ilk <= b)]:
            m = oy.loc[t] & r12.loc[t].notna(); s = list(m.index[m]); H[(dn, t)] = (np.array([end[x] for x in s]), r12.loc[t, s].to_numpy(float))
    return H
def cek(g, r, n, tur, rng):
    if tur is None: return float(r[rng.integers(len(r))])
    e, c = np.unique(g, return_counts=True)
    if tur == "ayni":
        uy = e[c >= n]
        if not len(uy): return None
        return float(r[rng.choice(np.where(g == rng.choice(uy))[0], n, replace=False)].mean())
    if len(e) < n: return None
    return float(np.mean([r[rng.choice(np.where(g == x)[0])] for x in rng.choice(e, n, replace=False)]))
def ana(argv) -> int:
    kom = argv[1] if len(argv) > 1 else "say"; H = hazirla()
    if kom == "say":
        say = {dn: dict(ay=sum(1 for k in H if k[0] == dn), havuz_ortanca=float(np.median([len(v[1]) for k, v in H.items() if k[0] == dn])), endustri_ortanca=float(np.median([len(set(v[0])) for k, v in H.items() if k[0] == dn]))) for dn, _, _ in DON}
        json.dump(say, open(os.path.join(G, "boyut_sayim.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(say); return 0
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "BOYUT_ON_KAYIT.md")); rng = np.random.default_rng(A["tohum"]); X = []
    for (dn, t), (g, r) in H.items():
        for kol, n, tur in KOL:
            for _ in range(A["cekilis"]):
                x = cek(g, r, n, tur, rng)
                if x is not None: X.append((dn, str(t.date())[:7], kol, x))
    T = pd.DataFrame(X, columns=["donem", "ay", "kol", "R"]); out = {}
    for dn, d in T.groupby("donem"):
        o = {}
        for kol, k in d.groupby("kol"): o[kol] = dict(n=int(len(k)), ortanca=float(k.R.median()), ort=float(k.R.mean()), kotu10=float(k.R.quantile(0.10)), kayip50=float((k.R <= A["kayip"]).mean()), kazanc100=float((k.R >= A["kazanc"]).mean()), eksi=float((k.R < 0).mean()))
        for n in (2, 4):
            s = d[d.kol == f"K{n}S"]; f = d[d.kol == f"K{n}F"]; aylar = np.array(sorted(set(s.ay) & set(f.ay))); ps = s.assign(k=s.R <= A["kayip"]).groupby("ay").k.mean().reindex(aylar).to_numpy(); pf = f.assign(k=f.R <= A["kayip"]).groupby("ay").k.mean().reindex(aylar).to_numpy()
            b = [np.mean((ps - pf)[rng.integers(0, len(aylar), len(aylar))]) for _ in range(A["boot"])]; o[f"fark{n}"] = [float(np.mean(ps - pf)), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]
        for kol in ("K1", "K4F"):
            r = d[d.kol == kol].R.to_numpy(); o[f"hesap_{kol}"] = {str(f): float((f * r <= A["hesap_kayip"]).mean()) for f in (1.0, 0.55, 0.25)}
        out[dn] = o
    k1 = "DAĞITMAK İŞE YARIYOR" if all(v["K4F"]["kayip50"] <= 0.5 * v["K1"]["kayip50"] and v["K4F"]["ortanca"] >= v["K1"]["ortanca"] - 0.05 for v in out.values()) else "FARK YETERSİZ"
    k2 = "SEKTÖR YOĞUNLUĞU ZARARLI" if all(v["fark2"][1] > 0 and v["fark4"][1] > 0 for v in out.values()) else "AYIRMIYOR"
    json.dump(dict(ayar=A, hucre=out, karar=dict(dagitma=k1, sektor=k2)), open(os.path.join(G, "boyut_kural.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("KARAR:", k1, "|", k2)
    for dn, o in out.items():
        print(dn)
        for kol, _, _ in KOL: v = o[kol]; print(f"  {kol:<4} n {v['n']:>6}: ortanca %{100*v['ortanca']:+.0f}, ortalama %{100*v['ort']:+.0f}, kötü %10: %{100*v['kotu10']:+.0f} | -%50 ve altı %{100*v['kayip50']:.0f} | +%100 ve üstü %{100*v['kazanc100']:.0f} | zararda %{100*v['eksi']:.0f}")
        print(f"  aynı - farklı sektör '-%50' farkı: 2 hisse {100*o['fark2'][0]:+.1f} [{100*o['fark2'][1]:+.1f}; {100*o['fark2'][2]:+.1f}], 4 hisse {100*o['fark4'][0]:+.1f} [{100*o['fark4'][1]:+.1f}; {100*o['fark4'][2]:+.1f}] puan")
        print("  hesabın -%30 ve altına inme olasılığı (hesabın şu kadarı bu portföyde):", {k: {f: round(100 * p) for f, p in o[k].items()} for k in ("hesap_K1", "hesap_K4F")})
    return 0
if __name__ == "__main__":
    try: sys.exit(ana(sys.argv))
    except Exception as e:
        log.error("durdu: %r", e); raise
