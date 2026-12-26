import json, numpy as np, pandas as pd
from sklearn.cluster import KMeans
sec={}
for per in ('D','W'):
    X=np.load('/tmp/so/abdh_%s_X.npy'%per);m=pd.read_pickle('/tmp/so/abdh_%s_m.pkl'%per);k=(m.t<='2021-12-31').values
    km=KMeans(40,n_init=3,random_state=0,max_iter=200).fit(X[k][::3]);d=m[k].assign(k=km.predict(X[k]))
    T=d.groupby('k').agg(n=('p','size'),sira=('p',lambda x:x.mean()-.5),ucan=('p',lambda x:(x>=.95).mean()),dusen=('p',lambda x:(x<=.15).mean())).round(4)
    B=T[T.n>=1000];iyi=[int(i) for i in B.sort_values('sira',ascending=False).index[:3]];uc=[int(i) for i in B.sort_values('ucan',ascending=False).index[:3]]
    print('== KEŞİF (hacimli)',per);print(B.sort_values('sira',ascending=False).head(4).to_string());print(B.sort_values('ucan',ascending=False).head(4).to_string())
    np.save('/tmp/so/merkezh_%s.npy'%per,km.cluster_centers_);T.to_csv('/tmp/so/kesifh_%s.csv'%per);sec[per]=dict(iyi=iyi,ucan=uc)
json.dump(sec,open('/tmp/so/secim_h.json','w'));print(sec)
