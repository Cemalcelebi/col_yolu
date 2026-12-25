import sys, pickle, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
sys.path.insert(0,'/tmp/sn')
src=open('/tmp/sn/ciz.py').read().split('fig=plt.figure')[0]; ns={}; exec(src,ns)
def vek(O,H,L,C):
    lo,hi=L.min(),H.max();R=hi-lo; return np.r_[(C-lo)/R,(H-L)/R*2.0,(np.minimum(O,C)-L)/R*2.0]
ns['rng']=np.random.default_rng(1); T=np.mean([vek(*ns['B']()[:4]) for _ in range(300)],0)
V=pickle.load(open('/tmp/veri/V_ABD.pkl','rb')); rows=[]; W={}
for s,v in V.items():
    if len(v)<300: continue
    d=v[v.Volume>0][['Open','High','Low','Close']].dropna(); w=d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna(); W[s]=w
    o,h,l,c=(w[k].values for k in ('Open','High','Low','Close'))
    for i in range(51,len(w)):
        if c[i]<2 or (w.index[i]-w.index[i-51]).days>380 or w.index[i]>pd.Timestamp('2026-06-30'): continue
        x=vek(o[i-51:i+1],h[i-51:i+1],l[i-51:i+1],c[i-51:i+1]); rows.append((s,i,float(np.sqrt(((x-T)**2).mean()))))
D=pd.DataFrame(rows,columns=['s','i','uz']); print('ekran',len(D),'uzaklık yüzdelikleri',D.uz.quantile([0.001,0.01,0.5]).round(3).tolist())
en=D.sort_values('uz').groupby('s').head(1).sort_values('uz').head(24); rg=np.random.default_rng(7); ras=D.sample(6,random_state=3)
S=pd.concat([en.assign(kol='benzer'),ras.assign(kol='rastgele')]).sample(frac=1,random_state=5).reset_index(drop=True); S['no']=S.index+1
S['son']=[str(W[r.s].index[r.i].date()) for r in S.itertuples()]; S.to_json('/tmp/sb/anahtar.json',orient='records')
def ciz(ax,w):
    O,H,L,C=(w[k].values for k in ('Open','High','Low','Close')); R=H.max()-L.min()
    for i in range(len(C)):
        c='#1aa35c' if C[i]>=O[i] else '#e0280f'; ax.plot([i,i],[L[i],H[i]],color='#9a9a9a',lw=1.3,zorder=1); ax.add_patch(Rectangle((i-0.3,min(O[i],C[i])),0.6,max(abs(C[i]-O[i]),R*0.006),color=c,zorder=2))
    ax.set_xlim(-1,52); ax.set_ylim(L.min()-R*0.05,H.max()+R*0.05); ax.axis('off')
with PdfPages('/mnt/user-data/outputs/B sablonuna benzeyenler.pdf') as pdf:
    for p in range(0,30,3):
        fig=plt.figure(figsize=(8.27,11.69))
        for k,r in enumerate(S.iloc[p:p+3].itertuples()):
            y0=0.69-0.325*k; ax=fig.add_axes([0.04,y0,0.92,0.235]); ciz(ax,W[r.s].iloc[r.i-51:r.i+1])
            fig.text(0.05,y0+0.245,str(r.no),fontsize=26,fontweight='bold')
            for j,(t,col) in enumerate((('✓','#1a8f4c'),('✗','#c0281a'))):
                fig.patches.append(Rectangle((0.62+j*0.18,y0+0.243),0.07,0.035,transform=fig.transFigure,fill=False,lw=1.5,ec='black')); fig.text(0.70+j*0.18,y0+0.248,t,fontsize=24,color=col,fontname='DejaVu Sans')
        pdf.savefig(fig,facecolor='white'); plt.close(fig)
# göz levhası
fig,axs=plt.subplots(6,5,figsize=(20,16))
for r,ax in zip(S.itertuples(),axs.ravel()): ciz(ax,W[r.s].iloc[r.i-51:r.i+1]); ax.set_title(str(r.no),fontsize=16,loc='left')
fig.savefig('/tmp/sb/levha.png',dpi=55,facecolor='white')
