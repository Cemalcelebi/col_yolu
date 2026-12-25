import pickle, numpy as np, pandas as pd
src=open('/tmp/sn/ciz.py').read().split('fig=plt.figure')[0]; ns={}; exec(src,ns)
def B2():
    x=np.linspace(-1,1,28); tab=38+17*x**2*(x>0)+3.5*x**2*(x<=0)
    y=np.r_[ns['dusus'](6,92,98,1.5),ns['dusus'](18,98,41,2.5),tab+ns['rng'].normal(0,0.4,28)]
    b=np.r_[np.full(6,2.5),np.full(18,4.0),np.full(20,1.7),np.full(8,2.4)]; return ns['mumlar'](y,b,alt_fitil=0.35)
def vek(O,H,L,C):
    lo,hi=L.min(),H.max();R=hi-lo; return np.r_[(C-lo)/R,(H-L)/R*2.0,(np.minimum(O,C)-L)/R*2.0]
ns['rng']=np.random.default_rng(1); T1=np.mean([vek(*ns['B']()[:4]) for _ in range(300)],0)
ns['rng']=np.random.default_rng(2); T2=np.mean([vek(*B2()) for _ in range(300)],0)
D=pd.read_pickle('/tmp/sb/D.pkl'); Q=[0.001,0.005,0.01,0.02,0.05]; ES={'B':D.u1.quantile(Q).values,'B2':D.u2.quantile(Q).values}; print('eşikler',{k:np.round(v,3) for k,v in ES.items()})
rng=np.random.default_rng(4); out=[]
for vp,ad in (('/tmp/veri/V_ABD.pkl','ABD'),('/tmp/veri/V_AVR.pkl','AVRUPA')):
    V=pickle.load(open(vp,'rb'));W={}
    for s,v in V.items():
        if len(v)<300: continue
        d=v[v.Volume>0][['Open','High','Low','Close']].dropna();W[s]=d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna()
    Cl=pd.DataFrame({s:w.Close for s,w in W.items()});r15=Cl.shift(-15)/Cl-1;vol=np.log(Cl).diff().rolling(26,min_periods=20).std();vt=np.ceil(vol.rank(axis=1,pct=True)*3).clip(1,3)
    pct=pd.DataFrame(np.nan,index=Cl.index,columns=Cl.columns)
    for g in (1,2,3): pct=pct.fillna(r15.where(vt==g).rank(axis=1,pct=True))
    es=r15.median(axis=1)
    for s,w in W.items():
        o,h,l,c=(w[k].values for k in ('Open','High','Low','Close'));n=len(w);U={'B':np.full(n,np.nan),'B2':np.full(n,np.nan)}
        for i in range(51,n):
            if c[i]<2 or (w.index[i]-w.index[i-51]).days>380: continue
            x=vek(o[i-51:i+1],h[i-51:i+1],l[i-51:i+1],c[i-51:i+1]);U['B'][i]=np.sqrt(((x-T1)**2).mean());U['B2'][i]=np.sqrt(((x-T2)**2).mean())
        for sb in ('B','B2'):
            for q,e in zip(Q,ES[sb]):
                son=-99
                for i in range(51,n-15):
                    if np.isfinite(U[sb][i]) and U[sb][i]<=e:
                        t=w.index[i]
                        if i-son>15 and pd.Timestamp('2017-01-01')<=t<=pd.Timestamp('2026-06-30') and np.isfinite(pct.at[t,s]):
                            yol=c[i+1:i+16]/c[i]-1;u=np.argmax(yol>=.10) if (yol>=.10).any() else 99;a=np.argmax(yol<=-.10) if (yol<=-.10).any() else 99
                            out.append((ad,sb,q,s,t,r15.at[t,s],pct.at[t,s],es.at[t],u<a,a<u))
                        son=i
E=pd.DataFrame(out,columns=['pz','sb','q','s','t','r','p','es','art','eks']);E.to_csv('/tmp/sb/olay2.csv.gz',index=False)
def sat(X,ad):
    if len(X)<20: print('  %-22s n %d'%(ad,len(X)));return
    X=X.assign(ay=X.t.dt.to_period('M').astype(str));ay=X.ay.unique();gr=[X[X.ay==a].p.values-0.5 for a in ay];bt=[np.concatenate([gr[j] for j in rng.integers(len(ay),size=len(ay))]).mean() for _ in range(2000)]
    print('  %-22s n %5d | sıra-0,50 %+.3f [%+.3f; %+.3f] | uçan %4.1f%% | sert düşen %4.1f%% | ortanca %+5.1f%% (eş %+5.1f%%) | ort %+5.1f%% | önce +%%10 %2.0f%% / -%%10 %2.0f%%'%(ad,len(X),(X.p-.5).mean(),np.percentile(bt,5),np.percentile(bt,95),100*(X.p>=.95).mean(),100*(X.p<=.15).mean(),100*X.r.median(),100*X.es.median(),100*X.r.mean(),100*X.art.mean(),100*X.eks.mean()))
for sb in ('B2','B'):
    for pz in ('ABD','AVRUPA'):
        print('==',sb,pz)
        for q in Q: sat(E[(E.sb==sb)&(E.pz==pz)&(E.q==q)],'en yakın %%%.1f'%(100*q))
        X=E[(E.sb==sb)&(E.pz==pz)&(E.q==0.01)];sat(X[X.t.dt.year!=2022],'%1, 2022 hariç')
        print('   yıl yıl (%1; n, sıra-0,50):',' '.join('%d:%d,%+.2f'%(y,len(g),(g.p-.5).mean()) for y,g in X.groupby(X.t.dt.year)))
