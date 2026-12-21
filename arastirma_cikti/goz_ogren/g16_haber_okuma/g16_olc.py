import pandas as pd,numpy as np
D='/mnt/user-data/uploads/default-workspace/g16/'
rd=lambda f:pd.read_csv(D+f,encoding='utf-8-sig',low_memory=False)
o,k,e,h=rd('g16_olay_v1.csv'),rd('g16_kontrol_v1.csv'),rd('g16_es_duzeldi_v1.csv'),rd('g16_haber_v1.csv.gz')
for d in(o,k,e):
    d['z']=np.log(d.C15/d.O1)/(d.VOL60*np.sqrt(15)); d['R']=d.C15/d.O1-1
    H=d[[f'H{i}' for i in range(1,16)]].values/d.O1.values[:,None]-1; L=d[[f'L{i}' for i in range(1,16)]].values/d.O1.values[:,None]-1
    f=lambda M:np.where(M.any(1),M.argmax(1),99)
    a,b=f(H>=.05),f(L<=-.05); d['u5']=a<99; d['u10']=(H>=.10).any(1); d['d5']=b<99
    d['p']=np.where((a==99)&(b==99),0,np.where(a<b,1,np.where(b<a,-1,-9)))
o['t']=pd.to_datetime(o.t)
def clus(v,g):
    d=pd.DataFrame({'v':np.asarray(v,float),'g':np.asarray(g)});s=d.groupby('g').v.agg(['sum','count']);n=len(s);m=s['sum'].sum()/s['count'].sum()
    r=s['sum']-m*s['count'];se=np.sqrt(n/(n-1)*(r**2).sum())/s['count'].sum();return m,m-1.96*se,m+1.96*se
rk=lambda z,c:((c<z).sum()+.5*(c==z).sum())/len(c)-.5
F=lambda a,s=1:'%+.4f [%+.4f; %+.4f]'%tuple(x*s for x in a)
kz={i:g.z.dropna().values for i,g in k.groupby('olay_id')}; ez={i:g.z.dropna().values for i,g in e.groupby('olay_id')}
rng=np.random.default_rng(20261222)
# denetim: g14 ile ayni R15 / m1-m3
g=pd.read_csv('/home/claude/col_yolu/arastirma_cikti/goz_ogren/g14_sma_kirilim/g14_olay15_m2r.csv.gz')
x=o.merge(g[['olay_id','R15','M2r']],on='olay_id'); print('DENETIM R15 fark>1e-6:',(abs(x.R-x.R15)>1e-6).sum(),'/',len(x))
o['M2r']=[rk(z,kz[i]) if i in kz and len(kz[i])>=3 and np.isfinite(z) else np.nan for i,z in zip(o.olay_id,o.z)]
x=o.merge(g[['olay_id','M2r']],on='olay_id',suffixes=('','_g')); print('M2r fark:',(abs(x.M2r-x.M2r_g)>1e-9).sum(),'hepsi M2r',F(clus(o.M2r.dropna(),o.t[o.M2r.notna()])))
# PLASEBO S1
iy=k[(k.IYI_SAYI==3)&(k.OLCU_SAYI==3)]; print('plasebo havuz',len(iy),iy.olay_id.nunique()); td=o.set_index('olay_id').t
P=[]
grp=[(i,k[k.olay_id==i]) for i in iy.olay_id.unique()]
for _ in range(200):
    v=[];d=[]
    for i,q in grp:
        j=q[(q.IYI_SAYI==3)&(q.OLCU_SAYI==3)].index; s=rng.choice(j); c=q.z.drop(s).dropna().values
        if len(c)>=3 and np.isfinite(q.z[s]): v.append(rk(q.z[s],c)); d.append(td[i])
    P.append(clus(v,d))
P=np.array(P);print('PLASEBO ort %.4f alt>0 %.3f'%(P[:,0].mean(),(P[:,1]>0).mean()))
o['per']=np.where(o.t.dt.year<=2019,'15-19',np.where(o.t.dt.year<=2022,'20-22','23-26'))
def sat(m,ad):
    q=o[m&o.M2r.notna()]; c=k[k.olay_id.isin(q.olay_id)]
    print(f'{ad} n={len(q)} M2r {F(clus(q.M2r,q.t))} | R ort {q.R.mean():+.3f}/{c.R.mean():+.3f} med {q.R.median():+.3f}/{c.R.median():+.3f} | +5 {q.u5.mean():.2f}/{c.u5.mean():.2f} +10 {q.u10.mean():.2f}/{c.u10.mean():.2f} -5 {q.d5.mean():.2f}/{c.d5.mean():.2f} once+5 {(q.p==1).mean():.2f}/{(c.p==1).mean():.2f} once-5 {(q.p==-1).mean():.2f}/{(c.p==-1).mean():.2f}')
