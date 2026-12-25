import sys, pickle, json, numpy as np, pandas as pd
sys.path.insert(0,'/tmp/sn'); src=open('/tmp/sn/ciz.py').read().split('fig=plt.figure')[0]; ns={}; exec(src,ns)
def vek(O,H,L,C):
    lo,hi=L.min(),H.max();R=hi-lo; return np.r_[(C-lo)/R,(H-L)/R*2.0,(np.minimum(O,C)-L)/R*2.0]
ns['rng']=np.random.default_rng(1); T=np.mean([vek(*ns['B']()[:4]) for _ in range(300)],0)
ESIK=max(r['uz'] for r in json.load(open('/home/claude/col_yolu/arastirma_cikti/goz_ogren/sablon_b_anahtar_2026-12-26.json')) if r['kol']=='benzer')
rng=np.random.default_rng(9)
def pazar(vpkl,ad):
    V=pickle.load(open(vpkl,'rb'));W={}
    for s,v in V.items():
        if len(v)<300: continue
        d=v[v.Volume>0][['Open','High','Low','Close']].dropna();W[s]=d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna()
    Cl=pd.DataFrame({s:w.Close for s,w in W.items()});r15=Cl.shift(-15)/Cl-1;vol=np.log(Cl).diff().rolling(26,min_periods=20).std();vt=np.ceil(vol.rank(axis=1,pct=True)*3).clip(1,3)
    pct=pd.DataFrame(np.nan,index=Cl.index,columns=Cl.columns)
    for g in (1,2,3): pct=pct.fillna(r15.where(vt==g).rank(axis=1,pct=True))
    es=r15.median(axis=1);ev=[]
    for s,w in W.items():
        o,h,l,c=(w[k].values for k in ('Open','High','Low','Close'));uz=np.full(len(w),np.nan)
        for i in range(51,len(w)):
            if c[i]<2 or (w.index[i]-w.index[i-51]).days>380: continue
            uz[i]=np.sqrt(((vek(o[i-51:i+1],h[i-51:i+1],l[i-51:i+1],c[i-51:i+1])-T)**2).mean())
        for carp,et in ((1.0,'eşik'),(2.0,'gevşek'),(0.5**0.5,'sıkı')):
            son=-99
            for i in range(51,len(w)-15):
                if np.isfinite(uz[i]) and uz[i]<=ESIK*carp:
                    if i-son>15 and pd.Timestamp('2017-01-01')<=w.index[i]<=pd.Timestamp('2026-06-30'):
                        t=w.index[i];p=pct.at[t,s]
                        if np.isfinite(p):
                            yol=c[i+1:i+16]/c[i]-1;u=np.argmax(yol>=.10) if (yol>=.10).any() else 99;a=np.argmax(yol<=-.10) if (yol<=-.10).any() else 99
                            ev.append((et,s,t,i,uz[i],r15.at[t,s],p,es.at[t],u<a,a<u))
                    son=i
    E=pd.DataFrame(ev,columns=['et','s','t','i','uz','r','p','es','once_art','once_eks']);E.to_csv('/tmp/sb/olay_%s.csv'%ad,index=False)
    print('==',ad,'eşik %.4f'%ESIK)
    for et in ('sıkı','eşik','gevşek'):
        X=E[E.et==et]
        if len(X)<5: print(' ',et,'n',len(X));continue
        X=X.assign(ay=X.t.dt.to_period('M').astype(str));ay=X.ay.unique();gr=[X[X.ay==a].p.values-0.5 for a in ay]
        bt=[np.concatenate([gr[j] for j in rng.integers(len(ay),size=len(ay))]).mean() for _ in range(3000)]
        print('  %-6s n %5d hisse %4d | sıra-0,50: %+.3f [%+.3f; %+.3f] | uçan %4.1f%% | sert düşen %4.1f%% | ortanca %+5.1f%% (eş %+5.1f%%) | ortalama %+5.1f%% | önce +%%10: %2.0f%%, önce -%%10: %2.0f%%'%(et,len(X),X.s.nunique(),(X.p-0.5).mean(),np.percentile(bt,5),np.percentile(bt,95),100*(X.p>=.95).mean(),100*(X.p<=.15).mean(),100*X.r.median(),100*X.es.median(),100*X.r.mean(),100*X.once_art.mean(),100*X.once_eks.mean()))
pazar('/tmp/veri/V_ABD.pkl','ABD');pazar('/tmp/veri/V_AVR.pkl','AVRUPA')
