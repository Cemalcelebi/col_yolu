# SEKTÖR KURALI ÖLÇÜMÜ (ön kayıt: SEKTOR_KURAL_ON_KAYIT.md; Cemal 29 Kas 2026: 'aç'). S1: 'sektör sepeti 50 günlük ortalamasının üstündeyken tut,
# altına inince çık' kuralı, sepeti hep tutmaya göre (getiri, en büyük düşüş, yanlış alarm). S2: oynak hisselerde giriş günü sektör durumu
# (üstünde / altında) sonraki 60 günü ayırıyor mu. ABD, endüstri etiketleri sektor_ABD.csv, 2016-22. Komut: say | kos.
import sys, os, json, logging
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("sektor_kural"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__)); KOK = "/home/user/col_yolu"
A = dict(uye_en_az=15, gun_uye_en_az=8, ort=50, gecikme=2, maliyet=0.002, kirp=(-0.5, 1.0), ufuk=60, adim=5, oynak_pay=0.20, oynak_pencere=60, likidite=500_000.0, fiyat=1.0, dusus=0.30, boot=500, tohum=2914)
DON = (("d1619", "2016-01-01", "2019-12-31"), ("d2022", "2020-01-01", "2022-12-31"))
def veri():
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO); V = MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]; E = pd.read_csv(os.path.join(KOK, "sektor_ABD.csv")); E["s"] = E.sembol.str.replace(".AM", "", regex=False)
    E = E[(E.endustri != "BILINMIYOR") & E.s.isin(V)]; n = E.endustri.value_counts(); E = E[E.endustri.isin(n[n >= A["uye_en_az"]].index)]; sem = list(E.s)
    M = {k: pd.DataFrame({s: V[s][k] for s in sem}) for k in ("Open", "Low", "Close", "Volume")}; return M, dict(zip(E.s, E.endustri))
def sepet(M, end):
    C = M["Close"]; R = pd.DataFrame({s: C[s].dropna().pct_change() for s in C}).reindex(C.index).clip(*A["kirp"]); g = pd.Series(end)
    RB = pd.DataFrame({e: R[list(g.index[g == e])].mean(axis=1).where(R[list(g.index[g == e])].notna().sum(axis=1) >= A["gun_uye_en_az"]) for e in sorted(set(end.values()))})
    I = (1 + RB.fillna(0)).cumprod(); S = (I > I.rolling(A["ort"]).mean()) & I.rolling(A["ort"]).mean().notna() & RB.notna(); return R, RB, I, S
def olc(r: pd.Series) -> dict:
    r = r.dropna(); c = (1 + r).cumprod(); return dict(yillik=float(c.iloc[-1] ** (252 / len(r)) - 1), dusus=float((c / c.cummax() - 1).min()), gun=int(len(r)))