G3=(o.IYI_SAYI==3)&(o.OLCU_SAYI==3); G0=(o.IYI_SAYI==0)&(o.OLCU_SAYI==3)
print('--- S1'); sat(G3,'DUZELDI')
for p in('15-19','20-22','23-26'): sat(G3&(o.per==p),'  '+p)
for i in range(4): sat((o.OLCU_SAYI==3)&(o.IYI_SAYI==i),f'doz {i}')
sat(G3&(o.RAPOR_YASI<=20),'DUZELDI taze'); n20=set(h[(h.satir_tipi=='olay')&(h.pencere=='ONCE20')&(h.tur=='NEG')].olay_id); sat(o.olay_id.isin(n20),'ONCE20 NEG')
q=o[G3].copy(); q['E']=[rk(z,ez[i]) if i in ez and len(ez[i])>=3 else np.nan for i,z in zip(q.olay_id,q.z)]; q=q[q.E.notna()]; ee=e[e.olay_id.isin(q.olay_id)]
print('IKINCIL es n',len(q),F(clus(q.E,q.t)),'R med',round(q.R.median(),3),round(ee.R.median(),3),'once+5',round((q.p==1).mean(),2),round((ee.p==1).mean(),2))
# S2
def s2(d,tip,idc,dar=False,sinif=None):
    y=h[(h.satir_tipi==tip)&(h.pencere=='YOL')]
    neg=y.tur=='NEG'
    if dar: neg&=~y.form.isin(['424B2','424B3'])
    kot=(y.tur=='RAPOR')&(y.RAPOR_SINIF=='KOTU')
    m={'N':neg,'K':kot,'I':(y.tur=='RAPOR')&(y.RAPOR_SINIF=='IYI')}.get(sinif,neg|kot)
    fk=y[m].groupby('satir_id').k.min(); q=d.copy(); q['k']=q[idc].map(fk); return q
def cik(q,ks): return q[[f'O{i}' for i in range(1,17)]].values[np.arange(len(q)),ks.astype(int)]/q.O1.values-1
k['kid']=k.kontrol_id if k.kontrol_id.is_unique else np.arange(1,len(k)+1)
hid=set(h[h.satir_tipi=='kontrol'].satir_id); print('id uyum olay',h[h.satir_tipi=='olay'].satir_id.isin(o.olay_id).mean(),'kontrol',np.mean([i in set(k.kid) for i in hid]))
a=h[h.satir_tipi=='kontrol'].drop_duplicates('satir_id').merge(k[['kid','sembol']],left_on='satir_id',right_on='kid');print('kontrol sembol uyum',(a.sembol_x==a.sembol_y).mean())
def kos(d,tip,idc,ad,**kw):
    q=s2(d,tip,idc,**kw); w=q[q.k.notna()]; b=q[q.k.isna()]; ks=w.k.values; D_=cik(w,ks)-w.R.values; g_=pd.to_datetime(w['t'] )
    B=[]
    for _ in range(1000):
        r=b.iloc[rng.integers(len(b),size=len(w))]; B.append((cik(r,ks)-r.R.values).mean())
    B=np.array(B); kal=w.C15.values/w[[f'O{i}' for i in range(1,17)]].values[np.arange(len(w)),ks.astype(int)]-1
    print(f'{ad} n={len(w)} delta {F(clus(D_,g_),100)} puan | rastgele ort {100*B.mean():+.2f} [%5 {100*np.quantile(B,.05):+.2f}; %95 {100*np.quantile(B,.95):+.2f}] pay {(B<D_.mean()).mean():.3f} | cikis {100*cik(w,ks).mean():+.2f} tut {100*w.R.mean():+.2f} med {100*np.median(cik(w,ks)):+.2f}/{100*w.R.median():+.2f} | haberden sonra dusen pay {(kal<0).mean():.2f} med {100*np.median(kal):+.2f} | -10 alti {np.mean(cik(w,ks)<=-.1):.2f}/{(w.R<=-.1).mean():.2f} +10 ustu {np.mean(cik(w,ks)>=.1):.2f}/{(w.R>=.1).mean():.2f}')
    return w.assign(D=D_)
print('--- S2'); w=kos(o,'olay','olay_id','BIRINCIL')
for p,gg in w.groupby('per'): print('   ',p,len(gg),F(clus(gg.D,gg.t),100))
kos(o,'olay','olay_id','DAR NEG',dar=True); kos(o,'olay','olay_id','yalniz NEG',sinif='N'); kos(o,'olay','olay_id','yalniz NEG dar',sinif='N',dar=True); kos(o,'olay','olay_id','yalniz KOTU rapor',sinif='K'); kos(o,'olay','olay_id','AYNA IYI rapor',sinif='I'); kos(k,'kontrol','kid','KONTROLLERDE'); kos(k,'kontrol','kid','KONTROL dar',dar=True)
