# Ana modelin bağımsız denetimi (hedef_stop.py için; iş tanımı IZ_ARA7_HSTOP_IS_TANIMI_2026-12-10.md'den ikinci yazım).
# Bant, temas, sinyal, +%20 hedef ve stop kolları ham panelden gün gün ilerleyen ayrı bir durum makinesiyle kurulur
# (iz_ara7_boll / iz_ara7_para / hedef20 / hedef_stop içe aktarılmaz). Para kuralı heapq ile ayrı yazılır.
# Kullanım:
#   python -I para_denetim/hedef_stop_denet.py <SCR> makine <kol,kol,...>          -> $SCR/denet_para/hstop_denet/<kol>.parquet
#   python -I para_denetim/hedef_stop_denet.py <SCR> karsilastir <kol> <alt_ajan_tablosu.parquet>
#   python -I para_denetim/hedef_stop_denet.py <SCR> para <kol> <bas> <son> [grup]  (ör. 2015-01-02 2019-12-31 KAPI)
# Mühürden önce yalnız 'makine', 'karsilastir' (sayı basmaz; eşitlik basar) ve eğitim penceresiyle 'para' koşulur.
import sys, os, json, heapq
import numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

scr = sys.argv[1]; komut = sys.argv[2]
CIK = scr + "/denet_para/hstop_denet"; os.makedirs(CIK, exist_ok=True)
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
AO, AC, GE, OY = z["AO"], z["ACf"], z["gec"], z["oyn60"]
tar = np.array([str(t)[:10] for t in m["tarih"]], dtype="datetime64[D]"); sem = np.array(m["sem"])
T, N = AC.shape
ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
H = 0.20
FIY = {"F10": 0.10, "F15": 0.15, "F20": 0.20, "F30": 0.30}
VOL = {"V1": 1.0, "V2": 2.0}
SUR = {"Z20": 20, "Z40": 40, "Z60": 60, "Z120": 120, "Z250": 250}