def s1(RB, S, rng) -> dict:
    pos = S.shift(A["gecikme"]).fillna(False).astype(float); st = pos * RB - A["maliyet"] * pos.diff().abs().fillna(0); out = {}
    for ad, a, b in DON:
        x = st.loc[a:b]; h = RB.loc[a:b]; p = pos.loc[a:b]; ps = x.mean(axis=1); ph = h.mean(axis=1); ay = ps.index.strftime("%Y-%m").to_numpy(); aylar = np.unique(ay); idx = {m: np.where(ay == m)[0] for m in aylar}; d = (ps - ph).to_numpy(); bs = []
        for _ in range(A["boot"]):
            ii = np.concatenate([idx[m] for m in rng.choice(aylar, len(aylar))]); bs.append(252 * np.nanmean(d[ii]))
        tr = []
        for e in p.columns:
            q = p[e].to_numpy(); r = x[e].fillna(0).to_numpy(); bas = np.where(np.diff(np.r_[0, q]) == 1)[0]; bit = np.where(np.diff(np.r_[q, 0]) == -1)[0]
            tr += [float(np.prod(1 + r[i:j + 1]) - 1) for i, j in zip(bas, bit)]
        se = {e: (olc(x[e].fillna(0)), olc(h[e].fillna(0))) for e in p.columns}; tr = np.array(tr)
        out[ad] = dict(kural=olc(ps), tut=olc(ph), fark_yillik=[float(252 * np.nanmean(d)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], icerde=float(p.mean().mean()), islem=int(len(tr)), islem_endustri_yil=float(len(tr) / p.shape[1] / (len(p) / 252)),
                       yanlis_alarm=float((tr < 0).mean()), islem_ort=float(tr.mean()), islem_med=float(np.median(tr)), endustri=int(p.shape[1]), kural_iyi=int(sum(v[0]["yillik"] > v[1]["yillik"] for v in se.values())), dusus_az=int(sum(v[0]["dusus"] > v[1]["dusus"] for v in se.values())),
                       med_dusus_kural=float(np.median([v[0]["dusus"] for v in se.values()])), med_dusus_tut=float(np.median([v[1]["dusus"] for v in se.values()])))
    return out
def s2_panel(M, end, R, S, sonuc: bool) -> pd.DataFrame:
    C, O, L, V = M["Close"], M["Open"], M["Low"], M["Volume"]; vol = R.rolling(A["oynak_pencere"], min_periods=40).std(); dv = (C * V).rolling(20, min_periods=15).mean(); uy = (C >= A["fiyat"]) & (dv >= A["likidite"]) & vol.notna()
    esik = vol.where(uy).quantile(1 - A["oynak_pay"], axis=1); oy = uy & vol.ge(esik, axis=0); gun = C.index[::A["adim"]]; g = pd.Series(end); Sg = S.reindex(columns=[g[s] for s in C.columns]); Sg.columns = C.columns
    T = oy.loc[gun].stack(); T = T[T].index.to_frame(index=False); T.columns = ["tarih", "sembol"]; T["ust"] = Sg.stack().reindex(pd.MultiIndex.from_frame(T[["tarih", "sembol"]])).to_numpy()
    gir = O.shift(-1); T["giris_t"] = pd.Series(C.index, index=C.index).shift(-1).reindex(T.tarih).to_numpy(); T["son_t"] = pd.Series(C.index, index=C.index).shift(-A["ufuk"]).reindex(T.tarih).to_numpy(); T["donem"] = None
    for ad, a, b in DON: T.loc[(T.giris_t >= a) & (T.giris_t <= b) & (T.son_t <= pd.Timestamp("2022-12-31")), "donem"] = ad
    T = T[T.donem.notna()].copy(); T["ay"] = pd.to_datetime(T.giris_t).dt.strftime("%Y-%m")
    if sonuc:
        r60 = C.shift(-A["ufuk"]) / gir - 1; lm = L.rolling(A["ufuk"], min_periods=30).min().shift(-A["ufuk"]) / gir - 1; mi = pd.MultiIndex.from_frame(T[["tarih", "sembol"]])
        T["R60"] = r60.stack().reindex(mi).to_numpy(); T["DD"] = (lm.stack().reindex(mi).to_numpy() <= -A["dusus"]).astype(float); T = T.dropna(subset=["R60"])
    return T
def s2(T: pd.DataFrame, rng) -> dict:
    out = {}
    for dn, g in T.groupby("donem"):
        u = g[g.ust == True]; a = g[g.ust == False]; ay = g.ay.to_numpy(); aylar = np.unique(ay); idx = {m: np.where(ay == m)[0] for m in aylar}; us = (g.ust == True).to_numpy(); r = g.R60.to_numpy(); dd = g.DD.to_numpy(); b1 = []; b2 = []
        for _ in range(A["boot"]):
            ii = np.concatenate([idx[m] for m in rng.choice(aylar, len(aylar))]); b1.append(r[ii][us[ii]].mean() - r[ii][~us[ii]].mean()); b2.append(dd[ii][us[ii]].mean() - dd[ii][~us[ii]].mean())
        out[dn] = dict(n_ust=int(len(u)), n_alt=int(len(a)), R60_ust=float(u.R60.mean()), R60_alt=float(a.R60.mean()), med_ust=float(u.R60.median()), med_alt=float(a.R60.median()), DD_ust=float(u.DD.mean()), DD_alt=float(a.DD.mean()),
                       fark_R60=[float(u.R60.mean() - a.R60.mean()), float(np.percentile(b1, 2.5)), float(np.percentile(b1, 97.5))], fark_DD=[float(u.DD.mean() - a.DD.mean()), float(np.percentile(b2, 2.5)), float(np.percentile(b2, 97.5))], ay=int(len(aylar)))
    return out
def ana(argv) -> int:
    kom = argv[1] if len(argv) > 1 else "say"; M, end = veri(); R, RB, I, S = sepet(M, end)
    if kom == "say":
        T = s2_panel(M, end, R, S, False); print("endüstri", RB.shape[1], "hisse", len(end), "| gün", str(RB.index[0].date()), str(RB.index[-1].date())); print("S2 gözlem (dönem x sektör durumu):", T.groupby(["donem", "ust"]).size().unstack().to_dict("index"), "| hisse", T.sembol.nunique()); return 0
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "SEKTOR_KURAL_ON_KAYIT.md")); rng = np.random.default_rng(A["tohum"]); r1 = s1(RB, S, rng); r2 = s2(s2_panel(M, end, R, S, True), rng)
    k1 = "GETİRİ ARTIRIYOR" if all(v["fark_yillik"][1] > 0 for v in r1.values()) else ("RİSK ARACI" if all(abs(v["kural"]["dusus"]) <= 2 / 3 * abs(v["tut"]["dusus"]) and v["kural"]["yillik"] >= v["tut"]["yillik"] - 0.02 for v in r1.values()) else "YARAMIYOR")
    k2 = "GİRİŞ SÜZGECİ ADAYI" if all(v["fark_R60"][1] > 0 and v["fark_DD"][2] < 0 for v in r2.values()) else "AYIRMIYOR"
    json.dump(dict(ayar=A, s1=r1, s2=r2, karar=dict(s1=k1, s2=k2)), open(os.path.join(G, "sektor_kural.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("S1 KURAL (sepet ortalamanın üstünde tut, altında çık) -", k1)
    for dn, v in r1.items(): print(f"  {dn}: kural yıllık %{100*v['kural']['yillik']:+.1f}, en büyük düşüş %{100*v['kural']['dusus']:.0f} | hep tut yıllık %{100*v['tut']['yillik']:+.1f}, düşüş %{100*v['tut']['dusus']:.0f} | fark {100*v['fark_yillik'][0]:+.1f} [{100*v['fark_yillik'][1]:+.1f}; {100*v['fark_yillik'][2]:+.1f}] puan/yıl | içeride %{100*v['icerde']:.0f} | endüstri başına yılda {v['islem_endustri_yil']:.1f} işlem, yanlış alarm %{100*v['yanlis_alarm']:.0f}, işlem ort %{100*v['islem_ort']:+.1f} / ortanca %{100*v['islem_med']:+.1f} | {v['endustri']} endüstrinin {v['kural_iyi']}'inde getiri kuralda yüksek, {v['dusus_az']}'inde düşüş kuralda az (ortanca düşüş %{100*v['med_dusus_kural']:.0f} / %{100*v['med_dusus_tut']:.0f})")
    print("S2 GİRİŞ SÜZGECİ (oynak hisse; giriş günü sektör üstünde / altında; 60 gün) -", k2)
    for dn, v in r2.items(): print(f"  {dn}: n {v['n_ust']} / {v['n_alt']}; R60 ort %{100*v['R60_ust']:+.1f} / %{100*v['R60_alt']:+.1f} (ortanca %{100*v['med_ust']:+.1f} / %{100*v['med_alt']:+.1f}), fark {100*v['fark_R60'][0]:+.1f} [{100*v['fark_R60'][1]:+.1f}; {100*v['fark_R60'][2]:+.1f}]; 60 günde -%30 görme %{100*v['DD_ust']:.0f} / %{100*v['DD_alt']:.0f}, fark {100*v['fark_DD'][0]:+.1f} [{100*v['fark_DD'][1]:+.1f}; {100*v['fark_DD'][2]:+.1f}]")
    return 0
if __name__ == "__main__":
    try: sys.exit(ana(sys.argv))
    except Exception as e:
        log.error("durdu: %r", e); raise
