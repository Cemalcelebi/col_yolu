import json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from sklearn.cluster import KMeans
def sablon(yol,boy): return np.r_[np.array(yol,float),np.array(boy,float)].astype(np.float32)
YE=sablon([.70,.45,.30,.33,.36,.28,.30,.34,.36,.33,.37,.34,.31,.32,.30,.29,.31,.32,.31,.50,.55,.48,.52,.60,.64,.62,.58,.58,.55,.60],[.85,.95,.30,.25,.25,.30,.35,.15,.12,.25,.12,.10,.08,.08,.08,.06,.10,.15,.06,.25,.22,.12,.15,.15,.08,.12,.10,.10,.12,.15])
HE=sablon([.93,.78,.74,.68,.62,.63,.66,.68,.66,.63,.64,.66,.60,.58,.57,.56,.56,.59,.64,.76,.78,.76,.70,.66,.64,.61,.59,.60,.62,.55,.42,.20][:30],[.25,.30,.10,.15,.20,.15,.10,.10,.06,.06,.06,.06,.10,.06,.06,.08,.06,.08,.10,.20,.12,.08,.12,.06,.06,.06,.06,.08,.08,.20,.18,.35][:30])
def ciz(ax,v,baslik):
    y=v[:30];b=v[30:];R=1.0
    for i in range(30):
        o=y[i-1] if i else y[0]; c='#1aa35c' if y[i]>=o else '#e0280f'; m=(max(o,y[i])+min(o,y[i]))/2; hl=max(b[i],abs(y[i]-o))
        ax.plot([i,i],[m-hl/2,m+hl/2],color='#9a9a9a',lw=1.3,zorder=1); ax.add_patch(Rectangle((i-0.32,min(o,y[i])),0.64,max(abs(y[i]-o),0.008),color=c,zorder=2))
    ax.set_xlim(-1,30);ax.set_ylim(-0.12,1.12);ax.axis('off');ax.set_title(baslik,fontsize=15,loc='left',fontweight='bold')
sec={}
for per in ('D','W'):
    X=np.load('/tmp/so/abd_%s_X.npy'%per);m=pd.read_pickle('/tmp/so/abd_%s_m.pkl'%per);k=(m.t<='2021-12-31').values
    km=KMeans(40,n_init=3,random_state=0,max_iter=200).fit(X[k][::3]);lab=km.predict(X[k]);d=m[k].assign(k=lab)
    T=d.groupby('k').agg(n=('p','size'),sira=('p',lambda x:x.mean()-.5),ucan=('p',lambda x:(x>=.95).mean()),dusen=('p',lambda x:(x<=.15).mean()),ort=('r','median'),art=('art','mean'),eks=('eks','mean')).round(4)
    T=T.sort_values('sira',ascending=False);print('== KEŞİF',per,'n',k.sum());print(T.head(6).to_string());print(T.tail(4).to_string())
    iyi=[int(i) for i in T[T.n>=1000].index[:3]];kotu=[int(i) for i in T[T.n>=1000].index[-3:]]
    cy=int(((km.cluster_centers_-YE)**2).sum(1).argmin());ch=int(((km.cluster_centers_-HE)**2).sum(1).argmin())
    print(' seçilen en iyi',iyi,'| Cemal şekli kümesi',cy,T.loc[cy].to_dict(),'| karşıt',ch,T.loc[ch].to_dict())
    np.save('/tmp/so/merkez_%s.npy'%per,km.cluster_centers_);T.to_csv('/tmp/so/kesif_%s.csv'%per);sec[per]=dict(iyi=iyi,kotu=kotu,cemal=cy,karsit=ch)
    fig,axs=plt.subplots(5,2,figsize=(10.8,19))
    ciz(axs[0,0],YE,'Cemal şekli (YEOTK): benim çizimim');ciz(axs[0,1],km.cluster_centers_[cy],'Ona en yakın gerçek şekil')
    for j,i in enumerate(iyi): ciz(axs[1+j,0],km.cluster_centers_[i],'En başarılı %d'%(j+1))
    for j,i in enumerate(kotu[::-1]): ciz(axs[1+j,1],km.cluster_centers_[i],'En başarısız %d'%(j+1))
    ciz(axs[4,0],HE,'Karşıt (HEDEF): benim çizimim');ciz(axs[4,1],km.cluster_centers_[ch],'Ona en yakın gerçek şekil')
    fig.suptitle('Günlük mum' if per=='D' else 'Haftalık mum',fontsize=22,fontweight='bold',x=0.05,ha='left');fig.tight_layout(rect=[0,0,1,0.97]);fig.savefig('/tmp/so/sekiller_%s.png'%per,dpi=60,facecolor='white')
json.dump(sec,open('/tmp/so/secim.json','w'))