def ay_sonu():
    M = pd.concat([pd.read_parquet(scr + "/iz_ara/t4/" + f) for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
    M["gun"] = np.array([str(x)[:10] for x in M["t"]], dtype="datetime64[D]")
    return M.sort_values("gun").drop_duplicates(["sembol", "gun"])


def makine(kol):
    hl = np.load(scr + "/iz_ara/t7b/hl.npz"); HF, LF = hl["Hf"], hl["Lf"]
    EV = np.load(scr + "/iz_ara/cetvel/kova_500000.npz")["ev"]
    rbas = ix("2014-01-02"); rson = ix("2026-05-29", "right") - 1
    olay = {}
    if kol == "K":
        M = ay_sonu()
        isr = (M["b_tb"].to_numpy(float) == 1) | (M["b_gb"].to_numpy(float) == 1) | (M["t_pd_alt50"].to_numpy(float) == 1)
        for s_, ms in M[isr].groupby("sembol"):
            olay[s_] = np.sort(ms["gun"].to_numpy().astype("datetime64[D]"))
    sat = []
    for j in range(N):
        c = AC[:, j]; o = AO[:, j]; h = HF[:, j]; l = LF[:, j]; gv = GE[:, j]; e = EV[:, j]
        W = swv(c, 20); mu = W.mean(1); sd = W.std(1); tam = swv(gv, 20).all(1)
        alt = np.full(T, np.nan); alt[19:] = np.where(tam, mu - 2 * sd, np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            at = gv & np.isfinite(alt) & (l <= alt)
            if not at.any():
                continue
            son5 = np.zeros(T, bool)
            for k in range(1, 6):
                son5[k:] |= at[:-k]
            pc = np.r_[np.nan, c[:-1]]
            s = son5 & gv & np.isfinite(alt) & (c > alt) & (c > o) & (c > pc) & e
            lr = np.r_[0.0, np.log(c[1:] / c[:-1])]
        sic = np.cumsum(np.nan_to_num(lr, nan=0.0) > np.log(3.0))
        if not s.any():
            continue
        ev_j = olay.get(sem[j]) if kol == "K" else None
        poz = False; kilit = -1; g = -1; hd = np.nan; t0 = -1
        sl = np.nan; emir = False; bekle = False; dl = np.nan; ek = None; son_satir = 10**9
        for t in range(T):
            if poz and t >= g and gv[t]:
                bitti = None                                   # (u, x, dolum, neden)
                # --- açılıştan satışlar (kapanış tetiği beklemede / süre doldu / olay satırı geçti)
                if t > g and (bekle or t >= son_satir or (ek is not None and tar[t] > ek)):
                    bitti = (t - 1, t, o[t], "stop")
                else:
                    if t > g and o[t] >= hd:
                        bitti = (t, t + 1, o[t], "hedef")
                    elif emir and t > g and o[t] <= sl:
                        bitti = (t, t + 1, o[t], "stop")
                    elif emir and l[t] <= sl:
                        bitti = (t, t + 1, sl, "stop")
                    elif h[t] >= hd:
                        bitti = (t, t + 1, hd, "hedef")
                    else:
                        if kol == "BE" and (not emir) and h[t] >= o[g] * 1.10:
                            emir = True; sl = o[g]            # ertesi günden etkin (bu günün denetimi bitti)
                        elif kol == "D" and c[t] < dl:
                            bekle = True
                        elif kol == "B" and np.isfinite(alt[t]) and c[t] < alt[t]:
                            bekle = True
                        elif kol == "N60":
                            a = max(0, t - 60); mk = gv[a:t]
                            if mk.sum() >= 40 and c[t] < np.min(c[a:t][mk]):
                                bekle = True
                if bitti is not None:
                    u, x, dol, neden = bitti
                    e_ = x if neden == "stop" and x == t else u    # x3 penceresi sonu: açılıştan satışta x, gün içinde u
                    sat.append((j, t0, g, x, u, dol / o[g] - 1.0, False, neden, bool(sic[min(e_, T - 1)] - sic[t0] > 0)))
                    poz = False
                    if x == t:                                     # açılıştan satıldı: aynı gün sinyal denetimi sürer
                        kilit = t - 1
                    else:
                        kilit = t
                        continue
                else:
                    continue
            elif poz:
                continue
            if s[t] and t + 1 < T and rbas <= t + 1 <= rson and gv[t + 1]:
                la = [k for k in range(max(0, t - 5), t) if at[k]]
                if la and max(la) > kilit:
                    poz = True; g = t + 1; hd = o[g] * (1 + H); t0 = t
                    emir = False; bekle = False; sl = np.nan; ek = None; son_satir = 10**9
                    if kol in FIY:
                        sl = o[g] * (1 - FIY[kol]); emir = True
                    elif kol in VOL:
                        sl = o[g] * (1 - min(0.60, VOL[kol] * OY[t, j] * np.sqrt(20.0))); emir = True
                    elif kol == "D":
                        mk = gv[max(0, t - 5):t + 1]; dl = np.min(l[max(0, t - 5):t + 1][mk])
                    elif kol in SUR:
                        son_satir = g + SUR[kol]
                    elif kol == "K" and ev_j is not None:
                        p = np.searchsorted(ev_j, tar[g], side="left")
                        ek = ev_j[p] if p < len(ev_j) else None
        if poz:
            sat.append((j, t0, g, T - 1, -1, np.nan, True, "acik", bool(sic[T - 1] - sic[t0] > 0)))
    B = pd.DataFrame(sat, columns=["j", "t", "g", "x", "u", "r", "acik", "neden", "x3"])
    n0 = len(B); B = B[~B.x3].drop(columns="x3").sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    B.to_parquet(CIK + "/%s.parquet" % kol)
    print("%s: makine %d | x3 atilan %d | kalan %d | acik %d | stop %d" % (kol, n0, n0 - len(B), len(B), int(B.acik.sum()), int((B.neden == "stop").sum())), flush=True)


def kapi_bayrak(B):
    M = ay_sonu()
    n = len(B); SG = tar[B.t.to_numpy()]; bs = sem[B.j.to_numpy()]
    out = {k: np.zeros(n, bool) for k in ("KAPI", "KALITE", "TEMEL", "ISARETLI")}
    for s_, ms in M.groupby("sembol"):
        k = np.where(bs == s_)[0]
        if not len(k):
            continue
        gg = ms["gun"].to_numpy().astype("datetime64[D]")
        p = np.searchsorted(gg, SG[k], side="right") - 1
        ok = p >= 0
        fark = np.full(len(k), 10**6); fark[ok] = (SG[k][ok] - gg[p[ok]]).astype("timedelta64[D]").astype(int)
        ok &= fark <= 35
        kk = k[ok]; rr = ms.iloc[p[ok]]
        tb = rr["b_tb"].to_numpy(float); gb = rr["b_gb"].to_numpy(float); pk = rr["t_pd_alt50"].to_numpy(float)
        kp = (tb == 0) & (gb == 0) & (pk == 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            qg = rr["q_gelir"].to_numpy(float); qo = rr["q_gelir_once"].to_numpy(float)
            out["KALITE"][kk] = kp & (rr["t_fk_ttm_arti"].to_numpy(float) == 1) & (rr["t_gelir10"].to_numpy(float) == 1)
            out["TEMEL"][kk] = kp & (rr["q_fk"].to_numpy(float) > 0) & (qo >= 1e6) & (qg / qo - 1.0 >= 0.10)
        out["KAPI"][kk] = kp; out["ISARETLI"][kk] = (tb == 1) | (gb == 1) | (pk == 1)
    out["TUM"] = np.ones(n, bool)
    return out


def para(B, mk, d0, d1, cikti=False):
    idx = np.where(mk)[0]
    g_ = B.g.to_numpy(); ac = B.acik.to_numpy(); x_ = B.x.to_numpy(); r_ = B.r.to_numpy(); j_ = B.j.to_numpy()
    G = g_[idx]; X = np.where(ac[idx], 10**9, x_[idx]); R = r_[idx]; J = j_[idx]
    son = []; dds = []
    for kk in range(200):
        key = np.random.default_rng(20261214 + kk).random(len(idx))
        o = np.lexsort((key, G)); ug, bas = np.unique(G[o], return_index=True); bit = np.append(bas[1:], len(o))
        aday = {int(ug[k]): o[bas[k]:bit[k]] for k in range(len(ug)) if d0 <= ug[k] <= d1}
        nakit, Hh, D, Ny = 1000.0, 0.0, 0.0, 10
        acik = []; tepe = 1000.0; dd = 0.0
        for d in range(d0, d1 + 1):
            while acik and acik[0][0] <= d:
                _, i = heapq.heappop(acik); th = 100.0 * (1 + R[i]) * 0.998; nakit += th; Hh += th - 100.0
            while Hh >= 200.0:
                Hh -= 200.0; nakit -= 100.0; D += 100.0; Ny += 1
            ad = aday.get(d)
            if ad is not None:
                bos = Ny - len(acik)
                for i in ad:
                    if bos <= 0 or nakit < 100.0:
                        break
                    nakit -= 100.0; bos -= 1
                    heapq.heappush(acik, (int(X[i]) if X[i] <= d1 else 10**9, int(i)))
            top = nakit + D + sum(100.0 * AC[d, J[i]] / AO[G[i], J[i]] for _, i in acik)
            tepe = max(tepe, top); dd = max(dd, 1 - top / tepe)
        son.append(top); dds.append(dd)
    return np.array(son), np.array(dds)


if komut == "makine":
    for kol in sys.argv[3].split(","):
        makine(kol)
elif komut == "karsilastir":
    kol = sys.argv[3]
    B = pd.read_parquet(CIK + "/%s.parquet" % kol)
    A = pd.read_parquet(sys.argv[4]).sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
    ayni = len(A) == len(B) and all((A[k].to_numpy() == B[k].to_numpy()).all() for k in ("j", "t", "g", "x", "acik"))
    rf = float(np.nanmax(np.abs(A.r.to_numpy(float) - B.r.to_numpy(float)))) if ayni and (~B.acik).any() else np.nan
    print("%s: alt ajan %d | bagimsiz %d | satir satir ayni (j, t, g, x, acik): %s | en buyuk getiri farki %.2e" % (kol, len(A), len(B), ayni, rf))
    if not ayni:
        mm = A[["j", "t", "g", "x", "acik"]].merge(B[["j", "t", "g", "x", "acik"]], how="outer", indicator=True)
        print(mm["_merge"].value_counts().to_string()); print(mm[mm["_merge"] != "both"].sort_values(["j", "g"]).head(12).to_string())
        sys.exit(2)
elif komut == "para":
    kol = sys.argv[3]; d0 = ix(sys.argv[4]); d1 = ix(sys.argv[5], "right") - 1; grup = sys.argv[6] if len(sys.argv) > 6 else "KAPI"
    B = pd.read_parquet(CIK + "/%s.parquet" % kol)
    bay = kapi_bayrak(B)
    tt, dd = para(B, bay[grup], d0, d1)
    print("%s %s suren %s .. %s: bagimsiz %.2f [%.2f; %.2f] | en derin dusus ortanca %.4f | islem (grup) %d" % (
        kol, grup, sys.argv[4], sys.argv[5], np.median(tt), np.percentile(tt, 5), np.percentile(tt, 95), np.median(dd), int(bay[grup].sum())))
    np.save(CIK + "/para_%s_%s_%s_%s.npy" % (kol, grup, sys.argv[4], sys.argv[5]), tt)
