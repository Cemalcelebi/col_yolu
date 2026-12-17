import pandas as pd,numpy as np,pickle,json
d=pd.read_csv('/tmp/goz_ogren/kolb2/kolb2_satir.csv.gz',low_memory=False)
e=d[(d.tur=='olay')&(d.pazar=='BIST')&(d.periyot=='1D')&(d.karar==1)&d.r60.notna()]
V={k:v[v.Volume>0] for k,v in pickle.load(open('/tmp/veri/V_BIST.pkl','rb')).items()}
A={k:(v.index.values,v.Open.values,v.High.values,v.Low.values,v.Close.values) for k,v in V.items()}
KRIZ=np.datetime64('2026-08-31')
def merd(sem,gun,ilk=.10,adim=.10,MAXN=250):
    t,O,H,L,C=A[sem];i=np.searchsorted(t,np.datetime64(gun),'right')
    if i+60>len(t): return None
    g=O[i];stop=g*(1-ilk);kat=0
    for j in range(i,min(i+MAXN,len(t))):
        if O[j]<=stop and j>i: return O[j]/g-1,j-i,kat       # boşlukla aşağı açılış
        if L[j]<=stop: return stop/g-1,j-i,kat
        while H[j]>=g*(1+adim*(kat+1)):
            kat+=1;stop=g*(1+adim*(kat-1))
    return C[min(i+MAXN,len(t))-1]/g-1,MAXN,kat
def ozet(x,ad):
    r=np.array([a[0] for a in x]);k=np.array([a[2] for a in x]);s=np.array([a[1] for a in x])
    print(f"{ad}: n {len(r)} | ort {r.mean()*100:+.1f}% med {r.median() if 0 else np.median(r)*100:+.1f}% | zarar(-10 civarı) {(r<-0.001).mean()*100:.0f}% başa baş {(np.abs(r)<=0.001).mean()*100:.0f}% kâr {(r>0.001).mean()*100:.0f}% | >=+20% {(r>=.2).mean()*100:.0f}% >=+50% {(r>=.5).mean()*100:.0f}% | süre med {np.median(s):.0f} | en kötü %5 {np.percentile(r,5)*100:+.0f}%")
    return r
rng=np.random.default_rng(11);sy=list(A)
for ilk,adim in ((.10,.10),(.05,.10),(.10,.05)):
    o=[merd(r.sembol,r.olay_gunu,ilk,adim) for r in e.itertuples()];o=[x for x in o if x]
    es=[]
    for r in e.itertuples():
        s=sy[rng.integers(len(sy))]
        if s!=r.sembol:
            x=merd(s,r.olay_gunu,ilk,adim)
            if x: es.append(x)
    print('ilk stop',ilk,'adım',adim);ro=ozet(o,' çöl     ');rr=ozet(es,' rastgele')
    if (ilk,adim)==(.10,.10):
        e2=e.copy();e2['m']=[ (merd(r.sembol,r.olay_gunu) or (np.nan,))[0] for r in e.itertuples()]
        e2['yil']=e2.olay_gunu.str[:4];print(e2.groupby('yil').m.agg(['size','mean','median']).round(3).T.to_string())
k=pd.DataFrame(json.load(open('arastirma_cikti/goz_ogren/kolb2_kor80_anahtar.json'))['satirlar']);et=json.load(open('arastirma_cikti/goz_ogren/cemal_kor80_isaret_2026-12-17.json'))['isaret']
k['et']=k.no.astype(str).map(et);k['m']=[merd(r.sembol,r.olay_gunu)[0] for r in k.itertuples()]
print(k.groupby('et').m.agg(['size','mean','median',lambda z:(z>0.001).mean(),lambda z:(z<-0.001).mean()]).round(3))
