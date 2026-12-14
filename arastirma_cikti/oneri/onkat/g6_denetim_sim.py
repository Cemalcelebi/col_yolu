import sys,os,json,time,urllib.request,numpy as np,pandas as pd
S=sys.argv[1]; D=f'{S}/g6'
d=pd.read_csv(f'{D}/islemler.csv.gz')
# ayni mumda sat + al
x=d[d.yol.isin(['Y1','Y5'])].copy()
x['tur']=np.where(x.neden=='ust_band','S','A')
same=0
for k,g in x.groupby(['sembol','karar_gunu','grup','yol'],sort=False):
    z=list(zip(g.tur,g.alim_zamani))
    same+=sum(1 for a,b in zip(z,z[1:]) if a[0]=='S' and b[0]=='A' and a[1]==b[1])
print('ayni mumda sat+al:',same)
print('Y5 ornek zaman:',x[x.yol=='Y5'].alim_zamani.head(3).tolist())
UA={'User-Agent':'Mozilla/5.0'}
def yahoo(s,q,fn):
    p=f'{D}/fiyat/{fn}'
    if not os.path.exists(p):
        u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?{q}'
        b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); open(p,'wb').write(b); time.sleep(0.5)
    j=json.load(open(p))['chart']['result'][0]; qq=j['indicators']['quote'][0]
    df=pd.DataFrame({'o':qq['open'],'h':qq['high'],'l':qq['low'],'c':qq['close']},index=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York')).dropna()
    return df[~df.index.duplicated()]
def bant(df):
    m=df.c.rolling(20).mean(); sd=df.c.rolling(20).std(ddof=0); df['lb']=m-2*sd; df['ub']=m+2*sd; return df
def kural(df,k0,k1,giris_dahil,erken):
    o,h,l,c,lb,ub=[df[x].values for x in ['o','h','l','c','lb','ub']]
    tr=[];ip=None;tet=-1;ba=False;bs=False
    for t in range(k0-1 if erken else k0,k1+1):
        if t>=k0:
            if ba: tr.append([df.index[t],o[t],None,None]); ip=t; ba=False
            elif bs: tr[-1][2:]=[df.index[t],o[t]]; ip=None; bs=False
        if t==k1: break
        if ip is not None:
            if (t>ip or giris_dahil) and h[t]>=ub[t]: bs=True; tet=t
        else:
            if any(l[j]<=lb[j] and j>tet for j in range(t-5,t)) and c[t]>lb[t] and c[t]>o[t] and c[t]>c[t-1]: ba=True
    return tr
b0=d[(d.grup=='A')&(d.yol=='B0')][['sembol','karar_gunu']].drop_duplicates().reset_index(drop=True)
sec=b0.iloc[np.random.default_rng(20261213).choice(len(b0),10,replace=False)]
SON=pd.Timestamp('2026-08-31 23:59',tz='America/New_York')
toplam={}
for _,r in sec.iterrows():
    s=r.sembol; kd=pd.Timestamp(r.karar_gunu,tz='America/New_York')
    try:
        g=yahoo(s,'period1=1725148800&period2=1788393600&interval=1d&events=split',f'{s}_1d.json')
        hh=yahoo(s,'range=730d&interval=60m',f'{s}_60m.json')
    except Exception as e: print(s,'indirilemedi',e); continue
    g.index=g.index.normalize(); g=bant(g)
    hh=hh[(hh.index.time>=pd.Timestamp('09:30').time())&(hh.index.time<pd.Timestamp('16:00').time())]
    blok=np.where(hh.index.time<pd.Timestamp('13:30').time(),'09:30','13:30')
    key=pd.to_datetime(hh.index.strftime('%Y-%m-%d')+' '+blok).tz_localize('America/New_York')
    h4=hh.groupby(key).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last')); h4=bant(h4)
    for yol,df in [('Y1',g),('Y5',h4)]:
        k0=df.index.searchsorted(kd); k1=df.index.searchsorted(SON)-1
        z=d[(d.sembol==s)&(d.karar_gunu==r.karar_gunu)&(d.grup=='A')&(d.yol==yol)]
        ds=[(str(a)[:16],round(p,2),t) for a,p,t in zip(z.alim_zamani,z.alim_fiyati,z.neden)]
        en=None
        for gd in (0,1):
            for er in (0,1):
                tr=kural(df,k0,k1,gd,er); bz=[]
                for a in tr:
                    bz.append((str(a[0])[:16] if yol=='Y5' else str(a[0])[:10],round(a[1],2),'bollinger'))
                    if a[2] is not None: bz.append((str(a[2])[:16] if yol=='Y5' else str(a[2])[:10],round(a[3],2),'ust_band'))
                dsn=[(t[0][:16] if yol=='Y5' else t[0][:10],t[1],t[2]) for t in ds]
                fark=sum(1 for p,q in zip(dsn,bz) if p[0]!=q[0] or abs(p[1]-q[1])>0.011*max(1,q[1]))+abs(len(dsn)-len(bz))
                toplam[(yol,gd,er)]=toplam.get((yol,gd,er),0)+fark
                if gd==0 and er==0: en=(fark,dsn,bz)
        f,dsn,bz=en
        print(s,r.karar_gunu,yol,'DS',len(dsn),'ben',len(bz),'fark',f)
        if f:
            for p,q in zip(dsn,bz):
                if p[0]!=q[0] or abs(p[1]-q[1])>0.011*max(1,q[1]): print('    ilk fark DS',p,'ben',q); break
print('varyant toplam fark (yol, giris_dahil, erken):',toplam)
