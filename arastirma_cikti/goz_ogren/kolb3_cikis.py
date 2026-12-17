# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN Kol B3: çölde çıkış kuralları, portföy (ön kayıt GOZ_OGREN_KOLB3_CIKIS_ON_KAYIT_2026-12-17.md).
Kullanım: python kolb3_cikis.py <kolb2_satir.csv.gz> <V_BIST.pkl> <cikti.json>"""
import sys, json, pickle, logging
import numpy as np, pandas as pd
from numba import njit
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("b3")
TOHUM, NP, YUVA, MAL, MAXN = 20261217, 200, 10, 0.002, 250
KOLLAR = {"M10": (0, 0.10, 0.10), "H5": (1, 0.05, 0.10), "H10": (1, 0.10, 0.10), "H20": (1, 0.20, 0.10)}  # (tür, hedef/basamak, ilk stop)

@njit(cache=True)
def cikis(O, H, L, C, bas, son, tur, hed, stp, maxn):
    """Her mum giriş sayılır (giriş = O[i]). Döner: getiri, çıkış mumu (global indeks)."""
    n = O.shape[0]; R = np.full(n, np.nan); X = np.full(n, -1, np.int64)
    for s in range(bas.shape[0]):
        a, b = bas[s], son[s]
        for i in range(a, b):
            g = O[i]; stop = g * (1 - stp); kat = 0; bit = min(i + maxn, b)
            r = C[bit - 1] / g - 1; x = bit - 1
            for j in range(i, bit):
                if j > i and O[j] <= stop: r = O[j] / g - 1; x = j; break
                if L[j] <= stop: r = stop / g - 1; x = j; break
                if tur == 1:
                    if H[j] >= g * (1 + hed):
                        r = max(hed, O[j] / g - 1) if j > i else hed; x = j; break
                else:
                    while H[j] >= g * (1 + hed * (kat + 1)):
                        kat += 1; stop = g * (1 + hed * (kat - 1))
            R[i] = r; X[i] = x
    return R, X

@njit(cache=True)
def portfoy(gd, xd, r, sy, yuva, mal, ybas):
    """Sinyaller giriş gününe göre sıralı. Döner: son, en derin düşüş, alınan işlem, tutulan gün toplamı, yıl başı değerleri."""
    nakit = 1000.0; pd_x = np.zeros(yuva, np.int64); pd_v = np.zeros(yuva); pd_m = np.zeros(yuva); pd_s = np.full(yuva, -1, np.int64)
    tepe = 1000.0; mdd = 0.0; al = 0; gun = 0.0; rt = 0.0; yv = np.full(ybas.shape[0], np.nan); yi = 0
    for k in range(gd.shape[0]):
        D = gd[k]
        for q in range(yuva):
            if pd_s[q] >= 0 and pd_x[q] < D:
                nakit += pd_v[q]; pd_s[q] = -1; pd_m[q] = 0.0
        oz = nakit + pd_m.sum()
        while yi < ybas.shape[0] and D >= ybas[yi]: yv[yi] = oz; yi += 1
        if oz > tepe: tepe = oz
        if 1 - oz / tepe > mdd: mdd = 1 - oz / tepe
        bos = -1; var = False
        for q in range(yuva):
            if pd_s[q] < 0:
                if bos < 0: bos = q
            elif pd_s[q] == sy[k]: var = True
        if bos < 0 or var: continue
        tut = oz / yuva
        if nakit < tut: continue
        nakit -= tut; pd_s[bos] = sy[k]; pd_x[bos] = xd[k]; pd_m[bos] = tut; pd_v[bos] = tut * (1 - mal) * (1 + r[k]) * (1 - mal)
        al += 1; gun += xd[k] - D; rt += r[k]
    for q in range(yuva):
        if pd_s[q] >= 0: nakit += pd_v[q]
    if nakit > tepe: tepe = nakit
    if 1 - nakit / tepe > mdd: mdd = 1 - nakit / tepe
    return nakit, mdd, al, gun, yv, rt

def main(satir, vpkl, cikti):
    V = {k: v[v.Volume > 0] for k, v in pickle.load(open(vpkl, "rb")).items()}; syl = sorted(V); sid = {s: i for i, s in enumerate(syl)}
    bas = np.zeros(len(syl), np.int64); son = np.zeros(len(syl), np.int64); p = 0; T = []; O = []; H = []; L = []; C = []; DD = []
    for i, s in enumerate(syl):
        v = V[s]; bas[i] = p; p += len(v); son[i] = p
        T.append(v.index.values.astype("datetime64[D]").astype(np.int64)); O.append(v.Open.values); H.append(v.High.values); L.append(v.Low.values); C.append(v.Close.values)
        DD.append((v.Close / v.Close.rolling(250, min_periods=60).max() - 1).values)
    T, O, H, L, C, DD = [np.concatenate(x).astype(np.float64) if j else np.concatenate(x) for j, x in enumerate((T, O, H, L, C, DD))]
    gunler = np.unique(T); gi = {g: k for k, g in enumerate(gunler)}; POS = np.full((len(gunler), len(syl)), -1, np.int64)
    for i in range(len(syl)): POS[np.searchsorted(gunler, T[bas[i]:son[i]]), i] = np.arange(bas[i], son[i])
    d = pd.read_csv(satir, low_memory=False); e = d[(d.tur == "olay") & (d.pazar == "BIST") & (d.periyot == "1D")][["sembol", "olay_gunu"]].drop_duplicates()
    rng = np.random.default_rng(TOHUM); ev = []
    for r in e.itertuples():
        g = np.datetime64(r.olay_gunu).astype("datetime64[D]").astype(np.int64)
        if g not in gi or r.sembol not in sid: continue
        s = sid[r.sembol]; q = POS[gi[g], s]
        if q < 0 or q + 1 >= son[s]: continue
        ev.append((q + 1, s, gi[g], DD[q]))
    ev = np.array([x[:3] for x in ev], np.int64); evdd = np.array([DD[i - 1] for i in ev[:, 0]])
    gg = T[ev[:, 0]]; d0, d1, d2, d3 = [np.datetime64(x).astype("datetime64[D]").astype(np.int64) for x in ("2016-01-01", "2021-01-01", "2026-08-31", "2020-12-31")]
    m = (gg >= d0) & (gg <= d2); ev, evdd, gg = ev[m], evdd[m], gg[m]; log.info("olay (giriş 2016-01 .. 2026-08): %d", len(ev))
    # eş adayları: aynı gün, düşüşü en yakın 20 hisse (olay hissesi hariç); rastgele: aynı gün verisi olan her hisse
    ESA = np.full((len(ev), 20), -1, np.int64); GEC = []
    sonrasi = np.where(np.arange(len(T)) + 1 < np.repeat(son, son - bas), np.arange(len(T)) + 1, -1)
    for k, (gi_, s, gix) in enumerate(ev):
        row = POS[gix]; ok = (row >= 0); ok[s] = False; idx = np.where(ok)[0]; nx = sonrasi[row[idx]]; idx = idx[nx >= 0]; nx = nx[nx >= 0]
        GEC.append(nx)
        f = np.abs(DD[row[idx]] - evdd[k]); f[np.isnan(f)] = 9.0; o = np.argsort(f)[:20]; ESA[k, :len(o)] = nx[o]
    ybas = np.array([np.datetime64(f"{y}-01-01").astype("datetime64[D]").astype(np.int64) for y in range(2016, 2028)])
    Cm = np.full(POS.shape, np.nan); Cm[POS >= 0] = C[POS[POS >= 0]]
    def bekle(a, b):
        m_ = (gunler >= a) & (gunler <= b); X = pd.DataFrame(Cm[m_]).ffill(); rr = X.pct_change(fill_method=None); rr[rr.abs() > 0.5] = np.nan
        return float(1000 * (1 + rr.mean(axis=1).fillna(0)).prod())
    PEN = {"2016-20": (d0, d1 - 1), "2021-26": (d1, d2), "2016-26": (d0, d2)}; cik = {"olay": int(len(ev)), "bekle": {k: bekle(*v) for k, v in PEN.items()}, "kol": {}}
    for ad, (tur, hed, stp) in KOLLAR.items():
        R, X = cikis(O, H, L, C, bas, son, tur, hed, stp, MAXN); XD = T[np.maximum(X, 0)]
        r0 = R[ev[:, 0]]; dur = X[ev[:, 0]] - ev[:, 0]
        k = {"islem": dict(n=int(len(r0)), ort=float(r0.mean()), med=float(np.median(r0)), kar=float((r0 > 0.001).mean()), basabas=float((np.abs(r0) <= 0.001).mean()), zarar=float((r0 < -0.001).mean()), p20=float((r0 >= .2).mean()), sure_med=float(np.median(dur)))}
        res = R[ESA[:, 0]]; k["islem_es"] = dict(ort=float(np.nanmean(R[ESA[ESA >= 0]])), kar=float((R[ESA[ESA >= 0]] > 0.001).mean()), zarar=float((R[ESA[ESA >= 0]] < -0.001).mean()), p20=float((R[ESA[ESA >= 0]] >= .2).mean()))
        for pen, (a, b) in PEN.items():
            mm = (gg >= a) & (gg <= b); n = int(mm.sum()); ce = ESA[mm]; ce = ce[ce >= 0]
            out = {"n_sinyal": n, "sinyal_ort_col": float(R[ev[mm, 0]].mean()), "sinyal_ort_es": float(R[ce].mean()), "sinyal_med_col": float(np.median(R[ev[mm, 0]])), "sinyal_med_es": float(np.median(R[ce])), "sinyal_p50ustu_col": float((R[ev[mm, 0]] >= .5).mean()), "sinyal_p50ustu_es": float((R[ce] >= .5).mean()), "es_tekil_sembol": int(len(np.unique(np.searchsorted(son, ce, "right")))), "col_tekil_sembol": int(len(np.unique(ev[mm, 1])))}
            def kos(giris, sem):
                key = rng.random(n); o = np.lexsort((key, T[giris])); gi2 = giris[o]
                return portfoy(T[gi2], XD[gi2], R[gi2], sem[o], YUVA, MAL, ybas)
            A = [kos(ev[mm, 0], ev[mm, 1]) for _ in range(NP)]; f = np.array([x[0] for x in A]); med = int(np.argsort(f)[len(f) // 2]); a_ = A[med]
            yv = a_[4]; yv = np.append(yv[~np.isnan(yv)], a_[0]); yg = yv[1:] / yv[:-1] - 1
            out["col"] = dict(son_med=float(np.median(f)), p5=float(np.percentile(f, 5)), p95=float(np.percentile(f, 95)), mdd=float(np.median([x[1] for x in A])), alinan=float(np.median([x[2] for x in A])), doluluk=float(np.median([x[3] for x in A]) / (YUVA * (b - a))), en_kotu_yil=float(yg.min()) if len(yg) else None, alinan_ort_getiri=float(np.median([x[5] / max(x[2], 1) for x in A])))
            symof = np.searchsorted(son, np.arange(len(T)), "right")
            for tip in ("es", "rastgele"):
                F = []; M = []; AL = []; RT = []
                for _ in range(NP):
                    if tip == "es":
                        c = ESA[mm]; cnt = (c >= 0).sum(1); pick = c[np.arange(n), (rng.random(n) * cnt).astype(int)]
                    else:
                        pick = np.array([g_[rng.integers(len(g_))] for g_ in (GEC[i] for i in np.where(mm)[0])])
                    x = kos(pick, symof[pick]); F.append(x[0]); M.append(x[1]); AL.append(x[2]); RT.append(x[5] / max(x[2], 1))
                F = np.array(F); out[tip] = dict(son_med=float(np.median(F)), p5=float(np.percentile(F, 5)), p90=float(np.percentile(F, 90)), p95=float(np.percentile(F, 95)), mdd=float(np.median(M)), col_gecti_pay=float((out["col"]["son_med"] > F).mean()), alinan=float(np.median(AL)), alinan_ort_getiri=float(np.median(RT)))
            out["bekle"] = cik["bekle"][pen]; k[pen] = out
            log.info("   sinyal ort çöl %.3f eş %.3f | +%%50 üstü çöl %.3f eş %.3f | tekil hisse çöl %d eş %d", out["sinyal_ort_col"], out["sinyal_ort_es"], out["sinyal_p50ustu_col"], out["sinyal_p50ustu_es"], out["col_tekil_sembol"], out["es_tekil_sembol"])
            du = (XD[ev[mm, 0]] - T[ev[mm, 0]]); due = (XD[ce] - T[ce]); out["sure_gun_col"] = dict(ort=float(du.mean()), med=float(np.median(du)), p90=float(np.percentile(du, 90))); out["sure_gun_es"] = dict(ort=float(due.mean()), med=float(np.median(due)), p90=float(np.percentile(due, 90)))
            log.info("   süre (takvim günü) çöl ort %.0f med %.0f p90 %.0f | eş ort %.0f med %.0f p90 %.0f", du.mean(), np.median(du), np.percentile(du, 90), due.mean(), np.median(due), np.percentile(due, 90))
            log.info("   alınan işlem ort getiri: çöl %.3f (n %.0f) | eş %.3f (n %.0f) | rastgele %.3f (n %.0f)", out["col"]["alinan_ort_getiri"], out["col"]["alinan"], out["es"]["alinan_ort_getiri"], out["es"]["alinan"], out["rastgele"]["alinan_ort_getiri"], out["rastgele"]["alinan"])
            log.info("%s %s: çöl %.0f [%.0f; %.0f] düşüş %.0f%% | eş %.0f (p90 %.0f; geçilen %.0f%%) | rastgele %.0f | bekle %.0f | sinyal %d alınan %.0f doluluk %.0f%%", ad, pen, out["col"]["son_med"], out["col"]["p5"], out["col"]["p95"], out["col"]["mdd"] * 100, out["es"]["son_med"], out["es"]["p90"], out["es"]["col_gecti_pay"] * 100, out["rastgele"]["son_med"], out["bekle"], n, out["col"]["alinan"], out["col"]["doluluk"] * 100)
        kar = all(k[p_]["col"]["son_med"] > 1000 for p_ in ("2016-20", "2021-26")); kat = all(k[p_]["es"]["col_gecti_pay"] >= 0.90 for p_ in ("2016-20", "2021-26")); bek = all(k[p_]["col"]["son_med"] > k[p_]["bekle"] for p_ in ("2016-20", "2021-26"))
        k["karar"] = dict(kar_birakiyor=kar, col_katkisi=kat, beklemeyi_geciyor=bek, etiket="ADAY" if (kar and kat and bek) else ("kural kâr bırakıyor; çöl katkısı / bekleme şartı tutmadı" if kar else "TUTMADI"))
        log.info("%s işlem: %s | eş işlem: %s | KARAR %s", ad, {a: round(b, 3) for a, b in k["islem"].items()}, {a: round(b, 3) for a, b in k["islem_es"].items()}, k["karar"]); cik["kol"][ad] = k
    json.dump(cik, open(cikti, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    try: main(*sys.argv[1:4])
    except Exception: log.exception("HATA"); sys.exit(1)
