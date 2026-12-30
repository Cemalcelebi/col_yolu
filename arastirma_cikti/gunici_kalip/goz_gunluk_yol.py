# Günlük şablondan sonraki 15 günün yolu (bilgi sayımı): python -I goz_gunluk_yol.py <scratch> <V_BIST.pkl>
import sys, numpy as np, pandas as pd
S, VP = sys.argv[1:3]; F = pd.read_pickle(S + '/gunluk_ozellik.pkl'); P = pd.read_pickle(S + '/gunluk_puan2.pkl'); V = pd.read_pickle(VP)
F['gun'] = pd.to_datetime(F.gun); P['gun'] = pd.to_datetime(P.gun)
R = P.merge(F[['sembol', 'gun', 'aralik', 'boy_ort', 'son8']], on=['sembol', 'gun']); R['vol'] = R.boy_ort * R.aralik; R['mom'] = R.son8 * R.aralik; R = R[R.gun <= '2026-08-31'].sort_values(['sembol', 'gun'])
uc = lambda s: pd.qcut(s.rank(method='first'), 3, labels=False) if len(s) >= 9 else pd.Series(np.nan, index=s.index)
R['hv'] = R.groupby('gun').vol.transform(uc); R['hm'] = R.groupby('gun').mom.transform(uc); R = R[R.hv.notna()]
def olay(esik):
    o = pd.Series(False, index=R.index)
    for s, x in R[R.p >= esik].groupby('sembol'):
        son = -99
        for i, t in zip(x.index, x.t):
            if t - son >= 10: o[i] = True; son = t
    return o
D = {s: (lambda d: d[(d.Volume > 0) & d.Close.notna()])(v.rename(columns=str.capitalize)) for s, v in V.items()}
def yol(s, t):
    d = D[s]; g = d.Open.values[t + 1]; c = d.Close.values[t + 1:t + 16] / g - 1; h = d.High.values[t + 1:t + 16] / g - 1; l = d.Low.values[t + 1:t + 16] / g - 1
    out = dict(tepe=h.max(), dip=l.min(), tepe_gun=int(h.argmax()) + 1, son=c[-1])
    for k in (5, 10, 20):
        a = np.argmax(h >= k / 100) if (h >= k / 100).any() else 99; b = np.argmax(l <= -k / 100) if (l <= -k / 100).any() else 99
        out[f'once+{k}'] = a < b; out[f'once-{k}'] = b <= a and b < 99
    for j in (1, 2, 3, 5, 8, 10, 15): out[f'g{j}'] = c[j - 1]
    return out
for esik in (0.80, 0.70):
    R['olay'] = olay(esik); O = R[R.olay]; E = R[~R.olay].merge(O[['gun', 'hv', 'hm']].drop_duplicates(), on=['gun', 'hv', 'hm'])
    if len(E) > 40000: E = E.sample(40000, random_state=1)
    A = pd.DataFrame([yol(r.sembol, r.t) for r in O.itertuples()]); B = pd.DataFrame([yol(r.sembol, r.t) for r in E.itertuples()])
    print(f'\n== p >= {esik}: şablon {len(A)}, benzer hisse {len(B)} (aynı gün, aynı oynaklık ve son 8 gün getirisi dilimi); giriş ertesi gün açılış')
    print('gün sonu ortalama (şablon / benzer):', ' | '.join(f'{j}. gün {100*A[f"g{j}"].mean():.1f} / {100*B[f"g{j}"].mean():.1f}' for j in (1, 2, 3, 5, 8, 10, 15)))
    print('gün sonu ortanca            :', ' | '.join(f'{j}. gün {100*A[f"g{j}"].median():.1f} / {100*B[f"g{j}"].median():.1f}' for j in (1, 2, 3, 5, 8, 10, 15)))
    print(f'15 gün içinde görülen en yüksek (ortanca): %{100*A.tepe.median():.1f} / %{100*B.tepe.median():.1f} | en düşük: %{100*A.dip.median():.1f} / %{100*B.dip.median():.1f} | tepenin geldiği gün (ortanca): {A.tepe_gun.median():.0f} / {B.tepe_gun.median():.0f}')
    for k in (5, 10, 20): print(f'önce +%{k} gören: %{100*A[f"once+{k}"].mean():.0f} / %{100*B[f"once+{k}"].mean():.0f} | önce -%{k} gören: %{100*A[f"once-{k}"].mean():.0f} / %{100*B[f"once-{k}"].mean():.0f} | hiçbiri: %{100*(~A[f"once+{k}"] & ~A[f"once-{k}"]).mean():.0f} / %{100*(~B[f"once+{k}"] & ~B[f"once-{k}"]).mean():.0f}')
    print(f'15 günde herhangi bir an +%10 gören: %{100*(A.tepe>=.10).mean():.0f} / %{100*(B.tepe>=.10).mean():.0f} | +%20: %{100*(A.tepe>=.20).mean():.0f} / %{100*(B.tepe>=.20).mean():.0f} | -%10 gören: %{100*(A.dip<=-.10).mean():.0f} / %{100*(B.dip<=-.10).mean():.0f}')
    print(f'tepeyi +%10 görüp 15. gün sonunda +%5 altında bitiren (şablon): %{100*((A.tepe>=.10)&(A.son<.05)).mean():.0f}')
