import sys, json, pandas as pd, numpy as np
SCR=sys.argv[1]; GIRIS_DAHIL=int(sys.argv[2]) if len(sys.argv)>2 else 0
C=0.001
def yukle(s):
    j=json.load(open(SCR+f'/g4/fiyat/{s}.json'))['chart']['result'][0]
    q=j['indicators']['quote'][0]; a=j['indicators']['adjclose'][0]['adjclose']
    df=pd.DataFrame({'o':q['open'],'h':q['high'],'l':q['low'],'c':q['close'],'a':a},index=pd.to_datetime(j['timestamp'],unit='s').normalize())
    df=df.dropna(); f=df.a/df.c
    for k in 'ohlc': df[k]=df[k]*f
    df=df[~df.index.duplicated()]
    m=df.c.rolling(20).mean(); sd=df.c.rolling(20).std(ddof=0)
    df['lb']=m-2*sd; df['ub']=m+2*sd; df['ma']=m
    return df
def y1(df,k0,k1):
    o,h,l,c,lb,ub=[df[x].values for x in ['o','h','l','c','lb','ub']]
    tr=[];pos=None;son_sat_tetik=-1
    for t in range(k0,k1):
        if pos is None:
            if t+1>k1: break
            ok=any(l[j]<=lb[j] and j>son_sat_tetik for j in range(t-5,t)) and c[t]>lb[t] and c[t]>o[t] and c[t]>c[t-1]
            if ok and t+1<=k1:
                pos=t+1; tr.append([df.index[t+1],o[t+1],None,None])
        else:
            if t<pos+ (0 if GIRIS_DAHIL else 1): continue
            if h[t]>=ub[t]:
                if t+1<=k1: tr[-1][2:]=[df.index[t+1],o[t+1]]
                son_sat_tetik=t; pos=None
    # pos açık: t döngüsü pos günü kontrol etmeli
    return tr
def y1b(df,k0,k1):
    # temiz durum makinesi: gün gün; alım günü satış kontrolü
    o,h,l,c,lb,ub=[df[x].values for x in ['o','h','l','c','lb','ub']]
    tr=[];ip=None;tet=-1;bekleyen_al=False;bekleyen_sat=False
    for t in range(k0,k1+1):
        if bekleyen_al: tr.append([df.index[t],o[t],None,None]); ip=t; bekleyen_al=False
        elif bekleyen_sat: tr[-1][2:]=[df.index[t],o[t]]; ip=None; bekleyen_sat=False
        if t==k1: break
        if ip is not None:
            if (t>ip or GIRIS_DAHIL) and h[t]>=ub[t]: bekleyen_sat=True; tet=t
        else:
            if any(l[j]<=lb[j] and j>tet for j in range(t-5,t)) and c[t]>lb[t] and c[t]>o[t] and c[t]>c[t-1]: bekleyen_al=True
    return tr
def y3(df,k0,k1):
    o,h,l,c,lb,ub=[df[x].values for x in ['o','h','l','c','lb','ub']]
    tr=[];ip=None
    for t in range(k0,k1+1):
        if ip is None:
            if l[t]<=lb[t-1]: tr.append([df.index[t],min(o[t],lb[t-1]),None,None]); ip=t
        else:
            if t>ip and h[t]>=ub[t-1]: tr[-1][2:]=[df.index[t],max(o[t],ub[t-1])]; ip=None
    return tr
def deger(tr,df,k1):
    v=1.0
    for a in tr:
        if a[2] is None: v*= (1-C)*df.c.values[k1]/a[1]
        else: v*=(1-C)*(1-C)*a[3]/a[1]
    return v
sec=pd.read_csv(SCR+'/g4/sec10.csv'); d=pd.read_csv(SCR+'/g4/islemler.csv.gz')
for _,r in sec.iterrows():
    df=yukle(r.sembol); k0=df.index.searchsorted(pd.Timestamp(r.karar_gunu))
    k1=df.index.searchsorted(pd.Timestamp(r.karar_gunu)+pd.DateOffset(years=3))-1
    for yol,fn in [('Y1',y1b),('Y3',y3)]:
        tr=fn(df,k0,k1)
        z=d[(d.sembol==r.sembol)&(d.karar_gunu==r.karar_gunu)&(d.yol==yol)]
        al=z[z.alim_gunu.notna()].reset_index(); st=z[z.satim_gunu.notna()].reset_index()
        ds=[(pd.Timestamp(a),round(p,3)) for a,p in zip(al.alim_gunu,al.alim_fiyati)]
        bz=[(a[0],round(a[1],3)) for a in tr]
        fark_al=sum(1 for x,y in zip(ds,bz) if x[0]!=y[0] or abs(x[1]-y[1])>0.01*max(1,y[1]))+abs(len(ds)-len(bz))
        dss=[(pd.Timestamp(a),round(p,3)) for a,p in zip(st.satim_gunu,st.satim_fiyati)]
        bzs=[(a[2],round(a[3],3)) for a in tr if a[2] is not None]
        fark_sat=sum(1 for x,y in zip(dss,bzs) if x[0]!=y[0] or abs(x[1]-y[1])>0.01*max(1,y[1]))+abs(len(dss)-len(bzs))
        print(r.sembol,r.karar_gunu,yol,'DS al',len(ds),'ben',len(bz),'fark_al',fark_al,'| DS sat',len(dss),'ben',len(bzs),'fark_sat',fark_sat,'| son deger',round(deger(tr,df,k1),3))
        if fark_al or fark_sat:
            for x,y in list(zip(ds,bz))[:40]:
                if x!=y: print('   al  DS',x,'ben',y); break
            for x,y in list(zip(dss,bzs))[:40]:
                if x!=y: print('   sat DS',x,'ben',y); break
