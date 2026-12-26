import pickle, numpy as np, pandas as pd
rng=np.random.default_rng(6)
def pazar(vp,ad):
    V=pickle.load(open(vp,'rb'));M={}
    for s,v in V.items():
        if len(v)<300: continue
        d=v[v.Volume>0][['Close','Volume']].dropna();M[s]=d.resample('W-FRI').agg({'Close':'last','Volume':'sum'}).dropna()
    Cl=pd.DataFrame({s:w.Close for s,w in M.items()});r15=Cl.shift(-15)/Cl-1;vol=np.log(Cl).diff().rolling(26,min_periods=20).std();vt=np.ceil(vol.rank(axis=1,pct=True)*3).clip(1,3)
    pct=pd.DataFrame(np.nan,index=Cl.index,columns=Cl.columns)
    for g in (1,2,3): pct=pct.fillna(r15.where(vt==g).rank(axis=1,pct=True))
    es=r15.median(axis=1);rows=[]
    for s,w in M.items():
        c=w.Close.values;v=w.Volume.values.astype(float);n=len(c);ma10=pd.Series(c).rolling(10).mean().values;mn52=pd.Series(c).rolling(52).min().values;mx30=pd.Series(c).rolling(30).max().values
        for i in range(52,n-8):
            if c[i]<2 or c[i]>mn52[i] or (i>0 and c[i-1]<=c[i] and c[i-1]<=mn52[i-1] and False): continue
            if (c[i+1:i+9]<c[i]).any(): continue          # 8 haftada yeni dip yok
            t0=w.index[i];j=i+8;son=c[i+1:min(n,i+53)]
            alt=np.argmax(son<c[i]) if (son<c[i]).any() else 999;iki=np.argmax(son>=2*c[i]) if (son>=2*c[i]).any() else 999
            buyuk=iki<alt and iki<999;tam=i+52<n
            g=lambda k:(c[i+k]/c[i]-1) if i+k<n else np.nan
            yol=c[i:min(n,i+1+(iki+1 if buyuk else 52))];gc=(yol/np.maximum.accumulate(yol)-1).min()
            ust=np.nanmean(c[i+9:min(n,i+27)]>ma10[i+9:min(n,i+27)]) if i+27<=n else np.nan
            hr=v[i+1:i+9].mean()/max(v[i-26:i].mean(),1e-9)
            tj=w.index[j];p=pct.at[tj,s] if tj in pct.index else np.nan
            y15=c[j+1:j+16]/c[j]-1 if j+15<n else np.array([]);u=np.argmax(y15>=.2) if (y15>=.2).any() else 99;a=np.argmax(y15<=-.2) if (y15<=-.2).any() else 99
            kalan=c[j+1:min(n,j+45)];iki2=bool((kalan>=2*c[i]).any()) if j+44<n else np.nan
            rows.append((s,t0,tj,buyuk,tam,iki+1 if buyuk else np.nan,g(4),g(8),g(12),g(26),gc,ust,hr,c[i]/mx30[i]-1,c[j]>ma10[j],p,r15.at[tj,s] if tj in r15.index else np.nan,es.get(tj,np.nan),u<a,a<u,iki2))
    D=pd.DataFrame(rows,columns=['s','t0','tj','buyuk','tam','sure','g4','g8','g12','g26','geri','ust10','hacim','once30','ma','p','r','es','art','eks','iki2']);D=D[(D.t0>='2016-01-01')];D.to_pickle('/tmp/tr/%s.pkl'%ad)
    A=D[(D.t0<='2025-06-30')&D.tam];print('==',ad,'| dip (8 hafta yeni dip yok) n',len(A),'| büyük yükseliş payı %.1f%%'%(100*A.buyuk.mean()))
    q=lambda x:'%+.0f%% [%+.0f; %+.0f]'%tuple(100*x.quantile([.5,.25,.75]).values)
    for ad2,G in (('BÜYÜK YÜKSELİŞ',A[A.buyuk]),('2 kata ulaşmayan',A[~A.buyuk])):
        print(' %-17s n %5d | 4. hafta %s | 8. hafta %s | 12. hafta %s | 26. hafta %s | en derin geri çekilme %s | 9-26. haftada 10 hf ort. üstü %.0f%% | hacim ilk 8 hf / önceki 26: %.2f | dip öncesi 30 hf tepesinden %s%s'%(ad2,len(G),q(G.g4),q(G.g8),q(G.g12),q(G.g26),q(G.geri),100*G.ust10.mean(),G.hacim.median(),q(G.once30),' | 2 kata ulaşma süresi ortanca %.0f hafta'%G.sure.median() if ad2[0]=='B' else ''))
    B=D[(D.tj>='2017-01-01')&(D.tj<='2026-06-30')].dropna(subset=['p']).copy();B['tb']=(B.g8>=.25)&B.ma&(B.hacim>1)
    def sat(X,ad3):
        if len(X)<30: print('  %-26s n %d'%(ad3,len(X)));return
        X=X.assign(ay=X.tj.dt.to_period('M').astype(str));ay=X.ay.unique();gr=[X[X.ay==a].p.values-.5 for a in ay];bt=[np.concatenate([gr[k] for k in rng.integers(len(ay),size=len(ay))]).mean() for _ in range(2000)]
        print('  %-26s n %5d | sıra-0,50 %+.3f [%+.3f; %+.3f] | uçan %4.1f%% | sert düşen %4.1f%% | ortanca %+5.1f%% (eş %+5.1f%%) | önce +%%20 %2.0f%% / -%%20 %2.0f%% | sonra dibin 2 katı %2.0f%%'%(ad3,len(X),(X.p-.5).mean(),np.percentile(bt,5),np.percentile(bt,95),100*(X.p>=.95).mean(),100*(X.p<=.15).mean(),100*X.r.median(),100*X.es.median(),100*X.art.mean(),100*X.eks.mean(),100*X.iki2.dropna().astype(float).mean()))
    sat(B[B.tb],'TREND BAŞLAMIŞ');sat(B[~B.tb],'öteki 8. hafta durumları')
    if ad=='ABD': sat(B[B.tb&(B.tj<='2021-12-31')],'  trend başlamış <= 2021');sat(B[B.tb&(B.tj>='2022-01-01')],'  trend başlamış 2022+')
    for lo,hi in ((-1,.05),(.05,.15),(.15,.25),(.25,.40),(.40,.70),(.70,9)): sat(B[(B.g8>=lo)&(B.g8<hi)],'  8. hafta kazancı %+.0f..%+.0f%%'%(100*max(lo,0),100*min(hi,2)))
pazar('/tmp/veri/V_ABD.pkl','ABD');pazar('/tmp/veri/V_AVR.pkl','AVRUPA')
