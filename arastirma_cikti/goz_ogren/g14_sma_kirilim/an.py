import pandas as pd,numpy as np
E=pd.read_csv('olay15.csv',parse_dates=['t']).set_index('olay_id');K=pd.read_csv('kontrol15.csv')
E=E[np.isfinite(E.z)];K=K[np.isfinite(K.z)&K.olay_id.isin(E.index)]
Kz=K.groupby('olay_id').z.apply(np.array)
def m2r(ez,cz): return ((cz<ez).sum()+0.5*(cz==ez).sum())/len(cz)-0.5
def clus(v,days):
    d=pd.DataFrame({'v':v,'g':days});s=d.groupby('g').v.agg(['sum','count']);n=len(s);m=s['sum'].sum()/s['count'].sum()
    res=s['sum']-m*s['count'];se=np.sqrt(n/(n-1)*(res**2).sum())/s['count'].sum();return m,m-1.96*se,m+1.96*se
# PLASEBO
rng=np.random.default_rng(20261221);pl=[]
for rep in range(200):
    v=[]
    for i,cz in Kz.items():
        if len(cz)<3: v.append(np.nan);continue
        q=rng.integers(len(cz));v.append(m2r(cz[q],np.delete(cz,q)))
    v=pd.Series(v,index=Kz.index).reindex(E.index);ok=v.notna()
    pl.append(clus(v[ok].values,E.t[ok].values))
pl=np.array(pl);print('PLASEBO: ort yanlilik %.4f, alt>0 payi %.3f'%(pl[:,0].mean(),(pl[:,1]>0).mean()))
E['M2r']=[m2r(E.at[i,'z'],Kz[i]) for i in E.index]
E['per']=np.where(E.t.dt.year<=2019,'2015-19',np.where(E.t.dt.year<=2022,'2020-22','2023-26'))
def tab(m,ad):
    x=E[m];a=clus(x.M2r.values,x.t.values);cells={p:clus(g.M2r.values,g.t.values) for p,g in x.groupby('per')}
    kk=K[K.olay_id.isin(x.index)]
    print(f"{ad:6} n={len(x):5} M2r {a[0]:+.4f} [{a[1]:+.4f};{a[2]:+.4f}] | "+' '.join(f"{p} {c[0]:+.3f}[{c[1]:+.3f};{c[2]:+.3f}]" for p,c in cells.items()))
    print(f"        R15 ort {x.R15.mean():+.4f} med {x.R15.median():+.4f} / kontrol {kk.R15.mean():+.4f} {kk.R15.median():+.4f} | +5 gören {x.u5.mean():.3f}/{kk.u5.mean():.3f} +10 gören {x.u10.mean():.3f}/{kk.u10.mean():.3f} -5 gören {x.d5.mean():.3f}/{kk.d5.mean():.3f}")
    print(f"        önce+5 {(x.p5m5==1).mean():.3f}/{(kk.p5m5==1).mean():.3f} önce-5 {(x.p5m5==-1).mean():.3f}/{(kk.p5m5==-1).mean():.3f} | +5 stoptan önce {x.h5.mean():.3f}/{kk.h5.mean():.3f} +10 stoptan önce {x.h10.mean():.3f}/{kk.h10.mean():.3f} | stop mesafesi med {x.d.median():.3f}")
    return a
r={}
for ad,m in [('K1',E.bant=='K1'),('K2',E.bant=='K2'),('K3',E.bant=='K3'),('K4',E.bant=='K4'),('SERT',E.bant.isin(['K3','K4'])),('HEPSI',E.bant.notna())]: r[ad]=tab(m,ad)
s=E[E.bant.isin(['K3','K4'])]
print('BEKLEME (sert, her giriş kendi 15 mumu):')
print(f" G1 n {len(s)} önce+5 {(s.p5m5==1).mean():.3f} önce-5 {(s.p5m5==-1).mean():.3f} R15 ort {s.R15.mean():+.4f} med {s.R15.median():+.4f}")
for g in['g2','g3']:
    e=s[s[g]];print(f" {g.upper()} giriş payı {len(e)/len(s):.3f} fiyat farkı med {e[g+'pr'].median():+.4f} önce+5 {(e[g+'p']==1).mean():.3f} önce-5 {(e[g+'p']==-1).mean():.3f} R15 ort {e[g+'R'].mean():+.4f} med {e[g+'R'].median():+.4f} | aynı olaylarda G1: önce+5 {(e.p5m5==1).mean():.3f} R15 {e.R15.mean():+.4f}")
E.to_csv('olay15_m2r.csv')
