# -*- coding: utf-8 -*-
"""Ç329 bağımsız denetim: ortak altyapı (modül alim_yogunluk.py İÇE AKTARILMAZ; her şey baştan yazıldı)."""
import os, json, pickle
import numpy as np
import pandas as pd

W = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/veri"
OUT = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/alim/denetim"
KRIZ = pd.Timestamp("2026-08-31")
D1 = (pd.Timestamp("2022-07-01"), pd.Timestamp("2023-12-31"))
D2 = (pd.Timestamp("2024-01-01"), KRIZ)
UFUK, MOM, LIK, MINEŞ, TEKIL, OLAYSIZ = 60, 60, 20, 3, 20, 20
SEED = int(os.environ.get("DEN_TOHUM", "329"))


def fiyat_yukle():
    raw = pickle.load(open(os.path.join(W, "fiyat.pkl"), "rb"))
    V = {}
    for s, d in raw.items():
        d = d.sort_index()
        d = d[~d.index.duplicated(keep="last")].copy()
        d.columns = [str(c) for c in d.columns]
        bol = d["Bolunme"].fillna(0.0) if "Bolunme" in d else pd.Series(0.0, index=d.index)
        r = bol.where(bol > 0, 1.0).astype(float)
        # gün birimi çarpanı: t gününden SONRA gelen bölünmelerin çarpımı (bütün seri, kesikten önce)
        r_ters = r[::-1].cumprod()[::-1]
        d["carp"] = r_ters / r
        d["gec"] = (d.Volume > 0) & (d.High > d.Low) & np.isfinite(d.Close) & (d.Open > 0)
        c = d.Close.where(d.Volume > 0)
        ret = c / c.ffill().shift(1) - 1
        d["sup"] = (ret.abs() > 0.25).fillna(False) & (d.Volume > 0)
        # Yahoo hacmi düzeltilmemiş görünen bölünme -> öncesi birim şüpheli (yalnız Bölüm 2 oran denetimi için)
        d["birim_sup"] = False
        vg = d.Volume.where(d.gec)
        for t in d.index[bol > 0]:
            i = d.index.get_loc(t)
            on = vg.iloc[max(0, i - 25):i].dropna().tail(20); so = vg.iloc[i:i + 25].dropna().head(20)
            if len(on) >= 10 and len(so) >= 10 and on.median() > 0:
                rr = float(bol.loc[t]); o = float(so.median() / on.median())
                if rr >= 1.5 and o > 0 and abs(np.log(o) - np.log(rr)) < abs(np.log(o)):
                    d.loc[d.index < t, "birim_sup"] = True
        V[s] = d[d.index <= KRIZ]
    return V


def takvim_kur(V):
    say = pd.concat([d.gec.astype(int) for d in V.values()], axis=1, sort=True).fillna(0).sum(axis=1)
    return pd.DatetimeIndex(say.index[say >= 30]).sort_values()


