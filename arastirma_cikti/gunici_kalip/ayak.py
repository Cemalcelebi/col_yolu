# AYAK ölçüsü (taslak; Cemal'in 30 Aralık 2026 çizimlerinden): python -I ayak.py <scratch> <V_ABD.pkl> <levha png>
# ayak = art arda en az 4 mumun dibi 0,7 x normal mum boyu kalınlığında bantta; ters ayak = aynı şey tepelerde.
import sys, numpy as np, pandas as pd
def kosular(x, w, enaz=4):
    out = []; i = 0; n = len(x)
    while i < n:
        j = i; lo = hi = x[i]
        while j + 1 < n and max(hi, x[j + 1]) - min(lo, x[j + 1]) <= w: j += 1; lo = min(lo, x[j]); hi = max(hi, x[j])
        if j - i + 1 >= enaz: out.append((i, j, lo)); i = j + 1
        else: i += 1
    return out
def ayak_olc(x):
    O, H, L, C = [x[c].values.astype(float) for c in ('Open', 'High', 'Low', 'Close')]; N = np.median(H - L); ar = H.max() - L.min(); w = 0.7 * N
    A = kosular(L, w); T = kosular(-H, w)
    d = dict(ayak=len(A), ters=len(T), ayak_mum=sum(j - i + 1 for i, j, _ in A), ters_mum=sum(j - i + 1 for i, j, _ in T), basamak=0, ilk_yer=np.nan, kiran=0)
    if A:
        f = [a[2] for a in A]; d['basamak'] = int(sum(b > a for a, b in zip(f, f[1:]))); d['ilk_yer'] = (f[0] - L.min()) / ar
        i, j, _ = A[-1]; tv = np.maximum(O[i:j + 1], C[i:j + 1]).max(); d['kiran'] = int(any((C[k] > tv) and (C[k] - O[k] >= 1.2 * N) for k in range(j + 1, min(j + 4, len(C)))))
    return d
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    S, VA, PNG = sys.argv[1:4]; V = pd.read_pickle(VA); P = pd.read_pickle(S + '/abd/gunluk_puan2.pkl'); P['gun'] = pd.to_datetime(P.gun)
    def pen(s, t): d = V[s].rename(columns=str.capitalize); d = d[(d.Volume > 0) & d.Close.notna()]; return d.iloc[t - 31:t + 1]
    for s, g, e in (('MTG', '2024-03-06', 'olumlu'), ('MTG', '2024-03-13', 'olumlu'), ('MTG', '2025-12-19', 'olumsuz'), ('MTG', '2023-05-03', 'ters ayak')):
        r = P[(P.sembol == s) & (P.gun == g)]
        if len(r): print(s, g, e, 'makine %.2f' % r.p.iloc[0], ayak_olc(pen(s, int(r.t.iloc[0]))))
    U = P[(P.p >= .7) & (P.gun <= '2026-08-31')].drop_duplicates('sembol').sample(frac=1, random_state=5).head(1500); F = pd.DataFrame([ayak_olc(pen(r.sembol, r.t)) for r in U.itertuples()], index=U.index); U = U.join(F)
    U['puan'] = U.ayak_mum - U.ters_mum + 3 * U.basamak; print(U[['ayak', 'ters', 'ayak_mum', 'ters_mum', 'basamak', 'kiran']].describe().loc[['mean', '50%']].round(2))
    U = U.sort_values('puan'); T = pd.concat([U.tail(12).assign(kol='AYAK'), U.head(12).assign(kol='AYAKSIZ')]).sample(frac=1, random_state=3015).reset_index(drop=True); T.to_csv(S + '/abd_ayak_levha_anahtar.csv')
    fig, axs = plt.subplots(4, 6, figsize=(24, 14.5), dpi=75)
    for i, (ax, r) in enumerate(zip(axs.ravel(), T.itertuples())):
        x = pen(r.sembol, r.t); m = np.arange(len(x)); col = np.where(x.Close >= x.Open, '#1a9850', '#d73027')
        ax.vlines(m, x.Low, x.High, color=col, lw=1); ax.bar(m, (x.Close - x.Open).abs().clip(lower=x.Close.mean() * 0.0004), bottom=np.minimum(x.Open, x.Close), color=col, width=0.7); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(str(i + 1), loc='left', fontweight='bold', fontsize=13)
    fig.tight_layout(); fig.savefig(PNG); print(T[['kol', 'puan']].groupby('kol').puan.agg(['min', 'max']))

# 2. yazım (Cemal, 30 Aralık 2026: 'genelde yuvarlak, bazen çanak; önemli olan diplere basıyor olmalı'):
# ayak = yerel dip (çevresindeki +-3 mumun en düşüğü; solunda inilmiş olmalı) ve o dibin 1,2 x normal mum yukarısına kadar dipleri kalan komşu mumlar (en az 4; 1 boşluk)
def ayak2(x, k=3, tol=1.2, enaz=4):
    H, L = x.High.values.astype(float), x.Low.values.astype(float); N = np.median(H - L); n = len(L); out = []; son = -1
    for i in range(k, n - 1):
        if i <= son or L[i] > L[max(0, i - k):min(n, i + k + 1)].min() or L[max(0, i - 6):i].max() - L[i] < 0.8 * N: continue
        a = i; bos = 0
        while a - 1 >= 0 and (L[a - 1] <= L[i] + tol * N or bos < 1):
            if L[a - 1] > L[i] + tol * N: bos += 1
            a -= 1
        b = i; bos = 0
        while b + 1 < n and L[b + 1] >= L[i] - 0.3 * N and (L[b + 1] <= L[i] + tol * N or bos < 1):
            if L[b + 1] > L[i] + tol * N: bos += 1
            b += 1
        if b - a + 1 >= enaz: out.append((a, b, L[i])); son = b
    return out
