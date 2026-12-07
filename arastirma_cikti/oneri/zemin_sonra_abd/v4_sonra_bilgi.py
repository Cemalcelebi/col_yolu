# -*- coding: utf-8 -*-
# ZEMİN v4 bölgelerinden SONRASI (ön kayıtsız; bilgi). Olay = kodun v4 bölgesini İLK gördüğü mum; giriş = sonraki açılış.
import pickle, json, numpy as np, pandas as pd
KM='/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri_zemin'
V=pickle.load(open(KM+'/zemin_sonra_abd/fiyat_2013.pkl','rb'))['veri']
def pan(f):
    return pd.DataFrame({s:f(d) for s,d in V.items()}).sort_index().astype('float32')
fa=lambda d:(d['Adj Close']/d['Close'])
AC=pan(lambda d:d['Adj Close']); AO=pan(lambda d:d['Open']*fa(d)); AH=pan(lambda d:d['High']*fa(d)); AL=pan(lambda d:d['Low']*fa(d))
DV=pan(lambda d:d['Close']*d['Volume'])
gun=AC.index; cols=list(AC.columns); ci={s:i for i,s in enumerate(cols)}
LIQ=(DV.rolling(20,min_periods=20).median()>=5e6).to_numpy(); del DV
SIG=AC.pct_change(fill_method=None).rolling(60,min_periods=40).std().to_numpy()
E1=AO.shift(-1)                                   # giriş: sonraki açılış
def ileri(k): return (AC.shift(-k)/E1-1).to_numpy()
R15=ileri(15); R75=ileri(75)
MX=(AC[::-1].rolling(250,min_periods=250).max()[::-1].shift(-1)/E1-1).to_numpy()
MN=(AC[::-1].rolling(250,min_periods=250).min()[::-1].shift(-1)/E1-1).to_numpy()
aO=AO.to_numpy(); aH=AH.to_numpy(); aL=AL.to_numpy(); T=len(gun)
def yaris(i,js,ufuk=60,es=0.10):
    # i: olay mumu; giriş i+1 açılış; ufuk mum içinde önce +es mi önce -es mi (aynı mumda ikisi: aşağı sayılır)
    if i+1+ufuk>T: return None
    g=aO[i+1,js]; H=aH[i+1:i+1+ufuk][:,js]/g-1; L=aL[i+1:i+1+ufuk][:,js]/g-1
    up=H>=es; dn=L<=-es
    iu=np.where(up.any(0),up.argmax(0),10**6); idn=np.where(dn.any(0),dn.argmax(0),10**6)
    ok=np.isfinite(g)&np.isfinite(aH[i+ufuk,js])
    r=np.where(iu<idn,1,np.where(idn<10**6,-1,0)).astype(float); r[~ok]=np.nan
    return r
N=pd.read_csv(KM+'/zemin4/nufus_v4.csv'); N=N[N.suz==True]
def olaylar(per,kume):
    x=N[N.periyot==per]
    if kume=='V4': x=x[x.v4_ilk.notna()]; t=pd.to_datetime(x.v4_ilk)
    else: x=x[x.v4_ilk.isna()]; t=pd.to_datetime(x.tarih)        # v4'ün hiç görmediği v3 bölgesi: v3'ün ilk görüşü
    return list(zip(x.hisse,t,x.d63))
def olc(per,kume):
    R=R15 if per=='gunluk' else R75
    S=[]; P=[]
    for h,t,d63 in olaylar(per,kume):
        if h not in ci: continue
        i=gun.searchsorted(t,side='right')-1
        if i<60 or i>=T-1: continue
        j=ci[h]
        if not LIQ[i,j] or not np.isfinite(R[i,j]) or not np.isfinite(SIG[i,j]): continue
        hv=LIQ[i]&np.isfinite(R[i])&np.isfinite(SIG[i]); hv[j]=False
        s=SIG[i]; q=np.nanpercentile(s[hv],[0,20,40,60,80,100]); b=min(np.searchsorted(q,s[j],side='right')-1,4); b=max(b,0)
        es=np.where(hv&(s>=q[b])&(s<=q[b+1]))[0]
        if len(es)<20: continue
        ry=yaris(i,np.array([j])); rye=yaris(i,es)
        S.append(dict(r=R[i,j],mx=MX[i,j],mn=MN[i,j],y=(ry[0] if ry is not None else np.nan),dusen=bool(d63<=-0.20)))
        re=R[i,es]
        P.append(dict(med=np.nanmedian(re),p10=np.nanmean(re>=0.10),n10=np.nanmean(re<=-0.10),
                      mx100=np.nanmean(MX[i,es][np.isfinite(MX[i,es])]>=1.0) if np.isfinite(MX[i,es]).sum()>20 else np.nan,
                      mn50=np.nanmean(MN[i,es][np.isfinite(MN[i,es])]<=-0.5) if np.isfinite(MN[i,es]).sum()>20 else np.nan,
                      yu=(np.nanmean(rye[np.isfinite(rye)]==1) if rye is not None else np.nan),
                      yd=(np.nanmean(rye[np.isfinite(rye)]==-1) if rye is not None else np.nan)))
    S=pd.DataFrame(S); P=pd.DataFrame(P)
    def oz(S,P):
        y=S.y.dropna(); m=S.mx.dropna(); k=S.mn.dropna()
        return dict(n=len(S),ort15=float(S.r.median()),art10=float((S.r>=0.10).mean()),eks10=float((S.r<=-0.10).mean()),
            es_ort15=float(P.med.mean()),es_art10=float(P.p10.mean()),es_eks10=float(P.n10.mean()),
            n_yaris=len(y),once_art=float((y==1).mean()),once_eks=float((y==-1).mean()),hicbiri=float((y==0).mean()),
            es_once_art=float(P.yu.mean()),es_once_eks=float(P.yd.mean()),
            n_1y=len(m),gor100=float((m>=1.0).mean()),gor50eks=float((k<=-0.5).mean()),es_gor100=float(P.mx100.mean()),es_gor50eks=float(P.mn50.mean()))
    o={'hepsi':oz(S,P)}
    for ad,mk in (('dusen',S.dusen),('dusmeyen',~S.dusen)):
        if mk.sum()>=30: o[ad]=oz(S[mk],P[mk.values])
    return o
C={}
for per in ('gunluk','haftalik'):
    for kume in ('V4','ELENEN'):
        C[per+'_'+kume]=olc(per,kume); print(per,kume,json.dumps(C[per+'_'+kume]['hepsi'],ensure_ascii=False)); 
        for a in ('dusen','dusmeyen'):
            if a in C[per+'_'+kume]: print('   ',a,json.dumps(C[per+'_'+kume][a]))
json.dump(C,open('/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/v4sonra/v4_sonra.json','w'),indent=1)