def panel(V, T):
    S = sorted(V); n, u = len(T), len(S)
    def tab(c, dtype=float):
        return pd.DataFrame({s: V[s][c] for s in S}).reindex(T).to_numpy(dtype)
    Op, Cl, Hi, Lo, Vo = tab("Open"), tab("Close"), tab("High"), tab("Low"), tab("Volume")
    gec = pd.DataFrame({s: V[s]["gec"] for s in S}).reindex(T).fillna(False).to_numpy(bool)
    sup = pd.DataFrame({s: V[s]["sup"] for s in S}).reindex(T).fillna(False).to_numpy(float)
    Cf = pd.DataFrame(Cl).ffill(limit=5).to_numpy()
    R = np.full((n, u), np.nan)
    with np.errstate(all="ignore"):
        R[:n - UFUK + 1] = Cf[UFUK - 1:] / Op[:n - UFUK + 1] - 1
        M = np.full((n, u), np.nan); M[MOM + 1:] = Cf[MOM:-1] / Cf[:-MOM - 1] - 1
    Lq = pd.DataFrame(Cl * Vo).rolling(LIK, min_periods=10).median().shift(1).to_numpy()
    cs = np.vstack([np.zeros((1, u)), np.cumsum(sup, 0)])
    a = np.clip(np.arange(n) - MOM - 1, 0, n); b = np.clip(np.arange(n) + UFUK, 0, n)
    supw = (cs[b] - cs[a]) > 0
    ok = np.isfinite(R) & np.isfinite(M) & np.isfinite(Lq) & np.isfinite(Op) & (Op > 0) & gec & ~supw
    H = np.full((n, u), -1, int)
    for d in range(n):
        g = np.where(ok[d])[0]
        if len(g) < 30:
            continue
        # kendi kovalama: sıra (eşitlikte sırayla) -> floor((r) * k / n)
        rm = np.argsort(np.argsort(M[d, g], kind="stable"), kind="stable")
        rl = np.argsort(np.argsort(Lq[d, g], kind="stable"), kind="stable")
        H[d, g] = (rm * 5 // len(g)) * 3 + (rl * 3 // len(g))
    # oynaklık: önceki 60 geçerli barın günlük getiri std'si (karar: en az 40 bar), d gününden ÖNCEKİ son geçerli bara kadar
    VOL = np.full((n, u), np.nan)
    for j, s in enumerate(S):
        d0 = V[s]; c = d0.Close[d0.gec]
        r = c.pct_change()
        sd = r.rolling(60, min_periods=40).std()
        # d günü için: d'den kesin önce son geçerli barın değeri
        x = sd.reindex(sd.index.union(T)).ffill().shift(1).reindex(T)
        # shift(1) birleşik dizinde bir önceki satır: T günü geçerli bar ise önceki satır önceki bar (ya da araya giren gün) -> d'den önce
        VOL[:, j] = x.to_numpy(float)
    return dict(T=T, S=S, kol={s: i for i, s in enumerate(S)}, R=R, M=M, Lq=Lq, ok=ok, H=H, VOL=VOL, Op=Op, Cf=Cf)


def karar_gunu(T, t):
    return int(T.searchsorted(pd.Timestamp(t).normalize(), side="right")) - 1


def giris_gunu(T, t):
    i = int(T.searchsorted(pd.Timestamp(t).normalize(), side="right"))
    return i if i < len(T) else None


def olayli_maske(P, sem, yay):
    T = P["T"]; n, u = len(T), len(P["S"])
    ev = np.zeros((n + 1, u))
    for s, t in zip(sem, yay):
        j = P["kol"].get(s)
        if j is None or pd.isna(t):
            continue
        k = karar_gunu(T, t)
        if 0 <= k < n:
            ev[k + 1, j] += 1
    cs = np.cumsum(ev, 0); i = np.arange(n); a = np.clip(i - OLAYSIZ, 0, n)
    return (cs[i] - cs[a]) > 0


def hucre(g):
    g = pd.Timestamp(g)
    if D1[0] <= g <= D1[1]:
        return "D1"
    if D2[0] <= g <= D2[1]:
        return "D2"
    return None


def olculebilir(P, V, sem, yay):
    """(gi, neden) döner. Kendi yazımım: giriş = yayın gününden sonraki ilk takvim günü."""
    T = P["T"]; n = len(T)
    j = P["kol"].get(sem)
    if j is None:
        return None, "sembol_yok"
    if pd.Timestamp(yay) >= KRIZ + pd.Timedelta(days=1):
        return None, "kesik"
    gi = giris_gunu(T, yay)
    if gi is None or gi + UFUK - 1 > n - 1:
        return gi, "kesik"
    d = V[sem]; t = T[gi]
    if t not in d.index or not bool(d.gec.get(t, False)):
        return gi, "giris_gecersiz"
    if hucre(t) is None:
        return gi, "donem_disi"
    a = T[max(0, gi - MOM - 1)]; b = T[min(n - 1, gi + UFUK - 1)]
    if bool(d.sup.loc[a:b].any()):
        return gi, "supheli"
    return gi, ""


def tekil(rows):
    """rows: list of dict with sembol, gi, yayin; aynı hissede 20 işlem gününde ilk."""
    rows = sorted(rows, key=lambda r: (r["gi"], pd.Timestamp(r["yayin"])))
    son, out = {}, []
    for r in rows:
        s = r["sembol"]
        if s in son and r["gi"] - son[s] < TEKIL:
            continue
        son[s] = r["gi"]; out.append(r)
    return out


def esle(P, gi, j, olayli, anahtar=None):
    """Eşli fark; anahtar: ek eşleme matrisi (aynı değer şartı)."""
    if not P["ok"][gi, j]:
        return None
    m = (P["H"][gi] == P["H"][gi, j]) & P["ok"][gi] & ~olayli[gi]
    if anahtar is not None:
        if anahtar[gi, j] < 0:
            return None
        m &= anahtar[gi] == anahtar[gi, j]
    m[j] = False
    if m.sum() < MINEŞ:
        return None
    e = P["R"][gi, m]; r = P["R"][gi, j]
    sira = ((e < r).sum() + 0.5 * (e == r).sum()) / len(e)
    return dict(r60=float(r), esli_r60=float(e.mean()), es_n=int(m.sum()), fark=float(r - e.mean()), sira=float(sira),
                es_idx=np.where(m)[0])


def boot(f, ay, B=2000, rng=None, stat="mean"):
    f = np.asarray(f, float); ay = np.asarray(ay)
    a, inv = np.unique(ay, return_inverse=True)
    sec = rng.integers(0, len(a), size=(B, len(a)))
    if stat == "mean":
        S = np.bincount(inv, f, len(a)); N = np.bincount(inv, None, len(a))
        return S[sec].sum(1) / N[sec].sum(1)
    grp = [f[inv == k] for k in range(len(a))]
    out = np.empty(B)
    for b in range(B):
        out[b] = np.median(np.concatenate([grp[k] for k in sec[b]]))
    return out


def ozet(f, ay, rng, B=2000, stat="mean"):
    f = np.asarray(f, float); ay = np.asarray(ay); m = np.isfinite(f); f, ay = f[m], ay[m]
    if len(f) == 0:
        return {"n": 0}
    b = boot(f, ay, B, rng, stat)
    return {"n": int(len(f)), "ay_n": int(len(np.unique(ay))), "ort": float(f.mean()), "medyan": float(np.median(f)),
            "alt95": float(np.quantile(b, 0.025)), "ust95": float(np.quantile(b, 0.975)), "se": float(b.std(ddof=1))}


def karar(huc, bir):
    if bir.get("n", 0) < 30:
        return "ÖLÇÜLEMEDİ (N YETERSİZ)"
    ters = [h for h, v in huc.items() if v.get("n", 0) >= 30 and v["ust95"] < 0]
    if bir["alt95"] > 0 and not ters:
        return "GEÇTİ"
    if bir["ust95"] < 0.05:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"
