import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0,'/tmp/ol'); import olcek as O
E=pd.read_csv('/tmp/ol/abd.csv.gz',parse_dates=['t']);E=E[(E.olcek=='W52')&(E.t<='2026-06-30')].copy();V=pickle.load(open('/tmp/veri/V_ABD.pkl','rb'))
g120=[];g250=[]
for s,g in E.groupby('s'):
    d=O.mum(V[s],'D');n1=O.kutu_n(d,120);n2=O.kutu_n(d,250)
    for t in g.t:
        i=d.index.searchsorted(t,side='right')-1
        g120.append((s,t,int(n1.iloc[i]) if n1 is not None and i>=0 else 0,int(n2.iloc[i]) if n2 is not None and i>=0 else 0))
G=pd.DataFrame(g120,columns=['s','t','n120','n250']);E=E.merge(G,on=['s','t']);E.to_csv('/tmp/ol/iki.csv',index=False)
def sat(ad,x): print('%-40s n %4d | uçan %4.1f%% | sert düşen %4.1f%% | ortanca %+5.1f%% | ortalama %+5.1f%%'%(ad,len(x),100*(x.p>=.95).mean(),100*(x.p<=.15).mean(),100*x.r.median(),100*x.r.mean()))
sat('Midas kutusu, hepsi',E)
for c in ('n120','n250'):
    sat('  + günlük ekranda da kutu (%s>=20)'%c,E[E[c]>=20]);sat('  yalnız Midas (%s<20)'%c,E[E[c]<20]);sat('  günlükte hiç kutu yok (%s<6)'%c,E[E[c]<6])
for d,a,b in (('<=2021','2017-01-01','2021-12-31'),('2022+','2022-01-01','2026-06-30')):
    X=E[(E.t>=a)&(E.t<=b)];sat(d+' iki görünüm',X[X.n120>=20]);sat(d+' yalnız Midas',X[X.n120<20])
