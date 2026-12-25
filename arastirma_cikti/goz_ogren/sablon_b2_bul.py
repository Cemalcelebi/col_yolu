import sys, pickle, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
src=open('/tmp/sn/ciz.py').read().split('fig=plt.figure')[0]; ns={}; exec(src,ns); rng=ns['rng']
def B2():
    x=np.linspace(-1,1,28); tab=38+17*x**2*(x>0)+3.5*x**2*(x<=0)
    y=np.r_[ns['dusus'](6,92,98,1.5),ns['dusus'](18,98,41,2.5),tab+ns['rng'].normal(0,0.4,28)]
    b=np.r_[np.full(6,2.5),np.full(18,4.0),np.full(20,1.7),np.full(8,2.4)]; O,H,L,C=ns['mumlar'](y,b,alt_fitil=0.35); return O,H,L,C
def vek(O,H,L,C):
    lo,hi=L.min(),H.max();R=hi-lo; return np.r_[(C-lo)/R,(H-L)/R*2.0,(np.minimum(O,C)-L)/R*2.0]
ns['rng']=np.random.default_rng(1); T1=np.mean([vek(*ns['B']()[:4]) for _ in range(300)],0)
ns['rng']=np.random.default_rng(2); T2=np.mean([vek(*B2()) for _ in range(300)],0)
V=pickle.load(open('/tmp/veri/V_ABD.pkl','rb')); rows=[]; W={}
for s,v in V.items():
    if len(v)<300: continue
    d=v[v.Volume>0][['Open','High','Low','Close']].dropna(); w=d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna(); W[s]=w
    o,h,l,c=(w[k].values for k in ('Open','High','Low','Close'))
    for i in range(51,len(w)):
        if c[i]<2 or (w.index[i]-w.index[i-51]).days>380 or w.index[i]>pd.Timestamp('2026-06-30'): continue
        x=vek(o[i-51:i+1],h[i-51:i+1],l[i-51:i+1],c[i-51:i+1]); rows.append((s,i,float(np.sqrt(((x-T1)**2).mean())),float(np.sqrt(((x-T2)**2).mean()))))
D=pd.DataFrame(rows,columns=['s','i','u1','u2']); D.to_pickle('/tmp/sb/D.pkl')
eski=set(r['s'] for r in json.load(open('/home/claude/col_yolu/arastirma_cikti/goz_ogren/sablon_b_anahtar_2026-12-26.json')))
D0=D[~D.s.isin(eski)]
b1=D0.sort_values('u1').groupby('s').head(1).sort_values('u1'); genis=b1.iloc[:150].sample(20,random_state=11).assign(kol='B geniş',uz=lambda x:x.u1)
b2=D0[~D0.s.isin(genis.s)].sort_values('u2').groupby('s').head(1).sort_values('u2').head(20).assign(kol='B2 dönüş',uz=lambda x:x.u2)
ras=D0[~D0.s.isin(set(genis.s)|set(b2.s))].sample(6,random_state=13).assign(kol='rastgele',uz=np.nan)
S=pd.concat([genis,b2,ras]).sample(frac=1,random_state=17).reset_index(drop=True); S['no']=S.index+1; S['son']=[str(W[r.s].index[r.i].date()) for r in S.itertuples()]
S.to_json('/tmp/sb/anahtar2.json',orient='records'); print(S.groupby('kol').uz.agg(['count','min','max']).round(3)); print('B geniş bandının en büyük uzaklığı',round(b1.iloc[149].u1,3))
def ciz(ax,O,H,L,C):
    R=H.max()-L.min()
    for i in range(len(C)):
        c='#1aa35c' if C[i]>=O[i] else '#e0280f'; ax.plot([i,i],[L[i],H[i]],color='#9a9a9a',lw=1.3,zorder=1); ax.add_patch(Rectangle((i-0.3,min(O[i],C[i])),0.6,max(abs(C[i]-O[i]),R*0.006),color=c,zorder=2))
    ax.set_xlim(-1,52); ax.set_ylim(L.min()-R*0.05,H.max()+R*0.05); ax.axis('off')
g=lambda w:tuple(w[k].values for k in ('Open','High','Low','Close'))
with PdfPages('/mnt/user-data/outputs/B ve B2 benzeyenler.pdf') as pdf:
    fig=plt.figure(figsize=(8.27,11.69)); fig.text(0.05,0.95,'İki sanal şablon',fontsize=26,fontweight='bold')
    ns['rng']=np.random.default_rng(12); ns['A'](); bb=ns['B']()[:4]; ns['rng']=np.random.default_rng(5); b2c=B2()
    for k,(ad,x) in enumerate((('B  (onayladığın): dipte yukarı yuvarlama',bb),('B2  (yeni): B + dönüş başlamış',b2c))):
        ax=fig.add_axes([0.04,0.52-0.44*k,0.92,0.34]); ciz(ax,*x); fig.text(0.05,0.875-0.44*k,ad,fontsize=20,fontweight='bold')
    fig.text(0.05,0.03,'Sonraki sayfalar: 46 gerçek ekran, adsız, sonrası yok. Aradığın resimse ✓, değilse ✗.',fontsize=13); pdf.savefig(fig,facecolor='white'); plt.close(fig)
    for p in range(0,len(S),3):
        fig=plt.figure(figsize=(8.27,11.69))
        for k,r in enumerate(S.iloc[p:p+3].itertuples()):
            y0=0.69-0.325*k; ax=fig.add_axes([0.04,y0,0.92,0.235]); ciz(ax,*g(W[r.s].iloc[r.i-51:r.i+1])); fig.text(0.05,y0+0.245,str(r.no),fontsize=26,fontweight='bold')
            for j,(t,col) in enumerate((('✓','#1a8f4c'),('✗','#c0281a'))):
                fig.patches.append(Rectangle((0.62+j*0.18,y0+0.243),0.07,0.035,transform=fig.transFigure,fill=False,lw=1.5,ec='black')); fig.text(0.70+j*0.18,y0+0.248,t,fontsize=24,color=col,fontname='DejaVu Sans')
        pdf.savefig(fig,facecolor='white'); plt.close(fig)
fig,axs=plt.subplots(8,6,figsize=(24,21))
for ax in axs.ravel(): ax.axis('off')
for r,ax in zip(S.itertuples(),axs.ravel()): ciz(ax,*g(W[r.s].iloc[r.i-51:r.i+1])); ax.set_title(str(r.no),fontsize=16,loc='left')
fig.savefig('/tmp/sb/levha2.png',dpi=50,facecolor='white')
fig=plt.figure(figsize=(10,4)); ax=fig.add_axes([0,0,1,1]); ciz(ax,*b2c); fig.savefig('/tmp/sb/b2.png',dpi=50,facecolor='white')
