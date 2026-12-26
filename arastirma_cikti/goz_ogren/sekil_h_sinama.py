import json, numpy as np, pandas as pd
rng=np.random.default_rng(8);sec=json.load(open('/tmp/so/secim_h.json'))
def ata(X,C):
    out=np.empty(len(X),int)
    for i in range(0,len(X),100000):
        x=X[i:i+100000];out[i:i+100000]=((x**2).sum(1)[:,None]-2*x@C.T+(C**2).sum(1)[None]).argmin(1)
    return out
def sat(X,ad):
    X=X.assign(ay=X.t.dt.to_period('M').astype(str));ay=X.ay.unique();gr=[X[X.ay==a].p.values-.5 for a in ay];bt=[np.concatenate([gr[j] for j in rng.integers(len(ay),size=len(ay))]).mean() for _ in range(2000)]
    print('  %-22s n %6d | sıra-0,50 %+.4f [%+.4f; %+.4f] | uçan %4.1f%% | sert düşen %4.1f%% | ortanca %+5.1f%% (eş %+5.1f%%)'%(ad,len(X),(X.p-.5).mean(),np.percentile(bt,5),np.percentile(bt,95),100*(X.p>=.95).mean(),100*(X.p<=.15).mean(),100*X.r.median(),100*X.es.median()))
for per in ('D','W'):
    C=np.load('/tmp/so/merkezh_%s.npy'%per);s=sec[per]
    for pz in ('abd','avr'):
        X=np.load('/tmp/so/%sh_%s_X.npy'%(pz,per));m=pd.read_pickle('/tmp/so/%sh_%s_m.pkl'%(pz,per));k=((m.t>='2022-01-01')&(m.t<='2026-06-30')).values if pz=='abd' else (m.t<='2026-06-30').values
        d=m[k].assign(k=ata(X[k],C));print('== SINAMA hacimli',per,pz.upper())
        for j,i in enumerate(s['iyi']): sat(d[d.k==i],'en başarılı %d (k%d)'%(j+1,i))
        sat(d[d.k.isin(s['iyi'])],'üç en başarılı')
        for j,i in enumerate(s['ucan']): sat(d[d.k==i],'en çok uçan %d (k%d)'%(j+1,i))
