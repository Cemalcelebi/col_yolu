# ADAY 2 ilk sınama (ön kayıt ADAY2_ON_KAYIT.md): GURU borsa fonu piyasayı geçmiş mi (2012-06 .. 2022-12; 2023+ indirilmez). aday2_guru.py ile aynı ölçü.
import sys, os, json, subprocess, logging
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("aday2_guru"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__)); DON = (("P0", "2012-07", "2015-12"), ("P1", "2016-01", "2019-12"), ("P2", "2020-01", "2022-12")); KARAR = ("P1", "P2"); B = 2000
def cek(t):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1338508800&period2=1672531200&interval=1d&events=div%2Csplits"
    r = json.loads(subprocess.run(["curl", "-s", "-m", "30", "-A", "Mozilla/5.0", u], capture_output=True).stdout)["chart"]["result"][0]
    s = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=pd.to_datetime(r["timestamp"], unit="s").normalize()).dropna(); return s, r["meta"]
def yil(s): return float((s.iloc[-1] / s.iloc[0]) ** (252 / (len(s) - 1)) - 1)
def dus(s): return float((s / s.cummax() - 1).min())
def ana() -> int:
    import IZ_KARNE as IK
    IK.ik_kontrol_kapisi(os.path.join(G, "ADAY2_ON_KAYIT.md")); S = {}; M = {}
    for t in ("GURU", "SPY", "RSP"): S[t], M[t] = cek(t)
    m = M["GURU"]; print("fon:", m.get("longName"), "| borsa:", m.get("fullExchangeName") or m.get("exchangeName"), "| tür:", m.get("instrumentType"), "| ilk işlem günü:", pd.to_datetime(m.get("firstTradeDate"), unit="s").date(), "| veri:", S["GURU"].index[0].date(), "-", S["GURU"].index[-1].date())
    assert S["GURU"].index[-1] <= pd.Timestamp("2022-12-31")
    D = pd.DataFrame(S).dropna(); A = D.resample("ME").last().pct_change().dropna(); rng = np.random.default_rng(2916); out = {}
    for ad, a, b in DON:
        g = D.loc[a:b]; x = A.loc[a:b]; n = len(x); f1 = (x.GURU - x.SPY).to_numpy(); f2 = (x.GURU - x.RSP).to_numpy(); X = x.SPY.to_numpy(); Y = x.GURU.to_numpy()
        def alfa(i): bb, aa = np.polyfit(X[i], Y[i], 1); return 12 * aa, bb
        I = [rng.integers(0, n, n) for _ in range(B)]; al = [alfa(i)[0] for i in I]; a0, b0 = alfa(np.arange(n))
        out[ad] = dict(ay=n, yillik={t: yil(g[t]) for t in g}, dusus={t: dus(g[t]) for t in g}, fark_spy=[float(12 * f1.mean()), float(np.percentile([12 * f1[i].mean() for i in I], 2.5)), float(np.percentile([12 * f1[i].mean() for i in I], 97.5))],
                       fark_rsp=[float(12 * f2.mean()), float(np.percentile([12 * f2[i].mean() for i in I], 2.5)), float(np.percentile([12 * f2[i].mean() for i in I], 97.5))], alfa=[float(a0), float(np.percentile(al, 2.5)), float(np.percentile(al, 97.5))], beta=float(b0))
    k = "TUTAR" if all(v["alfa"][1] > 0 and v["fark_rsp"][0] > 0 for d, v in out.items() if d in KARAR) else ("YÖN VAR" if all(v["alfa"][0] > 0 for d, v in out.items() if d in KARAR) else "TUTMADI")
    json.dump(dict(fon=m.get("longName"), karar=k, donem=out), open(os.path.join(G, "aday2_guru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("KARAR:", k)
    for ad, v in out.items():
        print(f"{ad} ({v['ay']} ay): yıllık getiri GURU %{100*v['yillik']['GURU']:+.1f}, SPY %{100*v['yillik']['SPY']:+.1f}, RSP %{100*v['yillik']['RSP']:+.1f} | en büyük düşüş GURU %{100*v['dusus']['GURU']:.0f}, SPY %{100*v['dusus']['SPY']:.0f}, RSP %{100*v['dusus']['RSP']:.0f}")
        print(f"   GURU - SPY {100*v['fark_spy'][0]:+.1f} [{100*v['fark_spy'][1]:+.1f}; {100*v['fark_spy'][2]:+.1f}] puan/yıl | GURU - RSP {100*v['fark_rsp'][0]:+.1f} [{100*v['fark_rsp'][1]:+.1f}; {100*v['fark_rsp'][2]:+.1f}] | beta {v['beta']:.2f}, alfa {100*v['alfa'][0]:+.1f} [{100*v['alfa'][1]:+.1f}; {100*v['alfa'][2]:+.1f}] puan/yıl")
    return 0
if __name__ == "__main__":
    try: sys.exit(ana())
    except Exception as e:
        log.error("durdu: %r", e); raise
