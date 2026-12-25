import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
rng=np.random.default_rng(12)
def mumlar(yol, boy, alt_fitil=0.5, ust_fitil=1.0):
    # yol: kapanışlar; boy: her mumun gövde ölçüsü (oynaklık)
    O=np.r_[yol[0]*1.01, yol[:-1]]+rng.normal(0,0.15,len(yol))*boy; C=yol
    H=np.maximum(O,C)+np.abs(rng.normal(0,1,len(yol)))*boy*ust_fitil; L=np.minimum(O,C)-np.abs(rng.normal(0,1,len(yol)))*boy*alt_fitil
    return O,H,L,C
def dusus(n,a,b,g): 
    x=np.linspace(0,1,n); return a+(b-a)*x**0.8+rng.normal(0,g,n)
def A():  # sert düşüş + düz taban, küçük mum, dip savunması
    y=np.r_[dusus(6,95,100,1.5),dusus(16,100,42,2.5),40+rng.normal(0,1,24).cumsum()*0.35,np.linspace(40.5,43,6)+rng.normal(0,0.3,6)]
    b=np.r_[np.full(6,2.5),np.full(16,4.0),np.full(24,1.7),np.full(6,1.9)];O,H,L,C=mumlar(y,b);L[22:46]=np.maximum(L[22:46],37.2+rng.uniform(0,0.6,24));return O,H,L,C,'A  Sert düşüş, sonra düz taban'
def B():  # yukarı yuvarlama, dipler basamak basamak yükseliyor
    x=np.linspace(-1,1,28);tab=38+9*x**2*(x>0)+3.5*x**2*(x<=0)
    y=np.r_[dusus(6,92,98,1.5),dusus(18,98,41,2.5),tab+rng.normal(0,0.35,28)]
    b=np.r_[np.full(6,2.5),np.full(18,4.0),np.full(28,1.7)];O,H,L,C=mumlar(y,b,alt_fitil=0.35);return O,H,L,C,'B  Dipte yukarı yuvarlama, yükselen dipler'
def Cc(): # uzun taban + bir silkeleme
    t=40+rng.normal(0,1,30).cumsum()*0.3
    y=np.r_[dusus(4,90,95,1.5),dusus(14,95,43,2.5),t,np.linspace(40.5,42.5,4)];b=np.r_[np.full(4,2.5),np.full(14,4.0),np.full(30,1.7),np.full(4,1.9)]
    O,H,L,C=mumlar(y,b);L[18:48]=np.maximum(L[18:48],37.4+rng.uniform(0,0.6,30));L[38]=32.5;O[38]=39.6;C[38]=39.9;H[38]=40.3;return O,H,L,C,'C  Uzun taban, bir kez silkeleme'
def D():  # yükselişten sonra dinlenme
    y=np.r_[30+rng.normal(0,0.4,12).cumsum()*0.3,np.linspace(31,62,10)+rng.normal(0,1.2,10),60+rng.normal(0,1,24).cumsum()*0.35,np.linspace(60.5,63,6)+rng.normal(0,0.3,6)]
    b=np.r_[np.full(12,1.0),np.full(10,3.5),np.full(24,1.8),np.full(6,2.0)];O,H,L,C=mumlar(y,b);L[22:46]=np.maximum(L[22:46],56.8+rng.uniform(0,0.6,24));return O,H,L,C,'D  Yükselişten sonra dinlenme'
fig=plt.figure(figsize=(10.8,23.6),dpi=100)
for k,f in enumerate((A,B,Cc,D)):
    O,H,L,C,ad=f();n=len(C);ax=fig.add_axes([0.03,0.755-0.247*k,0.94,0.20]);R=H.max()-L.min()
    for i in range(n):
        c='#1aa35c' if C[i]>=O[i] else '#e0280f';ax.plot([i,i],[L[i],H[i]],color='#9a9a9a',lw=1.6,zorder=1);ax.add_patch(Rectangle((i-0.3,min(O[i],C[i])),0.6,max(abs(C[i]-O[i]),R*0.006),color=c,zorder=2))
    ax.set_xlim(-1,n);ax.set_ylim(L.min()-R*0.05,H.max()+R*0.05);ax.axis('off');fig.text(0.03,0.962-0.247*k,ad,fontsize=30,fontweight='bold',va='bottom')
fig.savefig('/mnt/user-data/outputs/Sanal col cizimleri.png',facecolor='white')
