import sys, pickle, numpy as np, pandas as pd
def kur(vpkl, kural, adim, cikti):
    V=pickle.load(open(vpkl,'rb')); M={}
    for s,v in V.items():
        if len(v)<300: continue
        d=v[v.Volume>0][['Open','High','Low','Close','Volume']].dropna()
        M[s]=d if kural=='D' else d.resample(kural).agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()
    Cl=pd.DataFrame({s:w.Close for s,w in M.items()}); r15=Cl.shift(-15)/Cl-1; vol=np.log(Cl).diff().rolling(26,min_periods=20).std(); vt=np.ceil(vol.rank(axis=1,pct=True)*3).clip(1,3)
    pct=pd.DataFrame(np.nan,index=Cl.index,columns=Cl.columns)
    for g in (1,2,3): pct=pct.fillna(r15.where(vt==g).rank(axis=1,pct=True))
    es=r15.median(axis=1); H=10.0 if kural=='D' else 20.0
    X=[];meta=[]; gun=set(Cl.index[::adim])
    for s,w in M.items():
        h,l,c,vv=w.High.values,w.Low.values,w.Close.values,w.Volume.values.astype(float); n=len(w)
        from numpy.lib.stride_tricks import sliding_window_view as sw
        if n<46: continue
        Cw,Hw,Lw,Vw=sw(c,30),sw(h,30),sw(l,30),sw(vv,30); lo=Lw.min(1); hi=Hw.max(1); R=hi-lo
        for j in range(len(Cw)):
            i=j+29; t=w.index[i]
            if t not in gun or c[i]<2 or R[j]<=0 or i+15>=n or (t-w.index[j]).days>(50 if kural=='D' else 230): continue
            p=pct.at[t,s]
            if not np.isfinite(p): continue
            yol=c[i+1:i+16]/c[i]-1; u=np.argmax(yol>=H/100) if (yol>=H/100).any() else 99; a=np.argmax(yol<=-H/100) if (yol<=-H/100).any() else 99
            X.append(np.r_[(Cw[j]-lo[j])/R[j],(Hw[j]-Lw[j])/R[j],np.clip(Vw[j]/max(Vw[j].mean(),1e-9),0,5)/5].astype(np.float32)); meta.append((s,t,r15.at[t,s],p,es.at[t],u<a,a<u))
    X=np.stack(X); np.save(cikti+'_X.npy',X); pd.DataFrame(meta,columns=['s','t','r','p','es','art','eks']).to_pickle(cikti+'_m.pkl'); print(cikti,X.shape)
if __name__=='__main__': kur(sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4])
