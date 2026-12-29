# Günlük makine: python -I goz_gunluk2.py <ham.pkl> <anahtar klasörü> <çıktı klasörü> <V_BIST.pkl>   (özellikleri hesaplar ve saklar)
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/gunici_kalip')
import goz_makine as gm
OUT, VP = sys.argv[3], sys.argv[4]; V = pd.read_pickle(VP); out = []
for s, d in V.items():
    d = d.rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]
    if len(d) < 60: continue
    o, hi, lo, c = [d[k].values for k in ['Open', 'High', 'Low', 'Close']]; idx = d.index
    for t in range(31, len(d) - 16, 5):
        if idx[t] < pd.Timestamp('2018-01-01'): continue
        f = gm.ozellik(d.iloc[t - 31:t + 1])
        if not f: continue
        g = o[t + 1]; son = None
        for k in range(1, 6):
            if lo[t + k] <= g * 0.96: son = -0.042; break
            if hi[t + k] >= g * 1.08: son = 0.078; break
        if son is None: son = c[t + 5] / g - 1 - 0.002
        out.append(dict(sembol=s, gun=idx[t], t=t, r1=c[t + 1] / c[t] - 1, k5=son, r15=c[t + 15] / g - 1, r5=c[t + 5] / g - 1, **f))
pd.DataFrame(out).to_pickle(OUT + '/gunluk_ozellik.pkl'); print('pencere', len(out))
