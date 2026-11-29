# ALIM MUMU FARK ARAŞTIRMASI (ön kayıt: ALIM_MUMU_ON_KAYIT.md). Alım mumu (tavan kırılımı) gelen K3 olaylarında KÂR ÖNCE ile ZARAR ÖNCE
# arasında 11 özelliğin farkı; iki dönem; ay kümeli bootstrap. Getirisiz adım yok: sonuç k3_B.s5 (Ç272 simetrik ilk dokunuş). Yalnız ABD.
import sys, os, json, pickle, logging
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("alim_mumu_fark"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__)); OZ = ["BM_BOY", "BM_GOVDE", "BM_ASIM", "BM_HACIM", "BEKLEME", "BM_KAPANIS_YER", "KUTU_YUZDE", "ARA_DIP", "MOM60", "BM_GETIRI", "GIRIS_BOSLUK"]
ESIK = dict(fark=0.04, boot=500, tohum=2911)
def auc(a: np.ndarray, b: np.ndarray) -> float:
    a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if not len(a) or not len(b): return np.nan
    r = pd.Series(np.r_[a, b]).rank().to_numpy(); return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))
def ozellik(d: pd.DataFrame, r) -> dict:
    O, H, L, C, V = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close", "Volume")); s, t, b = int(r.s), int(r.t), int(r.b)
    if pd.Timestamp(d.index[t]) != pd.Timestamp(r.tarih) or abs(O[b + 1] - r.E0) > 1e-9 * max(1.0, abs(r.E0)): raise ValueError(f"olay - veri uyuşmuyor: {r.sembol} t={t}")
    if not (b > t and C[b] > r.TAVAN): raise ValueError(f"alım mumu tanımı tutmuyor: {r.sembol} b={b}")
    kutu = r.TAVAN - r.DIP; boy = H[b] - L[b]; vb = V[s:t + 1].mean()
    return dict(BM_BOY=boy / kutu, BM_GOVDE=abs(C[b] - O[b]) / boy if boy > 0 else np.nan, BM_ASIM=C[b] / r.TAVAN - 1, BM_HACIM=V[b] / vb if vb > 0 else np.nan, BEKLEME=float(r.kbar),
                BM_KAPANIS_YER=(C[b] - L[b]) / boy if boy > 0 else np.nan, KUTU_YUZDE=kutu / r.DIP, ARA_DIP=(L[t + 1:b + 1].min() - r.DIP) / kutu, MOM60=C[b] / C[b - 60] - 1 if b >= 60 else np.nan,
                BM_GETIRI=C[b] / C[b - 1] - 1, GIRIS_BOSLUK=O[b + 1] / C[b] - 1)
def hucre(X: pd.DataFrame, rng) -> dict:
    k = X[X.s5 == 1]; z = X[X.s5 == -1]; ay = X.ay.to_numpy(); aylar = np.unique(ay); out = {"n_kar": int(len(k)), "n_zarar": int(len(z)), "ay": int(len(aylar)), "kar_pay": float(len(k) / len(X))}
    idx = {a: np.where(ay == a)[0] for a in aylar}
    for o in OZ:
        v = X[o].to_numpy(float); y = X.s5.to_numpy(); A = auc(v[y == 1], v[y == -1]); bs = []
        for _ in range(ESIK["boot"]):
            ii = np.concatenate([idx[a] for a in rng.choice(aylar, len(aylar))]); bs.append(auc(v[ii][y[ii] == 1], v[ii][y[ii] == -1]))
        out[o] = dict(auc=A, alt=float(np.nanpercentile(bs, 2.5)), ust=float(np.nanpercentile(bs, 97.5)), med_kar=float(np.nanmedian(v[y == 1])), med_zarar=float(np.nanmedian(v[y == -1])))
    return out
