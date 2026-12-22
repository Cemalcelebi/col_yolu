import json,gzip,datetime as D,numpy as np,pandas as pd
U='/mnt/user-data/uploads/default-workspace/'; ny=D.timezone(D.timedelta(hours=-5))
H=json.loads(gzip.open(U+'canli/son_haber.json.gz').read())['hisse']
f=pd.read_csv(U+'g14/g14_fiyat.csv.gz',parse_dates=['tarih']).sort_values(['sembol','tarih']); f=f[f.tarih<'2025-01-01']
g=f.groupby('sembol',sort=False); f['r']=g.kapanis.pct_change(); f['vol']=g.r.transform(lambda s:s.rolling(60).std()); f['r5']=g.kapanis.shift(-5)/f.kapanis-1; f['m60']=f.kapanis/g.kapanis.shift(60)-1; f['r2']=f.kapanis/g.kapanis.shift(2)-1; f['dv']=(f.kapanis*f.hacim); f=f[(f.kapanis>=1)&(f.dv>1e5)&(f.hacim>0)]
oz=lambda x:f'n {len(x)} artı %{100*np.mean(x>0):.0f} ortanca {np.median(x):+.1%} >=+10 %{100*np.mean(x>=.1):.0f} <=-10 %{100*np.mean(x<=-.1):.0f} yarısı arası [{np.percentile(x,25):+.1%};{np.percentile(x,75):+.1%}]'
for s in ('DGXX','QMLS'):
    d=pd.DataFrame(H[s]['gunluk'],columns='t o h l c v'.split()); d['g']=[D.datetime.fromtimestamp(t,ny).date() for t in d.t]; c=d.c; r=c.pct_change()
    son=c.iloc[-1]; o=c.rolling(20).mean().iloc[-1]; sd=c.rolling(20).std(ddof=0).iloc[-1]
    print(s,'son',son,'BB',round(o-2*sd,2),round(o,2),round(o+2*sd,2),'SMA50',round(c.rolling(50).mean().iloc[-1],2),'günlük oynaklık60',round(r.iloc[-61:-1].std(),3),'60g',round(son/c.iloc[-61]-1,2))
    print(d.tail(16)[['g','o','h','l','c','v']].to_string(index=False)); print('son 60 gün hacim ort',int(d.v.iloc[-60:].mean()))
    x=(c.shift(-5)/c-1).dropna(); print('kendi 5g',oz(x)); print('kendi son 60',oz(x.iloc[-60:]))
    v=r.iloc[-61:-1].std(); m=son/c.iloc[-61]-1
    k=f[(f.vol.between(v*.8,v*1.25))&(f.m60.between(m-.15,m+.15))&f.r5.notna()]; print('benzer',k.sembol.nunique(),oz(k.r5)); k2=k[k.r2<-.05]; print('benzer + iki gündür -5% altı',oz(k2.r5))
