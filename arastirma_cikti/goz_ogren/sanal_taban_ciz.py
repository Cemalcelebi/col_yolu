import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
rng=np.random.default_rng(31)
def mum(y,b,af=0.5,uf=1.0):
    O=np.r_[y[0]*1.01,y[:-1]]+rng.normal(0,0.15,len(y))*b;C=y;H=np.maximum(O,C)+np.abs(rng.normal(0,1,len(y)))*b*uf;L=np.minimum(O,C)-np.abs(rng.normal(0,1,len(y)))*b*af;return O,H,L,C
def dus(n,a,b): x=np.linspace(0,1,n);return a+(b-a)*x**0.8+rng.normal(0,0.8,n)
def T1():
    y=np.r_[dus(30,62,41),40+rng.normal(0,1,95).cumsum()*0.12];y[30:]=np.clip(y[30:],38.6,42.2);b=np.r_[np.full(30,1.5),np.full(95,0.55)];O,H,L,C=mum(y,b);L[30:]=np.maximum(L[30:],38.0+rng.uniform(0,0.3,95));return O,H,L,C,'T1  Taban: düz, dip savunuluyor, dönüş yok'
def T2():
    x=np.linspace(0,1,95);y=np.r_[dus(30,62,41),39.5+7*x**2.2+rng.normal(0,0.35,95)];b=np.r_[np.full(30,1.5),np.full(70,0.55),np.full(25,0.8)];O,H,L,C=mum(y,b,af=0.35);return O,H,L,C,'T2  Taban + dipler yükseliyor (dönüş başlıyor)'
def T3():
    y=np.r_[dus(30,62,41),40+rng.normal(0,1,80).cumsum()*0.12];y[30:]=np.clip(y[30:],38.6,42.0);y=np.r_[y,[45.5,46.3,45.8,46.9,47.4,46.8,47.6,48.3,47.9,48.8,49.2,48.7,49.6,50.1,49.8]];b=np.r_[np.full(30,1.5),np.full(80,0.55),[1.2],np.full(14,0.7)];O,H,L,C=mum(y,b,af=0.4);O[110]=42.0;L[110]=41.7;L[30:110]=np.maximum(L[30:110],38.0+rng.uniform(0,0.3,80));return O,H,L,C,'T3  Taban + tabanı yukarı kıran büyük yeşil mum'
fig=plt.figure(figsize=(10.8,18.6),dpi=100)
for k,f in enumerate((T1,T2,T3)):
    O,H,L,C,ad=f();n=len(C);ax=fig.add_axes([0.03,0.69-0.33*k,0.94,0.26]);R=H.max()-L.min()
    for i in range(n):
        c='#1aa35c' if C[i]>=O[i] else '#e0280f';ax.plot([i,i],[L[i],H[i]],color='#9a9a9a',lw=1.0,zorder=1);ax.add_patch(Rectangle((i-0.32,min(O[i],C[i])),0.64,max(abs(C[i]-O[i]),R*0.005),color=c,zorder=2))
    ax.set_xlim(-1,n);ax.set_ylim(L.min()-R*0.05,H.max()+R*0.05);ax.axis('off');fig.text(0.03,0.958-0.33*k,ad,fontsize=27,fontweight='bold',va='bottom')
fig.savefig('/mnt/user-data/outputs/Sanal taban cizimleri.png',facecolor='white')