def ana() -> int:
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "ALIM_MUMU_ON_KAYIT.md"))
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO)
    B = pickle.load(open("/root/.kasa/ham/goz_tespit/k3/k3_B.pkl", "rb")); B = B[(B.pazar == "ABD") & (~B.kir_kesik)].copy(); V = MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]
    F = pd.DataFrame([ozellik(V[r.sembol], r) for r in B.itertuples()], index=B.index); B = pd.concat([B, F], axis=1); B["ay"] = pd.to_datetime(B.giris_tarih if "giris_tarih" in B else B.tarih).dt.strftime("%Y-%m")
    taban = {f"{kol}|{dn}": dict(n=int(len(g)), kar=float((g.s5 == 1).mean()), zarar=float((g.s5 == -1).mean()), ayni=float((g.s5 == 2).mean()), kontrol_kar=float(g.tb_s5.mean()) if "tb_s5" in g else None) for (kol, dn), g in B.groupby(["kol", "donem"])}
    X = B[B.s5.isin([1, -1])]; rng = np.random.default_rng(ESIK["tohum"]); S = {}
    for ad, m in (("ANA", X.kol == "ANA"), ("UC_KOL", X.kol.notna())):
        for dn in ("d1619", "d2022"): S[f"{ad}|{dn}"] = hucre(X[m & (X.donem == dn)], rng)
    karar = {}
    for o in OZ:
        a, b = S["ANA|d1619"][o], S["ANA|d2022"][o]; yon = np.sign(a["auc"] - 0.5) == np.sign(b["auc"] - 0.5)
        gec = bool(yon and min(abs(a["auc"] - 0.5), abs(b["auc"] - 0.5)) >= ESIK["fark"] and all((q["alt"] > 0.5) or (q["ust"] < 0.5) for q in (a, b)))
        karar[o] = dict(karar="FARK ADAYI" if gec else "FARK YOK", uc_kol_ayni_yon=bool(np.sign(S["UC_KOL|d1619"][o]["auc"] - 0.5) == np.sign(S["UC_KOL|d2022"][o]["auc"] - 0.5) == np.sign(a["auc"] - 0.5)))
    bes = {}
    for o in [o for o in OZ if karar[o]["karar"] == "FARK ADAYI"] or sorted(OZ, key=lambda o: -min(abs(S["ANA|d1619"][o]["auc"] - 0.5), abs(S["ANA|d2022"][o]["auc"] - 0.5)))[:2]:
        for dn in ("d1619", "d2022"):
            g = X[(X.kol == "ANA") & (X.donem == dn)].dropna(subset=[o]); q = pd.qcut(g[o].rank(method="first"), 5, labels=False)
            bes[f"{o}|{dn}"] = [dict(beslik=int(i) + 1, n=int((q == i).sum()), ort=float(g[o][q == i].median()), kar_pay=float((g.s5[q == i] == 1).mean())) for i in range(5)]
    json.dump(dict(esik=ESIK, taban=taban, hucre=S, karar=karar, beslik=bes), open(os.path.join(G, "alim_mumu_fark.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("TABAN (bütün tavan kırılımı olayları; kâr önce / zarar önce / aynı mum; kontrol = aynı hissenin sıradan kırılımları):")
    for k, v in taban.items(): print(f"  {k}: n {v['n']}, kâr önce %{100*v['kar']:.0f}, zarar önce %{100*v['zarar']:.0f}, aynı mum %{100*v['ayni']:.0f}" + (f", kontrol kâr önce %{100*v['kontrol_kar']:.0f}" if v['kontrol_kar'] is not None else ""))
    print("\nÖZELLİK   | ANA 2016-19 AUC [aralık] | ANA 2020-22 AUC [aralık] | karar | ortanca kâr / zarar (2020-22)")
    for o in OZ:
        a, b = S["ANA|d1619"][o], S["ANA|d2022"][o]; print(f"{o:<15}| {a['auc']:.3f} [{a['alt']:.3f}; {a['ust']:.3f}] | {b['auc']:.3f} [{b['alt']:.3f}; {b['ust']:.3f}] | {karar[o]['karar']:<10} | {b['med_kar']:.3f} / {b['med_zarar']:.3f}")
    print("hücre n (kâr / zarar):", {k: (v["n_kar"], v["n_zarar"], v["ay"]) for k, v in S.items()})
    for k, v in bes.items(): print(k, [(x["beslik"], round(x["ort"], 3), round(100 * x["kar_pay"])) for x in v])
    return 0
if __name__ == "__main__":
    try: sys.exit(ana())
    except Exception as e:
        log.error("ölçüm durdu: %r", e); raise
